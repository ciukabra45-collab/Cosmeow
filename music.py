import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
from chart import *
SR=44100;N=int(DUR*SR);rng=np.random.default_rng(3)
D=np.zeros((N,2));M=np.zeros((N,2)) # drums, music
def add(b,beat,x,g=1,pan=0):
    i=int(beat*B*SR)
    if i>=N:return
    x=x[:N-i]; b[i:i+len(x),0]+=x*g*(1-max(0,pan)); b[i:i+len(x),1]+=x*g*(1+min(0,pan))
T=lambda d:np.arange(int(d*SR))/SR
f=lambda m:440*2**((m-69)/12)
def filt(x,c,k='low'): return sosfilt(butter(2,np.array(c)/(SR/2),k,output='sos'),x)
def saw(fr,t,n=14):
    ph=2*np.pi*(np.cumsum(fr*np.ones_like(t))/SR); return sum(np.sin(k*ph)/k for k in range(1,n))*.6
t=T(.32);kick=np.sin(2*np.pi*(48*t+ 9*(1-np.exp(-t*28))))*np.exp(-t*9)+.3*np.exp(-t*300)
t=T(.2);nz=rng.standard_normal(len(t));clap=filt(nz,[900,5000],'band')*(np.exp(-t*24)+.5*np.exp(-((t-.012)*300)**2))
t=T(.06);hat=filt(rng.standard_normal(len(t)),7500,'high')*np.exp(-t*70)
t=T(.18);oh=filt(rng.standard_normal(len(t)),6500,'high')*np.exp(-t*20)
def pluck(m,d=.4,br=9):
    t=T(d);x=0
    for k in range(1,9): x=x+np.sin(2*np.pi*f(m)*k*t)/k*np.exp(-t*(br+k*3))
    return x*np.minimum(1,t*600)
def bass(m,d):
    t=T(d);return np.tanh(1.6*(saw(f(m),t,7)*.6*np.exp(-t*5)+np.sin(2*np.pi*f(m)*t)*.8))*np.minimum(1,t*400)*np.minimum(1,(d-t)*120)
def meow(base=520,d=.42):
    t=T(d);u=t/d
    fr=base*np.interp(u,[0,.3,.6,1],[.8,1.25,1.15,.65]);ph=2*np.pi*np.cumsum(fr)/SR
    F1=np.interp(u,[0,.2,.5,1],[320,700,950,380]);F2=np.interp(u,[0,.2,.5,1],[2500,2100,1400,800])
    x=0
    for k in range(1,14):
        fk=fr*k;a=np.exp(-((fk-F1)/260)**2)+.6*np.exp(-((fk-F2)/330)**2)+.05
        x=x+a*np.sin(k*ph+.0)
    return x*np.interp(u,[0,.1,.6,1],[0,1,.9,0])*.6
A=[(48,[60,63,67]),(44,[60,63,68]),(41,[60,65,68]),(43,[59,62,67])]
H=[(44,[60,63,68]),(46,[62,65,70]),(48,[63,67,72]),(51,[63,67,70])]
def ch(bar): return (H if 18<=bar<24 else A)[bar%4]
for bar in range(BARS):
    r,c=ch(bar)
    if bar>=33: continue
    if bar==32:
        for m in c+[r-12,r]: add(M,128,pluck(m,2.5,1.2),.22)
        add(D,128,kick,1);add(D,128,clap,.7);continue
    full=bar>=6 and bar!=17 and bar not in(10,)
    for q in range(4):
        b=bar*4+q
        if bar>=2 or q%2==0: add(D,b,kick,.95)
        if bar>=4 and q%2: add(D,b,clap,.55)
        if bar>=1: add(D,b+.5,oh if bar>=8 else hat,.22,.2)
        if full:
            for s in(0,.25,.75): add(D,b+s,hat,.12,-.3)
    pat=[0,.75,1.5,2,2.75,3.5] if bar<18 or bar>=24 else [0,.5,1,1.5,2,2.5,3,3.5]
    if bar>=2:
        for i,o in enumerate(pat): add(M,bar*4+o,bass(r-12+(12 if i%3==2 else 0),.3*B*2),.30)
    for o in([.5,1.5,2.5,3.5] if bar>=1 else [0,2]):
        for j,m in enumerate(c): add(M,bar*4+o,pluck(m,.35,12),.085,(j-1)*.5)
    if 18<=bar<24 or bar>=28:
        for i in range(16): add(M,bar*4+i/4,pluck(c[i%3]+12+(12 if i%4==3 else 0),.25,14),.07,.6*(-1)**i)
# fills
for i in range(16): add(D,68+i/4*1,clap,.08+.03*i) if i<16 and 68+i/4<72 else None
for bar in(17,27):
    for i in range(8): add(D,bar*4+3+i/8,clap,.1+.04*i)
t=T(4*B);u=t/t[-1];ris=rng.standard_normal(len(t));ris=filt(ris,3000,'high')*u**2
add(M,68,ris,.10);add(M,108,ris,.08)
t=T(1.6);cr=filt(rng.standard_normal(len(t)),4000,'high')*np.exp(-t*3)
for b in(8,40,72,80,96,112,128): add(D,b,cr,.22)
# the chart plays the lead melody
for k,(b,l,d,kd) in enumerate(EV):
    c=ch(int(b//4))[1]; m=(c[int(b*2)%2]+12) if l==0 else (c[2-int(b)%2]+12+(12 if b>=112 else 0))
    if kd=='tap':
        add(M,b,pluck(m,.5,6),.30,-.35 if l==0 else .35)
        add(M,b,pluck(m+12,.2,16),.10)
    elif kd=='hold':
        t=T(d*B);x=saw(f(m)*(1+.006*np.sin(2*np.pi*5.5*t)*np.minimum(1,t*3)),t,8);x=filt(x,2600)*np.minimum(1,t*60)*np.minimum(1,(d*B-t)*40)
        add(M,b,x,.19,-.3 if l==0 else .3); add(M,b+d,pluck(m+12,.4,8),.2)
    else:
        t=T(d*B);xs=np.array([abs(laser_x(r,1)) for r in np.arange(0,d+.02,.01)])
        px=np.interp(t/B,np.arange(len(xs))*.01,xs);sc=f(c[0]+12)*2**((px-40)/290*12/12)
        x=saw(sc*(1+.008*np.sin(2*np.pi*6*t)),t,6)*np.minimum(1,t*60)*np.minimum(1,(d*B-t)*40);add(M,b,x,.16)
for b,p in[(0,430),(4,520),(5,520),(6,520),(7,760),(32,560),(56,520),(57,640),(80,700),(104,600),(105,700),(124,500),(125.5,600),(127,700),(131,520),(133,390)]: add(M,b,meow(p,.45 if b not in(133,0) else .8),.26)
# sidechain, echo, master
env=np.ones(N)
for b in range(8,128):
    i=int(b*B*SR);n=int(.2*SR);env[i:i+n]=np.minimum(env[i:i+n],.45+.55*np.linspace(0,1,n))
M*=env[:,None];e=int(.75*B*SR);W=M.copy();W[e:]+=.18*M[:-e,::-1];W[2*e:]+=.07*M[:-2*e]
X=np.tanh((D*.75+W*1.0)*1.15);X/=np.abs(X).max()/.93
X[-int(.4*SR):]*=np.linspace(1,0,int(.4*SR))[:,None]
wavfile.write('music.wav',SR,(X*32767).astype(np.int16));print(DUR,np.sqrt((X**2).mean()))
