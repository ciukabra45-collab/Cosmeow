# "Toasty Toes": original swing tune, everything synthesized here
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.io import wavfile
from chart import *
SR=44100; N=int(DUR*SR); rng=np.random.default_rng(27)
DRY=np.zeros((N,2)); WET=np.zeros((N,2)); T=lambda d:np.arange(int(d*SR))/SR; f=lambda m:440*2**((m-69)/12)
def raw(b,x,g=1,pan=0,wet=.3):      # exact beat
    i=int(b*B*SR)
    if i>=N or i<0: return
    x=x[:N-i]; L=np.sqrt((1-pan)/2)*1.41; Rr=np.sqrt((1+pan)/2)*1.41
    for q,k in((DRY,1),(WET,wet)): q[i:i+len(x),0]+=x*g*L*k; q[i:i+len(x),1]+=x*g*Rr*k
def add(b,*a,**k): raw(sw(b),*a,**k)  # swung beat
def filt(x,c,k='low'): return sosfilt(butter(2,np.array(c)/(SR/2),k,output='sos'),x)
def fade(x,a=.004,r=.03): t=np.arange(len(x))/SR; return x*np.minimum(1,t/a)*np.minimum(1,(len(x)/SR-t)/r)
nz=lambda d:rng.standard_normal(int(d*SR))
# ---- the breakfast band
def upright(m,d):     # plucked double bass
    t=T(d); w=2*np.pi*f(m)*t; x=sum(np.sin(k*w+k)*np.exp(-t*(2.2+k*1.6))/k**.9 for k in range(1,8)); return fade(np.tanh(1.3*x)+.25*filt(nz(d)[:len(t)],[300,1800],'band')*np.exp(-t*90),.003,.04)
def clar(m,d):        # clarinet: odd harmonics, a little scoop
    t=T(d); fr=f(m)*(1-.035*np.exp(-t*38))*(1+.006*np.sin(2*np.pi*5.5*t)*np.minimum(1,t*5)); ph=2*np.pi*np.cumsum(fr)/SR
    return fade((np.sin(ph)+.5*np.sin(3*ph)+.26*np.sin(5*ph)+.12*np.sin(2*ph)+.1*np.sin(7*ph))*np.exp(-t*.9),.014,.05)*.7
def brass(m,d,br=2600):
    t=T(d); x=0
    for q in(-.07,.06): fr=f(m+q)*(1-.03*np.exp(-t*45)); ph=2*np.pi*np.cumsum(fr)/SR; x=x+sum(np.sin(k*ph)/k for k in range(1,14))
    return fade(filt(x,br)*(.55+.45*np.exp(-t*9)),.010,.04)/2
def wah(m,d):         # muted trumpet
    t=T(d); ph=2*np.pi*f(m)*t*(1+.004*np.sin(2*np.pi*6*t)); F=700+1500*np.sin(np.pi*np.minimum(1,t/d*1.15))**2; x=0
    for k in range(1,18): x=x+(np.exp(-((f(m)*k-F)/420)**2)+.05)*np.sin(k*ph)
    return fade(x,.012,.05)*.6
def vibes(m,d=1.1): t=T(d); w=2*np.pi*f(m)*t; return fade((np.sin(w)*np.exp(-t*3.4)*(1+.2*np.sin(2*np.pi*5.5*t))+.4*np.sin(3.98*w)*np.exp(-t*14)+.1*np.sin(9.9*w)*np.exp(-t*40)),.001,.06)
def piano(m,d=.4):
    t=T(d); x=0
    for k in range(1,9): x=x+np.sin(2*np.pi*f(m)*k*np.sqrt(1+.0006*k*k)*t+k)/k**1.05*np.exp(-t*(3+k*1.1))
    return fade(x+.1*filt(nz(d)[:len(t)],2600)*np.exp(-t*80),.0015,.06)
