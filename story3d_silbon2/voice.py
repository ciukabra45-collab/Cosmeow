from tts import *
V=('am_fenrir',1.13,.95); VS=('am_fenrir',.86,.74)
L=[('N',"Someone is counting outside your door.",.35,"Someone is | COUNTING | outside | your DOOR."),
('S',"One. Two. Three.",.35,"ONE. | TWO. | THREE."),
('N',"It's El Seal bone. He takes the bones out of his sack, and counts them.",.35,"It's EL SILBÓN. | He takes | the BONES | out of his sack, | and COUNTS them."),
('B',"Why is he counting?",.25,"WHY is he | COUNTING?"),
('G',"To see if they're all there.",.45,"To see if | they're ALL THERE."),
('G',"As long as you can hear him, you're safe.",.40,"As long as | you can HEAR him, | you're SAFE."),
('N',"So you don't sleep.",.15,"So you | DON'T SLEEP."),
('S',"Forty one. Forty two.",.35,"FORTY-ONE. | FORTY-TWO."),
('N',"It's three in the morning.",.15,"It's THREE | in the morning."),
('S',"Ninety eight.",.35,"NINETY-EIGHT."),
('N',"You close your eyes. Just for a second.",1.15,"You CLOSE | your eyes. | Just for | a SECOND."),
('N',"He stopped counting.",1.25,"He STOPPED | counting."),
('S',"One is missing.",1.5,"ONE | IS MISSING.")]
t=.03; out=[]; A=np.zeros(24000*70)
for i,(w,s,g,cap) in enumerate(L):
    a=say(s,*(VS if w=='S' else V)); k=int(t*24000); A[k:k+len(a)]+=a; e=[float(np.sqrt((a[j*800:j*800+800]**2).mean())) for j in range(len(a)//800+1) if len(a[j*800:j*800+800])]
    out.append(dict(i=i,who=w,t=round(t,3),d=round(len(a)/24000,3),cap=cap,env=e)); t+=len(a)/24000+g
A=A[:int(t*24000)]; json.dump(dict(D=t,L=out),open('tl.json','w')); wavfile.write('voice.wav',24000,A.astype(np.float32)); print('TOTAL',t)
for o in out: print(o['i'],o['who'],o['t'],o['d'],o['cap'])
