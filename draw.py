import skia, math, random, sys, subprocess, os
from chart import *
W,H=1080,1920; HY=640; YH=1310; FPS=30; K=1.6
INK=0xFF2B1410; ORG=0xFFFF7A2F; BLU=0xFF2FA8FF; YEL=0xFFFFD23F; WHITE=0xFFFFFFFF; CREAM=0xFFFFF3D6; LEAF=0xFF58C04A; LAVA=0xFFFF5A1F
LC=[ORG,BLU]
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

def star(c,x,y,r,col,rot=0,n=5,inn=.45,w=0):
    p=poly([(x+cos(rot+i*pi/n)*r*(1 if i%2==0 else inn),y+sin(rot+i*pi/n)*r*(1 if i%2==0 else inn)) for i in range(2*n)])
    if w: fo(c,p,col,w)
    else: c.drawPath(p,F(col))
# ---------- props ----------
def eggpath(r):
    p=skia.Path(); p.moveTo(0,-r*1.15); p.cubicTo(r*.62,-r*1.15,r*.9,-r*.2,r*.9,r*.2); p.cubicTo(r*.9,r*.72,r*.5,r,0,r); p.cubicTo(-r*.5,r,-r*.9,r*.72,-r*.9,r*.2); p.cubicTo(-r*.9,-r*.2,-r*.62,-r*1.15,0,-r*1.15); p.close(); return p
def egg(c,x,y,r,col=ORG,w=6,ry=None,rot=0):
    c.save(); c.translate(x,y); c.scale(1,(ry or r)/r); c.rotate(rot); p=eggpath(r); fo(c,p,CREAM,w)
    c.save(); c.clipPath(p,True)
    for a,b,q in((-.45,-.35,.3),(.42,-.6,.2),(.5,.2,.32),(-.2,.45,.26),(-.95,.4,.25),(.1,-1.1,.2)): c.drawOval(oval(a*r,b*r,q*r,q*r*.9),F(col))
    c.restore(); c.restore()
def berry(c,x,y,r,col=BLU,w=6,ry=None,rot=0):
    c.save(); c.translate(x,y); c.scale(1,(ry or r)/r); c.rotate(rot)
    for a,b in((-.48,.3),(.48,.3),(0,-.35)):
        foo(c,a*r,b*r,r*.5,r*.5,col,w); c.drawCircle(a*r-r*.16,b*r-r*.17,r*.13,F(mix(col,WHITE,.75)))
    for m in(-1,1): fo(c,curve(0,-r*.75,m*r*.25,-r*1.3,m*r*.8,-r*1.05,m*r*.5,-r*.65,0,-r*.75),LEAF,w*.8)
    c.restore()
def fern(c,x,y,s,col=0xFF3FA94A,sw=0):
    c.save(); c.translate(x,y); c.scale(s,s); p=skia.Path()
    for i in range(-3,4):
        a=i*24+sw*(4-abs(i)); ex,ey=sin(a*pi/180)*95,-cos(a*pi/180)*95+abs(i)*9; nx,ny=-ey/95*15,ex/95*15
        p.addPath(curve(0,0,ex*.45+nx,ey*.6+ny,ex,ey,ex*.55-nx,ey*.5-ny,0,0))
    fo(c,p,col,5); c.restore()
def palm(c,x,y,s,flip=1,col=0xFF2F9E55):
    c.save(); c.translate(x,y); c.scale(s*flip,s)
    p=curve(-16,0,-14,-110,14,-196,34,-196,34,-196,10,-110,18,0); p.close(); fo(c,p,0xFFB9763F,6)
    for i in range(6): c.drawLine(-12+i*3.5,-18-i*28,15+i*2.5,-22-i*28,S(0xFF8A5228,5))
    for a,l in((-168,112),(-12,112),(-140,104),(-40,104),(-90,86),(162,86),(18,86)):
        q=a*pi/180; ex,ey=24+cos(q)*l,-198+sin(q)*l*.72+26; mx,my=24+cos(q)*l*.55,-198+sin(q)*l*.6-26
        fo(c,curve(24,-198,mx,my-8,ex,ey,mx,my+30,24,-198),col,5)
    for a in(-10,12): foo(c,24+a,-188,11,11,0xFF8A4B22,4)
    c.restore()
def nest(c,x,y,s,col):
    c.save(); c.translate(x,y); c.scale(s,s); egg(c,-26,-44,27,col,5,rot=-10); egg(c,26,-44,27,YEL,5,rot=10); egg(c,0,-52,31,col,5)
    p=curve(-70,-34,0,-16,70,-34,56,4,0,4,-56,4,-70,-34); fo(c,p,0xFFC98A45,6)
    for i in range(-3,4): c.drawLine(i*17-9,-18,i*17+9,-6,S(0xFF8F5A27,4))
    c.restore()
def arch(c,x,y,s,col):   # stone gate
    c.save(); c.translate(x,y); c.scale(s,s)
    for m in(-1,1): fo(c,skia.Path().addRoundRect(skia.Rect.MakeLTRB(m*48-20,-112,m*48+20,0),10,10),col,6)
    fo(c,skia.Path().addRoundRect(skia.Rect.MakeLTRB(-84,-146,84,-104),14,14),mix(col,WHITE,.2),6)
    for a,b in((-50,-60),(46,-30),(-20,-126),(40,-122)): c.drawLine(a-8,b,a+8,b+5,S(mix(col,INK,.4),5))
    c.restore()
def brachio(c,x,y,s,flip,col,b=0):
    k=4*sin(pi*b/2); c.save(); c.translate(x,y); c.scale(s*flip,s)
    p=skia.Path(); p.moveTo(-120,4); p.cubicTo(-90,-70,-20,-86,8,-60); p.cubicTo(28,-90,20,-150,26+k,-186); p.cubicTo(30+k,-222,88+k,-222,96+k,-186); p.cubicTo(98+k,-168,72+k,-164,58+k,-166); p.cubicTo(56,-120,70,-60,60,4); p.close(); fo(c,p,col,7)
    c.drawCircle(56+k,-192,6,F(INK)); c.drawPath(curve(68+k,-178,80+k,-172,88+k,-180),S(INK,4))
    for a,r in((-50,13),(-10,16),(30,11)): c.drawCircle(a,-34,r,F(mix(col,WHITE,.35)))
    c.restore()
