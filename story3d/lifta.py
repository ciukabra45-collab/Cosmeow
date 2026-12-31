from lift import *
def bl(t,c): u=abs(t-c)/.15; return 1 if u>=1 else u*u*(3-2*u)
def talk(i,t):
    o=L[i]; k=(t-o['t'])*30; e=o['env']
    if k<0 or k>=len(e)-1: return 0
    def at(k): j=max(0,min(len(e)-1,int(k))); return e[j]
    return min(1,sum(at(k+d)*w for d,w in((-2,.15),(-1,.2),(0,.3),(1,.2),(2,.15)))/max(e)*1.35)
def show(par,on):
    par.hide_render=not on
    for o in par.children_recursive: o.hide_render=not on
def reset():
    show(CAR,True); halls(0); door(0); [setattr(o.root,'location',(0,30,0)) for o in(G,MU)]; SH_.location=(0,30,0); show(SH_,True); FIN.location=(0,0,-9); PH.location=(0,0,-9); PH.rotation_euler=(0,0,0); L_ph.data.energy=0; L_ph.location=(0,0,-9)
    [setattr(o,'visible_camera',True) for o in SH_.children_recursive]; [setattr(o,'hide_render',True) for o in BT[11] if not isinstance(o,bpy.types.NodeSocket) and hasattr(o,'hide_render')]
    BT[10][1].inputs['Emission Strength'].default_value=6; BT[10][0].location.y=-.05; BT[10][2].location.y=-.072; DISP.data.body='1'; lig(1); L_key.data.energy=0; L_sh.data.energy=0; L_red.data.energy=2.2; L_rim.data.energy=7; BGN.inputs[1].default_value=.35; G.head.scale=(1,1,1); G.root.scale=(1,1,1); GRM.set(0); stand()
def stand():
    for m,l,f in zip((-1,1),G.legs,G.feet): f.location=(m*.115,-.06,.055)
def lig(k,c='E8FFD8'): L_top.data.energy=80*k+.01; L_top.data.color=hexc(c)[:3]; lp.inputs['Emission Strength'].default_value=3.2*k+.03; lp.inputs['Emission Color'].default_value=hexc(c)
def girl(t,x=0,y=.15,rz=0,look=(0,0),op=.62,brow=0,up=0,smile=0,m=0,yaw=0,pit=0,tilt=0):
    G.root.location=(x,y,0); G.root.rotation_euler=(0,0,rz); b=t*1.8; G.body.scale=(1+.005*sin(b),1+.008*sin(b),1); G.head.location=(0,0,1.02+.004*sin(b)); G.head.rotation_euler=(pit,tilt,yaw); G.face.set(look,op,brow,up); G.mouth.set(m,smile); G.arm(0); G.arm(1)
