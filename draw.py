from plush import *
from chart import *
import sys,subprocess,os
HY=640; YH=1310; K=1.6; INK=0xFF1A1030; GOLD=0xFFFFC83D; WHITE=0xFFFFFFFF; PINK=0xFFFF5C9E; BLUE=0xFF3FA9FF; GREEN=0xFF4FD67A; LC=[PINK,BLUE]; LV=[0xFF4FD67A,0xFFFFB02E,0xFFFF4545]
def pj(X,tau): s=1/(1+K*max(-.5,tau)); return W/2+X*s,HY+(YH-HY)*s,s
def fo(c,p,col,w=8): c.drawPath(p,S(INK,w*2)); c.drawPath(p,col if isinstance(col,skia.Paint) else F(col))
def surf(fn): s=skia.Surface(W,H); fn(s.getCanvas()); return s.makeImageSnapshot()
def tri(v,a,z): return mix(mix(v[0],v[1],a),v[2],z)
# ---------- toe buttons with a letter: pink L, blue R
def _btn(l):
    def dr(c):
        col=LC[l]; c.drawOval(oval(0,22,98,56),F(INK)); c.drawOval(oval(0,18,90,49),F(mix(col,INK,.5))); c.drawOval(oval(0,0,98,57),F(INK)); c.drawOval(oval(0,0,90,50),rad(-26,-20,130,[mix(col,WHITE,.5),col,mix(col,INK,.25)],[0,.5,1])); c.drawOval(oval(0,0,70,37),S(A(WHITE,.55),4)); c.drawPath(curve(-66,-14,-44,-36,-6,-39),S(0xDDFFFFFF,8))
        c.save(); c.scale(1.25,.82); f=skia.Font(TF,82); s="LR"[l]; w=f.measureText(s); c.drawString(s,-w/2,29,f,S(INK,16)); c.drawString(s,-w/2,29,f,F(WHITE)); c.restore()
    return dr
BTN=[Spr(-110,-66,110,88,3,_btn(l)) for l in(0,1)]
def note(c,l,tau):
    x,y,s=pj((-195,195)[l],tau)
    if s<.09: return
    c.drawOval(oval(x,y+16*s,122*s,58*s),F(0x55000010)); BTN[l](c,x,y-12*s,s*1.12)
def link(c,tau):
    x,y,s=pj(-195,tau)
    if s>.09: c.drawLine(x,y,1080-x,y,S(INK,30*s)); c.drawLine(x,y,1080-x,y,S(GOLD,17*s)); c.drawLine(x,y-4*s,1080-x,y-4*s,S(0xAAFFFFFF,4*s))
def ring(c,l,b,held):
    x=540+(-195,195)[l]; col=LC[l]; pu=.5+.5*cos(2*pi*b); c.drawOval(oval(x,YH,114,61),F(0xDD140A28))
    c.drawOval(oval(x,YH,114,61),S(A(col,.4),22 if held else 12+8*pu)); c.drawOval(oval(x,YH,114,61),S(INK,16)); c.drawOval(oval(x,YH,114,61),S(mix(col,WHITE,.2),9))
    c.save(); c.translate(x,YH); c.scale(1.25,.8); f=skia.Font(TF,78); s="LR"[l]; w=f.measureText(s); c.drawString(s,-w/2,27,f,F(A(col,.75))); c.restore()
    if held: c.drawOval(oval(x,YH,160,90),rad(x,YH,160,[A(WHITE,.8),A(col,.5),A(col,0)],[0,.4,1]))
def trail(c,e,b):     # a squeaky spring to squeeze
    st,l,d,kd=e; r0=max(0,b-st)
    if st+d<=b or (st-b)*B>5: return
    pts=[]
    for i in range(46): r=r0+(d-r0)*i/45; x,y,s=pj((-195,195)[l],(st+r-b)*B); pts.append((x,y,s,r))
    band=lambda w:poly([(x-w*s,y) for x,y,s,_ in pts]+[(x+w*s,y) for x,y,s,_ in pts[::-1]]); c.drawPath(band(64),F(INK)); c.drawPath(band(54),F(LC[l])); c.drawPath(band(30),F(mix(LC[l],WHITE,.45)))
    for j in range(int(d*8)):
        q=(j+.5)/8
        if q>r0: x,y,s=pj((-195,195)[l],(st+q-b)*B); c.drawPath(curve(x-50*s,y+3*s,x,y-11*s,x+50*s,y+3*s),S(A(INK,.55),6*s))
    if r0>0:
        x,y,s,_=pts[0]; R=random.Random(int(b*10)); c.drawCircle(x,y-10,90,rad(x,y-10,90,[0xEEFFFFFF,A(LC[l],.6),A(LC[l],0)],[.1,.4,1])); [star(c,x+cos(a)*r,y+sin(a)*r*.8,R.uniform(10,20),[GOLD,WHITE][i%2],a) for i,(a,r) in enumerate((R.uniform(pi,2*pi),R.uniform(70,190)) for _ in range(12))]
    else: note(c,l,(st-b)*B)