def corn(c,x,y,r,w):
    for a,b,q in((-.45,-.15,.5),(.42,-.25,.52),(-.1,.42,.5),(.05,-.55,.42)): c.drawCircle(x+a*r,y+b*r,q*r+w,F(INK))
    for a,b,q in((-.45,-.15,.5),(.42,-.25,.52),(-.1,.42,.5),(.05,-.55,.42)): c.drawCircle(x+a*r,y+b*r,q*r,F(0xFFFFF7DC))
    c.drawCircle(x+.02*r,y-.02*r,r*.26,F(0xFFFFC53D)); c.drawPath(curve(x-.7*r,y-.2*r,x-.5*r,y+.1*r,x-.25*r,y-.05*r),S(0xFFE8C98A,r*.1))
def _sprite():
    s=skia.Surface(96,96); corn(s.getCanvas(),48,50,32,5); return s.makeImageSnapshot()
CORN=_sprite(); LS=skia.SamplingOptions(skia.FilterMode.kLinear)
def pcorn(c,x,y,r,rot=0,a=1):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(r/32,r/32); c.drawImage(CORN,-48,-50,LS,skia.Paint(Alphaf=cl(a))); c.restore()

# ---------- world ----------
def sky(c,hy):
    c.drawRect(skia.Rect.MakeWH(W,HY+4),lin(0,HY,[0xFF3A0F4A,0xFFB52A3C,0xFFFFA83E] if hy else [0xFF15A3CF,0xFF67D6D6,0xFFFFEDB0],[0,.55,1]))
def ground(c,hy):
    c.drawRect(skia.Rect.MakeLTRB(0,HY,W,H),lin(HY,H,[0xFFB0485A,0xFF6E2348,0xFF35102E] if hy else [0xFFCDEB72,0xFF6CC653,0xFF2F8F4E],[0,.35,1]))
def skyline(c,hy):
    g=[0xFF2F9E55,0xFF7A2A5E][hy]; g2=[0xFF4FBF63,0xFF9A3666][hy]
    for x,r in((0,90),(165,60),(300,44),(780,44),(915,60),(1080,90)): foo(c,x,HY+6,r*1.25,r*.8,g,6)
    c.save(); c.clipRect(skia.Rect.MakeWH(W,HY+2)); brachio(c,205,HY+6,.86,1,[0xFFB48CFF,0xFF6FD3C8][hy]); arch(c,882,HY+2,.95,[0xFFC9B79A,0xFFA8778F][hy]); c.restore()
    palm(c,60,HY+4,1.05,1,g2); palm(c,1020,HY+4,1.05,-1,g2); palm(c,770,HY+4,.62,-1,g2); nest(c,322,HY+6,.62,ORG); nest(c,880,HY+4,.6,BLU)
    for x,s in((130,.6),(262,.45),(398,.38),(690,.38),(815,.45),(958,.6)): fern(c,x,HY+8,s,g2 if s>.5 else g)
def cache(fn,hy):
    s=skia.Surface(W,H); fn(s.getCanvas(),hy); return s.makeImageSnapshot()
BG=[[cache(f,h) for h in(0,1)] for f in(sky,ground,skyline)]
def bg(c,i,hy):
    if hy<1: c.drawImage(BG[i][0],0,0)
    if hy>0: c.drawImage(BG[i][1],0,0,skia.SamplingOptions(),skia.Paint(Alphaf=hy))

R=random.Random(21)
OBJ=[(sg*(610+R.random()**1.4*2300),R.uniform(0,8),R.choice(['fern']*4+['pool']*3+['foot']*2+['egg','flower','flower','rock']),R.uniform(.7,1.3),R.randrange(3)) for sg in(-1,1) for _ in range(36)]
RAIN=[(R.uniform(0,W),R.uniform(0,HY+300),R.uniform(230,460),R.uniform(-160,160),R.uniform(16,30)) for _ in range(34)]
SPOUT=[(R.random(),R.uniform(-330,330),R.uniform(620,900),R.uniform(16,30)) for _ in range(30)]
CLOUD=[(90,150,1.0,9),(620,90,.7,14),(860,250,.9,11),(330,300,.6,16)]
def clouds(c,t,hy):
    col=mix(0xFFFFFFFF,0xFFE0607A,hy)
    for x,y,s,v in CLOUD:
        x=(x+t*v+200)%(W+400)-200
        for a,b,r in((-62,6,34),(0,-14,50),(60,4,38)): c.drawCircle(x+a*s,y+b*s,r*s,F(col))
        c.drawRoundRect(skia.Rect.MakeLTRB(x-96*s,y+4*s,x+98*s,y+42*s),19*s,19*s,F(col))
def flyer(c,x,y,s,b,col):
    k=sin(pi*b)*26; c.save(); c.translate(x,y); c.scale(s,abs(s))
    fo(c,poly([(-8,0),(-60,-30-k),(-110,-6+k*.6),(-62,0),(-30,16)]),col,6); fo(c,poly([(8,0),(60,-30-k),(110,-6+k*.6),(62,0),(30,16)]),col,6)
    foo(c,0,6,24,15,col,6); fo(c,poly([(14,-6),(74,2),(14,12)]),YEL,5); fo(c,poly([(12,-8),(-26,-26),(8,4)]),ORG,5); c.drawCircle(14,0,5,F(INK)); c.restore()

