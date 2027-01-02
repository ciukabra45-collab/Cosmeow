import json,os,sys
from bw import *
TL=json.load(open('tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E_=[o['t']+o['d'] for o in L]; FPS=30
S=Silbon(); K=Kid(); AW=Vector((0,-80,0))
def smo(t,a,b): u=max(0,min(1,(t-a)/(b-a))); return u*u*(3-2*u)
def lerp(a,b,u): return Vector(a)*(1-u)+Vector(b)*u
def blk(t,c): return min(1,abs(t-c)/.12)
def talk(i,t):
    o=L[i]; k=(t-o['t'])*30
    if k<0 or k>=len(o['env'])-1: return 0
    e=o['env']; j=int(k); m=max(e) or 1; return min(1,(e[j]*(1-k%1)+e[j+1]*(k%1))/m*1.25)
def aim(l,p,q,e): l.location=p; l.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); l.data.energy=e
def reset():
    S.root.location=AW; S.root.rotation_euler=(0,0,0); S.hip.rotation_euler=(0,0,0); S.stand(); S.arm(0); S.arm(1); S.face(); S.sack.location=AW; S.sack.rotation_euler=(0,0,0)
    K.root.location=AW; K.root.rotation_euler=(0,0,0); K.body.rotation_euler=(0,0,0); K.head.rotation_euler=(0,0,0); K.pose(); K.set(); K.arm(0); K.arm(1); K.bag.location=AW; K.bag.scale=(1,1,1); BRK.location=AW
    for p in PICK: p.location=AW
    for l in(L_key,L_head,L_kid,L_rim): l.data.energy=0
    for b,m in zip(BRA,(-1,1)): b.rotation_euler=(0,0,0); b.location=(0,0,0)
    [setattr(o,'visible_camera',True) for o in SALL]; [setattr(o,'hide_render',False) for o in SALL]
    sundir((-.45,-.55,-.75)); sun.energy=3.3; BGN.inputs[1].default_value=.85; cam.clip_start=.05; K.lamp.hide_render=False
def who(x,y,rz=0,sack=1,**k):
    S.root.location=(x,y,gz(x,y)); S.root.rotation_euler=(0,0,rz); S.face(**k)
def sack(sw=0): bpy.context.view_layer.update(); M=S.hip.matrix_world; S.sack.location=M@Vector((.22,.34,.80)); S.sack.rotation_euler=(-.08,.05*sw,S.root.rotation_euler[2]); S.arm(1,(.25,-.10,.90),(.45,-.26,.56))
def kid(x,y,rz=0,lamp=1,bag=1,fill=8,side=-1):
    K.root.location=(x,y,gz(x,y)); K.root.rotation_euler=(0,0,rz)
    bpy.context.view_layer.update()
    if bag: M=K.ar[0][1].matrix_world; K.bag.location=M@Vector((0,-.03,-.42)); K.bag.rotation_euler=(0,0,rz)
    p=K.LP.matrix_world.translation.copy(); f=K.LP.matrix_world.to_3x3()@Vector((0,-1,-.30)); aim(L_head,p,p+f,75*lamp); o=Vector((x,y,gz(x,y))); aim(L_kid,o+Matrix.Rotation(rz,3,'Z')@Vector((side*.9,-1.6,1.5)),o+Vector((0,0,1.15)),fill); return o
def key(q,e=60,off=(-1.7,-4.2,1.8)): aim(L_key,Vector(q)+Vector(off),q,e)
def rim(q,e=45,off=(1.9,1.8,1.2)): aim(L_rim,Vector(q)+Vector(off),q,e)
def smo(t,a,b): u=max(0,min(1,(t-a)/(b-a))); return u*u*(3-2*u)
def lerp(a,b,u): return Vector(a)*(1-u)+Vector(b)*u
def blk(t,c): return min(1,abs(t-c)/.12)
def talk(i,t):
    o=L[i]; k=(t-o['t'])*30
    if k<0 or k>=len(o['env'])-1: return 0
    e=o['env']; j=int(k); m=max(e) or 1; return min(1,(e[j]*(1-k%1)+e[j+1]*(k%1))/m*1.25)
def aim(l,p,q,e): l.location=p; l.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); l.data.energy=e
B1=E_[0]+.02; HT=E_[4]+.03; STEP=E_[5]-.16; CR=E_[7]+.06; B2=T[14]-.05
ALLP=POTS+[PHAT,CHR,SKB]+FB+DUST
def fam(o): return [o]+list(o.children_recursive)
HATO=[o for o in fam(S.hat) if o.type!='EMPTY']; POTR=[o for o in fam(PHAT) if o.type!='EMPTY']
def vis(l,v): [setattr(o,'hide_render',not v) for o in l]
def reset():
    S.root.location=AW; S.root.rotation_euler=(0,0,0); S.hip.rotation_euler=(0,0,0); S.stand(); S.arm(0); S.arm(1); S.face(); S.sack.location=AW; S.hat.location=(0,.03,.335); S.hat.rotation_euler=(.06,0,0); vis(HATO,1)
    K.root.location=AW; K.root.rotation_euler=(0,0,0); K.body.rotation_euler=(0,0,0); K.head.rotation_euler=(0,0,0); K.pose(); K.set(); K.arm(0); K.arm(1); K.bag.location=AW; K.cap.location=(0,-300,0); K.cap.rotation_euler=(0,0,0)
    for o in ALLP: o.location=AW; o.rotation_euler=(0,0,0); o.scale=(1,1,1)
    for l in(L_hl2,L_key,L_head,L_kid,L_rim,L_hall,L_pen,L_door,L_kit): l.data.energy=0
    LAMP.rotation_euler=(0,0,0); DOOR.rotation_euler=(0,0,-1.45); vis([LW,LB]+FRM,1); vis([CEI],1); sun.energy=0; BGN.inputs[1].default_value=.55; cam.clip_start=.05
