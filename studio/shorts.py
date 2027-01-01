"""Render the annotated comedy shorts. One offline job, no video service required."""
import argparse, json, os, subprocess, time, sys, re, traceback
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path
from objects import *
from places import atmosphere, desk, PALETTES, environment, lamp
from series import season
from story import VIDEO, BUILD, FPS, CAST
from titles import rays, sticker
from action import motion, focal
from beats import SPECIAL, custom

HEAD=2.15
CODA=2.20
RESOLUTION=1920


def fit(word,size,width,face='round'):
    return int(min(size,size*width/max(measure(word,size,face),1)))


@lru_cache(1024)
def pair(text,size,width,face):
    if '|' in text:return text.split('|')
    if measure(text,size,face)<=width:return [text]
    def score(v):
        a,b=v
        start=0 if a[-1] in '?!.,…' else .18*width
        return start+abs(measure(a,size,face)-measure(b,size,face))+max(0,measure(a,size,face)-width)*4+max(0,measure(b,size,face)-width)*4
    parts=[(text[:i],text[i+1:]) for i,c in enumerate(text) if c==' ']
    return min(parts,key=score) if parts else [text]


def bubble_text(s,words,who):
    lines=pair(words,49,1320,'bevietnampro')
    size=min(fit(v,49,1340,'bevietnampro') for v in lines)
    w=max(measure(v,size,'bevietnampro') for v in lines)
    h=60*len(lines)+27
    y=858-h
    s.box(800-w*.5-43,y,w+86,h,'#21172af2',26)
    s.box(800-w*.5-28,y+18,8,h-36,YELLOW if who=='mit' else '#71ebcf',4)
    for j,v in enumerate(lines):s.label(v,810,y+60+59*j,size,WHITE,'bevietnampro')


def intro(s,e,t,poster=False):
    a,b,c,d=PALETTES[e.n%8]
    rays(s,t,a,b,c,800,384,20+e.n%6)
    # Poster composition shifts the left-right focus with each episode.
    flip=1 if e.n%4 in (0,1) else -1
    face=e.cues[0][0]
    for side in (-1,1):
        u=pop(t,.025 if side==flip else .16,.48,.77)
        x=800+side*(532+411*(1-u))
        y=548+20*sin(3*t+side)+34*side*flip
        with s.place(x,y,-side*(9+4*sin(3.1*t)),1.17):
            if side<0:
                cat_body(s,0,0,t)
                cat_head(s,t,['shock','joy','grin','worry','smug','crazy'][e.n%6],.56 if e.n%4 else 0,.36,(1,-.24))
            else:
                duck_body(s,0,0,t)
                duck_head(s,t,['smug','shock','doubt','joy','stern'][e.n%5],.19 if e.n%3 else 0,.58,(-1,-.08))
    s.box(509,35,582,88,INK,47,CREAM,6)
    s.label('HẺM HAY CƯỜI',800,97,53,WHITE,'bungee')
    for sign in (-1,1):s.star(800+sign*238,78,19,YELLOW,None,4,5,.54,t*.23)
    lines=pair(e.title.upper(),119,748,'bungee')
    max_size=min(fit(v,129,827,'bungee') for v in lines)
    with s.place(797,298 if len(lines)>1 else 333,flip*3.7):
        for j,line in enumerate(lines):
            scale=.43+.57*pop(t,.04+j*.146,.36,1.10)
            with s.place(0,j*(max_size*1.18)+3*sin(4*t),0,scale):
                sticker(s,line,0,0,max_size,CREAM if j==0 else d)
    with s.place(803,628+9*sin(t*4),-4+8*sin(3*t),max(.001,pop(t,.39,.48,1.17))*(.92 if e.prop in ('tea','phone','plant','cake','lift','clock','antenna','umbrella','soda','remote','pot','balloon') else 1.08)):
        item(s,e.prop,t,e.n,False)
    with s.place(800,822,2):
        s.box(-124,-44,248,84,INK,42,CREAM,7)
        s.label(f'TẬP {e.n:02d}',0,17,53,YELLOW,'bungee')
    for j in (-1,1):
        s.star(800+212*j,590+34*j,31+9*sin(4*t+j),WHITE,INK,5,4,.43,t*.41)


