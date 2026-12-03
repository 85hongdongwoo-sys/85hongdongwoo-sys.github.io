import subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
FD = '/home/claude/xmas/fonts/'
def F(name, size): return ImageFont.truetype(FD + name, size)
SER = lambda s: F('DMSerifDisplay-Regular.ttf', s)
BOLD = lambda s: F('Inter-Bold.ttf', s)
MED = lambda s: F('Inter-Medium.ttf', s)
REG = lambda s: F('Inter-Regular.ttf', s)

def ease(t): return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, t)))

def writer(path):
    return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)

def fit_text(d, text, font_fn, size, maxw, minsize=24):
    while size > minsize and d.textlength(text, font=font_fn(size)) > maxw: size -= 2
    return font_fn(size)

def wrap(d, text, font, maxw):
    out, line = [], ''
    for w in text.split():
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=font) > maxw and line: out.append(line); line = w
        else: line = t
    out.append(line); return out

def zoom_img(img, z, cx=0.5, cy=0.5, size=None):
    """Crop-zoom (no rotation, smooth sub-pixel) keeping output size."""
    w, h = img.size; ow, oh = size or img.size
    cw, ch = w / z, h / z
    x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
    return img.transform((ow, oh), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)

def shadow_paste(base, im, x, y, blur=18, off=(10, 16), alpha=90):
    sh = Image.new('RGBA', (im.width + 80, im.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([40, 40, 40 + im.width, 40 + im.height], fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(sh, (x - 40 + off[0], y - 40 + off[1]))
    base.alpha_composite(im.convert('RGBA'), (x, y))
