import json,subprocess,skia,sys,os
TL=json.load(open('e/tl.json')); D=TL['D']; W,H=1080,1920; TF=skia.Typeface.MakeFromFile('/home/claude/cosmeow/l.ttf'); COLS=dict(N=0xFFFFFFFF,W=0xFFFF4A4A,X=0xFFFF7A6A,C=0xFFFF4A4A,P=0xFFFFB03A,B=0xFF7DF0B8,M=0xFF8FC8FF)
C=[]
for o in TL['L']:
    ch=[x.strip() for x in o['cap'].split('|')]; n=[len(x)+3 for x in ch]; t=o['t']
    for x,k in zip(ch,n): d=o['d']*k/sum(n); C.append([t,t+d,x,o['who']]); t+=d
    C[-1][1]+=.12
def text(c,s,x,y,size,col):
    f=skia.Font(TF,size); w=f.measureText(s)
    if w>900: size*=900/w; f=skia.Font(TF,size); w=f.measureText(s)
    p=skia.Paint(Color=0xFF120A1E,AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=size*.26,StrokeJoin=skia.Paint.kRound_Join); c.drawString(s,x-w/2,y+size*.06,f,p); c.drawString(s,x-w/2,y,f,skia.Paint(Color=col,AntiAlias=True))
src=sys.argv[1]; out=sys.argv[2]; fps=30
dec=subprocess.Popen(f'ffmpeg -v error -framerate 30 -i {src}/%04d.png -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5" -f rawvideo -pix_fmt rgba -',shell=True,stdout=subprocess.PIPE)
enc=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s {W}x{H} -r {fps} -i - -i e/mix.wav -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 18 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart {out}',shell=True,stdin=subprocess.PIPE)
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
                u=min(1,(t-a)/.11); k=.75+.25*(1-(1-u)**2)+.07*max(0,1-abs(u-.7)*4); big=x.isupper(); c.save(); c.translate(540,1430 if t<TL["L"][18]["t"]-.05 else 330); c.scale(k,k); text(c,x,0,0,112 if big else 88,(0xFFFF5A5A if big and w=='N' else COLS[w])); c.restore(); break
        enc.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    n+=1
enc.stdin.close(); enc.wait(); print(n,'frames')