def volcano(c,t,b,hy,sl):
    bo=abs(sin(pi*b)) if sl<.5 else .5+.5*sin(pi*b/2); c.save(); c.translate(540,HY+8)
    sh=3*hy*sin(b*pi*4); c.translate(sh,0); c.scale(1+.015*(1-bo),.98+.04*bo)
    c.drawCircle(0,-190,300,rad(0,-190,300,[A(mix(0xFFFFE27A,0xFFFFD060,hy),.55+.3*hy),A(YEL,0)],[.15,1]))
    if hy>0:   # popcorn fountain
        c.save()
        for ph,vx,vy,r in SPOUT:
            u=(t*.55+ph)%1; y=-200-vy*u+1000*u*u
            if y<10: pcorn(c,vx*u,y,r*(.6+.6*u),vx*u*2,hy*cl(u*12)*cl((1-u)*6))
        c.restore()
    else:      # little smoke puffs
        for i in range(3):
            u=(t*.22+i/3)%1; c.drawCircle(18*sin(u*5+i*2),-206-120*u,14+24*u,F(A(WHITE,.55*(1-u))))
    p=skia.Path(); p.moveTo(-330,12); p.cubicTo(-190,-20,-130,-120,-84,-196); p.lineTo(84,-196); p.cubicTo(130,-120,190,-20,330,12); p.close()
    m0=mix(0xFFC77B4E,0xFFA8475A,hy); fo(c,p,lin(-200,10,[mix(m0,WHITE,.22),m0,mix(m0,INK,.25)]),9)
    c.save(); c.clipPath(p,True)
    for x,y,q in((-150,-20,26),(150,-34,22),(-205,2,18),(212,0,18)): c.drawOval(oval(x,y,q,q*.6),F(mix(m0,INK,.18)))
    lc=mix(LAVA,0xFFFFB02E,hy*.5+.2*hy*bo)
    q=skia.Path(); q.moveTo(-100,-210); q.lineTo(-92,-172)
    for i,(x,d) in enumerate(((-62,46),(-30,18),(0,34),(32,14),(64,54),(92,20))): x0=(-92,-62,-30,0,32,64)[i]; q.quadTo((x0+x)/2,-172+d+8*bo*(i%2)+10*hy,x,-168)
    q.lineTo(100,-210); q.close(); c.drawPath(q,S(INK,12)); c.drawPath(q,F(lc)); c.restore()
    foo(c,0,-197,86,17,lc,7); c.drawOval(oval(0,-197,62,9),F(mix(lc,YEL,.6)))
    y=-86
    for m in(-1,1):
        if sl>.5: c.drawPath(curve(m*52-22,y,m*52,y+22,m*52+22,y),S(INK,8))
        elif hy>.5: c.drawCircle(m*52,y-2,25,F(INK)); c.drawCircle(m*52,y-2,20,F(WHITE)); c.drawCircle(m*50,y-6,10,F(INK)); c.drawLine(m*30,y-40,m*78,y-46,S(INK,8))
        elif (b%8)>7.75: c.drawLine(m*52-18,y,m*52+18,y,S(INK,7))
        else: c.drawOval(oval(m*52,y,16,20),F(INK)); c.drawCircle(m*52+5,y-7,6,F(WHITE))
        c.drawOval(oval(m*100,y+28,20,12),F(0x99FF6A6A))
    if sl>.5: foo(c,0,y+42,10,7+4*bo,0xFF7A1F2A,4)
    elif hy>.5: r=.7+.3*bo; q=skia.Path(); q.addRoundRect(skia.Rect.MakeLTRB(-40,y+20,40,y+20+50*r),26,26*r); fo(c,q,0xFF7A1F2A,6); c.drawOval(oval(0,y+16+42*r,22,8),F(0xFFFF7A8A))
    else: q=curve(-34,y+22,0,y+72,34,y+22); q.close(); fo(c,q,0xFF7A1F2A,5)
    c.restore()

def track(c,b,hy):
    y1=H; k=(y1-HY)/(YH-HY); hw=430; bam=[mix(0xFFA6D94F,0xFFFFB347,hy),mix(0xFF6FAF35,0xFFE2702A,hy)]
    for w,col in((hw+40,INK),(hw+30,bam[0]),(hw+12,bam[1]),(hw+4,INK)): c.drawPath(poly([(540,HY),(540-w*k,y1),(540+w*k,y1)]),F(col))
    T=poly([(540,HY),(540-hw*k,y1),(540+hw*k,y1)]); c.drawPath(T,lin(HY,H,[mix(0xFF7A4A2C,0xFF4A1830,hy),mix(0xFF3E2216,0xFF1E0A1C,hy)]))
    fr=b-math.floor(b)
    c.save(); c.clipPath(T,True)
    for i in range(14,-3,-1):      # planks
        a,z=(i-fr)*B,(i+1-fr)*B
        if (math.floor(b)+i)%2 or a<-.5: continue
        _,ya,_=pj(0,a); _,yz,_=pj(0,z); c.drawRect(skia.Rect.MakeLTRB(0,yz,W,min(ya,H)),F(0x16FFFFFF))
    for m,cc in((-1,LC[0]),(1,LC[1])): c.drawPath(poly([(540,HY),(540+m*85*k,y1),(540+m*305*k,y1)]),lin(HY,H,[A(cc,.5),A(cc,.14)] if m<0 else [A(0xFF1E8CFF,.72),A(0xFF1E6CE0,.34)]))
    c.drawLine(540,HY,540,y1,S(0x55FFFFFF,4))
    c.restore()
    for i in range(-1,14):
        tau=(i+1-fr)*B; n=math.floor(b)+i+1; x,y,s=pj(hw,tau); st=n%4==0; a=cl(1.3-tau*.2)
        c.drawLine(1080-x,y,x,y,S(A(WHITE,(.65 if st else .22)*a),(7 if st else 3)*min(s,1.6)))
        x,y,s=pj(hw+17,tau)
        for m in(-1,1): c.drawLine(540+m*(x-540)-15*s,y,540+m*(x-540)+15*s,y,S(INK,max(1.5,7*s)))

def gobj(c,t,hy):
    L=[((z-t)%8-.42,X,kd,sz,ci) for X,z,kd,sz,ci in OBJ]; L.sort(reverse=True)
    for tau,X,kd,sz,ci in L:
        x,y,s=pj(X,tau); r=95*sz*s
        if not -250<x<W+250 or r<2.5: continue
        w=max(1.2,6*s); gc=mix(0xFF2F9E55,0xFF8E2F62,hy)
        if kd=='pool':
            g=.5+.5*sin(t*3+X); c.drawOval(oval(x,y,r*1.3,r*.5),F(mix(0xFFE9D9A0,INK,hy*.8))); c.drawOval(oval(x,y+r*.04,r*1.13,r*.4),F(mix(0xFF39BFE0,mix(LAVA,0xFFFF9A2E,g),hy))); c.drawOval(oval(x-r*.3,y-r*.08,r*.4,r*.1),F(mix(0xFFA6ECF7,YEL,hy)))
        elif kd=='foot':
            d=mix(0xFF4BA548,0xFF4A1836,hy)
            c.drawOval(oval(x,y+r*.12,r*.42,r*.24),F(d))
            for m in(-1,0,1): c.drawOval(oval(x+m*r*.38,y-r*(.26-.08*abs(m)),r*.15,r*.17),F(d))
        else:
            c.drawOval(oval(x,y+r*.06,r*.8,r*.2),F(0x44102010))
            if kd=='fern': fern(c,x,y,r/75,gc,2*sin(t*2+X))
            elif kd=='egg': egg(c,x,y-r*.35,r*.42,[ORG,BLU,0xFFB06CFF][ci],w)
            elif kd=='rock': fo(c,curve(x-r*.7,y,x-r*.6,y-r*.7,x,y-r*.6,x+r*.6,y-r*.7,x+r*.7,y),mix(0xFFB9AB98,0xFF7A4A5E,hy),w)
            else:
                c.drawLine(x,y,x,y-r*.55,S(gc,max(1,8*s))); q=[0xFFFF6FA8,YEL,WHITE][ci]
                for k in range(5): a=k*1.257+.3; foo(c,x+cos(a)*r*.2,y-r*.62+sin(a)*r*.18,r*.15,r*.15,q,w*.5)
                c.drawCircle(x,y-r*.62,r*.12,F(ORG))