# ---------- black cat feet with a suit; the toes really curl
BK=0xFF3A3552; CR=0xFFFFF6EA
FT=furp(O(0,0,112,112),lambda u,v:CR if v<-.38-.10*cos(u*3) else BK,5200,13,501); TOE=furp(RR(-29,-122,29,14,29),lambda u,v:CR,1900,7,502,lambda u,v:(u*.4,-1),w=2.2)
def _leg(c):
    p=poly([(-86,0),(86,0),(108,420),(-108,420)]); c.drawPath(p,lin(-104,0,104,0,[0xFF8A2F6E,0xFF6A1F5A,0xFF35103A])); c.save(); c.clipPath(p,True); [c.drawLine(x,0,x*1.25,420,S(0x44FFC83D,5)) for x in(-60,-20,20,60)]; c.restore()
    fo(c,RR(-102,-32,102,34,22),lin(0,-32,0,34,[WHITE,0xFFD9D4EC]),6); c.drawCircle(70,2,13,F(INK)); c.drawCircle(70,2,9,F(GOLD))
LEG=Spr(-118,-42,118,424,2,_leg)
def foot(c,l,b):
    lift=0; cu=0; held=0; x=(-195,195)[l]
    for e in EV+GHOST:
        if e[1]!=l: continue
        d=e[0]-b
        if 0<d<.5: lift=max(lift,sin(pi*cl(1-d/.5)*.75))
        if -e[2]-.5<d<=0:
            if -d<=e[2] and e[2]>0: cu=1;held=1
            else: cu=max(cu,1-cl((-d-e[2])/.5)**1.4)
    y=1598-14*lift-66*cu; X=540+x; m=(-1,1)[l]; c.drawOval(oval(X,y+20,140,122),F(0x66000010,16))
    c.save(); c.translate(X,y); c.rotate(m*-3); c.scale(1+.04*cu,1-.02*cu); LEG(c,0,96); nl=LC[l]
    for i in(0,3,1,2):      # stretch before the tap, then curl
        a,q=((-84,-46),(-29,-76),(29,-76),(84,-46))[i]; r=(-17,-5,5,17)[i]; ln=1+.16*lift-.56*cu+.03*sin(b*pi+i)*(1-cu); wd=1.02+.20*cu
        c.save(); c.translate(a*(1+.06*lift),q); c.rotate(r*(1+.6*lift-1.3*cu)); tip=-122*ln; c.drawPath(RR(-32*wd,tip-3,32*wd,14,30),F(INK)); TOE(c,0,0,wd,0,ln)
        if cu>.3: c.drawPath(curve(-22,tip*.45,0,tip*.45-13,22,tip*.45),S(A(0xFF9A7080,cu),6)); c.drawPath(curve(-20,tip*.45+20,0,tip*.45+9,20,tip*.45+20),S(A(0xFF9A7080,.7*cu),5))
        nh=25*(1-.72*cu); ny=tip+8+nh; c.drawOval(oval(0,ny,20,nh+3),F(INK)); c.drawOval(oval(0,ny,16,nh),F(nl)); c.drawOval(oval(-5,ny-nh*.35,5,nh*.3),F(0xBBFFFFFF)); c.restore()
    FT(c,0,0,1)
    if cu>.05:
        for s_ in(-1,1): [c.drawPath(curve(s_*(132+k*20),-112+k*8,s_*(148+k*20),-84+k*6,s_*(140+k*20),-52+k*4),S(A(WHITE,.9*cu),8)) for k in(0,1)]
    c.restore(); return held
# ---------- concert hall
def sky(c,k):
    a,z,m=[(0xFF2A1B5E,0xFFFF9E7A,0xFF9A4B9A),(0xFF0E2A5E,0xFFFFD36B,0xFF2F86B8),(0xFF2A0618,0xFFFF7A2E,0xFFB01E3A)][k]; c.drawRect(skia.Rect.MakeWH(W,HY+4),lin(0,0,0,HY,[a,m,z],[0,.6,1])); c.drawCircle(540,470,560,rad(540,470,560,[0x66FFF0C0,0x00FFF0C0]))
def ground(c,k):
    a,z=[(0xFFC98A6E,0xFF6A2F4E),(0xFF7FB0C8,0xFF23406E),(0xFFD9663E,0xFF5A1024)][k]; c.drawRect(skia.Rect.MakeLTRB(0,HY,W,H),lin(0,HY,0,H,[a,z]))
    for i in range(-16,17): c.drawLine(540+i*60,HY,540+i*330,H,S(0x22100818,5))
    c.drawRect(skia.Rect.MakeLTRB(0,HY-4,W,HY+14),F(INK)); c.drawRect(skia.Rect.MakeLTRB(0,HY,W,HY+9),F(GOLD))
