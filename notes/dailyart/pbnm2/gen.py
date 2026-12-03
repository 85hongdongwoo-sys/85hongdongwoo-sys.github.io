"""Masterpiece PBN items for Arttrip KV, same data format as public/js/pbn.js (process + pack)."""
import sys, json, base64, io, numpy as np, cv2
from PIL import Image
from skimage import color as skc
sys.path.insert(0, '/home/claude/pbn')
from pbn import TUBES, candidates

def lab(a): return skc.rgb2lab(np.asarray(a, float).reshape(-1, 1, 3) / 255).reshape(-1, 3)

def process(src, ncol=24, long=1500, min_frac=0.0003):
    im = Image.open(src).convert('RGB'); s = long / max(im.size)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    a = cv2.GaussianBlur(np.asarray(im), (0, 0), 2.2)
    H, W = a.shape[:2]; N = H * W
    L = lab(a.reshape(-1, 3)).astype(np.float32)
    S = L[::max(1, N // 30000)]
    S = S[np.argsort(S[:, 0])]
    C = np.array([S[int((k + .5) / ncol * len(S))] for k in range(ncol)])
    for _ in range(14):
        b = ((S[:, None] - C[None]) ** 2).sum(2).argmin(1)
        C = np.array([S[b == j].mean(0) if (b == j).any() else C[j] for j in range(ncol)])
    cand = candidates(); CL = lab([c['rgb'] for c in cand])
    pick = sorted({int(((CL - c) ** 2).sum(1).argmin()) for c in C}, key=lambda j: -CL[j][0])
    PL = CL[pick].astype(np.float32); K = len(pick)
    lbl = np.concatenate([((L[i:i + 200000, None] - PL[None]) ** 2).sum(2).argmin(1) for i in range(0, N, 200000)]).reshape(H, W).astype(np.uint8)
    # mode filter r=3
    cnt = np.stack([cv2.boxFilter((lbl == k).astype(np.float32), -1, (7, 7), normalize=False, borderType=cv2.BORDER_REPLICATE) for k in range(K)])
    lbl = cnt.argmax(0).astype(np.uint8)
    minA = round(min_frac * N)
    for _ in range(6):
        changed = False
        for k in range(K):
            n, comp, st, _ = cv2.connectedComponentsWithStats((lbl == k).astype(np.uint8), connectivity=4)
            for ci in np.where(st[1:, cv2.CC_STAT_AREA] < minA)[0] + 1:
                x0, y0, w0, h0 = st[ci, :4]; xa, ya = max(0, x0 - 1), max(0, y0 - 1)
                sub = comp[ya:y0 + h0 + 1, xa:x0 + w0 + 1] == ci
                ring = cv2.dilate(sub.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)).astype(bool) & ~sub
                nb = lbl[ya:y0 + h0 + 1, xa:x0 + w0 + 1][ring]
                nb = nb[nb != k]
                if len(nb):
                    lbl[ya:y0 + h0 + 1, xa:x0 + w0 + 1][sub] = np.bincount(nb).argmax(); changed = True
        if not changed: break
    used = sorted(set(np.unique(lbl).tolist())); lut = np.zeros(256, np.uint8)
    for i, o in enumerate(used): lut[o] = i
    lbl = lut[lbl]
    paints = [{'parts': [list(p) for p in cand[pick[o]]['parts']], 'rgb': list(cand[pick[o]]['rgb'])} for o in used]
    return im, lbl, paints

def marks(lbl):
    H, W = lbl.shape
    e = np.zeros((H, W), bool)
    e[:, 1:] |= lbl[:, 1:] != lbl[:, :-1]; e[:, :-1] |= lbl[:, :-1] != lbl[:, 1:]
    e[1:] |= lbl[1:] != lbl[:-1]; e[:-1] |= lbl[:-1] != lbl[1:]
    e[0] = e[-1] = True; e[:, 0] = e[:, -1] = True
    D = cv2.distanceTransform((~e).astype(np.uint8), cv2.DIST_L2, 3)
    out = []
    for k in range(int(lbl.max()) + 1):
        n, comp = cv2.connectedComponents((lbl == k).astype(np.uint8), connectivity=4)
        for ci in range(1, n):
            m = comp == ci; dd = np.where(m, D, -1); p = int(dd.argmax()); v = float(D.flat[p])
            if v < 3.5: continue
            out.append([p % W, p // W, round(v, 1), k + 1])
    return out

def pack(lbl, paints):
    H, W = lbl.shape; rgb = np.zeros((H, W, 3), np.uint8); rgb[..., 0] = lbl
    b = io.BytesIO(); Image.fromarray(rgb).save(b, 'PNG', optimize=True)
    return {'w': W, 'h': H, 'paints': paints, 'marks': marks(lbl), 'png': 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()}

# ---- colour key (same as pbn.js mixShort / nearest) ----
def code(t, brand): return '#' + str(TUBES[t][brand][0]).zfill(3)
def mixShort(parts, brand):
    w = False; c = []
    for t, _ in parts:
        if t == 0: w = True
        else: c.append(code(t, brand))
    if w: c.append('White')
    return ' + '.join(c)
def _jslab(rgb):
    def lin(v): v /= 255; return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    R, G, B = (lin(float(x)) for x in rgb)
    X = (R * 0.4124 + G * 0.3576 + B * 0.1805) / 0.95047; Y = R * 0.2126 + G * 0.7152 + B * 0.0722; Z = (R * 0.0193 + G * 0.1192 + B * 0.9505) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return np.array([116 * f(Y) - 16, 500 * (f(X) - f(Y)), 200 * (f(Y) - f(Z))])
def nearest(rgb, brand):
    L = _jslab(rgb); b = min(range(len(TUBES)), key=lambda i: ((L - _jslab(TUBES[i][2])) ** 2).sum())
    return TUBES[b][brand][1] + ' ' + code(b, brand)
def key(paints):
    return [[mixShort(p['parts'], 0), mixShort(p['parts'], 1), ','.join(map(str, p['rgb'])), nearest(p['rgb'], 0), nearest(p['rgb'], 1)] for p in paints]
