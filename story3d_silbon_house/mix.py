import numpy as np,json
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.io import wavfile
TL=json.load(open('tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E=[o['t']+o['d'] for o in L]; SR=48000; N=int(D*SR); rng=np.random.default_rng(2)
v=resample_poly(wavfile.read('voice.wav')[1].astype(float),2,1); V=np.zeros(N); V[:min(N,len(v))]=v[:N]
MU=np.zeros((N,2)); FX=np.zeros((N,2)); TT=lambda d:np.arange(int(d*SR))/SR; f=lambda m:440*2**((m-69)/12); nz=lambda d:rng.standard_normal(int(d*SR))
def filt(x,c,k='low'): return sosfilt(butter(2,np.array(c)/(SR/2),k,output='sos'),x)
def fade(x,a=.004,r=.03): t=np.arange(len(x))/SR; return x*np.minimum(1,t/a)*np.minimum(1,(len(x)/SR-t)/r)
def add(B,t,x,g=1,p=0):
    i=int(t*SR)
    if i<0 or i>=N: return
    x=x[:N-i]; B[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2)*1.41; B[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)*1.41
def pizz(m,d=.5): t=TT(d); return fade(sum(np.sin(2*np.pi*f(m)*k*t)/k*np.exp(-t*(7+k*4.5)) for k in range(1,8))+.1*filt(nz(d)[:len(t)],2000)*np.exp(-t*80),.0015)
def clar(m,d): t=TT(d); ph=2*np.pi*f(m)*t+.03*np.sin(2*np.pi*5*t); return fade(np.sin(ph)+.42*np.sin(3*ph)+.18*np.sin(5*ph),.02,.05)*np.exp(-t*1.5)
def glock(m,d=.9): t=TT(d); w=2*np.pi*f(m)*t; return fade(np.sin(w)*np.exp(-t*5)+.4*np.sin(3.9*w)*np.exp(-t*14),.001)
SHK=filt(nz(.05),6500,'high')*np.exp(-TT(.05)*70)
def tick(fr): t=TT(.05); return np.sin(2*np.pi*fr*t)*np.exp(-t*90)
def click(g=1): t=TT(.12); return (np.sin(2*np.pi*180*t)*np.exp(-t*45)+.7*filt(nz(.12),[1500,6000],'band')*np.exp(-t*90)+.35*np.sin(2*np.pi*2300*t)*np.exp(-t*60))*g
def thud(fr=70,d=.4): t=TT(d); return np.sin(2*np.pi*(fr*t+3*(1-np.exp(-t*30))))*np.exp(-t*11)+.4*filt(nz(d),900)*np.exp(-t*30)
def whoosh(d,a=400,z=2500): x=nz(d); u=np.linspace(0,1,len(x)); return (filt(x,a)*(1-u)*2+filt(x,[a,z],'band')*u)*np.sin(np.pi*u)**2
def seal(): t=TT(.18); return filt(nz(.18),[300,1800],'band')*np.exp(-((t-.05)/.035)**2)+.6*np.sin(2*np.pi*95*t)*np.exp(-t*30)
def hum(d): t=TT(d); return fade(np.sin(2*np.pi*100*t)+.5*np.sin(2*np.pi*200*t)+.25*np.sin(2*np.pi*300*t)+.25*filt(nz(d)[:len(t)],400),.3,.3)




t=TT(D)[:N]; saw=lambda fr,p=0: 2*((fr*t+p)%1)-1
LT=TT(2.6); IR2=np.stack([filt(nz(2.6),4200)*np.exp(-LT*2.6)*np.minimum(1,LT*60) for _ in(0,1)],1); IR2/=np.sqrt((IR2**2).sum(0))
WH=np.zeros((N,2)); WW=np.zeros((N,2))
def whistle(ms,dur,gl=.05):      # a human whistle with breath: notes m, each dur seconds
    n=int(sum(dur)*SR); fr=np.zeros(n); am=np.zeros(n); i=0
    for k,(m,d) in enumerate(zip(ms,dur)): j=min(n,i+int(d*SR)); fr[i:j]=f(m); u=np.linspace(0,1,j-i); am[i:j]=np.minimum(1,u*12)*(.75+.25*np.cos(u*3))*np.minimum(1,(1-u)*9+.18); i=j
    fr[i:]=f(ms[-1]); k=int(gl*SR); pad=np.concatenate([np.full(k,fr[0]),fr]); fr=np.convolve(pad,np.ones(k)/k,'valid')[:n]; x=np.arange(n)/SR; fr=fr*(1+.007*np.sin(2*np.pi*5.3*x)); ph=2*np.pi*np.cumsum(fr)/SR
    br=filt(nz(n/SR+.01)[:n],[1200,5200],'band'); return fade((np.sin(ph)+.06*np.sin(2*ph)+.16*br)*am,.01,.08)
def put(t0,x,g,wet,p=0):
    add(WH,t0,x,g,p); add(WW,t0,x,g*wet,p)
SC_=[72,74,76,77,79,81,83]         # do re mi fa sol la si
W7=lambda d:whistle(SC_,[d]*6+[d*2.2])
B1=E[0]+.02; HT=E[4]+.03; STEP=E[5]-.16; CR=E[7]+.06; B2=T[14]-.05
SV=np.zeros(N)
for k in(1,11,14): i,j=int((T[k]-.02)*SR),int((E[k]+.05)*SR); SV[i:j]=V[i:j]
V=V+.42*np.concatenate([np.zeros(int(.011*SR)),SV])[:N]+.8*filt(SV,260)
put(.05,whistle([72,74,76,77],[.20,.20,.20,.7]),.07,1.0,0); put(T[13]+.1,whistle([83,81,79,77],[.18,.18,.18,.5]),.05,.8,.2)
ten=np.interp(t,[0,B1-.1,B1,T[3]-.1,T[3],CR,CR+.1,T[9],T[10],T[11]-.1,T[11],D],[.7,.9,.05,.1,.15,.15,0,.3,.9,1.1,.05,.05]); dr=filt(saw(36.7)+saw(36.95,.3)+saw(55.1,.6),170)*.19
cl_=sum(np.sin(2*np.pi*f(q_)*t*(1+.002*np.sin(2*np.pi*(.11+.03*k_)*t))+k_) for k_,q_ in enumerate((62,63,69,70)))*.022; tr=.6+.4*np.sin(2*np.pi*3*t)
MU[:,0]+=dr*ten+cl_*tr*np.maximum(0,ten-.3); MU[:,1]+=dr*ten+cl_*(1.2-tr)*np.maximum(0,ten-.3)
def xyl(m,d=.28): x=TT(d); w=2*np.pi*f(m)*x; return fade(np.sin(w)*np.exp(-x*17)+.45*np.sin(3.0*w)*np.exp(-x*34)+.15*np.sin(6.2*w)*np.exp(-x*60),.001)
def sn(): x=TT(.10); return filt(nz(.10),[1500,7000],'band')*np.exp(-x*38)+.4*np.sin(2*np.pi*190*x)*np.exp(-x*40)
def kk(): x=TT(.14); return np.sin(2*np.pi*(55*x+3*(1-np.exp(-x*40))))*np.exp(-x*22)
def chase(a_,z_,g=1,st=.142):      # silly chase music, own tune in D minor
    BL=[38,45,38,45,38,45,38,45,43,50,43,50,45,52,45,49]; ME_=[74,None,77,74,81,80,81,None,79,77,76,77,79,None,76,None,74,None,77,74,81,80,81,84,82,81,79,77,76,73,74,None]
    for i,x in enumerate(np.arange(a_,z_,st)):
        if i%2==0: add(MU,x,pizz(BL[(i//2)%16],.3),.50*g); add(MU,x,kk(),.40*g)
        else: add(MU,x,sn(),.13*g,.1)
        m=ME_[i%32]
        if m: add(MU,x,xyl(m),.22*g,.25); add(MU,x,pizz(m-12,.2),.12*g,-.25)
chase(T[3]-.08,HT-.02); chase(T[5]-.06,STEP-.02); chase(STEP+.06,CR-.08,1.05,.112)
[add(MU,T[2]+i*.2,pizz(m,.3),.26) for i,m in enumerate((50,None,53,None,49,50,None)) if m]
[add(MU,T[12]-.05+i*.16,xyl(m,.4),.16,.2) for i,m in enumerate((74,78,81,86))]; [add(MU,T[13]+i*.21,pizz(m,.35),.34) for i,m in enumerate((38,45,42,45,38,45,42)) if T[13]+i*.21<B2-.05]; [add(MU,T[13]+.1+i*.21,xyl(m),.11,.3) for i,m in enumerate((74,78,81,78,74,78)) if T[13]+.1+i*.21<B2-.05]
def rattle(n,d,g,t0,p=0):
    for i in range(n): x=TT(.07); k=rng.uniform(900,2100); add(FX,t0+rng.uniform(0,d),(np.sin(2*np.pi*k*x)+.6*np.sin(2*np.pi*k*1.53*x)+.3*np.sin(2*np.pi*k*2.7*x))*np.exp(-x*rng.uniform(60,110)),g*rng.uniform(.5,1),p+rng.uniform(-.25,.25))
def creak(d): x=TT(d); p=np.cumsum(70+45*np.sin(2*np.pi*1.0*x))/SR; return filt(np.sign(np.sin(2*np.pi*p))*(rng.random(len(x))*.5+.5),[500,1900],'band')*np.sin(np.pi*x/d)
def swell(fr,d): x=TT(d); u=x/d; return fade(sum(np.sin(2*np.pi*fr*r_*x*(1+.03*u)+r_) for r_ in(1,1.06,1.5,2.13,2.9))*np.sin(np.pi*u**.6)*.3,.01,.2)
step=lambda g=1:(thud(58,.3)+.5*filt(nz(.3),[300,1500],'band')*np.exp(-TT(.3)*18))*g
def bonk(g=1,fr=190): x=TT(.30); return (np.sin(2*np.pi*(fr*x+2*(1-np.exp(-x*50))))*np.exp(-x*17)+.5*np.sin(2*np.pi*fr*2.7*x)*np.exp(-x*40)+.5*filt(nz(.30),[300,2500],'band')*np.exp(-x*60))*g
def clang(fr=520,d=.9): x=TT(d); return sum(np.sin(2*np.pi*fr*r_*x+r_)*np.exp(-x*(3.5+2*i))/(1+.5*i) for i,r_ in enumerate((1,1.48,2.12,2.83,3.9,5.1)))*fade(np.ones(len(x)),.001)
def boing(): x=TT(.55); return fade(np.sin(2*np.pi*np.cumsum(210+170*np.exp(-x*5)*np.sin(2*np.pi*12*x))/SR)*np.exp(-x*5),.004)
add(FX,0,creak(.9),.22,-.2); add(FX,.15,thud(40,.9),.7)
for x,g in((B1,1.0),(B2,1.0)): add(FX,x,bonk(),.95*g); add(FX,x+.02,boing(),.22*g); add(FX,x+.03,thud(70,.3),.5)
add(FX,B2,clang(430),.30); add(FX,T[2]-.45,filt(nz(.25),[800,5000],'band')*np.sin(np.pi*np.linspace(0,1,int(.25*SR))),.12)
[add(FX,x,thud(150,.10),.34,.1*(-1)**i) for i,x in enumerate(np.arange(T[3]-.05,T[4]-.12,.172))]; [add(FX,x,thud(62,.2),.55) for x in np.arange(T[3]+.02,HT-.1,.345)]
add(FX,HT,clang(660,1.2),.40); add(FX,HT,bonk(1,240),.7); add(FX,HT+.03,boing(),.20); [add(FX,HT+.25+i*.6,creak(.3),.05) for i in range(2)]
[add(FX,x,thud(150,.10),.36) for x in np.arange(T[5]-.05,T[5]+.5,.172)]; add(FX,STEP,click(),.5); add(FX,STEP+.02,whoosh(.40,500,4000),.5)
rl=CR-STEP; x=TT(rl); ro=fade(filt(nz(rl)[:len(x)],[120,900],'band')*(.6+.4*np.sign(np.sin(2*np.pi*(18*x+9*x*x)))),.05,.03); add(FX,STEP+.04,ro,.65); add(FX,T[6]+.45,fade(np.sin(2*np.pi*np.cumsum(np.linspace(950,420,int(.85*SR)))/SR)*(1+.0*TT(.85)),.05,.2),.07)
add(FX,CR,thud(42,.8),1.3); add(FX,CR,filt(nz(.7),[200,5000],'band')*np.exp(-TT(.7)*7),.55); [add(FX,CR+rng.uniform(0,.75)**1.3,clang(rng.uniform(380,1500),rng.uniform(.3,.8)),rng.uniform(.10,.26),rng.uniform(-.7,.7)) for _ in range(13)]; rattle(26,.9,.13,CR+.05); [add(FX,CR+.05+i*.11,thud(rng.uniform(80,200),.15),.5,rng.uniform(-.6,.6)) for i in range(7)]
w_=0
for i in range(26): w_+=.105*.945**i; add(FX,CR+.72+w_,clang(880,.12),.055*(1-i/30),.3)      # a pan that will not stop
add(FX,T[8]+.28,creak(.35),.07,.2); [add(FX,T[9]+.05+i*.35,clang(rng.uniform(500,900),.35),.08,rng.uniform(-.5,.5)) for i in range(3)]; rattle(8,.9,.05,T[9]+.1); add(FX,T[9]+1.1,thud(40,.9),.9)
[add(FX,T[10]+.1+i*.52,thud(50,.22),.55) for i in range(5)]; add(FX,T[10]+.8,creak(1.5),.16,.4)
add(FX,T[11]-.1,clang(980,.8),.07); [add(FX,T[13]+.05+i*.30,thud(66,.2),.40,.2) for i in range(5)]
WH+=np.stack([fftconvolve(WW[:,i],IR2[:,i])[:N] for i in(0,1)],1)*.55
IRt=TT(.6); IR=filt(nz(.6),4500)*np.exp(-IRt*9); IR/=np.sqrt((IR**2).sum())
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); duck=1-.45*np.clip(env*14,0,1); rev=fftconvolve(V,IR)[:N]*.09
X=MU*duck[:,None]*.8+FX*.5+WH*(.6+.4*duck[:,None])*1.25+(V+rev)[:,None]; X+=np.stack([fftconvolve(FX[:,i],IR)[:N] for i in(0,1)],1)*.12
X=np.tanh(X*1.2); X/=np.abs(X).max()/.9; e=int(.03*SR); X[-e:]*=np.linspace(1,0,e)[:,None]; wavfile.write('mix.wav',SR,(X*32767).astype(np.int16)); r=lambda a:round(float(np.sqrt((a**2).mean())),3); print(D,'voice',r(V),'music',r(MU*.8),'fx',r(FX*.5),'whistle',r(WH),'all',r(X))
