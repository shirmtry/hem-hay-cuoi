"""Resume original Mít and Mơ production until 200 verified episodes exist."""
import argparse, asyncio, contextlib, hashlib, json, sys, traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from library_sources import ROOT, WEB, WORK, check, digest, now, read, save_csv, write

OUT = ROOT/'evidence/mit-mo200'
BASE = ROOT/'build/mit-mo200'
TARGET = 200
PROFILE = 'mitmo200-gpu-props-v1'
REDRAW = {52,53,57,59,65,72}


def source_signature(e):
    return hashlib.sha256(json.dumps([e.n,e.title,e.place,e.prop,e.reveal,e.tag,
        [tuple(ln) for ln in e.lines],e.cues],ensure_ascii=False).encode('utf8')).hexdigest()


def finish(n):
    from series import season
    from soundtrack import mix_episode
    from shorts import render
    from library_decode import decode_verified, poster_score, DECODE
    from library_proofs import captions, HHC_TITLE
    from build_library import local_copy
    e = season()[n]
    dest = OUT/'episodes'/f'HHC{n:02}.json'
    signature = source_signature(e)
    if dest.exists():
        old = read(dest)
        check(old['source_signature']==signature, f'Script changed after production: {n}')
        check(digest(Path(old['path']))==old['sha256'], f'Render changed: {n}')
        if n not in REDRAW or old.get('render_profile')==PROFILE:return old
        write(BASE/'previous-renders'/dest.name,old)
    log_path = BASE/'logs'/f'ep{n:03}.log'
    log_path.parent.mkdir(parents=True,exist_ok=True)
    with log_path.open('a',encoding='utf8',buffering=1) as log, contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
        print(now(),'START',n,e.title,flush=True)
        mix_episode(e)
        render(e,threads=2,gpu=True,force=e.video.exists())
        timeline = read(e.folder/'timeline.json')
        frames = timeline['frames']
        sha = digest(e.video)
        data = decode_verified(e.video,sha,False,frames,28)
        check(-24<data['integrated_lufs']<-10 and -12<data['true_peak_dbtp']<.02,'Audio levels')
        check(not data['signal_warnings'],data['signal_warnings'])
        cover_error = poster_score(data,e.poster)
        check(cover_error<14,'Poster does not match intro')
        subtitle = WEB/'assets'/(e.slug+'.vtt')
        subs = captions(subtitle,frames/24)
        check(len(subs)==len(e.lines)==len(timeline['lines']),'Dialogue/caption count')
        for cue,line in zip(subs,e.lines):
            span = timeline['lines'][line.key]
            check(line.words in cue[2] and span['actor']==line.actor and span['words']==line.words,'Dialogue mismatch')
        descriptions = {int(k):v for k,v in (s.split('\t',1) for s in (ROOT/'scripts/synopses.tsv').read_text('utf8').splitlines())}
        row = dict(n=n,key=f'HHC{n:02}',series=HHC_TITLE,title=e.title,description=descriptions[n],
            path=str(e.video),bytes=e.video.stat().st_size,sha256=sha,seconds=round(frames/24,3),frames=frames,
            width=1920,height=1080,poster=str(e.poster),poster_sha256=digest(e.poster),
            subtitle=str(subtitle),subtitle_sha256=digest(subtitle),cues=len(subs),
            timing=str(e.folder/'timeline.json'),timing_sha256=digest(e.folder/'timeline.json'),
            source_signature=signature,render_profile=PROFILE,technical_qa='PASS',additional_qa='PASS',hash_verification='MATCH',
            audio_samples=data['audio_samples'],video_hashes=data['hashes'],
            decode_evidence=str(DECODE/(sha+'.json')),decode_evidence_sha256=digest(DECODE/(sha+'.json')),
            lufs=data['integrated_lufs'],peak=data['true_peak_dbtp'],poster_error=cover_error,
            voice='vi-VN-NamMinhNeural / vi-VN-HoaiMyNeural',score='studio/soundtrack.py',completed=now())
        delivery=WEB/'media/videos'/e.video.name
        if delivery.exists() and digest(delivery)!=sha:
            # An existing delivery of this authored episode is replaced only after its new master passes all checks.
            write(delivery,e.video.read_bytes())
        local_copy(e.video,delivery,sha)
        write(dest,row)
        print(now(),'VERIFIED',n,e.title,flush=True)
        return row


def snapshot():
    BASE.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    if not (BASE/'previous-catalog.json').exists():
        current = read(WEB/'episodes.json')
        check(sum(ep.get('id','').startswith('HHC') for ep in current)==51,'Expected original 51 Mít and Mơ episodes')
        write(BASE/'previous-catalog.json',current)
        write(ROOT/'XEM-KHO-395-TAP.html',(ROOT/'XEM-PHIM.html').read_bytes())
        write(OUT/'previous-collection.json',current)
    return read(BASE/'previous-catalog.json')


