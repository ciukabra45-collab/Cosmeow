from tts import *
N=('am_onyx',.98,1); W=("am_puck",.95,1.12)
L=[(N,"It's three A M, and your reflection is late.",.30,"It's 3 AM, | and your | REFLECTION | is late."),(N,"Only by one second.",.45,"Only by | one second."),(N,"You wave.",.75,"You wave."),(N,"It waves back. Too late.",.45,"It waves back. | TOO LATE."),(N,"You blink.",.45,"You blink."),(N,"It doesn't.",.65,"IT DOESN'T."),
(N,"You step back.",.35,"You step back."),(N,"It steps closer.",.65,"It steps CLOSER."),(N,"It's just the glass, right?",.35,"It's just | the glass... right?"),(N,"So you turn off the lamp.",.75,"So you turn off | the lamp."),(N,"No light. No reflection.",.85,"No light. | No reflection."),(N,"But he's still there.",.70,"But he's | STILL THERE."),(N,"He was never a reflection.",1.25,"He was NEVER | a reflection."),
(N,"He writes two words on the glass.",.55,"He writes two words | on the glass."),(W,"My turn.",.95,"MY TURN."),(N,"Then the lamp comes back on.",.45,"Then the lamp | comes back on."),(N,"But now, you're outside.",.70,"But now... | YOU'RE OUTSIDE."),(N,"He waves.",.55,"He waves."),(N,"You wave back. One second late.",.95,"You wave back. | ONE SECOND LATE.")]
t=.15; out=[]; A=np.zeros(24000*70)
for i,(v,s,g,cap) in enumerate(L):
    a=say(s,*v); k=int(t*24000); A[k:k+len(a)]+=a*(.8 if v is W else 1); out.append(dict(i=i,who='NW'[v is W],t=round(t,3),d=round(len(a)/24000,3),cap=cap)); t+=len(a)/24000+g
D=round(t*30)/30; json.dump(dict(D=D,L=out),open('s/tl.json','w')); wavfile.write('s/voice.wav',24000,A[:int(D*24000)].astype(np.float32)); print('TOTAL',D)
for o in out: print(o['i'],o['t'],o['d'],o['cap'])
