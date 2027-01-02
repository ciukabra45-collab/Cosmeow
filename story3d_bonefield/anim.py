import json,os,sys
from bw import *
TL=json.load(open('tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E_=[o['t']+o['d'] for o in L]; FPS=30
S=Silbon(); K=Kid(); AW=Vector((0,-80,0))
SNAP=E_[4]+.14; HIC=[E_[7]+.22,E_[7]+.80,E_[7]+1.38]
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
def pick(i,t,t0,hand=1):       # a bone flies from the ground into the bag
    u=smo(t,t0-.16,t0+.16); M=K.root.matrix_world; a=M@Vector((.30,-.62,.10)); b=K.bag.location+Vector((0,0,.05)); p=a.lerp(b,u)+Vector((0,0,.42*sin(pi*u))); PICK[i].location=p if u<.97 else AW; PICK[i].rotation_euler=(pi/2+u*5,u*3,1+i)
    w=sin(pi*min(1,max(0,(t-t0+.26)/.44))); return w
def frame(t):
    reset()
    if t<1.02:                        # the man in the field
        u=smo(t,-.5,1.3); who(.35,3.6,0,eyes=1.15,tilt=.05*sin(t*1.5)); sack(); q=S.root.location+Vector((0,0,3.0)); key(q,75); rim(q,60); kid(-.50,.9,.25,lamp=.5,fill=6); K.set((.5,.9),1,1,1,.25,-.5); K.head.rotation_euler=(-.35,0,0); shot(lerp((-.25,-3.3,.62),(-.20,-2.75,.66),u),(.12,2.6,2.05),52,ap=9)
    elif t<T[1]-.08:                  # he cannot see
        u=smo(t,1.0,T[1]); who(.25,2.0,0,eyes=1.15); S.hip.rotation_euler=(.30,0,0); S.face(eyes=1.15,pit=.05); sack(); q=S.root.location+Vector((0,-.4,3.0)); key(q,55); rim(q,45); kid(-.10,.85,.15+pi*.88,lamp=0,bag=0,fill=3); K.arm(1,-2.9,-.25+.35*sin(t*9),-.1); K.head.rotation_euler=(-.55,0,0); sack(); shot(lerp((-1.05,-2.5,1.75),(-.85,-2.1,1.80),u),(.08,1.45,2.22),50,ap=7)
    elif t<T[2]-.10:                  # but he hears
        u=smo(t,T[1]-.1,T[2]); w=smo(t,T[1]+.50,T[1]+.72); who(.3,3.0,0,eyes=1.2,yaw=.95*(1-w),tilt=.30*w,pit=.05*w,o=.3+.3*w); sack(); q=S.root.location+Vector((0,0,3.3)); key(q,42,(-1.3,-2.6,.9)); rim(q,38); shot(lerp((.05,.95,3.25),(.16,1.45,3.33),u),q+Vector((0,0,.10)),36,ap=5)
    elif t<T[2]+1.22:                 # he lost ten bones
        u=smo(t,T[2]-.1,T[2]+1.3); who(1.9,7.2,.1,eyes=1.1); S.hip.rotation_euler=(.35,0,0); S.arm(0,(-.40,-.42,-.35)); sack(); q=S.root.location+Vector((0,0,2.6)); key(q,80); rim(q,60); K.pose(crouch=.3); kid(-.35,1.2,pi+.25,lamp=1.3,fill=5); K.arm(0,-.35,.05,-.5); kid(-.35,1.2,pi+.25,lamp=1.3,fill=5); shot(lerp((-.75,-1.9,1.75),(-.65,-1.5,1.72),u),(.35,4.2,1.25),50,ap=10)
    elif t<T[3]-.10:                  # before sunrise, and he lets you go
        u=smo(t,T[2]+1.2,T[3]); n=smo(t,T[2]+2.4,T[2]+2.7); who(1.35,5.2,0,eyes=1.1); sack(); q=S.root.location+Vector((0,0,2.8)); key(q,60); rim(q,50); K.arm(0,-1.15,-.05,-1.0); K.head.rotation_euler=(.10*n*abs(sin(t*7)),0,.06); K.set((.3*sin(t*2),-.2+.3*n),1*blk(t,T[2]+1.9),.5-.9*n,.3,0,.3*n-.4*(1-n)); kid(-.18,.2,.10,lamp=.9,fill=10); shot(lerp((-.05,-2.9,1.28),(-.02,-2.45,1.30),u),(.08,.2,1.22),40,ap=5)
    elif t<T[4]-.10:                  # nine, eight
        i=0 if t<T[3]+.33 else 1; t0=T[3]+.14+.35*i; x=(-.1,.15)[i]; K.pose(crouch=.8); K.arm(0,-1.0,-.05,-.9); K.set((.5,-.7),1,.4,.3,0,-.2); K.head.rotation_euler=(.30,0,-.15); kid(x,.3-.0*i,(.25,-.30)[i],lamp=1.2,fill=10); w=pick(i,t,t0); K.arm(1,-.55-.9*w,.05,-.4-.6*w); who(1.5-2.2*i,6.0,0,eyes=1.1); sack(); q=S.root.location+Vector((0,0,2.6)); key(q,60); rim(q,40); shot(Vector(((-.5,.75)[i],-2.3,1.25)),(x+.05,.2,.92),42,ap=6)
    elif t<SNAP+.16:                  # the branch
        u=smo(t,T[4]-.1,SNAP); dn=smo(t,SNAP-.16,SNAP); kid(0,.3,.5,lamp=.7,fill=0,bag=0); K.lg[1].rotation_euler=(-.75+.60*dn,0,0); K.lg[1].location.z=.54+.17*(1-dn); K.root.location.z+=.02; BRK.location=(.42,-.10,gz(.42,-.10)+.06-.03*dn); BRK.rotation_euler=(0,0,.35); sn=smo(t,SNAP-.02,SNAP+.06); BRA[0].rotation_euler=(0,-.45*sn,0); BRA[1].rotation_euler=(0,.45*sn,0); aim(L_kid,(-.6,-1.6,1.5),(.35,-.05,.2),16); key((.3,0,.3),25,(1.5,-2,1.5)); shot(lerp((.15,-1.75,.42),(.20,-1.55,.40),u),(.30,.0,.26),40,ap=5)
    elif t<T[5]-.10:                  # his head turns
        u=smo(t,SNAP+.1,T[5]); w=smo(t,SNAP+.22,SNAP+.42); who(.4,3.6,-.5+.5*w,eyes=1.3,yaw=-1.0*(1-w),tilt=.32*w,o=.5); sack(); q=S.root.location+Vector((0,0,3.2)); key(q,50,(-1.4,-2.8,.6)); rim(q,45); shot(lerp((.15,.9,2.75),(.28,1.7,3.05),u),q+Vector((0,0,.15)),38,ap=6)
    elif t<T[6]-.10:                  # don't breathe
        u=smo(t,T[5]-.1,T[6]); d=smo(t,T[5]-.1,T[5]+.9); sn=.5+.5*sin((t-T[5])*6.5); who(.55,1.45,-.16,eyes=1.2,pit=-.35-.68*d+.04*sn,tilt=.16*sin(t*1.3),yaw=.42,o=.2+.3*sn); S.hip.location=(0,.38,1.95-.72*d); [S.leg(i,(m*.30,.10-.2*i,0)) for i,m in enumerate((-1,1))]; S.hip.rotation_euler=(.38+.74*d,0,0); S.arm(0,(-.46,-.62,.10),(-.56,-.15,.35)); sack(); q=Vector((.50,.60,1.85)); key(q,46,(-1.0,-2.6,.7)); rim(q,24,(1.5,1.2,1.0)); K.set((.9,.55),1.0,1,1,0,-1); K.arm(0,-1.0,-.05,-1.0); K.head.rotation_euler=(-.06,-.05,0); kid(-.28,.1,.12,lamp=.35,fill=9); shot(lerp((-.05,-2.9,1.50),(.05,-2.4,1.52),u),(.14,.3,1.52),44,ap=6)
    elif t<T[7]-.10:                  # seven six five four
        dd=(E_[6]-T[6])/4; i=max(0,min(3,int((t-T[6]+.05)/dd))); t0=T[6]+dd*i+.15; x=(-.3,.3,-.15,.25)[i]; rz=(.55,-.55,.2,-.3)[i]; K.pose(crouch=.75); K.arm(0,-1.0,-.05,-.9); K.set((.4,-.6),1,.5,.2,.15,0); K.head.rotation_euler=(.28,0,-.1); kid(x,.4-.0*i,rz,lamp=1.2,fill=10); w=pick(i,t,t0); K.arm(1,-.55-.95*w,.05,-.4-.6*w); who((1.4,-1.4,1.0,-1.1)[i],6.6-.5*i,(t-T[6])*.4,eyes=1.1); sack(); q=S.root.location+Vector((0,0,2.5)); key(q,60); rim(q,40); shot(Vector((x+(.9,-.9,.3,-.4)[i],-2.1,(1.0,1.5,.75,1.3)[i])),(x+.05,.3,.92),42,ap=6)
    elif t<T[8]-.10:                  # hiccups
        k=max([j for j in range(3) if t>=HIC[j]-.10] or [-1]); loc=t-HIC[k] if k>=0 else -1
        if k<0 or loc<.27 or k==2 and loc<.0:
            h=0 if k<0 else max(0,sin(pi*min(1,max(0,(loc+.02)/.22)))); u=smo(t,T[7]-.1,T[8]); K.set((.0 if k<0 else .5,.1),1.0,1,.4+.8*h,.9*h+(0 if k>=0 else .12*talk(7,t)*0),-.7); K.arm(0,-1.0,-.05,-1.0); K.arm(1,-1.25-.25*(k>=1),.40,-1.55-.25*(k>=1)) if k>=1 else None; kid(-.1,.2,.08,lamp=.8,fill=10); K.root.location.z+=.10*h; K.bag.location.z+=.12*h; who((1.5,1.2,.9)[max(k,0)],(7.5,5.2,3.2)[max(k,0)],0,eyes=1.2); sack(); q=S.root.location+Vector((0,0,2.7)); key(q,60); rim(q,50); shot(Vector((-.06,-2.5+.25*(k+1),1.33)),(.05,.2,1.28),40,ap=7)
        else:
            y=(6.5,4.0,2.0)[k]; who(.3,y,0,eyes=1.3,tilt=(-.3,.3,0)[k],o=.5); S.stand(t*1.1,.35); S.hip.rotation_euler=(.10+.12*k,0,0); sack(); q=S.root.location+Vector((0,0,3.2)); key(q,55,(-1.4,-3,.8)); rim(q,48); shot(Vector((.1,y-3.1+.35*k,2.3)),q+Vector((0,0,-.05)),44-3*k,ap=7)
    elif t<T[9]-.10:                  # three two one
        dd=(E_[8]-T[8])/3; i=max(0,min(2,int((t-T[8]+.05)/dd))); t0=T[8]+dd*i+.15; x=(.25,-.3,.0)[i]; rz=(-.5,.5,0)[i]; K.pose(crouch=.7); K.arm(0,-1.0,-.05,-.9); K.set((.4,-.5),1,.9,.4,.2,0); K.head.rotation_euler=(.25,0,-.1); kid(x,.4,rz,lamp=1.2,fill=10); w=pick((1,0,3)[i],t,t0); K.arm(1,-.55-.95*w,.05,-.4-.6*w); who((-.9,1.0,.75)[i],(4.6,3.8,3.0)[i],0,eyes=1.2); sack(); q=S.root.location+Vector((0,0,2.5)); key(q,55); rim(q,42); shot(Vector((x+(-.8,.8,.0)[i],-2.15,(1.35,.9,1.15)[i])),(x+.05,.3,.95),44,ap=7)
    elif t<T[10]-.14:                 # that's all of them!
        u=smo(t,T[9]-.1,T[10]); j=smo(t,T[9]-.08,T[9]+.12); c=smo(t,E_[9]+.12,E_[9]+.26); hp=.13*abs(sin((t-T[9])*8))*(1-c)*j; K.set((.5*c,.2+.6*c),1.02,.9*c,.5+.5*c,talk(9,t)*(1-c),1-1.6*c); K.arm(0,-2.75*(1-c)-.9*c,.25-.95*(1-c),-.1-.8*c); K.arm(1,-2.75*(1-c)-1.45*c,-.55*(1-c)+.40*c,-.2-1.5*c); kid(-.05,.2,.05,lamp=.9,fill=11); K.root.location.z+=hp; K.bag.location.z+=hp; 
        if c>.02: who(.30,1.75+.5*(1-c),0,eyes=0); q=S.root.location+Vector((0,0,1.4)); key(q,26*c); rim(q,35*c)
        shot(lerp((.0,-3.1,1.32),(.02,-2.35,1.34),u),(.02,.2,1.36),42,ap=6)
    elif t<T[11]-.12:                 # no.
        u=smo(t,T[10]-.15,T[11]); kid(0,.2,0,lamp=.25,fill=4); K.head.rotation_euler=(-.50,0,0); K.set((.0,1),1,1,1,.15,-.6); K.arm(1,-1.45,.4,-1.5); K.arm(0,-.9,0,-.8); kid(0,.2,0,lamp=.25,fill=4); who(.05,1.45,0,eyes=1.3,pit=-.30,o=.2+.8*talk(10,t)); S.hip.location=(0,.25,1.95); [S.leg(i,(m*.14,0,0)) for i,m in enumerate((-1,1))]; S.hip.rotation_euler=(.72,0,0); S.arm(0,(-.55,-.25,.05),(-.50,.05,.45)); S.arm(1,(.55,-.25,.05),(.50,.05,.45)); q=Vector((.05,.35,2.65)); key(q,30,(-1.2,-2.2,.3)); rim(q,26,(1.5,1.4,.8)); shot(lerp((.0,-2.7,1.55),(.02,-2.1,1.75),u),(.03,.3,2.12),46,ap=7)
    elif t<T[12]-.12:                 # two hundred and six more: the long finger
        u=smo(t,T[11]-.1,T[12]); p=smo(t,T[11]+.15,T[11]+1.1); who(.10,1.7,0,eyes=1.4,pit=-.30,tilt=-.18*p,o=.15+.85*talk(11,t)); S.hip.rotation_euler=(.62,0,0); S.hip.location=(0,.25,1.95); S.arm(0,lerp((-.45,-.20,.1),(-.16,-1.02,.62),p),lerp((-.58,-.02,.45),(-.46,-.45,.48),p)); S.arm(1,(.50,-.10,-.1)); q=Vector((.10,.65,2.75)); key(q,30,(-1.2,-2.4,.2)); rim(q,28,(1.5,1.4,.8)); shot(lerp((.0,-1.75,2.15),(.03,-1.15,2.25),u),q+Vector((0,0,-.15)),44,ap=6)
    else:                             # how many bones are in you?
        u=smo(t,T[12]-.1,D); w=smo(t,E_[12]-.05,E_[12]+.9); off=smo(t,D-.62,D-.50); g=(1-.55*smo(t,E_[12]+.15,E_[12]+.3))*(1-off); K.lamp.hide_render=off>.5; lk=smo(t,T[12]+.15,T[12]+.45); K.set((.10-.1*w,-.9*lk+1.3*w*lk),1.02*blk(t,T[12]+1.12),1,.8,.12+.25*w,-.7); K.arm(0,-1.15,.0,-.95); K.arm(1,-1.15,.0,-.95); K.head.rotation_euler=(.14*lk-.20*w,0,0); kid(-.12,.2,0,lamp=.55*g,bag=0,fill=8.5*g+.25)
        who(.50,1.42,-.08,eyes=1.35,pit=-.62-.42*w,tilt=-.18*w,yaw=.25,o=.2+.6*w); S.hip.location=(0,.38,1.62-.40*w); [S.leg(i,(m*.30,.10-.2*i,0)) for i,m in enumerate((-1,1))]; S.hip.rotation_euler=(.68+.44*w,0,0); S.arm(0,lerp((-.50,-.30,.0),(-.60,-.80,.22),w),(-.62,-.20,.42)); S.arm(1,(.50,-.10,-.1)); q=Vector((.45,.6,1.95)); key(q,46*(1-.80*off),(-1.0,-2.6,.5)); rim(q,26*(1-.5*off),(1.5,1.4,.8)); sun.energy=3.3*(1-.8*off); shot(lerp((.0,-3.0,1.50),(.06,-2.3,1.56),u),(.13,.3,1.58),45,ap=6)
if __name__=='__main__':
    def cfg(w,h,s): setup(w=w,h=h,spp=s); SC.cycles.use_adaptive_sampling=False; SC.view_settings.exposure=1.05; cam.clip_end=300
    if sys.argv[1]=='p':
        cfg(270,480,6)
        for x in sys.argv[2:]: frame(float(x)); render(f'/tmp/w3/f/p{float(x):05.2f}.png')
    else:
        cfg(576,1024,int(sys.argv[2])); N=round(D*FPS)
        for n in range(N):
            p=f'/tmp/w3/fr30/{n:04d}.png'
            if os.path.exists(p): continue
            SC.cycles.seed=7; frame(n/FPS+1e-4); render(p)
        open('/tmp/w3/done','w').write('ok')
