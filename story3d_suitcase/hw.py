from base import *
import base
FONT=bpy.data.fonts.load('/home/claude/cosmeow/l.ttf')
def text(par,s,loc,size,m,rot=(pi/2,0,0),ext=.012):
    cu=bpy.data.curves.new('tx','FONT'); cu.body=s; cu.font=FONT; cu.size=size; cu.extrude=ext; cu.align_x='CENTER'; cu.align_y='CENTER'; return obj('tx',cu,m,par,loc,rot)
def prism(par,loc,w,d,h,m,bev=.05,over=0):
    def f(b):
        v=[b.verts.new(p) for p in((-w/2,-d/2,0),(w/2,-d/2,0),(0,-d/2,h),(-w/2,d/2,0),(w/2,d/2,0),(0,d/2,h))]
        for q in((0,1,2),(5,4,3),(1,0,3,4),(2,1,4,5),(0,2,5,3)): b.faces.new([v[i] for i in q])
    me=bm_me(f); o=obj('p',me,m,par,loc); d_=o.modifiers.new('b','BEVEL'); d_.width=bev; d_.segments=4; d_.limit_method='NONE'; o.modifiers.new('w','WEIGHTED_NORMAL'); return o
# ---------- the house that walks
class House:
    def __init__(s):
        s.root=empty(); s.body=empty(s.root,(0,0,.52)); by=empty(s.body); s.by=by
        wall=nmat('siding',lambda M,mx,x,y,z:mx(M('LESS_THAN',M('MODULO',M('ADD',z,10),.17),.018),'FFCB5C','D9973A'),.55,.12); trim=mat('FFF6E2',.5,.15); roofm=nmat('roof',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',z,38)),.2),'D8433E','B9302F'),.5,.2)
        s.wall=wall; W_,D_,H_=1.95,1.5,1.62; box(by,(0,0,H_/2),(W_,D_,H_),wall,.09); box(by,(0,0,.05),(W_+.08,D_+.08,.14),mat('9AA0B8',.7,0),.05)
        prism(by,(0,0,H_-.02),W_-.06,D_-.04,.98,wall,.03)
        for m in(-1,1):      # two thick roof boards
            L_=1.42; a=math.atan2(.98,(W_-.06)/2); o=box(by,(m*.52,0,H_+.50),(L_,D_+.34,.14),roofm,.055,(0,m*a,0))
        cyl(by,(0,0,H_+1.03),.085,D_+.36,mat('B9302F',.5,.2),(pi/2,0,0),.03)
        box(by,(.58,.15,H_+.88),(.30,.30,.62),mat('C8664A',.7,.05),.03); box(by,(.58,.15,H_+1.20),(.38,.38,.10),trim,.03)
        cyl(by,(0,-D_/2-.015,H_+.44),.15,.06,trim,(pi/2,0,0),.02); cyl(by,(0,-D_/2-.03,H_+.44),.115,.06,mat('8FD3F0',.1,.6),(pi/2,0,0),.01); box(by,(0,-D_/2-.06,H_+.44),(.22,.015,.02),trim,0); box(by,(0,-D_/2-.06,H_+.44),(.02,.015,.22),trim,0)
        fy=-D_/2; s.fy=fy
        for m in(-1,1):      # window eyes
            box(by,(m*.52,fy-.01,1.08),(.66,.10,.66),trim,.04); box(by,(m*.52,fy-.035,1.08),(.54,.08,.54),mat('2C4A86',.3,.5),.02); box(by,(m*.52,fy-.10,.72),(.62,.20,.12),mat('8A5636',.6,.1),.03)
            for i in range(5): x=m*.52-.24+i*.12; sph(by,(x,fy-.12,.81+.025*(i%2)),(.06,.06,.055),mat(('FF7FB0','FF5B6E','FFFFFF')[i%3],.6,0),seg=16); sph(by,(x+.05,fy-.10,.775),(.05,.05,.03),mat('4FAE57',.7,0),seg=14)
        s.face=Face(by,.52,fy+.02,1.10,.235,'4A8FE0',mat('F08A5A',.5,.2),mat('8A3A22',.55,.1),.44,.045,.10)
        box(by,(0,fy-.01,.36),(.60,.10,.80),trim,.04); box(by,(0,fy-.03,.36),(.48,.09,.70),mat('3A0E1E',.6,0),.02)
        s.tongue=sph(by,(0,fy-.06,.08),(.19,.10,.09),mat('F0667E',.5,.3)); s.door=empty(by,(-.24,fy-.09,.36)); dm=mat('2F9E8F',.35,.5); box(s.door,(.24,0,0),(.48,.06,.70),dm,.025); [box(s.door,(.24,-.035,z),(.32,.02,.24),mat('3FB8A6',.35,.4),.015) for z in(-.16,.16)]; sph(s.door,(.41,-.06,-.02),.038,mat('FFC61A',.2,.5,0,.6))
        gl=mat('FFFFFF',.55,0); 
        s.arms=[tube(s.root,[(m*.97,0,1.2),(m*1.2,-.1,.95),(m*1.2,-.2,.7)],.062,wall) for m in(-1,1)]; s.hands=[hand(s.root,gl,m,1.75) for m in(-1,1)]
        pants=mat('5A6EA8',.7,0); s.legs=[tube(s.root,[(m*.45,0,.58),(m*.46,-.02,.35),(m*.47,0,.12)],.115,pants) for m in(-1,1)]; bt=mat('8A4A2E',.4,.4)
        s.feet=[]
        for m in(-1,1): e=empty(s.root,(m*.48,0,0)); sph(e,(0,-.10,.10),(.17,.27,.12),bt); cyl(e,(0,.0,.17),.14,.16,bt,bev=.03); box(e,(0,-.10,.02),(.32,.50,.05),mat('4A2A1E',.6,0),.02); s.feet.append(e)
        s.arm(0); s.arm(1); s.set()
    def arm(s,i,h=None,elb=None,rot=(0,0,0)):
        m=(-1,1)[i]; h=Vector(h or (m*1.24,-.22,.70)); a=Vector((m*.97,-.1,1.22)); e=Vector(elb) if elb else (a+h)/2+Vector((m*.15,.06,-.08)); settube(s.arms[i],[a,e,h]); d=(h-e).normalized(); q=Vector((0,0,-1)).rotation_difference(d); s.hands[i].location=h+d*.05; s.hands[i].rotation_mode='QUATERNION'; s.hands[i].rotation_quaternion=q@Euler(rot).to_quaternion()
    def set(s,look=(0,0),op=.72,brow=0,up=0,mouth=0,sq=0,lean=0,nod=0):
        s.face.set(look,op,brow,up); s.door.rotation_euler=(0,0,-1.75*mouth); s.tongue.scale=(.19,.10+.05*mouth,.09); s.body.scale=(1+sq*.35,1+sq*.35,1-sq); s.body.rotation_euler=(nod,lean,0)
    def step(s,t,amp=.18,sp=2.2):
        for i,m in enumerate((-1,1)):
            u=t*sp+(.5 if i else 0); a=2*pi*u; y=amp*cos(a); z=max(0,sin(a))*amp*.8; s.feet[i].location=(m*.48,y,z); settube(s.legs[i],[(m*.45,0,.58),(m*.47,y*.5-.05,.36+z*.5),(m*.48,y,.14+z)])
        s.body.location.z=.52+.04*abs(sin(2*pi*t*sp))
    def rest(s): 
        s.body.location=(0,0,.52); s.body.rotation_euler=(0,0,0)
        for i,m in enumerate((-1,1)): s.feet[i].location=(m*.48,0,0); s.feet[i].rotation_euler=(0,0,m*.12); settube(s.legs[i],[(m*.45,0,.58),(m*.46,-.02,.35),(m*.48,0,.14)])
SETS={}
def begin(): return set(bpy.data.objects)
def end(name,before): SETS[name]=[o for o in bpy.data.objects if o not in before]
grass=nmat('gr',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('ADD',M('SINE',M('MULTIPLY',x,2.1)),M('SINE',M('MULTIPLY',y,2.7))),0),'6FBF4A','7CCB55'),.9,0)
def tree(p,x,y,s=1,q='4FA84A'):
    e=empty(p,(x,y,0)); cyl(e,(0,0,.6*s),.10*s,1.3*s,mat('8A5636',.8,0)); [sph(e,(a*s,b*s,c*s),r*s,mat(q,.8,0),seg=24) for a,b,c,r in((0,0,1.7,.62),(-.38,.1,1.45,.42),(.40,-.05,1.5,.45),(.05,0,2.15,.42))]
