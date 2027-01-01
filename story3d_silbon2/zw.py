from hw import *
def newset(n,x): return begin(),empty(None,(x,0,0))
wht=mat('FBF7EE',.45,.2); EM=lambda h,s:mat(h,.9,0,s)
def bone(p,a,b,r=.035):
    m=mat('EDE4C8',.5,.15); a,b=Vector(a),Vector(b); tube(p,[a,(a+b)/2,b],r,m); d=(b-a).normalized(); s_=d.cross(Vector((0,1,0))).normalized(); [sph(p,q+s_*k*r*1.0,r*1.45,m,seg=14) for q in(a,b) for k in(-1,1)]
# ---------- the Whistler: much too tall, much too thin
class Silbon:
    def __init__(s):
        s.root=empty(); s.sk=sk=mat('A9AE9A',.6,.1); sh=mat('B8B09A',.9,0); tr=mat('2C2A3C',.9,0); st=nmat('straw',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',M('SQRT',M('ADD',M('MULTIPLY',x,x),M('MULTIPLY',y,y))),95)),.2),'B8924E','8A6A34'),.9,0)
        s.hip=empty(s.root,(0,0,2.0)); b=s.hip
        lathe(b,(0,0,0),[(.13,-.12),(.17,-.05),(.15,.25),(.19,.62),(.21,.82),(.12,.97),(.06,1.02)],sh,sc=(1,.72,1)); tube(b,[(-.15,-.09,.02),(0,-.14,-.02),(.15,-.09,.02)],.022,mat('8A6A3A',.9,0))
        for i in range(7): x=-.15+.05*i; box(b,(x,-.10+.05*abs(x)*4*.5,-.14-.03*(i%3)),(.055,.02,.16),sh,.008,(0,.1*(-1)**i,0))
        [tube(b,[(-.10+.02*i,-.135-.012*(i%2),.70-.12*i),(.10-.02*i,-.135-.012*(i%2),.66-.12*i)],.008,mat('5A5444',.9,0)) for i in range(4)]
        tube(b,[(0,0,.95),(0,-.03,1.08),(0,-.05,1.2)],.058,sk); s.head=h=empty(b,(0,-.05,1.20))
        blend([sph(None,(0,0,.20),(.185,.18,.20),None,seg=28),sph(None,(0,-.03,.02),(.115,.12,.17),None,seg=24),sph(None,(0,-.17,.10),(.032,.06,.10),None,(.25,0,0),16)]+[sph(None,(m*.105,-.11,.07),(.055,.05,.045),None,seg=16) for m in(-1,1)],.014,sk,h)
        dk=mat('0A080C',1,0); s.pup=[]; s.sock=[]
        for m in(-1,1): s.sock.append(sph(h,(m*.083,-.145,.165),(.058,.035,.052),dk)); s.pup.append(sph(h,(m*.083,-.182,.162),(.016,.010,.016),EM('FFF3B0',9),seg=14))
        s.lip=sph(h,(0,-.142,-.055),(.046,.035,.050),mat('8A7F72',.6,.1)); s.mo=sph(h,(0,-.168,-.055),(.022,.016,.026),dk)
        [tube(h,[(m*.045,-.145,-.02),(m*.085,-.12,-.05),(m*.07,-.105,-.10)],.007,mat('6A6A5A',.9,0)) for m in(-1,1)]
        s.hat=t=empty(h,(0,.02,.285),(.10,0,0)); lathe(t,(0,0,0),[(.66,-.075),(.62,-.045),(.40,.00),(.20,.02),(.19,.05),(.175,.22),(.12,.27),(.03,.275)],st); cyl(t,(0,0,.055),.20,.05,mat('3A2228',.9,0)); R=random.Random(3)
        for i in range(44): a=i*2*pi/44+R.uniform(-.05,.05); r=R.uniform(.70,.78); tube(t,[(.60*cos(a),.60*sin(a),-.045),(r*cos(a),r*sin(a),-.085-R.uniform(0,.05))],.007,st)
        s.arms=[tube(b,[(m*.18,0,.80),(m*.3,0,.2),(m*.3,0,-.5)],.048,sh) for m in(-1,1)]; s.hands=[]
        for m in(-1,1):
            e=empty(b); sph(e,(0,0,-.05),(.05,.03,.085),sk,seg=18); [tube(e,[((i-1.5)*.024,0,-.10),((i-1.5)*.040,-.02,-.20),((i-1.5)*.044,-.045-.01*(i%2),-.31+abs(i-1.5)*.03)],.0125,sk) for i in range(4)]; tube(e,[(-m*.04,0,-.04),(-m*.09,-.02,-.11),(-m*.095,-.04,-.18)],.013,sk); e.rotation_mode='QUATERNION'; s.hands.append(e)
        s.legs=[tube(s.root,[(m*.09,0,1.95),(m*.10,0,1.0),(m*.10,0,.1)],.066,tr) for m in(-1,1)]; s.feet=[sph(s.root,(m*.10,-.08,.05),(.06,.18,.05),sk) for m in(-1,1)]
        s.sack=k=empty(None,(0,90,0)); bu=nmat('bu',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('MULTIPLY',M('SINE',M('MULTIPLY',z,120)),M('SINE',M('MULTIPLY',x,120))),.1),'9A7C4E','7E6238'),.95,0); blend([sph(None,(0,0,-.42),(.30,.26,.32),None,seg=24),sph(None,(.03,0,-.12),(.16,.15,.22),None,seg=20),sph(None,(-.14,-.10,-.45),(.16,.16,.15),None,seg=16),sph(None,(.17,-.08,-.34),(.14,.15,.16),None,seg=16),sph(None,(.02,-.02,.10),(.12,.11,.07),None,seg=16)],.02,bu,k); cyl(k,(.02,0,.03),.085,.045,mat('5A4424',.9,0))
        bone(k,(-.02,-.04,.05),(-.12,-.06,.34)); bone(k,(.05,0,.05),(.15,-.02,.30),.03); bone(k,(.03,-.03,.05),(.05,-.05,.44),.026); bone(k,(-.03,.03,.05),(-.23,0,.24),.026); bone(k,(.06,.03,.05),(.26,.02,.20),.028)
        s.stand(); s.arm(0); s.arm(1)
    def arm(s,i,h=None,elb=None,rot=(0,0,0)):       # relative to the hip
        m=(-1,1)[i]; h=Vector(h or (m*.27,-.05,-.62)); a=Vector((m*.17,0,.80)); e=Vector(elb) if elb else (a+h)/2+Vector((m*.06,.06,0)); settube(s.arms[i],[a,e,h]); d=(h-e).normalized(); s.hands[i].location=h; s.hands[i].rotation_quaternion=Vector((0,0,-1)).rotation_difference(d)@Euler(rot).to_quaternion()
    def stand(s,ph=None,amp=.42):
        s.hip.location=(0,0,2.0)
        for i,(m,l,f) in enumerate(zip((-1,1),s.legs,s.feet)):
            y=z=0
            if ph is not None: a=2*pi*(ph+i*.5); y=amp*cos(a); z=max(0,sin(a))*.22
            f.location=(m*.10,y-.08,.05+z); settube(l,[(m*.09,0,1.95),(m*.10,y*.5-.10-z*.5,1.02+z*.4),(m*.10,y,.10+z)])
    def face(s,look=(0,0),pit=0,yaw=0,tilt=0,eyes=1,o=.5):
        s.head.rotation_euler=(pit,tilt,yaw)
        for m,p in zip((-1,1),s.pup): p.hide_render=eyes<.05; q=.016*max(eyes,.05); p.scale=(q,.010,q); p.location=(m*.083+.022*look[0],-.182,.162+.018*look[1])
        s.mo.scale=(.014+.018*o,.016,.016+.022*o)
