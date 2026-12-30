"""Episode titles, cutaways, comic timing and captions."""
from performance import *


def rays(s,t,c1='#fff792',c2='#ffac30',accent='#ffdf55',x=800,y=440,n=24):
    s.box(0,0,W,H,radial(x,y,973,c1,c2))
    with s.place(x,y,4*t):
        for j in range(n):
            a=j*2*pi/n
            b=a+.95*pi/n
            s.poly([(0,0),(1350*cos(a),1350*sin(a)),(1350*cos(b),1350*sin(b))],accent)
    for j in range(25):
        x0,y0=(53+j*1763)%1670,(57+j*611)%933
        with s.place(x0,y0+sin(3*t+j)*16,28*t+j*37):
            if j%3:
                s.star(0,0,9+9*(1+sin(t*4+j)),'#fff9c0aa')
            else:
                s.box(-5,-15,10,30,'#ff73579c',4)


def sticker(s,text,x,y,size,fill,edge=INK,angle=0,family='bungee',rim=True):
    with s.place(x,y,angle):
        if rim:
            s.label(text,0,size*.081,size,edge,family,CREAM,size*.25)
        s.label(text,0,size*.075,size,edge,family,edge,size*.15)
        s.label(text,0,0,size,fill,family,edge,size*.137)


def opening(s,t,poster=False):
    rays(s,t,'#fffbc4','#ff9c3f','#ffcd4b')
    # Three independent pops let the cast and lettering land on the intro notes.
    for d in (-1,1):
        a=pop(t,.04 if d<0 else .21,.64,1.02)
        x=800+d*(543+370*(1-a))
        y=529+17*sin(3*t+d)+16*(1-a)
        with s.place(x,y,-d*(11+3*sin(3.3*t)),1.08):
            if d<0:
                cat_body(s,0,0,t)
                cat_head(s,t,'crazy' if not poster else 'shock',.58,.48,(.96,-.12),0)
            else:
                duck_body(s,0,0,t)
                duck_head(s,t,'smug',.05,.5,(-.96,-.12),0)
    with s.place(800,112+15*(1-pop(t,.03,.42)),0,1.0):
        s.box(-266,-51,532,92,INK,46,CREAM,6)
        s.label('HẺM HAY CƯỜI',0,14,52,WHITE,'bungee')
        for d in (-1,1):
            s.star(219*d,-5,17,YELLOW,None,1,5,.55,d*.2)
    k=.66+.34*pop(t,.08,.45,1.24)
    with s.place(792,351+3*sin(4*t),-4,k):
        sticker(s,'MẬT KHẨU',0,0,115,'#fff8d5')
    k=.26+.74*pop(t,.45,.42,1.45)
    with s.place(782,585+6*sin(4*t),-6,k):
        sticker(s,'WI-FI',0,0,194,'#40e2c9')
    with s.place(805,720,3,clamp(pop(t,.54,.38,1.41),.01,1.1)):
        s.box(-131,-50,262,100,'#fa4d43',47,INK,10)
        s.label('TẬP 01',0,21,62,CREAM,'bungee')
    phone_back(s,179,794,-15+5*sin(t*3))
    paw(s,205,844,1,-10)
    iced(s,1380,928,.91,t,0,angle=3*sin(t*4),scale=1.32)
    paw(s,1463,832,-1,11,'rest',True,1.2)
    for d in (-1,1):
        s.star(800+d*358,671,36+8*sin(4*t),WHITE,INK,6,spin=t*.7)
    for n in range(3):
        with s.place(325,258,24*n-63):
            s.line(0,-15,0,-44-12*(n%2),INK,18)
            s.line(0,-15,0,-44-12*(n%2),CORAL,9)
    wifi(s,1312,183,1.62,INK)


def close(s,t):
    u=t-TAIL
    background(s,t)
    s.box(0,0,W,H,'#162e36ab')
    with s.place(784,429+(1-pop(u,-.14,.53,.7))*610,-3+.7*sin(4*t)):
        s.box(-640,-347,1280,718,'#763e31',43,INK,14)
        s.box(-622,-331,1244,682,'#d08642',33,'#f2ae51',8)
        s.box(-595,-303,1190,626,grad(0,-312,0,310,'#086964','#0a4047'),23,INK,9)
        s.box(-571,-280,1142,579,None,20,'#92dfb1',4)
        s.label('CÀ PHÊ CÔ MƠ',0,-165,70,CREAM,'bungee')
        wifi(s,-429,-190,1.1,YELLOW)
        wifi(s,429,-190,1.1,YELLOW)
        s.label('Mật khẩu mới',0,-24,90,'#98f5dc')
        with s.place(0,126,1,max(.001,pop(u,.43,.36,1.36))):
            sticker(s,'nuocloc',0,0,172,YELLOW,INK,-1,'round',False)
            s.trace('M -308 48 Q -8 21 301 48','#ffb65d',10)
        s.label('HẾT TẬP 01',0,259,41,'#f2f8cf','bungee')
    with s.place(1459,697+(1-pop(u,.95,.58))*467,-12,.94):
        duck_body(s,0,0,t)
        duck_head(s,t,'flat',0,.4,(-1,-.16),max(0,1-abs(u-2.22)/.11))
    for j in range(8):
        v=(u*.62+j*.136)%1
        if .01<v<.99:
            bubble(s,95+sin(u*4+j)*100+45*j,972-v*540,(j%4*8+11)*sin(v*pi))
    if u>OUTRO-.30:
        s.box(0,0,W,H,fade(INK,smooth(u,OUTRO-.30,OUTRO-.04)))