def cloud(p,x,y,z,s=1): [sph(p,(x+a*s,y,z+b*s),(r*s*1.25,r*s*.7,r*s),mat('FFFFFF',.9,0,.25),seg=20) for a,b,r in((0,0,.8),(-.9,-.15,.55),(.95,-.12,.6),(.35,.35,.6))]
def minihouse(p,x,y,w,h,q,r,rz=0):
    e=empty(p,(x,y,0),(0,0,rz)); box(e,(0,0,h/2),(w,w*.8,h),mat(q,.7,0),.06); prism(e,(0,0,h-.02),w*1.15,w*.95,w*.5,mat(r,.7,0),.05); gl=mat('BFE6F4',.15,.5); tr=mat('FFF6E2',.6,0)
    for a in(-1,1):
        for z in([.62] if h<2.4 else [.32,.72]): box(e,(a*w*.25,-w*.4,h*z),(w*.26,.05,w*.26),tr,.02); box(e,(a*w*.25,-w*.4-.02,h*z),(w*.2,.05,w*.2),gl,.01)
    box(e,(0,-w*.4,h*.17),(w*.2,.06,h*.34),mat('8A4A34',.5,.2),.02)
def person_reset(H):
    H.root.location=(0,60,0)
# ---------- street
b4=begin(); ST=empty()
box(ST,(0,14,-.12),(60,25.2,.12),grass,0); box(ST,(0,-.1,-.05),(60,3.4,.12),nmat('pv',lambda M,mx,x,y,z:mx(M('MINIMUM',M('GREATER_THAN',M('MODULO',M('ADD',x,100),1),.03),M('GREATER_THAN',M('MODULO',M('ADD',y,100.1),1),.03)),'B8A894','E6D9C6'),.8,0),0); box(ST,(0,-1.85,-.05),(60,.16,.16),mat('CFC4B4',.7,0),.02)
box(ST,(0,-5,-.12),(60,6.3,.1),mat('5A6078',.8,0),0); [box(ST,(x*2.4-24,-5,-.065),(1.3,.14,.012),mat('FFF3C4',.7,0),0) for x in range(21)]; box(ST,(0,-12.2,-.1),(60,8,.12),grass,0)
for x,y,w,h,q,r in((-5.4,7.5,2.6,2.7,'F2A7B8','6A5AA8'),(-1.6,8.3,2.5,2.2,'9AD8D0','D8704A'),(6.0,7.6,2.7,2.8,'B9A8F0','C84A5A'),(9.8,8.2,2.6,2.3,'F7D9A0','4A86A8'),(-9.4,8,2.6,2.3,'F7D9A0','4A86A8')): minihouse(ST,x,y,w,h,q,r)
for x,y,w,h,q,r in((-5,-13,2.7,2.7,'F7D9A0','D8704A'),(-1,-13.4,2.6,2.2,'F2A7B8','4A86A8'),(3.2,-13,2.7,2.8,'9AD8D0','6A5AA8'),(7.4,-13.2,2.6,2.3,'B9A8F0','C84A5A')): minihouse(ST,x,y,w,h,q,r,pi)
for x,y,s,q in((-3.4,5.0,1.1,'4FA84A'),(3.6,6.0,1.35,'5DB552'),(-7.6,5.5,1.2,'5DB552'),(8.0,5.2,1.1,'4FA84A'),(-3,-11,1.2,'5DB552'),(1.2,-10.8,1,'4FA84A'),(5.4,-11,1.3,'5DB552'),(-7,-10.8,1,'4FA84A')): tree(ST,x,y,s,q)
for i in range(30): 
    x=-11.6+i*.8; box(ST,(x,3.0,.32),(.14,.05,.66),mat('FFF6E2',.7,0),.02)
