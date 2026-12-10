import json, numpy as np, soundfile as sf, sys
from scipy.signal import resample_poly
SR=44100
m,sr=sf.read('/home/claude/vid/music5.wav'); m=m.mean(1) if m.ndim>1 else m
def fade(x,a,b):
    x=x.copy(); fa=int(a*SR); fb=int(b*SR); x[:fa]*=np.linspace(0,1,fa); x[-fb:]*=np.linspace(1,0,fb); return x
which=sys.argv[1]
if which=='ef':
    tl=json.load(open('ef_tl.json')); segs=json.load(open('narr_ef.json')); N=int(tl['total']*SR)
    v=np.zeros(N)
    for (k,_),st in zip(segs,tl['starts']):
        a,s=sf.read(f'ef_{k}.wav'); a=a.mean(1) if a.ndim>1 else a; a=resample_poly(a,147,80) if s==24000 else a
        i=int(st*SR); v[i:i+len(a)]+=a[:N-i]
    mus=fade(m[int(2*SR):int(2*SR)+N],1.0,1.5)
    out=mus*0.22+v*1.2
else:
    N=int(16.2*SR); out=fade(m[int(1*SR):int(1*SR)+N],1.0,1.5)*0.9
out=out/np.abs(out).max()*0.89; sf.write(f'aud_{which}.wav',np.stack([out,out],1),SR); print('ok',len(out)/SR)