def organ(m,d): t=T(d); w=2*np.pi*f(m)*t; return fade((np.sin(w)+.6*np.sin(2*w)+.3*np.sin(3*w)+.2*np.sin(4*w))*(1+.25*np.sin(2*np.pi*6.6*t)),.04,.08)/2
t=T(.3); KICK=np.tanh(1.6*np.sin(2*np.pi*(50*t+6.5*(1-np.exp(-t*36))))*np.exp(-t*10))
BRUSH=filt(nz(.2),[1800,8500],'band')*np.exp(-T(.2)*20)*np.minimum(1,T(.2)*160); SNR=filt(nz(.15),[1400,7000],'band')*np.exp(-T(.15)*26)+.5*np.sin(2*np.pi*205*T(.15))*np.exp(-T(.15)*32)
CLAP=filt(nz(.2),[900,5200],'band')*(np.exp(-T(.2)*20)+.5*np.exp(-((T(.2)-.014)/.004)**2)); RIDE=(filt(nz(.35),6500,'high')*.6+.16*np.sin(2*np.pi*5230*T(.35))+.12*np.sin(2*np.pi*7410*T(.35)))*np.exp(-T(.35)*12); HAT=filt(nz(.05),8000,'high')*np.exp(-T(.05)*70)
def spoon(fr,d=.09): t=T(d); return (np.sin(2*np.pi*fr*t)+.6*np.sin(2*np.pi*fr*2.41*t)+.3*np.sin(2*np.pi*fr*4.1*t))*np.exp(-t*50)
def crunch(d=.11): x=filt(nz(d),[1800,7000],'band'); t=T(d); return x*(np.sin(2*np.pi*34*t)**2)*np.exp(-t*22)
def blip(a,z,d=.1): t=T(d); fr=a*(z/a)**(t/d); return fade(np.sin(2*np.pi*np.cumsum(fr)/SR),.006,.04)
def ding(m=96,d=1.6): t=T(d); w=2*np.pi*f(m)*t; return fade(np.sin(w)*np.exp(-t*3)+.5*np.sin(2.76*w)*np.exp(-t*6)+.2*np.sin(5.4*w)*np.exp(-t*12),.001,.1)
def peep(a=2300,d=.1): t=T(d); fr=np.interp(t/d,[0,.4,1],[a,a*1.35,a*.9]); return fade(np.sin(2*np.pi*np.cumsum(fr)/SR),.01,.03)
def yawn(d=1.3): t=T(d);u=t/d; fr=np.interp(u,[0,.35,1],[170,300,120]);ph=2*np.pi*np.cumsum(fr)/SR;F=np.interp(u,[0,.4,1],[350,900,380]);return fade(sum((np.exp(-((fr*k-F)/240)**2)+.05)*np.sin(k*ph) for k in range(1,14)),.2,.3)
# ---- harmony, two chords a bar
Bb,G7,Cm,F7=(34,[58,62,65,67]),(31,[59,62,65,67]),(36,[58,60,63,67]),(29,[57,60,63,65])
Gm,Eb,D7=(31,[58,62,64,67]),(39,[55,58,61,63]),(38,[54,57,60,62]); up=lambda q,n:(q[0]+n,[m+n for m in q[1]])
def ch(bar,h=0):
    if bar>=34: return up(Bb,2)
    if bar>=26: return up([[Bb,G7],[Cm,F7]][bar%2][h],2)
    if bar>=24: return up(F7,2)
    if 18<=bar: return [[Gm,Gm],[Cm,D7],[Gm,Eb],[Cm,D7]][(bar-18)%4][h]
    return [[Bb,G7],[Cm,F7]][bar%2][h]
