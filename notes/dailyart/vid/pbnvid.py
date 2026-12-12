import json, os, math
import numpy as np
from scipy import ndimage
from common import *
from PIL import ImageFilter

PV = os.environ.get('PV', 'pv'); d = json.load(open(PV + '.json')); LB = np.load(PV + '_lbl.npy')
PAL = np.array([p['rgb'] for p in d['paints']], np.float32)
NAMES = d['names']; NC = len(PAL)
TITLE, ARTIST = os.environ.get('TITLE', 'Low Tide at Pourville, near Dieppe, 1882'), os.environ.get('ARTIST', 'Claude Monet')
HEAD = os.environ.get('HEAD', 'PAINT A MONET BY NUMBERS')
TUBES = [[432, 'Titanium White', 644, 'Titanium White'], [434, 'Unbleached Titanium', 422, 'Naples Yellow'], [159, 'Cadmium Yellow Light Hue', 114, 'Cadmium Yellow Pale Hue'], [830, 'Cadmium Yellow Medium Hue', 120, 'Cadmium Yellow Medium Hue'], [720, 'Cadmium Orange Hue', 90, 'Cadmium Orange Hue'], [151, 'Cadmium Red Medium Hue', 95, 'Cadmium Red Hue'], [116, 'Alizarin Crimson Hue Permanent', 203, 'Crimson'], [186, 'Dioxazine Purple', 728, 'Winsor Violet'], [680, 'Light Blue Violet', 444, 'Pale Violet'], [380, 'Ultramarine Blue', 660, 'Ultramarine'], [316, 'Phthalocyanine Blue', 706, 'Winsor Blue'], [470, 'Cerulean Blue Hue', 138, 'Cerulean Blue Hue'], [770, 'Light Blue Permanent', 446, 'Powder Blue'], [46, 'Turquoise Blue', 232, 'Deep Turquoise'], [312, 'Light Green Permanent', 483, 'Permanent Green Light'], [224, "Hooker's Green Hue Permanent", 482, 'Permanent Green Deep'], [317, 'Phthalocyanine Green', 522, 'Phthalo Green'], [330, 'Raw Sienna', 552, 'Raw Sienna'], [127, 'Burnt Sienna', 74, 'Burnt Sienna'], [331, 'Raw Umber', 554, 'Raw Umber'], [128, 'Burnt Umber', 76, 'Burnt Umber'], [310, "Payne's Gray", 465, 'Paynes Gray'], [276, 'Mars Black', 386, 'Mars Black']]
def RECIPE(parts, brand):
    """Exactly what the colour key in the PDF tells you to mix (parts, tube name, tube number)."""
    out = []
    for ti, w in parts:
        t = TUBES[ti]; nm, no = (t[3], t[2]) if brand else (t[1], t[0])
        out.append((f'{w} ' if len(parts) > 1 else '') + f'{nm} #{no:03d}')
    return ' + '.join(out)
SH, SW = LB.shape
# ---------- display layer ----------
FIVE = os.environ.get('FIVE') == '1'
s = (max((1920 - int(os.environ.get('PANEL', 220))) / SW, 1080 / SH) if os.environ.get('FILL') == '1' else max(min(int(os.environ.get('PANW', 1660)) / SW, 1.12 * 1080 / SH), min(1080 / SH, 1600 / SW))) if FIVE else min(1000 / SH, 1356 / SW); DH = int(round(SH * s)); DW = int(round(SW * s))
yy = (np.arange(DH) / s).astype(int).clip(0, SH - 1); xx = (np.arange(DW) / s).astype(int).clip(0, SW - 1)
L = LB[yy][:, xx]
edge = np.zeros_like(L, bool); edge[1:, :] |= L[1:, :] != L[:-1, :]; edge[:, 1:] |= L[:, 1:] != L[:, :-1]
if FIVE: edge[:, :44] = False; edge[:, -44:] = False; edge[:30, :] = False; edge[-30:, :] = False
_rng = np.random.default_rng(31)
def _lowf(sig, seed): z = ndimage.gaussian_filter(np.random.default_rng(seed).random((DH, DW)).astype(np.float32), sig); return (z - z.mean()) / z.std()
_wy = _lowf(6, 41) * 1.6 + _lowf(2, 42) * 0.6; _wx = _lowf(6, 43) * 1.6 + _lowf(2, 44) * 0.6
_yi = (np.arange(DH)[:, None] + _wy).round().astype(int).clip(0, DH - 1); _xi = (np.arange(DW)[None, :] + _wx).round().astype(int).clip(0, DW - 1)
LW = L[_yi, _xi]                      # wobbly painted label (what the brush actually covered)
TARGET = PAL[LW]
# uneven paint: thicker/thinner areas change the tone very slightly, different per patch
_tone = _lowf(14, 45) * 0.022 + _lowf(4, 46) * 0.010
TARGET = TARGET * (1 + _tone[..., None])
# tiny spots where the paint did not quite reach next to the printed line
_gap = (_lowf(1.5, 47) > 2.9) & ndimage.binary_dilation(L[1:, :].repeat(1, 0)[:0].any() if False else (np.pad((L[1:, :] != L[:-1, :]), ((0, 1), (0, 0))) | np.pad((L[:, 1:] != L[:, :-1]), ((0, 0), (0, 1)))), iterations=2)
TARGET = np.where(_gap[..., None], TARGET * 0.55 + 248 * 0.45, TARGET)
SOFT = float(os.environ.get('SOFT', 0.8))
TARGET = ndimage.gaussian_filter(TARGET, (SOFT, SOFT, 0))
EDGEW = np.zeros_like(LW, bool); EDGEW[1:, :] |= LW[1:, :] != LW[:-1, :]; EDGEW[:, 1:] |= LW[:, 1:] != LW[:, :-1]
# numbers layer (alpha mask) at display res
fmm = min((420 - 20) / SW, (297 - 28) / SH)
numL = Image.new('L', (DW, DH), 0); nd = ImageDraw.Draw(numL)
for x, y, sz, num in d['marks']:
    pt = max(3.5, min(8, sz * fmm * 1.7)); px = max(11, pt * 0.3528 / fmm * s)
    nd.text((x * s, y * s), str(num), font=REG(int(px)), fill=255, anchor='mm')
NUM = np.array(numL, np.float32) / 255
if FIVE: NUM[:, :44] = 0; NUM[:, -44:] = 0; NUM[:30, :] = 0; NUM[-30:, :] = 0
# regions & paint order (light colours first)
lum = PAL @ np.array([0.299, 0.587, 0.114])
ORDER = list(np.argsort(-lum))
RID = np.zeros_like(L, np.int32); starts = [np.inf]; nreg = 0
LONG = os.environ.get('LONG') == '1'
TA, TB, TC, TD, TE, TF, TOTAL = tuple(float(x) for x in os.environ['T5'].split(',')) if os.environ.get('T5') else (36, 58, 66, 86, 282, 292, 308) if FIVE else (6, 16, 24, 34, 112, 120, 128) if LONG else (5, 11, 16, 21, 55, 60, 66.0)
T_PAINT0, T_PAINT = float(TD), float(TE - TD - 1); per = T_PAINT / NC
COLOR_T = {}
rng = np.random.default_rng(3)
for k, c in enumerate(ORDER):
    comp, n = ndimage.label(L == c)
    if n == 0: continue
    cy = ndimage.center_of_mass(np.ones_like(comp), comp, range(1, n + 1))
    key = [p[0] * 0.6 + p[1] + rng.uniform(0, 120) for p in cy]
    t0 = T_PAINT0 + k * per; COLOR_T[c] = t0
    for rank, i in enumerate(np.argsort(key)):
        RID[comp == i + 1] = len(starts); starts.append(t0 + per * 0.8 * rank / max(1, n))
