from plush import *
from chart import *
import sys,subprocess,os
HY=640; YH=1310; K=1.6; INK=0xFF3A1A2C; GRAPE=0xFF9A4DFF; LIME=0xFF86D62E; GOLD=0xFFFFC93C; WHITE=0xFFFFFFFF; PINK=0xFFFF7FA8; RED=0xFFF2473F; CREAM=0xFFFFF4DC; CHOC=0xFF6B3A2A; LC=[GRAPE,LIME]
def curve(*a):     # like plush.curve, but an even number of points is fine too
    p=skia.Path(); p.moveTo(a[0],a[1])
    for i in range(2,len(a),4): p.quadTo(*a[i:i+4]) if len(a)-i>=4 else p.lineTo(*a[i:i+2])
    return p
def pj(X,tau): s=1/(1+K*max(-.5,tau)); return W/2+X*s,HY+(YH-HY)*s,s
def fo(c,p,col,w=8): c.drawPath(p,S(INK,w*2)); c.drawPath(p,col if isinstance(col,skia.Paint) else F(col))
def surf(fn): s=skia.Surface(W,H); fn(s.getCanvas()); return s.makeImageSnapshot()
def pick(cs,hy,pt): return mix(mix(cs[0],cs[1],hy),cs[2],pt)
def groove(b): return 0 if frozen(b) else abs(sin(pi*b))
# ---------- things to tap: frosted donut and butter waffle
def _donut(c):
    ri=skia.Path(); ri.addOval(oval(0,0,62,54)); ri.addOval(oval(0,-3,17,13)); ri.setFillType(skia.PathFillType.kEvenOdd)
    fo(c,ri,rad(-16,-18,88,[0xFFFFDC9A,0xFFE9A54E,0xFFB56A24],[0,.55,1]),6); fr=skia.Path(); R=random.Random(3)
    for i in range(73): a=i*2*pi/72; k=1+.07*sin(a*7); x,y=cos(a)*52*k,sin(a)*42*k-5; fr.moveTo(x,y) if i==0 else fr.lineTo(x,y)
    fr.close(); fr.addOval(oval(0,-4,21,16)); fr.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(fr,rad(-16,-22,80,[0xFFDDB8FF,0xFFA65CFF,0xFF7430D0],[0,.5,1])); c.drawPath(curve(-38,-16,-30,-36,-6,-40),S(0xCCFFFFFF,7))
    for i in range(15): a=i*2.4; r=30+(i%3)*6; x,y=cos(a)*r*1.18,sin(a)*r*.9-5; q=R.uniform(0,pi); c.drawLine(x-cos(q)*5,y-sin(q)*5,x+cos(q)*5,y+sin(q)*5,S([GOLD,WHITE,PINK,0xFF7FF0E0][i%4],5))
def _waffle(c):
    p=RR(-58,-52,58,52,20); fo(c,p,rad(-18,-20,100,[0xFFFFDC8C,0xFFF0A93F,0xFFBE7020],[0,.55,1]),6); c.save(); c.clipPath(p,True)
    for i in range(4):
        for j in range(4): x,y=-52+i*27,-46+j*24; c.drawPath(RR(x,y,x+22,y+19,5),F(0xFFC97A24)); c.drawPath(RR(x+3,y+5,x+22,y+19,5),F(0xFFE29A38))
    c.restore(); sy=curve(-30,-20,-40,10,-26,34,-14,42,-10,18,4,10,10,30,22,38,26,14,40,-10,24,-22,0,-34,-30,-20); c.drawPath(sy,F(0xCCB8520E)); fo(c,RR(-22,-28,20,4,7),lin(0,-28,0,4,[0xFFFFF9B8,0xFFFFD94A]),4); c.drawLine(-14,-20,6,-21,S(0xEEFFFFFF,5))
DON=Spr(-76,-68,76,68,3,_donut); WAF=Spr(-76,-68,76,68,3,_waffle)
def note(c,l,tau):    # served on a coloured plate
    x,y,s=pj((-195,195)[l],tau)
    if s<.09: return
    r=88*s; w=max(1.2,7*s); c.drawOval(oval(x,y+r*.38,r*1.2,r*.5),F(0x66200010)); fo(c,O(x,y+r*.15,r*1.12,r*.6),mix(LC[l],INK,.45),w); c.drawOval(oval(x,y,r*1.12,r*.6),F(LC[l])); c.drawOval(oval(x,y,r*.97,r*.5),F(WHITE)); c.drawOval(oval(x,y+2*s,r*.74,r*.36),F(0xFFE6DCEB)); (DON if l==0 else WAF)(c,x,y-r*.36,s*1.02)
def link(c,tau):      # candy cane = both feet
    x,y,s=pj(-195,tau)
    if s<.09: return
    c.drawLine(x,y+4*s,1080-x,y+4*s,S(INK,34*s)); c.drawLine(x,y+4*s,1080-x,y+4*s,S(WHITE,22*s)); c.save(); c.clipRect(skia.Rect.MakeLTRB(x,y-7*s,1080-x,y+15*s))
    for i in range(12): xx=x+(1080-2*x)*(i+.5)/12; c.drawLine(xx-9*s,y+20*s,xx+9*s,y-12*s,S(RED,12*s))
    c.restore()
def ring(c,l,b,held):
    x=540+(-195,195)[l]; col=LC[l]; pu=.5+.5*cos(2*pi*b); c.drawOval(oval(x,YH,116,62),F(0xDD2A1020)); c.drawOval(oval(x,YH,70,36),S(A(col,.45),6))
    c.save(); c.translate(x,YH+4); c.scale(.42,.24); c.drawPath(SOLE,F(A(col,.55))); c.restore()
    c.drawOval(oval(x,YH,116,62),S(A(col,.4),20 if held else 12+6*pu)); c.drawOval(oval(x,YH,116,62),S(INK,16)); c.drawOval(oval(x,YH,116,62),S(mix(col,WHITE,.3),9))
    if held: c.drawOval(oval(x,YH,150,84),rad(x,YH,150,[A(WHITE,.8),A(col,.45),A(col,0)],[0,.4,1]))
def _pat(c):          # Pat the butter
    fo(c,RR(-58,-34,58,40,12),lin(0,0,0,40,[0xFFFFD23A,0xFFE9A51E]),6); fo(c,poly([(-46,-52),(46,-52),(58,-22),(-58,-22)]),lin(0,-52,0,-22,[0xFFFFFCD0,0xFFFFEE8A]),5); c.drawPath(RR(-55,-22,55,38,10),lin(0,-22,0,38,[0xFFFFE566,0xFFF6B92A])); c.drawLine(-38,-44,8,-44,S(WHITE,6))
