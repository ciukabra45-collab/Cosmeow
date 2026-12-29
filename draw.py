import skia, math, random, sys, subprocess, os
from chart import *
W,H=1080,1920; HY=640; YH=1310; FPS=30; K=1.6
INK=0xFF1C0F33; PINK=0xFFFF4F9A; MINT=0xFF35E6C0; YEL=0xFFFFD23F; WHITE=0xFFFFFFFF; CREAM=0xFFFFF6E0
LC=[PINK,MINT]
TF=skia.Typeface.MakeFromFile('l.ttf')
sin,cos,pi=math.sin,math.cos,math.pi
cl=lambda x,a=0,b=1:max(a,min(b,x))
def A(c,a): return (int(cl(a)*(c>>24&255))<<24)|(c&0xFFFFFF)
def mix(c,d,u): return 0xFF000000|sum(int((c>>s&255)*(1-u)+(d>>s&255)*u)<<s for s in(0,8,16))
def F(c,**k): return skia.Paint(Color=c,AntiAlias=True,**k)
def S(c,w,**k): return skia.Paint(Color=c,AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join,**k)
def lin(y0,y1,cs,pos=None): return skia.Paint(AntiAlias=True,Dither=True,Shader=skia.GradientShader.MakeLinear([(0,y0),(0,y1)],cs,pos))
def rad(x,y,r,cs,pos=None): return skia.Paint(AntiAlias=True,Dither=True,Shader=skia.GradientShader.MakeRadial((x,y),r,cs,pos))
def oval(x,y,rx,ry): return skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry)
def poly(pts,close=True):
    p=skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close:p.close()
    return p
def curve(*a):
    p=skia.Path(); p.moveTo(a[0],a[1])
    r=a[2:]
    for i in range(0,len(r),4): p.quadTo(*r[i:i+4])
    return p
def fo(c,p,col,w=8):
    "fill + outline"
    c.drawPath(p,S(INK,w*2)); c.drawPath(p,col if isinstance(col,skia.Paint) else F(col))
def foo(c,x,y,rx,ry,col,w=8):
    p=skia.Path(); p.addOval(oval(x,y,rx,ry)); fo(c,p,col,w)
def text(c,s,x,y,size,col,ow=None,a=1,maxw=1000,parts=None):
    f=skia.Font(TF,size); w=f.measureText(s)
    if w>maxw: size*=maxw/w; f=skia.Font(TF,size); w=f.measureText(s)
    ow=ow or size*.24; x0=x-w/2
    c.drawString(s,x0,y+size*.06,f,S(A(INK,a),ow)); c.drawString(s,x0,y,f,S(A(INK,a),ow))
    for t,cc in (parts or [(s,col)]):
        c.drawString(t,x0,y,f,F(A(cc,a))); x0+=f.measureText(t)
def back(u): u=cl(u)-1; return 1+u*u*(2.9*u+1.9)
def pj(X,tau):
    s=1/(1+K*max(-.5,tau)); return W/2+X*s,HY+(YH-HY)*s,s

# ---------- props ----------
def yarn(c,x,y,r,col=PINK,w=6,ry=None):
    c.save(); c.translate(x,y); c.scale(1,(ry or r)/r)
    foo(c,0,0,r,r,col,w)
    p=skia.Path();p.addOval(oval(0,0,r,r)); c.save(); c.clipPath(p,True)
    d=mix(col,INK,.35); l=mix(col,WHITE,.45)
    for i in(-1,0,1): c.drawPath(curve(-r,i*r*.45-r*.2,0,i*r*.5-r*.75,r,i*r*.45+r*.2),S(d,r*.09))
    for i in(-.4,.1): c.drawPath(curve(i*r,r,r*.1+i*r,0,r*.7+i*r,-r),S(l,r*.09))
    c.restore(); c.restore()
def fish(c,x,y,r,col=MINT,w=6,ry=None,rot=0):
    c.save(); c.translate(x,y); c.scale(1,(ry or r)/r); c.rotate(rot)
    p=skia.Path(); p.addOval(oval(-r*.18,0,r*.82,r*.56)); q=poly([(r*.45,0),(r*1.05,-r*.55),(r*.92,0),(r*1.05,r*.55)])
    u=skia.Op(p,q,skia.kUnion_PathOp); fo(c,u,col,w)
    c.drawPath(curve(-r*.35,-r*.42,-r*.1,0,-r*.35,r*.42),S(mix(col,INK,.35),r*.09))
    for i in(0,.3): c.drawPath(curve(i*r,-r*.22,i*r+r*.16,0,i*r,r*.22),S(mix(col,WHITE,.55),r*.08))
    c.drawCircle(-r*.62,-r*.1,r*.12,F(INK)); c.restore()
def bone(c,x,y,r,rot=0,col=CREAM,w=5,ry=None):
    c.save(); c.translate(x,y); c.scale(1,(ry or r)/r); c.rotate(rot)
    p=skia.Path(); p.moveTo(-r*.5,0);p.lineTo(r*.8,0)
    for i,h in((-.15,.42),(.15,.36),(.45,.26)): p.moveTo(i*r,-h*r);p.lineTo(i*r,h*r)
    p.moveTo(r*1.05,-r*.3);p.lineTo(r*.8,0);p.lineTo(r*1.05,r*.3)
    c.drawPath(p,S(INK,r*.15+w*2)); c.drawPath(p,S(col,r*.15)); foo(c,-r*.7,0,r*.33,r*.3,col,w); c.drawCircle(-r*.78,-r*.05,r*.09,F(INK)); c.restore()
