"""Finish the authorized release only after production and every local/public gate passes."""
import os
from pathlib import Path
import subprocess
import sys
import time
from library_sources import ROOT, WEB, check, digest, now, read, write
from produce400 import OUT, BASE

def command(*args):
    print(now(),'RUN',*args,flush=True)
    subprocess.run([sys.executable,'-B','-u',*args],cwd=ROOT,check=True)

def complete():
    os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','D:/AI_CACHE/ms-playwright')
    print(now(),'Waiting for all 200 verified new films',flush=True)
    while not (OUT/'production.json').exists() or read(OUT/'production.json').get('new')!=200:
        time.sleep(5)
    production=read(OUT/'production.json')
    check(production['status']=='PASS' and not production['failures'],'Production incomplete')
    command('studio/release400.py','--finalize')
    command('studio/verify400.py')
    unit=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','tests','-p','test_*.py','-v'],
        cwd=ROOT,capture_output=True,text=True,encoding='utf8')
    write(OUT/'unit-tests.txt',unit.stdout+unit.stderr)
    write(OUT/'unit-tests.json',dict(status='PASS' if unit.returncode==0 else 'FAIL',at=now(),exit_code=unit.returncode))
    check(unit.returncode==0,'Regression tests failed; see evidence/season400/unit-tests.txt')
    command('tests/browser400.py')
    command('studio/publish400.py')
    command('studio/github400.py')
    command('tests/browser400.py','--public')
    proofs=[OUT/'production.json',OUT/'content-audit.json',OUT/'http-integrity.json',OUT/'unit-tests.json',
        OUT/'browser/local.json',OUT/'browser/public.json',OUT/'huggingface-upload.json',OUT/'github-pages.json']
    report=dict(status='PASS',completed=now(),episodes=380,first=21,last=400,new_episodes=200,retired_episodes=list(range(1,21)),
        unique_video_hashes=380,local_and_public_verified=True,
        huggingface_revision=read(OUT/'huggingface-upload.json')['revision'],
        source_commit=read(OUT/'github-pages.json')['commit'],
        website='https://shirmtry.github.io/hem-hay-cuoi/',repository='https://github.com/shirmtry/hem-hay-cuoi',
        dataset='https://huggingface.co/datasets/SHIRMTRY/hem-hay-cuoi',
        catalog_sha256=digest(WEB/'episodes.json'),proofs={p.relative_to(ROOT).as_posix():digest(p) for p in proofs})
    write(OUT/'completion.json',report)
    # Publish the public playback receipts after their first successful deployment.
    # The final commit's own deployment receipt is kept outside Git to avoid a self-referential commit hash.
    from github400 import push,verify
    commit=push()
    final=verify(commit,BASE/'final-github-pages.json')
    write(BASE/'final-completion.json',dict(report,final_source_commit=commit,final_pages_receipt=str(BASE/'final-github-pages.json'),
        final_verified_at=final['verified_at']))
    print(now(),'COMPLETE: 380 public films, 21–400; retired 1–20; all checks passed;',commit,flush=True)

if __name__=='__main__':
    complete()
