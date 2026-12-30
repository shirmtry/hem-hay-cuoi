"""Original music, physical sound cues, trimmed voice takes, lip envelopes and captions."""
from math import ceil, sin, pi, sqrt
import json
import numpy as np
import soundfile as sf
from scipy import signal
from story import *
from voices import take_path

rng = np.random.default_rng(713)
TAU = 2 * np.pi


def clock(seconds):
    ms = round(1000*seconds)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d}.{ms%1000:03d}'


def timebase(seconds):
    return np.arange(round(SR*seconds))/SR


def filter_audio(x, low, high):
    return signal.sosfilt(signal.butter(2,[low,high],btype='bandpass',fs=SR,output='sos'),x)


def normalize(x):
    return x/max(1e-6,np.max(abs(x)))


def voice_data(script=LINES, intro=INTRO, outro=OUTRO):
    t = intro
    lines, takes = {}, []
    for line in script:
        x, rate = sf.read(take_path(line))
        if x.ndim > 1:
            x = x.mean(1)
        nz = np.flatnonzero(abs(x)>.004)
        x = x[max(0, nz[0]-int(.05*rate)):nz[-1]+int(.075*rate)]
        x = signal.resample_poly(x,SR,rate)
        x = filter_audio(x,90,11100)
        x[:240] *= np.linspace(0,1,240)
        x[-600:] *= np.linspace(1,0,600)
        # Normalize active speech, keeping a natural difference between soft and loud syllables.
        active=x[np.abs(x)>.015]
        x=x*(.143/np.sqrt(np.mean(active**2)))
        x=np.tanh(x*1.15)*.88
        stop=t+len(x)/SR
        takes.append((t,x,(-.14 if line.actor=='mit' else .14)))
        lips=[]
        for i in range(ceil(len(x)*FPS/SR)):
            f=i*SR//FPS
            data=x[max(0,f-750):f+1700]
            amp=np.sqrt(np.mean(data**2))
            mag=abs(np.fft.rfft(data*np.hanning(len(data)),4096))
            ratio=mag[:75].sum()/(.001+mag[:320].sum())
            lips.append([round(float(np.clip((amp-.011)*6.0,0,1)**.65),3),round(float(ratio),3)])
        lines[line.key]={'start':round(t,4),'end':round(stop,4),'lips':lips,'actor':line.actor,'words':line.words}
        print('{:10s} {:6.2f} → {:6.2f}   {}'.format(line.key,t,stop,line.words))
        t=stop+line.gap
    return lines, takes, ceil((t+outro)*FPS)


