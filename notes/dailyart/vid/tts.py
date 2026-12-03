import json, sys, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
k = Kokoro('/home/claude/kokoro/kokoro-v1.0.onnx', '/home/claude/kokoro/voices-v1.0.bin')
segs = json.load(open(sys.argv[1])); voice = sys.argv[2] if len(sys.argv) > 2 else 'am_michael'; PFX = sys.argv[3] if len(sys.argv) > 3 else 'narr'; out = {}
for name, text in segs:
    sents = [s.strip() for s in text.replace('! ', '!|').replace('. ', '.|').replace('? ', '?|').split('|') if s.strip()]
    parts = []
    for s in sents:
        a, sr = k.create(s, voice=voice, speed=1.0, lang='en-us'); parts += [a, np.zeros(int(sr * 0.4))]
    a = np.concatenate(parts); sf.write(f'{PFX}_{name}.wav', a, sr); out[name] = round(len(a) / sr, 2)
json.dump(out, open(PFX + '_durs.json', 'w')); print(out, sum(out.values()))
