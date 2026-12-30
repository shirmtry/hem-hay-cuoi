"""Blocking, acting, and continuity for the counter. Camera work lives in film.py."""
import json
from bisect import bisect_right
from math import radians
from props import *
from alley import background, counter, phin, straws
from story import BUILD, LINES, FPS, OUTRO

DATA=json.loads((BUILD/'timeline.json').read_text(encoding='utf-8'))
LINES_BY_ID=DATA['lines']
FRAMES=DATA['frames']
DURATION=FRAMES/FPS
TAIL=DURATION-OUTRO


def at(key): return LINES_BY_ID[key]['start']
def end(key): return LINES_BY_ID[key]['end']


def active(t):
    return max(0,bisect_right([at(l.key)-.12 for l in LINES],t)-1)


def speech(t):
    j=active(t)
    ln=LINES[j]
    key=ln.key
    info=LINES_BY_ID[key]
    i=round((t-info['start']+.029)*FPS)
    env=info['lips']
    op,vowel=(0,.4)
    if 0<=i<len(env):
        a=env[max(0,i-1)]
        b=env[i]
        c=env[min(len(env)-1,i+1)]
        op=(.17*a[0]+.64*b[0]+.19*c[0])*(.92+.08*sin(t*34))
        vowel=clamp((a[1]*.35+b[1]*.65-.2)*1.55)
    return key,ln.actor,op,vowel


# Per line: facial expression of the speaker AND listener, with distinct head tilts.
ACTING={
    'ask':       ('calm','calm',-5,3),
    'order':     ('calm','joy',3,-5),
    'milk':      ('joy','calm',7,4),
    'again':     ('calm','calm',-7,-2),
    'order2':    ('doubt','smug',8,-5),
    'confused':  ('worry','doubt',-9,7),
    'black':     ('flat','doubt',3,-3),
    'now':       ('worry','calm',-7,-3),
    'order3':    ('panic','calm',5,4),
    'double':    ('stern','shock',7,7),
    'yellow':    ('crazy','worry',-7,6),
    'beg':       ('plead','doubt',5,-5),
    'told':      ('shock','stern',-3,-7),
    'pw':        ('shock','flat',5,3),
    'spell':     ('shock','smug',-5,1),
    'connected': ('grin','flat',4,-4),
    'ride':      ('speed','calm',-6,-4),
    'no':        ('flat','doubt',2,6),
    'walk':      ('speed','doubt',-2,5),
    'pay':       ('speed','stern',0,-10),
    'price':     ('calm','shock',-6,9),
    'soap':      ('calm','worry',6,-6),
    'bath':      ('joy','shock',-5,6),
    'near':      ('calm','doubt',7,-9),
    'distance':  ('smug','shock',-4,3),
    'both':      ('calm','panic',3,-6),
    'oneway':    ('flat','shock',0,7),
}

DRINKS=[(end('milk'),2.15),(end('black'),1.90),(end('double'),1.20),(end('double')+1.20,1.20)]
LAUNCH=end('walk')+.29
RETURN=end('pay')+.63
LEAVE=TAIL-.72


def blink(t,duck=False):
    beats=([3.2,6.36,8.59,10.4,13.1,15.15,17.37,19.48,22.52,24.26,26.8,29.52,30.84,32.49,35.05,37.18,38.32,40.29,42.56,46.4,48.38,50.37,51.75,52.07,54.83,57.55,58.12,61.27,63.51,65.39,67.71,68.08,69.56,71.25,73.15]
           if duck else [3.5,5.83,7.64,8.61,10.73,13.11,15.77,17.26,17.53,19.55,20.88,23.1,25.75,26.27,28.88,32.18,34.26,36.44,38.41,39.24,40.12,41.88,45.12,46.5,47.87,49.7,50.87,55.7,57.31,59.37,60.81,63.44,65.59,67.46,69.54,71.56,73.32])
    return max((max(0,1-abs(t-b)/.102) for b in beats),default=0)


def drink_action(t):
    for i,(base,d) in enumerate(DRINKS):
        a=t-base
        if -.31<a<d+.08:
            fast=i>1
            arrival=.19 if fast else .25
            start=.32 if fast else .57
            stop=.81 if fast else d-.61
            down=.99 if fast else d-.23
            tilt=pulse(a,start-.17,stop+.155,.158)
            reach=pulse(a,-.13,down+.20,.21)
            hand=pulse(a,-.31,arrival+.26,.20)
            return i,a,arrival,start,stop,down,tilt,reach,hand
    return (-1,0,0,0,0,0,0,0,0)


