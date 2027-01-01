"""Scan the complete website over local HTTP. Pin every response to a successfully decoded file."""
import collections
import hashlib
import http.client
import io
import json
import threading
import time
from contextlib import contextmanager
from pathlib import Path

from PIL import Image

from library_proofs import captions, unique
from library_sources import ROOT, WEB, WORK, check, digest, now, read, save_csv, write
from reconcile_library import EVIDENCE
from serve_library import LibraryServer


@contextmanager
def local_server():
    server = LibraryServer(quiet=True)
    with server:
        thread = threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


def inventory():
    continuing = EVIDENCE/'mit-mo200/catalog-state.json'
    if continuing.exists():
        state = read(continuing)
        if state['catalog_sha256']==digest(WEB/'episodes.json'):
            return state,continuing.parent
    return read(EVIDENCE/'reconciliation.json'),EVIDENCE


def catalog_check():
    summary,proof_root = inventory()
    entries = read(WEB/'episodes.json')
    evidence = [json.loads(s) for s in (proof_root/'source-qa.jsonl').read_text('utf8').splitlines()]
    check(len(entries)==len(evidence)==summary['verified_unique']>=summary['target'], 'Unexpected catalog count')
    if proof_root!=EVIDENCE:
        check(len(entries)==200 and all(ep['id']==f'HHC{ep["n"]:02}' and ep['series']=='Hẻm Hay Cười' for ep in entries),'Need 200 Mít and Mơ episodes')
        check(digest(proof_root/'source-qa.jsonl')==summary['source_qa_sha256'],'Production evidence drift')
    else:
        check(digest(WEB/'episodes.json')==read(WORK/'stage-progress.json')['catalog_sha256'],'Catalog drift')
    for key in ['id','n','title','sha256','video','poster','vtt']:
        unique(entries,key)
    local_doc = (ROOT/'XEM-PHIM.html').read_text('utf8')
    offline,_ = json.JSONDecoder().raw_decode(local_doc.split('window.embeddedEpisodes=')[1])
    check(len(offline)==len(entries),'Double-click player count')
    original = read(EVIDENCE/'original-51.json')
    for n,(ep,row,local) in enumerate(zip(entries,evidence,offline),1):
        check(ep['id']==row['key'] and n==ep['n']==row['n'], 'ID order')
        for prop in ['title','series','description','seconds','width','height','bytes','sha256']:
            check(row[prop]==ep[prop],f'{prop} changed at {n}')
        if n<=len(original):
            check(all(original[n-1][k]==ep[k] for k in ('n','title','description','seconds','bytes','sha256')), f'Original {n}')
        check(ep['posterSha256']==row['poster_sha256'] and row['technical_qa']==row['additional_qa']=='PASS','QA')
        check(local=={**ep,**{k:'docs/'+ep[k] for k in ('poster','video','vtt')}}, 'Offline media mapping')
        for field in ['video','poster','vtt']:
            path = (WEB/ep[field]).resolve()
            check(path.is_relative_to(WEB.resolve()) and path.is_file() and path.stat().st_size>0, f'Missing {field} {n}')
        check((WEB/ep['video']).stat().st_size==row['bytes'], 'Media byte length')
        if proof_root!=EVIDENCE and n>51:
            from produce200 import source_signature
            from series import season
            episode = season()[n]
            check(row['source_signature']==source_signature(episode),'Authored script changed')
            check(digest(Path(row['timing']))==row['timing_sha256'],'Dialogue timeline changed')
    for playlist in [ROOT/'video/HEM-HAY-CUOI.m3u8', WEB/'media/HEM-HAY-CUOI.m3u8']:
        links = [s for s in playlist.read_text('utf8').splitlines() if s and not s.startswith('#')]
        check(len(links)==len(entries) and all((playlist.parent/f).resolve()==(WEB/ep['video']).resolve()
              for f,ep in zip(links,entries)), 'Playlist coverage')
    return list(zip(entries,evidence))


def request(conn, path, kind, *, method='GET', span=None):
    conn.request(method,'/'+path,headers={'Range':'bytes='+span} if span else {})
    response = conn.getresponse()
    check(response.status==(206 if span else 200), f'{path}: HTTP {response.status}')
    check(response.getheader('Content-Type','').split(';')[0]==kind,f'Media type {path}')
    check(response.getheader('Accept-Ranges')=='bytes','Range header')
    return response


