from hw import *
def newset(n,x): return begin(),empty(None,(x,0,0))
tileM=nmat('tl',lambda M,mx,x,y,z:mx(M('MINIMUM',M('GREATER_THAN',M('MODULO',M('ADD',x,100),1.1),.025),M('GREATER_THAN',M('MODULO',M('ADD',y,100.2),1.1),.025)),'B9B4CC','ECE8F4'),.25,.4)
rub=nmat('rb',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('MODULO',M('ADD',x,100),.34),.02),'15131F','34303F'),.7,.05); steel=mat('C9CEDC',.25,.4,0,.5); dk=mat('2A2C48',.4,.3); teal=mat('1F8FA0',.4,.3); wht=mat('FBF7EE',.45,.2); yel=mat('FFC93A',.4,.3)
# ---------- walking suitcase
class Case:
    def __init__(s,col,rib,iris='6A4AC8',bow=False,k=1):
        s.root=empty(); s.root.scale=(k,k,k); s.k=k; s.body=empty(s.root,(0,0,.34)); by=s.body; cm=mat(col,.32,.55); rm=mat(rib,.35,.5)
        box(by,(0,0,.62),(1.02,.46,1.24),cm,.15,seg=6); [box(by,(x,0,.62),(.075,.485,1.20),rm,.03) for x in(-.40,.40)]; box(by,(0,0,.62),(1.045,.05,1.265),rm,.02)
        [tube(by,[(m*.20,.05,1.2),(m*.20,.05,1.62)],.022,steel) for m in(-1,1)]; tube(by,[(-.22,.05,1.62),(0,.05,1.645),(.22,.05,1.62)],.045,dk)
        s.face=Face(by,.215,-.215,.86,.165,iris,mat(rib,.4,.4),mat('4A2A3A',.5,.1),.24,.032,.12); s.mouth=Mouth(by,(0,-.245,.50),.13)
        for x,z,q,r,w in((-.27,.22,'FF6B5E',.2,.17),(.26,.25,'FFF6E2',-.2,.16),(.02,.17,'4FC8E8',.1,.13)): box(by,(x,-.235,z),(w,.015,w*.75),mat(q,.6,0),.01,(0,r,0))
        s.gl=glasses(by,.215,-.40,.87,.34,.24); gm=mat('FFFFFF',.55,0); am=mat(rib,.45,.3)
        s.arms=[tube(s.root,[(m*.5,0,1.0),(m*.7,-.1,.8),(m*.66,-.2,.6)],.045,am) for m in(-1,1)]; s.hands=[hand(s.root,gm,m,1.35) for m in(-1,1)]; s.legs=[tube(s.root,[(m*.25,0,.4),(m*.25,0,.25),(m*.25,0,.1)],.06,am) for m in(-1,1)]; s.feet=[]
        for m in(-1,1): e=empty(s.root,(m*.26,0,0)); sph(e,(0,-.07,.075),(.115,.19,.085),mat('FFFFFF' if not bow else 'E2508F',.4,.3)); box(e,(0,-.07,.015),(.22,.36,.035),mat('E2503F',.5,.1),.015); s.feet.append(e)
        if bow:
            b=empty(by,(.30,-.10,1.30),(0,.25,0)); bm_=mat('FFFFFF',.4,.3); [sph(b,(m*.15,0,.03),(.16,.07,.11),bm_,(0,m*-.35,0)) for m in(-1,1)]; sph(b,(0,-.03,.02),(.06,.06,.06),bm_)
            for m in(-1,1): [tube(by,[(m*(.215+.05*j),-.37,1.0),(m*(.235+.075*j),-.42,1.07)],.012,mat('2A1A24')) for j in(0,1,2)]
        s.arm(0); s.arm(1); s.set()
    def arm(s,i,h=None,elb=None,rot=(0,0,0)):
        m=(-1,1)[i]; h=Vector(h or (m*.68,-.16,.62)); a=Vector((m*.48,-.05,1.05)); e=Vector(elb) if elb else (a+h)/2+Vector((m*.12,.05,-.04)); settube(s.arms[i],[a,e,h]); d=(h-e).normalized(); q=Vector((0,0,-1)).rotation_difference(d); s.hands[i].location=h+d*.04; s.hands[i].rotation_mode='QUATERNION'; s.hands[i].rotation_quaternion=q@Euler(rot).to_quaternion()
    def set(s,look=(0,0),op=.7,brow=0,up=0,mouth=0,smile=0,sq=0,lean=0,nod=0): s.face.set(look,op,brow,up); s.mouth.set(mouth,smile); s.body.scale=(1+sq*.4,1+sq*.4,1-sq); s.body.rotation_euler=(nod,lean,0)
    def step(s,ph=None):
        for i,m in enumerate((-1,1)):
            a=0 if ph is None else 2*pi*(ph+i*.5); y=.14*cos(a) if ph is not None else 0; z=max(0,sin(a))*.12 if ph is not None else 0; s.feet[i].location=(m*.26,y,z); s.feet[i].rotation_euler=(0,0,m*.12); settube(s.legs[i],[(m*.25,0,.42),(m*.255,y*.5-.03,.25+z*.5),(m*.26,y,.10+z)])
        s.body.location=(0,0,.34+(.03*abs(sin(2*pi*ph)) if ph is not None else 0))