def print3(c,x,y,r,col):   # dino footprint lying on the floor
    c.drawOval(oval(x,y+r*.16,r*.40,r*.22),F(col))
    for m in(-1,0,1): c.drawOval(oval(x+m*r*.42,y-r*(.24-.12*abs(m)),r*.14,r*.15),F(col))
def ring(c,l,b,held):
    x=540+(-195,195)[l]; col=LC[l]; pu=.5+.5*cos(2*pi*b)
    c.drawOval(oval(x,YH,114,61),F(0xBB1A0C08)); print3(c,x,YH,100,A(col,.45))
    c.drawOval(oval(x,YH,114,61),S(A(col,.35),20 if held else 12+6*pu)); c.drawOval(oval(x,YH,114,61),S(INK,16)); c.drawOval(oval(x,YH,114,61),S(mix(col,WHITE,.12),9))
    if held: c.drawOval(oval(x,YH,150,84),rad(x,YH,150,[A(WHITE,.8),A(col,.45),A(col,0)],[0,.4,1]))

def note(c,l,tau):
    x,y,s=pj((-195,195)[l],tau)
    if s<.09: return
    r=88*s; w=max(1.2,7*s)
    c.drawOval(oval(x,y+r*.35,r*1.15,r*.5),F(0x88100400))
    foo(c,x,y+r*.18,r*1.1,r*.58,mix(LC[l],INK,.4),w); c.drawOval(oval(x,y,r*1.1,r*.58),F(LC[l])); c.drawOval(oval(x,y,r*.93,r*.47),F(0xFFFFE9B8))
    if l==0: egg(c,x,y-r*.28,r*.52,ORG,w*.7)
    else: berry(c,x,y-r*.2,r*.6,BLU,w*.7)
def log(c,tau):            # both feet: the two notes hang on one log
    x,y,s=pj(-195,tau)
    if s<.09: return
    c.drawLine(x,y+10*s,1080-x,y+10*s,S(INK,44*s)); c.drawLine(x,y+10*s,1080-x,y+10*s,S(0xFFC98A45,30*s)); c.drawLine(x,y+4*s,1080-x,y+4*s,S(0xFFE9B573,7*s))

def necktop(c,x,y,s,l,b,happy):
    col=mix(LC[l],WHITE,.18); m=(1,-1)[l]; c.save(); c.translate(x,y-18*s); c.scale(s,s); c.rotate(5*sin(pi*b))
    for q in(-1,1): c.drawLine(q*20,-50,q*24,-74,S(INK,20)); c.drawLine(q*20,-50,q*24,-74,S(col,8)); foo(c,q*24,-78,10,10,YEL,5)
    foo(c,0,-14,62,50,col,8); foo(c,0,14,74,36,mix(col,WHITE,.3),8); c.drawRect(skia.Rect.MakeLTRB(-46,-16,46,6),F(mix(col,WHITE,.12)))
    for q in(-1,1):
        c.drawOval(oval(q*30,-26,12,15),F(INK)); c.drawCircle(q*30+4,-32,5,F(WHITE)); c.drawCircle(q*12,6,4,F(INK))
    c.drawPath(curve(-34,20,0,42,34,20),S(INK,6)); c.restore()
def trail(c,e,b):
    st,l,d,kd=e; r0=max(0,b-st); pts=[]
    if (st+d-b)<=0 or (st-b)*B>5: return
    n=44
    for i in range(n+1):
        r=r0+(d-r0)*i/n; X=lava_x(r,l) if kd=='lava' else (-195,195)[l]
        x,y,s=pj(X,(st+r-b)*B); pts.append((x,y,s,i/n,r))
    def band(wd,taper=True):
        g=lambda s,u:wd*s*(math.sqrt(max(0,1-((u-.85)/.15)**2)) if u>.85 and taper else 1)
        return poly([(x-g(s,u),y) for x,y,s,u,_ in pts]+[(x+g(s,u),y) for x,y,s,u,_ in pts[::-1]])
    if kd=='lava':
        c.drawPath(band(92),F(A(0xFFFFC53D,.25))); c.drawPath(band(70),F(INK)); c.drawPath(band(60),F(0xFFE8341C)); c.drawPath(band(42),F(0xFFFF7A1F)); c.drawPath(band(18),F(0xFFFFD84A))
        for j in range(int(d*4)):     # bubbles ride with the lava
            q=(j+.5)/4
            if r0<q<d-.4: x,y,s=pj(lava_x(q,l)+(-30,26,4)[j%3],(st+q-b)*B); c.drawOval(oval(x,y,9*s,6*s),F(0xFFFFF0B0))
        x,y,s,_,_=pts[0]
        if s>.09: c.drawOval(oval(x,y,130*s,74*s),rad(x,y,130*s,[0xFFFFF7D0,0xFFFFA52E,A(LAVA,0)],[.15,.45,1])); c.drawOval(oval(x,y,80*s,44*s),S(INK,13*s)); c.drawOval(oval(x,y,80*s,44*s),S(YEL,7*s))
        return
    col=mix(LC[l],WHITE,.18)
    c.drawPath(band(50,False),F(INK)); c.drawPath(band(41,False),F(col)); c.drawPath(band(16,False),F(mix(col,WHITE,.35)))
    for j in range(int(d*4)):
        q=(j+.5)/4
        if r0<q<d-.15: x,y,s=pj((-195,195)[l]+(-27,27)[j%2],(st+q-b)*B); c.drawOval(oval(x,y,9*s,6*s),F(mix(LC[l],INK,.35)))
    x,y,s,_,_=pts[-1]
    if s>.06: necktop(c,x,y,s*.95,l,b,0)
    if r0==0: note(c,l,(st-b)*B)