def carton(c,x,y,s,col):
    c.save(); c.translate(x,y); c.scale(s,s)
    p=poly([(-45,0),(-45,-120),(-28,-160),(-28,-182),(28,-182),(28,-160),(45,-120),(45,0)]); fo(c,p,CREAM,6)
    c.save(); c.clipPath(p,True); c.drawRect(skia.Rect.MakeLTRB(-60,-190,60,-122),F(col)); c.drawRect(skia.Rect.MakeLTRB(-60,-26,60,0),F(col)); c.restore()
    c.drawLine(-45,-120,45,-120,S(INK,5)); fish(c,0,-73,30,col,4); c.restore()
def rocket(c,x,y,s,col):
    c.save(); c.translate(x,y); c.scale(s,s)
    for m in(-1,1): fo(c,poly([(m*30,-70),(m*68,-10),(m*68,14),(m*28,-14)]),col,6)
    p=skia.Path(); p.moveTo(-36,-10); p.cubicTo(-58,-120,-30,-190,0,-225); p.cubicTo(30,-190,58,-120,36,-10); p.close(); fo(c,p,CREAM,6)
    c.save(); c.clipPath(p,True); c.drawRect(skia.Rect.MakeLTRB(-60,-240,60,-172),F(col)); c.restore()
    foo(c,0,-115,20,20,0xFF6FD3FF,6)
    c.restore()
def tree(c,x,y,s,col):   # cat scratching post
    c.save(); c.translate(x,y); c.scale(s,s)
    fo(c,skia.Path().addRect(skia.Rect.MakeLTRB(-14,-150,14,0)),0xFFE8B27A,6)
    for i in range(7): c.drawLine(-13,-12-i*20,13,-20-i*20,S(0xFFB97A48,5))
    fo(c,skia.Path().addRoundRect(skia.Rect.MakeLTRB(-60,-170,60,-146),12,12),col,6); foo(c,0,-190,24,22,col,6); c.restore()

def sky(c,hy):
    c.drawRect(skia.Rect.MakeWH(W,HY+4),lin(0,HY,[0xFF012B3A,0xFF007A7A,0xFF7CF29C] if hy else [0xFF160A3F,0xFF4B1F8F,0xFFE0569B],[0,.55,1]))
def ground(c,hy):
    c.drawRect(skia.Rect.MakeLTRB(0,HY,W,H),lin(HY,H,[0xFFFF7AC0,0xFFC22A93,0xFF7A1277] if hy else [0xFFE9D6FF,0xFFB79AEE,0xFF8465CC],[0,.4,1]))
def skyline(c,hy):
    q=[(PINK,MINT,YEL),(YEL,PINK,0xFF7DF9FF)][hy]
    for x,y,r in((30,640,46),(330,644,30),(752,644,34),(1050,640,50)): yarn(c,x,y-r*.6,r,q[0] if x<540 else q[1],5)
    rocket(c,95,650,1.0,q[0]); carton(c,205,648,.9,q[1]); tree(c,287,648,.75,q[2])
    tree(c,808,648,.75,q[2]); carton(c,890,648,.9,q[0]); rocket(c,995,650,1.0,q[1])
    fish(c,375,632,22,q[2],4,rot=-20); fish(c,705,632,22,q[0],4,rot=200)
def cache(fn,hy):
    s=skia.Surface(W,H); fn(s.getCanvas(),hy); return s.makeImageSnapshot()
BG=[[cache(f,h) for h in(0,1)] for f in(sky,ground,skyline)]
def bg(c,i,hy):
    if hy<1: c.drawImage(BG[i][0],0,0)
    if hy>0: c.drawImage(BG[i][1],0,0,skia.SamplingOptions(),skia.Paint(Alphaf=hy))

R=random.Random(5)
STARS=[(R.uniform(0,W),R.uniform(0,HY-60),R.uniform(1.5,5),R.random()*6) for _ in range(90)]
OBJ=[(sg*(600+R.random()**1.4*2300),R.uniform(0,8),R.choice(['crater']*4+['yarn','fish','bone','bone']),R.uniform(.7,1.3),R.uniform(0,360),R.randrange(3)) for sg in(-1,1) for _ in range(34)]
CONF=[(R.uniform(0,W),R.uniform(0,HY+200),R.uniform(250,600),R.uniform(-200,200),R.randrange(4)) for _ in range(38)]

