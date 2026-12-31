import json,os,time
from world import *
TL=json.load(open('tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E_=[o['t']+o['d'] for o in L]; FPS=15
B=make_boy(); P=Penguin(); M=make_mum(); PS=Vector((-.02,.36,SH[0]+.013)); AW=Vector((0,30,0)); FRP=[o for o in bpy.data.objects if o==FR or o in FR.children_recursive]
hat2=P.hat                      # one hat, two heads
LST=empty(P.body,(-.27,-.20,.40)); box(LST,(0,0,-.42),(.17,.006,.86),mat('FFFDF0',.8,0),0); [box(LST,(-.01,-.005,-.05-.06*i),(.12-.03*(i%3==1),.004,.012),mat('6A5A7A',.8,0),0) for i in range(13)]; cyl(LST,(0,0,-.86),.03,.17,mat('FFFDF0',.8,0),(0,pi/2,0),.005)
PUF=[sph(None,(0,0,-9),.05,mat('EAF6FF',.9,0),seg=14) for _ in range(10)]; SW=[sph(None,(0,0,-9),(.02,.015,.032),mat('7FD0FF',.1,.5),seg=14) for _ in range(2)]
W2=light('AREA',(2.6,-1.6,2.0),0,'FFB868',1.0,to=(0,-1.3,1.0))
def smo(t,a,b): u=max(0,min(1,(t-a)/(b-a))); return u*u*(3-2*u)
def lerp(a,b,u): return Vector(a)*(1-u)+Vector(b)*u
def bl(t,ph=0): u=(t*.9+ph)%2.6; return 1 if u>.16 else abs(u-.08)/.08
def talk(i,t):
    o=L[i]; k=(t-o['t'])*30
    if k<0 or k>=len(o['env'])-1: return 0
    e=o['env']; j=int(k); m=max(e) or 1; v=(e[j]*(1-k%1)+e[j+1]*(k%1))/m; return min(1,v*1.25)
def hide(on):
    for o in FRP: o.hide_render=on
def hat_on(who):
    if who=='P': P.hat.parent=P.head; P.hat.location=(0,.02,.150); P.hat.rotation_euler=(.12,0,0); P.hat.scale=(1,1,1)
    else: P.hat.parent=B.head; P.hat.location=(.02,.05,.33); P.hat.rotation_euler=(-.10,.10,0); P.hat.scale=(2.75,2.65,2.35)
def stand(H):
    for m,l,f in zip((-1,1),H.legs,H.feet): settube(l,[(m*.10,0,.36),(m*.105,-.01,.2),(m*.11,0,.09)]); f.location=(m*.115,-.06,.055); f.rotation_euler=(0,0,0)
def sit(H,b=0):
    for m,l,f in zip((-1,1),H.legs,H.feet): settube(l,[(m*.10,0,.40),(m*.15,-.22,.43),(m*.17,-.40,.40)]); f.location=(m*.17,-.45,.46+.02*sin(b+m)); f.rotation_euler=(1.35,0,m*.2)
def reset():
    P.root.location=AW; B.root.location=AW; M.root.location=AW; hide(False); stand(B); hat_on('P'); LST.scale=(.001,)*3; door(2.05); lever(1); fridge_light(1); B.root.scale=(1,1,1); P.root.rotation_euler=(0,0,0); P.body.rotation_euler=(0,0,0); P.body.scale=(1,1,1); P.head.rotation_euler=(0,0,0); P.head.location=(0,0,.56)
    for H in(B,M): H.root.rotation_euler=(0,0,pi); H.head.rotation_euler=(0,0,0); H.body.rotation_euler=(0,0,0); H.arm(0); H.arm(1); H.mouth.set(0,0)
    frz.location=(0,0,z0+H1+.08); frz.rotation_euler=(0,0,0); [setattr(p,'location',(0,0,-9)) for p in PUF+SW]; L_moon.data.energy=70; L_fill.data.energy=42; L_rim.data.energy=60; L_key.data.energy=0; L_kit.data.energy=0; W2.data.energy=0; BGN.inputs[1].default_value=.35
def peng(t,look=(0,0),op=1,brow=0,up=0,beak=0,a=(.3,.3),f=(0,0),tilt=0,pos=PS,bob=1):
    P.root.location=pos; q=.012*sin(t*5)*bob; P.body.scale=(1-q,1-q,1+q); P.body.rotation_euler=(0,tilt*.4,0); P.head.rotation_euler=(0,tilt,0); P.face.set(look,op*bl(t,.7),brow,up); P.beak(beak); P.flip(0,a[0],f[0]); P.flip(1,a[1],f[1])
def boyCU(t,look=(0,0),op=1,brow=0,up=0,mouth=0,smile=0,tilt=0,yaw=0,wide=1,cam_=(.05,.78,1.12),z=0,warm=0):
    hide(True); B.root.location=(0,-1.35,0); B.body.rotation_euler=(.02*sin(t*2.2),0,0); B.head.rotation_euler=(0,tilt,yaw); B.face.set(look,op*bl(t),brow,up); B.mouth.set(mouth,smile,wide); fridge_light(1); L_out.data.energy=11; L_key.data.energy=10; W2.data.energy=warm*70
    shot(lerp(cam_,(0,-1.35,1.12),z),(0,-1.35,1.06),50,ap=4)
def pcam(z=0,x=0,y=-2.0,h=1.12,ty=1.0,fov=36,tx=0): shot((x,y+z,h),(tx,.36,ty),fov,ap=5.6)
def frame(t):
    reset(); L_key.data.energy=0; b=t*2*pi
    if t<T[1]-.05:                       # a penguin works in your fridge
        u=smo(t,0,T[1]); lk=(.12*sin(t*2),-.05); peng(t,lk,1,-.25,.1,0,(.35,1.35),(0,.75)); P.face.set(lk,1 if t<1.7 or t>1.86 else .05,-.25,.1); pcam(.50*u,.10,-2.05,1.10,1.02,39,.10)
    elif t<T[1]+.95: boyCU(t,(0,-.12),1,.5,.55,0,-.3,z=.10*smo(t,T[1],T[1]+1))
    elif t<T[2]-.08: u=smo(t,T[1]+.95,T[2]); peng(t,(0,0),.62,-.4,0,0,(.35,1.35),(0,.75),.10*u); pcam(.35+.15*u,0,-1.95,1.18,1.16,30)
    elif t<T[4]-.05:                     # he shuts the door, you open it again
        c=smo(t,T[2]+.35,E_[2]+.25); o=smo(t,T[3]+.45,T[3]+.8); a=2.05*(1-c)+2.05*o; door(a); on=1 if a>.12 else 0; fridge_light(on); lever(on); peng(t,(-.3*c,0),1,-.3,0,0,(1.2 if c<1 else .3,1.3),(.9,.75)); B.root.location=(.84,-.80,0); B.root.rotation_euler=(0,0,pi+.55); B.face.set((0,0),bl(t),.4,.4)
        B.arm(0,(-.44,-.40,.85+.05*sin(b)) if t>T[3]+.1 and t<T[4]-.1 else None); u=smo(t,T[2],T[4]); shot(lerp((1.15,-4.25,1.75),(1.0,-3.75,1.65),u),(.10,-.2,1.22),47,ap=8); L_moon.data.energy=95; L_rim.data.energy=80
    elif t<T[5]-.08: k=talk(4,t); peng(t,(0,0),1.0,-1,-.1,k,(1.5+.3*sin(t*22),1.3),(.5,.75),0); P.root.location=PS+Vector((0,-.10,.03*abs(sin(t*18)))); pcam(.75,0,-2.0,1.12,1.10,34)
    elif t<T[6]-.05: k=talk(5,t); boyCU(t,(0,0),1,.7,.7,k*1.0,0,.04*sin(t*20),wide=1.15,z=.14)
    elif t<T[7]-.08:
        k=talk(6,t); h=smo(t,T[6],T[6]+.2)*(1-smo(t,T[6]+.55,T[6]+.75)); peng(t,(0,0),.8,-.1,.2,k,(.3+2.1*h,1.35),(.55*h,.75),-.08*h); P.hat.location.z+=.09*h; pcam(.1,-.05,-1.95,1.12,1.03,36)
    elif t<T[8]-.06: k=talk(7,t); boyCU(t,(0,-.05),.75,-.35,.4,k*.8,0,.14,z=.05); B.face.brows[1].location.z+=.05
    elif t<T[10]-.06:                    # the lever
        on=0 if t<T[8]+.98 or t>T[9]+.92 else 1; v=smo(t,T[8]+.86,T[8]+1.02)*(1-smo(t,T[9]+.80,T[9]+.96)); lever(v); fridge_light(.0+on); k=max(talk(8,t),talk(9,t)); peng(t,(.75 if t<T[8]+1 else .3,0),1,-.1,.1,k,(.3,1.15+.25*v),(0,.55)); shot((.12,-1.95,1.16),(.12,.34,1.02),36,ap=5.6); L_key.data.energy=2.2; L_moon.data.energy=110; BGN.inputs[1].default_value=.6
    elif t<T[11]-.06: k=talk(10,t); u=smo(t,T[10],T[11]); peng(t,(-.3+.6*smo(t,T[10]+.9,T[10]+1.3),-.15),.50,.55,0,k,(.25,.25),(0,0),.05*sin(t*9)*(t>T[10]+1.0)); pcam(.55+.2*u,.05,-1.95,1.16,1.12,32)
    elif t<T[12]-.03:
        k=talk(11,t); u=smo(t,T[11],T[11]+.35); LST.scale=(1,1,.05+.95*u); peng(t,(-.35 if t<T[11]+1.2 else 0,-.35 if t<T[11]+1.2 else 0),.8,-.5,.1,k,(.75,1.25 if t>T[11]+1.1 else .4),(.75,1.2 if t>T[11]+1.1 else 0)); P.fl[1].rotation_euler.x-=.15*sin(t*16)*(t>T[11]+1.1); pcam(.0,.05,-2.05,1.06,.93,38,-.02)
    elif t<T[13]-.02: k=talk(12,t); boyCU(t,(.45,.15),.9,.9,.4,k*.85,-.2,-.08,z=.08)
    elif t<T[13]+1.62: k=talk(13,t); j=t>E_[13]; peng(t,(0,.5 if j else 0),1,.4 if j else -1,.5 if j else 0,k if not j else .15,(.5,.5) if j else (2.0+.3*sin(t*24),2.0-.3*sin(t*24)),(.2,.2)); P.root.location=PS+Vector((0,-.08,.03*abs(sin(t*16))*(not j))); pcam(.55,0,-2.0,1.12,1.10,36)
    elif t<T[15]-.06:                    # something is in the freezer
        fridge_light(1); 
        for kt in KN:
            q=t-kt
            if 0<=q<.4: a=math.exp(-q*9); frz.location=(.02*a*sin(q*40),-.10*a,z0+H1+.08+.012*a); frz.rotation_euler=(-.05*a,.05*a*sin(q*35),.05*a)
            if 0<=q<.7:
                for i,p in enumerate(PUF): x=-.65+i*.145+.05*sin(i*7+kt*9); p.location=(x+.10*q*(i-4.5)*.3,-.16-.30*q-.1*(i%2)*q,z0+H1+.09-.25*q*q+.15*q); s_=.017*(1-q/.7)*(1+.5*(i%3)); p.scale=(s_,)*3
        u=smo(t,T[14]-.9,T[15]); B.root.location=(.0,-1.9,-.18); shot(lerp((.75,-2.7,1.9),(.45,-2.15,2.05),u),(.0,0,2.22),42,ap=8); L_moon.data.energy=90; L_rim.data.energy=110
    elif t<T[16]-.12: k=talk(15,t); boyCU(t,(0,.75),1,.8,.6,k*.6,0,0,z=.04,cam_=(-.12,.78,1.0)); B.head.rotation_euler=(-.10,0,0)
    elif t<T[17]-.42: k=talk(16,t); u=smo(t,T[16]-.1,T[17]-.4); fridge_light(.42+.10*(sin(t*31)>.6)); g=t<T[16]+.15; peng(t,(0,.6 if g else 0),.95,.95,.2,k*.65,(.15,.15),(0,0),0,bob=.4); pcam(.55+.35*u,0,-1.95,1.17,1.14,31); q=(t-T[16])%1.2; SW[0].location=(.17,.19,SH[0]+.70-.12*q); SW[0].scale=(.017,.013,.028)
    elif t<T[18]-.04: w=smo(t,T[17]-.3,T[17]+.1); k=0; boyCU(t,(-.8*w,0),1,1,.8,.35*w+.05*sin(t*30),0,0,yaw=.45*w,z=.06,warm=w)
    elif t<T[19]-.02: k=talk(18,t); peng(t,(0,0),1.0,.8,.7,k,(2.3+.25*sin(t*30),2.3-.25*sin(t*30)),(.4,.4)); pcam(.85,0,-2.0,1.12,1.10,34)
    elif t<T[20]-.03:                    # into the fridge
        u=smo(t,T[19]+.12,T[19]+.62); v=u*u; k_=1-.40*v; B.root.scale=(k_,)*3; B.root.location=lerp((.7,-.95,0),(0,.36,SH[0]-.33*.6),v)+Vector((0,0,.5*sin(pi*v))); B.body.rotation_euler=(-.9*sin(pi*min(1,u*1.0)),0,0); B.face.set((0,0),1,1,1); 
        if u>.7: sit(B)
        B.arm(0,(-.45,-.35,.95)); B.arm(1,(.45,-.35,.95)); peng(t,(0,0),1,.6,.4,0,(2,1.2),(1.2,.6),pos=PS+Vector((-.32,.12,0))); c=smo(t,T[19]+.66,T[19]+.90); door(2.05*(1-c)); fridge_light(0 if c>.95 else 1); lever(0 if c>.95 else 1); W2.data.energy=60
        sk=math.exp(-max(0,t-T[19]-.90)*8)*(c>=1)*.03; shot(Vector((1.15,-4.1,1.7))+Vector((sk*sin(t*60),0,sk*sin(t*47))),(-.12,-.2,1.2),47,ap=8)
    elif t<T[21]-.05:                    # Mum, seen from inside
        hide(True); w=smo(t,T[20]-.05,T[20]+.75); M.root.location=(0,-1.75,-.42); M.face.set((0,-.1),.50*bl(t,1.1),-.05,.25); M.mouth.set(0,-.25); M.body.rotation_euler=(0,.03*sin(t*1.6),0); M.arm(0,(-.5,-.45,.75)); L_kit.data.energy=75*w; W2.data.energy=80*w; fridge_light(0); L_out.data.energy=.8; L_key.data.energy=5*w
        for o in [DO]+list(DO.children_recursive): o.hide_render=False
        door(.15+2.1*w); fridge_light(0); shot((.05,.95,1.25),(0,-1.75,1.12),52,ap=5)
    elif t<T[23]-.62:                    # so you turn on the light
        on=t>=CL; v=smo(t,CL-.14,CL+.02); lever(v); hat_on('B'); B.root.rotation_euler=(0,0,0); B.root.scale=(.6,)*3; B.root.location=(.0,.37,SH[0]-.33*.6); sit(B,t*3); fridge_light(1 if on else 0); k=talk(22,t); sm=.9 if on else 0
        hv=smo(t,T[22]-.05,T[22]+.2)*(1-smo(t,T[22]+.75,T[22]+.95)); B.arm(1,(.40+.28*v,-.18,.80)); B.arm(0,lerp((-.30,-.22,.52),(-.52,-.22,1.02),hv)); B.face.set((0 if on else .6,0),bl(t,.3),.75,.6); B.mouth.set(k*.7,sm); B.head.rotation_euler=(0,.06*sin(t*1.5),0)
        peng(t,(.7 if on else 0,0),1,.6,.3,0,(.2,.2),(0,0),.1,pos=PS+Vector((-.40,.17,.0))); u=smo(t,T[21],T[23]); shot((0,-2.25+.35*u,1.12),(0,.36,1.03),37,ap=6.5); W2.data.energy=22; L_moon.data.energy=50 if on else 85; BGN.inputs[1].default_value=.55
    elif t<T[23]+.72: hide(True); M.root.location=(0,-1.75,-.42); o=1 if t<T[23]-.25 or t>T[23]-.05 else .03; M.face.set((0,-.12),.62*o,.1,.1); M.mouth.set(0,-.1); L_kit.data.energy=60; W2.data.energy=60; L_out.data.energy=14; L_key.data.energy=9; shot((.03,.80,1.22),(0,-1.75,1.14),46,ap=5)
    elif t<T[24]-.10:                    # she shuts the door
        c=smo(t,T[23]+.75,T[24]-.55); a=2.05*(1-c); door(a); fridge_light(1 if a>.1 else 0); hat_on('B'); B.root.rotation_euler=(0,0,0); B.root.scale=(.6,)*3; B.root.location=(.0,.37,SH[0]-.33*.6); sit(B); B.arm(1,(.66,-.18,.80)); B.face.set((-.3,0),1,.7,.6); B.mouth.set(0,1); M.root.location=(1.22,-.72,0); M.root.rotation_euler=(0,0,pi+.62); M.arm(0,(-.52,-.40,.80)); M.face.set((0,0),.6); W2.data.energy=60; L_kit.data.energy=40; shot((.75,-4.75,1.85),(.22,-.2,1.32),46,ap=8)
    elif t<T[25]-.05:                    # you're hired
        door(2.05); hat_on('B'); B.root.rotation_euler=(0,0,-.15); B.root.scale=(.6,)*3; B.root.location=(.16,.37,SH[0]-.33*.6); sit(B,t*4); k=talk(24,t); q=smo(t,E_[24]-.1,E_[24]+.2); B.face.set((-.7,0),bl(t),.5,.6); B.mouth.set(.5*q,1); B.arm(0,(-.30,-.25,.55)); B.arm(1,(.30,-.25,.55)); peng(t,(.75,.1),.8,-.1,.3,k,(.3,1.5+.12*sin(t*14)),(0,.5),0,pos=PS+Vector((-.30,-.04,0))); P.root.rotation_euler=(0,0,.25); fridge_light(0); L_fr.data.energy=.35; L_key.data.energy=3.0; L_moon.data.energy=120; L_rim.data.energy=70; BGN.inputs[1].default_value=.9; shot((-.08,-1.95,1.12),(-.07,.36,1.02),40,ap=5)
    else:                                # Mum tells us
        k=talk(25,t); door(0); fridge_light(0); lever(0); u=smo(t,T[25],D); M.root.location=(0,-1.0,0); M.root.rotation_euler=(0,0,0); M.face.set((0,0),.72*bl(t,1.9),.35,.3); M.mouth.set(k,0); M.head.rotation_euler=(0,.05*sin(t*3),0); M.arm(0,(-.36,-.16,.50)); M.arm(1,lerp((.36,-.16,.50),(.50,-.05,.86),smo(t,T[25]+1.0,T[25]+1.3)),(0,0,0)); L_kit.data.energy=70; W2.data.energy=70; L_key.data.energy=14; L_key.location=(.6,-3.2,2.4); shot(lerp((.0,-4.1,1.62),(0,-3.6,1.6),u),(0,-1.0,1.52),44,ap=6)
    if t<T[25]-.05: L_key.location=(.7,-1.6,2.2)
KN=[T[14]-.80,T[14]-.55,E_[14]+.02]; CL=T[22]-.42
if __name__=='__main__':
    m=sys.argv[1]
    if m=='p':
        setup(w=270,h=480,spp=5); SC.cycles.use_adaptive_sampling=False
        for x in sys.argv[2:]: frame(float(x)); render(f'/tmp/w/f/p{x}.png')
    else:
        setup(w=540,h=960,spp=int(sys.argv[2])); SC.cycles.use_adaptive_sampling=False; os.makedirs('/tmp/w/fr',exist_ok=True); N=round(D*FPS)
        for n in range(N):
            p=f'/tmp/w/fr/{n:04d}.png'
            if os.path.exists(p): continue
            SC.cycles.seed=n; frame(n/FPS+1e-4); render(p)
        open('/tmp/w/done','w').write('ok')