box(ST,(0,3.04,.42),(24,.04,.08),mat('FFF6E2',.7,0),.01); [cloud(ST,*c) for c in((-6,24,9,1.7),(5,26,12,2.0),(-1,28,15,1.5),(12,24,8,1.5),(-5,-28,10,2),(6,-28,12,1.6))]
bs=empty(ST,(-.0,0,0)); BSX=-1.5; cyl(bs,(BSX,.35,1.35),.05,2.7,mat('5A6EA8',.35,.4)); cyl(bs,(BSX,.35,.03),.2,.06,mat('5A6EA8',.5,.2)); box(bs,(BSX,.27,2.62),(.86,.07,.60),mat('2F6FD8',.35,.4),.05); text(bs,'BUS',(BSX,.225,2.70),.30,mat('FFFFFF',.5,0)); text(bs,'STOP',(BSX,.225,2.47),.17,mat('FFD23F',.5,0))
box(bs,(BSX,.28,1.75),(.44,.05,.56),mat('FFF6E2',.6,0),.02); [box(bs,(BSX,.25,1.92-.08*i),(.34-.08*(i%2),.01,.025),mat('5A6078',.8,0),0) for i in range(5)]
# suitcase (opens) with a toilet inside
CASE=empty(None); cm=mat('E2503F',.45,.3); cs=mat('8A4A2E',.5,.2)
box(CASE,(0,0,.33),(.78,.30,.58),cm,.06); [box(CASE,(x,0,.33),(.07,.315,.595),cs,.015) for x in(-.22,.22)]; tube(CASE,[(-.13,0,.62),(-.10,0,.73),(.10,0,.73),(.13,0,.62)],.025,cs); [sph(CASE,(m*a,n*.13,.10),.055,mat('FFC61A',.3,.4),seg=16) for a in(.36,) for m in(-1,1) for n in(-1,1)]; [box(CASE,(x,-.16,z),(w,.012,w*.7),mat(q,.6,0),.01,(0,r,0)) for x,z,w,q,r in((-.02,.42,.20,'FFD23F',.2),(.05,.20,.17,'8FD3F0',-.15))]
CO=empty(None); box(CO,(0,0,.09),(1.25,.86,.18),cm,.05); box(CO,(0,-.0,.17),(1.13,.74,.05),mat('F6E3C8',.8,0),.01); lid=empty(CO,(0,.42,.17),(-.35,0,0)); box(lid,(0,.02,.42),(1.25,.16,.84),cm,.05); box(lid,(0,-.055,.42),(1.12,.04,.72),mat('F6E3C8',.8,0),.01)
po=mat('FFFFFF',.12,.8); TO=empty(CO,(0,.0,.16)); lathe(TO,(0,-.05,0),[(.13,0),(.12,.10),(.15,.18),(.22,.28),(.235,.33)],po,sc=(1,1.15,1)); cyl(TO,(0,-.05,.345),.235,.035,mat('F3E9E0',.2,.6),bev=.012).scale=(1,1.17,1); tl=cyl(TO,(0,.185,.565),.22,.035,mat('F3E9E0',.2,.6),(pi/2-.12,0,0),.012); tl.scale=(1,1.1,1); box(TO,(0,.29,.52),(.46,.17,.40),po,.05); box(TO,(0,.29,.735),(.50,.20,.05),po,.02); cyl(TO,(.15,.18,.66),.02,.05,mat('D8DCE8',.15,.5,0,.8),(pi/2,0,0),.005)
cyl(CO,(.44,-.12,.27),.10,.16,mat('FFFFFF',.9,0),(0,0,0),.01); cyl(CO,(.44,-.12,.275),.035,.165,mat('B08A6A',.9,0),bev=0); sph(CO,(-.44,-.14,.27),(.13,.09,.08),mat('FFD23F',.35,.5)); sph(CO,(-.36,-.16,.37),.065,mat('FFD23F',.35,.5)); sph(CO,(-.33,-.22,.36),(.03,.035,.014),mat('FF8A2E',.35,.4),seg=14); sph(CO,(-.38,-.222,.385),.011,mat('1A1014',.3,0),seg=10)
# ---------- bus, door side is +Y
BUS=empty(ST,(0,-3.6,0)); bm=mat('3FA8E8',.25,.7); wt=mat('FFF6E2',.35,.4); gw=mat('24365E',.08,.8)
box(BUS,(2.9,0,1.55),(8.2,2.1,2.5),bm,.22); box(BUS,(2.9,0,2.86),(7.9,1.95,.2),wt,.09); box(BUS,(2.9,1.04,1.02),(8.0,.05,.16),wt,.02)
for i in range(4): box(BUS,(2.0+i*1.45,1.05,2.05),(1.22,.05,.85),wt,.05); box(BUS,(2.0+i*1.45,1.065,2.05),(1.10,.05,.73),gw,.04)
box(BUS,(-.05,1.03,1.52),(1.52,.08,2.2),wt,.05); box(BUS,(-.05,1.05,1.52),(1.32,.08,2.04),mat('3A3050',.8,0),.03); text(BUS,'7',(-1.0,1.075,2.45),.4,mat('FFD23F',.4,0,1),(pi/2,0,pi))
BD=[empty(BUS,(-.05+m*.66,1.11,1.52)) for m in(-1,1)]
for m,e in zip((-1,1),BD): box(e,(-m*.33,0,0),(.64,.05,2.0),bm,.03); box(e,(-m*.33,.02,.25),(.46,.04,1.25),gw,.03)
for x in(-.4,1.2,5.6):
    if x==-.4: continue
    cyl(BUS,(x,.95,.42),.46,.3,mat('2A2438',.8,0),(pi/2,0,0),.05); cyl(BUS,(x,1.09,.42),.22,.08,mat('D8DCE8',.3,.4),(pi/2,0,0),.02)
