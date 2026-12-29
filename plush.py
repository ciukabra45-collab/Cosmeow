import skia, math, random
W,H=1080,1920; FPS=30
sin,cos,pi=math.sin,math.cos,math.pi
TF=skia.Typeface.MakeFromFile('l.ttf'); LS=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
cl=lambda x,a=0,b=1:max(a,min(b,x))
def ss(b,a0,a1): u=cl((b-a0)/(a1-a0)); return u*u*(3-2*u)
def back(u): u=cl(u)-1; return 1+u*u*(2.7*u+1.7)
def A(c,a): return (int(cl(a)*(c>>24&255))<<24)|(c&0xFFFFFF)
def mix(c,d,u): u=cl(u); return 0xFF000000|sum(int((c>>s&255)*(1-u)+(d>>s&255)*u)<<s for s in(0,8,16))
def F(c,blur=0,**k):
    p=skia.Paint(Color=c,AntiAlias=True,**k)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    return p
def S(c,w,blur=0):
    p=F(c,blur); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join); return p
def lin(x0,y0,x1,y1,cs,pos=None): return skia.Paint(AntiAlias=True,Dither=True,Shader=skia.GradientShader.MakeLinear([(x0,y0),(x1,y1)],cs,pos))
def rad(x,y,r,cs,pos=None): return skia.Paint(AntiAlias=True,Dither=True,Shader=skia.GradientShader.MakeRadial((x,y),r,cs,pos))
def oval(x,y,rx,ry): return skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry)
def O(x,y,rx,ry): p=skia.Path(); p.addOval(oval(x,y,rx,ry)); return p
def RR(l,t,r,b,q): p=skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(l,t,r,b),q,q); return p
def curve(*a):
    p=skia.Path(); p.moveTo(a[0],a[1])
    for i in range(2,len(a),4): p.quadTo(*a[i:i+4])
    return p
def poly(pts):
    p=skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p
class Spr:   # pre-drawn picture, k pixels per unit
    def __init__(s,l,t,r,b,k,fn):
        s.l,s.t,s.k=l,t,k; q=skia.Surface(int((r-l)*k)+2,int((b-t)*k)+2); c=q.getCanvas(); c.scale(k,k); c.translate(-l,-t); fn(c); s.im=q.makeImageSnapshot().withDefaultMipmaps()
    def __call__(s,c,x,y,sx=1,rot=0,sy=None,a=1):
        c.save(); c.translate(x,y); c.rotate(rot); c.scale(sx/s.k,(sy or abs(sx))/s.k); c.drawImage(s.im,s.l*s.k,s.t*s.k,LS,skia.Paint(Alphaf=a) if a<1 else None); c.restore()
def furp(path,colf,n,ln,seed=1,dirf=None,w=2.6,k=2,flat=0):
    "a fluffy lit shape: thousands of short hairs"
    b=path.getBounds(); cx,cy=b.centerX(),b.centerY(); rx,ry=b.width()/2,b.height()/2; pad=ln*1.6
    def dr(c):
        R=random.Random(seed); c.drawPath(path,F(mix(colf(0,.3),0xFF2A1420,.35)))
        for i in range(n):
            while 1:
                u,v=R.uniform(-1,1),R.uniform(-1,1)
                if path.contains(cx+u*rx,cy+v*ry): break
            q=min(1,u*u+v*v); nz=math.sqrt(1-q); L=cl(.18+.62*(-.42*u-.62*v+.66*nz)+.28*(1-flat))
            col=colf(u,v); col=mix(mix(col,0xFF3A1A2E,.62),col,cl(L*1.35)); col=mix(col,0xFFFFFFFF,cl((L-.72)*.9))
            col=mix(col,0xFFFFFFFF if R.random()<.5 else 0xFF401C28,R.random()*.13)
            dx,dy=dirf(u,v) if dirf else (u,v*.8+.35); m=math.hypot(dx,dy)+1e-6; g=ln*R.uniform(.6,1.15); an=R.uniform(-.3,.3); dx,dy=dx/m,dy/m; dx,dy=dx*cos(an)-dy*sin(an),dx*sin(an)+dy*cos(an)
            x,y=cx+u*rx,cy+v*ry; c.drawPath(curve(x,y,x+dx*g*.5+dy*g*.12,y+dy*g*.5-dx*g*.12,x+dx*g,y+dy*g),S(A(col,.92),w*R.uniform(.6,1.2)))
    return Spr(b.left()-pad,b.top()-pad,b.right()+pad,b.bottom()+pad,k,dr)