def bag(p,x,y,z,w,h,q,r,rz=0): e=empty(p,(x,y,z),(0,0,rz)); box(e,(0,0,h/2),(w,.32,h),mat(q,.4,.4),.07); [box(e,(a*w*.28,0,h/2),(.05,.34,h*.98),mat(r,.4,.3),.015) for a in(-1,1)]; tube(e,[(-.1,0,h),(-.08,0,h+.1),(.08,0,h+.1),(.1,0,h)],.02,dk); return e
def plane(p,loc,s=1,rz=0):
    e=empty(p,loc,(0,0,rz)); e.scale=(s,s,s); lathe(e,(0,0,0),[(.05,-2.6),(.28,-2.0),(.5,-1.1),(.52,.9),(.44,1.7),(.24,2.15),(.04,2.3)],wht,(0,pi/2,0)); 
    for m in(-1,1): box(e,(-.1,m*1.4,-.12),(.8,2.2,.10),mat('FF7A4A',.4,.3),.045,(0,0,m*.32)); box(e,(-2.25,m*.5,.12),(.42,.9,.07),mat('FF7A4A',.4,.3),.03,(0,0,m*.3)); sph(e,(.15,m*1.05,-.34),(.36,.17,.17),teal)
    box(e,(-2.25,0,.62),(.55,.09,1.0),mat('FF7A4A',.4,.3),.04,(0,-.35,0))
    for m in(-1,1): [sph(e,(1.1-.36*i,m*.485,.14),(.085,.05,.10),dk,seg=14) for i in range(8)]; sph(e,(1.78,m*.30,.24),(.18,.14,.12),dk,seg=16)
    return e