end('street',b4)
# ---------- beach
b4=begin(); BX=empty(None,(80,0,0)); sand=nmat('sand',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('ADD',M('MULTIPLY',y,6),M('MULTIPLY',M('SINE',M('MULTIPLY',x,1.3)),1.2))),.55),'FBE3AE','F4D594'),.95,0)
box(BX,(0,0,-.06),(60,9,.12),sand,0); box(BX,(0,28,-.10),(90,48,.12),nmat('sea',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('ADD',M('MULTIPLY',y,2.2),M('SINE',M('MULTIPLY',x,.9)))),.85),'22AFCB','7FE3E6'),.12,.6),0); tube(BX,[(x,4.45+.18*sin(x*1.1),.0) for x in range(-14,15)],.09,mat('FFFFFF',.8,0))
def palm(x,y,s):
    e=empty(BX,(x,y,0)); tube(e,[(0,0,0),(.15*s,0,1.2*s),(.5*s,0,2.5*s)],.10*s,mat('A8744A',.8,0))
    for i in range(7): a=i*2*pi/7; tube(e,[(.5*s,0,2.5*s),((.5+.6*cos(a))*s,.6*sin(a)*s,2.8*s),((.5+1.2*cos(a))*s,1.2*sin(a)*s,2.2*s)],.075*s,mat('3FA85A',.7,0))
    [sph(e,((.5+.13*a)*s,-.13*s,2.4*s),.11*s,mat('8A5636',.6,.1),seg=16) for a in(-1,1)]
