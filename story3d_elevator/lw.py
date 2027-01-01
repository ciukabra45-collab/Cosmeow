from hw import *
def newset(n,x): return begin(),empty(None,(x,0,0))
steel=mat('C9CEDC',.25,.4,0,.5); dk=mat('2A2C48',.4,.3); wht=mat('FBF7EE',.45,.2); yel=mat('FFC93A',.4,.3); brass=mat('F2B544',.28,.5,0,.35); GAS=mat('9BE34A',.9,0,.35,0,.42)
# ---------- an elevator with legs
class Lift:
    def __init__(s):
        s.root=empty(); s.body=by=empty(s.root,(0,0,.46)); cm=mat('5B62D8',.34,.5); pn=mat('7F8AF0',.34,.5); W_,D_,H_=1.42,.95,2.16; s.H=H_
        box(by,(0,D_/2-.05,H_/2),(W_,.10,H_),cm,.04); [box(by,(m*(W_/2-.06),0,H_/2),(.12,D_,H_),cm,.05) for m in(-1,1)]; box(by,(0,0,.05),(W_,D_,.12),brass,.05); box(by,(0,0,H_-.05),(W_+.08,D_+.08,.14),brass,.06)
        box(by,(0,-D_/2+.06,H_-.34),(W_-.02,.14,.52),cm,.04); [box(by,(m*(W_/2-.11),-D_/2+.05,.80),(.20,.12,1.52),cm,.04) for m in(-1,1)]
        box(by,(0,D_/2-.11,.85),(1.0,.03,1.45),mat('F7D9A0',.6,.1,.5),.01); box(by,(0,0,.125),(1.15,.75,.03),mat('C8503F',.9,0),.01); tube(by,[(-.5,.30,.72),(0,.32,.72),(.5,.30,.72)],.022,brass); box(by,(.0,0,1.58),(1.1,.7,.04),mat('FFF6D8',.5,0,1.6),.01)
        box(by,(0,-D_/2-.02,H_-.27),(.66,.05,.30),dk,.05); s.num=[text(by,str(k),(0,-D_/2-.055,H_-.27),.27,mat('FFB63A',.4,0,2.6)) for k in range(1,10)]; s.cam=empty(by,(0,-D_/2-.06,H_-.27)); gm=mat('7DF0B8',.4,0,2.2); box(s.cam,(-.03,0,0),(.20,.02,.14),gm,.02); prism(s.cam,(.13,0,-.06),.12,.02,.12,gm,.005); sph(s.cam,(-.22,0,.05),.025,mat('FF4A3A',.3,0,3),seg=12)
        band=mat('FF5B6E',.9,0); box(by,(0,0,H_-.535),(W_+.05,D_+.06,.16),band,.06); box(by,(0,0,H_-.535),(W_+.062,D_+.072,.05),mat('FFFFFF',.9,0),.02)
        s.doors=[]; fy=-D_/2-.01; s.fy=fy
        for m in(-1,1):
            d=empty(by,(0,fy,.82)); box(d,(m*.262,0,0),(.52,.07,1.44),mat('C3CCEC',.30,.5,0,.15),.03); box(d,(m*.262,-.03,-.45),(.36,.03,.36),pn,.03); s.doors.append(d)
        s.face=Face(by,.255,fy+.01,1.12,.185,'2F9E8F',mat('8F98E8',.4,.4),mat('2A2A6A',.5,.1),.27,.036,.08); s.mouth=Mouth(by,(0,fy-.065,.68),.15)
        s.fx=[(e,e.location.x) for e in [q.parent for q in s.face.eyes]]; s.bx=[(b,b.location.x) for b in s.face.brows]
        gl=mat('FFFFFF',.55,0); am=mat('3F46B0',.45,.3); s.arms=[tube(s.root,[(m*.7,0,1.5),(m*.95,-.1,1.2),(m*.9,-.2,.9)],.06,am) for m in(-1,1)]; s.hands=[hand(s.root,gl,m,1.7) for m in(-1,1)]; s.wb=[cyl(s.root,(0,0,0),.085,.12,band,bev=.02) for _ in(0,1)]
        s.legs=[tube(s.root,[(m*.33,0,.5),(m*.33,0,.3),(m*.33,0,.1)],.085,am) for m in(-1,1)]; s.feet=[]
        for m in(-1,1): e=empty(s.root,(m*.33,0,0)); sph(e,(0,-.08,.09),(.145,.24,.105),mat('FFFFFF',.4,.3)); box(e,(0,-.08,.02),(.27,.44,.045),mat('FF5B6E',.5,.1),.02); box(e,(0,-.10,.16),(.16,.14,.03),mat('FFC93A',.5,.1),.01,(.35,0,0)); s.feet.append(e)
        s.cable=tube(by,[(0,0,H_),(.05,0,H_+.25),(.2,0,H_+.45)],.03,mat('6A6E88',.4,.3)); s.fr=[tube(by,[(.2,0,H_+.45),(.25+.03*i,.02*i,H_+.5),(.22+.06*i,0,H_+.56)],.012,steel) for i in(-1,0,1)]
        s.sw=[sph(None,(0,90,0),(.045,.03,.07),mat('8FD8FF',.05,.8,.15),seg=16) for _ in range(5)]
        s.arm(0); s.arm(1); s.set(); s.stand(); s.number(1)
    def number(s,k=None):
        for i,o in enumerate(s.num): o.hide_render=(i+1!=k)
        for o in s.cam.children: o.hide_render=k is not None
    def arm(s,i,h=None,elb=None,rot=(0,0,0)):
        m=(-1,1)[i]; h=Vector(h or (m*.92,-.16,.95)); a=Vector((m*.70,-.05,1.55)); e=Vector(elb) if elb else (a+h)/2+Vector((m*.16,.05,-.04)); settube(s.arms[i],[a,e,h]); d=(h-e).normalized(); q=Vector((0,0,-1)).rotation_difference(d); s.hands[i].location=h+d*.05; s.wb[i].location=h-d*.06
        for o in(s.hands[i],s.wb[i]): o.rotation_mode='QUATERNION'
        s.hands[i].rotation_quaternion=q@Euler(rot).to_quaternion(); s.wb[i].rotation_quaternion=q
    def set(s,look=(0,0),op=.7,brow=0,up=0,mouth=0,smile=0,sq=0,lean=0,nod=0,door=0,wig=0):
        s.face.set(look,op,brow,up); s.mouth.set(mouth,smile); s.mouth.e.location.z=.68 if door<.05 else -20
        for m,d in zip((-1,1),s.doors): d.location.x=m*door
        for (e,x),m in zip(s.fx,(-1,1)): e.location.x=x+m*door
        for (e,x),m in zip(s.bx,(-1,1)): e.location.x=x+m*door
        s.body.scale=(1+sq*.4,1+sq*.4,1-sq); s.body.rotation_euler=(nod,lean,0); H_=s.H; settube(s.cable,[(0,0,H_),(.05+wig*.3,0,H_+.25),(.2+wig,0,H_+.43)]); [settube(f,[(.2+wig,0,H_+.43),(.25+wig+.03*i,0,H_+.5),(.22+wig+.07*i,0,H_+.56)]) for i,f in zip((-1,0,1),s.fr)]
    def leg(s,i,p,rz=0,rx=0):
        m=(-1,1)[i]; x,y,z=p; s.feet[i].location=p; s.feet[i].rotation_euler=(rx,0,rz); bz=s.body.location.z; settube(s.legs[i],[(m*.33,0,bz+.06),((m*.33+x)/2+m*.03,y*.5-.10,(bz+z)/2+.06),(x,y+.02,z+.12)])
    def stand(s,dz=0): s.body.location=(0,0,.46+dz); [s.leg(i,(m*.34,0,0),m*.12) for i,m in enumerate((-1,1))]
    def walk(s,ph,amp=.24):
        s.body.location=(0,0,.46+.05*abs(sin(2*pi*ph)))
        for i,m in enumerate((-1,1)): a=2*pi*(ph+i*.5); s.leg(i,(m*.33,amp*cos(a),max(0,sin(a))*.18),m*.1)
    def hide(s): s.root.location=(0,60,0); [setattr(o,'location',(0,90,0)) for o in s.sw]
