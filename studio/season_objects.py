"""Original props for the continuing Mít and Mơ stories."""
from ink import *
from functools import lru_cache


@lru_cache(1)
def labels():
    from series import season
    return {n:e.reveal for n,e in season().items()}


def label(s,n,y=0,width=197,size=27):
    words=labels()[n].split()
    rows=['']
    for word in words:
        candidate=(rows[-1]+' '+word).strip()
        if measure(candidate,size)>width and rows[-1]:rows.append(word)
        else:rows[-1]=candidate
    for i,row in enumerate(rows):
        s.label(row,0,y+(i-(len(rows)-1)/2)*34,size,INK,'round')


def draw_object(s,what,t,n,big=False):
    if n>51 and what=='sign':
        s.box(-10,13,20,136,'#cf8a4e',5,INK,5)
        s.box(-123,-116,246,168,YELLOW,17,INK,7)
        s.box(-112,-105,224,146,CREAM,12,INK,3)
        label(s,n,-18)
    elif n>51 and what=='book':
        s.box(-105,-131,210,259,TEAL,15,INK,7)
        s.box(-96,-120,18,237,'#045b64',5)
        s.box(-69,-81,153,147,CREAM,9,INK,4)
        label(s,n,-4,137,23)
        s.line(-62,94,67,94,YELLOW,6)
    elif n>51 and what=='card':
        s.box(-139,-86,278,174,CREAM,19,INK,7)
        s.box(-139,-86,278,47,TEAL,15,INK,5)
        label(s,n,18,242,27)
    elif what=='lamp':
        s.e(0,112,100,19,TEAL,INK,7)
        s.line(0,100,0,-66,INK,22)
        s.line(0,100,0,-66,'#e49a45',12)
        s.poly([(-68,-122),(68,-122),(122,2),(-122,2)],YELLOW,INK,7)
        s.e(0,1,122,27,CREAM,INK,7)
        s.line(77,-4,77,63,INK,4)
        s.dot(77,67,10,CORAL,INK,3)
    elif what=='calendar':
        s.box(-117,-125,234,252,CREAM,15,INK,8)
        s.box(-117,-125,234,64,CORAL,14,INK,7)
        for x in (-64,64):s.box(x-8,-145,16,43,TEAL,7,INK,4)
        s.label('THÁNG NÀY',0,-82,25,WHITE,'round')
        for j in range(4):
            for i in range(5):s.label(str(1+j*5+i),-81+40*i,-17+37*j,24,INK,'round')
        if big:s.line(-97,-30,96,99,CORAL,8)
    elif what=='laptop':
        s.box(-139,-103,278,179,TEAL,14,INK,8)
        s.box(-123,-87,246,144,'#b6eddd',6,INK,4)
        for j in range(3):s.box(-96,-56+j*31,124+j*21,11,TEAL,4)
        s.poly([(-139,76),(139,76),(170,114),(-170,114)],'#84b9c3',INK,7)
        s.box(-36,91,72,13,TEAL,3)
    elif what=='pen':
        with s.place(0,0,26):
            s.box(-23,-126,46,232,TEAL,10,INK,6)
            s.poly([(-23,94),(23,94),(0,145)],'#ffe0a2',INK,5)
            s.poly([(-9,125),(9,125),(0,145)],INK)
            s.box(-28,-136,56,46,CORAL,8,INK,5)
            s.line(10,-67,10,73,'#a4eee0',5)
    elif what=='keys':
        s.dot(-31,-61,63,None,'#8cbac8',13)
        for x,angle in [(7,-17),(-33,21)]:
            with s.place(x,10,angle):
                s.dot(0,0,36,YELLOW,INK,6)
                s.dot(0,0,15,None,INK,5)
                s.box(-11,29,22,107,YELLOW,4,INK,5)
                s.box(0,103,39,19,YELLOW,2,INK,4)
    elif what=='mirror':
        s.box(-16,46,32,111,CORAL,12,INK,6)
        s.e(0,-23,95,121,YELLOW,INK,7)
        s.e(0,-23,80,104,'#b3eeec',INK,5)
        s.line(-56,4,37,-88,WHITE,13)
        s.line(-22,27,54,-49,WHITE,7)
    elif what=='bottle':
        s.shape('M -38 -103 L 38 -103 L 38 -70 Q 73 -47 73 -15 L 73 110 Q 0 137 -73 110 L -73 -15 Q -73 -47 -38 -70 Z','#8dd9d5',INK,7)
        s.box(-43,-126,86,31,TEAL,7,INK,5)
        s.box(-68,-12,136,73,CREAM,5,INK,4)
        s.label('NƯỚC',0,32,31,TEAL,'round')
    elif what=='bag':
        s.trace('M -50 -61 L -50 -104 Q 0 -158 50 -104 L 50 -61',INK,17)
        s.box(-104,-77,208,202,'#edb767',17,INK,7)
        s.box(-80,-45,160,85,TEAL,9,INK,5)
        s.star(0,-4,29,CREAM,INK,4,5,.52)
    elif what=='bread':
        s.shape('M -111 74 L -111 -8 C -149 -41 -101 -119 -45 -97 C 12 -149 136 -97 112 -25 L 112 74 Q 0 104 -111 74 Z','#d18a42',INK,7)
        s.shape('M -85 61 L -85 -5 C -113 -37 -75 -84 -34 -70 C 11 -111 103 -72 86 -19 L 86 61 Q 0 79 -85 61 Z','#fff0b2',INK,4)
        for x,y in [(-46,-30),(32,-47),(11,22),(-55,37),(63,26)]:s.e(x,y,6,9,'#dfb868')
    elif what=='thermometer':
        s.box(-29,-137,58,237,WHITE,26,INK,6)
        s.dot(0,95,48,WHITE,INK,7)
        s.line(0,90,0,-67,CORAL,13)
        s.dot(0,95,32,CORAL)
        for j in range(6):s.line(12,-94+j*26,25,-94+j*26,INK,4)
    elif what=='broom':
        s.line(0,-147,0,55,INK,20)
        s.line(0,-147,0,55,'#b37b50',11)
        s.poly([(-32,17),(32,17),(91,126),(-91,126)],'#e7bc67',INK,7)
        s.box(-42,23,84,23,TEAL,4,INK,4)
        for j in range(5):s.line(-21+11*j,54,-66+33*j,119,'#a66f38',4)
    elif what=='chair':
        s.box(-86,-131,172,130,TEAL,13,INK,7)
        for x in (-69,69):s.line(x,-15,x,143,INK,16)
        s.box(-108,12,216,39,'#efb657',8,INK,7)
        s.line(-54,-102,54,-102,'#8ce3cf',8)
    else:return False
    return True