# ---------- slippers ----------
def slipper(c,l,b):
    lift=0;st=0;held=0;x=(-195,195)[l]; happy=0; surf=0
    for e in EV:
        if e[1]!=l: continue
        d=e[0]-b
        if 0<d<.42: lift=max(lift,sin(pi*cl(1-d/.42)*.72))
        if -e[2]-.45<d<=0:
            u=cl((-d-e[2])/.45)
            if -d<=e[2] and e[2]>0: st=1;held=1;happy=1
            else: st=max(st,1-u**.7); happy=1
            if e[3]=='lava': x=lava_x(min(-d,e[2]),l)*(1-u)+x*u; surf=1-u
    if b>END+3: lift=max(lift,abs(sin(pi*b))*.6)
    y=1575-34*lift-78*st; sc=1+.10*lift-.03*st; sx=1+.05*st; col=LC[l]; X=540+x; tq=sin(pi*b)
    c.drawOval(oval(X,y+150+40*lift,120-20*lift,60),F(0x66100400))
    if surf>0:   # stone surfboard
        k=surf; bx=X+(x-(-195,195)[l])*.05; p=skia.Path(); p.addOval(oval(bx,y+10,150*k,262*k)); fo(c,p,YEL,9); c.drawOval(oval(bx,y+10,118*k,226*k),S(ORG,14*k))
    # leg with a spotted sock
    p=poly([(X-46,y+110),(X+46,y+110),(540+x*1.03+62,H+40),(540+x*1.03-62,H+40)]); fo(c,p,CREAM,9)
    c.save(); c.clipPath(p,True)
    for i in range(6):
        for j in(-1,0,1): c.drawOval(oval(X+j*48+(24 if i%2 else 0),y+232+i*42,13,11),F(col))
    c.restore()
    c.save(); c.translate(X,y); c.rotate((-3,3)[l]); c.scale(sc*sx,sc)
    body=skia.Path(); body.moveTo(0,-150); body.cubicTo(88,-150,112,-70,106,10); body.cubicTo(102,80,96,160,60,172); body.lineTo(-60,172); body.cubicTo(-96,160,-102,80,-106,10); body.cubicTo(-112,-70,-88,-150,0,-150); body.close()
    if l==0:     # tiny-armed rex
        fur,dk,lt=0xFF5CC94A,0xFF2F9440,0xFFD9F59B
        for m in(-1,1): limb(c,m*92,64,m*124,60,m*126,34-14*tq*m,fur,18); foo(c,m*126,30-14*tq*m,12,12,lt,6)
        for a,h in((0,50),(-46,36),(46,36)): fo(c,poly([(a-24,-138+abs(a)*.4),(a,-150-h+abs(a)*.3),(a+24,-138+abs(a)*.4)]),YEL,8)
        for m in(-1,1): foo(c,m*58,-112,38,38,fur,9)
        fo(c,body,rad(-30,-70,230,[mix(fur,WHITE,.25),fur,dk]),9); c.save(); c.clipPath(body,True)
        for a,q,r in((-84,40,20),(88,20,18),(-80,92,14),(82,84,22)): c.drawCircle(a,q,r,F(dk))
        c.restore()
        for m in(-1,1): c.drawCircle(m*58,-112,34,F(mix(fur,WHITE,.15)))
        for m in(-1,1):
            if happy: c.drawPath(poly([(m*78,-128),(m*44,-110),(m*78,-94)],False),S(INK,9))
            else: c.drawCircle(m*56,-112,27,F(INK)); c.drawCircle(m*56,-112,22,F(WHITE)); c.drawCircle(m*52,-118,13,F(INK)); c.drawCircle(m*52+4,-123,5,F(WHITE))
        foo(c,0,-22,86,50,lt,8)
        for m in(-1,1): c.drawOval(oval(m*20,-50,7,9),F(INK)); c.drawOval(oval(m*78,-52,15,9),F(0x99FF6F6F))
        if happy: q=curve(-62,-24,0,58,62,-24,0,-6,-62,-24); fo(c,q,0xFF7A1F2A,6); c.save(); c.clipPath(q,True); c.drawOval(oval(0,24,28,16),F(0xFFFF7A8A)); c.restore()
        else: c.drawPath(curve(-62,-22,0,30,62,-22),S(INK,7))
        for a in(-40,-14,14,40): yy=-12+(1-(a/62)**2)*(4 if happy else 14); c.drawPath(poly([(a-9,yy-3),(a+9,yy-3),(a,yy+14)]),F(WHITE)); c.drawPath(poly([(a-9,yy-3),(a,yy+14),(a+9,yy-3)],False),S(INK,4))
    else:        # frilled three-horn
        fur,dk,lt=0xFF9A83FF,0xFF6A50D8,0xFFE4DBFF; fr=skia.Path()
        for i in range(9):
            a=pi+pi*(i+.0)/8; q=skia.Path(); q.addOval(oval(cos(a)*118,-86+sin(a)*92,25,25)); fr=skia.Op(fr,q,skia.kUnion_PathOp)
        q=skia.Path(); q.addOval(oval(0,-80,122,100)); fr=skia.Op(fr,q,skia.kUnion_PathOp); fo(c,fr,0xFFFF7FA8,9)
        for i in range(1,8): a=pi+pi*i/8; c.drawCircle(cos(a)*100,-86+sin(a)*76,11,F(YEL))
        b2=skia.Path(); b2.addOval(oval(0,30,104,150)); 
        fo(c,b2,rad(-30,-40,230,[mix(fur,WHITE,.25),fur,dk]),9); c.save(); c.clipPath(b2,True)
        for m in(-1,1):
            for k in(36,74): c.drawPath(poly([(m*115,k-12),(m*115,k+12),(m*66,k+4)]),F(dk))
        c.restore()
        for m in(-1,1): fo(c,curve(m*24,-82,m*34,-140,m*70,-168,m*74,-120,m*62,-70,m*40,-62,m*24,-82),CREAM,8)
        for m in(-1,1):
            if happy: c.drawPath(poly([(m*70,-58),(m*36,-40),(m*70,-24)],False),S(INK,9))
            else: c.drawOval(oval(m*50,-42,26,29),F(INK)); c.drawOval(oval(m*50,-42,21,24),F(WHITE)); c.drawOval(oval(m*46,-49,12,15),F(INK)); c.drawCircle(m*46+4,-55,5,F(WHITE))
            c.drawOval(oval(m*78,-4,15,9),F(0x99FF5F86))
        foo(c,0,14,58,38,lt,8); fo(c,curve(-17,-8,-8,-40,0,-62,8,-40,17,-8,0,2,-17,-8),CREAM,7)
        for m in(-1,1): c.drawCircle(m*28,6,5,F(INK))
        if happy: q=curve(-26,18,0,56,26,18); q.close(); c.drawPath(q,F(0xFF7A1F2A)); c.drawPath(q,S(INK,5))
        else: c.drawPath(curve(-26,22,0,42,26,22),S(INK,6))
    foo(c,0,128,66,44,INK,4); c.restore()
    c.save(); c.translate(X,y); p=poly([(-46,125),(46,125),(52,200),(-52,200)]); c.drawPath(p,F(CREAM)); c.drawPath(curve(-46,125,0,108,46,125),S(INK,8))
    for j in(-26,2,30): c.drawOval(oval(j,150+(j%4)*4,12,10),F(col))
    c.drawLine(-47,125,-54,200,S(INK,9)); c.drawLine(47,125,54,200,S(INK,9))
    c.drawPath(curve(-82,132,-70,205,0,205,70,205,82,132),S(INK,46)); c.drawPath(curve(-82,132,-70,205,0,205,70,205,82,132),S(col,30))
    for i in range(-2,3): c.drawPath(poly([(i*30-9,196-i*i*5),(i*30+9,196-i*i*5),(i*30,214-i*i*5)]),F(CREAM))   # toe claws on the heel band
    c.restore()

