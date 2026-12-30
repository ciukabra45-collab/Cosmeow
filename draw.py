from plush import *
from chart import *
import sys,subprocess,os
HY=640; YH=1310; K=1.6; INK=0xFF12284A; CORAL=0xFFFF6B5E; AQUA=0xFF25D3C4; SUN=0xFFFFD23F; WHITE=0xFFFFFFFF; PINK=0xFFFF7FB0; LC=[CORAL,AQUA]
def pj(X,tau): s=1/(1+K*max(-.5,tau)); return W/2+X*s,HY+(YH-HY)*s,s
def fo(c,p,col,w=8): c.drawPath(p,S(INK,w*2)); c.drawPath(p,col if isinstance(col,skia.Paint) else F(col))
def surf(fn): s=skia.Surface(W,H); fn(s.getCanvas()); return s.makeImageSnapshot()
def pick(cs,hy,pt): return mix(mix(cs[0],cs[1],hy),cs[2],pt)
# ---------- things to tap: beach ball and rubber duck
def _ball(c):
    p=O(0,0,56,56); fo(c,p,WHITE,6); c.save(); c.clipPath(p,True)
    for i,q in enumerate((CORAL,WHITE,0xFF4FA8F5,WHITE,SUN,WHITE)):
        a0=i*pi/3-.5; pa=skia.Path(); pa.moveTo(-10,-14); pa.quadTo(cos(a0+.3)*40,sin(a0+.3)*40,cos(a0)*80,sin(a0)*80); pa.lineTo(cos(a0+pi/6)*95,sin(a0+pi/6)*95); pa.lineTo(cos(a0+pi/3)*80,sin(a0+pi/3)*80); pa.quadTo(cos(a0+pi/3+.3)*40,sin(a0+pi/3+.3)*40,-10,-14); c.drawPath(pa,F(q))
    c.drawPath(p,rad(-18,-22,84,[0x66FFFFFF,0x00FFFFFF,0x55203070],[0,.45,1])); c.restore(); c.drawCircle(-10,-14,9,F(INK)); c.drawCircle(-10,-14,6,F(WHITE)); c.drawPath(curve(-40,-8,-38,-32,-18,-42),S(0xCCFFFFFF,7))
def _duck(c):
    g=lambda x,y,r:rad(x-r*.3,y-r*.4,r*1.5,[0xFFFFF6A8,0xFFFFD52E,0xFFE89A12],[0,.5,1])
    b=skia.Path(); b.moveTo(-58,-8); b.quadTo(-64,-30,-44,-24); b.quadTo(-10,-10,30,-18); b.cubicTo(66,-10,62,46,8,48); b.cubicTo(-40,48,-56,24,-58,-8); b.close(); h=O(20,-42,36,34); fo(c,b,0,5); c.drawPath(h,S(INK,10)); c.drawPath(b,g(0,10,56)); c.drawPath(h,g(20,-42,36))
    fo(c,curve(46,-46,74,-50,78,-36,66,-24,46,-28),0xFFFF8A2E,4); c.drawCircle(30,-50,7.5,F(INK)); c.drawCircle(32,-53,2.8,F(WHITE)); c.drawPath(curve(-26,8,-4,32,20,10),S(0xFFD98A10,7)); c.drawOval(oval(12,-34,8,5),F(0x88FF6A5A)); c.drawPath(curve(-2,-54,4,-66,18,-68),S(0xCCFFFFFF,6))
BALL=Spr(-70,-70,70,70,3,_ball); DUCK=Spr(-74,-88,92,62,3,_duck)
def note(c,l,tau):
    x,y,s=pj((-195,195)[l],tau)
    if s<.09: return
    r=88*s; w=max(1.2,7*s); c.drawOval(oval(x,y+r*.35,r*1.15,r*.5),F(0x66001028)); fo(c,O(x,y+r*.18,r*1.1,r*.58),mix(LC[l],INK,.45),w); c.drawOval(oval(x,y,r*1.1,r*.58),F(LC[l])); c.drawOval(oval(x,y,r*.93,r*.47),F(0xFFF2FFFF)); (BALL if l==0 else DUCK)(c,x,y-r*.30,s*.98)
def link(c,tau):   # rope with floats = both paws
    x,y,s=pj(-195,tau)
    if s<.09: return
    c.drawLine(x,y+6*s,1080-x,y+6*s,S(INK,24*s)); c.drawLine(x,y+6*s,1080-x,y+6*s,S(0xFFFFF0C8,13*s))
    for i in range(1,6): xx=x+(1080-2*x)*i/6; fo(c,O(xx,y+4*s,19*s,14*s),[CORAL,WHITE][i%2],max(1,4*s))
def ring(c,l,b,held):
    x=540+(-195,195)[l]; col=LC[l]; pu=.5+.5*cos(2*pi*b); c.drawOval(oval(x,YH,114,61),F(0xCC0A2444))
    c.drawOval(oval(x,YH+14,34,17),F(A(col,.6))); [c.drawOval(oval(x+a,YH+q,13,9),F(A(col,.6))) for a,q in((-44,-4),(-17,-20),(17,-20),(44,-4))]
    c.drawOval(oval(x,YH,114,61),S(A(col,.4),20 if held else 12+6*pu)); c.drawOval(oval(x,YH,114,61),S(INK,16)); c.drawOval(oval(x,YH,114,61),S(mix(col,WHITE,.25),9))
    if held: c.drawOval(oval(x,YH,150,84),rad(x,YH,150,[A(WHITE,.8),A(col,.45),A(col,0)],[0,.4,1]))