def clothp(path,col,k=2,pat=None):
    b=path.getBounds()
    def dr(c):
        c.drawPath(path,rad(b.centerX()-b.width()*.2,b.top()+b.height()*.2,max(b.width(),b.height())*.85,[mix(col,0xFFFFFFFF,.28),col,mix(col,0xFF1C1030,.45)],[0,.45,1]))
        c.save(); c.clipPath(path,True)
        if pat: pat(c,b)
        c.drawPath(path,S(A(0xFF1C1030,.35),22,10)); c.restore()
    return Spr(b.left()-8,b.top()-8,b.right()+8,b.bottom()+8,k,dr)
def star(c,x,y,r,col,rot=0,inn=.45,blur=0):
    c.drawPath(poly([(x+cos(rot+i*pi/5-pi/2)*r*(1 if i%2==0 else inn),y+sin(rot+i*pi/5-pi/2)*r*(1 if i%2==0 else inn)) for i in range(10)]),F(col,blur))
def heart(c,x,y,r,col):
    p=skia.Path(); p.moveTo(x,y+r); p.cubicTo(x-r*1.7,y-r*.1,x-r*.8,y-r*1.3,x,y-r*.45); p.cubicTo(x+r*.8,y-r*1.3,x+r*1.7,y-r*.1,x,y+r); c.drawPath(p,F(A(0xFF501030,.3*(col>>24)/255),6)); c.drawPath(p,F(col)); c.drawOval(oval(x-r*.45,y-r*.45,r*.2,r*.14),F(A(0xFFFFFFFF,.7*(col>>24)/255)))
def text(c,s,x,y,size,col=0xFFFFFFFF,a=1,maxw=960):
    f=skia.Font(TF,size); w=f.measureText(s)
    if w>maxw: size*=maxw/w; f=skia.Font(TF,size); w=f.measureText(s)
    if a<=0: return
    c.drawString(s,x-w/2,y+size*.07,f,S(A(0xFF1B0F2E,a),size*.24)); c.drawString(s,x-w/2,y,f,F(A(col,a)))

# ---------- characters ----------
def headpath():
    p=skia.Path(); p.moveTo(0,-158); p.cubicTo(110,-160,185,-95,192,0); p.cubicTo(200,95,120,150,0,150); p.cubicTo(-120,150,-200,95,-192,0); p.cubicTo(-185,-95,-110,-160,0,-158); p.close(); return p
class Cat:
    def __init__(s,fur,dark,white,cloth,iris,seed,pat):
        def hc(u,v):
            if v<-.15 and (abs(u)<.07 or abs(abs(u)-.27)<.055) and v<-.35+abs(u)*.2: return dark
            if abs(u)>.72 and (abs(v+.02-abs(u)*.1)<.055 or abs(v-.27)<.055): return dark
            if (u/.42)**2+((v-.52)/.5)**2<1 or (abs(u)<.10 and v>-.1): return white
            return fur
        s.head=furp(headpath(),hc,9000,20,seed)
        ear=skia.Path(); ear.moveTo(-62,40); ear.quadTo(-52,-60,-6,-112); ear.quadTo(8,-122,20,-104); ear.quadTo(66,-40,70,50); ear.close()
        s.ear=furp(ear,lambda u,v:fur,2200,17,seed+1,lambda u,v:(u*.4,-1))
        ie=skia.Path(); ie.moveTo(-34,40); ie.quadTo(-28,-30,2,-76); ie.quadTo(36,-26,42,46); ie.close(); s.iear=furp(ie,lambda u,v:0xFFFF9DAE,700,14,seed+2,lambda u,v:(u*.5,-1),flat=.4)
        s.muz=furp(skia.Op(O(-34,0,48,40),O(34,0,48,40),skia.kUnion_PathOp),lambda u,v:white,1500,11,seed+3)
        s.paw=furp(O(0,0,36,34),lambda u,v:white,700,10,seed+4); s.foot=furp(O(0,0,52,34),lambda u,v:white,900,11,seed+5); s.ball=furp(O(0,0,34,34),lambda u,v:fur,600,14,seed+6); s.ballt=furp(O(0,0,34,34),lambda u,v:white,600,14,seed+7)
        b=skia.Path(); b.moveTo(-62,-108); b.cubicTo(-120,-40,-128,60,-96,104); b.quadTo(0,138,96,104); b.cubicTo(128,60,120,-40,62,-108); b.quadTo(0,-136,-62,-108); b.close(); s.body=clothp(b,cloth,2,pat)
        s.cloth,s.fur,s.iris=cloth,fur,iris