def key(q,e=40,off=(-1.2,-2.4,.9)): aim(L_key,Vector(q)+Vector(off),q,e)
def rim(q,e=30,off=(1.0,1.6,.8)): aim(L_rim,Vector(q)+Vector(off),q,e)
def hall(k=1,d=1): L_hall.data.energy=70*k; L_hl2.data.energy=48*k; L_pen.data.energy=22*k; L_door.data.energy=90*d; aim(L_door,(.2,HY+1.8,2.6),(0,HY-2,.8),90*d)
def kitch(k=1): L_kit.data.energy=95*k
def at(x,y,rz=0,h=2.05,th=0,hy=.35,feet=None,**k):       # bent Whistler: hip height h, lean th
    S.root.location=(x,y,0); S.root.rotation_euler=(0,0,rz); S.hip.location=(0,hy,h); S.hip.rotation_euler=(th,0,0); [S.leg(i,(feet[i] if feet else (m*.18,.12-.24*i,0))) for i,m in enumerate((-1,1))]; S.face(**k)
def run(ph,amp=.55): return [(m*.16,.10+amp*cos(2*pi*(ph+.5*i)),max(0,sin(2*pi*(ph+.5*i)))*.30) for i,m in enumerate((-1,1))]
def headp(): bpy.context.view_layer.update(); return S.head.matrix_world@Vector((0,-.05,.18))
def hands(a,b,ea=None,eb=None):      # world positions
    bpy.context.view_layer.update(); iv=S.hip.matrix_world.inverted(); S.arm(0,tuple(iv@Vector(a)),tuple(iv@Vector(ea)) if ea else None); S.arm(1,tuple(iv@Vector(b)),tuple(iv@Vector(eb)) if eb else None)
def potc(tip=0):   # the pot he wears after the crash
    vis(HATO,0); bpy.context.view_layer.update(); M=S.head.matrix_world@Matrix.Translation((0,.03+.05*tip,.47+.02*tip))@Matrix.Rotation(pi-.55*tip,4,'X'); PHAT.location=M.translation; PHAT.rotation_euler=M.to_euler()
