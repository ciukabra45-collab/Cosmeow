import math
BPM=134; B=60/BPM; BARS=37; DUR=BARS*4*B
MID=104            # the toaster pops
CD=96              # eight taps turn up the heat
END=136            # last tap
MODE=(72,104)      # inside the hot toaster
X2=(72,104)
FREEZE=[(114,116),(130,132)]   # nobody moves, the music stops
SW=.6              # swing: the off-beat comes a little late, in the music AND in the steps
def sw(b): i=math.floor(b); f=b-i; return i+(f*2*SW if f<.5 else SW+(f-.5)*2*(1-SW))
P={2:"L...R...",3:"L...R...",4:"L.R.L.R.",5:"L.R.B...",6:"L.RL..R.",7:"R.LR..B.",
8:"......R.",9:"......L.",10:"L.RL.RL.",11:"R.LR.LR.",12:"L.L.R.R.",13:"......B.",
16:"....L.R.",17:"L.R.L.B.",18:"LR..LR..",19:"RL..R.B.",20:"..L...L.",21:"..R...R.",22:"LRLR..B.",23:"RLRL..B.",
24:"L.R.L.R.",25:"L.R.L.R.",26:"B..LR.L.",27:"R..RL.R.",28:"LRLR....",29:"B...L.R.",30:"LRLRL.B.",31:"RLRLR.B.",
32:"LRLR....",33:"LRLRLRL.",34:"B......."}
EV=[]   # (beat, lane, dur, kind) lane 0=L 1=R
for bar,s in P.items():
    for i,c in enumerate(s):
        for l in {'L':[0],'R':[1],'B':[0,1],'.':[]}[c]: EV.append((sw(bar*4+i/2),l,0,'tap'))
for bar,d,l in [(8,2.4,0),(9,2.4,1),(13,2.2,0),(13,2.2,1)]: EV.append((bar*4,l,d,'hold'))
SD=3.2
for bar,l in [(14,1),(15,0),(20,1),(21,0)]: EV.append((bar*4,l,SD,'butter'))
EV.sort()
T0={e[0] for e in EV if e[1]==0 and e[3]=='tap'}; BOTH=sorted(e[0] for e in EV if e[1]==1 and e[3]=='tap' and e[0] in T0)
def slide_x(rel,lane):     # smooth S curves, each foot stays on its own side
    u=max(0,min(1,rel/SD)); x=195+112*math.sin(u*math.pi*4)*min(1,u*6,(1-u)*6); return x if lane else -x
def _r(b,s,e,w=1.0):
    f=lambda a:max(0,min(1,(b-a)/w))
    return f(s-w/2)*(1-f(e-w/2))
def hyper(b): return _r(b,*MODE)
def party(b): return max(0,min(1,(b-MID+.1)*2))
def frozen(b): return any(s<=b<e for s,e in FREEZE)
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
