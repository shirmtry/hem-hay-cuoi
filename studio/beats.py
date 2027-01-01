"""Visual punchlines for 02–31. Each beat lives within a specific performance cue."""
from action import fx, streaks, drench
from objects import item, clock_face, paper, box, melon
from more_objects import shoe, coin, card, fan
from props import *
from titles import sticker
from math import cos, sin, pi

# One or more lines per story use a cutaway built for its subject.
SPECIAL={2:[8],3:[8],4:[8],5:[8],6:[9],7:[4],8:[7],9:[7],10:[9],11:[4],12:[7],13:[8],
         14:[3,8],15:[3,8],16:[8],17:[7],18:[5],19:[5],20:[4],21:[7],22:[5],23:[4],
         24:[6],25:[7],26:[2],27:[8],28:[7],29:[8],30:[4],31:[4]}


def burst(s,t,k):
    for i in range(10):
        a=i*pi/5
        r=119+140*k+10*sin(4*t+i)
        s.star(800+r*cos(a),455+r*sin(a),14+6*sin(i*15+t*5),WHITE,INK,3,4,.35,t)


def bicycle(s,x,y,t):
    with s.place(x,y):
        for side in (-1,1):
            s.dot(side*109,0,74,None,INK,17)
            s.dot(side*109,0,74,None,'#adccd3',6)
            with s.place(side*109,0,t*570):
                for i in range(6):
                    with s.place(0,0,i*30):s.line(-67,0,67,0,INK,3)
        for col,w in [(INK,19),(CORAL,9)]:
            s.poly([(-109,0),(-28,-96),(77,-91),(0,0),(-109,0)],None,col,w)
            s.line(-43,-127,0,0,col,w);s.line(109,0,61,-139,col,w)
        s.line(40,-144,85,-144,INK,16)
        s.line(-76,-131,-22,-131,INK,20)
        s.dot(0,0,29,YELLOW,INK,7)
        with s.place(0,0,390*t):
            s.line(-35,0,35,0,INK,7)
            s.line(35,-8,35,8,INK,11)
        with s.place(-30,-236+7*sin(14*t),-3,.45):
            cat_body(s,0,0,t);cat_head(s,t,'joy',.39,.5,(1,0))
        with s.place(71,-182,0,.45):iced(s,0,0,.29,t,0,shadow=False)


