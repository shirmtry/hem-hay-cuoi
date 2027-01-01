"""More set pieces, including animated ones used in the second half of the season."""
from props import *
from objects import clock_face, box, paper, slip, book
from places import PALETTES


def coin(s,x=0,y=0,k=1):
    with s.place(x,y,0,k):
        s.dot(0,5,88,'#d57029',INK,6)
        s.dot(0,-3,87,'#ffd54a',INK,7)
        s.dot(0,-3,69,None,'#aa5a26',6)
        s.label('đ',0,28,108,'#c46523','round')
        s.trace('M -36 -54 Q 0 -78 33 -55','#fffca8',7)


def fan(s,t):
    s.box(-69,98,137,29,'#77cecb',12,INK,6)
    s.box(-21,-8,42,119,TEAL,9,INK,6)
    s.dot(0,-12,105,'#ffebc7',INK,7)
    with s.place(0,-12,433*t):
        for i in range(3):
            with s.place(0,0,120*i):
                s.shape('M 0 0 Q -55 -86 20 -88 C 59 -88 80 -26 49 -21 Q 17 -16 0 0 Z','#28bfa7',INK,4)
    for i in range(8):
        with s.place(0,-12,45*i):s.line(0,0,0,-101,'#51405eb7',3)
    s.dot(0,-12,28,'#ff9a48',INK,6)
    s.dot(0,-12,94,None,'#574665',4)


def shoe(s,boot=False):
    if boot:
        s.shape('M -75 -106 L 36 -106 L 35 22 Q 134 22 120 87 Q 116 100 -90 95 Z','#48ba9d',INK,7)
        s.box(-92,-115,142,31,'#e7a941',8,INK,6)
        s.star(-21,-38,26,CREAM,INK,4,5,.51)
    else:
        s.shape('M -121 -18 L -97 -65 Q -77 -72 -21 -34 L 7 -67 Q 31 -14 79 -4 Q 128 7 144 44 L -124 44 Z',CORAL,INK,8)
        s.trace('M -89 -18 Q -8 27 87 19','#fff7d8',14)
        for i in range(3):s.line(4+i*21,-33+i*11,-13+i*21,-17+i*11,CREAM,8)
        s.star(-84,-18,23,YELLOW,INK,4,5,.51)
    s.box(-128 if not boot else -92,44 if not boot else 84,277 if not boot else 222,34,CREAM if not boot else '#fcb841',11,INK,7)


def cake(s,t):
    s.e(0,88,145,21,'#c2e1da',INK,6)
    s.box(-115,-21,230,108,'#e58253',13,INK,6)
    s.box(-114,26,227,21,'#fff7c5',4)
    s.box(-118,-44,236,56,'#ff968d',14,INK,6)
    for i in range(5):s.e(-91+i*44,0,22,23,'#ff968d')
    s.e(0,-40,116,27,'#fff4d3',INK,6)
    for i in range(-1,2):
        with s.place(53*i,-55+9*abs(i)):
            s.box(-10,-52,20,61,'#3cc7ae',5,INK,4)
            for y in [-14,-34]:s.line(-7,y+4,7,y-3,WHITE,4)
            with s.place(0,-68,9*sin(14*t+i)):
                s.shape('M 0 -30 Q 31 9 3 13 Q -26 9 0 -30 Z',YELLOW,'#bc3c26',4)


def card(s,t):
    with s.place(0,0,-9):
        s.box(-95,-105,190,211,CREAM,12,INK,7)
        for i in range(11):
            for j in range(11):
                if (i*3+j*j+i*j)%5<3:s.box(-71+i*13,-88+j*13,13,13,INK)
        for x,y in [(-73,-90),(20,-90),(-73,5)]:
            s.box(x,y,53,53,WHITE,3,INK,6)
            s.box(x+12,y+12,29,29,INK,4)
        s.box(-73,67,145,22,TEAL,6)


def umbrella(s,t):
    s.trace('M 0 -69 L 0 77 Q 0 121 -39 111 Q -55 100 -51 78',INK,20)
    s.trace('M 0 -69 L 0 77 Q 0 121 -39 111 Q -55 100 -51 78',YELLOW,9)
    s.line(0,-103,0,-122,INK,9)
    s.shape('M -146 5 Q -139 -100 0 -104 Q 134 -98 146 5 Q 96 -24 51 5 Q 6 -26 -49 5 Q -97 -24 -146 5 Z',CORAL,INK,8)
    s.shape('M -49 5 Q -33 -100 0 -104 Q 40 -98 51 5 Q 0 -26 -49 5 Z',CREAM,INK,5)


