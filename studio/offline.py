"""Build a local, double-click player, chaptered movie and UTF-8 playlist."""
from pathlib import Path
import argparse,base64,json,subprocess,os
from story import ROOT,VIDEO,BUILD,WEB
from library_sources import write


def viewer(episodes):
    """Keep the HTTP and double-click players on exactly the same staged media."""
    header, local = ['#EXTM3U'], []
    web_header = ['#EXTM3U']
    for ep in episodes:
        row=dict(ep)
        for field in ('video','poster','vtt'):
            media = ep.get('localVideo', ep[field]) if field == 'video' else ep[field]
            p=(WEB/media).resolve()
            if not p.is_relative_to(WEB.resolve()) or not p.is_file():
                raise ValueError(f"Missing local {field} for {ep['id']}")
            row[field]='docs/'+media
        info=f"#EXTINF:{ep['seconds']},Tập {ep['n']:02d} – {ep['title']}"
        header.extend([info,'../'+row['video']])
        web_header.extend([info,Path(ep.get('localVideo',ep['video'])).relative_to('media').as_posix()])
        local.append(row)
    write(VIDEO/'HEM-HAY-CUOI.m3u8','\n'.join(header)+'\n')
    write(WEB/'media/HEM-HAY-CUOI.m3u8','\n'.join(web_header)+'\n')
    doc=(WEB/'index.html').read_text(encoding='utf8')
    # File URLs cannot load web fonts with Chrome's normal CORS restrictions.
    # Embed the matching stylesheet and font so a double click needs no server.
    font=base64.b64encode((WEB/'fonts/round.woff2').read_bytes()).decode('ascii')
    css=(WEB/'style.css').read_text(encoding='utf8')
    css=css.replace("url('fonts/round.woff2')","url('data:font/woff2;base64,"+font+"')")
    doc=doc.replace('<link rel="preload" href="fonts/round.woff2" as="font" type="font/woff2" crossorigin>','')
    doc=doc.replace('<link rel="stylesheet" href="style.css">','<style>'+css+'</style>')
    doc=doc.replace('<link rel="stylesheet" href="style.css?v=400">','<style>'+css+'</style>')
    doc=doc.replace('href="assets/','href="docs/assets/').replace('src="assets/','src="docs/assets/').replace('poster="assets/','poster="docs/assets/')
    doc=doc.replace('href="media/','href="docs/media/').replace('content="assets/','content="docs/assets/')
    doc=doc.replace('href="HEM-HAY-CUOI.m3u8"','href="video/HEM-HAY-CUOI.m3u8"')
    records=json.dumps(local,ensure_ascii=False,indent=2).replace('<','\\u003c')
    doc=doc.replace('<script src="player.js" defer></script>','<script>window.embeddedEpisodes='+records+';</script>\n  <script src="docs/player.js" defer></script>')
    doc=doc.replace('<script src="player.js?v=400" defer></script>','<script>window.embeddedEpisodes='+records+';</script>\n  <script src="docs/player.js?v=400" defer></script>')
    if 'window.embeddedEpisodes=' not in doc:
        raise ValueError('Missing player script')
    write(ROOT/'XEM-PHIM.html',doc)


def combine(eps):
    if any(ep.get('id','').startswith('EP') for ep in eps):
        raise ValueError('The original chapter exporter requires a single 24 fps landscape series and its matching masters.')
    entries=[]
    metadata=[';FFMETADATA1','title=Hẻm Hay Cười • Trọn bộ','artist=Hẻm Hay Cười']
    start=0
    for ep in eps:
        src=VIDEO/ep['video'].split('/')[-1]
        assert src.is_file()
        count=round(ep['seconds']*24)
        entries.extend(["file '"+src.as_posix()+"'",f'duration {count/24:.9f}'])
        metadata.extend(['[CHAPTER]','TIMEBASE=1/24',f'START={start}',f'END={start+count}',f"title=Tập {ep['n']:02d} · {ep['title']}"])
        start+=count
    (BUILD/'concat.txt').write_text('\n'.join(entries)+'\n',encoding='utf8')
    (BUILD/'chapters.txt').write_text('\n'.join(metadata)+'\n',encoding='utf8')
    # Use only the encoded picture streams. Mix the untouched stereo PCM in
    # order, avoiding one extra AAC priming delay for every episode boundary.
    wavlist=[]
    for ep in eps:
        folder=BUILD if ep['n']==1 else BUILD/f"ep{ep['n']:02d}"
        wavlist.append("file '"+(folder/'mix.wav').as_posix()+"'")
    (BUILD/'wavlist.txt').write_text('\n'.join(wavlist)+'\n',encoding='utf8')
    out=BUILD/'full.pending.mp4'
    cmd=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(BUILD/'concat.txt'),
        '-f','concat','-safe','0','-i',str(BUILD/'wavlist.txt'),'-f','ffmetadata','-i',str(BUILD/'chapters.txt'),
        '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac',
        '-ar','48000','-b:a','192k','-af','volume=1dB','-metadata:s:a:0','language=vie',
        '-movflags','+faststart','-avoid_negative_ts','disabled',str(out)]
    subprocess.run(cmd,check=True)
    result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,nb_frames,duration,start_time:chapter=id,start_time,end_time','-of','json',str(out)]))
    assert len(result['chapters'])==len(eps)
    v,a=result['streams'][:2]
    assert int(v['nb_frames'])==start,(v,start)
    assert abs(float(v['duration'])-float(a['duration']))<.09,(v,a)
    print('Full version:',len(eps),'chapters',result['streams'])
    final=ROOT/'HEM-HAY-CUOI-TRON-BO.mp4'
    os.replace(out,final)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--combine',action='store_true')
    args=parser.parse_args()
    records=json.loads((WEB/'episodes.json').read_text(encoding='utf8'))
    viewer(records)
    if args.combine:combine(records)