def activate(previous,receipts):
    from offline import viewer
    entries = [ep for ep in previous if ep['id'].startswith('HHC')]
    evidence = [r for r in read(WORK/'verified.json') if r['key'].startswith('HHC')]
    for n in range(52,TARGET+1):
        if n not in receipts:break
        r = receipts[n]
        entries.append(dict(n=n,id=r['key'],series=r['series'],title=r['title'],description=r['description'],
            seconds=r['seconds'],width=r['width'],height=r['height'],
            poster=Path(r['poster']).relative_to(WEB).as_posix(),vtt=Path(r['subtitle']).relative_to(WEB).as_posix(),
            video='media/videos/'+Path(r['path']).name,bytes=r['bytes'],sha256=r['sha256'],
            posterSha256=r['poster_sha256'],vttSha256=r['subtitle_sha256']))
        evidence.append(r)
    check(all(ep['n']==i for i,ep in enumerate(entries,1)),'Episode order')
    for field in ['title','id','sha256']:
        check(len({ep[field] for ep in entries})==len(entries),'Duplicate '+field)
    viewer(entries)
    write(WEB/'episodes.json',entries)
    write(OUT/'source-qa.jsonl',''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in evidence))
    save_csv(OUT/'catalog.csv',entries)
    write(OUT/'catalog-state.json',dict(updated=now(),target=TARGET,series='Hẻm Hay Cười',original=51,new=len(entries)-51,
        verified_unique=len(entries),catalog_sha256=digest(WEB/'episodes.json'),
        source_qa_sha256=digest(OUT/'source-qa.jsonl'),status='COMPLETE' if len(entries)==TARGET else 'IN_PROGRESS'))
    return len(entries)


async def run(workers):
    from series import season
    from voices import synthesize, take_path
    previous = snapshot()
    receipts = {r['n']:r for p in (OUT/'episodes').glob('*.json') for r in [read(p)]
        if r['n'] not in REDRAW or r.get('render_profile')==PROFILE}
    through = activate(previous,receipts)
    print(now(),'Mít & Mơ',through,'/',TARGET,flush=True)
    errors, tasks, attempts = {}, {}, {}
    voice_sem = asyncio.Semaphore(4)
    episode_sem = asyncio.Semaphore(workers+3)
    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        async def produce(n):
            nonlocal through
            try:
                async with episode_sem:
                    e = season()[n]
                    e.folder.mkdir(parents=True,exist_ok=True)
                    (ROOT/'build/voices').mkdir(parents=True,exist_ok=True)
                    for attempt in range(3):
                        missing = [ln for ln in e.lines if not take_path(ln).exists()]
                        if not missing:break
                        results = await asyncio.gather(*(synthesize(ln,voice_sem) for ln in missing),return_exceptions=True)
                        if all(not isinstance(v,BaseException) for v in results):break
                    check(all(take_path(ln).is_file() for ln in e.lines),f'Voice takes missing {n}')
                    print(now(),'VOICED',n,e.title,flush=True)
                    r = await loop.run_in_executor(pool,finish,n)
                    receipts[n] = r
                    errors.pop(n,None)
                    through = activate(previous,receipts)
                    print(now(),'DONE',n,e.title,'| available',through,'| rendered',len(receipts)+51,flush=True)
                    write(BASE/'progress.json',dict(at=now(),available=through,rendered=len(receipts)+51,target=TARGET,
                        errors=errors,active=[k for k,v in tasks.items() if not v.done()]))
            except Exception as exc:
                errors[n] = repr(exc)
                print(now(),'ERROR',n,repr(exc),flush=True)
                traceback.print_exc()
        while len(receipts)<149:
            available = season()
            for n in range(52,TARGET+1):
                if n not in available or n in receipts or (n in tasks and not tasks[n].done()):continue
                if attempts.get(n,0)>=3:continue
                attempts[n] = attempts.get(n,0)+1
                tasks[n] = asyncio.create_task(produce(n))
            if not any(not v.done() for v in tasks.values()) and len(available)>=199:break
            await asyncio.sleep(3)
        await asyncio.gather(*tasks.values())
    through = activate(previous,receipts)
    check(through==TARGET and len(receipts)==149,dict(available=through,completed=len(receipts),errors=errors))
    write(OUT/'production.json',dict(completed=now(),status='PASS',series='Hẻm Hay Cười',original=51,new=149,
        total=through,width=1920,height=1080,fps=24,catalog_sha256=digest(WEB/'episodes.json'),
        scripts=149,dialogue_takes=sum(r['cues'] for r in receipts.values()),
        seconds_new=round(sum(r['seconds'] for r in receipts.values()),3),
        bytes_new=sum(r['bytes'] for r in receipts.values()),failures=errors))
    print(now(),'COMPLETE',through,'Mít & Mơ episodes',flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=4,choices=range(1,7))
    asyncio.run(run(parser.parse_args().workers))