def extra(t,who,key):
    # Anticipation, fast attack and small overshoot on each change of acting pose.
    w=at(key)
    impulse=swing(t,w-.15,.68,15)
    inertia=swing(t,end(key)-.02,.56,15)
    return (impulse*13+inertia*9) if who else (impulse*4-inertia*6)


def pose(t):
    key,speaker,op,vow=speech(t)
    feeling,face2,tilt1,tilt2=ACTING[key]
    k=active(t)
    p=pop(t,at(key)-.125,.33,.84)
    past=ACTING[LINES[max(0,k-1)].key]
    tilt1=mix(past[2],tilt1,p)
    tilt2=mix(past[3],tilt2,p)
    a=op if speaker=='mit' else 0
    b=op if speaker=='mo' else 0
    i,elapsed,arrival,drink,stop,down,lean,reach,serve=drink_action(t)
    shake=pulse(t,end('black')+1.31,end('walk')+.08,.31)*2.6
    shake+=pulse(t,end('double')+2.04,at('no'),.38)*4.7
    shake+=pulse(t,RETURN,at('bath'),.38)*2.1
    shake*=1-.85*pulse(t,at('spell')-.3,at('connected')+.38,.22)
    mt=extra(t,speaker=='mit',key)
    dt=extra(t,speaker=='mo',key)
    mx=402+7*sin(2.22*t)+lean*94+shake*sin(t*63)+mt*.36
    my=357+5*sin(t*4.66)+lean*39+shake*sin(52*t)+mt-10*a
    ma=tilt1*(1-lean)+lean*9+1.75*sin(3.1*t)-a*2.6
    dx=1190+6*sin(2.73*t)-serve*44-dt*.3
    dy=347+6*sin(t*3.33)+dt-9*b+serve*11
    da=tilt2+sin(3*t)*1.31+b*2.5-serve*8
    gaze=[1,-.10]
    gaze2=[-1,.09]
    downlook=pulse(t,2.31,3.71,.32)+pulse(t,end('told')-.12,end('connected')-.5,.28)
    gaze[0]-=downlook*2.1
    gaze[1]+=downlook*1.50
    if key in ('again','confused','black','yellow','pay','beg','soap','bath'):
        gaze2[1]=.55*sin(3*t)
    if key=='soap':
        gaze2[1]=-1
        gaze[1]=-1.31*smooth(t,at('soap')+.55,at('soap')+1.39)
    if key=='yellow':
        gaze[0]=1.16*sin(t*4.8)
        gaze[1]=-.87+.5*cos(t*10)
        if t>end(key)-1.18:
            feeling='hear'
    if key=='beg':
        mx+=44
        my+=10
    if key=='double' and t>at('double')+1.22:
        feeling='speed'
    if key=='connected' and t>at(key)+.36:
        feeling='joy'
    if key=='oneway' and t>end(key)-1.05:
        feeling='grin'
        face2='panic'
    if key=='bath' and t<at(key)+.87:
        feeling='calm'
    if key=='milk' and t<at(key)+.47:
        feeling='shock'
    if key=='order' and t>at(key)+.69:
        face2='calm'
    if key=='price' and t>at(key)+.65:
        gaze2[1]=-1.04
    if serve>.01:
        gaze=[.8,.93]
        gaze2=[-1,.87]
        if i<2:
            feeling='calm'
        if i>0:
            face2='doubt'
    if lean>.32:
        feeling='gulp'
        my+=3.5*sin(t*53)
    if i>=0 and elapsed>stop+.12:
        feeling=['joy','shock','crazy','crazy'][i]
    if end('double')+2.15<t<at('yellow'):
        feeling='crazy'
    if LAUNCH-.32<t<RETURN:
        u=smooth(t,LAUNCH-.30,LAUNCH-.03)
        mx+=u*82
        my+=u*51
        ma+=u*10
        gaze=[-1.4,.14]
        if t>LAUNCH+.06:
            face2='shock' if t<at('pay')-.15 else 'stern'
    if LAUNCH<t<RETURN-.24 or t>LEAVE:
        tm=t-(LAUNCH if t<RETURN else LEAVE)
        dx+=47*swing(tm,0,.87,17)
        da+=23*swing(tm,0,.87,17)
    if t>RETURN-.18:
        dx+=44*swing(t,RETURN-.07,.83,17)
        da+=26*swing(t,RETURN-.07,.92,14)
        mx+=67*swing(t,RETURN,.84,18)
        my+=17*swing(t,RETURN,.54,21)
        if t<at('price'):
            feeling='grin'
            face2='shock'
    shift=(-920*(1-pop(t,2.0,.63,.82))-1160*smooth(t,LAUNCH-.015,LAUNCH+.17)
           +1160*smooth(t,RETURN-.17,RETURN+.03)-1130*smooth(t,LEAVE-.02,LEAVE+.17))
    mx+=shift
    state=locals()
    return state