def limb(c,x0,y0,mx,my,x1,y1,col,w):
    p=curve(x0,y0,mx,my,x1,y1); c.drawPath(p,S(mix(col,0xFF1C1030,.45),w)); 
    c.save(); c.translate(-w*.08,-w*.08); c.drawPath(p,S(col,w*.78)); c.translate(-w*.1,-w*.1); c.drawPath(p,S(mix(col,0xFFFFFFFF,.22),w*.3,w*.12)); c.restore()
def eye(c,x,y,rx,ry,op,look,iris,lid,happy=0,wide=0):
    if happy>.5: c.drawPath(curve(x-rx*.85,y+ry*.25,x,y-ry*.95,x+rx*.85,y+ry*.25),S(0xFF2A1420,rx*.24)); return
    if op<.1: c.drawPath(curve(x-rx*.85,y+ry*.1,x,y+ry*.75,x+rx*.85,y+ry*.1),S(0xFF2A1420,rx*.22)); return
    e=O(x,y+ry*(1-op)*.35,rx,ry*(.25+.75*op)); c.drawPath(e,S(0xFF2A1420,rx*.2)); c.drawPath(e,F(0xFFFFFFFF)); c.save(); c.clipPath(e,True)
    ix,iy=x+look[0]*rx*.3,y+look[1]*ry*.3; r=ry*(.88-.14*wide)
    c.drawCircle(ix,iy,r,rad(ix,iy+r*.35,r*1.15,[mix(iris,0xFFFFFFFF,.45),iris,mix(iris,0xFF1A0A18,.6)],[0,.5,1])); c.drawCircle(ix,iy,r*(.62-.2*wide),F(0xFF140A16))
    c.drawCircle(ix-r*.32,iy-r*.38,r*.27,F(0xFFFFFFFF)); c.drawCircle(ix+r*.34,iy+r*.36,r*.13,F(0xDDFFFFFF)); c.drawRect(skia.Rect.MakeLTRB(x-rx,y-ry*1.1,x+rx,y-ry*.55),F(0x33200818,8)); c.restore()
