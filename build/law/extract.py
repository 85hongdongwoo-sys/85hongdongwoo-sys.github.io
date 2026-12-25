#!/usr/bin/env python3
"""법령검색 1단계 ①: 기출 페이지(overlay/ipsi/g/<slug>/<y>.html)에서 행정법·헌법 PDF를 찾아
문항 단위 텍스트로 나눈다.  출력: build/law/questions.json  (2026-12-20, 시안용 — 배포 안 함)
- PDF 실제 위치: /home/claude + 페이지의 PDF 주소 (gichul-gong ~ gichul-gong8 로컬 클론)
- 2단 편집: 단어 x 좌표로 왼쪽·오른쪽 단을 나눠 읽음 (단 걸침 단어가 많으면 1단으로 봄)
- 글자가 거의 없는 PDF = 스캔본 → 건너뛰고 기록"""
import glob, json, os, re, sys
from multiprocessing import Pool
import pdfplumber

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
Y0 = 2017
# (과목 이름 정규식, 과목 묶음(탭), 문항 범위(None=전체), 기본 법령(법령명 없이 '제n조'만 나올 때), 시험별 1부만)
RULES = [
    (r'^행정법(총론)?(\(.*\))?$', '행정법', None, None),
    (r'^헌법(\(.*\))?$', '헌법', None, '헌법'),
    (r'^형법(총론)?(\(.*\))?$', '형사법', None, '형법'),
    (r'^형사소송법(개론)?(\(.*\))?$', '형사법', None, '형사소송법'),
    (r'^형사법$', '형사법', None, None),
    (r'^민법(총칙)?(\(친족상속법 제외\))?$|^1차 2교시 \(민법\)$|^1차 2교시 민법개론$', '민사법', None, '민법'),
    (r'^민사소송법$', '민사법', None, '민사소송법'),
    (r'^민사법$', '민사법', None, None),
    (r'^1차 \(부동산학개론·민법\)$|^1차 2교시 \(회계학·민법\)$', '민사법', (41, 80), '민법'),
    (r'^1차 1교시 \(민법·경제학·부동산학\)$', '민사법', (1, 40), '민법'),
    (r'^2차 \(중개사법령·공법·공시세법\)$|^2차 1교시 \(중개사법령·부동산공법\)$|^2차 2교시 \(공시법령·부동산세법\)$', '부동산', None, None),
    (r'^1차 2교시 \(관계법규·회계학\)$', '부동산', (1, 40), None),
    (r'^소방관계법규$|^소방법령[ⅠⅡⅢⅣ]+\(.*\)$', '소방', None, None),
    (r'^노동법(개론)?$|^1차 1교시 \(노동법1·노동법2\)$', '노동법', None, None),
    (r'^상법(총칙)?$', '상법', None, '상법'),
    (r'^1차 2교시 \(회계학·상법\)$', '상법', (41, 80), '상법'),
    (r'^세법(개론)?$|^지방세법$', '세법', None, None),
    (r'^1차 1교시 \(재정학·세법학개론\)$', '세법', (41, 80), None),
    (r'^관세법(개론)?$', '세법', None, '관세법'),
    (r'^1차 1교시 \(관세법·무역영어\)$', '세법', (1, 40), '관세법'),
    (r'^1차 2교시 \(내국세법·회계학\)$', '세법', (1, 40), None),
    (r'^2차 (일반|기계)경비 \(경비업법·.*\)$', '경비업법', (1, 40), '경비업법'),
    (r'^3교시 사회복지정책과 제도$', '사회복지법제', (51, 75), None),
    (r'^교정학(개론)?(\(.*\))?$', '교정학', None, None),
    (r'^(해양)?경찰학(개론)?(\(.*\))?$', '경찰학', None, None),
    (r'^지방자치론$', '지방자치', None, '지방자치법'),
    (r'^행정학(개론)?(\(.*\))?$', '행정학', None, None),
    (r'^보건행정(학)?$', '보건행정', None, None),
]
NAMES = {}


def exam_names():
    """gen_gichul_exam.py EXAMS 의 name (국가직 9급 등)"""
    src = open(os.path.join(ROOT, 'build/newpages/gen_gichul_exam.py'), encoding='utf-8').read()
    out = {'gukga9': '국가직 9급'}
    for m in re.finditer(r"^\s*'([a-z0-9-]+)': dict\((.*)$", src, re.M):
        n = re.search(r"\bname='([^']+)'", m.group(2))
        if n:
            out[m.group(1)] = n.group(1)
    return out


