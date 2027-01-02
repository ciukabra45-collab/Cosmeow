from tts import *
V=('am_fenrir',1.20,1.03); VS=('am_fenrir',.92,.76)
L=[('N',"El Seal bone just walked into your house.",.42,"EL SILBÓN | just walked | into your HOUSE."),
('S',"Ow.",.35,"OW."),
('N',"He's too tall for your door.",.15,"He's TOO TALL | for your DOOR."),
('N',"So you run!",1.05,"So you | RUN!"),
('N',"He finds the lamp.",.85,"He finds | the LAMP."),
('N',"Then, he finds your skateboard.",.40,"Then, he finds | your | SKATEBOARD."),
('N',"And he goes right past you.",.25,"And he goes | RIGHT PAST you."),
('N',"Into the kitchen.",1.25,"Into | the KITCHEN."),
('N',"Silence.",.75,"SILENCE."),
('N',"But he gets up.",1.05,"But he | GETS UP."),
('N',"You're in the corner. And he reaches out his hand.",.75,"You're in | the CORNER. | And he | reaches out | his HAND."),
('S',"You dropped this.",.55,"You DROPPED | this."),
('H',"Oh. Thanks.",.40,"Oh. | THANKS."),
('N',"And then, he goes home.",.50,"And then, | he GOES HOME."),
('S',"Ow.",.65,"OW.")]
t=.03; out=[]; A=np.zeros(24000*70)
for i,(w,s,g,cap) in enumerate(L):
    a=say(s,*(VS if w=='S' else V)); k=int(t*24000); A[k:k+len(a)]+=a; e=[float(np.sqrt((a[j*800:j*800+800]**2).mean())) for j in range(len(a)//800+1) if len(a[j*800:j*800+800])]
    out.append(dict(i=i,who=w,t=round(t,3),d=round(len(a)/24000,3),cap=cap,env=e)); t+=len(a)/24000+g
A=A[:int(t*24000)]; json.dump(dict(D=t,L=out),open('tl.json','w')); wavfile.write('voice.wav',24000,A.astype(np.float32)); print('TOTAL',t)
for o in out: print(o['i'],o['who'],o['t'],o['d'],o['cap'])
