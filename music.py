import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
from chart import *
SR=44100;N=int(DUR*SR);rng=np.random.default_rng(11)
D=np.zeros((N,2));M=np.zeros((N,2)) # drums, music
def add(b,beat,x,g=1,pan=0):
    i=int(beat*B*SR)
    if i>=N:return
    x=x[:N-i]; b[i:i+len(x),0]+=x*g*(1-max(0,pan)); b[i:i+len(x),1]+=x*g*(1+min(0,pan))
T=lambda d:np.arange(int(d*SR))/SR
f=lambda m:440*2**((m-69)/12)
def filt(x,c,k='low'): return sosfilt(butter(2,np.array(c)/(SR/2),k,output='sos'),x)
def saw(fr,t,n=14):
    ph=2*np.pi*(np.cumsum(fr*np.ones_like(t))/SR); return sum(np.sin(k*ph)/k for k in range(1,n))*.6
def noise(d): return rng.standard_normal(int(d*SR))
def fade(x,a=.003,r=.02):
    n=len(x);t=np.arange(n)/SR; return x*np.minimum(1,t/a)*np.minimum(1,(n/SR-t)/r)
# --- drums: hand drums, wood, shaker, big stomp
def tom(fr,d=.35,g=1):
    t=T(d); return g*(np.sin(2*np.pi*(fr*t+fr*.045*(1-np.exp(-t*30))))*np.exp(-t*11)+.12*filt(noise(d),2500)*np.exp(-t*90))
t=T(.4);stomp=np.tanh(1.5*np.sin(2*np.pi*(44*t+5.5*(1-np.exp(-t*34)))))*np.exp(-t*8)+.25*filt(noise(.4),900)*np.exp(-t*35)
def wood(fr): t=T(.09); return (np.sin(2*np.pi*fr*t)+.5*np.sin(2*np.pi*fr*2.7*t))*np.exp(-t*60)
snap=filt(noise(.16),[1300,6500],'band')*np.exp(-T(.16)*32)
sh=filt(noise(.07),6000,'high')*np.sin(np.pi*np.arange(int(.07*SR))/int(.07*SR))**2
def pop(fr): t=T(.05); return np.sin(2*np.pi*(fr*t+fr*6*t*t))*np.exp(-t*70)*np.minimum(1,t*2000)
# --- tuned sounds
def marimba(m,d=.6):
    t=T(d);w=2*np.pi*f(m)*t; return fade((np.sin(w)*np.exp(-t*7)+.35*np.sin(3.93*w)*np.exp(-t*22)+.12*np.sin(9.2*w)*np.exp(-t*50)),.001)
def kalimba(m,d=1.0):
    t=T(d);w=2*np.pi*f(m)*t; return fade(np.sin(w)*np.exp(-t*4)+.25*np.sin(2.0*w)*np.exp(-t*9)+.15*np.sin(5.4*w)*np.exp(-t*30),.001)
def logbass(m,d):
    t=T(d);fr=f(m)*(1+.35*np.exp(-t*45)); ph=2*np.pi*np.cumsum(fr)/SR
    return fade(np.tanh(2.2*np.sin(ph)*np.exp(-t*3.2)+.5*np.sin(2*ph)*np.exp(-t*9)),.002,.03)
def horn(m,d):
    t=T(d); x=saw(f(m)*(1-.03*np.exp(-t*25)),t,12); return fade(filt(x,2100),.015,.05)*np.exp(-t*2.5)
def flute(m,d):
    t=T(d); w=2*np.pi*np.cumsum(f(m)*(1+.007*np.sin(2*np.pi*5.2*t)*np.minimum(1,t*3)))/SR
    return fade(np.sin(w)+.28*np.sin(2*w)+.1*np.sin(3*w)+.03*filt(noise(d)[:len(t)],[1500,5000],'band'),.03,.05)
def roar(base=150,d=.6):   # a small friendly dino
    t=T(d);u=t/d; fr=base*np.interp(u,[0,.25,.6,1],[.8,1.3,1.15,.6])*(1+.05*np.sin(2*np.pi*27*t)); ph=2*np.pi*np.cumsum(fr)/SR
    F=np.interp(u,[0,.3,.7,1],[350,850,800,400]); x=0
    for k in range(1,22): fk=fr*k; x=x+(np.exp(-((fk-F)/280)**2)+.4*np.exp(-((fk-F*2.2)/400)**2)+.06)*np.sin(k*ph)
    x=x*(.7+.3*np.sin(2*np.pi*27*t))+.35*filt(noise(d)[:len(t)],[500,1800],'band')
    return x*np.interp(u,[0,.12,.6,1],[0,1,.85,0])*.5