def targets():
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'overlay/ipsi/g/*/20*.html'))):
        slug, y = f.split('/')[-2], int(os.path.basename(f)[:4])
        if y < Y0:
            continue
        h = open(f, encoding='utf-8').read()
        omrs = re.findall(r'href="(/ipsi/omr\.html\?[^"]+)"', h)
        for m in re.finditer(r'href="(/gichul-gong[^"]*\.pdf)" download>([^<]*?) 문제</a>', h):
            p, s = m.group(1), m.group(2)
            rule = next((x for x in RULES if re.match(x[0], s)), None)
            if not rule:
                continue
            enc = p.replace('/', '%2F')
            omr = next((o.replace('&amp;', '&') for o in omrs if 'pdf=' + enc + '&' in o), '')
            rows.append(dict(slug=slug, y=y, s=s, pdf=p, page='/ipsi/g/%s/%d.html' % (slug, y), omr=omr, g=rule[1], qr=rule[2], dl=rule[3]))
    # 경비지도사 2차: 선택과목만 다른 책 5개가 경비업법 40문항을 같이 씀 → 해마다 1권만
    seen, out = set(), []
    for r in rows:
        if r['g'] == '경비업법':
            if (r['slug'], r['y']) in seen:
                continue
            seen.add((r['slug'], r['y']))
        out.append(r)
    return out


