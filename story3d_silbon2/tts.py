import numpy as np,onnxruntime as ort,json,subprocess,re
from scipy.signal import resample_poly
from scipy.io import wavfile
V=json.load(open('kk/kokoro_onnx/config.json'))['vocab']; S=ort.InferenceSession('k.onnx',providers=['CPUExecutionProvider'])
def ph(t,l):
    out=''
    for p in re.findall(r"[^,.!?;:—…]+|[,.!?;:—…]+",t):
        if re.match(r"[,.!?;:—…]",p): out+=p[0] if p!='...' else '…'; out+=' '
        else:
            if not p.strip(): continue
            x=subprocess.run(['espeak-ng','-q','--ipa=3','-v',l,p.strip()],capture_output=True,text=True).stdout.strip().replace('\n',' '); out+=x
    out=out.replace('\u200d','').replace('_','').replace('ː','ː')
    for a,b in(('t͡ʃ','ʧ'),('tʃ','ʧ'),('d͡ʒ','ʤ'),('dʒ','ʤ'),('eɪ','A'),('aɪ','I'),('aʊ','W'),('ɔɪ','Y'),('oʊ','O'),('əʊ','Q'),('r','ɹ'),('x','k'),('ɐ','ə'),('ɬ','l')): out=out.replace(a,b)
    return out.strip().replace('ə ˈɛm','ˌA ˈɛm')
def say(text,voice,speed=1,pitch=1):
    l='en-gb' if voice[0]=='b' else 'en-us'; p=ph(text,l); ids=[V[c] for c in p if c in V]; miss={c for c in p if c not in V}
    st=np.fromfile(f'node_modules/kokoro-js/voices/{voice}.bin',np.float32).reshape(-1,1,256)[min(len(ids),509)]
    a=S.run(None,{S.get_inputs()[0].name:np.array([[0,*ids,0]],np.int64),'style':st,'speed':np.array([speed/pitch],np.float32)})[0].squeeze()
    n=np.abs(a)>.012; i=np.where(n)[0]; a=a[max(0,i[0]-400):i[-1]+1800]
    if pitch!=1: a=resample_poly(a,100,int(100*pitch))
    a=a/np.abs(a).max()*.9; print(f'{len(a)/24000:.2f}s',voice,p,miss or '',flush=True); return a
if __name__=='__main__':
    for v in('bm_george','am_puck','am_michael'): wavfile.write(f't_{v}.wav',24000,say("It's three A.M., and there's a penguin in your fridge.",v))
