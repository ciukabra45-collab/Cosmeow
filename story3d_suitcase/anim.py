import json,os,time,sys
from sw import *
TL=json.load(open('tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E_=[o['t']+o['d'] for o in L]; FPS=15
B=make_boy(); A=make_agent(); G=make_gran(); R=make_ribbon_guy(); S=Case('F2B632','D98A1E'); P=Case('F27AB0','D8508F','3E9A9E',True); AW=Vector((0,60,0)); PPL=(B,A,G,R)
TAG=empty(B.head,(.03,-.47,.33),(-.32,.10,0)); box(TAG,(0,0,0),(.50,.02,.17),mat('FF4A3A',.5,.1),.015); text(TAG,'FRAGILE',(0,-.014,0),.115,wht,ext=.003)
SOCK=[sph(None,AW,(.075,.13,.06),mat(q,.8,0)) for q in('FFD23F','4FC8E8')]; PAS=empty(None,AW); box(PAS,(0,0,0),(.30,.03,.40),mat('8A2E4A',.5,.2),.02); box(PAS,(0,-.018,.03),(.13,.01,.13),yel,.02)
def fam(o): return [o]+list(o.children_recursive)
FT,FGS,FGP=fam(TAG),fam(S.gl),fam(P.gl)
def vis(l,on):
    for o in l: o.hide_render=not on
def smo(t,a,b): u=max(0,min(1,(t-a)/(b-a))); return u*u*(3-2*u)
def lerp(a,b,u): return Vector(a)*(1-u)+Vector(b)*u
def bl(t,ph=0): u=(t*.9+ph)%2.6; return 1 if u>.16 else abs(u-.08)/.08
def talk(i,t):
    o=L[i]; k=(t-o['t'])*30
    if k<0 or k>=len(o['env'])-1: return 0
    e=o['env']; j=int(k); m=max(e) or 1; return min(1,(e[j]*(1-k%1)+e[j+1]*(k%1))/m*1.25)
def legs(H,sw=0):
    for i,(m,l,f) in enumerate(zip((-1,1),H.legs,H.feet)): settube(l,[(m*.10,0,.36),(m*.105,-.02,.22),(m*.11,0,.09)]); f.location=(m*.115,-.06,.055); f.rotation_euler=(0,0,m*.1)
def sit(H,b=0):
    for m,l,f in zip((-1,1),H.legs,H.feet): settube(l,[(m*.10,0,.40),(m*.13,-.26,.40),(m*.14,-.45,.38)]); f.location=(m*.15,-.50,.42+.02*sin(b+m)); f.rotation_euler=(-1.1,0,m*.2)
def hang(H,t):
    for m,l,f in zip((-1,1),H.legs,H.feet): w=.12*sin(t*13+m*1.5); settube(l,[(m*.10,0,.36),(m*.11,w*.5,.2),(m*.12,w,.06)]); f.location=(m*.125,w-.06,.02); f.rotation_euler=(w,0,m*.1)
def reset():
    for H in PPL: H.root.location=AW; H.root.rotation_euler=(0,0,0); H.body.rotation_euler=(0,0,0); H.body.scale=(1,1,1); H.head.rotation_euler=(0,0,0); H.arm(0); H.arm(1); H.mouth.set(0,0); H.face.set()
    legs(B); [setattr(f,'hide_render',False) for f in B.feet]
    for C in(S,P): C.root.location=AW; C.root.rotation_euler=(0,0,0); C.step(); C.arm(0); C.arm(1); C.set()
    vis(FT,0); vis(FGS,1); vis(FGP,0); S.gl.location=(0,-.40,.87); S.gl.rotation_euler=(0,0,0); [setattr(o,'location',AW) for o in SOCK+[PAS,SLV]]; sundir((.55,1,-1.0)); sun.energy=3.4
O=Vector((AX,0,0))
def scr(k):
    for i,o in enumerate((S1,S2,S3)): o.hide_render=i!=k
def hall(t,k=0,case=True): 
    use('air'); scr(k); B.root.location=O+Vector((0,.35,.30)); A.root.location=O+Vector((1.80,1.45,.36)); A.root.rotation_euler=(0,0,-.15); A.face.set((-.4,-.1),.55*bl(t,.6),-.05,.1); A.arm(0,(-.30,-.42,.72)); A.arm(1,(.30,-.42,.72))
    if case: S.root.location=O+Vector((-1.18,-.25,0)); S.root.rotation_euler=(0,0,.30); S.arm(1,(.80,-.42,1.02)); PAS.location=S.root.location+Vector((.90,-.18,1.14)); PAS.rotation_euler=(0,.2,.2)
def caseCU(t,look=(0,0),op=.6,brow=0,up=0,mouth=0,smile=0,lean=0,sq=0,z=0,yaw=.18,set_='air'):
    if set_=='air': use('air'); scr(0); o=O+Vector((-.9,-.6,0))
    else: use('belt'); o=Vector((BLX-1.5,-1.35,0))
    S.root.location=o; S.root.rotation_euler=(0,0,yaw); S.set(look,op*bl(t,1.1),brow,up,mouth,smile,sq,lean+.012*sin(t*2.4)); shot(o+Vector((.25,-3.5+z,1.25)),o+Vector((.02,0,1.12)),42,ap=6); return o
def boyCU(t,look=(0,0),op=.9,brow=0,up=0,mouth=0,smile=0,tilt=0,yaw=.0,z=0,wide=1,o=None,d=2.7):
    B.root.location=o; B.root.rotation_euler=(0,0,yaw); B.body.rotation_euler=(.02*sin(t*2.2),0,0); B.head.rotation_euler=(0,tilt,0); B.face.set(look,op*bl(t),brow,up); B.mouth.set(mouth,smile,wide); shot(o+Vector((.12,-d+z,1.15)),o+Vector((0,0,1.04)),38,ap=5)
def frame(t):
    reset()
    if t<1.12:                        # who is checking in whom
        hall(t); u=t/1.12; B.face.set((.0+.3*sin(t*3),.1),1*bl(t,.5),.7,.6); B.mouth.set(.12,-.3); S.set((.4,.1),.7,-.1,.1,0,.5,.012*sin(t*9),.02*sin(t*4)); S.feet[1].rotation_euler=(-max(0,sin(t*11))*.4,0,.12); shot(O+lerp((.05,-7.3,1.45),(.05,-6.6,1.5),u),O+Vector((.08,.3,1.55)),48); A.mouth.set(0,.2)
    elif t<T[1]-.04: o=caseCU(t,(.3,.05),.6,-.1,.1,0,.9,.04*sin(t*6),z=.5*smo(t,1.1,T[1])); S.arm(1,(.62,-.55,1.12+.03*sin(t*8))); PAS.location=o+Vector((.52,-.62,1.24+.03*sin(t*8))); PAS.rotation_euler=(0,.25,.2)
    elif t<T[2]-.04: hall(t); k=talk(1,t); vis(fam(S.root),1); S.root.location=AW; PAS.location=AW; A.face.set((-.45,-.05),.6*bl(t,.6),.1,.3); A.mouth.set(k); A.head.rotation_euler=(0,.05*sin(t*5),.05); shot(O+Vector((1.95,-1.55,1.85)),O+Vector((1.78,1.4,1.72)),38,ap=6)
    elif t<T[3]-.05: caseCU(t,(.35,.1),.6,-.2,0,talk(2,t),.4,0,-.03*sin((t-T[2])*9),z=.7)
    elif t<T[3]+.80: hall(t,0); u=smo(t,T[3],T[3]+.8); B.face.set((0,-.6),1,.7,.5); B.mouth.set(0,-.4); B.head.rotation_euler=(.10,0,0); S.root.location=AW; PAS.location=AW; shot(O+lerp((-.15,-3.9,.75),(-.15,-3.5,.8),u),O+Vector((.12,.3,1.10)),46,ap=8)
    elif t<T[4]-.05: hall(t,1); S.root.location=AW; PAS.location=AW; A.root.location=O+Vector((1.95,1.45,.36)); B.face.set((.7,.0),1,1,.7); B.mouth.set(.35,0); q=.02*sin(t*30)*(t<T[3]+1.0); shot(O+Vector((.98+q,-1.55,1.45)),O+Vector((.98,.25,1.36)),42,ap=6); B.root.location=O+Vector((.38,.42,.30)); B.root.rotation_euler=(0,0,.35)
    elif t<T[5]-.05:                  # shoes
        hall(t,1); PAS.location=AW; A.root.location=AW; u=smo(t,T[4]+.12,T[4]+.75); bz=B.root.location
        for i,m in enumerate((-1,1)):
            v=smo(t,T[4]+.10+.32*i,T[4]+.50+.32*i); B.feet[i].location=(m*.115*(1-v)+(-.22+m*.07)*v,-.06-.80*v,.055+.62*v); B.feet[i].rotation_euler=(-.8*v,0,m*.1); SOCK[i].location=bz+Vector((m*.115,-.06,.055)); w=sin(t*22+m)*(v>.5)*.02; SOCK[i].location.z+=w
        S.root.location=O+Vector((-1.10,-.35,0)); S.root.rotation_euler=(0,0,.5); S.set((.5,-.7),.8,-.2,0,0,.5,0,.10,.10); S.arm(1,(.55+.15*u,-.55,.55+.5*u)); S.arm(0,(-.2,-.62,.60)); shot(O+Vector((-.30,-3.5,.95)),O+Vector((-.38,.1,.72)),40,ap=7)
    elif t<T[6]-.06: hall(t,2); S.root.location=AW; PAS.location=AW; k=talk(5,t); A.face.set((-.2,0),.62,.1,.5); A.mouth.set(k,1); A.arm(0,(-.40,-.45,1.02),(pi,0,0)); shot(O+Vector((1.95,-1.35,1.85)),O+Vector((1.76,1.4,1.72)),38,ap=6)
    elif t<T[7]-.06:                  # fragile
        hall(t,2); S.root.location=AW; PAS.location=AW; A.root.location=AW; c=T[6]+.62; v=smo(t,c-.35,c); w=smo(t,c+.15,c+.5); on=t>=c-.02; q=math.exp(-max(0,t-c)*6)*(t>=c); vis(FT,on); o=O+Vector((0,.35,.30)); boyCU(t,(0,.7 if t<T[6]+.9 else .2),1 if t<c or t>c+.18 else .05,.8,.6,.2*(t<c),-.5,.10*sin((t-c)*22)*q,z=.25*smo(t,c,T[7]),o=o); B.head.rotation_euler.x=.25*q
        S.root.location=o+Vector((-1.32,-.15,-.30)); S.root.rotation_euler=(0,0,0); h=lerp(lerp((.55,-.35,1.0),(1.20,-.55,1.78),v),(.6,-.3,.8),w); S.arm(1,h,(.85,-.2,1.3)); S.set((.6,.2),.6,-.1,0,0,.5)
    elif t<T[8]-.05: use('air'); scr(2); vis(FT,1); k=talk(7,t); boyCU(t,(-.5,.1),1,.4,.7,k,0,.04*sin(t*24),wide=1.2,o=O+Vector((0,.35,.30)),z=.35); B.arm(0,(-.42,-.30,.95+.05*sin(t*20))); B.arm(1,(.42,-.30,.95-.05*sin(t*20)))
    elif t<T[9]-.07: k=talk(8,t); w=smo(t,T[8]+.25,T[8]+.5); caseCU(t,(.45,.1),.55,-.35,0,k*.8,.5,.05*sin(t*7),z=.4); S.arm(1,(.66,-.55,1.15),None,(0,0,.5*sin(t*13)*w))
    elif t<T[10]-.05:                 # on the belt
        use('belt'); vis(FT,1); u=(t-T[9]+.07)/(T[10]-T[9]); X=Vector((BLX,0,0)); x=-1.7+1.55*u; MB.location=(x+.1,0,0); BELT.location.x=x%.34; B.root.location=X+Vector((x,-.02,.27)); B.root.rotation_euler=(0,0,.35); sit(B,t*5); B.face.set((.6,.1),1*bl(t),1,.7); B.mouth.set(.25,-.3); B.arm(0,(-.34,-.12,.44)); B.arm(1,(.34,-.12,.44)); strips(0); shot(X+Vector((-.45+.3*u,-5.8,1.65)),X+Vector((-.25+.35*u,0,1.45)),46)
    elif t<T[11]-.05:                 # x-ray
        if t<T[10]+.62:
            use('belt'); vis(FT,1); u=smo(t,T[10]-.1,T[10]+.85); X=Vector((BLX,0,0)); x=.10+1.9*u; MB.location=(x+.1,0,0); BELT.location.x=x%.34; B.root.location=X+Vector((x,-.02,.27)); B.root.rotation_euler=(0,0,.35); sit(B,t*5); B.face.set((.6,0),1,1,.7); B.mouth.set(.5); B.arm(0,(-.34,-.12,.44)); B.arm(1,(.34,-.12,.44)); strips(smo(t,T[10]+.02,T[10]+.35)); shot(X+Vector((.35,-4.6,1.55)),X+Vector((1.0,0,1.35)),44)
        else: u=smo(t,T[10]+.5,T[11]+.1); use('scan'); X=Vector((RX,0,0)); XB.location=(-1.2+1.2*smo(t,T[10]+.55,T[10]+1.15),0,0); XF.rotation_euler=(0,.05*sin(t*7),0); WF.scale=(1,)*3; SCAN.location.x=-1.6+3.2*((t*1.1)%1); shot(X+Vector((0,-7.6+.6*u,.35)),X+Vector((0,.5,.30)),40,ap=16)
    elif t<T[12]-.07: use('scan'); X=Vector((RX,0,0)); XB.location=(0,0,0); XF.rotation_euler=(0,0,0); u=smo(t,T[11]-.05,T[11]+.25); q=1+.12*abs(sin((t-T[11])*11)); WF.scale=(q,1,q); WF.rotation_euler=(0,.10*sin(t*11),0); SCAN.location.x=9; shot(X+lerp((0,-6.4,.25),(0,-2.9,-.12),u),X+lerp((0,.5,.2),(0,.5,-.12),u),40,ap=16)
    elif t<T[13]-.06: use('belt'); MB.location=(-9,0,0); vis(FT,1); strips(0); k=talk(12,t); boyCU(t,(-.4,.1),1,.9,.7,k,-.2,.04*sin(t*21),o=Vector((BLX-1.0,-.1,.66)),z=.35*smo(t,T[12],T[13]),wide=1.15); B.arm(0,(-.52,-.28,.80)); B.arm(1,(.52,-.28,.80))
    elif t<T[14]-.08:                 # sunglasses off
        w=smo(t,T[13]+.55,T[13]+1.05); a=smo(t,T[13]+.15,T[13]+.5); MB.location=(-9,0,0); strips(0); o=caseCU(t,(.35,-.1),.62,.75,.3,0,-.6,0,z=.3+.6*smo(t,T[13],T[14]),set_='belt'); S.gl.location=(.12*w,-.40-.16*w,.87-.42*w); S.gl.rotation_euler=(.4*w,.35*w,0); S.arm(1,lerp(lerp((.68,-.16,.62),(.52,-.50,1.24),a),(.60,-.62,.82),w)); vis(FGS,1)
    elif t<T[15]-.06: MB.location=(-9,0,0); strips(0); k=talk(14,t); vis(FGS,0); caseCU(t,(.30-.5*smo(t,T[14]+.5,T[14]+.8),-.05-.4*smo(t,T[14]+.5,T[14]+.8)),.60,.95,.3,k*.6,-.6,-.03,z=1.0,set_='belt')
    elif t<T[17]-.32:                 # flashback
        use('room'); X=Vector((FX_,0,0)); vis(FGS,0); fast=t>=T[16]-.05; f=5.2 if fast else 2.6; ph=(t-T[15])*f; h=abs(sin(pi*ph)); sq=.30*max(0,1-h*2.2)+.10; S.root.location=X+Vector((0,.1,-.30)); S.legs and [setattr(q_,'hide_render',False) for q_ in S.legs]; S.body.location=(0,0,.36); S.set((.1*sin(t*30),.7),1,1,.5,.45+.5*(1-h),-.5,sq); S.root.rotation_euler=(0,0,.05)
        for i,m in enumerate((-1,1)): S.feet[i].location=(m*.62,-.35,.34); S.feet[i].rotation_euler=(0,0,m*1.0); settube(S.legs[i],[(m*.3,-.05,.42),(m*.5,-.2,.42),(m*.6,-.3,.40)])
        S.arm(0,(-.85,-.35,.75+.15*sin(t*25))); S.arm(1,(.85,-.35,.75-.15*sin(t*25))); SLV.location=X+Vector((0,.1,.0)); SLV.scale=(1,1,1-.5*sq); top=.06+1.24*(1-sq); B.root.location=X+Vector((0,.12,top-.30+.42*h)); sit(B,t*9); B.root.rotation_euler=(0,0,-.05); B.face.set((0,-.3),.85,-.6,.2); B.mouth.set(.3 if not fast else .7,.6); B.arm(0,(-.50,-.05,.80+.35*h)); B.arm(1,(.50,-.05,.80+.35*h)); shot(X+Vector((0,-6.0 if not fast else -4.6,1.45)),X+Vector((0,.1,1.42)),46,ap=9)
    elif t<T[18]-.12: use('belt'); MB.location=(-9,0,0); vis(FT,1); strips(0); u=smo(t,T[17]-.3,T[18]); boyCU(t,(-.1,-.1-.2*u),1,1,.5,talk(17,t)*.35,-.6,0,o=Vector((BLX-1.0,-.1,.66)),z=.3+.5*u)
    elif t<T[18]+.62: use('sky'); u=(t-T[18]+.12)/.74; X=Vector((460,0,0)); PL.location=(-1.2+2.0*u,0,2.3-.5*u); PL.rotation_euler=(0,.14,.12); shot(X+Vector((0,-9.5,1.9)),X+Vector((.1,0,2.0)),48,ap=14)
    elif t<T[20]-.05: claim(t); 
    elif t<T[21]-.12:                 # picked up
        claimset(t); vis(FT,1); v=smo(t,T[20]+.30,T[20]+.75); o=Vector((CX+.1,-.05,.40+.55*v)); B.root.location=o; (sit(B,t*4) if v<.3 else hang(B,t)); B.root.rotation_euler=(0,.06*sin(t*8)*v,0); B.face.set((0,.5*v),1*bl(t),.3,.9); B.mouth.set(.55*v+.1,1,1.2); B.arm(0,(-.50,-.1,1.05+.05*sin(t*15))); B.arm(1,(.50,-.1,1.05-.05*sin(t*15))); P.root.location=Vector((CX+.85,-.65,0)); P.root.location.x+=.5; P.root.rotation_euler=(0,0,-.5); P.arm(0,lerp((-1.3,-.2,1.2),(-1.02,.45,1.35+.5*v),1),(-.95,.0,1.2)); shot(Vector((CX-.12,-3.6,1.55)),Vector((CX-.05,0,1.5)),44,ap=6)
    elif t<T[22]-.10: carry(P,B,t,T[21]-.12)
    else: carry(S,G,t,T[22]-.10)
def strips(w):
    for i,s in enumerate(STR): s.rotation_euler=(0,-1.0*w*(.8+.2*(i%2)),0); s.location=(-.46+.55*w,-.52+.13*i,1.48+.28*w)
SPD=1.15
def claimset(t): use('claim'); q=t-T[18]; CB2.location=(2.2-q*SPD*.7,0,0); CB.location=(q*0-30,0,0)
def seat(H,x,t,ph=0):
    H.root.location=Vector((x,-.02,.42 if H is not B else .08))
    if H is B: sit(B,t*4)
def claim(t):
    claimset(t); vis(FT,1); q=t-T[18]-.62; x=CX-.55+SPD*q; seat(B,x,t); B.face.set((0,.1),.9*bl(t),.8,.6); B.mouth.set(0,-.6); B.arm(0,(-.34,-.12,.44)); B.arm(1,(.34,-.12,.44)); g=T[19]-.05; R.root.location=Vector((x-2.35,-.02,.46)); R.face.set((0,-.05),.50*bl(t,.3),.2,.2); R.mouth.set(0,-.3); G.root.location=Vector((x-4.25,-.02,.46)); G.face.set((0,.1),.7*bl(t,.9),.2,.4); G.mouth.set(.3,1); G.arm(1,(.42,-.30,1.0+.05*sin(t*12)),(pi,0,0)); CB.location=(q*SPD+2.7,0,0)
    if t<g: shot(Vector((CX+.0,-6.0,1.6)),Vector((CX+.0,0,1.55)),46)
    elif t<T[19]+.98: c=R.root.location.x; shot(Vector((c+.1,-3.3,1.6)),Vector((c,0,1.42)),42,ap=6)
    else: c=G.root.location.x; shot(Vector((c-.1,-3.2,1.5)),Vector((c,0,1.36)),42,ap=6)
def carry(C,H,t,t0):              # a suitcase walks off with somebody over its head
    claimset(t); u=t-t0; X=Vector((CX,0,0)); s_=1 if C is P else -1; x=-.45+.55*u if C is P else .5-.42*u; C.root.location=X+Vector((x,-1.6,0)); C.root.rotation_euler=(0,0,.45*s_); C.step(t*2.3); vis(FGS,1); C.set((.35*s_,.0),.75*bl(t,.4),0,.3,0,1,.02*sin(t*14),.05*sin(t*14.4)); z=2.06+.05*abs(sin(t*14.4))
    C.arm(0,(-.50,-.05,1.78),(-.80,-.1,1.40)); C.arm(1,(.50,-.05,1.78),(.80,-.1,1.40)); H.root.location=C.root.location+Vector((-.62 if s_>0 else .62,0,z+.05)); H.root.rotation_euler=(0,s_*pi/2,0)
    if H is B: vis(FT,1); hang(B,t); w=smo(t,t0+.35,t0+.6); B.face.set((0,-.75*w),1,1*w,.7); B.mouth.set(.45*w,1-1.6*w); B.arm(0,(-.40,-.25,1.0)); B.arm(1,(.40,-.25,1.0))
    else: G.face.set((0,.1),.9*bl(t,.9),.3,.7); G.mouth.set(.75+.15*sin(t*9),1); G.arm(0,(-.46,-.2,1.05+.06*sin(t*15))); G.arm(1,(.46,-.2,1.05-.06*sin(t*15)))
    shot(X+Vector((0,-7.4+.3*u,1.55)),X+Vector((0,-1.4,1.55)),46)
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