def detail(s,e,t,elapsed,words,closeout=False):
    a,b,c,d=PALETTES[(e.n+3)%8]
    rays(s,t,a,b,c,803,416,21)
    text=e.tag if closeout else e.reveal
    k=max(.01,pop(elapsed,-.1,.36,.72))
    y=394 if closeout else 431
    with s.place(803,y+sin(t*4.3)*9,5*sin(t*4),k*(1.56 if closeout else 1.68)):
        s.dot(0,0,156,'#fff5d9',INK,6)
        s.dot(0,0,145,None,'#f5c878',4)
        item(s,e.prop,t,e.n,True)
    for j in (-1,1):
        x=800+j*(670-70*pop(elapsed,-.03,.35,.8))
        with s.place(x,588+19*j+13*sin(t*3+j),j*(-14+3*sin(t*3)),1.13):
            if j<0:
                cat_body(s,0,0,t)
                cat_head(s,t,'grin' if closeout else 'shock',0,.5,(1.29,-.6))
            else:
                duck_body(s,0,0,t)
                duck_head(s,t,'flat' if closeout else 'doubt',0,.54,(-1.32,-.5))
    with s.place(800,126,-3.5,clamp(k,.44,1.05)):
        size=fit(text,110,1300)
        sticker(s,text,0,0,size,WHITE,INK,0,'round')
    if closeout:
        s.box(555,730,490,100,INK,52,CREAM,7)
        s.label(f'HẾT TẬP {e.n:02d}',800,803,59,YELLOW,'bungee')
    for j in range(3):
        for d1 in (-1,1):
            with s.place(800+d1*325,428,(-5+27*j)*d1):
                s.line(d1*12,-29,d1*57,-39,INK,19)
                s.line(d1*12,-29,d1*57,-39,YELLOW,9)


def wink(t,n,d):
    k=t+n*.745+d*.673
    v=k%(2.95+.2*d)
    return max(0,1-abs(v-1.47)/.105,1-abs(k%7.3-3.80)/.105)


def expression(mood,listen,n,i,turn,u,d,op):
    if not listen:return mood
    if turn=='punch' and u>.48:return 'shock' if d==1 else 'panic'
    if mood in ('panic','shock','worry','sad'):return ['doubt','flat','worry'][(n+i)%3]
    if mood in ('stern','flat'):return ['worry','shock','doubt'][(n+i)%3]
    if i>=7:return ['flat','doubt','shock','worry'][(n+i)%4]
    return ['calm','doubt','calm','smug','calm'][(n+i)%5]


def camera(s,e,t,i,cam,who,u,elapsed,after):
    side=-1 if who=='mit' else 1
    if cam in ('wide','action'):
        z=1.009+.039*(smooth(u,0,1) if i%2 else 1-u)
        cx=800+8*sin(2*t)
        cy=448
    else:
        reaction=(cam=='punch' and after>.36)
        if reaction:side=-side
        if reaction:
            z=1.85+.088*sin(9*after)
        elif cam=='punch':z=1.57+.24*smooth(u,.26,.82)+.08*swing(elapsed+.10,0,.46,24)
        else:z=1.48+(e.n+i)%3*.066+.083*(u if i%3 else 1-u)
        cx=800+side*(248+39*(z-1.48)/.4)+11*sin(u*3)
        cy=385+9*cos(t*2.6)
    cx=clamp(cx,800/z,1600-800/z)
    cy=clamp(cy,450/z,900-450/z)
    return s.place(800-cx*z,450-cy*z,0,z)


