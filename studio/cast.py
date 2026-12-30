"""Articulated heads and expressions for Mít and cô Mơ. Coordinates are local to each joint."""
from math import sin, cos, pi
from ink import *

TABBY = '#ffad38'
PAW = '#fff0c5'
BROWN = '#ae4628'
BLUE = '#226eb9'
DUCK = '#fff9de'
BEAK = '#ff922d'


def eye(s,x,y,rx,ry,look,blink,feeling,t,lash=False):
    # Clip each moving iris and reflection to its own eyelids.
    with s.place(x,y):
        b=1-blink
        if feeling in ('joy','gulp','grin') or b < .13:
            bend = 31 if feeling in ('joy','grin') else -9
            s.trace(f'M {-rx*.86} 4 Q 0 {-bend} {rx*.86} 4',INK,10)
            if lash:
                s.trace(f'M {-rx*.59} 0 Q {-rx*.93} -7 {-rx} -17',INK,5)
            return
        if feeling == 'squeeze':
            d=1 if x<0 else -1
            s.poly([(-d*rx*.68,-22),(d*rx*.59,4),(-d*rx*.67,27)],None,INK,10,False)
            return
        sleepy = feeling in ('flat','smug','doubt','stern','tired')
        upper = -.22*ry if sleepy else -ry
        if feeling=='smug':
            upper=-.44*ry
        if feeling=='doubt' and x>0:
            upper=-.79*ry
        if feeling=='stern':
            upper=-.5*ry
        if feeling in ('shock','speed','crazy','panic','hear'):
            ry*=1.09
            rx*=1.06
            upper=-ry
        with s.place(0,0,0,1,b):
            p=sk.Path()
            p.addOval(oval(0,0,rx,ry))
            with s.clip(p):
                s.e(0,0,rx,ry,'#fffdf1')
                s.e(0,-ry*.17,rx*1.1,ry,'#fffef9')
                size={'shock':.46,'speed':.32,'crazy':.45,'hear':.45,'panic':.49,'smug':.86,'flat':.72,'tired':.66}.get(feeling,1)
                jx,jy=look
                px = rx*clamp(.38*jx,-.65,.65)
                py = ry*(.09+.41*jy)
                if feeling=='crazy':
                    px+=6*sin(45*t+x)
                    py+=3*cos(36*t+x)
                if sleepy:
                    py+=7
                with s.place(px,py,0,size):
                    if feeling=='hear':
                        s.star(0,0,34,YELLOW,INK,6,5,.54,t*2)
                    else:
                        s.e(0,0,rx*.525,ry*.59,INK)
                        s.e(0,ry*.14,rx*.43,ry*.38,'#875034' if not lash else '#23777b')
                        s.e(0,-ry*.074,rx*.4,ry*.477,'#241c30')
                        s.e(-rx*.172,-ry*.27,rx*.158,rx*.173,WHITE)
                        s.dot(rx*.174,ry*.245,rx*.074,WHITE)
                if sleepy:
                    tilt = ((17 if x<0 else -17) if feeling=='stern' else (5 if x<0 else -5))
                    s.poly([(-rx-1,-ry-1),(rx+1,-ry-1),(rx+1,upper+tilt),(-rx-1,upper-tilt)],'#fff2ca' if lash else '#ffac41')
                    s.line(-rx,upper-tilt,rx,upper+tilt,INK,6)
            s.e(0,0,rx,ry,None,INK,5.5)
            if lash:
                side=1 if x>0 else -1
                with s.place(0,0,0,side,1):
                    s.trace(f'M {rx*.54} {-ry*.84} Q {rx*.97} {-ry*.84} {rx*1.05} {-ry*1.04}',INK,6)
                    s.trace(f'M {rx*.8} {-ry*.6} Q {rx*1.09} {-ry*.6} {rx*1.25} {-ry*.76}',INK,5)


def brow(s,x,y,d,feeling,t,talk,duck=False):
    rot,shift = {'smug':(12,6),'doubt':(10,12 if d<0 else -13), 'worry':(20,5),
                 'stern':(-24,13),'panic':(17,-8),'shock':(12,-13),'crazy':(-14 if d>0 else 21,-10),
                 'speed':(-16,6), 'flat':(0,11), 'sad':(22,6), 'plead':(18,5),
                 'hear':(17,-14),'squeeze':(-26,14),'tired':(14,10)}.get(feeling,(2,0))
    with s.place(x,y+shift-talk*6+sin(4*t+d)*2,d*rot,d*.9,.9):
        s.shape('M -30 0 Q -16 -19 12 -11 Q 29 -7 29 2 Q 28 5 22 5 Q 0 -3 -21 7 Q -31 11 -30 0 Z',INK if duck else '#653134')