# ---------- side dancers ----------
def limb(c,x0,y0,x1,y1,x2,y2,col,w=22):
    p=curve(x0,y0,x1,y1,x2,y2); c.drawPath(p,S(INK,w+14)); c.drawPath(p,S(col,w))
def eyes(c,y,d,b,r=19,sl=0):
    for m in(-1,1):
        if sl>.5: c.drawPath(curve(m*d-14,y,m*d,y+13,m*d+14,y),S(INK,6)); continue
        if (b%8)>7.75: c.drawLine(m*d-14,y,m*d+14,y,S(INK,6)); continue
        c.drawCircle(m*d,y,r+5,F(INK)); c.drawCircle(m*d,y,r,F(WHITE)); c.drawCircle(m*d*.88,y+3,r*.55,F(INK)); c.drawCircle(m*d*.88+4,y-2,r*.2,F(WHITE))
def bucket(c,y,k,b):   # popcorn box hat in the eruption
    if k<=0: return
    c.save(); c.translate(0,y); c.scale(k,k)
    for i,(a,q) in enumerate(((-34,-66),(34,-66),(0,-74),(-18,-88),(18,-88))): pcorn(c,a,q-6*abs(sin(pi*b+i)),21,i*50)
    p=poly([(-52,-62),(52,-62),(38,6),(-38,6)]); fo(c,p,WHITE,7); c.save(); c.clipPath(p,True)
    for i in(-1,0,1): c.drawPath(poly([(i*42-10,-64),(i*42+10,-64),(i*31+8,8),(i*31-8,8)]),F(0xFFE8343C))
    c.restore(); c.restore()
