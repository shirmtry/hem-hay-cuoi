"""Exercise the sparse-numbered release in D:-hosted Chromium, locally and publicly."""
import argparse
import json
import os
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','D:/AI_CACHE/ms-playwright')
sys.path.insert(0,str(ROOT/'studio'))
from playwright.sync_api import sync_playwright
from library_sources import WEB, check, digest, now, read, write
from verify_library import local_server

OUT=ROOT/'evidence/season400/browser'

def scenario(browser,base,width,kind):
    OUT.mkdir(parents=True,exist_ok=True)
    context=browser.new_context(viewport=dict(width=width,height=900 if width>600 else 844),
        is_mobile=width<600,has_touch=width<600,locale='vi-VN')
    if kind=='offline':
        context.set_offline(True)
    page=context.new_page()
    page.set_default_timeout(90000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:errors.append(f'HTTP {r.status} {r.url}') if r.status>=400 else None)
    tested=[]
    def opened(n):
        page.wait_for_function('n=>document.querySelector("#number").textContent==="TẬP "+n',arg=str(n).zfill(2))
        check(page.locator('#total').inner_text()=='380 tập','Wrong public count')
        check(page.locator('.item').count()==380,'Wrong rendered list count')
        check(page.locator('#error').is_hidden(),'Player error visible')
    def playing():
        page.wait_for_function('''()=>{const v=document.querySelector('video');return !!v.error||(!v.paused&&v.currentTime>.15&&v.readyState>=2&&v.getVideoPlaybackQuality().totalVideoFrames>0)}''')
        info=page.locator('video').evaluate('v=>({time:v.currentTime,duration:v.duration,width:v.videoWidth,height:v.videoHeight,error:v.error?.message,src:v.currentSrc,frames:v.getVideoPlaybackQuality().totalVideoFrames})')
        check(not info.get('error') and (info['width'],info['height'])==(1920,1080),info)
        check(page.locator('#error').is_hidden(),info)
        return info
    samples=[21,200,201,250,300,350,400] if kind!='public' else [21,201,400]
    try:
        for n in samples:
            page.goto(base+f'#tap-{n}',wait_until='domcontentloaded')
            opened(n)
            check(page.locator('#previous').is_disabled()==(n==21),'Previous boundary')
            check(page.locator('#next').is_disabled()==(n==400),'Next boundary')
            check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'Horizontal overflow')
            page.locator('#start').click()
            info=playing()
            if kind=='public':
                check(info['src'].startswith('https://huggingface.co/'),'Public site not using HF video')
            else:
                check('/docs/media/videos/' in info['src'] or '/media/videos/' in info['src'],'Wrong local playback source')
            page.locator('video').evaluate('v=>v.currentTime=v.duration/2')
            page.wait_for_function('()=>{const v=document.querySelector("video");return !v.seeking&&v.currentTime>v.duration/2+.1}')
            tested.append(dict(n=n,seconds=info['duration'],decoded_frames=info['frames'],source=info['src']))
            if n in (201,400):
                page.screenshot(path=str(OUT/f'{kind}-{width}-{n}.png'),full_page=True)
            page.locator('video').evaluate('v=>v.pause()')
        for query,n in [('201',201),('HHC400',400),('cau ket cuu me banh',400),('Tập 21',21)]:
            page.locator('#filter').fill(query)
            check(page.locator('.item:not([hidden])').count()==1 and page.locator(f'.item:not([hidden])[href="#tap-{n}"]').count()==1,'Search '+query)
        for n in (1,20):
            page.locator('#filter').fill(str(n))
            check(page.locator('.item:not([hidden])').count()==0 and page.locator('#empty').is_visible(),'Retired episode searchable')
        page.locator('#clear').click()
        page.goto(base+'#tap-01',wait_until='domcontentloaded')
        opened(21)
        check(page.url.endswith('#tap-21'),'Retired URL did not redirect')
        page.goto(base+'#tap-201',wait_until='domcontentloaded')
        opened(201)
        page.locator('#start').click()
        playing()
        page.locator('video').evaluate('v=>v.currentTime=v.duration-.4')
        opened(202)
        playing()
        page.locator('#previous').click()
        opened(201)
        playing()
        page.locator('video').evaluate('v=>v.currentTime=4')
        page.wait_for_function('()=>{const v=document.querySelector("video");return !v.seeking&&v.currentTime>=4}')
        page.locator('video').evaluate('v=>v.pause()')
        page.reload(wait_until='domcontentloaded')
        opened(201)
        page.locator('#start').click()
        playing()
        page.wait_for_function('()=>document.querySelector("video").currentTime>=4')
        page.locator('video').evaluate('v=>v.pause()')
        page.goto(base+'#tap-400',wait_until='domcontentloaded')
        opened(400)
        page.locator('#start').click()
        playing()
        page.locator('video').evaluate('v=>v.currentTime=v.duration-.3')
        page.wait_for_function('()=>document.querySelector("video").ended')
        check(page.url.endswith('#tap-400') and page.locator('#next').is_disabled(),'Autoplay passed final episode')
        check(not errors,errors)
        return dict(status='PASS',kind=kind,width=width,tested=tested,errors=errors,
            search=True,retired_hidden=True,retired_url_redirect=True,seek=True,auto_next=True,resume=True,last_boundary=True)
    except Exception:
        page.screenshot(path=str(OUT/f'FAIL-{kind}-{width}.png'),full_page=True)
        write(OUT/f'FAIL-{kind}-{width}.json',dict(url=page.url,errors=errors,body=page.locator('body').inner_text()[:6000]))
        raise
    finally:
        context.close()

def main(public=False):
    results=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=['--disable-background-networking','--no-first-run'])
        try:
            if public:
                for width in (1366,390):
                    result=scenario(browser,'https://shirmtry.github.io/hem-hay-cuoi/',width,'public')
                    results.append(result)
                    print('PASS public browser',width,flush=True)
            else:
                with local_server() as server:
                    for width in (1366,390):
                        result=scenario(browser,f'http://127.0.0.1:{server.server_port}/',width,'http')
                        results.append(result)
                        print('PASS local HTTP browser',width,flush=True)
                for width in (1366,390):
                    result=scenario(browser,(ROOT/'XEM-PHIM.html').as_uri(),width,'offline')
                    results.append(result)
                    print('PASS offline browser',width,flush=True)
        finally:
            browser.close()
    write(OUT/('public.json' if public else 'local.json'),dict(status='PASS',at=now(),
        catalog_sha256=digest(WEB/'episodes.json'),scenarios=results))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public',action='store_true')
    main(parser.parse_args().public)
