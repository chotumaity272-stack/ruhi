import math, random
from PIL import Image, ImageDraw, ImageFilter
S=2
IV=(250,246,239);CH=(239,227,208);NU=(217,191,163);GO=(168,121,63);CB=(59,42,36);RD=(140,38,48);RS=(196,140,128)
def grad(w,h,c1,c2,diag=True):
    import numpy as np
    y,x=np.mgrid[0:h,0:w];t=(0.35*x/w+0.65*y/h) if diag else y/h
    a=np.array(c1)[None,None,:]*(1-t[...,None])+np.array(c2)[None,None,:]*t[...,None]
    return Image.fromarray(a.astype('uint8'),'RGB')
def lens(cx,cy,r,ang,wd,n=24):
    pts=[];a=math.radians(ang)
    for side in (1,-1):
        rng=range(n+1) if side==1 else range(n,-1,-1)
        for i in rng:
            u=i/n;d=u*r;h=side*wd*r*math.sin(math.pi*u)
            pts.append((cx+d*math.cos(a)-h*math.sin(a),cy+d*math.sin(a)+h*math.cos(a)))
    return pts
class C:
    def __init__(s,w,h,c1,c2):
        s.w,s.h=w*S,h*S;s.bg=grad(s.w,s.h,c1,c2).convert('RGBA');s.o=w,h
    def layer(s,blur=0):
        l=Image.new('RGBA',(s.w,s.h),(0,0,0,0));return l,ImageDraw.Draw(l)
    def add(s,l,blur=0):
        if blur:l=l.filter(ImageFilter.GaussianBlur(blur*S))
        s.bg=Image.alpha_composite(s.bg,l)
    def glow(s,cx,cy,r,col,a=90,blur=40):
        l,d=s.layer();d.ellipse([(cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S],fill=col+(a,));s.add(l,blur)
    def circ(s,cx,cy,r,col,a=255,w=0):
        l,d=s.layer()
        b=[(cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S]
        d.ellipse(b,outline=col+(a,),width=max(1,int(w*S))) if w else d.ellipse(b,fill=col+(a,));s.add(l)
    def poly(s,pts,col,a=255):
        l,d=s.layer();d.polygon([(x*S,y*S) for x,y in pts],fill=col+(a,));s.add(l)
    def line(s,pts,col,a=255,w=2):
        l,d=s.layer();d.line([(x*S,y*S) for x,y in pts],fill=col+(a,),width=int(w*S),joint='curve');s.add(l)
    def rrect(s,b,r,col,a=255,w=0,fill=False):
        l,d=s.layer();bb=[v*S for v in b]
        d.rounded_rectangle(bb,r*S,fill=col+(a,) if fill else None,outline=col+(a,) if not fill else None,width=int(w*S) if not fill else 0);s.add(l)
    def mandala(s,cx,cy,r,col,a=200,n=16,rings=4,fillpetals=False):
        for k in range(rings):
            rr=r*(1-k*0.2);nn=n if k%2==0 else n
            off=(180/nn) if k%2 else 0
            for i in range(nn):
                ang=360*i/nn+off
                p=lens(cx,cy,rr,ang,0.22)
                if fillpetals and k==0: s.poly(p,col,a//4)
                s.line(p+[p[0]],col,a,1.6)
            s.circ(cx,cy,rr*0.18,col,a,1.4)
        s.circ(cx,cy,r*1.06,col,a//2,1.2)
    def dots(s,cx,cy,r,n,col,rad=2.2,a=200):
        for i in range(n):
            t=2*math.pi*i/n;s.circ(cx+r*math.cos(t),cy+r*math.sin(t),rad,col,a)
    def grain(s,seed=1):
        random.seed(seed);l,d=s.layer()
        for _ in range(int(s.w*s.h/1800)):
            x,y=random.randrange(s.w),random.randrange(s.h);d.point((x,y),fill=(59,42,36,random.randrange(8,22)))
        s.add(l)
    def save(s,path,q=76):
        im=s.bg.convert('RGB').resize(s.o,Image.LANCZOS);im.save(path,'WEBP',quality=q,method=6)
def waves(c,cx,top,bot,n,col,amp=40,a=200,w=2,spread=14):
    for i in range(n):
        off=(i-n/2)*spread;pts=[]
        for t in range(0,101):
            y=top+(bot-top)*t/100;pts.append((cx+off*(1+t/60)+amp*math.sin(t/100*math.pi*2.2+i*0.35),y))
        c.line(pts,col,a,w)
def drop(c,cx,cy,r,col,a=220):
    pts=[(cx,cy-r*1.9)]+[(cx+r*math.sin(t),cy+r*0.2-r*math.cos(t)*(-1 if False else 1)*0) for t in []]
    c.circ(cx,cy,r,col,a);c.poly([(cx-r*0.93,cy-r*0.35),(cx,cy-r*2.0),(cx+r*0.93,cy-r*0.35)],col,a)
def lips(c,cx,cy,w,h,col,a=235):
    up=[];lo=[]
    for i in range(61):
        x=-1+2*i/60;e=(1-x*x)**0.8;dip=1-0.45*math.exp(-(x/0.16)**2)
        up.append((cx+x*w,cy-h*e*dip));lo.append((cx+x*w,cy+h*1.35*(1-x*x)**0.9))
    c.poly(up+[(cx+w,cy),(cx-w,cy)],col,a);c.poly(lo+[(cx+w,cy),(cx-w,cy)],tuple(int(v*0.88) for v in col),a)
    c.line([(cx+x*w/1,cy) for x in [-1,1]],CB,90,1.5)
def braid(c,cx,top,n,col,sp=34,wd=38):
    for i in range(n):
        y=top+i*sp;sgn=1 if i%2==0 else -1
        c.poly(lens(cx-sgn*wd*0.5,y,wd*1.7,60*sgn+90-90,0.3),col,235);c.line(lens(cx-sgn*wd*0.5,y,wd*1.7,60*sgn,0.3),CB,60,1.2)
def leaf(c,cx,cy,r,ang,col,a=220):
    p=lens(cx,cy,r,ang,0.28);c.poly(p,col,a);a_=math.radians(ang);c.line([(cx,cy),(cx+r*math.cos(a_),cy+r*math.sin(a_))],IV,120,1.5)
def lotus(c,cx,cy,r,col,a=215):
    for ang in (-90-70,-90+70,-90-40,-90+40,-90):
        c.poly(lens(cx,cy,r*(1 if ang==-90 else .9),ang,0.3),col,a);c.line(lens(cx,cy,r*(1 if ang==-90 else .9),ang,0.3),IV,150,1.4)
def face(c,cx,cy,r,col,a=230):
    c.poly([(cx+r*0.78*math.cos(t/40*2*math.pi),cy+r*1.05*math.sin(t/40*2*math.pi)) for t in range(40)],col,a)
def sparkle(c,cx,cy,r,col,a=230):
    c.poly([(cx,cy-r),(cx+r*.2,cy-r*.2),(cx+r,cy),(cx+r*.2,cy+r*.2),(cx,cy+r),(cx-r*.2,cy+r*.2),(cx-r,cy),(cx-r*.2,cy-r*.2)],col,a)
def brow(c,cx,cy,w,col):
    pts=[(cx-w/2+w*t/30,cy-20*math.sin(math.pi*t/30)**0.9+ (t/30)*8) for t in range(31)]
    c.line(pts,col,230,9)
O='/home/claude/site/images/'
# ---- hero portrait + landscape
def hero(w,h,path):
    c=C(w,h,(236,220,196),(150,108,80));m=min(w,h)
    cx=w*(0.5 if w<h else 0.72);cy=h*(0.25 if w<h else 0.46)
    c.glow(cx,cy,m*.6,(255,236,205),130,60);c.glow(w*.15,h*.9,m*.5,CB,110,70)
    R=m*(0.33 if w<h else 0.4)
    c.mandala(cx,cy,R,GO,215,n=20,rings=5,fillpetals=True);c.dots(cx,cy,R*1.16,48,GO,2.4,180);c.dots(cx,cy,R*1.28,72,NU,1.8,170)
    c.circ(cx,cy-R*0.02,R*0.11,RD,235);c.circ(cx,cy,R*0.045,GO,255)
    for sx in (-1,1):
        for k in range(3): sparkle(c,cx+sx*R*(1.45+k*.12)*(.85 if w<h else 1),cy-R*(.55-k*.55),9+k*3,(255,240,215),200)
    c.grain(3);c.save(path,72)
hero(640,800,O+'hero-640.webp');hero(1200,800,O+'hero-1200.webp')
# ---- service cards 480x600
def card(name,bg,fn):
    c=C(480,600,*bg);c.glow(360,120,200,(255,240,215),110,50);fn(c);c.grain(7);c.save(O+name+'.webp',74)
card('hair-styling',((240,226,205),(196,160,128)),lambda c:(waves(c,240,60,540,13,CB,55,215,3,17),waves(c,240,80,540,9,GO,48,200,2,22)))
card('shampoo',((238,226,210),(206,178,150)),lambda c:([drop(c,x,y,r,col) for x,y,r,col in [(240,300,60,GO),(130,210,30,NU),(360,170,36,RS),(350,420,28,GO),(150,430,40,NU),(250,500,20,RS)]]))
card('braids',((241,229,212),(190,150,118)),lambda c:(braid(c,240,40,16,CB,34,42),c.circ(240,570,16,RD)))
card('bridal',((233,214,190),(128,70,60)),lambda c:(c.mandala(240,280,190,GO,210,16,4,True),c.dots(240,280,215,44,GO,2.2),c.circ(240,278,24,RD),c.circ(240,278,9,GO)))
card('party',((236,214,200),(150,80,80)),lambda c:(lips(c,240,300,170,58,(160,38,52)),[sparkle(c,x,y,r,(255,238,210),215) for x,y,r in [(90,140,26),(400,190,18),(380,470,24),(110,460,16)]]))
card('skincare',((236,230,212),(178,172,128)),lambda c:([leaf(c,240,540,360,a,col) for a,col in [(-90,(104,120,84)),(-125,(128,142,98)),(-55,(128,142,98)),(-150,(150,160,116)),(-30,(150,160,116))]],drop(c,240,200,34,(255,246,228),230)))
card('treatments',((241,224,214),(196,140,128)),lambda c:(c.glow(240,330,200,(255,236,215),150,40),lotus(c,240,420,280,RS),c.circ(240,430,26,GO)))
card('permanent',((238,224,206),(170,130,100)),lambda c:(c.circ(240,300,150,(255,246,230),120,1),brow(c,240,260,300,CB),c.line([(130,350),(240,380),(350,350)],CB,200,3),c.circ(240,330,18,GO)))
# ---- gallery
def gal(name,w,h,bg,fn):
    c=C(w,h,*bg);c.glow(w*.7,h*.2,w*.45,(255,240,215),110,50);fn(c);c.grain(11);c.save(O+name+'.webp',74)
gal('g-bridal',600,800,((236,216,192),(110,62,56)),lambda c:(c.mandala(300,330,250,GO,205,18,5,True),c.dots(300,330,285,60,GO,2.3),c.circ(300,326,30,RD),c.circ(300,326,10,GO),[sparkle(c,x,y,r,(255,240,215)) for x,y,r in [(90,640,20),(520,600,26),(480,110,18)]]))
def bengali(c):
    for k,(r,col) in enumerate([(240,RD),(190,GO),(140,RD),(90,IV)]):
        c.mandala(300,300,r,col,225,14+k*2,2,k%2==0)
    c.circ(300,300,34,RD);c.circ(300,300,12,IV);c.dots(300,300,265,56,RD,3.2,230)
    for x in (80,520): c.line([(x,40),(x,560)],GO,120,1.5)
gal('g-bengali',600,600,((246,236,220),(180,70,70)),bengali)
gal('g-hair',600,600,((240,226,206),(160,120,92)),lambda c:(waves(c,300,30,580,15,CB,70,210,3.2,19),waves(c,300,60,580,9,GO,55,200,2,28),c.rrect((140,500,460,530),10,GO,230,fill=True),[c.rrect((150+i*18,530,156+i*18,570),3,GO,230,fill=True) for i in range(17)]))
gal('g-skin',600,800,((238,232,216),(170,160,120)),lambda c:(c.glow(300,360,260,(255,248,232),160,50),face(c,300,380,200,(236,208,182)),[c.circ(300,380,r,(255,255,255),70,2) for r in (250,285,320)],[leaf(c,x,y,150,a,(110,126,86),200) for x,y,a in [(90,700,-60),(520,700,-120),(60,560,-30),(550,540,-150)]],drop(c,300,150,24,GO,230)))
def salon(c):
    c.rrect((140,60,460,470),160,GO,235,5);c.rrect((158,78,442,452),145,(255,248,235),120,fill=True)
    c.glow(300,260,160,(255,240,215),120,30)
    c.rrect((110,520,490,540),8,CB,230,fill=True)
    c.rrect((230,430,370,520),16,CB,230,fill=True);c.circ(300,400,60,CB,235);c.rrect((250,470,350,500),10,RD,235,fill=True)
    for x in (90,510): c.line([(x,40),(x,300)],GO,170,2);c.circ(x,320,26,GO,230)
gal('g-salon',600,600,((243,233,216),(176,142,112)),salon)
def makeup(c):
    c.circ(300,340,230,CB,235);c.circ(300,340,215,(70,50,42),255)
    for i,col in enumerate([RD,GO,RS,NU,(120,70,60),(196,120,96),(214,170,140),(150,90,80)]):
        a=math.radians(i*45+20);c.circ(300+120*math.cos(a),340+120*math.sin(a),42,col,245)
    c.circ(300,340,38,(255,240,215),240)
    c.poly(lens(110,500,380,-35,0.07),GO,235);c.poly(lens(440,120,120,-35,0.16),CB,240)
gal('g-makeup',600,600,((238,224,206),(150,104,84)),makeup)
# ---- fallback
c=C(600,600,(244,234,218),(214,186,158));c.glow(300,260,230,(255,242,220),140,40)
c.mandala(300,270,170,GO,190,16,4,True);c.circ(300,268,22,RD);c.rrect((210,500,390,504),2,GO,200,fill=True)
c.grain(2);c.save(O+'fallback.webp',74)
