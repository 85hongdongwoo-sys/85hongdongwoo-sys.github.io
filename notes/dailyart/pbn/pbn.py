"""Paint-by-number generator: numbered outline + colour key matched to real
Liquitex BASICS and Winsor & Newton Galeria acrylic tube colours."""
import sys, json, numpy as np, cv2
from PIL import Image
from skimage import color as skc
from sklearn.cluster import KMeans
from scipy import ndimage as ndi

# (Liquitex BASICS no, name) , (W&N Galeria no, name), approximate dry swatch sRGB
TUBES = [
    ((432, 'Titanium White'), (644, 'Titanium White'), (246, 245, 240)),
    ((434, 'Unbleached Titanium'), (422, 'Naples Yellow'), (232, 214, 172)),
    ((159, 'Cadmium Yellow Light Hue'), (114, 'Cadmium Yellow Pale Hue'), (250, 214, 40)),
    ((830, 'Cadmium Yellow Medium Hue'), (120, 'Cadmium Yellow Medium Hue'), (246, 178, 22)),
    ((720, 'Cadmium Orange Hue'), (90, 'Cadmium Orange Hue'), (234, 108, 32)),
    ((151, 'Cadmium Red Medium Hue'), (95, 'Cadmium Red Hue'), (198, 38, 36)),
    ((116, 'Alizarin Crimson Hue Permanent'), (203, 'Crimson'), (136, 22, 42)),
    ((186, 'Dioxazine Purple'), (728, 'Winsor Violet'), (68, 32, 92)),
    ((680, 'Light Blue Violet'), (444, 'Pale Violet'), (168, 162, 214)),
    ((380, 'Ultramarine Blue'), (660, 'Ultramarine'), (36, 46, 140)),
    ((316, 'Phthalocyanine Blue'), (706, 'Winsor Blue'), (16, 40, 96)),
    ((470, 'Cerulean Blue Hue'), (138, 'Cerulean Blue Hue'), (32, 112, 182)),
    ((770, 'Light Blue Permanent'), (446, 'Powder Blue'), (142, 190, 224)),
    ((46, 'Turquoise Blue'), (232, 'Deep Turquoise'), (0, 128, 140)),
    ((312, 'Light Green Permanent'), (483, 'Permanent Green Light'), (92, 178, 72)),
    ((224, "Hooker's Green Hue Permanent"), (482, 'Permanent Green Deep'), (32, 86, 48)),
    ((317, 'Phthalocyanine Green'), (522, 'Phthalo Green'), (0, 82, 66)),
    ((330, 'Raw Sienna'), (552, 'Raw Sienna'), (184, 118, 52)),
    ((127, 'Burnt Sienna'), (74, 'Burnt Sienna'), (138, 60, 32)),
    ((331, 'Raw Umber'), (554, 'Raw Umber'), (92, 72, 52)),
    ((128, 'Burnt Umber'), (76, 'Burnt Umber'), (74, 46, 32)),
    ((310, "Payne's Gray"), (465, 'Paynes Gray'), (46, 56, 72)),
    ((276, 'Mars Black'), (386, 'Mars Black'), (26, 26, 26)),
]
WHITE = 0

def _lin(c): c = np.array(c, float) / 255; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def _srgb(l): l = np.clip(l, 0, 1); c = np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055); return tuple(int(round(v * 255)) for v in c)
def mix(parts):
    """Approximate pigment mixing: weighted geometric mean of linear reflectance."""
    tot = sum(w for _, w in parts)
    lg = sum(w * np.log(np.maximum(_lin(TUBES[t][2]), 1e-4)) for t, w in parts) / tot
    return _srgb(np.exp(lg))
def candidates():
    """Recipes: pure tube, tube+white, two tubes 1:1, two tubes + white."""
    c = []; n = len(TUBES)
    for i in range(n):
        c.append({'parts': [(i, 1)]})
        if i != WHITE:
            for w in (1, 2, 4): c.append({'parts': [(i, 1), (WHITE, w)]})
    for i in range(1, n):
        for j in range(i + 1, n):
            c.append({'parts': [(i, 1), (j, 1)]})
            c.append({'parts': [(i, 1), (j, 1), (WHITE, 2)]})
    for x in c: x['rgb'] = mix(x['parts'])
    return c

def lab(rgb):
    return skc.rgb2lab(np.array(rgb, dtype=float).reshape(-1, 1, 3) / 255).reshape(-1, 3)

