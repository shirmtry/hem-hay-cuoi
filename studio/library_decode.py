"""Read-only, full A/V decode. Cache the measurements by actual media hash, never by episode number."""
import argparse
import ctypes
import os
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageStat
from library_sources import DOM, ROOT, SNAP, WORK, check, digest, now, read, write

DECODE = WORK / 'decodes'
PROFILE = 'ffmpeg-av-1'
LOW = getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0) | getattr(subprocess, 'CREATE_NO_WINDOW', 0)
ORIGINAL_DOM = {'EP0021', 'EP0043', 'EP0153'}


def memory_mb():
    if os.name != 'nt':
        return None
    data = (ctypes.c_ulonglong * 8)()
    data[0] = ctypes.sizeof(data)
    check(ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(data)), 'Memory status')
    return data[2] // 2**20


@lru_cache(maxsize=1)
def version():
    return subprocess.check_output(['ffmpeg','-version'], creationflags=LOW, text=True, encoding='utf8').splitlines()[0]


def stream_info(path, portrait, expected_frames):
    entries = 'stream=codec_name,codec_type,width,height,pix_fmt,avg_frame_rate,duration,nb_frames,channels,sample_rate,start_time:format=format_name,duration:format_tags=title,artist'
    result = subprocess.run(['ffprobe','-v','error','-show_entries',entries,'-of','json',str(path)],
                            capture_output=True, check=True, timeout=180, creationflags=LOW)
    check(not result.stderr, result.stderr[:400])
    import json
    streams = json.loads(result.stdout)
    v, a = streams['streams']
    width, height, fps = (1080,1920,30) if portrait else (1920,1080,24)
    check('mp4' in streams['format']['format_name'].split(','), 'Expected MP4')
    check((v['codec_type'], v['codec_name'], v['pix_fmt'], v['width'], v['height'], Fraction(v['avg_frame_rate'])) ==
          ('video', 'h264', 'yuv420p', width, height, fps), 'Unexpected video format')
    check((a['codec_type'], a['codec_name'], a['channels'], a['sample_rate']) == ('audio','aac',2,'48000'), 'Audio format')
    check(int(v['nb_frames']) == expected_frames and int(a['nb_frames']) > 0, 'Packet count')
    duration = expected_frames / fps
    check(abs(float(v['duration']) - duration) < .001 and abs(float(a['duration'])-duration) < .051 and
          abs(float(streams['format']['duration'])-duration) < .051, 'Duration drift')
    check(max(abs(float(x['start_time'])) for x in (v, a)) < .05, 'Start offsets')
    return streams


