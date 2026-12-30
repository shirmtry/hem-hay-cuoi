"""Scenery for the short stories. Static scenery is cached independently of the actors."""
from alley import *
from math import atan2, degrees

PALETTES=[('#fcaf35','#ff6848','#ffcf55','#6be4cf'),('#75e9cb','#146e8c','#43b6ae','#ffcd4b'),
          ('#ffe6a9','#e95259','#ff9558','#72ecdd'),('#d6dcff','#664bad','#b190eb','#ffd048'),
          ('#cfff94','#20a081','#81cd61','#ffd24d'),('#ffcdaa','#eb6188','#fd986e','#85fae1'),
          ('#9bfcfc','#4583ca','#63bace','#fff47a'),('#fff7ab','#e5a12e','#fbcb4d','#ff7f65')]


def cloud(s,x,y,k=1,c='#fffbdf'):
    with s.place(x,y,0,k):
        for a,b,r in [(-97,1,26),(-61,-14,40),(-16,-35,61),(42,-17,49),(85,-3,25)]:
            s.dot(a,b,r,c)
        s.box(-99,-12,190,38,c,14)


def towers(s,night=False,seed=0):
    r=random.Random(seed)
    for i in range(12):
        h=r.randint(183,484)
        y=630-h
        x=i*157-112
        c=r.choice(['#465884','#565586','#423c6d','#353761']) if night else r.choice(['#fdc17c','#94cab0','#efe0a2','#faa175','#99c6c8'])
        s.box(x,y,164,h,c,3,'#595575' if night else '#b68665',3)
        s.box(x-4,y-10,171,18,'#8c5575' if night else '#d48466',3)
        s.box(x+25,y-32,35,22,c,2)
        for ix in range(3):
            for iy in range(int(h/72)):
                s.box(x+14+ix*47,y+22+iy*66,35,42,('#ffcf73' if r.random()<.4 else '#292b59') if night else '#6d9d9a',3)
                s.box(x+14+ix*47,y+24+iy*66,35,5,'#edab6c' if night else '#fff4c2')
        s.box(x+123,y+8,39,h,'#241c501e')


def tree(s,x,y,k=1,pink=False):
    r=random.Random(int(x+27*y))
    with s.place(x,y,0,k):
        s.shape('M -42 16 Q -11 -100 -64 -311 L -38 -320 L -1 -223 L 7 -380 L 36 -377 L 31 -259 L 105 -347 L 129 -326 Q 12 -230 47 8 Z','#9d5945','#653b36',5)
        for j in range(5):
            for i in range(7):
                u=i*52-170+r.uniform(-20,20)
                v=-277-j*42+abs(i-3)*26+r.uniform(-27,13)
                col=(['#ed6b69','#f89c84','#ffb69d','#ffe1ab','#fda486'] if pink else ['#237661','#418958','#74ac4c','#9bca50','#bcda58'])[j]
                s.dot(u,v,r.uniform(43,81),col)
                s.e(u+33,v,14,7,'#fcfa915c')


def fence(s,y):
    s.box(-10,y,1630,24,'#fcda98',5,'#c5895a',4)
    for i in range(28):
        s.box(i*62,y-53,42,215,'#ffe6b3',11,'#cc9c6b',4)
        s.line(i*62+8,y-33,i*62+8,y+5,'#fffed8',5)


def palm(s,x,y,k=1):
    with s.place(x,y,0,k):
        s.shape('M -38 10 Q 43 -209 10 -401 L 48 -410 Q 83 -217 18 12 Z','#b97445','#754633',6)
        for i in range(8):
            s.line(4+22*sin(i/4),-38-i*44,26+19*sin(i/4),-39-i*44,'#734435',4)
        for j in range(9):
            with s.place(27,-399,-76+41*j,.82+(j%3)*.17):
                s.shape('M 0 0 Q 81 -145 223 -34 Q 169 -49 157 -38 L 138 -61 L 134 -37 L 79 -24 L 60 -39 L 59 -19 Z',('#087567','#37a669','#8abb4a')[j%3],'#16634b',4)
        for a,b in [(-6,-386),(43,-363),(16,-344)]:s.dot(a,b,21,'#98a241','#77502c',4)


