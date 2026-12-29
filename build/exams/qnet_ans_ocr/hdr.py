import sys, subprocess, os, numpy as np
from PIL import Image
p = sys.argv[1]; o = '/home/claude/qwork/hdr/' + os.path.basename(p) + '.txt'
if os.path.exists(o): sys.exit()
im = Image.open(p).convert('L'); a = np.asarray(im)
b = Image.fromarray(np.where(a < 140, 0, 255).astype('uint8'))
b = b.resize((b.width * 2, b.height * 2), Image.LANCZOS)
t = '/tmp/hdr_' + os.path.basename(p) + '.png'; b.save(t)
r = subprocess.run(['tesseract', t, '-', '-l', 'kor', '--psm', '4'], capture_output=True, text=True).stdout
os.unlink(t)
lines = [l.strip() for l in r.splitlines() if len([c for c in l if '가' <= c <= '힣']) >= 2]
open(o, 'w').write('\n'.join(lines))
