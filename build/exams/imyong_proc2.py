import sys, os, zipfile, subprocess, re, json, shutil
z = sys.argv[1]
RAW = '/tmp/imy/raw2'; TXT = '/tmp/imy/txt2'
new = []
if os.path.exists(z):
  with zipfile.ZipFile(z) as f:
    for n in f.infolist():
        out = os.path.join(RAW, n.filename)
        with f.open(n) as s, open(out, 'wb') as d: shutil.copyfileobj(s, d)
  os.remove(z)
new = [os.path.join(RAW, f) for f in sorted(os.listdir(RAW)) if f.endswith('.pdf') and not os.path.exists(os.path.join(TXT, f[:-4] + '.txt'))]
def coltext(p):
    info = subprocess.run(['pdfinfo', p], capture_output=True, text=True, errors='replace').stdout
    m = re.search(r'Pages:\s*(\d+)', info)
    if not m: return ''
    n = min(int(m.group(1)), 24); out = []
    for pg in range(1, n + 1):
        sz = re.search(r'size:\s*([\d.]+) x ([\d.]+)', subprocess.run(['pdfinfo', '-f', str(pg), '-l', str(pg), p], capture_output=True, text=True, errors='replace').stdout)
        w, h = (float(sz.group(1)), float(sz.group(2))) if sz else (595, 842)
        if w > h:
            out.append(subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), p, '-'], capture_output=True, text=True, errors='replace').stdout); continue
        for x0 in (0, w / 2):
            out.append(subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), '-r', '72', '-x', str(int(x0)), '-y', '0', '-W', str(int(w / 2) + 1), '-H', str(int(h)), p, '-'], capture_output=True, text=True, errors='replace').stdout)
    return '\n'.join(out)
c = 0
for p in new:
    if not p.endswith('.pdf'): continue
    open(os.path.join(TXT, os.path.basename(p)[:-4] + '.txt'), 'w').write(coltext(p))
    if os.path.getsize(p) > 2_000_000:
        t = p + '.c.pdf'
        r = subprocess.run(['gs', '-q', '-dNOPAUSE', '-dBATCH', '-sDEVICE=pdfwrite', '-dPDFSETTINGS=/ebook', '-dColorImageResolution=130', '-dGrayImageResolution=150', '-dDownsampleColorImages=true', '-sOutputFile=' + t, p], capture_output=True)
        if r.returncode == 0 and 5000 < os.path.getsize(t) < os.path.getsize(p): os.replace(t, p); c += 1
        elif os.path.exists(t): os.remove(t)
print('files', len(new), 'compressed', c)
