import json, sys, numpy as np, soundfile as sf
P=sys.argv[1]
from scipy.signal import resample_poly
SR=44100; TOTAL=309
d={k:sf.read(f'{P}_{k}.wav') for k in ['intro','about','sheet','key','life1','light1','colour1','love','colour2','life4','colour3','finish','outro']}
dur={k:len(a)/sr for k,(a,sr) in d.items()}
import os
TA,TB,TC,TD,TE,TF,TT=(float(x) for x in os.environ.get('T5','36,58,66,86,282,292,308').split(','))
T={'intro':0.4 if TA<30 else 0.9}; T['about']=T['intro']+dur['intro']+(0.3 if TA<30 else 0.7)
T['sheet']=max(TA+(0.8 if TA<30 else 4.5),T['about']+dur['about']+0.6); T['key']=max(TC-1.5,T['sheet']+dur['sheet']+0.6)
paint=['life1','light1','colour1','love','colour2','life4','colour3']
t0,t1=max(TD-2,T['key']+dur['key']+0.8),TE-5.5; gap=(t1-t0-sum(dur[k] for k in paint))/(len(paint)-1)
t=t0
for k in paint: T[k]=t; t+=dur[k]+gap
T['finish']=280.6; T['outro']=292.8
for k in T: print(k, round(T[k],1), round(T[k]+dur[k],1))
# rinse sfx in gaps after light1, love, life4
R=[]
print('rinse',[round(r,1) for r in R], 'gap',round(gap,1))
json.dump({'T':T,'dur':dur,'R':R,'gap':gap},open(f'{P}_timeline.json','w'))
voice=np.zeros(int(TOTAL*SR))
for k,(a,sr) in d.items():
    if a.ndim>1: a=a.mean(1)
    a=resample_poly(a,147,80) if sr==24000 else a
    i=int(T[k]*SR); voice[i:i+len(a)]+=a[:len(voice)-i]
sfx=np.zeros_like(voice)
for j,r in enumerate(R):
    a,_=sf.read(f'sfx/rinse{j+1}.wav'); i=int(r*SR); sfx[i:i+len(a)]+=a
m,sr=sf.read('music5.wav'); m=m.mean(1) if m.ndim>1 else m
if len(m)<len(voice): m=np.concatenate([m,np.zeros(len(voice)-len(m))])
m=m[:len(voice)]
env=np.abs(voice); w=int(0.3*SR); env=np.convolve(env,np.ones(w)/w,'same'); env=np.clip(env/ (env.max()*0.25),0,1)
k=int(0.5*SR); env=np.convolve(env,np.ones(k)/k,'same')
duck=1-0.72*env
n=len(m); fo=np.ones(n); f=int(2.5*SR); fo[-f:]=np.linspace(1,0,f); fi=int(1.5*SR); fo[:fi]=np.linspace(0,1,fi)
out=m*0.55*duck*fo+voice*1.25+sfx*0.9
out=out/np.abs(out).max()*0.89
sf.write(f'audio_{P}.wav',np.stack([out,out],1),SR)
print('ok')
