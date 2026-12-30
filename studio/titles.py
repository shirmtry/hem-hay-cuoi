from ink import *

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


