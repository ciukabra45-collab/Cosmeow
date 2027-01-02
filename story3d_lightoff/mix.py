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
OFF1,ON1=E[0]+.25,T[2]-.12; OFF2,ON2=E[2]+.28,T[3]-.15; DIP=[T[4]+.55,T[4]+1.02,T[4]+1.42]; OFF3,ON3=E[4]+.18,T[6]-.70; OFF4,ON4=E[6]+.80,T[7]-.15; OFF5=E[9]+2.05
SV=np.zeros(N); hv=0
put(.25,whistle([72,74,76,77],[.5,.5,.5,1.2]),.020,3,.4); put(OFF4+.10,whistle([72,74,76],[.28,.28,.75]),.014,4,.3); put(OFF5+.12,whistle([72,74,76,77],[.20,.20,.20,.55]),.06,1.2,0)
def dark(t_): return (t_>=OFF1)&(t_<ON1)|(t_>=OFF2)&(t_<ON2)|(t_>=OFF3)&(t_<ON3)|(t_>=OFF4)&(t_<ON4)|(t_>=OFF5)
dk=np.convolve(dark(t).astype(float),np.ones(1400)/1400,'same')
ten=np.interp(t,[0,OFF1,ON1,T[3]-.15,T[3]-.1,T[4],OFF3,ON3-.05,ON3,ON3+.1,OFF4,ON4-.05,ON4,E[7]+.3,T[8]+.9,T[9],T[9]+.1,E[9],E[9]+1.9,OFF5,D],[.35,.45,.5,.5,1,.75,.7,.7,1.2,1.0,.9,.5,.12,.06,.10,.2,1,.9,1.1,1.2,1.3]); dr=filt(saw(32.7)+saw(32.95,.3)+saw(49.1,.6),150)*.21
cl_=sum(np.sin(2*np.pi*f(q_)*t*(1+.003*np.sin(2*np.pi*(.11+.03*k_)*t))+k_) for k_,q_ in enumerate((59,60,65,66,71)))*.020; tr=.6+.4*np.sin(2*np.pi*2.3*t)
wind=filt(nz(D+.1)[:N],[140,620],'band')*(.5+.5*np.sin(2*np.pi*.17*t+1))*.13*(1-.6*dk); hum=(np.sin(2*np.pi*50*t)+.5*np.sin(2*np.pi*150*t)+.3*np.sin(2*np.pi*250*t))*.012*(1-dk)
MU[:,0]+=dr*ten+cl_*tr*np.maximum(0,ten-.3)+wind+hum; MU[:,1]+=dr*ten+cl_*(1.2-tr)*np.maximum(0,ten-.3)+wind*.8+hum
def heart(x,g=.55): add(FX,x,thud(50,.24),g); add(FX,x+.19,thud(44,.27),g*.75)
def rattle(n,d,g,t0,p=0):
    for i in range(n): x=TT(.07); k=rng.uniform(900,2100); add(FX,t0+rng.uniform(0,d),(np.sin(2*np.pi*k*x)+.6*np.sin(2*np.pi*k*1.53*x)+.3*np.sin(2*np.pi*k*2.7*x))*np.exp(-x*rng.uniform(60,110)),g*rng.uniform(.5,1),p+rng.uniform(-.25,.25))
