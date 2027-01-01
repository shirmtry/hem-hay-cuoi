"""Push the public source release and confirm that Pages serves the exact catalog."""
import argparse
import base64
import hashlib
import os
from pathlib import Path
import subprocess
import time
import requests
from library_sources import ROOT, WEB, check, digest, now, read, write
from produce400 import OUT

REPO='shirmtry/hem-hay-cuoi'
API='https://api.github.com/repos/'+REPO
SITE='https://shirmtry.github.io/hem-hay-cuoi/'

def session():
    filled=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\n\n',
        text=True,capture_output=True,check=True,cwd=ROOT,timeout=45)
    values=dict(line.split('=',1) for line in filled.stdout.splitlines() if '=' in line)
    check(values.get('password'),'Saved GitHub authentication missing')
    client=requests.Session()
    client.headers.update({'Authorization':'Bearer '+values['password'],'Accept':'application/vnd.github+json',
        'X-GitHub-Api-Version':'2022-11-28'})
    return client

def request(client,method,path='',**kwargs):
    response=client.request(method,API+path,timeout=60,**kwargs)
    response.raise_for_status()
    return response.json() if response.content else {}

def push():
    check(read(OUT/'huggingface-upload.json')['status']=='PASS','HF public verification required')
    check(read(OUT/'http-integrity.json')['status']=='PASS','Local integrity required')
    check(read(OUT/'browser/local.json')['status']=='PASS','Local browser tests required')
    check(read(OUT/'unit-tests.json')['status']=='PASS','Regression tests required')
    files=['.gitignore','README.md','requirements.txt','requirements-local.txt','studio','scripts','tests',
        'docs','XEM-PHIM.html','XEM-KHO-395-TAP.html','evidence/season400']
    # Generated screenshots stay in D: as review artifacts; publish the compact JSON evidence.
    files=[f for f in files if (ROOT/f).exists()]
    subprocess.run(['git','-c','core.safecrlf=false','add','-A','--',*files],cwd=ROOT,check=True)
    tracked=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode('utf8').split('\0')
    for name in filter(None,tracked):
        check(not name.startswith(('video/','build/','.venv/','.env')) and not name.endswith(('.mp4','.wav','.mp3','.pyc')),f'Unexpected generated/secret file: {name}')
        check((ROOT/name).stat().st_size<3_000_000,f'Large file in source repo: {name}')
    if subprocess.run(['git','diff','--staged','--quiet'],cwd=ROOT).returncode:
        subprocess.run(['git','commit','-m','Publish 380 Hẻm Hay Cười films (21–400), retire episodes 1–20'],cwd=ROOT,check=True)
    # Reuse the existing login in memory, without asking a helper to store credentials.
    token=session().headers['Authorization'].split(' ',1)[1]
    authorization='AUTHORIZATION: basic '+base64.b64encode(('x-access-token:'+token).encode()).decode()
    environment=dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_CONFIG_COUNT='2',
        GIT_CONFIG_KEY_0='credential.helper',GIT_CONFIG_VALUE_0='',
        GIT_CONFIG_KEY_1='http.https://github.com/.extraheader',GIT_CONFIG_VALUE_1=authorization)
    subprocess.run(['git','push','origin','main'],cwd=ROOT,check=True,env=environment)
    return subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()

def verify(expected_commit=None,receipt=None):
    client=session()
    repo=request(client,'GET')
    check(repo['full_name'].lower()==REPO and not repo['private'],'Source repository must be public')
    head=request(client,'GET','/commits/main')['sha']
    check(expected_commit is None or head==expected_commit,'GitHub head does not match local release')
    pages=request(client,'GET','/pages')
    if pages.get('source')!={'branch':'main','path':'/docs'} or pages.get('build_type')!='legacy':
        pages=request(client,'PUT','/pages',json={'build_type':'legacy','source':{'branch':'main','path':'/docs'}})
    # A source push normally schedules the build. Request one explicitly as part of the redeploy.
    triggered=client.post(API+'/pages/builds',timeout=60)
    check(triggered.status_code in (201,409,422),'Could not schedule Pages deployment: '+str(triggered.status_code))
    paths=['episodes.json','player.js','index.html','HEM-HAY-CUOI.m3u8']
    expected={p:(WEB/p).read_bytes() for p in paths}
    results={}
    for attempt in range(100):
        results={}
        for name,data in expected.items():
            response=requests.get(SITE+name,params={'release':head[:16]},headers={'Cache-Control':'no-cache'},timeout=60)
            results[name]=dict(status=response.status_code,match=response.content==data,sha256=hashlib.sha256(response.content).hexdigest())
        current=request(client,'GET','/pages/builds/latest')
        if all(r['status']==200 and r['match'] for r in results.values()) and current.get('status')=='built' and current.get('commit')==head:
            break
        if attempt%4==0:
            print(now(),'Waiting for Pages',attempt, {k:v['match'] for k,v in results.items()},flush=True)
        time.sleep(10)
    check(all(r['status']==200 and r['match'] for r in results.values()),'Pages still differs from release')
    check(current.get('status')=='built' and current.get('commit')==head,'Pages build has not completed at source head')
    report=dict(status='PASS',verified_at=now(),repository=REPO,public=True,commit=head,
        website=SITE,pages_status=current['status'],pages_commit=current['commit'],
        episodes=380,first=21,last=400,exact_public_files=results,local_catalog_sha256=digest(WEB/'episodes.json'))
    target=Path(receipt).resolve() if receipt else OUT/'github-pages.json'
    check(target.is_relative_to(ROOT.resolve()) and target.drive.upper()=='D:','Receipt must stay in the D: workspace')
    write(target,report)
    print('PUBLIC SOURCE + PAGES VERIFIED',head,flush=True)
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verify-only',action='store_true')
    p.add_argument('--receipt',help='Optional local verification receipt path inside this workspace')
    args=p.parse_args()
    verify(None if args.verify_only else push(),args.receipt)
