"""Physical gags that interrupt the shot and play out on the counter."""
from props import *
from more_objects import coin, fan, fish, shoe
from objects import item
from titles import sticker
from math import sqrt


def fx(s,txt,x,y,u,tilt=-7,sz=86):
    k=pop(u,.02,.17,1.6)*(1-smooth(u,.70,1))
    if k>.01:
        with s.place(x,y,tilt,k):sticker(s,txt,0,0,sz,YELLOW,INK,0,'round')


def drench(s,u,x,y):
    for j in range(29):
        v=(u*1.3-j*.041)%1
        theta=(j*13.2)%6.28
        with s.place(x+v*(476+117*sin(j))*cos(theta),y+v*337*sin(theta)+338*v*v,theta*57,1-v*.77):
            s.e(0,0,12,24,'#80e8ffa9','#266881',4)
            s.e(2,-11,4,7,WHITE)


def streaks(s,t,side,col=CREAM):
    for i in range(29):
        x=((i*581+t*1640*side)%2250)-290
        y=(i*191)%730
        s.line(x,y,x+61+(i%7)*23,y,fade(col,.71 if i%3 else .42),3+i%7)


def motion(n,u,t,z):
    d=z['d']
    k=pulse(u,0,1,.19)
    if n>51:
        z['x']-=d*k*(24+7*sin(t*5+n))
        z['tilt']-=d*k*(5+n%4)
        if n%4==0:z['y']-=18*sin(pi*u)**2
        z['eyes']=[-d*.86,.48 if n%3 else -.28]
    if n in [32,35,39,45,47,48,49]:
        z['x']+=k*d*(56+12*sin(37*t));z['tilt']+=d*k*(9+6*sin(38*t))
    if n in [33,36,40,42,44,46,50,51]:
        z['x']-=k*d*44
        z['tilt']-=k*d*7
    if n==37 and d<0:
        z['x']+=k*116*sin(10*t);z['y']+=k*45*sin(18*t)
        z['eyes']=[1.55*sin(t*9),-1]
    if n in (39,43,48,49):z['eyes']=[-d*.72,-1.24]
    if n==46 and d<0:z['face']='squeeze'
    if n in (34,38,41,45,50):z['eyes']=[-d*.78,.94]
    if n==32 and u>.15:z['face']='squeeze'
    if n==43:z['y']+=22*sin(6*t)*k
    if n==51 and d<0:z['face']='sad'
    if n in (35,47,50) and d==-1:z['face']='panic'