def coffee(s,t,z):
    i=z['i']
    for n,(base,d) in enumerate(DRINKS):
        if t<base-.1:
            continue
        dest=[(1038,719),(908,709),(777,720),(651,731)][n]
        # Empty glasses settle in a row, with a small spring after the dash.
        jiggle=sum(swing(t,q+.042*n,.76,22) for q in [LAUNCH,RETURN,LEAVE])
        if n!=i:
            iced(s,dest[0]+9*jiggle,dest[1]-abs(20*jiggle),0,t,n,13*jiggle,
                 straw=((-1 if n%2 else 1)*48,-197),scale=.80)
            continue
        e=z['elapsed']
        f=pop(e,-.115,z['arrival']+.115,.28)
        in_hand=z['lean']
        drop=smooth(e,z['stop'],z['down'])
        mx,my=z['mx'],z['my']
        x=mix(mix(1107,689,f),mx+96,in_hand)
        y=mix(mix(594,706,f),my+302,in_hand)
        x=mix(x,dest[0],drop)
        y=mix(y,dest[1],drop)+swing(e,z['down'],.40,25)*11
        scale=1-.2*drop
        a=radians(z['ma'])
        # Transform the cat's lips into glass space so the straw stays attached.
        target=(mx+44*cos(a)-82*sin(a),my+44*sin(a)+82*cos(a))
        touch=pulse(e,z['drink']-.095,z['stop']+.095,.10)
        straw=(mix(mix(-76,(-1 if n%2 else 1)*48,drop),target[0]-x,touch),
               mix(mix(-239,-197,drop),target[1]-y,touch))
        iced(s,x,y,1-smooth(e,z['drink'],z['stop']),t,n,straw=straw,scale=scale,shadow=e>z['arrival']-.06)
        if f<.99:
            for j in range(3):
                s.line(x+70,y-32-42*j,x+147+30*sin(j),y-32-42*j,CREAM,5)
        if e>0 and e<z['down']+.12:
            hold=pulse(e,.01,z['stop']+.23,.19)
            z['right']=(mix(z['right'][0],min(685,x-62),hold),mix(z['right'][1],y-73,hold))
            z['rpose']='rest'
            z['rangle']=-24
        if e<z['arrival']+.15:
            z['serve_pos']=(x+78,y-64)


def hands(t,z):
    key=z['key']
    def gesture(k,lead=.04):
        return pulse(t,at(k)-.2+lead,end(k)+.27,.23)
    sh=z['shift']
    # Mít gestures, counts, reaches into his pocket, then comes back with cash.
    phone=pulse(t,2.27,end('ask')+.58,.39)+pulse(t,at('again')-.21,end('confused')+.30,.27)
    phone+=pulse(t,at('now')-.37,end('order3')+.17,.24)+pulse(t,at('beg')-.17,end('ride')+.25,.33)
    cash=pulse(t,RETURN-.08,end('bath')+.25,.31)
    z['phone']=phone
    z['cash']=cash
    z['left']=(sh+242+sin(t*4)*6-47*phone,672-phone*(104+14*sin(t*6))+z['shake']*sin(t*32))
    point=gesture('milk')+gesture('confused')+gesture('oneway',.85)
    two=gesture('double',1.06)
    opened=gesture('ask',1)+gesture('black')+gesture('beg')+gesture('no')+gesture('distance')
    r=clamp(point+two+opened+cash)
    z['right']=(sh+550+108*r+57*cash+7*sin(4*t),671-r*(130+16*sin(6*t))-12*cash)
    z['rpose']='point' if point>.10 else 'two' if two>.08 else 'open' if opened>.10 else 'rest'
    z['rangle']=opened*35-7+9*sin(t*5)*r
    white=gesture('told')+gesture('order')+gesture('order3')+gesture('ride')+gesture('soap')
    wing=gesture('order2')+gesture('pw')+gesture('spell')+gesture('pay')+gesture('near')+gesture('both')
    fly=clamp(white+wing+z['serve'])
    z['wing']=wing
    z['white']=white
    z['dleft']=(966-fly*(51+51*gesture('pay'))+8*sin(4*t),666-fly*(146+21*sin(5*t))+z['b']*11)
    z['dright']=(1352+sin(t*3)*5,672-46*gesture('pay')+3*cos(t*4))