# ---------- night on the plains, seen from everywhere
b4=begin(); F_=empty(); gm=nmat('ng',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('ADD',M('SINE',M('MULTIPLY',x,1.7)),M('SINE',M('MULTIPLY',y,2.3))),.1),'2E5A4A','366856'),.95,0)
box(F_,(0,62,-.10),(160,120,.1),gm,0); MN=empty(F_); MOON=cyl(MN,(3.0,95,17.5),9.5,.2,EM('FFF1C4',1.5),(pi/2,0,0),0,seg=64); [cyl(MN,(3.0+a,94.7,17.5+b),r,.2,EM('E8D49A',1.3),(pi/2,0,0),0) for a,b,r in((-3,3,1.9),(2.8,-2.5,2.4),(3.6,3.8,1.1),(-4,-3.6,1.3))]
[sph(F_,(x,88,-3),(w,3,h),mat('1E3A48',1,0),seg=28) for x,w,h in((-34,26,8),(20,30,6.5),(50,22,9))]; R=random.Random(6)
st_=EM('FFFFFF',3); [sph(F_,(R.uniform(-45,45),98,R.uniform(14,62)),R.uniform(.10,.22),st_,seg=8) for _ in range(70)]
def blade(b,x,y,h,w,l): a=R.uniform(0,pi); dx,dy=cos(a)*w,sin(a)*w; v=[b.verts.new(p) for p in((x-dx,y-dy,0),(x+dx,y+dy,0),(x+l*.4+dx*.6,y+dy*.6,h*.6),(x+l*.4-dx*.6,y-dy*.6,h*.6),(x+l,y,h))]; b.faces.new(v[:4]); b.faces.new((v[3],v[2],v[4]))
def grassy(n,x0,x1,y0,y1,h0,h1,par,m):
    def f(b): [blade(b,R.uniform(x0,x1),y0+(y1-y0)*R.random()**1.6,R.uniform(h0,h1),.022,R.uniform(-.2,.2)) for _ in range(n)]
    return obj('grass',bm_me(f),m,par)
