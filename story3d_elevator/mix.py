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
q=60/132; quiet=[(T[6]-.02,T[7]-.1),(T[11]+.05,T[16]-.1),(E[18]+.02,D)]
def on(t): return not any(x<=t<y for x,y in quiet)
CH=[(43,[59,62,66]),(40,[59,62,67]),(45,[60,64,67]),(38,[60,66,69])]; MEL=[None,74,None,71,74,None,76,None,74,None,71,None,67,69,71,None,None,72,None,76,None,79,76,None,78,None,74,None,72,None,69,66]
def org(m,d): t=TT(d); w=2*np.pi*f(m)*t; return fade(np.sin(w)+.5*np.sin(2*w)+.3*np.sin(3*w)+.2*np.sin(4*w+.4*np.sin(2*np.pi*6*t)),.006,.04)*np.exp(-t*3)
def vib(m,d=.8): t=TT(d); w=2*np.pi*f(m)*t; return fade((np.sin(w)+.25*np.sin(4*w)*np.exp(-t*12))*np.exp(-t*4)*(1+.3*np.sin(2*np.pi*6*t)),.002,.05)
def kick(): t=TT(.16); return np.sin(2*np.pi*(52*t+3.2*(1-np.exp(-t*38))))*np.exp(-t*20)
def rim(): t=TT(.06); return (np.sin(2*np.pi*1750*t)+.6*filt(nz(.06),[1800,6000],'band'))*np.exp(-t*85)
for i in range(int(D/(q/2))+1):       # elevator lounge
    t=i*q/2
    if not on(t): continue
    r_,c=CH[(i//8)%4]; p=i%8; loud=T[7]+1.6<=t<T[8]-.1
    if p in(0,3,4,6): add(MU,t,pizz(r_ if p in(0,3) else r_+7,.5),.55)
    if p in(2,5): [add(MU,t,org(m,.16),.06,(j-1)*.5) for j,m in enumerate(c)]
    if p in(0,4): add(MU,t,kick(),.38)
    if p in(2,6): add(MU,t,rim(),.13,.3)
    m=MEL[i%32]
    if m: add(MU,t,vib(m),.13 if not loud else .24,-.2); loud and add(MU,t,org(m,q*.45),.09,.3)
    add(MU,t,SHK,.05 if i%2==0 else .09,.45)
[add(MU,x,clar(m,.8),.07) for x,m in((T[13],55),(T[14],53),(T[15],51))]
t=T[20]-.02; i=0
while t<D-.05: add(MU,t,pizz([43,55,46,58,45,57,42,54][i%8],.25),.5); add(MU,t,rim(),.14,.3); t+=.105; i+=1
def click(g=1): t=TT(.12); return (np.sin(2*np.pi*180*t)*np.exp(-t*45)+.7*filt(nz(.12),[1500,6000],'band')*np.exp(-t*90))*g
def thud(fr=70,d=.4): t=TT(d); return np.sin(2*np.pi*(fr*t+3*(1-np.exp(-t*30))))*np.exp(-t*11)+.4*filt(nz(d),900)*np.exp(-t*30)
def whoosh(d,a=400,z=2500): x=nz(d); u=np.linspace(0,1,len(x)); return (filt(x,a)*(1-u)*2+filt(x,[a,z],'band')*u)*np.sin(np.pi*u)**2
def creak(d,f0=300,f1=520): t=TT(d); fr=np.interp(t,[0,d],[f0,f1])*(1+.04*np.sin(2*np.pi*7*t)); p=np.cumsum(fr)/SR; return fade(filt(np.sign(np.sin(2*np.pi*p))*(.5+.5*np.sin(2*np.pi*31*t)),[500,3000],'band'),.05,.08)
def bell(m): t=TT(1.2); return fade(sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(3+k))/k for k in(1,2.76,5.4)),.001)
def boing(): t=TT(.5); return fade(np.sin(2*np.pi*np.cumsum(220+160*np.exp(-t*6)*np.sin(2*np.pi*13*t))/SR)*np.exp(-t*6),.004)
def beep(m,d=.12): t=TT(d); return fade(np.sin(2*np.pi*f(m)*t)+.3*np.sin(6*np.pi*f(m)*t),.004,.02)
def dingdong(t0,g=.10): [add(FX,t0+i*.28,bell(m),g) for i,m in enumerate((76,72,79))]
def pop(): t=TT(.09); return fade(np.sin(2*np.pi*np.cumsum(np.linspace(380,1100,len(t)))/SR),.003,.02)*np.exp(-t*18)
def wheels(d): return fade(filt(nz(d),[300,1500],'band')*(.55+.45*np.sign(np.sin(2*np.pi*11*TT(d)))),.08,.12)
def step(g=.3): return thud(105,.16)*g
def toot(d=.5,f0=95,g=1): t=TT(d); u=t/d; fr=f0*(1+.35*u-.5*u*u+.05*np.sin(2*np.pi*9*t)); ph=np.cumsum(fr)/SR; x=np.sign(np.sin(2*np.pi*ph))*(.35+.65*np.abs(np.sin(2*np.pi*ph*.5)))+.5*nz(d)[:len(t)]; return fade(filt(x,[110,1100],'band'),.01,.12)*(1-.4*u)*g
def drip(): t=TT(.07); return fade(np.sin(2*np.pi*np.cumsum(np.linspace(1300,700,len(t)))/SR),.003,.02)
def pant(d=.22,up=1): return filt(nz(d),[700,2600] if up else [500,1700],'band')*np.sin(np.pi*np.linspace(0,1,int(d*SR)))**1.5
[add(FX,x,step(),1) for x in np.arange(.27,T[1]-.08,1/2.35)]; [add(FX,.05+i*.38,pant(.2,i%2),.16) for i in range(5)]; add(FX,0,whoosh(.16),.15)
add(FX,T[1]-.06,whoosh(.14),.15); add(FX,T[2]-.05,pop(),.3); add(FX,E[2],bell(84),.05)
[add(FX,T[3]+i*.2,pant(.17,i%2),.28) for i in range(10)]; [add(FX,T[3]+.3+i*.43,drip(),.06,.3*(-1)**i) for i in range(4)]
add(FX,T[4]-.1,whoosh(.9,250,1700),.22); add(FX,E[4],bell(91),.05)
add(FX,T[6]-.02,whoosh(.16),.25); add(FX,T[6]+.16,thud(85,.25),.5); add(FX,T[6]+.16,click(),.3)
[add(FX,x,step(.25)) for x in np.arange(T[7]+.1,T[7]+1.6,1/1.9)]; [add(FX,x,creak(.12,500,620),.03) for x in(T[7]+.5,T[7]+1.0)]; add(FX,T[7]+1.60,click(),.35)
[add(FX,T[8]+.55+i*.52,tick(1500 if i%2 else 1900),.12) for i in range(4)]
[add(FX,x,thud(115,.14),.28) for x in np.arange(T[9]-.02,T[10]-.1,1/4.4)]; add(FX,T[9]+.30,boing(),.05)
add(FX,T[10]+.58,bell(76),.09); add(FX,T[10]+.62,whoosh(.4,300,1500),.3); add(FX,T[10]+1.05,fade(filt(nz(1.5),[300,1800],'band'),.25,.6),.16); add(FX,T[10]+1.55,pop(),.3)
add(FX,T[11]-.05,whoosh(.12),.2); add(FX,T[12]-.02,creak(.14,420,500),.05); add(FX,T[12]+.56,creak(.14,500,420),.06)
add(FX,T[13]-.05,thud(60,.5),.3); add(FX,E[13]+.01,toot(.20,120),.16)
add(FX,T[14]-.1,fade(filt(nz(T[15]-T[14]),[200,900],'band'),.1,.15),.12); [add(FX,T[14]+i*.16,beep(72+i,.06),.045) for i in range(9)]; add(FX,T[14]+.1,toot(1.15,85),.18)
add(FX,T[15]-.06,bell(79),.07); [add(FX,T[15]+.45+i*.13,drip(),.05,(i-1)*.5) for i in range(3)]; add(FX,E[15]+.06,creak(.12,900,1000),.03)
add(FX,T[16]-.28,whoosh(.15),.2); add(FX,T[17]+.36,beep(88,.07),.10); add(FX,T[17]+.46,beep(93,.10),.10); add(FX,E[17]+.03,click(),.3)
[add(FX,x,step(.25)) for x in np.arange(T[18]+.05,T[18]+.95,.31)]; add(FX,T[18]+.98,whoosh(.18),.22); [add(FX,T[18]+1.15+i*.07,glock(m,.7),.07) for i,m in enumerate((79,83,86))]
add(FX,E[19]+.10,toot(.34,110),.42); add(FX,T[20]-.17,boing(),.14)
[add(FX,x,step(.42)) for x in np.arange(T[20]-.02,D-.03,1/7.5)]; add(FX,T[20]-.03,fade(np.sin(2*np.pi*np.cumsum(np.linspace(900,300,int(.7*SR)))/SR),.02,.1),.06)
IRt=TT(.5); IR=filt(nz(.5),5000)*np.exp(-IRt*11); IR/=np.sqrt((IR**2).sum())
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); duck=1-.55*np.clip(env*14,0,1)
rev=fftconvolve(V,IR)[:N]*.05; X=MU*duck[:,None]*.31+FX*.55+(V+rev)[:,None]*1.0
X+=np.stack([fftconvolve(FX[:,i],IR)[:N] for i in(0,1)],1)*.10; X=np.tanh(X*1.25); X/=np.abs(X).max()/.9; e=int(.02*SR); X[-e:]*=np.linspace(1,0,e)[:,None]
wavfile.write('mix.wav',SR,(X*32767).astype(np.int16)); r=lambda a,s=None:round(float(np.sqrt((a**2).mean())),3); print(D,r(V),r(MU*.4),r(FX*.75),r(X))
