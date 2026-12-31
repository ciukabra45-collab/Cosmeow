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
q=60/112; quiet=[(E[13]+.05,T[17]-.3),(T[19]+.75,T[22]-.45),(T[22]-.05,T[24]-.2)]      # music holds its breath
def on(t): return not any(a<=t<b for a,b in quiet)
CH=[(38,[57,62,65]),(38,[57,62,65]),(43,[58,62,67]),(45,[57,61,64])]; MEL=[74,None,77,76,74,None,69,None,74,None,77,79,81,None,77,None,79,None,82,81,79,None,74,None,73,None,76,79,77,76,73,None]
for i in range(int(D/(q/2))+1):
    t=i*q/2
    if not on(t): continue
    r,c=CH[(i//8)%4]
    if i%4==0: add(MU,t,pizz(r+(7 if i%8==4 else 0),.6),.5)
    if i%4==2: [add(MU,t,pizz(m,.3),.13,(j-1)*.4) for j,m in enumerate(c)]
    m=MEL[i%32]
    if m: add(MU,t,clar(m-12,q*.45),.10,-.2); (i//32)%2 and add(MU,t,glock(m+12),.06,.35)
    add(MU,t,SHK,.05 if i%2==0 else .10,.4)
for t in np.arange(E[13]+.1,T[17]-.4,.12): add(MU,t,pizz(50+(int(t*8)%2),.14),.10,.2*(-1)**int(t*9))     # scared strings
def click(g=1): t=TT(.12); return (np.sin(2*np.pi*180*t)*np.exp(-t*45)+.7*filt(nz(.12),[1500,6000],'band')*np.exp(-t*90)+.35*np.sin(2*np.pi*2300*t)*np.exp(-t*60))*g
def thud(fr=70,d=.4): t=TT(d); return np.sin(2*np.pi*(fr*t+3*(1-np.exp(-t*30))))*np.exp(-t*11)+.4*filt(nz(d),900)*np.exp(-t*30)
def whoosh(d,a=400,z=2500): x=nz(d); u=np.linspace(0,1,len(x)); return (filt(x,a)*(1-u)*2+filt(x,[a,z],'band')*u)*np.sin(np.pi*u)**2
def seal(): t=TT(.18); return filt(nz(.18),[300,1800],'band')*np.exp(-((t-.05)/.035)**2)+.6*np.sin(2*np.pi*95*t)*np.exp(-t*30)
def hum(d): t=TT(d); return fade(np.sin(2*np.pi*100*t)+.5*np.sin(2*np.pi*200*t)+.25*np.sin(2*np.pi*300*t)+.25*filt(nz(d)[:len(t)],400),.3,.3)
add(FX,0,hum(D),.018)
def shut(t0,t1,slam=0): add(FX,t0,whoosh(t1-t0,300,1200),.12); add(FX,t1-.04,thud(60 if slam else 75),.8 if slam else .4); add(FX,t1-.05,seal(),.5); slam and [add(FX,t1+.03+i*.05,tick(1800+400*i),.10,.3) for i in range(5)]
def opn(t): add(FX,t,seal(),.7); add(FX,t+.05,whoosh(.45,500,2500),.16); [add(FX,t+.35+i*.06,tick(2100+300*(i%3)),.06,-.4) for i in range(4)]
shut(T[2]+.35,E[2]+.22); opn(T[3]+.45); add(FX,T[8]+.02,click(),.4); add(FX,T[8]+.98,click(),.8); add(FX,T[9]+.92,click(),.8); add(FX,T[10]-.06,click(),.7)
add(FX,T[11],filt(nz(.4),[1500,7000],'band')*np.linspace(1,0,int(.4*SR))*(np.sin(2*np.pi*22*TT(.4))>0),.10)     # paper list
KN=[T[14]-.80,T[14]-.55,E[14]+.02]; [add(FX,k,thud(88,.35),1.0) for k in KN]; [add(FX,k+.03,tick(520),.2) for k in KN]
for i in range(5): add(FX,T[17]-.45+i*.33,thud(110,.2),.16+.05*i,.7-.1*i)
t=TT(.9); add(FX,T[4]-.02,fade(np.sin(2*np.pi*np.cumsum(np.interp(t,[0,.1,.9],[300,900,880]))/SR)*np.exp(-t*7),.005),.10)
add(FX,T[19]+.10,whoosh(.5,600,4000),.5); shut(T[19]+.6,T[19]+.90,1); opn(T[20]+.0); add(FX,T[22]-.42,click(),1.0); [add(FX,T[22]-.36+i*.05,glock(m,1.1),.09,(-1)**i*.3) for i,m in enumerate((81,86,90))]
[add(FX,x,sum(np.sin(2*np.pi*fr*TT(.05))*np.exp(-TT(.05)*70) for fr in(4200,4700)),.03,.5*(-1)**i) for i,x in enumerate(np.arange(T[23]-.55,T[23]-.05,.12))]     # crickets
shut(T[23]+.75,T[24]-.55); [add(FX,E[24]+.02+i*.07,glock(m),.12) for i,m in enumerate((74,78,81))]
IRt=TT(.5); IR=filt(nz(.5),5000)*np.exp(-IRt*11); IR/=np.sqrt((IR**2).sum())
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); duck=1-.55*np.clip(env*14,0,1)
rev=fftconvolve(V,IR)[:N]*.05; X=MU*duck[:,None]*.40+FX*.75+(V+rev)[:,None]*1.0
X+=np.stack([fftconvolve(FX[:,i],IR)[:N] for i in(0,1)],1)*.10; X=np.tanh(X*1.25); X/=np.abs(X).max()/.9; e=int(.02*SR); X[-e:]*=np.linspace(1,0,e)[:,None]
wavfile.write('mix.wav',SR,(X*32767).astype(np.int16)); r=lambda a,s=None:round(float(np.sqrt((a**2).mean())),3); print(D,r(V),r(MU*.4),r(FX*.75),r(X))