palm(-3.1,3.0,1.35); palm(3.3,3.4,1.15); [cloud(BX,*c) for c in((-7,30,8,1.8),(6,32,11,2.2),(1,34,6,1.3))]
um=empty(BX,(2.0,2.1,0),(0,.10,0)); cyl(um,(0,0,1.7),.04,3.4,wt); umm=nmat('um',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',M('ARCTAN2',y,x),6)),0),'FF5B6E','FFF6E2'),.7,0); lathe(um,(0,0,2.95),[(1.35,0),(1.2,.22),(.8,.42),(.35,.54),(.03,.58)],umm,sub=0)
box(BX,(-.02,-.35,.012),(3.0,1.6,.03),nmat('tw',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',x,14)),0),'4FC8E8','FFFFFF'),.95,0),.01); sph(BX,(-1.55,-1.0,.22),.22,nmat('bb',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',M('ARCTAN2',z,x),3)),0),'FF5B6E','FFF6E2'),.35,.5))
end('beach',b4)
# ---------- empty plot
b4=begin(); PX=empty(None,(160,0,0)); box(PX,(0,4,-.08),(60,30,.12),grass,0); dirt=nmat('dirt',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('ADD',M('SINE',M('MULTIPLY',x,9)),M('SINE',M('MULTIPLY',y,11))),.6),'9A6A46','86583A'),.95,0); box(PX,(0,.4,-.02),(3.3,2.6,.06),dirt,.03); [box(PX,(x,y,.03),(a,b,.16),mat('B8BCC8',.8,0),.03) for x,y,a,b in((-1.62,.4,.14,2.6),(1.62,.4,.14,2.6),(0,1.66,3.3,.14),(-1.0,-.86,1.2,.14),(1.0,-.86,1.2,.14))]
tube(PX,[(1.15,1.2,0),(1.15,1.2,.55),(1.32,1.2,.68)],.05,mat('D8DCE8',.2,.4,0,.7)); DROP=sph(PX,(1.35,1.2,.5),(.03,.03,.045),mat('7FD0FF',.1,.5),seg=14); [cyl(PX,(-1.15+.2*i,1.25,.18+.05*i),.04,.4+.1*i,mat(q,.4,.2)) for i,q in enumerate(('E2503F','3FA8E8'))]; box(PX,(0,-1.2,.02),(.9,.45,.04),mat('B0703A',.95,0),.015); text(PX,'HOME',(0,-1.2,.045),.22,mat('FFF6E2',.9,0),(0,0,0),.004)
for x,y,w,h,q,r in((-4.2,6.5,2.7,2.7,'F2A7B8','6A5AA8'),(4.2,6.5,2.7,2.5,'9AD8D0','D8704A'),(.0,9.5,2.6,2.3,'B9A8F0','4A86A8')): minihouse(PX,x,y,w,h,q,r)
for x,y,s in((-2.2,4.4,1.0),(2.1,5,1.2),(-6,5,1.2),(6.3,5,1)): tree(PX,x,y,s)
for i in range(24):
    x=-9.2+i*.8; box(PX,(x,3.0,.32),(.14,.05,.66),mat('FFF6E2',.7,0),.02)