def window(s,x,y,w,h,seed,night=False):
    with s.place(x,y):
        s.box(-23,-20,w+48,h+49,'#5e3941',14)
        s.box(-16,-14,w+33,h+34,'#ffecbd',10)
        s.box(0,0,w,h,grad(0,0,0,h,'#313670' if night else '#70d7df','#ffe9ad'),8,'#784342',6)
        with s.clip(sk.Rect.MakeXYWH(0,0,w,h)):
            cloud(s,w*.22,h*.41,.75)
            cloud(s,w*.82,h*.25,.45)
            with s.place(-50,h-379,0,.71,.6): towers(s,night,seed)
            s.poly([(w*.48,0),(w*.75,0),(w*.38,h),(w*.13,h)],'#ffffff3a')
        s.box(w*.5-9,0,19,h,'#ffde9d',3,'#834b42',4)
        s.box(-5,h*.58,w+10,14,'#ffdfa8',2,'#8c573f',3)
        s.box(-37,h+12,w+76,31,'#b9613e',8,'#6b4040',5)


def wall_art(s,x,y,seed,rot=0):
    with s.place(x,y,rot):
        s.box(-123,-103,246,206,'#b96643',14,'#733b38',5)
        s.box(-112,-92,224,184,'#ffedb9',6,'#e6a26b',6)
        s.box(-95,-75,190,150,'#7acccb',3)
        s.dot(38,-29,32,'#ffd447')
        s.poly([(-95,40),(-10,-31),(57,35),(95,4),(95,75),(-95,75)],'#19766a')
        s.poly([(-95,49),(50,6),(95,32),(95,75),(-95,75)],'#75b55d')
        s.poly([(-55,74),(5,36),(55,74)],'#ffcb78')


def lamp(s,x,y,c):
    with s.place(x,y):
        s.line(0,0,0,-244,INK,6)
        s.dot(0,38,36,'#ffef9c','#ae6339',4)
        s.shape('M -93 33 Q -87 -53 0 -49 Q 86 -48 92 33 Z',c,INK,6)
        s.line(-84,26,84,26,'#ffc866',8)
        s.box(-28,-68,55,21,'#a25235',6,INK,5)


