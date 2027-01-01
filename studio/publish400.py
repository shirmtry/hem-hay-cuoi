"""Upload verified media, atomically retire 1–20 on HF, then check public playback."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
from pathlib import Path
import time
import requests
from huggingface_hub import HfApi, CommitOperationAdd, CommitOperationDelete
from library_sources import ROOT, WEB, check, digest, now, read, write
from release400 import REPO, HOST, NUMBERS, snapshot
from produce400 import OUT, BASE

PUBLISH = BASE/'huggingface'

def file_info(path, checksum=None):
    size = path.stat().st_size
    data = None if path.suffix=='.mp4' else path.read_bytes()
    return dict(source=path,size=size,sha256=checksum or hashlib.sha256(data).hexdigest(),
        blob_id=hashlib.sha1(f'blob {size}\0'.encode()+data).hexdigest() if data is not None else None)

def matches(remote, expected):
    return bool(remote and remote.size==expected['size'] and
        (remote.lfs.sha256==expected['sha256'] if remote.lfs else remote.blob_id==expected['blob_id']))

def preupload_watch():
    api = HfApi()
    check(api.whoami()['name'].lower()=='shirmtry','Unexpected HF account')
    marker=PUBLISH/'preuploaded.json'
    uploaded = read(marker) if marker.exists() else {}
    while len(uploaded)<200:
        pending=[]
        for path in sorted((OUT/'episodes').glob('*.json')):
            row=read(path)
            if uploaded.get(str(row['n']))==row['sha256']:
                continue
            operations=[]
            for key,folder,checksum in [('path','videos','sha256'),('poster','covers','poster_sha256'),('subtitle','subtitles','subtitle_sha256')]:
                source=Path(row[key])
                operation=CommitOperationAdd(path_in_repo=folder+'/'+source.name,path_or_fileobj=str(source))
                check(operation.upload_info.sha256.hex()==row[checksum],'Changed file before preupload')
                operations.append(operation)
            pending.append((row,operations))
            if len(pending)>=8:
                break
        if pending:
            try:
                api.preupload_lfs_files(repo_id=REPO,repo_type='dataset',additions=[o for _,ops in pending for o in ops],
                    num_threads=3,free_memory=False)
                for row,_ in pending:
                    uploaded[str(row['n'])]=row['sha256']
                write(marker,uploaded)
                print(now(),'HF prepared',len(uploaded),'/200',flush=True)
            except Exception as exc:
                print(now(),'HF preupload retry',type(exc).__name__,str(exc)[:250],flush=True)
                time.sleep(15)
        else:
            time.sleep(8)

def prepare():
    entries=read(WEB/'episodes.json')
    check([e['n'] for e in entries]==NUMBERS,'Need exactly the active 380 films')
    check(len({e['sha256'] for e in entries})==380,'Duplicate videos')
    expected, online = {}, []
    for ep in entries:
        row=dict(ep)
        row.pop('localVideo',None)
        for key,source_key,folder,checksum in [('video','localVideo','videos','sha256'),('poster','poster','covers','posterSha256'),('vtt','vtt','subtitles','vttSha256')]:
            source=(WEB/ep[source_key]).resolve()
            check(source.is_relative_to(WEB.resolve()),'File outside docs')
            check(digest(source)==ep[checksum],f'Local integrity mismatch: {ep["n"]} {key}')
            target=folder+'/'+source.name
            expected[target]=file_info(source,ep[checksum])
            row[key]=HOST+target
        online.append(row)
    write(PUBLISH/'episodes.json',online)
    playlist=['#EXTM3U','#PLAYLIST:Hẻm Hay Cười — 380 tập, số 21–400']
    for e in online:
        playlist.extend([f'#EXTINF:{e["seconds"]:.3f},Tập {e["n"]} — {e["title"]}',e['video']])
    write(PUBLISH/'HEM-HAY-CUOI.m3u8','\n'.join(playlist)+'\n')
    write(PUBLISH/'checksums.sha256',''.join(f'{expected[p]["sha256"]}  {p}\n' for p in sorted(expected)))
    seconds=sum(e['seconds'] for e in entries)
    readme=f'''---
language:
- vi
tags:
- animation
- vietnamese
- comedy
- video
pretty_name: Hẻm Hay Cười
---

# Hẻm Hay Cười — 380 tập từ 21 đến 400

380 câu chuyện của Mít và cô Mơ, giữ nguyên số tập **21–400**. Đã gỡ tập **1–20** khỏi danh mục và nhánh phát hành hiện tại. Giữ 180 tập từ 21–200 và thêm 200 tập mới từ 201–400, với 1.600 lượt thoại mới.

[Xem website](https://shirmtry.github.io/hem-hay-cuoi/) · [Mã nguồn public](https://github.com/shirmtry/hem-hay-cuoi) · [Video](tree/main/videos) · [Danh mục](resolve/main/episodes.json) · [Danh sách phát](resolve/main/HEM-HAY-CUOI.m3u8) · [SHA-256](resolve/main/checksums.sha256)

Tổng thời lượng {int(seconds//60)} phút {round(seconds%60)} giây. Video H.264 1920 × 1080, 24 fps; âm thanh AAC stereo 48 kHz, hai giọng tổng hợp tiếng Việt. Nhạc và hiệu ứng gốc được tổng hợp bằng mã trong dự án. Ảnh bìa riêng ở `covers/`, phụ đề WebVTT ở `subtitles/`. Mỗi video mới được giải mã toàn bộ để kiểm tra khung hình, tiếng và phụ đề trước khi phát hành.

Các kịch bản mới được so sánh toàn văn và cụm từ với kho cũ, đồng thời rà tình huống kể chuyện. Mã SHA-256 kiểm tra tính toàn vẹn tệp; báo cáo kiểm tra nội dung và biên nhận phát hành đi kèm mã nguồn.

| Tập | Tên | Giây | Phim | Phụ đề |
| --- | --- | ---: | --- | --- |
'''
    for e in online:
        readme+=f'| {e["n"]} | {e["title"]} | {e["seconds"]:.3f} | [MP4]({e["video"]}) | [VTT]({e["vtt"]}) |\n'
    write(PUBLISH/'README.md',readme)
    for name in ['episodes.json','HEM-HAY-CUOI.m3u8','checksums.sha256','README.md']:
        expected[name]=file_info(PUBLISH/name)
    return entries,expected

def verify_range(ep, revision):
    path='videos/'+Path(ep['localVideo']).name
    url=HOST.replace('/main/','/'+revision+'/')+path
    for attempt in range(5):
        try:
            with requests.get(url,headers={'Range':'bytes=0-255'},stream=True,timeout=(20,60)) as response:
                check(response.status_code==206,f'HTTP {response.status_code}: {path}')
                check(response.headers.get('Content-Range','').endswith('/'+str(ep['bytes'])),'Remote file size')
                check(response.headers.get('Content-Type','').startswith('video/mp4'),'Remote MIME type')
                check(b'ftyp' in response.raw.read(64),'Invalid public MP4')
                return dict(n=ep['n'],status=206,bytes=ep['bytes'])
        except Exception:
            if attempt==4:
                raise
            time.sleep(2+attempt*2)

def publish(verify_only=False):
    entries, expected=prepare()
    api=HfApi()
    check(api.whoami()['name'].lower()=='shirmtry','Unexpected HF account')
    info=api.dataset_info(REPO,files_metadata=True)
    check(not info.private,'HF repo must remain public')
    remote={f.rfilename:f for f in info.siblings}
    retired=[]
    for ep in snapshot()[:20]:
        for key,folder in [('video','videos'),('poster','covers'),('vtt','subtitles')]:
            target=folder+'/'+Path(ep[key]).name
            if target in remote:
                retired.append(target)
    changed=[p for p in expected if not matches(remote.get(p),expected[p])]
    check(verify_only or all(matches(remote.get('videos/'+Path(e['localVideo']).name),expected['videos/'+Path(e['localVideo']).name]) for e in entries if e['n']<=200),'Retained original video differs')
    plan=dict(at=now(),parent_revision=info.sha,changed_files=changed,deleted_files=retired,
        upload_bytes=sum(expected[p]['size'] for p in changed),target_videos=380)
    write(PUBLISH/'plan.json',plan)
    print('HF plan:',len(changed),'add/updates;',len(retired),'retirements',flush=True)
    revision=info.sha
    if verify_only:
        check(not changed and not retired,'HF differs from intended release')
    elif changed or retired:
        additions=[CommitOperationAdd(path_in_repo=p,path_or_fileobj=str(expected[p]['source'])) for p in changed]
        for start in range(0,len(additions),24):
            api.preupload_lfs_files(repo_id=REPO,repo_type='dataset',additions=additions[start:start+24],num_threads=3,free_memory=False)
            print(now(),'HF objects ready',min(start+24,len(additions)),'/',len(additions),flush=True)
        check(api.dataset_info(REPO).sha==info.sha,'HF branch changed; compare again before committing')
        commit=api.create_commit(repo_id=REPO,repo_type='dataset',operations=additions+[CommitOperationDelete(path_in_repo=p) for p in retired],
            parent_commit=info.sha,commit_message='Publish episodes 201–400 and retire 1–20: 380 unique films',
            commit_description='Keep episode numbers 21–400, preserve 180 existing videos byte for byte, add 200 verified 1080p films, update covers, captions, catalog, playlist and SHA-256.',num_threads=3)
        revision=commit.oid
        write(OUT/'huggingface-upload.json',dict(status='COMMITTED',revision=revision,previous_revision=info.sha,at=now()))
        print('HF COMMITTED',revision,flush=True)
    final=api.dataset_info(REPO,revision=revision,files_metadata=True)
    files={f.rfilename:f for f in final.siblings}
    check(all(matches(files.get(p),expected[p]) for p in expected),'HF file hash mismatch')
    videos={p for p in files if p.startswith('videos/') and p.endswith('.mp4')}
    check(videos=={p for p in expected if p.startswith('videos/')},'HF video inventory differs')
    old_paths={folder+'/'+Path(ep[key]).name for ep in snapshot()[:20] for key,folder in [('video','videos'),('poster','covers'),('vtt','subtitles')]}
    check(not old_paths.intersection(files),'Retired media still in main')
    response=requests.get(HOST.replace('/main/','/'+revision+'/')+'episodes.json',timeout=60)
    response.raise_for_status()
    check(response.content==(PUBLISH/'episodes.json').read_bytes(),'Public HF catalog mismatch')
    checks=[]
    with ThreadPoolExecutor(max_workers=6) as pool:
        for task in as_completed([pool.submit(verify_range,ep,revision) for ep in entries]):
            checks.append(task.result())
            if len(checks)%40==0:
                print(now(),'HF public ranges',len(checks),'/380',flush=True)
    receipt=dict(status='PASS',verified_at=now(),repo_id=REPO,public=True,revision=revision,
        episodes=380,first=21,last=400,new_episodes=200,retired_episodes=list(range(1,21)),
        unchanged_retained_videos=180,verified_files=len(expected),video_sha256_matches=380,public_range_passed=len(checks),
        local_catalog_sha256=digest(WEB/'episodes.json'),published_catalog_sha256=digest(PUBLISH/'episodes.json'),
        checks=sorted(checks,key=lambda x:x['n']))
    write(OUT/'huggingface-upload.json',receipt)
    print('HF VERIFIED: 380 public videos; 1–20 removed',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preupload-watch',action='store_true')
    parser.add_argument('--verify-only',action='store_true')
    args=parser.parse_args()
    preupload_watch() if args.preupload_watch else publish(args.verify_only)