def curtain(c,k):
    q=[0xFFC2304E,0xFF3557B8,0xFF8A1230][k]
    for m in(-1,1):
        c.save(); c.translate(540,0); c.scale(m,1); p=skia.Path(); p.moveTo(560,-10); p.lineTo(300,-10); p.cubicTo(330,190,400,330,470,380); p.cubicTo(420,470,404,560,400,HY+4); p.lineTo(560,HY+4); p.close(); fo(c,p,q,7); c.save(); c.clipPath(p,True)
        for i in range(6): x=340+i*42; c.drawPath(curve(x,-10,x+30,240,x+86,390),S(A(INK,.30),14,5)); c.drawPath(curve(x+16,-10,x+46,240,x+100,390),S(A(WHITE,.20),8,3)); c.drawPath(curve(x+66,390,x+40,520,x+44,HY),S(A(INK,.30),14,5))
        c.restore(); fo(c,RR(440,362,560,398,14),GOLD,6); c.restore()
    p=skia.Path(); p.moveTo(-10,-10); p.lineTo(-10,46)
    for i in range(6): p.quadTo(-10+i*183+92,112,-10+(i+1)*183,46)
    p.lineTo(1100,-10); p.close(); fo(c,p,mix(q,INK,.12),7)
BG=[[surf(lambda c:f(c,k)) for k in(0,1,2)] for f in(sky,ground)]+[[]]
for k in(0,1,2):
    s=skia.Surface(W,H); s.getCanvas().clear(0); curtain(s.getCanvas(),k); BG[2].append(s.makeImageSnapshot())
def bg(c,i,h2,h3):
    c.drawImage(BG[i][0],0,0)
    for a,k in((h2,1),(h3,2)):
        if a>0: c.drawImage(BG[i][k],0,0,skia.SamplingOptions(),skia.Paint(Alphaf=a))
