from plush import *
from chart import *
import sys,subprocess,os
HY=640; YH=1310; K=1.6; INK=0xFF1B1238; GOLD=0xFFFFC23D; VIO=0xFFC46BFF; WHITE=0xFFFFFFFF; ICE=0xFFBFE6FF; RED=0xFFE8404F; LC=[GOLD,VIO]
def pj(X,tau): s=1/(1+K*max(-.5,tau)); return W/2+X*s,HY+(YH-HY)*s,s
def fo(c,p,col,w=8): c.drawPath(p,S(INK,w*2)); c.drawPath(p,col if isinstance(col,skia.Paint) else F(col))
def surf(fn): s=skia.Surface(W,H); fn(s.getCanvas()); return s.makeImageSnapshot()
# ---------- things to tap
def _bell(c):
    c.drawPath(curve(-14,-46,0,-74,14,-46),S(0xFFB9761C,9)); p=skia.Path(); p.moveTo(0,-54); p.cubicTo(40,-52,36,0,56,26); p.lineTo(-56,26); p.cubicTo(-36,0,-40,-52,0,-54); p.close(); fo(c,p,rad(-16,-24,84,[0xFFFFF3B0,0xFFFFC23D,0xFFC4761A],[0,.5,1]),5)
    c.drawCircle(0,40,16,F(INK)); c.drawCircle(0,38,11,F(0xFFE08A22)); c.drawPath(RR(-62,20,62,36,8),S(INK,9)); c.drawPath(RR(-62,20,62,36,8),F(0xFFFFDA6B)); c.drawPath(curve(-24,-30,-32,-8,-36,8),S(0xCCFFFFFF,8))
def _gift(c):
    p=RR(-46,-34,46,42,8); fo(c,p,lin(-46,-34,46,42,[0xFFE3B0FF,0xFFB04FF0,0xFF6F22B4]),5); c.drawRect(skia.Rect.MakeLTRB(-10,-34,10,42),F(0xFFFFE28A)); p=RR(-54,-46,54,-20,8); fo(c,p,lin(-54,-46,54,-20,[0xFFEEC8FF,0xFFBE62F6]),5); c.drawRect(skia.Rect.MakeLTRB(-11,-46,11,-20),F(0xFFFFE28A))
    for m in(-1,1): fo(c,curve(0,-46,m*14,-84,m*40,-78,m*44,-52,0,-46),0xFFFFD25C,5)
BELL=Spr(-76,-90,76,66,3,_bell); GIFT=Spr(-70,-96,70,56,3,_gift)
def note(c,l,tau):
    x,y,s=pj((-195,195)[l],tau)
    if s<.09: return
    r=88*s; w=max(1.2,7*s); c.drawOval(oval(x,y+r*.35,r*1.15,r*.5),F(0x88000018)); fo(c,O(x,y+r*.18,r*1.1,r*.58),mix(LC[l],INK,.45),w); c.drawOval(oval(x,y,r*1.1,r*.58),F(LC[l])); c.drawOval(oval(x,y,r*.93,r*.47),F(0xFFF4FAFF)); (BELL if l==0 else GIFT)(c,x,y-r*.24,s*.98)
def link(c,tau):
    x,y,s=pj(-195,tau)
    if s<.09: return
    for q,z in((INK,30),(WHITE,18),(RED,18)):
        if q!=RED: c.drawLine(x,y+10*s,1080-x,y+10*s,S(q,z*s))
        else: [c.drawLine(x+(1080-2*x)*(i+.2)/8,y+16*s,x+(1080-2*x)*(i+.6)/8,y+4*s,S(RED,9*s)) for i in range(8)]
def ring(c,l,b,held):
    x=540+(-195,195)[l]; col=LC[l]; pu=.5+.5*cos(2*pi*b); c.drawOval(oval(x,YH,114,61),F(0xCC0C0A2C))
    c.drawOval(oval(x,YH+14,34,17),F(A(col,.5))); [c.drawOval(oval(x+a,YH+q,13,9),F(A(col,.5))) for a,q in((-44,-4),(-17,-20),(17,-20),(44,-4))]
    c.drawOval(oval(x,YH,114,61),S(A(col,.35),20 if held else 12+6*pu)); c.drawOval(oval(x,YH,114,61),S(INK,16)); c.drawOval(oval(x,YH,114,61),S(mix(col,WHITE,.12),9))
    if held: c.drawOval(oval(x,YH,150,84),rad(x,YH,150,[A(WHITE,.8),A(col,.45),A(col,0)],[0,.4,1]))
