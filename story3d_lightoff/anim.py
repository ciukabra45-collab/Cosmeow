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
SALL=[S.root]+list(S.root.children_recursive)+[S.sack]+list(S.sack.children_recursive); SALL=[o for o in SALL if o.type!='EMPTY']
OFF1,ON1=E_[0]+.25,T[2]-.12; OFF2,ON2=E_[2]+.28,T[3]-.15; DIP=[T[4]+.55,T[4]+1.02,T[4]+1.42]; OFF3,ON3=E_[4]+.18,T[6]-.70; OFF4,ON4=E_[6]+.80,T[7]-.15; OFF5=E_[9]+2.05
def lampf(t):
    v=1
    for a,b in((OFF1,ON1),(OFF2,ON2),(OFF3,ON3),(OFF4,ON4),(OFF5,99)): v*=1-smo(t,a-.05,a+.03)*(1-smo(t,b-.03,b+.05))
    for d in DIP: v*=1-.88*max(0,1-abs(t-d)/.13)
    return v
def night(g,base=1):        # g: lamp 0..1
    K.lamp.hide_render=g<.12; sun.energy=(.55+1.55*g)*base; BGN.inputs[1].default_value=.32+.33*g
def squat(z): S.hip.location=(0,.38,z); [S.leg(i,(m*.30,.10-.2*i,0)) for i,m in enumerate((-1,1))]
def eyesonly(v): [setattr(o,'hide_render',not v) for o in SALL if o not in S.pup]
def frame(t):
    reset(); g=lampf(t)
    if t<ON1-.0:                      # alone in the field; then the dark, and two eyes that move
        u=smo(t,-.8,ON1+.4); w=max(0,t-OFF1); night(g); b=smo(t,OFF1+.15,ON1+.1); who(2.3-1.2*b,13.0-6.5*b,0,eyes=(1.0 if g>.5 else 2.1+.4*b),tilt=.06*sin(t*5)*b); S.stand(t*1.3 if b>0 else None,.4); sack(); q=S.root.location+Vector((0,0,2.8)); key(q,90*g,(-1.6,-4.5,1.5)); rim(q,45*g); K.set((.25*sin(t*1.3),.05),1*blk(t,1.15),.9,.6,.05,-.6); K.arm(0,-.25,.02,-.3); kid(-.52,.3,.10,lamp=.9*g,bag=0,fill=9*g+.35); K.head.rotation_euler=(0,0,.10*sin(t*1.1)); shot(lerp((.02,-4.0,1.38),(.02,-3.45,1.42),u),(.22,1.2,1.50),42,ap=11)
    elif t<T[4]-.12:                  # by the trees: nobody. then, in the middle of the field
        u=smo(t,ON1-.2,T[4]); night(g); K.arm(0,-.2,.04,-.3); K.arm(1,-.2,.04,-.3); K.head.rotation_euler=(.02,0,-.12*sin(t*1.7)); kid(-.42,.9,pi+.12,lamp=1.5*g,bag=0,fill=4*g); near=t>OFF2+.1
        if near: who(.75,5.0,0,eyes=1.25 if g>.5 else 1.8); S.arm(0,(-.34,-.05,-.62)); sack(); q=S.root.location+Vector((0,0,2.9)); key(q,75*g,(-1.5,-3.6,1.0)); rim(q,50*g)
        shot(lerp((-.25,-2.2,1.75),(-.15,-1.75,1.80),u),(.45,4.6,1.85),46,ap=11)
    elif t<OFF3+.10:                  # come on, come on
        u=smo(t,T[4]-.1,OFF3); night(g); k=sum(1 for d in DIP if t>d); tap=max([max(0,1-abs(t-d+.02)/.14) for d in DIP]+[0]); K.set((.0,.9),1,1,.9,.15+.15*abs(sin(t*6)),-.6); K.arm(1,-2.62-.16*tap,.34,-.62-.10*tap); K.head.rotation_euler=(.03*tap,0,.0); kid(-.22,.2,.08,lamp=.9*g,bag=0,fill=10*g+.3)
        who((.95,.85,.75,.68)[k],(5.0,4.0,3.1,2.3)[k],0,eyes=1.25 if g>.35 else 1.8,tilt=(0,.15,-.15,.25)[k]); S.arm(0,(-.34,-.05,-.62)); sack(); q=S.root.location+Vector((0,0,2.5)); key(q,55*g,(-1.5,-3.6,1.2)); rim(q,45*g); shot(lerp((-.02,-2.95,1.45),(.0,-2.55,1.47),u),(.10,.3,1.50),44,ap=8)
    elif t<OFF3+1.45:                 # dark: his breath
        u=smo(t,OFF3,OFF3+1.5); night(0,1.7); K.set((.8*sin(t*2.6),.1),1.02,1,1,.12,-.8); kid(-.05,.2,.05,lamp=0,bag=0,fill=1.1); rim((-.05,.3,1.2),26,(1.3,1.5,.9)); shot(lerp((.0,-2.1,1.32),(.02,-1.8,1.33),u),(-.03,.2,1.25),40,ap=5)
    elif t<ON3-.02:                   # feet on the bones
        u=smo(t,OFF3+1.4,ON3); night(0,1.5); ph=(t-OFF3-1.45)*1.05; y=3.3-1.1*(t-OFF3-1.45); who(1.02,y,0,eyes=0); S.stand(ph+.1,.40); rim((1.0,y,.3),55,(1.3,1.6,1.0)); key((1.0,y-.2,.2),16,(-1.5,-1.6,.8)); shot((.45,.15,gz(.45,.15)+.34),(.98,2.6,.50),44,ap=6)
    elif t<ON4-.02:                   # right behind you
        u=smo(t,ON3-.1,OFF4+.2); night(g); gone=smo(t,OFF4+.45,OFF4+.60); K.set((.0+.55*smo(t,T[6]+1.25,T[6]+1.6),0),1.02,1,1,.10,-1); K.arm(0,-.1,.0,-.15); K.arm(1,-.1,.0,-.15); kid(-.16,.1,.02,lamp=.7*g,bag=0,fill=9*g+.25)
        who(.44,1.36,-.06,eyes=(1.35 if g>.5 else 1.7)*(1-gone),pit=-1.02,tilt=-.10-.12*u,yaw=.30,o=.25+.15*sin(t*2)); squat(1.24-.04*u); S.hip.rotation_euler=(1.10,0,0); S.arm(0,(-.62,-.62,.10),(-.60,-.15,.40)); q=Vector((.42,.55,1.85)); key(q,52*g+.6,(-1.0,-2.6,.5)); rim(q,30*g,(1.5,1.4,.8)); shot(lerp((.05,-2.75,1.50),(.10,-1.95,1.56),u),(.12,.3,1.56),44,ap=6)
    elif t<T[8]+1.02:                 # gone. and the moon comes out
        u=smo(t,ON4-.1,T[8]+1.0); mo=smo(t,T[8]-.1,T[8]+.9); ex=smo(t,E_[7]+.1,E_[7]+.45)*(1-smo(t,E_[7]+.6,T[8]+.1)); look=smo(t,T[7]-.1,T[7]+.15)*(1-smo(t,T[7]+.5,T[7]+.75)); night(g); K.set((.9*look-.5*smo(t,T[7]+.5,T[7]+.75)*(1-smo(t,E_[7]+.1,E_[7]+.3)),-.75*smo(t,T[8]+.55,T[8]+.85)+.5*mo*(1-smo(t,T[8]+.55,T[8]+.85))),1-.5*ex,.9-.6*ex,.6-.5*ex,.30*ex,-.3+.5*ex); K.head.rotation_euler=(.10*ex+.14*smo(t,T[8]+.55,T[8]+.95),0,-.28*look); kid(-.05,.2,.05,lamp=.8*(1-.75*mo),bag=0,fill=9-3*mo); sundir((.05,-1,-1.05)); sun.energy=1.2+6.5*mo; BGN.inputs[1].default_value=.65+.3*mo; key((.5,7,1),60,(0,-4,2)); shot(lerp((.02,-3.1,1.45),(.03,-2.4,1.42),u),(.0,.2,1.38),42,ap=8)
    elif t<E_[9]+.42:                 # your shadow. not your hat
        u=smo(t,T[8]+1.0,E_[9]+.5); r=smo(t,E_[8]+.30,E_[9]+.10); a=smo(t,T[9]+.25,E_[9]+.05); sundir((.06,-1,-1.02)); sun.angle=.012; sun.energy=8.5; BGN.inputs[1].default_value=.55; K.lamp.hide_render=False; K.arm(0,-.05,.02,-.1); K.arm(1,-.05,.02,-.1); K.head.rotation_euler=(.30,0,0); kid(0,.15,0,lamp=.06,bag=0,fill=0)
        K.root.rotation_euler=(0,0,0); who(.02,1.05+.10*(1-r),0,eyes=0,pit=.70); S.root.location.z-=2.2*(1-r); z=2.05; S.hip.location=(0,.05,z); [S.leg(i,(m*.16,0,0)) for i,m in enumerate((-1,1))]; S.hip.rotation_euler=(.06,0,0)
        [S.arm(i,lerp((m*.36,0,-.62),(m*.86,-.35,1.02),a),lerp((m*.36,.05,.15),(m*.70,-.05,.62),a)) for i,m in enumerate((-1,1))]; [setattr(o,'visible_camera',False) for o in SALL]; shot(lerp((.0,-.75,4.3),(.0,-1.05,5.1),u),lerp((0,-1.20,.0),(0,-1.60,.0),u),50,ap=14)
    else:                             # the hand
        a=E_[9]+.42; u=smo(t,a-.1,D); h=smo(t,a+.15,a+1.45); d=smo(t,a+.75,OFF5-.05); night(g,1.0); sun.energy=(.25+2.2*g); K.set((.55*smo(t,a+.5,a+.9)-.0,-.75*smo(t,a+.5,a+.9)*(1-d)+.9*d),1.02,1,1,.12+.12*d,-.9); K.arm(0,-.05,.0,-.1); K.arm(1,-.05,.0,-.1); K.head.rotation_euler=(-.05*d,0,0); kid(-.08,.1,.0,lamp=.55*g,bag=0,fill=8*g+.22)
        who(.10,1.30,0,eyes=(0 if d<.45 else 1.5)*1.0 if g>.5 else 1.9,pit=-.55-.50*d,tilt=.20*smo(t,OFF5,D),o=.3+.5*smo(t,OFF5,D)); squat(1.62-.20*d); S.hip.rotation_euler=(.72+.34*d,0,0)
        bpy.context.view_layer.update(); iv=S.hip.matrix_world.inverted(); tg=[iv@Vector((-.90+.44*h,.30-.42*h,1.42-.20*h)),iv@Vector((.74-.44*h,.30-.42*h,1.42-.20*h))]; [S.arm(i,tuple(tg[i]),tuple(iv@Vector((m*.80-.02,.42,1.55)))) for i,m in enumerate((-1,1))]; q=Vector((.10,.5,1.95)); key(q,46*g+.5,(-.9,-2.7,.5)); rim(q,30*g+1,(1.5,1.4,.8)); shot(lerp((.0,-2.7,1.45),(.02,-2.15,1.56),u),(.0,.3,1.56),45,ap=7)
if __name__=='__main__':
    def cfg(w,h,s): setup(w=w,h=h,spp=s); SC.cycles.use_adaptive_sampling=False; SC.view_settings.exposure=1.05; cam.clip_end=300
    if sys.argv[1]=='p':
        cfg(270,480,6)
        for x in sys.argv[2:]: frame(float(x)); render(f'/tmp/w4/f/p{float(x):05.2f}.png')
    else:
        cfg(576,1024,int(sys.argv[2])); N=round(D*FPS)
        for n in range(N):
            p=f'/tmp/w4/fr30/{n:04d}.png'
            if os.path.exists(p): continue
            SC.cycles.seed=7; frame(n/FPS+1e-4); render(p)
        open('/tmp/w4/done','w').write('ok')