# ---------- the maestro: giant plush cat with a wig
MAE=Cat(0xFFFFF0DC,0xFFF0B870,0xFFFFFFFF,0xFF3A2A5E,0xFF2FB88A,520,None)
_w=skia.Path()
for x,y,r in((0,-168,62),(-70,-158,56),(70,-158,56),(-132,-126,50),(132,-126,50),(-36,-196,50),(36,-196,50),(-98,-178,44),(98,-178,44)): _w=skia.Op(_w,O(x,y,r,r*.86),skia.kUnion_PathOp)
def wcol(u,v): return mix(0xFFDCE2F4,0xFFA9B4D8,.5+.5*sin(u*15+4*sin(v*7)))
WIG=furp(_w,wcol,6500,18,530,lambda u,v:(cos(u*12+v*6),sin(u*12+v*6)+.3)); ROLL=furp(O(0,0,42,34),lambda u,v:mix(0xFFE6EAF8,0xFF98A4CC,cl((u*u+v*v)*1.1)),900,13,531,lambda u,v:(-v,u))
def maestro(c,b,h2,h3):
    lv=level(b) if b<END else 1; bo=abs(sin(pi*b)); sw=sin(pi*b*(1 if lv<3 else 2)); s=.92; x,y=540+(6+6*lv)*sin(pi*b/2),HY+186; e=(1,1.5,2.1)[lv-1]
    look=(sin(pi*b/2)*.7,.7); hop=(4,12,26)[lv-1]*bo
    up=lambda m:(m*(272+16*sw*m),-300-36*e*(m*sw)-14*e)
    def bat(c):
        h=up(1); c.drawLine(h[0]-6,h[1]+18,h[0]+46,h[1]-128,S(INK,15)); c.drawLine(h[0]-6,h[1]+18,h[0]+46,h[1]-128,S(WHITE,8))
    c.drawCircle(540,470,300,rad(540,470,300,[0x99FFF3C8,0x00FFF3C8]))
    c.save(); c.translate(x,y); c.scale(s,s); hr=(3,5,8)[lv-1]*sw
    hy=-325-6*bo
    mo=('open' if lv==3 or b>=END else 'smile' if lv==1 else ('v',.4+.6*bo))
    c.restore(); cat(c,MAE,x,y,s,look=look,op=.06 if b%8>7.8 else 1,mouth=mo,brow=-1 if lv==3 else 0,hr=hr,armL=up(-1),armR=up(1),bob=6*bo,hat=0,happy=1 if b>=END else 0,wide=1 if lv==3 or 5<b<9 else 0,tail=b*pi/4,blush=.6,legs=0,hold=bat)
    c.save(); c.translate(x,y); c.scale(s,s); c.translate(0,hy+60); c.rotate(hr*(1.5 if lv>1 else 1)); c.translate(0,-60)
    fly=ss(b,END,END+.7)*(1-ss(b,LAST-1.1,LAST-.35)) if b>=END else 0; gr=1.30+.16*ss(b,L2-.5,L2+.5)+.16*ss(b,L3-.5,L3+.5)-.32*ss(b,END,END+1)
    wob=sin(pi*b*2)*(.05+.03*lv)*(1-fly); hopw=hop*(2.1 if lv==3 else 1)+fly*470; light=ss(b,SQ,SQ+1)*(1 if b<END else 0)+fly
    if light>0:       # disco light leaks out
        for i in range(9): a=-pi/2+(i-4)*.33+.16*sin(b*pi/2+i); q=[PINK,BLUE,GOLD,GREEN][(i+int(b))%4]; al=.6*light*(.8+.4*bo); c.drawPath(poly([(0,-90),(cos(a-.07)*560,-90+sin(a-.07)*560),(cos(a+.07)*560,-90+sin(a+.07)*560)]),rad(0,-90,560,[A(q,al),A(q,al*.6),A(q,0)],[0,.5,1]))
    if fly>0:         # the answer: a bald head with a mouse disco
        c.drawPath(curve(-150,-62,-140,-172,0,-176,140,-172,150,-62,80,-104,0,-106,-80,-104,-150,-62),rad(-40,-150,190,[0xFFFFE6DC,0xFFFFC2B4,0xFFE89A92],[0,.5,1])); c.drawPath(curve(-70,-146,-40,-164,0,-166),S(0xBBFFFFFF,9))
        for i,(mx,q) in enumerate(((-122,-132),(122,-132),(0,-160))):
            jb=abs(sin(pi*b+i*.6))*22; c.save(); c.translate(mx,q-jb); c.rotate(9*sin(pi*b+i)); hu=-104-26*sin(pi*b+i*2); mouse(c,0,8,.84 if i<2 else .78,look=(0,.2),mouth=('v',.8),happy=1,ears=.4*bo,hands=((-58,hu),(58,-208-hu)),tail=b*4+i)
            c.restore()
        c.drawLine(0,-900,0,-398,S(INK,6)); c.drawCircle(0,-356,48,F(INK)); c.drawCircle(0,-356,42,rad(-14,-372,62,[WHITE,0xFFB8C8F0,0xFF6A78B8],[0,.5,1])); c.save(); c.clipPath(O(0,-356,42,42),True)
        for i in range(-3,4): c.drawLine(-50,-356+i*13,50,-356+i*13,S(0x88304080,2.5)); X=((i*14+b*14)%98)-49; c.drawLine(X,-400,X,-310,S(0x88304080,2.5))
        c.restore(); [star(c,cos(j*1.3+1)*44,-356+sin(j*1.3+1)*40,13+7*sin(b*pi+j*2),WHITE,b) for j in range(5)]
    c.save(); c.translate(0,-96-hopw); c.rotate(wob*45+fly*200*(1 if b<END+3 else 0)*(1-ss(b,END,END+1)) ); c.scale(gr*(1+wob*.5)*.97,gr*(1-wob*.7)); c.translate(0,96)
    def peek(a,z,k=.45): return ss(b,a,a+k)*(1-ss(b,z-k,z))
    p=peek(4.4,9)     # a tail
    if p>0: c.drawPath(curve(120,-150,190+20*p,-190,176+16*sin(b*pi*2),-150-88*p,150,-150-120*p,196+26*sin(b*pi*2),-150-126*p),S(INK,19)); c.drawPath(curve(120,-150,190+20*p,-190,176+16*sin(b*pi*2),-150-88*p,150,-150-120*p,196+26*sin(b*pi*2),-150-126*p),S(0xFFF29AB0,11))
    p=peek(9.6,16.5)  # a tiny waving hand
    if p>0: hx,hy2=-96+18*sin(b*pi*2),-182-84*p; limb(c,-80,-160,-94,-190,hx,hy2,0xFF9FA6BC,17); [c.drawLine(hx,hy2,hx+cos(a)*17,hy2+sin(a)*17,S(0xFFFFB9C4,8)) for a in(-2.4,-1.57,-.8)]; M_P(c,hx,hy2,1.1)
    p=peek(L2+3,L2+9.5)   # fishing for cheese
    if p>0:
        tx,ty=120+122*p,-190-70*p; c.drawLine(90,-170,tx,ty,S(INK,13)); c.drawLine(90,-170,tx,ty,S(0xFFC98A4E,7)); yy=ty+30+(110*(1-ss(b,L2+6,L2+8.6))); X=tx+10*sin(b*pi); c.drawLine(tx,ty,X,yy,S(WHITE,3.5)); fo(c,poly([(X-34,yy+34),(X+30,yy+34),(X+30,yy+8),(X-26,yy+4)]),GOLD,5); [c.drawCircle(X+i,yy+j,r_,F(0xFFD98A1A)) for i,j,r_ in((-8,22,6),(14,18,5),(4,30,4))]
    p=peek(L2+10,L2+16)   # a periscope looks around
    if p>0: h=-170-66*p; c.translate(-128,0); c.drawLine(-20,-150,-20,h,S(INK,30)); c.drawLine(-20,-150,-20,h,S(0xFF7FB0C8,19)); d=1 if sin(b*pi/2)>0 else -1; fo(c,RR(min(-34,-20+d*40),h-16,max(-6,-20+d*40),h+14,8),0xFF7FB0C8,5); c.drawCircle(-20+d*36,h-1,13,F(INK)); c.drawCircle(-20+d*36,h-1,9,F(0xFFBFF6FF)); c.translate(128,0)
    p=peek(L3+1,END)      # round ears bounce up and down
    if p>0:
        for i,mx in enumerate((-96,-34,34,96)): u=p*max(0,sin(pi*b+i*pi/2)); M_E(c,mx,-168-58*u,.8); M_I(c,mx,-166-58*u,.8)
    WIG(c,0,0)
    e_=1 if b<4 or 24<b<27 or lv==3 and b<END else 0      # eyes that blink in the curls
    if e_:
        for i,(ex,ey) in enumerate(((-8,-178),(-84,-150),(74,-158)) if lv==3 else ((6,-170),)):
            bk=(b*.5+i*.37)%1>.86; c.drawOval(oval(ex,ey,44,23),F(0xFF1A1030))
            for m in(-1,1):
                if bk: c.drawLine(ex+m*17-8,ey,ex+m*17+8,ey,S(0xFFFFE86B,5))
                else: c.drawOval(oval(ex+m*17,ey,11,14),F(0xFFFFE86B)); c.drawOval(oval(ex+m*17+4*sin(b*pi/2),ey+1,4.5,8),F(INK))
    c.restore()
    for m in(-1,1):
        for i in range(3): ROLL(c,m*(186+4*i+fly*30),-84+i*56-hop*(1-.25*i)-fly*640,m,m*(8+6*sw))
    if lv==3:
        Q=random.Random(int(b*4))
        for i in range(6): a=pi+pi*(i+.5)/6; r=250+16*Q.random(); p=[(cos(a)*r,-60+sin(a)*r)]; [p.append((cos(a)*(r+j*26)+Q.uniform(-14,14),-60+sin(a)*(r+j*26))) for j in(1,2)]; q=skia.Path(); q.moveTo(*p[0]); [q.lineTo(*z) for z in p[1:]]; c.drawPath(q,S(INK,14)); c.drawPath(q,S(GOLD,7))
    c.restore()
