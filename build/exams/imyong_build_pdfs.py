import json, os, subprocess, zipfile, hashlib, shutil, glob
HID = lambda s: hashlib.md5(s.encode()).hexdigest()[:8]
REPO = '/home/claude/gichul-gong'
TMP = '/tmp/imy/tmpz'
os.makedirs(TMP, exist_ok=True)
papers = json.load(open('/home/claude/imyong_build/papers_raw.json'))

def art_parts(k):
    d = '/tmp/imy/art/%s' % k
    fs = sorted(glob.glob(d + '/c_*.pdf'))
    lst = open(d + '/list.txt', encoding='utf-8', errors='replace').read().split('\n') if os.path.exists(d + '/list.txt') else []
    def isplate(f):
        b = os.path.basename(f)
        if 'plate' in b: return True
        if 'prob' in b: return False
        i = int(b.split('_')[1]) - 1
        ln = lst[i] if i < len(lst) else ''
        return ('Uceec' in ln) or ('도판' in ln) or ('A3_' in ln)
    return sorted(fs, key=isplate)

def zip_parts(z, tag):
    out = []
    with zipfile.ZipFile(z) as f:
        for i, n in enumerate(f.infolist()):
            if not n.filename.lower().endswith('.pdf'): continue
            raw = n.filename.encode('cp437', 'replace') if not (n.flag_bits & 0x800) else n.filename.encode()
            try: nm = raw.decode('cp949')
            except Exception: nm = n.filename
            plate = ('도판' in nm) or ('A3' in nm) or ('Uceec' in nm)
            p = '%s/%s_%d_%s.pdf' % (TMP, tag, i, 'plate' if plate else 'prob')
            with f.open(n) as s, open(p, 'wb') as o: shutil.copyfileobj(s, o)
            out.append(p)
    return sorted(out, key=lambda x: x.endswith('plate.pdf'))

def make(srcs, dst):
    parts = []
    for s in srcs:
        if s.startswith('ART:'): parts += art_parts(s[4:])
        elif s.startswith('ZIP:'): parts += zip_parts(s[4:], os.path.basename(s[4:])[:-4])
        else: parts.append(s)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + '.tmp.pdf'
    if len(parts) == 1: shutil.copy(parts[0], tmp)
    else: subprocess.run(['qpdf', '--empty', '--pages'] + parts + ['--', tmp], check=True)
    if os.path.getsize(tmp) > 2_500_000:
        c = dst + '.c.pdf'
        r = subprocess.run(['gs', '-q', '-dNOPAUSE', '-dBATCH', '-sDEVICE=pdfwrite', '-dPDFSETTINGS=/ebook', '-dColorImageResolution=130', '-dGrayImageResolution=150', '-dMonoImageResolution=300', '-dDownsampleColorImages=true', '-sOutputFile=' + c, tmp])
        if r.returncode == 0 and 5000 < os.path.getsize(c) < os.path.getsize(tmp):
            os.replace(c, tmp)
        elif os.path.exists(c): os.remove(c)
    os.replace(tmp, dst)
    return os.path.getsize(dst)

tot = 0
for p in papers:
    dst = '%s/%s/%d/%s.pdf' % (REPO, p['slug'], p['y'], HID(p['label']))
    p['pdf'] = '/gichul-gong/%s/%d/%s.pdf' % (p['slug'], p['y'], HID(p['label']))
    if not os.path.exists(dst):
        make(p['src'], dst)
    p['size'] = os.path.getsize(dst); tot += p['size']
    p['pages'] = int(subprocess.run(['pdfinfo', dst], capture_output=True, text=True).stdout.split('Pages:')[1].split()[0])
    if p['script']:
        sl = p['label'] + ' 듣기 대본'
        d2 = '%s/%s/%d/%s.pdf' % (REPO, p['slug'], p['y'], HID(sl))
        if not os.path.exists(d2): make(p['script'], d2)
        p['script_pdf'] = '/gichul-gong/%s/%d/%s.pdf' % (p['slug'], p['y'], HID(sl)); tot += os.path.getsize(d2)
json.dump(papers, open('/home/claude/imyong_build/papers.json', 'w'), ensure_ascii=False, indent=1)
print('total MB', tot / 1e6)
