from tts import *
V=('am_fenrir',1.15,.97); VS=('am_fenrir',.84,.72)
L=[('N',"There's a man in this field who can't see you.",.10,"There's a MAN | in this field | who CAN'T SEE you."),
('N',"But he can hear everything.",.45,"But he can | HEAR | everything."),
('N',"He lost ten bones. Find them before sunrise, and he lets you go.",.20,"He lost | TEN BONES. | Find them | before SUNRISE, | and he | LETS YOU GO."),
('N',"Nine. Eight.",.25,"NINE. | EIGHT."),
('N',"Don't step on a branch.",1.15,"Don't step | on a BRANCH."),
('N',"Don't breathe.",1.20,"Don't BREATHE."),
('N',"Seven. Six. Five. Four.",.20,"SEVEN. | SIX. | FIVE. | FOUR."),
('N',"And then, you get the hiccups.",1.75,"And then, | you get the | HICCUPS."),
('N',"Three. Two. One.",.30,"THREE. | TWO. | ONE."),
('H',"That's all of them!",.75,"That's ALL | of them!"),
('S',"No.",.55,"NO."),
('S',"Two hundred and six more.",.55,"TWO HUNDRED | AND SIX | MORE."),
('N',"Guess how many bones are in you.",1.5,"Guess | how many BONES | are in YOU.")]
t=.03; out=[]; A=np.zeros(24000*70)
for i,(w,s,g,cap) in enumerate(L):
    a=say(s,*(VS if w=='S' else V)); k=int(t*24000); A[k:k+len(a)]+=a; e=[float(np.sqrt((a[j*800:j*800+800]**2).mean())) for j in range(len(a)//800+1) if len(a[j*800:j*800+800])]
    out.append(dict(i=i,who=w,t=round(t,3),d=round(len(a)/24000,3),cap=cap,env=e)); t+=len(a)/24000+g
A=A[:int(t*24000)]; json.dump(dict(D=t,L=out),open('tl.json','w')); wavfile.write('voice.wav',24000,A.astype(np.float32)); print('TOTAL',t)
for o in out: print(o['i'],o['who'],o['t'],o['d'],o['cap'])