# ---------- track: piano keys
def track(c,b,h2,h3):
    y1=H; k=(y1-HY)/(YH-HY); hw=430; c.drawPath(poly([(540,HY),(540-(hw+40)*k,y1),(540+(hw+40)*k,y1)]),F(INK)); c.drawPath(poly([(540,HY),(540-(hw+30)*k,y1),(540+(hw+30)*k,y1)]),lin(0,HY,0,H,[GOLD,0xFFB9761C])); c.drawPath(poly([(540,HY),(540-(hw+8)*k,y1),(540+(hw+8)*k,y1)]),F(INK)); T=poly([(540,HY),(540-hw*k,y1),(540+hw*k,y1)]); c.save(); c.clipPath(T,True); c.drawPath(T,lin(0,HY,0,H,[tri([0xFFFFF3E6,0xFFE6F6FF,0xFFFFE0D0],h2,h3),tri([0xFFE9D9EA,0xFFC8DCF6,0xFFF0B8B0],h2,h3)]))
    for m,cc in((-1,PINK),(1,BLUE)): c.drawPath(poly([(540,HY),(540+m*75*k,y1),(540+m*315*k,y1)]),lin(0,HY,0,H,[A(cc,.62),A(cc,.34)]))
    for i in range(46,-3,-1):
        a=(i/2-(b%1))*B
        if a<-.49: continue
        n=(i+2*math.floor(b))%14; _,ya,sa=pj(0,a); c.drawLine(540-hw*sa,ya,540+hw*sa,ya,S(A(INK,.75*cl(sa*5)),max(.7,6*sa)))
        if n%7 not in(2,6):      # black keys at both sides
            for m in(-1,1):
                z0,z1=a-.075,a+.075; x0,y0,_=pj(m*hw,z0); x2,y2,_=pj(m*322,z0); x3,y3,s3=pj(m*322,z1); x4,y4,_=pj(m*hw,z1); c.drawPath(poly([(x0,y0),(x2,y2),(x3,y3),(x4,y4)]),F(INK)); c.drawLine(x3,y3+3*s3,x4,y4+3*s3,S(0x66FFFFFF,4*s3))
    c.restore()
    fr=b-math.floor(b)
    for i in range(-1,14):
        tau=(i+1-fr)*B; x,y,s=pj(hw,tau)
        if (math.floor(b)+i+1-PRE)%4==0: c.drawLine(1080-x,y,x,y,S(GOLD,12*min(s,1.6)))