def phone_pov(s,t):
    u=t-at('spell')
    rays(s,t,'#ffef88','#f9874d','#ffcf57')
    k=pop(u,-.35,.44,.78)
    with s.place(815,472+8*sin(5*t)+500*(1-k),-3+sin(4*t)*.72,1.05):
        s.box(-366,-592,732,1248,'#49aab1',85,INK,14)
        s.box(-346,-565,692,1226,INK,64,INK,8)
        s.box(-318,-544,636,1180,'#fffcf0',44,INK,6)
        s.box(-319,-578,638,335,'#067572',30)
        s.label('Wi-Fi',0,-302,72,WHITE,'bevietnampro')
        s.trace('M -245 -333 L -265 -319 L -245 -304',WHITE,7)
        wifi(s,-220,-142,1.05,TEAL)
        s.label('Cà phê Cô Mơ',44,-125,53,INK)
        s.line(-262,-67,262,-67,'#d8dacc',4)
        s.label('Mật khẩu',-249,9,46,'#616473','round',None,5,'left')
        s.box(-265,34,535,113,'#eff4e6',20,'#107970',5)
        typed='uonggidiem'[:max(0,min(10,int((u-.05)/.145)+1))]
        length=s.label(typed,-232,109,62,INK,'round',None,1,'left')
        if len(typed)<10 or int(u*4)%2:
            s.line(-225+length,66,-225+length,117,TEAL,4)
        connected=t>end('spell')+.28
        s.box(-265,195,535,100,'#0b8065' if connected else '#df6338',24)
        if connected:
            s.trace('M -190 241 L -173 256 L -148 226',WHITE,9)
        s.label('Đã kết nối' if connected else 'Kết nối',20,260,52,WHITE)
        for row in range(3):
            for j,ch in enumerate(['qwertyuiop','asdfghjkl','zxcvbnm'][row]):
                x=(j-[4.5,4,3][row])*58
                y=348+row*73
                hit=typed and ch==typed[-1] and not connected
                s.box(x-24,y-25,49,64,YELLOW if hit else '#e8eddc',9)
                s.label(ch,x,y+18,34,INK)
        for j in range(3):
            with s.place(-363,-37+123*j,7):
                s.box(-97,-61,182,118,PAW,54,INK,8)
                s.line(36,-34,46,-26,'#fbbe79',7)
        with s.place(364,359+17*sin(40*t)-110*pulse(t,end('spell')-.12,end('spell')+.43,.19),-33):
            s.box(-65,-240,215,556,TABBY,112,INK,10)
            s.box(-60,-237,204,217,PAW,101)
            s.e(42,-146,52,58,'#ff9280')
    if t>end('spell')+.28:
        for i in range(9):
            x=835+607*cos(i*2.3)
            y=417+311*sin(i*2.3)
            s.star(x,y,29+18*cos(i+t*7),WHITE,INK,5,4,.48,i+t)


def hallucination(s,t):
    rays(s,t*5,'#fffedc','#f79c01','#ffe42f',729,448,32)
    z=pose(t)
    with s.place(700+sin(51*t)*11,444+7*sin(49*t),-7+4*sin(5*t),1.69):
        cat_body(s,0,0,t)
        cat_head(s,t,'hear',z['a'],z['vow'],(.62,-.12),0)
    for i in range(6):
        with s.place(800+683*cos(i*1.17+t*.39),473+310*sin(i*1.17+t*.39),-13+8*sin(t*4+i)):
            s.star(0,0,82+sin(t*5+i)*23,YELLOW,INK,7,5,.54,.22+sin(t*2.4+i)*.29)
            s.dot(-12,-6,6,INK)
            s.dot(12,-6,6,INK)
            s.trace('M -9 9 Q 0 25 9 9',INK,4)
    sticker(s,'TING!',1303,286+18*sin(t*9),105,WHITE,INK,13)


def emphasis(s,t):
    for trigger,word,x,y,size,angle in [
        (end('order2')+.18,'?',1080,391,258,14),
        (at('double')+1.56,'×2',1194,424,205,-10),
        (end('double')+.71,'ỰC!',1282,303,106,12),
        (end('double')+1.89,'ỰC!',1260,366,133,-12),
        (at('told')-.04,'!',325,315,168,-13),
        (LAUNCH+.11,'VÈO!',503,390,130,-12),
        (RETURN-.04,'VỤT!',813,440,91,-6),
        (end('distance')-.26,'12 km',1132,408,130,-8),
    ]:
        if 0<t-trigger<.78:
            k=pop(t,trigger,.23,1.51)*(1-smooth(t,trigger+.55,trigger+.78))
            if k>.03:
                with s.place(x,y+6*sin(12*t),angle,k):
                    sticker(s,word,0,0,size,YELLOW if word!='?' else CORAL,INK,0,'round')
    if end('oneway')<t<end('oneway')+.74:
        u=t-end('oneway')
        if u<.37:
            bubble(s,794,377-154*u,37+64*u)
        else:
            for j in range(8):
                a=pi*.25*j
                with s.place(794,320,45*j):
                    s.line(0,52+(u-.37)*207,0,88+(u-.37)*207,fade(WHITE,1-(u-.37)*2.75),7)


def captions(s,t):
    key=LINES[active(t)].key
    q=LINES_BY_ID[key]
    u,stop=q['start'],q['end']
    if t<u-.047 or t>stop+.175:
        return
    lines=q['words'].split('|')
    size=52
    fam='bevietnampro'
    color=YELLOW if q['actor']=='mit' else '#76efd5'
    w=max(measure(l,size,fam) for l in lines)
    y=824-(len(lines)-1)*62
    s.box(800-w/2-39,y-62,w+78,len(lines)*62+29,'#221728e6',29)
    s.box(800-w/2-24,y-42,8,len(lines)*62-11,color,4)
    for j,line in enumerate(lines):
        s.label(line,808,y+j*62,size,WHITE,fam)
