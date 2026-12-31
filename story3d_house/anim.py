import json,os,time,sys
from hw import *
TL=json.load(open('tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E_=[o['t']+o['d'] for o in L]; FPS=15
B=make_boy(); DV=make_driver(); G=make_gran(); H=House(); AW=Vector((0,60,0))
HG=glasses(H.by,.52,H.fy-.27,1.10,.62,.46); BG=glasses(B.head,.168,-.455,.115,.27,.20)
def fam(o): return [o]+list(o.children_recursive)
F_B,F_D,F_G,F_H,F_C,F_CO,F_HG,F_BG=[fam(x) for x in(B.root,DV.root,G.root,H.root,CASE,CO,HG,BG)]
def vis(l,on):
    for o in l: o.hide_render=not on
def smo(t,a,b): u=max(0,min(1,(t-a)/(b-a))); return u*u*(3-2*u)
def lerp(a,b,u): return Vector(a)*(1-u)+Vector(b)*u
def bl(t,ph=0): u=(t*.9+ph)%2.6; return 1 if u>.16 else abs(u-.08)/.08
def talk(i,t):
    o=L[i]; k=(t-o['t'])*30
    if k<0 or k>=len(o['env'])-1: return 0
    e=o['env']; j=int(k); m=max(e) or 1; return min(1,(e[j]*(1-k%1)+e[j+1]*(k%1))/m*1.25)
def legs(A,ph=None,amp=.13):
    for i,(m,l,f) in enumerate(zip((-1,1),A.legs,A.feet)):
        a=0 if ph is None else 2*pi*(ph+i*.5); y=amp*cos(a) if ph is not None else 0; z=max(0,sin(a))*.09 if ph is not None else 0
        settube(l,[(m*.10,0,.36),(m*.105,y*.4-.02,.22+z*.4),(m*.11,y,.09+z)]); f.location=(m*.115,y-.06,.055+z); f.rotation_euler=(0,0,m*.1)
def sit(A,b=0):
    for m,l,f in zip((-1,1),A.legs,A.feet): settube(l,[(m*.10,0,.40),(m*.13,-.26,.42),(m*.14,-.33,.20)]); f.location=(m*.145,-.40,.14+.02*sin(b+m)); f.rotation_euler=(.2,0,m*.1)
def hsit(b=0):
    for i,m in enumerate((-1,1)): settube(H.legs[i],[(m*.45,-.5,.62),(m*.47,-1.0,.62),(m*.48,-1.08,.25)]); H.feet[i].location=(m*.48,-1.10,.03+.05*sin(b+m*1.2)); H.feet[i].rotation_euler=(0,0,m*.15)
HP=Vector((.62,.55,0)); BP=Vector((-1.02,-.35,0))
def reset():
    for A in(B,DV,G): A.root.location=AW; A.root.rotation_euler=(0,0,0); A.body.rotation_euler=(0,0,0); A.head.rotation_euler=(0,0,0); A.arm(0); A.arm(1); A.mouth.set(0,0); A.face.set()
    B.body.location=(0,0,0); legs(B); H.root.location=AW; H.root.rotation_euler=(0,0,0); H.root.scale=(1,1,1); H.rest(); H.arm(0); H.arm(1); H.set(); CASE.location=AW; CASE.rotation_euler=(0,0,0); CO.location=AW; BUS.location=(60,-3.6,0); [setattr(e,'location',AW) for e in TEAR+DR]; [setattr(e.rotation_euler,'z',0) for e in BD]
    vis(F_H,1); vis(F_B,1); vis(F_HG,0); vis(F_BG,0); use('street'); sundir((.55,1,-1.0)); sun.energy=3.6
def boyCU(t,look=(0,0),op=.85,brow=0,up=0,mouth=0,smile=0,tilt=0,yaw=.25,z=0,wide=1,low=0):
    vis(F_H,0); B.root.location=BP; B.root.rotation_euler=(0,0,yaw); B.body.rotation_euler=(.02*sin(t*2.2),0,0); B.head.rotation_euler=(0,tilt,0); B.face.set(look,op*bl(t),brow,up,low); B.mouth.set(mouth,smile,wide); shot(BP+Vector((.18,-2.75+z,1.12)),BP+Vector((0,0,1.02)),38,ap=5)
def houseCU(t,look=(0,0),op=.62,brow=0,up=0,mouth=0,sq=0,lean=0,z=0,yaw=-.22,x=0,h=1.05,th=1.72,fov=44,d=5.9):
    vis(F_B,0); H.root.location=HP; H.root.rotation_euler=(0,0,yaw); H.set(look,op*bl(t,1.1),brow,up,mouth,sq,lean+.012*sin(t*2)); CASE.location=HP+Vector((1.25,-.75,0)); shot(HP+Vector((-.45+x,-d+z,h)),HP+Vector((-.02+x,0,th)),fov,ap=7); H.tongue.hide_render=mouth<.12
def frame(t):
    reset(); H.tongue.hide_render=False
    if t<T[1]-.05:                    # a house waits for the bus
        u=smo(t,0,T[1]); v=smo(t,.75,1.55); H.root.location=HP; H.root.rotation_euler=(0,0,-.05); tap=max(0,sin(t*9))*.35; H.feet[1].rotation_euler=(-tap,0,.12); H.feet[1].location.z=.05*tap; H.set((.75 if t<1.9 else -.2,-.05),.62*bl(t,.4),-.1,.1,0,.012*sin(t*4),.02*sin(t*2)); H.arm(1,(1.22,-.55,.92)); CASE.location=HP+Vector((1.27,-.80,0)); BSO=0
        B.root.location=lerp((-2.6,-.75,0),BP,v); B.root.rotation_euler=(0,0,.9*(1-v)+.35); legs(B,t*2.4 if v<.98 else None); B.head.rotation_euler=(-.12*v,0,.3*v); B.face.set((.6*v,.35*v),1,.6*v,.7*v); B.mouth.set(.35*v,0); shot(lerp((.22,-8.3,1.3),(.22,-7.6,1.4),u),(.25,.3,1.72),50); H.tongue.hide_render=True
    elif t<T[2]-.06:                  # awkward
        c=T[1]+.72; u=smo(t,T[1],T[2]); H.root.location=HP; H.root.rotation_euler=(0,0,-.18); w=smo(t,c,c+.14); H.set((-.75*(1-w)+.8*w,-.35+.75*w),.6*bl(t),-.05+.3*w,.2+.2*w,0,0,.03*w); B.root.location=BP+Vector((.1,0,0)); B.root.rotation_euler=(0,0,.75); B.head.rotation_euler=(-.2,0,0); B.face.set((.3,.45),.95*bl(t,.9),.3,.5); H.arm(1,(1.22,-.55,.92)); CASE.location=HP+Vector((1.27,-.80,0)); shot(lerp((-.25,-6.6,1.3),(-.20,-6.1,1.35),u),(.12,.1,1.62),47); H.tongue.hide_render=True
    elif t<T[3]-.05: k=talk(2,t); boyCU(t,(.45,.35),1,.6,.8,k,0,.03*sin(t*22),z=.35,wide=1.1)
    elif t<T[4]-.10: k=talk(3,t); houseCU(t,(.75,.2),.45,-.35,0,k*.8,z=.2)
    elif t<T[5]-.05: k=talk(4,t); boyCU(t,(.45,.3),1,.9,.7,k,-.2,-.05,z=.25,wide=1.1); B.arm(0,(-.5,-.3,.78)); B.arm(1,(.5,-.3,.78))
    elif t<T[6]-.10: k=talk(5,t); w=smo(t,T[5]-.05,T[5]+.25); houseCU(t,(.5,.8*w),.5,.5,.5,k*.75,0,.10*w,z=.1); H.arm(0,(-.55,-1.15,1.75),(-1.45,-.6,1.2)) if 0 else None
    elif t<T[7]-.08:                  # what did it pack
        w=smo(t,T[6]-.1,T[6]+.35); CO.location=(-.1,-.9,0); lid.rotation_euler=(1.45*(1-w)-.30*w-.05*sin((t-T[6])*14)*math.exp(-max(0,t-T[6]-.3)*5)*(t>T[6]+.3),0,0); H.root.location=(.0,.95,0); H.set((0,-.8),.7,.3,.2); u=smo(t,T[6],T[7]); shot(lerp((.55,-3.9,1.9),(.35,-3.4,1.7),u),(-.1,-.75,.58),47,ap=8); H.tongue.hide_render=True
    elif t<T[8]-.06: k=talk(7,t); boyCU(t,(.45,.35),.85,.8,.4,k*.8,-.1,.12); B.arm(1,(.10,-.36,.72)); B.arm(0,(-.10,-.36,.70))
    elif t<T[9]-.05:                  # slam
        k=talk(8,t); q=t-T[8]; a=math.exp(-max(0,q)*3.5); houseCU(t,(-.6,-.35),.95,-1,-.1,k,.05*sin(q*26)*a,.03*sin(q*31)*a,z=.9,th=1.55); H.body.location.z+=.08*abs(sin(q*13))*a; H.arm(0,(-1.15,-1.0,1.45),(-1.45,-.35,.95),(0,0,0))
    elif t<T[10]-.06: k=talk(9,t); boyCU(t,(.45,.35),.95,.9,.6,k*.9,.1,-.06,z=.2); B.arm(0,(-.34,-.36,.92)); B.arm(1,(.34,-.36,.92))
    elif t<T[11]-.05:                 # imitation
        k=talk(10,t); w=smo(t,T[10]+1.45,T[10]+1.75); q=max(0,t-T[10]-1.7); houseCU(t,(-.55,-.3) if w<.5 else (0,.3),.55+.35*w,-.4+.9*w,.7*w,k,-.03*w+.02*sin(q*16)*w,.07*sin(q*9)*w,d=7.2,h=1.3,th=1.65,fov=46); H.arm(0,lerp((-1.24,-.4,.8),(-1.42,-.35,2.15),w)); H.arm(1,lerp((1.24,-.22,.7),(1.42,-.35,2.15),w)); CASE.location=HP+Vector((1.4,-.7,0))
    elif t<T[12]-.10: k=talk(11,t); boyCU(t,(.45,.3),.62,-.3,.3,k*.8,0,.16)
    elif t<T[13]-.08: k=talk(12,t); u=smo(t,T[12]-.1,T[13]); houseCU(t,(-.35,-.30),.50,-.15,0,k*.7,0,0,z=.5+.8*u,th=1.60,h=1.2)
    elif t<T[14]-.42:                 # bus comes
        u=smo(t,T[13]-.1,T[13]+1.25); x=17*(1-u)+4.6; BUS.location=(x,-3.3,.04*abs(sin(t*16))*(1-u)); H.root.location=HP+Vector((.1,.2,0)); H.root.rotation_euler=(0,0,.55); H.set((.5,-.1),.8,.2,.4); B.root.location=BP+Vector((.4,.1,0)); B.root.rotation_euler=(0,0,.9); B.face.set((.4,.1),1,.8,.7); B.mouth.set(.3); CASE.location=HP+Vector((.0,-1.35,0)); shot((-7.6,-1.75,1.5),(1.0,-1.12,1.85),46); H.arm(1,(1.35,-.7,1.95)); sundir((.8,.75,-.9))
    elif t<T[15]-.08:                 # driver
        k=talk(14,t); o=smo(t,T[14]-.4,T[14]-.1); BUS.location=(0,-3.6,0); BD[0].rotation_euler.z=1.9*o; BD[1].rotation_euler.z=-1.9*o; DV.root.location=(-.05,-2.42+.22*o,.28); DV.root.rotation_euler=(0,0,pi); sundir((.4,-1,-.9)); DV.face.set((-.2,.35),.52*bl(t,.6),-.15,.25); DV.mouth.set(k*.8,-.2); DV.head.rotation_euler=(-.05,.04*sin(t*5),0); DV.arm(0,(-.36,-.22,.62)); DV.arm(1,(.36,-.22,.62)); shot((.1,1.35-.25*smo(t,T[14],T[15]),1.45),(-.05,-2.2,1.62),40,ap=6)
    elif t<T[16]-.10: k=talk(15,t); houseCU(t,(-.3+.6*smo(t,T[15]+.4,T[15]+.7),-.15),.6,.5,.4,k*.7,-.02*smo(t,E_[15],E_[15]+.2),.05*sin(t*3),d=6.4,th=1.62); H.arm(1,(.95,-.95,1.30),(1.5,-.45,.95)); CASE.location=(0,60,0)
    elif t<T[17]-.12:                 # wait
        k=talk(16,t); q=smo(t,T[16]-.1,T[16]+.15); H.root.location=HP+Vector((.25*q,0,0)); H.root.rotation_euler=(0,0,.75-.75*smo(t,E_[16]-.1,T[17]-.1)); H.step(min(t,T[16]+.25),.15); H.set((-.7,-.4),.75,.5,.4,0,0,.05*(1-q)); B.root.location=HP+Vector((-.78+.25*q,-.80,0)); B.root.rotation_euler=(0,0,.95); B.body.rotation_euler=(.12,0,0); B.head.rotation_euler=(-.25,0,-.55); B.face.set((.35,.5),1,1,.7); B.mouth.set(k,-.4); B.arm(0,(-.20,-.42,.72)); B.arm(1,(.20,-.42,.72)); CASE.location=HP+Vector((1.5,-.8,0)); shot((-.35,-5.0,1.2),(.32,.0,1.45),43); BUS.location=(60,0,0)
    elif t<T[18]-.05: k=talk(17,t); houseCU(t,(.5-.5*smo(t,T[17]+.9,T[17]+1.2),.25-.4*smo(t,T[17]+.9,T[17]+1.2)),.55,.6,.3,k*.7,0,-.02,z=.4,th=1.62)
    elif t<T[19]-.07: k=talk(18,t); boyCU(t,(.45,.35),.8,.2,.4,k*.7,.2,.05)
    elif t<T[20]-.35:                 # the reason
        k=talk(19,t); u=smo(t,T[19],T[20]); houseCU(t,(-.4,-.35),.72,1,.6,k*.65,.012*sin(t*14)*(t>E_[19]),0,z=.7+.5*u,th=1.62)
        for i,m in enumerate((-1,1)): q=max(0,(t-T[19]-.5-.2*i)*.55)%1.0; s_=min(1,q*5); TEAR[i].parent=H.by; TEAR[i].location=(m*.60,H.fy-.225,.93-.55*q*q); TEAR[i].scale=(.05*s_+.001,.03*s_+.001,.08*s_+.001)
    elif t<T[21]-.10:                 # oh
        u=smo(t,T[20]-.35,T[21]); boyCU(t,(.0,-.1-.2*u),1,1,.5,talk(20,t)*.3,-.5,0,yaw=.1,z=.35+.5*u)
    elif t<T[22]-.62:                 # everyone on the bus... on top
        u=(t-T[21]+.1)/(T[22]-.52-T[21]); BUS.location=(2.2-5.8*u,-3.6,.05*abs(sin(t*15))); z=BUS.location.z; H.root.location=BUS.location+Vector((2.9,.45,2.62)); H.root.rotation_euler=(0,.03*sin(t*7),pi); hsit(t*6); H.set((.1,.1),.85,.2,.8,.45,.015*sin(t*15)); H.arm(0,(-1.45,-.2,2.0+.15*sin(t*14))); H.arm(1,(1.45,-.2,2.0-.15*sin(t*14)))
        B.root.location=BUS.location+Vector((.70,.62,2.60)); B.root.rotation_euler=(0,.05*sin(t*8),pi); sit(B,t*7); B.face.set((0,.1),.95,.3,.7); B.mouth.set(.8,.5,1.2); B.arm(0,(-.45,-.1,1.25+.08*sin(t*13))); B.arm(1,(.45,-.1,1.25-.08*sin(t*13))); CASE.location=BUS.location+Vector((5.0,.3,2.95)); sundir((.4,-1,-.9)); shot((BUS.location.x+2.0,4.7,1.6),(BUS.location.x+2.0,-3.6,2.95),55,ap=11)
    elif t<T[23]-.10:                 # beach
        use('beach'); k=talk(22,t); O=Vector((80,0,0)); u=smo(t,T[22]-.6,T[23]); vis(F_HG,1); vis(F_BG,1); H.root.location=O+Vector((.50,.55,-.42)); hsit(t*4); 
        for f in H.feet: f.location.z=.47+.05*sin(t*4+f.location.x*3); 
        for i,m in enumerate((-1,1)): settube(H.legs[i],[(m*.45,-.5,.62),(m*.47,-.85,.60),(m*.48,-1.15,H.feet[i].location.z+.10)]); H.feet[i].location.y=-1.22; H.feet[i].rotation_euler=(-1.0,0,m*.2)
        H.body.location.z=.46; H.set((0,.1),.5,.3,.5,k*.8,.012*sin(t*3),0,-.08); B.root.location=O+Vector((-1.02,-.95,-.30)); sit(B,t*4)
        for m,l,f in zip((-1,1),B.legs,B.feet): settube(l,[(m*.10,0,.40),(m*.13,-.26,.40),(m*.14,-.45,.38)]); f.location=(m*.15,-.50,.42+.03*sin(t*5+m)); f.rotation_euler=(-1.1,0,m*.2)
        B.body.rotation_euler=(-.12,0,0); B.face.set((0,.1),.5,.2,.5); B.mouth.set(0,1); B.arm(1,(.30,-.32,.66)); B.arm(0,(-.42,.12,.45)); H.arm(0,(-1.22,-.85,.98),(-1.45,-.35,.80)); H.arm(1,(1.30,-.1,.62))
        DR[0].location=H.root.location+Vector((-1.20,-1.0,.98)); DR[0].scale=(1.25,)*3; DR[1].location=B.root.location+Vector((.31,-.42,.66)); DR[1].scale=(.8,)*3; sundir((-.35,1,-1.0)); shot(O+lerp((-.1,-7.9,1.45),(-.05,-7.2,1.4),u),O+Vector((.03,.3,1.45)),44,ap=11)
    elif t<T[24]-.32:                 # wait
        use('beach'); O=Vector((80,0,0)); k=talk(23,t); vis(F_H,0); vis(F_BG,1); w=smo(t,T[23]+.22,T[23]+.42); BG.location=(0,-.455+.10*w,.115+.30*w); BG.rotation_euler=(-.55*w,0,0); B.root.location=O+Vector((-.6,-.35,0)); B.body.rotation_euler=(-.05+.08*w,0,0); B.face.set((0,0),.5+.6*w,.9*w,.8*w); B.mouth.set(k*.8,1-1.6*w); sundir((-.35,1,-1.0)); shot(O+Vector((-.55,-3.05+.55*w,1.15)),O+Vector((-.6,-.35,1.05)),38,ap=7)
    else:                             # grandma
        use('plot'); O=Vector((160,0,0)); k=talk(24,t); vis(F_H,0); vis(F_B,0); u=smo(t,T[24]-.3,D); G.root.location=O+Vector((0,-.02,.30)); q=t>T[24]-.05; G.face.set((-.6 if t<T[24]-.05 else 0,.15 if t<T[24]-.05 else 0),.62*bl(t,.2),.1,.3); G.mouth.set(k*.8,-.1); G.head.rotation_euler=(0,.04*sin(t*3),0); G.arm(0,(-.36,-.30,.46)); G.arm(1,(.22,-.40,.62)); DR[0].location=(0,60,0); q=(t*1.1)%1; DROP.location=(1.35,1.2,.62-.55*q*q); G.feet[0].location=(-.115,-.50,.02); G.feet[1].location=(.115,-.50,.02); CUP.location=G.root.location+Vector((.22,-.47,.62)); sundir((.35,1,-.55)); shot(O+lerp((.35,-6.0,1.65),(.15,-5.1,1.5),u),O+Vector((.0,.1,1.22)),38,ap=10)
    if t<T[24]-.32: CUP.location=AW
    if t<T[23]-.1 or t>=T[24]-.32: BG.location=(0,-.455,.115); BG.rotation_euler=(0,0,0)
CUP=empty(None,AW); cyl(CUP,(0,0,.05),.065,.10,mat('FFF6E2',.3,.5)); cyl(CUP,(0,0,-.005),.11,.015,mat('FF9AB0',.3,.5),bev=.005)
if __name__=='__main__':
    SC.view_settings.exposure=.0
    def cfg(w,h,s): setup(w=w,h=h,spp=s); SC.cycles.use_adaptive_sampling=False; SC.view_settings.exposure=.30; BGN.inputs[1].default_value=.95
    if sys.argv[1]=='p':
        cfg(270,480,4)
        for x in sys.argv[2:]: frame(float(x)); render(f'/tmp/w/f/p{float(x):05.2f}.png')
    else:
        cfg(648,1152,int(sys.argv[2])); os.makedirs('/tmp/w/fr',exist_ok=True); N=round(D*FPS)
        rng=range(N) if len(sys.argv)<4 else [int(x) for x in sys.argv[3].split(',')]
        for n in rng:
            p=f'/tmp/w/fr/{n:04d}.png'
            if os.path.exists(p): continue
            SC.cycles.seed=n; frame(n/FPS+1e-4); render(p)
        open('/tmp/w/done','w').write('ok')