def panelcam(u,z=.0,d=1.0): shot(lerp((-.18,-.40,1.34+z),(-.02,-.34,1.36+z),u),(.88,-.18,1.36+z),38*d,ap=6)
def frame(t):
    for g in MU.face.gl: g.hide_render=True
    reset()
    if t<T[1]-.08:                       # squinting at the panel, red glow
        u=smo(t,-1.2,T[1]+.6); show(FRT,False); [show(e,False) for e in DR]; lig(.45); L_red.data.energy=7; L_key.data.energy=6; girl(t,.24,.16,.42,(.95,.05),.58*bl(t,1.45),-.25,.1,-.1,pit=.02); shot(lerp((-.82,-1.80,1.30),(-.70,-1.62,1.32),u),(.57,.10,1.20),54,ap=8)
    elif t<T[2]-.10: u=smo(t,T[1]-.7,T[2]+.4); lig(.5); L_red.data.energy=3.5; BT[10][1].inputs['Emission Strength'].default_value=5+2.0*sin(t*3.2); panelcam(u)
    elif t<T[2]+.85:                     # press
        show(FRT,False); [show(e,False) for e in DR]; L_key.data.energy=8
        lig(.5); g=smo(t,T[2]+.0,T[2]+.42); pr=smo(t,T[2]+.36,T[2]+.50); BT[10][0].location.y=-.05+.016*pr; BT[10][2].location.y=-.072+.016*pr; BT[10][1].inputs['Emission Strength'].default_value=5+6*pr; L_red.data.energy=3+4*pr
        girl(t,.02,-.22,pi/2,(0,0),1); G.root.location=(-.02,-.22,.0); G.body.location=(0,0,0); hx=lerp((.10,-.35,.95),(.0,-.665+.015*(1-pr),1.395),g); G.arm(1,hx,(-1.25*g,0,0),lerp((.26,-.05,.8),(.20,-.28,1.02),g)); G.head.scale=(.001,)*3; shot((-.10,-.95,1.52),(.86,-.17,1.36),36,ap=7)
    elif t<T[3]-1.02:                    # smug, going up
        u=smo(t,T[2]+.5,T[3]-.6); show(FRT,False); [show(e,False) for e in DR]; lig(.9); L_key.data.energy=9; girl(t,0,.15,0,(0,.35*smo(t,T[2]+1.1,T[2]+1.5)),.55*bl(t,T[2]+1.2),.0,.3,.7); shot(lerp((0,-2.15,1.22),(0,-1.90,1.20),u),(0,.15,1.08),42,ap=6); L_rim.data.energy=12
    elif t<T[4]-.78:                     # floor five
        halls(5); DISP.data.body='5'; o=smo(t,T[3]-.85,T[3]-.05)*(1-smo(t,T[4]-1.25,T[4]-.70)); door(o); lig(.7); girl(t,-.42,.10,pi*0,(0,0),1); u=smo(t,T[3]-1.0,T[4]-.5); G.root.location=(-.50,-.42,0); shot(lerp((.12,.80,1.42),(.10,.62,1.40),u),(.0,-2.2,1.18),58,ap=11); L_rim.data.energy=3
        BL=h5.children[0]
    elif t<T[5]-.08:                     # floor seven, the rocking chair
        halls(7); DISP.data.body='7'; o=smo(t,T[4]-.62,T[4]+.12); door(o); lig(.7); girl(t,-.50,-.42,0,(0,0),1); RC.rotation_euler=(.16*sin(t*2.4),0,0); u=smo(t,T[4]-.8,T[5]+.4); shot(lerp((.12,.80,1.40),(.10,.60,1.36),u),(.0,-2.4,1.12),56,ap=11); L_rim.data.energy=3
    elif t<T[6]-.06:                     # her face: why are they open
        u=smo(t,T[5]-.6,T[6]+.4); halls(7); door(1); show(FRT,False); [show(e,False) for e in DR]; [setattr(o,'hide_render',True) for o in h7.children_recursive]; lig(.8); L_key.data.energy=5; L_key.data.color=hexc('8AB0FF')[:3]; girl(t,0,.15,0,(-.5+1.0*smo(t,T[5]+.45,T[5]+1.0),0),.85*bl(t,T[5]+.72),.5,.4,-.3); shot(lerp((0,-1.75,1.22),(0,-1.52,1.20),u),(0,.15,1.12),40,ap=6); L_key.data.color=hexc('8AB0FF')[:3]
    elif t<E_[6]+.42:                    # chair stops, doors close
        halls(7,1-.75*smo(t,T[6]+.2,T[6]+1.1)); DISP.data.body='7'; o=1-smo(t,E_[6]-.15,E_[6]+.40); door(o); lig(.7-.25*smo(t,T[6]+.3,T[6]+1.2)); q=1-smo(t,T[6]-.2,T[6]+.5); RC.rotation_euler=(.16*sin(t*2.4)*q,0,0); u=smo(t,T[6]-.3,E_[6]+.8); shot(lerp((.06,.55,1.30),(.05,.35,1.28),u),(.0,-2.4,1.02),46,ap=11); L_rim.data.energy=3
    elif t<T[8]-.10:                     # TOO MANY PEOPLE
        lig(.55,'FFB0A0'); L_red.data.energy=1; DISP.data.body='FULL'; dp.inputs['Emission Strength'].default_value=6+3*sin((t-T[7])*5); u=smo(t,E_[6]+.2,T[8]+.3); LPAN.hide_render=True; shot(lerp((.10,.62,1.72),(.04,.36,1.82),u),(0,-.86,2.20),44,ap=7); L_key.data.energy=0
    elif t<T[9]-.10:                     # you're alone: high, small
        u=smo(t,T[8]-.4,T[9]+.4); [setattr(o,'hide_render',True) for o in[CE,LPAN]]; lig(.8,'FFC8B0'); L_red.data.energy=1; girl(t,0,.15,0,(-.6+1.2*smo(t,T[8]+.2,T[8]+.7),.5),1,.6,.4,-.4,pit=-.62); shot(lerp((.05,-1.0,3.25),(.02,-.85,2.95),u),(0,.10,.75),50,ap=12)
    elif t<T[12]-.12:                    # count the shadows
        u=smo(t,T[9]-.5,T[12]+.5); show(FRT,False); [show(e,False) for e in DR]; lig(.05,'FFC8B0'); L_red.data.energy=0; L_rim.data.energy=0; L_sh.data.energy=170; BGN.inputs[1].default_value=.16; w2=smo(t,T[11]-.55,T[11]+.35); girl(t,.33,-.02,-.25,(-.55*smo(t,T[9]+.3,T[9]+.8)-.25*w2,0),1.0 if t<T[11] else .98,.4+.5*w2,.3+.3*w2,-.3)
        SH_.location=lerp((-2.3,.05,-.1),(-.40,.05,-.1),w2); [setattr(o,'visible_camera',False) for o in SH_.children_recursive]; [setattr(o,'hide_render',True) for o in SE]; shot(lerp((-.05,-2.35,1.34),(-.08,-2.15,1.34),u),(-.06,.5,1.28),49,ap=11); WL.hide_render=True; [setattr(o,'hide_render',True) for o in WL.children_recursive]
    elif t<T[13]-.12:                    # do not turn around
        u=smo(t,T[12]-.5,T[13]+.3); show(FRT,False); [show(e,False) for e in DR]; lig(.35,'C8E0FF'); L_red.data.energy=.5; L_key.data.energy=4.5; girl(t,-.12,-.10,0,(0,0),1,1,.6,-.6); SH_.location=(.22,.56,-.05); SHH.rotation_euler=(.12,.10,0); q=smo(t,T[12]+.45,T[12]+.85); [setattr(e,'scale',(.030,.012,.034*q+.0005)) for e in SE]; shot(lerp((.10,-1.95,1.30),(.06,-1.68,1.33),u),(-.02,.1,1.27),45,ap=2.4,f=1.62)
    elif t<T[14]-.10:                    # the phone
        show(FRT,False); [show(e,False) for e in DR]; L_key.data.energy=3; u=smo(t,T[13]-.5,T[14]+.3); lig(.4,'C8E0FF'); PH.location=(0,-.30,1.02+.0*sin(t)); PH.rotation_euler=(-.25,.0,.0); L_ph.location=(0,-.52,1.05); L_ph.data.energy=1.2; girl(t,.0,.12,pi,(0,0),1); G.root.location=(.0,.20,0); G.root.rotation_euler=(0,0,0); G.head.scale=(.001,)*3; PH.rotation_euler=(.35,0,pi); PH.location=(0,-.18,1.0); L_ph.location=(0,.05,1.25); pp_.inputs['Emission Strength'].default_value=1.5+.4*sin(t*4)
        G.arm(1,(.05,-.31,.80),(-.6,0,0),(.27,-.05,.62)); PH.rotation_euler=(-.35,0,0); PH.location=(0,-.16,1.02); L_ph.location=(0,-.40,1.10); shot(lerp((.10,-1.12,1.18),(.06,-.95,1.14),u),(.0,-.16,1.02),32,ap=5)
    elif t<T[15]-.72:                    # mum's voice, and it is right behind
        u=smo(t,T[14]-.4,T[15]-.2); show(FRT,False); [show(e,False) for e in DR]; lig(.35,'C8E0FF'); L_key.data.energy=5; L_red.data.energy=.5; b=smo(t,T[14]+.7,T[14]+1.4); girl(t,-.10,-.10,0,(.0+.55*b,0),1,.8,.6,-.4,.10*b,yaw=-.05); G.arm(0,(-.44,-.10,.98),(-1.9,0,0),(-.50,-.05,.70)); PH.location=(-.10-.47,-.16,1.06); PH.rotation_euler=(0,.12,-1.35); L_ph.location=(-.66,-.35,1.1); L_ph.data.energy=.5
        SH_.location=lerp((.26,.52,-.05),(.20,.34,-.10),b); SHH.rotation_euler=(.15,.10+.30*b,0); [setattr(e,'scale',(.030,.012,.034)) for e in SE]; shot(lerp((.04,-1.90,1.28),(.03,-1.70,1.30),u),(-.04,.1,1.25),47,ap=3.4,f=1.75)
    elif t<T[16]-.10:                    # ten
        halls(10); DISP.data.body='10'; o=smo(t,T[15]-.55,T[15]+.45); door(o); lig(.35,'FFB0A0'); MU.root.location=(0,-5.2,0); MU.root.rotation_euler=(0,0,pi); MU.face.set((0,0),1,.2,.2); MU.arm(0); MU.arm(1); u=smo(t,T[15]-.7,T[16]+.3); girl(t,-.50,-.42,0,(0,0),1); shot(lerp((.10,.78,1.38),(.08,.55,1.36),u),(.0,-3.0,1.22),52,ap=14); L_rim.data.energy=2; [setattr(d,'hide_render',True) for d in DOTS]; MU.face.set((0,0),1)
    elif t<E_[16]+.42:                   # it's your mum: closer
        halls(10); show(CAR,False); g=smo(t,T[16]+.35,T[16]+1.05); MU.root.location=(0,-3.75,0); MU.root.rotation_euler=(0,0,pi); u=smo(t,T[16]-.3,E_[16]+.7); GRM.set(.25+.75*g); MU.head.rotation_euler=(0,.30*g,0); MU.face.set((0,0),1,-.2,.2); MU.arm(0); MU.arm(1); shot(lerp((0,-1.02,1.60),(0,-1.30,1.60),u),(0,-3.75,1.45),46,ap=9)
    elif t<T[18]-.42:                    # going up?
        halls(10); show(CAR,False); k=talk(17,t); u=smo(t,E_[16]+.2,T[18]); MU.root.location=(0,-2.95,0); MU.root.rotation_euler=(0,0,pi); MU.head.rotation_euler=(.06,.30-.22*u,0); MU.face.set((0,0),1,-.45,0); GRM.set(1-.35*k); MU.arm(0,(-.42,-.62,.92),(-.9,0,0),(-.44,-.2,.72)); MU.arm(1); shot(lerp((0,-.50,1.58),(0,-.78,1.58),u),(0,-2.95,1.45),48,ap=9); L_ph.location=(0,-1.7,1.0); L_ph.data.color=hexc('FF6A40')[:3]; L_ph.data.energy=3
    else:                                # eleven
        lig(.4,'FFB0A0'); on=smo(t,T[18]-.1,T[18]+.35); [setattr(o,'hide_render',False) for o in BT[11] if hasattr(o,'hide_render')]; BT[10][1].inputs['Emission Strength'].default_value=.5; BT[11][1].inputs['Emission Strength'].default_value=.3+7*on; L_red.location.z=1.62; L_red.data.energy=.5+4.5*on; u=smo(t,T[18]-.6,D); panelcam(u,.17,.98); g=smo(t,T[18]+.75,E_[18]-.05); show(FRT,False); [show(e,False) for e in DR]; FIN.rotation_euler=(.10,0,-.62); FIN.location=lerp((.30,-1.05,1.50),(.80,-.225,1.60),g)
    if not(t>=T[18]-.42): L_red.location.z=1.40
    if E_[16]+.42>t or t>=T[18]-.42: L_ph.data.color=hexc('7AB0FF')[:3]
    if not T[5]-.08<=t<T[6]-.06: L_key.data.color=hexc('FFE6C0')[:3]
if __name__=='__main__':
    SC.cycles.seed=7
    if sys.argv[1]=='p':
        setup(w=270,h=480,spp=5); SC.cycles.use_adaptive_sampling=False
        for x in sys.argv[2:]: frame(float(x)); render(f'/tmp/w/f/p{x}.png')
    else:
        setup(w=540,h=960,spp=int(sys.argv[2])); SC.cycles.use_adaptive_sampling=False; os.makedirs('/tmp/w/fe',exist_ok=True); N=round(D*FPS)
        for n in range(N):
            p=f'/tmp/w/fe/{n:04d}.png'
            if not os.path.exists(p):
                frame(n/FPS+1e-4)
                for g in MU.face.gl: g.hide_render=True
                render(p)
        open('/tmp/w/done3','w').write('ok')
