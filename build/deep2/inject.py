# -*- coding: utf-8 -*-
"""도구 페이지 본문 보강 (2026-12-15~, 애드센스 재신청 준비)
build/deep2/p/<경로>.html 조각을 같은 경로의 도구 페이지에 넣는다.
조각 첫 줄 주석: <!-- date: 2026-12-15 --> 를 '최근 수정' 날짜와 사이트맵 lastmod 로 쓴다.
사용: python3 build/deep2/inject.py _site"""
import os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p')
CSS = ('<style id="hl-deep2-css">.hl-deep2{line-height:1.85}.hl-deep2 h2{margin:6px 0 10px}.hl-deep2 h3{margin:22px 0 8px;font-size:1.05rem}'
       '.hl-deep2 p,.hl-deep2 li{word-break:keep-all;overflow-wrap:anywhere}.hl-deep2 ul,.hl-deep2 ol{padding-left:1.25em}'
       '.hl-deep2 .ex{background:#f5f8ff;border:1px solid #dbe4ff;border-radius:14px;padding:12px 14px;margin:10px 0}'
       '.hl-deep2 .ex b{color:#14286A}.hl-deep2 .src{font-size:.92rem;color:#4b5b7a}.hl-deep2 .tbl-wrap{overflow-x:auto}'
       '.hl-deep2 table{border-collapse:collapse;width:100%;font-size:.95rem}.hl-deep2 td,.hl-deep2 th{word-break:keep-all;overflow-wrap:anywhere}@media(max-width:520px){.hl-deep2 table{font-size:.84rem}.hl-deep2 th,.hl-deep2 td{padding:6px 5px}}.hl-deep2 th,.hl-deep2 td{border:1px solid #e3e8f2;padding:7px 9px;text-align:left;vertical-align:top}'
       '.hl-deep2 th{background:#f3f6fc}</style>')
n, lm = 0, {}
for dp, dn, fns in os.walk(base):
    for f in fns:
        if not f.endswith('.html'):
            continue
        frag_p = os.path.join(dp, f)
        rel = os.path.relpath(frag_p, base)
        page = os.path.join(root, rel)
        if not os.path.exists(page):
            print('no page', rel); continue
        frag = open(frag_p, encoding='utf-8').read()
        m = re.search(r'<!--\s*date:\s*(\d{4})-(\d{2})-(\d{2})\s*-->', frag)
        y, mo, d = m.groups() if m else ('2026', '12', '15')
        frag = re.sub(r'<!--\s*date:[^>]*-->\s*', '', frag)
        s = open(page, encoding='utf-8').read()
        if 'id="hl-deep2"' in s:
            continue
        block = f'<section class="card guide hl-deep2" id="hl-deep2">{frag}</section>'
        k = s.find('<footer class="card hl-by"')
        if k < 0:
            k = s.find('</main>')
        if k < 0:
            print('no spot', rel); continue
        s = s[:k] + block + s[k:]
        s = re.sub(r'(<b>최근 수정</b> )\d{4}년 \d{1,2}월 \d{1,2}일', lambda x: f'{x.group(1)}{y}년 {int(mo)}월 {int(d)}일', s, count=1)
        if 'id="hl-deep2-css"' not in s:
            s = s.replace('</head>', CSS + '</head>', 1)
        open(page, 'w', encoding='utf-8').write(s); n += 1
        lm['https://honglife.co.kr/' + rel.replace(os.sep, '/')] = f'{y}-{mo}-{d}'
sp = os.path.join(root, 'sitemap.xml')
if lm and os.path.exists(sp):
    sm = open(sp, encoding='utf-8').read()
    for u, dt in lm.items():
        sm = re.sub(rf'(<loc>{re.escape(u)}</loc>\s*<lastmod>)[^<]*', r'\g<1>' + dt, sm)
    open(sp, 'w', encoding='utf-8').write(sm)
print('deep2 pages:', n)
