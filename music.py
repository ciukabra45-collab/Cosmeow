import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
from chart import *
SR=44100; N=int(DUR*SR); rng=np.random.default_rng(5)
DRY=np.zeros((N,2)); WET=np.zeros((N,2)); T=lambda d:np.arange(int(d*SR))/SR; f=lambda m:440*2**((m-69)/12)
def add(b,x,g=1,pan=0,wet=.3):
    i=int(b*B*SR)
    if i>=N or i<0: return
    x=x[:N-i]; L=np.sqrt((1-pan)/2)*1.41; Rr=np.sqrt((1+pan)/2)*1.41
    for q,k in((DRY,1),(WET,wet)): q[i:i+len(x),0]+=x*g*L*k; q[i:i+len(x),1]+=x*g*Rr*k
def filt(x,c,k='low'): return sosfilt(butter(2,np.array(c)/(SR/2),k,output='sos'),x)
def fade(x,a=.004,r=.03): t=np.arange(len(x))/SR; return x*np.minimum(1,t/a)*np.minimum(1,(len(x)/SR-t)/r)
nz=lambda d:rng.standard_normal(int(d*SR))
def celesta(m,d=1.6): t=T(d);w=2*np.pi*f(m)*t; return fade(np.sin(w)*np.exp(-t*3.2)+.4*np.sin(4*w)*np.exp(-t*9)+.12*np.sin(8.1*w)*np.exp(-t*20),.001)
def piano(m,d=1.8):
    t=T(d); x=0
    for k in range(1,9): fk=f(m)*k*np.sqrt(1+.0004*k*k); x=x+np.sin(2*np.pi*fk*t+k)/k**1.35*np.exp(-t*(1.6+k*.9))
    return fade(x+.05*filt(nz(d)[:len(t)],1800)*np.exp(-t*60),.002,.1)
def pizz(m,d=.45):
    t=T(d); x=sum(np.sin(2*np.pi*f(m)*k*t)/k*np.exp(-t*(8+k*5)) for k in range(1,8)); return fade(x+.15*filt(nz(d)[:len(t)],2000)*np.exp(-t*80),.0015)
def saws(m,d,br=2600,a=.12,r=.25,vib=.004):
    t=T(d); x=0
    for q in(-.07,0,.08): fr=f(m+q)*(1+vib*np.sin(2*np.pi*5.1*t+q*30)*np.minimum(1,t*2)); ph=2*np.pi*np.cumsum(fr)/SR; x=x+sum(np.sin(k*ph)/k for k in range(1,13))
    return fade(filt(x,br),a,min(r,d*.4))/3
def clar(m,d):
    t=T(d); ph=2*np.pi*f(m)*t+.03*np.sin(2*np.pi*5*t); return fade(np.sin(ph)+.4*np.sin(3*ph)+.18*np.sin(5*ph)+.06*np.sin(7*ph),.02,.05)*np.exp(-t*1.2)