def planets(c,t):
    y=230+8*sin(t*1.1); x=120
    c.save(); c.translate(x,y); c.rotate(-18)
    c.drawArc(oval(0,0,120,30),180,180,False,S(INK,30)); c.drawArc(oval(0,0,120,30),180,180,False,S(YEL,14))
    foo(c,0,0,68,68,0xFFFF8A5C,7); p=skia.Path();p.addOval(oval(0,0,68,68)); c.save();c.clipPath(p,True)
    c.drawPath(curve(-80,-22,0,-2,80,-22),S(0xFFFFB38A,13)); c.drawPath(curve(-80,30,0,50,80,30),S(0xFFD9603A,11)); c.restore()
    c.drawArc(oval(0,0,120,30),0,180,False,S(INK,30)); c.drawArc(oval(0,0,120,30),0,180,False,S(YEL,14)); c.restore()
    y=170+8*sin(t*.9+2); foo(c,965,y,58,58,0xFF55C8FF,7)
    for a,b,r in((-20,-18,15),(22,10,11),(-12,26,9)): c.drawCircle(965+a,y+b,r,F(0xFF2F8FD6))

def moon(c,b,hy):
    bo=abs(sin(pi*b)); c.save(); c.translate(540,HY+22); c.scale(1+.02*(1-bo),.97+.05*bo)
    r=190; col=mix(0xFFFFD766,0xFFFFF27A,hy)
    c.drawCircle(0,0,r*1.7,rad(0,0,r*1.7,[A(col,.55),A(col,0)],[.5,1]))
    for m in(-1,1):   # ears: the moon is a cat
        fo(c,poly([(m*172,-78),(m*158,-236),(m*48,-180)]),col,8); c.drawPath(poly([(m*146,-120),(m*142,-196),(m*88,-168)]),F(0xFFFF9EB5))
    foo(c,0,0,r,r,rad(-60,-90,r*1.5,[mix(col,WHITE,.4),col,0xFFF0A93A]),8)
    for x,y,q in((-128,-70,20),(120,-96,15),(-60,-150,13),(62,-140,20),(146,-36,13)): c.drawOval(oval(x,y,q,q*.8),F(0xFFE39A2E)); c.drawOval(oval(x,y+3,q*.8,q*.6),F(0xFFD08522))
    y=-70
    for m in(-1,1):
        if hy>.5: c.drawOval(oval(m*52,y,17,21),F(INK)); c.drawCircle(m*52+5,y-8,6,F(WHITE))
        else: c.drawPath(curve(m*52-22,y-4,m*52,y+24,m*52+22,y-4),S(INK,8))
        c.drawOval(oval(m*98,y+26,20,12),F(0x99FF7A9A))
        for k in(0,16): c.drawLine(m*122,y+14+k,m*168,y+4+k*1.6,S(INK,5))
    c.drawPath(poly([(-10,y+14),(10,y+14),(0,y+26)]),F(0xFFFF6F91))
    c.drawPath(curve(-26,y+30,-13,y+46,0,y+28,13,y+46,26,y+30),S(INK,6)); c.restore()

def edge(c,hy):
    pass
def track(c,b,hy):
    y1=H; k=(y1-HY)/(YH-HY); hw=430
    base=[mix(0xFF2B1766,0xFF06343F,hy),mix(0xFF150B3A,0xFF021B26,hy)]
    for w,col in((hw+34,INK),(hw+26,WHITE),(hw+12,None)):
        for m,cc in((-1,mix(PINK,YEL,hy)),(1,mix(MINT,0xFFFF5BD0,hy))):
            c.drawPath(poly([(540,HY),(540+m*w*k,y1),(540,y1)]),F(col or cc))
    T=poly([(540,HY),(540-hw*k,y1),(540+hw*k,y1)]); c.drawPath(T,lin(HY,H,base))
    c.save(); c.clipPath(T,True)
    for m,cc in((-1,PINK),(1,MINT)):
        c.drawPath(poly([(540,HY),(540+m*85*k,y1),(540+m*305*k,y1)]),lin(HY,H,[A(cc,.30),A(cc,.05)]))
    for i in range(-5,6): c.drawLine(540,HY,540+i*86*k,y1,S(A(WHITE,.30 if i==0 else .09),3))
    fr=b-math.floor(b)
    for i in range(-1,14):
        tau=(i+1-fr)*B; n=math.floor(b)+i+1
        x,y,s=pj(hw,tau); st=n%4==0
        c.drawLine(1080-x,y,x,y,S(A(WHITE,(.6 if st else .2)*cl(1.3-tau*.2)),(6 if st else 3)*min(s,1.6)))
    c.restore()

def gobj(c,t,hy):
    L=[]
    for X,z,kd,sz,rot,ci in OBJ:
        tau=(z-t)%8-.42; L.append((tau,X,kd,sz,rot,ci))
    L.sort(reverse=True)
    for tau,X,kd,sz,rot,ci in L:
        x,y,s=pj(X,tau)
        if not -250<x<W+250: continue
        r=95*sz*s; col=[PINK,MINT,YEL][ci]; w=max(1.2,6*s)
        if r<2.5: continue
        if kd=='crater':
            d=mix(0xFF9A7ADB,0xFF9A1C83,hy); c.drawOval(oval(x,y,r*1.25,r*.5),F(mix(0xFFF3E8FF,0xFFFFA3DA,hy))); c.drawOval(oval(x,y+r*.05,r*1.12,r*.41),F(d)); c.drawOval(oval(x,y+r*.13,r*.95,r*.3),F(mix(d,INK,.15)))
        else:
            c.drawOval(oval(x,y+r*.35,r*.9,r*.25),F(0x44200040))
            if kd=='yarn': yarn(c,x,y-r*.25,r*.62,col,w)
            elif kd=='fish': fish(c,x,y,r*.75,col,w,r*.55,rot)
            else: bone(c,x,y,r*.75,rot,CREAM,w*.8,r*.5)