CRS=Spr(-64,-48,64,46,3,lambda c:(fo(c,O(0,0,54,36),rad(-16,-14,72,[0xFFFFB09A,0xFFF2503C,0xFFA8242C],[0,.5,1]),6),c.drawOval(oval(-18,-18,18,7),F(0x88FFFFFF)),[c.drawCircle(a,q,3.5,F(0x66801820)) for a,q in((-30,2),(-24,12),(30,2),(24,12))]))
def crab(c,x,y,s,b,mv=0,wow=0):
    c.save(); c.translate(x,y); c.scale(s,s); c.rotate(cl(mv,-1,1)*9)
    for m in(-1,1):
        for i in range(3): q=6*sin(b*pi*8+i*2+m); p=curve(m*40,8+i*7,m*(66+i*2),-2+i*10+q,m*(74-i*6),20+i*11+q*.4); c.drawPath(p,S(INK,15)); c.drawPath(p,S(0xFFE0483A,8))
        up=-52-12*sin(b*pi*2+m)-14*wow; p=curve(m*44,-8,m*72,-14,m*70,up+14); c.drawPath(p,S(INK,19)); c.drawPath(p,S(0xFFF2503C,11)); c.save(); c.translate(m*70,up); c.scale(m,1); c.rotate(-14); cw=skia.Path(); cw.moveTo(0,22); cw.cubicTo(-34,10,-30,-34,-6,-38); cw.lineTo(0,-12); cw.lineTo(16,-34); cw.cubicTo(36,-18,28,18,0,22); cw.close(); fo(c,cw,rad(-8,-12,46,[0xFFFFA48E,0xFFF2503C,0xFFC2332E],[0,.5,1]),5); c.restore()
        c.drawLine(m*17,-26,m*18,-48,S(INK,13)); c.drawLine(m*17,-26,m*18,-48,S(0xFFF2503C,7))
    CRS(c,0,0)
    for m in(-1,1): c.drawCircle(m*19,-54,19,F(INK)); c.drawCircle(m*19,-54,15,F(WHITE)); c.drawCircle(m*19+cl(mv,-1,1)*5,-53,8.5-wow,F(INK)); c.drawCircle(m*19+cl(mv,-1,1)*5-3,-57,3,F(WHITE)); c.drawOval(oval(m*33,2,8,5),F(0x99FFC0B0))
    if wow: c.drawOval(oval(0,8,9,11),F(0xFF6A101C))
    else: c.drawPath(curve(-12,4,0,16,12,4),S(0xFF6A101C,5))
    c.restore()
