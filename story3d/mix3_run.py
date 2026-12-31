import numpy as np,json
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.io import wavfile
TL=json.load(open('e/tl.json')); L=TL['L']; D=TL['D']; T=[o['t'] for o in L]; E=[o['t']+o['d'] for o in L]; SR=48000; N=int(D*SR); rng=np.random.default_rng(2)
v=resample_poly(wavfile.read('e/voice.wav')[1].astype(float),2,1); V=np.zeros(N); V[:min(N,len(v))]=v[:N]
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



t=TT(D); saw=lambda fr,p=0: 2*((fr*t+p)%1)-1
moving=np.interp(t,[0,T[2]+.5,T[2]+.9,T[3]-.95,T[3]-.8,T[4]-.65,T[4]-.55,E[6]+.4,E[6]+.7,T[15]-.8,T[15]-.6,T[18]-.45,T[18]-.3,D],[0,0,1,1,0,.3,0,0,1,1,0,0,.8,.8])
MU+=((filt(saw(48)+saw(48.4,.4)+.6*saw(96.3),260)*.16+filt(nz(D)[:N],300)*.12)*moving)[:N,None]
ten=np.interp(t,[0,T[3],T[4],T[6],T[7],T[9],T[12],T[15],T[16],T[17],D],[.25,.2,.45,.7,.35,.7,1,.6,1,1,.7]); dr=filt(saw(36.7)+saw(36.95,.3)+saw(55.1,.6),170)*.20
cl_=sum(np.sin(2*np.pi*f(q_)*t*(1+.002*np.sin(2*np.pi*(.11+.03*k_)*t))+k_) for k_,q_ in enumerate((74,75,81,82)))*.03; tr=.6+.4*np.sin(2*np.pi*4*t)
MU[:,0]+=(dr*ten+cl_*tr*np.maximum(0,ten-.3))[:N]; MU[:,1]+=(dr*ten+cl_*(1.2-tr)*np.maximum(0,ten-.3))[:N]
def ding(m=84): x=TT(1.6); w=2*np.pi*f(m)*x; return fade((np.sin(w)+.5*np.sin(2.01*w)*np.exp(-x*3)+.25*np.sin(3.98*w)*np.exp(-x*7))*np.exp(-x*2.6),.002,.3)
def slide(d): x=nz(d); u=np.linspace(0,1,len(x)); return filt(x,[200,1800],'band')*np.sin(np.pi*u)**.6*.6+filt(np.sign(np.sin(2*np.pi*70*np.arange(len(x))/SR)),300)*np.sin(np.pi*u)*.12
def rise(d): x=nz(d); u=np.linspace(0,1,len(x)); return filt(x,[400,3500],'band')*u**3
def swell(fr,d): x=TT(d); u=x/d; return fade(sum(np.sin(2*np.pi*fr*r_*x*(1+.03*u)+r_) for r_ in(1,1.06,1.5,2.13,2.9))*np.sin(np.pi*u**.6)*.3,.01,.2)
def creak(d): x=TT(d); p=np.cumsum(70+45*np.sin(2*np.pi*1.0*x))/SR; return filt(np.sign(np.sin(2*np.pi*p))*(rng.random(len(x))*.5+.5),[500,1900],'band')*np.sin(np.pi*x/d)
# muzak that sinks out of tune
def vib(m,d,det=0): x=TT(d); w=2*np.pi*f(m+det)*x; return fade(np.sin(w)*np.exp(-x*3)*(1+.3*np.sin(2*np.pi*5*x))+.3*np.sin(3.98*w)*np.exp(-x*9),.002,.1)
TUNE=[76,79,84,83,79,76,77,81,86,84,81,77]; q=.21
for i in range(int((T[6]+.4)/q)):
    x=i*q; det=-.9*max(0,(x-T[4])/(T[6]+.4-T[4]))**1.5
    if i%8 not in(3,7): add(MU,x,vib(TUNE[i%12],.8,det),.075,.3*(-1)**i)
    if i%4==0: add(MU,x,vib([52,57,53,55][(i//4)%4],.8,det),.16)
for i in range(int((D-T[17])/.42)): add(MU,T[17]+i*.42,vib(TUNE[i%12]-12,1.0,-.35*(i%3)),.11,.2*(-1)**i)
add(FX,T[2]+.40,click(),1.0); add(FX,T[2]+.42,ding(79)[:int(.25*SR)]*np.linspace(1,0,int(.25*SR)),.22); add(FX,T[2]+.55,thud(48,.5),.6)
for a in(T[3]-.90,T[4]-.68,T[15]-.62): add(FX,a,ding(84 if a<T[9] else 77),.34)
add(FX,T[3]-.80,slide(.75),.40); add(FX,T[4]-1.22,slide(.5),.35); add(FX,T[4]-.60,slide(.72),.40); add(FX,E[6]-.15,slide(.55),.42); add(FX,E[6]+.38,thud(65,.4),.8); add(FX,T[15]-.52,slide(.95),.45)
for a in np.arange(T[4]-.2,T[6]+.1,1.309): add(FX,a,creak(.6),.16,-.15); add(FX,a+.65,creak(.5),.11,-.15)
bz=TT(.42); BZ=fade(filt(np.sign(np.sin(2*np.pi*233*bz))+np.sign(np.sin(2*np.pi*311*bz)),1800),.01,.03); add(FX,T[7]-.62,BZ,.20); add(FX,T[7]-.12,BZ,.13)
add(FX,T[6]+.1,rise(1.2),.16,.2)
for a in(T[9]+.2,T[10]-.05,T[10]+.7,T[11]-.35,T[11]+.45,T[12]-.2,T[12]+.45): add(FX,a,thud(50,.35),.55); add(FX,a+.22,thud(46,.3),.35)
add(FX,T[11]-.55,rise(.55),.16,-.5); add(FX,T[11]-.02,swell(233,1.7),.30,-.3); add(FX,T[12]+.42,swell(329,1.6),.34); add(FX,T[12]+.42,thud(36,1.2),.9)
vb=TT(.45); VB=fade(filt(np.sign(np.sin(2*np.pi*155*vb)),700),.02,.05); [add(FX,T[13]-.05+i*.62,VB,.16,.2) for i in range(3)]; [add(FX,T[13]+i*.62,vib(m_,.35),.08,.2) for i,m_ in enumerate((88,91,88))]
br=filt(nz(1.2),[600,2600],'band')*np.sin(np.pi*np.linspace(0,1,int(1.2*SR)))**2; add(FX,T[14]+.75,br,.30,.35)
add(FX,T[16]+.30,rise(.35),.2); add(FX,T[16]+.62,swell(277,1.5),.36); add(FX,T[16]+.62,thud(34,1.5),1.2); add(FX,T[18]-.42,thud(42,.8),.7); add(FX,T[18]+.05,ding(72),.22); add(FX,E[18]-.05,click(),1.0)
for w_,mode in(('X','spk'),('M','ph'),('C','low')):
    o=next(o for o in L if o['who']==w_); a_,b_=int(o['t']*SR),int((o['t']+o['d'])*SR)+1500; z=V[a_:b_].copy()
    if mode=='spk': V[a_:b_]=np.tanh(filt(z,[450,3400],'band')*2.6)*.55; add(FX,o['t']+.09,filt(z,[500,3000],'band'),.35)
    if mode=='ph': V[a_:b_]=np.tanh(filt(z,[500,3200],'band')*3)*.5
    if mode=='low': V[a_:b_]*=1.15; add(FX,o['t'],resample_poly(z,3,2),.42); add(FX,o['t']-.02,filt(rng.standard_normal(len(z)),[1500,6000],'band')*np.convolve(np.abs(z),np.ones(900)/900,'same'),.35)
IRt=TT(1.1); IR=filt(nz(1.1),5000)*np.exp(-IRt*5); IR/=np.sqrt((IR**2).sum())
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); duck=1-.6*np.clip(env*14,0,1)
rev=fftconvolve(V,IR)[:N]*.10; X=MU*duck[:,None]*.60+FX*.62+(V+rev)[:,None]*1.0
X+=np.stack([fftconvolve(FX[:,i],IR)[:N] for i in(0,1)],1)*.28; X=np.tanh(X*1.25); X/=np.abs(X).max()/.9; e=int(.02*SR); X[-e:]*=np.linspace(1,0,e)[:,None]
wavfile.write('e/mix.wav',SR,(X*32767).astype(np.int16)); r=lambda a,s=None:round(float(np.sqrt((a**2).mean())),3); print(D,r(V),r(MU*.4),r(FX*.55),r(X))