def dash(s,t):
    for a,dir in [(LAUNCH,-1),(RETURN,1),(LEAVE,-1)]:
        u=t-a
        if -.17<u<.83:
            p=pulse(u,-.145,.36,.16)
            for i in range(20):
                span=200+i%4*115
                x=195+dir*2000*u+(i*47)%245
                y=275+i*19+10*cos(8*t+i)
                s.line(x,y,x+span,y,fade([WHITE,YELLOW,'#ff8527',BLUE][i%4],p*.9),3+i%6*2)
            if u>.015:
                for i in range(11):
                    r=(32+23*sin(i*2.5))*pulse(u,0,.78-i%4*.07,.12)
                    x=131+i*42+dir*u*(172+55*sin(i))
                    y=556+53*sin(i*.8)-u*(153+56*cos(i))
                    if r>1:
                        s.dot(x,y,r,fade('#fff6d7',1-u),fade('#b68355',.66-u),3)
            for i in range(7):
                k=ramp(u,0,.68)
                if 0<k<1:
                    with s.place(354+dir*500*k+166*sin(i),504-253*sin(k*pi+i*.27),k*720+i*19):
                        s.e(0,0,6,17,fade(CORAL,1-k))


def counter_scene(s,t):
    z=pose(t)
    hands(t,z)
    mx,my,ma=z['mx'],z['my'],z['ma']
    dx,dy,da=z['dx'],z['dy'],z['da']
    soap=t>=RETURN-.22
    cat=mx>-385
    background(s,t)
    if cat:
        cat_body(s,mix(396+z['shift'],mx,.6),min(383,my+8),t,soap)
    duck_body(s,dx,dy-6,t)
    s.img(counter(),0,630,W,270)
    for x,w in [(mx,188),(dx,197)]:
        s.e(x,678,w,30,'#5c2f3e32')
    if cat:
        with s.place(mx,my,ma,1+.018*z['a']-.08*z['lean'],1-.023*z['a']+.027*z['lean']):
            cat_head(s,t,z['feeling'],z['a'],z['vow'],z['gaze'],blink(t),1,soap)
    with s.place(dx,dy,da,1+.018*z['b'],1-.025*z['b']):
        gleam=0
        for k in ['order','order2','told','near','both']:
            if at(k)-.16<t<at(k)+.36:
                gleam=ramp(t,at(k)-.16,at(k)+.36)
        duck_head(s,t,z['face2'],z['b'],z['vow'],z['gaze2'],blink(t,True),-1,gleam)
    dash(s,t)
    # The serving wing passes behind the glasses but in front of the apron.
    dleft=z['dleft']
    if z['i']>=0 and z['elapsed']<z['arrival']+.15:
        dleft=(mix(dleft[0],1090-302*pop(z['elapsed'],-.115,z['arrival']+.115,.31),z['serve']),
               mix(dleft[1],603,z['serve']))
    arm(s,(dx-115,dy+186),dleft,True,65)
    arm(s,(dx+120,dy+182),z['dright'],True,51)
    paw(s,*dleft,-1,-39*z['white']-19*z['wing']+6*sin(t*4),
        'point' if z['white']>.16 else 'open' if z['wing']>.13 else 'rest',True)
    paw(s,*z['dright'],-1,6,'rest',True)
    coffee(s,t,z)
    if cat:
        lx,ly=z['left']
        rx,ry=z['right']
        arm(s,(mx-108,my+185),z['left'],False,35)
        arm(s,(mx+101,my+185),z['right'],False,32 if z['i']>=0 else 56)
        if z['phone']>.08:
            with s.place(lx-8,ly-42*z['phone'],0,z['phone']):
                phone_back(s,0,0,-11+3*sin(t*4)+z['shake']*sin(43*t))
        if z['cash']>.1:
            with s.place(rx+17,ry-62,0,z['cash']):
                banknote(s,0,0,t)
        paw(s,lx,ly,1,-15*z['phone'])
        paw(s,rx,ry,1,z['rangle'],z['rpose'])
    if cat and soap:
        for i in range(9):
            v=((t-RETURN)*.41+i*.183)%1
            r=(9+9*(i%3))*pulse(v,0,.99,.13)
            if r>.5:
                bubble(s,mx+(-1)**i*(209+38*sin(t*2+i)+91*v),332-409*v+46*cos(i),r)
    straws(s)
    phin(s,1494,722,t)
    return z