# --- harmony: D dorian, brighter in the eruption
A_=[(50,[62,65,69,72]),(53,[60,65,69,72]),(48,[60,64,67,71]),(43,[59,62,67,71])]
H_=[(46,[62,65,70,74]),(48,[64,67,72,76]),(50,[65,69,74,77]),(53,[65,69,72,77])]
S_=[(50,[62,65,69,72]),(46,[62,65,69,74])]
def ch(bar):
    if 16<=bar<24: return H_[bar%4]
    if 24<=bar<26: return S_[bar%2]
    return A_[bar%4]
for bar in range(BARS):
    r,c=ch(bar); b0=bar*4
    if bar==34: continue
    if bar==33:
        r,c=50,[62,65,69,74]
        for i,m in enumerate(c+[86]): add(M,132+i*.06,kalimba(m,2.4),.2,(i-2)*.2); add(M,132,horn(m-12 if i<4 else 62,1.6),.09)
        add(M,132,logbass(38,1.4),.4); add(D,132,stomp,1.1); add(D,132,tom(70,.7),.7)
        for i,m in enumerate([81,77,74,69,74]): add(M,134+i*.5,kalimba(m,1.4),.16,(-1)**i*.3)
        continue
    quiet=24<=bar<26; erupt=16<=bar<24; fast=28<=bar<33; stops=bar in(26,32)
    # shaker
    if bar>=1:
        for i in range(16): add(D,b0+i/4+(.03 if i%2 else 0),sh,(.30 if i%4==2 else .13)*(.5 if quiet else 1),.35)
    if quiet:
        for q in range(4): add(D,b0+q,wood(620 if q%2 else 820),.22,-.2)
        for i,o in enumerate([0,.5,1,1.5,2,2.5,3,3.5]): add(M,b0+o,kalimba(c[[0,2,1,3,2,3,1,2][i]]+12,.8),.10,.4*(-1)**i)
        add(M,b0,logbass(r-12,1.0),.18); add(M,b0+2,logbass(r-12,.6),.14); continue
    # stomp: broken pattern first, steady when it gets fast
    ks=[0,1.5,3] if stops else [0,1,2,3] if (fast or erupt) else [0,1.5,2,3.5] if bar>=6 else [0,2]
    if bar>=2 or bar==1:
        for k in ks: add(D,b0+k,stomp,.95 if k in(0,2) else .75)
    if bar>=4 and not stops:
        for k in(1,3): add(D,b0+k,snap,.5,-.1); add(D,b0+k,wood(500),.18)
    # hand drums, 3-3-2
    if not stops:
        for i,(o,fr) in enumerate([(0,95),(.75,120),(1.5,145),(2,95),(2.75,120),(3.25,170),(3.5,145)] if bar>=4 or bar==0 else [(0,95),(1.5,120),(3,145)]): add(D,b0+o,tom(fr,.3),.38,(-.4,.1,.45)[i%3])
    # log bass
    if bar>=2:
        pat=[(0,0,1.0),(1.5,0,.45)] if stops else [(0,0,.7),(.75,0,.3),(1.5,12,.45),(2.5,7,.4),(3.25,12,.25),(3.5,10,.4)] if not fast else [(0,0,.45),(.5,12,.3),(1,0,.3),(1.5,12,.3),(2,0,.45),(2.5,12,.3),(3,7,.3),(3.5,10,.3)]
        for o,k,d in pat: add(M,b0+o,logbass(r-12+(k if k!=10 or r in(50,43,48) else 12),d*B*1.6),.34)
    # guitar-like offbeat chops
    for o in([.5,1.5,2.5,3.5] if bar>=4 else []):
        for j,m in enumerate(c): add(M,b0+o,marimba(m,.18),.055,(j-1.5)*.35)
    # horns
    if erupt or fast:
        for o,d in([(0,.5),(1.5,.35),(2.75,.5)] if erupt else [(0,.3),(.75,.3),(1.5,.5)]):
            for j,m in enumerate(c[:3]): add(M,b0+o,horn(m,d*B*1.4),.055,(j-1)*.5)
    if erupt:   # popcorn
        for i in range(16):
            if rng.random()<.7: add(D,b0+i/4+rng.choice([0,0,.125]),pop(rng.uniform(500,1100)),.20,rng.uniform(-.7,.7))