def cat(c,K,x,y,s=1,look=(0,0),op=1,mouth='smile',brow=0,hr=0,armL=None,armR=None,step=None,bob=0,hat=1,lean=0,happy=0,wide=0,tail=0,bh=1.0,blush=.5,crumbs=0,sq=0,ears=0,hold=None,legs=1):
    "feet at x,y. arms are hand positions relative to the feet; step = walking phase"
    c.save(); c.translate(x,y); c.scale(s*(1+sq*.5),s*(1-sq)); c.rotate(lean)
    hy=-205-120*bh-bob; by=-125*bh-bob*.6
    for i in range(9):
        u=i/8; tx=70+150*u+18*sin(tail+u*3)*u; ty=-70-170*u*u-14*sin(tail+u*2); (K.ballt if i>6 else K.ball)(c,tx,ty,.95-.25*u)
    if legs:
        for m in(-1,1):
            lf=0;fx=0
            if step is not None: q=step+(0 if m<0 else pi); lf=max(0,sin(q))*46; fx=cos(q)*34
            limb(c,m*46,by+70,m*50+fx*.5,-50-lf*.5,m*50+fx,-34-lf,K.cloth,64); K.foot(c,m*52+fx+5,-22-lf)
    K.body(c,0,by,1,0,bh)
    def arm(m,h):
        h=h or (m*128,by+40); sx,sy=m*82,by-66*bh
        limb(c,sx,sy,(sx+h[0])/2+m*26,(sy+h[1])/2+14,h[0],h[1],K.cloth,50); K.paw(c,h[0],h[1])
    arm(-1,armL); arm(1,armR)
    c.save(); c.translate(0,hy+60); c.rotate(hr); c.translate(0,-60)
    for m in(-1,1): c.save(); c.translate(m*122,-112); c.scale(m,1); c.rotate(14+ears*38+3*sin(tail*1.3+m)); K.ear(c,0,0); K.iear(c,2,8); c.restore()
    c.drawOval(oval(0,140,120,26),F(0x55180818,16)); K.head(c,0,0)
    lx,ly=look[0]*9,look[1]*7
    for m in(-1,1):
        c.drawOval(oval(m*122+lx,62+ly,34,22),F(A(0xFFFF6F86,blush),12)); eye(c,m*80+lx,8+ly,47+5*wide,53+7*wide,op,look,K.iris,K.fur,happy,wide)
        if brow: c.drawPath(curve(m*118+lx,-72-abs(brow)*8+(-brow*16 if brow<0 else -6),m*82+lx,-86+(0 if brow>0 else -10),m*46+lx,-70+brow*18),S(0xFF5A2C22,12))
    K.muz(c,lx*1.5,76+ly*1.4); c.save(); c.translate(lx*1.8,ly*1.6)
    c.drawPath(curve(-17,48,0,42,17,48,12,66,0,68,-12,66,-17,48),F(0xFFF0687E)); c.drawOval(oval(-5,51,5,3),F(0xAAFFFFFF))
    if mouth=='smile': c.drawPath(curve(-26,80,-12,98,0,80,12,98,26,80),S(0xFF3A1822,6))
    elif mouth=='o': c.drawOval(oval(0,97,15,20),F(0xFF5A1626)); c.drawOval(oval(0,108,10,7),F(0xFFFF7D90))
    elif mouth=='open': q=curve(-32,80,0,72,32,80,28,124,0,124,-28,124,-32,80); c.drawPath(q,F(0xFF5A1626)); c.save(); c.clipPath(q,True); c.drawOval(oval(0,122,22,16),F(0xFFFF7D90)); c.restore()
    elif mouth=='sad': c.drawPath(curve(-20,96,0,78,20,96),S(0xFF3A1822,6))
    elif mouth=='flat': c.drawLine(-18,88,18,88,S(0xFF3A1822,6))
    elif isinstance(mouth,tuple):
        k=mouth[1]; q=curve(-20-12*k,80,0,74,20+12*k,80,18+10*k,84+46*k,0,86+48*k,-18-10*k,84+46*k,-20-12*k,80); c.drawPath(q,F(0xFF5A1626)); c.save(); c.clipPath(q,True); c.drawOval(oval(0,84+48*k,20,16),F(0xFFFF7D90)); c.restore(); c.drawPath(q,S(0xFF3A1822,4))
    elif isinstance(mouth,(int,float)): k=abs(sin(mouth)); c.drawOval(oval(0,90,16+4*k,5+13*k),F(0xFF5A1626)); [c.drawOval(oval(m*66,78,26,20),F(0x55FFFFFF,8)) for m in(-1,1)]
    if crumbs:
        for a,b,r in((-44,92,5),(38,100,6),(-20,112,4),(56,80,4),(-60,70,4)): c.drawCircle(a,b,r,F(0xFFA9652E))
    for m in(-1,1):
        for i in(-1,0,1): c.drawPath(curve(m*66,74+i*9,m*130,68+i*17,m*186,80+i*28),S(0xAAFFFFFF,3))
    c.restore()
    if hat: cap(c,tail)
    c.restore()
    if hold: hold(c)
    for h in(armL,armR):
        if h: K.paw(c,h[0],h[1])
    c.restore()
def _cap(c):
    p=skia.Path(); p.moveTo(-104,-10); p.cubicTo(-90,-110,-10,-160,60,-140); p.cubicTo(140,-120,190,-60,196,10); p.cubicTo(160,-30,130,-30,104,-10); p.close(); c.drawPath(p,rad(-20,-100,240,[0xFF8FD0FF,0xFF4A7FE0,0xFF27408F],[0,.5,1])); c.save(); c.clipPath(p,True)
    for x,y in((-60,-40),(0,-90),(50,-40),(100,-90),(140,-40),(-10,-30)): star(c,x,y,13,0xFFFFE28A)
    c.restore(); c.drawPath(RR(-120,-28,120,18,22),lin(0,-28,0,18,[0xFFFFFFFF,0xFFC9D4F2]))
