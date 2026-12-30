# "Fur Elise" by Beethoven (public domain), own arrangement: three levels, each one faster
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
from chart import *
SR=44100; N=int(DUR*SR); rng=np.random.default_rng(3)
DRY=np.zeros((N,2)); WET=np.zeros((N,2)); T=lambda d:np.arange(int(d*SR))/SR; f=lambda m:440*2**((m-69)/12)
def add(b,x,g=1,pan=0,wet=.25):
    i=int(tm(b)*SR)
    if i>=N or i<0: return
    x=x[:N-i]; L=np.sqrt((1-pan)/2)*1.41; Rr=np.sqrt((1+pan)/2)*1.41
    for q,k in((DRY,1),(WET,wet)): q[i:i+len(x),0]+=x*g*L*k; q[i:i+len(x),1]+=x*g*Rr*k
def filt(x,c,k='low'): return sosfilt(butter(2,np.array(c)/(SR/2),k,output='sos'),x)
def fade(x,a=.004,r=.03): t=np.arange(len(x))/SR; return x*np.minimum(1,t/a)*np.minimum(1,(len(x)/SR-t)/r)
nz=lambda d:rng.standard_normal(int(d*SR))
def piano(m,d=1.6):
    t=T(d); x=0
    for k in range(1,11): fk=f(m)*k*np.sqrt(1+.0004*k*k); x=x+np.sin(2*np.pi*fk*t+k)/k**1.2*np.exp(-t*(1.5+k*.8))
    return fade(x+.08*filt(nz(d)[:len(t)],2200)*np.exp(-t*70),.0015,.1)
def bell(m,d=.9): t=T(d); w=2*np.pi*f(m)*t; return fade(np.sin(w)*np.exp(-t*5)+.4*np.sin(3*w)*np.exp(-t*11)+.15*np.sin(5.4*w)*np.exp(-t*18),.001)
def lead(m,d):
    t=T(d); x=0
    for q in(-.12,-.05,.04,.11): x=x+(2*((f(m+q)*t+q*7)%1)-1)
    return fade(filt(x,5200)*np.exp(-t*3.2),.003,.03)/3
def pad(m,d): t=T(d); return fade(filt(sum((2*((f(m+q)*t+q*9)%1)-1) for q in(-.09,.01,.1)),1500),.06,min(.2,d*.4))/3
def sub(m,d,dr=1.6): t=T(d); ph=2*np.pi*(f(m)*t+.9*(1-np.exp(-t*45))); return fade(np.tanh(dr*(np.sin(ph)+.25*np.sin(2*ph)))*np.exp(-t*1.6),.003,.04)
def reese(m,d): t=T(d); x=(2*((f(m)*t)%1)-1)+(2*((f(m+.14)*t)%1)-1)+(2*((f(m-12)*t)%1)-1); return fade(np.tanh(filt(x,900)*1.3),.004,.03)
t=T(.34); KICK=np.tanh(1.8*np.sin(2*np.pi*(47*t+7.5*(1-np.exp(-t*34))))*np.exp(-t*8)); 
CLAP=filt(nz(.2),[1000,5600],'band')*(np.exp(-T(.2)*20)+.5*np.exp(-((T(.2)-.012)/.004)**2)); HAT=filt(nz(.05),8000,'high')*np.exp(-T(.05)*80); OH=filt(nz(.18),7500,'high')*np.exp(-T(.18)*18); SN=filt(nz(.14),[1500,7000],'band')*np.exp(-T(.14)*30)+.6*np.sin(2*np.pi*200*T(.14))*np.exp(-T(.14)*34)
def pop(a,z,d=.07): t=T(d); fr=a*(z/a)**(t/d); return fade(np.sin(2*np.pi*np.cumsum(fr)/SR),.004,.02)
def mew(base=620,d=.45,sh=(.8,1.25,1.1,.7)):
    t=T(d);u=t/d;fr=base*np.interp(u,[0,.3,.6,1],sh)*(1+.012*np.sin(2*np.pi*7*t));ph=2*np.pi*np.cumsum(fr)/SR;F1=np.interp(u,[0,.2,.5,1],[400,850,1050,500]);x=0
    for k in range(1,14): fk=fr*k; x=x+(np.exp(-((fk-F1)/300)**2)+.5*np.exp(-((fk-F1*2.3)/420)**2)+.04)*np.sin(k*ph)
    return x*np.interp(u,[0,.12,.6,1],[0,1,.85,0])