# countdown and fills
for i in range(4): add(D,4+i,wood([700,700,700,1050][i]),.5)
for i in range(8): add(D,60+2+i/4,tom(90+i*14,.3),.25+.06*i,-.5+i/7)
for b in(26,38,58,110,126): 
    for i in range(6): add(D,b+.5+i/4,tom(190-i*18,.25),.25+.04*i,.5-i/5)
for b,g in((60,.16),(102,.10)):
    d=(MODE[0]-b if b==60 else 2)*B;t=T(d);u=t/d
    add(M,b,filt(rng.standard_normal(len(t)),2500,'high')*u**2,g); add(M,b,np.sin(2*np.pi*(32*t+10*t*t))*u,.22)
t=T(1.8);cr=filt(rng.standard_normal(len(t)),3500,'high')*np.exp(-t*2.8)
for b in(8,40,64,72,104,112,132): add(D,b,cr,.2)
t=T(2.0);add(D,64,filt(rng.standard_normal(len(t)),220)*np.exp(-t*2),1.6)
# the chart plays the lead melody
LOW=[69,72,74,72,69,67,69,65];HI=[74,77,79,77,81,79,77,74]
fit=lambda m,bar:min((abs(m-(x+12*k)),x+12*k) for x in ch(bar)[1]+[62,69] for k in(0,1,2))[1]
for k,(b,l,d,kd) in enumerate(EV):
    if b>=132: continue
    bar=int(b//4); m=fit((HI if l else LOW)[int(b*2)%8],bar)
    if kd=='tap':
        if SLEEP[0]<=b<SLEEP[1]: add(M,b,kalimba(m+12,1.0),.26,-.3 if l==0 else .3)
        else: add(M,b,marimba(m,.6),.34,-.3 if l==0 else .3); add(M,b,marimba(m+12,.4),.13)
    elif kd=='hold':
        add(M,b,flute(m,d*B),.17,-.3 if l==0 else .3); add(M,b+d,marimba(m+12,.5),.2)
    else:
        t=T(d*B);xs=np.array([abs(lava_x(q,1)) for q in np.arange(0,d+.02,.01)]);px=np.interp(t/B,np.arange(len(xs))*.01,xs)
        x=saw(f(ch(bar)[1][0]+12)*2**((px-195)/140*7/12)*(1+.006*np.sin(2*np.pi*6*t)),t,7); add(M,b,fade(filt(x,2400),.02,.04),.15)
for b,p,d in[(0,150,.9),(7,210,.45),(22,190,.5),(46,200,.5),(64,120,1.3),(76,220,.5),(94,170,.6),(104,130,.9),(112,160,.7),(126,200,.5),(132,140,1.0)]: add(M,b,roar(p,d),.34)
t=T(1.1)
for b in(97.5,101.5): add(M,b,filt(rng.standard_normal(len(t)),[250,900],'band')*np.sin(np.pi*t/1.1)**2,.10)   # snore
# sidechain, echo, master
env=np.ones(N)
for b in list(range(8,96))+list(range(104,132)):
    i=int(b*B*SR);n=int(.18*SR);env[i:i+n]=np.minimum(env[i:i+n],.6+.4*np.linspace(0,1,n))
M*=env[:,None];e=int(.75*B*SR);W=M.copy();W[e:]+=.16*M[:-e,::-1];W[2*e:]+=.06*M[:-2*e]
X=np.tanh((D*.8+W*1.05)*1.25);X/=np.abs(X).max()/.93
X[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
wavfile.write('music.wav',SR,(X*32767).astype(np.int16));print(DUR,np.sqrt((X**2).mean()))
if __import__('sys').argv[1:]:
    for q in range(0,BARS): s=X[int(q*4*B*SR):int((q*4+4)*B*SR)]; print(q,round(float(np.sqrt((s**2).mean())),3),end=' | ')