START = np.array(starts, np.float32)
WHITE = np.full((DH, DW, 3), 250, np.float32)
# ---- matiere: brush-stroke relief per region, lit from top-left ----
ANG = [20, 65, 110, 155, 0, 90]
yyg, xxg = np.mgrid[0:DH, 0:DW].astype(np.float32)
HGT = np.zeros((DH, DW), np.float32); RELS = np.zeros((DH, DW), np.float32)
nr = len(starts)
rang = np.random.default_rng(11).integers(0, len(ANG), nr)
for ai, ang in enumerate(ANG):
    r = np.random.default_rng(100 + ai).random((DH, DW)).astype(np.float32)
    r = ndimage.rotate(ndimage.gaussian_filter(ndimage.rotate(r, ang, reshape=False, mode='wrap'), (2.2, 13)), -ang, reshape=False, mode='wrap')
    r = (r - r.mean()) / (r.std() + 1e-6)
    m = rang[RID] == ai
    HGT[m] = r[m]
    th = np.deg2rad(ang); proj = xxg * np.cos(th) + yyg * np.sin(th)
    RELS[m] = proj[m]
HGT = ndimage.gaussian_filter(HGT, 0.6)
gy, gx = np.gradient(HGT)
SHADE = np.clip(-(gx + gy) * 2.2, -1, 1)
mn = ndimage.minimum(RELS, RID, range(nr)); mx = ndimage.maximum(RELS, RID, range(nr))
mn = np.nan_to_num(np.array(mn, np.float32)); mx = np.nan_to_num(np.array(mx, np.float32))
REL = (RELS - mn[RID]) / np.maximum(1, (mx - mn)[RID])
_pm = ndimage.gaussian_filter(np.random.default_rng(21).random((DH, DW)).astype(np.float32), 22); _pm = (_pm - _pm.mean()) / _pm.std()
PATCH = np.clip(_pm * 1.2 - 0.8, 0, 1)   # irregular patches where brush texture shows
TEXK = float(os.environ.get('TEXK', 1))
if TEXK > 1: PATCH = np.clip(PATCH + 0.55, 0, 1)
SHADE = SHADE * PATCH
TEXT = TARGET * (1 + 0.012 * TEXK * SHADE[..., None] + 0.025 * TEXK * np.minimum(SHADE, 0)[..., None])
# raised paint edges: each patch casts a soft shadow down-right onto its neighbour, light rim up-left
_e = EDGEW.astype(np.float32)
_sh = ndimage.gaussian_filter(np.roll(np.roll(_e, 2, 0), 2, 1), 1.2); _hl = ndimage.gaussian_filter(np.roll(np.roll(_e, -1, 0), -1, 1), 0.8)
_em = np.clip(_pm * 1.2 - 0.6, 0, 1)
TEXT = TEXT * (1 - 0.08 * min(1, 0.8 / SOFT) * (np.clip(_sh * 2.2, 0, 1) * _em)[..., None]) + 5 * np.clip(_hl * 1.5, 0, 1)[..., None]

DEEP = float(os.environ.get('DEEP', 0))
if DEEP > 0:  # wider value range: darker darks, slightly brighter lights
    _v = (TEXT / 255.0).clip(0, 1)
    TEXT = 255 * np.clip((_v ** (1 + 0.22 * DEEP)) * (1 + 0.05 * DEEP), 0, 1)
CANV = float(os.environ.get('CANVAS', 0))
if CANV > 0:  # linen canvas weave showing through the paint (like a real stretched canvas)
    _P = 4.0
    _jx = xxg + 0.8 * np.sin(yyg / 53.0); _jy = yyg + 0.8 * np.sin(xxg / 47.0)
    _thr_v = np.abs(np.sin(np.pi * _jx / _P)); _thr_h = np.abs(np.sin(np.pi * _jy / _P))   # vertical / horizontal threads
    _over = ((np.floor(_jx / _P) + np.floor(_jy / _P)) % 2).astype(np.float32)           # which thread is on top
    _wv = _over * _thr_v + (1 - _over) * _thr_h - 0.64
    _wv = _wv + 0.25 * ndimage.gaussian_filter(np.random.default_rng(5).normal(0, 1, _wv.shape).astype(np.float32), 0.8)
    _wv = ndimage.gaussian_filter(_wv, 0.5).astype(np.float32)
    WEAVE = (1 + CANV * 0.10 * _wv)[..., None]
    TEXT = TEXT * WEAVE; WHITE = WHITE * WEAVE
CENT = ndimage.center_of_mass(np.ones_like(RID), RID, range(nr))
# order in which the outline 'draws itself': region by region, each traced around its centre
_cen = np.array([c if np.all(np.isfinite(c)) else (0, 0) for c in CENT], np.float32)
_rord = np.random.default_rng(17).random(nr).astype(np.float32)
_cy = _cen[RID, 0]; _cx = _cen[RID, 1]
_ang = (np.arctan2(yyg - _cy, xxg - _cx) / (2 * np.pi) + 0.5).astype(np.float32)
DRAWT = (_rord[RID] * 0.86 + _ang * 0.12).astype(np.float32)
REAL = None; STIP = False
if os.environ.get('SRCIMG'):
    _src = Image.open(os.environ['SRCIMG']).convert('RGB'); _iw, _ih = _src.size; _src = _src.crop((int(_iw * 0.012), int(_ih * 0.012), _iw - int(_iw * 0.012), _ih - int(_ih * 0.012))).resize((SW, SH), Image.LANCZOS)   # inset: scans often have a dark frame edge
    SRCD = np.asarray(_src, np.float32)[yy][:, xx]
    _lv = (SRCD / 255.0).clip(0, 1); SRCC = 255 * np.clip((_lv ** (1 + 0.25 * max(1, DEEP))) * 1.06, 0, 1)   # deeper, crisper values
    _sm = float(os.environ.get('SRCSMOOTH', 0))
    if _sm > 0:  # calmer matiere: edge-preserving smoothing of the reference
        import cv2 as _cv2; SRCD = _cv2.bilateralFilter(SRCD.astype(np.float32), 0, 18 * _sm, 3 * _sm); SRCC = 255 * np.clip((((SRCD / 255.0).clip(0, 1)) ** (1 + 0.25 * max(1, DEEP))) * 1.06, 0, 1)
    _tm = float(os.environ.get('TEXMIX', 0))
    if _tm > 0:  # base fills already carry the painting's own brush texture, so the finish does not jump
        TEXT = (1 - _tm) * TEXT + _tm * ndimage.gaussian_filter(SRCC, (1.2, 1.2, 0))
    STIP = os.environ.get('STIP') == '1'
    if STIP:  # foliage / blossom regions are dabbed with a stencil brush (stippling), not flat-filled (user request 2026-12-11)
        _rs = np.random.default_rng(31)
        _lumD = SRCD.mean(2); _lap = np.abs(ndimage.laplace(ndimage.gaussian_filter(_lumD, 1.0)))
        _en = ndimage.gaussian_filter(_lap, 5)
        _reg = np.array(ndimage.mean(_en, RID, range(nr))); _reg = np.nan_to_num(_reg)
        _thr = np.percentile(_en, float(os.environ.get('STIPPCT', 80)))
        _sat = SRCD.max(2) - SRCD.min(2); _rsat = np.nan_to_num(np.array(ndimage.mean(_sat, RID, range(nr))))
        _rlum = np.nan_to_num(np.array(ndimage.mean(_lumD, RID, range(nr))))
        _satp = ndimage.gaussian_filter(_sat, 3)
        SM = (_en > _thr) & (_satp > np.percentile(_satp, float(os.environ.get('STIPSAT', 55)))) & (ndimage.gaussian_filter(_lumD, 3) > float(os.environ.get('STIPMINL', 25)))
        SM = ndimage.binary_opening(SM, iterations=2); SM = ndimage.binary_dilation(SM, iterations=3)
        SMR = np.zeros(nr, bool); SMf = ndimage.gaussian_filter(SM.astype(np.float32), 1.5)
        STX = np.zeros((DH, DW), np.float32); SPK = np.ones((DH, DW), np.float32) * 2
        _nz = ndimage.gaussian_filter(_rs.random((64, 64)).astype(np.float32), 0.7); _nz = (_nz - _nz.min()) / (_nz.max() - _nz.min())
        ys_, xs_ = np.nonzero(SM); _ns = int(len(ys_) / (np.pi * 36) * 2.2)
        pick = _rs.choice(len(ys_), min(_ns, len(ys_)), replace=False)
        for y, x in zip(ys_[pick], xs_[pick]):
            r = _rs.uniform(4, 9); R = int(r + 1); y0, y1, x0, x1 = max(0, y - R), min(DH, y + R + 1), max(0, x - R), min(DW, x + R + 1)
            gy_, gx_ = np.mgrid[y0:y1, x0:x1]; d2 = ((gy_ - y) ** 2 + (gx_ - x) ** 2) / r ** 2
            ox, oy = _rs.integers(0, 40, 2); dots = _nz[(gy_ - y0 + oy) % 64, (gx_ - x0 + ox) % 64]
            a = (d2 < 1) * (dots > 0.42)
            sl = (slice(y0, y1), slice(x0, x1)); STX[sl] = np.where(a, _rs.uniform(-1, 1), STX[sl]); SPK[sl] = np.where(a, np.minimum(SPK[sl], _rs.random()), SPK[sl])
        SPK = np.where(SPK > 1.5, _rs.random((DH, DW)).astype(np.float32), SPK)
        STX = ndimage.gaussian_filter(STX, 0.6)
        _src_bl = ndimage.gaussian_filter(SRCC, (0.8, 0.8, 0))
        TEXT = np.where(SM[..., None], (0.4 * TEXT + 0.6 * _src_bl) * (1 + 0.28 * STX[..., None]), TEXT)
        print('stipple area', round(float(SM.mean()),3), 'stamps', len(pick))
    _det = SRCD - ndimage.gaussian_filter(SRCD, (2.5, 2.5, 0))                                       # fine detail (sharpness)
    _lum = SRCD.mean(2); _hi = np.clip((_lum - np.percentile(_lum, 88)) / 25.0, 0, 1)                 # highlights
    REALD = 0.45 * TEXT + 0.55 * SRCC + float(os.environ.get('DETK', 1.1)) * _det
    REALD = REALD * (1 + 0.010 * TEXK * SHADE[..., None])
    if CANV > 0: REALD = REALD * (1 + 0.5 * (WEAVE - 1))
    REAL = (REALD + 40 * _hi[..., None] * (1 + 0.5 * (WEAVE - 1) if CANV > 0 else 1)).clip(0, 255); REALD = REALD.clip(0, 255)
    _fz = ndimage.gaussian_filter(np.random.default_rng(23).random((DH, DW)).astype(np.float32), 9); _fz = (_fz - _fz.min()) / (_fz.max() - _fz.min())
    FINT = (0.7 * _fz + 0.3 * (yyg / DH)).astype(np.float32)   # order in which finishing strokes go on