# ---------- dancers: bunny and fox
def bean(a,h): p=skia.Path(); p.moveTo(-a*.6,-h); p.cubicTo(-a*1.1,-h*.4,-a*1.2,h*.6,-a*.85,h*.9); p.quadTo(0,h*1.15,a*.85,h*.9); p.cubicTo(a*1.2,h*.6,a*1.1,-h*.4,a*.6,-h); p.close(); return p
BN=0xFFF6EEF6; FX=0xFFF08238
N_H=furp(O(0,0,118,104),lambda u,v:0xFFFFFFFF if (u/.5)**2+((v-.5)/.45)**2<1 else BN,4600,17,541); N_E=furp(O(0,0,34,108),lambda u,v:0xFFFFA9C0 if (u/.5)**2+((v-.05)/.75)**2<1 else BN,2300,13,542,lambda u,v:(u*.5,-1)); N_P=furp(O(0,0,32,30),lambda u,v:BN,600,11,543)
F_H=furp(O(0,0,128,100),lambda u,v:0xFFFFF4E4 if v>.12+.55*(1-abs(u))*(abs(u)<.9)-.35*abs(u) and abs(u)>.10 or v>.55 else FX,4800,17,551); _e=skia.Path(); _e.moveTo(-48,40); _e.quadTo(-30,-60,4,-96); _e.quadTo(44,-40,52,44); _e.close(); F_E=furp(_e,lambda u,v:0xFF4A2A34 if v<-.35 else FX,1600,14,552,lambda u,v:(u*.4,-1)); F_P=furp(O(0,0,32,30),lambda u,v:0xFF4A2A34,600,11,553); F_T=furp(O(0,0,52,100),lambda u,v:0xFFFFF4E4 if v<-.4 else FX,2600,20,554,lambda u,v:(u*.4,-1))
SU=[clothp(bean(78,92),q,2,lambda c,b,q2=q2:[c.drawPath(poly([(-34,-100),(34,-100),(0,-10)]),F(WHITE)),[c.drawCircle(0,y,6,F(GOLD)) for y in(10,40)]]) for q,q2 in((0xFF7A4BD0,0),(0xFF1F8A6E,0))]
def dancer(c,who,b,h2,h3):
    lv=level(b) if b<END else 1; bo=abs(sin(pi*b)); sw=sin(pi*b); x=(122,958)[who]; e=(.6,1,1.5)[lv-1]; bl=b%8>7.75; hp=lv==3 or b>=END; c.drawOval(oval(x,990,98-18*bo,20),F(0x66100818)); c.save(); c.translate(x,985-30*bo*e); c.rotate(7*sw*e*(1 if who else -1)); c.scale(1+.04*(1-bo),.96+.06*bo)
    PW_=(N_P,F_P)[who]; col=(BN,FX)[who]
    if who: c.save(); c.translate(70,-60); c.rotate(38+14*sw); F_T(c,0,-70); c.restore()
    for m in(-1,1): PW_(c,m*36,-14-max(0,m*sw)*20*e,1.2,0,.85)
    SU[who](c,0,-104,.96)
    for m in(-1,1): u=.35+.35*e+.3*m*sw; hx,hh=m*(96+8*bo),-104-104*u; limb(c,m*56,-150,m*100,-136,hx,hh,(0xFF7A4BD0,0xFF1F8A6E)[who],28); PW_(c,hx,hh,.95)
    c.save(); c.translate(0,-250); c.rotate(5*sw*e); c.scale(.9,.9)
    if who==0:
        for m in(-1,1): c.save(); c.translate(m*46,-78); c.scale(m,1); c.rotate(10+16*bo*e); N_E(c,0,-74); c.restore()
        N_H(c,0,0)
    else:
        for m in(-1,1): c.save(); c.translate(m*78,-72); c.scale(m,1); c.rotate(12+6*bo); F_E(c,0,0); c.restore()
        F_H(c,0,0)
    for m in(-1,1): eye(c,m*48,-12,22,26,.05 if bl else 1,((.4,.2),(-.4,.2))[who],(0xFFE0508A,0xFF3FA060)[who],col,1 if hp else 0); c.drawOval(oval(m*82,28,18,12),F(0x99FF7F9A,5))
    c.drawPath(curve(-13,20,0,14,13,20,9,34,0,36,-9,34,-13,20),F((0xFFF0688E,0xFF3A2018)[who]))
    if bo>.4: c.drawOval(oval(0,58,17,15*bo),F(0xFF6A1A2A)); c.drawOval(oval(0,65,10,7*bo),F(0xFFFF8A9A))
    else: c.drawPath(curve(-20,44,-10,56,0,44,10,56,20,44),S(0xFF3A2018,5))
    c.restore()
    for m in(-1,1): fo(c,poly([(0,-166),(m*38,-188),(m*38,-144)]),(GOLD,PINK)[who],4)
    c.drawCircle(0,-166,10,F(INK)); c.drawCircle(0,-166,7,F((GOLD,PINK)[who])); c.restore()
