"""교원임용 1차 기출 — KICE 원본(/tmp/imy/raw + /tmp/imy/art) → 저장소 PDF + 정답표 파싱 (2026-12-20)
출력: /home/claude/gichul-gong/<slug>/<y>/<md5(라벨)[:8]>.pdf, /home/claude/imyong_build/papers.json"""
import json, os, re, subprocess, hashlib, shutil
RAW = '/tmp/imy/raw'; ART = '/tmp/imy/art'
REPO = '/home/claude/gichul-gong'
HID = lambda s: hashlib.md5(s.encode()).hexdigest()[:8]
SUB = [('교육학', 'imyong-edu'), ('국어', 'imyong-kor'), ('영어', 'imyong-eng'), ('수학', 'imyong-math'), ('미술', 'imyong-art')]
man = json.load(open(RAW + '/manifest.json'))
FN = {}
P = {}  # (slug, y, label) -> dict(src=[...], ans=None, kind)

def add(slug, y, label, src, front=False):
    k = (slug, y, label)
    d = P.setdefault(k, dict(src=[], ans=[], script=[]))
    d['src'].append(src)

def ab(fn):
    f = fn.replace(' ', '')
    if re.search(r'전공A|_A\.|미술A|영어A|국어A|수학A|jung1[45]_2|14_2a|_2a|-2교시', f): return 'A'
    if re.search(r'전공B|_B\.|미술B|영어B|국어B|수학B|jung1[45]_3|14_3b|_3b|-3교시', f): return 'B'
    return None

for m in man:
    if m.get('skip') == 'audio' or m.get('err'):
        continue
    y = int(m['y']); ti = m['ti']; fn = m['fn']
    sub = next((s for k, s in SUB if k in ti), None)
    if not sub:
        continue
    src = (RAW + '/' + m['name']) if m.get('name') else None
    if src and src.endswith('.zip') and '미술' not in ti:
        continue  # 영어 듣기 음성
    if m.get('skip') == 'big':
        src = 'ART:%d' % m['i']
    if src and src.endswith('.zip') and sub == 'imyong-art':
        src = 'ZIP:' + src
    FN[src] = fn
    is_ans = m['ty'] == '정답' or '정답' in fn
    if is_ans and sub != 'imyong-edu' and y <= 2008:
        continue  # 특수교육학 등
    if sub == 'imyong-edu':
        if y >= 2014:
            lab = '교육학 논술'
            if m['i'] in (124, 112): lab = '교육학 논술(추가 시험)'
        else:
            lab = '교육학'
        if is_ans:
            if m['i'] in (204, 206): continue  # 2008 확정 정답표(그림, 가정답과 같음) · 2007 같은 파일 중복
            P.setdefault((sub, y, lab), dict(src=[], ans=[], script=[]))['ans'].append(src)
        else:
            add(sub, y, lab, src)
        continue
    if y >= 2014:
        if '대본' in fn:
            P.setdefault((sub, y, '전공A'), dict(src=[], ans=[], script=[]))['script'].append(src); continue
        x = ab(fn)
        if not x and src and src.startswith('ART:'):
            x = ab(fn)
        if not x:
            print('?? A/B', m['i'], y, fn); continue
        add(sub, y, '전공' + x, src, front=False)
    elif y >= 2009:
        lab = '전공(객관식)'
        if is_ans:
            P.setdefault((sub, y, lab), dict(src=[], ans=[], script=[]))['ans'].append(src)
        elif '대본' in fn:
            P.setdefault((sub, y, lab), dict(src=[], ans=[], script=[]))['script'].append(src)
        else:
            add(sub, y, lab, src)
    else:
        lab = '전공(서답형)'
        if sub == 'imyong-eng':
            lab = '전공(서울·인천)' if re.search(r'서울', ti + fn) else '전공(전국)'
        add(sub, y, lab, src)

def tok_parse(path):
    t = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True).stdout
    pts = '배 점' in t or '배점' in t
    C = {'①': '1', '②': '2', '③': '3', '④': '4', '⑤': '5'}
    ans, pt = {}, {}
    for ln in t.split('\n'):
        tk = re.findall(r'[①②③④⑤](?:\s*,\s*[①②③④⑤])*|없음|모두|전항|\d+(?:\.\d+)?', ln)
        if not tk: continue
        step = 3 if pts else 2
        if len(tk) % step: continue
        for j in range(0, len(tk), step):
            q = tk[j]
            if not q.isdigit() or int(q) > 100: break
            a = tk[j + 1]
            a = ''.join(C.get(c, c) for c in a if c in C) if any(c in C for c in a) else a
            if a in ('없음', '모두', '전항') or len(a) > 1: a = '0'  # 복수 정답 → 모두 정답
            ans[int(q)] = a
            if pts: pt[int(q)] = tk[j + 2]
    n = max(ans) if ans else 0
    if not n or sorted(ans) != list(range(1, n + 1)):
        return None, None
    return ''.join(ans[i] for i in range(1, n + 1)), (','.join(pt[i] for i in range(1, n + 1)) if pts else None)

out = []
for (slug, y, lab), d in sorted(P.items()):
    key = pts = None
    for a in d['ans']:
        key, pts = tok_parse(a)
        if key: break
    d['src'].sort(key=lambda x: '도판' in FN.get(x, ''))
    out.append(dict(slug=slug, y=y, label=lab, src=d['src'], ans=d['ans'], key=key, pts=pts, script=d['script']))
json.dump(out, open('/home/claude/imyong_build/papers_raw.json', 'w'), ensure_ascii=False, indent=1)
for o in out:
    print(o['slug'], o['y'], o['label'], len(o['src']), [os.path.basename(s) for s in o['src']], 'key' if o['key'] else ('NOKEY' if o['ans'] else ''), len(o['key'] or ''), 'pts' if o['pts'] else '')