def actor_pose(e,t,i,d,u,elapsed,after,env,who):
    face,g,cam=e.cues[i]
    listen=(who=='mit')==(d==1)
    op,vowel=(0,.5) if listen else env
    mood=expression(face,listen,e.n,i,cam,u,d,op)
    if not listen and mood in ('joy','grin') and u<.63:mood='calm'
    if i==len(e.lines)-1 and after>.17:
        mood=('shock' if e.n%3 else 'flat') if listen else ['grin','smug','joy'][e.n%3]
    down=(g=='prop' and not listen) or (listen and e.cues[i][1]=='prop' and u>.36)
    look=[-d*(.8+.21*sin(t*3)),.67 if down else .03+.08*cos(t*4)]
    if face=='panic' and not listen:look=[-d*sin(12*t),-.37]
    if not listen and after>.18 and cam=='punch':look=[.02,0]
    jerk=swing(elapsed,-.12,.62,15)
    hop=jerk*(27 if face in ('panic','shock','joy','stern') and not listen else 12)
    hop+=swing(after,.035,.64,16)*(27 if listen and i>=6 else 8)
    shake=5 if mood in ('panic','crazy') else 0
    w=5.7*sin(3.7*t+d)+shake*sin(54*t+e.n)
    lean=0 if listen else (28 if g=='point' else 15)*pulse(u,.0,1,.25)
    x=800+d*(391-lean)+8*sin(t*2.9+d)+shake*sin(t*62)
    y=357+(6 if d<0 else -8)+w-hop-9*op
    tilt=({'doubt':8,'flat':-2,'sad':-9,'worry':9,'joy':-6,'crazy':-9,'smug':-6,'stern':7,'shock':-7,'panic':9}.get(mood,2))*d
    tilt+=d*(2.4*sin(3.6*t)-op*4+jerk*4)
    if listen and cam=='punch' and after>0:
        tilt+=d*23*swing(after,.12,.74,16)
    spread=pulse(elapsed,-.107,max(.45,e_times(e,i)+.18),.21)
    amount=spread*(.16 if listen else 1)
    action=g if not listen else 'rest'
    near=(x-d*(155+65*amount),663-amount*(117+25*sin(t*5)+hop*.63)+4*cos(t*4+d))
    far=(x+d*(164+11*sin(2.5*t)),665-(59*amount if mood in ('shock','joy','panic') else 0))
    return {'x':x,'y':y,'tilt':tilt,'face':mood,'eyes':look,'op':op,'vow':vowel,'action':action,
            'near':near,'far':far,'amt':amount,'listen':listen,'d':d}


def e_times(e,i):
    v=e.track[i]
    return v['end']-v['start']


def body(s,z,t):
    x,y=z['x'],z['y']
    if z['d']==1:duck_body(s,x-3,y-1,t)
    else:cat_body(s,x,y+4,t)


def head(s,z,t,e):
    x,y,d=z['x'],z['y'],z['d']
    f=duck_head if d>0 else cat_head
    with s.place(x,y,z['tilt'],1+.022*z['op'],1-.019*z['op']):
        f(s,t,z['face'],z['op'],z['vow'],z['eyes'],wink(t,e.n,d),-d)
        if e.n==51 and d<0 and t>e.track[14]['start']+1.40:suds(s,t)
        if e.place=='beach' and d<0:
            s.shape('M -211 -122 Q -7 -162 169 -124 L 206 -100 Q -7 -123 -190 -94 Z','#5bcbbf',INK,5)
            s.e(-97,-131,48,24,CORAL,INK,5)
            s.star(-101,-132,20,YELLOW,None,3,5,.6,t*.42)
        if e.place=='office' and d<0:
            s.box(-99,-155,172,44,'#fff3cd',11,INK,4)
            s.label('NHÂN VIÊN',-13,-124,29,'#a43830','round')
        if e.place=='kitchen' and d<0:
            s.shape('M -99 -147 Q -160 -190 -110 -231 Q -90 -243 -64 -232 Q -9 -288 33 -242 Q 134 -260 103 -168 L 96 -120 L -84 -119 Z',WHITE,INK,7)
            s.box(-102,-151,213,40,'#e2faef',13,INK,6)
            for k in (-1,0,1):s.line(k*43,-163,k*49,-189,'#b7d9d6',6)
        if e.place=='night' and d<0:
            s.shape('M -146 -137 Q -77 -269 117 -239 Q 171 -231 214 -146 Q 143 -186 129 -165 Q 34 -112 -146 -137 Z','#7583da',INK,6)
            s.box(-149,-156,283,38,CREAM,15,INK,5)
            s.dot(213,-147,32,CREAM,INK,6)
            s.star(23,-195,23,YELLOW,INK,4,5,.51)


