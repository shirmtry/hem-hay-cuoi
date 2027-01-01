"""Real Chrome, local files and Windows loopback only. Run samples before an exhaustive playback pass."""
import argparse
import collections
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'studio'))
from library_sources import WEB, WORK, check, digest, now, read, save_csv, write
from reconcile_library import EVIDENCE
from verify_library import local_server, inventory

INVENTORY, PROOF_ROOT = inventory()
OUT = PROOF_ROOT/'browser'
CATALOG = read(WEB/'episodes.json')
COUNT = len(CATALOG)
MID = (COUNT+1)//2
TARGET = INVENTORY['target']
TIMEOUT = 150000


def url_hash(n):
    return f'#tap-{n:02}'


def start(browser,base,width,height,offline=False):
    phone = width<600
    page = browser.new_page(viewport={'width':width,'height':height},is_mobile=phone,has_touch=phone,
                            locale='vi-VN',device_scale_factor=1,reduced_motion='reduce')
    page.set_default_timeout(TIMEOUT)
    errors, media, canceled = [],collections.defaultdict(list),collections.Counter()
    def monitor(r):
        if r.status>=400:
            errors.append(f'HTTP {r.status} {r.url}')
        if r.request.resource_type=='media':
            media[urlsplit(r.url).path.rsplit('/',1)[-1]].append(r.status)
    def failed(r):
        # Leaving a playing video intentionally cancels outstanding range reads.
        if r.failure=='net::ERR_ABORTED' and r.resource_type in ('media','image'):
            canceled[r.resource_type]+=1
        else:
            errors.append(f'{r.failure} {r.url}')
    def log(msg):
        if msg.type=='error':
            errors.append('console '+msg.text[:500])
    def outbound(r):
        if urlsplit(r.url).scheme in ('http','https') and not r.url.startswith(base):
            errors.append('Nonlocal URL '+r.url)
    page.on('request',outbound)
    page.on('pageerror',lambda e:errors.append('page '+str(e)))
    page.on('console',log)
    page.on('response',monitor)
    page.on('requestfailed',failed)
    if offline:
        page.context.set_offline(True)
    return page,errors,media,canceled


def inspect_layout(page,n):
    ep = CATALOG[n-1]
    result = page.evaluate('''() => {
      const q = x => document.querySelector(x), rect = e => e.getBoundingClientRect();
      const video = q('#film'), current = q('.item[aria-current]');
      return {title:q('#title').textContent, number:q('#number').textContent,
        total:q('#total').textContent,count:document.querySelectorAll('.item').length,
        active:current?.getAttribute('href'), itemTitle:current?.querySelector('strong').textContent,
        text:q('#description').textContent, series:q('#series').textContent,
        video:video.getAttribute('src'), poster:video.getAttribute('poster'),
        caption:q('#sub').getAttribute('href'), direct:q('#direct').getAttribute('href'),
        overflow:document.documentElement.scrollWidth-innerWidth,
        runtime:q('#runtime').textContent, errors:!q('#error').hidden,
        screen:[Math.round(rect(video).width),Math.round(rect(video).height)],
        navOverlap:rect(q('#next')).right>rect(q('.switch')).left,
        previous:q('#previous').disabled,next:q('#next').disabled};
    }''')
    check(result['title']==result['itemTitle']==ep['title'] and result['text']==ep['description'],f'Title/description {n}')
    check(result['total']==f'{COUNT} tập' and result['count']==COUNT,'Count')
    check(result['number']==f'TẬP {n:02}' and result['active']==url_hash(n),'Selected episode')
    check(result['video'].endswith(ep['video']) and result['poster'].endswith(ep['poster']) and
          result['caption'].endswith(ep['vtt']) and result['direct']==result['video'],'Links')
    check(result['overflow']<=0 and not result['navOverlap'] and not result['errors'],result)
    check(result['previous']==(n==1) and result['next']==(n==COUNT),'Boundary controls')
    secs = int(ep['seconds']+.5)
    check(result['runtime']==f'{secs//60}:{secs%60:02}', 'Runtime')
    if ep['id'].startswith('EP'):
        check(ep['id'] in result['series'] and ep['series'] in result['series'],'Missing series attribution')
    return result['screen']