def custom(s,e,t,i,u,actors):
    n=e.n
    x,y=800,528
    k=pop(u,0,.39,.77)
    v=smooth(u,.19,.81)
    peak=pulse(u,0,1,.18)
    if n==2:
        # Two alarms can be silenced by one especially determined cat.
        for j in (-1,1):
            x=800+j*114
            y=589-69*abs(sin(21*u))*(1-v)
            with s.place(x,y,13*sin(25*u+j)*(1-v),.91):clock_face(s,t)
        with s.place(806,237+194*pop(u,.27,.3,.58),0,1.03):
            s.box(-191,-24,382,56,INK,22)
            s.box(-184,-19,368,37,'#ffc865',18)
            paw(s,-17,-50,1,9,'rest',False,1.49)
        fx(s,'CẠCH!',801,216,u-.28,-8,83)
    elif n==3:
        with s.place(789,592,0,.87):item(s,'tea',t,n,True)
        with s.place(823,340+51*sin(pi*u),-17+17*v,.22+1.05*pop(u,.04,.58,.75)):
            s.line(-168,0,191,0,INK,34);s.line(-168,0,191,0,'#b1d5d5',21)
            s.e(-123,-12,94,62,'#ceebed',INK,7);s.e(-127,-13,71,43,'#829fa9',None)
            s.trace('M -174 -31 Q -130 -61 -81 -31',WHITE,7)
        fx(s,'CỠ LỚN',800,188,u,4,62)
    elif n in (4,17):
        with s.place(800,488,-5):
            s.box(-248,-189,496,364,'#feebb4',22,INK,7)
            for j in range(5):
                s.line(-214+j*104,-173,-239+j*104,143,'#e7ac62',17)
                s.line(-222,-128+j*60,225,-91+j*60,'#f9ca8a',16)
            if n==4:
                coords=[(-184,-120),(49,-92),(46,8),(-67,-7),(-68,97),(140,118)]
                s.label('NHÀ',-158,-132,36,INK)
                s.label('QUÁN',144,92,35,INK)
                points=[]
                for j in range(5):
                    for z in range(14):
                        p=z/14
                        points.append((mix(coords[j][0],coords[j+1][0],p),mix(coords[j][1],coords[j+1][1],p)))
                points.append(coords[-1])
            else:
                points=[(130*cos(j*.097),106*sin(j*.097)) for j in range(133)]
                s.dot(0,-8,27,CORAL,INK,5)
                s.label('BẠN',0,54,33,INK)
            for j,pt in enumerate(points):
                if j%4==0:s.dot(*pt,8,TEAL)
            px,py=points[min(len(points)-1,int(u*len(points)))]
            with s.place(px,py,4*sin(17*t),.22):cat_head(s,t,'worry' if n==17 else 'grin',0,.5,(1,0))
    elif n==5:
        for j in range(3):
            q=pop(u,.14*j,.32,1.31)
            if q>.01:
                with s.place(652+j*144,648-148*q-105*(j%2),j*9-8,.66*q):
                    s.e(0,48,115,51,'#ffe9a9',INK,7)
                    s.e(0,17,97,41,'#58a847',INK,7)
                    s.box(-108,-31,216,55,'#8e442c',20,INK,7)
                    s.poly([(-100,-8),(4,36),(91,-18)],YELLOW,INK,5)
                    s.shape('M -108 -27 Q -104 -104 0 -102 Q 104 -104 108 -27 Z','#ffa847',INK,6)
                    for k0 in range(5):s.e(-53+24*k0,-57-10*(k0%2),9,4,CREAM)
        fx(s,'× 3',835,239,u-.18)
    elif n==6:
        with s.place(800,611,0,.99):item(s,'printer',t,n)
        for j in range(8):
            f=(u*2.2+j*.123)%1
            with s.place(806+(-1)**j*f*(296+j*39),526-899*f+628*f*f,215*f*j,.5+.22*f):paper(s,0,0,12)
        fx(s,'RÈ RÈ!',792,180,u)
    elif n==7:
        q=cos(u*pi)
        with s.place(800,600-282*sin(u*pi),14*sin(u*6),1.32,1.32*max(.05,abs(q))):item(s,'egg',t,n,q<0)
        fx(s,'ÚP!',815,236,u-.28)
    elif n==8:
        x=1059-630*v
        with s.place(x,566,2*sin(t*13),.73):
            s.box(-242,-155,485,230,'#ff7450',49,INK,10)
            s.box(-238,-10,474,33,CREAM,2)
            for j in range(4):s.box(-221+j*115,-127,98,106,'#b1ebec',14,INK,7)
            for j in [-1,1]:
                s.dot(154*j,77,57,INK);s.dot(154*j,77,29,'#c0d7d6')
            with s.place(-165,-79,4,.20):duck_head(s,t,'smug')
            with s.place(-45,-79,-4,.20):cat_head(s,t,'joy')
            s.label('XE ĐƯA ĐÓN',0,51,43,WHITE)
        fx(s,'MIỄN PHÍ',820,213,u,3,69)
    elif n==9:
        with s.place(806,492,5,1.45):
            s.box(-114,-127,228,276,CREAM,12,INK,6)
            s.box(-93,-102,186,189,'#201c30',5)
            with s.place(0,-1,-4,.344):cat_head(s,t,'flat',0,.3,(0,0))
            s.poly([(-83,75),(53,-98),(22,-98),(-88,42)],'#ffffff35')
            s.label('ẢNH THẺ',0,126,29,INK)
        if u<.26:s.box(0,0,W,H,fade(WHITE,.74*(1-u/.26)))
    elif n==10:
        with s.place(800,452,-7,.82+.61*k):
            s.shape('M -80 -100 L -145 -44 L -111 12 L -84 -4 L -86 146 L 85 146 L 85 -4 L 106 10 L 146 -43 L 79 -101 L 49 -114 Q 0 -73 -48 -112 Z',BLUE,INK,7)
            s.box(-70,-53,141,172,CREAM,5,INK,5)
            s.label('MÍT NỢ',0,-16,34,CORAL)
            for j,txt in enumerate(['4 cà phê','2 trà đào','1 cái ly']):s.label(txt,0,16+34*j,26,INK)
    elif n==11:
        with s.place(789+144*v,590,0,1.19):
            for j in [-1,1]:
                with s.place(25*j,59,29*j*sin(t*11),.54):shoe(s)
            with s.place(0,0,14+13*v+4*sin(11*t)):item(s,'plant',t,n)
        fx(s,'ĐI THÔI!',789,220,u,3,74)
    elif n==12:
        for j in range(16):
            xx=535+j*34
            s.trace(f'M {xx} 673 Q {xx+20} 638 {xx-5} 616',TABBY,6)
        with s.place(544+478*v,588,-6+8*v):item(s,'robot',t,n)
        fx(s,'TỰ NHẶT!',819,249,u,4,69)
    elif n==13:
        with s.place(800,463,5,1.12):
            s.box(-131,-197,262,407,'#c4673b',8,INK,8)
            s.box(-112,-177,224,192,'#f2b35e',8,INK,6)
            s.box(-110,54,216,117,'#a14d32',8,INK,6)
            s.dot(94,35,12,YELLOW,INK,5)
            s.label('08:42',0,-57,65,INK)
            s.line(-55,-171,34,-93,CREAM,8)
            for j in range(3):
                if j*.2<u<j*.2+.27:fx(s,'CỐC!',-113+121*j,-132+91*j,(u-j*.2)*3,18*j-13,56)
    elif n==14:
        if i==3:
            bicycle(s,190+1230*u,619,t)
            streaks(s,t,1)
        else:
            with s.place(800,438,4,1.16):
                item(s,'sign',t,n)
                s.box(-162,86,324,85,CREAM,9,INK,7)
                s.label('XE TẢI',0,151,64,CORAL,'bungee')
    elif n==15:
        for d in (-1,1):
            with s.place(800+d*134*k,479+23*d*sin(t*3),d*15*k,.91):
                if i==3:melon(s,t)
                else:
                    with s.clip(sk.Rect.MakeXYWH(-130 if d<0 else 0,-85,130,173)):
                        banknote(s,0,0,t)
        fx(s,'½ + ½',805,231,u,4,82)
    elif n==16:
        with s.place(813,468,-8):
            s.trace('M 128 -29 C 362 181 -302 340 -192 -81 Q -167 -238 -77 -85',INK,18)
            s.box(-162,-66,316,134,CREAM,20,INK,7)
            for j in (-1,0,1):
                s.dot(100*j,0,41,'#c1c4b0',INK,4)
                for d in (-1,1):s.dot(100*j+13*d,0,7,INK)
            with s.place(-100,-92+65*k,0):
                s.box(-34,-40,68,69,'#344a67',13,INK,6)
                s.line(0,-42,19,-79,INK,17)
        fx(s,'Ơ?',840,218,u)
    elif n==18:
        for j in range(8):
            p=ramp(u,.075*j,.075*j+.41)
            if p>0:
                with s.place(800+(j-3.5)*91*p,600-318*sin(pi*p)-66*p*(j%2),-19+6*j,.59):
                    paper(s,0,0,0)
                    s.box(-65,-13,130,59,CREAM,2)
                    s.label('MÍT NỢ',0,20,32,CORAL)
        with s.place(805,602,14*sin(25*t),.81):item(s,'pig',t,n)
    elif n==19:
        with s.place(807,446,-5):
            s.box(-203,-155,406,295,CREAM,19,INK,8)
            s.box(-204,-156,408,76,CORAL,16,INK,6)
            s.label('THẺ TẬP',0,-101,55,WHITE)
            for row in range(6):
                for j in range(15):s.dot(-162+j*23,-52+row*32,9,'#e6dfb3','#875647',3)
        fx(s,'0 / 90',826,675,u,5,72)
    elif n==20:
        with s.place(1083-129*sin(pi*u),577-56*abs(sin(14*u)),21*sin(t*22),.84):item(s,'bell',t,n)
        j=min(2,int(u*3))
        fx(s,'KÍNH COONG!',782,215+20*j,(u-j/3)*2.99,j*8-8,59)
    elif n==21:
        with s.place(800+251*v,454-96*sin(u*pi),8*sin(t*6),.97-.58*v):item(s,'moon',t,n,True)
        fx(s,'MĂM!',808,195,u-.11)
    elif n==22:
        with s.place(735+702*v,588+11*sin(t*20),23+321*v,.86):card(s,t)
        with s.place(495+704*v,613,-21+38*v):
            s.line(0,-361,0,0,INK,28);s.line(0,-361,0,0,'#cd8037',16)
            s.poly([(-31,-31),(32,-31),(115,79),(-99,79)],YELLOW,INK,7)
            for i0 in range(-4,5):s.line(i0*5,0,i0*19,76,'#b36b2e',4)
        fx(s,'SOẠT!',875,236,u)
    elif n==23:
        with s.place(800,445,-2):
            s.box(-161,-261,322,526,CREAM,24,INK,7)
            s.box(-133,-227,266,319,'#7bbade',15,INK,6)
            with s.place(0,-81,0,.94):fan(s,t)
            s.line(-135,131,128,131,INK,6)
            s.box(-150,159,300,74,'#a9d3db',11,INK,6)
            with s.place(-157,-245,0,max(.025,v),1):
                s.box(0,0,312,365,'#90ccdc',17,INK,8)
                s.line(272,104,272,251,INK,12)
    elif n==24:
        with s.place(811,464,-7+6*sin(t*4),1.67):
            paper(s,0,0,0)
            s.box(-69,-50,138,102,CREAM)
            for j,txt in enumerate(['ĐỪNG TĂNG','CHO CON','VỊT!']):s.label(txt,0,-21+31*j,22 if j<2 else 32,INK if j<2 else CORAL)
            s.star(45,-70,17,CORAL)
    elif n==25:
        for j in range(8):
            q=pop(u,j*.078,.29,.75)
            if q>.01:
                with s.place(610+j%4*136,399+j//4*155,9*sin(t*7+j),q*.49):item(s,'banana',t,n)
        fx(s,'× 8',801,221,u-.23)
    elif n==26:
        for j in (-1,1):
            with s.place(802+j*137,578-109*abs(sin(u*9+j)),8,1.02):
                shoe(s)
                s.label('TRÁI',0,-102,43,CREAM,'round',INK,8)
    elif n==27:
        with s.place(796,471,4):
            s.box(-141,-221,282,442,'#a6d7d6',23,INK,7)
            s.line(-139,-18,139,-18,INK,7)
            s.line(109,-85,109,-42,INK,11);s.line(109,4,109,96,INK,11)
            s.dot(0,-133,49,CREAM,INK,4)
            s.label('1',0,-108,69,CORAL)
            with s.place(0,94,0,.81):item(s,'cake',t,n)
        burst(s,t,k)
    elif n==28:
        wave=pop(u,.07,.64,.31)
        with s.place(0,914-565*wave):
            s.box(0,20,1600,660,'#46c3d6')
            for j in range(18):
                y0=24+40*sin(j*.64+11*t)
                s.dot(91*j,y0,66,WHITE)
            for j in range(18):s.dot(91*j,73+40*sin(j*.64+11*t),70,'#46c3d6')
            for j in range(14):
                x1=(j*249+359*t)%1671-84
                y1=144+j*76%277
                s.line(x1,y1,x1+83,y1,'#acfff2',7)
        drench(s,u,700,306);fx(s,'ÀO!',881,251,u)
    elif n==29:
        with s.place(807,451,0,1.43):
            item(s,'lift',t,n)
            s.box(-73,-104,146,41,TEAL,5)
            s.label('OK',0,-73,37,WHITE)
            s.box(-79,-43,158,139,'#33405c',4)
            for d in (-1,1):
                s.box(-77 if d<0 else 76*v,-42,77*(1-v),136,'#a6c7cb',4,INK,3)
        fx(s,'TING!',802,171,u)
    elif n==30:
        with s.place(800,447,3):
            s.box(-267,-202,534,405,INK,22,CREAM,7)
            s.box(-239,-175,478,350,'#54766e',14)
            with s.place(9,0,7,.73):cat_head(s,t,'worry',0,.52,(-1,.5))
            for j in range(30):s.line(-235,-170+j*11,235,-170+j*11,'#a8fba936',4)
            s.dot(-204,-145,10,CORAL if sin(13*t)>0 else INK)
            s.label('REC',-154,-134,34,WHITE)
            s.label('02:17',174,146,32,WHITE)
    elif n==31:
        for j in (-1,1):
            with s.place(800+j*146*k,498+54*j*sin(4*t),j*22,.84):item(s,'umbrella',t,n)
        fx(s,'× 2',833,232,u)