PAT=Spr(-72,-64,72,54,3,_pat)
def pat(c,x,y,s,b,mv=0,go=0):
    c.save(); c.translate(x,y); c.scale(s,s); c.rotate(cl(mv,-1,1)*14); PAT(c,0,0)
    for m in(-1,1):
        if go: c.drawPath(curve(m*24-9,4,m*24,-9,m*24+9,4),S(INK,5))
        else: c.drawCircle(m*24,0,7,F(INK)); c.drawCircle(m*24-2,-3,2.6,F(WHITE))
        c.drawOval(oval(m*40,12,8,5),F(0xAAFF8A5A))
    if go: p=curve(-13,10,0,14,13,10,10,28,0,29,-10,28,-13,10); c.drawPath(p,F(0xFF8A2A1E))
    else: c.drawPath(curve(-9,11,0,20,9,11),S(INK,4.5))
    c.restore()
def trail(c,e,b):
    st,l,d,kd=e; r0=max(0,b-st); pts=[]; bt=kd=='butter'
    if (st+d-b)<=0 or (st-b)*B>5: return
    for i in range(71): r=r0+(d-r0)*i/70; X=slide_x(r,l) if bt else (-195,195)[l]; x,y,s=pj(X,(st+r-b)*B); pts.append((x,y,s,r))
    band=lambda w,o=0,wb=0:poly([(x+(o-w*(1+wb*sin(r*8+b*2)))*s,y) for x,y,s,r in pts]+[(x+(o+w*(1+wb*sin(r*8+b*2+1)))*s,y) for x,y,s,r in pts[::-1]])
    if bt:            # a long strip of toast with a melted butter path
        for w,q in((66,0x44FFF0C0),(57,INK),(50,0xFFB8702A),(38,0xFFFFE3A8),(13,0xFFFFC02E),(5,0xFFFFF0A0)): c.drawPath(band(w),F(q))
        for j in range(int(d*7)):
            q=(j+.5)/7
            if r0<q<d: x,y,s=pj(slide_x(q,l),(st+q-b)*B); [c.drawOval(oval(x+m*26*s,y+m*2*s,4*s,2.4*s),F(0xFFDDA050)) for m in(-1,1)]
        x,y,s,_=pts[0]
        if s>.09:
            if r0>0:
                c.drawOval(oval(x,y,150*s,80*s),rad(x,y,150*s,[0xDDFFFFFF,0x88FFD84A,0x00FFD84A],[0,.4,1])); R=random.Random(int(b*12))
                for i in range(12): a=R.uniform(pi,2*pi); r=R.uniform(70,170); c.drawCircle(x+cos(a)*r,y+sin(a)*r*.7,R.uniform(4,10),F([GOLD,0xFFFFF3A0][i%2]))
            pat(c,x,y-40*s-abs(sin(b*pi*4))*(7 if r0 else 0)*s,s*1.12,b,(slide_x(r0+.1,l)-slide_x(r0,l))/14,r0>0)
        return
    for w,q,o in((58,0x33FFE08A,0),(50,INK,0),(41,0xFFE88A0C,0),(31,0xFFFFB524,0),(8,0xCCFFF2B0,-15)): c.drawPath(band(w,o,.13 if w>20 else .3),F(q))
    for j in range(int(d*3)):
        q=(j+.5)/3
        if r0<q<d: x,y,s=pj((-195,195)[l]+14*(-1)**j,(st+q-b)*B); c.drawOval(oval(x,y,7*s,5*s),F(0xAAFFE9A0))
    x,y,s,_=pts[-1]; x2,y2,s2=pj((-195,195)[l],(st+d+.55-b)*B); c.drawLine(x,y,x2,y2,S(INK,26*s)); c.drawLine(x,y,x2,y2,S(0xFFD9A05A,14*s))     # honey dipper
    for i in range(3): yy=y+(8-12*i)*s; fo(c,O(x,yy,(36,42,34)[i]*s,13*s),[0xFFC98A42,0xFFE0A85E][i%2],max(1,4*s))
    if r0>0:
        x,y,s,_=pts[0]; R=random.Random(int(b*12)); c.drawCircle(x,y-10,84,rad(x,y-10,84,[0xEEFFFFFF,0x99FFC840,0x00FFC840],[.1,.4,1]))
        for i in range(15): a=R.uniform(pi,2*pi); r=R.uniform(60,185); c.drawOval(oval(x+cos(a)*r,y+sin(a)*r*.8,R.uniform(5,11),R.uniform(7,15)),F([0xFFFFB524,GOLD,0xFFFFE9A0][i%3]))
    else: note(c,l,(st-b)*B)
# ---------- toast slippers with sleepy faces
def toastpath(k=1):
    p=skia.Path(); q=[(0,-116),(40,-142,128,-130,122,-66),(120,-36,104,-28,104,-6),(106,60,106,104,92,120),(50,136,-50,136,-92,120),(-106,104,-106,60,-104,-6),(-104,-28,-120,-36,-122,-66),(-128,-130,-40,-142,0,-116)]; p.moveTo(q[0][0]*k,q[0][1]*k)
    for a in q[1:]: p.cubicTo(*[v*k for v in a])
    p.close(); return p
SOLE=toastpath()
def breadc(c0,c1):
    inn=toastpath(.84)
    return lambda u,v:c0 if inn.contains(u*124,v*132) else c1
BREAD=[furp(SOLE,breadc(*q),7000,11,501+i,lambda u,v:(u,v),flat=.5) for i,q in enumerate(((0xFFFFE9BE,0xFFC98238),(0xFFEBAE5C,0xFF8A4A1C)))]
def _leg(c,q):
    p=poly([(-76,0),(76,0),(98,430),(-98,430)]); fo(c,p,q,7); c.save(); c.clipPath(p,True)
    for i in range(9): c.drawPath(poly([(-120,30+i*56),(120,14+i*56),(120,38+i*56),(-120,54+i*56)]),F(A(WHITE,.85)))
    c.drawRect(skia.Rect.MakeLTRB(-110,0,110,430),lin(-98,0,98,0,[0x55FFFFFF,0x00FFFFFF,0x66301030],[0,.4,1])); c.restore()
LEG=[Spr(-112,-10,112,440,2,lambda c,q=q:_leg(c,q)) for q in(0xFFB98AF0,0xFF9ADB5A)]
CUFF=furp(RR(-92,-26,92,34,30),lambda u,v:WHITE,2600,15,510)
def _butt(c): fo(c,RR(-30,-22,30,20,8),lin(0,-22,0,20,[0xFFFFF9B8,0xFFFFD03A]),5); c.drawLine(-18,-12,8,-13,S(WHITE,6))
def _jam(c): p=curve(-34,-4,-38,-26,-10,-24,6,-36,26,-20,44,-6,28,12,22,34,8,16,-6,22,-14,14,-36,16,-34,-4); fo(c,p,rad(-8,-10,48,[0xFFFF8AA8,0xFFE8305A,0xFFA81440],[0,.5,1]),5); c.drawPath(curve(-20,-8,-16,-16,-4,-17),S(0xCCFFFFFF,6))
TOP=[Spr(-44,-36,44,34,3,_butt),Spr(-52,-46,56,46,3,_jam)]
def slipper(c,l,b,hot,st=0,lift=0,sl=0):
    BREAD[0](c,0,0)
    if hot>0: BREAD[1](c,0,0,a=hot)
    for m in(-1,1):   # sleeps, wakes up on every step
        if st>.25: [c.drawLine(m*40+m*15,y-34,m*40-m*12,-24,S(INK,8)) for y in(-14,14)]
        elif lift>.3: c.drawCircle(m*40,-26,15,F(INK)); c.drawCircle(m*40-5,-32,5.5,F(WHITE)); c.drawCircle(m*40+5,-20,3,F(WHITE))
        else: c.drawPath(curve(m*40-16,-28,m*40,-14,m*40+16,-28),S(INK,7))
        c.drawOval(oval(m*68,-2,17,11),F(0xAAFF7F7A,3))
    if st>.25: c.drawOval(oval(0,8,13,8+9*st),F(0xFF7A1F2E)); c.drawOval(oval(0,14,8,5*st+1),F(0xFFFF8A9A))
    else: c.drawPath(curve(-13,0,0,13,13,0),S(INK,6))
    TOP[l](c,(-26,28)[l],-86+3*sl,1.05,(-12,10)[l])