def opened(page,n):
    page.wait_for_function('n => document.querySelector("#number").textContent === n',arg=f'TẬP {n:02}')
    page.wait_for_function('''() => {
      const image = document.querySelector('.item[aria-current] img');
      return image && image.complete && image.naturalWidth>0 && image.naturalHeight>0;
    }''')


def playing(page,n,after=.25):
    ep = CATALOG[n-1]
    page.wait_for_function('''data => {
      const v = document.querySelector('video');
      return !!v.error || (v.currentSrc.endsWith(data[0]) && !v.paused && !v.seeking &&
        v.currentTime > data[1] && v.readyState >= 2 && v.getVideoPlaybackQuality().totalVideoFrames>0);
    }''',arg=[ep['video'],after])
    info = page.locator('#film').evaluate('''v=>({time:v.currentTime,duration:v.duration,w:v.videoWidth,h:v.videoHeight,
        error:v.error?.message || '',src:v.currentSrc,frames:v.getVideoPlaybackQuality().totalVideoFrames})''')
    check(not info['error'] and page.locator('#error').is_hidden(),info)
    check(info['src'].endswith(ep['video']) and (info['w'],info['h'])==(ep['width'],ep['height']),info)
    check(abs(info['duration']-ep['seconds'])<.06 and info['frames']>0,info)
    return info


def navigate(page,url,n):
    page.goto(url+url_hash(n),wait_until='domcontentloaded')
    opened(page,n)
    page.evaluate('document.fonts.ready')
    page.wait_for_function('''async () => {
        const img = new Image(); img.src=document.querySelector('video').poster;
        await img.decode();return img.naturalWidth>0;
    }''')


def search(page,query,n,matches=1):
    page.locator('#filter').fill(query)
    visible = page.locator('.item:not([hidden])')
    target = page.locator('.item:not([hidden])[href="'+url_hash(n)+'"]')
    check(visible.count()==matches and target.count()==1,f'Search {query}')


def summary(errors,media,canceled):
    return dict(errors=errors,media_responses=dict(collections.Counter(s for values in media.values() for s in values)),
                distinct_media=len(media),canceled_ranges_or_images_on_navigation=dict(canceled))


