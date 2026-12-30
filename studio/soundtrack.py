"""Mix season dialogue and foley to the same clock as the animation."""
from audio import Mix, timebase, filter_audio, normalize, clock, voice_data, TAU
from story import *
from voices import take_path
import numpy as np
import soundfile as sf
import json
from math import ceil
import argparse
from series import season

HEAD=2.15
CODA=2.20


def tune(m,n,start,stop,vol):
    # Vary the percussion, melodic register, key and syncopation with each story.
    root=41+[0,2,5,7,4,-2,1,3,-3][n%9]
    beat=60/(123+(n*11)%28)
    modes=[[0,4,7,9,12],[0,3,5,7,10],[0,2,4,7,9],[0,4,5,7,11]]
    mode=modes[n%4]
    gen=np.random.default_rng(n)
    for j in range(ceil((stop-start)/beat)):
        t=start+beat*j
        bass=root+[0,5,2,7][j//4%4]
        if t>stop-.04:break
        if j%2==0:
            m.note(t,bass,.44,vol*.93,'bass')
        else:
            m.tap(t,.32,vol*.59)
        if t+beat*.45<stop:
            for k,offset in enumerate([0,3 if j//4%4==2 else 4,7]):
                m.note(t+beat*.45+.012*k,bass+12+offset,.22,.32*vol,'pick',-.35)
        ticks=[[0,.75],[.5],[0,.25],[0],[.5,.75]][(n+j)%5]
        for delay in ticks:
            if t+delay*beat>stop-.08: break
            pitch=root+24+mode[int(gen.integers(0,5))]
            m.note(t+delay*beat,pitch,.36,.75*vol,'mallet' if n%3 else 'pick',.25)


def prop_fx(m,n,t):
    if n in [2,13,21,28,37,44,50]:
        for i in range(3):
            m.tone(t+.12*i,1440,1110,.096,.065,.12,2,70)
    elif n in [3,7,11,16,22,27,32,41,47,51]:
        m.glass(t,.25,.57)
    elif n in [4,8,10,14,19,24,26,34,39,45]:
        m.swish(t-.11,.26,.18)
        m.tap(t+.12,-.12,.11)
    elif n in [6,9,12,17,25,30,36,42,46]:
        for j in range(5):
            m.tap(t+j*.046,-.14,.125-j*.012)
        m.tone(t,420,190,.234,.037,-.07,2,118)
    else:
        m.pop(t,.21,.111,1.21)
        m.pop(t+.13,.04,.09,.67)


def mix_episode(e, force=False):
    folder=e.folder
    folder.mkdir(exist_ok=True,parents=True)
    out=folder/'mix.wav'
    if (folder/'timeline.json').exists() and out.exists() and not force:return
    assert all(take_path(line).is_file() for line in e.lines),e.title
    meta,takes,frames=voice_data(e.lines,HEAD,CODA)
    duration=frames/FPS
    m=Mix(duration)
    rng=np.random.default_rng(e.n+741)
    for pos in (-.83,.83):
        x=filter_audio(rng.normal(size=len(m.data)),235,2500)
        m.add(0,x,.0055,pos)
    if e.place in ('beach','park','street','market','cafe','garden'):
        for tm in [1,5.5,duration/2,duration-4.55]:
            for j in range(3):m.tone(tm+.137*j,2130+j*197,3430-j*144,.101,.014,-.56,2,136)
    if e.place=='beach':
        v=timebase(duration)
        m.add(0,normalize(filter_audio(rng.normal(size=len(v)),440,6700))*(.72+.28*np.sin(TAU*v/4)),.05,.43)
    if e.place in ('night','home'):
        for j in range(int(duration)):
            m.tap(j+.35,.46,.017)
    m.swish(.01,.24,.144)
    tune(m,e.n,.09,HEAD-.21,.079)
    tune(m,e.n,HEAD,meta[e.lines[-3].key]['start']-.06,.0235)
    m.swish(HEAD-.37,.30,.16)
    for j,(line,(start,x,pan)) in enumerate(zip(e.lines,takes)):
        m.add(start,x,.97,pan)
        m.add(start+.032,x,.048,-pan)
        m.add(start+.083,x,.024,-pan)
        face,g,cam=e.cues[j]
        if cam=='insert':
            prop_fx(m,e.n,start-.05)
        elif cam=='punch':
            m.swish(start-.23,.21,.152,.1)
            m.note(start+len(x)/SR+.07,45+e.n%9,.43,.097,'bass')
            m.note(start+len(x)/SR+.25,57+e.n%9,.34,.07,'pick')
        elif face in ('shock','panic','crazy'):
            m.pop(start-.125,pan,.073,.88+float(rng.random())*.52)
        elif face=='doubt' and j%2==1:
            m.tone(start-.175,172,330,.13,.032,pan,2,26)
        elif g=='prop':
            m.tap(start-.1,pan,.048)
    tail=duration-CODA
    m.tone(tail-.99,362,137,.36,.074,0,2.5,55)
    m.swish(tail-.11,.21,.14)
    tune(m,e.n+2,tail, duration-.51,.076)
    for j,p in enumerate([0,7,12,16,24]):
        m.note(duration-.58+j*.023,41+e.n%7+p,.48,.067,'pick')
    m.data[:800]*=np.linspace(0,1,800)[:,None]
    m.data[-6250:]*=np.linspace(1,0,6250)[:,None]
    sf.write(out,np.tanh(m.data*1.18)*.95,SR,subtype='PCM_24')
    (folder/'timeline.json').write_text(json.dumps({'frames':frames,'lines':meta},ensure_ascii=False),encoding='utf-8')
    vtt=['WEBVTT','']
    for line in e.lines:
        info=meta[line.key]
        vtt.extend([clock(info['start'])+' --> '+clock(info['end']+min(.24,line.gap*.8)),
                    '<v '+CAST[line.actor][0]+'>'+line.words.replace('|','\n')+'</v>',''])
    (WEB/'assets'/(e.slug+'.vtt')).write_text('\n'.join(vtt)+'\n',encoding='utf-8')
    print(f'MIXED {e.n:02d} {duration:.2f}s',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('lo',type=int)
    p.add_argument('hi',type=int)
    p.add_argument('--force',action='store_true')
    a=p.parse_args()
    for n,e in season().items():
        if a.lo<=n<=a.hi:
            if all(take_path(line).is_file() for line in e.lines):mix_episode(e,a.force)
            else:print('Missing voices in',n)
