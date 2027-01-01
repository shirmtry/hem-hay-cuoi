"""Stage independent local copies and atomically switch the site to the verified catalog."""
import argparse
import hashlib
import re
import shutil
import time
from pathlib import Path
from uuid import uuid4

from library_sources import WEB, WORK, check, digest, now, read, save_csv, write
from library_proofs import HHC_TITLE, captions
from reconcile_library import EVIDENCE

MEDIA = WEB / 'media'


def local_copy(src, dest, expected):
    # Never hard-link a delivery to a writable website file. Existing copies must still match.
    if dest.exists():
        check(not dest.is_symlink() and digest(dest)==expected, 'Unexpected file at '+str(dest))
        return
    dest.parent.mkdir(parents=True,exist_ok=True)
    check(dest.parent.resolve().is_relative_to(WEB.resolve()), 'Unexpected media location')
    tmp = dest.with_name('.'+dest.name+'.'+uuid4().hex+'.part')
    h = hashlib.sha256()
    with tmp.open('xb') as out, src.open('rb') as source:
        while block := source.read(1024*1024):
            out.write(block)
            h.update(block)
    check(h.hexdigest()==expected,'Source hash changed '+str(src))
    tmp.rename(dest)


def converted_vtt(srt):
    text = srt.read_text('utf-8-sig').strip()
    # Keep cue IDs, Vietnamese punctuation and line breaks. Convert timestamp commas only.
    stamp = r'(\d\d:\d\d:\d\d),(\d{3})'
    text = re.sub('^'+stamp+' --> '+stamp+'$', r'\1.\2 --> \3.\4', text, flags=re.M)
    return ('WEBVTT\n\n'+text+'\n\n').encode('utf8')


def trusted_rows():
    summary = read(EVIDENCE/'reconciliation.json')
    check(digest(WORK/'verified.json')==summary['verified_index_sha256'],'Reconciliation changed')
    rows = read(WORK/'verified.json')
    check(summary['verified_unique']==len(rows) and all(r['technical_qa']==r['additional_qa']=='PASS' and
          r['hash_verification']=='MATCH' and r['n']==i for i,r in enumerate(rows,1)), 'Verification incomplete')
    return rows


def stage():
    rows = trusted_rows()
    check(shutil.disk_usage(WEB).free > sum(r['bytes'] for r in rows)+2**30,'Insufficient free space')
    start = time.monotonic()
    plan = []
    for r in rows:
        key = r['key']
        src, cover, sub = (Path(r[k]) for k in ('path','poster','subtitle'))
        movie = MEDIA / 'videos' / src.name
        local_copy(src,movie,r['sha256'])
        check(movie.stat().st_size==r['bytes'],f'Copy size {key}')
        if r['series']==HHC_TITLE:
            thumb = WEB/'assets'/cover.name
            if digest(thumb)!=r['poster_sha256']:
                thumb = MEDIA/'covers'/cover.name
                local_copy(cover,thumb,r['poster_sha256'])
            vtt = sub
            check(digest(vtt)==r['subtitle_sha256'],'Original WebVTT changed')
        else:
            thumb = MEDIA/'covers'/cover.name
            local_copy(cover,thumb,r['poster_sha256'])
            vtt = MEDIA/'subtitles'/(sub.stem+'.vtt')
            check(digest(sub)==r['subtitle_sha256'],'Subtitle changed')
            payload = converted_vtt(sub)
            if vtt.exists():
                check(vtt.read_bytes()==payload,'Unexpected local VTT')
            else:
                write(vtt,payload)
            check(captions(sub,r['seconds'])==captions(vtt,r['seconds']), 'SRT/VTT content changed')
        row = dict(n=r['n'],id=key,series=r['series'],title=r['title'],description=r['description'],
                   seconds=r['seconds'],width=r['width'],height=r['height'],
                   poster=thumb.relative_to(WEB).as_posix(),vtt=vtt.relative_to(WEB).as_posix(),
                   video=movie.relative_to(WEB).as_posix(),bytes=r['bytes'],sha256=r['sha256'],
                   posterSha256=r['poster_sha256'],vttSha256=digest(vtt))
        plan.append(row)
        if len(plan)%25==0:
            print(now(),len(plan),'staged',flush=True)
            write(WORK/'stage-progress.json',dict(through=key,staged=len(plan),total=len(rows)))
    write(WORK/'staged.json',plan)
    write(WORK/'stage-progress.json',dict(through=plan[-1]['id'],staged=len(plan),total=len(rows),
          seconds=round(time.monotonic()-start,2),catalog_sha256=digest(WORK/'staged.json')))
    print(now(),len(plan),'staged locally')


def activate():
    from offline import viewer
    plan = read(WORK/'staged.json')
    rows = trusted_rows()
    check(len(plan)==len(rows) and digest(WORK/'staged.json')==read(WORK/'stage-progress.json')['catalog_sha256'],'Stage incomplete')
    for ep,r in zip(plan,rows):
        check(ep['n']==r['n'] and ep['id']==r['key'] and ep['sha256']==r['sha256'] and ep['title']==r['title'], 'Staging drift')
        for k in ('video','poster','vtt'):
            path = (WEB/ep[k]).resolve()
            check(path.is_relative_to(WEB.resolve()) and path.is_file() and path.stat().st_size>0, f'{k} missing for '+r['key'])
    existing = read(WEB/'episodes.json')
    check(existing==read(EVIDENCE/'original-51.json') or existing==plan, 'Website catalog changed. Reconcile before replacing.')
    viewer(plan)
    write(WEB/'episodes.json',(WORK/'staged.json').read_bytes())
    save_csv(EVIDENCE/'site-catalog.csv',plan)
    write(EVIDENCE/'site-media.sha256',''.join(e[k]+'  docs/'+e[name]+'\n' for e in plan
          for k,name in [('sha256','video'),('posterSha256','poster'),('vttSha256','vtt')]))
    print('Local catalog activated',len(plan),digest(WEB/'episodes.json'))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['stage','activate'])
    if parser.parse_args().action=='stage':
        stage()
    else:
        activate()
