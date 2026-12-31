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
q=60/126; quiet=[(T[13]+.5,T[15]-.05),(T[16]+.55,T[18]-.15),(T[20]+.95,T[21]+.1),(T[21]+1.05,T[22]-.05)]
def on(t): return not any(x<=t<y for x,y in quiet)
CH=[(41,[60,65,69]),(38,[60,65,69]),(43,[58,62,67]),(36,[58,64,67])]; MEL=[72,72,None,69,None,72,77,None,74,None,72,69,None,65,None,None,70,70,None,67,None,70,74,None,72,None,76,79,None,76,72,None]
def org(m,d): t=TT(d); w=2*np.pi*f(m)*t; return fade(np.sin(w)+.5*np.sin(2*w)+.35*np.sin(3*w)+.2*np.sin(4*w+.4*np.sin(2*np.pi*6*t)),.006,.04)*np.exp(-t*3)
def kick(): t=TT(.16); return np.sin(2*np.pi*(52*t+3.2*(1-np.exp(-t*38))))*np.exp(-t*20)
def rim(): t=TT(.06); return (np.sin(2*np.pi*1750*t)+.6*filt(nz(.06),[1800,6000],'band'))*np.exp(-t*85)
for i in range(int(D/(q/2))+1):       # airport bossa
    t=i*q/2
    if not on(t): continue
    r_,c=CH[(i//8)%4]; p=i%8
    if p in(0,3,4,7): add(MU,t,pizz(r_ if p in(0,7) else r_+7,.5),.52)
    if p in(1,3,6): [add(MU,t,org(m,.16),.055,(j-1)*.5) for j,m in enumerate(c)]
    if p in(0,4): add(MU,t,kick(),.40)
    if i%16 in(0,3,6,10,13): add(MU,t,rim(),.12,.3)
    m=MEL[i%32]
    if m: add(MU,t,org(m,q*.42),.075,-.2); (i//32)%2 and add(MU,t,glock(m+12),.05,.35)
    add(MU,t,SHK,.05 if i%2==0 else .09,.45)
[add(MU,x,clar(m,.7),.09) for x,m in((T[14],65),(T[14]+.6,63),(E[16]+.05,60),(E[16]+.35,58),(E[16]+.65,53))]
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
add(FX,0,fade(filt(nz(T[9]),500),.3,.3),.05); dingdong(.02,.07)
[add(FX,x,thud(150,.1),.18) for x in np.arange(.15,1.1,.285)]
add(FX,1.10,whoosh(.18),.25); add(FX,T[1]-.05,whoosh(.16),.18)
add(FX,T[3]+.05,thud(80,.3),.35); add(FX,T[3]+.80,beep(88),.10); add(FX,T[3]+.96,beep(88),.10); add(FX,T[3]+1.55,beep(81,.3),.10)
for j in(0,1): add(FX,T[4]+.12+.32*j,creak(.18,500,900),.06,-.2); add(FX,T[4]+.32+.32*j,pop(),.35,-.1)
add(FX,T[5]-.02,beep(84,.08),.09); add(FX,T[5]+.09,beep(91,.2),.09)
c_=T[6]+.62; add(FX,c_-.28,whoosh(.28,500,3500),.4); add(FX,c_,thud(120,.2),.6); add(FX,c_,click(),.55); add(FX,c_+.03,boing(),.10)
add(FX,T[7]-.05,whoosh(.15),.2); add(FX,T[8]-.04,creak(.12,600,500),.04)
bl_=wheels(T[11]-T[9]-.9); add(FX,T[9]-.05,bl_,.08); add(FX,T[9]-.02,thud(75,.3),.35)
add(FX,T[10]+.05,whoosh(.35,300,1800),.35); add(FX,T[10]+.60,fade(np.sin(2*np.pi*60*TT(1.9))+.5*np.sin(2*np.pi*120*TT(1.9))+.25*np.sin(2*np.pi*(900+500*np.sin(2*np.pi*1.1*TT(1.9)))*TT(1.9)*0+2*np.pi*1200*TT(1.9))*.2,.05,.1),.035); [add(FX,T[10]+.65+i*.3,beep(96+2*(i%2),.05),.05,.3*(-1)**i) for i in range(6)]
add(FX,T[11]-.03,whoosh(.25,600,4000),.35); [add(FX,T[11]+.22+i*.143,beep(m,.09),.06) for i,m in enumerate((84,88,91,96))]
add(FX,T[12]-.05,whoosh(.15),.25); add(FX,T[13]+.55,creak(.12,900,1100),.05); add(FX,T[13]+.95,click(),.35)
add(FX,T[15]-.08,fade(sum(np.sin(2*np.pi*f(m)*TT(.8))*np.exp(-TT(.8)*4) for m in(77,81,84,89)),.05,.2),.05); add(FX,T[15]-.1,whoosh(.3,800,4000),.3)
x=T[15]
while x<T[17]-.35:
    fst=x>=T[16]-.05; add(FX,x,boing(),.10); add(FX,x,thud(95,.2),.45); add(FX,x,creak(.12,380,250),.07); x+=1/(5.2 if fst else 2.6)
eng=lambda d:fade(filt(nz(d),[150,900],'band')*1.3+.25*np.sin(2*np.pi*np.linspace(420,360,int(d*SR))*TT(d)),.08,.15)
add(FX,T[18]-.12,eng(.8),.32); add(FX,T[18]+.60,creak(.16,1400,900),.09); add(FX,T[18]+.66,bell(79),.10); add(FX,T[18]+.62,wheels(T[20]-T[18]+.2),.07)
add(FX,T[19]-.07,whoosh(.14),.2); add(FX,T[19]+.96,whoosh(.14),.2)
add(FX,T[20]+.30,whoosh(.45,300,3000),.3); add(FX,T[20]+.34,fade(np.sin(2*np.pi*np.cumsum(np.linspace(400,1200,int(.4*SR)))/SR),.02,.05),.05); [add(FX,T[20]+.70+i*.06,glock(m,.8),.08) for i,m in enumerate((77,81,84,89))]
for t0,t1 in((T[21]-.12,T[22]-.12),(T[22]-.10,D-.05)): [add(FX,x,thud(135,.12),.24) for x in np.arange(t0+.05,t1,.217)]
[add(FX,T[21]+.35+i*.16,clar(m,.3),.10) for i,m in enumerate((65,64,63))]
[add(FX,E[22]+.06+i*.09,glock(m),.12) for i,m in enumerate((77,81,84,89,93))]
IRt=TT(.5); IR=filt(nz(.5),5000)*np.exp(-IRt*11); IR/=np.sqrt((IR**2).sum())
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); duck=1-.55*np.clip(env*14,0,1)
rev=fftconvolve(V,IR)[:N]*.05; X=MU*duck[:,None]*.31+FX*.55+(V+rev)[:,None]*1.0
X+=np.stack([fftconvolve(FX[:,i],IR)[:N] for i in(0,1)],1)*.10; X=np.tanh(X*1.25); X/=np.abs(X).max()/.9; e=int(.02*SR); X[-e:]*=np.linspace(1,0,e)[:,None]
wavfile.write('mix.wav',SR,(X*32767).astype(np.int16)); r=lambda a,s=None:round(float(np.sqrt((a**2).mean())),3); print(D,r(V),r(MU*.4),r(FX*.75),r(X))