def samples(browser,base,width,height,offline=False):
    tag = ('offline' if offline else 'http')+f'-{width}'
    page,errors,media,canceled = start(browser,base,width,height,offline)
    start_time = now()
    timings = []
    try:
        for n in sorted({1,51,52,75,MID,150,TARGET,COUNT} & set(range(1,COUNT+1))):
            navigate(page,base,n)
            screen = inspect_layout(page,n)
            check(page.locator('#auto').is_checked(),'Default autoplay')
            if n in (1,MID,TARGET):
                page.screenshot(path=str(OUT/f'{tag}-{n:03}.png'))
            page.locator('#start').click()
            info = playing(page,n)
            page.locator('#film').evaluate('v=>v.currentTime=v.duration/2')
            playing(page,n,info['duration']/2+.12)
            page.locator('#film').evaluate('v=>v.currentTime=v.duration-.5')
            if n<COUNT:
                playing(page,n+1)
                check(page.url.endswith(url_hash(n+1)),'Automatic next')
            else:
                page.wait_for_function('document.querySelector("video").ended')
                check(page.url.endswith(url_hash(n)),'Autoplay beyond the last entry')
            timings.append(dict(n=n,screen=screen,seconds=info['duration'],width=info['w'],height=info['h']))
        page.locator('#filter').fill('khongtimthayxyz')
        check(page.locator('#empty').is_visible(),'Empty search')
        page.locator('#clear').click()
        search(page,'bao thuc',2,matches=sum('báo thức' in ep['title'].lower() for ep in CATALOG))
        for query,n in [('Mật khẩu Wi-Fi',1),('bao thuc biet dieu',2),('Tập 01',1),('51',51),('052',52),
                        (CATALOG[51]['id'],52),('HHC2',2),(CATALOG[TARGET-1]['id'],TARGET),
                        (CATALOG[TARGET-1]['title'],TARGET),(str(COUNT),COUNT)]:
            search(page,query,n)
        page.locator('#filter').fill('')
        for group,number in [('hhc',sum(ep['id'].startswith('HHC') for ep in CATALOG)),
                             ('dom',sum(ep['id'].startswith('EP') for ep in CATALOG)),('all',COUNT)]:
            if not page.locator('[data-series='+group+']').count():continue
            page.locator('[data-series='+group+']').click()
            check(page.locator('.item:not([hidden])').count()==number,group)
        search(page,'51',51)
        page.locator('.item:not([hidden])').click()
        playing(page,51)
        page.locator('#filter').fill('')
        page.locator('#next').click()
        playing(page,52)
        page.locator('#previous').click()
        playing(page,51)
        page.locator('label.switch').click()
        check(not page.locator('#auto').is_checked(),'Autoplay toggle')
        page.locator('#film').evaluate('v=>v.currentTime=v.duration-.35')
        page.wait_for_function('document.querySelector("video").ended')
        check(page.url.endswith(url_hash(51)),'Autoplay off')
        page.locator('#next').click()
        playing(page,52)
        page.locator('#film').evaluate('v=>v.currentTime=9.5')
        playing(page,52,9.7)
        page.locator('#film').evaluate('v=>v.pause()')
        page.reload(wait_until='domcontentloaded')
        opened(page,52)
        inspect_layout(page,52)
        check(not page.locator('#auto').is_checked(),'Preference on refresh')
        for n in [1,51,MID,COUNT]:
            check('Đã xem' in page.locator('a.item[href="'+url_hash(n)+'"]').text_content(),f'Watched persistence {n}')
        page.locator('#start').click()
        playing(page,52,9)
        page.locator('#next').click()
        playing(page,53)
        page.go_back(wait_until='commit')
        opened(page,52)
        page.go_forward(wait_until='commit')
        opened(page,53)
        page.goto(base,wait_until='domcontentloaded')
        page.reload(wait_until='domcontentloaded')
        opened(page,53)
        if not offline:
            check(all(206 in resp for resp in media.values()), 'Range playback')
        check(not errors,errors)
        result = dict(tag=tag,width=width,height=height,started=start_time,finished=now(),status='PASS',
                      tested=timings,tests=['title & ID search','empty search','seek','previous','next',
                         'autoplay enabled','autoplay disabled','watched','resume','reload','back','forward','last episode'],
                      **summary(errors,media,canceled))
        write(OUT/(tag+'.json'),result)
        print(now(),tag,'PASS',result['media_responses'],flush=True)
        return result
    except Exception as e:
        print(tag,repr(e),errors,flush=True)
        page.screenshot(path=str(WORK/('sample-failure-'+tag+'.png')))
        write(WORK/('sample-failure-'+tag+'.json'),dict(error=repr(e),url=page.url,**summary(errors,media,canceled)))
        raise
    finally:
        page.context.close()


