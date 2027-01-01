import json,os,time,sys
from lw import *
TL=json.load(open('tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E_=[o['t']+o['d'] for o in L]; FPS=15
B=make_boy(); E=Lift(); G=make_gran(); R=make_ribbon_guy(); A=make_agent(); K=make_driver(); AW=Vector((0,60,0)); PPL=(B,G,R,A,K)
BAG=[sack(None,0,60,0) for _ in range(4)]
PURSE=empty(None,AW); box(PURSE,(0,0,0),(.34,.16,.26),mat('E2508F',.4,.4),.06); tube(PURSE,[(-.12,0,.12),(0,0,.34),(.12,0,.12)],.02,mat('B9306A',.4,.3)); sph(PURSE,(0,-.09,.05),.03,yel,seg=12)
def fam(o): return [o]+list(o.children_recursive)
def smo(t,a,b): u=max(0,min(1,(t-a)/(b-a))); return u*u*(3-2*u)
def lerp(a,b,u): return Vector(a)*(1-u)+Vector(b)*u
def bl(t,ph=0): u=(t*.9+ph)%2.6; return 1 if u>.16 else abs(u-.08)/.08
def talk(i,t):
    o=L[i]; k=(t-o['t'])*30
    if k<0 or k>=len(o['env'])-1: return 0
    e=o['env']; j=int(k); m=max(e) or 1; return min(1,(e[j]*(1-k%1)+e[j+1]*(k%1))/m*1.25)
def hlegs(H): [(settube(l,[(m*.10,0,.36),(m*.105,-.02,.22),(m*.11,0,.09)]),setattr(f,'location',(m*.115,-.06,.055)),setattr(f,'rotation_euler',(0,0,m*.1))) for m,l,f in zip((-1,1),H.legs,H.feet)]
def reset():
    for H in PPL: H.root.location=AW; H.root.rotation_euler=(0,0,0); H.body.rotation_euler=(0,0,0); H.body.location=(0,0,0); H.head.rotation_euler=(0,0,0); H.arm(0); H.arm(1); H.mouth.set(0,0); H.face.set()
    hlegs(B); E.hide(); E.root.rotation_euler=(0,0,0); E.arm(0); E.arm(1); E.set(); E.stand()
    for o in BAG+[PURSE,BOOM,SOFA]+NOTE+PUF: o.location=(0,90,0)
    sundir((.45,1,-1.0)); sun.energy=3.2
def sign(S,k): [setattr(o,'hide_render',i+1!=k) for i,o in enumerate(S)]
def stairs(k,x,x2=None): use('stairs'); sign(SN,k); SG.location=(x,1.42,onst(x)+2.35); SG2.location=((x2 if x2 is not None else 60),1.42,onst(x2 or 0)+2.0)
O=Vector((SX,0,0))
def onstep(s,y=0): return O+Vector((RUN*(s+.5),y,RISE*s))
def climb(H,s,rz,y=0,off=.33,lift=.20,up=1):    # feet land on real steps; s grows by one each step
    root=onstep(s,y); hop=.05*abs(sin(pi*s)); H.root.location=root+Vector((0,0,-.05)); H.root.rotation_euler=(0,0,rz); M=Matrix.Rotation(-rz,3,'Z'); k=getattr(H,'k',1)
    for i,m in enumerate((-1,1)):
        q=(s+i)/2; n=math.floor(q); u=q-n; v=max(0,min(1,(u-.5)*2)); w=v*v*(3-2*v); f=2*n-i+.5+2*w; fi=f-.5
        z0=RISE*(2*n-i); z=(z0+(2*RISE)*min(1,v*1.5)+lift*sin(pi*v)) if v>0 else z0
        p=O+Vector((RUN*(f+.5),y,z))-H.root.location; p=M@p; p.x=m*off
        if isinstance(H,Lift): H.body.location=(0,0,.46+hop); H.leg(i,(p.x,p.y,p.z),m*.08,-.3*sin(pi*v))
        else: H.feet[i].location=(p.x,p.y-.06,p.z+.055); settube(H.legs[i],[(m*.10,0,.36+hop),((m*.10+p.x)/2,p.y*.5-.07,(.36+p.z)/2+.06),(p.x,p.y,p.z+.09)]); H.body.location=(0,0,hop)
    return H.root.location
def sweat(t,o,n=5,r=1.0):        # drops fly off the head band
    for i,d in enumerate(E.sw[:n]): u=(t*1.5+i*.37)%1; m=(-1)**i; d.location=o+Vector((m*(.55+.75*u)*r,-.55,2.15+.55*u-1.5*u*u+.1*(i%3))); d.rotation_euler=(0,m*(.6+u),0)
def gas(o,t,n=16,sx=.6,sz=1.2,r=.24,sp=.5,y=-.1,grow=1):
    for i,p in enumerate(PUF[:n]): u=(t*sp+i*.618)%1; a=i*2.4; p.location=o+Vector((sx*sin(a+t*.9)*(.5+.5*u),y+.22*cos(a*1.3+t),sz*u)); q=r*(.6+.8*((i*7)%5)/5)*min(1,u*5)*(1-max(0,u-.75)*3.2)*grow+.001; p.scale=(q,q*.8,q)
def carry(t,n=2,fr=0):           # shopping bags in the boy's arms
    Rt=B.root; M=Matrix.Rotation(Rt.rotation_euler[2],3,'Z'); S=[((-.0,-.44,.42),.05),((.03,-.40,.88),-.25),((-.02,-.36,1.30),.2),((.02,-.34,1.72),-.1)]
    for i in range(n): p=Vector(S[i][0]); p.x+=(.02+.03*i)*sin(t*9+i)*(i>0); p.z+=B.body.location.z; BAG[i].location=Rt.location+M@p; BAG[i].rotation_euler=(0,.05*i*sin(t*9),Rt.rotation_euler[2]+S[i][1])
    B.arm(0,(-.24,-.40,.50)); B.arm(1,(.24,-.40,.50))
def eCU(t,look=(0,0),op=.6,brow=0,up=0,mouth=0,smile=0,lean=0,sq=0,z=0,yaw=.10,o=None,d=3.6,door=0,h=1.50):
    o=o or onstep(4); E.root.location=o; E.root.rotation_euler=(0,0,yaw); E.set(look,op*bl(t,1.1) if op<1.01 else 1,brow,up,mouth,smile,sq,lean+.01*sin(t*2.4),0,door,.05*sin(t*3)); shot(o+Vector((.22,-d+z,h+.05)),o+Vector((0,0,h)),44,ap=7); return o
def boyCU(t,look=(0,0),op=.9,brow=0,up=0,mouth=0,smile=0,tilt=0,yaw=.0,z=0,wide=1,o=None,d=2.7):
    o=o or onstep(2); B.root.location=o; B.root.rotation_euler=(0,0,yaw); B.body.rotation_euler=(.02*sin(t*2.2),0,0); B.head.rotation_euler=(0,tilt,0); B.face.set(look,op*bl(t),brow,up); B.mouth.set(mouth,smile,wide); shot(o+Vector((.12,-d+z,1.12)),o+Vector((0,0,1.02)),38,ap=5)
Y=Vector((HX,0,0))
def hall(k): use('hall'); sign(HN,k)
def pumpArms(s,rz=0,a=.30): [E.arm(i,(m*.98,-.34+a*sin(pi*s+(0 if m<0 else pi)),1.18+.18*sin(pi*s+(0 if m<0 else pi)))) for i,m in enumerate((-1,1))]
def frame(t):
    reset()
    if t<T[1]-.05:                    # an elevator on the stairs
        s=.35+t*2.35; stairs(1,2.35,-1.5); p=climb(E,s,.72); E.number(1); pumpArms(s); E.set((.35,.15),.62*bl(t,.5),-.35,0,.30+.25*abs(sin(t*9)),-.2,.03*abs(sin(pi*s)),.05*sin(pi*s),.05,0,.10*sin(pi*s)); sweat(t,p); climb(B,s*.9-2.15,.55,-.25,.115,.14); carry(t,1); B.face.set((.55,.55),1,.7,.9); B.mouth.set(.45,0); B.head.rotation_euler=(-.18,0,.15); c=onstep(s-.35); shot(c+Vector((-.35,-7.3,1.75)),c+Vector((-.28,0,1.42)),46)
    elif t<T[2]-.05: stairs(1,2.4); boyCU(t,(.45,.35),1,.8,.8,talk(1,t),-.1,.03*sin(t*20),yaw=.35,z=.3*smo(t,T[1],T[2])); carry(t,1); BAG[0].location.z-=.24
    elif t<T[3]-.08: stairs(1,1.1); o=eCU(t,(-.35,-.05),.55,-.1,.15,talk(2,t),.6,.03*sin(t*9)); E.number(1); E.arm(0,(-1.02,-.35,1.95),(-1.15,-.1,1.55)); E.arm(1,(1.02,-.35,1.95),(1.15,-.1,1.55)); sweat(t,o,3,1.2)
    elif t<T[4]-.07:                  # already sweating
        u=t-T[3]; s=6+.35*sin(u*3.1)*0; stairs(2,RUN*6.5+1.45); o=onstep(6); q=.06*abs(sin(t*8)); E.root.location=o; E.root.rotation_euler=(0,0,.25); E.number(2); E.stand(-.05-q); E.set((0,-.5),.32,.9,.2,.75+.25*sin(t*16),-.3,q*.7,.08,.16,0,-.1+.04*sin(t*8)); E.arm(0,(-.55,-.50,.78),(-1.05,-.1,1.05)); E.arm(1,(1.02,.35,1.45),(1.1,.1,1.2)); sweat(t*1.25,o,5,1.25); shot(o+Vector((.1,-5.4+.4*smo(t,T[3],T[4]),1.55)),o+Vector((.15,0,1.42)),46)
    elif t<T[5]-.07: use('well'); X=Vector((UX,0,0)); u=smo(t,T[4]-.1,T[5]); shot(X+Vector((.01,-.25,-.4+1.6*u)),X+Vector((0,0,12)),62,ap=16,roll=.25-.5*u)
    elif t<T[6]-.04:                  # can I get in
        stairs(2,1.0); o=onstep(4); E.root.location=o+Vector((.75,.1,0)); E.root.rotation_euler=(0,0,-.35); E.number(2); E.set((-.7,-.35),.7,0,.2,0,0); B.root.location=onstep(3,-.35)+Vector((-.45,0,0)); B.root.rotation_euler=(0,0,.5); B.face.set((.6,.5),1,.8,.6); B.mouth.set(talk(5,t),.8); B.arm(1,(.55,-.45,1.0),(.45,-.1,.75)); shot(o+Vector((.02,-6.3,1.45)),o+Vector((.05,0,1.30)),44)
    elif t<T[7]-.07: stairs(2,1.1); w=smo(t,T[6]-.02,T[6]+.18); k=talk(6,t); o=eCU(t,(-.45,-.25),.62,-.9,0,k,-.4,-.05*sin((t-T[6])*16)*(t<E_[6]),z=.25*w); E.number(2); E.arm(0,lerp((-1,-.3,1.2),(.18,-.72,.86),w),(-.95,-.55,1.05)); E.arm(1,lerp((1,-.3,1.2),(-.18,-.80,1.02),w),(.95,-.55,1.1))
    elif t<T[7]+1.62:                 # groceries
        u=t-T[7]; s=6+u*1.9; stairs(3,RUN*9.2); climb(B,s,.45,-.1,.115,.15); carry(t,4); B.face.set((.2,.3),.9,.9,.6); B.mouth.set(.35,-.5); B.head.rotation_euler=(0,.25,-.5); B.root.rotation_euler=(0,.05*sin(t*7),.45); c=onstep(s); shot(c+Vector((.05,-5.0,1.25)),c+Vector((.05,0,1.15)),42)
    elif t<T[8]-.08:                  # elevator music
        u=t-T[7]; s=7+u*1.5; stairs(3,RUN*12.4); p=climb(E,s,.42); E.number(3); E.arm(1,(.88,-.30,2.08),(1.22,0,1.72),(0,0,0)); E.arm(0,(-1.05,-.35,1.25+.2*sin(t*6.3))); BOOM.location=p+Vector((1.02,-.10,2.52)); BOOM.rotation_euler=(0,.08*sin(t*6.3),.35); E.set((0,0),.42,.2,.5,0,1,.03*abs(sin(t*6.3)),.09*sin(t*6.3),0,0,.12*sin(t*6.3))
        for i,n in enumerate(NOTE): v=(t*.75+i*.25)%1; n.location=p+Vector((1.0-.5*v+.35*sin(v*6+i)-(i%2)*1.6*v,-.5,2.75+1.0*v)); n.rotation_euler=(0,.3*sin(v*8+i),0); q=min(1,v*6)*min(1,(1-v)*6)*1.15+.01; n.scale=(q,q,q)
        climb(B,s-2.0,.5,-.5,.115,.13); carry(t,3); B.face.set((.3,.3),.6*bl(t),-.5,0); B.mouth.set(0,-.8); c=onstep(s-.4); shot(c+Vector((-.12,-6.9,1.95)),c+Vector((-.05,0,1.62)),46)
    elif t<T[10]-.08:                 # waiting since Tuesday
        hall(4); SOFA.location=Y+Vector((.55,.1,0)); SOFA.rotation_euler=(0,0,0); R.root.location=Y+Vector((.30,-.10,.10)); x=-3.4+(t-T[9]+.25)*3.3; w=smo(t,T[9]+.05,T[9]+.25); R.feet[0].location=(-.12,-.62,.36); R.feet[1].location=(.12,-.62,.36); [setattr(f,'rotation_euler',(-.5,0,0)) for f in R.feet]
        if t<T[9]-.02: u=smo(t,T[8],T[9]); R.face.set((0,.1),.45*bl(t,.3),.5,0); R.mouth.set(0,-.7); R.head.rotation_euler=(0,.10*sin(t*1.5),0); R.arm(0,(-.30,-.34,.55)); R.arm(1,(.30,-.34,.55)); shot(Y+Vector((.2,-6.4+1.1*u,1.55)),Y+Vector((.1,.6,1.38)),44)
        else:
            E.root.location=Y+Vector((x,-1.25,0)); E.root.rotation_euler=(0,0,.95); E.walk((t-T[9])*2.2,.30); E.number(4); [E.arm(i,(m*.98,-.3+.3*sin(t*13.8+m*1.57),1.2)) for i,m in enumerate((-1,1))]; E.set((-.15,.1),.5,.1,.3,0,.8,0,.05*sin(t*13.8)); d=max(-1,min(1,(x-.3)*.7)); R.head.rotation_euler=(0,0,.7*d); R.face.set((d*.6,.2),1,.9,.9); R.mouth.set(.6*w,0); R.arm(1,(.45,-.35,.95+.1*w)); shot(Y+Vector((.15,-7.4,1.75)),Y+Vector((.1,0,1.42)),46)
    elif t<T[11]-.08:                 # just to breathe
        hall(6); w=smo(t,T[10]+.62,T[10]+1.0); z=smo(t,T[10]+.5,T[10]+1.3); o=Y+Vector((0,-.2,0)); E.root.location=o; E.root.rotation_euler=(0,0,0); E.number(6); br=.5+.5*sin((t-T[10])*5.2); E.set((0,.2*w),(.55 if t<T[10]+.6 else .28+.5*(w<.6)),.7,.5*w,0,0,-.05*br*w,0,0,.34*w,.05*sin(t*4)); E.arm(0,lerp((-.95,-.2,1.0),(-1.28,-.1,1.95),w)); E.arm(1,lerp((.95,-.2,1.0),(1.28,-.1,1.95),w)); gas(o+Vector((0,-.45,.60)),t,16,1.05*w,1.55,.27,.55,-.25,w); shot(o+Vector((.1,-7.0+.5*z,1.62)),o+Vector((0,0,1.52)),46)
        if t>T[10]+1.5: v=smo(t,T[10]+1.5,T[10]+1.75); B.root.location=o+Vector((-1.45,-1.0,-1.3+1.3*v)); B.root.rotation_euler=(0,0,.5); B.face.set((.5,.3),1,.9,.9); B.mouth.set(.15,-.5)
    elif t<T[12]-.06: stairs(7,2.2); boyCU(t,(.35,.35),1,-.5,.5,talk(11,t),-.3,.05*sin(t*23),yaw=.2,z=.45*smo(t,T[11],T[12]),wide=1.2); B.arm(0,(-.46,-.28,.95+.05*sin(t*20))); B.arm(1,(.46,-.28,.95-.05*sin(t*20)))
    elif t<T[13]-.05: m=T[12]+.58; a=-1+2*smo(t,m-.02,m+.14); stairs(7,1.35); eCU(t,(a*1.0,0),.55,.3,.3,0,-.5,.04*a,z=.9*smo(t,T[12],T[13]),yaw=.05+.28*a,h=1.58); E.number(7)
    elif t<T[14]-.10: stairs(7,1.35); k=talk(13,t); w=smo(t,T[13]-.05,T[13]+.2); eCU(t,(.25,-.1),.78 if t<T[13]+.75 else 1,.9,.5,k*.75,-.5,.05,z=1.0+.25*smo(t,T[13],T[14]),yaw=-.05,h=1.55); E.number(7); E.arm(1,lerp((1,-.3,1.0),(.52,-.80,1.20),w),(1.05,-.45,1.05),(0,0,.6)); E.arm(0,(-.95,-.3,.95))
    elif t<T[15]-.06:                 # up the shaft, full of it
        use('shaft'); sun.energy=2.4; X=Vector((VX,0,0)); u=(t-T[14]+.10)/(T[15]-T[14]+.04); zz=1.2+15.2*u; VL.location=(0,0,-zz+1.0); k=max(1,min(9,round((zz+.4)/2))); o=X+Vector((.02*sin(t*40),0,.55)); E.root.location=o; E.body.location=(0,0,0); [setattr(f,'location',(0,0,-50)) for f in E.feet]; [settube(l,[(0,40,0),(0,40,.1),(0,40,.2)]) for l in E.legs]; E.number(k); E.set((0,.5),1,1,.9,.0,-1,.03*sin(t*30),0,0,.03,.0); E.mouth.e.location.z=.68; E.arm(0,(-.20,-.68,1.0),(-1.0,-.5,1.0)); E.arm(1,(.20,-.72,.84),(1.0,-.5,.95)); gas(o+Vector((0,-.55,.0)),t,16,1.15,2.3,.27,.8,-.10,min(1,.35+u)); shot(X+Vector((0,-6.9,1.9)),X+Vector((.25,0,1.75)),46)
    elif t<T[16]-.28:                 # nobody said a word
        use('cabin'); sign(IN,8); X=Vector((IX,0,0)); u=smo(t,T[15],T[16]); v=.012*sin(t*26)
        for H,x,y,lk,ph in((R,-.80,-.05,(.9,0),.1),(A,.05,.25,(-.9,0),.7),(K,.85,.0,(-.9,.05),1.2)): H.root.location=X+Vector((x,y,v+.0)); q=smo(t,T[15]+.45+ph*.2,T[15]+.6+ph*.2); H.face.set((lk[0]*q,lk[1]),1*bl(t,ph),1,.7); H.mouth.set(0,-1)
        R.root.scale=(1.16,)*3; R.arm(1,(.05,-.56,.98),(.42,-.35,.72)); G.root.location=X+Vector((.42,-.62,-.40)); G.root.rotation_euler=(0,0,pi); gas(X+Vector((0,-.55,.2)),t,16,1.5,1.9,.25,.30,-.1); shot(X+Vector((0,-6.4+.5*u,1.50)),X+Vector((.03,0,1.40)),38,ap=8)
    elif t<T[17]-.04: R.root.scale=(R.k,)*3; stairs(8,2.3); boyCU(t,(.35,.2),1,1,1,talk(16,t),-.2,.05*sin(t*26),yaw=.15,z=.3,wide=1.1); B.arm(0,(-.40,-.34,.86+.02*sin(t*22)),(-.44,-.02,.62)); B.arm(1,(.40,-.34,.86-.02*sin(t*22)),(.44,-.02,.62))
    elif t<T[18]-.08: stairs(8,1.35); k=talk(17,t); w=smo(t,T[17]+.35,T[17]+.55); eCU(t,(-.35,-.1),.48,-.55,0,k*.8,.2,-.04,z=.5+.5*smo(t,T[17],T[18]),yaw=-.05,h=1.68); E.number(None if t>T[17]+.38 else 8); E.arm(1,lerp((1,-.3,1.0),(.66,-.66,1.93),w),(1.25,-.35,1.55),(0,0,0))
    elif t<T[19]-.05:                 # grandma
        hall(9); w=smo(t,T[18]+.95,T[18]+1.25); G.root.location=Y+Vector((.25,.25,0)); G.face.set((-.3+.3*w,.1),.95*bl(t,.9),.2,.5); G.mouth.set(.0,1); gas(Y+Vector((.45,.85,.1)),t,9,.5,1.2,.13,.4,0,.8); PURSE.location=Y+Vector((.62,.05,.52+.02*sin(t*5))); G.arm(1,(.36,-.18,.70)); G.arm(0,(-.46,-.25,1.02+.05*sin(t*14)),(-.46,.0,.72))
        if t<T[18]+1.0: o=Y+Vector((-1.25,-1.1,0)); E.root.location=o; E.root.rotation_euler=(0,0,.9); E.number(9); E.walk(t*1.6,.15); E.set((.3,0),.7,.3,.3,.3,0); B.root.location=Y+Vector((-2.0,-1.9,0)); shot(Y+Vector((-.1,-7.0,1.7)),Y+Vector((-.1,0,1.45)),46)
        else: shot(Y+Vector((.3,-3.5,1.35)),Y+Vector((.25,.2,1.22)),40,ap=6)
    elif t<E_[19]+.42:                # going down?
        hall(9); o=Y+Vector((.25,.25,0)); G.root.location=o; c=E_[19]+.10; pf=max(0,t-c); q=math.exp(-pf*7)*(pf>0); G.root.location.z+=.06*q; G.face.set((0,0) if pf<=0 else (.8,.25),.95 if pf<=0 else .8,.3,.6+.5*(pf>0)); G.mouth.set(talk(19,t),1); G.arm(0,(-.36,-.18,.70)); G.arm(1,(.36,-.18,.70)); PURSE.location=o+Vector((.37,-.20,.52)); gas(o+Vector((.45,.45,.25)),t,16,.75,1.2,.30,1.0,0,smo(t,c,c+.25)); G.head.rotation_euler=(0,.10*(pf>0),0); shot(o+Vector((.08,-3.0+.2*smo(t,T[19],T[19]+.5),1.28)),o+Vector((.05,0,1.16)),40,ap=6)
    elif t<T[20]-.02:                 # oh no
        hall(9); o=Y+Vector((-.9,-1.1,0)); eCU(t,(.75,-.2),1.02,1,1.1,.55,-.6,.02*sin(t*50),z=.9,yaw=.1,o=o,h=1.55); E.number(9); E.arm(0,(-.72,-.62,1.55),(-1.15,-.3,1.35)); E.arm(1,(.72,-.62,1.55),(1.15,-.3,1.35))
    else:                             # all the way down again
        u=t-T[20]; s=9-u*7.5; stairs(8,RUN*6.3); p=climb(E,s,-.62,0,.33,.26); E.number(8); fl=sin(t*30); E.set((0,0),1.02,1,1,.9,-.3,0,-.12+.05*fl,-.05,0,.35); E.arm(0,(-1.15,-.2,2.35+.12*fl),(-1.15,0,1.9)); E.arm(1,(1.15,-.2,2.35-.12*fl),(1.15,0,1.9)); sweat(t*2,p,5,1.3); c=onstep(s+.3); shot(c+Vector((.1,-7.0,1.75)),c+Vector((.05,0,1.5)),46)
if __name__=='__main__':
    def cfg(w,h,s): setup(w=w,h=h,spp=s); SC.cycles.use_adaptive_sampling=False; SC.view_settings.exposure=.25; BGN.inputs[1].default_value=.95
    if sys.argv[1]=='p':
        cfg(270,480,4)
        for x in sys.argv[2:]: frame(float(x)); render(f'/tmp/s/f/p{float(x):05.2f}.png')
    else:
        cfg(576,1024,int(sys.argv[2])); os.makedirs('/tmp/s/fr',exist_ok=True); N=round(D*FPS)
        for n in range(N):
            p=f'/tmp/s/fr/{n:04d}.png'
            if os.path.exists(p): continue
            SC.cycles.seed=n; frame(n/FPS+1e-4); render(p)
        open('/tmp/s/done','w').write('ok')