def trail(c,e,b):
    st,l,d,kd=e; r0=max(0,b-st); pts=[]
    if (st+d-b)<=0 or (st-b)*B>5: return
    for i in range(45): r=r0+(d-r0)*i/44; X=mouse_x(r,l) if kd=='mouse' else (-195,195)[l]; x,y,s=pj(X,(st+r-b)*B); pts.append((x,y,s,r))
    band=lambda w:poly([(x-w*s,y) for x,y,s,_ in pts]+[(x+w*s,y) for x,y,s,_ in pts[::-1]]); col=LC[l]
    if kd=='mouse':    # a ribbon that the mouse pulls away
        c.drawPath(band(52),F(A(0xFFFF8FB4,.25))); c.drawPath(band(30),F(INK)); c.drawPath(band(23),F(0xFFFF6F9A)); c.drawPath(band(7),F(0xFFFFD6E4))
        for j in range(int(d*4)):
            q=(j+.5)/4
            if r0<q<d-.1: x,y,s=pj(mouse_x(q,l),(st+q-b)*B); star(c,x,y,13*s,0xFFFFF6B0,q*3)
        x,y,s,_=pts[0]
        if s>.09:
            if r0>0: c.drawOval(oval(x,y,150*s,80*s),rad(x,y,150*s,[0xDDFFFFFF,0x88FF8FB4,0x00FF8FB4],[0,.4,1]))
            dx=(mouse_x(r0+.12,l)-mouse_x(r0,l)); hop=abs(sin(b*pi*4))*16*s; mouse(c,x+dx*.6,y+6*s-hop,s*.92,look=(cl(dx/18,-1,1),.2),mouth='o' if r0>0 else 'smile',wide=1 if r0>0 else 0,hr=cl(dx*.5,-14,14),tail=b*9,hands=((-46,-92),(46,-92)) if int(b*4)%2 else ((-40,-60),(40,-60)))
        return
    c.drawPath(band(46),F(A(col,.25))); c.drawPath(band(17),F(INK)); c.drawPath(band(11),F(0xFFB8C2E0)); u=min(1,1)   # sparkler wire
    for j in range(int(d*7)):
        q=(j+.5)/7
        if r0<q<d: x,y,s=pj((-195,195)[l],(st+q-b)*B); c.drawOval(oval(x,y,17*s,10*s),F(mix(col,0xFF8A8AA8,.35)))
    x,y,s,_=pts[0]; R=random.Random(int(b*24))
    if r0>0:
        for i in range(26): a=R.uniform(0,6.28); r=R.uniform(50,190); c.drawLine(x+cos(a)*r*.35,y-20+sin(a)*r*.3,x+cos(a)*r,y-20+sin(a)*r*.8,S([0xFFFFF6C0,0xFFFFD25C,WHITE,col][i%4],R.uniform(2,6)))
        c.drawCircle(x,y-14,70,rad(x,y-14,70,[WHITE,0xDDFFF0A0,0x00FFE28A],[.1,.4,1]))
    else: note(c,l,(st-b)*B)
    x,y,s,_=pts[-1]; star(c,x,y-10*s,30*s,INK); star(c,x,y-10*s,22*s,GOLD)
# ---------- paws (seen from above)
FUR,FD,CR=0xFFF6A24C,0xFFC9652A,0xFFFFF4E2
def _pw(u,v): return CR if v<-.34-.12*cos(u*3) else FD if (abs(v-.02-abs(u)*.12)<.07 and abs(u)>.18) or (abs(v-.36-abs(u)*.12)<.07 and abs(u)>.1) or (abs(u)<.07 and v>-.1) else FUR
PW=furp(O(0,0,102,118),_pw,5200,18,201); TOE=furp(O(0,0,37,48),lambda u,v:CR,1300,12,202,lambda u,v:(u*.5,-1)); BEAN=furp(O(0,0,22,24),lambda u,v:0xFFFF9DB4,300,5,203,flat=.5)
def _slv(c):
    p=poly([(-84,0),(84,0),(104,420),(-104,420)]); c.drawPath(p,lin(-100,0,100,0,[0xFF7DB2FF,0xFF5C95EE,0xFF2F5BB0])); c.save(); c.clipPath(p,True); [star(c,-90+i*52+(26 if j%2 else 0),50+j*52,17,0xFFFFE28A) for j in range(8) for i in range(5)]; c.drawPath(p,S(0x55101030,20,10)); c.restore()
    c.drawPath(RR(-98,-26,98,30,26),lin(0,-26,0,30,[WHITE,0xFFC9D4F2]))
SLV=Spr(-112,-34,112,424,2,_slv)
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
            if e[3]=='mouse': x=mouse_x(min(-d,e[2]),l)*(1-u)+x*u
    if b>END+3: lift=max(lift,abs(sin(pi*b))*.7)
    y=1560-46*lift-92*st; sc=1+.13*lift-.04*st; X=540+x; m=(-1,1)[l]; c.drawOval(oval(X,y+20+60*lift,130-20*lift,110),F(0x66000018,16)); c.drawOval(oval(X,y-40+70*lift,110,60),F(0x44000018,12))
    c.save(); c.translate(X,y); c.rotate(m*-3+(x0-x)*.03); c.scale(sc*(1+.07*st),sc*(1-.03*st)); SLV(c,0,96)
    for i,(a,q) in enumerate(((-74,-74),(-27,-106),(27,-106),(74,-74))):
        sp=1+.16*st; r=(-20,-6,6,20)[i]
        if held: c.save(); c.translate(a*sp,q*sp-44); c.rotate(r); c.drawPath(curve(-8,10,-3,-26,0,-32,3,-26,8,10),F(WHITE)); c.restore()   # claws out
        TOE(c,a*sp,q*sp+(4*sin(b*pi*2+i)*(1-st)),1.04,r)
    PW(c,0,0,1)
    for a in(-50,0,50): c.drawPath(curve(a,-112,a*.96,-92,a*.9,-74),S(0x55704028,7,2))
    c.drawPath(curve(-92,92,0,122,92,92),S(INK,26)); c.drawPath(curve(-92,92,0,122,92,92),S(RED,17)); c.save(); c.translate(0,112); c.rotate(10*sin(b*pi)); BELL(c,0,14,.42); c.restore(); c.restore()
    return held