def col_gap(words, W):
    """단 사이 여백 찾기: 33~67% 구간에서 글자가 가장 적게 걸친 세로 띠. 본문 띠의 25% 이하면 2단으로 봄"""
    N = 200
    occ = [0] * N
    for w in words:
        for i in range(max(0, int(w['x0'] / W * N)), min(N, int(w['x1'] / W * N) + 1)):
            occ[i] += 1
    body = sorted(o for o in occ if o > 0)
    if not body:
        return None
    med = body[len(body) // 2]
    lo, hi = int(N * .33), int(N * .67)
    mn = min(occ[lo:hi])
    if mn > med * 0.25:
        return None
    run = [i for i in range(lo, hi) if occ[i] == mn]
    # 가장 긴 연속 구간의 가운데
    best, cur = [], []
    for i in run:
        cur = cur + [i] if cur and i == cur[-1] + 1 else [i]
        if len(cur) > len(best):
            best = cur
    return (best[0] + best[-1] + 1) / 2 / N * W


def to_lines(col):
    col = sorted(col, key=lambda w: w['top'])
    groups, cur = [], []
    for w in col:
        if cur and w['top'] - cur[0]['top'] > 3.5:
            groups.append(cur)
            cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    return [' '.join(x['text'] for x in sorted(g, key=lambda w: w['x0'])) for g in groups]


def lines_of(page):
    W = page.width
    words = page.extract_words(keep_blank_chars=False, use_text_flow=False, x_tolerance=1.5, y_tolerance=3)
    if not words:
        return []
    mid = col_gap(words, W)
    if mid is None:
        return to_lines(words)
    return to_lines([w for w in words if w['x0'] < mid]) + to_lines([w for w in words if w['x0'] >= mid])


QN = re.compile(r'^\s*(?:【\s*문\s*(\d{1,2})\s*】|(?:문\s*)?(\d{1,2})\s*[\.．)])\s*(?![\d\.])(.*)$')
PAIR = re.compile(r'^\s*\[\s*문\s*(\d{1,2})\s*[\.．]?\s*[~∼～,]?\s*문\s*(\d{1,2})\s*[\.．]?\s*\]\s*(.*)$')
NOISE = re.compile(r'지문의 내용에 대해|책형|^\s*\d+\s*쪽\s*$|필기시험|^\s*[가-힣]\s*$')


def split_q(lines, nmax=125):
    """문항 머리(1. / 문 1. / 【문 1】)로 나누기. 단 순서가 뒤섞여도 처음 나온 번호만 새 문항으로."""
    qs, cur, shared = {}, None, {}
    for ln in lines:
        if NOISE.search(ln):
            continue
        p = PAIR.match(ln)
        if p:
            a, b = int(p.group(1)), int(p.group(2))
            if not 0 < b - a <= 4:
                p = None
        if p:
            for k in range(a, b + 1):
                shared[k] = p.group(3)
            cur = None
            continue
        m = QN.match(ln)
        n = int(m.group(1) or m.group(2)) if m else 0
        if m and 1 <= n <= nmax and n not in qs and (m.group(3).strip() == '' or re.match(r'[가-힣「｢<〈(\[“‘"\'A-Za-z甲乙丙丁]', m.group(3).strip())):
            cur = n
            qs[cur] = ([shared[n]] if n in shared else []) + [m.group(3)]
            continue
        if cur is not None:
            qs[cur].append(ln)
        elif shared:
            k = max(shared)
            shared = {x: shared[x] + '\n' + ln for x in shared} if k not in qs else shared
    return {k: '\n'.join(v).strip() for k, v in sorted(qs.items())}


def cut_subject(L, subj):
    base = re.sub(r'\(.*\)', '', subj)
    heads = [i for i, ln in enumerate(L) if re.match(r'^\s*【\s*[가-힣·ㆍ ]+\s*】\s*$', ln)]
    mine = [i for i in heads if re.sub(r'[【】\s]', '', L[i]) == base]
    if mine:
        a = mine[0]
        b = next((i for i in heads if i > a), len(L))
        return L[a + 1:b]
    return L


def score(qs):
    if not qs:
        return 0
    top = max(qs)
    hit = sum(1 for k in qs if len(qs[k]) > 20)
    return hit - 3 * sum(1 for k in range(1, top + 1) if k not in qs)


def ocr(path):
    import subprocess, tempfile
    d = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-r', '200', '-gray', '-png', path, d + '/p'], capture_output=True)
    out = []
    for f in sorted(os.listdir(d)):
        out.append(subprocess.run(['tesseract', os.path.join(d, f), '-', '-l', 'kor', '--psm', '3'], capture_output=True, text=True).stdout)
    return '\n'.join(out)


def work(r):
    import subprocess
    path = '/home/claude' + r['pdf']
    try:
        with pdfplumber.open(path) as pdf:
            pages = []
            for p in pdf.pages:  # 쪽마다 읽고 바로 캐시 비우기 (큰 자격증 책자 메모리 절약)
                pages.append(lines_of(p))
                try:
                    p.flush_cache(); p.close()
                except Exception:
                    pass
    except Exception as e:  # 그림 PDF가 너무 커서 pdfplumber 가 메모리를 넘기면 → OCR 로
        pages = []
    nchar = sum(len(''.join(p)) for p in pages)
    nmax = int((re.search(r'[?&]n=(\d+)', r['omr']) or [0, 125])[1]) if r['omr'] else 125
    if nchar < 300 * max(1, len(pages)) * 0.3:
        t = ocr(path)  # 스캔본: tesseract kor
        if len(t) < 500:
            return dict(r, scan=True, nchar=nchar)
        qs = split_q(cut_subject(t.split('\n'), r['s']), nmax)
        return dict(r, qs=qs, nchar=len(t), how='ocr')
    cands = [('cols', split_q(cut_subject([ln for p in pages for ln in p], r['s']), nmax))]
    for opt in ([], ['-layout']):
        t = subprocess.run(['pdftotext'] + opt + [path, '-'], capture_output=True, text=True).stdout
        cands.append(('pdftotext' + ''.join(opt), split_q(cut_subject(t.split('\n'), r['s']), nmax)))
    how, qs = max(cands, key=lambda c: score(c[1]))
    return dict(r, qs=qs, nchar=nchar, how=how)


CACHE = os.environ.get('LAW_CACHE', '/tmp/lawcache')


def cached(r):
    import hashlib
    k = hashlib.md5(json.dumps([r['pdf'], r['s'], r['g'], r['qr']], ensure_ascii=False).encode()).hexdigest()
    cp = os.path.join(CACHE, k + '.json')
    if os.path.exists(cp):
        return json.load(open(cp, encoding='utf-8'))
    out = work(r)
    json.dump(out, open(cp, 'w', encoding='utf-8'), ensure_ascii=False)
    return out


def one_sub(i):
    """한 PDF를 따로 띄운 프로세스에서 (메모리 터지면 그 PDF만 실패) — 메모리 2.5GB·10분 제한"""
    import subprocess, hashlib
    r = T[i]
    k = hashlib.md5(json.dumps([r['pdf'], r['s'], r['g'], r['qr']], ensure_ascii=False).encode()).hexdigest()
    cp = os.path.join(CACHE, k + '.json')
    if not os.path.exists(cp):
        try:
            subprocess.run(['bash', '-c', 'ulimit -v 4000000; exec python3 "$0" --one "$1"', os.path.abspath(__file__), str(i)], timeout=1500, capture_output=True)
        except Exception:
            pass
    if os.path.exists(cp):
        return json.load(open(cp, encoding='utf-8'))
    return dict(r, err='failed (memory/time)')


if __name__ == '__main__':
    import collections
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(CACHE, exist_ok=True)
    NAMES.update(exam_names())
    T = targets()
    if len(sys.argv) > 2 and sys.argv[1] == '--one':
        cached(T[int(sys.argv[2])])
        sys.exit(0)
    print('targets', len(T), collections.Counter(r['g'] for r in T), flush=True)
    with ThreadPoolExecutor(6) as P:
        res = list(P.map(one_sub, range(len(T))))
    res.sort(key=lambda r: (r['slug'], r['y'], r['s']))
    for r in res:
        r['ename'] = NAMES.get(r['slug'], r['slug'])
    json.dump(res, open(os.path.join(ROOT, 'build/law/questions.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    ok = [r for r in res if 'qs' in r]
    print('PDF', len(res), 'text', len(ok), 'ocr', sum(1 for r in res if r.get('how') == 'ocr'), 'scan', sum(1 for r in res if r.get('scan')), 'err', sum(1 for r in res if 'err' in r))
    print('문항', sum(len(r['qs']) for r in ok))
    print(collections.Counter(r['g'] for r in ok))
    print('errs', [(r['slug'], r['y'], r['s']) for r in res if 'err' in r][:40])
