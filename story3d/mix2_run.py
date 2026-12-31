import numpy as np,json
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.io import wavfile
TL=json.load(open('s/tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E=[o['t']+o['d'] for o in L]; SR=48000; N=int(D*SR); rng=np.random.default_rng(2)
v=resample_poly(wavfile.read('s/voice.wav')[1].astype(float),2,1); V=np.zeros(N); V[:min(N,len(v))]=v[:N]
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


# ---- dread: drone, wind, slow heart, a music box that goes out of tune
t=TT(D); lf=1+.25*np.sin(2*np.pi*.07*t)
def saw(fr,p=0): return 2*((fr*t+p)%1)-1
dr=filt(saw(36.7)+saw(36.9,.3)+saw(55.1,.6)+.5*saw(73.6),160)*lf*.22
hi=np.interp(t,[0,T[4],T[6],T[10],T[11],T[12],T[14]+.8,T[15]+.7,T[16],D-1.2,D],[.0,.15,.35,.25,.5,.9,1,.1,.45,.25,0]); clus=sum(np.sin(2*np.pi*f(q_)*t*(1+.002*np.sin(2*np.pi*(.11+.03*k_)*t))+k_) for k_,q_ in enumerate((74,75,80,81)))*.035*hi
tr=.6+.4*np.sin(2*np.pi*5.5*t); MU[:,0]+=(dr+clus*tr)[:N]*.9; MU[:,1]+=(dr+clus*(1.2-tr))[:N]*.9
wd=filt(nz(D)[:N],[250,900],'band')*(.5+.5*np.sin(2*np.pi*.13*t[:N]+1))**2*.10; MU[:,0]+=wd; MU[:,1]+=np.roll(wd,900)
def box(m,d=1.8,det=0): x=TT(d); w=2*np.pi*f(m+det)*x*(1+.0015*np.sin(2*np.pi*4*x)); return fade(np.sin(w)*np.exp(-x*3)+.5*np.sin(2.76*w)*np.exp(-x*7)+.2*np.sin(5.4*w)*np.exp(-x*14),.001,.2)
TUNE=[81,None,77,76,None,74,77,None,76,None,72,74,None,None,69,None]; st=.36
for i in range(int(D/st)):
    x=.1+i*st
    if T[9]+1.5<x<T[15]+.7: continue
    m_=TUNE[i%16]; slow=x>T[15]
    if m_: add(MU,x,box(m_-(1 if slow else 0),1.8,-.25*max(0,(x-T[4])/12) if not slow else -.15*(i%3)),.15,.25*(-1)**i)
hb=lambda g:(thud(52,.35)*g)
x=T[4]
while x<T[15]+.6:
    if x>T[9]+1.7 or x<T[9]+1.3: g=.22+.4*max(0,(x-T[6])/(T[14]-T[6])); add(FX,x,hb(1),g); add(FX,x+.24,hb(1),g*.6)
    x+=1.12-.35*max(0,min(1,(x-T[6])/(T[14]-T[6])))
def rise(d): x=nz(d); u=np.linspace(0,1,len(x)); return filt(x,[400,3500],'band')*u**3
def swell(fr,d): x=TT(d); u=x/d; return fade(sum(np.sin(2*np.pi*fr*r_*x*(1+.03*u)+r_) for r_ in(1,1.06,1.5,2.13,2.9))*np.sin(np.pi*u**.6)*.3,.01,.2)
def creak(d): x=TT(d); p=np.cumsum(60+50*np.sin(2*np.pi*1.1*x))/SR; return filt(np.sign(np.sin(2*np.pi*p))*(rng.random(len(x))*.5+.5),[500,1900],'band')*np.sin(np.pi*x/d)
add(FX,T[7]+.1,creak(1.1),.16,.3); add(FX,T[6]+.15,creak(.9),.10,-.3); add(FX,T[7]+1.45,thud(120,.25),.35,.2)
q0=E[9]+.12; add(FX,q0-.02,click(),1.1); add(FX,q0+.02,thud(38,1.2),.9)
add(FX,T[11]-1.0,rise(.95),.22); add(FX,T[11]-.05,thud(34,1.6),1.2); add(FX,T[11]-.05,swell(311,2.2),.30); add(FX,T[12]+.2,swell(208,2.6),.30)
def squeak(d,a): x=TT(d); u=x/d; fr=a*(1+.25*np.sin(np.pi*u)+.05*np.sin(2*np.pi*17*x)); return fade(np.sin(2*np.pi*np.cumsum(fr)/SR)*(.6+.4*np.sin(2*np.pi*31*x)),.02,.05)
S0=T[13]+.7; sp=(T[14]+.05-S0)/6; [add(FX,S0+i*sp,squeak(sp*.75,1500+170*(i%3)),.045,(i-2.5)*.12) for i in range(6)]; add(FX,T[13]-.2,filt(nz(1.2),1400)*np.sin(np.pi*np.linspace(0,1,int(1.2*SR)))**2,.5)   # breath
add(FX,T[14]+.75,rise(1.6),.25); q1=T[15]+.75; add(FX,q1,click(),1.2); add(FX,q1+.02,swell(277,1.8),.38); add(FX,q1+.02,thud(40,1.3),1.1)
[add(FX,T[16]+.1+i*.42,thud(140,.22),.5,.15*(-1)**i) for i in range(4)]
vo=next(o for o in L if o['who']=='W'); a_,b_=int(vo['t']*SR),int((vo['t']+vo['d'])*SR)+2000; w_=V[a_:b_].copy(); lo=resample_poly(w_,3,2); V[a_:b_]*=.8; add(FX,vo['t'],lo,.8); add(FX,vo['t']+.03,filt(rng.standard_normal(len(w_)),[1500,6000],'band')*np.convolve(np.abs(w_),np.ones(900)/900,'same'),1.1)
IRt=TT(1.1); IR=filt(nz(1.1),5000)*np.exp(-IRt*5); IR/=np.sqrt((IR**2).sum())
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); duck=1-.6*np.clip(env*14,0,1)
rev=fftconvolve(V,IR)[:N]*.10; X=MU*duck[:,None]*.42+FX*.55+(V+rev)[:,None]*1.0
X+=np.stack([fftconvolve(FX[:,i],IR)[:N] for i in(0,1)],1)*.28; X=np.tanh(X*1.25); X/=np.abs(X).max()/.9; e=int(.02*SR); X[-e:]*=np.linspace(1,0,e)[:,None]
wavfile.write('s/mix.wav',SR,(X*32767).astype(np.int16)); r=lambda a,s=None:round(float(np.sqrt((a**2).mean())),3); print(D,r(V),r(MU*.4),r(FX*.55),r(X))
