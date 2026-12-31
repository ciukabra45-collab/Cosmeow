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
q=60/118; quiet=[(T[12]-.15,T[13]-.05),(T[16]-.1,T[17]-.1),(T[19]-.05,T[21]-.15),(T[23]+.15,T[24]+.5)]      # music holds its breath
def on(t): return not any(x<=t<y for x,y in quiet)
CH=[(43,[59,62,67]),(40,[59,64,67]),(45,[60,64,69]),(38,[60,62,66])]; MEL=[71,None,74,None,79,78,76,74,76,None,71,None,67,None,None,69,72,None,76,None,81,79,76,72,74,None,78,81,79,78,74,None]; STR=T[21]-.1
for i in range(int(D/(q/2))+1):
    t=i*q/2
    if not on(t): continue
    r,c=CH[(i//8)%4]; hot=t>=STR
    if i%4==0: add(MU,t,pizz(r+(7 if i%8==4 else 0),.6),.55)
    if i%4==2: [add(MU,t,pizz(m,.3),.14,(j-1)*.4) for j,m in enumerate(c)]
    if hot: [add(MU,t+j*.012,pizz(m+12,.35),.12 if i%2 else .07,.3*(j-1)) for j,m in enumerate(c)]     # little guitar strum for the holiday
    m=MEL[i%32]
    if m: add(MU,t,clar(m-(0 if hot else 12),q*.45),.09,-.2); (i//32)%2 and add(MU,t,glock(m+12),.05,.35)
    add(MU,t,SHK,.05 if i%2==0 else .10,.4)
for j,(x,m) in enumerate(((T[17],67),(T[17]+.6,71),(T[17]+1.2,69),(T[17]+1.8,64))): add(MU,x,clar(m,.8),.07)
for j,(x,m) in enumerate(((E[19]+.05,60),(E[19]+.35,59),(E[19]+.65,55))): add(MU,x,clar(m,.5),.12); add(MU,x,glock(m+12),.05,.3)     # oh
def click(g=1): t=TT(.12); return (np.sin(2*np.pi*180*t)*np.exp(-t*45)+.7*filt(nz(.12),[1500,6000],'band')*np.exp(-t*90))*g
def thud(fr=70,d=.4): t=TT(d); return np.sin(2*np.pi*(fr*t+3*(1-np.exp(-t*30))))*np.exp(-t*11)+.4*filt(nz(d),900)*np.exp(-t*30)
def whoosh(d,a=400,z=2500): x=nz(d); u=np.linspace(0,1,len(x)); return (filt(x,a)*(1-u)*2+filt(x,[a,z],'band')*u)*np.sin(np.pi*u)**2
def creak(d,f0=300,f1=520): t=TT(d); fr=np.interp(t,[0,d],[f0,f1])*(1+.04*np.sin(2*np.pi*7*t)); p=np.cumsum(fr)/SR; return fade(filt(np.sign(np.sin(2*np.pi*p))*(.5+.5*np.sin(2*np.pi*31*t)),[500,3000],'band'),.05,.08)
def bell(m): t=TT(1.2); return fade(sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(3+k))/k for k in(1,2.76,5.4)),.001)
def boing(): t=TT(.5); return fade(np.sin(2*np.pi*np.cumsum(220+160*np.exp(-t*6)*np.sin(2*np.pi*13*t))/SR)*np.exp(-t*6),.004)
# birds and street
for x in np.arange(.2,T[13]-1,1.7): [add(FX,x+j*.11,fade(np.sin(2*np.pi*np.cumsum(np.linspace(3200+300*j,4100,int(.07*SR)))/SR),.01,.03),.018,.7*(-1)**int(x)) for j in range(3)]
[add(FX,x,thud(140,.12),.22) for x in np.arange(.35,2.6,.698)]; [add(FX,.75+i*.21,thud(170,.1),.16,-.5) for i in range(4)]     # foot tap, steps
add(FX,T[1]+.70,creak(.22,420,300),.09,.3); add(FX,T[2]-.05,whoosh(.2),.3); add(FX,T[3]+.0,creak(.35),.06,.2); add(FX,T[5]+.1,creak(.4,260,400),.07,.2)
add(FX,T[6]-.12,click(),.7); add(FX,T[6]-.05,whoosh(.4,500,3000),.35); add(FX,T[6]+.32,thud(90,.3),.4); add(FX,E[6]+.08,fade(np.sin(2*np.pi*np.cumsum(np.interp(TT(.22),[0,.06,.22],[900,1300,700]))/SR)*np.sign(np.sin(2*np.pi*90*TT(.22))+.4),.01),.10,-.3)     # case opens, duck squeak
for x in(T[8]-.04,T[8]+.30,T[8]+.66,E[8]+.08): add(FX,x,thud(72,.35),.9 if x>E[8] else .36); add(FX,x,click(),.6 if x>E[8] else .25)
[add(FX,T[8]+.04+i*.09,tick(1500+350*(i%3)),.10,.5*(-1)**i) for i in range(9)]
add(FX,T[10]+1.42,whoosh(.35,500,3500),.4); add(FX,T[10]+1.6,boing(),.10)
en=lambda d:fade(sum(np.sin(2*np.pi*k*np.cumsum(np.linspace(46,38,int(d*SR)))/SR+k)/k for k in range(1,9))+.35*filt(nz(d),500)*2,.5,.2)
x=en(1.7); add(FX,T[13]-.15,x*np.linspace(.15,1,len(x))**1.5,.13,.5); [add(FX,T[13]+.35+j*.0,fade(sum(np.sin(2*np.pi*fr*k*TT(.35))/k for fr in(349,440) for k in(1,2,3)),.01,.05),.09,.5) for j in(0,)]; add(FX,T[14]-.62,filt(nz(.45),[2500,9000],'band')*np.exp(-TT(.45)*7),.25); add(FX,T[14]-.40,whoosh(.35),.3); add(FX,T[14]-.25,bell(84),.09)
add(FX,E[15]+.05,creak(.25,200,170),.10); add(FX,T[16]-.05,thud(85,.35),.7); add(FX,T[16]-.05,whoosh(.25),.35)
[add(FX,T[19]+.5+i*.45,glock(96-3*i,.4),.05,(-1)**i*.4) for i in range(3)]
add(FX,T[21]-.12,whoosh(.3,600,4000),.5); x=en(1.6); add(FX,T[21]-.1,x,.045); [add(FX,T[21]+.25+j*.22,fade(sum(np.sin(2*np.pi*fr*k*TT(.15))/k for fr in(349,440) for k in(1,2,3)),.01,.04),.045,.2) for j in(0,1)]
sea=lambda d:filt(nz(d),1400)*(.6+.4*np.sin(2*np.pi*TT(d)/2.4)); add(FX,T[22]-.62,fade(sea(T[24]-T[22]+.3),.15,.05),.10); [add(FX,T[22]-.45+i*.16,fade(np.sin(2*np.pi*np.cumsum(np.interp(TT(.2),[0,.1,.2],[1500,2100,1400]))/SR),.02,.05),.03,-.5) for i in(0,1,4,5)]
add(FX,T[22]-.62,whoosh(.3),.3); add(FX,T[23]+.22,creak(.15,700,900),.08); add(FX,T[23]+.36,click(),.4)
w=nz(D-T[24]+.32); tt=np.arange(len(w))/SR; add(FX,T[24]-.32,fade(filt(w,[300,900],'band')*(.55+.45*np.sin(2*np.pi*.6*tt)),.2,.1),.28); [add(FX,x,fade(np.sin(2*np.pi*np.cumsum(np.linspace(700,1500,int(.05*SR)))/SR),.004,.02),.10,.5) for x in np.arange(T[24]-.2,D,.909)]; [add(FX,E[24]+.08+i*.10,glock(m),.12) for i,m in enumerate((79,83,86,91))]
IRt=TT(.5); IR=filt(nz(.5),5000)*np.exp(-IRt*11); IR/=np.sqrt((IR**2).sum())
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); duck=1-.55*np.clip(env*14,0,1)
rev=fftconvolve(V,IR)[:N]*.05; X=MU*duck[:,None]*.40+FX*.75+(V+rev)[:,None]*1.0
X+=np.stack([fftconvolve(FX[:,i],IR)[:N] for i in(0,1)],1)*.10; X=np.tanh(X*1.25); X/=np.abs(X).max()/.9; e=int(.02*SR); X[-e:]*=np.linspace(1,0,e)[:,None]
wavfile.write('mix.wav',SR,(X*32767).astype(np.int16)); r=lambda a,s=None:round(float(np.sqrt((a**2).mean())),3); print(D,r(V),r(MU*.4),r(FX*.75),r(X))