# ---------- world
def sky(c,k):
    c.drawRect(skia.Rect.MakeWH(W,HY+4),lin(0,0,0,HY,[[0xFF061A44,0xFF0E4F86,0xFF63C3D8],[0xFF3A0B52,0xFFB0287E,0xFFFF9A9E],[0xFF14104A,0xFF4B2C96,0xFFFFB46B]][k],[0,.55,1]))
def ground(c,k):
    c.drawRect(skia.Rect.MakeLTRB(0,HY,W,H),lin(0,HY,0,H,[[0xFFF4FBFF,0xFFB6DCF5,0xFF6FA2DA],[0xFFFFE6F2,0xFFF0A6D0,0xFFA858B8],[0xFFFFF4DC,0xFFF3C8B0,0xFF9A78C8]][k],[0,.4,1]))
def house(c,x,w,h,q,roof,seed):
    R=random.Random(seed); y=HY+6; c.drawRect(skia.Rect.MakeLTRB(x,y-h,x+w,y),lin(x,0,x+w,0,[mix(q,WHITE,.15),q,mix(q,INK,.3)])); p=poly([(x-14,y-h+4),(x+w/2,y-h-w*.62),(x+w+14,y-h+4)]); fo(c,p,roof,4); c.drawPath(curve(x-16,y-h+4,x+w*.2,y-h-w*.34,x+w/2,y-h-w*.66,x+w*.8,y-h-w*.34,x+w+16,y-h+4,x+w*.8,y-h-w*.12,x+w/2,y-h-w*.36,x+w*.2,y-h-w*.12,x-16,y-h+4),F(0xFFF6FBFF))
    for j in range(int(h/44)):
        for i in range(max(1,int(w/42))): xx=x+10+i*(w-14)/max(1,int(w/42)); on=R.random()<.75; c.drawPath(RR(xx,y-h+16+j*42,xx+22,y-h+44+j*42,4),F(0xFFFFDC7A if on else mix(q,INK,.5)))
def pine(c,x,s,k):
    y=HY+10; c.drawRect(skia.Rect.MakeXYWH(x-7*s,y-20*s,14*s,22*s),F(0xFF6A4030))
    for i in range(3): w=(62-14*i)*s; yy=y-(18+38*i)*s; fo(c,poly([(x-w,yy),(x,yy-68*s),(x+w,yy)]),[0xFF1F7A6B,0xFF7A3A8E,0xFF2F7A6B][k],3); c.drawPath(curve(x-w*.55,yy-32*s,x,yy-90*s,x+w*.55,yy-32*s,x+w*.2,yy-18*s,x,yy-34*s,x-w*.2,yy-18*s,x-w*.55,yy-32*s),F(0xFFF4FBFF))
    star(c,x,y-150*s,16*s,GOLD)
def skyline(c,k):
    q=[[0xFF2F5D9A,0xFF3F78B0,0xFF274A86],[0xFF7A2F86,0xFF9A3F96,0xFF5E2474],[0xFF4A3E92,0xFF6A4FA8,0xFF3A3078]][k]; rf=[0xFFB84A5E,0xFF5E3F96,0xFFB84A5E][k]
    for i,(x,w,h) in enumerate(((-20,92,150),(76,70,104),(150,84,176),(238,62,96),(780,62,100),(846,86,170),(936,72,112),(1012,96,150))): house(c,x,w,h,q[i%3],rf,i)
    for x,s in((66,.62),(232,.7),(318,.5),(762,.5),(848,.7),(1010,.62)): pine(c,x,s,k)
    for x,r in((0,60),(120,40),(290,34),(790,34),(960,44),(1080,60)): c.drawOval(oval(x,HY+10,r*1.8,r*.42),F([0xFFF4FBFF,0xFFFFEAF4,0xFFFFF6E2][k]))
BG=[[surf(lambda c:f(c,k)) for k in(0,1,2)] for f in(sky,ground,skyline)]
def bg(c,i,hy,pt):
    c.drawImage(BG[i][0],0,0)
    for a,k in((hy,1),(pt,2)):
        if a>0: c.drawImage(BG[i][k],0,0,skia.SamplingOptions(),skia.Paint(Alphaf=a))