# ---------- gas: soft green puffs
PUF=[sph(None,(0,90,0),.2,GAS,seg=18) for _ in range(16)]
# ---------- endless stairs
RUN,RISE=.58,.25
b4,Z_=newset('stairs',300); SX=300; capm=mat('E8604E',.7,.05); stm=mat('F6DDB4',.75,0); N0,N1=-14,26
for n in range(N0,N1): box(Z_,(RUN*(n+.5),0,RISE*n-3.0),(RUN,2.9,6.0),stm,0); box(Z_,(RUN*(n+.5)-.02,0,RISE*n-.03),(RUN+.06,2.96,.07),capm,.02)
box(Z_,(5,1.55,4),(60,.2,40),nmat('wl',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('ADD',M('MULTIPLY',x,5.5),M('MULTIPLY',z,0))),.0),'8FD6CC','A4E0D4'),.85,0),0)
def onst(x): return x/RUN*RISE
tube(Z_,[(x,1.28,onst(x)+1.15) for x in(-8,0,8,14)],.05,brass); [tube(Z_,[(x,1.40,onst(x)+1.02),(x,1.28,onst(x)+1.14)],.025,brass) for x in [-7+1.9*i for i in range(11)]]
SG=empty(Z_,(0,1.42,0)); box(SG,(0,0,0),(.92,.07,.92),wht,.08); box(SG,(0,-.02,0),(.80,.07,.80),mat('FF9A3A',.5,.2),.07); SN=[text(SG,str(k),(0,-.07,0),.62,wht) for k in range(1,10)]
SG2=empty(Z_,(0,1.42,0)); box(SG2,(0,0,0),(.62,.06,.80),mat('FFF6E2',.6,.1),.03); [box(SG2,(0,-.04,z),(.42,.02,.05),mat('6A7AE0',.6,0),.01) for z in(-.22,-.10,.02)]; text(SG2,'GYM?',(0,-.045,.22),.17,mat('E2503F',.5,0))
for x in(-3.6,3.4): lathe(Z_,(x,1.30,onst(x)+3.2),[(.20,0),(.12,.26)],mat('FFE9B0',.8,0,1.5),sub=0)
end('stairs',b4)
# ---------- landing with an empty shaft
b4,Y_=newset('hall',360); HX=360
box(Y_,(0,0,-.06),(30,9,.12),nmat('tl',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('MULTIPLY',M('SINE',M('MULTIPLY',x,4.2)),M('SINE',M('MULTIPLY',y,4.2))),0),'F3E4C8','D98F6A'),.35,.3),0)
wl=mat('F7C9A6',.85,0); box(Y_,(-8.15,1.8,3),(14.6,.3,6.2),wl,0); box(Y_,(8.15,1.8,3),(14.6,.3,6.2),wl,0); box(Y_,(0,1.86,4.60),(1.9,.3,3.9),wl,0); box(Y_,(0,1.63,.12),(30,.06,.24),mat('B9603F',.6,.1),.02); DARK=box(Y_,(0,2.7,1.4),(1.9,.1,3.0),mat('15121F',.9,0),0); [box(Y_,(m*.95,2.2,1.4),(.1,1.0,3),mat('221E33',.9,0),0) for m in(-1,1)]
[box(Y_,(m*.88,1.62,1.32),(.16,.14,2.64),brass,.03) for m in(-1,1)]; box(Y_,(0,1.62,2.68),(1.92,.14,.18),brass,.03); tube(Y_,[(.1,2.2,3),(.05,2.2,2.0),(.16,2.2,1.5)],.035,mat('6A6E88',.4,.3)); [tube(Y_,[(.16,2.2,1.5),(.16+.06*i,2.2,1.4),(.16+.13*i,2.2,1.33)],.012,steel) for i in(-1,0,1)]
box(Y_,(0,1.54,1.0),(1.66,.03,.17),yel,.01,(0,.22,0)); box(Y_,(0,1.53,1.0),(1.66,.03,.17),yel,.01,(0,-.22,0)); box(Y_,(1.28,1.62,1.25),(.24,.06,.42),steel,.03); BTN=sph(Y_,(1.28,1.58,1.25),(.07,.04,.07),mat('FF8A3A',.3,.3,2.5))
HG=empty(Y_,(-1.95,1.62,2.5)); box(HG,(0,0,0),(.86,.07,.86),wht,.08); box(HG,(0,-.02,0),(.74,.07,.74),mat('5B62D8',.5,.2),.07); HN=[text(HG,str(k),(0,-.07,0),.58,wht) for k in range(1,10)]
pt=empty(Y_,(-3.0,.9,0)); lathe(pt,(0,0,0),[(.22,0),(.30,.45),(.33,.5)],mat('E8604E',.5,.2)); [sph(pt,(.22*cos(a),.22*sin(a),.75+.12*(i%2)),(.10,.10,.34),mat('4FA84A',.7,0),(.5*sin(a),.5*cos(a),0),20) for i,a in enumerate([k*1.05 for k in range(6)])]; sph(pt,(0,0,.9),(.12,.12,.42),mat('5DB552',.7,0),seg=20)
end('hall',b4)
SOFA=empty(None,(0,60,0)); am=mat('F26B8A',.85,0); box(SOFA,(0,.12,.32),(1.9,.9,.42),am,.14); box(SOFA,(0,.52,.82),(1.9,.30,1.1),am,.15); [box(SOFA,(m*.95,.10,.50),(.28,.94,.74),am,.13) for m in(-1,1)]; [cyl(SOFA,(m*.8,-.22,.06),.05,.12,mat('8A5636',.5,.2)) for m in(-1,1)]; box(SOFA,(.55,.20,.72),(.46,.16,.42),yel,.09,(-.3,.2,0))
# ---------- looking up the stairwell
b4,U_=newset('well',420); UX=420; cols=('F26B8A','FF9A3A','FFC93A','7FD06A','4FC8B8','4F9AE8','7A6AE0','B06AE0','FFFFFF')
for k in range(9):
    z=k*1.55+1.6; q=mat('F6DDB4',.8,0,.13); r=mat(cols[k],.5,.2,.55)
    for a in range(4):
        e=empty(U_,(0,0,z+.10*a),(0,0,a*pi/2)); box(e,(0,2.25,0),(5.7,1.2,.18),q,.03); box(e,(0,1.62,.05),(3.3,.10,.34),r,.03)
    text(U_,str(k+1),(0,1.60,z-.02) if k<8 else (0,0,z+1.4),.46 if k<8 else 2.3,wht if k<8 else mat('E2303F',.5,0,.5),(0,pi,pi) if k<8 else (0,pi,pi))