class Mix:
    def __init__(self, duration):
        self.data=np.zeros((round(SR*duration),2),np.float32)

    def add(self,t,x,volume=1,pan=0):
        i=round(t*SR)
        if i<0:
            x=x[-i:]
            i=0
        if i>=len(self.data):
            return
        n=min(len(x),len(self.data)-i)
        if n<=0:
            return
        self.data[i:i+n,0]+=x[:n]*volume*sqrt(1-pan)
        self.data[i:i+n,1]+=x[:n]*volume*sqrt(1+pan)

    def tone(self,t,f0,f1,dur,vol,pan=0,decay=3,mod=0):
        a=timebase(dur)
        freq=np.linspace(f0,f1,len(a))+mod*np.sin(TAU*10*a)
        x=np.sin(TAU*np.cumsum(freq)/SR)*np.exp(-decay*a/dur)*np.minimum(1,a*500)
        self.add(t,x*np.minimum(1,(dur-a)*100),vol,pan)

    def swish(self,t,d=.28,v=.18,p=0):
        a=timebase(d)
        hiss=normalize(filter_audio(rng.normal(size=len(a)),210,2950))
        env=np.maximum(0,np.sin(pi*a/d))**2
        self.add(t,hiss*env,v,p)
        self.tone(t+d*.18,460,74,d*.65,v*.21,p,1)

    def tap(self,t,p=0,v=.15):
        a=timebase(.075)
        x=filter_audio(rng.normal(size=len(a)),700,6500)*np.exp(-100*a)
        self.add(t,normalize(x),v,p)
        self.tone(t,690,255,.045,v*.67,p,4)

    def pop(self,t,p=0,v=.14,k=1):
        self.tone(t,350*k,1340*k,.11,v,p,4)
        self.tone(t+.009,650*k,1820*k,.07,v*.33,p,5)

    def glass(self,t,p=0,v=1):
        self.tap(t,p,.24*v)
        self.tone(t,170,73,.13,.19*v,p,6)
        for j in [0,.047,.153,.22]:
            k=rng.uniform(.9,1.15)
            for freq,amp in [(1510,.075),(2321,.044),(3290,.027),(4488,.02)]:
                self.tone(t+j,k*freq,k*freq,.19,amp*v*(1-j*3),p,6)

    def drink(self,t,d,p):
        a=timebase(d)
        breath=filter_audio(rng.normal(size=len(a)),1250,4700)
        lfo=np.sin(TAU*(14*a+4*a**2))
        x=normalize(breath*(1+.55*lfo)*np.sin(pi*a/d))
        self.add(t,x,.20,p)
        w=np.cumsum(640+430*a/d+60*lfo)/SR
        self.add(t,np.sin(TAU*w)*np.sin(pi*a/d)**2,.026,p)
        for n in np.arange(0,d-.02,.045):
            k=rng.uniform(.55,1.75)
            self.tone(t+n,395*k,819*k,.049,.052,p,3)
        self.tone(t+d,225,99,.105,.095,p,2)
        self.tone(t+d+.085,130,365,.09,.09,p,2)

    def zip(self,t,p):
        self.tone(t-.13,160,620,.20,.12,p*.35,1,29)
        self.swish(t-.03,.44,.35,p)
        self.tone(t+.046,750,58,.28,.09,p,2)
        self.tone(t+.095,122,41,.44,.22,p,4)
        for i in range(8):
            self.tap(t-.13+i*.036,p*i*.1,.12)

    def note(self,t,midi,d,amp,kind='mallet',pan=0):
        # A set of original short, plucked and struck sounds.
        a=timebase(d)
        f=440*2**((midi-69)/12)
        phase=TAU*f*a
        spec={'mallet':[(1,1,6),(2,.23,8),(3.99,.29,20),(7.1,.11,32)],
              'bass':[(1,1,4),(2,.43,10),(3,.22,16),(4,.18,19)],
              'pick':[(1,1,5),(2,.4,6),(3,.27,8),(4,.25,15),(5,.1,16)]}[kind]
        wav=sum(b*np.sin(phase*k+.05*k*np.sin(TAU*a*5))*np.exp(-dec*a/d) for k,b,dec in spec)
        wav*=np.minimum(1,a*260)*np.minimum(1,(d-a)*40)
        self.add(t,wav,amp,pan)
        self.add(t+.116,wav,amp*.082,-pan)


def score(m,a,b,vol=.04,phrase=0):
    # Short syncopated cues. Keep the punchlines dry.
    beat=60/129
    chords = [(41,57,60,67),(38,57,60,65),(43,58,62,65),(36,58,62,64)]
    tunes=[[(0,77),(.75,81),(1.25,84),(2.50,79),(3.25,81)],
           [(.5,74),(1,77),(1.75,81),(2.5,84),(2.75,86),(3.5,81)],
           [(0,82),(1.25,79),(1.75,77),(2,74),(3.25,70)],
           [(.25,72),(.75,76),(1.5,79),(2.5,82),(3,81),(3.5,79)]]
    for bar in range(ceil((b-a)/4/beat)):
        i=(bar+phrase)%4
        root,*chord=chords[i]
        for step in [0,.5,1,1.5,2,2.5,3,3.5]:
            time=a+beat*(bar*4+step)
            if time>b-.10:
                continue
            if step in (0,2,3.5):
                m.note(time,root+{0:0,2:7,3.5:12}[step],.48,vol*.98,'bass')
            if step in (.5,1.75,2.5,3):
                for k,n in enumerate(chord):
                    m.note(time+k*.013,n,.24,vol*.36,'pick',-.25)
            if step in (1,3):
                m.tap(time,.32,vol*.47)
            m.add(time,normalize(filter_audio(rng.normal(size=2600),5850,9100))*np.exp(-np.arange(2600)/560),vol*.43,.27)
        for delay,midi in tunes[i]:
            qt=a+beat*(bar*4+delay)
            if qt<b-.12:
                m.note(qt,midi,.44,vol*.81,'mallet',.19)


