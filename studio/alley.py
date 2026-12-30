"""The corner café. Layered, procedurally painted scenery and moving details."""
import random
from ink import *


def wifi(s,x,y,k=1,c=WHITE):
    with s.place(x,y,0,k):
        s.dot(0,21,6,c)
        for i in range(1,4):
            r=i*13
            s.trace(f'M {-r} {21-r} Q 0 {21-r*1.87} {r} {21-r}',c,7)


def plant(s,x,y,seed,k=1):
    r=random.Random(seed)
    with s.place(x,y,0,k):
        for i in range(22):
            dx=r.uniform(-94,94)
            dy=r.uniform(-148,-65)+abs(dx)*.49
            c=r.choice(['#186e65','#288565','#439865','#88b34e','#167772'])
            s.line(0,0,dx,dy,'#276f58',4)
            with s.place(dx,dy,r.uniform(-31,31)+dx*.7,r.uniform(.6,1.1)):
                s.shape('M 0 21 Q -48 -20 0 -74 Q 40 -22 0 21 Z',c,'#276352',2)
                s.shape('M 0 21 Q -44 -21 0 -74 Q -8 -19 0 21 Z','#fff6902e')
                s.trace('M 0 18 Q -4 -2 -1 -40','#deec8478',2)
        s.shape('M -69 -13 L 69 -13 L 52 77 Q 0 95 -52 77 Z','#c45a43','#76403e',5)
        s.shape('M -52 69 Q -11 76 7 59 L 18 -7 L -64 -6 Z','#e8814a')
        s.box(-76,-30,152,32,'#fa9d54',8,'#74413d',5)
        s.line(-61,-21,-12,-21,'#ffd377',5)


def scooter(s):
    with s.place(91,541,-3,.97):
        for x in (-94,91):
            s.dot(x,0,41,'#413948')
            s.dot(x,0,29,'#ead9ae')
            s.dot(x,0,18,'#767581')
            s.dot(x,0,10,'#dddcb7')
        s.shape('M -125 -12 Q -132 -80 -65 -80 L -18 -73 L -7 -22 L 31 -22 Q 54 -36 38 -106 L 59 -119 Q 106 -78 76 -26 Q 48 0 31 0 L -26 0 Z','#fc7350','#754348',5)
        s.shape('M -130 -17 Q -115 -70 -51 -62 Q -31 -61 -30 -28 Q -61 -53 -130 -17 Z','#ffa552')
        s.box(-112,-98,109,24,'#542f36',12,'#633c3e',4)
        s.line(68,-47,91,2,'#994f41',13)
        s.shape('M 51 -24 Q 85 -69 135 -20 L 83 -31 Z','#fb7745','#84423b',4)
        s.trace('M 28 -120 L 61 -127 L 65 -86','#774445',9)
        s.line(57,-131,39,-158,'#633d3c',5)
        s.e(35,-159,15,9,'#eef8e2','#87525b',4)
        s.dot(70,-124,19,'#ffcf6b','#823f3a',5)
        s.dot(76,-126,12,'#fffee3')


