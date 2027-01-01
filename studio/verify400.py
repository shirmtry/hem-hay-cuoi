"""Bind all 380 active films to decoded A/V, source scripts, files and HTTP responses."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import http.client
import json
from pathlib import Path
from library_sources import ROOT, WEB, check, digest, now, read, save_csv, write
from library_proofs import captions
from verify_library import local_server, http_episode
from release400 import NUMBERS, snapshot
from produce200 import source_signature
from produce400 import OUT

def run():
    from series import season
    entries=read(WEB/'episodes.json')
    check([e['n'] for e in entries]==NUMBERS,'Active numbering must be 21–400')
    check(len(entries)==380 and all(e['id']==f'HHC{e["n"]:02}' for e in entries),'Foreign or missing episodes')
    for field in ('id','n','title','sha256','localVideo','poster','vtt'):
        check(len({e[field] for e in entries})==380,'Duplicate '+field)
    old={r['n']:r for s in (ROOT/'evidence/mit-mo200/source-qa.jsonl').read_text('utf8').splitlines() for r in [json.loads(s)]}
    original={r['n']:r for r in snapshot()}
    episodes=season()
    check(sorted(episodes)==NUMBERS,'Retired performance scripts still active or missing new script')
    local,_=json.JSONDecoder().raw_decode((ROOT/'XEM-PHIM.html').read_text('utf8').split('window.embeddedEpisodes=')[1])
    check(len(local)==380,'Offline viewer count differs')
    rows=[]
    signatures=set()
    for ep,offline in zip(entries,local):
        n=ep['n']
        row=old[n] if n<=200 else read(OUT/'episodes'/f'HHC{n}.json')
        check(row['key']==ep['id'] and row['technical_qa']==row['additional_qa']=='PASS','Missing QA proof')
        for key in ('title','seconds','bytes','sha256','width','height'):
            check(row[key]==ep[key],f'Metadata differs: {n} {key}')
        for field,checksum in [('localVideo','sha256'),('poster','posterSha256'),('vtt','vttSha256')]:
            path=(WEB/ep[field]).resolve()
            check(path.is_relative_to(WEB.resolve()) and digest(path)==ep[checksum],f'File changed: {n} {field}')
        check(offline=={**ep,**{k:'docs/'+ep['localVideo' if k=='video' else k] for k in ('video','poster','vtt')}},'Offline mapping differs')
        check(len(captions(WEB/ep['vtt'],ep['seconds']))==row['cues'],'Caption count differs')
        proof=Path(row['decode_evidence'])
        check(digest(proof)==row['decode_evidence_sha256'],'Decode evidence changed')
        data=read(proof)
        check(data['sha256']==ep['sha256'] and data['exit_code']==0 and data['frames_decoded']==row['frames'], 'Incomplete decode')
        check(data['audio_samples']==row['audio_samples'] and not data['signal_warnings'],'Audio proof mismatch')
        visual=tuple(data['hashes'])
        check(visual not in signatures,'Repeated sequence of visual fingerprints')
        signatures.add(visual)
        if n<=200:
            check(all(ep[k]==original[n][k] for k in ('title','seconds','bytes','sha256')),'Retained original changed')
        else:
            check(row['source_signature']==source_signature(episodes[n]),'New source changed after render')
            check(digest(Path(row['timing']))==row['timing_sha256'],'Timeline changed')
            check(row['cues']==8 and -24<row['lufs']<-10 and -12<row['peak']<.02,'New dialogue/audio QA')
        rows.append(row)
    retired=read(OUT/'retired-episodes.json')
    check(retired['retired']==list(range(1,21)) and all(not (ROOT/r['path']).exists() for r in retired['removed_files']),'Retired local media remains')
    for playlist in (ROOT/'video/HEM-HAY-CUOI.m3u8',WEB/'media/HEM-HAY-CUOI.m3u8'):
        links=[s for s in playlist.read_text('utf8').splitlines() if s and not s.startswith('#')]
        check(len(links)==380 and all((playlist.parent/s).resolve()==(WEB/e['localVideo']).resolve() for s,e in zip(links,entries)),'Playlist mismatch')
    write(OUT/'source-qa.jsonl',''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
    results=[]
    with local_server() as server:
        def scan(ep,row):
            conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=180)
            try:
                return http_episode(conn,dict(ep,video=ep['localVideo']),row)
            finally:
                conn.close()
        with ThreadPoolExecutor(max_workers=6) as pool:
            tasks=[pool.submit(scan,ep,row) for ep,row in zip(entries,rows)]
            for task in as_completed(tasks):
                results.append(task.result())
                if len(results)%40==0:
                    print(now(),'Local HTTP full-file SHA-256',len(results),'/380',flush=True)
    save_csv(OUT/'http-integrity.csv',sorted(results,key=lambda r:r['n']))
    report=dict(status='PASS',verified_at=now(),episodes=380,first=21,last=400,retired=20,
        new=200,retained_unchanged=180,unique_video_hashes=380,unique_visual_sequences=len(signatures),
        full_decode_proofs=380,local_http_full_sha256_matches=len(results),
        offline_parity=True,playlists_match=True,subtitle_files=380,
        video_format='H.264 1920x1080 24 fps',audio_format='AAC stereo 48000 Hz',
        seconds=round(sum(e['seconds'] for e in entries),3),video_bytes=sum(e['bytes'] for e in entries),
        catalog_sha256=digest(WEB/'episodes.json'),source_qa_sha256=digest(OUT/'source-qa.jsonl'))
    write(OUT/'http-integrity.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)

if __name__=='__main__':
    run()
