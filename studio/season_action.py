"""Prop-specific motion for the new original shorts."""
from ink import *
from objects import item


def perform(s,e,t,u,actors):
    k=sin(pi*u)**2
    x,y,rotation,scale=800,592-49*k,7*sin(2*pi*u),1.04+.07*k
    floaters={'balloon','kite','umbrella','pillow'}
    liquids={'tea','bottle','soda','pot','rice'}
    electronics={'phone','laptop','printer','robot','router','remote'}
    food={'bread','egg','banana','fish','melon','cake','moon'}
    if e.prop in floaters:
        x+=97*sin(pi*u);y-=151*k;rotation=16*sin(t*3)
    elif e.prop in liquids:
        y+=7*sin(t*18)*k;rotation=10*sin(2*pi*u)
    elif e.prop in electronics:
        x+=13*sin(t*23)*k;scale+=.15*k
    elif e.prop in food:
        y-=54*abs(sin(2*pi*u));rotation=18*sin(2*pi*u)
    elif e.prop in {'coin','pig','keys','card','ticket'}:
        rotation=25*sin(2*pi*u);y-=97*k
    elif e.prop in {'clock','calendar','book','sign','frame'}:
        scale+=.25*k;rotation=-12+24*u
    with s.place(x,y,rotation,scale):item(s,e.prop,t,e.n,True)
    if e.prop in liquids:
        for j in range(7):
            v=(u*1.6+j*.17)%1
            s.e(x+71*sin(j*3+t),y-78-112*v,5+4*sin(pi*v),7+5*sin(pi*v),fade('#b4f3e8',k*(1-v)))
    elif e.prop in electronics:
        for side in (-1,1):
            for j in range(3):
                px=x+side*(143+23*j)
                s.line(px,y-52-11*j,px+side*18,y-69-19*j,fade(YELLOW,k*.9),5)
    elif e.prop=='lamp':
        for j in range(7):
            angle=j*pi/6
            s.line(x+135*cos(angle),y-130-115*sin(angle),x+165*cos(angle),y-130-145*sin(angle),fade(YELLOW,k),7)
    else:
        for j in range(4):
            angle=j*pi/2+t*.17
            s.star(x+(182+8*j)*cos(angle),y-70+104*sin(angle),10+6*k,fade(CREAM,k),None,3,4,.4,angle)
