import sys, os, json, glob, pickle
import numpy as np
from PIL import Image
from scipy import ndimage
GW, GH = 10, 14

def load(path):
    im = Image.open(path)
    if im.mode == 'P' or im.mode == 'RGBA': im = im.convert('RGB')
    rgb = np.asarray(im.convert('RGB')).astype(int)
    return rgb

def cells(rgb):
    a = rgb.mean(2); sat = rgb.max(2) - rgb.min(2)
    gray = (a > 160) & (a < 228) & (sat < 24)
    gray = ndimage.binary_opening(gray, structure=np.ones((5, 5)))
    lab, n = ndimage.label(gray)
    boxes = []
    for sl in ndimage.find_objects(lab):
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if 10 <= h <= 80 and 16 <= w <= 200: boxes.append((sl[0].start, sl[0].stop, sl[1].start, sl[1].stop))
    if len(boxes) < 5: return a, []
    hs = np.median([b[1] - b[0] for b in boxes]); ws = np.median([b[3] - b[2] for b in boxes])
    boxes = [b for b in boxes if abs((b[1] - b[0]) - hs) <= 5 and abs((b[3] - b[2]) - ws) <= 8]
    boxes.sort(key=lambda b: (b[0], b[2]))
    rows = []
    for b in boxes:
        if rows and abs(rows[-1][0][0] - b[0]) <= 5: rows[-1].append(b)
        else: rows.append([b])
    out = []
    for r in rows:
        r.sort(key=lambda b: b[2])
        for i, b in enumerate(r):
            x0 = b[3] + 1
            x1 = r[i + 1][2] - 1 if i + 1 < len(r) else x0 + int((r[1][2] - r[0][3]) if len(r) > 1 else ws)
            out.append(((b[0], b[1], b[2], b[3]), (b[0], b[1], x0, min(x1, a.shape[1]))))
    return a, out

def glyphs(a, box):
    y0, y1, x0, x1 = box
    c = a[y0 + 2:y1 - 2, x0 + 2:x1 - 2]
    if c.size == 0: return []
    m = c < 128
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    sls = [s for s in ndimage.find_objects(lab) if s is not None]
    # merge by x overlap
    sp = sorted([[s[1].start, s[1].stop, s[0].start, s[0].stop] for s in sls])
    mg = []
    for s in sp:
        if mg and s[0] < mg[-1][1] - 1: mg[-1] = [mg[-1][0], max(mg[-1][1], s[1]), min(mg[-1][2], s[2]), max(mg[-1][3], s[3])]
        else: mg.append(s)
    out = []
    for xa, xb, ya, yb in mg:
        g = m[ya:yb, xa:xb]
        h, w = g.shape
        if h * w < 4: continue
        if h <= max(3, 0.4 * c.shape[0] * 0.5) and w <= 4: out.append(','); continue   # 쉼표·점
        im = Image.fromarray((g * 255).astype('uint8')).resize((GW, GH), Image.BILINEAR)
        k = (np.asarray(im) > 100)
        out.append((k.tobytes(), round(w / h, 2), h))
    return out

if __name__ == '__main__':
    res = {}
    for p in sorted(glob.glob('/home/claude/qwork/aimg/*')):
        try: rgb = load(p)
        except Exception: continue
        a, cs = cells(rgb)
        if len(cs) < 10: continue
        res[os.path.basename(p)] = [(glyphs(a, q), glyphs(a, an)) for q, an in cs]
    pickle.dump(res, open('/home/claude/qwork/glyphs.pkl', 'wb'))
    print('images', len(res))