def room(s,place,n):
    a,b,c,d=PALETTES[n%8]
    s.box(0,0,W,H,grad(0,20,0,710,a,'#ffefa9'))
    for x in range(10,1610,78):
        s.box(x,0,37,668,'#fffee528')
    s.box(0,474,W,225,'#b48161')
    s.box(0,477,W,213,'#9ec299')
    s.box(0,459,W,29,'#ca6a46',4,'#87433c',4)
    if place=='home':
        window(s,48,69,576,422,n)
        wall_art(s,1191,203,n,-5)
        for d1 in (-1,1):
            with s.place(330+286*d1,0,0,-d1,1):
                s.shape('M -24 29 L 198 29 Q 158 284 56 351 L 109 559 L -29 559 Z',b,'#65364d',6)
                s.trace('M 109 35 Q 63 302 20 343',c,14)
                s.box(-24,336,92,24,'#ffbb47',8,INK,4)
        s.line(9,34,673,34,'#633639',13)
        lamp(s,792,109,'#eb5745')
        s.box(20,528,1047,220,'#fb7460',54,'#84474c',6)
        plant(s,1492,591,n,1.73)
    elif place=='office':
        window(s,86,69,890,434,n)
        s.box(1075,42,455,324,'#efe2b2',14,'#985333',12)
        r=random.Random(n)
        for i in range(6):
            with s.place(1169+i%3*131,128+i//3*137,r.uniform(-8,8)):
                s.box(-50,-50,105,103,[YELLOW,'#ffa397','#86cebf'][i%3],6)
                s.dot(0,-40,7,'#b94c55')
                for j in range(3):s.line(-31,-15+j*18,26-(j%2)*18,-15+j*18,'#4844729c',4)
        plant(s,98,612,n,1.30)
        s.box(1305,394,311,294,'#7b889d',9,'#554352',6)
        for i in range(3):
            s.box(1319,407+i*81,264,74,'#acc1c8',7,'#574a60',4)
            s.box(1415,424+i*81,65,15,'#ffeed9',4,'#797576',3)
    elif place=='kitchen':
        for i in range(18):
            for j in range(7):
                s.box(i*91,144+j*78,91,78,['#8cceb2','#98d3b4','#b3ddba'][(i+j)%3],2,'#679b85',2)
        for i in range(7):
            s.box(i*238,-41,237,202,'#ffbd6b',9,'#7e433a',6)
            s.box(i*238+13,-22,207,165,'#ffd488',9,'#e18847',4)
            s.box(i*238+71,114,86,12,'#8f5552',5,INK,3)
        s.line(333,215,1258,215,'#674045',14)
        for i in range(6):
            x=383+i*158
            s.line(x,215,x,301,'#75483f',16)
            s.dot(x,328,43 if i%2 else 57,['#fbaa37','#b15a49','#218481'][i%3],INK,5)
            s.dot(x,328,30 if i%2 else 43,'#493d50')
        plant(s,1488,592,n,1.1)
        window(s,49,215,277,265,n)
    else:
        for i in range(28):
            s.box(i*60,0,60,645,grad(i*60,0,i*60+60,0,'#8b3152','#d95458','#9d324f'))
        s.box(338,28,920,626,grad(0,0,0,661,'#58b7c3','#c7e7b7'),27,INK,6)
        for x in [145,1442]:
            s.line(x,119,x,672,INK,15)
            s.dot(x,231,108,'#fff3ba',INK,10)
            s.dot(x,231,85,'#ffec83','#ffb359',8)
            s.star(x,231,72,WHITE)
        for i in range(9):
            s.star(400+i*99,47+117*sin(i*.391),24,'#ffdf5d',INK,4,5,.5)


def outdoors(s,place,n):
    dark=place=='night'
    s.box(-1,-1,1602,904,grad(0,0,0,582,'#27214f' if dark else '#73cddc','#a071a1' if dark else '#b7ede3','#ffdb97'))
    if dark:
        r=random.Random(n)
        for j in range(118):
            s.star(r.random()*1600,r.random()*490,r.random()*7+1,'#fff7cb')
        s.dot(764,148,97,'#fff2aa')
        s.dot(807,118,82,'#423866')
    else:
        s.dot(809,138,83,'#fff691')
        for i in range(5):
            cloud(s,96+i*337,100+63*(i%3),.60+.42*(i%2))
    if place=='beach':
        s.box(0,334,1600,362,grad(0,328,0,600,'#2f9cb8','#4bd4cd','#9fe0bd'))
        s.box(0,540,1600,178,'#ffdf9a')
        s.trace('M -10 541 Q 329 490 711 542 Q 1261 588 1612 522','#fff9cf',22)
        s.poly([(688,394),(921,394),(870,430),(722,430)],'#b15239',INK,4)
        s.line(811,201,811,394,'#784542',8)
        s.poly([(801,220),(801,377),(694,377)],'#fff4cf','#c87943',5)
        s.poly([(821,250),(821,372),(921,372)],'#f9664b','#a64642',5)
        palm(s,70,554,1.21)
        with s.place(1600,0,0,-1,1):palm(s,78,627,1.18)
    elif place=='park':
        for i in range(6):s.e(i*336,520,331,197+103*sin(i+1),'#78be80' if i%2 else '#9fcf78')
        s.box(0,500,W,218,'#bada6d')
        fence(s,504)
        tree(s,107,559,1.36,n%2==1)
        tree(s,1491,540,1.29,n%2==0)
        tree(s,1017,557,.65)
        for i in range(24):
            x=i*72
            s.dot(x,617+7*sin(i),39+(i%3)*15,['#46954e','#66af56','#439764'][i%3])
            s.dot(x-8,586+cos(i)*12,11,CORAL if i%2 else '#fff9a8')
            s.dot(x-8,586+cos(i)*12,4,YELLOW)
    else:
        towers(s,dark,n)
        s.box(0,544,W,182,'#796681' if dark else '#9293a1')
        for i in range(13):s.box(i*144,583,88,9,'#ffda89',4)
        for i in range(2):
            s.trace(f'M -50 {45+37*i} Q 781 {305+40*i} 1655 {22+43*i}','#494054',4)
        if place in ('market','street'):
            tree(s,62,553,1.12)
            tree(s,1494,528,1.33)
        if place=='market':
            s.img(canopy(),0,0,W,170)
            for side in (-1,1):
                with s.place(800+side*693,458):
                    for j in range(3):
                        for k in range(4-j):
                            s.dot(k*60-102+j*31,79-50*j,35,['#bfe141','#ff9643','#f6634b'][j],'#7d4535',4)
                    s.box(-156,85,294,129,'#c38242',6,'#743637',8)
                    for k in range(3):s.line(-152,116+36*k,136,116+36*k,'#764536',4)
        if dark:
            for x in (97,1504):
                s.box(x-8,170,16,475,'#433044',4,INK,4)
                s.dot(x,172,115,radial(x,172,115,'#fff281c2','#ffcf4900'))
                s.box(x-47,105,94,125,'#ffe870',13,INK,7)
                s.poly([(x-72,107),(x,33),(x+72,107)],'#913f63',INK,7)


@lru_cache(2)
def environment(place,n):
    s=Stage(2240,1260)
    if place in ('office','home','studio','kitchen'):room(s,place,n)
    elif place=='cafe':
        s.img(scenery())
        sign(s,781,207,0)
        s.img(canopy(),0,-10,1600,170)
    else:outdoors(s,place,n)
    r=random.Random(n)
    for i in range(800):
        s.dot(r.random()*1600,r.random()*666,1.9*r.random(),r.choice(['#f9ffdb1d','#6c29220b']))
    return s.snapshot()


def atmosphere(s,e,t):
    s.img(environment(e.place,e.n))
    if e.place=='beach':
        for i in range(27):
            x=(i*279+28*t)%1665-65
            y=350+(i*137)%168+6*sin(3*t+i)
            s.line(x,y,x+32+14*sin(t*2+i),y,'#fff6cead',4)
    if e.place in ('beach','park','street'):
        for i in range(3):
            x=(177*i+51*t)%1760-84
            with s.place(x,82+i%3*38+19*sin(t*2+i),0,.88):
                y=round(-19*sin(7*t+i))
                s.trace(f'M -28 {y} Q -12 -12 0 0 Q 12 -12 28 {y}','#3f5560',4)
    if e.place=='night':
        for i in range(12):s.star(134*i+54,33+i*67%372,6+6*sin(i+4*t),WHITE)
    for i in range(11):
        x=(i*227+21*t+16*sin(t+i))%1664
        y=(614+i*89-29*t)%704
        s.dot(x,y,2.9+.49*(i%3),fade('#fff9b3',.34+.31*sin(2*t+i)))


@lru_cache(8)
def desk(place):
    s=Stage(2240,378)
    if place in ('cafe','home','market','kitchen'):
        s.img(counter(),0,0,W,270)
        if place=='kitchen':
            for x in range(0,1650,80):s.box(x,178,80,92,'#8fcac1',4,'#f7eac3',3)
    else:
        a,b,c={
            'office':('#ffc690','#da936c','#9e544c'),'park':('#ecac58','#d48545','#a25931'),
            'beach':('#90dcda','#3daeae','#257988'),'street':('#d7d3cb','#bfb4b9','#988692'),
            'night':('#8799be','#666c98','#433e76'),'studio':('#ffbda4','#dc735c','#a54852')
        }[place]
        s.box(-4,2,1608,270,c,0,INK,6)
        s.box(-5,3,1610,149,grad(0,0,0,150,a,b),0,INK,6)
        s.line(0,12,W,12,'#fffbc072',6)
        s.line(0,163,W,163,'#fffcc354',5)
        for i in range(24):
            x=i*77
            s.line(x,188,x,286,'#31264452',7)
            s.line(x+12,187,x+12,286,'#ffdda334',5)
            y=22+i*53%114
            s.line(x-10,y,x+62,y,'#ffedbd60',3)
    return s.snapshot()