def http_episode(conn, ep, row):
    key = ep['id']
    receipt = Path(row['decode_evidence'])
    check(digest(receipt)==row['decode_evidence_sha256'],'Modified decode proof')
    metadata = read(receipt)
    check(metadata['sha256']==ep['sha256'] and metadata['frames_decoded']==row['frames'] and
          metadata['audio_samples']==row['audio_samples'] and metadata['exit_code']==0,'Decode proof mismatch')
    size = ep['bytes']
    head = request(conn,ep['video'],'video/mp4',method='HEAD')
    check(int(head.getheader('Content-Length'))==size and head.read()==b'', 'HEAD mismatch')
    response = request(conn,ep['video'],'video/mp4',span='0-')
    check(response.getheader('Content-Range')==f'bytes 0-{size-1}/{size}', 'Full range')
    h = hashlib.sha256()
    total = 0
    while data:=response.read(1024*1024):
        if not total:
            check(b'ftyp' in data[:64] and b'moov' in data,'MP4 header for '+key)
        h.update(data)
        total += len(data)
    check(h.hexdigest()==ep['sha256'] and total==size,'Served MP4 hash '+key)
    suffix = request(conn,ep['video'],'video/mp4',span='-257')
    check(suffix.getheader('Content-Range')==f'bytes {size-257}-{size-1}/{size}' and len(suffix.read())==257,'Suffix range')
    img_type = 'image/webp' if ep['poster'].endswith('.webp') else 'image/jpeg'
    poster = request(conn,ep['poster'],img_type).read()
    check(hashlib.sha256(poster).hexdigest()==ep['posterSha256'],'Cover hash')
    with Image.open(io.BytesIO(poster)) as im:
        im.load()
        check(im.width*ep['height']==im.height*ep['width'] and im.width>=480,'Cover aspect ratio')
        pw,ph = im.size
    vtt = request(conn,ep['vtt'],'text/vtt').read()
    check(hashlib.sha256(vtt).hexdigest()==ep['vttSha256'] and vtt.startswith(b'WEBVTT'), 'WebVTT response')
    subtitle = captions(WEB/ep['vtt'],ep['seconds'])
    check(len(subtitle)==row['cues'],'Caption count')
    if ep['id'].startswith('EP'):
        check(captions(Path(row['subtitle']),ep['seconds'])==subtitle,'SRT synchrony')
    else:
        check(ep['vttSha256']==row['subtitle_sha256'],'Original VTT')
    return dict(n=ep['n'],id=key,title=ep['title'],head=head.status,full_range=response.status,suffix=suffix.status,
                bytes=total,sha256=h.hexdigest(),video_full_decode='MATCH',poster='PASS',poster_width=pw,
                poster_height=ph,vtt_cues=len(subtitle),status='PASS',time=now())


def run():
    summary,proof_root = inventory()
    started = now()
    clock = time.monotonic()
    data = catalog_check()
    progress = WORK/'http-scan.partial.csv'
    results = []
    with local_server() as server:
        conn = http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=180)
        home = request(conn,'','text/html').read()
        check(home==(WEB/'index.html').read_bytes(),'HTML mismatch')
        served = request(conn,'episodes.json','application/json').read()
        check(served==(WEB/'episodes.json').read_bytes(),'Catalog mismatch')
        for name,kind in [('player.js','text/javascript'),('style.css','text/css'),('fonts/round.woff2','font/woff2'),
                          ('assets/mit.webp','image/webp'),('assets/mo.webp','image/webp'),
                          ('media/HEM-HAY-CUOI.m3u8','application/vnd.apple.mpegurl')]:
            check(request(conn,name,kind).read()==(WEB/name).read_bytes(), 'Wrong '+name)
        for ep,r in data:
            try:
                results.append(http_episode(conn,ep,r))
            except Exception as exc:
                results.append(dict(n=ep['n'],id=ep['id'],title=ep['title'],status='FAIL',reason=repr(exc)))
                print('Failure',ep['id'],repr(exc),flush=True)
                conn.close()
                conn = http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=180)
            if len(results)%25==0:
                save_csv(progress,results)
                print(now(),len(results),'scanned',flush=True)
        conn.close()
    save_csv(proof_root/'http-integrity.csv',results)
    counts = collections.Counter(r['status'] for r in results)
    report = dict(started=started,finished=now(),duration_s=round(time.monotonic()-clock,2),
                  entries=len(data),passed=counts['PASS'],failed=counts['FAIL'],bytes=sum(r.get('bytes',0) for r in results),
                  full_http_sha256_matches=counts['PASS'],catalog_sha256=digest(WEB/'episodes.json'),
                  double_click_parity=True,unique_ids=len({ep['id'] for ep,_ in data}),
                  target=summary['target'],series=summary.get('series','mixed'),root=str(WEB),address='127.0.0.1')
    write(proof_root/'http-integrity.json',report)
    print(report,flush=True)
    check(not counts['FAIL'],'Failed HTTP scan')


if __name__=='__main__':
    run()
