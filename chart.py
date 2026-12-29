BPM=128; B=60/BPM; BARS=34; DUR=BARS*4*B
P={2:"L...R...",3:"L...R...",4:"L.R.L.R.",5:"L.R.L.B.",6:"L.L.R.R.",7:"L.L.R.R.",8:"L.R.LRL.",9:"R.L.RLB.",
10:"......R.",11:"......L.",13:"......B.",14:"L.R.B...",15:"R.L.B...",16:"LRL.RLR.",17:"LRLRB...",
20:"L.R.L.R.",21:"LRL.RLB.",23:"......B.",24:"L..R..L.",25:"R..L..R.",26:"L..R..LR",27:"L.R.LRB.",
28:"LRLRLRL.",29:"RLRLRLR.",30:"LRLRLRB.",31:"B..B..B.",32:"B......."}
# events: (beat, lane, dur, kind) lane 0=L 1=R
EV=[]
for bar,s in P.items():
    for i,c in enumerate(s):
        for l in {'L':[0],'R':[1],'B':[0,1],'.':[]}[c]: EV.append((bar*4+i/2,l,0,'tap'))
for bar,o,d,l in [(10,0,2.5,0),(11,0,2.5,1),(12,0,1.5,0),(12,2,1.5,1),(13,0,2.5,0),(13,0,2.5,1)]: EV.append((bar*4+o,l,d,'hold'))
for bar,d,l in [(18,3.5,1),(19,3.5,0),(22,3.5,1),(23,2.5,0)]: EV.append((bar*4,l,d,'laser'))
EV.sort()
import math
KEY=[195,40,330,40,195]
def laser_x(rel,lane):
    rel=max(0,min(3.999,rel)); i=int(rel); u=rel-i; u=.5-.5*math.cos(math.pi*u)
    x=KEY[i]*(1-u)+KEY[i+1]*u
    return x if lane else -x
def hyper(b):
    f=lambda a:max(0,min(1,(b-a)/1.0))
    return f(71.5)*(1-f(95.5))
def combo(b):
    n=0;last=-9
    for e in EV:
        if e[0]<=b+1e-6:
            n+=2 if 80<=e[0]<96 else 1; last=e[0]
    return n,last