box(PX,(0,3.04,.42),(20,.04,.08),mat('FFF6E2',.7,0),.01); [cloud(PX,*c) for c in((-5,24,9,1.6),(4,26,12,1.9))]
ar=empty(PX,(0,.15,0)); am=mat('8A5AC8',.85,0); box(ar,(0,.12,.30),(1.05,.85,.40),am,.12); box(ar,(0,.50,.78),(1.05,.28,1.05),am,.13); [box(ar,(m*.52,.10,.48),(.24,.88,.66),am,.11) for m in(-1,1)]; [cyl(ar,(m*.4,-.22,.06),.05,.12,mat('8A5636',.5,.2)) for m in(-1,1)]
la=empty(PX,(-1.05,.5,0)); cyl(la,(0,0,.03),.18,.05,mat('8A5636',.5,.3)); cyl(la,(0,0,.8),.03,1.55,mat('8A5636',.5,.3)); lathe(la,(0,0,1.45),[(.30,0),(.17,.34)],mat('FFE9B0',.8,0,.9),sub=0)
tb=empty(PX,(1.02,.2,0)); cyl(tb,(0,0,.52),.27,.04,mat('B0703A',.5,.3)); cyl(tb,(0,0,.26),.04,.5,mat('8A5636',.5,.2)); cyl(tb,(0,0,.60),.07,.12,mat('FFF6E2',.3,.5)); 
end('plot',b4)
# ---------- people
class Extra: pass
def make_boy():
    H=Human('E8A878','4A2A1C',stripes('E2503F','FFF0D8',30),'6A4A2E'); hm=mat('4A2A1C',.55,.2); R=random.Random(8); Q=[sph(None,(0,.075,.135),(.43,.395,.365),None,seg=32)]
    for i in range(60):
        th=R.uniform(0,1.75); ph=R.uniform(0,2*pi); d=Vector((cos(ph)*sin(th),sin(ph)*sin(th),cos(th)))
        if d.y<-.35 and d.z<.62: continue
        r=R.uniform(.075,.115); Q.append(sph(None,(d.x*.42,d.y*.39+.03,.11+d.z*.385),(r,r,r),None,seg=14))
    for x in(-.24,-.12,0,.12,.24): Q.append(sph(None,(x,-.29+abs(x)*.25,.36-abs(x)*.12),(.085,.075,.075),None,seg=14))
    blend(Q,.017,hm,H.head); bg=mat('3FA8A0',.6,.1); box(H.body,(0,.24,.62),(.34,.2,.44),bg,.07); [tube(H.body,[(m*.13,.12,.84),(m*.16,-.16,.78),(m*.15,-.19,.60),(m*.17,.05,.46)],.024,bg) for m in(-1,1)]; return H
