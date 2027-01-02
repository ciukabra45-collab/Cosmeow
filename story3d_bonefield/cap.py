import json,subprocess,skia,sys,os
TL=json.load(open('tl.json')); D=TL['D']; W,H=1080,1920; TF=skia.Typeface.MakeFromFile('/home/claude/cosmeow/l.ttf'); import math; COLS=dict(N=0xFFFFFFFF,H=0xFFFFD84A,S=0xFFFF6A5A)
C=[]
for o in TL['L']:
    ch=[x.strip() for x in o['cap'].split('|')]; n=[len(x)+3 for x in ch]; t=o['t']
    for x,k in zip(ch,n): d=o['d']*k/sum(n); C.append([t,t+d,x,o['who']]); t+=d
    C[-1][1]+=.12
def text(c,s,x,y,size,col):
    f=skia.Font(TF,size); w=f.measureText(s)
    if w>900: size*=900/w; f=skia.Font(TF,size); w=f.measureText(s)
    p=skia.Paint(Color=0xFF120A1E,AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=size*.26,StrokeJoin=skia.Paint.kRound_Join); c.drawString(s,x-w/2,y+size*.06,f,p); c.drawString(s,x-w/2,y,f,skia.Paint(Color=col,AntiAlias=True))
LL=TL['L']; T_=[o['t'] for o in LL]; E_=[o['t']+o['d'] for o in LL]; SNAP=E_[4]+.14; HIC=[E_[7]+.22,E_[7]+.80,E_[7]+1.38]
d6=(E_[6]-T_[6])/4; d8=(E_[8]-T_[8])/3; CNT=[(T_[2]+.55,10),(T_[3],9),(T_[3]+.35,8)]+[(T_[6]+d6*i,7-i) for i in range(4)]+[(T_[8]+d8*i,3-i) for i in range(3)]+[(T_[9]-.08,0)]
NOISE=[(SNAP,1.0)]+[(h,.85+.07*i) for i,h in enumerate(HIC)]+[(T_[9]+.05,.9),(T_[9]+.35,1.0)]; CARD=[(SNAP,.95,'TOO LOUD!')]+[(h,.46,x) for h,x in zip(HIC,('HIC!','HIC!!','HIC!!!'))]+[(E_[9]+.12,.62,'OOPS...')]
PF=lambda col,**k:skia.Paint(Color=col,AntiAlias=True,**k); ST=skia.Paint.kStroke_Style
def rr(c,x,y,w,h,r,p): c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r,p)
def boneicon(c,x,y,s,col):
    for p in(PF(0xFF10131C,Style=ST,StrokeWidth=9*s),PF(col)):
        c.save(); c.translate(x,y); c.rotate(-35); pa=skia.Path(); pa.addRect(skia.Rect.MakeLTRB(-20*s,-5*s,20*s,5*s)); [pa.addCircle(a*21*s,b*6.5*s,8.5*s) for a in(-1,1) for b in(-1,1)]; c.drawPath(pa,p); c.restore()
def put(c,s,x,y,size,col,al=255):
    f=skia.Font(TF,size); w=f.measureText(s); c.drawString(s,x-w/2,y,f,PF((al<<24)|(col&0xFFFFFF)))
def hud(c,t):
    t0=T_[2]+.55
    if t<t0: return
    n,tc=[(v,a) for a,v in CNT if a<=t][-1]; big=t>=T_[11]-.05
    if big: u=min(1,(t-T_[11]+.05)/1.15); n=int(206*(1-(1-u)**3)); tc=T_[11]+1.05 if u>=1 else t
    k=(1-(1-min(1,(t-t0)/.25))**3)*(1+.16*max(0,1-(t-tc)*4)); hot=big or n==0; col=0xFFFF4B3E if big else 0xFF86E05A if n==0 else 0xFFFFFFFF
    c.save(); c.translate(540,168); c.scale(k,k); rr(c,-280,-64,560,128,64,PF(0xE60C1018)); rr(c,-280,-64,560,128,64,PF(0xFFFF4B3E if big else 0xFFB9D2E8,Style=ST,StrokeWidth=6)); boneicon(c,-208,0,1.45,0xFFF2F4EE); put(c,'BONES LEFT',-26,-8 if n<100 else 14,38 if n<100 else 42,0xFFB9D2E8); put(c,str(n),190,28,84 if n<100 else 76,col)
    nz_=.07+.04*math.sin(t*5)**2
    for a,g in NOISE:
        if t>=a: nz_=max(nz_,g*math.exp(-(t-a)*3.2))
    for i in range(18):          # noise meter
        on=i/18<nz_; q=0xFF58D68A if i<8 else 0xFFFFC43A if i<13 else 0xFFFF4B3E; rr(c,-130+i*14.8,12,10,26,4,PF(q if on else 0xFF27303E)) if n<100 and i<14 else None
    c.restore()
    for a,d,s in CARD:
        u=t-a
        if 0<=u<d: v=min(1,u/.12); z=(1+.25*(1-v))*(1-max(0,(u-d+.12)/.12)); c.save(); c.translate(540,330); c.rotate(-4); c.scale(max(.01,z),max(.01,z)); f=skia.Font(TF,76); w=f.measureText(s)+90; rr(c,-w/2,-58,w,116,30,PF(0xFF10131C)); rr(c,-w/2+8,-50,w-16,100,24,PF(0xFFFF4B3E)); put(c,s,0,27,76,0xFFFFFFFF); c.restore()
src=sys.argv[1]; out=sys.argv[2]; fps=30
dec=subprocess.Popen(f'ffmpeg -v error -framerate 30 -i {src}/%04d.png -vf "hqdn3d=0:0:3:3,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5" -f rawvideo -pix_fmt rgba -',shell=True,stdout=subprocess.PIPE)
enc=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s {W}x{H} -r {fps} -i - -i mix.wav -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 18 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart {out}',shell=True,stdin=subprocess.PIPE)
s=skia.Surface(W,H); c=s.getCanvas(); n=0
import numpy as np
while 1:
    b=dec.stdout.read(W*H*4)
    if len(b)<W*H*4: break
    im=skia.Image.fromarray(np.frombuffer(b,np.uint8).reshape(H,W,4),colorType=skia.kRGBA_8888_ColorType)
    for j in(0,):
        t=n/fps; c.drawImage(im,0,0)
        for a,z,x,w in C:
            if a<=t<z:
                u=min(1,(t-a)/.11); k=.75+.25*(1-(1-u)**2)+.07*max(0,1-abs(u-.7)*4); big=x.isupper(); c.save(); c.translate(540,1690 if x=='NO.' else 1430); c.scale(k,k); text(c,x,0,0,112 if big else 88,(0xFFFFE04A if big and w=='N' else COLS[w])); c.restore(); break
        hud(c,t); enc.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    n+=1
enc.stdin.close(); enc.wait(); print(n,'frames')
