from tts import *
N=('am_onyx',1.12,1); X=('bf_isabella',.92,1); M=('bf_emma',1.08,1); C=('bf_emma',.80,.84)
L=[(N,"Your building has nine floors.",.12,"Your building has | NINE floors."),(N,"So why is there a button for ten?",.30,"So why is there | a button for | TEN?"),(N,"You press it. Obviously.",.95,"You PRESS it. | Obviously."),(N,"Floor five. Nobody's there.",.80,"Floor five. | Nobody's there."),(N,"Floor seven. Nobody again.",.20,"Floor seven. | NOBODY again."),(N,"But the doors stay open.",.10,"But the doors | STAY OPEN."),(N,"Like they're letting someone in.",.95,"Like they're letting | SOMEONE in."),
(X,"Too many people.",.35,"TOO MANY PEOPLE."),(N,"You're alone.",.45,"You're ALONE."),(N,"So you count the shadows.",.15,"So you count | the shadows."),(N,"One.",.65,"ONE."),(N,"Two.",.80,"TWO."),(N,"Don't turn around.",.55,"DON'T | turn around."),(N,"Your phone rings. It's Mum.",.20,"Your phone rings. | It's MUM."),(M,"I'm at home. Where are you?",.90,"I'm at home. | Where are you?"),
(N,"Floor ten.",.45,"FLOOR TEN."),(N,"It's your mum.",.75,"It's your | MUM."),(C,"Going up?",.75,"GOING UP?"),(N,"And now, there's a button for eleven.",.35,"And now there's | a button for | ELEVEN.")]
t=.05; out=[]; A=np.zeros(24000*70)
for i,(v,s,g,cap) in enumerate(L):
    a=say(s,*v); k=int(t*24000); w='N' if v is N else 'X' if v is X else 'M' if v is M else 'C'; e=[float(np.sqrt((a[j*800:j*800+800]**2).mean())) for j in range(len(a)//800)]; A[k:k+len(a)]+=a; out.append(dict(i=i,who=w,t=round(t,3),d=round(len(a)/24000,3),cap=cap,env=e)); t+=len(a)/24000+g
D=round(t*30)/30; json.dump(dict(D=D,L=out),open('e/tl.json','w')); wavfile.write('e/voice.wav',24000,A[:int(D*24000)].astype(np.float32)); print('TOTAL',D)
for o in out: print(o['i'],o['t'],o['d'],o['cap'])
