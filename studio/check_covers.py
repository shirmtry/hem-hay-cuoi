"""Compare the original JPEG bytes against the production timestamp without writing image assets."""
import hashlib
import subprocess
from library_decode import LOW, ORIGINAL_DOM
from library_sources import DOM, SNAP, WORK, check, digest, now, read, write


def compare(film):
    key = film['episode_id']
    path = DOM / film['local_path']
    timecode = '20.5' if key in ORIGINAL_DOM else '21.67'
    thumb = path.with_suffix('.jpg')
    reference = subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-ss',timecode,
        '-i',str(path),'-frames:v','1','-q:v','2','-f','image2pipe','-vcodec','mjpeg','pipe:1'],
        timeout=180,creationflags=LOW)
    sha = digest(thumb)
    extracted = hashlib.sha256(reference).hexdigest()
    return dict(key=key, video_sha256=film['sha256'], timestamp=timecode, file_sha256=sha,
                frame_sha256=extracted, checked=now(), match=sha==extracted)


if __name__=='__main__':
    dest = WORK / 'cover-checks.json'
    saved = read(dest) if dest.exists() else {}
    for i,film in enumerate(read(SNAP/'dom.json')['films'],1):
        key = film['episode_id']
        rec = saved.get(key,{})
        if not rec.get('match') or rec.get('video_sha256') != film['sha256']:
            rec = saved[key] = compare(film)
        if not rec['match']:
            print('COVER MISMATCH',key,flush=True)
        if i%25==0:
            write(dest,saved)
            print(now(),i,'compared',flush=True)
    write(dest,saved)
    check(all(rec['match'] for rec in saved.values()), 'Inspect cover mismatches')
    print('Matched',len(saved),flush=True)