_SAT = float(os.environ.get('SAT', 1))
if _SAT != 1:  # softer, less saturated colour overall (closer to a real hand-painted canvas)
    def _desat(a): l = (a * np.array([0.299, 0.587, 0.114], np.float32)).sum(-1, keepdims=True); return (l + (a - l) * _SAT).clip(0, 255)
    TEXT = _desat(TEXT)
    if REAL is not None: REALD = _desat(REALD); REAL = _desat(REAL)
NEWEND = os.environ.get('NEWEND') == '1' and REAL is not None
if NEWEND:
    TDET0, THL0 = [float(x) for x in os.environ.get('NE', '180,250').split(',')]
    _rngd = np.random.default_rng(77)
    _lumS = ndimage.gaussian_filter(SRCD.mean(2), 1.5)
    _gy, _gx = np.gradient(_lumS)
    _jxx = ndimage.gaussian_filter(_gx * _gx, 6); _jyy = ndimage.gaussian_filter(_gy * _gy, 6); _jxy = ndimage.gaussian_filter(_gx * _gy, 6)
    _theta = 0.5 * np.arctan2(2 * _jxy, _jxx - _jyy) + np.pi / 2          # stroke direction: along edges
    def _dabs(weight, n, lmin, lmax, rmin, rmax, t0, t1, key, stip=False):
        w = weight.ravel().astype(np.float64); w = w / w.sum()
        idx = _rngd.choice(w.size, n, replace=False, p=w); ys, xs = np.unravel_index(idx, weight.shape)
        k = key(ys, xs); order = np.argsort(k); ys, xs = ys[order], xs[order]
        times = np.linspace(t0, t1, n)
        T1 = np.full(weight.shape, np.inf, np.float32); A1 = np.zeros(weight.shape, np.float32); T2 = np.full(weight.shape, np.inf, np.float32)
        for y, x, tk in zip(ys, xs, times):
            Lh = _rngd.uniform(lmin, lmax) / 2; Wh = Lh * _rngd.uniform(rmin, rmax); th = _theta[y, x] + _rngd.normal(0, 0.25)
            R = int(Lh + 3); y0, y1, x0, x1 = max(0, y - R), min(DH, y + R + 1), max(0, x - R), min(DW, x + R + 1)
            gy_, gx_ = np.mgrid[y0:y1, x0:x1].astype(np.float32); dx = gx_ - x; dy = gy_ - y
            u = dx * np.cos(th) + dy * np.sin(th); v = -dx * np.sin(th) + dy * np.cos(th)
            rr = (u / Lh) ** 2 + (v / Wh) ** 2
            a = np.clip((1 - rr) * 3, 0, 1)
            if stip:   # stencil-brush dab: round cluster of speckled dots
                ox, oy = _rngd.integers(0, 40, 2); dots = _nz[(gy_.astype(int) - y0 + oy) % 64, (gx_.astype(int) - x0 + ox) % 64]
                a = a * (dots > 0.45)
            else:
                streak = 0.75 + 0.25 * np.sin(v / max(1.0, Wh) * 9 + _rngd.uniform(0, 6.3))   # bristle marks
                a = a * np.clip(streak + (1 - np.abs(u / Lh)) * 0.3, 0, 1)
            sl = (slice(y0, y1), slice(x0, x1))
            first = (a > 0.05) & ~np.isfinite(T1[sl]); T1[sl][first] = tk; A1[sl][first] = a[first]
            full = (a > 0.85) & ~np.isfinite(T2[sl]); T2[sl][full] = tk
        return T1, A1, T2
    _diff = ndimage.gaussian_filter(np.abs(REALD - TEXT).mean(2), 2)
    _wd = (_diff / _diff.max()) ** 1.3 + 0.01
    _nd = int(os.environ.get('NDAB', 6500))
    if STIP: _wd = _wd * (1 - 0.9 * SMf) + 1e-4
    DT1, DA1, DT2 = _dabs(_wd, _nd, 18, 54, 0.22, 0.42, TDET0 + 1.6, THL0 - 1.0, lambda ys, xs: FINT[ys, xs] + _rngd.random(len(ys)) * 0.12)
    if STIP:
        _ws = SMf * (0.3 + (_diff / _diff.max())) + 1e-7; _ws = np.where(SMf > 0.2, _ws, 1e-9)
        ST1, SA1, ST2 = _dabs(_ws, int(os.environ.get('NSTIP', 5000)), 9, 20, 0.9, 1.0, TDET0 + 1.0, THL0 - 1.0, lambda ys, xs: FINT[ys, xs] + _rngd.random(len(ys)) * 0.3, stip=True)
    _hiw = ndimage.gaussian_filter(_hi, 1.0); _hiw = _hiw / (_hiw.max() + 1e-6); _hiw = np.where(_hiw > 0.08, _hiw, 0) + 1e-7
    if os.environ.get('HLTEX') == '1':   # keep highlight dabs off smooth areas (e.g. a clear sky)
        _m1 = ndimage.gaussian_filter(_lum, 3); _sd = np.sqrt(np.clip(ndimage.gaussian_filter(_lum ** 2, 3) - _m1 ** 2, 0, None)); _tx = np.clip(_sd / (np.percentile(_sd, 85) + 1e-6), 0, 1) ** 2
        _hiw = np.where(_tx > 0.35, _hiw * _tx, 0) + 1e-7
    _nh = int(os.environ.get('NHL', 650))
    HT1, HA1, HT2 = _dabs(_hiw, min(_nh, int((_hiw > 1e-6).sum() // 4)), 5, 16, 0.45, 0.9, THL0 + 0.6, TF - 1.2, lambda ys, xs: _lumS[ys, xs] + _rngd.random(len(ys)) * 6)
    print('dab coverage detail', round(float(np.isfinite(DT1).mean()), 3), 'of high-diff', round(float(np.isfinite(DT1)[_diff > np.percentile(_diff, 70)].mean()), 3), 'hl', round(float(np.isfinite(HT1).mean()), 4))
    def _cov(T1, A1, T2, t, ramp=0.22):
        r1 = np.clip((t - T1) / ramp, 0, 1); r2 = np.clip((t - T2) / ramp, 0, 1)
        return np.clip(A1 * r1 + (1 - A1) * r2, 0, 1)[..., None]
    def newend_at(t):
        la = 1 - ease((t - TDET0) / 1.5) if t < TDET0 + 1.5 else 0.0
        base = np.asarray(painting(1e9, la), np.float32)
        cd = _cov(DT1, DA1, DT2, t)
        if STIP: cd = np.maximum(cd, _cov(ST1, SA1, ST2, t, 0.12))
        img = base * (1 - cd) + REALD * cd
        ch = _cov(HT1, HA1, HT2, t, 0.15); img = img * (1 - ch) + REAL * ch
        return Image.fromarray(img.clip(0, 255).astype(np.uint8))
_FINAL = None
def finished_at(p):
    global _FINAL
    if NEWEND:
        if _FINAL is None: _FINAL = np.asarray(newend_at(1e6), np.float32)
        a = np.clip((p * 1.25 - FINT) * 6, 0, 1)[..., None]
        return Image.fromarray((TEXT * (1 - a) + _FINAL * a).clip(0, 255).astype(np.uint8))
    if REAL is None: return Image.fromarray(TEXT.clip(0, 255).astype(np.uint8))
    a = np.clip((p * 1.25 - FINT) * 6, 0, 1)[..., None]
    return Image.fromarray((TEXT * (1 - a) + REAL * a).clip(0, 255).astype(np.uint8))
def sketch_at(p, num_a=1.0):
    on = (DRAWT < p).astype(np.float32)
    e = edge.astype(np.float32) * on
    img = WHITE * (1 - e[..., None]) + 55 * e[..., None]
    nm = (NUM * np.clip((p - DRAWT - 0.08) * 8, 0, 1) * num_a)[..., None]
    img = img * (1 - nm) + 70 * nm
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))

DURS = 0.55

HANDS = []
def hand_at(t):
    for h in HANDS:
        if h[0] <= t < h[0] + h[1]: return h
    return None

HAND = None
if os.environ.get('HAND'):
    _hs = float(os.environ.get('HANDS', 0.95))
    HAND = Image.open(os.environ['HAND']).convert('RGBA'); HAND = HAND.resize((int(HAND.width * _hs), int(HAND.height * _hs)), Image.LANCZOS)
    HTIP = (6 * _hs, 360 * _hs)
    _ha = np.asarray(HAND).astype(np.float32)
    _yy2, _xx2 = np.mgrid[0:HAND.height, 0:HAND.width]
    _r, _g, _b = _ha[..., 0], _ha[..., 1], _ha[..., 2]
    TIPM = ((_xx2 < 70 * _hs) & (np.hypot(_xx2 - HTIP[0], _yy2 - HTIP[1]) < 60 * _hs) & (_r > 120) & (_b < 140) & (_g > 80)).astype(np.float32)
    from scipy.ndimage import gaussian_filter as _gf
    TIPM = np.clip(_gf(TIPM, 1.0) * 1.6, 0, 1)

def hand_sprite(col):
    a = _ha.copy(); lum = a[..., :3].mean(2, keepdims=True) / 170.0
    tint = np.array(col, np.float32)[None, None, :] * np.clip(lum, 0.55, 1.25)
    a[..., :3] = a[..., :3] * (1 - TIPM[..., None]) + tint * TIPM[..., None]
    a[..., :3] = a[..., :3] * np.array([1.02, 1.0, 0.97])
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')

def hand_frame(hs, t):
    h0, hd, i, col, sprite = hs
    lt = t - h0; prog = np.clip((lt - 0.45) / (hd - 0.9), 0, 1) * 1.05
    pic = painting(0, hold=(i, prog, TD + math.floor((h0 - TD) / 0.2) * 0.2))
    # tip follows the painting front inside region i
    ys, xs = RPIX[i]; rel = REL[ys, xs]
    f = min(0.98, prog * 1.3 * 0.9)
    sel = np.abs(rel - f) < 0.06
    if sel.sum() < 5: sel = np.abs(rel - f) < 0.2
    if sel.sum() < 2: sel = np.ones_like(rel, bool)
    py, px = ys[sel], xs[sel]; order = np.argsort(py * 0.6 + px)
    ph = 0.5 + 0.42 * math.sin(lt * 2 * math.pi * 1.9)
    k = order[int(ph * (len(order) - 1))]
    tx, ty = float(px[k]), float(py[k]) + (H - DH) // 2
    # glide in / out
    e_in = ease(min(1, lt / 0.45)); e_out = ease(min(1, (hd - lt) / 0.45))
    off = (1 - min(e_in, e_out)) * 520
    tx += off * 0.8; ty += off * 0.9
    lift = (1 - min(e_in, e_out))
    ang = 1.4 * math.sin(lt * 2 * math.pi * 1.9 + 0.6)
    spr = sprite.rotate(ang, resample=Image.BICUBIC, center=HTIP, expand=False)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # shadow: grows away from the tip (hand is higher at the wrist), light from top-left
    A = np.asarray(spr.getchannel('A')).astype(np.float32) / 255
    sh_im = Image.fromarray((A * 255).astype(np.uint8))
    sw, shh = spr.size; sc = 1.06
    sh_big = sh_im.resize((int(sw * sc), int(shh * sc)), Image.BILINEAR)
    d0 = 10 + lift * 40
    sx = int(tx - HTIP[0] * sc + d0 * 0.8); sy = int(ty - HTIP[1] * sc + d0)
    shadow = Image.new('L', (W, H), 0); shadow.paste(sh_big, (sx + 14, sy + 22))
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    near = Image.new('L', (W, H), 0); near.paste(sh_im, (int(tx - HTIP[0]) + 3, int(ty - HTIP[1]) + 4)); near = near.filter(ImageFilter.GaussianBlur(4))
    shv = np.maximum(np.asarray(shadow, np.float32) * 0.42, np.asarray(near, np.float32) * 0.22)
    sl = np.zeros((H, W, 4), np.uint8); sl[..., 0] = 30; sl[..., 1] = 24; sl[..., 2] = 20; sl[..., 3] = shv.clip(0, 255).astype(np.uint8)
    layer.alpha_composite(Image.fromarray(sl, 'RGBA'))
    tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); tmp.paste(spr, (int(round(tx - HTIP[0])), int(round(ty - HTIP[1]))))
    layer.alpha_composite(tmp)
    return pic, layer