def arms(s,z,t):
    x,y,d=z['x'],z['y'],z['d']
    for k,pt in [(d,z['far']),(-d,z['near'])]:
        arm(s,(x+111*k,y+185),pt,d>0,48 if k==d else 42)
        a=z['action'] if k!=d else 'rest'
        p='open' if a=='prop' else a
        tilt=-d*((35 if p=='open' else 13)*z['amt']+5*sin(t*4))
        paw(s,*pt,-d,tilt,p,d>0,.95)


def scene(s,e,t,i,env,u,elapsed,after):
    ln=e.lines[i]
    face,g,cam=e.cues[i]
    if i in SPECIAL.get(e.n,[]):cam='action'
    if cam=='insert':
        detail(s,e,t,elapsed,ln.words)
        return
    with camera(s,e,t,i,cam,ln.actor,u,elapsed,after):
        atmosphere(s,e,t)
        actors=[actor_pose(e,t,i,d,u,elapsed,after,env,ln.actor) for d in [-1,1]]
        if cam=='action':
            for z in actors:motion(e.n,u,t,z)
        for z in actors:body(s,z,t)
        s.img(desk(e.place),0,630,W,270)
        for z in actors:
            s.e(z['x'],670,169,22,'#60374c37')
            head(s,z,t,e)
        # One shared prop stays on the table between cuts. During a gesture it
        # rises just above the speaker's palm, then settles on a padded arc.
        speaking=actors[0 if ln.actor=='mit' else 1]
        k=speaking['amt'] if g=='prop' else 0
        sx,sy=speaking['near']
        px=mix(800,sx-32*speaking['d'],k)
        py=mix(621,sy-119,k)+5*swing(elapsed,0,.38,24)
        s.e(803,706,118-57*k,15,'#4526374c')
        for z in actors:arms(s,z,t)
        if cam=='action' and e.n in SPECIAL:custom(s,e,t,i,u,actors)
        elif cam=='action':focal(s,e,t,u,actors)
        else:
            with s.place(px,py,k*8*sin(t*5),.76+k*.06):item(s,e.prop,t,e.n,False)
        if e.place=='cafe':phin(s,1498,728,t)
        if e.place=='park':
            with s.place(62,674,0,.64):plant(s,0,0,54)
        if e.n==28 and i>7:
            for j in range(14):
                v0=(t*1.1+j*.518)%1
                bubble(s,390+(-1)**j*(205+j*5),521-v0*408,10+9*sin(t+j))
        if e.n==31:
            for j in range(89):
                x=(j*337-t*144)%1630
                y=(j*716+t*760)%750
                s.line(x,y,x-10,y+35,'#d3f7ff88',3)
    if face in ('shock','doubt','panic','worry','stern','crazy') and elapsed<.96 and cam not in ('wide','action'):
        d=-1 if ln.actor=='mit' else 1
        amp=pop(elapsed,-.08,.26,1.45)*(1-smooth(elapsed,.71,.96))
        if amp>.01:
            with s.place(800-d*347,314,d*13,amp):
                sticker(s,'?' if face in ('doubt','worry') else '!',0,0,154,YELLOW if face!='stern' else CORAL,INK,0,'round')
    if cam=='punch' and after>.36:
        for j in range(3):
            d=-1 if ln.actor=='mit' else 1
            with s.place(800+d*236,205,-d*(24+21*j),1+sin(after*12)*.15):
                s.line(0,-60,0,-112,INK,19)
                s.line(0,-60,0,-112,YELLOW,9)


def prepare(e):
    timeline=json.loads((e.folder/'timeline.json').read_text(encoding='utf-8'))
    e.count=timeline['frames']
    e.duration=e.count/FPS
    e.track=[timeline['lines'][ln.key] for ln in e.lines]
    e.times=[q['start']-.115 for q in e.track]
    return e


