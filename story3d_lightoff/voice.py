from tts import *
V=('am_fenrir',1.04,.90); VS=V
L=[('N',"If your light goes out in this field, don't move.",.55,"If your LIGHT | goes OUT | in this field, | DON'T MOVE."),
('N',"Because he does.",.75,"Because | HE DOES."),
('N',"He was by the trees.",.75,"He WAS | by the TREES."),
('N',"Now he isn't.",.45,"Now | he ISN'T."),
('N',"You hit the lamp. Come on. Come on.",.50,"You hit | the LAMP. | Come on. | COME ON."),
('N',"You can hear him, walking on the bones.",1.55,"You can HEAR him, | WALKING | on the BONES."),
('N',"Don't. Turn. Around.",2.0,"DON'T. | TURN. | AROUND."),
('N',"He's gone.",.95,"He's GONE."),
('N',"The moon comes out. You can see your shadow.",.75,"The MOON | comes out. | You can see | your SHADOW."),
('N',"But that's not your hat.",3.3,"But that's | NOT YOUR HAT.")]
t=.03; out=[]; A=np.zeros(24000*70)
for i,(w,s,g,cap) in enumerate(L):
    a=say(s,*(VS if w=='S' else V)); k=int(t*24000); A[k:k+len(a)]+=a; e=[float(np.sqrt((a[j*800:j*800+800]**2).mean())) for j in range(len(a)//800+1) if len(a[j*800:j*800+800])]
    out.append(dict(i=i,who=w,t=round(t,3),d=round(len(a)/24000,3),cap=cap,env=e)); t+=len(a)/24000+g
A=A[:int(t*24000)]; json.dump(dict(D=t,L=out),open('tl.json','w')); wavfile.write('voice.wav',24000,A.astype(np.float32)); print('TOTAL',t)
for o in out: print(o['i'],o['who'],o['t'],o['d'],o['cap'])
