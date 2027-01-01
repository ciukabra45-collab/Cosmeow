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
put(.02,W7(.34),.20,.6); put(T[1]-.55,whistle([83,81,79],[.22,.22,.9]),.17,.6,.3)
put(T[2]+2.1,whistle([72,74,76],[.4,.4,1.0]),.12,.9); put(E[3]+.05,whistle([77,79],[.25,.8]),.13,.9)
put(T[6]-.1,W7(.42),.11,1.1); put(T[9]-.5,whistle([72,74,76],[.36,.36,.9]),.10,1.0); put(T[9]+1.0,whistle([77,79,81],[.36,.36,1.0]),.045,1.8,.3); put(E[9]+.25,whistle([83],[1.0]),.018,3.0,.4)
put(T[12]-.15,whistle(SC_[:4],[.3,.3,.3,.8]),.17,.6); put(E[13]-.05,whistle([72,74,76],[.4,.4,1.1]),.012,4,.4)
# the quiet: wind, crickets, low drone; all of it dies when he is near
ten=np.interp(t,[0,T[3],E[3]+.1,T[4]+.3,T[6],T[9],T[12],T[13],E[13]+.3,E[14],E[14]+1.9,D],[.25,.35,.9,.4,.5,.6,.5,.7,.25,.15,1,.9]); dr=filt(saw(36.7)+saw(36.95,.3)+saw(55.1,.6),170)*.19
cl_=sum(np.sin(2*np.pi*f(q_)*t*(1+.002*np.sin(2*np.pi*(.11+.03*k_)*t))+k_) for k_,q_ in enumerate((62,63,69,70)))*.022; tr=.6+.4*np.sin(2*np.pi*3*t)
wind=filt(nz(D+.1)[:N],[180,700],'band')*(.5+.5*np.sin(2*np.pi*.17*t+1))*.10
cri=np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*26*t)>0)*(np.sin(2*np.pi*1.15*t)>.1)*.010*np.interp(t,[0,T[9],E[13]-.4,E[13]-.2,D],[1,1,1,0,0])
MU[:,0]+=dr*ten+cl_*tr*np.maximum(0,ten-.3)+wind+cri; MU[:,1]+=dr*ten+cl_*(1.2-tr)*np.maximum(0,ten-.3)+wind*.8+cri*.6
def rattle(n,d,g,t0,p=0):
    for i in range(n): x=TT(.07); k=rng.uniform(900,2100); add(FX,t0+rng.uniform(0,d),(np.sin(2*np.pi*k*x)+.6*np.sin(2*np.pi*k*1.53*x)+.3*np.sin(2*np.pi*k*2.7*x))*np.exp(-x*rng.uniform(60,110)),g*rng.uniform(.5,1),p+rng.uniform(-.25,.25))
def creak(d): x=TT(d); p=np.cumsum(70+45*np.sin(2*np.pi*1.0*x))/SR; return filt(np.sign(np.sin(2*np.pi*p))*(rng.random(len(x))*.5+.5),[500,1900],'band')*np.sin(np.pi*x/d)
def swell(fr,d): x=TT(d); u=x/d; return fade(sum(np.sin(2*np.pi*fr*r_*x*(1+.03*u)+r_) for r_ in(1,1.06,1.5,2.13,2.9))*np.sin(np.pi*u**.6)*.3,.01,.2)
step=lambda g=1:(thud(58,.3)+.5*filt(nz(.3),[300,1500],'band')*np.exp(-TT(.3)*18))*g
add(FX,T[1]-.1,thud(45,.5),.35); add(FX,T[2]+.05,creak(.35),.05); add(FX,E[3]+.05,thud(40,.9),.9); add(FX,E[3]+.05,swell(311,.9),.28)
add(FX,T[4]-.1,creak(.5),.07,.3); add(FX,T[5]-.05,thud(45,.5),.35)
for i in range(4): add(FX,T[6]+.05+i*.52,step(),.5); rattle(3,.15,.05,T[6]+.12+i*.52)
rattle(26,.9,.13,E[6]-.45); rattle(8,.5,.08,E[6]+.25)
add(FX,T[8]-.02,thud(42,.7),.7); rattle(7,.25,.10,E[8]+.05)
for i in range(4): add(FX,T[9]+.1+i*.68,step(),.28+.14*i,.2); rattle(2,.1,.03+.02*i,T[9]+.2+i*.68,.3)
add(FX,T[11]-.03,thud(42,.6),.6); add(FX,E[13]+.12,creak(.5),.06,.4)
c=E[14]+.25; add(FX,c+.05,creak(1.1),.12,.25); rattle(5,.9,.05,c+.2,.25); add(FX,c+1.45,thud(36,1.1),1.1); add(FX,c+1.45,swell(207,1.3),.42); rattle(16,.5,.10,c+1.55,.2)
WH+=np.stack([fftconvolve(WW[:,i],IR2[:,i])[:N] for i in(0,1)],1)*.55
IRt=TT(.6); IR=filt(nz(.6),4500)*np.exp(-IRt*9); IR/=np.sqrt((IR**2).sum())
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); duck=1-.45*np.clip(env*14,0,1); rev=fftconvolve(V,IR)[:N]*.09
X=MU*duck[:,None]*.8+FX*.5+WH*(.6+.4*duck[:,None])*1.25+(V+rev)[:,None]; X+=np.stack([fftconvolve(FX[:,i],IR)[:N] for i in(0,1)],1)*.12
X=np.tanh(X*1.2); X/=np.abs(X).max()/.9; e=int(.03*SR); X[-e:]*=np.linspace(1,0,e)[:,None]; wavfile.write('mix.wav',SR,(X*32767).astype(np.int16)); r=lambda a:round(float(np.sqrt((a**2).mean())),3); print(D,'voice',r(V),'music',r(MU*.8),'fx',r(FX*.5),'whistle',r(WH),'all',r(X)); q=lambda a,b:round(float(np.sqrt((WH[int(a*SR):int(b*SR)]**2).mean())),4); print('whistle levels',q(0,2.4),q(T[6],T[6]+3),q(T[9]+1,T[9]+2.5),q(E[13],E[13]+1.5))