def crash(d=1.6): return filt(nz(d),3500,'high')*np.exp(-T(d)*3)
AA=[76,75,76,75,76,71,74,72]; A2=[69,0,0,60,64,69,71,0]
MEL=[AA,A2,[0,64,68,71,72,0,0,0],[69,0,72,0,0,71,72,74],
[76,0,0,67,77,0,76,0],[74,0,0,65,76,0,74,0],[72,0,0,64,74,0,72,0],[71,0,64,0,76,0,64,0],[76,0,64,0,88,0,76,0],[75,76,75,76,75,76,75,0],
AA,A2,[0,64,68,71,72,0,0,0],[0,0,64,0,76,0,88,0],AA,A2,[0,64,72,71,69,0,0,0],[69,72,76,81,0,84,0,0]]
am,ee,cc,gg=(45,[57,60,64,69]),(40,[56,59,64,68]),(48,[55,60,64,67]),(43,[55,59,62,65])
CH=[[am,am],[am,ee],[ee,am],[am,am],[cc,cc],[gg,gg],[am,am],[ee,ee],[ee,ee],[ee,ee],[am,am],[am,ee],[ee,am],[am,ee],[am,am],[am,ee],[ee,am],[am,ee]]
TAP={(e[0]) for e in EV if e[0]<END}
for bar in range(BARS):
    b=PRE+bar*4; lv=level(b); q8=(tm(b+.5)-tm(b))
    for i,m in enumerate(MEL[bar]):          # melody
        if not m: continue
        on=b+i/2 in TAP; add(b+i/2,piano(m,1.5),.30 if on else .22,(m-70)*.02,.35); add(b+i/2,piano(m-12,1),.09,0,.3)
        if lv>=2: add(b+i/2,lead(m,q8*1.6),.10 if lv==2 else .17,.1,.35)
        if lv==3: add(b+i/2,lead(m+12,q8*1.3),.07,-.3,.4)
    build=bar in(8,9)
    for h,(r,c) in enumerate(CH[bar]):       # chords and bass, two per bar
        s=b+h*2; r2=r-12 if r>43 else r
        if lv==1:
            add(s,sub(r2,2*2*q8*1.0),.42,0,.02); add(s+1.5,sub(r2,q8),.30,0,.02)
            for j,m in enumerate(c): add(s+1,piano(m,.5),.075,(j-1.5)*.3,.3)
        elif build: [add(s,pad(m+(12 if bar==9 else 0),4*q8),.07+.02*(bar==9),(m%5-2)*.2,.4) for m in c]; add(s,sub(r2,4*q8),.3)
        elif lv==2:
            for o in(.5,1,1.5) if h==0 else(0,.5,1.5): add(s+o,sub(r2+(12 if o==.5 else 0),q8*.95),.36,0,.02)
            for o in(.5,1.5): [add(s+o,pad(m,q8*.9),.10,(m%5-2)*.25,.3) for m in c]
        else:
            for o in(.5,1.0,1.5): add(s+o,reese(r2,q8*.92),.17,0,.03); add(s+o,sub(r2-(12 if r2>43 else 0)+12*(o==1.5),q8*.9),.26,0,.02)
            [add(s,pad(m+12,4*q8),.045,(m%5-2)*.3,.5) for m in c]
    if lv==1:
        for o in(0,1.5,2.5): add(b+o,KICK,.8,0,.03)
        for o in(1,3): add(b+o,CLAP,.36,.05,.3)
        for i in range(8): add(b+i/2,HAT,.17 if i%2 else .10,.3)
        if bar==3: [add(b+2+i/4,SN,.12+.04*i,0,.2) for i in range(8)]
    elif build:
        k=1 if bar==8 else 2
        for i in range(4*k): add(b+i/k,KICK,.7,0,.03)
        for i in range(8*k if bar==8 else 14): add(b+i/(2*k),SN,.05+.018*(i+(8 if bar==9 else 0)),0,.25)
    else:
        for q in range(4): add(b+q,KICK,.88,0,.03); add(b+q+.5,OH,.17,.2)
        for o in(1,3): add(b+o,CLAP,.42,.05,.3)
        for i in range(16): add(b+i/4,HAT,(.05,.10)[i%2]+(.04 if lv==3 else 0),-.3)
        if bar in(13,17): [add(b+2+i/4,SN,.12+.03*i,0,.2) for i in range(8)]