def cat_mouth(s,feeling,talk,rounding,t):
    sad = feeling in ('worry','panic','shock','sad','doubt','plead','crazy','hear')
    if feeling=='gulp':
        s.e(0,3,15,11,'#8d4238',INK,5)
    elif talk>.065:
        h = 10+42*talk
        w = 21+22*(1-rounding)+6*talk
        k = -8 if sad else 13
        with s.place(0, -2):
            p=f'M {-w} 1 Q 0 {k} {w} 0 C {w-4} {h*.94} {w*.44} {h+3} 0 {h+3} Q {-w+1} {h+3} {-w} 1 Z'
            with s.clip(p):
                s.shape(p,'#562039')
                s.e(2,h+3,w*.84,h*.53,'#fa7378')
                if rounding<.61:
                    s.shape('M -38 -12 L 36 -13 L 26 9 Q 0 17 -25 10 Z',WHITE)
                    s.poly([(15,9),(19,20),(27,7)],WHITE)
            s.trace(p,INK,5)
    elif feeling=='grin':
        s.shape('M -52 -6 Q 0 15 53 -6 Q 39 36 0 37 Q -39 37 -52 -6 Z',WHITE,INK,6)
        s.trace('M -36 12 Q 0 24 36 12','#ebbfa8',3)
    elif feeling in ('shock','hear'):
        s.e(0,11,14,17,'#582337',INK,5)
    elif feeling in ('speed','flat','tired'):
        s.trace('M -18 8 L 21 8',INK,6)
    elif sad:
        s.trace('M -29 13 Q -2 -6 27 12',INK,6)
    else:
        s.trace('M -37 0 Q -26 23 0 3 Q 26 23 38 -2',INK,6)
    # triangular velvet nose
    s.line(0,-14,0,1,INK,4)
    s.shape('M -17 -20 C -19 -32 20 -31 18 -21 Q 17 -14 5 -8 Q -1 -4 -7 -9 Q -15 -13 -17 -20 Z','#773740',INK,4.5)
    s.line(-8,-22,-3,-22,'#ffb4a0',3)


def suds(s,t):
    for x,y,r in [(-162,-99,39),(-133,-134,48),(-94,-158,43),(-58,-184,57),(-7,-202,42),
                    (42,-168,57),(92,-146,51),(145,-128,40),(177,-94,34),(187,-45,22),(-183,-56,32)]:
        s.dot(x,y+5*sin(t*4+x),r,'#c5edfa',INK,6)
    for x,y,r in [(-162,-99,39),(-133,-134,48),(-94,-158,43),(-58,-184,57),(-7,-202,42),
                    (42,-168,57),(92,-146,51),(145,-128,40),(177,-94,34),(187,-45,22),(-183,-56,32)]:
        s.dot(x,y+5*sin(t*4+x),r-2,'#dcf6ff')
        s.dot(x-3,y+5*sin(t*4+x)-7,r*.78,WHITE)
        s.e(x-r*.25,y-r*.51,9,6,'#fff')
    for x,y,r in [(-115,-101,25),(-76,-124,28),(-14,-146,24),(56,-136,26),(93,-114,20),(-160,-44,20)]:
        s.dot(x,y,r,'#e2f9ff')
        s.dot(x-5,y-5,r*.71,WHITE)
    s.shape('M -195 -60 Q -199 -27 -185 -12 L -183 24 C -187 46 -151 40 -160 15 L -163 -42','#dbf9ff',INK,4)
    s.line(-176,3,-176,14,WHITE,7)


