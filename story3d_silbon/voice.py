from tts import *
V=('am_fenrir',1.13,.95)
L=[('N',"Someone is whistling outside your window.",1.15,"Someone is | WHISTLING | outside | your WINDOW."),
('N',"It's loud. Like he's right there.",.45,"It's LOUD. | Like he's | RIGHT THERE."),
('N',"So you look. But there's nobody. Just grass, and one tall tree.",.55,"So you LOOK. | But there's | NOBODY. | Just grass, | and one | TALL TREE."),
('N',"You don't have a tree.",.95,"You DON'T HAVE | a TREE."),
('N',"Your grandma knows that tune.",.30,"Your GRANDMA | knows that tune."),
('G',"El Seal bone. The Whistler.",.40,"EL SILBÓN. | THE WHISTLER."),
('N',"He walks the plains at night, with a sack on his back. And it rattles.",.60,"He walks the | PLAINS at night, | with a SACK | on his back. | And it RATTLES."),
('B',"What's in it?",.25,"WHAT'S IN IT?"),('G',"Bones.",.55,"BONES."),
('N',"But listen. The whistle is getting quieter.",1.0,"But LISTEN. | The whistle | is getting | QUIETER."),
('B',"He's leaving!",.25,"He's LEAVING!"),('G',"No.",.35,"NO."),
('G',"When he sounds close, he's far away.",.45,"When he sounds | CLOSE, | he's FAR AWAY."),
('G',"And when he sounds far away.",1.0,"And when | he sounds | FAR AWAY..."),
('N',"You can't hear him at all now.",3.0,"You CAN'T HEAR | HIM | at all now.")]
t=.03; out=[]; A=np.zeros(24000*70)
for i,(w,s,g,cap) in enumerate(L):
    a=say(s,*V); k=int(t*24000); A[k:k+len(a)]+=a; e=[float(np.sqrt((a[j*800:j*800+800]**2).mean())) for j in range(len(a)//800+1) if len(a[j*800:j*800+800])]
    out.append(dict(i=i,who=w,t=round(t,3),d=round(len(a)/24000,3),cap=cap,env=e)); t+=len(a)/24000+g
A=A[:int(t*24000)]; json.dump(dict(D=t,L=out),open('tl.json','w')); wavfile.write('voice.wav',24000,A.astype(np.float32)); print('TOTAL',t)
for o in out: print(o['i'],o['who'],o['t'],o['d'],o['cap'])
