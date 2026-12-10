# Vertical shorts compositor: clips/stills + animated overlays + word captions -> mp4 (no audio)
import cv2, numpy as np, json, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
F = '/home/claude/xmas/fonts/'
def font(n, s): return ImageFont.truetype(F + n, s)
GOLD = (240, 196, 92)

class Clip:
    def __init__(s, path, speed=1.0):
        cap = cv2.VideoCapture(path); s.fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            s.fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
        s.fps = cap.get(cv2.CAP_PROP_FPS) or 24; s.fps = 30.0 if s.fps > 120 else s.fps; s.speed = speed
    def at(s, t):
        i = min(int(t * s.fps * s.speed), len(s.fr) - 1); return Image.fromarray(s.fr[max(i, 0)])
    @property
    def dur(s): return len(s.fr) / s.fps / s.speed

def cover(im, zoom=1.0, cx=0.5, cy=0.5):
    sc = max(W / im.width, H / im.height) * zoom; nw, nh = int(im.width * sc + .5), int(im.height * sc + .5)
    im = im.resize((nw, nh), Image.LANCZOS); x = int((nw - W) * cx); y = int((nh - H) * cy)
    return im.crop((x, y, x + W, y + H))

def shadow_text(d, xy, txt, f, fill, anchor='mm', sw=6):
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))

def label(img, txt, x, y, a=1.0, size=64, color=GOLD, arrow=None):
    """gold word label with optional arrow (x2,y2) — fades with a"""
    if a <= 0: return img
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); f = font('DMSerifDisplay-Regular.ttf', size)
    if arrow:
        x2, y2 = arrow; d.line([(x, y + size * 0.6), (x2, y2)], fill=color + (255,), width=6)
        ang = math.atan2(y2 - (y + size * .6), x2 - x); L = 34
        pts = [(x2, y2), (x2 - L * math.cos(ang - .45), y2 - L * math.sin(ang - .45)), (x2 - L * math.cos(ang + .45), y2 - L * math.sin(ang + .45))]
        d.polygon(pts, fill=color + (255,))
    d.text((x, y), txt, font=f, fill=color + (255,), anchor='mm', stroke_width=5, stroke_fill=(20, 12, 0, 255))
    if a < 1: ov.putalpha(ov.getchannel('A').point(lambda v: int(v * a)))
    img = img.convert('RGBA'); img.alpha_composite(ov); return img.convert('RGB')

def captions(img, words, t, y=1480):
    """words: list of (start,end,text); show the current line (group of <=4 words) with current word highlighted"""
    cur = [i for i, w in enumerate(words) if w[0] <= t < w[1] + 0.25]
    if not cur: return img
    i = cur[-1]; g = i // 4; grp = words[g * 4:g * 4 + 4]
    d = ImageDraw.Draw(img); f = font('Inter-Bold.ttf', 76)
    txts = [w[2].upper() for w in grp]; widths = [d.textlength(x + ' ', font=f) for x in txts]; tot = sum(widths)
    if tot > W - 80:
        f = font('Inter-Bold.ttf', int(76 * (W - 80) / tot)); widths = [d.textlength(x + ' ', font=f) for x in txts]; tot = sum(widths)
    x = (W - tot) / 2
    for k, (w, tx) in enumerate(zip(grp, txts)):
        col = (255, 214, 64) if (g * 4 + k) == i else (255, 255, 255)
        d.text((x, y), tx, font=f, fill=col, anchor='lm', stroke_width=7, stroke_fill=(0, 0, 0)); x += widths[k]
    return img

def word_times(segs, durs, starts):
    out = []
    for (k, text), st in zip(segs, starts):
        ws = text.split(); L = sum(len(w) + 2 for w in ws); d = durs[k] - 0.4 * max(1, text.count('. ') + 1); t = st
        for w in ws:
            dt = d * (len(w) + 2) / L; out.append((t, t + dt, w.strip(',.'))); t += dt
            if w.endswith('.') or w.endswith(','): t += 0.4 if w.endswith('.') else 0.15
    return out

def write(path, n, frame_fn):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(np.asarray(frame_fn(i / FPS).convert('RGB'), dtype=np.uint8).tobytes())
    p.stdin.close(); p.wait()