CAPS=Spr(-140,-180,220,40,2,_cap); POM=furp(O(0,0,30,30),lambda u,v:0xFFFFFFFF,700,14,77)
def cap(c,t): c.save(); c.translate(0,-128); c.rotate(-4); CAPS(c,0,0); POM(c,198+4*sin(t),22+4*cos(t)); c.restore()
def dots(col,r=9,star_=0):
    def f(c,b):
        for i in range(8):
            for j in range(8):
                x,y=b.left()+j*46+(23 if i%2 else 0),b.top()+20+i*38
                star(c,x,y,r+5,col) if star_ else c.drawCircle(x,y,r,F(col))
        c.drawLine(0,b.top(),0,b.bottom(),S(0x33101030,4)); [c.drawCircle(0,b.top()+60+i*56,8,F(0xFFFFFFFF)) for i in range(4)]
    return f
KIT=Cat(0xFFF6A24C,0xFFC9652A,0xFFFFF4E2,0xFF5C95EE,0xFF46B87A,5,dots(0xFFFFE28A,9,1))
MOM=Cat(0xFFEBC9A0,0xFFB98556,0xFFFFFAF0,0xFFE5708F,0xFF4E9BD8,40,dots(0xFFFFD6DF,8))
M_H=furp(O(0,0,62,54),lambda u,v:0xFFFFFFFF if (u/.5)**2+((v-.6)/.5)**2<1 else 0xFF9FA6BC,3000,10,60,k=3); M_E=furp(O(0,0,40,42),lambda u,v:0xFF9FA6BC,1300,8,61,k=3); M_I=furp(O(0,0,25,28),lambda u,v:0xFFFFA9B8,500,7,62,k=3,flat=.5); M_B=furp(O(0,0,46,54),lambda u,v:0xFFF5F2F2 if abs(u)<.5 and v>-.4 else 0xFF9FA6BC,2200,10,63,k=3); M_P=furp(O(0,0,14,13),lambda u,v:0xFFFFB9C4,200,4,64,k=3)
def mouse(c,x,y,s=1,look=(0,0),op=1,happy=0,ears=0,hands=((-22,-62),(22,-62)),item=None,mouth='smile',wide=0,brow=0,hr=0,tail=0,blush=.5):
    c.save(); c.translate(x,y); c.scale(s,s); c.drawPath(curve(30,-14,90,-10,104,-50+8*sin(tail)),S(0xFFE79AAA,8)); 
    for m in(-1,1): M_P(c,m*24,-6,1.5)
    M_B(c,0,-46)
    if item: item(c)
    for m,h in zip((-1,1),hands): limb(c,m*34,-66,m*42,-52,h[0],h[1],0xFF9FA6BC,17); M_P(c,h[0],h[1])
    c.save(); c.translate(0,-124); c.rotate(hr)
    for m in(-1,1): c.save(); c.translate(m*54,-40+ears*18); c.scale(m,1); c.rotate(ears*35); M_E(c,0,0); M_I(c,2,4); c.restore()
    c.drawPath(curve(-44,40,0,66,44,40),S(0xFF9F2436,24)); c.drawPath(curve(-44,38,0,62,44,38),S(0xFFE8465A,17)); M_H(c,0,0)
    lx,ly=look[0]*4,look[1]*3
    for m in(-1,1):
        c.drawOval(oval(m*42,20,12,8),F(A(0xFFFF6F86,blush),5)); eye(c,m*26+lx,-4+ly,15+2*wide,18+3*wide,op,look,0xFF6A3A2A,0,happy,wide)
        if brow: c.drawPath(curve(m*40,-26,m*26,-36,m*12,-38-brow*4),S(0xFF4A4258,4))
    c.drawOval(oval(lx*1.5,16+ly,7,5.5),F(0xFFF0687E))
    if mouth=='o': c.drawOval(oval(lx,32,6,8),F(0xFF5A1626))
    elif isinstance(mouth,tuple): c.drawOval(oval(lx,31+3*mouth[1],7,2+9*mouth[1]),F(0xFF5A1626))
    elif isinstance(mouth,(int,float)): c.drawOval(oval(lx,29,6,2+5*abs(sin(mouth))),F(0xFF5A1626))
    elif mouth=='sad': c.drawPath(curve(-8,34,0,27,8,34),S(0xFF3A1822,3))
    else: c.drawPath(curve(-9,26,-4,32,0,26,4,32,9,26),S(0xFF3A1822,3))
    for m in(-1,1): c.drawLine(m*22,20,m*62,14,S(0x99FFFFFF,1.6)); c.drawLine(m*22,24,m*60,30,S(0x99FFFFFF,1.6))
    c.restore(); c.restore()
