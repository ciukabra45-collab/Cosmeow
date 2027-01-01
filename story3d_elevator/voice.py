from tts import *
V=('am_fenrir',1.22,1.08)
# who speaks (colour, mouth), text, gap, caption
L=[('N',"Your elevator is taking the stairs.",.10,"Your ELEVATOR | is taking | the STAIRS."),
('B',"What are you doing?!",.06,"WHAT are you | DOING?!"),('E',"Cardio.",.14,"Cardio."),
('N',"He's on floor two, and he's already sweating.",.08,"He's on | FLOOR TWO, | and he's already | SWEATING."),
('N',"You live on floor nine.",.14,"You live on | FLOOR NINE."),
('B',"Can I get in?",.05,"Can I | GET IN?"),('E',"Absolutely not.",.12,"Absolutely NOT."),
('N',"So you carry your own groceries. And he plays you elevator music.",.10,"So you carry | your own | GROCERIES. | And he plays you | ELEVATOR MUSIC."),
('N',"On floor four, a guy's been waiting since Tuesday.",.06,"On FLOOR FOUR, | a guy's been | waiting since | TUESDAY."),
('N',"Your elevator just walks past him.",.14,"Your elevator | just WALKS PAST | him."),
('N',"On floor six, he opens his doors. Just to breathe.",.14,"On FLOOR SIX, | he opens | his DOORS. | Just to BREATHE."),
('B',"Why won't you just go up?!",.10,"WHY won't you | just GO UP?!"),
('N',"He looks left. He looks right.",.14,"He looks LEFT. | He looks RIGHT."),
('E',"This morning, somebody farted in me.",.16,"This morning, | SOMEBODY | FARTED | in me."),
('E',"From floor one, to floor nine.",.10,"From floor ONE | to floor NINE."),('E',"And nobody said a word.",.35,"And NOBODY | said a word."),
('B',"It wasn't me!",.05,"It WASN'T ME!"),('E',"I know. I've got a camera.",.20,"I know. | I've got | a CAMERA."),
('N',"Then you get to floor nine. And there's your grandma.",.22,"Then you get to | FLOOR NINE. | And there's | your GRANDMA."),
('G',"Going down?",.62,"Going DOWN?"),
('N',"And that's why,",.10,"And THAT'S WHY...")]
t=.03; out=[]; A=np.zeros(24000*70)
for i,(w,s,g,cap) in enumerate(L):
    a=say(s,*V); k=int(t*24000); A[k:k+len(a)]+=a; e=[float(np.sqrt((a[j*800:j*800+800]**2).mean())) for j in range(len(a)//800+1) if len(a[j*800:j*800+800])]
    out.append(dict(i=i,who=w,t=round(t,3),d=round(len(a)/24000,3),cap=cap,env=e)); t+=len(a)/24000+g
A=A[:int(t*24000)]; json.dump(dict(D=t,L=out),open('tl.json','w')); wavfile.write('voice.wav',24000,A.astype(np.float32)); print('TOTAL',t)
for o in out: print(o['i'],o['who'],o['t'],o['d'],o['cap'])
