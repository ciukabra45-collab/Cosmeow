import json,os,sys
from zw import *
TL=json.load(open('tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E_=[o['t']+o['d'] for o in L]; FPS=30
B=make_boy(); G=make_gran(); S=Silbon(); AW=Vector((0,-90,0))
def smo(t,a,b): u=max(0,min(1,(t-a)/(b-a))); return u*u*(3-2*u)
def lerp(a,b,u): return Vector(a)*(1-u)+Vector(b)*u
def blk(t,c): u=abs(t-c)/.13; return min(1,u)
def talk(i,t):
    o=L[i]; k=(t-o['t'])*30
    if k<0 or k>=len(o['env'])-1: return 0
    e=o['env']; j=int(k); m=max(e) or 1; return min(1,(e[j]*(1-k%1)+e[j+1]*(k%1))/m*1.25)
def show(*n):
    for k,v in SETS.items():
        for o in v: o.hide_render=k not in n
def aim(l,p,q): l.location=p; l.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def reset():
    for H in(B,G): H.root.location=AW; H.root.rotation_euler=(0,0,0); H.body.rotation_euler=(0,0,0); H.head.rotation_euler=(0,0,0); H.arm(0); H.arm(1); H.mouth.set(0,0); H.face.set()
    S.root.location=AW; S.root.rotation_euler=(0,0,0); S.hip.rotation_euler=(0,0,0); S.stand(); S.arm(0); S.arm(1); S.face(); S.hat.rotation_euler=(.10,0,0); S.sack.location=AW; S.sack.rotation_euler=(0,0,0); CAN.location=AW; CLK.location=AW; KEY.location=AW; DOOR.rotation_euler=(0,0,0)
    for e in BN: e.location=AW
    for l in(L_lamp,L_face,L_cool,L_can,L_hf,L_ghost,L_lan,L_in): l.data.energy=0
    MN.location=(0,0,0); sundir((-.25,-1,-.55)); sun.energy=1.6; BGN.inputs[1].default_value=.55; cam.clip_start=.05
def room(k=1,w=1): show('room','field'); L_lamp.data.energy=16*k; L_face.data.energy=34*w; L_cool.data.energy=20; CLK.location=(-1.28,.78,.90); CLK.rotation_euler=(0,0,-.1)
def boy(t,rz=0,look=(0,0),op=1,brow=.8,up=.6,mouth=0,smile=-.4,tilt=0,pit=0,yaw=0,x=0,y=.45):
    B.root.location=(x,y,.34); B.root.rotation_euler=(0,0,rz); B.face.set(look,op,brow,up); B.mouth.set(mouth,smile); B.head.rotation_euler=(pit,tilt,yaw); B.body.scale=(1,1,1+.01*sin(t*2.2)); B.arm(0,(-.20,-.34,.48)); B.arm(1,(.20,-.34,.48))
    for m,l,f in zip((-1,1),B.legs,B.feet): settube(l,[(m*.10,0,.36),(m*.11,-.2,.2),(m*.11,-.4,.1)]); f.location=(m*.11,-.5,.05)
def gran(t,i=None,look=(0,0),op=1,brow=.5,up=.5,smile=-.5,z=0,yaw=0,tilt=0,d=2.9):
    show('hall'); o=Vector((HX,.1,0)); G.root.location=o; G.face.set(look,op,brow,up); G.mouth.set(talk(i,t) if i is not None else 0,smile); G.head.rotation_euler=(0,tilt,yaw); h=Vector((.30,-.42,.62)); G.arm(1,h-Vector((0,0,.02)),(.42,-.10,.50)); CAN.location=o+h*G.k+Vector((.0,-.07,.10)); fl=1+.06*sin(t*7)+.04*sin(t*11.3); FLM.scale=(1,1,fl); L_can.location=CAN.location+Vector((0,-.10,.34)); L_can.data.energy=11*fl; L_hf.data.energy=14; sun.energy=0; BGN.inputs[1].default_value=.18; shot(o+Vector((.10,-d+z,1.12)),o+Vector((.04,0,1.00)),40,ap=5)
def row(i): r=i//12; return Vector((1.05-.19*(i%12),PY+1.62+.36*r,.19))
def bones(n,gap=None):
    for i,e in enumerate(BN[:n]):
        if i==gap: continue
        e.location=row(i); e.rotation_euler=(0,0,.10*sin(i*2.4))
def porch(t,lan=1,door=0):
    show('porch','field'); L_lan.data.energy=13*lan; L_in.data.energy=15; sundir((.35,-1,-.75)); sun.energy=1.7; DOOR.rotation_euler=(0,0,-1.25*door)
def sit(t,n,place=1,eyes=1.3,look=(0,-.6),head=.30,tilt=0,o=.3,every=1.0,t0=0):    # folded up on the door step, putting bones in a row
    S.root.location=(0,PY+.50,.14); S.root.rotation_euler=(0,0,pi); S.hip.location=(0,0,.30); S.hip.rotation_euler=(.34+.02*sin(t*1.3),0,0)
    for m,l,f in zip((-1,1),S.legs,S.feet): f.location=(m*.40,-.92,.05); settube(l,[(m*.10,0,.34),(m*.46,-.42,1.16),(m*.40,-.86,.12)])
    S.face(eyes=eyes,pit=head,tilt=tilt,look=look,o=o); S.hat.rotation_euler=(-.16,0,0); S.sack.location=(.86,PY+.75,1.02); S.sack.rotation_euler=(0,.05*sin(t*1.5),.4)
    u=((t-t0)/every)%1; k=min(n-1,23); q=row(k) if k>=0 else row(0); M=(S.root.matrix_basis@S.hip.matrix_basis).inverted(); far=Vector((.55,PY+.95,.75)); w=smo(u,.10,.45)*(1-smo(u,.62,.95)) if place else 0; p=far*(1-w)+(q+Vector((0,-.10,.34)))*w; p.z+=.22*sin(pi*min(1,max(0,(u-.1)/.35)))*(u<.45)
    S.arm(0,M@p,(-.50,-.05,.45)); S.arm(1,(.34,-.62,.42),(.46,-.10,.50)); return u
def frame(t):
    reset()
    if t<T[1]-.10:                    # somebody is sitting at the door
        u=smo(t,-.8,T[1]+.4); porch(t); sit(t,3,1,every=1.25,t0=.1,eyes=1.4,tilt=.10*sin(t*1.1)); bones(3); aim(L_ghost,(.5,PY+3.2,1.7),(0,PY+.6,1.3)); L_ghost.data.energy=9; shot(lerp((.15,PY+6.5,1.95),(.08,PY+5.4,1.90),u),(.08,PY+.7,1.12),44,ap=14)
    elif t<T[2]-.12:                  # one. two. three.
        u=smo(t,T[1]-.1,T[2]); porch(t); d=(T[2]-T[1])/3; n=3+min(3,int((t-T[1]+.1)/d)+1); sit(t,n,1,every=d,t0=T[1]-.1,eyes=1.4,o=.2+.6*talk(1,t),head=.10); bones(n); aim(L_ghost,(.9,PY+3.0,.9),(.1,PY+1.5,.3)); L_ghost.data.energy=7; shot(lerp((1.15,PY+4.3,1.25),(.80,PY+4.0,1.25),u),(.28,PY+1.1,.98),44,ap=5)
    elif t<T[2]+2.0:                  # through the keyhole
        u=smo(t,T[2]-.1,T[2]+2.1); porch(t,.4); [setattr(o,'hide_render',True) for o in[DOOR,DK]+list(DOOR.children)]; MN.location=(-1.4,0,-3.5); sit(t,9,1,every=1.1,t0=T[2],eyes=0); bones(9); S.root.location.x=.0; sun.energy=2.2; c=lerp((.05,PY-2.9,1.55),(.02,PY-2.5,1.55),u); aim(L_ghost,(.8,PY-1.0,2.0),(0,PY+.5,1.3)); L_ghost.data.energy=7; tg=Vector((0,PY+1.2,1.42)); shot(c,tg,42,ap=16); d=(tg-c).normalized(); KEY.location=c+d*.72+Vector((0,0,.0)); KEY.rotation_euler=(math.asin(d.z),0,0); KEY.scale=(.62,1,.62)
    elif t<T[3]-.10:                  # his fingers and his face
        u=smo(t,T[2]+1.9,T[3]); porch(t); sit(t,12,1,every=1.1,t0=T[2]+1.9,eyes=1.4,head=.22,tilt=-.12); bones(12); aim(L_ghost,(-.5,PY+2.6,1.0),(0,PY+.9,1.45)); L_ghost.data.energy=6; shot(lerp((-.55,PY+3.6,1.05),(-.40,PY+3.1,1.12),u),(0,PY+.7,1.42),38,ap=6)
    elif t<T[4]-.08: room(1,.9); boy(t,0,(.35,.1),1,1,.8,talk(3,t),-.3,yaw=.05); shot((.05,-1.95+.2*smo(t,T[3],T[4]),1.48),(0,.45,1.40),40,ap=4)
    elif t<T[5]-.10: gran(t,4,(0,0),.90,.4,.4,-.3,z=.35+.35*smo(t,T[4],T[5]))
    elif t<T[6]-.12: gran(t,5,(0,0),.86*blk(t,T[5]+1.25),.1,.3,-.2,z=.80+.40*smo(t,T[5],T[6]))
    elif t<T[7]-.08:                  # wide awake
        u=smo(t,T[6]-.1,T[7]); room(.9,.8); boy(t,0,(-.3+.6*smo(t,T[6]+.35,T[6]+.6),0),1.02,1,1,0,-.5,x=-.1); shot(lerp((-.10,-3.0,1.52),(-.08,-2.6,1.52),u),(-.08,.7,1.40),42,ap=9)
    elif t<T[8]-.10:                  # forty one, forty two
        u=smo(t,T[7]-.1,T[8]); porch(t); d=(T[8]-T[7])/2; n=18+min(2,int((t-T[7]+.08)/d)+1); sit(t,n,1,every=d,t0=T[7]-.08,eyes=1.4,o=.2+.6*talk(7,t),head=.34); bones(n); aim(L_ghost,(-.9,PY+3.4,1.5),(0,PY+1,1.0)); L_ghost.data.energy=9; shot(lerp((-1.5,PY+4.4,2.25),(-1.1,PY+4.0,2.25),u),(.0,PY+1.05,.86),42,ap=9)
    elif t<T[9]-.08:                  # three in the morning
        u=smo(t,T[8]-.1,T[9]); room(.8,.7); boy(t,0,(0,-.3),.55-.22*sin((t-T[8])*2.2),.5,.3,0,-.3,tilt=.12*smo(t,T[8]+.3,T[9]),x=.20); CLK.location=(-.50,-.28,1.00); CLK.scale=(1.25,)*3; shot(lerp((-.10,-3.1,1.42),(-.12,-2.8,1.40),u),(-.10,.3,1.30),42,ap=9)
    elif t<T[10]-.10:                 # ninety eight
        u=smo(t,T[9]-.1,T[10]); CLK.scale=(1,)*3; porch(t); sit(t,23,1,every=T[10]-T[9],t0=T[9]-.1,eyes=1.5,o=.2+.7*talk(9,t),head=.02+.20*(1-u),look=(0,.1)); bones(23); aim(L_ghost,(.3,PY+2.4,.9),(0,PY+.9,1.5)); L_ghost.data.energy=5; shot(lerp((.10,PY+3.0,1.25),(.06,PY+2.6,1.32),u),(0,PY+.75,1.55),38,ap=5)
    elif t<E_[10]+.55:                # just for a second
        u=smo(t,T[10]-.1,E_[10]+.6); CLK.scale=(1,)*3; c=smo(t,T[10]+.15,T[10]+1.0); room(.8-.35*u,.75-.3*u); boy(t,0,(0,-.3),.5*(1-c)+.02,.3,.2,.08*c,-.1,tilt=.14+.10*c,pit=.05*c); shot(lerp((.05,-2.0,1.48),(.03,-1.6,1.46),u),(0,.45,1.40),40,ap=4)
    elif t<E_[11]+.25:                # the step is empty, the door is open
        u=smo(t,E_[10]+.5,E_[11]+.3); porch(t,1,1); bones(24,17); aim(L_ghost,(.5,PY+4.0,1.7),(0,PY+1.5,.3)); L_ghost.data.energy=8; shot(lerp((.15,PY+5.4,2.45),(.10,PY+4.5,2.35),u),(.05,PY+1.0,.95),46,ap=12)
    else:                             # one is missing
        a=E_[11]+.25; u=smo(t,a-.2,D); op=smo(t,a+.15,a+.45); w=smo(t,a+.50,a+1.15); e=smo(t,T[12]+.5,T[12]+1.5); room(.45,.55); L_cool.data.energy=11; MN.location=(6.5,0,1.5); boy(t,0,(.85*smo(t,a+.75,a+1.05),.25*w),.02+1.0*op,1,1,.30*smo(t,a+.9,a+1.2),-.8,yaw=.10*w,x=-.40)
        S.root.location=(.66+1.25*(1-w),.98,-1.58); S.root.rotation_euler=(0,0,-.22); S.hip.rotation_euler=(.22+.10*e,-.20-.06*e,0); S.hat.rotation_euler=(-.28,0,0); S.face(eyes=1.6,pit=-.16,tilt=-.05-.16*e,yaw=-.25+.25*smo(t,T[12]-.05,T[12]+.35),look=(-.5*(1-e),-.3),o=.15+.85*talk(12,t)); S.arm(0,lerp((-.45,-.45,.35),(-.52,-.72,.42),e),(-.50,-.10,.62)); S.arm(1,(.38,-.15,.0),(.44,.05,.42)); aim(L_ghost,(.45,-.35,1.75),(.42,.7,1.75)); L_ghost.data.energy=2.6*w; shot(lerp((-.03,-3.3,1.52),(-.03,-2.65,1.58),u),(-.01,.8,1.58),42,ap=12)
if __name__=='__main__':
    def cfg(w,h,s): setup(w=w,h=h,spp=s); SC.cycles.use_adaptive_sampling=False; SC.view_settings.exposure=.65; cam.clip_end=300
    if sys.argv[1]=='p':
        cfg(270,480,5)
        for x in sys.argv[2:]: frame(float(x)); render(f'/tmp/w2/f/p{float(x):05.2f}.png')
    else:
        cfg(576,1024,int(sys.argv[2])); N=round(D*FPS)
        for n in range(N):
            p=f'/tmp/w2/fr30/{n:04d}.png'
            if os.path.exists(p): continue
            SC.cycles.seed=7; frame(n/FPS+1e-4); render(p)
        open('/tmp/w2/done','w').write('ok')
