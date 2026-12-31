from room import *
X0=-.34
def split_view(on):
    for o in HIDE: o.hide_render=on
def reset():
    eyes(HO,False); eyes(HB,False); split_view(False); FOG.location=(0,0,-9); [setattr(o,'hide_render',True) for o in LET]; BACK.hide_render=False
    for o in ROOM.children_recursive:
        o.hide_render=False
def first(t,t0,wb,wo,scared):      # the opening picture; the last shot is the same picture
    lights(1,9); B_=t-t0; pose(HB,X0,-.80,pi,(0,0),1,.2,.2,br=t*1.6); wave(HB,0,t,*wb); pose(HO,X0,.80,0,(0,-.03),1,.75,.45,-.45,br=t*1.6+1); wave(HO,1,t,*wo)
def cam1(u): shot(lerp((2.42,-3.02,1.45),(2.22,-2.80,1.40),u),(-.26,-.25,1.06),51,ap=11)
def frame(t):
    reset(); br=t*1.7
    if t<T[1]-.1: first(t,0,(.10,2.4),(1.10,3.4),1); cam1(smo(t,-1.5,T[1]+1.2)*.5)
    elif t<T[2]-.12:                                 # his face behind the glass
        u=smo(t,T[1]-.6,T[2]+.5); lights(1,12); pose(HB,0,30,0); pose(HO,X0,.80,0,(.35-.35*smo(t,T[1]+.75,T[1]+1.35),0),blink(t,T[1]+1.75),.6,.4,-.4,br=br); shot(lerp((X0+.02,-1.55,1.14),(X0,-1.30,1.14),u),(X0,.8,1.10),40,ap=9)
    elif t<T[4]-.15:                                 # side view: you | glass | it
        split_view(True); a=T[2]+.15; lights(1,0); pose(HB,-.10,-.58,pi,(0,0),1,.2,.2,.3,br=br); wave(HB,0,t,a,a+2.1); pose(HO,-.10,.58,0,(0,0),1,.1,.1,-.1,br=br+1); wave(HO,1,t,a+1.15,a+3.2); u=smo(t,T[2]-.8,T[4]+.4); shot(lerp((3.35,0,1.22),(3.10,0,1.20),u),(-.10,0,1.0),49,ap=12)
    elif t<T[5]-.12:                                 # you blink
        u=smo(t,T[4]-.7,T[5]+.5); lights(1,0); L_in.data.energy=9; L_face.location=(-.9,.5,1.5); L_face.data.energy=0; PANE.hide_render=True; [setattr(o,'hide_render',True) for o in BAR+[TB[1]]]; pose(HO,0,30,0); pose(HB,X0,-.80,pi,(0,0),blink(t,T[4]+.42),.5,.45,-.2,br=br); shot(lerp((X0,1.45,1.12),(X0,1.25,1.12),u),(X0,-.8,1.10),40,ap=9)
    elif t<T[6]-.12:                                 # it does not
        u=smo(t,T[5]-.9,T[6]+.4); lights(1,12); pose(HB,0,30,0); pose(HO,X0,.80,0,(0,0),1,-.15,.1,.0,br=br*.5); shot(lerp((X0,-1.12,1.15),(X0,-.82,1.15),u),(X0,.8,1.12),38,ap=9)
    elif t<T[8]-.15:                                 # you step back, it steps closer
        split_view(True); lights(1,0); b=smo(t,T[6]+.1,T[6]+1.15); c=smo(t,T[7]+.15,T[7]+1.35); pose(HB,-.10,-.58-.34*b,pi,(0,0),1,.9*b,.6*b,-.5*b,.15*b,br=br,pit=-.10*b); pose(HO,-.10,.58-.16*c,0,(0,0),1,-.2,0,.4*c,br=br,pit=.10*c); hands_on(HO,smo(t,T[7]+.7,T[7]+1.6),.42) if c>.0 else None; u=smo(t,T[6]-.5,T[8]+.3); shot(lerp((3.35,-.10,1.22),(3.05,-.06,1.20),u),(-.10,-.10,1.0),51,ap=12)
        for m,f in zip((-1,1),HB.feet): f.location.z=.055+.05*max(0,sin(pi*2*b+(0 if m<0 else pi)))*(0<b<1)
    elif t<T[9]-.12:                                 # just the glass?
        u=smo(t,T[8]-.7,T[9]+.4); lights(1,0); L_in.data.energy=9; L_face.location=(-.9,.5,1.5); L_face.data.energy=0; PANE.hide_render=True; [setattr(o,'hide_render',True) for o in BAR+[TB[1]]]; pose(HO,0,30,0); pose(HB,X0,-.98,pi,(.55*smo(t,T[8]+.7,T[8]+1.2),-.05),blink(t,T[8]+.72),1,.6,-.5,br=br*1.3,yaw=.14*smo(t,T[8]+.7,T[8]+1.25)); shot(lerp((X0,1.10,1.12),(X0,.98,1.12),u),(X0,-.98,1.10),42,ap=9)
    elif t<T[10]-.10:                                # click
        q=E_[9]+.12; on=1-smo(t,q,q+.10); lights(on,0); pose(HO,0,30,0); pose(HB,0,30,0); pl=smo(t,q-.35,q-.02)*(1-smo(t,q+.05,q+.3)); BEAD.location.z=.76-.05*pl; settube(CORD,[(1.27,-.70,.93),(1.27,-.70,.84-.03*pl),(1.27,-.70,.77-.05*pl)]); HB.root.location=(.55,-1.0,.0); HB.root.rotation_euler=(0,0,math.radians(108)); HB.body.rotation_euler=(0,0,0)
        HB.arm(1,(.02,-.66,.83-.05*pl),(0,0,0),(.26,-.34,.70)); HB.arm(0); HB.face.set((0,-.3),1,.6,.3); shot((1.35,-2.75,1.12),(1.02,-.75,.98),36,ap=8)
    elif t<T[11]-.25:                                # dark: only the garden, then the curtain of fog
        u=smo(t,T[10]-.5,T[11]+.3); lights(0,0); pose(HO,0,30,0); pose(HB,X0-.05,-1.0,pi,(0,0),1,br=br); shot(lerp((.62,-2.75,1.38),(.42,-2.45,1.34),u),(0,.5,1.22),46,ap=11)
    elif t<T[12]-.2:                                 # he is still there
        u=smo(t,T[11]-.25,T[12]+.3); k=smo(t,T[11]-.25,T[11]+.75); lights(0,1.5+3*k); L_low.data.energy=2.2*k; eyes(HO,True); pose(HB,0,30,0); pose(HO,0,lerp((1.5,0,0),(.62,0,0),k).x,0,(0,0),1,-.5,0,0,0,.35*smo(t,T[11]+.5,T[12]),br=br*.4,tilt=.16*k); shot(lerp((.05,-2.0,1.22),(.02,-1.55,1.17),u),(0,.5,1.13),42,ap=9)
    elif t<T[13]-.35:                                # never a reflection
        u=smo(t,T[12]-.4,T[13]); lights(0,4.2); L_low.data.energy=3.2; eyes(HO,True); pose(HB,0,30,0); pose(HO,0,.55,0,(0,0),1,-.7,0,0,0,.35+.65*smo(t,T[12]+.2,T[12]+1.9),br=br*.4,tilt=.16-.36*smo(t,T[12]+.6,T[12]+2.4)); shot(lerp((.0,-1.02,1.13),(.0,-.72,1.12),u),(0,.5,1.10),40,ap=9)
    elif t<T[15]-.25:                                # MY TURN
        u=smo(t,T[13]-.35,T[15]); f=smo(t,T[13]-.2,T[13]+.8); lights(0,2.6); L_low.data.energy=2.0; eyes(HO,True); pose(HB,0,30,0); FOG.location=(-.0,-.012,1.18); FOG.scale=(.30+.24*f,1,.20+.17*f); FM.inputs[3].default_value=.62*f
        S0=T[13]+.7; sp=(T[14]+.05-S0)/6; j=(t-S0)/sp
        for i,o in enumerate(LET): o.hide_render=j<i+.55
        ji=max(0,min(5.999,j)); i=int(ji); c0=LET[i].location+Vector((LET[i].dimensions.x/2,0,.09)); c1=LET[min(5,i+1)].location+Vector((LET[min(5,i+1)].dimensions.x/2,0,.09)); fq=c0.lerp(c1,smo(ji-i,.6,1)); pose(HO,.0,.60,0,(0,-.1),1,-.6,0,0,0,1,br=br*.4,tilt=-.12); hx=(fq.x+.02,-(.60-.09),fq.z-.02+.02*sin(ji*2*pi)); HO.arm(1,lerp((.34,-.3,.7),hx,smo(t,S0-.6,S0-.05)),(-1.1,0,0),(.42,-.12,.72)); shot(lerp((.0,-1.45,1.20),(.0,-1.18,1.18),u),(0,.1,1.15),42,ap=12)
    elif t<T[16]-.15:                                # the lamp comes back
        q=T[15]+.75; on=smo(t,q,q+.14); lights(on,0); pose(HO,0,30,0); u=smo(t,T[15]-.4,T[16]); pose(HB,.62,-1.18,pi*.86,(0,0),1,-.4,0,0,0,1,br=br*.5,yaw=-.0); HB.root.rotation_euler=(0,0,.35); HB.arm(1,(.44,.02,.86),(0,0,0),(.42,.06,.7)); eyes(HB,True); pose(HB,.55,-1.0,.30,(0,0),1,-.5,0,0,0,1,br=br*.5,tilt=.10); HB.arm(1,(.50,.18,.74),(0,0,0),(.45,.10,.66)); L_warm.data.energy=16*on; L_face.location=(.3,-2.6,1.8); shot(lerp((.55,-3.0,1.25),(.60,-2.75,1.22),u),(.72,-.9,1.06),38,ap=8)
    elif t<T[17]-.2:                                 # you are outside
        u=smo(t,T[16]-.5,T[17]); lights(1,11); pose(HB,0,30,0); pose(HO,X0,.52,0,(.3*sin(t*1.8),0),blink(t,T[16]+.9),1,.9,-.6,.30+.15*sin(t*2.6),br=t*4); hands_on(HO,1,.52); shot(lerp((X0,-1.40,1.13),(X0,-1.15,1.13),u),(X0,.6,1.08),42,ap=9)
    else:
        a=T[17]+.05; lights(1,9); s2=T[18]
        pose(HB,X0,-.80,pi,(0,0),1,.2,.2,br=br); wave(HB,0,t,a,a+2.3); pose(HO,X0,.80,0,(0,-.03),1,.75,.45,-.45,br=br); wave(HO,1,t,a+1.25,a+3.4); cam1(.5*smo(-1.5+0,-1.5,T[1]+1.2)+.0); u=smo(t,T[17]-.2,D); v=(1-u)*.9+smo(0,-1.5,T[1]+1.2)*.5*u; cam1(v)
    L_face.location=L_face.location if T[15]-.25<=t<T[16]-.15 else (-.2,-.5,1.7)
if __name__=='__main__':
    SC.cycles.seed=7
    if sys.argv[1]=='p':
        setup(w=270,h=480,spp=5); SC.cycles.use_adaptive_sampling=False
        for x in sys.argv[2:]: frame(float(x)); render(f'/tmp/w/f/p{x}.png')
    else:
        setup(w=540,h=960,spp=int(sys.argv[2])); SC.cycles.use_adaptive_sampling=False; os.makedirs('/tmp/w/fs',exist_ok=True); N=round(D*FPS)
        for n in range(N):
            p=f'/tmp/w/fs/{n:04d}.png'
            if not os.path.exists(p): frame(n/FPS+1e-4); render(p)
        open('/tmp/w/done2','w').write('ok')