def make(src, ncol=22, long_side=2000, min_area_frac=0.00022, seed=0):
    im = Image.open(src).convert('RGB')
    s = long_side / max(im.size)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    a = np.asarray(im)
    sm = cv2.bilateralFilter(a, 9, 40, 9)
    sm = cv2.pyrMeanShiftFiltering(sm, 8, 18)
    L = lab(sm.reshape(-1, 3))
    km = KMeans(n_clusters=ncol, n_init=4, random_state=seed).fit(L[::7])
    cand = candidates(); CL = lab([c['rgb'] for c in cand])
    # map each cluster centre to nearest real paint candidate
    pick = [int(np.argmin(((CL - cen) ** 2).sum(1))) for cen in km.cluster_centers_]
    uniq = sorted(set(pick), key=lambda i: -lab([cand[i]['rgb']])[0][0])
    PL = CL[uniq]
    lbl = np.concatenate([np.argmin(((L[i:i+200000, None, :] - PL[None]) ** 2).sum(2), 1) for i in range(0, len(L), 200000)]).reshape(a.shape[:2])
    lbl = ndi.median_filter(lbl, size=7)
    # absorb tiny regions: mark them, then fill from the nearest kept pixel
    H, W = lbl.shape; min_area = int(min_area_frac * H * W)
    for _ in range(3):
        bad = np.zeros_like(lbl, bool)
        for k in np.unique(lbl):
            n, comp, st, _ = cv2.connectedComponentsWithStats((lbl == k).astype(np.uint8), connectivity=4)
            small = np.where(st[:, cv2.CC_STAT_AREA] < min_area)[0]
            small = small[small != 0]
            if len(small): bad |= np.isin(comp, small)
        if not bad.any(): break
        idx = ndi.distance_transform_edt(bad, return_distances=False, return_indices=True)
        lbl = lbl[idx[0], idx[1]]
    used = sorted(set(np.unique(lbl)))
    lut = np.zeros(max(used) + 1, int)
    for i, o in enumerate(used): lut[o] = i
    lbl = lut[lbl]
    paints = [cand[uniq[o]] for o in used]
    return im, lbl, paints

def render(lbl, paints, scale=1):
    H, W = lbl.shape
    edge = np.zeros((H, W), bool)
    edge[:, 1:] |= lbl[:, 1:] != lbl[:, :-1]; edge[1:, :] |= lbl[1:, :] != lbl[:-1, :]
    edge = ndi.binary_dilation(edge, iterations=1)
    out = np.full((H, W, 3), 255, np.uint8); out[edge] = (150, 150, 150)
    img = Image.fromarray(out)
    # numbers at the most interior point of each region
    from PIL import ImageDraw, ImageFont
    d = ImageDraw.Draw(img)
    marks = []
    for k in range(len(paints)):
        mk = (lbl == k).astype(np.uint8)
        n, comp, st, _ = cv2.connectedComponentsWithStats(mk, connectivity=4)
        dtall = cv2.distanceTransform(mk, cv2.DIST_L2, 5)
        for ci in range(1, n):
            x0, y0, w0, h0 = st[ci, :4]
            sub = (comp[y0:y0+h0, x0:x0+w0] == ci) * dtall[y0:y0+h0, x0:x0+w0]
            yy, xx = np.unravel_index(sub.argmax(), sub.shape); r = sub[yy, xx]; x, y = x0 + xx, y0 + yy
            if r < 6: continue
            fs = int(max(11, min(26, r * 0.9)))
            marks.append((x, y, fs, k + 1))
    F = '/home/claude/xmas/fonts/Inter-Medium.ttf'
    for x, y, fs, num in marks:
        d.text((x, y), str(num), font=ImageFont.truetype(F, fs), fill=(110, 110, 110), anchor='mm')
    return img, len(marks)

def preview(lbl, paints):
    pal = np.array([p['rgb'] for p in paints], np.uint8)
    return Image.fromarray(pal[lbl])

if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    im, lbl, paints = make(src, ncol=int(sys.argv[3]) if len(sys.argv) > 3 else 22)
    line, n = render(lbl, paints)
    line.save(out + '_line.png'); preview(lbl, paints).save(out + '_prev.jpg', quality=90); im.save(out + '_orig.jpg', quality=88)
    json.dump([{'parts': p['parts'], 'rgb': p['rgb']} for p in paints], open(out + '_paints.json', 'w'))
    np.save(out + '_lbl.npy', lbl)
    print(len(paints), 'colours', n, 'numbers', lbl.shape)
