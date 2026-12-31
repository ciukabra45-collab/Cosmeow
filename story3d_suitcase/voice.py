from tts import *
V=('am_fenrir',1.22,1.08)
# who speaks (colour, mouth), text, gap, caption
L=[('N',"You're at the airport, and your suitcase is checking you in.",.06,"You're at the | AIRPORT, | and your SUITCASE | is checking | YOU in."),
('A',"Did you pack him yourself?",.05,"Did you | PACK HIM | yourself?"),('S',"Yep.",.12,"Yep."),
('N',"You're on the scale. You're two kilos over.",.10,"You're on | the SCALE. | You're 2 KILOS | over."),
('N',"So it takes off your shoes.",.10,"So it takes off | your SHOES."),('A',"Perfect.",.12,"PERFECT."),
('N',"It puts a sticker on your head. Fragile.",.12,"It puts a sticker | on your HEAD. | FRAGILE."),
('B',"I'm your owner!",.05,"I'm your | OWNER!"),('S',"Not today.",.15,"Not today."),
('N',"Now you're on the belt.",.08,"Now you're | on the BELT."),
('N',"You go through the X ray. They can see your breakfast.",.05,"You go through | the X-RAY. | They can see | your BREAKFAST."),('N',"It's a whole waffle.",.15,"It's a | WHOLE WAFFLE."),
('B',"Why are you doing this?!",.10,"WHY are you | DOING THIS?!"),
('N',"And it takes off its sunglasses.",.20,"And it takes off | its SUNGLASSES."),
('S',"Last summer, I wouldn't close.",.12,"Last summer, | I wouldn't CLOSE."),('S',"So you sat on me.",.10,"So you | SAT ON ME."),('S',"You bounced.",.40,"You BOUNCED."),
('B',"Oh.",.25,"Oh."),
('N',"Then you land, and you're going round and round.",.05,"Then you land, | and you're going | ROUND and ROUND."),('N',"There's a guy with a ribbon. There's a grandma.",.10,"There's a guy | with a RIBBON. | There's a | GRANDMA."),
('N',"And your suitcase picks you up!",.35,"And your SUITCASE | picks you up!"),
('N',"That's not your suitcase.",.25,"That's NOT | your suitcase."),
('N',"Yours took the grandma.",1.0,"Yours took | the GRANDMA.")]
t=.03; out=[]; A=np.zeros(24000*70)
for i,(w,s,g,cap) in enumerate(L):
    a=say(s,*V); k=int(t*24000); A[k:k+len(a)]+=a; e=[float(np.sqrt((a[j*800:j*800+800]**2).mean())) for j in range(len(a)//800+1) if len(a[j*800:j*800+800])]
    out.append(dict(i=i,who=w,t=round(t,3),d=round(len(a)/24000,3),cap=cap,env=e)); t+=len(a)/24000+g
A=A[:int(t*24000)]; json.dump(dict(D=t,L=out),open('tl.json','w')); wavfile.write('voice.wav',24000,A.astype(np.float32)); print('TOTAL',t)
for o in out: print(o['i'],o['who'],o['t'],o['d'],o['cap'])