def kd(x,y,rz=0,cap=0,fill=14,side=-1): K.root.location=(x,y,0); K.root.rotation_euler=(0,0,rz); K.cap.location=(0,0,0) if cap else (0,-300,0); vis(K.top,not cap); o=Vector((x,y,0)); aim(L_kid,o+Matrix.Rotation(rz,3,'Z')@Vector((side*.9,-1.7,1.6)),o+Vector((0,0,1.1)),fill); return o
def frame(t):
    reset()
    if t<T[1]-.10:                    # somebody very tall at the front door
        hall(.75,1.8); op=smo(t,-1.0,.30); DOOR.rotation_euler=(0,0,-.25-1.25*op); pk=smo(t,-.55,.75); up=smo(t,B1-.22,B1); rb=max(0,t-B1); rec=min(1,rb*5)*math.exp(-rb*3.0)
        h=2.05-1.02*pk+.42*up-.10*rec; th=.25+.62*pk-.22*up-.35*rec; at(.05,10.9-1.40*pk+.05*up+.20*rec,0,h,th,eyes=1.5,pit=-.10-.55*pk+.1*up-.3*rec,tilt=.10*sin(t*2)*(1-up),o=.3+.6*(rb>0)); S.hat.location.z-=.06*min(1,rb*9); S.hat.rotation_euler=(.06-.12*min(1,rb*9),0,0)
        hands((-.46,8.9+.3*(1-pk),1.25),(.55,8.9+.3*(1-pk),1.35),(-.62,9.6+.6*(1-pk),1.35),(.70,9.6+.6*(1-pk),1.45)); q=headp(); key(q,16*pk,(-.9,-1.9,.1)); rim(q,26,(.9,1.2,.5)); u=smo(t,-.5,T[1]); shot(lerp((.10,4.3,1.25),(.05,5.1,1.35),u),(.0,9.0,1.42),46,ap=9)
    elif t<T[2]-.10:                  # ow
        hall(1,1.4); u=t-T[1]; w=math.exp(-u*3)*(u>0); at(.05,9.02,0,1.28,.78,eyes=1.4,pit=-.62,tilt=.22*sin(u*9)*w+.10,o=.25+.7*talk(1,t)); pu=smo(t,T[2]-.45,T[2]-.2); S.hat.location.z-=.06*(1-pu); S.hat.location.y-=.05*(1-pu); q=headp(); hands((-.42,8.1,1.2),tuple(q+Vector((.17,-.05,.28))),(-.6,8.8,1.3),tuple(q+Vector((.55,.35,-.15)))); key(q,15,(-.8,-1.9,.1)); rim(q,26,(.9,1.0,.5)); shot(q+Vector((-.05,-1.75+.15*smo(t,T[1],T[2]),-.12)),q+Vector((.02,0,.07)),38,ap=5)
    elif t<T[3]-.08:                  # too tall for your door
        hall(1,1.2); u=smo(t,T[2]-.1,T[3]); lk=smo(t,T[2]+.55,T[2]+.75); K.set((.9-.9*lk,.15),1.0*blk(t,T[2]+.66),.7+.3*lk,.5+.5*lk,.05+.2*lk,-.6); K.head.rotation_euler=(0,0,.75*(1-lk)); kd(-.28,2.2,.10); v=smo(t,T[2],T[3]); at(.30,9.3-1.3*v,0,1.0+.25*v,1.18-.1*v,feet=run(t*.9,.28),eyes=1.3,pit=-.95); hands((-.35,7.7-1.0*v,.75),(.80,7.8-1.0*v,.85)); q=headp(); key(q,26); rim(q,26); shot(lerp((-.02,-1.1,1.35),(-.02,-.75,1.38),u),(-.02,2.2,1.36),42,ap=5)
    elif t<T[4]-.10:                  # run
        hall(1.05,1); u=(t-T[3]+.08)/(T[4]-T[3]-.02); ky=6.6-4.3*u; K.pose(t*2.9,.85); K.set((.3*sin(t*3),.1),1.02,1,1,.75+.2*sin(t*14),-.2); [K.arm(i,-2.55+.35*sin(t*18+i*pi),.30,-.35) for i in(0,1)]; K.head.rotation_euler=(0,.07*sin(t*18),0); kd(-.30+.10*sin(t*3),ky,0,fill=16)
        sy=ky+2.15-.45*u; at(.25,sy,0,1.34+.07*abs(sin(t*9.1)),1.02,feet=run(t*1.45,.62),eyes=1.5,pit=-.95,tilt=.12*sin(t*9.1),o=.8); hands((-.38,sy-1.55,1.30+.16*sin(t*9)),(.85,sy-1.55,1.42-.16*sin(t*9)),(-.55,sy-.75,1.25),(1.0,sy-.75,1.35)); q=headp(); key(q,24); rim(q,28); shot((-.05,ky-3.1,1.22),(-.06,ky,1.38),46,ap=8)
    elif t<T[5]-.08:                  # the lamp
        rb=max(0,t-HT); hall(.8,.9); ap=min(1,(t-T[4]+.1)/(HT-T[4]+.1)); sw=.95*sin(min(rb*9,pi*.5))*(rb<.18)+(rb>=.18)*.95*cos((rb-.18)*5.2)*math.exp(-(rb-.18)*1.3); LAMP.rotation_euler=(-sw if rb>0 else 0,0,0); L_pen.location=Vector((0,2.2-.6*sin(sw),2.05)); rec=min(1,rb*8)*math.exp(-rb*2.2)
        sy=5.9-2.35*ap+.30*rec; at(.0,sy,0,1.50,.80-.42*rec,feet=run(t*1.3,.5*(1-min(1,rb*3))) ,eyes=1.5,pit=-.72-.45*rec,tilt=.30*sin(rb*6)*math.exp(-rb*1.2)*(rb>0),o=.5+.5*(rb>0)); S.hat.rotation_euler=(.06-.5*rec,.25*rec,0); hands((-.62,sy-1.15,1.45+.5*rec),(.66,sy-1.15,1.45+.5*rec),(-.72,sy-.4,1.35),(.75,sy-.4,1.35)); q=headp(); key(q,18,(-.9,-2.2,.0)); rim(q,26); shot(lerp((-1.25,.05,1.45),(-1.15,.35,1.50),smo(t,T[4]-.1,HT)),(.05,2.55,1.98),47,ap=8); L_pen.location=Vector((0,2.2,2.05))
    elif t<T[6]-.08:                  # the skateboard
        hall(1,.9); z=max(0,t-STEP); by=.95-3.6*z*z*3.0; SKB.location=(.05,by,0); SKB.rotation_euler=(-.10*min(1,z*20)*(z<.2),0,.05)
        kp=(t-T[5]+.1)/.62; 
        if kp<1: K.pose(t*2.9,.85); kd(-.48,2.6-4.2*kp,0,fill=10)
        dn=smo(t,STEP-.42,STEP); fy=1.05 if z==0 else by+.05; at(.17,2.2-1.15*dn-(1.05-fy),0,1.55,.5,feet=[(-.16,.9-.3*dn,.25*sin(pi*dn)),(-.12,-.05 if z==0 else 0,.55*(1-dn)+.135)],eyes=0); key((.05,.9,.2),16,(-1.2,-1.6,1.2)); u=smo(t,T[5]-.1,T[6]); shot(lerp((-.95,-1.1,.42),(-.85,-.95,.38),u),(.05,.95,.26),42,ap=6)
    elif t<T[7]-.06:                  # right past you
        vis([LW,LB]+FRM,0); hall(1.1,.7); u=(t-T[6]+.08)/(T[7]-T[6]+.02); sy=4.1-8.2*u; SKB.location=(.25,sy-.02,0); fl=t*15; at(.25,sy,0,1.42+.03*sin(fl),.25+.35*sin(t*7),hy=.05,feet=[(-.10,-.24,.14),(.10,.26,.14)],eyes=1.5,pit=-.2,tilt=.2*sin(t*8),o=1); S.hat.rotation_euler=(-.35,0,0); c=Vector((.25,sy,0)); hands(tuple(c+Vector((-.5,-.55+.5*cos(fl),1.95+.5*sin(fl)))),tuple(c+Vector((.5,.45+.5*cos(fl+2.2),1.95+.5*sin(fl+2.2)))))
        f=max(-1,min(1,-sy*.8)); K.set((f*.95,.25),1.05,1,1,.45,-.3); K.head.rotation_euler=(0,0,f*.55); [K.arm(i,0,1.15,-.1) for i in(0,1)]; kd(1.18,.15,-pi/2,fill=16); q=headp(); key((.2,sy,1.7),26,(-2.0,-.8,.9)); shot((-3.75,.05,1.28),(.3,.05,1.24),47,ap=12)
    elif t<CR+.62:                    # crash, off screen
        hall(1,.8); z=max(0,t-CR); fl=math.exp(-z*3)*(z>0); K.set((-.95 if z<.05 else -.9,.1),1.02-.9*max(0,1-abs(z-.10)/.10)*(z>0),1,1,.25+.5*fl,-.5); K.head.rotation_euler=(-.04,0,-.52); K.arm(0,-.2-1.3*fl,.1,-.3-1.2*fl); K.arm(1,-.2-1.3*fl,.1,-.3-1.2*fl); kd(.38,.9,.05,fill=14); K.root.location.z=.14*max(0,sin(min(1,z/.24)*pi))*(z>0); u=smo(t,T[7]-.1,CR+.6)
        for i,o in enumerate(FB+[POTS[1],POTS[2]]):
            a=z-.03*i
            if 0<a<.95: o.location=(-.72+(2.3+.25*(i%3))*a,(-.15,.25,-.45)[i%3],.75+(2.9+.28*(i%4))*a-4.9*a*a if .75+(2.9+.28*(i%4))*a-4.9*a*a>.05 else .05); o.rotation_euler=(a*9+i,a*7,i+a*4)
        for i,o in enumerate(DUST):
            a=z-.02*i
            if a>0: o.location=(-.85+.9*(1-math.exp(-3*a))*(1+.3*(i%3)),.1+.16*(i%4)-.3,.35+.22*(i%5)+.3*a); q_=(.22+.55*a)*max(0,1-a/.8)+.001; o.scale=(q_,q_,q_)
        shot(lerp((.02,-2.2,1.30),(.05,-1.95,1.30),u),(.05,.9,1.24),44,ap=6)
    elif t<T[9]-.10:                  # silence
        kitch(1); u=smo(t,CR+.5,T[9]); S.root.location=(KX+.15,.55,1.42); S.root.rotation_euler=(pi,0,.25); S.hip.location=(0,0,2.05); z=t-CR-.62; tw=.10*max(0,sin((t-T[8]-.2)*16))*(T[8]+.25<t<T[8]+.85); S.leg(0,(-.34,-.18+tw,-.02+tw)); S.leg(1,(.36,.22,.16))
        for o,p,r_ in zip(POTS,((-.75,.1,.0),(.85,-.05,.02),(.55,-.75,.0),(-.35,-.55,.17),(-1.05,-.65,.0)),((0,0,.3),(pi/2-.35,0,1.0),(0,0,2.4),(pi-.1,0,.5),(0,0,-.6))): o.location=(KX+p[0],p[1],p[2]+(.085 if r_[0] and r_[0]<2 else 0)); o.rotation_euler=r_
        POTS[2].rotation_euler=(.16*math.exp(-z*1.6)*cos(z*13),.16*math.exp(-z*1.6)*sin(z*13),2.4+z*3*math.exp(-z)); CHR.location=(KX-.95,.55,.20); CHR.rotation_euler=(pi/2-.05,.0,.7); [(setattr(o,'location',(KX-.9+.27*i,-.95+.35*(i%3),.05+.06*(i==3))),setattr(o,'rotation_euler',(pi/2 if i!=3 else .3,0,i*1.3))) for i,o in enumerate(FB)]
        for i,o in enumerate(DUST): o.location=(KX-.8+.2*i,.3+.1*(i%3),.25+.14*(i%4)+.18*z); q_=(.20+.10*z)*max(0,1-z/.9)+.001; o.scale=(q_,q_,q_*.8)
        S.hat.location=(0,.03,.335); key((KX,.3,.8),40,(-1.6,-2.8,1.2)); shot(lerp((KX-.1,-3.9,1.25),(KX-.05,-3.5,1.15),u),(KX+.02,.4,.92),44,ap=9)
    elif t<T[10]-.10:                 # he gets up
        kitch(.75); u=smo(t,T[9]-.1,T[10]); r=smo(t,T[9]+.05,T[9]+1.35); at(KX+.10,1.0,0,1.95,.22+.15*(1-r),hy=.1,eyes=1.7*smo(t,T[9]+1.0,T[9]+1.15),pit=.16-.14*r,tilt=.16*sin(t*2.4)*(1-r)-.10*r,o=.3); S.root.location.z=-1.95*(1-r)-.55; S.arm(0,(-.42,-.25,.05)); S.arm(1,(.42,-.25,.05)); potc(0)
        for o,p,r_ in zip(POTS[:5],((-.75,.1,.0),(.85,-.05,.02),(.55,-.75,.0),(-.35,-.55,.17),(-1.05,-.65,.0)),((0,0,.3),(pi/2-.35,0,1.0),(0,0,2.4),(pi-.1,0,.5),(0,0,-.6))): o.location=(KX+p[0],p[1],p[2]+(.085 if r_[0] and r_[0]<2 else 0)); o.rotation_euler=r_
        CHR.location=(KX-.95,.55,.20); CHR.rotation_euler=(pi/2-.05,.0,.7); q=headp(); key(q,30,(-1.3,-2.6,.2)); rim(q,26,(1.0,.9,.9)); shot(lerp((KX-.05,-3.0,1.10),(KX+.0,-2.4,1.25),u),(KX+.08,.8,1.55+.25*r),44,ap=7)
    elif t<T[11]-.10:                 # the corner, and the long hand
        kitch(.8); u=smo(t,T[10]-.1,T[11]); r=smo(t,T[10]+.75,T[11]-.15); K.set((.85,.35-.1*r),1.05,1,1,.15+.15*r,-.8); K.pose(crouch=.9); K.arm(0,-1.5,-.05,-1.7); K.arm(1,-1.5,-.05,-1.7); K.head.rotation_euler=(0,-.06*r,.30); kd(KX-1.75,.55,.25,fill=15); K.root.location.z=-.10
        at(KX+.35,.20,-1.05,1.35,.95,eyes=1.6,pit=-.9); potc(0); hx=lerp((KX-.15,-.25,1.75),(KX-1.20,-.10,1.20),r); hands(tuple(hx),(KX+.2,-.6,.7),tuple(lerp((KX+.15,-.1,1.35),(KX-.45,-.05,1.62),r))); S.hands[0].rotation_mode='QUATERNION'; key((KX-1.5,.4,1.1),16,(-.6,-2.4,1.2)); rim((KX-1.2,.3,1.3),18,(1.3,-.2,1.0)); shot(lerp((KX-1.45,-2.55,1.15),(KX-1.50,-1.95,1.12),u),(KX-1.45,.5,1.02),44,ap=6)
    elif t<T[12]-.08:                 # you dropped this
        kitch(.8); u=smo(t,T[11]-.1,T[12]); at(KX+.1,.9,0,1.25,.85,eyes=1.5,pit=-.72,tilt=-.16+.05*sin(t*3),o=.2+.8*talk(11,t)); potc(.35); q=headp(); hp=q+Vector((-.40,-.60,-.34+.04*sin(t*4))); hands(tuple(hp),(KX+.75,.3,.6),tuple(hp+Vector((-.30,.62,.08)))); bpy.context.view_layer.update(); hm=S.hands[0].matrix_world.translation; W_=Matrix.Translation(hp+Vector((.05,-.16,-.62)))@Matrix.Rotation(.10*sin(t*4),4,'Y')@Matrix.Scale(.62,4); K.root.location=(KX,-60,0); bpy.context.view_layer.update(); L_=K.head.matrix_world.inverted()@W_; K.cap.location=L_.translation; K.cap.rotation_euler=L_.to_euler(); K.cap.scale=L_.to_scale(); key(q,28,(-1.0,-2.3,.2)); rim(q,28,(1.0,1.0,.8)); aim(L_kid,hp+Vector((-.4,-1.6,.5)),hp,8); shot(lerp(tuple(q+Vector((-.10,-3.0,-.15))),tuple(q+Vector((-.12,-2.65,-.20))),u),q+Vector((-.14,0,-.28)),43,ap=9)
    elif t<T[13]-.08:                 # oh. thanks
        kitch(1); K.cap.scale=(1,1,1); u=smo(t,T[12]-.1,T[13]); K.set((.1,.45),1*blk(t,T[12]+.10),.5,.6,talk(12,t)*.8,.9); K.arm(1,-.3,.1,-.5); kd(KX-.1,.4,.06,cap=1,fill=16); K.head.rotation_euler=(-.10,.06,0); shot(lerp((KX-.05,-2.35,1.28),(KX-.05,-2.1,1.30),u),(KX-.06,.4,1.28),40,ap=6)
    elif t<B2+.02:                    # he goes home
        K.cap.scale=(1,1,1); hall(.95,1.3); v=min(1,(t-T[13]+.1)/(B2-T[13]+.1)); K.arm(1,-2.8,.15+.30*sin(t*10),-.2); kd(-.55,2.5,pi+.1,cap=1,fill=7); sy=5.2+2.95*v; up=smo(t,B2-.26,B2); at(.02,sy,pi,1.34+.05*abs(sin(t*6))+.20*up,.95-.33*up,feet=run(t*1.0,.45*(1-up*.5)),eyes=1); potc(0); S.arm(0,(-.40,-.2,-.4)); S.arm(1,(.40,-.2,-.4)); q=headp(); key((0,sy,1.6),26,(-.9,-2.6,.6)); u=smo(t,T[13]-.1,B2); shot(lerp((-.02,-.75,1.60),(-.04,-.40,1.62),u),(-.08,6.5,1.35),44,ap=10)
    else:                             # ow
        K.cap.scale=(1,1,1); hall(.9,1.4); rb=t-B2; rec=min(1,rb*8)*math.exp(-rb*2.4); K.set((0,.2),.35+.65*smo(t,B2+.5,B2+.7) if rb>.05 else 1,.6,.3,0,-.7); kd(-.42,1.9,-.06,cap=1,fill=15); K.head.rotation_euler=(.03,0,0)
        at(.28,8.12-.30*rec,pi,1.52-.16*rec,.62-.45*rec,eyes=1); potc(-.25*rec); bpy.context.view_layer.update(); q=headp(); hands((-.2,8.6,1.0),tuple(q+Vector((-.12,-.10,.30)))); key((.28,8.0,1.8),24,(-.5,-2.5,.3)); shot((-.10,-1.05,1.36),(-.10,1.9,1.42),43,ap=9)
if __name__=='__main__':
    def cfg(w,h,s): setup(w=w,h=h,spp=s); SC.cycles.use_adaptive_sampling=False; SC.view_settings.exposure=.95; cam.clip_end=300
    if sys.argv[1]=='p':
        cfg(270,480,6)
        for x in sys.argv[2:]: frame(float(x)); render(f'/tmp/w5/f/p{float(x):05.2f}.png')
    else:
        cfg(576,1024,int(sys.argv[2])); N=round(D*FPS)
        for n in range(N):
            p=f'/tmp/w5/fr30/{n:04d}.png'
            if os.path.exists(p): continue
            SC.cycles.seed=7; frame(n/FPS+1e-4); render(p)
        open('/tmp/w5/done','w').write('ok')
