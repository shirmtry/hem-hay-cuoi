"""Bind the 200 Mít and Mơ delivery to its render, HTTP and browser proofs."""
import collections
import json
import subprocess
import sys
from library_sources import ROOT, WEB, check, digest, now, read, write
from produce200 import OUT, TARGET, source_signature
from series import season


def complete():
    catalog=read(WEB/'episodes.json')
    production=read(OUT/'production.json')
    state=read(OUT/'catalog-state.json')
    http=read(OUT/'http-integrity.json')
    browser=read(OUT/'browser/samples.json')
    checksum=digest(WEB/'episodes.json')
    check(len(catalog)==TARGET==200 and [ep['n'] for ep in catalog]==list(range(1,201)),'Need precisely 200 episodes')
    check(all(ep['id']==f'HHC{ep["n"]:02}' and ep['series']=='Hẻm Hay Cười' for ep in catalog),'Foreign series in count')
    check(len({ep['title'] for ep in catalog})==len({ep['sha256'] for ep in catalog})==200,'Duplicate episodes')
    check(production['status']=='PASS' and production['total']==200 and production['new']==149 and
          production['dialogue_takes']==1192 and not production['failures'],'Production incomplete')
    check(checksum==production['catalog_sha256']==state['catalog_sha256']==http['catalog_sha256']==browser['catalog_sha256'],'Evidence refers to different catalogs')
    check(http['passed']==200 and http['failed']==0 and http['double_click_parity'],'HTTP or offline mismatch')
    check(browser['status']=='PASS' and len(browser['samples'])==4 and
          all(s['status']=='PASS' and not s['errors'] and 200 in [e['n'] for e in s['tested']] for s in browser['samples']),'Playback checks incomplete')
    scripts=season()
    receipts=[read(OUT/'episodes'/f'HHC{n:02}.json') for n in range(52,201)]
    for ep,row in zip(catalog[51:],receipts):
        check(ep['id']==row['key'] and ep['sha256']==row['sha256'] and row['source_signature']==source_signature(scripts[ep['n']]),'Authored content changed')
    unit=subprocess.run([sys.executable,'-X','utf8','-B','-m','unittest','discover','-s','tests','-p','test_*.py','-v'],
        cwd=ROOT,capture_output=True,text=True,encoding='utf8')
    write(OUT/'unit-tests.txt',unit.stdout+unit.stderr)
    check(unit.returncode==0,'Regression tests failed')
    old_completion=ROOT/'evidence/completion.json'
    archived=OUT/'previous-completion.json'
    if old_completion.exists() and not archived.exists():write(archived,old_completion.read_bytes())
    report=dict(completed=now(),status='PASS',target=200,series='Hẻm Hay Cười',mit_and_mo_episodes=200,
        original=51,new_video_episodes=149,other_series_in_count=0,unique_video_hashes=200,
        authored_dialogue_takes=1192,video_format='H.264 1920x1080 24 fps',audio_format='AAC stereo 48000 Hz',
        seconds=round(sum(ep['seconds'] for ep in catalog),3),bytes=sum(ep['bytes'] for ep in catalog),
        http_passed=200,http_failed=0,browser_scenarios=[s['tag'] for s in browser['samples']],
        new_audio_lufs_range=[min(r['lufs'] for r in receipts),max(r['lufs'] for r in receipts)],
        max_new_audio_peak=max(r['peak'] for r in receipts),
        catalog_sha256=checksum,viewer='XEM-PHIM.html',last_episode_title=catalog[-1]['title'],
        last_episode_video=catalog[-1]['video'],
        proofs={p.relative_to(ROOT).as_posix():digest(p) for p in [OUT/'production.json',OUT/'http-integrity.json',
            OUT/'browser/samples.json',OUT/'source-qa.jsonl',OUT/'unit-tests.txt']},
        renderer={p.relative_to(ROOT).as_posix():digest(p) for p in [ROOT/'studio/shorts.py',ROOT/'studio/season_action.py',
            ROOT/'studio/season_objects.py',ROOT/'studio/soundtrack.py',ROOT/'studio/voices.py',ROOT/'studio/batch_voices.py']})
    write(OUT/'completion.json',report)
    write(old_completion,report)
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':complete()
