"""Close-up props in local coordinates. Silhouettes also appear in the title art."""
from props import *
from alley import plant, phin
from places import PALETTES


def paper(s,x,y,angle,fill=CREAM):
    with s.place(x,y,angle):
        s.box(-76,-102,152,204,fill,7,INK,6)
        s.box(-57,-76,83,14,TEAL,3)
        for j,w in enumerate([112,105,93,111,65]):
            s.line(-55,-37+j*16,-55+w,-37+j*16,'#8f8984',5)
        s.trace('M 5 54 Q -18 93 25 55 Q 45 96 58 49',CORAL,5)


def book(s,t,c,mark):
    with s.place(0,0,-7):
        s.box(-101,-83,204,192,'#893d30',15,INK,7)
        s.box(-89,-91,183,181,CREAM,10,INK,5)
        s.line(-72,83,86,83,'#dda164',4)
        s.box(-101,-113,193,190,c,14,INK,7)
        s.box(-88,-110,23,185,'#562f484f',9)
        s.box(-50,-78,119,68,CREAM,7,INK,4)
        s.label(mark,8,-30,37,INK,'round')
        s.star(9,34,26,YELLOW,INK,4,5,.55,t*.34)
        for i in range(5):s.line(-117,-69+i*28,-87,-69+i*28,'#fff0ae',6)


def clock_face(s,t,alarm=True):
    for d in (-1,1):
        s.line(d*57,62,d*75,96,INK,21)
        s.line(d*57,62,d*75,96,'#ffb03a',9)
        if alarm:
            with s.place(d*69,-78,d*(38+8*sin(28*t))):
                s.line(0,-11,0,35,INK,10)
                s.dot(0,-42,12,YELLOW,INK,5)
                s.shape('M -55 6 Q -56 -41 0 -41 Q 51 -40 53 6 Z',CORAL,INK,7)
                s.trace('M -39 -10 Q -29 -26 -12 -27','#ffc788',7)
    s.dot(0,0,98,'#f35943',INK,8)
    s.dot(0,0,81,'#fff9de',INK,5)
    for j in range(12):
        with s.place(0,0,j*30):s.line(0,-67,0,-60,INK,5)
    with s.place(0,0,179):s.line(0,0,0,-39,INK,10)
    with s.place(0,0,-6):s.line(0,0,0,-58,INK,8)
    with s.place(0,0,93*t):s.line(0,11,0,-66,CORAL,4)
    s.dot(0,0,8,TEAL,INK,3)


def slip(s,t,c):
    with s.place(0,0,-13+3*sin(4*t)):
        s.box(-136,-67,272,134,c,17,INK,8)
        s.box(-120,-52,239,104,CREAM,10)
        for x in (-138,138):s.dot(x,0,21,INK)
        s.star(-49,0,43,YELLOW,INK,5,5,.51,.2)
        for i in range(7):
            s.line(29+i*10,-31,29+i*10,30,INK,3+i%3)
        s.line(13,-43,13,44,INK,3)


def bot(s,t,c):
    s.e(0,41,124,50,'#8296a6',INK,7)
    s.box(-123,-2,245,56,'#4a526b',18,INK,6)
    s.e(0,-4,123,49,'#f4fded',INK,7)
    s.box(-57,-93,115,95,'#b8ceca',20,INK,7)
    s.box(-46,-83,92,62,'#233142',17)
    for d in (-1,1):s.e(d*21,-52,7,14-9*max(0,sin(4*t))**20,'#6bf8c8')
    s.line(0,-96,0,-115,INK,6)
    s.dot(0,-124,12,CORAL,INK,4)
    s.box(-36,17,72,13,c,6)
    for i in range(3):s.dot(67+i*11,38-i*4,4,'#7ef8bb')


def box(s):
    s.poly([(-107,-66),(-27,-103),(110,-70),(41,-30)],'#ffde8d',INK,6)
    s.poly([(-107,-66),(41,-30),(41,106),(-107,69)],'#e89b46',INK,7)
    s.poly([(41,-30),(110,-70),(110,66),(41,106)],'#bb6332',INK,7)
    s.poly([(-53,-50),(25,-89),(55,-83),(-21,-43),(-21,2),(-53,-3)],'#ffc854','#8f5532',3)
    s.poly([(-84,2),(-21,15),(-21,54),(-84,42)],CREAM,INK,3)
    for i in range(6):s.line(-75+8*i,11+1.7*i,-75+8*i,35+1.7*i,INK,3+i%2)
    s.line(73,-9,73,33,INK2,5)
    s.trace('M 63 2 L 73 -10 L 83 -2',INK2,5)