def fish(s,t):
    s.shape('M -104 0 Q -137 -50 -149 -49 Q -135 3 -149 48 Q -130 43 -104 0 Z','#f65d46',INK,7)
    s.shape('M -42 -46 Q 12 -106 30 -41 Z','#fd7554',INK,6)
    s.e(1,0,111,65,'#ff9840',INK,8)
    s.trace('M -46 -54 Q -15 0 -46 54',CREAM,22)
    s.trace('M 10 -58 Q 44 0 10 58',CREAM,17)
    s.dot(59,-16,23,WHITE,INK,5)
    s.dot(65,-12,12,INK)
    s.dot(68,-15,4,WHITE)
    s.e(103,15,15,9+5*sin(6*t),CORAL,INK,4)
    with s.place(-16,4,14*sin(8*t)):
        s.shape('M 0 0 Q -59 -35 -52 15 Q -44 47 0 0 Z',CORAL,INK,4)


def extra_item(s,what,t,n,big=False):
    from season_objects import draw_object
    if draw_object(s,what,t,n,big):return
    c=PALETTES[n%8][1]
    if what=='card':card(s,t)
    elif what=='fan':fan(s,t)
    elif what=='mail':
        s.box(-109,-81,218,173,'#4ec7ba',12,INK,7)
        s.box(-109,-81,218,50,TEAL,7,INK,5)
        s.box(-69,-66,138,15,INK,8)
        with s.place(0,-51,-4):
            s.box(-52,-75,109,74,'#fff4be',4,INK,4)
            s.trace('M -50 -72 L 0 -32 L 54 -73',INK,4)
        s.label('GÓP Ý',0,47,51,CREAM,'round')
    elif what=='banana':
        for i in range(3):
            with s.place(22*i-43,-8-13*i,i*21):
                s.shape('M -83 -51 C -36 47 71 32 84 -54 L 91 -74 L 106 -72 C 142 66 -61 133 -94 -38 Z','#ffd746',INK,6)
                s.line(95,-70,99,-85,'#60372a',11)
                s.trace('M -45 8 Q -15 49 42 26','#fffbaa',6)
    elif what in ('shoe','boot'):shoe(s,what=='boot')
    elif what=='cake':cake(s,t)
    elif what=='antenna':
        s.box(-69,-50,138,157,'#4391bd',18,INK,7)
        s.box(-54,-33,108,80,'#d4ffd7',9,INK,5)
        s.line(37,-48,32,-117,INK,10)
        s.dot(32,-125,11,CORAL,INK,5)
        for j in range(4):
            s.box(-39+j*20,27-j*13,14,12+13*j,INK if j==0 else '#8bbfab',3)
        for j in range(3):s.dot(-30+j*30,75,8,YELLOW,INK,4)
        wifi(s,-42,-97,.86,TEAL)
    elif what=='lift':
        s.box(-98,-124,196,244,'#859ca7',12,INK,7)
        s.box(-80,-109,160,54,INK,9)
        s.label('!',0,-62,63,CORAL)
        for d in (-1,1):
            with s.place(0,26,0,d,d):
                s.box(1,-69,81,140,'#cbd5d6',3,INK,4)
                s.poly([(22,12),(43,-12),(66,12)],TEAL)
    elif what=='umbrella':umbrella(s,t)
    elif what=='soda':
        s.box(-65,-96,130,200,CORAL,18,INK,7)
        for y in (-95,102):s.e(0,y,66,13,'#ccd8dc',INK,5)
        s.e(5,-97,21,8,INK)
        s.box(-60,-32,120,71,'#ffe483',7)
        s.label('GA',0,23,54,INK,'bungee')
        for j in range(7):bubble(s,-44+j*14,-118-42*((j*.37+t)%1),6+j%4)
    elif what=='lens':
        s.line(31,39,111,114,INK,42)
        s.line(31,39,111,114,'#b85633',27)
        s.dot(-21,-23,89,'#bde2da',INK,26)
        s.dot(-21,-23,88,None,YELLOW,9)
        s.trace('M -81 -49 Q -61 -82 -38 -80',WHITE,11)
        s.e(-20,-7,26,22,'#914f35')
        for i in range(3):s.dot(-46+26*i,-31-i%2*13,9,'#914f35')
    elif what=='shirt':
        s.shape('M -48 -91 L -105 -76 L -143 -4 L -87 20 L -68 0 L -70 107 L 73 107 L 66 3 L 88 22 L 146 -5 L 106 -73 L 52 -94 Q 0 -28 -48 -91 Z','#e94146',INK,8)
        s.star(0,14,57,CREAM,INK,5,5,.52)
        s.line(-59,84,64,84,'#ff9972',7)
    elif what=='frame':
        s.box(-132,-100,264,202,'#d97639',12,INK,8)
        s.box(-110,-80,219,159,CREAM,6,INK,5)
        with s.place(43,7,4,.30):duck_head(s,t,'joy')
        with s.place(-42,10,-7,.29):cat_head(s,t,'grin')
    elif what=='swatter':
        with s.place(0,-9,33):
            s.box(-17,15,34,138,TEAL,11,INK,7)
            s.e(0,-44,76,90,'#f3ffd7',INK,8)
            p=sk.Path();p.addOval(oval(0,-44,69,83))
            with s.clip(p):
                for i in range(11):
                    s.line(-73+i*15,-136,-73+i*15,75,'#70a6a6',3)
                    s.line(-90,-126+i*16,90,-126+i*16,'#70a6a6',3)
            s.dot(0,80,8,CORAL,INK,3)
        s.star(89,-69,27,YELLOW,INK,4)
    elif what=='coin':coin(s)
    elif what=='pillow':
        s.shape('M -114 -51 Q -157 -113 -77 -82 Q 6 -98 76 -74 Q 148 -95 116 -40 Q 131 5 118 53 Q 148 119 80 84 Q 0 104 -96 76 Q -153 103 -122 41 Q -131 0 -114 -51 Z','#bde5e9',INK,7)
        s.trace('M -107 -62 L -66 -31 M 116 61 L 77 35 M 113 -59 L 78 -37 M -113 53 L -72 33','#588caa',5)
        for j in range(3):s.star(-46+43*j,12-(j%2)*29,23,YELLOW,INK,3,5,.5,t*.6)
    elif what=='fish':fish(s,t)
    elif what=='pot':
        for d in (-1,1):s.e(115*d,-9,34,29,None,INK,14)
        s.box(-108,-49,216,150,'#86c2cb',27,INK,8)
        s.line(-85,40,85,40,'#4d8397',6)
        s.e(0,-49,109,31,'#fb833a',INK,7)
        for i in range(9):s.e(79*sin(i*1.87),-51+17*sin(i*.85),12,6,'#538a3e' if i%2 else CREAM)
        for i in range(3):
            with s.place(i*50-50+4*sin(t*5),-78):s.trace('M 0 -4 Q 18 -24 2 -40 Q -18 -49 3 -69',WHITE,6)
        if n==41:
            s.box(-27,-12,66,57,YELLOW,11,INK,6)
            s.trace('M -15 -14 Q -14 -73 27 -22 L 27 -14',INK,8)
            s.dot(4,11,8,INK)
            s.line(4,10,4,28,INK,6)
    elif what=='balloon':
        for i in (-1,1,0):
            with s.place(0,106,i*26+sin(t*3+i)*4):
                s.trace('M 0 0 Q -14 -77 0 -112',INK,4)
                s.e(0,-157,54,70,[YELLOW,CORAL,'#4dcac5'][i+1],INK,6)
                s.e(-23,-186,11,18,WHITE)
                s.poly([(-11,-74),(0,-92),(11,-74)],TEAL,INK,4)
    elif what=='remote':
        with s.place(0,0,-17):
            s.box(-54,-130,108,263,'#475575',18,INK,8)
            s.dot(-23,-93,14,CORAL,INK,4)
            s.dot(0,-16,36,'#8393ac',INK,4)
            s.dot(0,-16,19,YELLOW,INK,4)
            for j in range(9):s.dot(-27+27*(j%3),49+j//3*27,9,CREAM,INK,4)
    elif what=='scissors':
        for d in (-1,1):
            with s.place(0,0,d*(24+8*sin(t*7))):
                s.e(0,81,29,42,None,INK,22)
                s.e(0,81,29,42,None,CORAL,12)
                s.shape('M -15 44 L -14 -122 Q 8 -117 11 -16 L 10 40 Z','#bcdae3',INK,5)
        s.dot(0,0,12,YELLOW,INK,4)
    elif what=='kite':
        s.trace('M 3 21 C 43 91 -48 102 18 155',INK,5)
        s.poly([(0,-117),(111,-42),(0,81),(-111,-42)],CORAL,INK,7)
        s.poly([(0,-117),(111,-42),(0,-42)],YELLOW,INK,5)
        s.poly([(-111,-42),(0,-42),(0,81)],TEAL,INK,5)
        s.star(0,-42,23,CREAM,INK,3,5,.54)
        for j in range(2):
            with s.place(11-j*13,81+j*42,13*sin(t*4+j)):
                s.poly([(-25,-16),(26,16),(26,-16),(-25,16)],YELLOW,INK,4)
    elif what=='statue':
        with s.place(0,-26,0,.45):cat_head(s,t,'flat',0,.5,(1,0))
        s.box(-92,43,184,47,'#a3a2ab',8,INK,7)
        s.box(-114,81,228,36,'#718091',8,INK,6)
        s.label('10K',0,81,45,CREAM,'round',INK,4)
    elif what=='router':
        for d in (-1,1):s.line(d*95,19,d*118,-100,INK,14)
        s.box(-141,0,282,85,'#eaead5',14,INK,7)
        s.box(-123,33,246,38,'#3b4b5e',9,INK,5)
        for j in range(6):s.dot(-96+37*j,52,8,'#7fdb6f' if sin(t*7+j)>0 else '#ff7258')
        wifi(s,0,-63,1.48,TEAL)
    else:raise KeyError('No drawing for '+what)