def ring(c,l,b,hit,held):
    x=540+(-195,195)[l]; col=LC[l]
    c.drawOval(oval(x,YH,112,60),F(0xAA0E0628)); c.drawOval(oval(x,YH,84,44),S(A(col,.35),4)); pu=.5+.5*cos(2*pi*b)
    c.drawOval(oval(x,YH,112,60),S(A(col,.35),20 if held else 12+6*pu)); c.drawOval(oval(x,YH,112,60),S(col,8))
    if held: c.drawOval(oval(x,YH,150,84),rad(x,YH,150,[A(WHITE,.8),A(col,.45),A(col,0)],[0,.4,1]))

def note(c,l,tau,x=None):
    X=(-195,195)[l] if x is None else x
    x,y,s=pj(X,tau)
    if s<.09: return
    r=88*s; w=max(1.2,7*s); a=cl((s-.09)*20)
    c.drawOval(oval(x,y+r*.35,r*1.15,r*.5),F(A(0x88000018,a)))
    # glowing puck with icon
    p=skia.Path(); p.addOval(oval(x,y+r*.18,r*1.1,r*.58)); fo(c,p,mix(LC[l],INK,.35),w)
    c.drawOval(oval(x,y,r*1.1,r*.58),F(LC[l])); c.drawOval(oval(x,y,r*.93,r*.47),F(CREAM))
    if l==0: yarn(c,x,y-r*.2,r*.5,PINK,w*.7)
    else: fish(c,x,y-r*.16,r*.66,MINT,w*.7)

def trail(c,e,b):
    st,l,d,kd=e; r0=max(0,b-st); pts=[]
    if (st+d-b)<=0 or (st-b)*B>5: return
    n=44
    for i in range(n+1):
        r=r0+(d-r0)*i/n; tau=(st+r-b)*B
        X=laser_x(r,l) if kd=='laser' else (-195,195)[l]
        x,y,s=pj(X,tau); pts.append((x,y,s,i/n))
    def band(wd,taper=True):
        g=lambda s,u:wd*s*(math.sqrt(max(0,1-((u-.85)/.15)**2)) if u>.85 and taper else 1)
        return poly([(x-g(s,u),y) for x,y,s,u in pts]+[(x+g(s,u),y) for x,y,s,u in pts[::-1]])
    if kd=='laser':
        red=0xFFFF2D3F
        for w,a in((60,.16),(42,.25),(26,.6)): c.drawPath(band(w),F(A(red,a)))
        c.drawPath(band(15),F(red)); c.drawPath(band(6),F(0xFFFFE0D0))
        x,y,s,_=pts[0]
        if s>.09:
            c.drawOval(oval(x,y,130*s,72*s),rad(x,y,130*s,[0xFFFFFFFF,red,A(red,0)],[.12,.35,1]))
            q=1+.15*sin(b*12); c.drawOval(oval(x,y,40*s*q,24*s*q),F(WHITE))
            c.drawOval(oval(x,y,62*s*q,36*s*q),S(red,6*s))
        return
    col=LC[l]
    c.drawPath(band(66),F(A(col,.22))); c.drawPath(band(44),F(INK)); c.drawPath(band(36),F(mix(col,WHITE,.1) if l==0 else CREAM))
    if l==0:
        c.save(); c.clipPath(band(36),True)
        q=st
        while q<st+d:
            if q>b-.1:
                x,y,s=pj(-195,(q-b)*B); x2,y2,s2=pj(-195,(q+.12-b)*B); c.drawLine(x-38*s,y,x+38*s2,y2,S(mix(PINK,INK,.35),max(1,7*s)))
            q+=.125
        c.restore()
    else: c.drawPath(poly([(x-22*s,y) for x,y,s,u in pts]+[(x-10*s,y) for x,y,s,u in pts[::-1]]),F(0xFF9BF5DF))
    if r0==0: note(c,l,(st-b)*B)