# ---------- things on the stage and in the air
def _rose(c):
    c.drawLine(-30,0,30,-8,S(INK,13)); c.drawLine(-30,0,30,-8,S(0xFF3FA85A,7)); fo(c,O(44,-14,24,22),0xFFFF3F6E,4); c.drawPath(curve(32,-14,44,-30,56,-14,44,0,38,-12),S(0xFFA81040,5))
def _candle(c): [(fo(c,RR(x-11,y,x+11,0,5),0xFFFFF6E0,4),c.drawCircle(x,y-20,40,rad(x,y-20,40,[0x99FFD86B,0x00FFD86B])),c.drawPath(curve(x,y-40,x+16,y-14,x,y-6,x-16,y-14,x,y-40),F(0xFFFFB02E))) for x,y in((-34,-60),(0,-96),(34,-70))]
def _sheet(c): fo(c,poly([(-50,0),(-38,-20),(46,-16),(56,6)]),WHITE,4); [c.drawLine(-34+i,-14+i*2.5,40+i,-11+i*2.5,S(INK,1.6)) for i in range(1,7,2)]
STG={'rose':Spr(-50,-50,80,14,3,_rose),'candle':Spr(-80,-160,80,12,2,_candle),'sheet':Spr(-64,-34,70,20,3,_sheet)}
R=random.Random(21)
OBJ=[(sg*(620+R.random()**1.3*1900),R.uniform(0,8),R.choice(['rose','rose','candle','candle','sheet']),R.uniform(.9,1.3)) for sg in(-1,1) for _ in range(20)]
FL=[(R.uniform(0,W),R.uniform(0,1400),R.choice((1,2)),R.uniform(.5,1.1),R.randrange(4)) for _ in range(30)]
def gobj(c,b):
    for tau,X,kd,sz in sorted((((z-b*B)%8-.42,X,kd,sz) for X,z,kd,sz in OBJ),reverse=True):
        x,y,s=pj(X,tau)
        if s>.09 and -200<x<W+200: c.drawOval(oval(x,y,60*sz*s,13*sz*s),F(0x44100818)); STG[kd](c,x,y,sz*s*1.25)
def mnote(c,x,y,s,q,rot,a):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    for w,col in((14,A(INK,a)),(0,A(q,a))): c.drawLine(12,0,12,-52,S(col,7+w)); c.drawPath(curve(12,-52,34,-40,30,-20),S(col,8+w)); c.save(); c.rotate(-20); c.drawOval(oval(-2,4,17+w/2,12+w/2),F(col)); c.restore()
    c.restore()
def fx(c,b):
    for i,(st,l,d,kd) in enumerate(EV):
        for q in sorted({st,st+d}):
            u=(b-q)/.95
            if not 0<=u<1: continue
            x=540+(-195,195)[l]; col=LC[l]; e=1-(1-u)**3; c.drawOval(oval(x,YH,114+130*e,61+72*e),S(A(col,1-u),24*(1-u)+2)); c.drawOval(oval(x,YH,114+60*e,61+34*e),S(A(WHITE,1-u),12*(1-u)+1)); Q=random.Random(i)
            for k in range(12):
                an=Q.uniform(pi*1.08,pi*1.92); v=Q.uniform(140,370); px,py=x+cos(an)*v*e,YH+sin(an)*v*e+230*u*u; a=1.5*(1-u)
                if k%4==0: mnote(c,px,py,.6*(1-u*.4),[GOLD,WHITE,col][k%3],Q.uniform(-30,30),cl(a))
                else: star(c,px,py,Q.uniform(12,24)*(1-u*.6),A([GOLD,WHITE,col][k%3],a),u*5+k)
            if u<.12: c.drawOval(oval(x,YH,114,61),F(A(WHITE,.6*(1-u/.12))))