def creak(d): x=TT(d); p=np.cumsum(70+45*np.sin(2*np.pi*1.0*x))/SR; return filt(np.sign(np.sin(2*np.pi*p))*(rng.random(len(x))*.5+.5),[500,1900],'band')*np.sin(np.pi*x/d)
def swell(fr,d): x=TT(d); u=x/d; return fade(sum(np.sin(2*np.pi*fr*r_*x*(1+.03*u)+r_) for r_ in(1,1.06,1.5,2.13,2.9))*np.sin(np.pi*u**.6)*.3,.01,.2)
step=lambda g=1:(thud(58,.3)+.5*filt(nz(.3),[300,1500],'band')*np.exp(-TT(.3)*18))*g
def lampoff(x,g=.5): add(FX,x-.03,click(),g); d_=TT(.35); add(FX,x,fade(np.sin(2*np.pi*np.cumsum(np.linspace(900,120,len(d_)))/SR),.002,.1)*np.exp(-d_*9),g*.12)
def buzz(d=.16): x=TT(d); return fade(filt(np.sign(np.sin(2*np.pi*100*x))*rng.random(len(x)),[300,4000],'band'),.004,.03)
[lampoff(x,.6) for x in(OFF1,OFF2,OFF3,OFF4,OFF5)]; [(add(FX,x,click(),.35),add(FX,x+.01,buzz(.12),.14)) for x in(ON1,ON2,ON3,ON4)]
[(add(FX,x-.05,thud(190,.09),.55),add(FX,x-.05,click(),.25),add(FX,x+.02,buzz(.18),.16)) for x in DIP]
def crunch(x,g=.6,p=0):
    add(FX,x,thud(62,.3),g*.9,p)
    for i in range(9): y=TT(.05); k=rng.uniform(500,2600); add(FX,x+rng.uniform(0,.13),(np.sin(2*np.pi*k*y)+.8*filt(nz(.05),[900,6000],'band'))*np.exp(-y*rng.uniform(70,140)),g*.30,p+rng.uniform(-.2,.2))
[crunch(OFF1+.35+i*.38,.22+.06*i,.3) for i in range(4)]
[crunch(OFF3+.25+i*.48,.40+.09*i,.7-.17*i) for i in range(6)]
def breath(d,lo=500,hi=2400): x=nz(d); u=np.linspace(0,1,len(x)); return filt(x,[lo,hi],'band')*np.sin(np.pi*u)**1.4
[add(FX,OFF3+.10+i*.42,breath(.34,600+200*(i%2),2600),.20,-.1) for i in range(3)]; [add(FX,ON3+.75+i*.95,breath(.85,180,1100),.50,.5) for i in range(2)]; add(FX,E[7]+.08,breath(.75,400,1900),.34,-.05)
def hit(x,g=1.0): add(FX,x,thud(36,1.3),1.3*g); add(FX,x,swell(185,1.5),.42*g); add(FX,x,swell(196,1.5),.34*g,.4); add(FX,x,filt(nz(.5),[200,3000],'band')*np.exp(-TT(.5)*9),.30*g)
hit(ON2+.02,.75); hit(ON3+.02,1.05); hit(T[9]+.10,.55)
[heart(x,.5) for x in np.arange(T[4]-.1,OFF3,.70)]; [heart(x,.75) for x in np.arange(ON3+.45,OFF4+.1,.58)]; [heart(x,.55+.06*i) for i,x in enumerate(np.arange(T[9]+.3,OFF5-.05,.50))]
add(FX,T[8]+.0,whoosh(1.2,200,900),.22); add(FX,E[9]+.5,creak(1.5),.20,.2); add(FX,E[9]+.9,creak(1.0),.14,-.5); rattle(6,1.2,.04,E[9]+.6)
add(FX,OFF5,thud(30,1.1),1.3); add(FX,D-.50,breath(.42,200,1300),.55,.1)
WH+=np.stack([fftconvolve(WW[:,i],IR2[:,i])[:N] for i in(0,1)],1)*.55
IRt=TT(.6); IR=filt(nz(.6),4500)*np.exp(-IRt*9); IR/=np.sqrt((IR**2).sum())
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); duck=1-.45*np.clip(env*14,0,1); rev=fftconvolve(V,IR)[:N]*.09
X=MU*duck[:,None]*.8+FX*.5+WH*(.6+.4*duck[:,None])*1.25+(V+rev)[:,None]; X+=np.stack([fftconvolve(FX[:,i],IR)[:N] for i in(0,1)],1)*.12
X=np.tanh(X*1.2); X/=np.abs(X).max()/.9; e=int(.03*SR); X[-e:]*=np.linspace(1,0,e)[:,None]; wavfile.write('mix.wav',SR,(X*32767).astype(np.int16)); r=lambda a:round(float(np.sqrt((a**2).mean())),3); print(D,'voice',r(V),'music',r(MU*.8),'fx',r(FX*.5),'whistle',r(WH),'all',r(X))