def slipper(c,l,b):
    # animation from chart
    lift=0;st=0;held=0;x=(-195,195)[l]; happy=0
    for e in EV:
        if e[1]!=l: continue
        d=e[0]-b
        if 0<d<.42: lift=max(lift,sin(pi*cl(1-d/.42)*.72))
        if -e[2]-.45<d<=0:
            if -d<=e[2] and e[2]>0: st=1;held=1;happy=1
            else: st=max(st,1-cl((-d-e[2])/.45)**.7); happy=1
            if e[3]=='laser' :
                u=cl((-d-e[2])/.45); x=laser_x(min(-d,e[2]),l)*(1-u)+x*u
    if b>131: lift=max(lift,abs(sin(pi*b))*.6)
    y=1575-34*lift-78*st; sc=1+.10*lift-.03*st; sx=1+.05*st
    fur,dk,lt=[(0xFFFF9D42,0xFFD96A1E,0xFFFFE3BD),(0xFF8E93B8,0xFF5F6490,0xFFE6E8F7)][l]; col=LC[l]
    c.drawOval(oval(540+x,y+150+40*lift,115-20*lift,60),F(0x66000018))
    # sock
    p=poly([(540+x-46,y+110),(540+x+46,y+110),(540+x*1.03+62,H+40),(540+x*1.03-62,H+40)]); fo(c,p,WHITE,9)
    c.save(); c.clipPath(p,True)
    for i in range(6): c.drawPath(curve(540+x-90,y+150+i*62,540+x,y+172+i*62,540+x+90,y+150+i*62),S(col,28,))
    c.restore()
    c.save(); c.translate(540+x,y); c.rotate((-3,3)[l]); c.scale(sc*sx,sc)
    # ears
    for m in(-1,1):
        fo(c,poly([(m*92,-62),(m*92,-178),(m*22,-138)]),fur,9); c.drawPath(poly([(m*78,-88),(m*78,-148),(m*42,-124)]),F(0xFFFF9EB5))
    p=skia.Path(); p.moveTo(0,-150); p.cubicTo(88,-150,112,-70,106,10); p.cubicTo(102,80,96,160,60,172); p.lineTo(-60,172); p.cubicTo(-96,160,-102,80,-106,10); p.cubicTo(-112,-70,-88,-150,0,-150); p.close()
    fo(c,p,rad(-30,-70,230,[mix(fur,WHITE,.25),fur,dk]),9)
    c.save(); c.clipPath(p,True)
    for i in(-1,0,1): c.drawPath(poly([(i*26-10,-160),(i*26+10,-160),(i*24,-100+abs(i)*10)]),F(dk))
    for m in(-1,1):
        for k in(30,66): c.drawPath(poly([(m*115,k-10),(m*115,k+12),(m*66,k+4)]),F(dk))
    c.drawOval(oval(0,-2,52,34),F(lt)); c.restore()
    for m in(-1,1):
        if happy: c.drawPath(poly([(m*66,-66),(m*32,-48),(m*66,-32)],False),S(INK,9))
        else:
            c.drawOval(oval(m*44,-50,27,31),F(INK)); c.drawOval(oval(m*44,-50,22,26),F(WHITE)); c.drawOval(oval(m*40,-58,12,16),F(INK)); c.drawCircle(m*40+4,-65,5,F(WHITE))
        c.drawOval(oval(m*76,-12,15,9),F(0xAAFF6F91))
        for k in(-6,12): c.drawLine(m*60,4+k*.5,m*122,-4+k*1.4,S(INK,5))
    c.drawPath(poly([(-11,-22),(11,-22),(0,-9)]),F(0xFFFF5F86))
    if happy:
        q=curve(-22,0,0,46,22,0); q.close(); c.drawPath(q,F(INK)); c.drawOval(oval(0,14,9,7),F(0xFFFF6F91))
    else: c.drawPath(curve(-22,-2,-11,14,0,-4,11,14,22,-2),S(INK,6))
    # opening + cuff
    foo(c,0,128,66,44,INK,4)
    c.restore()
    c.save(); c.translate(540+x,y); p=poly([(-46,125),(46,125),(52,200),(-52,200)]); c.drawPath(p,F(WHITE)); c.drawPath(curve(-46,125,0,108,46,125),S(INK,8)); c.drawPath(curve(-50,166,0,184,50,166),S(col,26)); c.drawLine(-47,125,-54,200,S(INK,9)); c.drawLine(47,125,54,200,S(INK,9))
    q=skia.Path(); q.addArc(oval(0,128,84,60),-10,200)
    c.drawPath(curve(-82,132,-70,205,0,205,70,205,82,132),S(INK,44)); c.drawPath(curve(-82,132,-70,205,0,205,70,205,82,132),S(col,28))
    for i in range(-3,4): c.drawLine(i*21,205-i*i*3-11,i*20,205-i*i*3+9,S(mix(col,INK,.3),5))
    c.restore()
    return held

def limb(c,x0,y0,x1,y1,x2,y2,col,w=22):
    p=curve(x0,y0,x1,y1,x2,y2); c.drawPath(p,S(INK,w+14)); c.drawPath(p,S(col,w))
def shades(c,y,s=1):
    for m in(-1,1): fo(c,skia.Path().addRoundRect(skia.Rect.MakeXYWH(m*32*s-29*s,y-18,58*s,38),12,12),0xFF1A1240,5)
    c.drawLine(-60*s,y-14,60*s,y-14,S(INK,9));
    for m in(-1,1): c.drawLine(m*32*s-12,y+8,m*32*s+4,y-8,S(0xFF7DF9FF,6))
def eyes(c,y,d,b,r=19):
    bl=(b%8)>7.75
    for m in(-1,1):
        if bl: c.drawLine(m*d-14,y,m*d+14,y,S(INK,6)); continue
        c.drawCircle(m*d,y,r+5,F(INK)); c.drawCircle(m*d,y,r,F(WHITE)); c.drawCircle(m*d*.88,y+3,r*.55,F(INK)); c.drawCircle(m*d*.88+4,y-2,r*.2,F(WHITE))