def clock(c,b,hy,pt):
    bo=abs(sin(pi*b)); c.save(); c.translate(540,HY+8); c.scale(1+.015*(1-bo),.985+.03*bo); c.drawCircle(0,-130,300,rad(0,-130,300,[A(0xFFFFE9A0,.55+.3*pt),0x00FFE9A0],[.3,1]))
    p=poly([(-118,4),(-104,-120),(104,-120),(118,4)]); fo(c,p,lin(-118,0,118,0,[0xFFE6A878,0xFFC47A58,0xFF7E4448]),8); [c.drawLine(-108,-16-j*26,108,-16-j*26,S(0x33501828,4)) for j in range(4)]
    for m in(-1,1): fo(c,poly([(m*150,-196),(m*140,-330),(m*44,-278)]),0xFFB84A5E,8); c.drawPath(poly([(m*128,-222),(m*124,-296),(m*76,-268)]),F(0xFFFFB0C0))   # cat-ear roof
    r=158; y=-150; fo(c,O(0,y,r,r),lin(0,y-r,0,y+r,[0xFFFFE28A,0xFFC47A28]),8); c.drawPath(O(0,y,r-20,r-20),rad(-40,y-50,220,[WHITE,0xFFFFF6E0,0xFFF0D8B0])); 
    for i in range(12): a=i*pi/6; c.drawLine(sin(a)*(r-46),y-cos(a)*(r-46),sin(a)*(r-28),y-cos(a)*(r-28),S(0xFF7E4448,9 if i%3==0 else 5))
    mn=60 if b>=MID else 50+10*(b/MID)**1.0; wob=.05*sin(b*pi*2)*(b>CD)
    for m in(-1,1):
        if pt>.5: c.drawPath(curve(m*52-22,y+8,m*52,y-22,m*52+22,y+8),S(INK,9))
        else: w=1 if b>CD-2 else 0; bl=(b%8)>7.75; c.drawOval(oval(m*52,y-4,17+4*w,3 if bl else 21+5*w),F(INK)); c.drawCircle(m*52+5,y-12,6+2*w,F(WHITE if not bl else 0))
        c.drawOval(oval(m*88,y+28,20,12),F(0x99FF6A7A))
    if pt>.5 or b>CD: q=curve(-32,y+28,0,y+34,32,y+28,26,y+82,0,y+84,-26,y+82,-32,y+28); c.drawPath(q,F(0xFF7A1F2A)); c.drawOval(oval(0,y+70,16,9),F(0xFFFF7A8A))
    else: c.drawPath(curve(-28,y+34,-14,y+54,0,y+34,14,y+54,28,y+34),S(INK,7))
    for a,ln,w in((mn/60*2*pi+wob,r-44,10),((11+mn/60)/12*2*pi,r-82,14)): c.drawLine(0,y,sin(a)*ln,y-cos(a)*ln,S(INK,w+7)); c.drawLine(0,y,sin(a)*ln,y-cos(a)*ln,S(RED if w==10 else 0xFF3F6FC8,w))
    c.drawCircle(0,y,14,F(INK)); c.drawCircle(0,y,8,F(GOLD)); fo(c,poly([(-46,-306),(0,-352),(46,-306)]),0xFFB84A5E,7); star(c,0,-366,24,GOLD,b*.4); c.restore()
R=random.Random(33)
OBJ=[(sg*(620+R.random()**1.4*2300),R.uniform(0,8),R.choice(['drift']*4+['pine','pine','gift','bell','paws','paws','man']),R.uniform(.7,1.3)) for sg in(-1,1) for _ in range(34)]
FL=[(R.uniform(0,W),R.uniform(0,1500),R.uniform(90,240),R.uniform(3,9),R.randrange(5)) for _ in range(90)]
FW=[(q+R.uniform(0,.3)*0,R.uniform(90,990),R.uniform(120,470),R.randrange(4)) for q in [MID,MID,MID+.5]+[MID+1+i for i in range(24)]]
FC=[(0xFFFF7A9A,0xFFFFD6E0),(0xFFFFD25C,0xFFFFF6D0),(0xFF6FE0FF,0xFFE0FAFF),(0xFF9CF08A,0xFFEFFFE0)]
def fireworks(c,b):
    for i,(t0,x,y,k) in enumerate(FW):
        u=(b-t0)*B
        if not -.3<u<1.5: continue
        if u<0: v=(u+.3)/.3; yy=HY-(HY-y)*v; c.drawLine(x,yy,x,yy+60,S(A(0xFFFFE9B0,.8*v),6,2)); continue
        e=1-math.exp(-u*3.6); a=cl(1.6-u*1.2); rr=200+50*(i%3); Q=random.Random(i); c.drawCircle(x,y,rr*1.1,rad(x,y,rr*1.1,[A(FC[k][0],.35*a*cl(1.2-u)),A(FC[k][0],0)])); e2=1-math.exp(-max(0,u-.12)*3.6)
        for j in range(36): an=j*2*pi/36+Q.uniform(-.06,.06); r=rr*(1 if j%2 else .6); x1,y1=x+cos(an)*r*e,y+sin(an)*r*e+80*u*u; c.drawLine(x+cos(an)*r*e2,y+sin(an)*r*e2+80*max(0,u-.12)**2,x1,y1,S(A(FC[k][0],a*.85),6)); c.drawCircle(x1,y1,5.5,F(A(FC[k][1],a)))