def foot(c,l,b,hot):
    lift=0;st=0;held=0;x0=x=(-195,195)[l]
    for e in EV:
        if e[1]!=l: continue
        d=e[0]-b
        if 0<d<.42: lift=max(lift,sin(pi*cl(1-d/.42)*.72))
        if -e[2]-.45<d<=0:
            u=cl((-d-e[2])/.45)
            if -d<=e[2] and e[2]>0: st=1;held=1
            else: st=max(st,1-u**.7)
            if e[3]=='butter': x=slide_x(min(-d,e[2]),l)*(1-u)+x*u
    if b>END+3.5: lift=max(lift,groove(b)*.6)
    y=1560-48*lift-92*st; sc=1+.12*lift-.03*st; X=540+x; m=(-1,1)[l]; c.drawOval(oval(X,y+24+60*lift,136-20*lift,128),F(0x66200818,16))
    c.save(); c.translate(X,y); c.rotate(m*4+(x0-x)*.03); c.scale(sc*(1+.07*st),sc*(1-.04*st)); LEG[l](c,0,112); slipper(c,l,b,hot,st,lift,sin(b*pi*2)); CUFF(c,0,112,1,2*sin(b*pi)); c.restore()
    if b<8 and not st:     # snoring
        for i in range(3):
            u=((b*.5+i/3+l*.17)%1); text(c,"z",X+m*(70+50*u),y-110-120*u,34+26*u,WHITE,(1-u)*min(1,u*5)*cl(8-b))