def dancer(c,who,b,hy):
    ph=b+(who*.0); bo=abs(sin(pi*ph)); ti=7*sin(pi*ph)*(1 if who else -1); x=(128,952)[who]
    c.drawOval(oval(x,990,95-18*bo,20),F(0x55200040))
    c.save(); c.translate(x,985-26*bo); c.rotate(ti); c.scale(1+.04*(1-bo),.96+.06*bo)
    up=int(b//4)%2 or hy>.5; sw=sin(pi*ph)
    def arms(col,hand,yy,wd):
        for m in(-1,1):
            u=1 if up else (m*sw>0)
            hx,hyy=(m*(wd+36),yy-88-14*sw*m) if u else (m*(wd+44),yy+26)
            limb(c,m*wd,yy,m*(wd+46),yy-6,hx,hyy,col); foo(c,hx,hyy,17,17,hand,7)
    if who==0:  # astronaut mouse
        for m in(-1,1):
            k=max(0,m*sw)*16; limb(c,m*26,-50,m*28,-30,m*30,-18-k,CREAM,26); foo(c,m*36,-10-k,30,16,PINK,7)
        c.drawPath(curve(60,-70,130,-40,112,-120-20*sw),S(INK,18)); c.drawPath(curve(60,-70,130,-40,112,-120-20*sw),S(0xFFFF9EB5,8))
        arms(CREAM,PINK,-118,46)
        fo(c,skia.Path().addRoundRect(skia.Rect.MakeLTRB(-58,-150,58,-38),40,40),CREAM,8)
        fo(c,skia.Path().addRoundRect(skia.Rect.MakeLTRB(-30,-112,30,-68),10,10),0xFF55C8FF,5)
        for i,q in enumerate((PINK,YEL,MINT)): c.drawCircle(-17+i*17,-90,6+2*sin(b*pi+i),F(q))
        for m in(-1,1): foo(c,m*66,-296,44,44,0xFFB9A7D9,8); c.drawCircle(m*66,-294,28,F(0xFFFF9EB5))
        foo(c,0,-215,80,74,0xFFCDBDE8,8); c.drawOval(oval(0,-186,40,28),F(0xFFF4ECFF))
        shades(c,-228) if hy>.5 else eyes(c,-228,32,b)
        c.drawCircle(0,-203,11,F(0xFFFF5F86)); q=curve(-20,-188,0,-150,20,-188); q.close(); c.drawPath(q,F(INK)); c.drawRect(skia.Rect.MakeLTRB(-8,-188,8,-176),F(WHITE))
        for m in(-1,1): c.drawOval(oval(m*56,-196,13,9),F(0xAAFF6F91))
        c.drawCircle(0,-222,98,F(0x2A9FE8FF)); c.drawCircle(0,-222,98,S(INK,7)); c.drawCircle(0,-222,92,S(0xFFBDEBFF,6)); c.drawArc(oval(0,-222,78,78),200,50,False,S(WHITE,9))
        foo(c,0,-134,62,14,PINK,6)
    else:       # black DJ cat
        fur=0xFF3A2F63
        c.drawPath(curve(-50,-60,-140,-50,-108,-150+26*sw),S(INK,36)); c.drawPath(curve(-50,-60,-140,-50,-108,-150+26*sw),S(fur,22))
        for m in(-1,1):
            k=max(0,m*sw)*16; limb(c,m*26,-50,m*28,-30,m*30,-18-k,fur,26); foo(c,m*36,-10-k,30,16,WHITE,7)
        arms(fur,WHITE,-116,48)
        fo(c,skia.Path().addRoundRect(skia.Rect.MakeLTRB(-62,-156,62,-34),46,46),fur,8); c.drawOval(oval(0,-84,36,40),F(0xFF6B5BA3))
        for m in(-1,1): fo(c,poly([(m*88,-246),(m*84,-342),(m*20,-290)]),fur,8); c.drawPath(poly([(m*74,-268),(m*72,-318),(m*40,-290)]),F(0xFFFF9EB5))
        foo(c,0,-222,94,78,fur,8); c.drawOval(oval(0,-194,40,26),F(0xFFE9E2FF))
        shades(c,-232,1.1) if hy>.5 else eyes(c,-232,38,b,21)
        c.drawPath(poly([(-11,-212),(11,-212),(0,-200)]),F(0xFFFF5F86)); q=curve(-22,-194,0,-154,22,-194); q.close(); c.drawPath(q,F(INK)); c.drawOval(oval(0,-181,9,6),F(0xFFFF6F91))
        for m in(-1,1):
            for k in(0,14): c.drawLine(m*50,-196+k*.6,m*88,-202+k*1.4,S(WHITE,4))
        c.drawArc(oval(0,-232,102,98),188,164,False,S(INK,28)); c.drawArc(oval(0,-232,102,98),188,164,False,S(MINT,14))
        for m in(-1,1): fo(c,skia.Path().addRoundRect(skia.Rect.MakeXYWH(m*100-20,-262,40,68),18,18),MINT,7)
        fo(c,poly([(-40,-140),(40,-140),(0,-128)]),YEL,5); foo(c,0,-122,12,12,YEL,5)
    c.restore()

def star(c,x,y,r,col,rot=0,n=5,inn=.45,w=0):
    p=poly([(x+cos(rot+i*pi/n)*r*(1 if i%2==0 else inn),y+sin(rot+i*pi/n)*r*(1 if i%2==0 else inn)) for i in range(2*n)])
    if w: fo(c,p,col,w)
    else: c.drawPath(p,F(col))
def fx(c,b):
    for i,(st,l,d,kd) in enumerate(EV):
        for q in({st,st+d}):
            u=(b-q)*B/.5
            if not 0<=u<1: continue
            x=540+(-195,195)[l] if kd!='laser' or q==st else 540+laser_x(d,l); col=0xFFFF2D3F if kd=='laser' else LC[l]; e=1-(1-u)**3
            c.drawOval(oval(x,YH,112+150*e,60+82*e),S(A(col,1-u),22*(1-u)+2)); c.drawOval(oval(x,YH,112+70*e,60+38*e),S(A(WHITE,1-u),10*(1-u)+1))
            rr=random.Random(i)
            for k in range(11):
                an=rr.uniform(pi*1.05,pi*1.95); v=rr.uniform(120,330); px=x+cos(an)*v*e; py=YH+sin(an)*v*e+210*u*u
                star(c,px,py,rr.uniform(9,20)*(1-u*.7),A([col,WHITE,YEL][k%3],1.4*(1-u)),u*5+k)
            if u<.16: c.drawOval(oval(x,YH,112,60),F(A(WHITE,.8*(1-u/.16))))

CALL=[(8,4,"TAP YOUR PAWS!","stomp when it lands in the ring"),(16,3,"MEOW! NICE!",0),(24,4,"DOUBLE TAPS",0),(32,3,"FASTER!",0),(40,3,"HOLD LEFT!","don't let go of the yarn"),(44,3,"NOW RIGHT!",0),(52,3,"BOTH PAWS!",0),(56,3,"PURRFECT!",0),(64,4,"SCRATCH IT!",0),
(72,4,"CHASE THE LASER!","slide your foot with the dot"),(84,4,"CAT ZOOMIES!",0),(88,4,"LASER IS BACK!",0),(96,4,"FEEL THE GROOVE",0),(104,4,"MEOW! MEOW!",0),(112,4,"TURBO MODE!",0),(120,3,"DON'T STOP!",0),(124,3.6,"FINAL STOMPS!",0)]
LOGO=[("COS",YEL),("MEOW",PINK)]
def hud(c,b,hy):
    end=b>=129
    if b<8 or end:
        u=(b+1.2 if b<8 else b-129); k=back(u*1.4)*(1+.025*abs(cos(pi*b))); a=1-cl((b-7.4)/.6) if b<8 else 1
        c.save(); c.translate(540,300); c.rotate(-3+1.5*sin(b*pi/2)); c.scale(k,k); text(c,"COSMEOW",0,50,210,0,a=a,parts=LOGO,maxw=930); c.restore()
        if end:
            if b>130: k=back((b-130)*1.6); c.save(); c.translate(540,440); c.scale(k,k); text(c,"TEAM CAT OR TEAM MOUSE?",0,0,84,WHITE); c.restore()
            if b>131: text(c,"comment your combo",540,520,50,YEL,a=cl(b-131))
        else:
            text(c,"PAWS READY?",540,452,88,WHITE,a=a)
    else:
        text(c,"COSMEOW",540,178,64,0,parts=LOGO,a=cl(b-8))
        n,la=combo(b)
        if n>1:
            k=1+.22*max(0,1-(b-la)*2.5); c.save(); c.translate(540,238); c.scale(k,k); text(c,f"COMBO {n}",0,10,54,WHITE); c.restore()
    if 4<=b<8:
        i=int(b-4); u=b-4-i; k=back(u*3)*(1-.15*u); c.save(); c.translate(540,830); c.scale(k,k)
        star(c,0,0,175,[PINK,YEL,MINT,WHITE][i],b*.4,12,.8,10); c.drawCircle(0,0,112,F(INK)); s=["3","2","1","MEOW!"][i]; text(c,s,0,48 if i<3 else 26,150 if i<3 else 78,WHITE); c.restore()
    for st,d,s,sub in CALL:
        u=b-st
        if 0<=u<d:
            k=back(u*2.6)*(1+.03*abs(cos(pi*b))); a=1-cl((u-d+.5)/.5); c.save(); c.translate(540,372); c.rotate(2*sin(pi*b)); c.scale(k,k); text(c,s,0,30,132,YEL if hy<.5 else WHITE,a=a,maxw=940); c.restore()
            if sub: text(c,sub,540,470,52,WHITE,a=a*cl(u*2),maxw=900)
    if 76<=b<81:   # follow button
        k=back((b-76)*2)*(1-cl((b-80.6)/.4)); pr=b>=79.5; k*=.92 if 79.5<=b<79.8 else 1
        c.save(); c.translate(540,360); c.scale(max(k,.01),max(k,.01)); fo(c,skia.Path().addRoundRect(skia.Rect.MakeLTRB(-330,-68,330,68),68,68),0xFF5B5478 if pr else PINK,10)
        c.drawRoundRect(skia.Rect.MakeLTRB(-296,-54,296,-30),12,12,F(0x44FFFFFF)); text(c,"FOLLOWING" if pr else "+ FOLLOW",0,30,88,WHITE,maxw=560)
        px,py=(230+90*(1-cl((b-77.5)/1.8)),60+120*(1-cl((b-77.5)/1.8)));
        if b>77.5: # paw pointer
            foo(c,px,py+42,40,36,CREAM,7)
            for j in range(4): foo(c,px-42+j*28,py-4-(12 if j in(1,2) else 0),14,17,CREAM,6)
            c.drawOval(oval(px,py+46,20,16),F(0xFFFF9EB5))
            for j in range(4): c.drawCircle(px-42+j*28,py-3-(12 if j in(1,2) else 0),7,F(0xFFFF9EB5))
        c.restore();
        if b<79.5: text(c,"tap it for x2 combo",540,496,50,WHITE,a=cl((b-76.5)*2))
    if 80<=b<96.5:
        u=cl((b-81.6)/.6); u=u*u*(3-2*u); k=back((b-80)*3)*(1.0-.62*u)*(1+.05*abs(cos(pi*b)))*(1-cl(b-95.5)); x=540+425*u; y=760-595*u
        c.save(); c.translate(x,y); c.scale(max(k,.01),max(k,.01)); star(c,0,0,250,PINK,b*.3,14,.78,12); star(c,0,0,205,YEL,-b*.3,14,.8); text(c,"X2",0,62,190,WHITE); c.restore()

def frame(c,n):
    t=n/FPS; b=t/B; hy=hyper(b)
    c.save()
    # punch zoom on double hits
    z=0
    for e in EV:
        if e[0]>=124 or e[0] in(20,54,58,62,70,80): z=max(z,1-cl((b-e[0])*2)) if b>=e[0] else z
    z=1+.018*z; c.translate(540,900); c.scale(z,z); c.translate(-540,-900)
    bg(c,0,hy)
    c.save(); c.clipRect(skia.Rect.MakeWH(W,HY));
    rp=skia.Path()
    for i in range(14):
        a=i*2*pi/14+t*.12; rp.moveTo(540,HY); rp.lineTo(540+1300*cos(a),HY+1300*sin(a)); rp.lineTo(540+1300*cos(a+.2),HY+1300*sin(a+.2)); rp.close()
    c.drawPath(rp,F(A(WHITE,.07+.05*hy)))
    for x,y,r,p in STARS:
        a=.5+.5*sin(t*3+p); star(c,x,y,r*(1.2+a),A(WHITE,.35+.65*a),0,4,.3)
    sh=(t%4)/.8
    if sh<1: c.drawLine(900-600*sh,60+200*sh,900-600*sh+130*(1-sh),60+200*sh-43*(1-sh),S(A(WHITE,1-sh),6))
    c.restore(); planets(c,t); moon(c,b,hy); bg(c,1,hy); bg(c,2,hy)
    gobj(c,t,hy); track(c,b,hy)
    if hy>0:
        for i,(x,y,v,r,k) in enumerate(CONF):
            yy=(y+v*t)%(HY+250)-60; X=x+30*sin(t*2+i)
            c.saveLayerAlpha(oval(X,yy,60,60),int(255*hy*cl((HY+150-yy)/200))); [fish,bone,yarn,fish][k](c,X,yy,24,*([] if k!=1 else [r*t]),**({'col':[MINT,0,PINK,YEL][k],'w':4} if k!=1 else {})); c.restore()
    held=[any(e[1]==l and e[3]=='hold' and e[0]<=b<e[0]+e[2] for e in EV) for l in(0,1)]
    for l in(0,1): ring(c,l,b,0,held[l])
    for e in sorted(EV,key=lambda e:-e[0]):
        if e[2]: trail(c,e,b)
        elif 0<(e[0]-b)*B<5: note(c,e[1],(e[0]-b)*B)
    dancer(c,0,b,hy); dancer(c,1,b,hy)
    fx(c,b)
    slipper(c,0,b); slipper(c,1,b)
    c.restore()
    if 72<=b<73: c.drawRect(skia.Rect.MakeWH(W,H),F(A(WHITE,.55*(1-(b-72)))))
    if 80<=b<83:
        u=(b-80)/3; rr=random.Random(9)
        for i in range(60):
            an=rr.uniform(0,2*pi); v=rr.uniform(200,900)*(1-(1-u)**3); x=540+cos(an)*v; y=760+sin(an)*v+500*u*u; k=i%3
            (star(c,x,y,22*(1-u*.5),[YEL,PINK,MINT,WHITE][i%4],u*8+i) if k else fish(c,x,y,28,[MINT,YEL,PINK][i%9//3],4,rot=an*50+u*400))
    hud(c,b,hy)

if __name__=='__main__':
    s=skia.Surface(W,H); c=s.getCanvas()
    if sys.argv[1]=='still':
        for b in sys.argv[2:]: frame(c,round(float(b)*B*FPS)); s.makeImageSnapshot().save(f'st_{b}.png')
    else:
        a,z,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 19 -preset veryfast -threads 1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 15360 tmp_{out}',shell=True,stdin=subprocess.PIPE)
        for n in range(a,z):
            frame(c,n); p.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+out,out)
