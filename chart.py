import math
BPM=122; B=60/BPM; BARS=36; DUR=BARS*4*B
MID=116            # midnight
CD=106             # ten taps, 10 9 8 ... 1
END=136            # last tap
MODE=(80,104)      # confetti blizzard
X2=(80,104)
P={2:"L...R...",3:"L...R...",4:"L.R.L.R.",5:"L.R.B...",6:"L.LRL...",7:"R.RLR...",
8:"......R.",9:"......L.",10:"L.R.LRL.",11:"R.L.RLR.",12:"......B.",13:"L.R.L.B.",
16:"LR.LR.L.",17:"RL.RL.B.",18:"L...R...",19:"L...B...",
20:"LRLRL.B.",21:"RLRLR.B.",24:"L..R..L.",25:"R..L..B.",
26:"....L.R.",27:"L.R.L.R.",28:"L.R.B.B.",
29:"B...L.R.",30:"LRLRL.R.",31:"LRLRLRL.",32:"RLRLR.B.",33:"B..B..B.",34:"B......."}
EV=[]   # (beat, lane, dur, kind) lane 0=L 1=R
for bar,s in P.items():
    for i,c in enumerate(s):
        for l in {'L':[0],'R':[1],'B':[0,1],'.':[]}[c]: EV.append((bar*4+i/2,l,0,'tap'))
for bar,d,l in [(8,2.5,0),(9,2.5,1),(12,2.5,0),(12,2.5,1)]: EV.append((bar*4,l,d,'hold'))
for bar,d,l in [(14,3.5,1),(15,3.5,0),(22,3.5,1),(23,3.5,0)]: EV.append((bar*4,l,d,'mouse'))
EV.sort()
T0={e[0] for e in EV if e[1]==0 and e[3]=='tap'}; BOTH=sorted(e[0] for e in EV if e[1]==1 and e[3]=='tap' and e[0] in T0)
KEY=[195,300,70,300,195]     # the mouse runs in a zigzag
def mouse_x(rel,lane):
    rel=max(0,min(3.999,rel)); i=int(rel); u=rel-i; u=.5-.5*math.cos(math.pi*u); x=KEY[i]*(1-u)+KEY[i+1]*u
    return x if lane else -x
def _r(b,s,e,w=1.0):
    f=lambda a:max(0,min(1,(b-a)/w))
    return f(s-w/2)*(1-f(e-w/2))
def hyper(b): return _r(b,*MODE)
def party(b): return max(0,min(1,(b-MID+.1)*2))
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