def cat_head(s,t,feeling='calm',talk=0,rounding=.4,look=(1,0),blink=0,turn=1,soap=False):
    # The ears pivot on the skull, independent of cheek and jaw motion.
    for d in (-1,1):
        flick=4*sin(3*t+d)+d*(17 if feeling in ('worry','panic','plead','sad') else 0)
        flick+=d*12*max(0,sin(4.1*t+d*3))**32
        with s.place(126*d,-95,flick,d,1):
            s.shape('M -85 -23 C -57 -70 16 -140 48 -137 C 71 -135 92 -38 75 45 L -13 39 Z',TABBY,INK,9)
            s.shape('M -23 -38 Q 13 -83 41 -92 Q 56 -68 50 8 Z','#fb7960','#9d4037',5)
            s.shape('M -31 -21 Q -5 -41 16 -45 L 6 -26 Q 25 -27 37 -12 L 24 8 Z','#ffe19a')
    main='M -192 -67 C -147 -182 -44 -180 16 -175 C 127 -172 189 -137 210 -21 L 228 -29 Q 234 -2 217 21 L 237 26 Q 228 50 206 59 C 197 148 86 172 -9 169 Q -177 167 -205 78 Q -231 68 -241 43 L -220 43 Q -238 19 -234 -3 L -218 4 Q -217 -34 -192 -67 Z'
    s.shape(main,grad(0,-130,10,168,'#ffba40','#ff9f29','#f48327'))
    with s.clip(main):
        s.shape('M -232 42 Q -167 150 17 138 Q 161 135 226 45 L 227 195 L -245 195 Z','#dc5927')
        for d in (-1,1):
            with s.place(d*199,-2,0,d,1):
                s.shape('M 8 -51 Q -29 -43 -41 -22 Q -12 -16 15 -25 Z',BROWN)
                s.shape('M 31 -4 Q -24 -2 -34 17 Q -13 22 26 17 Z',BROWN)
        with s.place(29*turn,0):
            for i in (-1,0,1):
                with s.place(i*54,-158,-i*10,1,.78 if i else 1):
                    s.shape('M -21 -46 L 22 -36 Q 15 40 1 53 Q -14 49 -21 -46 Z',BROWN)
            s.shape('M -247 83 C -184 113 -165 52 -107 56 C -63 59 -49 83 -12 34 C 5 10 33 20 46 38 Q 79 62 114 51 C 171 35 173 87 203 67 L 226 201 L -240 200 Z',grad(0,43,0,180,'#fff6d4','#ffdf9c'))
            s.shape('M -242 83 Q -74 216 213 97 L 206 192 L -211 200 Z','#d55d252d')
    s.trace('M -197 -61 Q -183 -102 -160 -111',INK,8)
    s.trace('M -117 -147 Q -53 -188 54 -172 Q 93 -170 135 -144',INK,8)
    s.trace('M 193 -81 Q 205 -56 210 -21 L 228 -29 Q 234 -2 217 21 L 237 26 Q 228 50 206 59 C 197 148 86 172 -9 169 Q -177 167 -205 78 Q -231 68 -241 43 L -220 43 Q -238 19 -234 -3 L -218 4 Q -217 -34 -197 -61',INK,9)
    s.shape('M -63 -161 C -95 -172 -103 -190 -102 -198 Q -72 -198 -45 -185 L -57 -211 Q -4 -205 13 -171',TABBY,INK,7)
    s.trace('M -85 -187 L -72 -181','#ffde70',5)
    for d in (-1,1):
        with s.place(d*171,66,0,d,1):
            s.trace('M 0 4 Q 47 -6 84 0',INK,5)
            s.trace('M -2 23 Q 36 24 66 41',INK,5)
    with s.place(34*turn,0):
        for d in (-1,1):
            x=72*d
            s.e(x*1.68,53,35 if d<0 else 28,17,'#ff8062')
            for i in (-1,0,1):
                s.line(x*1.68+i*11-3,52,x*1.68+i*11+1,46,'#f5584c',3)
            pupil=look if feeling!='plead' else (look[0]*.71,-.72)
            eye(s,x,-5,57-3*d*turn,65,pupil,blink,feeling,t)
            brow(s,x,-87,d,feeling,t,talk)
        with s.place(10*turn,79+2*talk):
            for d in (-1,1):
                s.dot(d*54,1,3.5,BROWN)
                s.dot(d*68,9,3,BROWN)
                s.dot(d*55,17,3.5,BROWN)
            cat_mouth(s,feeling,talk,rounding,t)
    if soap:
        suds(s,t)
    if feeling in ('worry','panic','plead','crazy','tired'):
        sweat(s,-165,-29+17*sin(5*t),.88)
    if feeling=='crazy':
        sweat(s,176,-65-17*sin(7*t),.6)


def sweat(s,x,y,k=1):
    with s.place(x,y,7,k):
        s.shape('M 0 -26 Q 29 10 13 23 C 0 37 -30 23 -13 -3 Z','#55d6ea',INK,5)
        s.line(-6,8,-6,15,WHITE,5)


def scarf(s,t):
    # Hand-tied, polka-dot headscarf.
    band='M -199 -57 C -159 -214 51 -236 168 -129 Q 222 -75 204 36 Q 166 -100 41 -115 C -61 -130 -130 -95 -199 -57 Z'
    s.shape(band,'#eb3b48',INK,8)
    with s.clip(band):
        s.shape('M -120 -154 Q 175 -241 235 10 L 235 -220 L -120 -230 Z','#ff7957')
        for i in range(7):
            for j in range(3):
                s.dot(i*70-190+j%2*29,-170+j*45,9,'#ffdfab')
    with s.place(100,-159,7+4*sin(t*3)):
        for d in (-1,1):
            with s.place(0,0,-d*7,d,1):
                bow='M 0 -5 C 22 -38 64 -85 98 -68 Q 113 -59 102 -28 Q 117 0 98 14 Q 74 32 4 18 Z'
                s.shape(bow,'#fa4c46',INK,7)
                with s.clip(bow):
                    s.dot(82,-46,9,WHITE)
                    s.dot(60,-14,9,WHITE)
                    s.dot(91,12,9,WHITE)
                    s.trace('M 9 5 Q 28 -10 48 -13','#ac273b',7)
        s.box(-22,-25,48,51,'#ff7450',15,INK,7)
        s.line(-7,-15,8,-15,'#ffb269',6)


