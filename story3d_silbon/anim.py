import json,os,sys
from zw import *
TL=json.load(open('tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E_=[o['t']+o['d'] for o in L]; FPS=15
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
def reset():
    MN.location=(0,0,0)
    for H in(B,G): H.root.location=AW; H.root.rotation_euler=(0,0,0); H.body.rotation_euler=(0,0,0); H.head.rotation_euler=(0,0,0); H.arm(0); H.arm(1); H.mouth.set(0,0); H.face.set()
    S.root.location=AW; S.root.rotation_euler=(0,0,0); S.hip.rotation_euler=(0,0,0); S.stand(); S.arm(0); S.arm(1); S.face(); S.hat.rotation_euler=(.10,0,0); S.sack.location=AW; S.sack.rotation_euler=(0,0,0); CAN.location=AW
    for l in(L_lamp,L_face,L_cool,L_can,L_hf,L_ghost): l.data.energy=0
    sundir((-.25,-1,-.55)); sun.energy=1.6; BGN.inputs[1].default_value=.55; cam.clip_start=.05
def room(k=1,w=1): show('room','field'); L_lamp.data.energy=16*k; L_face.data.energy=34*w; L_cool.data.energy=22
def boy(t,rz=0,look=(0,0),op=1,brow=.8,up=.6,mouth=0,smile=-.4,tilt=0,pit=0,yaw=0,x=0,y=.45):   # sitting up in bed
    B.root.location=(x,y,.34); B.root.rotation_euler=(0,0,rz); B.face.set(look,op,brow,up); B.mouth.set(mouth,smile); B.head.rotation_euler=(pit,tilt,yaw); B.body.scale=(1,1,1+.01*sin(t*3)); B.arm(0,(-.20,-.34,.48+.005*sin(t*28))); B.arm(1,(.20,-.34,.48+.005*sin(t*28)))
    for m,l,f in zip((-1,1),B.legs,B.feet): settube(l,[(m*.10,0,.36),(m*.11,-.2,.2),(m*.11,-.4,.1)]); f.location=(m*.11,-.5,.05)
def sackon(ph=0,sw=0):      # over the right shoulder
    bpy.context.view_layer.update(); M=S.hip.matrix_world; S.sack.location=M@Vector((.20,.34,.72)); S.sack.rotation_euler=(-.1+sw*.5,.25*sw,S.root.rotation_euler[2]); S.arm(1,(.22,-.06,.86),(.40,-.25,.55))
def tall(x,y,rz=0,**k): S.root.location=(x,y,0); S.root.rotation_euler=(0,0,rz); S.face(**k)
def gran(t,i=None,look=(0,0),op=1,brow=.5,up=.5,smile=-.5,z=0,yaw=0,tilt=0,cand=1,d=2.9):
    show('hall'); o=Vector((HX,.1,0)); G.root.location=o; G.face.set(look,op,brow,up); G.mouth.set(talk(i,t) if i is not None else 0,smile); G.head.rotation_euler=(0,tilt,yaw); h=Vector((.30,-.42,.62)); G.arm(1,h-Vector((0,0,.02)),(.42,-.10,.50)); CAN.location=o+h*G.k+Vector((.0,-.07,.10)); fl=1+.10*sin(t*17)+.07*sin(t*29); FLM.scale=(1,1,fl); L_can.location=CAN.location+Vector((0,-.10,.34)); L_can.data.energy=11*fl; L_hf.data.energy=14; sun.energy=0; BGN.inputs[1].default_value=.18; shot(o+Vector((.10,-d+z,1.12)),o+Vector((.04,0,1.00)),40,ap=5)
def frame(t):
    reset()
    if t<T[1]-.10:                    # boy in bed, and that thing out there
        u=smo(t,-.8,T[1]+.4); room(1); MN.location=(6.5,0,1.5); boy(t,0,(-.25+.75*smo(t,1.5,1.8),.1),1*blk(t,1.4),.9,.7,x=-.36); tall(1.06,8.0,0,eyes=1.5); S.hip.rotation_euler=(0,.05*sin(t*1.2),0); S.face(tilt=.16*sin(t*1.6),eyes=1.4,o=1); sackon(); shot(lerp((-.10,-3.9,1.55),(-.05,-3.45,1.55),u),(.05,1.0,1.56),42,ap=14)
    elif t<T[2]-.12:                  # like he's right there
        u=smo(t,T[1]-.2,T[2]); room(1,.9); boy(t,0,(.9*smo(t,T[1]+.55,T[1]+.8)-.0,0),1*blk(t,T[1]+.5),1,.9,.18,-.5,yaw=.0); S.root.location=AW; shot(lerp((.05,-2.05,1.50),(.04,-1.75,1.50),u),(0,.45,1.42),40,ap=4)
    elif t<T[2]+1.0:                  # you look, from outside the glass
        u=smo(t,T[2]-.1,T[2]+1.1); show('room'); L_lamp.data.energy=16; L_face.data.energy=10; sun.energy=2.4; sundir((.15,-1,-.35)); w=smo(t,T[2]+.02,T[2]+.4); B.root.location=(.49,1.22,.62-.5*(1-w)); B.root.rotation_euler=(0,0,pi); B.face.set((-.7+1.4*smo(t,T[2]+.45,T[2]+.85),0),1,.8,.8); B.mouth.set(.0,-.5); B.arm(0,(-.28,-.36,.72)); B.arm(1,(.28,-.36,.72)); L_ghost.location=(.5,3.6,2.2); L_ghost.rotation_euler=(Vector((0,1.2,1.6))-Vector((.5,3.6,2.2))).to_track_quat('-Z','Y').to_euler(); L_ghost.data.energy=22; shot(lerp((.5,4.7,1.90),(.45,4.2,1.86),u),(.36,1.6,1.86),40,ap=6)
    elif t<T[3]-.10:                  # grass, and one tall tree
        u=smo(t,T[2]+.9,T[3]+.2); show('field'); tall(.35,15,pi,eyes=0); S.root.rotation_euler=(0,0,0); S.arm(0,(-.98,.0,1.42),(-.55,.0,.86)); S.arm(1,(.92,.0,1.58),(.56,.0,.90)); S.face(eyes=0,pit=.35); shot(lerp((-.3,1.9,1.9),(-.15,3.2,1.9),u),(.5,20,3.0),40,ap=16)
    elif t<T[4]-.12:                  # that is not a tree
        u=smo(t,T[3]-.1,T[4]-.2); w=smo(t,E_[3]+.05,E_[3]+.22); v=smo(t,E_[3]+.25,E_[3]+.75); show('field'); tall(.35,15,0); S.arm(0,lerp((-.98,0,1.42),(-.27,-.05,-.62),v),lerp((-.55,0,.86),(-.32,.05,.1),v)); S.arm(1,lerp((.92,0,1.58),(.27,-.05,-.62),v),lerp((.56,0,.90),(.32,.05,.1),v)); S.face(eyes=1.25*w,pit=.35*(1-w),tilt=.38*v,o=.6); L_ghost.location=(-.6,11.5,2.6); L_ghost.rotation_euler=(Vector((.35,15,2.9))-Vector((-.6,11.5,2.6))).to_track_quat('-Z','Y').to_euler(); L_ghost.data.energy=13*w; shot(lerp((.1,8.6,2.6),(.3,11.9,3.15),u),(.35,15,3.12),38,ap=9)
    elif t<T[5]-.10: gran(t,None,(.8-.8*smo(t,T[4]+.5,T[4]+.8),0),1*blk(t,T[4]+.62),.9,.7,-.6,z=.25*smo(t,T[4],T[5]))
    elif t<T[6]-.12: gran(t,5,(0,.02),.95,.3,.5,-.3,z=.55+.45*smo(t,T[5],T[6]),tilt=.03)
    elif t<T[6]+1.55:                 # walking across the moon
        u=(t-T[6]+.12)/1.67; show('field'); x=-.9+2.3*u; S.root.location=(x,17,0); S.root.rotation_euler=(0,0,pi/2-.25); S.stand(t*.95,.46); S.hip.rotation_euler=(.16,0,0); S.hip.location.z+=.04*abs(sin(t*6)); S.face(eyes=1.4,pit=-.05,o=1); S.arm(0,(-.24,-.10-.25*sin(t*6),-.58)); sackon(0,.25*sin(t*6)); sun.energy=2.4; shot((-.2,7.4,.75),(.35,17,2.35),40,ap=12)
    elif t<T[7]-.10:                  # the sack rattles
        show('field'); u=smo(t,T[6]+1.5,T[7]); o=Vector((0,14,0)); S.root.location=o; S.root.rotation_euler=(0,0,pi*.86); S.stand(t*.95,.3); q=max(0,sin((t-E_[6]+1.0)*9)); S.face(eyes=1); sackon(0,.35*sin(t*9)); S.sack.location.x+=.02*sin(t*47); S.sack.rotation_euler.y+=.07*sin(t*52); L_ghost.location=(1.6,11.2,3.2); L_ghost.rotation_euler=(S.sack.location-Vector((1.6,11.2,3.2))).to_track_quat('-Z','Y').to_euler(); L_ghost.data.energy=17; c=S.sack.location.copy(); c.x=o.x-.02; shot(Vector((c.x-.10,10.6+.3*u,2.75)),Vector((c.x-.02,14,2.72)),38,ap=6)
    elif t<T[8]-.08: room(1,.9); boy(t,0,(.35,.1),1,1,.8,talk(7,t),-.3,yaw=.05); shot((.05,-1.85+.2*smo(t,T[7],T[8]),1.48),(0,.45,1.40),40,ap=4)
    elif t<T[9]-.15: gran(t,8,(0,0),.72,.0,.1,-.2,z=.95+.35*smo(t,T[8],T[9]))
    elif t<T[10]-.10:                 # quieter, and much nearer
        u=smo(t,T[9]-.2,T[10]); show('ext','field'); [setattr(o,'hide_render',True) for o in SETS['field']]; sundir((-.25,-1,-.42)); sun.energy=1.9; S.root.location=(-.42,-15.7-.9*u,0); S.root.rotation_euler=(0,0,0); S.stand(t*.45 if t<T[9]+1.6 else (T[9]+1.6)*.45,.22); S.face(eyes=0); S.arm(0,(-.25,-.03,-.62)); sackon(0,.06*sin(t*4)); S.root.rotation_euler=(0,0,0); HEAD.location.x=.25+.05*sin(t*1.7); shot(lerp((.25,-8.6,1.2),(.2,-9.3,1.2),u),(.0,-17,1.95),46,ap=10)
    elif t<T[11]-.06: room(1,1); boy(t,0,(.3,.1),.95*blk(t,T[10]+.1),-.2,.7,talk(10,t),1); shot((.05,-1.9+.2*smo(t,T[10],T[11]),1.48),(0,.45,1.40),40,ap=4)
    elif t<T[12]-.10: gran(t,11,(0,0),1,.9,.6,-.7,z=1.15,yaw=.12*sin((t-T[11])*12))
    elif t<T[13]-.15:                 # close = far
        u=smo(t,T[12]-.1,T[13]); show('field'); S.root.location=(.9,46,0); S.face(eyes=0,o=1); S.stand((t*.5),.3); sackon(); sun.energy=2.0; shot(lerp((.2,2.6,1.7),(.25,3.6,1.7),u),(.9,46,5.0),36,ap=16)
    elif t<T[14]-.35:                 # his smile fades
        u=smo(t,T[13]-.1,T[14]-.3); room(1-.55*smo(t,E_[13]-.1,E_[13]+.3),1-.45*u); w=smo(t,T[13]+.7,T[13]+1.2); boy(t,0,(.3*(1-w),.1),.95,1*w-.1,.6+.4*w,.0,1-1.9*w); shot(lerp((.05,-2.0,1.48),(.03,-1.45,1.46),u),(0,.45,1.40),40,ap=4)
    else:                             # the window is empty. look up.
        u=smo(t,T[14]-.4,D); c=E_[14]+.25; w=smo(t,c,c+1.35); q=smo(t,c+1.55,c+1.75); room(.55,.62); L_cool.data.energy=12; MN.location=(6.5,0,1.5); boy(t,0,(-.5*smo(t,T[14]+.5,T[14]+.9)+.5*smo(t,T[14]+1.1,T[14]+1.5),.75*smo(t,c+.9,c+1.3)),1*blk(t,T[14]+.45),1,1,.28*smo(t,c+1.0,c+1.5),-.8,pit=-.14*smo(t,c+.95,c+1.4),tilt=.01*sin(t*40),x=-.36)
        S.root.location=(.20,1.20,-3.35+2.32*w); S.hip.rotation_euler=(.06+.20*smo(t,c+.9,c+2.3),0,-.12); S.hat.rotation_euler=(.10-.32*w,0,0); S.face(eyes=1.5,pit=.02-.22*smo(t,c+.9,c+2.3),tilt=-.20*q,look=(-.3,-.8),o=.2+.8*q); S.arm(0,lerp((-.40,-.10,.10),(-.34,-.50,.02),q),(-.50,-.05,.45)); S.arm(1,(.40,-.15,.0),(.46,.05,.42)); L_ghost.location=(.45,.45,1.95); L_ghost.rotation_euler=(Vector((.20,1.1,2.1))-Vector((.45,.45,1.95))).to_track_quat('-Z','Y').to_euler(); L_ghost.data.energy=1.5*w; shot(lerp((-.10,-3.9,1.55),(-.02,-3.1,1.58),u),(.05,1.0,1.58),42,ap=12)
if __name__=='__main__':
    def cfg(w,h,s): setup(w=w,h=h,spp=s); SC.cycles.use_adaptive_sampling=False; SC.view_settings.exposure=.65; cam.clip_end=300
    if sys.argv[1]=='p':
        cfg(270,480,5)
        for x in sys.argv[2:]: frame(float(x)); render(f'/tmp/w/f/p{float(x):05.2f}.png')
    else:
        cfg(576,1024,int(sys.argv[2])); N=round(D*FPS)
        for n in range(N):
            p=f'/tmp/w/fr/{n:04d}.png'
            if os.path.exists(p): continue
            SC.cycles.seed=n; frame(n/FPS+1e-4); render(p)
        open('/tmp/w/done','w').write('ok')
