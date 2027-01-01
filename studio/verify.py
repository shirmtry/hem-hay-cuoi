"""Decode the finished episodes, check for silent/empty streams and verify the catalog."""
import argparse
from pathlib import Path
import json,subprocess,hashlib,sys,re,os,time,math
from concurrent.futures import ThreadPoolExecutor
import urllib.request
from story import ROOT,BUILD,VIDEO,WEB,LINES,FPS
from series import season


def check_audio(text):
    levels=re.findall(r'\bI:\s*([-\w.]+) LUFS',text)
    peaks=re.findall(r'Peak:\s*([-\w.]+) dBFS',text)
    assert levels and peaks,text[-500:]
    level,peak=float(levels[-1]),float(peaks[-1])
    assert -24<level<-10 and -12<peak<.02,(level,peak)
    assert 'black_start:' not in text,'Unexpected black screen'
    assert 'silence_start:' not in text,'Long silence'
    return level,peak


def verify(n,record,local,all_frames=True):
    vtt=WEB/record['vtt']
    assert vtt.exists() and (WEB/record['poster']).exists()
    body=vtt.read_text(encoding='utf-8')
    assert body.startswith('WEBVTT')
    stamps=re.findall(r'^(\d\d:\d\d:\d\d\.\d\d\d) --> (\d\d:\d\d:\d\d\.\d\d\d)',body,re.M)
    assert len(stamps)==len(local),n
    def seconds(ts):
        h,m,s=ts.split(':')
        return float(s)+60*int(m)+3600*int(h)
    last=0
    for (a,b),line in zip(stamps,local):
        assert last<=seconds(a)<seconds(b)<record['seconds']+.02,(n,a,b)
        last=seconds(b)
        assert line.words.replace('|','\n') in body
    assert record['n']==n and record['video'].startswith('https://huggingface.co/datasets/SHIRMTRY/hem-hay-cuoi/resolve/main/videos/')
    path=VIDEO/record['video'].rsplit('/',1)[1]
    if not path.exists() and not all_frames:return {'n':n}
    with path.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
    assert digest==record['sha256'] and path.stat().st_size==record['bytes'],n
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
    assert len(meta)==2
    v,a=meta
    assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['pix_fmt'])==('h264',1920,1080,'24/1','yuv420p')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',2)
    assert abs(float(a['duration'])-float(v['duration']))<.051
    assert abs(float(v['duration'])-record['seconds'])<.01
    result={'n':n,'frames':int(v['nb_frames']),'bytes':path.stat().st_size,'sha256':digest,'cues':len(stamps)}
    if all_frames:
        cache=BUILD/'checked'/(digest+'.json')
        cache.parent.mkdir(parents=True,exist_ok=True)
        if cache.exists():return json.loads(cache.read_text())
        res=subprocess.run(['ffmpeg','-hide_banner','-nostats','-v','info','-xerror','-threads','3','-i',str(path),
                  '-vf','scale=320:180,blackdetect=d=0.75:pix_th=0.09','-af','silencedetect=noise=-52dB:d=2.6,ebur128=peak=true:framelog=verbose',
                  '-f','null','-'],capture_output=True,encoding='utf8',errors='replace',timeout=180)
        assert not res.returncode,res.stderr[-1600:]
        result['lufs'],result['peak']=check_audio(res.stderr)
        assert re.search(r'frame=\s*'+str(result['frames'])+r'\b',res.stderr),res.stderr[-1300:]
        cache.write_text(json.dumps(result))
    print(n,'OK',result.get('lufs'),result.get('peak'),flush=True)
    return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--quick',action='store_true',help='Check the catalog, local files and offline player without streaming the whole library')
    p.add_argument('--local',action='store_true',help='Inspect local studio renders of the original Mít and Mơ season separately')
    p.add_argument('--last',type=int)
    p.add_argument('--first',type=int,default=1)
    args=p.parse_args()
    if args.local:
        from release import metadata
        if args.last is None:args.last=max(season())
        eps=metadata(args.last)
    else:
        eps=json.loads((WEB/'episodes.json').read_text(encoding='utf-8'))
        if eps and eps[0].get('id'):
            from verify_library import catalog_check,run
            if args.last is not None and len(eps)!=args.last:
                p.error('Actual catalog size is '+str(len(eps)))
            if args.first!=1:p.error('The website integrity pass covers every entry. Use --local for a subset of studio renders.')
            if args.quick:print('Catalog and file checks passed:',len(catalog_check()))
            else:run()
            return
        if args.last is None:args.last=len(eps)
    assert len(eps)==args.last,(len(eps),args.last)
    for field in ['title','video','sha256','poster','vtt']:
        assert len(set(e[field] for e in eps))==len(eps),field
    line_map={n:e.lines for n,e in season().items()}
    line_map[1]=LINES
    rows=[]
    for i,ep in enumerate(eps,1):
        if i>=args.first:
            result=verify(i,ep,line_map[i],not args.quick)
            rows.append(result)
    if not args.quick:
        report={'count':len(rows),'seconds':round(sum(e['seconds'] for e in eps[args.first-1:]),2),
                'cues':sum(r['cues'] for r in rows),'frames':sum(r['frames'] for r in rows),
                'bytes':sum(r['bytes'] for r in rows),'lufs_range':[min(r['lufs'] for r in rows),max(r['lufs'] for r in rows)],
                'max_peak':max(r['peak'] for r in rows)}
        print(report)
        (BUILD/f'verified-{args.first}-{args.last}.json').write_text(json.dumps(dict(report,episodes=rows),indent=2),encoding='utf8')
    else:print('Manifest and subtitles verified:',len(rows))


if __name__=='__main__':main()