def dancer(c,who,b,hy,sl):
    ph=b if sl<.5 else b/2; am=1-.6*sl; bo=abs(sin(pi*ph))*am; sw=sin(pi*ph); ti=7*sw*(1 if who else -1)*am; x=(132,948)[who]
    c.drawOval(oval(x,990,95-18*bo,20),F(0x55102010))
    c.save(); c.translate(x,985-26*bo); c.rotate(ti); c.scale(1+.04*(1-bo),.96+.06*bo); up=(int(b//4)%2 or hy>.5) and sl<.5
    if who==0:   # little pterosaur in flying goggles
        col,mem,bel=0xFF22B8A6,0xFF8FEBD2,0xFFE5FBE4
        for m in(-1,1):
            k=max(0,m*sw)*16; limb(c,m*22,-46,m*24,-30,m*26,-16-k,YEL,14)
            for j in(-1,0,1): c.drawLine(m*26,-14-k,m*26+j*15,-5-k,S(INK,17))
            for j in(-1,0,1): c.drawLine(m*26,-14-k,m*26+j*15,-5-k,S(YEL,8))
            u=(1 if up else .5+.5*m*sw)*(1-sl); ty=-60-150*u-14*sw*m
            q=skia.Path(); q.moveTo(m*34,-142); q.quadTo(m*80,-150-20*u,m*116,ty); q.quadTo(m*92,ty+44,m*84,-84+10*u); q.quadTo(m*62,-90,m*40,-62); q.close(); fo(c,q,mem,8)
            c.drawPath(curve(m*34,-138,m*80,-146-20*u,m*112,ty+6),S(col,14))
        fo(c,skia.Path().addRoundRect(skia.Rect.MakeLTRB(-50,-164,50,-34),48,52),col,8); c.drawOval(oval(0,-86,32,40),F(bel))
        fo(c,curve(-20,-280,-60,-330,-104,-322,-80,-280,-40,-246,-20,-250,-20,-280),ORG,8)     # crest
        foo(c,0,-226,70,62,col,8)
        for m in(-1,1): fo(c,skia.Path().addRoundRect(skia.Rect.MakeXYWH(m*34-14,-292,28,16),6,6),0xFF8A5228,4)
        c.drawLine(-62,-268,62,-268,S(INK,24)); c.drawLine(-62,-268,62,-268,S(0xFF8A5228,12))
        for m in(-1,1): foo(c,m*27,-272,24,20,0xFFFFE27A,7); c.drawLine(m*27-9,-268,m*27+5,-282,S(WHITE,6))
        eyes(c,-226,32,b,18,sl)
        o=0 if sl>.5 else 13*bo
        fo(c,curve(-26,-194+o*.6,0,-146+o*1.6,26,-194+o*.6),0xFFE8902E,6); fo(c,curve(-32,-198,0,-220,32,-198,14,-176,0,-158,-14,-176,-32,-198),YEL,7)
        for m in(-1,1): c.drawCircle(m*8,-196,3.5,F(INK)); c.drawOval(oval(m*56,-198,11,8),F(0x99FF6F6F))
        bucket(c,-296,hy,b)
    else:        # woolly mammoth with a maraca
        fur,dk,hair=0xFFB8703F,0xFF8A4B28,0xFF6E381F
        for m in(-1,1): k=max(0,m*sw)*16; limb(c,m*32,-56,m*34,-36,m*34,-20-k,fur,40); foo(c,m*36,-10-k,32,16,CREAM,7)
        for m in(-1,1):
            u=(1 if up else .5+.5*m*sw)*(1-sl); hx,hy2=m*92,-70-104*u-12*sw*m
            limb(c,m*50,-112,m*88,-104,hx,hy2,fur,24)
            c.drawLine(hx,hy2,hx+m*3,hy2-30,S(INK,18)); c.drawLine(hx,hy2,hx+m*3,hy2-30,S(YEL,8)); foo(c,hx+m*4,hy2-44,20,23,[0xFFFF5F7E,BLU][m>0],6); c.drawLine(hx+m*4-15,hy2-44,hx+m*4+15,hy2-44,S(WHITE,6))
        fo(c,skia.Path().addRoundRect(skia.Rect.MakeLTRB(-72,-168,72,-32),58,58),fur,8)
        c.drawOval(oval(0,-82,40,36),F(mix(fur,WHITE,.35)))
        for m in(-1,1): foo(c,m*80,-222+4*sw*m,30,42,dk,8); c.drawOval(oval(m*80,-218+4*sw*m,17,26),F(0xFFFFA98F))
        foo(c,0,-226,80,72,fur,8)
        fo(c,curve(-62,-262,-60,-318,-14,-312,0,-346,16,-314,58,-318,62,-262,44,-250,36,-270,22,-246,10,-272,-4,-246,-16,-272,-34,-248,-42,-270,-56,-250,-62,-262),hair,8)
        eyes(c,-226,38,b,18,sl)
        for m in(-1,1): fo(c,curve(m*30,-190,m*40,-150,m*72,-158,m*50,-168,m*48,-194,m*38,-198,m*30,-190),WHITE,6); c.drawOval(oval(m*62,-200,11,8),F(0x99FF6F6F))
        tx=26*sw*am; q=curve(0,-206,0,-170,tx*.6,-150,tx,-128,tx+22,-140-10*bo); c.drawPath(q,S(INK,42)); c.drawPath(q,S(fur,28))
        for i in range(3): c.drawLine(-9,-190+i*14,9,-190+i*14,S(dk,5))
        bucket(c,-314,hy,b)
    c.restore()

def fx(c,b):
    for i,(st,l,d,kd) in enumerate(EV):
        for q in sorted({st,st+d}):
            u=(b-q)*B/.5
            if not 0<=u<1: continue
            x=540+(lava_x(q-st,l) if kd=='lava' else (-195,195)[l]); col=LAVA if kd=='lava' else LC[l]; e=1-(1-u)**3
            c.drawOval(oval(x,YH,114+140*e,61+78*e),S(A(col,1-u),24*(1-u)+2)); c.drawOval(oval(x,YH,114+66*e,61+36*e),S(A(YEL,1-u),10*(1-u)+1))
            for m in(-1,1):   # dust
                for k in(0,1): c.drawCircle(x+m*(100+(120+50*k)*e),YH+30-(18+26*k)*e,(16+22*e)*(1-.3*k),F(A(0xFFFFE9C4,.6*(1-u))))
            rr=random.Random(i)
            for k in range(10):
                an=rr.uniform(pi*1.05,pi*1.95); v=rr.uniform(120,330); px=x+cos(an)*v*e; py=YH+sin(an)*v*e+210*u*u; r=rr.uniform(10,22)*(1-u*.6)
                if hyper(b)>.5: pcorn(c,px,py,r,k*40+u*200,1.6*(1-u))
                elif l==0: c.drawPath(poly([(px-r,py),(px-r*.2,py-r),(px+r,py-r*.2),(px+r*.3,py+r*.7)]),F(A([CREAM,ORG,YEL][k%3],1.5*(1-u))))
                else: c.drawCircle(px,py,r*.6,F(A([BLU,0xFF9BE0FF,LEAF][k%3],1.5*(1-u))))
            if u<.16: c.drawOval(oval(x,YH,114,61),F(A(WHITE,.7*(1-u/.16))))

CALL=[(8,3.6,"STOMP LIKE A DINO!","stomp when it lands in the ring"),(16,3,"NICE ROAR!",0),(24,3.6,"JUNGLE BEAT!",0),(32,3.6,"HOLD THE LONG NECK!","keep your foot down"),(40,3,"TRIPLE STEPS!",0),(48,3.6,"HOLD AND TAP!","one foot stays, one foot taps"),
(56,3.6,"SO CLOSE NOW...",0),(60,3.6,"IT'S RUMBLING!",0),(64,3.7,"SURF THE LAVA!","slide your foot with the flow"),(76,3.6,"POPCORN STORM!",0),(80,3.6,"SURF AND TAP!",0),(88,4,"DOUBLE CRUNCH!",0),
(96,4,"SHHH... TIPTOE!","the volcano is asleep"),(104,4,"WAKE IT UP!",0),(112,4,"STAMPEDE!",0),(120,3.6,"JUNGLE DRUMS!",0),(124,3.6,"DON'T FALL OVER!",0),(128,3.6,"BIGGEST STOMPS!",0)]
LOGO=[("RAWR",YEL),("STOMP",ORG)]; NAME="RAWRSTOMP"
def hud(c,b,hy):
    e0=END+1; end=b>=e0
    if b<8 or end:
        u=(b+1.2 if b<8 else b-e0); k=back(u*1.4)*(1+.025*abs(cos(pi*b))); a=1-cl((b-7.4)/.6) if b<8 else 1
        c.save(); c.translate(540,270); c.rotate(-3+1.5*sin(b*pi/2)); c.scale(k,k); text(c,NAME,0,50,210,0,a=a,parts=LOGO,maxw=930); c.restore()
        if end:
            if b>e0+.7: k=back((b-e0-.7)*1.6); c.save(); c.translate(540,400); c.scale(k,k); text(c,"TEAM ROAR OR TEAM HORN?",0,0,84,WHITE,maxw=980); c.restore()
            if b>e0+1.5: text(c,f"max is {combo(999)[0]} - comment your combo",540,476,56,YEL,a=cl(b-e0-1.5))
        else: text(c,"FEET READY?",540,420,92,WHITE,a=a)
    else:
        text(c,NAME,540,178,64,0,parts=LOGO,a=cl(b-8)); n,la=combo(b)
        if n>1: k=1+.22*max(0,1-(b-la)*2.5); c.save(); c.translate(540,238); c.scale(k,k); text(c,f"COMBO {n}",0,10,54,WHITE); c.restore()
    if 4<=b<8:
        i=int(b-4); u=b-4-i; k=back(u*3)*(1-.12*u); c.save(); c.translate(540,830); c.scale(k,k)
        c.save(); c.rotate(-6+4*i); c.scale(1.12,1); p=eggpath(158); fo(c,p,CREAM,10); c.save(); c.clipPath(p,True)
        for a,q,r in((-110,-70,46),(100,-90,38),(120,60,44),(-100,90,40),(0,150,34),(10,-170,34)): c.drawCircle(a,q,r,F([ORG,BLU,YEL,LEAF][i]))
        if i: c.drawPath(poly([(-150,-90),(-110,-112),(-84,-78),(-50,-110)][:2+i]+([(-10,-84),(30,-118),(70,-84),(110,-112),(150,-90)] if i==3 else []),False),S(INK,8))
        c.restore(); c.restore(); text(c,["3","2","1","RAWR!"][i],0,64 if i<3 else 34,170 if i<3 else 96,WHITE); c.restore()
    for st,d,s,sub in CALL:
        u=b-st
        if 0<=u<d:
            k=back(u*2.6)*(1+.03*abs(cos(pi*b))); a=1-cl((u-d+.5)/.5); c.save(); c.translate(540,352); c.rotate(2*sin(pi*b)); c.scale(k,k); text(c,s,0,30,132,YEL if hy<.5 else WHITE,a=a,maxw=890); c.restore()
            if sub: text(c,sub,540,448,54,WHITE,a=a*cl(u*2),maxw=900)
    f0=68
    if f0<=b<f0+5:   # follow button
        k=back((b-f0)*2)*(1-cl((b-f0-4.6)/.4)); pr=b>=f0+3.5; k*=.92 if f0+3.5<=b<f0+3.8 else 1
        c.save(); c.translate(540,352); c.scale(max(k,.01),max(k,.01)); fo(c,skia.Path().addRoundRect(skia.Rect.MakeLTRB(-330,-68,330,68),40,40),0xFF5E8F3E if pr else 0xFFE8343C,10)
        c.drawRoundRect(skia.Rect.MakeLTRB(-300,-54,300,-32),11,11,F(0x44FFFFFF)); text(c,"FOLLOWING" if pr else "+ FOLLOW",0,30,88,WHITE,maxw=560)
        v=1-cl((b-f0-1.5)/1.8); px,py=230+90*v,66+120*v
        if b>f0+1.5:   # dino paw pointer
            foo(c,px,py+42,42,36,0xFF5CC94A,7)
            for j in(-1,0,1): fo(c,curve(px+j*30-14,py+22,px+j*34,py-46+10*abs(j),px+j*30+14,py+22),0xFF5CC94A,6); foo(c,px+j*33,py-10+8*abs(j),7,10,CREAM,4)
        c.restore()
        if b<f0+3.5: text(c,"tap it for x2 combo",540,484,52,WHITE,a=cl((b-f0-.5)*2))
    if X2[0]<=b<X2[1]+.5:
        q=X2[0]; u=cl((b-q-1.6)/.6); u=u*u*(3-2*u); k=back((b-q)*3)*(1.0-.62*u)*(1+.05*abs(cos(pi*b)))*(1-cl(b-X2[1]+.5)); x=540+425*u; y=760-595*u
        c.save(); c.translate(x,y); c.scale(max(k,.01),max(k,.01)); star(c,0,0,250,0xFFE8343C,b*.3,11,.76,12); star(c,0,0,200,YEL,b*.3,11,.8); text(c,"X2",0,62,190,WHITE); c.restore()

STOMPS=[b for b in BOTH]
def frame(c,n):
    t=n/FPS; b=t/B; hy=hyper(b); sl=sleep(b); c.save(); z=0
    for q in STOMPS:
        if b>=q: z=max(z,1-cl((b-q)*2))
    k=1+.018*z; c.translate(540,900+9*z*sin(b*30)); c.scale(k,k); c.translate(-540,-900)
    bg(c,0,hy); c.save(); c.clipRect(skia.Rect.MakeWH(W,HY)); rp=skia.Path()
    for i in range(12):
        a=i*2*pi/12-t*.1; rp.moveTo(540,HY-190); rp.lineTo(540+1300*cos(a),HY-190+1300*sin(a)); rp.lineTo(540+1300*cos(a+.24),HY-190+1300*sin(a+.24)); rp.close()
    c.drawPath(rp,F(A(WHITE,.13)))
    clouds(c,t,hy); u=(t*46)%1500; flyer(c,u-200,245+20*sin(t),.62,b*.5,0xFFFF8FA3); flyer(c,1240-(t*33+400)%1500,130+16*sin(t*1.3),-.45,b*.5+.4,0xFFB48CFF)
    c.restore(); volcano(c,t,b,hy,sl); bg(c,1,hy); bg(c,2,hy); gobj(c,t,hy); track(c,b,hy)
    if hy>0:
        for i,(x,y,v,r,q) in enumerate(RAIN): yy=(y+v*t)%(HY+360)-60; pcorn(c,x+30*sin(t*2+i),yy,q,r*t,hy*cl((HY+260-yy)/160))
    held=[any(e[1]==l and e[3]=='hold' and e[0]<=b<e[0]+e[2] for e in EV) for l in(0,1)]
    for l in(0,1): ring(c,l,b,held[l])
    seen=set()
    for e in sorted(EV,key=lambda e:-e[0]):
        d=(e[0]-b)*B
        if e[2]: trail(c,e,b)
        elif 0<d<5:
            if e[0] in STOMPS and e[0] not in seen: seen.add(e[0]); log(c,d)
            note(c,e[1],d)
    dancer(c,0,b,hy,sl); dancer(c,1,b,hy,sl); fx(c,b); slipper(c,0,b); slipper(c,1,b)
    if sl>0:   # dusk
        c.drawRect(skia.Rect.MakeLTRB(-40,-40,W+40,H+40),F(A(0xFF1A2470,.42*sl)))
        for i in range(3):
            u=(t*.35+i/3)%1; text(c,"Z",665+190*u,610-130*u,30+40*u,WHITE,a=sl*cl(u*5)*cl((1-u)*3))
    c.restore()
    if MODE[0]<=b<MODE[0]+1.5: c.drawRect(skia.Rect.MakeWH(W,H),F(A(0xFFFFE9B0,.4*(1-(b-MODE[0])/1.5))))
    if X2[0]<=b<X2[0]+3:
        u=(b-X2[0])/3; rr=random.Random(9)
        for i in range(50): an=rr.uniform(0,2*pi); v=rr.uniform(200,900)*(1-(1-u)**3); pcorn(c,540+cos(an)*v,760+sin(an)*v+500*u*u,rr.uniform(18,36),an*50+u*400,cl((1-u)*4))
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