grassy(9000,-14,14,3.0,34,.35,.95,F_,mat('4A8A64',.9,0)); [minihouse(F_,x,y,2.4,2.2,'6A5A7A','3A3454') for x,y in((-17,60),)]
end('field',b4)
# ---------- the boy's room; the window is a real hole
b4=begin(); R_=empty(); wp=nmat('wpn',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',x,11)),0),'4A5C9A','5468A8'),.9,0); WY=1.75
box(R_,(-2.45,WY,1.5),(2.9,.16,3.4),wp,0); box(R_,(2.45,WY,1.5),(2.9,.16,3.4),wp,0); box(R_,(0,WY,.45),(2.0,.16,1.3),wp,0); box(R_,(0,WY,3.05),(2.0,.16,.7),wp,0)
wf=mat('E8DCC0',.6,.1); [box(R_,(x,WY-.05,1.9),(.10,.22,1.75),wf,.02) for x in(-1.0,1.0)]; [box(R_,(0,WY-.05,z),(2.1,.22,.10),wf,.02) for z in(1.07,2.73)]; box(R_,(0,WY,1.9),(.055,.08,1.6),wf,.01); box(R_,(0,WY,1.95),(1.9,.08,.055),wf,.01); box(R_,(0,WY-.14,1.03),(2.2,.34,.07),wf,.02)
cm_=mat('C8504E',.95,0)
for m in(-1,1): [tube(R_,[(m*(1.05+.085*i),WY-.2-.03*(i%2),2.85),(m*(1.07+.085*i),WY-.21-.03*(i%2),1.7),(m*(1.03+.09*i),WY-.2-.03*(i%2),.75)],.062,cm_) for i in range(5)]
tube(R_,[(-1.7,WY-.22,2.87),(0,WY-.22,2.87),(1.7,WY-.22,2.87)],.03,mat('C8984A',.4,.3)); box(R_,(0,-1.5,-.06),(8,7,.12),mat('6A4A3A',.7,.1),0); box(R_,(0,-.5,3.42),(8,5,.1),mat('3A4478',.9,0),0)
bd=mat('8A5636',.5,.2); box(R_,(0,1.42,.62),(1.9,.10,1.0),bd,.05); box(R_,(0,.10,.32),(1.85,2.6,.34),mat('E8E0F0',.9,0),.1); BLK=box(R_,(0,-.55,.56),(1.95,1.5,.30),nmat('bl',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',x,15)),.2),'E8A03A','D8703A'),.95,0),.13); sph(R_,(-.45,1.12,.72),(.38,.16,.24),wht)
nt_=empty(R_,(-1.45,.95,0)); box(nt_,(0,0,.35),(.5,.45,.7),bd,.04); cyl(nt_,(0,0,.74),.10,.06,wf); lathe(nt_,(0,0,.86),[(.17,0),(.10,.22)],EM('FFC878',1.6),sub=0); cyl(nt_,(0,0,.82),.02,.14,wf)
[sph(R_,(1.25+a,.85+c,b),r,mat('B8865A',.9,0),seg=20) for a,b,c,r in((0,.20,0,.2),(0,.50,0,.16),(-.12,.63,0,.06),(.12,.63,0,.06),(0,.47,-.14,.07))]
box(R_,(0,-5.2,1.5),(9,.1,4),wp,0); end('room',b4)
# ---------- grandma's doorway
b4,H_=newset('hall',200); HX=200; box(H_,(0,1.6,1.6),(9,.2,4),nmat('hw',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',x,9)),0),'5A3E4E','66485A'),.9,0),0); box(H_,(0,0,-.06),(9,6,.12),mat('5A3A2E',.7,.1),0); box(H_,(.1,1.48,1.25),(1.3,.1,2.5),mat('7A4A30',.5,.2),.04); [box(H_,(.1+x,1.42,z),(.45,.04,.8),mat('8A5838',.5,.2),.03) for x in(-.28,.28) for z in(.65,1.75)]; sph(H_,(.62,1.38,1.2),.05,mat('E8B84A',.3,.4,0,.5)); 
[(box(H_,(x,1.47,z),(.5,.05,.62),mat('C8984A',.4,.3),.02),box(H_,(x,1.44,z),(.40,.04,.52),mat('2A2434',.8,0),0),sph(H_,(x,1.42,z+.04),(.10,.02,.13),mat('B8A890',.8,0),seg=16),sph(H_,(x,1.42,z-.20),(.17,.02,.11),mat('6A5A6A',.8,0),seg=16)) for x,z in((-1.05,1.75),(1.45,1.9))]
end('hall',b4)
CAN=empty(None,(0,90,0)); cyl(CAN,(0,0,0),.10,.03,mat('C8984A',.35,.4,0,.5)); cyl(CAN,(0,0,.11),.035,.20,mat('FFF6E2',.5,.2)); FLM=lathe(CAN,(0,0,.23),[(.006,-.02),(.024,.01),(.018,.05),(.003,.10)],EM('FFB040',14),sub=1)
# ---------- outside the house wall
b4,X_=newset('ext',0); box(X_,(0,-20,1.6),(7,.3,4.2),nmat('ex',lambda M,mx,x,y,z:mx(M('LESS_THAN',M('MODULO',M('ADD',z,10),.24),.02),'7A8AB0','56648A'),.8,0),0); wy=-20.0
box(X_,(.3,wy+.17,1.75),(1.5,.08,1.4),wf,.03); GL=box(X_,(.3,wy+.20,1.75),(1.3,.06,1.2),EM('FFC268',1.3),.01); [box(X_,(.3,wy+.24,1.75),s_,wf,.01) for s_ in((.05,.05,1.2),(1.3,.05,.05))]; HEAD=empty(X_,(.25,wy+.25,1.55)); em_=mat('2A1A2E',1,0); sph(HEAD,(0,0,0),(.24,.02,.24),em_); [sph(HEAD,(.2*cos(a),0,.08+.17*sin(a)),(.09,.02,.09),em_,seg=14) for a in(.3,.9,1.57,2.2,2.8)]; [sph(HEAD,(m*.25,0,-.02),(.05,.02,.07),em_,seg=12) for m in(-1,1)]; sph(HEAD,(0,0,-.42),(.27,.02,.24),em_)
box(X_,(0,-10,-.10),(40,22,.1),gm,0); grassy(2600,-5,5,-19.7,-13,.15,.5,X_,mat('2A5548',.95,0)); pr=prism(X_,(0,-20,3.6),8.2,1.6,2.6,mat('4A3A5A',.8,0),.06)
end('ext',b4)
# ---------- lights for the night
sun.color=hexc('8FB4FF')[:3]
for e_,c_ in zip(cr.elements,('2A4A86','22306E','0E1440')): e_.color=hexc(c_)
L_lamp=light('POINT',(-1.45,.80,1.15),0,'FFB060',.15); L_face=light('AREA',(-.9,-2.6,2.0),0,'FFC890',1.2,to=(0,.2,1.0)); L_cool=light('AREA',(1.6,1.5,2.5),0,'7AA8FF',1.0,to=(0,.2,1.0)); L_can=light('POINT',(HX,-.5,1),0,'FF9A40',.06); L_hf=light('AREA',(HX+1.5,-1.8,2.4),0,'7A90E0',1.2,to=(HX,0,1.0)); L_ghost=light('AREA',(0,-.9,.75),0,'A8D8C0',.5,to=(0,1.1,1.9))
# ---------- the front door, the porch and the row of bones
b4=begin(); P_=empty(); PY=-20.0
sd=nmat('pw',lambda M,mx,x,y,z:mx(M('LESS_THAN',M('MODULO',M('ADD',z,10),.24),.02),'6E80A8','4E5E84'),.8,0); [box(P_,(m*2.35,PY,1.9),(3.5,.2,3.9),sd,0) for m in(-1,1)]; box(P_,(0,PY,3.2),(1.2,.2,1.3),sd,0)
box(P_,(0,PY+.95,.06),(5.6,2.1,.16),nmat('pf',lambda M,mx,x,y,z:mx(M('LESS_THAN',M('MODULO',M('ADD',x,50),.34),.02),'7A5A48','3A2A28'),.7,.05),.03); box(P_,(0,PY+2.25,-.04),(2.2,.5,.16),mat('6A4C3E',.7,.05),.03)
[box(P_,(m*.66,PY+.06,1.35),(.12,.26,2.5),wf,.02) for m in(-1,1)]; box(P_,(0,PY+.06,2.62),(1.44,.26,.14),wf,.02)
DOOR=empty(P_,(-.58,PY+.05,1.36)); dm=mat('9A3A34',.45,.25); box(DOOR,(.58,0,0),(1.16,.09,2.42),dm,.03); [box(DOOR,(.58+x,.05,z),(.40,.03,.82),mat('B04A40',.45,.25),.02) for x in(-.25,.25) for z in(-.55,.55)]; sph(DOOR,(1.06,.10,-.05),.05,mat('E8B84A',.3,.4,0,.5)); DK=box(P_,(0,PY-.35,1.3),(1.3,.1,2.6),mat('05040A',1,0),0)
[box(P_,(m*2.55,PY+1.85,1.75),(.14,.14,3.3),wf,.02) for m in(-1,1)]; box(P_,(0,PY+1.0,3.42),(6.2,2.6,.16),mat('3A3454',.8,0),.04)
LAN=empty(P_,(1.05,PY+.22,2.15)); cyl(LAN,(0,0,.17),.10,.05,mat('2A2434',.5,.2)); cyl(LAN,(0,0,0),.075,.26,EM('FFB860',2.2)); cyl(LAN,(0,0,-.15),.10,.04,mat('2A2434',.5,.2)); box(LAN,(0,-.12,.2),(.04,.25,.04),mat('2A2434',.5,.2),.01)
pot=empty(P_,(-1.75,PY+.5,.14)); lathe(pot,(0,0,0),[(.16,0),(.23,.32),(.25,.36)],mat('A8583E',.7,.05)); [sph(pot,(.14*cos(a),.14*sin(a),.52),(.13,.13,.2),mat('2E6A4A',.9,0),seg=14) for a in(0,1.3,2.6,3.9,5.2)]
box(P_,(0,-6,-.12),(60,30,.1),gm,0); grassy(4200,-7,7,PY+2.75,-6,.10,.42,P_,mat('2A5548',.95,0))
end('porch',b4)
BN=[]
for i in range(24): e=empty(None,(0,90,0)); R=random.Random(i); k=R.uniform(.85,1.1); bone(e,(0,-.13*k,0),(0,.13*k,0),.026*k); BN.append(e)
CLK=empty(None,(0,90,0)); cyl(CLK,(0,0,0),.17,.09,mat('E2503F',.4,.3),(pi/2,0,0),.02); cyl(CLK,(0,-.045,0),.145,.02,mat('FFF6DC',.6,0,.25),(pi/2,0,0),.005); [sph(CLK,(m*.11,0,.17),(.07,.05,.055),mat('E8B84A',.3,.4,0,.5),(0,m*.6,0),16) for m in(-1,1)]; [box(CLK,(.125*sin(a),-.06,.125*cos(a)),(.012,.006,.022),mat('2A1A24',.6,0),0,(0,a,0)) for a in [k*pi/6 for k in range(12)]]; box(CLK,(.035,-.065,0),(.075,.008,.018),mat('2A1A24',.6,0),.003); box(CLK,(0,-.07,.05),(.014,.008,.10),mat('2A1A24',.6,0),.003); [cyl(CLK,(m*.09,0,-.17),.018,.06,mat('E8B84A',.3,.4,0,.5)) for m in(-1,1)]
KEY=obj('key',bm_me(lambda b:None),EM('020104',0),None); import bmesh as _b
def _key(b):      # a black plate with a keyhole
    n=40; inn=[(.16*sin(2*pi*i/n),.10+.16*cos(2*pi*i/n)) for i in range(n)]; inn=[(x,z) if z>.02 or abs(x)>.095 else (x*1.0,z) for x,z in inn]
    k=[(x,z) for x,z in inn if z>-.02]; k=sorted(k,key=lambda p:math.atan2(p[0],p[1]-.1)); k=[(-.14,-.36)]+k+[(.14,-.36)]; out=[]
    for x,z in k: d=math.hypot(x,z) or 1; out.append((x/d*3,z/d*3))
    A_=[b.verts.new((x,0,z)) for x,z in k]; C2=[b.verts.new((x,0,z)) for x,z in out]
    for i in range(len(k)): j=(i+1)%len(k); b.faces.new((A_[i],A_[j],C2[j],C2[i]))
bpy.data.objects.remove(KEY); KEY=obj('key',bm_me(_key),EM('020104',0),None,(0,90,0))
L_lan=light('POINT',(1.05,PY+.45,2.1),0,'FFA850',.1); L_in=light('AREA',(0,PY+3.2,1.3),0,'9AC8D8',1.2,to=(0,PY+.8,1.2))
