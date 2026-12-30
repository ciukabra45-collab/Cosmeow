import math
BPM=108; B=60/BPM; BARS=31; DUR=BARS*4*B
MID=100            # the whale's big splash
CD=92              # eight taps puff up the whale
END=116            # last tap
MODE=(68,92)       # glowing sea at night
X2=(68,92)
P={2:"L...R...",3:"L...R...",4:"L.R.L.R.",5:"L.R.B...",6:"L..R..L.",7:"R..L..B.",
8:"......R.",9:"......L.",10:"L.RL.RL.",11:"R.LR.LR.",12:"......B.",13:"L..R..B.",
16:"LR.L.RL.",17:"RL.R..B.",18:"LRLR..B.",19:"RLRL..B.",20:"L...L...",21:"R...R...",22:"LR.LR.B.",
23:"L.R.L.R.",24:"L.R.L.R.",25:"B...L.R.",26:"LRLRL.B.",27:"RLRLR.B.",28:"LRLRLRL.",29:"B......."}
EV=[]   # (beat, lane, dur, kind) lane 0=L 1=R
for bar,s in P.items():
    for i,c in enumerate(s):
        for l in {'L':[0],'R':[1],'B':[0,1],'.':[]}[c]: EV.append((bar*4+i/2,l,0,'tap'))
for bar,d,l in [(8,2.5,0),(9,2.5,1),(12,2.25,0),(12,2.25,1)]: EV.append((bar*4,l,d,'hold'))
for bar,d,l in [(14,3.25,1),(15,3.25,0),(20,3.25,1),(21,3.25,0)]: EV.append((bar*4,l,d,'crab'))
EV.sort()
T0={e[0] for e in EV if e[1]==0 and e[3]=='tap'}; BOTH=sorted(e[0] for e in EV if e[1]==1 and e[3]=='tap' and e[0] in T0)
KEY=[195,85,310,85,195]     # the crab darts sideways, then waits
def crab_x(rel,lane):
    rel=max(0,min(3.999,rel)); i=int(rel); u=min(1,(rel-i)/.7); u=.5-.5*math.cos(math.pi*u); x=KEY[i]*(1-u)+KEY[i+1]*u
    return x if lane else -x
def _r(b,s,e,w=1.0):
    f=lambda a:max(0,min(1,(b-a)/w))
    return f(s-w/2)*(1-f(e-w/2))
def hyper(b): return _r(b,*MODE)
def party(b): return max(0,min(1,(b-MID+.1)*2))
def puff(b):   # 0..1, grows with every tap
    if b<CD or b>=MID+.5: return 0
    if b>=MID: return 1-(b-MID)*2
    i=int(b-CD); return (i+1-math.exp(-(b-CD-i)*9))/8
def combo(b):
    n=0;last=-9
    for e in EV:
        if e[0]<=b+1e-6: n+=2 if X2[0]<=e[0]<X2[1] else 1; last=e[0]
    return n,last
if __name__=='__main__':
    for l in(0,1):
        q=[e for e in EV if e[1]==l]
        for a,b in zip(q,q[1:]):
            g=(b[0]-a[0]-a[2])*B
            if g<.35: print('tight',l,a,b,round(g,2))
    print(DUR,len(EV),combo(999)[0])
