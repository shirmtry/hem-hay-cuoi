"""Shot list, camera moves, and offline H.264 renderer for episode 1."""
import argparse
import os
import subprocess
import time
from graphics import *
from story import SLUG, WEB, VIDEO, INTRO

# Each entry defines a cut and a small motivated camera move. Room coverage and
# reaction shots deliberately keep both eye lines on the same side of the axis.
SHOTS=[
    (0,'title',0,0,1,0),
    (INTRO-.42,'wide',800,450,1.005,.04),
    (at('ask')+1.28,'cat',519,399,1.46,.095),
    (at('order')-.13,'duck',1122,386,1.69,.05),
    (at('milk')-.16,'wide',800,440,1.07,-.05),
    (end('milk')-.12,'serve',757,545,1.52,.05),
    (end('milk')+.51,'sip',528,451,1.40,.08),
    (at('again')-.12,'wide',795,448,1.01,.052),
    (at('order2')-.15,'duck',1105,376,1.58,.09),
    (end('order2')+.08,'cat',555,375,1.55,.095),
    (at('black')-.1,'wide',800,450,1.01,.045),
    (end('black')-.06,'serve',760,555,1.66,.026),
    (end('black')+.49,'sip',539,455,1.49,.081),
    (at('now')-.13,'wide',800,440,1.035,.05),
    (at('order3')-.08,'duck',1112,345,1.83,.17),
    (at('double')-.05,'cat',538,346,1.65,-.087),
    (end('double')-.04,'sip',563,464,1.35,.13),
    (end('double')+1.13,'sip',519,458,1.55,.2),
    (end('double')+2.34,'cat',436,355,2.07,-.33),
    (at('yellow')-.1,'wide',800,427,1.082,-.061),
    (end('yellow')-1.12,'gold',0,0,1,0),
    (at('beg')-.20,'cat',541,374,1.51,.18),
    (at('told')-.14,'duck',1080,370,1.53,.06),
    (at('pw')-.12,'wide',800,450,1.015,.04),
    (at('spell')-.23,'phone',0,0,1,0),
    (at('connected')-.11,'cat',506,405,1.49,.04),
    (at('ride')-.09,'wide',800,446,1.03,-.019),
    (at('no')-.11,'cat',456,352,1.86,.092),
    (end('walk')-.09,'wide',800,450,1.035,-.03),
    (at('pay')-.14,'duck',1037,397,1.39,.13),
    (end('pay')+.03,'wide',800,450,1.01,.02),
    (at('soap')-.10,'duck',1104,371,1.54,.09),
    (end('soap')-.42,'cat',539,369,1.51,.04),
    (at('near')-.12,'wide',800,439,1.05,-.037),
    (at('distance')-.12,'cat',569,365,1.53,.061),
    (at('both')-.19,'duck',1150,370,1.81,.13),
    (at('oneway')-.14,'cat',501,370,1.71,-.06),
    (end('oneway')-1.03,'wide',800,444,1.056,-.045),
    (TAIL,'end',0,0,1,0),
]


def shot(t):
    i=bisect_right([q[0] for q in SHOTS],t)-1
    a,name,x,y,z,zoom=SHOTS[i]
    b=SHOTS[i+1][0] if i+1<len(SHOTS) else DURATION
    u=ramp(t,a,b)
    z+=zoom*(u*.74+.26*smooth(u,0,.62))
    x+=9*sin(1.72*t)*u
    y+=6*sin(t*2.4)*u
    if name=='wide':
        for trigger in (LAUNCH,RETURN,LEAVE):
            kick=swing(t,trigger,.57,45)
            z+=.046*abs(kick)
            x+=27*kick
            y+=15*kick
    x=clamp(x,800/z,1600-800/z)
    y=clamp(y,450/z,900-450/z)
    return name,x,y,z


def draw(s,t,subs=True):
    name,x,y,z=shot(t)
    if name=='title':
        opening(s,t)
    elif name=='phone':
        phone_pov(s,t)
    elif name=='gold':
        hallucination(s,t)
    elif name=='end':
        close(s,t)
    else:
        with s.place(800-x*z,450-y*z,0,z):
            counter_scene(s,t)
        emphasis(s,t)
    for beat in (INTRO-.42,at('spell')-.23,at('beg')-.2,TAIL):
        u=(t-beat)/.37
        if -.5<u<.5:
            with s.place(800+2450*u,450,14):
                s.box(-193,-790,431,1570,INK)
                s.box(-166,-780,378,1560,YELLOW)
                s.box(-110,-770,68,1540,CORAL)
                s.box(6,-770,27,1540,CREAM)
    if subs and t<TAIL:
        captions(s,t)


def frame(t,w=1920,subs=True):
    stage=Stage(w,w*9//16)
    draw(stage,t,subs)
    return stage


def encode(w,quality,preset,preview):
    target=BUILD/'preview.mp4' if preview else VIDEO/(SLUG+'.mp4')
    target.parent.mkdir(parents=True,exist_ok=True)
    pending=BUILD/(target.stem+'.pending.mp4')
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra',
         '-s',f'{w}x{w*9//16}','-framerate',str(FPS),'-i','-','-i',str(BUILD/'mix.wav'),
         '-map','0:v:0','-map','1:a:0','-c:v','libx264','-crf',str(quality),'-preset',preset,
         '-threads','7','-pix_fmt','yuv420p','-tune','animation','-g',str(FPS*2),
         '-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-c:a','aac','-ar','48000','-b:a','192k','-af','volume=1dB','-metadata:s:a:0','language=vie',
         '-metadata','title=Hẻm Hay Cười • Tập 01 – Mật khẩu Wi-Fi','-metadata','artist=Hẻm Hay Cười',
         '-movflags','+faststart',str(pending)]
    start=time.monotonic()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=4*1024*1024) as proc:
        for n in range(FRAMES):
            img=frame(n/FPS,w).snapshot()
            if img.colorType()!=sk.ColorType.kBGRA_8888_ColorType:
                raw=img.toarray(colorType=sk.kBGRA_8888_ColorType).tobytes()
            else:
                raw=img.tobytes()
            proc.stdin.write(raw)
            if n%96==0:
                print(f'{n}/{FRAMES}   {time.monotonic()-start:.1f} seconds',flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('ffmpeg failed')
    os.replace(pending,target)
    print(target,target.stat().st_size,'bytes',flush=True)


def art():
    s=Stage(1920,1080)
    opening(s,1.46,True)
    s.save(WEB/'assets'/'poster.webp',92)
    s.save(BUILD/'poster.jpg',96)
    for name,fun,face_info in [('mit',cat_head,'grin'),('mo',duck_head,'smug')]:
        s=Stage(512,512,512)
        with s.place(256,281,-4 if name=='mit' else 4,.95):
            fun(s,.65,face_info)
        s.save(WEB/'assets'/(name+'.webp'),93)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--art',action='store_true')
    args=parser.parse_args()
    art()
    if not args.art:
        encode(960,22,'veryfast',True) if args.preview else encode(1920,16,'fast',False)