# ---------- words
def hud(c,b):
    lv=level(b) if b<END else 4
    for i in range(3):       # level pills
        x=540+(i-1)*216; on=i+1==lv; dn=i+1<lv; k=1+(.07*abs(cos(pi*b)) if on else 0); c.save(); c.translate(x,92); c.scale(k,k); fo(c,RR(-98,-36,98,36,36),LV[i] if on or dn else 0xFF5A5378,7); c.drawPath(RR(-78,-27,78,-15,6),F(0x55FFFFFF)); text(c,f"LEVEL {i+1}",0,16,42,WHITE,1 if on or dn else .6); c.restore()
    def big(s,b0,d,size,col,y=204,maxw=960,pop=1):
        u=b-b0
        if 0<=u<d: k=(back(u*2.2) if pop else 1)*(1+.03*abs(cos(pi*b))); c.save(); c.translate(540,y); c.rotate(1.6*sin(pi*b)); c.scale(max(k,.01),max(k,.01)); text(c,s,0,size*.24,size,col,1-cl((u-d+.4)/.4),maxw); c.restore()
    big("WHY IS HIS WIG MOVING?",-1,5.6,120,WHITE,pop=0)
    big("curl your toes to find out",-1,5.6,66,GOLD,748,600,0)
    big("WAS THAT A TAIL?!",5,4.2,116,GOLD)
    if 11<=b<16.3: k=back((b-11)*2)*(1-cl((b-15.9)/.4)); c.save(); c.translate(230,300); c.rotate(-4); c.scale(max(k,.01),max(k,.01)); fo(c,poly([(110,-10),(196,20),(100,36)]),WHITE,7); fo(c,RR(-176,-54,166,54,48),WHITE,7); c.drawPath(poly([(100,-4),(150,12),(96,28)]),F(WHITE)); f=skia.Font(TF,41); s_="psst... faster!"; w=f.measureText(s_); c.drawString(s_,-5-w/2,15,f,F(INK)); c.restore()
    big("LEVEL 2!",L2-1.4,4.6,150,LV[1]); big("IS IT... FISHING?!",L2+4,5,116,WHITE); big("IT SEES YOU!",L2+10.4,4,100,GOLD,748,560); big("SQUEEZE!",SQ,3.6,150,PINK); big("GET READY...",SQ+4,3.6,116,WHITE)
    big("LEVEL 3!!!",L3-.5,5,150,LV[2]); big("WHAT IS IN THERE?!",L3+7,6.5,116,GOLD); big("DON'T CRAMP!",L3+16,6,120,WHITE); big("LAST ONES!",L3+25,6,130,GOLD)
    big("WHICH LEVEL BEAT YOU?",END+1.2,4.4,96,WHITE,752,640); big("comment 1, 2 or 3",END+1.9,3.7,64,GOLD,840,560)
    n,la=combo(b)
    if n>1 and b<END+5.6: k=1+.3*max(0,1-(b-la)*2.5); c.save(); c.translate(540,1330); c.scale(k,k); text(c,str(n),0,18,92,WHITE,maxw=150); text(c,"COMBO",0,54,32,GOLD); c.restore()
def frame(c,n):
    t=n/FPS; b=beat(t)
    h2=ss(b,L2-.5,L2+.7)*(1-ss(b,L3-.5,L3+.7)); h3=ss(b,L3-.5,L3+.7)*(1-ss(b,END+1,LAST-1)); c.save(); z=0
    for q in BOTH+[L2,L3]:
        if b>=q: z=max(z,(2 if q in(L2,L3,END) else 1)*(1-cl((b-q)*1.6)))
    k=1+.02*z; c.translate(540,900); c.scale(k,k); c.translate(-540,-900); bg(c,0,h2,h3)
    for i,(x,y,v,s,q) in enumerate(FL):       # music notes floating up behind the maestro
        yy=700-(y+b/LAST*1400*v*2)%1400
        if -60<yy<640: mnote(c,x+22*sin(b*pi/4+i),yy,s,[GOLD,PINK,BLUE,WHITE][q],14*sin(b*pi/2+i),.55*cl((640-yy)/120))
    maestro(c,b,h2,h3); bg(c,2,h2,h3); bg(c,1,h2,h3); gobj(c,b); track(c,b,h2,h3)
    held=[any(e[1]==l and e[3]=='hold' and e[0]<=b<e[0]+e[2] for e in EV) for l in(0,1)]; [ring(c,l,b,held[l]) for l in(0,1)]; seen=set()
    for e in sorted(EV+GHOST,key=lambda e:-e[0]):
        d=(e[0]-b)*B
        if e[2]: trail(c,e,b)
        elif 0<d<5:
            if e[0] in BOTH and e[0] not in seen: seen.add(e[0]); link(c,d)
            note(c,e[1],d)
    rn=ss(b,L3,L3+1)*(1-ss(b,END+2,LAST-1))
    if rn>0:
        for i in range(26):
            X=(i*211)%1080; yy=(i*173+(b-L3)*(70+i%4*16))%1500-120
            if 270<X<810: continue
            a=rn*cl((1150-yy)/200)
            if a>0: (STG['rose'](c,X,yy,1.1,b*40+i*50,a=a) if i%2 else mnote(c,X,yy,1,[GOLD,PINK,BLUE][i%3],20*sin(b+i),a))
    dancer(c,0,b,h2,h3); dancer(c,1,b,h2,h3); fx(c,b); foot(c,0,b); foot(c,1,b); c.restore(); hud(c,b)
if __name__=='__main__':
    s=skia.Surface(W,H); c=s.getCanvas()
    if sys.argv[1]=='still':
        for b in sys.argv[2:]: frame(c,round(tm(float(b))*FPS)); s.makeImageSnapshot().save(f'st_{b}.png')
    else:
        a,z,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 19 -preset veryfast -threads 1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 15360 tmp_{out}',shell=True,stdin=subprocess.PIPE)
        for n in range(a,z):
            frame(c,n); p.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename('tmp_'+out,out)