POP=[CORAL,SUN,AQUA,PINK]
def trail(c,e,b):
    st,l,d,kd=e; r0=max(0,b-st); pts=[]
    if (st+d-b)<=0 or (st-b)*B>5: return
    for i in range(61): r=r0+(d-r0)*i/60; X=crab_x(r,l) if kd=='crab' else (-195,195)[l]; x,y,s=pj(X,(st+r-b)*B); pts.append((x,y,s,r))
    band=lambda w,P=pts:poly([(x-w*s,y) for x,y,s,_ in P]+[(x+w*s,y) for x,y,s,_ in P[::-1]])
    if kd=='crab':    # wet sandy track with little footprints
        c.drawPath(band(58),F(0x44FFFFFF)); c.drawPath(band(44),F(INK)); c.drawPath(band(36),F(0xFFFFDD9A)); c.drawPath(band(10),F(0xFFF2B765))
        for j in range(int(d*8)):
            q=(j+.5)/8
            if r0<q<d: x,y,s=pj(crab_x(q,l),(st+q-b)*B); [c.drawOval(oval(x+m*23*s,y+(3 if m>0 else -3)*s,5*s,3.4*s),F(0xFFC98440)) for m in(-1,1)]
        x,y,s,_=pts[0]
        if s>.09:
            if r0>0: c.drawOval(oval(x,y,150*s,80*s),rad(x,y,150*s,[0xDDFFFFFF,0x88FF9A80,0x00FF9A80],[0,.4,1]))
            dx=crab_x(r0+.12,l)-crab_x(r0,l); crab(c,x,y-44*s-abs(sin(b*pi*4))*8*s,s*1.12,b,dx/16,1 if r0>0 else 0)
        return
    c.drawPath(band(56),F(0x33FFFFFF)); c.drawPath(band(46),F(INK)); q=math.floor(r0*4)/4   # ice pop, shrinking under the paw
    while q<d-.001:
        a,z=max(q,r0),min(q+.25,d); P=[(*pj((-195,195)[l],(st+r-b)*B),0) for r in(a,z)]; c.drawPath(band(38,P),F(POP[int(round(q*4))//2%4])); q+=.25
    c.drawPath(poly([(x-26*s,y) for x,y,s,_ in pts]+[(x-14*s,y) for x,y,s,_ in pts[::-1]]),F(0x77FFFFFF))
    x,y,s,_=pts[-1]; x2,y2,s2=pj((-195,195)[l],(st+d+.42-b)*B); c.drawLine(x,y,x2,y2,S(INK,32*s)); c.drawLine(x,y,x2,y2,S(0xFFF3CF95,19*s)); fo(c,O(x,y,38*s,16*s),POP[int(round(d*4-1))//2%4],max(1,7*s))
    if r0>0:
        x,y,s,_=pts[0]; R=random.Random(int(b*12)); c.drawCircle(x,y-10,84,rad(x,y-10,84,[0xEEFFFFFF,0x99FFF0C0,0x00FFF0C0],[.1,.4,1]))
        for i in range(16): a=R.uniform(pi,2*pi); r=R.uniform(60,190); c.drawOval(oval(x+cos(a)*r,y+sin(a)*r*.8,R.uniform(4,11),R.uniform(6,14)),F(POP[i%4]))
    else: note(c,l,(st-b)*B)
# ---------- puppy paws with floaties (seen from above)
CR,BR=0xFFFFF6E6,0xFF8A5A3C
def spots(L): return lambda u,v: BR if any(((u-a)/r)**2+((v-q)/z)**2<1 for a,q,r,z in L) else CR
PW=[furp(O(0,0,104,116),spots(s),5200,16,301+i) for i,s in enumerate(([(-.5,.0,.42,.42),(.6,.6,.34,.3)],[(.35,.25,.5,.4),(-.7,-.1,.25,.3)]))]
TOE=[furp(O(0,0,39,46),lambda u,v,q=q:q,1300,12,305+i,lambda u,v:(u*.5,-1)) for i,q in enumerate((CR,BR))]
_l=poly([(-80,0),(80,0),(98,420),(-98,420)]); LEG=[furp(_l,spots(s),7000,20,310+i,lambda u,v:(u*.3,1),k=1.6) for i,s in enumerate(([(.4,-.2,.45,.2),(-.6,.5,.4,.2)],[(-.45,-.25,.4,.2),(.5,.35,.42,.2)]))]
def _float(c,q):
    p=RR(-118,-46,118,46,46); fo(c,p,lin(0,-46,0,46,[mix(q,WHITE,.55),q,mix(q,INK,.35)]),8); c.save(); c.clipPath(p,True)
    for i in range(-2,3): star(c,i*50,4,19,WHITE)
    c.restore(); c.drawPath(curve(-92,-26,0,-36,80,-28),S(0xBBFFFFFF,9)); fo(c,RR(84,-62,104,-40,6),mix(q,WHITE,.4),4)
FLO=[Spr(-132,-72,132,60,2,lambda c,q=q:_float(c,q)) for q in(0xFFFF8A3C,0xFF3FA9F5)]
def paw(c,l,b):
    lift=0;st=0;held=0;x0=x=(-195,195)[l]
    for e in EV:
        if e[1]!=l: continue
        d=e[0]-b
        if 0<d<.42: lift=max(lift,sin(pi*cl(1-d/.42)*.72))
        if -e[2]-.45<d<=0:
            u=cl((-d-e[2])/.45)
            if -d<=e[2] and e[2]>0: st=1;held=1
            else: st=max(st,1-u**.7)
            if e[3]=='crab': x=crab_x(min(-d,e[2]),l)*(1-u)+x*u
    if b>END+3: lift=max(lift,abs(sin(pi*b))*.7)
    y=1560-46*lift-92*st; sc=1+.13*lift-.04*st; X=540+x; m=(-1,1)[l]; c.drawOval(oval(X,y+20+60*lift,130-20*lift,110),F(0x55001028,16)); c.drawOval(oval(X,y-40+70*lift,110,60),F(0x44001028,12))
    c.save(); c.translate(X,y); c.rotate(m*-3+(x0-x)*.03); c.scale(sc*(1+.07*st),sc*(1-.03*st)); LEG[l](c,0,70)
    for i,(a,q) in enumerate(((-76,-72),(-28,-104),(28,-104),(76,-72))):
        sp=1+.16*st; r=(-20,-6,6,20)[i]; c.save(); c.translate(a*sp,q*sp-40); c.rotate(r); c.drawPath(curve(-9,12,-7,-12,0,-14,7,-12,9,12),F(0xFF5A4038)); c.restore()
        TOE[1 if i==(1,2)[l] else 0](c,a*sp,q*sp+(4*sin(b*pi*2+i)*(1-st)),1.04,r)
    PW[l](c,0,0,1)
    for a in(-50,0,50): c.drawPath(curve(a,-112,a*.96,-92,a*.9,-74),S(0x55704028,7,2))
    FLO[l](c,0,150,1,2*sin(b*pi),1+.05*st); c.restore()
    return held
# ---------- world
def sky(c,k):
    c.drawRect(skia.Rect.MakeWH(W,HY+4),lin(0,0,0,HY,[[0xFF1E9BE8,0xFF74D3F7,0xFFE4F8F0],[0xFF0B0F45,0xFF1D3E9A,0xFF2CB9C9],[0xFF6A3BB0,0xFFFF7A8C,0xFFFFD98A]][k],[0,.6,1]))
def ground(c,k):
    c.drawRect(skia.Rect.MakeLTRB(0,HY,W,H),lin(0,HY+60,0,H,[[0xFFFFF3C9,0xFFFBDD9A,0xFFE9B56E],[0xFF5C63B8,0xFF3F4397,0xFF2A2A6C],[0xFFFFE0B0,0xFFFFBE94,0xFFD98A8E]][k],[0,.4,1]))
def island(c,x,w,h,k,flip=1):
    y=HY+6; g=[0xFF3FBF86,0xFF1E5E8E,0xFFB0588E][k]; sd=[0xFFFFE9B0,0xFF4A78B8,0xFFFFC08E][k]
    c.drawOval(oval(x,y,w*1.12,22),F(sd)); p=curve(x-w,y,x-w*.6,y-h,x-w*.1,y-h*.8,x+w*.3,y-h*1.3,x+w*.62,y-h*.5,x+w*.9,y-h*.3,x+w,y); c.drawPath(p,lin(0,y-h,0,y,[mix(g,WHITE,.28),g]))
    for dx,hh,t in((-.45,1.5,-1),(.12,1.9,1),(.55,1.25,1)):
        X=x+dx*w; Y=y-h*.45; tx=X+t*h*.28; ty=Y-h*hh*.75; tr=curve(X,Y,X+t*4,ty+40,tx,ty); c.drawPath(tr,S([0xFF8A5A34,0xFF16325E,0xFF6A2F5E][k],9)); lf=[0xFF1F9A5E,0xFF123F70,0xFF7E2F72][k]
        for a in(-2.9,-2.3,-1.4,-.7,-.15): c.drawPath(curve(tx,ty,tx+cos(a)*34,ty+sin(a)*34-8,tx+cos(a)*56,ty+sin(a)*30+20,tx+cos(a)*32,ty+sin(a)*22+2,tx,ty),F(lf))
def skyline(c,k): island(c,62,150,78,k); island(c,1010,160,88,k)
BG=[[surf(lambda c:f(c,k)) for k in(0,1,2)] for f in(sky,ground,skyline)]
def bg(c,i,hy,pt):
    c.drawImage(BG[i][0],0,0)
    for a,k in((hy,1),(pt,2)):
        if a>0: c.drawImage(BG[i][k],0,0,skia.SamplingOptions(),skia.Paint(Alphaf=a))
def sea(c,b,hy,pt,front):   # the whale swims between the back and front water
    n=(0,1) if not front else (2,3)
    for i in n:
        y=HY-46+i*30; p=skia.Path(); p.moveTo(-20,HY+90); p.lineTo(-20,y); 
        for x in range(-20,1121,20): p.lineTo(x,y+7*sin(x*.022+b*pi*.5*(1 if i%2 else -1)+i*2))
        p.lineTo(1100,HY+90); p.close(); q=pick([[0xFF1FA6D8,0xFF1B4FA8,0xFFC05A98],[0xFF2CBBDD,0xFF2068BC,0xFFD96E98],[0xFF46CFE2,0xFF2788CC,0xFFEE8A94],[0xFF7FE4E6,0xFF38B8D8,0xFFFFB09A]][i],hy,pt); c.drawPath(p,F(q)); c.drawPath(p,S(A(WHITE,.35+.12*i),5))
    if front:
        p=skia.Path(); p.moveTo(-20,HY+60)
        for x in range(-20,1121,20): p.lineTo(x,HY+76+9*sin(x*.017+b*pi*.5)+6*sin(b*pi*.5))
        c.drawPath(p,S(pick([0xEEFFFFFF,0xFF7FF6E8,0xFFFFF0E0],hy,pt),16))
def fountain(c,b,k,seed=0):
    if k<=0: return
    top=HY-300-330*k; R=random.Random(9); c.drawPath(poly([(522,HY-262),(530,top+60),(550,top+60),(558,HY-262)]),F(0xCCE8FCFF))
    for i in range(90):
        u=(R.random()+b*.42)%1; sp=R.uniform(-1,1); x=540+sp*430*k*u**.9; y=HY-262-(4*u*(1-u*.93))*(330*k+R.uniform(-40,50)); r=R.uniform(6,17)*(1-.35*u)
        if y<HY: c.drawOval(oval(x,y,r*.8,r),F([0xEEFFFFFF,0xDDB8F4FF,0xDD7FE0FF][i%3]))
    for m in(-1,1): p=curve(540,top+90,540+m*60,top-30,540+m*150*k,top+60,540+m*200*k,top+130,540+m*215*k,top+240); c.drawPath(p,S(0x99DDF9FF,30)); c.drawPath(p,S(0xDDFFFFFF,11))
WH=[0xFF3C7FD0,0xFF3A6AD6,0xFF5A74D0]
def whalef(c,b,hy,pt):
    pf=puff(b); bo=abs(sin(pi*b)); fk=max(hy*.42,1.0*ss(b,MID,MID+.5) if b<END+1 else .75); small=.10+.05*bo if fk<.1 and b<CD else 0; fountain(c,b,max(fk,0))
    if small:
        for m in(-1,1): c.drawPath(curve(540,HY-258,540+m*6,HY-258-330*small,540+m*40,HY-258-240*small),S(0xEEFFFFFF,10))
    c.save(); c.translate(540,HY+30); sq=.02*(1-bo); c.scale((1+sq)*(1+.20*pf),(1-sq)*(1+.05*pf)); q=pick(WH,hy,pt); q=mix(q,0xFFFF7F9A,.45*pf)
    for m in(-1,1): c.save(); c.translate(m*226,-26); c.rotate(m*(18*sin(pi*b)-20*pt*bo)); fo(c,curve(0,-30,m*92,-44,m*116,22,m*60,34,0,24),mix(q,INK,.12),7); c.restore()
    p=skia.Path(); p.moveTo(-262,40); p.cubicTo(-280,-190,-170,-296,0,-296); p.cubicTo(170,-296,280,-190,262,40); p.close(); fo(c,p,rad(-80,-220,420,[mix(q,WHITE,.45),q,mix(q,INK,.4)],[0,.5,1]),9)
    c.save(); c.clipPath(p,True); w=6*pf; c.drawPath(curve(-300,60,-250,-78,0,-74-w,250,-78,300,60),F(0xFFF2FBFF)); [c.drawPath(curve(x,60,x*.94,10,x*.8,-52),S(0x5588B8DC,6)) for x in(-210,-140,-70,0,70,140,210)]
    [c.drawCircle(x,y,r,F(0x33FFFFFF)) for x,y,r in((-150,-206,13),(-120,-232,8),(150,-214,12),(178,-180,8))]; c.restore()
    c.drawOval(oval(0,-290,30,9),F(INK)); bl=b%8>7.75
    for m in(-1,1):
        if pt>.5 or CD<=b<MID and pf>.8: c.drawPath(curve(m*128-30,-122,m*128,-164,m*128+30,-122),S(INK,12))
        else: eye(c,m*128,-140,28,33,.05 if bl else 1,(0,.5),0xFF2A7FC0,q)
        c.drawOval(oval(m*(178+14*pf),-88,34+22*pf,20+16*pf),F(A(0xFFFF7F9A,.75)))
    if CD<=b<MID: c.drawOval(oval(0,-92,13,11),F(INK))
    elif pt>.5 or hy>.5: u=.6+.4*bo; o=curve(-62,-106,0,-90,62,-106,52,-106+66*u,0,-104+72*u,-52,-106+66*u,-62,-106); fo(c,o,0xFF7A1F3E,5); c.drawOval(oval(0,-104+52*u,26,12*u),F(0xFFFF8AA0))
    else: c.drawPath(curve(-64,-104,0,-62,64,-104),S(INK,11))
    c.restore()
# roadside
def _castle(c):
    q=lambda x0,x1:lin(x0,0,x1,0,[0xFFFFE3A4,0xFFF0B968,0xFFC98440])
    for l,t,r in((-62,-64,-22),(22,-64,62),(-34,-92,34)):
        p=poly([(l,0),(l,t),(l,t-14),(l+(r-l)*.25,t-14),(l+(r-l)*.25,t),(l+(r-l)*.4,t),(l+(r-l)*.4,t-14),(l+(r-l)*.6,t-14),(l+(r-l)*.6,t),(l+(r-l)*.75,t),(l+(r-l)*.75,t-14),(r,t-14),(r,0)]); fo(c,p,q(l,r),4)
    c.drawPath(curve(-14,0,-14,-36,0,-38,14,-36,14,0),F(0xFF8A5428)); c.drawLine(0,-106,0,-150,S(INK,6)); fo(c,poly([(2,-150),(38,-138),(2,-126)]),CORAL,3)
def _parasol(c):
    c.drawLine(0,0,0,-150,S(INK,13)); c.drawLine(0,0,0,-150,S(WHITE,6)); p=curve(-100,-110,-80,-206,0,-206,80,-206,100,-110); fo(c,p,WHITE,5); c.save(); c.clipPath(p,True); [c.drawPath(curve(0,-210,a,-180,a,-100,(a+z)/2,-96,z,-100,z,-180,0,-210),F(CORAL)) for a,z in((-105,-62),(-22,22),(62,105))]; c.restore()
def _palm(c):
    t=curve(0,0,-6,-120,34,-210); c.drawPath(t,S(INK,34)); c.drawPath(t,S(0xFFB07A48,22)); [c.drawLine(-9+i*i*.55,-24-i*24,13+i*i*.6,-28-i*24,S(0x66603818,4)) for i in range(7)]
    for a,q in((-3.0,0xFF1F9A5E),(-.1,0xFF1F9A5E),(-2.4,0xFF35B870),(-.75,0xFF35B870),(-1.6,0xFF4FD084)): X,Y=34,-210; fo(c,curve(X,Y,X+cos(a)*70,Y+sin(a)*76-22,X+cos(a)*122,Y+sin(a)*70+44,X+cos(a)*66,Y+sin(a)*44+8,X,Y),q,4)
    [fo(c,O(34+m*13,-196,12,12),0xFF7A4A2A,3) for m in(-1,1)]
def _shell(c):
    p=curve(-10,0,-60,-30,-44,-58,0,-96,44,-58,60,-30,10,0); fo(c,p,rad(-10,-50,70,[0xFFFFE4EC,0xFFFF9DBE,0xFFD9608E]),4); [c.drawLine(0,-4,x,-66+abs(x)*.5,S(0x88B84070,4)) for x in(-32,-16,0,16,32)]
CAS=Spr(-76,-160,76,14,2,_castle); PAR=Spr(-116,-220,116,14,2,_parasol); PAL=Spr(-110,-310,180,24,2,_palm); SHE=Spr(-66,-100,66,12,2,_shell)
R=random.Random(12)
OBJ=[(sg*(640+R.random()**1.3*2200),R.uniform(0,8),R.choice(['dune','dune','palm','palm','castle','parasol','shell','shell','duck','ball','paws']),R.uniform(.8,1.3)) for sg in(-1,1) for _ in range(30)]
FL=[(R.uniform(0,W),R.uniform(0,1500),R.uniform(50,150),R.uniform(4,13),R.randrange(5)) for _ in range(70)]
RAIN=[(R.uniform(0,W),R.uniform(0,1900),R.uniform(260,460),R.uniform(.35,.75),R.randrange(6)) for _ in range(34)]
def gobj(c,t,hy):
    L=[((z-t)%8-.42,X,kd,sz) for X,z,kd,sz in OBJ]; L.sort(reverse=True)
    for tau,X,kd,sz in L:
        x,y,s=pj(X,tau); r=sz*s; a=cl((8-.42-tau)*2)
        if not -300<x<W+300 or s<.09: continue
        dk=mix(0xFFE2AE66,0xFF2E3080,hy)
        if kd=='dune': c.drawOval(oval(x,y,150*r,30*r),F(A(dk,.5))); c.drawOval(oval(x-8*r,y-5*r,140*r,26*r),F(mix(0xFFFFF0C0,0xFF6E78CC,hy)))
        elif kd=='paws': [(c.drawOval(oval(x+p*r,y+q*r,17*r,9*r),F(dk)),[c.drawOval(oval(x+p*r+m*14*r,y+q*r-(12 if m else 15)*r,6*r,4.5*r),F(dk)) for m in(-1,0,1)]) for p,q in((-40,18),(10,-8),(60,-34))]
        else: c.drawOval(oval(x,y,74*r,16*r),F(0x44302050)); {'palm':PAL,'castle':CAS,'parasol':PAR,'shell':SHE}.get(kd,lambda c,x,y,k,rot=0:(BALL if kd=='ball' else DUCK)(c,x,y-46*k,k,12*sin(t*3)))(c,x,y,r*1.15*(1 if kd!='palm' or X<0 else -1) if kd=='palm' else r*1.1,*(() if kd!='palm' else (0,r*1.15)),**({'a':a} if kd in('palm','castle','parasol','shell') else {}))
def track(c,b,hy,pt):   # wooden pier
    y1=H; k=(y1-HY)/(YH-HY); hw=430; c.drawPath(poly([(540,HY),(540-(hw+34)*k,y1),(540+(hw+34)*k,y1)]),F(INK)); T=poly([(540,HY),(540-hw*k,y1),(540+hw*k,y1)]); w0,w1=pick([0xFFD9A066,0xFF43529E,0xFFC97F78],hy,pt),pick([0xFFC98C54,0xFF38468E,0xFFB86E70],hy,pt); c.drawPath(T,F(w0)); c.save(); c.clipPath(T,True)
    for i in range(-3,60):
        a=(i/4-(b%.5))*B
        if a<-.5 or a>7.6: continue
        _,ya,sa=pj(0,a); _,yb,sb=pj(0,a+B/4)
        if i%2: c.drawRect(skia.Rect.MakeLTRB(540-hw*sa,yb,540+hw*sa,ya),F(w1))
        c.drawLine(540-hw*sa,ya,540+hw*sa,ya,S(A(INK,.45*cl(sa*3)),max(.6,5*sa)))
    for m,cc in((-1,CORAL),(1,AQUA)): c.drawPath(poly([(540,HY),(540+m*85*k,y1),(540+m*305*k,y1)]),lin(0,HY,0,H,[A(cc,.75),A(cc,.42)])); [c.drawLine(540,HY,540+m*q*k,y1,S(0x99FFFFFF,4)) for q in(85,305)]
    c.restore()
    for i in range(-2,34):   # rope posts
        a=(i/2-(b%1))*B
        if a<-.48 or a>8: continue
        x,y,s=pj(hw+18,a); x2,y2,s2=pj(hw+18,a+B/2)
        for m in(-1,1):
            q=lambda x:540+m*(x-540); p=curve(q(x),y-40*s,(q(x)+q(x2))/2,(y+y2)/2-14*(s+s2)/2,q(x2),y2-40*s2); c.drawPath(p,S(INK,13*s)); c.drawPath(p,S(0xFFFFF0C8,7*s))
    for i in range(33,-3,-1):
        a=(i/2-(b%1))*B
        if a<-.48 or a>8: continue
        x,y,s=pj(hw+18,a); cc=pick([WHITE,0xFF8FF6E8,WHITE],hy,pt) if i%2 else CORAL
        for m in(-1,1): X=540+m*(x-540); fo(c,RR(X-13*s,y-50*s,X+13*s,y+8*s,8*s),cc,max(.8,5*s)); 
    fr=b-math.floor(b)
    for i in range(-1,14): tau=(i+1-fr)*B; n=math.floor(b)+i+1; x,y,s=pj(hw,tau); st=n%4==0; c.drawLine(1080-x,y,x,y,S(A(WHITE,(.8 if st else .3)*cl(1.3-tau*.2)),(8 if st else 4)*min(s,1.6)))
# ---------- dancers: penguin and bear
PN=0xFF35477E; BE=0xFFB9794A; BL=0xFFF3D6AE
_b=skia.Path(); _b.moveTo(0,-176); _b.cubicTo(96,-176,118,-90,126,20); _b.cubicTo(136,130,80,168,0,168); _b.cubicTo(-80,168,-136,130,-126,20); _b.cubicTo(-118,-90,-96,-176,0,-176); _b.close()
P_B=furp(_b,lambda u,v:WHITE if (u/.68)**2+((v-.38)/.56)**2<1 or any(((u-m*.34)/.36)**2+((v+.42)/.24)**2<1 for m in(-1,1)) else PN,8500,18,401); P_W=furp(O(0,0,32,92),lambda u,v:PN,1500,16,402,lambda u,v:(u*.4,1)); P_F=furp(O(0,0,42,22),lambda u,v:0xFFFFA23A,600,8,403)
B_H=furp(O(0,0,134,112),lambda u,v:BE,5600,20,411); B_E=furp(O(0,0,42,42),lambda u,v:BL if u*u+(v-.15)**2<.32 else BE,1300,13,412); B_M=furp(O(0,0,58,42),lambda u,v:BL,1300,11,413); B_B=furp(O(0,0,104,100),lambda u,v:BL if (u/.6)**2+((v-.1)/.75)**2<1 else BE,4200,18,414); B_P=furp(O(0,0,34,32),lambda u,v:BE,700,13,415); B_F=furp(O(0,0,44,30),lambda u,v:BE,800,13,416)
def _tube(c):
    p=skia.Path(); p.addOval(oval(0,0,150,52)); fo(c,p,SUN,7); c.save(); c.clipPath(p,True); [c.drawPath(poly([(x-22,-60),(x+22,-60),(x*1.25+26,60),(x*1.25-26,60)]),F(CORAL)) for x in(-116,-40,40,116)]; c.drawPath(p,lin(0,-52,0,52,[0x66FFFFFF,0x00FFFFFF,0x66302050],[0,.45,1])); c.restore(); c.drawPath(curve(-108,-24,0,-46,96,-28),S(0xBBFFFFFF,8))
TUBE=Spr(-166,-66,166,66,2,_tube)
def shades(c,y,w,s=1):
    c.drawLine(-w*2,y-8*s,w*2,y-8*s,S(INK,12*s))
    for m in(-1,1): p=RR(m*w-w*.86,y-26*s,m*w+w*.86,y+26*s,18*s); fo(c,p,lin(0,y-26*s,0,y+26*s,[0xFFFF7FB0,0xFFFFD23F]),6*s); c.drawLine(m*w-w*.4,y+12*s,m*w+w*.1,y-14*s,S(0xAAFFFFFF,8*s))
def dancer(c,who,b,hy,pt):
    bo=abs(sin(pi*b)); sw=sin(pi*b); x=(126,952)[who]; up=int(b//4)%2 or hy>.5 or pt>.5; bl=b%8>7.75; ho=max(hy,pt); c.drawOval(oval(x,990,105-18*bo,20),F(0x55402848)); c.save(); c.translate(x,985-28*bo); c.rotate(8*sw*(1 if who else -1)); c.scale(1+.04*(1-bo),.96+.06*bo)
    if who==0:
        for m in(-1,1): P_F(c,m*42,-8-max(0,m*sw)*16)
        c.translate(0,-152); c.scale(.86,.86)
        for m in(-1,1): c.save(); c.translate(m*112,-40); c.scale(m,1); c.rotate(-24-(86+22*sw if up else 26*bo)); P_W(c,0,72); c.restore()
        P_B(c,0,0)
        for m in(-1,1): eye(c,m*44,-96,21,25,.05 if bl else 1,(.4,.2),0xFF3A78C8,PN); c.drawOval(oval(m*76,-56,17,11),F(0x99FF7F9A,4))
        k=bo*.7; c.drawPath(curve(-22,-56+14*k,0,-28+34*k,22,-56+14*k),F(0xFFE0802A)); c.drawPath(curve(-30,-60,0,-86,30,-60,14,-40,0,-36,-14,-40,-30,-60),lin(0,-84,0,-36,[0xFFFFD25C,0xFFFF9A2E]))
        for q,z in((INK,34),(0xFFFF6B5E,22)): c.drawPath(curve(-104,-12,0,34,104,-12),S(q,z))
        if ho>0: shades(c,-98-90*(1-back(ho)),46)
    else:
        for m in(-1,1): B_F(c,m*44,-16-max(0,m*sw)*16)
        B_B(c,0,-104,.96); TUBE(c,0,-86,.84,5*sw)
        for m in(-1,1): u=1 if up else .4+.5*m*sw; hx,hh=m*(100+8*bo),-120-92*u-14*sw*m; limb(c,m*66,-150,m*104,-136,hx,hh,BE,32); B_P(c,hx,hh)
        c.save(); c.translate(0,-246); c.rotate(5*sw); c.scale(.86,.86)
        for m in(-1,1): B_E(c,m*98,-84)
        B_H(c,0,0); [eye(c,m*52,-14,22,26,.05 if bl else 1,(-.4,.2),0xFF7A4A2A,BE) for m in(-1,1)]; [c.drawOval(oval(m*88,26,20,13),F(0x99FF7F8A,5)) for m in(-1,1)]; B_M(c,0,42); c.drawOval(oval(0,22,20,14),F(0xFF3A2018)); c.drawOval(oval(-6,17,7,4),F(0x99FFFFFF))
        if bo>.4: c.drawOval(oval(0,58,17,15*bo),F(0xFF6A1A2A)); c.drawOval(oval(0,65,10,7*bo),F(0xFFFF8A9A))
        else: c.drawPath(curve(-22,48,-10,60,0,48,10,60,22,48),S(0xFF3A2018,5))
        if ho>0: shades(c,-14-100*(1-back(ho)),54,1.1)
        c.restore()
    c.restore()
def fx(c,b):
    for i,(st,l,d,kd) in enumerate(EV):
        for q in sorted({st,st+d}):
            u=(b-q)*B/.5
            if not 0<=u<1: continue
            x=540+(crab_x(q-st,l) if kd=='crab' else (-195,195)[l]); col=LC[l]; e=1-(1-u)**3; c.drawOval(oval(x,YH,114+140*e,61+78*e),S(A(WHITE,1-u),20*(1-u)+2)); c.drawOval(oval(x,YH,114+66*e,61+36*e),S(A(col,1-u),14*(1-u)+1)); Q=random.Random(i)
            for k in range(16):    # water splash
                an=Q.uniform(pi*1.08,pi*1.92); v=Q.uniform(140,360); px,py=x+cos(an)*v*e,YH+sin(an)*v*e+300*u*u; r=Q.uniform(9,20)*(1-u*.6); a=1.5*(1-u)
                if k%5==0: star(c,px,py,r*1.3,A(SUN,a),u*5+k)
                else: p=skia.Path(); p.moveTo(px-cos(an)*r*1.5,py-sin(an)*r*1.5-r); p.quadTo(px+r,py,px,py+r); p.quadTo(px-r,py,px-cos(an)*r*1.5,py-sin(an)*r*1.5-r); c.drawPath(p,S(A(0xFF1C7FC0,a*.6),4)); c.drawPath(p,F(A([WHITE,0xFF8FE8FF,0xFF4FC8F5][k%3],a)))
            if u<.16: c.drawOval(oval(x,YH,114,61),F(A(WHITE,.7*(1-u/.16))))
CALL=[(8,3.6,"USE YOUR PAWS!","hands or feet, on the beat"),(16,3.6,"SPLISH SPLASH!",0),(24,3.6,"SURF STEPS!",0),(32,3.6,"HOLD THE ICE POP!","keep your paw down"),(40,3.4,"PADDLE PADDLE!",0),(48,2.8,"TWO ICE POPS!",0),
(56,3.7,"CHASE THE CRAB!","slide your paw after him"),(72,3.6,"GLOWING SEA!",0),(76,3.4,"FEEL THE WAVES!",0),(80,3.7,"CRAB + TAP!","one paw slides, one paw taps"),(88,3.4,"DOGGY PADDLE!",0),(92,3.9,"PUFF UP THE WHALE!",0),(100,3.6,"KER-SPLASH!",0),(104,3.6,"FASTER PAWS!",0),(108,3.4,"DON'T STOP!",0),(112,3.6,"LAST TAPS!",0)]
LOGO=[("PAW",SUN),("SPLASH",0xFF7FE8FF)]
def logo(c,x,y,size,a=1):
    f=skia.Font(TF,size); w=f.measureText("PAWSPLASH"); x0=x-w/2
    for dy in(size*.06,0): c.drawString("PAWSPLASH",x0,y+dy,f,S(A(INK,a),size*.24))
    for s,q in LOGO: c.drawString(s,x0,y,f,F(A(q,a))); x0+=f.measureText(s)
def hud(c,b,hy):
    e0=END+1; end=b>=e0
    if b<8 or end:
        u=b+1.2 if b<8 else b-e0; k=back(u*1.4)*(1+.025*abs(cos(pi*b))); a=1-cl((b-7.4)/.6) if b<8 else 1; c.save(); c.translate(540,250); c.rotate(-3+1.5*sin(b*pi/2)); c.scale(k,k); logo(c,0,50,146,a); c.restore()
        if end:
            if b>e0+.7: k=back((b-e0-.7)*1.6); c.save(); c.translate(540,390); c.scale(k,k); text(c,"TEAM PENGUIN OR TEAM BEAR?",0,0,84,WHITE,maxw=960); c.restore()
            if b>e0+1.5: text(c,f"max is {combo(999)[0]} - comment your combo",540,470,58,SUN,cl(b-e0-1.5))
        else: text(c,"PAWS UP!",540,410,100,WHITE,a)
    else:
        logo(c,540,178,64,cl(b-8)); n,la=combo(b)
        if n>1: k=1+.22*max(0,1-(b-la)*2.5); c.save(); c.translate(540,238); c.scale(k,k); text(c,f"COMBO {n}",0,10,54,WHITE); c.restore()
    big=None
    if 4<=b<8: i=int(b-4); big=(["3","2","1","WOOF!"][i],b-4-i,i)
    if CD<=b<MID: i=int(b-CD); big=(str(8-i),b-CD-i,i)
    if big:
        s,u,i=big; k=back(u*3)*(1-.12*u); y=830 if b<8 else 800; c.save(); c.translate(540,y); c.scale(k,k); q=[SUN,AQUA,0xFF4FA8F5,0xFFFF6F9A][i%4]; star(c,0,6,214,INK,b*.3,.72); star(c,0,0,196,q,b*.3,.72); c.drawCircle(0,0,122,F(INK)); text(c,s,0,(60 if len(s)<3 else 26),(160 if len(s)<2 else 130 if len(s)<3 else 80),WHITE); c.restore()
    for st,d,s,sub in CALL:
        u=b-st
        if 0<=u<d:
            k=back(u*2.6)*(1+.03*abs(cos(pi*b))); a=1-cl((u-d+.5)/.5); c.save(); c.translate(540,346); c.rotate(2*sin(pi*b)); c.scale(k,k); text(c,s,0,30,132,SUN if hy<.5 else WHITE,a,maxw=900); c.restore()
            if sub: text(c,sub,540,446,54,WHITE,a*cl(u*2),maxw=900)
    f0=62
    if f0<=b<f0+6:
        k=back((b-f0)*2)*(1-cl((b-f0-5.6)/.4)); pr=b>=f0+4; k*=.92 if f0+4<=b<f0+4.3 else 1; c.save(); c.translate(540,346); c.scale(max(k,.01),max(k,.01)); fo(c,RR(-330,-68,330,68,68),0xFF5B6A9A if pr else 0xFFFF4F7E,10); c.drawPath(RR(-290,-54,290,-32,11),F(0x44FFFFFF)); text(c,"FOLLOWING" if pr else "+ FOLLOW",0,30,88,WHITE,maxw=560); v=1-cl((b-f0-1.8)/2)
        if b>f0+1.8:
            c.save(); c.translate(236+90*v,86+120*v); c.scale(.62,.62); [TOE[0](c,a,q,.95,r) for a,q,r in((-64,-52,-20),(-23,-78,-6),(23,-78,6),(64,-52,20))]; PW[0](c,0,20,.88); c.restore()
        c.restore()
        if b<f0+4: text(c,"tap it for x2 combo",540,476,54,WHITE,cl((b-f0-.5)*2))
    if X2[0]<=b<X2[1]+.5:
        q=X2[0]; u=cl((b-q-1.6)/.6); u=u*u*(3-2*u); k=back((b-q)*3)*(1.0-.62*u)*(1+.05*abs(cos(pi*b)))*(1-cl(b-X2[1]+.5)); x=540+425*u; y=760-595*u; c.save(); c.translate(x,y); c.scale(max(k,.01),max(k,.01)); star(c,0,0,270,INK,b*.3,.74); star(c,0,0,250,0xFFFF4F7E,b*.3,.74); star(c,0,0,200,SUN,b*.3,.78); text(c,"X2",0,62,170,WHITE); c.restore()
def frame(c,n):
    t=n/FPS; b=t/B; hy=hyper(b); pt=party(b); c.save(); z=0
    for q in BOTH+[MID]:
        if b>=q: z=max(z,(2 if q==MID else 1)*(1-cl((b-q)*2)))
    k=1+.018*z; c.translate(540,900); c.scale(k,k); c.translate(-540,-900); bg(c,0,hy,pt)
    for a,q in((1-hy,0),(hy,1)):       # sun by day, stars and moon at night
        if a<=0: continue
        if q==0: x,y=890,(150 if pt<.5 else 330); c.drawCircle(x,y,170,rad(x,y,170,[A(0xFFFFF3A0,.8*a),A(0xFFFFF3A0,0)],[.3,1])); c.save(); c.translate(x,y); c.rotate(b*8); star(c,0,0,96,A(0xFFFFE071,a),0,.74); c.restore(); c.drawCircle(x,y,62,F(A(0xFFFFF6BE,a)))
        else: [star(c,(i*197)%1080,30+(i*89)%430,5+i%4*3,A(WHITE,a*(.55+.35*sin(t*2+i))),i) for i in range(34)]; c.drawPath(skia.Op(O(170,170,58,58),O(196,152,52,52),skia.kDifference_PathOp),F(A(0xFFFFF3C0,a)))
    for i in range(5):                 # clouds
        x=(i*310+t*(9+i*3))%1500-200; y=90+(i*137)%330; s=.6+.13*(i%3); [c.drawOval(oval(x+p*s,y+q*s,r*s,r*.72*s),F(pick([0xCCFFFFFF,0xFF33559E,0xFFFFC2B4],hy,pt)|0xFF000000)) for p,q,r in((-62,8,46),(0,-14,66),(66,8,50),(0,18,80))]
    if pt>0:                           # rainbow after the splash
        for i,q in enumerate((0xFFFF6B6B,0xFFFFB04F,0xFFFFE66B,0xFF7FE08A,0xFF6FC8FF,0xFFC09AFF)): c.drawArc(oval(540,HY,520-i*22,470-i*22),180,180*ss(b,MID,MID+2),False,S(A(q,.6*pt),22))
    bg(c,2,hy,pt); sea(c,b,hy,pt,0); whalef(c,b,hy,pt); bg(c,1,hy,pt); sea(c,b,hy,pt,1); gobj(c,t,hy); track(c,b,hy,pt)
    held=[any(e[1]==l and e[3]=='hold' and e[0]<=b<e[0]+e[2] for e in EV) for l in(0,1)]; [ring(c,l,b,held[l]) for l in(0,1)]; seen=set()
    for e in sorted(EV,key=lambda e:-e[0]):
        d=(e[0]-b)*B
        if e[2]: trail(c,e,b)
        elif 0<d<5:
            if e[0] in BOTH and e[0] not in seen: seen.add(e[0]); link(c,d)
            note(c,e[1],d)
    dancer(c,0,b,hy,pt); dancer(c,1,b,hy,pt); fx(c,b); paw(c,0,b); paw(c,1,b)
    for i,(x,y,v,r,q) in enumerate(FL):   # bubbles going up, glowing at night
        yy=1500-(y+v*t)%1500; X=x+26*sin(t*1.2+i); a=cl(yy/200)*(.55+.4*hy)
        if hy>0: c.drawCircle(X,yy,r*2.4,rad(X,yy,r*2.4,[A([0xFF7FFFE8,0xFFB8A0FF][i%2],.5*a*hy),0x007FFFE8]))
        c.drawCircle(X,yy,r,F(A(WHITE,.16*a))); c.drawCircle(X,yy,r,S(A(WHITE,.8*a),2.4)); c.drawCircle(X-r*.35,yy-r*.35,r*.22,F(A(WHITE,a)))
    if pt>0:                              # it rains toys and drops
        for i,(x,y,v,s,q) in enumerate(RAIN):
            yy=y+v*(b-MID)*B-2000; yy=yy if yy<1200 else (yy-1200)%1320-120
            a=cl((1150-yy)/200)
            if a<=0 or yy<-110 or q<2 and 290<x<790: continue
            if q<2: (BALL if q else DUCK)(c,x,yy,s,t*90+i*50,a=a)
            else: c.drawPath(curve(x,yy-22,x+13,yy,x,yy+8,x-13,yy,x,yy-22),F(A(0xFFB8F2FF,a)))
    c.restore()
    if MID<=b<MID+2: c.drawRect(skia.Rect.MakeWH(W,H),F(A(0xFFE8FBFF,.45*(1-(b-MID)/2))))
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