def crash(d=1.8): return filt(nz(d),4000,'high')*np.exp(-T(d)*2.8)
for bar in range(BARS):
    b=bar*4; hot=18<=bar<24; fin=26<=bar<34
    if bar>=35: continue
    if bar==34:
        r,c=ch(34)
        for i,m in enumerate([r,r+12]+c+[76,79,84]): raw(b+i*.04,piano(m,2.2),.20,(i-4)*.12,.5)
        for m in c+[72,76]: raw(b,brass(m,B*1.6),.10,(m%5-2)*.2,.5)
        raw(b,KICK,.95); raw(b,CLAP,.4); raw(b,crash(),.2,0,.4); raw(b,upright(r+12,1.6),.45)
        for i,(o,m) in enumerate(((2,72),(2.5,76),(3,79),(3.5,81),(4,84))): add(b+o,vibes(m,1.5),.16,(-1)**i*.3,.6)          # little goodbye lick
        for o,m in((5,79),(6,72)): raw(b+o,brass(m,.3),.13,0,.5); raw(b+o,brass(m-8,.3),.10,0,.5); raw(b+o,KICK,.8); raw(b+o,piano(r+12 if o==6 else r+7,.8),.3)
        raw(b+7,ding(),.10,0,.6); continue
    if 24<=bar<26:       # the heat goes up: eight steps
        for q in range(4):
            i=b+q-CD; raw(b+q,KICK,.55+.05*i); raw(b+q,upright(31+i%2*12,.4),.35)
            for h in range(4 if i>3 else 2): add(b+q+h/(4 if i>3 else 2),SNR,.05+.022*i,0,.2)
            for m in(55,59,62,65): raw(b+q,brass(m+i*5//7,B*.8,900+300*i),.035+.008*i,(m%5-2)*.2,.4)
            raw(b+q,blip(200*1.12**i,420*1.12**i,.35),.14,0,.3)
        continue
    froze=lambda q:frozen(b+q)
    for q in range(4):
        if froze(q): continue
        if bar>=2 or q in(0,2): raw(b+q,KICK,.78 if not hot or q%2==0 else .5,0,.03)
        raw(b+q,RIDE,.17 if bar>=2 else .10,.3,.15)
        if q%2: add(b+q+.5,RIDE,.11,.3,.15)
        if q%2 and bar>=1: raw(b+q,BRUSH,.34,-.1,.25)
        if q%2 and bar>=6 and not hot: raw(b+q,CLAP,.28 if not fin else .38,.05,.3)
        if bar>=6: add(b+q+.5,HAT,.20,-.35)
        if fin: [add(b+q+h,SNR,.07,-.2,.2) for h in(.25,.75)]
    for h in(0,1):       # walking bass
        r,c=ch(bar,h)
        if bar<1 or froze(h*2): continue
        nx=ch(bar+(h==1),1-h)[0]; pcs=[m%12 for m in c]; lo=r if r>=33 else r+12
        t3=min((m for m in range(lo+2,lo+12) if m%12 in pcs),default=lo+7); nx=nx if nx>=33 else nx+12
        if hot:
            for o,m,d in((0,lo,.9),(.5,lo+12,.4),(1.5,nx-1 if nx>lo else nx+1,.5)): add(b+h*2+o,upright(m,d*B*1.4),.50,0,.05)
        else:
            raw(b+h*2,upright(lo,B*1.1),.52,0,.05); raw(b+h*2+1,upright(t3 if (bar+h)%2 else (nx+1 if nx<lo+6 else nx-1),B*1.0),.46,0,.05)
            if fin and h: add(b+3.5,upright(nx,.2),.3)
        # comping
        if bar>=2:
            for o in((.5,1.5) if not hot else (1.5,)):
                for j,m in enumerate(c): add(b+h*2+o,piano(m+(12 if fin and j<2 else 0),.28),.085,(j-1.5)*.3,.25)
        if hot:
            for m in c: raw(b+h*2,organ(m,B*1.95),.050,(m%5-2)*.3,.6)
            for i in range(4): add(b+h*2+i/2,spoon([1500,2100,1750,2400][(i+h)%4],.07),.07,.6*(-1)**i,.5)
    if fin and bar not in(28,32):     # brass answers
        for o,d in(((1.5,.5),(2.5,.3)) if bar%2==0 else ((.5,.3),(1.5,.3),(3.5,.25))):
            r,c=ch(bar,int(o>=2))
            for j,m in enumerate(c): add(b+o,brass(m+12*(j<1),d*B,3200),.075,(j-1.5)*.3,.35)
    if hot and bar%2==1: [add(b+o,wah(m,d*B),.20,-.25,.5) for o,m,d in((.5,67,.5),(1,70,.9),(2.5,69,.5),(3,66,.8))]
# ---- the tune comes from the steps
LO=[65,67,70,69,67,65,72,70]; HI=[74,77,79,77,74,72,77,82]
fit=lambda m,b:min((abs(m-(x+12*k)),x+12*k) for x in ch(int(b//4),int(b%4>=2))[1] for k in(0,1,2))[1]
for n,(b,l,d,kd) in enumerate(EV):
    if b>=END: continue
    m=fit((HI if l else LO)[(n*3+int(b))%8]+(2 if b>=MID else 0),b); p=(-.3,.3)[l]
    if kd=='tap':
        if CD<=b<MID: m=[62,65,67,69,71,74,77,79][int(b-CD)]
        raw(b,clar(m,.30 if b%1 else .36),.24,p,.4); raw(b,vibes(m+12,.9),.13,p,.45); raw(b,crunch(),.30,p,.15)
    elif kd=='hold':       # honey: a long lazy trombone slide
        n_=int(d*B*SR); u=np.linspace(0,1,n_); fr=f(m-12)*2**((u*5+.35*np.sin(u*d*2*np.pi))/12); ph=2*np.pi*np.cumsum(fr)/SR
        raw(b,fade(filt(sum(np.sin(k*ph)/k for k in range(1,9)),1500),.05,.06),.15,p,.5); raw(b+d,vibes(m+12,1),.2,p,.6); raw(b+d,blip(900,300,.08),.14,p)
    else:                  # butter: sizzling slide whistle
        n_=int(d*B*SR); tt=np.arange(n_)/SR; x=np.array([slide_x(q,1) for q in np.linspace(0,d,400)]); x=np.interp(np.linspace(0,1,n_),np.linspace(0,1,400),x)
        fr=f(77)*2**((x-195)/112*7/12)*(1+.01*np.sin(2*np.pi*7*tt)); raw(b,fade(np.sin(2*np.pi*np.cumsum(fr)/SR),.03,.05),.11,p,.5); raw(b,fade(filt(nz(d*B)[:n_],[3500,9000],'band'),.05,.1),.055,p,.2); raw(b+d,vibes(82,1),.18,p,.6)
# ---- colour
for i in range(4): raw(4+i,spoon([1300,1300,1300,1950][i],.14),.45,0,.3); raw(4+i,vibes(70+(0,0,0,7)[i],.5),.18,0,.4)
raw(.2,yawn(),.22,0,.5); raw(7,ding(89),.10,0,.5)
for b in(8,40,72,MID,116,124): raw(b,crash(),.10 if b!=MID else .22,0,.4)
raw(MID,ding(91,2),.20,0,.6); raw(MID,blip(180,1500,.45),.22,0,.4); raw(MID,filt(nz(.5),300)*np.exp(-T(.5)*8),1.0)
for b,a in((30.5,2300),(47,2500),(66,2200),(66.5,2600),(115,2400),(115.5,2100),(131,2400),(141.5,2600)): raw(b,peep(a),.13,.5,.4)
for s,e in FREEZE: [raw(s+o,spoon((1500,1100)[i%2],.05),.22,0,.5) for i,o in enumerate((.5,1,1.5))]
for b in(64,): t=T(8*B); raw(b,filt(nz(8*B)[:len(t)],3000,'high')*(t/t[-1])**2.5,.06,0,.3)
# ---- pump, room, master
env=np.ones(N)
for b in list(range(24,96))+list(range(MID,END)):
    if frozen(b): continue
    i=int(b*B*SR); n=int(.15*SR); env[i:i+n]=np.minimum(env[i:i+n],.7+.3*np.linspace(0,1,n))
RL=T(1.1); IR=np.stack([filt(nz(1.1),6500)*np.exp(-RL*6)*np.minimum(1,RL*90) for _ in(0,1)],1); IR/=np.sqrt((IR**2).sum(0)); rev=np.stack([fftconvolve(WET[:,i],IR[:,i])[:N] for i in(0,1)],1)
MIX=DRY+rev*.42*env[:,None]; MIX-=.55*np.stack([filt(MIX[:,i],150) for i in(0,1)],1)     # less bass, so the tune is clear on a phone
X=np.tanh(MIX*1.55); X/=np.abs(X).max()/.93; e=int(.4*SR); X[-e:]*=np.linspace(1,0,e)[:,None]
wavfile.write('music.wav',SR,(X*32767).astype(np.int16)); print(DUR,np.sqrt((X**2).mean()))
if __import__('sys').argv[1:]: print([(q,round(float(np.sqrt((X[int(q*4*B*SR):int((q*4+4)*B*SR)]**2).mean())),2)) for q in range(BARS)])