def focal(s,e,t,u,zs):
    if e.n>51:
        from season_action import perform
        perform(s,e,t,u,zs)
        return
    n=e.n
    k=smooth(u,0,.36)
    w=pulse(u,0,1,.14)
    x=800;y=588;rot=0;scale=1.07
    if n==32:rot=9*sin(61*t);y+=12*sin(48*t)
    elif n==33:x=730+157*sin(u*9);y=531+65*cos(u*9);rot=23*sin(u*9)
    elif n==34:scale=1.42-1.10*pop(u,.1,.57,1.3);y=485+118*k
    elif n==35:x=841+22*sin(39*t);rot=18*sin(37*t)
    elif n==36:y=491;scale=1.55;rot=-12+24*k
    elif n==37:x=590+185*sin(t*8);y=302+157*cos(t*8);rot=39*sin(12*t)
    elif n==38:x=751;y=643;scale=.82
    elif n==39:x=796;y=515;rot=18*sin(13*t)
    elif n==40:x=809-154*sin(u*pi);y=630-362*sin(u*pi);rot=24-58*k
    elif n==41:y=625+15*sin(t*49);rot=6*sin(t*49)
    elif n==42:scale=1.38;y=501;rot=7*sin(t*9)
    elif n==43:y=600-1033*u;x=800+73*sin(u*9)
    elif n==44:rot=1240*u;y=557-296*sin(u*pi);x=475+598*u
    elif n==45:rot=-27*sin(u*pi*3);y=1015-627*pop(u,.08,.53,.98);scale=1.23
    elif n==46:
        x=zs[0]['x']+(1 if u<.5 else -1)*227;y=zs[0]['y']+60;scale=.7;rot=-78 if u<.5 else 85
    elif n==47:y=598+7*sin(t*49);scale=1.23
    elif n==48:y=637;rot=350*u;scale=.84
    elif n==49:x=584+896*u;y=639-850*u;rot=26*sin(t*5)
    elif n==50:x=823;y=589;rot=12*sin(t*9)
    elif n==51:scale=.86;y=630
    with s.place(x,y,rot,scale):item(s,e.prop,t,n,True)
    if n==32:
        for j in range(8):
            xx=807+100*sin(t*8+j)
            yy=416-695*pop(u,0,.28,.53)
            s.trace(f'M 806 478 Q {xx} 286 {810+382*sin(t*7+j)} {yy}',fade('#a0f5f7',.66*w),18+j)
        drench(s,u,800,244);fx(s,'XỊT!',1094,195,u)
    elif n==33:
        for j in range(9):
            p=ramp(u,.05*j,.05*j+.11)
            if p>0:
                with s.place(910-j*73,682+32*sin(j*3.84),-79,p):
                    s.e(0,0,13,19,'#944a2e')
                    for i in range(3):s.dot(-16+i*16,-18-9*(i%2),6,'#944a2e')
        fx(s,'?!',1014,222,u)
    elif n==34:
        for i in range(7):bubble(s,765+120*sin(i*2.3+t),631-384*u+53*cos(i),10+i*2)
        fx(s,'XS',790,308,u,10,121)
    elif n==35:streaks(s,t,-1);fx(s,'VÙ VÙ!',693,229,u)
    elif n==36:
        for i in range(8):s.star(804+273*cos(.7854*i+t),468+226*sin(.7854*i+t),23,WHITE,INK,4,4,.37,t)
    elif n==37:
        for j in range(6):
            with s.place(463+311*sin(t*7+j),267+194*cos(t*5+j*2),30):
                s.e(0,0,21,10,INK);s.e(0,-14,13,9,'#fff9d8',INK,3);s.line(-23,0,-45,0,INK,3)
        fx(s,'VO VE',1124,213,u)
    elif n==38:
        for j in range(20):
            p=pop(u,j*.021,.25,1.43)
            if p<.01:continue
            with s.place(231+j*62,617+74*p-407*(1-p)+25*sin(j*2),j*34,p):
                s.poly([(-37,-21),(36,19),(38,-22),(-38,18)],YELLOW,INK,4)
                s.dot(0,0,19,[CORAL,TEAL,'#cd79df'][j%3],INK,4)
        fx(s,'20',814,300,u)
    elif n==39:
        for j in range(69):
            x1=777+(j%2*2-1)*(111+j*31)*u
            y1=481+(-690+j*9)*u+231*u*u+109*cos(t*6+j)
            s.e(x1,y1,18+j%8,18+j%12,'#fffdf1e6','#abcfdd',2)
        fx(s,'PHỤT!',780,192,u)
    elif n==40:
        for j in range(16):bubble(s,756+196*sin(j*3.7+t),708-(u*647+j*39)%550,13+j%8)
        fx(s,'TÕM!',1021,331,u,14)
    elif n==41:
        for i in range(26):
            v=(u*2+i*.18)%1
            s.dot(795+82*sin(t*6+i)+v*85*cos(i),570-424*v,29+v*35,fade(WHITE,.8-v*.73))
        fx(s,'XÌ…',826,279,u)
    elif n==42:
        for i in range(3):
            v=clamp((u-.12*i)*1.45)
            with s.place(772+498*v,464-360*v+71*i,-22+32*v,1-v*.58):
                s.box(-62,-41,124,83,CREAM,7,INK,6)
                s.trace('M -56 -39 L 0 5 L 56 -39',TEAL,7)
        fx(s,'ĐÃ GỬI',654,240,u,8,67)
    elif n==43:
        with s.place(x,y+229,4*sin(8*t),.84):
            s.box(-69,-118,138,236,'#bf7943',4,INK,7)
            s.box(-55,-98,112,123,'#8ae3e3',4,INK,5)
            s.dot(42,55,10,YELLOW,INK,4)
        fx(s,'Ơ KÌA!',832,264,u)
    elif n==44:
        for i in range(16):
            with s.place(400+49*i,668):s.box(0,-(i+1)*11,35,(i+1)*11,TEAL if i<10 else CORAL,5,INK,3)
        fx(s,'MAX',891,232,u)
    elif n==45:
        s.line(x,y-120,796,-10,INK,5)
        drench(s,u,800,613);fx(s,'DÔ!',1095,259,u,10)
    elif n==46:
        for j in range(14):
            f=(u*1.4+j*.29)%1
            with s.place(407+(-1)**j*(189+175*f),421+f*316,321*f+j*39):s.line(-22,0,22,0,INK,4)
        fx(s,'TÁCH!',827,268,u)
    elif n==47:
        for j in range(15):
            v=(u*2+j*.13)%1
            with s.place(811+94*sin(j*17),561-206*v,17*sin(t*5+j),.45+v*.55):
                s.shape('M -18 16 Q -52 -39 3 -92 Q 75 7 19 18 Z',CORAL)
                s.e(2,-13,14,29,YELLOW)
        fx(s,'CAY!',745,228,u)
    elif n==48:
        for j in range(28):
            with s.place((99+j*317)%1546,(u*1450+j*81)%1007-164,244*u+j*23):coin(s,0,0,.24+j%5*.044)
        fx(s,'TING!',814,251,u)
    elif n==49:
        s.trace(f'M 524 601 Q 956 799 {x} {y+109}',INK,4)
        streaks(s,t,1);fx(s,'VÈO!',812,313,u)
    elif n==50:
        with s.place(800,270-80*k,0,clamp(w,.01,1)):
            s.e(0,15,167,109,WHITE,INK,7)
            s.dot(-128,116,33,WHITE,INK,5)
            s.dot(-174,156,17,WHITE,INK,5)
            fish(s,t)
    elif n==51:
        for i in range(6):
            with s.place(725+i*37,254-54*sin(i*1.4+u*3),0,.72+.18*sin(t*4+i)):
                s.shape('M 0 46 C -93 -13 -28 -66 0 -26 C 29 -63 95 -13 0 46 Z',CORAL,INK,5)