def assemble(lines,takes,frames):
    D=frames/FPS
    m=Mix(D)
    def at(k): return lines[k]['start']
    def end(k): return lines[k]['end']
    # Quiet outdoor air, chirps and the distant motor of a passing scooter.
    for pos in (-.72,.72):
        hiss=filter_audio(rng.normal(size=len(m.data)),160,2600)
        m.add(0,hiss,.004,pos)
    for p,t in [(-.24,.26),(-.45,at('order')-.53),(.47,end('confused')+.08),(-.58,end('walk')+1.11),(.5,end('distance')+.23)]:
        for j in range(2):
            m.tone(t+j*.15,2266+j*123,3510-j*220,.105,.020,p,1.7,131)
    for t in [1.52,at('confused')-.2,at('bath')-.56]:
        v=timebase(2.35)
        ph=TAU*(93*v-4*v**2)+.3*np.sin(TAU*12*v)
        m.add(t,(np.sin(ph)+.34*np.sin(2*ph)+.15*np.sin(4*ph))*np.sin(pi*v/2.35)**2,.009,-.43)
    score(m,.12,INTRO,.092)
    score(m,INTRO,at('order2'),.024)
    score(m,at('black'),end('double')+2.55,.031,1)
    score(m,at('told'),at('no')-.05,.024,2)
    score(m,at('price'),end('bath')-.18,.018)
    m.swish(.03,.29,.16)
    m.pop(.24,-.2,.14,1.45)
    m.pop(.51,.21,.15,.9)
    m.swish(INTRO-.40,.37,.22)
    m.pop(at('confused')-.37,-.4,.115,.75)
    m.tone(end('confused')+.02,260,118,.49,.065,-.2,2,50)
    for k,d in [('milk',2.15),('black',1.90)]:
        t=end(k)
        m.swish(t-.09,.32,.21,.29)
        m.glass(t+.25,.13)
        m.drink(t+.57,d-1.18,-.20)
        m.glass(t+d-.23,-.20,.73)
    t=end('double')
    for i in range(2):
        z=t+1.20*i
        m.swish(z-.01,.21,.21,-.2+i*.41)
        m.glass(z+.19,.1)
        m.drink(z+.32,.49,-.24)
        m.glass(z+.99,.03,.7)
        m.note(z+.94,79+5*i,.33,.095)
    m.tone(t+2.39,105,589,.51,.063,-.2,1,40)
    m.tone(at('yellow')-.11,200,137,.49,.054,0,2,61)
    for n,tm in enumerate([end('yellow')-1.05,end('yellow')-.82,end('yellow')-.59,end('yellow')+.10]):
        m.note(tm,[88,93,96,100][n],.64,.057,'mallet',(-1)**n*.38)
    m.swish(at('beg')-.36,.32,.205)
    m.pop(at('pw')-.09,.3,.11,.85)
    for i in range(10):
        m.tap(at('spell')+.05+i*.145,-.07,.071)
    m.note(end('spell')+.29,76,.45,.115)
    m.note(end('spell')+.41,83,.69,.092)
    m.zip(end('walk')+.29,-.51)
    m.zip(end('pay')+.63,.5)
    for j in range(3):
        m.pop(at('price')-.33+j*.16,-.53,.065,1.08+j*.48)
    m.pop(end('soap')+.13,-.35,.095,1.25)
    m.note(end('distance')+.095,48,.32,.08,'pick')
    m.pop(end('oneway')+.37,.04,.145,1.4)
    tail=frames/FPS-OUTRO
    m.zip(tail-.72,-.4)
    score(m,tail,D-.46,.084,3)
    for j,midi in enumerate([53,60,65,69,77]):
        m.note(D-.66+j*.042,midi,.56,.065,'pick',-.22+j*.11)
    # Speech stays out front. Very short early reflections soften the booth sound.
    for start,x,p in takes:
        m.add(start,x,.99,p)
        m.add(start+.037,x,.046,-p)
        m.add(start+.071,x,.024,-p)
    m.data[:1300]*=np.linspace(0,1,1300)[:,None]
    m.data[-7200:]*=np.linspace(1,0,7200)[:,None]
    sf.write(BUILD/'mix.wav',np.tanh(m.data*1.19)*.94,SR,subtype='PCM_24')


def write_metadata(lines,frames):
    (BUILD/'timeline.json').write_text(json.dumps({'frames':frames,'lines':lines},ensure_ascii=False),encoding='utf-8')
    cues=['WEBVTT','']
    for line in LINES:
        item=lines[line.key]
        name=CAST[line.actor][0]
        cues.extend([clock(item['start'])+' --> '+clock(item['end']+min(.22,line.gap*.75)),
                     f'<v {name}>'+line.words.replace('|','\n')+'</v>',''])
    (WEB/'assets'/(SLUG+'.vtt')).write_text('\n'.join(cues)+'\n',encoding='utf-8')


if __name__=='__main__':
    BUILD.mkdir(exist_ok=True)
    lines,takes,frames=voice_data()
    write_metadata(lines,frames)
    assemble(lines,takes,frames)
    print('Duration',frames/FPS,'seconds at',FPS,'fps')