# ---------- check-in hall
b4,A_=newset('air',300); AX=300
box(A_,(0,0,-.06),(30,14,.12),tileM,0); box(A_,(0,4.6,.5),(30,.2,1.0),mat('2F6E9E',.6,.1),0); box(A_,(0,4.6,5.0),(30,.2,.5),wht,0)
for x in range(-7,8): box(A_,(x*1.9,4.6,2.8),(.13,.18,4.2),wht,.03)
box(A_,(0,4.6,2.9),(30,.12,.09),wht,.02); [cloud(A_,*c) for c in((-6,26,8,1.8),(3,28,11,2.1),(9,26,6,1.4))]; plane(A_,(-3.6,13,1.9),1.15,.25); box(A_,(0,16,-.3),(80,22,.1),mat('9AA6B8',.8,0),0)
box(A_,(.35,1.9,3.55),(3.6,.16,.72),dk,.08); text(A_,'CHECK-IN',(.35,1.81,3.55),.50,mat('FFD23F',.4,0,1.2)); [tube(A_,[(x,1.9,3.8),(x,1.9,5)],.025,steel) for x in(-1.1,1.8)]
box(A_,(1.55,.75,.52),(1.35,.62,1.04),teal,.07); box(A_,(1.55,.70,1.07),(1.50,.80,.08),wht,.03); box(A_,(1.55,.42,.55),(1.0,.05,.62),mat('3FB8C8',.4,.3),.03); box(A_,(-2.9,2.6,.55),(1.6,.62,1.1),teal,.07); box(A_,(-2.9,2.55,1.12),(1.75,.8,.08),wht,.03)
box(A_,(0,.75,.13),(1.35,1.9,.26),steel,.05); box(A_,(0,.75,.275),(1.12,1.75,.05),rub,.02); SCR=box(A_,(1.12,.30,1.42),(.62,.09,.42),dk,.04); tube(A_,[(1.12,.34,1.08),(1.12,.34,1.3)],.03,steel)
S1=text(A_,'25 KG',(1.12,.245,1.42),.17,mat('7DF0B8',.4,0,2)); S2=text(A_,'+2 KG',(1.12,.245,1.42),.18,mat('FF5B4E',.4,0,3)); S3=text(A_,'OK!',(1.12,.245,1.42),.22,mat('7DF0B8',.4,0,3))
bag(A_,-2.6,.6,0,.62,.85,'E2508F','B9306A',.3); bag(A_,2.75,-.3,0,.6,.8,'4F9AE8','2F6EB8',-.2)
end('air',b4)
# ---------- belt and x-ray machine
b4,X_=newset('belt',340); BLX=340
box(X_,(0,0,-.06),(30,14,.12),tileM,0); box(X_,(0,4.6,2.6),(30,.2,5.4),mat('F2D9C8',.8,0),0); box(X_,(0,4.48,1.0),(30,.1,.18),mat('FF7A4A',.6,.1),.02); [box(X_,(x,4.46,3.0),(1.5,.06,1.0),mat(q,.6,0),.05) for x,q in((-3.2,'4FC8E8'),(.2,'FFC93A'),(3.4,'9A7AE8'))]; [text(X_,s_,(x,4.42,3.0),.34,wht) for x,s_ in((-3.2,'GATE 1'),(.2,'GATE 2'),(3.4,'GATE 3'))]
box(X_,(0,0,.36),(16,1.05,.5),steel,.05); BELT=box(X_,(0,0,.63),(16,.92,.06),rub,.02); [box(X_,(0,m*.53,.68),(16,.08,.14),mat('FF7A4A',.4,.3),.03) for m in(-1,1)]
mc=empty(X_,(1.75,0,0)); box(mc,(.55,0,2.42),(2.1,1.7,.5),teal,.12); [box(mc,(.55,m*.74,1.35),(2.1,.22,1.8),teal,.08) for m in(-1,1)]; box(mc,(.75,0,1.4),(1.6,1.3,1.5),mat('0A0A14',.9,0),0); text(mc,'X-RAY',(.55,-.87,2.42),.36,mat('FFD23F',.4,0,1.5)); sph(mc,(1.2,-.1,2.75),(.13,.13,.13),mat('FF4A3A',.3,.3,2)); STR=[box(mc,(-.46,-.52+.13*i,1.48),(.03,.115,1.45),mat('4A4668',.6,.1),.01) for i in range(9)]
box(mc,(.55,-.87,1.45),(1.1,.05,.7),dk,.05); box(mc,(.55,-.90,1.45),(.95,.03,.56),mat('2FA8C8',.3,.3,.8),.03)
MB=empty(X_); bag(MB,-1.55,0,.66,.62,.8,'4FAE7A','2F7E5A',.12); bag(MB,1.35,0,.66,.7,.62,'E2508F','B9306A',-.1)
end('belt',b4)
# ---------- the x-ray picture
b4,R_=newset('scan',380); RX=380
def em(h,s=1.0): return mat(h,.9,0,s)
box(R_,(0,1,0),(12,.1,14),em('04142E',.8),0); [box(R_,(0,.93,z*.55-4),(12,.01,.012),em('0E3A66',.8),0) for z in range(16)]; [box(R_,(x*.55-4,.93,0),(.012,.01,12),em('0E3A66',.8),0) for x in range(16)]
XB=empty(R_); XF=empty(XB); fl=em('1E6E9E',.75); bn=em('D8F6FF',1.6)
def flat(x,z,rx,rz,m,y=.5): return sph(XF,(x,y,z),(rx,.02,rz),m,seg=36)
flat(0,1.25,.78,.70,fl); [flat(m*.80,1.18,.12,.17,fl) for m in(-1,1)]; flat(0,-.05,.46,.70,fl); flat(0,-.45,.40,.42,fl)
[tube(XF,[(m*.36,.5,.35),(m*.72,.5,.0),(m*.86,.5,-.42)],.13,fl) for m in(-1,1)]; [tube(XF,[(m*.20,.5,-.7),(m*.22,.5,-1.1),(m*.22,.5,-1.45)],.16,fl) for m in(-1,1)]; [flat(m*.25,-1.55,.24,.13,fl) for m in(-1,1)]
flat(0,1.32,.58,.52,bn,.44); [flat(m*.24,1.32,.17,.20,em('06203F',.8),.40) for m in(-1,1)]; flat(0,1.08,.05,.08,em('06203F',.8),.40); box(XF,(0,.44,.80),(.42,.02,.20),bn,.05); [box(XF,(-.15+.1*i,.40,.82),(.012,.02,.16),em('06203F',.8),0) for i in range(4)]
[sph(XF,(0,.42,.48-.115*i),(.055,.03,.045),bn,seg=14) for i in range(9)]; [tube(XF,[(0,.42,.40-.13*i),(m*.24,.42,.42-.13*i),(m*.30,.42,.28-.13*i)],.024,bn) for m in(-1,1) for i in range(4)]
[tube(XF,[(m*.34,.42,.32),(m*.70,.42,.0)],.035,bn) for m in(-1,1)]; [tube(XF,[(m*.72,.42,-.04),(m*.86,.42,-.42)],.032,bn) for m in(-1,1)]; [tube(XF,[(m*.20,.42,-.62),(m*.22,.42,-1.06)],.045,bn) for m in(-1,1)]; [tube(XF,[(m*.22,.42,-1.13),(m*.22,.42,-1.48)],.036,bn) for m in(-1,1)]; tube(XF,[(-.24,.42,-.56),(0,.42,-.64),(.24,.42,-.56)],.06,bn)
WF=empty(XF,(0,.34,-.22)); wm=em('FFB02E',2.0); [box(WF,(-.21+.105*i,0,0),(.045,.03,.50),wm,.012) for i in range(5)]; [box(WF,(0,0,-.21+.105*i),(.50,.03,.045),wm,.012) for i in range(5)]; box(WF,(.04,-.03,.04),(.13,.03,.11),em('FFF3A0',2.4),.02)
SCAN=box(R_,(0,.2,0),(.03,.01,8),em('7DF0FF',2),0); [text(R_,'%s'%s_,(x,.3,z),.2,em('7DF0B8',1.6)) for s_,x,z in(('BAG No 12A',-.62,2.55),)]
end('scan',b4)
# ---------- last summer
b4,F_=newset('room',420); FX_=420
pk=mat('F7B8C8',.9,0); box(F_,(0,0,-.06),(20,9,.12),mat('F2D08A',.8,0),0); box(F_,(0,2.6,3),(20,.2,6.4),nmat('wp',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',x,9)),0),'F7B8C8','FBCBD6'),.9,0),0); cyl(F_,(0,-.1,.01),1.7,.03,mat('6FC8E0',.95,0)); box(F_,(1.65,2.44,2.9),(1.2,.1,1.3),wht,.04); box(F_,(1.65,2.40,2.9),(1.0,.08,1.1),mat('8FD3F0',.2,.3,.7),.02); sph(F_,(1.75,2.36,3.05),(.2,.02,.2),mat('FFD23F',.5,0,1)); box(F_,(-1.75,1.6,.35),(1.6,1.7,.5),mat('7A8AE8',.8,0),.12); box(F_,(-1.75,2.35,.8),(1.7,.16,1.5),mat('B0703A',.5,.2),.06); sph(F_,(-1.6,1.9,.72),(.5,.28,.17),wht)
CL=[]; [CL.append(sph(F_,(x,y,z),r,mat(q,.8,0),seg=18)) for x,y,z,r,q in((-1.25,-.7,.06,(.25,.18,.08),'E2503F'),(1.2,-.8,.06,(.28,.17,.07),'4FAE7A'),(1.35,.3,.06,(.2,.2,.07),'FFF6E2'))]; bb=empty(F_,(-1.35,.35,.17)); sph(bb,(0,0,0),(.17,.17,.15),mat('FFD23F',.35,.5)); sph(bb,(.05,-.10,.18),.10,mat('FFD23F',.35,.5)); sph(bb,(.07,-.20,.17),(.05,.05,.02),mat('FF8A2E',.35,.4),seg=14)
SLV=empty(None,(0,90,0)); [tube(SLV,[(m*.5,-.05,.62+.1*m),(m*.74,-.1,.60),(m*.86,-.12,.36)],.07,mat(q,.8,0)) for m,q in((-1,'E2503F'),(1,'4FAE7A'))]; sph(SLV,(.42,-.27,.20),(.13,.07,.09),mat('FFF6E2',.8,0),seg=16)
end('room',b4)
# ---------- sky for the plane, baggage claim
b4,K1=newset('sky',460); PL=plane(K1,(0,0,2.0),1.0); [cloud(K1,*c) for c in((-4,5,.6,1.2),(3,6,3.6,1.1),(6,4,.2,1.3),(-1,8,5.0,1.4),(-7,7,3.6,1.2),(10,6,2.6,1.2))]; box(K1,(0,10,-6),(90,60,.2),mat('5DBB6A',.9,0),0); end('sky',b4)
b4,C_=newset('claim',520); CX=520
box(C_,(0,0,-.06),(40,14,.12),tileM,0); box(C_,(0,4.2,2.8),(40,.2,5.8),mat('BFE3E0',.8,0),0); box(C_,(0,4.08,1.1),(40,.1,.2),teal,.02); box(C_,(0,3.2,3.75),(3.5,.16,.85),dk,.08); text(C_,'BAGGAGE',(0,3.11,3.90),.40,mat('FFD23F',.4,0,1.2)); text(C_,'CLAIM',(0,3.11,3.54),.30,mat('FFFFFF',.4,0,1)); [tube(C_,[(x,3.2,4.1),(x,3.2,5.6)],.025,steel) for x in(-1.4,1.4)]
for y in(0,2.0): box(C_,(0,y,.20),(30,1.15,.40),steel,.05); box(C_,(0,y,.43),(30,1.0,.06),rub,.02); [box(C_,(0,y+m*.57,.44),(30,.07,.12),teal,.03) for m in(-1,1)]
CB=empty(C_); [bag(CB,*a) for a in((-3.6,0,.46,.62,.8,'4F9AE8','2F6EB8',.1),(4.6,0,.46,.7,.6,'4FAE7A','2F7E5A',-.1),(-9.5,0,.46,.62,.8,'E8902E','B86A1E',.1))]; CB2=empty(C_); [bag(CB2,*a) for a in((-3,2,.46,.6,.8,'9A7AE8','6A4AB8',.1),(-.8,2,.46,.7,.6,'E2503F','A8302A',0),(1.6,2,.46,.6,.85,'FFC93A','C8902A',.1),(3.8,2,.46,.7,.62,'4FC8E8','2F98B8',0),(-5.2,2,.46,.7,.62,'4FAE7A','2F7E5A',0))]
end('claim',b4)
# ---------- people
def make_agent():
    H=Human('F2C2A0','E8B84A',mat('1F6E9E',.65,.05),'3E9A7E',True,1.25); hm=mat('E8B84A',.5,.25); blend([sph(None,(0,.09,.13),(.445,.39,.37),None,seg=28)]+[sph(None,(x,-.24+abs(x)*.3,.36-abs(x)*.25),(.14,.11,.09),None,(0,x*1.5,0),16) for x in(-.26,-.10,.08,.24)]+[sph(None,(0,.18,.52),(.20,.19,.18),None,seg=20)],.018,hm,H.head)
    cyl(H.head,(-.14,-.10,.50),.17,.10,mat('1F6E9E',.6,.1),(-.35,-.3,0),.03); tube(H.body,[(-.12,-.12,.86),(0,-.20,.80),(.12,-.12,.86)],.045,mat('FF7A4A',.6,.1)); sph(H.body,(.03,-.225,.79),(.055,.04,.05),mat('FF7A4A',.6,.1)); tube(H.body,[(.05,-.225,.78),(.10,-.235,.62)],.035,mat('FF7A4A',.6,.1)); [sph(H.head,(m*.44,-.02,-.12),.035,yel,seg=14) for m in(-1,1)]; return H
def make_ribbon_guy():
    H=Human('C88A5A','2E2422',mat('8A6AD0',.7,.05),'5A3A24',True,1.05); bd=mat('2E2422',.7,.05); blend([sph(None,(0,.03,-.17),(.37,.36,.24),None,seg=24)]+[sph(None,(.14*x,-.30+.05*abs(x),-.27),(.11,.10,.10),None,seg=14) for x in(-1.6,-.8,0,.8,1.6)],.02,bd,H.head); H.mouth.e.location=(0,-.415,-.17); [sph(H.head,(m*.07,-.42,-.075),(.09,.045,.035),bd,(0,m*.3,0),16) for m in(-1,1)]
    r=mat('F0465A',.35,.4); b=empty(H.head,(0,-.12,.44),(-.2,0,0)); [sph(b,(m*.22,0,.06),(.23,.09,.15),r,(0,-m*.4,0)) for m in(-1,1)]; sph(b,(0,-.04,.03),(.085,.08,.085),r); tube(H.head,[(-.44,0,.1),(-.25,0,.40),(0,-.02,.47),(.25,0,.40),(.44,0,.1)],.03,r); return H