# ---------- breakfast table world
def sky(c,k):
    c.drawRect(skia.Rect.MakeWH(W,HY+4),lin(0,0,0,HY,[[0xFFFF9E7A,0xFFFFC98A,0xFFFFF1C4],[0xFF2A0A1E,0xFF7A1A22,0xFFF0642A],[0xFF2FB7B0,0xFF8FE3C0,0xFFFFF3B8]][k],[0,.55,1]))
    if k!=1:       # wallpaper dots
        for j in range(11):
            for i in range(11): c.drawCircle(i*108+(54 if j%2 else 0),j*62+20,9,F(0x2BFFFFFF))
    else:          # the wires inside the toaster
        for j in range(6):
            y=70+j*96; p=skia.Path(); p.moveTo(-20,y)
            for x in range(0,1120,45): p.lineTo(x,y+(16 if x//45%2 else -16))
            c.drawPath(p,S(0x66FF7A2A,26,10)); c.drawPath(p,S(0xFFFF8A34,9)); c.drawPath(p,S(0xFFFFE08A,3))
def ground(c,k): c.drawRect(skia.Rect.MakeLTRB(0,HY,W,H),lin(0,HY+60,0,H,[[0xFFFFF6E6,0xFFFFF3E0,0xFFF7DEC8],[0xFF7A2430,0xFF5A1A2C,0xFF34101F],[0xFFF4FFF0,0xFFEFFBE6,0xFFCFEBD0]][k],[0,.4,1]))
def hills(c,k):      # pancake hills, a milk carton mountain and a tea pot
    dk=lambda q:mix(q,0xFF5A1020,.55) if k==1 else q
    def stack(x,n,w):
        for i in range(n): y=HY+10-i*26; fo(c,RR(x-w+i*5,y-28,x+w-i*5,y,14),lin(0,y-28,0,y,[dk(0xFFFFE0A0),dk(0xFFD98F3E)]),4)
        y=HY+10-n*26; w-=n*5; p=curve(x-w*.9,y,x-w,y-16,x,y-18,x+w,y-16,x+w*.9,y,x+w*.8,y+40,x+w*.62,y+8,x+w*.4,y+4,x+w*.3,y+60,x+w*.12,y+6,x-w*.3,y+2,x-w*.4,y+44,x-w*.56,y+8,x-w*.8,y+2,x-w*.9,y); c.drawPath(p,F(dk(0xFFB85A14))); fo(c,RR(x-22,y-42,x+22,y-12,7),dk(0xFFFFE24E),4)
    stack(70,7,104); stack(1012,5,120)
    x=212; fo(c,poly([(x-44,HY+10),(x-44,HY-130),(x-26,HY-176),(x+26,HY-176),(x+44,HY-130),(x+44,HY+10)]),lin(x-44,0,x+44,0,[dk(WHITE),dk(0xFFBFD8EE)]),5); fo(c,RR(x-30,HY-200,x+30,HY-172,5),dk(0xFF5AA6F0),4); c.drawRect(skia.Rect.MakeLTRB(x-44,HY-96,x+44,HY-52),F(dk(0xFF5AA6F0))); text(c,"MILK",x,HY-62,30,dk(WHITE))
    x=872; h=curve(x+50,HY-90,x+104,HY-96,x+84,HY-30,x+40,HY-24); c.drawPath(h,S(INK,24)); c.drawPath(h,S(dk(0xFF58B8A8),13)); q=rad(x-16,HY-80,110,[dk(0xFFB8F0E0),dk(0xFF58B8A8),dk(0xFF2A7A78)],[0,.5,1]); fo(c,O(x,HY-52,66,62),q,5); fo(c,RR(x-34,HY-124,x+34,HY-106,8),dk(0xFF7FD6C6),4); fo(c,O(x,HY-134,11,11),dk(GOLD),4); [c.drawCircle(x+a,HY+o,7,F(dk(WHITE))) for a,o in((-30,-60),(0,-50),(30,-62))]
BG=[[surf(lambda c:f(c,k)) for k in(0,1,2)] for f in(sky,ground,hills)]
def bg(c,i,hy,pt):
    c.drawImage(BG[i][0],0,0)
    for a,k in((hy,1),(pt,2)):
        if a>0: c.drawImage(BG[i][k],0,0,skia.SamplingOptions(),skia.Paint(Alphaf=a))
def cloth(c,b,hy,pt):   # checkered table cloth rushing by
    p=skia.Path(); w=250; n=math.floor(b)
    for i in range(-2,12):
        a0,a1=max(-.5,(n+i-b)*B),(n+i+1-b)*B
        if a1<=-.5: continue
        _,y0,s0=pj(0,a0); _,y1,s1=pj(0,a1); m=int(580/(w*s1))+2
        for j in range(-m,m):
            if (j+n+i)%2 or -2<=j<1: continue
            X=j*w; p.moveTo(540+X*s0,y0); p.lineTo(540+(X+w)*s0,y0); p.lineTo(540+(X+w)*s1,y1); p.lineTo(540+X*s1,y1); p.close()
    q=pick([0xFFFF6F61,0xFFB02A2A,0xFF2FB98F],hy,pt); c.drawPath(p,lin(0,HY+70,0,HY+330,[A(q,0),A(q,.9)]))
def cream(c,b,hy,pt):   # whipped cream on the horizon
    q,z=pick([0xFFFFFDF4,0xFF8A2A30,0xFFFFFFFF],hy,pt),pick([0xFFF3D9C0,0xFF5A1626,0xFFC8EBDD],hy,pt); R=random.Random(4); L=[(i*62-20,HY+34+R.uniform(-8,10),R.uniform(44,60)) for i in range(19)]
    for dy,r_,cc in((0,6,INK),(8,0,z),(0,-3,q)):
        for i,(x,y,r) in enumerate(L): k=3*sin(b*pi+i); c.drawOval(oval(x,y+dy+k,r+r_,r*.72+r_),F(cc))
    c.drawRect(skia.Rect.MakeLTRB(0,HY+36,W,HY+66),F(z)); c.drawPath(curve(0,HY+66,540,HY+76,1080,HY+66),S(q,14))
def toastface(c,x,y,s,rot,b,face=1,sq=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s*(1+sq),s*(1-sq)); TS(c,0,0)
    for m in(-1,1): c.drawPath(curve(m*36-14,-8,m*36,-26,m*36+14,-8),S(INK,8)) if face else (c.drawCircle(m*36,-16,10,F(INK)),c.drawCircle(m*36-3,-20,4,F(WHITE))); c.drawOval(oval(m*64,8,14,9),F(0xAAFF7F6A))
    c.drawPath(curve(-20,6,0,12,20,6,16,36,0,38,-16,36,-20,6),F(0xFF7A1F2E)) if face else c.drawPath(curve(-10,8,0,18,10,8),S(INK,6)); c.restore()
def _ts(c): fo(c,toastpath(),0xFFC07830,7); c.drawPath(toastpath(.84),rad(-20,-30,190,[0xFFFFEFC4,0xFFF6CD86,0xFFD99A4A],[0,.6,1]))
TS=Spr(-140,-150,140,145,1.5,_ts)
def toaster(c,b,hy,pt):
    pf=puff(b); bo=groove(b); u=b-MID; hot=max(hy,pf); down=ss(b,MODE[0]-.5,MODE[0]+.2)*(1-ss(b,MID-.05,MID+.15)); sh=sin(b*40)*6*pf; c.save(); c.translate(540+sh,HY+30)
    if hot>0: c.drawCircle(0,-180,470,rad(0,-180,470,[A(0xFFFFD060,.75*hot),A(0xFFFF7A20,.4*hot),0x00FF7A20],[0,.5,1]))
    for m in(-1,1):      # two friends living inside
        rise=(52+16*(bo if m>0 else groove(b+.5)))*(1-down)+4*down; rot=m*3
        if u>=0: k=abs(sin(pi*(b*.5+(0 if m<0 else .5)))); rise=70+(150*k if u>1.2 else 300*sin(pi*cl(u/1.2+.0))); rot=m*(4+12*k)
        toastface(c,m*116,-232-rise,.86,rot,b,u>=0 or hy>.5)
    sq=.02*(1-bo); c.scale((1+sq)*(1+.10*pf),(1-sq)*(1+.04*pf)); q=mix(pick([0xFF43C6B8,0xFFF0502E,0xFFFFB93C],hy,pt),0xFFFFD04A,.45*pf)
    c.drawPath(RR(272,-232,296,-60,10),S(INK,14)); c.drawPath(RR(272,-232,296,-60,10),F(0xFF4A2A3C)); ky=-212+130*down; fo(c,RR(258,ky-20,334,ky+20,16),[0xFF7A3CE0,0xFFFFE066][down>.5],7)
    p=RR(-274,-292,274,70,92); fo(c,p,rad(-90,-230,520,[mix(q,WHITE,.6),q,mix(q,INK,.5)],[0,.45,1]),10); c.save(); c.clipPath(p,True); c.drawRect(skia.Rect.MakeLTRB(-280,-40,280,-22),F(A(WHITE,.35))); c.drawPath(curve(-236,-150,-236,-250,-150,-262),S(0xBBFFFFFF,15)); c.restore()
    fo(c,RR(-226,-312,226,-274,18),lin(0,-312,0,-274,[0xFFFFFFFF,0xFFB8C0D0]),7); c.drawPath(RR(-200,-303,200,-287,8),F(mix(INK,0xFFFFA030,hot)))
    bl=b%8>7.75 and not frozen(b); ic=0xFF7A4AC8
    for m in(-1,1):
        if pt>.5 and not frozen(b): c.drawPath(curve(m*110-32,-140,m*110,-186,m*110+32,-140),S(INK,13))
        elif pf>.55: [c.drawLine(m*110+m*28,-162+y,m*110-m*22,-162,S(INK,12)) for y in(-20,20)]
        elif b<7: eye(c,m*110,-160,36,40,.45+.25*bo,(0,.5),ic,q); c.drawPath(curve(m*110-44,-182,m*110,-212,m*110+44,-182,m*110+40,-160,m*110,-166,m*110-40,-160,m*110-44,-182),F(mix(q,INK,.22)))
        else: eye(c,m*110,-160,36,42,.05 if bl else 1,(0,.45),ic,q,0,1 if frozen(b) else 0)
        c.drawOval(oval(m*(182),-104,34+18*pf,20+12*pf),F(A(0xFFFF6F7A,.75)))
    if frozen(b): c.drawOval(oval(0,-100,17,19),F(0xFF7A1F2E))
    elif pf>0 and pt<.5: z=curve(-44,-92,-33,-108,-22,-92,-11,-76,0,-92,11,-108,22,-92,33,-76,44,-92); c.drawPath(z,S(INK,11))
    elif hy>.5 or pt>.5: k=.55+.45*bo; o=curve(-62,-118,0,-102,62,-118,52,-118+66*k,0,-116+72*k,-52,-118+66*k,-62,-118); fo(c,o,0xFF7A1F2E,5); c.drawOval(oval(0,-116+52*k,26,12*k),F(0xFFFF8AA0))
    else: c.drawPath(curve(-52,-112,0,-70,52,-112),S(INK,11))
    c.restore()
    if hot>0 or b<MODE[0]:     # steam
        for i in range(7):
            v=(b*.22+i/7)%1; x=540+(-1)**i*(70+i*22)+22*sin(v*7+i); y=HY-290-230*v; c.drawCircle(x,y,22+46*v,F(A(pick([WHITE,0xFFFFB070,WHITE],hy,pt),(.20+.35*pf)*(1-v)*min(1,v*6)),10))
# roadside treats
def _cup(c):
    fo(c,poly([(-46,-70),(46,-70),(32,0),(-32,0)]),lin(-46,0,46,0,[0xFFFF9AC0,0xFFD94A86]),4); [c.drawLine(x,-66,x*.72,-4,S(0x66801040,4)) for x in(-28,-10,10,28)]
    fo(c,curve(-56,-68,-70,-104,-36,-108,-40,-140,-8,-138,0,-164,10,-138,42,-138,36,-108,70,-102,56,-68,0,-54,-56,-68),rad(-16,-118,80,[WHITE,0xFFFFF0DC,0xFFE8C0A8],[0,.5,1]),4); fo(c,O(0,-162,14,14),RED,4); [c.drawCircle(x,y,4.5,F(q)) for x,y,q in((-30,-92,GRAPE),(6,-102,LIME),(30,-88,GOLD),(-8,-78,0xFF4FB8F0))]
def _mug(c):
    p=curve(40,-84,92,-86,84,-30,38,-24); c.drawPath(p,S(INK,23)); c.drawPath(p,S(0xFF5AA6F0,13)); fo(c,RR(-52,-112,52,0,20),lin(-52,0,52,0,[0xFF9ACBFF,0xFF4A96E6,0xFF2F68B0]),4); fo(c,O(0,-110,50,14),0xFF6B3A22,4); heart(c,0,-52,22,WHITE)
def _jar(c):
    fo(c,RR(-46,-112,46,0,18),lin(-46,0,46,0,[0xFFFF7A9A,0xFFE02A58,0xFF98123C]),4); fo(c,RR(-50,-136,50,-106,8),WHITE,4); c.save(); c.clipPath(RR(-50,-136,50,-106,8),True); [c.drawRect(skia.Rect.MakeLTRB(x,-136,x+12,-106),F(0xFFFF6F61)) for x in range(-50,60,24)]; c.restore(); fo(c,RR(-34,-80,34,-26,8),CREAM,3); fo(c,O(0,-53,15,15),RED,3)
def _egg(c):
    fo(c,curve(-34,-46,-28,0,0,0,28,0,34,-46),lin(-34,0,34,0,[0xFFFFE07A,0xFFE09A28]),4); fo(c,O(0,-72,34,46),rad(-10,-90,60,[WHITE,0xFFFFEAD2,0xFFD8A888],[0,.5,1]),4); fo(c,curve(-36,-52,0,-40,36,-52,34,-38,0,-28,-34,-38,-36,-52),0xFFF2B53A,3); [c.drawCircle(m*11,-84,4,F(INK)) for m in(-1,1)]; c.drawPath(curve(-6,-74,0,-67,6,-74),S(INK,3.5))
def _straw(c):
    fo(c,curve(-50,-84,-46,-20,0,0,46,-20,50,-84,30,-110,0,-98,-30,-110,-50,-84),rad(-16,-76,84,[0xFFFF9A8A,RED,0xFFAA1830],[0,.5,1]),4); [c.drawOval(oval(x,y,3,5),F(0xFFFFE08A)) for x,y in((-28,-70),(-8,-78),(14,-70),(32,-76),(-20,-46),(4,-50),(24,-46),(-6,-24),(12,-26))]; fo(c,poly([(-36,-112),(-14,-100),(0,-84),(14,-100),(36,-112),(10,-118),(0,-132),(-10,-118)]),0xFF5CC24A,3)
OB=[Spr(-110,-190,110,16,2,q) for q in(_cup,_mug,_jar,_egg,_straw)]
R=random.Random(21); OBJ=[(sg*(650+R.random()**1.3*2200),R.uniform(0,8),R.randrange(5),R.uniform(.9,1.45)) for sg in(-1,1) for _ in range(24)]
FL=[(R.uniform(0,W),R.uniform(0,1500),R.uniform(40,120),R.uniform(4,10),R.randrange(5)) for _ in range(54)]
RAIN=[(R.uniform(0,W),R.uniform(0,1900),R.uniform(210,330),R.uniform(.34,.6),i%4) for i in range(26)]
def gobj(c,t):
    for tau,X,kd,sz in sorted((((z-t)%8-.42,X,kd,sz) for X,z,kd,sz in OBJ),reverse=True):
        x,y,s=pj(X,tau); r=sz*s*1.15
        if -300<x<W+300 and s>.09: c.drawOval(oval(x,y,72*r,15*r),F(0x44302030)); OB[kd](c,x,y,r,0,a=cl((8-.42-tau)*2))
MAC=[PINK,0xFF8FE0B0]
def track(c,b,hy,pt):   # chocolate road with macaron edges
    k=(H-HY)/(YH-HY); hw=430; c.drawPath(poly([(540,HY),(540-(hw+30)*k,H),(540+(hw+30)*k,H)]),F(INK)); T=poly([(540,HY),(540-hw*k,H),(540+hw*k,H)]); w0=pick([0xFF7A4430,0xFF4A1820,0xFF8A5038],hy,pt); w1=pick([0xFF945640,0xFF6A2424,0xFFA86648],hy,pt); dk=pick([0xFF56291E,0xFFFF7A24,0xFF6A3626],hy,pt); c.drawPath(T,F(w0)); c.save(); c.clipPath(T,True)
    for i in range(-3,30):
        a=(i/2-(b%1))*B; z=a+B/2
        if z<-.5 or a>6.6: continue
        _,ya,sa=pj(0,max(a+.02,-.5)); _,yb,sb=pj(0,z-.02)
        for j in range(-3,3): x0,x1=j*143+12,j*143+131; c.drawPath(poly([(540+x0*sa,ya),(540+x1*sa,ya),(540+x1*sb,yb),(540+x0*sb,yb)]),F(w1))
        c.drawLine(540-hw*sa,pj(0,max(a,-.5))[1],540+hw*sa,pj(0,max(a,-.5))[1],S(A(dk,cl(sa*3)),max(.6,6*sa)))
    for m,cc in((-1,GRAPE),(1,LIME)): c.drawPath(poly([(540,HY),(540+m*85*k,H),(540+m*305*k,H)]),lin(0,HY,0,H,[A(cc,.72),A(cc,.40)])); [c.drawLine(540,HY,540+m*q*k,H,S(0x99FFFFFF,4)) for q in(85,305)]
    c.restore(); n=math.floor(b)
    for i in range(33,-3,-1):
        a=(i/2-(b%1))*B
        if a<-.48 or a>7: continue
        x,y,s=pj(hw+20,a); cc=pick([MAC[i%2],[0xFFFFA040,0xFFFF6030][i%2],MAC[i%2]],hy,pt); w=max(.8,4*s)
        for m in(-1,1): X=540+m*(x-540); fo(c,RR(X-34*s,y-44*s,X+34*s,y+8*s,20*s),cc,w); c.drawRect(skia.Rect.MakeLTRB(X-35*s,y-24*s,X+35*s,y-12*s),F(CREAM)); c.drawLine(X-16*s,y-35*s,X+4*s,y-36*s,S(0xAAFFFFFF,5*s))
    for i in range(0,14): q=n+i; x,y,s=pj(hw,(q-b)*B); st=q%4==0; c.drawLine(1080-x,y,x,y,S(A(WHITE,(.8 if st else .28)*cl(1.3-(q-b)*B*.2)),(8 if st else 4)*min(s,1.6)))
# ---------- dancers: a hamster cook and a chick in an egg shell
HA,HL=0xFFE8A24E,0xFFFFF3E2; CK=0xFFFFDC3E
H_H=furp(O(0,0,140,112),lambda u,v:HL if (abs(u)<.10 and v<.1) or v>.22+.25*(1-abs(u)) or (abs(u)>.62 and v>.0) else HA,6400,18,601); H_E=furp(O(0,0,36,38),lambda u,v:0xFFFFB0A8 if u*u+(v-.15)**2<.34 else HA,1100,12,602); H_B=furp(O(0,0,104,98),lambda u,v:HL if (u/.66)**2+((v-.05)/.8)**2<1 else HA,4200,17,603); H_P=furp(O(0,0,26,24),lambda u,v:0xFFFFC9B0,500,8,604); H_F=furp(O(0,0,36,20),lambda u,v:0xFFFFC9B0,500,8,605)
C_H=furp(O(0,0,126,118),lambda u,v:CK,6200,20,611); C_W=furp(O(0,0,34,62),lambda u,v:0xFFFFCB22,1300,16,612,lambda u,v:(u*.4,1)); C_T=furp(O(0,0,12,34),lambda u,v:0xFFFFC21E,300,14,613,lambda u,v:(u,-1))
def _hat(c):
    fo(c,skia.Op(skia.Op(O(-46,-62,42,36),O(46,-62,42,36),skia.kUnion_PathOp),skia.Op(O(0,-80,50,42),RR(-62,-60,62,0,8),skia.kUnion_PathOp),skia.kUnion_PathOp),rad(-20,-84,130,[WHITE,0xFFFFF8F0,0xFFC8C0DC],[0,.55,1]),6); [c.drawLine(x,-46,x*.95,-24,S(0x55605080,5)) for x in(-26,0,26)]; fo(c,RR(-66,-22,66,8,10),RED,5)
HAT=Spr(-100,-136,100,20,2,_hat)
def _shell(c,top):
    Z=[(-112+i*28,(0 if i%2 else -26)) for i in range(9)]; p=skia.Path(); p.moveTo(*Z[0]); [p.lineTo(*z) for z in Z[1:]]
    if top: p.cubicTo(104,-90,50,-128,0,-128); p.cubicTo(-50,-128,-104,-90,-112,-26)
    else: p.cubicTo(112,70,66,118,0,118); p.cubicTo(-66,118,-112,70,-112,-26)
    p.close(); fo(c,p,rad(-34,-40 if top else 10,190,[WHITE,0xFFFFF1E0,0xFFD9B8A6],[0,.5,1]),6); [c.drawOval(oval(x,y*(-1 if top else 1),r,r*.8),F(0x6679C7E8)) for x,y,r in((-54,48,13),(20,80,10),(58,40,15),(-10,34,8))]
SHL=[Spr(-126,-142,126,132,2,lambda c,q=q:_shell(c,q)) for q in(0,1)]
def dancer(c,who,b,hy,pt):
    fz=frozen(b); bo=groove(b); sw=0 if fz else sin(pi*b); x=(128,950)[who]; upa=int(b//4)%2 or hy>.5 or pt>.5; bl=b%8>7.75; c.drawOval(oval(x,992,108-18*bo,20),F(0x55402030)); c.save(); c.translate(x,987-28*bo); c.rotate((9 if fz else 8*sw)*(1 if who else -1)); c.scale(1+.04*(1-bo),.96+.06*bo)
    if who==0:
        for m in(-1,1): H_F(c,m*42,-12-max(0,m*sw)*16)
        H_B(c,0,-96,.95); fo(c,curve(-62,-118,0,-98,62,-118,70,-40,48,-22,0,-12,-48,-22,-70,-40,-62,-118),lin(0,-110,0,-10,[0xFFFFFFFF,0xFFD9E6F4]),4); heart(c,0,-58,17,RED)
        for m in(-1,1):
            u=1 if upa or fz else .35+.5*m*sw; hx,hh=m*(104+8*bo),-112-96*u-14*sw*m; limb(c,m*64,-140,m*104,-130,hx,hh,HA,28)
            if m>0: c.save(); c.translate(hx,hh); c.rotate(10+20*sw); c.drawLine(0,10,0,-54,S(INK,15)); c.drawLine(0,10,0,-54,S(0xFFD99A52,8)); fo(c,RR(-19,-108,19,-50,9),0xFFD99A52,4); [c.drawLine(x_,-98,x_,-62,S(INK,4)) for x_ in(-6,6)]; c.restore()
            H_P(c,hx,hh)
        c.save(); c.translate(0,-226); c.rotate(5*sw); c.scale(.84,.84)
        for m in(-1,1): H_E(c,m*94,-88,1,m*14)
        H_H(c,0,0); HAT(c,0,-94,1.02,-5)
        for m in(-1,1): eye(c,m*54,-16,22,27,.05 if bl and not fz else 1,(.4,.2),0xFF6A3A2A,HA,0,fz*1.0); c.drawOval(oval(m*94,26,24,16),F(0x99FF7F7A,5))
        c.drawPath(curve(-10,14,0,10,10,14,4,26,0,26,-4,26,-10,14),F(0xFFF0687E))
        if bo>.4 or fz: c.drawOval(oval(0,48,15,14*max(bo,.7*fz)),F(0xFF7A1F2E))
        else: c.drawPath(curve(-20,34,-9,48,0,34,9,48,20,34),S(0xFF3A1822,5))
        fo(c,RR(-9,35,9,49,3),WHITE,2.5) if not fz else None; c.restore()
    else:
        for m in(-1,1): yy=-max(0,m*sw)*14; [(c.drawLine(m*34,-20+yy,m*34+a,yy,S(INK,13)),c.drawLine(m*34,-20+yy,m*34+a,yy,S(0xFFFF9A2E,7))) for a in(-16,0,16)]
        for m in(-1,1): c.save(); c.translate(m*92,-166); c.scale(m,1); c.rotate(-20-(100+24*sw if upa or fz else 40*bo)); C_W(c,0,50); c.restore()
        for a in(-22,0,22): C_T(c,a*.5,-306-10*max(0,bo-.3),1,a)
        C_H(c,0,-188,.98)
        for m in(-1,1): eye(c,m*46,-204,21,26,.05 if bl and not fz else 1,(-.4,.2),0xFF4A3A2A,CK,0,fz*1.0); c.drawOval(oval(m*84,-168,20,13),F(0x99FF7F5A,5))
        k=max(bo*.8,fz*1.0); c.drawPath(curve(-18,-172+10*k,0,-148+26*k,18,-172+10*k),F(0xFFD9701E)); c.drawPath(curve(-25,-174,0,-196,25,-174,10,-158,0,-156,-10,-158,-25,-174),lin(0,-194,0,-156,[0xFFFFC85A,0xFFFF8E22]))
        SHL[0](c,0,-98,1); hh=-286-26*bo-60*pt*bo; SHL[1](c,0,hh+22,.72,8*sw+6) if not fz else SHL[1](c,0,-330,.72,16)
    c.restore()
def fx(c,b):
    for i,(st,l,d,kd) in enumerate(EV):
        for q in sorted({st,st+d}):
            u=(b-q)*B/.5
            if not 0<=u<1: continue
            x=540+(slide_x(q-st,l) if kd=='butter' else (-195,195)[l]); col=LC[l]; e=1-(1-u)**3; c.drawOval(oval(x,YH,116+140*e,62+78*e),S(A(WHITE,1-u),20*(1-u)+2)); c.drawOval(oval(x,YH,116+66*e,62+36*e),S(A(col,1-u),14*(1-u)+1)); Q=random.Random(i)
            for k in range(17):    # crumbs, sprinkles and stars
                an=Q.uniform(pi*1.06,pi*1.94); v=Q.uniform(140,370); px,py=x+cos(an)*v*e,YH+sin(an)*v*e+280*u*u; r=Q.uniform(9,19)*(1-u*.6); a=1.5*(1-u)
                if k%4==0: star(c,px,py,r*1.5,A(GOLD,a),u*5+k)
                elif k%4==1: g=u*7+k; c.drawLine(px-cos(g)*r,py-sin(g)*r,px+cos(g)*r,py+sin(g)*r,S(A([PINK,WHITE,0xFF7FF0E0][k%3],a),9))
                else: c.drawPath(O(px,py,r*.8,r*.65),S(A(INK,a*.6),4)); c.drawPath(O(px,py,r*.8,r*.65),F(A([0xFFF0B050,0xFFFFE2A0][k%2],a)))
            if u<.16: c.drawOval(oval(x,YH,116,62),F(A(WHITE,.7*(1-u/.16))))
CALL=[(8,3.6,"WARM UP YOUR TOES!","left, right, on the beat"),(16,3.6,"STOMP THE SNACKS!",0),(24,3.6,"SWING IT!",0),(32,3.6,"STICKY HONEY!","keep your foot down"),(40,3.5,"TOAST HOP!",0),(48,3.5,"DOUBLE TAPS!","same foot, two times"),(52,2.8,"BOTH FEET STUCK!",0),
(56,3.7,"SLIDE THE BUTTER!","move your foot with it"),(72,3.6,"INSIDE THE TOASTER!",0),(76,3.4,"TOO HOT TO STOP!",0),(80,3.7,"BUTTER + TAP!","one foot slides, one foot taps"),(88,3.4,"EXTRA CRISPY!",0),(96,3.9,"TURN UP THE HEAT!",0),(104,3.6,"TOAST LAUNCH!",0),(108,3.6,"BREAKFAST RUSH!",0),(114,2,"FREEZE!","don't move a toe"),(116,3.6,"GO GO GO!",0),(124,3.6,"CRUNCH TIME!",0),(130,2,"FREEZE!","not even a crumb"),(132,3.6,"LAST BITES!",0)]
LOGO=[("TOASTY ",GOLD),("TOES",0xFFFF9AC0)]; LN="TOASTY TOES"
def logo(c,x,y,size,a=1):
    f=skia.Font(TF,size); w=f.measureText(LN); x0=x-w/2
    for dy in(size*.06,0): c.drawString(LN,x0,y+dy,f,S(A(INK,a),size*.24))
    for s,q in LOGO: c.drawString(s,x0,y,f,F(A(q,a))); x0+=f.measureText(s)
def hud(c,b,hy,hot):
    e0=END+1; end=b>=e0
    if b<8 or end:
        u=b+1.2 if b<8 else b-e0; k=back(u*1.4)*(1+.025*abs(cos(pi*b))); a=1-cl((b-7.4)/.6) if b<8 else 1; c.save(); c.translate(540,(232 if b<8 else 200)); c.rotate(-3+1.5*sin(b*pi/2)); c.scale(k,k); logo(c,0,50,140,a); c.restore()
        if end:
            if b>e0+.7: k=back((b-e0-.7)*1.6); c.save(); c.translate(540,372); c.scale(k,k); text(c,"HOW CRISPY WERE YOU?",0,0,92,WHITE,maxw=940); c.restore()
            if b>e0+1.5: text(c,f"max is {combo(999)[0]} - comment your combo",540,450,58,GOLD,cl(b-e0-1.5))
        else: text(c,"wake up your feet!",540,392,84,WHITE,a)
    else:
        logo(c,540,178,64,cl(b-8)); n,la=combo(b)
        if n>1: k=1+.22*max(0,1-(b-la)*2.5); c.save(); c.translate(540,238); c.scale(k,k); text(c,f"COMBO {n}",0,10,54,WHITE); c.restore()
    big=None
    if 4<=b<8: i=int(b-4); big=(["3","2","1","DING!"][i],b-4-i,i)
    if CD<=b<MID: i=int(b-CD); big=(str(8-i),b-CD-i,i)
    if big:       # a fried egg counts down
        s,u,i=big; k=back(u*3)*(1-.12*u); c.save(); c.translate(540,820); c.scale(k,k); p=skia.Path()
        for j in range(61): an=j*2*pi/60; r=212*(1+.09*sin(an*3+i)+.06*sin(an*5+i*2)); q=(cos(an)*r,sin(an)*r*.92); p.moveTo(*q) if j==0 else p.lineTo(*q)
        p.close(); fo(c,p,rad(-40,-60,280,[WHITE,0xFFFFFBF0,0xFFE8D6C8],[0,.65,1]),9); fo(c,O(0,0,128,122),rad(-36,-40,200,[0xFFFFE25A,0xFFFFA81E,0xFFE8740A],[0,.55,1]),6); c.drawPath(curve(-92,-34,-78,-78,-34,-94),S(0xCCFFFFFF,12)); text(c,s,0,(56 if len(s)<3 else 26),(160 if len(s)<2 else 74),WHITE); c.restore()
    for st,d,s,sub in CALL:
        u=b-st
        if 0<=u<d:
            k=back(u*2.6)*(1+.03*abs(cos(pi*b))); a=1-cl((u-d+.4)/.4); c.save(); c.translate(540,346); c.rotate(2*sin(pi*b) if not frozen(b) else 0); c.scale(k,k); text(c,s,0,30,132 if s!="FREEZE!" else 138,GOLD if s!="FREEZE!" else 0xFF8FF0FF,a,maxw=900); c.restore()
            if sub: text(c,sub,540,446,54,WHITE,a*cl(u*2),maxw=900)
    f0=64
    if f0<=b<f0+7:
        k=back((b-f0)*2)*(1-cl((b-f0-6.6)/.4)); pr=b>=f0+4; k*=.92 if f0+4<=b<f0+4.3 else 1; c.save(); c.translate(540,346); c.scale(max(k,.01),max(k,.01)); fo(c,RR(-330,-68,330,68,68),0xFF6A5A7A if pr else 0xFFFF3F6E,10); c.drawPath(RR(-290,-54,290,-32,11),F(0x44FFFFFF)); text(c,"FOLLOWING" if pr else "+ FOLLOW",0,30,88,WHITE,maxw=560); v=1-cl((b-f0-1.8)/2)
        if b>f0+1.8: c.save(); c.translate(262+90*v,96+120*v); c.rotate(-16); c.scale(.58,.58); slipper(c,0,b,0,1 if pr else 0,0 if pr else 1); c.restore()
        c.restore()
        if b<f0+4: text(c,"tap it for x2 combo",500,476,54,WHITE,cl((b-f0-.5)*2),maxw=640)
    if X2[0]<=b<X2[1]+.5:
        q=X2[0]; u=cl((b-q-1.6)/.6); u=u*u*(3-2*u); k=back((b-q)*3)*(1.0-.62*u)*(1+.05*abs(cos(pi*b)))*(1-cl(b-X2[1]+.5)); x=540+425*u; y=790-625*u; c.save(); c.translate(x,y); c.scale(max(k,.01),max(k,.01)); star(c,0,0,270,INK,b*.3,.74); star(c,0,0,250,0xFFFF3F6E,b*.3,.74); star(c,0,0,200,GOLD,b*.3,.78); text(c,"X2",0,62,170,WHITE); c.restore()
def parachute(c,x,y,s,b,i):
    c.save(); c.translate(x,y); c.scale(s,s); c.rotate(10*sin(b*.9+i))
    for m in(-1,-.35,.35,1): c.drawLine(m*104,-200,m*40,-90,S(0xAA3A1A2C,5))
    p=curve(-120,-196,-110,-310,0,-310,110,-310,120,-196,90,-222,60,-196,30,-222,0,-196,-30,-222,-60,-196,-90,-222,-120,-196); fo(c,p,[GRAPE,PINK,LIME,GOLD][i%4],6); c.drawPath(curve(-86,-236,-70,-284,-20,-292),S(0x99FFFFFF,11)); c.restore()
def frame(c,n):
    t=n/FPS; b=t/B; hy=hyper(b); pt=party(b); hot=ss(b,MODE[0],MID-2); c.save(); z=0
    for q in BOTH+[MID]:
        if b>=q: z=max(z,(2 if q==MID else 1)*(1-cl((b-q)*2)))
    k=1+.018*z; c.translate(540,900); c.scale(k,k); c.translate(-540,-900); bg(c,0,hy,pt)
    if hy<1:                           # the sun is a fried egg
        for i in range(4):             # whipped cream clouds
            x=(i*390+t*(9+i*3))%1560-220; y=110+(i*137)%250; s=.6+.13*(i%3); [c.drawOval(oval(x+p_*s,y+q*s,r*s,r*.72*s),F(A(WHITE,.8*(1-hy)))) for p_,q,r in((-62,8,46),(0,-14,66),(66,8,50),(0,18,80))]
        x,y=892,176; c.save(); c.translate(x,y); c.rotate(b*3); p=skia.Path()
        for j in range(61): an=j*2*pi/60; r=104*(1+.10*sin(an*3)+.07*sin(an*5)); q=(cos(an)*r,sin(an)*r); p.moveTo(*q) if j==0 else p.lineTo(*q)
        p.close(); c.drawCircle(0,0,210,rad(0,0,210,[A(0xFFFFFFE0,.7*(1-hy)),0x00FFFFE0])); c.drawPath(p,F(A(WHITE,1-hy))); c.restore(); c.drawCircle(x,y,47,F(A(0xFFFFB020,1-hy))); c.drawOval(oval(x-14,y-18,14,9),F(A(0xFFFFEBA0,1-hy)))
    bg(c,2,hy,pt); toaster(c,b,hy,pt); bg(c,1,hy,pt); cloth(c,b,hy,pt); cream(c,b,hy,pt); gobj(c,t); track(c,b,hy,pt)
    held=[any(e[1]==l and e[3]=='hold' and e[0]<=b<e[0]+e[2] for e in EV) for l in(0,1)]; [ring(c,l,b,held[l]) for l in(0,1)]; seen=set()
    for e in sorted(EV,key=lambda e:-e[0]):
        d=(e[0]-b)*B
        if e[2]: trail(c,e,b)
        elif 0<d<5:
            if e[0] in BOTH and e[0] not in seen: seen.add(e[0]); link(c,d)
            note(c,e[1],d)
    if pt>0:                           # breakfast comes down by parachute
        for i,(x,y,v,s,q) in enumerate(RAIN):
            yy=y+v*(b-MID)*B-2000; yy=yy if yy<1150 else (yy-1150)%1480-330; a=cl((1100-yy)/200)
            if a<=0 or yy<-130 or 250<x<830: continue
            x+=20*sin(b*.9+i); c.saveLayerAlpha(None,int(255*a)) if a<1 else c.save(); parachute(c,x,yy,s,b,i)
            if q==0: DON(c,x,yy-20*s,s*1.5,8*sin(b+i))
            elif q==2: WAF(c,x,yy-20*s,s*1.5,8*sin(b+i))
            else: toastface(c,x,yy,s*.72,8*sin(b+i),b,1)
            c.restore()
    dancer(c,0,b,hy,pt); dancer(c,1,b,hy,pt); fx(c,b); foot(c,0,b,hot); foot(c,1,b,hot)
    for i,(x,y,v,r,q) in enumerate(FL):   # flying sprinkles, glowing sparks in the toaster
        yy=1500-(y+v*(1+1.2*(hy>.5))*t)%1500; X=x+26*sin(t*1.2+i); a=cl(yy/200)*.8
        if hy>0: c.drawCircle(X,yy,r*3,rad(X,yy,r*3,[A(0xFFFFC040,.8*a*hy),0x00FF7A20])); c.drawCircle(X,yy,r*.6,F(A(0xFFFFF0B0,a*hy)))
        if hy<1: g=t+i; c.drawLine(X-cos(g)*r,yy-sin(g)*r,X+cos(g)*r,yy+sin(g)*r,S(A([WHITE,PINK,GOLD,0xFFB98AFF,0xFF7FE8D0][q],a*(1-hy)),6))
    if frozen(b): c.drawRect(skia.Rect.MakeWH(W,H),F(0x2A9FE8FF))
    c.restore()
    if MID<=b<MID+2: c.drawRect(skia.Rect.MakeWH(W,H),F(A(0xFFFFF4D0,.4*(1-(b-MID)/2))))
    hud(c,b,hy,hot)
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
