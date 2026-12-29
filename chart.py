import math
BPM=116; B=60/BPM; BARS=35; DUR=BARS*4*B
END=132            # beat of the very last stomp
MODE=(64,96)       # popcorn eruption
SLEEP=(96,104)     # tiptoe part
X2=(72,96)         # double combo after the follow button
# 8 characters = eighth notes, 16 characters = sixteenths. L, R, B = both feet
P={2:"L...L...",3:"R...R...",4:"L.R.L.R.",5:"L.R.B...",6:"L..R..L.",7:"R..L..B.",
8:"......R.",9:"......L.",10:"LRL.LRL.",11:"RLR.B...",12:"..R.R.R.",13:"..L.L.L.",14:"L.L.R.R.",15:"LRL.B...",
18:"L..R..L.",19:"R..L..B.",20:"..R...R.",21:"..L...L.",22:"LRL.RLR.",23:"B...B...",
24:"L...R...",25:"L.R.L.R.",26:"B..B..B.",27:"L.R.L.B.",
28:"LRLRLRL.",29:"RLRLRLR.",30:"L..R..L.R..L..R.",31:"LRLRL.B.",32:"B..B..B.",33:"B......."}
# events: (beat, lane, dur, kind) lane 0=L 1=R
EV=[]
for bar,s in P.items():
    for i,c in enumerate(s):
        for l in {'L':[0],'R':[1],'B':[0,1],'.':[]}[c]: EV.append((bar*4+i*4/len(s),l,0,'tap'))
for bar,d,l in [(8,2.5,0),(9,2.5,1),(12,3.5,0),(13,3.5,1)]: EV.append((bar*4,l,d,'hold'))
for bar,d,l in [(16,3.5,0),(17,3.5,1),(20,3.5,0),(21,3.5,1)]: EV.append((bar*4,l,d,'lava'))
EV.sort()
T0={e[0] for e in EV if e[1]==0 and e[3]=='tap'}; BOTH=sorted(e[0] for e in EV if e[1]==1 and e[3]=='tap' and e[0] in T0)
KEY=[195,335,120,335,195]   # lava path: distance from the middle at each beat
def lava_x(rel,lane):
    rel=max(0,min(3.999,rel)); i=int(rel); u=rel-i; u=.5-.5*math.cos(math.pi*u)
    x=KEY[i]*(1-u)+KEY[i+1]*u
    return x if lane else -x
def _r(b,s,e,w=1.0):
    f=lambda a:max(0,min(1,(b-a)/w))
    return f(s-w/2)*(1-f(e-w/2))
def hyper(b): return _r(b,*MODE)
def sleep(b): return _r(b,*SLEEP)
def combo(b):
    n=0;last=-9
    for e in EV:
        if e[0]<=b+1e-6:
            n+=2 if X2[0]<=e[0]<X2[1] else 1; last=e[0]
    return n,last
if __name__=='__main__':   # check: one foot never has two things at once
    for l in(0,1):
        q=[e for e in EV if e[1]==l]
        for a,b in zip(q,q[1:]):
            g=(b[0]-a[0]-a[2])*B
            if g<.35: print('tight',l,a,b,round(g,2))
    print(DUR,len(EV),combo(999)[0])
