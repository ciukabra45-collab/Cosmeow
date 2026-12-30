import math
# beats on a tempo map: every level is faster. The last frame flows into the first one.
PRE=2; L1,L2,L3,END,LAST=2,18,42,74,80
MAP=[(0,130),(L1,100),(L2,125),(L3,150),(END,100),(END+4,130)]
B=.5               # visual seconds per beat (scroll speed follows the tempo)
_T=[0.0]
for (b0,q),(b1,_) in zip(MAP,MAP[1:]+[(LAST,0)]): _T.append(_T[-1]+(b1-b0)*60/q)
DUR=_T[-1]
def tm(b):         # beat -> seconds
    i=max([k for k,(b0,_) in enumerate(MAP) if b>=b0] or [0]); return _T[i]+(b-MAP[i][0])*60/MAP[i][1]
def beat(t):       # seconds -> beat
    i=max([k for k in range(len(MAP)) if t>=_T[k]-1e-9] or [0]); return MAP[i][0]+(t-_T[i])*MAP[i][1]/60
BARS=(END-PRE)//4
P=["L.R.L.R.","L...R.L.","..R.L...","L.R.B...",                      # level 1
"L..RL.R.","R..LR.L.","L..RL.R.","B.L.R.B.","........","LRLRLR..",      # level 2
"LRLRLRLR","L..RLRL.",".RLRL...","..B.L.R.","RLRLRLRL","R..LRLR.",".LRLR...","LRLR.B..","B......."]  # level 3
EV=[]   # (beat, lane, dur, kind) lane 0=L 1=R
for bar,s in enumerate(P):
    for i,c in enumerate(s):
        for l in {'L':[0],'R':[1],'B':[0,1],'.':[]}[c]: EV.append((PRE+bar*4+i/2,l,0,'tap'))
SQ=PRE+8*4
EV+=[(SQ,0,1.6,'hold'),(SQ+2,1,1.6,'hold')]; EV.sort()
GHOST=[(e[0]+LAST,)+e[1:] for e in EV if e[0]<12]      # seen coming at the end, for the loop
T0={e[0] for e in EV if e[1]==0 and e[3]=='tap'}; BOTH=sorted(e[0] for e in EV if e[1]==1 and e[3]=='tap' and e[0] in T0)
def level(b): return 1 if b<L2 else 2 if b<L3 else 3
def combo(b):
    n=0;last=-9
    for e in EV:
        if e[0]<=b+1e-6: n+=1; last=e[0]
    return n,last
if __name__=='__main__':
    for l in(0,1):
        q=[e for e in EV if e[1]==l]; g=[(round(tm(b[0])-tm(a[0]+a[2]),2),a[0],b[0]) for a,b in zip(q,q[1:])]; print(l,sorted(g)[:4])
    print(DUR,len(EV),[round(tm(x),2) for x in(L1,L2,L3,END)])
