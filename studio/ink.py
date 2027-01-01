"""Small drawing vocabulary for cel animation. All art is built in a 1600 × 900 stage."""
from contextlib import contextmanager
from functools import lru_cache
from math import sin, cos, pi, exp
from pathlib import Path
import re
import skia as sk

W, H = 1600, 900
INK = '#342038'
INK2 = '#562e37'
CREAM = '#fff5d6'
WHITE = '#fffef4'
YELLOW = '#ffcf49'
CORAL = '#ff594c'
TEAL = '#087774'
FONTDIR = Path(__file__).parent / 'fonts'


def clamp(x, lo=0, hi=1):
    return max(lo, min(hi, x))


def ramp(t, a, b):
    return clamp((t - a) / (b - a))


def smooth(t, a, b):
    x = ramp(t, a, b)
    return x*x*(3-2*x)


def mix(a, b, t):
    return a+(b-a)*t


def pop(t, a, length=.3, heft=1.8):
    u = ramp(t, a, a+length)-1
    return 1+(heft+1)*u**3+heft*u**2


def pulse(t, a, b, soft=.15):
    return smooth(t, a, a+soft)*(1-smooth(t, b-soft, b))


def swing(t, a, duration, frequency=20):
    u = max(0, t-a)
    return exp(-4*u/duration)*sin(u*frequency) if 0 < u < 2*duration else 0


@lru_cache(8192)
def rgba(c):
    if isinstance(c, int):
        return c
    h = c.lstrip('#')
    if len(h) == 3:
        h = ''.join(n+n for n in h)
    return int((h[6:8] or 'ff')+h[:6], 16)


def fade(c, a):
    x = rgba(c)
    return (x & 0xffffff) | (round((x >> 24)*clamp(a)) << 24)


@lru_cache(8192)
def _paint(color, w):
    p = sk.Paint(Color=rgba(color), AntiAlias=True)
    if w > 0:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(sk.Paint.kRound_Join)
        p.setStrokeCap(sk.Paint.kRound_Cap)
    return p


def paint(c, w=0):
    if isinstance(c, sk.Shader):
        p = sk.Paint(AntiAlias=True)
        p.setShader(c)
        return p
    return _paint(c, w)


def grad(x1,y1,x2,y2,*colors):
    return sk.GradientShader.MakeLinear([(x1,y1),(x2,y2)], [rgba(c) for c in colors])


def radial(x,y,r,*colors):
    return sk.GradientShader.MakeRadial((x,y),r,[rgba(c) for c in colors])


@lru_cache(12)
def face(name):
    font = sk.Typeface.MakeFromFile(str(FONTDIR/(name+'.ttf')))
    if not font:
        raise ValueError(name)
    return font


@lru_cache(160)
def font(name, size):
    f = sk.Font(face(name),size)
    f.setSubpixel(True)
    f.setHinting(sk.FontHinting.kNone)
    f.setLinearMetrics(True)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    return f


def measure(txt, size, family='round'):
    return font(family,size).measureText(txt)


_tokens = re.compile(r'[MLQCZ]|-?(?:\d*\.)?\d+(?:[eE][-+]?\d+)?')


@lru_cache(1400)
def path(d):
    tokens = iter(_tokens.findall(d))
    p = sk.Path()
    for op in tokens:
        if op == 'M':
            p.moveTo(float(next(tokens)),float(next(tokens)))
        elif op == 'L':
            p.lineTo(float(next(tokens)),float(next(tokens)))
        elif op == 'Q':
            p.quadTo(*(float(next(tokens)) for _ in range(4)))
        elif op == 'C':
            p.cubicTo(*(float(next(tokens)) for _ in range(6)))
        elif op == 'Z':
            p.close()
        else:
            raise ValueError('Expected an absolute path command, got '+op+' in '+d)
    return p


def oval(x,y,rx,ry):
    return sk.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry)