def lane(s):
    s.box(-5,-5,590,730,grad(0,60,0,560,'#67cbc9','#fff1bd'))
    for x,y in [(124,160),(337,205)]:
        for i in range(5):
            s.e(x+i*31,y-16*sin(i),51,20+i%3*11,'#fff9d9')
    for x,y,w,h,c in [(0,254,169,326,'#f1ab58'),(131,322,134,198,'#ffe9ad'),(216,373,90,155,'#ffcf80'),(321,305,145,256,'#f6ca86'),(398,213,134,361,'#dc9147')]:
        s.box(x,y,w,h,c)
        s.box(x-10,y-8,w+18,10,'#b96245')
        s.box(x-14,y-16,w+18,8,'#e98745')
        s.poly([(x+w*.47,y),(x+w,y),(x+w,y+h),(x+w*.7,y+h)],'#bd6c4235')
        for i in range(2):
            j=x+18+i*w*.41
            s.box(j,y+40,w*.25,h*.22,'#57938a',3,'#ffedaa',5)
            s.box(j+3,y+40,w*.2,h*.18,'#2c696d')
            s.line(j+w*.12,y+40,j+w*.12,y+39+h*.19,'#94c298',3)
            s.box(j-4,y+44+h*.22,w*.31,7,'#ed965b')
        s.box(x+w*.16,y+h*.56,w*.4,h*.44,'#558681')
        s.line(x,y+h*.45,x+w,y+h*.45,'#b65e4e',7)
        for i in range(10):
            s.line(x+i*w*.1,y+h*.45,x+i*w*.1,y+h*.35,'#925954',2.5)
        s.line(x,y+h*.35,x+w,y+h*.35,'#955653',4)
    s.poly([(-5,513),(515,513),(567,694),(-5,697)],'#f2c77a')
    s.poly([(-5,532),(303,517),(493,525),(576,607),(-5,652)],'#ffdf9c')
    s.line(315,542,502,553,'#fff7c8',7)
    for i in range(3):
        s.trace(f'M -52 {143+i*18} Q 288 {346+i*19} 505 {132+29*i}','#544759',3)
    s.line(356,202,378,522,'#946551',9)
    s.line(328,226,392,221,'#6a5650',6)
    s.line(356,221,364,196,'#5f4d44',4)
    r=random.Random(55)
    for x,y in [(24,366),(130,389),(407,377),(330,450),(103,248)]:
        for i in range(40):
            s.dot(x+r.uniform(-70,70),y+r.uniform(-50,50),r.uniform(10,30),r.choice(['#74a154','#abc44f','#58a26c','#8bb957']))
    s.e(112,577,179,27,'#98845c80')
    scooter(s)
    s.box(0,0,535,644,'#fff4c12e')
    s.box(390,72,184,608,'#125e60',6,'#743d35',7)
    for i in range(19):
        s.box(410,100+i*29,128,25,'#338877',3,'#244d4a',3)
        s.line(418,103+i*29,534,103+i*29,'#63a77e',3)
    s.box(541,70,42,604,'#a55334',5,'#6e3a3d',6)
    s.line(552,77,552,672,'#e69344',6)
    # Cascading bougainvillea trained around the awning.
    for i in range(14):
        x=365*i/14
        for j in range(int(19-i*.9)):
            y=89+r.uniform(0,190-10*i)+28*sin(i*1.5)
            s.e(x+r.uniform(-20,30),y,24,22,r.choice(['#18685b','#288358','#5a9d45','#89ae48']))
    for i in range(86):
        x=r.uniform(-20,320)
        y=92+r.uniform(0,194-x*.46)+27*sin(x/17)
        c=r.choice(['#e74650','#ff795f','#f14c58','#ffb19b'])
        for j in range(3):
            s.dot(x+8*sin(j*2.1),y+8*cos(j*2.1),r.uniform(6,12),c)
        if i%4==0:
            s.dot(x,y,3,'#ffe791')
    plant(s,42,627,8,.76)


