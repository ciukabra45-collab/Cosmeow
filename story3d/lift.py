from base import *
import json,os
TL=json.load(open('e/tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E_=[o['t']+o['d'] for o in L]; FPS=30
def smo(t,a,b): u=max(0,min(1,(t-a)/(b-a))); return u*u*u*(u*(6*u-15)+10)
def lerp(a,b,u): return Vector(a)*(1-u)+Vector(b)*u
fnt=bpy.data.fonts.load('/home/claude/cosmeow/l.ttf')
def emi(h,s): m=bpy.data.materials.new('e'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=hexc(h); p.inputs['Emission Color'].default_value=hexc(h); p.inputs['Emission Strength'].default_value=s; return m,p
def txt(par,s,loc,rot,size,m,ex=.004): cu=bpy.data.curves.new('x','FONT'); cu.body=s; cu.font=fnt; cu.size=size; cu.extrude=ex; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.materials.append(m); return obj('T',cu,None,par,loc,rot)
# ---------- the lift: x -.9..9, y -.85..85, door at the front (-y)
CAR=empty(); teal=mat('2E6E74',.38,.15); dark=mat('1E3A4A',.45,0); brass=mat('D8A24A',.22,.2,0,.75); woodm=mat('8A4A30',.4,.1)
FL=box(CAR,(0,0,-.04),(1.9,1.8,.08),nmat('fl3',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('ABSOLUTE',M('MODULO',M('ADD',M('FLOOR',M('MULTIPLY',x,4)),M('FLOOR',M('MULTIPLY',y,4))),2)),.5),'5A2A3A','D8B898'),.3,.2),0)
def wallp(par,horizontal,pos):
    g=empty(par,pos,(0,0,0 if horizontal else pi/2)); box(g,(0,0,1.25),(1.9,.06,2.5),dark,0)
    for i in(-1,0,1): box(g,(i*.6,-.035,1.62),(.54,.03,1.42),teal,.03); box(g,(i*.6,-.035,.42),(.54,.03,.66),woodm,.03)
    tube(g,[(-.8,-.10,.90),(0,-.10,.90),(.8,-.10,.90)],.024,brass); [tube(g,[(x,-.10,.90),(x,-.02,.90)],.016,brass) for x in(-.7,0,.7)]; return g
WB=wallp(CAR,True,(0,.88,0)); WL=wallp(CAR,False,(-.93,0,0)); WL.rotation_euler=(0,0,pi/2); WR=wallp(CAR,False,(.93,0,0)); WR.rotation_euler=(0,0,-pi/2)
CE=box(CAR,(0,0,2.54),(1.9,1.8,.08),dark,0); lm,lp=emi('F2FFE0',3); LPAN=box(CAR,(0,0,2.49),(1.0,.8,.03),lm,.01)
FRT=empty(CAR,(0,-.88,0)); [box(FRT,(m*.78,0,1.25),(.36,.08,2.5),teal,.02) for m in(-1,1)]; box(FRT,(0,0,2.34),(1.3,.08,.34),teal,.02); [box(FRT,(m*.60,-.0,1.08),(.04,.12,2.18),brass,.01) for m in(-1,1)]; box(FRT,(0,0,2.17),(1.24,.12,.04),brass,.01)
box(FRT,(0,.05,2.34),(.62,.03,.24),mat('0A0C10',.3,.4),.02); dm,dp=emi('FF3A22',5); DISP=txt(FRT,'5',(0,.07,2.335),(pi/2,0,pi),.17,dm)
DR=[]
for m in(-1,1): e=empty(CAR,(m*.29,-.90,0)); box(e,(0,0,1.08),(.575,.045,2.14),mat('B88A48',.28,.2,0,.55),.012); box(e,(0,.025,1.2),(.36,.012,1.5),mat('8A6230',.3,.2,0,.55),.02); box(e,(0,-.025,1.2),(.36,.012,1.5),mat('8A6230',.3,.2,0,.55),.02); DR.append(e)
def door(o): [setattr(e.location,'x',m*(.29+.56*o)) for m,e in zip((-1,1),DR)]
# button panel on the right wall, facing -x
PN=empty(CAR,(.885,-.18,1.22),(0,0,-pi/2)); box(PN,(0,0,0),(.50,.03,1.04),brass,.02); box(PN,(0,-.018,.0),(.44,.012,.98),mat('2A2E38',.35,.2),.015); BT={}
def button(n,x,z,r,h,s):
    m,p=emi(h,s); c=cyl(PN,(x,-.035,z),r*1.2,.03,brass,(pi/2,0,0),.006); b=cyl(PN,(x,-.05,z),r,.035,m,(pi/2,0,0),.012); tx=txt(PN,str(n),(x,-.072,z),(pi/2,0,0),r*1.25,mat('14161C',.5,0)); BT[n]=(b,p,tx,c)
for n in range(1,10): button(n,(-.13,0,.13)[(n-1)%3],-.36+.15*((n-1)//3),.050,'FFF0C8',.6)
button(10,0,.17,.085,'FF2418',6); button(11,0,.38,.085,'FF2418',6)
[tube(PN,[(-.13+.015*i,-.026,.10+.01*i),(-.10+.012*i,-.027,.20),(-.12+.02*i,-.026,.29)],.0035,mat('0A0A0C',.8,0)) for i in range(0)]
# ---------- corridors
HALL=empty(None,(0,-.95,0)); 
def hm(h): return nmat('h',lambda M,mx,x,y,z:mx(M('GREATER_THAN',M('SINE',M('MULTIPLY',M('ADD',x,y),14)),.55),h[0],h[1]),.8,0)
H=[]
def hall(cols,carpet,lamp,n):
    h=empty(HALL); w=hm(cols); box(h,(0,-3.6,-.04),(2.2,7.2,.08),mat('4A3038',.6,0),0); box(h,(0,-3.6,.005),(1.1,7.2,.02),mat(carpet,.9,0),0); [box(h,(m*1.13,-3.6,1.3),(.06,7.2,2.7),w,0) for m in(-1,1)]; box(h,(0,-7.2,1.3),(2.3,.06,2.7),w,0); box(h,(0,-3.6,2.68),(2.3,7.2,.06),mat('1A1A2A',.9,0),0)
    [box(h,(m*.98,-.02,1.3),(.36,.08,2.7),w,0) for m in(-1,1)]; [box(h,(m*1.10,-3.6,.10),(.04,7.2,.2),mat('E0C8A0',.6,0),.01) for m in(-1,1)]
    for m in(-1,1):
        for y in(-1.6,-3.6,-5.6): box(h,(m*1.09,y,1.02),(.06,.86,2.04),mat('5A2A20',.45,.1),.02); box(h,(m*1.07,y,1.4),(.06,.6,.8),mat('6E3828',.45,.1),.03); sph(h,(m*1.03,y-.32,1.0),.035,mat('D8A24A',.25,.2,0,.7))
    ls=[]
    for y in(-1.3,-3.7,-6.0): m_,p_=emi(lamp,4); lathe(h,(0,y,2.45),[(.05,.2),(.16,.12),(.17,.0),(.05,-.05)],m_); l=light('POINT',(0,-.95+y,2.25),1,lamp,.12); l.parent=h; l.location=(0,y,2.2); ls.append((p_,l))
    H.append((h,ls)); return h
h5=hall(('3E7A6A','347060'),'B85A3A','FFD08A',5); h7=hall(('7A3A5A','6A3050'),'3A3A7A','8AB0FF',7); h10=hall(('8A2A2A','741F22'),'2A1418','FF5A3A',10)
sph(h5,(.45,-2.6,.14),.14,nmat('bl',lambda M,mx,x,y,z:mx(M('GREATER_THAN',z,0),'F2C23C','3E8AE0'),.35,.3)); pl=empty(h5,(-.75,-2.7,0)); cyl(pl,(0,0,.16),.15,.32,mat('D8D0C0',.5,.1),r2=.18); [tube(pl,[(0,0,.3),(.14*cos(a),.14*sin(a),.7),(.36*cos(a),.36*sin(a),.8)],.04,mat('2F8A4A',.6,0)) for a in(0,1.3,2.6,3.9,5.1)]
RC=empty(h7,(0,-3.4,.0)); wd_=mat('A0683A',.45,.1); [tube(RC,[(m*.24,-.42,.10),(m*.24,0,.02),(m*.24,.42,.12)],.028,wd_) for m in(-1,1)]; box(RC,(0,0,.44),(.54,.5,.05),wd_,.02); [tube(RC,[(m*.24,-.2,.05),(m*.24,-.2,.44),(m*.24,-.2,.70)],.024,wd_) for m in(-1,1)]; [tube(RC,[(m*.24,.2,.05),(m*.24,.24,.44),(m*.24,.34,1.22)],.026,wd_) for m in(-1,1)]; [tube(RC,[(x,.25,.46),(x,.33,1.15)],.014,wd_) for x in(-.14,-.05,.05,.14)]; box(RC,(0,.335,1.16),(.54,.05,.14),wd_,.02); [tube(RC,[(m*.24,-.22,.70),(m*.24,.27,.72)],.026,wd_) for m in(-1,1)]
def halls(n,k=1):
    for i,(h,ls) in enumerate(H):
        on=(5,7,10)[i]==n
        for o in h.children_recursive: o.hide_render=not on
        for j,(p,l) in enumerate(ls): e=[(34,34,26),(13,9,16),(22,24,40)][i][j]*k*on; l.data.energy=e+.001; p.inputs['Emission Strength'].default_value=(1.2 if n==7 else 3)*k
# ---------- hero: a girl in a yellow hoodie
def make_girl(skin='D99A6C',hair='2B2350',cloth='F2B224',iris='7A4A2A',mum=False,k=1.0):
    G=Human(skin,hair,mat(cloth,.8,0),iris,mum,k); hm_=mat(hair,.45,.2); P=[sph(None,(0,.07,.13),(.455,.40,.385),None,seg=32)]
    for x,z,a in((-.27,.31,.55),(-.13,.385,.25),(.02,.40,-.05),(.16,.375,-.3),(.29,.29,-.6)): P.append(sph(None,(x,-.27,z),(.12,.09,.10),None,(0,a,0),16))
    P+=[sph(None,(m*.41,-.02,-.06),(.085,.13,.25),None,seg=16) for m in(-1,1)]
    if not mum: P+=[sph(None,(m*.30,.05,.52),.165,None,seg=20) for m in(-1,1)]
    else: P+=[sph(None,(0,.16,.56),(.2,.2,.17),None,seg=20),sph(None,(0,.30,-.05),(.36,.18,.32),None,seg=20)]
    blend(P,.018,hm_,G.head)
    if not mum:
        [tube(G.head,[(m*.30+.12*cos(a),.05+.12*sin(a),.415) for a in(0,1.57,3.14,4.71,6.28)],.02,mat('FF5C8A',.4,.2)) for m in(-1,1)]; ho=mat(cloth,.8,0); tube(G.body,[(-.16,-.05,.86),(-.10,.14,.88),(.10,.14,.88),(.16,-.05,.86),(0,-.17,.80),(-.16,-.05,.86)],.055,ho); [tube(G.body,[(m*.05,-.185,.80),(m*.055,-.215,.70),(m*.05,-.215,.60)],.010,mat('FFFFFF',.7,0)) for m in(-1,1)]; box(G.body,(0,-.175,.45),(.24,.05,.12),ho,.03)
        for l in G.legs: l.data.materials.clear(); l.data.materials.append(mat('34406E',.75,0))
        for c_ in G.cuffs: c_.data.materials.clear(); c_.data.materials.append(ho)
    else: ap=box(G.body,(0,-.215,.42),(.30,.03,.52),mat('F4EFE0',.8,0),.02); tube(G.body,[(-.13,-.16,.84),(0,-.215,.70),(.13,-.16,.84)],.018,mat('F4EFE0',.8,0))
    return G
G=make_girl(); MU=make_girl(cloth='B03A4A',mum=True,k=1.42)
src=open('room.py').read(); exec(src[src.index("class Grin:"):src.index("GR={HB")]); GRM=Grin(MU)
bkm=mat('050307',.06,1); [e.data.materials.__setitem__(0,bkm) for e in MU.face.eyes]; wm_,wp_=emi('FFFFFF',5); DOTS=[sph(e.parent,(0,-.99*MU.face.r,.02),(.018,.008,.018),wm_,seg=12) for e in MU.face.eyes]
PH=empty(); box(PH,(0,0,0),(.13,.016,.25),mat('20222E',.25,.5),.012); pm,pp_=emi('2A6AC8',1.6); PSC=box(PH,(0,-.010,0),(.114,.004,.228),pm,.006); PT=txt(PH,'MUM',(0,-.0145,.045),(pi/2,0,0),.044,emi('FFFFFF',3)[0],.0005); PG=cyl(PH,(.028,-.014,-.07),.018,.003,emi('30D060',3)[0],(pi/2,0,0),0); PG2=cyl(PH,(-.028,-.014,-.07),.018,.003,emi('F03030',3)[0],(pi/2,0,0),0)
# ---------- the other passenger
SH_=empty(); bk=mat('07070C',.75,0); lathe(SH_,(0,0,0),[(.20,0),(.19,.3),(.16,.9),(.19,1.35),(.22,1.55),(.12,1.68),(.06,1.74)],bk,sc=(1,.7,1)); SHH=empty(SH_,(0,0,1.90)); sph(SHH,(0,0,0),(.19,.18,.26),bk); em,ep=emi('FFFFFF',7); SE=[sph(SHH,(m*.075,-.165,.03),(.030,.012,.034),em,seg=16) for m in(-1,1)]; SA=[tube(SH_,[(m*.2,0,1.52),(m*.34,-.02,1.05),(m*.30,-.08,.55)],.045,bk) for m in(-1,1)]; [[tube(SH_,[(m*.30+(i-1.5)*.03,-.08,.57),(m*.30+(i-1.5)*.05,-.11,.42),(m*.30+(i-1.5)*.045,-.13,.27)],.015,bk) for i in range(4)] for m in(-1,1)]
FIN=empty(None,(0,0,-9)); tube(FIN,[(0,0,0),(-.0,-.16,.03),(0,-.34,.02)],.026,bk); tube(FIN,[(0,-.34,.02),(0,-.60,.06),(0,-1.0,.0)],.045,bk); sph(FIN,(0,0,0),(.024,.05,.024),mat('D8D0C0',.4,.2)); [tube(FIN,[(x,-.34,.02),(x*1.8,-.24,-.03),(x*1.4,-.30,-.10)],.024,bk) for x in(-.045,.045)]
# ---------- lights
L_top=light('AREA',(0,0,2.42),1,'E8FFD8',.9,to=(0,0,0)); L_red=light('POINT',(.72,-.18,1.40),0,'FF2A18',.06); L_key=light('AREA',(.6,-2.2,1.9),0,'FFE6C0',.5,to=(0,.2,1.1)); L_rim=light('AREA',(-.75,.6,2.2),0,'5AA0FF',.5,to=(0,0,1.1)); L_sh=light('POINT',(.55,-1.9,.95),0,'FFD8A0',.03); L_ph=light('POINT',(0,0,-9),0,'7AB0FF',.05)
BGN.inputs[0].default_value=hexc('24304A')