# toes: a soft pop under each tap
for (b,l,d,k) in EV:
    if b>END: continue
    p=(-.35,.35)[l]; add(b,pop(*((420,900),(560,1200))[l]),.11,p,.1); add(b,bell(88 if l else 81,.35),.05,p,.4)
    if k=='hold': n=int((tm(b+d)-tm(b))*SR); tt=np.arange(n)/SR; fr=np.linspace(300,900,n)*(1+.05*np.sin(2*np.pi*13*tt)); add(b,fade(np.sin(2*np.pi*np.cumsum(fr)/SR),.03,.03),.10,p,.3); add(b+d,bell(88,.8),.15,p,.5)
# start, level ups, end
for b in(0,1): add(b,CLAP,.5,0,.3); add(b,KICK,.7)
for i in range(4): add(1+i/4,SN,.12+.05*i)
for b in(L1,L2,L3,END): add(b,crash(),.16,0,.4)
for i,m in enumerate((69,72,76,81)): add(L2-.5+i*.12,bell(m+12,.7),.10,(-1)**i*.4,.5); add(L3-.5+i*.12,bell(m+12,.7),.10,(-1)**i*.4,.5)
for i,m in enumerate((33,45,57,60,64,69,76,81)): add(END+i*.03,piano(m,2.2),.24,(i-4)*.1,.5)
add(END,KICK,.95); add(END,CLAP,.45); add(END,sub(33,1.2),.45)
for i,m in enumerate((81,84,88,93)): add(END+1+i*.5,bell(m,.9),.10,(-1)**i*.4,.6)
for b in(END+4,END+4.5,END+5,END+5.5): add(b,HAT,.3,.2)
add(END+4,KICK,.6); add(END+5,KICK,.7); add(END+5,CLAP,.3)
def squeak(a=1500,d=.12): t=T(d); fr=np.interp(t/d,[0,.4,1],[a,a*1.6,a*1.2]); ph=2*np.pi*np.cumsum(fr)/SR; return fade(np.sin(ph)+.35*np.sin(2*ph),.006,.03)
def slide(a,z,d): t=T(d); fr=a*(z/a)**(t/d)*(1+.02*np.sin(2*np.pi*11*t)); return fade(np.sin(2*np.pi*np.cumsum(fr)/SR),.01,.05)
for b in(4.5,4.75,9.75,11.25,11.5,12,L2+3.25,L2+10.25,L3+1.25,L3+9.25,L3+17.25): add(b,squeak(1400+(b*170)%500),.13,(-1)**int(b)*.3,.3)
add(END+.1,slide(350,1900,.55),.16,0,.4); add(LAST-1.1,slide(1700,380,.32),.12,0,.3)   # the wig flies off and lands
for q in range(4):       # mouse disco
    add(END+q,KICK,.8,0,.03); add(END+q+.5,OH,.22,.2)
    if q%2: add(END+q,CLAP,.42,0,.3)
    for h,mm in((0,33),(.5,45),(.75,45)): add(END+q+h,sub(mm+(0,0,3,-5)[q],.22),.34,0,.03)
    [add(END+q+.5,pad(m_+(0,0,3,-1)[q],.2),.12,(m_%5-2)*.25,.3) for m_ in(57,60,64,69)]; add(END+q+.25,squeak(1700+130*q,.09),.10,(-1)**q*.4,.3)
for b,p_ in((8,700),(L2+.1,640),(L3+.1,760),(END+1.5,560)): add(b,mew(p_,.38),.20,.05,.3)
env=np.ones(N)
for b in range(L2,END):
    if not SQ<=b<L3: i=int(tm(b)*SR); n=int(.15*SR); env[i:i+n]=np.minimum(env[i:i+n],.6+.4*np.linspace(0,1,n))
RL=T(1.2); IR=np.stack([filt(nz(1.2),7000)*np.exp(-RL*5.5)*np.minimum(1,RL*90) for _ in(0,1)],1); IR/=np.sqrt((IR**2).sum(0)); rev=np.stack([fftconvolve(WET[:,i],IR[:,i])[:N] for i in(0,1)],1)
X=np.tanh((DRY+rev*.4*env[:,None])*1.15); X/=np.abs(X).max()/.93; e=int(.03*SR); X[-e:]*=np.linspace(1,0,e)[:,None]
wavfile.write('music.wav',SR,(X*32767).astype(np.int16)); print(DUR,np.sqrt((X**2).mean()))
if __import__('sys').argv[1:]: print([(b,round(float(np.sqrt((X[int(tm(b)*SR):int(tm(b+4)*SR)]**2).mean())),2)) for b in range(2,78,4)])
