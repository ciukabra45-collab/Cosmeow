from tts import *
N=('am_michael',1.16,1); P=('bm_george',1.12,1.07); B=('am_puck',1.05,1.30); M=('bf_emma',1.0,1)
L=[(N,"It's three A M, and there's a penguin in your fridge.",.12,"It's 3 AM, | and there's a | PENGUIN | in your fridge."),(N,"You stare at him. He stares at you.",.25,"You stare at him. | He stares at you."),(N,"Then, he slowly shuts the door.",.75,"Then he slowly | shuts the door."),(N,"So you open it again.",.1,"So you | open it again."),
(P,"Do you mind?!",.22,"DO YOU MIND?!"),(B,"Who are you?!",.12,"WHO ARE YOU?!"),(P,"Norman. I do the light.",.25,"Norman. | I do the light."),(B,"You do the light?",.2,"You DO the light?"),(P,"Door opens, light on.",.12,"Door opens, | LIGHT ON."),(P,"Door shuts, light off.",.3,"Door shuts, | LIGHT OFF."),(P,"Eleven years. No holidays!",.2,"Eleven years. | NO HOLIDAYS."),
(P,"You opened this door forty one times yesterday.",.1,"You opened this door | 41 TIMES | yesterday."),(B,"I was hungry!",.05,"I was hungry!"),(P,"You didn't take anything!",1.15,"You didn't | TAKE ANYTHING!"),(N,"Something knocks. From the freezer.",.2,"Something knocks. | From the FREEZER."),(B,"What's in the freezer?",.45,"What's in | the freezer?"),(P,"We do not talk about the freezer.",.75,"We do NOT talk | about the freezer."),
(N,"Footsteps! It's Mum!",.05,"FOOTSTEPS! | It's Mum!"),(P,"Hide!",.1,"HIDE!"),(N,"He pulls you in.",1.0,"He pulls you in."),(N,"The door opens.",.12,"The door opens."),(N,"So you do the only thing you can.",.75,"So you do the | only thing you can."),(B,"Evening.",.7,"Evening."),(N,"Mum slowly shuts the door.",.75,"Mum slowly | shuts the door."),(P,"You're hired.",.4,"You're HIRED."),(M,"It's three A M, and there's a child in my fridge.",.12,"It's 3 AM, | and there's a | CHILD | in my fridge.")]
t=.05; out=[]; A=np.zeros(24000*70)
for i,(v,s,g,cap) in enumerate(L):
    a=say(s,v[0],v[1],v[2]); k=int(t*24000); A[k:k+len(a)]+=a; e=[float(np.sqrt((a[int(j*800):int(j*800)+800]**2).mean())) for j in range(int(len(a)/800)+1) if len(a[int(j*800):int(j*800)+800])]
    out.append(dict(i=i,who='NPBM'[[N,P,B,M].index(v)],t=round(t,3),d=round(len(a)/24000,3),cap=cap,env=e)); t+=len(a)/24000+g
D=t+.0; A=A[:int(D*24000)]; json.dump(dict(D=D,L=out),open('tl.json','w')); wavfile.write('voice.wav',24000,A.astype(np.float32)); print('TOTAL',D)
for o in out: print(o['i'],o['who'],o['t'],o['d'],o['cap'])