def shelf(s):
    s.box(979,126,678,126,'#cc7b48')
    s.box(993,127,676,127,'#924936')
    for i in range(5):
        with s.place(1032+i*113,245,0,.82+.08*(i%2)):
            s.box(-49,-121,98,120,'#b8dac0',17,'#683940',6)
            s.box(-43,-95,86,88,'#713831',13)
            for j in range(12):
                s.e(-32+j%4*21,-81+j//4*28,10,8,'#a65738')
            s.box(-49,-124,98,20,'#e78c53',7,'#683940',5)
            s.box(-39,-80,78,50,'#ffdfa1',8)
            s.e(0,-55,14,19,'#9b5035')
            s.trace('M 1 -70 Q -6 -55 3 -39','#ffcf7a',4)
            s.line(-35,-100,-35,-38,'#fffff780',6)
    s.box(965,241,674,31,'#ad5536',6,'#66373c',6)
    s.line(977,249,1602,249,'#ed9449',7)
    s.poly([(965,275),(1660,275),(1660,366),(1039,366)],'#7a433236')
    for i in range(4):
        with s.place(1547,496-i*44,(-1)**i*4):
            s.e(-47,-19,27,17,None,'#5e6263',13)
            s.e(-47,-19,27,17,None,'#e5fff1',7)
            s.shape('M -58 -44 Q -57 13 0 12 Q 56 10 55 -44 Z','#fff6c7','#665053',4)
            s.line(-50,-32,49,-32,'#48a28d',6)
            s.e(0,-44,56,10,'#cebd8f','#685054',4)
    s.box(1289,506,345,26,'#ae5233',7,'#63393a',6)
    s.line(1301,512,1607,512,'#ffac5e',5)


def sign(s,x,y,angle):
    with s.place(x,y,angle):
        for d in (-1,1):
            s.line(90*d,-225,90*d,-67,'#674547',7)
            s.line(87*d,-225,87*d,-69,'#c8b068',2)
        s.box(-155,-83,310,191,'#a85538',36,'#613e36',7)
        s.box(-155,-92,310,188,grad(0,-87,0,99,'#096e68','#125153'),34,'#633a34',7)
        s.box(-144,-82,288,168,None,25,'#ffde87',4)
        for d in (-1,1):
            s.dot(90*d,-71,5,'#ffcf76')
            s.star(d*105,-37,11,'#ffc65c')
        s.label('CÀ PHÊ',0,-23,36,'#ffeeac','bungee')
        s.label('Cô Mơ',0,55,82,'#b94133','round','#653431',6)
        s.label('Cô Mơ',0,50,82,'#ffcc57','round')
        s.trace('M -62 67 Q 4 55 72 64','#fff4c0',4)
        s.dot(0,96,8,'#dead68','#7e412e',4)
        s.line(0,99,0,136,'#673f35',5)
        s.dot(0,152,45,'#ffce69','#764132',5)
        s.dot(0,152,37,'#fff1c7')
        wifi(s,0,152,.63,'#146261')


@lru_cache(1)
def scenery():
    s=Stage(2880,1620)
    s.box(0,0,W,H,grad(0,70,0,630,'#ef9447','#ffca72','#ffe399'))
    # Glazed kitchen tiles, seams and a diagonal morning beam.
    for j in range(4):
        for i in range(11):
            x=526+109*i
            y=393+82*j
            s.box(x,y,109,82,['#aad4a0','#b4deb5','#c5e0ae'][(i*2+j*7)%3],4,'#779f7d',2)
            s.line(x+8,y+4,x+97,y+4,'#ffebbc',3)
            s.poly([(x+9,y+14),(x+35,y+14),(x+9,y+38)],'#ffffee41')
    s.box(521,379,1100,17,'#40887b',1,'#387166',4)
    s.line(523,382,1605,382,'#85bc8b',4)
    s.poly([(518,106),(739,98),(1249,653),(531,670)],'#fff7bb78')
    s.poly([(800,95),(933,95),(1458,675),(1341,680)],'#fff7bd65')
    s.poly([(514,100),(1601,48),(1600,156),(527,197)],'#a74b2428')
    lane(s)
    shelf(s)
    plant(s,1473,82,21,.94)
    r=random.Random(7)
    for x in [1432,1473,1577]:
        for y in range(74,r.randint(205,330),23):
            dx=x+8*sin(y*.045)
            s.line(dx,y,dx+6,y+26,'#235e48',3)
            with s.place(dx,y,-46 if y%2 else 46):
                s.e(0,6,11,24,r.choice(['#317d41','#459a5c','#aec25a','#69a454']),'#366348',2)
    # Standalone frost, sun speckles and texture are drawn once at full resolution.
    for i in range(2700):
        s.e(r.uniform(0,W),r.uniform(0,678),r.uniform(.6,2.5),r.uniform(.5,1.4),r.choice(['#93372410','#fffbd428']))
    return s.snapshot()


@lru_cache(1)
def canopy():
    s=Stage(2880,306)
    for i in range(-1,14):
        x=i*128
        color='#f06343' if i%2==0 else '#ffe0a5'
        alt='#c44339' if i%2==0 else '#edaa63'
        with s.place(x,0):
            s.shape('M 0 41 L 128 41 L 128 71 Q 127 121 65 122 Q 4 121 0 77 Z','#54293039')
            s.shape('M 0 32 L 128 32 L 128 66 Q 128 106 64 111 Q 0 108 0 66 Z',color,'#863b34',5)
            s.trace('M 7 66 Q 11 99 64 102 Q 113 99 121 66',alt,7)
            s.box(-1,0,130,40,color)
            s.line(0,40,128,40,'#853f38',5)
            s.line(0,47,126,47,'#ffd598',3)
    return s.snapshot()


def background(s,t):
    s.img(scenery())
    sign(s,789,212,1.4*sin(t*1.95))
    s.img(canopy(),0,-10+2*sin(t*2),W,170)
    for n in range(34):
        x=(n*113.8+22*t+18*sin(1.33*t+n))%1660
        y=(n*227.65-15*t+5*sin(3*t+n))%638
        s.dot(x,y,1.6+n%3,fade('#fffece',.21+.19*sin(2.05*t+n)))
    for i in range(6):
        x=75+(42*t+i*145)%783
        y=(69*t+i*352)%865-93
        with s.place(x+23*sin(t*2.1+i),y,83*t+i*47,1,.32+.64*abs(sin(3*t+i))):
            s.e(0,0,11,5,'#ff806b')
            s.e(-2,-1,5,3,'#ffc887')


@lru_cache(1)
def counter():
    s=Stage(2880,486)
    s.box(0,5,W,265,grad(0,0,0,164,'#e79849','#ffca72','#f7ad58'),0,'#5c3133',8)
    s.line(0,12,W,12,'#ffdd87',6)
    r=random.Random(431)
    for i in range(53):
        x,y=r.uniform(-160,1600),r.uniform(22,145)
        s.line(x,y,x+r.uniform(20,140),y,r.choice(['#ac542b45','#ffeeaa80']),r.uniform(1,4))
    for y in [54,105]:
        s.line(0,y,W,y,'#c1773c',3)
        s.line(0,y+3,W,y+3,'#ffdb8b',2)
    s.box(-5,147,W+10,28,'#b25a35',4,'#532c32',6)
    s.line(0,150,W,150,'#ffdc80',5)
    s.box(0,176,W,97,'#136464')
    for i in range(20):
        s.line(i*88,179,i*88,280,'#103f4d',6)
        s.line(i*88+6,188,i*88+6,280,'#298373',4)
    s.box(0,175,W,22,'#3a243359')
    return s.snapshot()


def phin(s,x,y,t):
    with s.place(x,y):
        s.e(0,0,111,20,'#63233144')
        s.e(0,-9,95,16,'#fff5ca',INK,6)
        s.e(0,-12,76,10,'#5cbdab','#2b5661',3)
        s.e(57,-59,26,27,None,INK,21)
        s.e(57,-59,26,27,None,CREAM,10)
        s.shape('M -65 -88 L 63 -88 Q 67 -10 4 -10 Q -65 -8 -65 -88 Z','#fff6d2',INK,6)
        s.line(-55,-66,57,-66,'#3b9c8a',8)
        s.e(-2,-90,83,13,'#a8b5bd',INK,5)
        s.box(-61,-167,119,77,grad(-60,0,62,0,'#6b7485','#d8ece1','#b5c3c6','#6d8194'),7,INK,5)
        s.line(-37,-154,-37,-103,'#fffff5',7)
        s.e(0,-169,70,13,'#d4dfdc',INK,5)
        s.box(-17,-192,34,22,'#8598a3',7,INK,4)
        for i in range(3):
            pts=[]
            for j in range(16):
                pts.append(((i-1)*27+sin(t*3+.37*j+i)*10,-203-j*6))
            s.poly(pts,None,fade(WHITE,.38+.24*sin(3*t+i)),6,False)


def straws(s):
    with s.place(67,712,-5):
        s.e(0,3,86,20,'#67362640')
        for i,c in enumerate([TEAL,CORAL,YELLOW,TEAL,CORAL,'#4c97aa']):
            with s.place(-1,-42,9*i-23):
                y=-162-i%3*18
                s.line(0,0,0,y,INK,16)
                s.line(0,0,0,y,c,10)
                for j in range(3):
                    s.line(-3,y+19+23*j,3,y+13+23*j,WHITE,4)
        s.shape('M -61 -129 L 59 -129 L 45 0 Q 0 20 -45 0 Z','#e24a3d',INK,6)
        s.box(-65,-138,129,25,'#f8814d',8,INK,5)
        s.star(0,-56,33,'#ffce5b',None,3,5,.53,.18)