RPIX = {}
if HAND is not None and os.environ.get('HT'):
    _areas = np.bincount(RID.ravel(), minlength=nr)
    for h0 in [float(x) for x in os.environ['HT'].split(',')]:
        hd = float(os.environ.get('HD', 3.0)); best = None
        cs = sorted(COLOR_T, key=lambda c: abs(COLOR_T[c] - h0))
        for cur in cs[:3]:
            rl = {}
            for j in np.unique(RID[(L == cur)]):
                if j == 0: continue
                if 60 < CENT[j][1] < 900 and 220 < CENT[j][0] < DH - 200 and _areas[j] > 900: rl[j] = _areas[j]
            if rl: break
        if rl:
            best = max(rl, key=lambda j: min(rl[j], 20000) - 400 * abs(START[j] - COLOR_T[cur] - 2))
            h0 = max(COLOR_T[cur] + 0.05, START[best] - 1.0)
        print('dbg', h0, cur, len(rl))
        if best is None: continue
        ys, xs = np.nonzero(RID == best); RPIX[best] = (ys, xs)
        c = int(np.bincount(L[ys, xs]).argmax()); col = tuple(float(v) for v in PAL[c])
        START[best] = h0 + 0.05  # this region is painted by the visible brush
        HANDS.append((h0, hd, best, col, hand_sprite(col)))
    print('hands', [(h[0], h[2]) for h in HANDS])