def make_driver():
    H=Human('9A6242','2A1A14',mat('2F4A8A',.7,0),'4A2E1E',True,1.28); hm=mat('2A1A14',.6,.1); blend([sph(None,(0,.10,.10),(.44,.38,.36),None,seg=28)]+[sph(None,(m*.40,.10,-.12),(.12,.17,.22),None,seg=16) for m in(-1,1)],.02,hm,H.head)
    cp=mat('2F4A8A',.6,.1); cyl(H.head,(0,.02,.40),.40,.12,cp,bev=.03); sph(H.head,(0,.04,.49),(.46,.44,.13),cp); sph(H.head,(0,-.36,.355),(.30,.20,.035),mat('1A2444',.25,.6)); sph(H.head,(0,-.385,.44),(.06,.03,.05),mat('FFC61A',.25,.4,0,.5)); tube(H.body,[(-.05,-.19,.80),(0,-.22,.66),(0,-.23,.50)],.035,mat('E2503F',.6,.1)); return H
def make_gran():
    H=Human('F0C8A8','D8CCE8',mat('4FA88A',.85,0),'5A86B8',True,.98); hm=mat('CDBBEA',.65,.1); R=random.Random(5); Q=[sph(None,(0,.085,.12),(.435,.39,.36),None,seg=28)]
    for i in range(46):
        th=R.uniform(0,1.7); ph=R.uniform(0,2*pi); d=Vector((cos(ph)*sin(th),sin(ph)*sin(th),cos(th)))
        if d.y<-.40 and d.z<.66: continue
        Q.append(sph(None,(d.x*.42,d.y*.39+.03,.12+d.z*.38),(.12,.12,.11),None,seg=14))
    blend(Q,.018,hm,H.head); [tube(H.body,[(m*.10,-.13,.86),(m*.03,-.215,.68),(m*.02,-.24,.45)],.022,mat('FFF6E2',.8,0)) for m in(-1,1)]; pm=mat('FFFFFF',.2,.7); [sph(H.body,(.145*cos(a),-.02+.14*sin(a),.84),.026,pm,seg=12) for a in [k*2*pi/12 for k in range(12)]]
    return H
