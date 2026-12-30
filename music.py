import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.io import wavfile
from chart import *
SR=44100; N=int(DUR*SR); rng=np.random.default_rng(8)
DRY=np.zeros((N,2)); WET=np.zeros((N,2)); T=lambda d:np.arange(int(d*SR))/SR; f=lambda m:440*2**((m-69)/12)
def add(b,x,g=1,pan=0,wet=.3):
    i=int(b*B*SR)
    if i>=N or i<0: return
    x=x[:N-i]; L=np.sqrt((1-pan)/2)*1.41; Rr=np.sqrt((1+pan)/2)*1.41
    for q,k in((DRY,1),(WET,wet)): q[i:i+len(x),0]+=x*g*L*k; q[i:i+len(x),1]+=x*g*Rr*k
def filt(x,c,k='low'): return sosfilt(butter(2,np.array(c)/(SR/2),k,output='sos'),x)
def fade(x,a=.004,r=.03): t=np.arange(len(x))/SR; return x*np.minimum(1,t/a)*np.minimum(1,(len(x)/SR-t)/r)
nz=lambda d:rng.standard_normal(int(d*SR))
# ---- instruments
def steel(m,d=1.1):   # steel drum
    t=T(d); w=2*np.pi*f(m)*t; wob=1+.18*np.sin(2*np.pi*6*t)
    return fade((np.sin(w+.6*np.sin(2*w)*np.exp(-t*14))*np.exp(-t*3.6)+.55*np.sin(2.005*w)*np.exp(-t*5)*wob+.28*np.sin(3.01*w)*np.exp(-t*9)+.12*np.sin(4.2*w)*np.exp(-t*18)),.002,.08)
def uke(m,d=.7):      # plucked nylon string
    p=int(SR/f(m)); e=np.zeros(int(d*SR)); e[:p]=filt(rng.uniform(-1,1,p),4500); a=np.zeros(p+2); a[0]=1; a[p]=-.4965; a[p+1]=-.4965
    return fade(lfilter([1],a,e),.001,.06)*.9
def marimba(m,d=.5): t=T(d); w=2*np.pi*f(m)*t; return fade(np.sin(w)*np.exp(-t*8)+.35*np.sin(3.93*w)*np.exp(-t*26)+.1*np.sin(9.2*w)*np.exp(-t*60),.001)
def pad(m,d,br=1700):
    t=T(d); x=0
    for q in(-.09,.01,.1): ph=2*np.pi*f(m+q)*t+q*40; x=x+sum(np.sin(k*ph)/k for k in range(1,9))
    return fade(filt(x,br),min(.25,d*.3),min(.3,d*.4))/3
def bass(m,d): t=T(d); ph=2*np.pi*f(m)*t; return fade(np.tanh(1.5*(np.sin(ph)+.3*np.sin(2*ph)*np.exp(-t*7)))*np.exp(-t*1.8),.004,.04)
def glass(m,d=.6): t=T(d); w=2*np.pi*f(m)*t; return fade(np.sin(w+1.4*np.sin(3*w)*np.exp(-t*12))*np.exp(-t*6),.002)
t=T(.3); KICK=np.sin(2*np.pi*(48*t+6*(1-np.exp(-t*32))))*np.exp(-t*10)
SNR=(filt(nz(.16),[1400,6500],'band')*np.exp(-T(.16)*28)+.6*np.sin(2*np.pi*210*T(.16))*np.exp(-T(.16)*32)); SHK=filt(nz(.07),6000,'high')*np.exp(-T(.07)*45); OH=filt(nz(.2),7500,'high')*np.exp(-T(.2)*16)
CLAP=filt(nz(.2),[900,5000],'band')*np.exp(-T(.2)*20)
def conga(fr,d=.22): t=T(d); return np.sin(2*np.pi*(fr*t+1.2*(1-np.exp(-t*40))))*np.exp(-t*16)+.12*filt(nz(d)[:len(t)],2500,'high')*np.exp(-t*90)
def block(fr,d=.08): t=T(d); return (np.sin(2*np.pi*fr*t)+.5*np.sin(2*np.pi*fr*2.7*t))*np.exp(-t*60)
def blip(a,z,d=.12): t=T(d); fr=a*(z/a)**(t/d); return fade(np.sin(2*np.pi*np.cumsum(fr)/SR),.006,.04)     # water drop
def woof(base=260,d=.2):
    t=T(d);u=t/d;fr=base*np.interp(u,[0,.25,1],[.9,1.35,.6]);ph=2*np.pi*np.cumsum(fr)/SR;F=np.interp(u,[0,.3,1],[450,900,480]);x=0
    for k in range(1,18): fk=fr*k; x=x+(np.exp(-((fk-F)/260)**2)+.45*np.exp(-((fk-F*2.2)/380)**2)+.03)*np.sin(k*ph)
    return (x+.25*filt(nz(d)[:len(t)],[500,2500],'band'))*np.interp(u,[0,.08,.45,1],[0,1,.6,0])
