"""Character torsos, linked arms, handheld props, and the four iced coffees."""
from cast import *
from alley import wifi
from math import atan2, degrees


def cat_body(s,x,y,t,soap=False):
    with s.place(x,y):
        # Spring-like trailing tail, white tip, tabby rings.
        with s.place(-75,264,12*sin(t*3)):
            tail='M 0 27 C -100 64 -167 21 -161 -49 Q -168 -119 -211 -108'
            s.trace(tail,INK,66)
            s.trace(tail,TABBY,49)
            s.trace('M -137 16 Q -147 6 -150 -4',BROWN,51)
            s.trace('M -165 -72 Q -175 -111 -211 -108',PAW,48)
        s.shape('M -139 318 L -139 217 Q -139 116 7 106 Q 126 105 154 221 L 145 322 Z','#184e90',INK,9)
        s.shape('M -112 273 L -111 222 Q -91 140 20 141 Q 124 164 136 206 L 130 301 L 14 314 Z',BLUE)
        s.shape('M -44 142 Q 0 212 61 140 L 52 300 L -35 300 Z',CREAM,INK,6)
        s.shape('M -98 127 Q -56 125 11 182 L -31 233 Q -123 190 -98 127 Z','#63bcec',INK,6)
        s.shape('M 107 122 Q 74 125 10 182 L 55 230 Q 126 191 107 122 Z','#63bcec',INK,6)
        s.line(-89,162,81,297,INK,42)
        s.line(-89,162,81,297,'#b64436',29)
        s.line(-95,162,75,296,'#fa7650',8)
        s.star(-83,236,27,YELLOW,INK,4,5,.53,.15)
        s.e(1,157,126,29,'#35213843')
        if soap:
            s.shape('M -131 123 Q -36 188 97 132 Q 148 145 139 178 Q 123 196 123 274 L 54 270 Q 66 223 63 196 Q 2 221 -64 194 L -78 297 L -153 288 Q -111 184 -151 166 Z','#75dec7',INK,6)
            s.line(-138,260,-79,267,CREAM,9)
            s.line(65,244,116,249,CREAM,10)
            s.trace('M -86 173 Q 0 206 91 163','#2e9d9c',5)


def duck_body(s,x,y,t):
    with s.place(x,y):
        s.shape('M -157 344 L -149 239 C -140 136 -28 113 10 116 Q 151 114 164 230 L 168 347 Z','#dd4543',INK,9)
        s.shape('M -135 313 L -140 242 Q -123 155 -8 154 Q 120 150 133 244 L 143 319 Z','#f9624b')
        s.shape('M -90 146 L -112 244 L -116 335 L 110 347 L 108 256 L 94 144 L 52 144 L 53 212 L -58 212 L -50 146 Z','#218d7c',INK,7)
        s.box(-94,230,184,109,'#106e69',23,INK,5)
        s.label('MƠ',0,277,38,CREAM,'bungee')
        s.line(-56,307,55,307,'#279b80',5)
        for d in (-1,1):
            s.dot(77*d,215,10,'#f8ce64',INK,4)
            s.dot(74*d,211,3,WHITE)
        s.e(3,169,140,27,'#35142842')


def arm(s,shoulder,wrist,duck=False,bend=64,thick=76):
    x,y=shoulder
    u,v=wrist
    p=(x+u)*.50
    q=max(v,y)+bend
    # Quadratic elbow, with a short rolled cuff along the final tangent.
    curve=f'M {x} {y} Q {p} {q} {u} {v}'
    s.trace(curve,INK,thick+14)
    s.trace(curve,DUCK if duck else BLUE,thick)
    with s.place(x,y,degrees(atan2(q-y,p-x))):
        if duck:
            s.box(-38,-51,83,102,'#f46449',37,INK,7)
            s.box(25,-51,32,102,'#ff9560',11,INK,6)
        else:
            s.trace('M -1 -22 Q 13 -29 33 -18','#5198df',10)
    if not duck:
        k=.80
        a=(1-k)**2*x+2*k*(1-k)*p+k**2*u
        b=(1-k)**2*y+2*k*(1-k)*q+k**2*v
        with s.place(a,b,degrees(atan2(v-q,u-p))):
            s.box(-17,-thick*.58,43,thick*1.16,'#8bcee6',10,INK,6)
            s.line(-3,-thick*.45,-3,thick*.44,CREAM,6)


