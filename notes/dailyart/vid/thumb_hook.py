import sys
from PIL import Image, ImageDraw, ImageFilter
from common import BOLD, fit_text
# usage: thumb_hook.py <sketch frame> <finished frame> <crop x0,y0,x1,y1> "HOOK TEXT" "small name" out.jpg
TW, TH = 1280, 720
sk, fin, box, hook, name, out = sys.argv[1], sys.argv[2], tuple(map(int, sys.argv[3].split(','))), sys.argv[4], sys.argv[5], sys.argv[6]
def cover(p):
    f = Image.open(p).convert('RGB').crop(box); s = max(TW / f.width, TH / f.height)
    f = f.resize((round(f.width * s), round(f.height * s)), Image.LANCZOS); x = (f.width - TW) // 2; y = (f.height - TH) // 2
    return f.crop((x, y, x + TW, y + TH))
A, B = cover(sk), cover(fin)
m = Image.new('L', (TW, TH), 0); d = ImageDraw.Draw(m); d.polygon([(TW * 0.40, 0), (TW, 0), (TW, TH), (TW * 0.30, TH)], fill=255)
im = A.copy(); im.paste(B, (0, 0), m)
d = ImageDraw.Draw(im); d.line([(TW * 0.40, 0), (TW * 0.30, TH)], fill=(255, 255, 255), width=8)
# hook text, big: white words + teal last word, black outline
f = fit_text(d, hook, BOLD, 104, TW - 120, 50)
lines = [hook]
if d.textlength(hook, font=f) > TW - 120 or f.size < 80:
    w = hook.split(); k = len(w) // 2 + len(w) % 2; lines = [' '.join(w[:k]), ' '.join(w[k:])]
    f = BOLD(min(100, max(56, int(96 * (TW - 140) / max(d.textlength(l, font=BOLD(96)) for l in lines)))))
y = 34
for l in lines:
    ws = l.split(); x = 60
    for i, wd in enumerate(ws):
        last = (l is lines[-1]) and i == len(ws) - 1
        d.text((x, y), wd, font=f, fill=(0, 206, 196) if last else (255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
        x += d.textlength(wd + ' ', font=f)
    y += int(f.size * 1.12)
# small labels
d.rounded_rectangle((40, TH - 92, 40 + d.textlength('BEFORE', font=BOLD(34)) + 40, TH - 40), 12, fill=(20, 20, 24))
d.text((60, TH - 87), 'BEFORE', font=BOLD(34), fill=(255, 255, 255))
nw = d.textlength(name, font=BOLD(40))
d.rounded_rectangle((TW - nw - 200, TH - 96, TW - 150, TH - 40), 14, fill=(20, 20, 24, 220))
d.text((TW - nw - 175, TH - 90), name, font=BOLD(40), fill=(255, 255, 255))
av = Image.open('avatar.jpg').convert('RGB').resize((96, 96)); mm = Image.new('L', (96, 96), 0); ImageDraw.Draw(mm).ellipse((0, 0, 95, 95), fill=255)
d.ellipse((TW - 136, TH - 136, TW - 28, TH - 28), fill=(255, 255, 255)); im.paste(av, (TW - 130, TH - 130), mm)
im.save(out, quality=92)
