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
put(.25,whistle([83,81,79],[.5,.5,1.2]),.022,3,.3)          # barely there
SV=np.zeros(N)
for k in(1,7,9,12):        # his voice comes from everywhere
    i,j=int((T[k]-.02)*SR),int((E[k]+.05)*SR); SV[i:j]=V[i:j]
V=V+.85*np.concatenate([np.zeros(int(.011*SR)),SV])[:N]*.5+.9*filt(SV,260); hv=np.stack([fftconvolve(SV,IR2[:,i])[:N] for i in(0,1)],1)*.16
Q0,Q1=E[10]+.45,T[12]
ten=np.interp(t,[0,T[1],T[2],T[5],T[7],T[9],E[10],Q0,Q0+.05,E[11]+.2,E[11]+.9,T[12],E[12]+.1,D],[.4,.35,.4,.35,.55,.8,.55,.35,0,.05,.7,.35,1,.8]); dr=filt(saw(36.7)+saw(36.95,.3)+saw(55.1,.6),170)*.19
cl_=sum(np.sin(2*np.pi*f(q_)*t*(1+.002*np.sin(2*np.pi*(.11+.03*k_)*t))+k_) for k_,q_ in enumerate((61,62,68,69)))*.022; tr=.6+.4*np.sin(2*np.pi*3*t)
al=np.interp(t,[0,Q0,Q0+.05,T[12]-.4,D],[1,1,.12,.12,.5]); wind=filt(nz(D+.1)[:N],[180,700],'band')*(.5+.5*np.sin(2*np.pi*.17*t+1))*.10*al
cri=np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*26*t)>0)*(np.sin(2*np.pi*1.15*t)>.1)*.011*np.interp(t,[0,Q0,Q0+.03,D],[1,1,0,0])
MU[:,0]+=dr*ten+cl_*tr*np.maximum(0,ten-.3)+wind+cri; MU[:,1]+=dr*ten+cl_*(1.2-tr)*np.maximum(0,ten-.3)+wind*.8+cri*.6
# an old music box, a little out of tune, own melody
def mb(m,d=1.3): x=TT(d); w=2*np.pi*f(m-.22)*x; return fade(np.sin(w)*np.exp(-x*4)+.35*np.sin(3.01*w)*np.exp(-x*9)+.12*np.sin(5.9*w)*np.exp(-x*20),.001,.1)
for i,m in enumerate([74,None,77,76,None,73,74,None,69,None,70,73,None,74,None,None]*6):
    x=.30+i*.36
    if m and x<Q0-.2: add(MU,x,mb(m),.045,.25*(-1)**i)
def rattle(n,d,g,t0,p=0):
    for i in range(n): x=TT(.07); k=rng.uniform(900,2100); add(FX,t0+rng.uniform(0,d),(np.sin(2*np.pi*k*x)+.6*np.sin(2*np.pi*k*1.53*x)+.3*np.sin(2*np.pi*k*2.7*x))*np.exp(-x*rng.uniform(60,110)),g*rng.uniform(.5,1),p+rng.uniform(-.25,.25))
def creak(d): x=TT(d); p=np.cumsum(70+45*np.sin(2*np.pi*1.0*x))/SR; return filt(np.sign(np.sin(2*np.pi*p))*(rng.random(len(x))*.5+.5),[500,1900],'band')*np.sin(np.pi*x/d)
def swell(fr,d): x=TT(d); u=x/d; return fade(sum(np.sin(2*np.pi*fr*r_*x*(1+.03*u)+r_) for r_ in(1,1.06,1.5,2.13,2.9))*np.sin(np.pi*u**.6)*.3,.01,.2)
step=lambda g=1:(thud(58,.3)+.5*filt(nz(.3),[300,1500],'band')*np.exp(-TT(.3)*18))*g
def bonec(t0,g=.5,p=0):      # one bone put down on wood
    for k,o in((720,0),(1180,0),(1750,.012),(980,.05)): x=TT(.12); add(FX,t0+o,(np.sin(2*np.pi*k*x)+.5*np.sin(2*np.pi*k*2.3*x))*np.exp(-x*55),g*.45,p)
    add(FX,t0,thud(130,.15),g*.7,p)
d=(T[2]-T[1])/3; [bonec(T[1]-.1+d*i+.48*d,.6,.15*(i-1)) for i in range(3)]; bonec(.95,.4,.2)
bonec(T[2]+.52,.35,.2); bonec(T[2]+1.62,.35,-.1); rattle(8,.6,.05,T[2]+.9); bonec(T[2]+2.45,.5,.1)
d=(T[8]-T[7])/2; [bonec(T[7]-.08+d*i+.48*d,.6,.2) for i in range(2)]; bonec(T[9]+.55,.6)
add(FX,T[4]-.05,thud(45,.5),.35); add(FX,T[5]-.05,creak(.5),.05,.3)
[add(FX,T[8]-.05+i*.25,tick(1700 if i%2 else 2100),.16,-.4) for i in range(5)]
add(FX,Q0,thud(38,.8),.8); add(FX,Q0+.25,creak(1.0),.13,.2)
[add(FX,E[11]+.15+i*.42,step(),.45+.12*i,.5-.3*i) for i in range(3)]; add(FX,E[11]+.75,creak(.7),.09,.4)
add(FX,T[12]-.06,thud(36,1.1),.9); add(FX,E[12]+.05,swell(207,1.3),.40); rattle(20,.7,.10,E[12]+.15,.2); add(FX,E[12]+.12,thud(33,1.2),1.1)
WH+=np.stack([fftconvolve(WW[:,i],IR2[:,i])[:N] for i in(0,1)],1)*.55
IRt=TT(.6); IR=filt(nz(.6),4500)*np.exp(-IRt*9); IR/=np.sqrt((IR**2).sum())
env=np.convolve(np.abs(V),np.ones(4800)/4800,'same'); duck=1-.45*np.clip(env*14,0,1); rev=fftconvolve(V,IR)[:N]*.09
X=MU*duck[:,None]*.8+FX*.5+WH*(.6+.4*duck[:,None])*1.25+(V+rev)[:,None]+hv; X+=np.stack([fftconvolve(FX[:,i],IR)[:N] for i in(0,1)],1)*.12
X=np.tanh(X*1.2); X/=np.abs(X).max()/.9; e=int(.03*SR); X[-e:]*=np.linspace(1,0,e)[:,None]; wavfile.write('mix.wav',SR,(X*32767).astype(np.int16)); r=lambda a:round(float(np.sqrt((a**2).mean())),3); print(D,'voice',r(V),'music',r(MU*.8),'fx',r(FX*.5),'whistle',r(WH),'all',r(X))