def whale(a,z,d): t=T(d);u=t/d;fr=np.interp(u,[0,.35,.7,1],[a,z,z*.9,a*1.15])*(1+.01*np.sin(2*np.pi*5*t)); ph=2*np.pi*np.cumsum(fr)/SR; return fade(np.sin(ph)+.35*np.sin(2*ph)+.12*np.sin(3*ph),.25,.4)
def wave(d,c0=700,c1=4500): x=nz(d); u=np.linspace(0,1,len(x)); return (filt(x,c0)*(1-u)*1.6+filt(x,c1)*u*.6)*np.sin(np.pi*u)**1.5
def splash(d=1.8): t=T(d); return filt(nz(d),5500)*np.exp(-t*3)+1.8*filt(nz(d),220)*np.exp(-t*5)
def squeak(): t=T(.13); fr=np.interp(t/.13,[0,.4,1],[900,1500,1150]); ph=2*np.pi*np.cumsum(fr)/SR; return fade(np.sin(ph)+.4*np.sin(3*ph),.006,.03)
# ---- F major by the sea; D minor in the glowing water
DAY=[(41,[60,65,69,72]),(46,[58,62,65,70]),(43,[58,62,67,70]),(48,[60,64,67,72])]
SEA=[(38,[57,62,65,69]),(46,[58,62,65,70]),(41,[57,60,65,69]),(48,[60,64,67,70])]
FIN=[(41,[60,65,69,72]),(48,[60,64,67,72]),(38,[57,62,65,69]),(46,[58,62,65,70])]
def ch(bar):
    if 17<=bar<23: return SEA[(bar-17)%4]
    if 23<=bar<25: return (48,[58,60,64,67])
    if 25<=bar<29: return FIN[bar-25]
    if bar>=29: return DAY[0]
    return DAY[bar%4]