def duck_head(s,t,feeling='calm',talk=0,rounding=.5,look=(-1,0),blink=0,turn=-1,glint=0):
    plumage='M -198 14 C -204 -113 -123 -180 5 -177 C 127 -184 207 -104 201 -11 Q 233 42 210 98 Q 234 106 238 98 Q 232 122 202 126 L 215 136 Q 207 151 173 148 C 118 189 -77 195 -164 142 Q -200 123 -201 91 Q -229 79 -233 50 Q -207 65 -198 14 Z'
    s.shape(plumage,grad(0,-120,0,177,'#fffef3',DUCK,'#ffedbf'),INK,9)
    with s.clip(plumage):
        s.shape('M -220 93 C -103 176 134 180 214 60 L 246 209 L -210 210 Z','#f4c686')
        s.shape('M -204 -19 Q -70 -120 60 -96 Q 165 -81 210 38 L 237 -189 L -188 -200 Z','#ffdfa1')
    scarf(s,t)
    s.shape('M -19 -118 Q -55 -104 -78 -116 Q -72 -96 -40 -95 Q -59 -89 -56 -77 Q -14 -84 -1 -112',DUCK,INK,4)
    with s.place(26*turn,8):
        s.e(-126,62,40,21,'#ffaca0')
        s.e(142,68,42,21,'#ffaca0')
        for i in range(3):
            s.line(128+i*13,71,135+i*13,60,'#ef786e',4)
        for d in (-1,1):
            x=77*d
            eye(s,x,-3,41,50,look,blink,feeling,t,True)
            brow(s,x,-61,d,feeling,t,talk,True)
        with s.place(0,6+2*sin(3*t)-4*talk):
            # Bevels and moving reflections track both lenses.
            s.trace('M -15 -2 Q 0 -14 15 -2',INK,10)
            s.trace('M 144 -14 L 207 -36',INK,11)
            for d in (-1,1):
                x=78*d
                s.dot(x,0,67,'#b8fbff17',INK,12)
                s.dot(x,0,67,None,'#166264',6)
                s.dot(x,0,61,None,'#8bf6dd',2)
                s.trace(f'M {x-44} -34 Q {x-33} -50 {x-18} -51','#ffffffd5',6)
                if glint:
                    shine=sk.Path()
                    shine.addCircle(x,0,61)
                    with s.clip(shine):
                        px=x-120+glint*240
                        s.line(px+30,-72,px-30,72,'#ffffff94',20)
                        s.line(px+52,-72,px-8,72,'#ffffff7f',7)
            s.dot(150,-16,8,YELLOW,INK,3)
        with s.place(17*turn,68,0,1-.19*talk*rounding,1):
            h=18+39*talk+int(feeling=='shock')*6
            with s.place(0,4,4*talk):
                s.shape(f'M -90 -1 Q -77 {h+27} -6 {h+15} Q 34 {h+13} 59 3 Z','#ee682d',INK,6)
                if talk>.08 or feeling=='shock':
                    mouth=f'M -85 2 Q -58 {h+5} -10 {h+3} Q 27 {h+3} 46 0 Z'
                    s.shape(mouth,'#6e2636')
                    with s.clip(mouth):
                        s.e(-24,h+4,45,.52*h,'#f97c74')
            s.shape('M -105 -7 Q -66 -12 -38 -29 Q -12 -47 19 -30 Q 40 -13 70 -7 C 96 4 64 25 28 22 Q -39 13 -82 21 C -117 28 -136 0 -105 -7 Z',grad(-10,-26,-10,26,'#ffbe39',BEAK),INK,6.5)
            s.trace('M -97 -1 Q -75 -3 -61 -11','#ffdf76',5)
            s.e(-35,-13,5,3,'#a24525')
            s.e(4,-13,5,3,'#a24525')
            if feeling in ('joy','smug','calm','grin'):
                s.trace('M 36 20 Q 63 22 69 6',INK,5)
    with s.place(190,91,7*sin(t*3)):
        s.dot(0,0,11,YELLOW,INK,5)
        s.e(1,26,17,23,None,INK,10)
        s.e(1,26,17,23,None,'#ffc63d',6)
    if feeling in ('shock','worry','panic','crazy'):
        sweat(s,156,5+16*sin(4*t),.89)