def gobj(c,t,hy):
    L=[((z-t)%8-.42,X,kd,sz) for X,z,kd,sz in OBJ]; L.sort(reverse=True)
    for tau,X,kd,sz in L:
        x,y,s=pj(X,tau); r=95*sz*s
        if not -250<x<W+250 or r<3: continue
        if kd=='drift': c.drawOval(oval(x,y+r*.1,r*1.5,r*.36),F(mix(0xFF9CC6EC,0xFFD88AC8,hy))); c.drawOval(oval(x-r*.1,y,r*1.4,r*.33),F(0xFFFAFDFF))
        elif kd=='paws': [(c.drawOval(oval(x+a*r,y+q*r,r*.17,r*.09),F(mix(0xFF8FB8E4,0xFFC878BC,hy))),[c.drawOval(oval(x+a*r+m*r*.15,y+q*r-r*(.12 if m else .15),r*.06,r*.045),F(mix(0xFF8FB8E4,0xFFC878BC,hy))) for m in(-1,0,1)]) for a,q in((-.4,.2),(.1,-.1),(.6,-.4))]
        else:
            c.drawOval(oval(x,y+r*.05,r*.7,r*.18),F(0x44203060))
            if kd=='gift': GIFT(c,x,y-r*.3,r/95)
            elif kd=='bell': BELL(c,x,y-r*.3,r/105,18)
            elif kd=='man':
                w=max(1,5*s); [fo(c,O(x,y-q*r,z*r,z*r),0xFFF8FCFF,w) for q,z in((.3,.42),(.9,.3))]; [c.drawCircle(x+m*r*.1,y-r*.95,r*.045,F(INK)) for m in(-1,1)]; c.drawPath(poly([(x,y-r*.9),(x+r*.26,y-r*.84),(x,y-r*.8)]),F(0xFFFF8A2E)); c.drawLine(x-r*.24,y-r*.66,x+r*.24,y-r*.66,S(RED,r*.11))
            else:
                for i in range(3): w=(.55-.13*i)*r; yy=y-(.1+.42*i)*r; fo(c,poly([(x-w,yy),(x,yy-.75*r),(x+w,yy)]),mix(0xFF2A8A78,0xFF8E3F9A,hy),max(1,4*s)); c.drawPath(poly([(x-w*.4,yy-.45*r),(x,yy-.75*r),(x+w*.4,yy-.45*r)]),F(0xFFF6FCFF))
def track(c,b,hy,pt):
    y1=H; k=(y1-HY)/(YH-HY); hw=430; fr=b-math.floor(b)
    for w,col in((hw+42,INK),(hw+34,WHITE)): c.drawPath(poly([(540,HY),(540-w*k,y1),(540+w*k,y1)]),F(col))
    for i in range(-2,56):       # candy-cane edge
        a=(i/4-(b%1)+.0)*B
        if a<-.5 or a>7: continue
        xo,ya,sa=pj(hw+34,a); xi,yb,sb=pj(hw+4,a+.05); xo2,yc,_=pj(hw+34,a+B/8); xi2,yd,_=pj(hw+4,a+.05+B/8)
        for m in(-1,1): q=lambda x:540+m*(x-540); c.drawPath(poly([(q(xo),ya),(q(xi),yb),(q(xi2),yd),(q(xo2),yc)]),F(RED))
    T=poly([(540,HY),(540-(hw+4)*k,y1),(540+(hw+4)*k,y1)]); c.drawPath(T,F(INK)); T=poly([(540,HY),(540-hw*k,y1),(540+hw*k,y1)]); c.drawPath(T,lin(0,HY,0,H,[mix(mix(0xFF1D4E8A,0xFF6A1F78,hy),0xFF46338E,pt),mix(mix(0xFF0B2350,0xFF2E0B46,hy),0xFF1C1348,pt)]))
    c.save(); c.clipPath(T,True)
    for m,cc in((-1,GOLD),(1,VIO)): c.drawPath(poly([(540,HY),(540+m*85*k,y1),(540+m*305*k,y1)]),lin(0,HY,0,H,[A(cc,.42),A(cc,.10)]))
    for x,w in((-330,26),(-60,12),(90,20),(340,14)): c.drawPath(poly([(540,HY),(540+x*k,y1),(540+(x+w)*k,y1)]),F(0x18FFFFFF))   # ice shine
    c.drawLine(540,HY,540,y1,S(0x55FFFFFF,4)); c.restore()
    for i in range(-1,14): tau=(i+1-fr)*B; n=math.floor(b)+i+1; x,y,s=pj(hw,tau); st=n%4==0; c.drawLine(1080-x,y,x,y,S(A(WHITE,(.65 if st else .22)*cl(1.3-tau*.2)),(7 if st else 3)*min(s,1.6)))
