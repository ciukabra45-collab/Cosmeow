from tts import *
N=('am_michael',1.16,1); H=('bm_lewis',1.05,.90); B=('am_fenrir',1.03,1.08); D_=('am_onyx',1.08,1); G=('bf_lily',.95,1.06)
L=[(N,"Your house is at the bus stop. With a suitcase.",.22,"Your HOUSE | is at the | BUS STOP. | With a suitcase."),(N,"You look at it. It looks away.",.3,"You look at it. | It looks away."),(B,"House?!",.12,"HOUSE?!"),(H,"Don't.",.3,"Don't."),(B,"Where are you going?!",.12,"WHERE are | you GOING?!"),(H,"Away.",.3,"Away."),
(N,"It packed the toilet.",.6,"It packed | THE TOILET."),(B,"Is it because I slam the door?",.12,"Is it because | I slam the door?"),(H,"That's my face!",.45,"THAT'S | MY FACE!"),(B,"I'll stop!",.12,"I'll stop!"),
(H,"Every day, you walk in and shout: I'm home!",.12,"Every day, | you walk in | and shout | I'M HOME!"),(B,"So?",.2,"So?"),(H,"No. I am home.",.6,"No. | I AM HOME."),
(N,"Then, the bus comes.",.7,"Then the | BUS COMES."),(D_,"That is not hand luggage.",.25,"That is NOT | hand luggage."),(H,"I'll sit at the back.",.35,"I'll sit | at the back."),
(B,"Wait! Just tell me why!",.25,"WAIT! | Just tell me | WHY!"),(H,"Every summer, you all go to the beach.",.15,"Every summer, | you all go | to the BEACH."),(B,"Yeah?",.25,"Yeah?"),(H,"And who stays home?",.75,"And who | STAYS HOME?"),(N,"Oh.",.45,"Oh."),
(N,"So you do the right thing.",.7,"So you do | the RIGHT THING."),(H,"Finally.",.6,"Finally."),(B,"Wait. Where's Grandma?",.55,"Wait... | WHERE'S GRANDMA?"),(G,"Bit draughty.",.9,"Bit draughty.")]
t=.05; out=[]; A=np.zeros(24000*70)
for i,(v,s,g,cap) in enumerate(L):
    a=say(s,v[0],v[1],v[2]); k=int(t*24000); A[k:k+len(a)]+=a; e=[float(np.sqrt((a[int(j*800):int(j*800)+800]**2).mean())) for j in range(int(len(a)/800)+1) if len(a[int(j*800):int(j*800)+800])]
    out.append(dict(i=i,who='NHBDG'[[N,H,B,D_,G].index(v)],t=round(t,3),d=round(len(a)/24000,3),cap=cap,env=e)); t+=len(a)/24000+g
A=A[:int(t*24000)]; json.dump(dict(D=t,L=out),open('tl.json','w')); wavfile.write('voice.wav',24000,A.astype(np.float32)); print('TOTAL',t)
for o in out: print(o['i'],o['who'],o['t'],o['d'],o['cap'])