for bar in range(BARS):
    r,c=ch(bar); b=bar*4
    if bar>=30: continue
    if bar==29:
        for i,m in enumerate([41,53]+c+[77,81]): add(b+i*.05,uke(m,2.2),.3,(i-4)*.12,.5); add(b,pad(m,3.4),.03,(i-4)*.12,.6)
        for i,m in enumerate((77,81,84,89)): add(b+1+i*.5,steel(m,1.6),.14,(-1)**i*.3,.7)
        add(b,KICK,.9); add(b,CLAP,.4); add(b,bass(29,1.8),.4); continue
    build=bar in(23,24); sea=17<=bar<23; fin=bar>=25
    if build:
        for q in range(4):
            i=b+q-CD; add(b+q,KICK,.6+.04*i); add(b+q,bass(36,.3),.26); [add(b+q+h/4,SNR,.03+.014*i+.01*h,0,.2) for h in range(4)]
            for m in c: add(b+q,pad(m+(i//2),B*1.02,900+260*i),.05+.006*i,(m%5-2)*.2,.4)
            add(b+q,blip(180*1.13**i,360*1.13**i,.4),.2,0,.3)       # the whale takes a breath
        continue
    for q in range(4):
        if bar>=2 or q in(0,2): add(b+q,KICK,.80 if not sea or q%2==0 else .45,0,.04)
        if bar>=1: [add(b+q+h/4,SHK,(.16,.07,.12,.08)[h],-.35,.15) for h in range(4)]
        if bar>=6: add(b+q+.5,OH,.10,.3,.1)
    if bar>=4:
        for q,g in((.75,.26),(1.5,.34),(2.75,.26),(3.5,.34)): add(b+q,SNR,g*(.8 if sea else 1),.05,.3)
        if not sea: [add(b+q,conga(fr),.22,p,.25) for q,fr,p in((.5,330,-.5),(1,240,.4),(2.25,330,-.5),(2.5,300,-.4),(3,240,.4),(3.75,200,.5))]
    if fin: [add(b+q,CLAP,.34,0,.3) for q in(1,3)]
    if bar>=2:
        for q,d,o in((0,.7,0),(.75,.6,0),(1.5,.45,12),(2,.7,0),(2.75,.6,7),(3.5,.4,12)): m=r-12+o; add(b+q,bass(m+(12 if m<29 else 0),d*B),.34,0,.03)
    if not sea:       # ukulele strum: down . down up . up down up
        for q,up in((0,0),(1,0),(1.5,1),(2.5,1),(3,0),(3.5,1)):
            for j,m in enumerate(c[::-1] if up else c): add(b+q+j*.02,uke(m,.6),.17 if not up else .12,(j-1.5)*.2-.15,.25)
    if bar>=8 or sea: [add(b,pad(m,4*B+.1,1000 if not sea and not fin else 1900),.028 if not sea else .045,(m%5-2)*.25,.6) for m in c]
    if sea: [add(b+i/4,glass(c[[0,2,3,1,2,3,0,2][i%8]]+12*(1+(i%8>5)),.5),.055,.7*(-1)**i,.7) for i in range(16)]
    if bar in range(10,17) or fin:
        for q,j in((0,0),(.75,2),(1.5,1),(2,3),(2.75,2),(3.5,1)): add(b+q,marimba(c[j]+(12 if fin else 0)),.13,.45,.3)
        if fin: [add(b+i/4,marimba(c[[0,1,2,3][i%4]]+12,.3),.05,-.5,.3) for i in range(16)]
# ---- lead from the taps
LO=[69,72,70,65,67,69,72,74]; HI=[77,81,79,76,77,74,79,82]
fit=lambda m,bar:min((abs(m-(x+12*k)),x+12*k) for x in ch(bar)[1] for k in(0,1,2))[1]
for (b,l,d,kd) in EV:
    if b>=END: continue
    bar=int(b//4); m=fit((HI if l else LO)[int(b*2)%8],bar); p=(-.3,.3)[l]
    if kd=='tap':
        if CD<=b<MID: m=[60,62,64,65,67,69,70,72][int(b-CD)]
        add(b,steel(m,1.1),.27,p,.45); add(b,marimba(m+12,.35),.10,p,.3); add(b,(blip(500,1100,.07) if l==0 else squeak()),.05,p,.2)
    elif kd=='hold':
        add(b,pad(m,d*B,2600),.13,p,.5); [add(b+i/4,blip(700+90*i,1300+120*i,.07),.09,p,.3) for i in range(int(d*4))]; add(b+d,steel(m+12,.9),.17,p,.6)
    else:
        for i in range(int(d*4)):
            xx=crab_x(i/4,1); add(b+i/4,steel(fit(65+(xx-85)/225*17,bar),.35),.19,p,.3); add(b+i/4,block(1700+500*(i%2),.03),.16,p); add(b+i/4+.125,block(2100,.02),.07,p)
# ---- colour
for i in range(4): add(4+i,block([700,700,700,1100][i]),.5,0,.3); add(4+i,steel(65+[0,0,0,12][i],.6),.22,0,.5)
for b,h in((0,250),(7,300),(7.5,330),(23,280),(23.5,310),(45.5,300),(76.5,260),(104.75,330),(118,280),(118.5,310)): add(b,woof(h),.30,.1,.3)
for b in(0,30,62,88): add(b,wave(4.2*B),.10,(-1)**int(b/2)*.3,.3)
for b,a,z in((1,150,260),(68,130,300),(76,180,340),(84,140,280),(119,150,300)): add(b,whale(a,z,2.2),.12,0,1)
for b,g in((64,.08),(96,.14)): t=T(4*B); add(b,filt(nz(4*B)[:len(t)],2500,'high')*(t/t[-1])**2,g,0,.3)
for b,g in((40,.12),(68,.30),(MID,.65),(108,.2),(END,.35)): add(b,splash(),g*.6,0,.4)
add(MID,whale(220,520,1.6),.2,0,.8)
for i in range(24): add(MID+.3+i*.33,blip(rng.uniform(500,1100),rng.uniform(1200,2200),.06),.06,rng.uniform(-.8,.8),.5)
# ---- pump, room, master
env=np.ones(N)
for b in list(range(8,68))+list(range(68,92,2))+list(range(MID,END)): i=int(b*B*SR); n=int(.18*SR); env[i:i+n]=np.minimum(env[i:i+n],.66+.34*np.linspace(0,1,n))
RL=T(1.4); IR=np.stack([filt(nz(1.4),7000)*np.exp(-RL*4.8)*np.minimum(1,RL*90) for _ in(0,1)],1); IR/=np.sqrt((IR**2).sum(0)); rev=np.stack([fftconvolve(WET[:,i],IR[:,i])[:N] for i in(0,1)],1)
X=np.tanh((DRY+rev*.45*env[:,None])*1.15); X/=np.abs(X).max()/.93; e=int(.5*SR); X[-e:]*=np.linspace(1,0,e)[:,None]
wavfile.write('music.wav',SR,(X*32767).astype(np.int16)); print(DUR,np.sqrt((X**2).mean()))
if __import__('sys').argv[1:]: print([(q,round(float(np.sqrt((X[int(q*4*B*SR):int((q*4+4)*B*SR)]**2).mean())),2)) for q in range(BARS)])