# ---------- dancers: puppy and owl
OW=0xFFA98BE0; OD=0xFF7A5BB8; OC=0xFFFFF0D8
O_B=furp(O(0,0,170,180),lambda u,v:(mix(OC,OD,.45) if (int(v*9)+int((u+3)*6))%3==0 else OC) if (u/.62)**2+((v-.42)/.62)**2<1 else OW,8000,20,101); O_F=furp(O(0,0,82,84),lambda u,v:OC,2600,14,102,flat=.4); O_W=furp(O(0,0,52,120),lambda u,v:OD if v>.2 or abs(u)>.55 else OW,2600,20,103,lambda u,v:(u*.4,1)); O_T=furp(O(0,0,26,60),lambda u,v:OD,900,18,104,lambda u,v:(u*.4,-1))
_b=skia.Path(); _b.moveTo(-50,-80); _b.cubicTo(-96,-30,-96,50,-74,80); _b.quadTo(0,104,74,80); _b.cubicTo(96,50,96,-30,50,-80); _b.close()
SW=clothp(_b,0xFFE8505E,2,lambda c,b:[c.drawPath(poly([(x,-6),(x+16,-26),(x+32,-6),(x+16,14)]),F(WHITE)) for x in range(-100,100,32)]+[c.drawLine(-100,y,100,y,S(0xFFFFE28A,7)) for y in(-38,26)])
def phat(c,x,y,s,q,rot): c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); p=poly([(-50,0),(0,-112),(50,0)]); fo(c,p,lin(-50,0,50,0,[mix(q,WHITE,.4),q]),5); c.save(); c.clipPath(p,True); [c.drawLine(-60,a,60,a-26,S(WHITE,11)) for a in(0,-40,-80)]; c.restore(); star(c,0,-116,22,GOLD); c.restore()
def dancer(c,who,b,hy,pt):
    bo=abs(sin(pi*b)); sw=sin(pi*b); x=(126,954)[who]; up=int(b//4)%2 or hy>.5 or pt>.5; c.drawOval(oval(x,990,95-18*bo,20),F(0x55203060)); c.save(); c.translate(x,985-26*bo); c.rotate(7*sw*(1 if who else -1)); c.scale(1+.04*(1-bo),.96+.06*bo)
    ho=max(hy,pt)
    if who==0:
        for m in(-1,1): KIT.foot(c,m*36,-14-max(0,m*sw)*16,.85)
        SW(c,0,-92,.82)
        for m in(-1,1): u=1 if up else .5+.5*m*sw; hx,hh=m*92,-90-100*u-14*sw*m; limb(c,m*52,-140,m*92,-130,hx,hh,0xFFE8505E,26); D_P(c,hx,hh,.42)
        doghead(c,0,-236,.80,1 if (b%8)<7.75 else .05,4*sw,.3*bo,happy=1 if pt>.5 or hy>.5 else 0,look=(.4,.2),mouth=.4+.5*bo)
        if ho>0: phat(c,4,-300,.85*back(ho),0xFF4FA8F5,-6)
    else:
        for m in(-1,1): [c.drawLine(m*34,-14,m*34+j*14,-2,S(0xFFF0A23A,10)) for j in(-1,0,1)]
        c.save(); c.translate(0,-164); c.scale(.80,.80); fl=.75+.25*sw if up else .25+.25*bo
        for m in(-1,1): c.save(); c.translate(m*140,-20); c.scale(m,1); c.rotate(-18-80*fl); O_W(c,0,80,.85); c.restore(); O_T(c,m*92,-168,1,m*24)
        O_B(c,0,0); [O_F(c,m*68,-66) for m in(-1,1)]; [eye(c,m*66,-64,48,50,1 if (b%8)<7.75 else .05,(-.4,.2),0xFFFFB52E,OW,1 if pt>.5 or hy>.5 else 0) for m in(-1,1)]
        k=bo*.6; c.drawPath(curve(-20,-14+20*k,0,34+34*k,20,-14+20*k),F(0xFFD9822E)); c.drawPath(curve(-28,-22,0,-46,28,-22,16,4,0,26,-16,4,-28,-22),lin(-28,0,28,0,[0xFFFFD25C,0xFFF09A2E])); c.drawPath(curve(-110,52,0,110,110,52),S(0xFF1F9A8E,38)); c.drawPath(curve(-110,48,0,104,110,48),S(0xFF45D0BE,24))
        if ho>0: phat(c,0,-168,1.05*back(ho),0xFFFF6F9A,6)
        c.restore()
    c.restore()
def fx(c,b):
    for i,(st,l,d,kd) in enumerate(EV):
        for q in sorted({st,st+d}):
            u=(b-q)*B/.5
            if not 0<=u<1: continue
            x=540+(mouse_x(q-st,l) if kd=='mouse' else (-195,195)[l]); col=0xFFFF6F9A if kd=='mouse' else LC[l]; e=1-(1-u)**3; c.drawOval(oval(x,YH,114+140*e,61+78*e),S(A(col,1-u),24*(1-u)+2)); c.drawOval(oval(x,YH,114+66*e,61+36*e),S(A(WHITE,1-u),10*(1-u)+1)); Q=random.Random(i)
            for k in range(12):
                an=Q.uniform(pi*1.05,pi*1.95); v=Q.uniform(120,340); px,py=x+cos(an)*v*e,YH+sin(an)*v*e+210*u*u; r=Q.uniform(9,20)*(1-u*.6); a=1.5*(1-u)
                if k%3==0: star(c,px,py,r*1.2,A(GOLD,a),u*5+k)
                elif k%3==1: c.drawCircle(px,py,r*.6,F(A(WHITE,a)))
                else: c.save(); c.translate(px,py); c.rotate(u*400+k*50); c.drawRect(skia.Rect.MakeLTRB(-r*.7,-r*.35,r*.7,r*.35),F(A([0xFFFF6F9A,0xFF6FE0FF,VIO][k%9//3],a))); c.restore()
            if u<.16: c.drawOval(oval(x,YH,114,61),F(A(WHITE,.7*(1-u/.16))))
CALL=[(8,3.6,"USE YOUR PAWS!","hands or feet, on the beat"),(16,3,"SO FLUFFY!",0),(24,3.6,"PITTER PATTER!",0),(32,3.6,"HOLD THE SPARKLER!","keep your paw down"),(40,3,"QUICK PAWS!",0),(48,2.8,"TWO SPARKLERS!",0),
(56,3.7,"CATCH THE MOUSE!","slide your paw after her"),(64,3.6,"SNEAKY STEPS!",0),(84,3.6,"CONFETTI BLIZZARD!",0),(88,3.7,"SHE'S BACK!",0),(96,3.6,"SWING IT!",0),(104,1.9,"TAP THE COUNTDOWN!",0),(116,4,"HAPPY MEOW YEAR!",0),(121,3.6,"PARTY PAWS!",0),(128,3.6,"DON'T STOP!",0),(132,3.6,"LAST TAPS!",0)]
LOGO=[("MEOW",GOLD),("NIGHT",0xFF8FD8FF)]
def logo(c,x,y,size,a=1):
    f=skia.Font(TF,size); w=f.measureText("MEOWNIGHT"); x0=x-w/2
    for dy in(size*.06,0): c.drawString("MEOWNIGHT",x0,y+dy,f,S(A(INK,a),size*.24))
    for s,q in LOGO: c.drawString(s,x0,y,f,F(A(q,a))); x0+=f.measureText(s)
def hud(c,b,hy):
    e0=END+1; end=b>=e0
    if b<8 or end:
        u=b+1.2 if b<8 else b-e0; k=back(u*1.4)*(1+.025*abs(cos(pi*b))); a=1-cl((b-7.4)/.6) if b<8 else 1; c.save(); c.translate(540,250); c.rotate(-3+1.5*sin(b*pi/2)); c.scale(k,k); logo(c,0,50,146,a); c.restore()
        if end:
            if b>e0+.7: k=back((b-e0-.7)*1.6); c.save(); c.translate(540,390); c.scale(k,k); text(c,"TEAM PUPPY OR TEAM OWL?",0,0,84,WHITE,maxw=960); c.restore()
            if b>e0+1.5: text(c,f"max is {combo(999)[0]} - comment your combo",540,470,58,GOLD,cl(b-e0-1.5))
        else: text(c,"PAWS UP!",540,410,100,WHITE,a)
    else:
        logo(c,540,178,64,cl(b-8)); n,la=combo(b)
        if n>1: k=1+.22*max(0,1-(b-la)*2.5); c.save(); c.translate(540,238); c.scale(k,k); text(c,f"COMBO {n}",0,10,54,WHITE); c.restore()
    big=None
    if 4<=b<8: i=int(b-4); big=(["3","2","1","MEOW!"][i],b-4-i,i)
    if CD<=b<MID: i=int(b-CD); big=(str(10-i),b-CD-i,i)
    if big:
        s,u,i=big; k=back(u*3)*(1-.12*u); y=830 if b<8 else 700; c.save(); c.translate(540,y); c.scale(k,k); q=[GOLD,VIO,0xFF6FE0FF,0xFFFF6F9A][i%4]; star(c,0,6,214,INK,b*.3,.72); star(c,0,0,196,q,b*.3,.72); c.drawCircle(0,0,122,F(INK)); text(c,s,0,(60 if len(s)<3 else 26),(160 if len(s)<2 else 130 if len(s)<3 else 80),WHITE); c.restore()
    for st,d,s,sub in CALL:
        u=b-st
        if 0<=u<d:
            k=back(u*2.6)*(1+.03*abs(cos(pi*b))); a=1-cl((u-d+.5)/.5); c.save(); c.translate(540,346); c.rotate(2*sin(pi*b)); c.scale(k,k); text(c,s,0,30,132,GOLD if hy<.5 else WHITE,a,maxw=900); c.restore()
            if sub: text(c,sub,540,446,54,WHITE,a*cl(u*2),maxw=900)
    f0=74
    if f0<=b<f0+6:
        k=back((b-f0)*2)*(1-cl((b-f0-5.6)/.4)); pr=b>=f0+4; k*=.92 if f0+4<=b<f0+4.3 else 1; c.save(); c.translate(540,346); c.scale(max(k,.01),max(k,.01)); fo(c,RR(-330,-68,330,68,68),0xFF5B6A9A if pr else 0xFFFF4F7E,10); c.drawPath(RR(-290,-54,290,-32,11),F(0x44FFFFFF)); text(c,"FOLLOWING" if pr else "+ FOLLOW",0,30,88,WHITE,maxw=560); v=1-cl((b-f0-1.8)/2)
        if b>f0+1.8:
            c.save(); c.translate(236+90*v,86+120*v); c.scale(.62,.62); [TOE(c,a,q,.95,r) for a,q,r in((-64,-52,-20),(-23,-78,-6),(23,-78,6),(64,-52,20))]; PW(c,0,20,.88); c.restore()
        c.restore()
        if b<f0+4: text(c,"tap it for x2 combo",540,476,54,WHITE,cl((b-f0-.5)*2))
    if X2[0]<=b<X2[1]+.5:
        q=X2[0]; u=cl((b-q-1.6)/.6); u=u*u*(3-2*u); k=back((b-q)*3)*(1.0-.62*u)*(1+.05*abs(cos(pi*b)))*(1-cl(b-X2[1]+.5)); x=540+425*u; y=760-595*u; c.save(); c.translate(x,y); c.scale(max(k,.01),max(k,.01)); star(c,0,0,270,INK,b*.3,.74); star(c,0,0,250,0xFFFF4F7E,b*.3,.74); star(c,0,0,200,GOLD,b*.3,.78); text(c,"X2",0,62,170,WHITE); c.restore()
def frame(c,n):
    t=n/FPS; b=t/B; hy=hyper(b); pt=party(b); c.save(); z=0
    for q in BOTH+[MID]:
        if b>=q: z=max(z,(2 if q==MID else 1)*(1-cl((b-q)*2)))
    k=1+.018*z; c.translate(540,900); c.scale(k,k); c.translate(-540,-900); bg(c,0,hy,pt); c.save(); c.clipRect(skia.Rect.MakeWH(W,HY))
    for i in range(3):          # aurora
        p=skia.Path(); p.moveTo(-60,120+i*90)
        for x in range(0,1200,60): p.lineTo(x,130+i*90+46*sin(x*.006+t*.5+i*2)+20*sin(x*.013-t*.7))
        c.drawPath(p,S(A(mix([0xFF7CF5C8,0xFF6FD8FF,0xFFB48CFF][i],0xFFFFC0E0,hy),.20*(1-.6*pt)),70,30))
    if pt>0: fireworks(c,b)
    c.restore(); clock(c,b,hy,pt); bg(c,1,hy,pt); bg(c,2,hy,pt); gobj(c,t,hy); track(c,b,hy,pt)
    held=[any(e[1]==l and e[3]=='hold' and e[0]<=b<e[0]+e[2] for e in EV) for l in(0,1)]; [ring(c,l,b,held[l]) for l in(0,1)]; seen=set()
    for e in sorted(EV,key=lambda e:-e[0]):
        d=(e[0]-b)*B
        if e[2]: trail(c,e,b)
        elif 0<d<5:
            if e[0] in BOTH and e[0] not in seen: seen.add(e[0]); link(c,d)
            note(c,e[1],d)
    dancer(c,0,b,hy,pt); dancer(c,1,b,hy,pt); fx(c,b); paw(c,0,b); paw(c,1,b); cf=max(hy,pt)
    for i,(x,y,v,r,q) in enumerate(FL):
        yy=(y+v*(1+.6*0)*t)%1560-60; X=x+34*sin(t*1.1+i); a=cl((1400-yy)/300)*(.85 if yy<HY else .6)
        if cf<1: c.drawCircle(X,yy,r,F(A(WHITE,a*(1-cf))))
        if cf>0: c.save(); c.translate(X,yy); c.rotate(t*160+i*40); c.scale(1,.3+.7*abs(cos(t*5+i))); c.drawRect(skia.Rect.MakeLTRB(-r*1.7,-r,r*1.7,r),F(A([0xFFFF6F9A,GOLD,0xFF6FE0FF,VIO,0xFF9CF08A][q],a*cf*1.1))); c.restore()
    c.restore()
    if MID<=b<MID+2: c.drawRect(skia.Rect.MakeWH(W,H),F(A(0xFFFFF6D8,.45*(1-(b-MID)/2))))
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