def painting(t, line_a=1.0, hold=None):
    p = (t - START[RID]) / DURS
    if hold is not None: p = np.where(RID == hold[0], hold[1], (hold[2] - START[RID]) / DURS)
    a = np.clip((p * 1.3 - REL) * 5, 0, 1)
    if REAL is not None and STIP: a = np.where(SM, np.clip((p * 1.25 - SPK) * 7, 0, 1), a)
    a = a[..., None]
    img = WHITE * (1 - a) + TEXT * a
    la = np.where(a[..., 0] > 0.5, 0.12, 1.0) * line_a
    e = edge[..., None] * la[..., None]
    img = img * (1 - e) + 55 * e
    nm = (NUM * (1 - a[..., 0]) * line_a)[..., None]
    img = img * (1 - nm) + 70 * nm
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))

FIN = Image.fromarray(TEXT.clip(0, 255).astype(np.uint8))
BG = (236, 231, 222)
def brush(col):
    L, Wd = 520, 46
    im = Image.new('RGBA', (L, Wd + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cy = (Wd + 40) // 2
    # handle (tapered, lacquered wood)
    d.polygon([(150, cy - 13), (L - 10, cy - 7), (L - 10, cy + 7), (150, cy + 13)], fill=(150, 38, 30))
    d.line([(160, cy - 8), (L - 20, cy - 4)], fill=(205, 90, 70), width=3)
    # metal ferrule
    d.rectangle((88, cy - 17, 152, cy + 17), fill=(178, 180, 186)); d.line([(92, cy - 11), (150, cy - 11)], fill=(230, 232, 236), width=4)
    # bristles loaded with the paint colour
    d.polygon([(10, cy - 12), (90, cy - 19), (90, cy + 19), (10, cy + 12)], fill=(222, 196, 150))
    d.polygon([(4, cy - 11), (46, cy - 15), (46, cy + 15), (4, cy + 11)], fill=tuple(col))
    im = im.rotate(-38, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').point(lambda v: 70 if v else 0))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    out = Image.new('RGBA', (im.width + 30, im.height + 30), (0, 0, 0, 0)); out.alpha_composite(sh, (22, 26)); out.alpha_composite(im, (0, 0))
    return out
# bristle tip position inside the sprite (after rotation): find left-most opaque pixel region
_b = brush((0, 0, 0)); _a = np.array(_b.getchannel('A')); _ys, _xs = np.nonzero(_a > 200); TIP = (int(_xs.min()) + 10, int(_ys[_xs.argmin()]))
INK = (34, 34, 40)

def label(d, x, y, text, f, fill=INK, maxw=None):
    if maxw: f = fit_text(d, text, lambda z: type(f)(f.path, z) if False else f.font_variant(size=z), f.size, maxw)
    d.text((x, y), text, font=f, fill=fill)

def base_bg(): return Image.new('RGBA', (W, H), BG + (255,))

def sheet_img(size_name='A3'):
    """The printed page 1 exactly like the site's PDF: landscape A3, 10 mm margins, numbers, footer."""
    PW = 1300; mm = PW / 420; PH = int(297 * mm)
    pg = Image.new('RGB', (PW, PH), (255, 255, 255))
    iw, ih = SW * fmm * mm, SH * fmm * mm; x0 = (PW - iw) / 2; y0 = 10 * mm
    pv = Image.fromarray((np.where(edge, 55, 255)).astype(np.uint8)).resize((int(iw), int(ih)), Image.LANCZOS).convert('RGB')
    pg.paste(pv, (int(x0), int(y0)))
    dd = ImageDraw.Draw(pg); k = iw / SW
    for x, y, sz, num in d['marks']:
        pt = max(3.5, min(8, sz * fmm * 1.7)); px = max(6, pt * 0.3528 * mm)
        dd.text((x0 + x * k, y0 + y * k), str(num), font=REG(int(px)), fill=(45, 45, 45), anchor='mm')
    dd.text((PW / 2, PH - 8 * mm), f'{TITLE} - {ARTIST} - Arttrip Studio paint-by-number pattern', font=REG(int(7 * 0.3528 * mm)), fill=(140, 140, 140), anchor='mm')
    return pg

SHEET = sheet_img()
_dd = ImageDraw.Draw(Image.new('RGB', (10, 10)))
KEYFS = 26
while KEYFS > 14 and max(_dd.textlength(RECIPE(p['parts'], 0), font=MED(KEYFS)) for p in d['paints']) > 720: KEYFS -= 1
SHEET_BIG = None

def side_text(img, lines, x0=None):
    d = ImageDraw.Draw(img)
    for (txt, f, col, y) in lines: d.text((x0 or 0, y), txt, font=f, fill=col)


_BLOBS = {}
def paint_blob(col, w, h, seed=0):
    """A fresh dollop of acrylic squeezed from the tube: round, glossy, with a little tip on top."""
    key = (tuple(col), w, h, seed)
    if key in _BLOBS: return _BLOBS[key]
    S = 4; W2, H2 = w * S, h * S
    rng = np.random.default_rng(seed + 7)
    yy, xx = np.mgrid[0:H2, 0:W2].astype(np.float32)
    cx, cy = W2 * 0.5, H2 * 0.58; rx, ry = W2 * 0.40, H2 * 0.36
    ang = np.arctan2((yy - cy) / ry, (xx - cx) / rx); rr = np.hypot((yy - cy) / ry, (xx - cx) / rx)
    rad = 1 + 0.035 * np.sin(3 * ang + rng.uniform(0, 6.3)) + 0.02 * np.sin(5 * ang + rng.uniform(0, 6.3))
    m = np.clip((rad - rr) * 14, 0, 1)
    tx = cx + rx * rng.uniform(-0.25, 0.25); ty = cy - ry * 0.95          # the little tip where the tube lifted
    tip = np.clip((1 - np.hypot((xx - tx) / (rx * 0.30), (yy - ty) / (ry * 0.55))) * 5, 0, 1) * (yy < cy)
    m = np.maximum(m, tip)
    hgt = ndimage.gaussian_filter(m, S * 2.2) ** 0.8
    hgt = hgt + 0.035 * np.sin(rr * 16 + ang * 1.5 + rng.uniform(0, 6.3)) * np.clip(m - 0.3, 0, 1) * (rr < 0.85)   # squeeze ridges
    gy, gx = np.gradient(hgt); shade = np.clip(-(gx * 0.7 + gy) * 55, -1, 1)
    c = np.array(col, np.float32)
    img = c * (1 + 0.28 * shade[..., None]) * (0.9 + 0.1 * hgt[..., None])
    hx, hy = cx - rx * 0.35, cy - ry * 0.35                                  # glossy highlight
    spec = np.clip(1 - np.hypot((xx - hx) / (rx * 0.28), (yy - hy) / (ry * 0.18)), 0, 1) ** 1.5 * (m > 0.9)
    spec = np.maximum(spec, np.clip((shade - 0.6) * 2.5, 0, 1) * 0.6 * (m > 0.9))
    img = img * (1 - spec[..., None] * 0.8) + 255 * spec[..., None] * 0.8
    rgba = np.dstack([img.clip(0, 255), m * 255]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA').resize((w, h), Image.LANCZOS)
    sh = Image.fromarray((ndimage.gaussian_filter(m, S * 3) * 80).astype(np.uint8)).resize((w, h), Image.LANCZOS)
    out = Image.new('RGBA', (w + 8, h + 10), (0, 0, 0, 0)); out.paste(Image.new('RGBA', (w, h), (40, 40, 50, 255)), (5, 8), sh)
    out.alpha_composite(im, (0, 0)); _BLOBS[key] = out; return out

_PAL_IMG = {}
def palette_bg(im):
    """White plastic palette in the side panel, like a real paint palette."""
    x0 = DW + 10; w = W - x0 - 10
    if w not in _PAL_IMG:
        h = H - 20; rng = np.random.default_rng(3)
        a = np.full((h, w), 246, np.float32)
        st = ndimage.gaussian_filter(rng.normal(0, 1, (h, w)).astype(np.float32), (1.2, 14))   # faint smeared streaks
        a += st / (np.abs(st).max() + 1e-6) * 7
        a += np.linspace(4, -6, w)[None, :]
        p = Image.fromarray(np.stack([a, a, a + 2], 2).clip(0, 255).astype(np.uint8)).convert('RGBA')
        mk = Image.new('L', (w, h), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=255); p.putalpha(mk)
        sh = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((8, 10, w + 6, h + 8), 18, fill=(0, 0, 0, 45))
        sh = sh.filter(ImageFilter.GaussianBlur(6)); sh.alpha_composite(p, (2, 0)); _PAL_IMG[w] = sh
    im.alpha_composite(_PAL_IMG[w], (x0 - 2, 6))

SKETCH = None
def frame(t):
    if t < TA and FIVE and os.environ.get('HOOK') == '1':
        HK = float(os.environ.get('HOOKT', 7.0))
        if t < HK:  # cold open: whole painting appears in a fast time-lapse, with a big hook line
            u = min(1, t / (HK - 0.8))
            if REAL is not None and u > 0.72:   # finish with our freehand highlights & details, exactly like the end
                pic = finished_at(ease((u - 0.72) / 0.28)) if u > 0.8 else painting(1e9, 1 - ease((u - 0.72) / 0.08))
            else:
                pic = painting(T_PAINT0 - 0.5 + (TE - T_PAINT0 + 1) * ease(min(1, u / 0.72)), 1.0)
            im = base_bg(); im.paste(pic, (0, (H - DH) // 2))
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.rectangle((0, H - 230, DW, H), fill=(12, 12, 16, 150))
            hk = os.environ.get('HOOKTXT', ''); fz = fit_text(od, hk, BOLD, 72, DW - 120, 40)
            od.text((60, H - 175), hk, font=fz, fill=(255, 255, 255))
            od.text((62, H - 85), os.environ.get('HOOKSUB', 'Paint it with me in 5 minutes'), font=MED(36), fill=(240, 196, 92))
            a = ease(min(1, t / 0.6)); ov.putalpha(ov.getchannel('A').point(lambda v: int(v * a)))
            im.alpha_composite(ov); dr = ImageDraw.Draw(im); x0 = DW + 24
            dr.text((x0, 380), 'DAILY ART', font=BOLD(24), fill=(176, 110, 40))
            for i, l in enumerate(wrap(dr, TITLE, SER(30), W - x0 - 20)): dr.text((x0, 420 + i * 38), l, font=SER(30), fill=INK)
            return im
        p = ease(min(1, (t - HK) / max(1, TA - HK - 1.0)))
        im = base_bg(); im.paste(sketch_at(p * 1.12), (0, (H - DH) // 2))
        dr = ImageDraw.Draw(im); x0 = DW + 24; PW = W - x0 - 20; y = 300
        for l in wrap(dr, HEAD, BOLD(17), PW): dr.text((x0, y), l, font=BOLD(17), fill=(176, 110, 40)); y += 24
        y += 18
        for l in wrap(dr, TITLE, SER(30), PW): dr.text((x0, y), l, font=SER(30), fill=INK); y += 38
        y += 18
        for l in wrap(dr, ARTIST, MED(20), PW): dr.text((x0, y), l, font=MED(20), fill=(90, 90, 100)); y += 27
        y += 24
        for l in ['Acrylic', 'paint by numbers', f'{NC} colours']: dr.text((x0, y), l, font=REG(19), fill=(110, 110, 120)); y += 26
        return im
    if t < TA and FIVE and os.environ.get('NOAD') == '1':  # title: sketch big on the left, words in the side panel
        im = base_bg(); im.paste(SKETCH, (0, (H - DH) // 2)); dr = ImageDraw.Draw(im); x0 = DW + 24; PW = W - x0 - 20
        y = 300
        for l in wrap(dr, HEAD, BOLD(20), PW): dr.text((x0, y), l, font=BOLD(20), fill=(176, 110, 40)); y += 28
        y += 18
        for l in wrap(dr, TITLE, SER(40), PW): dr.text((x0, y), l, font=SER(40), fill=INK); y += 48
        y += 18
        for l in wrap(dr, ARTIST, MED(24), PW): dr.text((x0, y), l, font=MED(24), fill=(90, 90, 100)); y += 32
        y += 24
        for l in ['Acrylic', 'paint by numbers', f'{NC} colours']: dr.text((x0, y), l, font=REG(22), fill=(110, 110, 120)); y += 30
        return im
    if t < TA:  # title over finished look
        z = 1.0 + 0.05 * ease(t / TA)
        _th = int(W * DH / DW); im = zoom_img(FIN, z, size=(W, _th)).crop((0, (_th - H) // 2, W, (_th - H) // 2 + H)).convert('RGBA')
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rectangle((0, H - 330, W, H), fill=(15, 15, 20, 170))
        od.text((90, H - 290), HEAD, font=BOLD(34), fill=(240, 196, 92))
        od.text((90, H - 240), TITLE, font=SER(66), fill=(255, 255, 255))
        od.text((90, H - 150), f'{ARTIST} · acrylic paint-by-number pattern · {NC} colours', font=MED(34), fill=(220, 220, 225))
        a = ease(min(1, t / 0.8)); ov.putalpha(ov.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(ov); return im
    if t < TC and FIVE and os.environ.get('HOOK') == '1':  # big numbered outline, slow zoom into the numbers
        lt = t - TA; z = 1.0 + 0.9 * ease(lt / (TC - TA))
        im = base_bg(); im.paste(zoom_img(SKETCH, z, 0.42, 0.5, size=(DW, DH)), (0, (H - DH) // 2))
        dr = ImageDraw.Draw(im); x0 = DW + 24; PW = W - x0 - 20
        dr.text((x0, 300), 'STEP 1', font=BOLD(22), fill=(176, 110, 40))
        for i, l in enumerate(['Print the', 'numbered', 'outline']): dr.text((x0, 334 + i * 38), l, font=SER(30), fill=INK)
        for i, l in enumerate(['A4 · US Letter', 'A3 · A2', '', 'Every area has', 'a colour number']): dr.text((x0, 470 + i * 28), l, font=MED(19), fill=(100, 100, 110))
        return im
    if t < TB:  # printed sheet
        lt = t - TA; im = base_bg(); z = 1.0 + 0.04 * ease(lt / (TB - TA))
        sh = zoom_img(SHEET, z) if z > 1 else SHEET
        shadow_paste(im, sh, 70, (H - SHEET.height) // 2)
        dr = ImageDraw.Draw(im); x0 = 1420
        dr.text((x0, 250), 'STEP 1', font=BOLD(30), fill=(176, 110, 40))
        for i, l in enumerate(['Print the', 'numbered outline']): dr.text((x0, 295 + i * 64), l, font=SER(58), fill=INK)
        dr.text((x0, 450), 'Sizes included:', font=MED(30), fill=(90, 90, 100))
        for i, sname in enumerate(['A4', 'US Letter', 'A3', 'A2']):
            y = 500 + i * 62; on = sname == 'A3'
            dr.rounded_rectangle((x0, y, x0 + 300, y + 48), 24, fill=(34, 34, 40) if on else (255, 255, 255), outline=(34, 34, 40), width=2)
            dr.text((x0 + 150, y + 24), sname + ('  (shown)' if on else ''), font=BOLD(26), fill=(255, 255, 255) if on else INK, anchor='mm')
        dr.text((x0, 770), 'Print on 200 g/m² acrylic', font=REG(26), fill=(90, 90, 100))
        dr.text((x0, 806), 'paper, or trace onto canvas.', font=REG(26), fill=(90, 90, 100))
        return im
    if t < TC:  # detail zoom (numbers readable)
        lt = t - TB; im = base_bg()
        z = 2.2 + 0.6 * ease(lt / (TC - TB))
        crop = zoom_img(SHEET_BIG, z, 0.42, 0.55, size=(1300, 900))
        shadow_paste(im, crop, 70, 90)
        dr = ImageDraw.Draw(im); x0 = 1420
        dr.text((x0, 300), 'STEP 2', font=BOLD(30), fill=(176, 110, 40))
        for i, l in enumerate(['Every area', 'has a colour', 'number']): dr.text((x0, 345 + i * 64), l, font=SER(58), fill=INK)
        return im
    if t < TD and FIVE:  # colour key: paint squeezed onto a palette
        lt = t - TC; im = base_bg(); im.paste(painting(-1), (0, (H - DH) // 2)); palette_bg(im); dr = ImageDraw.Draw(im)
        x0 = DW + 30; PW = W - x0 - 24
        dr.text((x0, 40), 'STEP 3', font=BOLD(22), fill=(176, 110, 40)); dr.text((x0, 68), 'Colour key', font=SER(32), fill=INK)
        ncl = 2; rows = (NC + ncl - 1) // ncl; rh = min(118, (H - 140) / rows); cw = PW / ncl; bs = int(min(cw * 0.72, rh * 0.68))
        for i in range(NC):
            a = ease((lt - i * 0.35) / 0.4)
            if a <= 0: continue
            x = x0 + (i // rows) * cw; y = 125 + (i % rows) * rh
            dr.text((x + cw / 2, y + 2), str(i + 1), font=BOLD(20), fill=INK, anchor='mt')
            im.alpha_composite(paint_blob(tuple(int(v) for v in PAL[i]), bs, bs, i), (int(x + cw / 2 - bs / 2), int(y + 26)))
        return im
    if t < TD:  # colour key
        lt = t - TC; im = base_bg(); dr = ImageDraw.Draw(im)
        dr.text((90, 70), 'STEP 3 · COLOUR KEY', font=BOLD(30), fill=(176, 110, 40))
        dr.text((90, 110), f'{NC} colours, each matched to a real tube', font=SER(54), fill=INK)
        
        cols = 2; rows = (NC + 1) // 2
        for i in range(NC):
            cc, rr = i // rows, i % rows; x = 90 + cc * 900; y = 210 + rr * min(82, (H - 240) / rows)
            a = ease((lt - i * (0.25 if LONG else 0.12)) / 0.4)
            if a <= 0: continue
            col = tuple(int(v) for v in PAL[i])
            rh = min(82, (H - 240) / rows)
            dr.rounded_rectangle((x + 60, y, x + 150, y + rh - 20), 8, fill=col)
            dr.text((x, y + (rh - 20) / 2), str(i + 1), font=BOLD(34), fill=INK, anchor='lm')
            dr.text((x + 175, y + 4), 'Liquitex BASICS  ' + NAMES[i][0], font=BOLD(25), fill=INK)
            dr.text((x + 175, y + 36), 'W&N Galeria  ' + NAMES[i][1], font=REG(22), fill=(100, 100, 110))
        return im
    if t < TE:  # painting
        hs = hand_at(t); tq = t if os.environ.get('TL', '0') != '1' else TD + math.floor((t - TD) / 0.2) * 0.2
        im = base_bg()
        if FIVE: palette_bg(im)
        if hs: pic, hl = hand_frame(hs, t)
        else: pic = painting(tq)
        if FIVE: im.paste(pic, (0, (H - DH) // 2))
        else: shadow_paste(im, pic, 60, (H - DH) // 2)
        if hs: hl = hl.crop((0, 0, DW, H)); im.alpha_composite(hl, (0, 0))
        act = np.nonzero((START <= t) & (t < START + DURS))[0]
        if False:
            i = int(act[np.argmax(START[act])]); cy, cx = CENT[i]
            c = int(np.bincount(L[RID == i].ravel()).argmax()) if (RID == i).any() else 0
            wob = 10 * math.sin(t * 9)
            bx, by = 60 + cx + wob, (H - DH) // 2 + cy + 4 * math.cos(t * 7)
            br = brush(tuple(int(v) for v in PAL[c]))
            im.alpha_composite(br, (int(bx - TIP[0]), int(by - TIP[1])))
        dr = ImageDraw.Draw(im); x0 = DW + (24 if FIVE else 130); PW = W - x0 - 20 if FIVE else 400
        cur = None
        for c in ORDER:
            if COLOR_T.get(c, 1e9) <= t: cur = c
        dr.text((x0, 150), 'STEP 4 · PAINT', font=BOLD(28 if not FIVE else 24), fill=(176, 110, 40))
        if not FIVE: dr.text((x0, 190), 'Light colours first', font=SER(44), fill=INK)
        else: dr.text((x0, 185), ('Light first' if cur is None or ORDER.index(cur) < NC / 3 else 'Mid tones' if ORDER.index(cur) < NC * 2 / 3 else 'Dark last'), font=SER(38), fill=INK)
        if cur is not None:
            k = ORDER.index(cur) + 1; col = tuple(int(v) for v in PAL[cur])
            _bs = min(150, PW - 20); im.alpha_composite(paint_blob(col, _bs, _bs, cur), (x0 + (PW - _bs) // 2, 290))
            dr.text((x0, 500), f'Colour {cur + 1}', font=BOLD(46 if not FIVE else 38), fill=INK)
            _y = 565
            for _lab, _nm in (('Liquitex BASICS', NAMES[cur][0]), ('W&N Galeria', NAMES[cur][1])):
                dr.text((x0, _y), _lab, font=REG(22), fill=(110, 110, 120)); _y += 28
                for _l in wrap(dr, _nm, BOLD(24), PW)[:3]: dr.text((x0, _y), _l, font=BOLD(24), fill=INK); _y += 30
                _y += 14
            _ky = max(760, _y + 16); dr.text((x0, _ky), f'{k} / {NC}', font=BOLD(36), fill=(176, 110, 40))
            _bw = min(360, PW); _py = _ky + 55; dr.rounded_rectangle((x0, _py, x0 + _bw, _py + 14), 7, fill=(210, 204, 194))
            dr.rounded_rectangle((x0, _py, x0 + int(_bw * k / NC), _py + 14), 7, fill=(176, 110, 40))
        return im
    if t < TF and NEWEND:  # small detail strokes, then highlights dabbed on brightest last
        pic = newend_at(t); im = base_bg(); palette_bg(im); im.paste(pic, (0, (H - DH) // 2))
        dr = ImageDraw.Draw(im); x0 = DW + 30; PW = W - x0 - 24
        if t < THL0:
            dr.text((x0, 300), 'STEP 5', font=BOLD(22), fill=(176, 110, 40))
            for i, l in enumerate(['Small', 'details']): dr.text((x0, 334 + i * 38), l, font=SER(32), fill=INK)
            for i, l in enumerate(['Tidy the edges,', 'then add the', 'little strokes', 'with a fine brush', '', 'Freehand —', 'not in the pattern']): dr.text((x0, 440 + i * 28), l, font=MED(19), fill=(100, 100, 110))
            pr = (t - TDET0) / (THL0 - TDET0)
        else:
            dr.text((x0, 300), 'STEP 6', font=BOLD(22), fill=(176, 110, 40))
            for i, l in enumerate(['Highlights']): dr.text((x0, 334 + i * 38), l, font=SER(32), fill=INK)
            for i, l in enumerate(['The brightest', 'touches go on', 'last, dab by dab', '', 'Freehand —', 'not in the pattern']): dr.text((x0, 400 + i * 28), l, font=MED(19), fill=(100, 100, 110))
            pr = (t - THL0) / (TF - THL0)
        _bw = min(220, PW - 10); _py = 680; dr.rounded_rectangle((x0, _py, x0 + _bw, _py + 12), 6, fill=(210, 204, 194))
        dr.rounded_rectangle((x0, _py, x0 + int(_bw * min(1, max(0, pr))), _py + 12), 6, fill=(176, 110, 40))
        return im
    if t < TF and REAL is not None and FIVE:  # finishing touches: highlights & sharp details (not in the pattern)
        lt = t - TE; la = 1 - ease(lt / 1.5)
        pic = painting(1e9, la) if lt < 1.5 else finished_at(ease((lt - 1.5) / (TF - TE - 2.5)))
        im = base_bg(); im.paste(pic, (0, (H - DH) // 2))
        dr = ImageDraw.Draw(im); x0 = DW + 24
        dr.text((x0, 360), 'STEP 5', font=BOLD(22), fill=(176, 110, 40))
        for i, l in enumerate(['Finishing', 'touches']): dr.text((x0, 394 + i * 38), l, font=SER(30), fill=INK)
        for i, l in enumerate(['Highlights and', 'sharp details,', 'freehand —', 'not in the', 'pattern']): dr.text((x0, 490 + i * 27), l, font=MED(19), fill=(100, 100, 110))
        return im
    if t < TF:  # lines fade, finished
        lt = t - TE; im = base_bg(); la = 1 - ease(lt / 2.0)
        pic = painting(1e9, la)
        if FIVE: im.paste(pic, (0, (H - DH) // 2))
        else: shadow_paste(im, pic, 60, (H - DH) // 2)
        dr = ImageDraw.Draw(im); x0 = DW + (24 if FIVE else 130)
        dr.text((x0, 380), 'FINISHED', font=BOLD(30 if not FIVE else 24), fill=(176, 110, 40))
        for i, l in enumerate(['Same colours', 'as the colour key'] if not FIVE else ['Same', 'colours as', 'the key']): dr.text((x0, 425 + i * (58 if not FIVE else 44)), l, font=SER(50 if not FIVE else 30), fill=INK)
        return im
    # end card
    if FIVE and os.environ.get('NOAD') == '1':
        if NEWEND:
            global _FIN2
            if '_FIN2' not in globals() or _FIN2 is None: globals()['_FIN2'] = newend_at(1e6)
            sc = 1 - 0.16 * ease((t - TF) / (TOTAL - TF - 0.8))
            pw, ph = int(DW * sc), int(DH * sc); pic = _FIN2.resize((pw, ph), Image.LANCZOS)
            im = base_bg(); px, py = (DW - pw) // 2, (H - ph) // 2
            if sc < 0.999:
                shd = Image.new('RGBA', (pw + 60, ph + 60), (0, 0, 0, 0)); ImageDraw.Draw(shd).rectangle((30, 36, pw + 30, ph + 36), fill=(0, 0, 0, int(34 * (1 - sc) / 0.16)))
                im.alpha_composite(shd.filter(ImageFilter.GaussianBlur(20)), (px - 30, py - 30))
            im.paste(pic, (px, py))
        else:
            pic = finished_at(9) if REAL is not None else painting(1e9, 0.0)
            im = base_bg(); im.paste(pic, (0, (H - DH) // 2))
        dr = ImageDraw.Draw(im); x0 = DW + 24
        dr.text((x0, 380), 'THANK YOU', font=BOLD(26), fill=(176, 110, 40))
        for i, l in enumerate(['for painting', 'with me']): dr.text((x0, 425 + i * 44), l, font=SER(30), fill=INK)
        for i, l in enumerate(['See you next', 'time on', 'Daily art']): dr.text((x0, 540 + i * 34), l, font=MED(22), fill=(110, 110, 120))
        return im
    lt = t - TF; im = base_bg()
    _fs = min(0.92, 1120 / DW, 860 / DH) if FIVE else 0.92; fin = FIN.resize((int(DW * _fs), int(DH * _fs)), Image.LANCZOS)
    shadow_paste(im, fin, 70, (H - fin.height) // 2)
    dr = ImageDraw.Draw(im); x0 = fin.width + 150; mw = W - x0 - 60
    dr.text((x0, 230), 'GET THIS PATTERN', font=BOLD(28), fill=(176, 110, 40))
    for i, l in enumerate(wrap(dr, f'{ARTIST}: {TITLE}', SER(46), mw)): dr.text((x0, 275 + i * 56), l, font=SER(46), fill=INK)
    y = 275 + len(wrap(dr, f'{ARTIST}: {TITLE}', SER(46), mw)) * 56 + 30
    for l in [f'{NC} colours with tube names', 'A4 · Letter · A3 · A2 PDF', 'Instant download']:
        dr.ellipse((x0, y + 13, x0 + 12, y + 25), fill=(176, 110, 40)); dr.text((x0 + 24, y), l, font=REG(30), fill=(60, 60, 70)); y += 50
    dr.rounded_rectangle((x0, y + 30, x0 + 480, y + 106), 38, fill=INK)
    dr.text((x0 + 240, y + 68), 'arttripstudio.com', font=BOLD(36), fill=(255, 255, 255), anchor='mm')
    dr.text((x0, y + 130), 'Link in the description', font=MED(28), fill=(110, 110, 120))
    return im

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_LIGHT = (1.0 + 0.035 * (1 - ((_xx - W * 0.35) / W) ** 2 * 2 - ((_yy - H * 0.3) / H) ** 2 * 2)).clip(0.93, 1.04)
_LIGHT = _LIGHT[..., None] * np.array([1.0, 0.993, 0.972], np.float32)
_GR = np.random.default_rng(7)
def camlook(fr, t):
    a = np.asarray(fr.convert('RGB'), np.float32)
    clip = math.floor(t / 7.3); ex = 1 + 0.012 * math.sin(clip * 2.1) + 0.004 * math.sin(t * 1.7)
    g = _GR.normal(0, 2.2, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    a = a * _LIGHT * ex + g
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def main():
    global SHEET_BIG
    # high-res sheet for the detail zoom
    globals()['SHEET_BIG'] = SHEET.resize((SHEET.width * 3, SHEET.height * 3), Image.NEAREST)
    big = sheet_hi(); globals()['SHEET_BIG'] = big; globals()['SKETCH'] = painting(-1)
    if os.environ.get('TEST'):
        for i, t in enumerate([float(x) for x in os.environ.get('TT', '3,8,13,20,30,50,58,63').split(',')]):
            fr = frame(t)
            if FIVE and TC <= t < TF: fr = camlook(fr, t)
            fr.convert('RGB').save(f'p_t{i}.jpg', quality=95)
        return
    w = writer(os.environ.get('OUT', 'pbn_noaudio.mp4')); N = int(float(os.environ.get('UPTO', TOTAL)) * FPS); prev = None
    cuts = [TA, TB, TC, TD, TE, TF] if not (FIVE and os.environ.get('NOAD') == '1') else [TA, TB, TC]
    for n in range(N):
        t = n / FPS; fr = frame(t)
        for c in cuts:
            if c <= t < c + 0.5: fr = Image.blend(frame(c - 0.001).convert('RGBA'), fr.convert('RGBA'), ease((t - c) / 0.5))
        if t < 0.6: fr = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fr.convert('RGBA'), ease(t / 0.6))
        if TOTAL - t < 0.8: fr = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fr.convert('RGBA'), ease((TOTAL - t) / 0.8))
        if FIVE and os.environ.get('CAM') == '1' and TC <= t < TF: fr = camlook(fr, t)
        w.stdin.write(fr.convert('RGB').tobytes())
    w.stdin.close(); w.wait(); print('done')

def sheet_hi():
    """Same printed sheet at 3x for legible numbers in the zoom."""
    PW = 3900; mm = PW / 420; PH = int(297 * mm)
    pg = Image.new('RGB', (PW, PH), (255, 255, 255))
    iw, ih = SW * fmm * mm, SH * fmm * mm; x0 = (PW - iw) / 2; y0 = 10 * mm
    e = np.zeros((SH, SW), bool); e[1:, :] |= LB[1:, :] != LB[:-1, :]; e[:, 1:] |= LB[:, 1:] != LB[:, :-1]
    ei = Image.fromarray(np.where(e, 0, 255).astype(np.uint8)).resize((int(iw), int(ih)), Image.BILINEAR)
    ei = ei.point(lambda v: 55 if v < 200 else 255)
    pg.paste(ei.convert('RGB'), (int(x0), int(y0)))
    dd = ImageDraw.Draw(pg); k = iw / SW
    for x, y, sz, num in d['marks']:
        pt = max(3.5, min(8, sz * fmm * 1.7)); px = pt * 0.3528 * mm
        dd.text((x0 + x * k, y0 + y * k), str(num), font=REG(max(8, int(px))), fill=(45, 45, 45), anchor='mm')
    return pg

if __name__ == '__main__': main()