def signature(frame):
    pixels = frame.convert('L').resize((17,16)).tobytes()
    return '%064x' % sum((pixels[i] < pixels[i+1]) << (i - i//17) for i in range(272) if i%17 < 16)


def decode(path, sha, portrait, frames, thumb_frame):
    # One decode pass measures luminance, motion, sound and the actual poster frame together.
    start = time.monotonic()
    free = memory_mb()
    while free is not None and free < 430:
        time.sleep(8)
        free = memory_mb()
    probe = stream_info(path, portrait, frames)
    w, h = (144,256) if portrait else (256,144)
    samples = [int((i+.5)*frames/15) for i in range(15)]
    points = sorted(set([*samples, thumb_frame]))
    expr = '+'.join(f'eq(n,{n})' for n in points)
    picture = (f'[0:v:0]scale={w}:{h}:flags=area,blackdetect=d=0.5:pix_th=0.10,'
               'freezedetect=n=-60dB:d=2,split[all][frames];'
               f"[frames]select='{expr}',format=rgb24[small]")
    audio = ('silencedetect=noise=-52dB:d=2.6,ebur128=peak=true:framelog=verbose,'
             'astats=metadata=0:reset=0:measure_perchannel=none:measure_overall=Number_of_samples')
    args = ['ffmpeg','-nostdin','-hide_banner','-nostats','-loglevel','info','-xerror','-err_detect','explode',
            '-threads','2','-filter_threads','1','-filter_complex_threads','1','-i',str(path),'-progress','pipe:2',
            '-filter_complex',picture,'-map','[all]','-map','0:a:0','-af',audio,'-threads','1','-f','null',os.devnull,
            '-map','[small]','-fps_mode','passthrough','-c:v','rawvideo','-threads','1','-f','rawvideo','pipe:1']
    run = subprocess.run(args, capture_output=True, timeout=900, creationflags=LOW)
    log = run.stderr.decode('utf8',errors='replace')
    check(run.returncode == 0 and 'progress=end' in log, log[-1800:])
    count = int(re.findall(r'^frame=\s*(\d+)\s*$', log, re.M)[-1])
    audio_samples = int(re.findall(r'Number of samples:\s*(\d+)',log)[-1])
    lufs = float(re.findall(r'\bI:\s*([-\w.]+) LUFS',log)[-1])
    peak = float(re.findall(r'Peak:\s*([-\w.]+) dBFS',log)[-1])
    stride = w*h*3
    check(count == frames and len(run.stdout) == len(points)*stride, 'Incomplete video decode')
    check(abs(audio_samples - round(48000 * float(probe['streams'][1]['duration']))) <= 1024, 'Incomplete AAC decode')
    pictures = {n: Image.frombytes('RGB',(w,h),run.stdout[i*stride:(i+1)*stride]) for i,n in enumerate(points)}
    fingerprints = [signature(pictures[n]) for n in samples]
    rgb = pictures[thumb_frame].tobytes()
    # Keep only a small read-only reference for matching the original cover, never a replacement asset.
    import base64, zlib
    record = dict(checked=now(), profile=PROFILE, ffmpeg=version(), sha256=sha, bytes=path.stat().st_size,
                  title_frame=thumb_frame, probe=probe, frames_decoded=count, audio_samples=audio_samples,
                  integrated_lufs=lufs, true_peak_dbtp=peak, hashes=fingerprints, width=w, height=h,
                  reference=base64.b64encode(zlib.compress(rgb, 1)).decode('ascii'),
                  signal_warnings=[s for s in log.splitlines() if any(t in s for t in ('black_start:', 'silence_start:', 'freeze_start:'))],
                  decode_seconds=round(time.monotonic()-start,3), free_mb=free,
                  flags=['-xerror','-err_detect explode','-threads 2'], exit_code=run.returncode)
    return record


def decode_verified(path, sha, portrait, frames, poster_frame, refresh=False):
    before = path.stat()
    check(digest(path) == sha, f'Media hash mismatch {path}')
    dest = DECODE / (sha+'.json')
    data = read(dest) if dest.is_file() and not refresh else None
    if not data or data['profile'] != PROFILE or data['title_frame'] != poster_frame:
        data = decode(path, sha, portrait, frames, poster_frame)
        after = path.stat()
        check((before.st_size,before.st_mtime_ns) == (after.st_size,after.st_mtime_ns), 'Media changed during scan')
        write(dest, data)
    check(data['sha256'] == sha and data['bytes'] == before.st_size and data['frames_decoded'] == frames and
          data['exit_code'] == 0 and data['audio_samples'] > 0, 'Unexpected decode receipt')
    return data


def poster_score(data, path):
    import base64, zlib
    size = data['width'], data['height']
    raw = zlib.decompress(base64.b64decode(data['reference']))
    frame = Image.frombytes('RGB',size,raw)
    with Image.open(path) as poster:
        poster.load()
        check(poster.width >= 480 and poster.width*size[1] == poster.height*size[0], 'Thumbnail dimensions')
        image = poster.convert('RGB').resize(size, Image.Resampling.BOX)
    check(max(ImageStat.Stat(image).stddev) > 12, 'Blank thumbnail')
    return round(sum(ImageStat.Stat(ImageChops.difference(frame,image)).mean)/3, 4)


def sources(include_dom=True, include_hhc=True):
    if include_dom:
        for f in read(SNAP / 'dom.json')['films']:
            k = f['episode_id']
            path = DOM / f['local_path']
            yield k,path,f['sha256'],True,900,615 if k in ORIGINAL_DOM else 651,path.with_suffix('.jpg')
    if include_hhc:
        restored = {r['n']:r for r in read(WORK / 'recovery.json')}
        for ep in read(SNAP / 'hhc.json'):
            n = ep['n']
            path = Path(restored[n]['selected'])
            yield f'HHC{n:02}',path,ep['sha256'],False,round(ep['seconds']*24),35 if n==1 else 28,ROOT / 'build/first-public' / ep['poster']


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--set',choices=['dom','hhc','all'],default='all')
    p.add_argument('--ids',nargs='+')
    p.add_argument('--workers',type=int,choices=[1,2],default=1)
    p.add_argument('--refresh',action='store_true')
    opts = p.parse_args()
    items = [x for x in sources(opts.set!='hhc',opts.set!='dom') if not opts.ids or x[0] in opts.ids]
    check(items and (not opts.ids or {x[0] for x in items}==set(opts.ids)), 'Unknown IDs')
    def job(item):
        key,path,sha,portrait,frames,thumb,poster = item
        try:
            info = decode_verified(path,sha,portrait,frames,thumb,opts.refresh)
            score = poster_score(info,poster)
            print(now(),key,info['frames_decoded'],info['audio_samples'],info['integrated_lufs'],info['true_peak_dbtp'],
                  score,info['decode_seconds'],info['free_mb'],info['signal_warnings'],flush=True)
            return True
        except Exception as e:
            print(now(), key, 'ERROR',repr(e),flush=True)
            return False
    with ThreadPoolExecutor(max_workers=opts.workers) as pool:
        ok = list(pool.map(job,items))
    print(now(),sum(ok),'measured of',len(ok), flush=True)
    if not all(ok):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
