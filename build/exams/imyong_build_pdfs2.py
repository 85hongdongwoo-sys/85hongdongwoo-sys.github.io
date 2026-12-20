"""papers2_raw.json → 저장소 PDF (과목 하나는 한 저장소에, 950MB 이하로 채워 넣기) + 정답표 파싱 → build/exams/data/imyong_papers2.json (2026-12-20)"""
import json, os, subprocess, zipfile, hashlib, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HID = lambda s: hashlib.md5(s.encode()).hexdigest()[:8]
TMP = '/tmp/imy/tmpz2'; os.makedirs(TMP, exist_ok=True)
REPOS = ['gichul-gong3', 'gichul-gong4', 'gichul-gong6', 'gichul-gong5', 'gichul-gong2']
LIMIT = 940e6
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'imyong_organize.py')).read()
ns = {}
exec(src.split('out = []')[0].split("man = json.load")[0] + '\n' + 'def tok_parse' + src.split('def tok_parse')[1].split('out = []')[0], ns)
tok_parse = ns['tok_parse']
papers = json.load(open('/home/claude/imyong_build/papers2_raw.json'))

def du(r):
    return int(subprocess.run(['du', '-sb', '--exclude=.git', '/home/claude/' + r], capture_output=True, text=True).stdout.split()[0])

def zip_parts(z):
    out = []
    with zipfile.ZipFile(z) as f:
        for i, n in enumerate(f.infolist()):
            if not n.filename.lower().endswith('.pdf'): continue
            raw = n.filename.encode('cp437', 'replace') if not (n.flag_bits & 0x800) else n.filename.encode()
            try: nm = raw.decode('cp949')
            except Exception: nm = n.filename
            plate = ('도판' in nm) or ('A3' in nm) or ('Uceec' in nm)
            p = '%s/%s_%d_%s.pdf' % (TMP, os.path.basename(z)[:-4], i, 'plate' if plate else 'prob')
            with f.open(n) as s, open(p, 'wb') as o: shutil.copyfileobj(s, o)
            if os.path.getsize(p) > 2_000_000:
                subprocess.run(['/home/claude/85hongdongwoo-sys.github.io/build/exams/imyong_cmp1.sh', p])
            out.append(p)
    return sorted(out, key=lambda x: x.endswith('plate.pdf'))

def make(srcs, dst):
    parts = []
    for s in srcs:
        parts += zip_parts(s) if s.endswith('.zip') else [s]
    parts = [p for p in parts if p.endswith('.pdf')]
    if not parts: return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if len(parts) == 1: shutil.copy(parts[0], dst)
    else:
        r = subprocess.run(['qpdf', '--empty', '--pages'] + parts + ['--', dst], capture_output=True)
        if r.returncode not in (0, 3): shutil.copy(parts[0], dst)
    return True

# 과목별 크기 → 저장소 배정 (큰 과목부터)
size = {}
for p in papers:
    size[p['slug']] = size.get(p['slug'], 0) + sum(os.path.getsize(x) for x in p['src'] + p['script'])
free = {r: LIMIT - du(r) for r in REPOS}
where = {}
for r in REPOS:  # 이미 올라간 과목은 그 저장소에 고정
    for s in size:
        if os.path.isdir('/home/claude/%s/%s' % (r, s)):
            where[s] = r
for s in sorted(size, key=lambda s: -size[s]):
    if s in where: continue
    r = max(free, key=free.get)
    if free[r] < size[s] * 1.05: print('!! 자리 부족', s, size[s] / 1e6); continue
    where[s] = r; free[r] -= size[s] * 1.05
out = []
for p in papers:
    r = where.get(p['slug'])
    if not r: continue
    key = pts = None
    for a in p['ans']:
        if a.endswith('.pdf'):
            key, pts = tok_parse(a)
            if key: break
    rel = '%s/%d/%s.pdf' % (p['slug'], p['y'], HID(p['label']))
    dst = '/home/claude/%s/%s' % (r, rel)
    if not os.path.exists(dst) and not make(p['src'], dst):
        continue
    q = dict(slug=p['slug'], name=p['name'], y=p['y'], label=p['label'], pdf='/%s/%s' % (r, rel), key=key, pts=pts, size=os.path.getsize(dst))
    try:
        q['pages'] = int(subprocess.run(['pdfinfo', dst], capture_output=True, text=True).stdout.split('Pages:')[1].split()[0])
    except Exception:
        q['pages'] = None
    q['txt'] = ['/tmp/imy/txt2/' + os.path.basename(x)[:-4] + '.txt' for x in p['src'] if x.endswith('.pdf')]
    if p['script']:
        sl = p['label'] + ' 듣기 대본'; rel2 = '%s/%d/%s.pdf' % (p['slug'], p['y'], HID(sl))
        if make(p['script'], '/home/claude/%s/%s' % (r, rel2)): q['script_pdf'] = '/%s/%s' % (r, rel2)
    out.append(q)
json.dump(out, open('/home/claude/85hongdongwoo-sys.github.io/build/exams/data/imyong_papers2.json', 'w'), ensure_ascii=False, indent=0)
print('papers', len(out), 'keys', sum(1 for q in out if q['key']))
for r in REPOS: print(r, du(r) / 1e6)
