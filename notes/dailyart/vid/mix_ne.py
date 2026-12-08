# Narration mix for the NEWEND layout (T5="8,12,12,18,180,280,300", NE=180,250)
# usage: python3 mix_ne.py <prefix>   (needs <prefix>_{intro,about,key,life1,light1,colour1,love,colour2,life4,colour3,finish,detail2,hl,outro}.wav)
import sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly
P = sys.argv[1]; SR = 44100; TOTAL = 300
keys = ['intro','about','key','life1','light1','colour1','love','colour2','life4','colour3','finish','detail2','hl','outro']
d = {k: sf.read(f'{P}_{k}.wav') for k in keys}; dur = {k: len(a) / sr for k, (a, sr) in d.items()}
T = {'intro': 0.4, 'about': 6.3, 'key': 18.4}
paint = ['life1','light1','colour1','love','colour2','life4','colour3']
t0, t1 = max(27, T['key'] + dur['key'] + 1), 176; gap = (t1 - t0 - sum(dur[k] for k in paint)) / (len(paint) - 1); t = t0
for k in paint: T[k] = t; t += dur[k] + gap
T['finish'] = 181.6; T['detail2'] = 221.0; T['hl'] = 251.2; T['outro'] = 284.0
for k in keys: print(k, round(T[k], 1), round(T[k] + dur[k], 1))
v = np.zeros(int(TOTAL * SR))
for k, (a, sr) in d.items():
    a = a.mean(1) if a.ndim > 1 else a; a = resample_poly(a, 147, 80) if sr == 24000 else a
    i = int(T[k] * SR); v[i:i + len(a)] += a[:len(v) - i]
m, sr = sf.read('music5.wav'); m = m.mean(1) if m.ndim > 1 else m
m = np.concatenate([m, np.zeros(max(0, len(v) - len(m)))])[:len(v)]
env = np.convolve(np.abs(v), np.ones(int(.3 * SR)) / int(.3 * SR), 'same'); env = np.clip(env / (env.max() * .25), 0, 1)
env = np.convolve(env, np.ones(int(.5 * SR)) / int(.5 * SR), 'same'); duck = 1 - 0.72 * env
fo = np.ones(len(v)); f = int(2.5 * SR); fo[-f:] = np.linspace(1, 0, f); fo[:int(1.5 * SR)] = np.linspace(0, 1, int(1.5 * SR))
out = m * 0.55 * duck * fo + v * 1.25; out = out / np.abs(out).max() * 0.89
sf.write(f'audio_{P}.wav', np.stack([out, out], 1), SR); print('ok')
