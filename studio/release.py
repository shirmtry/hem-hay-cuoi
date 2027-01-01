"""Verify each encoded file before uploading, then publish a consistent, public manifest."""
import argparse, json, hashlib, sys, os, subprocess, time, pathlib
from story import ROOT, WEB, BUILD, SLUG, VIDEO, FPS
from series import season
from concurrent.futures import ThreadPoolExecutor

REPO='SHIRMTRY/hem-hay-cuoi'
HOST=f'https://huggingface.co/datasets/{REPO}/resolve/main/'
SITE='https://shirmtry.github.io/hem-hay-cuoi/'
DATA=WEB/'episodes.json'


def validate(mp4,expected):
    result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(mp4)]))['streams']
    v,a=result
    assert (v['codec_name'],v['pix_fmt'],v['width'],v['height'],v['avg_frame_rate'])==('h264','yuv420p',1920,1080,'24/1')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',2)
    assert int(v['nb_frames'])==expected and abs(float(a['duration'])-expected/FPS)<.049
    assert mp4.stat().st_size>100000
    digest=hashlib.sha256()
    with mp4.open('rb') as f:
        first=f.read(524288)
        assert b'moov' in first and b'ftyp' in first
        digest.update(first)
        while data:=f.read(1048576):digest.update(data)
    return digest.hexdigest()


def verify_remote(ep):
    import requests
    url=ep['video']
    for retry in range(6):
        try:
            with requests.get(url,headers={'Range':'bytes=0-255','Origin':SITE.rstrip('/')},stream=True,timeout=30) as r:
                assert r.status_code==206,r.status_code
                assert r.headers['content-range'].endswith('/'+str(ep['bytes'])),r.headers['content-range']
                assert r.headers.get('Content-Type','').startswith('video/mp4')
                assert b'ftyp' in next(r.iter_content(64))
                return True
        except Exception as exc:
            if retry==5:raise
            time.sleep(3+retry*4)


def metadata(hi):
    titles=season()
    descriptions={int(k):v for k,v in [s.split('\t',1) for s in (ROOT/'scripts'/'synopses.tsv').read_text(encoding='utf-8').splitlines()]}
    episodes=[]
    for n in range(1,hi+1):
        e=titles.get(n)
        slug=SLUG if n==1 else e.slug
        media=VIDEO/(slug+'.mp4')
        if not media.exists():break
        title='Mật khẩu Wi-Fi' if n==1 else e.title
        poster='assets/poster.webp' if n==1 else 'assets/'+e.poster.name
        sub='assets/'+slug+'.vtt'
        assert (WEB/poster).exists() and (WEB/sub).exists()
        timeline=json.loads(((e.folder if e else BUILD)/'timeline.json').read_text(encoding='utf-8'))
        sha=validate(media,timeline['frames'])
        episodes.append(dict(n=n,title=title,description=descriptions[n],seconds=round(timeline['frames']/FPS,3),
              poster=poster,vtt=sub,video=HOST+'videos/'+media.name,bytes=media.stat().st_size,sha256=sha))
    return episodes


def push(episodes):
    if any(ep.get('id') for ep in episodes) or any(ep.get('id') for ep in json.loads(DATA.read_text(encoding='utf-8'))):
        raise RuntimeError('This uploader is for the original online series only. The local library is excluded.')
    from huggingface_hub import HfApi, CommitOperationAdd
    api=HfApi()
    assert api.whoami()['name'].lower()==REPO.split('/')[0].lower()
    info=api.dataset_info(REPO,files_metadata=True)
    assert not info.private
    existing={p.rfilename:p for p in info.siblings}
    operations=[]
    total=0
    rows=[]
    for entry in episodes:
        n=entry['n']
        total+=entry['seconds']
        fname=entry['video'].split('/')[-1]
        path='videos/'+fname
        if path not in existing or existing[path].size!=entry['bytes'] or (existing[path].lfs and existing[path].lfs.sha256!=entry['sha256']):
            operations.append(CommitOperationAdd(path_in_repo=path,path_or_fileobj=str(VIDEO/fname)))
        for webfile,target in [(entry['vtt'],'subtitles/'),(entry['poster'],'covers/')]:
            p=WEB/webfile
            dest=target+p.name
            if dest not in existing or existing[dest].size!=p.stat().st_size:
                operations.append(CommitOperationAdd(path_in_repo=dest,path_or_fileobj=str(p)))
        rows.append(f"| {n:02d} | [{entry['title']}]({SITE}#tap-{n:02d}) | {round(entry['seconds'])} giây | [MP4]({entry['video']}) |")
    header=f'''---
language:
- vi
tags:
- animation
- vietnamese
- comedy
- video
pretty_name: Hẻm Hay Cười
---

# Hẻm Hay Cười

[**Xem liên tục trên GitHub Pages**]({SITE}) · [Mã dựng phim](https://github.com/shirmtry/hem-hay-cuoi) · [Danh mục JSON](episodes.json)

{len(episodes)} tập phim hài hoạt hình ngắn với mèo Mít và cô Mơ. Tổng thời lượng {int(total//60)} phút {round(total%60)} giây.

Video H.264 1920 × 1080, 24 khung hình/giây. Tiếng Việt AAC stereo, giọng đọc tổng hợp. Nhạc và hiệu ứng được tổng hợp bằng mã. Phụ đề tiếng Việt có trong hình và trong các tệp WebVTT tại thư mục [subtitles](tree/main/subtitles). Thư mục [covers](tree/main/covers) chứa ảnh bìa. Trong danh mục JSON, đường dẫn MP4 là địa chỉ tuyệt đối. Các trường poster và vtt trỏ tới tài nguyên tương đối của trang GitHub Pages.

| Tập | Tên phim | Thời lượng | Video |
| --- | --- | ---: | --- |
'''
    payload=(json.dumps(episodes,ensure_ascii=False,indent=2)+'\n').encode()
    operations.append(CommitOperationAdd(path_in_repo='README.md',path_or_fileobj=(header+'\n'.join(rows)+'\n').encode()))
    operations.append(CommitOperationAdd(path_in_repo='episodes.json',path_or_fileobj=payload))
    print('Publishing',len(episodes),'episodes,',len(operations),'changes',flush=True)
    for retry in range(4):
        try:
            print(api.create_commit(repo_id=REPO,repo_type='dataset',operations=operations,num_threads=3,
                                  commit_message=f'Hẻm Hay Cười · Danh sách đến tập {len(episodes):02d}'),flush=True)
            break
        except Exception:
            if retry==3:raise
            time.sleep(8+retry*12)
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(verify_remote,episodes))
    staging=BUILD/'manifest.tmp'
    staging.write_bytes(payload)
    os.replace(staging,DATA)
    print('Verified public MP4 files:',len(episodes),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('last',type=int)
    parser.add_argument('--publish',action='store_true')
    args=parser.parse_args()
    batch=metadata(args.last)
    if not batch:raise RuntimeError('No videos')
    print('Verified local MP4 files:',len(batch),flush=True)
    if args.publish:
        assert len(batch)>=len(json.loads(DATA.read_text(encoding='utf-8')))
        push(batch)