def _cookie(c,half=0):
    c.save()
    if half: 
        q=poly([(0,-80),(10,-46),(-8,-20),(8,8),(-6,34),(6,80),(-90,80),(-90,-80)]); c.clipPath(q,True)
    c.drawPath(O(0,0,60,58),rad(-18,-20,86,[0xFFF6C987,0xFFD9964C,0xFF93561F],[0,.55,1])); R=random.Random(4)
    for i in range(90): a=R.uniform(0,6.28); r=R.uniform(0,54); c.drawCircle(cos(a)*r,sin(a)*r,R.uniform(1,3),F(A(R.choice([0xFFFFE0A8,0xFF9A5A24]),.6)))
    for x,y,r in((-26,-22,11),(14,-32,10),(30,4,11),(-8,8,12),(-34,20,9),(10,34,10),(36,-22,7),(-6,-48,7)): c.drawPath(O(x,y,r,r*.9),F(0xFF4A2412)); c.drawOval(oval(x-r*.3,y-r*.35,r*.35,r*.22),F(0x88FFFFFF))
    c.restore()
COOK=Spr(-66,-66,66,66,3,_cookie); HALF=Spr(-66,-66,66,66,3,lambda c:_cookie(c,1))
DG=0xFFB98A62; DD=0xFF7A4E34
D_B=furp(O(0,0,270,120),lambda u,v:0xFFF3E4D0 if v>.45 else DG,7000,26,80); D_H=furp(O(0,0,120,92),lambda u,v:0xFFF3E4D0 if abs(u)<.16 or v>.35 else DG,4200,20,81); D_E=furp(O(0,0,40,82),lambda u,v:DD,1800,20,82,lambda u,v:(u*.3,1)); D_M=furp(O(0,0,62,42),lambda u,v:0xFFFFF4E6,1400,12,83); D_P=furp(O(0,0,56,30),lambda u,v:0xFFF3E4D0,1000,12,84)
def doghead(c,x,y,s=1,op=0,rot=0,ear=0,happy=0,look=(0,0),mouth=0):
    c.save(); c.translate(x,y); c.scale(s,s); c.rotate(rot); D_H(c,0,0)
    for m in(-1,1): c.save(); c.translate(m*104,-52); c.scale(m,1); c.rotate(-14-ear*50); D_E(c,0,64); c.restore()
    for m in(-1,1): eye(c,m*46,-14,20,24,op,look,0xFF7A4A2A,0,happy)
    if mouth: c.drawOval(oval(0,70,26,20*mouth+6),F(0xFF5A1626)); c.drawOval(oval(0,82,16,14*mouth),F(0xFFFF7D90))
    D_M(c,0,36); c.drawOval(oval(0,16,22,15),F(0xFF2A1420)); c.drawOval(oval(-6,11,7,4),F(0x88FFFFFF)); c.drawPath(curve(-26,46,-12,60,0,44,12,60,26,46),S(0xFF3A1822,5)); c.restore()
def dog(c,x,y,s,br,ear):
    c.save(); c.translate(x,y); c.scale(s,s); c.drawOval(oval(0,8,330,30),F(0x66100818,18)); D_B(c,40,-112-6*br,1,0,1+.05*br); D_P(c,-240,-22); D_P(c,-130,-20); doghead(c,-200,-92-5*br,1,0,-6,ear); c.restore()