def paw(s,x,y,d=1,tilt=0,pose='rest',duck=False,k=1):
    with s.place(x,y,tilt,d*k,k):
        fill=DUCK if duck else PAW
        shadow='#f6c574' if duck else '#ffbc61'
        if pose=='point':
            s.shape('M -37 12 Q -51 -32 -11 -39 L 13 -88 Q 30 -119 48 -97 Q 59 -79 33 -35 Q 64 -39 57 -13 Q 72 -2 57 17 Q 59 45 28 45 Q -18 60 -37 12 Z',fill,INK,6)
            s.trace('M 31 -34 Q -6 -31 13 -5 Q 32 9 33 -11',INK,5)
            s.trace('M 23 12 Q 39 24 48 8',INK,4)
        elif pose=='two':
            s.shape('M -42 12 L -53 -79 C -52 -112 -20 -108 -15 -83 L -4 -37 L 21 -94 Q 38 -115 55 -99 Q 70 -87 38 -38 Q 66 -43 65 -17 Q 76 1 54 24 Q 49 52 10 48 Q -30 49 -42 12 Z',fill,INK,6)
            s.trace('M -28 -19 Q 15 -57 28 -12 Q 22 1 -4 0',INK,5)
            s.trace('M 55 -11 Q 29 -20 17 12 Q 34 24 48 12',INK,5)
        elif pose=='open':
            s.shape('M -42 17 C -64 -24 -100 -44 -68 -62 Q -51 -73 -31 -45 Q -56 -100 -16 -97 Q -6 -96 0 -70 Q -4 -111 31 -101 Q 50 -94 42 -67 Q 61 -91 76 -69 Q 89 -54 62 -26 Q 43 58 -1 48 Q -30 48 -42 17 Z',fill,INK,6)
            if not duck:
                s.e(5,-1,24,19,'#ff9279')
                for a,b in [(-27,-57),(9,-70),(43,-52)]:
                    s.e(a,b,9,12,'#ffa07a')
        else:
            s.shape('M -59 8 Q -62 -44 -19 -42 Q 5 -62 23 -44 Q 48 -45 52 -20 Q 73 -9 61 11 Q 42 41 -21 36 Q -48 37 -59 8 Z',fill,INK,6.5)
            s.shape('M -54 13 Q -30 29 50 18 Q -16 47 -47 24 Z',shadow)
            s.trace('M 14 13 Q 20 -10 36 -12',INK2,4)
            s.trace('M -12 13 Q -8 -8 8 -16',INK2,4)


def phone_back(s,x,y,angle=-13):
    with s.place(x,y,angle):
        s.box(-52,-106,111,208,'#183c4c',21,INK,7)
        s.box(-53,-109,103,204,grad(-44,-99,51,80,'#79e1c9','#3398b5'),21,INK,6)
        s.line(-40,-81,-40,44,'#c2fff0',5)
        s.box(-36,-94,47,61,'#4590a3',12,INK,4)
        for v in [-78,-50]:
            s.dot(-19,v,11,INK)
            s.dot(-21,v-3,4,'#9ee9e7')
        s.dot(2,-64,5,YELLOW)
        s.star(5,11,28,YELLOW,CREAM,5,5,.54,.19)


def banknote(s,x,y,t):
    with s.place(x,y,11+4*sin(6*t)):
        s.box(-109,-44,218,90,'#7edfac',5,INK,6)
        s.box(-100,-36,199,73,None,3,'#1a8769',4)
        for i in (-1,1):
            s.dot(81*i,0,12,'#dbf1a3','#17846c',3)
        s.label('100K',0,16,47,'#17625b','round')


def iced(s,x,y,amount,t,index=0,angle=0,straw=(-76,-239),scale=1,shadow=True):
    if shadow:
        s.e(x+3, y+2, 83*scale,14*scale,'#6725314b')
    with s.place(x,y,angle,scale):
        glass='M -58 -158 L 57 -158 L 46 -8 Q 0 13 -46 -8 Z'
        s.shape(glass,grad(-56,0,57,0,'#90d9dada','#f6fbdaeb','#a2e5d9cd'),INK,6)
        s.e(0,-158,57,12,'#c2e6d6',INK,5)
        # Short bent paper straw. Its top follows the mouth while the cat drinks.
        a,b=straw
        c=['#e53d43','#089e95','#e8493c','#1a9e9e'][index%4]
        bx,by=.44*a,b+18
        s.poly([(a,b),(bx,by),(10,-41)],None,INK,17,False)
        s.poly([(a,b),(bx,by),(10,-41)],None,CREAM,11,False)
        for i in range(8):
            u=(i+.13)/8
            s.line(mix(bx,10,u),mix(by,-41,u),mix(bx,10,u+.03),mix(by,-41,u+.03),c,11)
        s.line(a+3,b+1,mix(a,bx,.34),mix(b,by,.34),c,10)
        level=-19-119*clamp(amount)
        with s.clip(glass):
            s.box(-53,level,106,145,grad(0,level,0,-1,'#6a291e','#d27c38' if index==0 else '#3b1a23'))
            s.e(0,level,54,10,'#bf622b' if index else '#faaf55')
            for j in range(4):
                xx=(-22+44*(j%2))
                yy=min(-36-j//2*26,level+13+21*(j//2)+sin(4*t+j)*4)
                with s.place(xx,yy,15*(-1)**j+6*sin(4*t+j)):
                    s.box(-18,-15,36,29,'#ebfaff77',7,'#fffdd989',3)
                    s.line(-9,-9,5,-9,'#fffde8b5',4)
            s.box(-60,-11,120,17,'#a4ddd9')
            s.line(-41,-138,-34,-31,'#ffffff9f',7)
            s.line(42,-89,38,-33,'#fff4eaa0',5)
            s.dot(30,-119,4,'#fffde4ac')
            s.dot(22,-108,3,'#fffde4af')
        s.trace(glass,INK,5)
        s.trace('M -57 -158 Q 0 -134 57 -158','#537c81',4)
        s.trace('M -45 -157 Q -37 -152 -23 -152',WHITE,4)
        s.dot(0,-77,24,'#ffdd7c','#823b31',3)
        with s.place(0,-77,-16):
            s.e(0,0,10,16,'#7e402d')
            s.trace('M 1 -14 Q -6 3 2 14','#ffcb6a',3)


def bubble(s,x,y,r):
    with s.place(x,y,0,r/25):
        s.dot(0,0,25,'#aef5ff65','#42819c',2)
        s.trace('M -20 -4 Q -16 -18 -6 -18',WHITE,5)
        s.dot(5,-17,3,WHITE)
        s.trace('M -6 20 Q 10 22 18 9','#d9fbff',4)