# ---------- light and sky
sun=bpy.data.lights.new('sun','SUN'); sun.energy=3.6; sun.angle=.06; sun.color=hexc('FFE3B8')[:3]; SUN=obj('SUN',sun)
def sundir(d): SUN.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); SC.world=wd; wd.use_nodes=True; nt=wd.node_tree; BGN=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); nt.links.new(sx.outputs[2],rp.inputs[0]); nt.links.new(rp.outputs[0],BGN.inputs[0]); cr=rp.color_ramp; cr.elements[0].position=0; cr.elements[1].position=.55; cr.elements[0].color=hexc('FFE2B8'); cr.elements[1].color=hexc('2F8FE0'); el=cr.elements.new(.12); el.color=hexc('9FDCF5'); BGN.inputs[1].default_value=.75
cam=bpy.data.cameras.new('c'); CAM=obj('C',cam); SC.camera=CAM; cam.dof.use_dof=True; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.clip_end=300
def shot(p,t,fov=38,ap=8,roll=0):
    p,t=Vector(p),Vector(t); CAM.location=p; q=(t-p).to_track_quat('-Z','Y'); CAM.rotation_mode='QUATERNION'; CAM.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion(); cam.lens=18/math.tan(math.radians(fov)/2); cam.dof.focus_distance=(t-p).length; cam.dof.aperture_fstop=ap
_cur=[None]
def use(n):
    if _cur[0]==n: return
    _cur[0]=n
    for k,v in SETS.items():
        for o in v: o.hide_render=k!=n
# ---------- extras: bus front, sunglasses, tears, drinks
bf=b4=begin(); box(BUS,(-1.17,0,2.05),(.08,1.86,1.05),wt,.05); box(BUS,(-1.20,0,2.05),(.07,1.72,.92),gw,.05); [sph(BUS,(-1.21,m*.72,.92),(.07,.17,.17),mat('FFF6C0',.2,0,3)) for m in(-1,1)]; box(BUS,(-1.19,0,.60),(.12,1.9,.16),wt,.05); box(BUS,(-1.2,0,1.15),(.05,.8,.26),wt,.03); text(BUS,'BEACH',(-1.215,0,2.72),.26,mat('FFD23F',.4,0,1.5),(pi/2,0,-pi/2)); [box(BUS,(-1.24,m*.4,1.9),(.02,.03,.6),wt,0,(m*.5,0,0)) for m in(-1,1)]
SETS['street']+=[o for o in bpy.data.objects if o not in b4]
def glasses(par,ex,ey,ez,w,h):
    e=empty(par,(0,ey,ez)); g=mat('1A1430',.08,1); [box(e,(m*ex,0,0),(w,.05,h),g,min(w,h)*.22) for m in(-1,1)]; box(e,(0,0,h*.2),(ex*2-w*.7,.045,h*.16),g,.01); [box(e,(m*(ex+w*.5),.14,h*.2),(.03,.32,h*.14),g,.008) for m in(-1,1)]; [box(e,(m*ex-w*.18,-.028,h*.12),(w*.12,.01,h*.5),mat('8A7AD8',.2,.5,.4),.01,(0,.45,0)) for m in(-1,1)]; return e
TEAR=[sph(None,(0,90,0),(.05,.03,.075),mat('8FD8FF',.05,.8,.15),seg=18) for _ in(0,1)]
def drink():
    e=empty(None,(0,90,0)); cyl(e,(0,0,.17),.10,.30,mat('FF9A3A',.12,.8),r2=.14); cyl(e,(0,0,.325),.135,.02,mat('FFD23F',.2,.5),bev=.005); tube(e,[(.03,0,.2),(.06,0,.45),(.16,0,.55)],.015,mat('FF5B6E',.5,0)); cyl(e,(-.12,0,.36),.08,.025,mat('FFE04A',.4,.3),(pi/2,0,0),.008); return e
DR=[drink(),drink()]