def melon(s,t):
    s.shape('M -129 -26 C -110 145 110 145 129 -26 Z','#59bd62',INK,7)
    s.shape('M -115 -26 C -97 119 97 119 115 -26 Z',CREAM)
    s.shape('M -104 -26 C -93 102 97 100 104 -26 Z','#ff575a')
    for x,y in [(-69,-3),(-31,29),(-17,-3),(25,24),(56,-4)]:s.e(x,y,5,8,INK)
    s.e(0,-26,129,18,'#f64d52',INK,6)
    s.e(-118,-20,10,14,'#c5de63')
    s.line(-79,-31,-14,-31,'#ff9480',7)


def item(s,what,t,n=1,big=False):
    if n>51:
        from season_objects import draw_object
        if draw_object(s,what,t,n,big):return
    c=PALETTES[n%8][1]
    if what=='clock':clock_face(s,t)
    elif what=='tea':
        iced(s,0,98,.095 if big else .49,t,0,straw=(-57,-222),scale=1.24,shadow=False)
        s.e(43,-14,32,23,'#ff9260',INK,5)
        s.trace('M 45 -27 Q 54 -11 41 0','#c14944',4)
    elif what=='box':box(s)
    elif what=='scale':
        s.box(-116,-76,232,182,'#168579',29,INK,8)
        s.box(-116,-91,232,174,'#75dcbb',29,INK,8)
        s.box(-66,-74,132,57,INK,11)
        s.label('ERR' if big else '0.0',0,-31,39,'#b6ffac','round')
        for d in (-1,1):
            s.e(59*d,32,29,25,'#1ba18d')
            for i in range(3):s.dot(60*d+(i-1)*22,3+(i%2)*-10,8,TEAL)
    elif what=='printer':
        paper(s,0,-27,0)
        s.box(-119,-45,238,135,'#9fadc3',19,INK,7)
        s.box(-119,-50,238,53,'#d4eef0',15,INK,7)
        s.dot(83,-25,9,'#2fd898',INK,4)
        s.box(-91,20,182,40,INK,9)
        with s.clip(sk.Rect.MakeXYWH(-120,38,240,95)):
            paper(s,0,-9+34*sin(6*t),0)
    elif what=='egg':
        s.e(0,24,144,79,'#b7c9d1',INK,8)
        s.e(0,14,144,78,WHITE,INK,6)
        s.e(0,14,121,56,None,'#8cc6bb',5)
        s.shape('M -102 3 Q -77 -45 -24 -31 C 55 -71 57 -22 85 -19 Q 130 8 91 38 Q 5 62 -48 48 Q -100 52 -102 3 Z','#593033' if big else '#fff8e1','#984930',5)
        s.e(2,0,55,40,'#8e4425' if big else '#ffc229',INK,5)
        s.e(-12,-20,18,8,'#ffe289')
    elif what=='ticket':slip(s,t,c)
    elif what=='camera':
        s.box(-65,-93,131,74,TEAL,14,INK,7)
        s.box(-94,-78,39,24,CORAL,7,INK,6)
        s.box(-126,-63,252,154,'#376472',19,INK,7)
        s.box(-126,-57,252,51,'#b5cbd0',13,INK,6)
        s.dot(5,16,67,INK,'#fff2c2',5)
        s.dot(5,16,50,'#32828b','#5f7890',6)
        s.dot(5,16,35,INK)
        s.dot(-9,0,13,WHITE)
        s.dot(16,29,6,'#96e7d2')
        s.box(61,-46,45,27,YELLOW,7,INK,4)
        if big:s.star(93,-44,38+16*sin(13*t),WHITE,None,4,8,.38,t)
    elif what=='book':book(s,t,TEAL,'SỔ NỢ')
    elif what=='plant':plant(s,0,42,n,.78)
    elif what=='robot':bot(s,t,YELLOW)
    elif what=='phone':
        with s.place(0,0,6,1.15):
            s.box(-66,-118,132,239,'#213c4e',25,INK,7)
            s.box(-54,-106,108,215,'#5ac8b7',17)
            s.box(-21,-100,42,11,INK,5)
            s.dot(0,-51,24,CREAM)
            s.poly([(-7,-63),(-7,-39),(13,-51)],INK)
            for i in range(11):
                y=5+abs(19*sin(t*5+i*41))
                s.line(i*8-40,7-y,i*8-40,7+y,WHITE,4)
            s.box(-24,63,48,20,CORAL,11,INK,3)
    elif what=='sign':
        s.box(-10,-16,20,144,'#e0ece8',3,INK,5)
        s.dot(0,-34,94,'#2753a6',INK,7)
        s.dot(0,-34,80,None,CORAL,22)
        s.line(-56,-91,56,23,CORAL,22)
    elif what=='melon':melon(s,t)
    elif what=='rice':
        s.box(-118,-26,236,132,'#ffd596',40,INK,7)
        s.box(-58,6,116,76,CREAM,18,INK,5)
        s.box(-42,21,84,26,TEAL,6)
        s.dot(0,65,9,CORAL,INK,3)
        s.e(0,-26,118,33,'#d1b78b',INK,6)
        if big:
            for j in range(77):s.e(90*sin(j*3.59)*cos(j*.75),-25+23*sin(j*.96),7,3,WHITE)
        with s.place(0,-75 if big else -3):
            s.box(-44,-103,88,39,INK,14)
            s.shape('M -122 -27 Q -121 -87 -4 -87 Q 122 -88 122 -27 Z',CORAL,INK,7)
            s.line(-69,-65,-36,-71,'#ffbc78',7)
    elif what=='map':
        for i in range(3):
            x=-126+i*84
            dy=(-1)**i*17
            s.poly([(x,-80+dy),(x+84,-80-dy),(x+84,85-dy),(x,85+dy)],'#fee299' if i%2 else '#a4dda4',INK,6)
            s.line(x+5,-56+dy,x+74,49-dy,WHITE,11)
            s.line(x+34,58,x+62,-30,'#8abfc8',7)
        with s.place(2,-17+7*sin(t*5)):
            s.shape('M 0 30 Q -85 -63 -2 -74 Q 79 -70 0 30 Z',CORAL,INK,6)
            s.dot(0,-39,14,CREAM)
    elif what=='pig':
        for d in (-1,1):s.box(d*63-18,41,36,61,'#ec727d',11,INK,7)
        s.trace('M 92 -11 Q 145 -16 126 7 Q 115 10 117 -5 Q 128 -22 149 -15',INK,6)
        s.e(1,0,113,83,'#ff9f9e',INK,8)
        s.poly([(-91,-43),(-72,-98),(-35,-60)],'#f68a89',INK,6)
        s.line(-16,-58,53,-58,INK,9)
        s.dot(-65,-9,9,INK)
        s.e(-104,21,40,28,'#f47e83',INK,6)
        for d in (-1,1):s.e(-104+d*13,21,6,10,INK)
        s.dot(16,-103+9*sin(t*6),27,YELLOW,INK,6)
        s.label('đ',16,-92+9*sin(t*6),36,INK)
    elif what=='weight':
        with s.place(0,0,-16):
            s.box(-142,-15,284,30,'#a1ced6',5,INK,6)
            for d in (-1,1):
                s.box(d*103-22,-54,44,108,'#32517b',11,INK,6)
                s.box(d*73-19,-74,38,148,'#658ca5',13,INK,6)
                s.line(d*73-9,-46,d*73-9,11,'#aedbd4',6)
    elif what=='bell':
        s.box(-124,37,248,47,'#586678',17,INK,8)
        s.box(-17,-104,34,55,'#e4af3e',7,INK,5)
        s.box(-41,-105,82,21,CORAL,8,INK,5)
        s.shape('M -108 38 C -116 -111 109 -104 108 38 Z',grad(-117,0,114,0,'#de8432','#ffdf62','#eb9532'),INK,8)
        s.trace('M -75 -8 Q -68 -32 -35 -41',CREAM,11)
        s.line(-103,19,101,19,'#b04525',6)
    elif what=='moon':
        s.e(0,46,138,56,WHITE,INK,8)
        for i in range(12):s.dot(70*cos(i*pi/6),15+43*sin(i*pi/6),29,'#d0772d',INK,5)
        s.e(0,1,100,63,'#f3aa40','#86452e',6)
        s.e(0,-4,79,46,None,'#ad5627',5)
        s.star(0,0,39,'#ffcf62','#ad5627',4,8,.65,.3)
        if big:
            for x,y in [(94,-29),(112,9),(82,3)]:s.dot(x,y,27,'#fff0bd')
    else:
        from more_objects import extra_item
        extra_item(s,what,t,n,big)
