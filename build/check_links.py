# -*- coding: utf-8 -*-
"""사이트 전체 깨진 내부 링크 검사 (2026-12-27) — 배포 맨 끝에 돌며 숫자만 로그에 찍는다(실패시키지 않음).
검사 대상: 모든 .html 의 <a href>, 사이트맵(*.xml 의 <loc>·<link>), 검색·분류 JSON(*.json 안의 "/..." 주소),
구조화 데이터(JSON-LD 안의 https://honglife.co.kr/... 주소).
주소 해석은 GitHub Pages 규칙(.html 생략·폴더 index.html)을 따른다.
사용: python3 build/check_links.py _site [--json 결과.json] [--show 20]"""
import json, os, re, sys, collections
from urllib.parse import unquote

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
args = sys.argv[2:]
out_json = args[args.index('--json') + 1] if '--json' in args else None
show = int(args[args.index('--show') + 1]) if '--show' in args else 15
B = 'https://honglife.co.kr'
# 저장소에 따로 올리는 큰 파일(시뮬레이션에선 빠짐)·배포 뒤 서버가 만드는 주소는 검사에서 뺀다
SKIP_EXT = ('.pdf', '.zip', '.mp3', '.mp4', '.exe', '.hwp', '.hwpx', '.docx', '.xlsx', '.pptx', '.apk')

files = set()
for dp, dns, fs in os.walk(root):
    dns[:] = [d for d in dns if not d.startswith('.')]
    for fn in fs:
        files.add(os.path.relpath(os.path.join(dp, fn), root).replace(os.sep, '/'))
dirs = {os.path.dirname(f) for f in files}


def resolve(path):
    q = unquote(path.split('#')[0].split('?')[0]).lstrip('/')
    if q == '' or q.endswith('/'):
        return (q + 'index.html') in files
    if q in files:
        return True
    return (q + '.html') in files or (q + '/index.html') in files


def norm(h, base):
    """링크 → 사이트 안 절대경로(/...) 또는 None(바깥·특수)"""
    h = h.strip().replace('&amp;', '&')
    if not h or h[0] in '#?' or '${' in h or '{{' in h or "'+" in h or '"+' in h or '+' == h[-1:]:
        return None
    if h.startswith(B):
        h = h[len(B):] or '/'
    elif h.startswith('//') or re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', h):
        return None
    if not h.startswith('/'):
        h = os.path.normpath(os.path.join('/' + os.path.dirname(base), h.split('#')[0].split('?')[0]))
        if h == '/.':
            h = '/'
    p = h.split('#')[0].split('?')[0]
    if p.lower().endswith(SKIP_EXT):
        return None
    return p


A = re.compile(r'<a\b[^>]*?\bhref\s*=\s*["\']([^"\']*)["\']', re.I)
LD = re.compile(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', re.S | re.I)
SCRIPT = re.compile(r'<script\b(?![^>]*ld\+json)[^>]*>.*?</script>|<(textarea|template|pre|code)\b[^>]*>.*?</\1>', re.S | re.I)   # 예시 글(입력 칸·코드)은 링크가 아님
LOC = re.compile(r'<(?:loc|link)>\s*([^<\s]+)\s*</(?:loc|link)>')
JURL = re.compile(r'"((?:https://honglife\.co\.kr)?/[^"\s<>]*?\.html(?:#[^"]*)?|https://honglife\.co\.kr/[^"\s<>]*)"')

bad = collections.Counter()          # (종류, 대상 폴더) → 수
by_src = collections.Counter()       # (종류, 링크 있는 쪽 폴더, 대상 폴더)
samples = collections.defaultdict(list)
total = 0


def grp(p):
    d = os.path.dirname(p.lstrip('/'))
    return (d or '(루트)') + '/'


def hit(kind, src, p):
    global total
    total += 1
    if resolve(p):
        return
    k = (kind, grp(p))
    bad[k] += 1
    by_src[(kind, grp('/' + src), grp(p))] += 1
    if len(samples[k]) < 3:
        samples[k].append(f'{src} → {p}')


for f in sorted(files):
    fp = os.path.join(root, f)
    if f.endswith('.html'):
        s = open(fp, encoding='utf-8', errors='ignore').read()
        for m in LD.finditer(s):
            for u in JURL.findall(m.group(1)):
                p = norm(u, f)
                if p:
                    hit('구조화데이터', f, p)
        body = SCRIPT.sub('', LD.sub('', s))
        for h in A.findall(body):
            p = norm(h, f)
            if p:
                hit('a링크', f, p)
    elif f.endswith('.xml') and not f.startswith('google'):
        s = open(fp, encoding='utf-8', errors='ignore').read()
        for u in LOC.findall(s):
            if u.startswith(B):
                p = norm(u, f)
                if p:
                    hit('사이트맵/RSS', f, p)
    elif f.endswith('.json') and os.path.getsize(fp) < 30_000_000 and not f.startswith(('manifest', 'data/')):
        s = open(fp, encoding='utf-8', errors='ignore').read()
        for u in JURL.findall(s):
            p = norm(u, f)
            if p:
                hit('JSON', f, p)

nb = sum(bad.values())
print(f'check_links: 내부 링크 {total}개 검사, 깨진 링크 {nb}개' + (' — 경고(배포는 계속)' if nb else ''))
for (kind, d), n in bad.most_common(40):
    print(f'  {n:6d}  [{kind}] → {d}   예) {samples[(kind, d)][0]}')
if nb and show:
    print('  -- 링크 있는 쪽 → 없는 쪽 (상위) --')
    for (kind, s_, d), n in by_src.most_common(show):
        print(f'  {n:6d}  [{kind}] {s_} → {d}')
if out_json:
    json.dump({'total': total, 'broken': nb,
               'by_target': {f'{k}|{d}': n for (k, d), n in bad.most_common()},
               'by_src': {f'{k}|{s_}|{d}': n for (k, s_, d), n in by_src.most_common()},
               'samples': {f'{k}|{d}': v for (k, d), v in samples.items()}},
              open(out_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if nb and os.environ.get('GITHUB_ACTIONS'):
    print(f'::warning::깨진 내부 링크 {nb}개 (build/check_links.py)')