def bass(m,d): t=T(d); return fade((np.sin(2*np.pi*f(m)*t)+.35*np.sin(4*np.pi*f(m)*t)*np.exp(-t*8)+.15*np.sin(6*np.pi*f(m)*t)*np.exp(-t*14))*np.exp(-t*2.5),.004,.05)
t=T(.35); KICK=np.sin(2*np.pi*(50*t+7*(1-np.exp(-t*30))))*np.exp(-t*9)
CLAP=filt(nz(.18),[1000,5500],'band')*np.exp(-T(.18)*24); SHK=filt(nz(.06),6500,'high')*np.exp(-T(.06)*55); BRUSH=filt(nz(.12),[2500,8000],'band')*np.exp(-T(.12)*30)
def wood(fr,d=.08): t=T(d); return (np.sin(2*np.pi*fr*t)+.5*np.sin(2*np.pi*fr*2.7*t))*np.exp(-t*60)
def gliss(b,a,z,n,st,g=.12): 
    for i in range(n): add(b+i*st,celesta(a+[0,2,4,7,9][i%5]+12*(i//5) if z>0 else a-[0,3,5,8,10][i%5]-12*(i//5),1.0),g,-.6+1.2*i/n,.6)
def sweep(a,z,d,vib=0,kind='sin'): t=T(d); fr=a*(z/a)**(t/d)*(1+vib*np.sin(2*np.pi*9*t)); return fade(np.sin(2*np.pi*np.cumsum(fr)/SR),.01,.04)
def rumble(d=.9,b0=85): t=T(d); fr=b0*(1+.35*np.sin(2*np.pi*3.1*t)); ph=2*np.pi*np.cumsum(fr)/SR; am=.55+.45*np.sin(2*np.pi*(15+8*np.sin(5*t))*t); return fade(filt(np.sign(np.sin(ph))*am+.3*nz(d)[:len(t)]*am,420),.08,.2)
def mew(base=620,d=.45,sh=(.8,1.25,1.1,.7)):
    t=T(d);u=t/d;fr=base*np.interp(u,[0,.3,.6,1],sh)*(1+.012*np.sin(2*np.pi*7*t));ph=2*np.pi*np.cumsum(fr)/SR;F1=np.interp(u,[0,.2,.5,1],[400,850,1050,500]);x=0
    for k in range(1,14): fk=fr*k; x=x+(np.exp(-((fk-F1)/300)**2)+.5*np.exp(-((fk-F1*2.3)/420)**2)+.04)*np.sin(k*ph)
    return x*np.interp(u,[0,.12,.6,1],[0,1,.85,0])
def bell(m=60,d=4): t=T(d); return fade(sum(a*np.sin(2*np.pi*f(m)*q*t)*np.exp(-t*r) for q,a,r in((.5,.5,.8),(1,1,1),(1.19,.6,1.3),(1.5,.4,1.6),(2,.7,1.8),(2.74,.4,2.6),(3.8,.25,4),(5.4,.15,6))),.002,.3)
def seq(st,step,ms,fn,g,pan=0,wet=.35): [add(st+i*step,fn(m),g,pan,wet) for i,m in enumerate(ms) if m]

def horn(m,d): t=T(d); fr=f(m)*(1-.03*np.exp(-t*25)); ph=2*np.pi*np.cumsum(fr)/SR; return fade(filt(sum(np.sin(k*ph)/k for k in range(1,13)),2600),.012,.05)*np.exp(-t*2)
def sleigh(d=.16): t=T(d); return sum(np.sin(2*np.pi*q*t+q) for q in(4210,5330,6120,7450,8800))*.2*np.exp(-t*26)+.25*filt(nz(d)[:len(t)],7000,'high')*np.exp(-t*40)
def dbass(m,d): t=T(d); ph=2*np.pi*f(m)*t; x=sum(np.sin(k*ph)/k for k in range(1,10)); return fade(np.tanh(1.4*(filt(x,500)*np.exp(-t*2)+.5*np.sin(ph))),.003,.03)
def crackle(d): n=int(d*SR); return filt((rng.random(n)>.9965)*rng.uniform(-1,1,n)*6+.12*nz(d)[:n],2500,'high')
def boom(): t=T(1.1); return filt(nz(1.1),160)*np.exp(-t*6)*3+.25*filt(nz(1.1),[1500,7000],'band')*(rng.random(len(t))>.985)*np.exp(-t*2.5)*4
# G major disco: Em C G D, brighter after midnight
A_=[(40,[59,64,67,71]),(36,[60,64,67,71]),(43,[59,62,67,71]),(38,[57,62,66,69])]
M_=[(43,[59,62,67,71]),(38,[57,62,66,69]),(40,[59,64,67,71]),(36,[60,64,67,72])]
def ch(bar): return M_[(bar-29)%4] if 29<=bar<33 else [(43,[59,62,67,71]),(43,[59,62,67,74])][bar%2] if bar>=33 else A_[bar%4]
for bar in range(BARS):
    r,c=ch(bar); b=bar*4
    if bar>=35: continue
    if bar==34:
        for i,m in enumerate([43,55]+c+[79,83]): add(136+i*.03,piano(m,2.4),.22,(i-4)*.1,.5)
        add(136,saws(67,2.2,3000,.02,.8),.05); add(136,KICK,.9); add(136,CLAP,.4); [add(137+i*.5,celesta(m,1.4),.16,(-1)**i*.3,.7) for i,m in enumerate((86,83,79,83,91))]; continue
    cnt=26<=bar<29; calm=bar in(26,); stops=bar==33; hot=20<=bar<26 or 29<=bar<33
    for i in range(8):
        if bar>=1: add(b+i/2,sleigh(),.34 if i%2==0 else .20,.3,.3)
    if cnt:       # the clock ticks
        for q in range(4):
            if b+q<CD: add(b+q,wood(760 if q%2 else 1000,.06),.3); continue
            i=b+q-CD; add(b+q,KICK,.6+.04*i); add(b+q,wood([1000,760][q%2],.06),.4); add(b+q,bell(60,1.2),.16,0,.6); add(b+q,dbass(38,.35),.22); [add(b+q+h/4,CLAP,.03+.012*i+.006*h,0,.2) for h in range(4)]
            [add(b+q,saws(m+(i//2),B*1.05,1200+240*i,.03,.06),.04+.004*i,(m%5-2)*.2,.4) for m in(57,62,66,69)]
        continue
    for q in range(4):
        if bar>=2 or q%2==0: add(b+q,KICK,(.78 if not stops else (.9 if q!=1 and q!=3 else 0)),0,.04)
        if bar>=4 and q%2 and not stops: add(b+q,CLAP,.42,.05,.3)
        if bar>=4 and not stops: add(b+q+.5,filt(nz(.14),7000,'high')*np.exp(-T(.14)*22),.12,-.2,.1)
        if hot: [add(b+q+h,SHK,.13,-.3) for h in(.25,.75)]
    if bar>=2:
        for i in range(8 if not stops else 0): add(b+i/2,dbass(r-(12 if r>40 else 0)+(12 if i%2 else 0)+(7 if i==7 else 0),B*.42),.27,0,.03)
        if stops: [add(b+q,dbass(31,B*.8),.32) for q in(0,1.5,3)]
    st=[.5,1.25,2,2.75,3.5] if bar>=6 else [.5,1.5,2.5,3.5]
    if bar>=1 and not stops:
        for o in st:
            for j,m in enumerate(c): add(b+o,piano(m,.42),.085,(j-1.5)*.3,.3)
    if stops: [[add(b+q,horn(m,.35),.09,(m%5-2)*.2,.4) for m in c] for q in(0,1.5,3)]
    if bar>=10 or bar in(8,9): [add(b,saws(m,4*B+.1,1500 if not hot else 2600,.15,.3),.026 if not hot else .036,(m%5-2)*.25,.6) for m in c]
    if hot or bar>=16 and not stops:
        for i in range(16): add(b+i/4,celesta(c[[0,2,1,3][i%4]]+12+(12 if i%8>5 else 0),.4),.042,.6*(-1)**i,.5)
    if hot: [[add(b+o,horn(m,.3),.05,(m%5-2)*.2,.4) for m in c[1:]] for o in(0,.75,1.5)]
# lead from the taps
LO=[71,74,71,67,69,71,74,76]; HI=[79,83,81,79,78,79,83,86]
fit=lambda m,bar:min((abs(m-(x+12*k)),x+12*k) for x in ch(bar)[1] for k in(0,1,2))[1]
for (b,l,d,kd) in EV:
    if b>=END: continue
    bar=int(b//4); m=fit((HI if l else LO)[int(b*2)%8],bar); p=(-.3,.3)[l]
    if kd=='tap':
        if CD<=b<MID: m=62+[0,2,4,5,7,9,11,12,14,16][int(b-CD)]
        add(b,celesta(m+12,1.1),.20,p,.5); add(b,bell(m,.8),.13,p,.5); add(b,pizz(m,.4),.16,p)
    elif kd=='hold': add(b,crackle(d*B)*np.linspace(.6,1,int(d*B*SR)),.24,p,.2); add(b,saws(m,d*B,2400,.05,.1),.07,p,.4); add(b+d,celesta(m+24,1),.16,p,.6)
    else:
        for i in range(int(d*4)): xx=mouse_x(i/4,1); add(b+i/4,pizz(fit(67+(xx-70)/230*19,bar)+0,.3),.26,p,.3); add(b+i/4,wood(1500+300*(i%2),.03),.13,p)
        t=T(.1); add(b,sweep(1500,2300,.1),.13,p,.3); add(b+2,sweep(1700,2500,.1),.10,p,.3)
# colour
for i in range(4): add(4+i,wood([800,800,800,1200][i],.08),.5,0,.3); add(4+i,bell(67+[0,0,0,12][i],.6),.14,0,.5)
for b,p_ in((0,620),(7,760),(16.5,680),(40.5,700),(80,740),(104.5,640),(117,820),(133,700),(138,560)): add(b,mew(p_,.42),.17,.1,.3)
for b in(8,40,80,MID,128,136): t=T(1.6); add(b,filt(nz(1.6),4000,'high')*np.exp(-t*3),.13,0,.4)
for b,g in((76,.09),(112,.13)): t=T(4*B); add(b,filt(nz(4*B)[:len(t)],2500,'high')*(t/t[-1])**2,g,0,.3)
add(80,boom(),.3,0,.5); gliss(79.2,79,1,10,.08,.10)
for i,m in enumerate((55,62,67,71,74,79)): add(MID,bell(m,3.5),.14,(i-3)*.2,.8)
for i in range(3): add(MID+i,bell(55,3),.20,0,.8)
import re; R_=__import__('random').Random(33)
for b in [MID,MID+.5]+[MID+1+i for i in range(20)]: add(b,boom(),.17,rng.uniform(-.6,.6),.6)
# sidechain, room, master
env=np.ones(N)
for b in list(range(8,104))+list(range(MID,132)): i=int(b*B*SR); n=int(.17*SR); env[i:i+n]=np.minimum(env[i:i+n],.62+.38*np.linspace(0,1,n))
RL=T(1.5); IR=np.stack([filt(nz(1.5),6500)*np.exp(-RL*4.4)*np.minimum(1,RL*90) for _ in(0,1)],1); IR/=np.sqrt((IR**2).sum(0)); rev=np.stack([fftconvolve(WET[:,i],IR[:,i])[:N] for i in(0,1)],1)
X=np.tanh((DRY+rev*.5*env[:,None])*1.15); X/=np.abs(X).max()/.93; e=int(.5*SR); X[-e:]*=np.linspace(1,0,e)[:,None]
wavfile.write('music.wav',SR,(X*32767).astype(np.int16)); print(DUR,np.sqrt((X**2).mean()))
if __import__('sys').argv[1:]: print([(q,round(float(np.sqrt((X[int(q*4*B*SR):int((q*4+4)*B*SR)]**2).mean())),2)) for q in range(BARS)])