def exhaust(browser,base,speed):
    page,errors,media,canceled = start(browser,base,1366,850)
    began = now()
    records = []
    report_file = OUT/'all-playback.csv'
    try:
        navigate(page,base,1)
        page.locator('label.switch').click()
        check(not page.locator('#auto').is_checked(),'Need one natural end per file')
        for ep in CATALOG:
            n = ep['n']
            started = time.monotonic()
            before = len(errors)
            search(page,str(n),n)
            page.locator('.item:not([hidden])').click()
            opened(page,n)
            playback = playing(page,n)
            inspect_layout(page,n)
            page.locator('#film').evaluate('(v,rate)=>v.playbackRate=rate',speed)
            page.wait_for_function('''() => { const v=document.querySelector('video'); return v.ended || !!v.error; }''',
                                   timeout=max(TIMEOUT,round(1000*ep['seconds']*4)))
            outcome = page.locator('#film').evaluate('''v=>({end:v.ended,time:v.currentTime,error:v.error?.message||'',
                frames:v.getVideoPlaybackQuality().totalVideoFrames,dropped:v.getVideoPlaybackQuality().droppedVideoFrames,
                played:v.played.length, start:v.played.length?v.played.start(0):null,
                through:v.played.length?v.played.end(v.played.length-1):null,
                audioBytes:v.webkitAudioDecodedByteCount || null})''')
            check(outcome['end'] and not outcome['error'] and outcome['played']==1 and outcome['start']<.15 and
                  outcome['through']>=ep['seconds']-.1 and outcome['frames']>outcome['dropped'],(ep['id'],outcome))
            page.wait_for_selector('.item.finished[aria-current]')
            check(page.url.endswith(url_hash(n)) and 'Đã xem' in page.locator('.item[aria-current]').text_content(),'End and watched status')
            statuses = media[Path(ep['video']).name]
            check(206 in statuses and not errors[before:],(statuses,errors[before:]))
            records.append(dict(n=n,id=ep['id'],title=ep['title'],sha256=ep['sha256'],
                    video_width=playback['w'],video_height=playback['h'],seconds=playback['duration'],
                    range_responses=statuses.count(206),**outcome,wall_s=round(time.monotonic()-started,2),at=now(),status='PASS'))
            if n%10==0 or n in (1,COUNT):
                save_csv(WORK/'browser-playback.partial.csv',records)
                print(now(),n,'of',COUNT,'natural ends',flush=True)
        page.reload(wait_until='domcontentloaded')
        opened(page,COUNT)
        check(page.locator('.item.finished').count()==COUNT,'Watched persistence after all episodes')
        check(len(media)==COUNT and not errors and len(records)==COUNT,(len(records),len(media),errors))
        save_csv(report_file,records)
        write(OUT/'all-playback.json',dict(started=began,finished=now(),catalog_sha256=digest(WEB/'episodes.json'),
             speed_after_first_quarter_second=speed,browser=browser.version,viewport=[1366,850],
             opened=len(records),natural_ends=len(records),watched_after_reload=COUNT,
             full_intervals=sum(r['played']==1 for r in records),status='PASS',**summary(errors,media,canceled)))
    except Exception as e:
        print('Failed',len(records)+1,repr(e),errors,flush=True)
        if records:
            save_csv(WORK/'browser-playback.partial.csv',records)
        write(WORK/'browser-failure.json',dict(failed=len(records)+1,url=page.url,error=repr(e),**summary(errors,media,canceled)))
        page.screenshot(path=str(WORK/'browser-failure.png'))
        raise
    finally:
        page.context.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode',choices=['samples','all','both'],default='samples')
    parser.add_argument('--rate',type=float,default=2,choices=[1,1.5,2,3,4])
    args = parser.parse_args()
    check(COUNT==INVENTORY['verified_unique']>=TARGET,'Catalog does not match inventory')
    OUT.mkdir(exist_ok=True,parents=True)
    with local_server() as http, sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome',headless=True,args=['--mute-audio','--disable-background-networking',
            '--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run'])
        try:
            if args.mode!='all':
                reports = [samples(browser,http.url,*size) for size in [(1366,850),(390,844),(320,640)]]
                reports.append(samples(browser,(ROOT/'XEM-PHIM.html').as_uri(),1280,800,True))
                write(OUT/'samples.json',dict(browser=browser.version,catalog_sha256=digest(WEB/'episodes.json'),
                       samples=reports,completed=now(),status='PASS'))
            if args.mode!='samples':
                exhaust(browser,http.url,args.rate)
        finally:
            browser.close()


if __name__=='__main__':
    main()