box(U_,(0,0,16.2),(9,9,.1),mat('BFE8FF',.5,0,.9),0); [box(U_,(x,y,7),(.2 if x else 9,.2 if y else 9,18),mat('8FD6CC',.9,0,.12),0) for x,y in((3.3,0),(-3.3,0),(0,3.3),(0,-3.3))]
end('well',b4)
# ---------- this morning, in the shaft
b4,V_=newset('shaft',480); VX=480; box(V_,(0,1.3,6),(12,.2,40),nmat('br',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('MINIMUM',M('MODULO',M('ADD',z,100),.34),M('MODULO',M('ADD',M('ADD',x,100),M('MULTIPLY',M('GREATER_THAN',M('MODULO',M('ADD',z,100),.68),.34),.35)),.70)),.03),'3A3458','6A5F96'),.9,0),0)
[box(V_,(m*1.35,.9,6),(.16,.2,40),steel,.03) for m in(-1,1)]; [box(V_,(m*3.0,.6,6),(1.6,1.2,40),mat('4A4270',.9,0),0) for m in(-1,1)]; VC=tube(V_,[(0,0,2),(0,0,12)],.035,mat('9A9EB8',.4,.3)); VL=empty(V_)
for k in range(1,10): box(VL,(1.95,.0,k*2.0),(.5,.08,.5),yel,.05); text(VL,str(k),(1.95,-.05,k*2.0),.36,dk)
end('shaft',b4)
# ---------- inside: nobody says a word
b4,I_=newset('cabin',540); IX=540; box(I_,(0,.9,1.3),(3.2,.1,2.8),mat('F7D9A0',.6,.1),0); [box(I_,(m*1.5,-.2,1.3),(.1,2.4,2.8),mat('E8B87A',.6,.1),0) for m in(-1,1)]; box(I_,(0,-3.4,-.05),(3.2,9,.1),mat('C8503F',.9,0),0); box(I_,(0,-3.4,2.62),(3.2,9,.1),mat('FFF6D8',.5,0,.75),0); tube(I_,[(-1.45,.80,.95),(0,.78,.95),(1.45,.80,.95)],.035,brass); box(I_,(1.42,-.1,1.35),(.06,.34,.8),steel,.03); [sph(I_,(1.38,-.18+.16*(i%2),1.05+.15*(i//2)),(.02,.05,.05),yel,seg=12) for i in range(9)]; box(I_,(0,.83,2.3),(.5,.06,.26),dk,.04); IN=[text(I_,str(k),(0,.79,2.3),.22,mat('FFB63A',.4,0,2.6)) for k in range(1,10)]
end('cabin',b4)
# ---------- things
def sack(p,x,y,z,rz=0):
    e=empty(p,(x,y,z),(0,0,rz)); box(e,(0,0,.24),(.40,.28,.48),mat('C8945A',.85,0),.03); tube(e,[(-.11,0,.40),(-.17,0,.66)],.055,mat('E8B060',.7,.05)); [sph(e,a,r,mat(q,.5,.3),seg=18) for a,r,q in(((.05,-.05,.52),.085,'E2503F'),((.13,.04,.50),.08,'7FC84A'),((.02,.08,.55),.08,'FFB02E'))]; [sph(e,(.12+.03*i,-.02+.03*j,.60),(.03,.03,.10),mat('4FA84A',.7,0),(0,.3*i,0),12) for i in(-1,0,1) for j in(0,1)]; return e
def note_(q):
    e=empty(None,(0,90,0)); m=mat(q,.4,.3,.6); [sph(e,(x,0,0),(.085,.05,.065),m,(0,-.3,0),18) for x in(-.13,.13)]; [tube(e,[(x+.065,0,.02),(x+.065,0,.34)],.018,m) for x in(-.13,.13)]; box(e,(.065,0,.33),(.30,.04,.07),m,.01); return e
NOTE=[note_(q) for q in('FFC93A','FF7FB0','FFFFFF','7DF0B8')]
BOOM=empty(None,(0,90,0)); box(BOOM,(0,0,0),(.66,.20,.36),mat('FF7A4A',.4,.3),.06); [cyl(BOOM,(m*.19,-.11,-.02),.12,.04,dk,(pi/2,0,0),.01) for m in(-1,1)]; [cyl(BOOM,(m*.19,-.13,-.02),.055,.04,yel,(pi/2,0,0),.01) for m in(-1,1)]; tube(BOOM,[(-.25,0,.17),(-.2,0,.30),(.2,0,.30),(.25,0,.17)],.025,steel); box(BOOM,(0,-.10,.11),(.18,.03,.08),wht,.01)
# ---------- people
def make_agent():
    H=Human('F2C2A0','E8B84A',mat('1F6E9E',.65,.05),'3E9A7E',True,1.25); hm=mat('E8B84A',.5,.25); blend([sph(None,(0,.09,.13),(.445,.39,.37),None,seg=28)]+[sph(None,(x,-.24+abs(x)*.3,.36-abs(x)*.25),(.14,.11,.09),None,(0,x*1.5,0),16) for x in(-.26,-.10,.08,.24)]+[sph(None,(0,.18,.52),(.20,.19,.18),None,seg=20)],.018,hm,H.head)
    cyl(H.head,(-.14,-.10,.50),.17,.10,mat('1F6E9E',.6,.1),(-.35,-.3,0),.03); tube(H.body,[(-.12,-.12,.86),(0,-.20,.80),(.12,-.12,.86)],.045,mat('FF7A4A',.6,.1)); sph(H.body,(.03,-.225,.79),(.055,.04,.05),mat('FF7A4A',.6,.1)); tube(H.body,[(.05,-.225,.78),(.10,-.235,.62)],.035,mat('FF7A4A',.6,.1)); [sph(H.head,(m*.44,-.02,-.12),.035,yel,seg=14) for m in(-1,1)]; return H
def make_ribbon_guy():
    H=Human('C88A5A','2E2422',mat('8A6AD0',.7,.05),'5A3A24',True,1.05); bd=mat('2E2422',.7,.05); blend([sph(None,(0,.03,-.17),(.37,.36,.24),None,seg=24)]+[sph(None,(.14*x,-.30+.05*abs(x),-.27),(.11,.10,.10),None,seg=14) for x in(-1.6,-.8,0,.8,1.6)],.02,bd,H.head); H.mouth.e.location=(0,-.415,-.17); [sph(H.head,(m*.07,-.42,-.075),(.09,.045,.035),bd,(0,m*.3,0),16) for m in(-1,1)]
    r=mat('F0465A',.35,.4); b=empty(H.head,(0,-.12,.44),(-.2,0,0)); [sph(b,(m*.22,0,.06),(.23,.09,.15),r,(0,-m*.4,0)) for m in(-1,1)]; sph(b,(0,-.04,.03),(.085,.08,.085),r); tube(H.head,[(-.44,0,.1),(-.25,0,.40),(0,-.02,.47),(.25,0,.40),(.44,0,.1)],.03,r); return H
