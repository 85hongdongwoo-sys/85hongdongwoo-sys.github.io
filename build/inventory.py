# -*- coding: utf-8 -*-
"""배포본 페이지 재고 조사 (2026-12-29) — 배포 맨 끝에 돌고, 결과는 작업 로그에만 찍는다(사이트 파일은 안 바꾼다).
애드센스 정리·설명글 보강 대상을 고르려고 쓴다.
로그 줄: 'INV\t종류\t글자수\t사이트맵\t경로'  (종류: index=검색 대상, noindex, stub=넘김)
사용: python3 build/inventory.py _site"""
import collections, html, os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
LANG = {'ar', 'au', 'br', 'ca', 'de', 'en', 'es', 'fr', 'hi', 'id', 'in', 'it', 'jp', 'ja', 'mx', 'nl', 'ph', 'pl', 'pt',
        'ru', 'sg', 'th', 'tr', 'uk', 'us', 'vi', 'zh', 'tw', 'my', 'gb'}
sm = ''
try:
    sm = open(os.path.join(root, 'sitemap.xml'), encoding='utf-8').read()
except OSError:
    pass
inmap = set(re.findall(r'<loc>https://honglife\.co\.kr(/[^<]*)</loc>', sm))
NOI = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', re.I)
REF = re.compile(r'http-equiv=["\']?refresh', re.I)
rows = []
for dp, ds, fs in os.walk(root):
    rel_dir = os.path.relpath(dp, root).replace(os.sep, '/')
    top = rel_dir.split('/')[0]
    if rel_dir != '.' and (top in LANG or top in ('assets', 'data') or top.startswith('.')):
        ds[:] = []
        continue
    for fn in fs:
        if not fn.endswith('.html') or fn == '404.html':
            continue
        rel = (rel_dir + '/' + fn if rel_dir != '.' else fn)
        s = open(os.path.join(dp, fn), encoding='utf-8', errors='ignore').read()
        head = s.split('</head>')[0]
        kind = 'stub' if REF.search(head) else ('noindex' if NOI.search(head) else 'index')
        b = re.sub(r'<script.*?</script>|<style.*?</style>|<nav\b.*?</nav>|<footer\b.*?</footer>|<header\b.*?</header>', '', s, flags=re.S)
        m = re.search(r'<main\b.*?</main>', b, re.S)
        n = len(re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(0) if m else b))))
        u = '/' + rel
        u2 = u[:-10] if u.endswith('index.html') else u
        rows.append((kind, n, 'Y' if (u in inmap or u2 in inmap or u[:-5] in inmap) else 'N', rel))
c = collections.Counter(r[0] for r in rows)
idx = [r for r in rows if r[0] == 'index']
band = collections.Counter('<1500' if r[1] < 1500 else '<3000' if r[1] < 3000 else '<6000' if r[1] < 6000 else '<8000' if r[1] < 8000 else '8000+' for r in idx)
print('inventory: ko pages %d | %s | index pages by text length %s | sitemap urls %d' % (len(rows), dict(c), dict(band), len(inmap)))
fold = collections.Counter(os.path.dirname(r[3]) or '/' for r in idx)
print('inventory: index pages per folder', ' '.join('%s=%d' % kv for kv in fold.most_common(60)))
for r in sorted(rows, key=lambda r: (r[0], r[1])):
    print('INV\t%s\t%d\t%s\t%s' % r)