class Stage:
    def __init__(self, width=1920, height=1080, logical=W, gpu=False):
        self.surface = None
        if gpu:
            from gpu_stage import surface
            self.surface = surface(width,height)
        if self.surface is None:self.surface = sk.Surface(width,height)
        self.c = self.surface.getCanvas()
        self.c.clear(0x00000000)
        self.c.scale(width/logical, width/logical)

    def snapshot(self):
        return self.surface.makeImageSnapshot()

    def save(self, file, q=95):
        suffix = Path(file).suffix.lower()
        fmt = {'.jpg':sk.kJPEG,'.webp':sk.kWEBP,'.png':sk.kPNG}[suffix]
        Path(file).write_bytes(self.snapshot().encodeToData(fmt, q).bytes())

    @contextmanager
    def place(self, x=0,y=0,angle=0,sx=1,sy=None):
        c = self.c
        c.save()
        c.translate(x,y)
        if angle:
            c.rotate(angle)
        if sx != 1 or sy is not None:
            c.scale(sx,sx if sy is None else sy)
        try:
            yield
        finally:
            c.restore()

    @contextmanager
    def clip(self, shape):
        self.c.save()
        if isinstance(shape, str):
            shape = path(shape)
        if isinstance(shape, sk.Rect):
            self.c.clipRect(shape,True)
        else:
            self.c.clipPath(shape,True)
        try:
            yield
        finally:
            self.c.restore()

    def img(self, img, x=0, y=0, w=W, h=H, alpha=1):
        p = sk.Paint(Alphaf=clamp(alpha)) if alpha < 1 else None
        self.c.drawImageRect(img, sk.Rect.MakeXYWH(x,y,w,h), sk.SamplingOptions(sk.FilterMode.kLinear), p)

    def shape(self, p, fill=None, edge=None, w=6):
        if isinstance(p, str):
            p = path(p)
        if fill is not None:
            self.c.drawPath(p,paint(fill))
        if edge is not None and w>0:
            self.c.drawPath(p,paint(edge,w))

    def trace(self, p, edge=INK, w=6):
        self.shape(p,None,edge,w)

    def poly(self, pts, fill=None, edge=None, w=6, closed=True):
        p=sk.Path()
        p.moveTo(*pts[0])
        for pt in pts[1:]:
            p.lineTo(*pt)
        if closed:
            p.close()
        self.shape(p,fill,edge,w)

    def line(self, x0, y0, x1, y1, color=INK, w=6):
        if w>0:
            self.c.drawLine(x0,y0,x1,y1,paint(color,w))

    def box(self, x,y,w,h, fill, r=0, edge=None, sw=6):
        b=sk.Rect.MakeXYWH(x,y,w,h)
        if fill is not None:
            self.c.drawRoundRect(b,r,r,paint(fill))
        if edge is not None and sw>0:
            self.c.drawRoundRect(b,r,r,paint(edge,sw))

    def e(self,x,y,rx,ry,fill,edge=None,w=6):
        b=oval(x,y,rx,ry)
        if fill is not None:
            self.c.drawOval(b,paint(fill))
        if edge is not None and w>0:
            self.c.drawOval(b,paint(edge,w))

    def dot(self,x,y,r,fill,edge=None,w=6):
        self.e(x,y,r,r,fill,edge,w)

    def label(self,txt,x,y,size,col=WHITE,face='round',edge=None,w=5,align='center'):
        f=font(face,size)
        width=f.measureText(txt)
        xx=x-width*{'left':0,'center':.5,'right':1}[align]
        if edge is not None and w>0:
            self.c.drawString(txt,xx,y,f,paint(edge,w))
        self.c.drawString(txt,xx,y,f,paint(col))
        return width

    def star(self,x,y,r,col=YELLOW,edge=None,w=3,n=4,inner=.38,spin=0):
        pts=[]
        for i in range(2*n):
            a=i*pi/n+spin
            b=r*(1 if i%2==0 else inner)
            pts.append((x+b*sin(a),y-b*cos(a)))
        self.poly(pts,col,edge,w)
