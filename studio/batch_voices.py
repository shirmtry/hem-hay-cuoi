"""Record matching voice styles together; split only at verified word boundaries."""
import argparse, asyncio, collections, hashlib, json, os, re, subprocess, unicodedata
from pathlib import Path
import edge_tts
from library_sources import ROOT, check, now, read, write
from series import season
from story import CAST
from voices import take_path

WORK = ROOT/'build/mit-mo200/batch-voices'


def tokens(text):
    return re.findall(r'\w+',unicodedata.normalize('NFC',text).casefold())


async def batch(lines,sem):
    text = ' '.join(ln.spoken or ln.words.replace('|',' ') for ln in lines)
    first = lines[0]
    stamp = hashlib.sha256((text+repr((first.actor,first.speed,first.pitch))).encode('utf8')).hexdigest()[:18]
    folder = WORK/stamp
    folder.mkdir(parents=True,exist_ok=True)
    mp3, proof = folder/'full.mp3',folder/'words.json'
    async with sem:
        for attempt in range(7):
            try:
                if not (mp3.exists() and proof.exists()):
                    tmp = folder/'full.partial.mp3'
                    tts = edge_tts.Communicate(text,CAST[first.actor][1],rate=f'{first.speed:+d}%',
                        pitch=f'{first.pitch:+d}Hz',boundary='WordBoundary',receive_timeout=60)
                    words=[]
                    with tmp.open('wb') as output:
                        async for chunk in tts.stream():
                            if chunk['type']=='audio':output.write(chunk['data'])
                            elif chunk['type']=='WordBoundary':words.append(chunk)
                    check(tmp.stat().st_size>1800 and words,'No batch speech')
                    os.replace(tmp,mp3)
                    write(proof,words)
                words = read(proof)
                actual = []
                for word in words:
                    actual.extend((token,word['offset']/1e7,(word['offset']+word['duration'])/1e7) for token in tokens(word['text']))
                expected = [token for ln in lines for token in tokens(ln.spoken or ln.words)]
                check([word[0] for word in actual]==expected, f'Word boundary text mismatch {stamp}')
                cursor,segments=0,[]
                for ln in lines:
                    size = len(tokens(ln.spoken or ln.words))
                    a,b = actual[cursor][1],actual[cursor+size-1][2]
                    end = min(b+.12, actual[cursor+size][1]-.01) if cursor+size<len(actual) else b+.12
                    start = max(0,a-.065)
                    dest = take_path(ln)
                    if not dest.exists():
                        tmp = dest.with_suffix('.batch.mp3')
                        subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-ss',str(start),'-i',str(mp3),
                            '-t',str(end-start),'-map','0:a:0','-c:a','libmp3lame','-b:a','96k',str(tmp)],check=True)
                        subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(tmp),'-f','null','-'],check=True)
                        os.replace(tmp,dest)
                    segments.append(dict(key=ln.key,start=start,end=end,sha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
                    cursor+=size
                write(folder/'segments.json',dict(created=now(),voice=CAST[first.actor][1],rate=first.speed,pitch=first.pitch,
                    verified_words=len(actual),lines=segments))
                print(now(),'BATCH',len(lines),first.actor,first.speed,first.pitch,lines[0].key,lines[-1].key,flush=True)
                return
            except Exception as exc:
                print(now(),'RETRY',stamp,attempt,repr(exc),flush=True)
                if attempt==6:raise
                await asyncio.sleep(min(12,1+2*attempt))


async def run(lo,hi):
    groups=collections.defaultdict(list)
    for n,e in sorted(season().items()):
        if lo<=n<=hi:
            for ln in e.lines:
                if not take_path(ln).exists():groups[(ln.actor,ln.speed,ln.pitch)].append(ln)
    sem=asyncio.Semaphore(2)
    jobs=[batch(lines[i:i+18],sem) for lines in groups.values() for i in range(0,len(lines),18)]
    results=await asyncio.gather(*jobs,return_exceptions=True)
    failed=[repr(r) for r in results if isinstance(r,BaseException)]
    check(not failed,failed)
    print(now(),'BATCH VOICES COMPLETE',lo,hi,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lo',type=int)
    parser.add_argument('hi',type=int)
    a=parser.parse_args()
    asyncio.run(run(a.lo,a.hi))