def draw_short(s,e,t):
    tail=e.duration-CODA
    if t<HEAD-.25:
        intro(s,e,t)
    elif t>=tail:
        detail(s,e,t,t-tail,'',True)
        if t>e.duration-.22:s.box(0,0,W,H,fade(INK,smooth(t,e.duration-.22,e.duration-.04)))
    else:
        i=max(0,bisect_right(e.times,t)-1)
        info=e.track[i]
        dt=t-info['start']
        after=t-info['end']
        u=ramp(t,info['start'],info['end'])
        idx=round((dt+.022)*FPS)
        lips=info['lips']
        env=(0,.5)
        if 0<=idx<len(lips):
            b=lips[idx]
            a=lips[max(0,idx-1)]
            c=lips[min(len(lips)-1,idx+1)]
            env=(.18*a[0]+.65*b[0]+.17*c[0],clamp((b[1]-.14)*1.56))
        scene(s,e,t,i,env,u,dt,after)
        if -.048<=dt and after<.19:bubble_text(s,info['words'],info['actor'])
    for beat in (HEAD-.25,tail):
        u=(t-beat)/.36
        if abs(u)<.50:
            with s.place(800+2450*u,450,15):
                s.box(-260,-760,520,1520,INK)
                s.box(-232,-757,464,1514,PALETTES[e.n%8][3])
                s.box(-188,-756,77,1512,CREAM)


def artwork(e):
    art=Stage(1024,576)
    intro(art,e,1.15,True)
    art.save(e.poster,87)


def render(e,width=RESOLUTION,force=False,threads=5,gpu=False):
    prepare(e)
    if e.video.is_file() and not force:
        print('Already done',e.n,flush=True)
        return
    artwork(e)
    VIDEO.mkdir(exist_ok=True)
    tmp=e.folder/'render.pending.mp4'
    h=width*9//16
    cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','bgra',
         '-s',f'{width}x{h}','-framerate',str(FPS),'-i','-','-i',str(e.folder/'mix.wav'),
         '-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','18','-tune','animation',
         '-threads',str(threads),'-filter_threads','1','-pix_fmt','yuv420p','-g','48','-vf','scale=out_color_matrix=bt709',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-ar','48000',
         '-b:a','160k','-af','volume=1dB','-metadata:s:a:0','language=vie','-metadata',
         f'title=Hẻm Hay Cười • Tập {e.n:02d} – {e.title}','-metadata','artist=Hẻm Hay Cười','-movflags','+faststart',str(tmp)]
    start=time.monotonic()
    print(f'BEGIN {e.n} {e.title} {e.duration:.2f}s {e.count} frames',flush=True)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=4194304) as proc:
        s=Stage(width,h,gpu=gpu)
        for i in range(e.count):
            draw_short(s,e,i/FPS)
            frame=s.snapshot()
            if frame.colorType()!=sk.kBGRA_8888_ColorType:proc.stdin.write(frame.toarray(colorType=sk.kBGRA_8888_ColorType).tobytes())
            else:proc.stdin.write(frame.tobytes())
            del frame
            if i%240==239:print(f'{i+1} / {e.count}   {time.monotonic()-start:.1f}s',flush=True)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Encoder failed')
    info=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_entries','stream=duration,codec_name,nb_frames,width,height','-of','json',str(tmp)]))['streams']
    assert len(info)==2 and int(info[0]['nb_frames'])==e.count and info[1]['codec_name']=='aac',info
    assert abs(float(info[1]['duration'])-e.duration)<.05
    os.replace(tmp,e.video)
    print(f'RENDERED {e.n} {e.video.name} {e.video.stat().st_size} bytes {time.monotonic()-start:.1f}s',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('lo',type=int)
    p.add_argument('hi',type=int)
    p.add_argument('--force',action='store_true')
    p.add_argument('--width',type=int,default=RESOLUTION)
    args=p.parse_args()
    bad=[]
    for n,e in sorted(season().items()):
        if args.lo<=n<=args.hi:
            try:render(e,args.width,args.force)
            except Exception:
                traceback.print_exc()
                bad.append(n)
    print('Failed:',bad,flush=True)
    sys.exit(int(bool(bad)))
