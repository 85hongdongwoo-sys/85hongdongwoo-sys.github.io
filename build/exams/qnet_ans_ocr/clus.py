import pickle, numpy as np, collections
from PIL import Image, ImageDraw
R = pickle.load(open('glyphs.pkl', 'rb'))
cnt = collections.Counter()
for im, cs in R.items():
    for q, a in cs:
        for g in q + a:
            if g != ',': cnt[g[0]] += 1
keys = [k for k, _ in cnt.most_common()]
V = np.array([np.frombuffer(k, dtype=bool) for k in keys])
protos, assign = [], {}
for i, k in enumerate(keys):
    v = V[i]
    if protos:
        P = V[protos]; d = (P != v).sum(1); j = d.argmin()
        if d[j] <= 14: assign[k] = protos[j]; continue
    protos.append(i); assign[k] = i
tot = collections.Counter()
for k, c in cnt.items(): tot[assign[k]] += c
print('unique', len(keys), 'protos', len(protos))
order = sorted(protos, key=lambda p: -tot[p])
pickle.dump((keys, assign, order, dict(tot)), open('clus.pkl', 'wb'))
# montage
S = 3; cw = 10 * S + 30; ch = 14 * S + 16; cols = 20
rows = (len(order) + cols - 1) // cols
M = Image.new('L', (cols * cw, rows * ch), 255); d = ImageDraw.Draw(M)
for n, p in enumerate(order):
    g = V[p].reshape(14, 10)
    im = Image.fromarray(np.where(g, 0, 255).astype('uint8')).resize((10 * S, 14 * S), Image.NEAREST)
    x = (n % cols) * cw; y = (n // cols) * ch
    M.paste(im, (x + 2, y + 2)); d.text((x + 10 * S + 4, y + 10), str(n), fill=0)
M.save('montage.png'); print(M.size, [tot[p] for p in order[:40]])
