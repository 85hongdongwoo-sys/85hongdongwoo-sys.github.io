#!/usr/bin/env python3
"""도구 사이트의 '홍라이프 계산기로 이동했어요' 옛 주소를 도구 사이트 안으로 돌리기 (2027-01-03, 사용자 결정: 도구 사이트는 계산기 사이트와 연결하지 않음)
- 같은 도구가 도구 사이트에 있으면 그 페이지로, 없으면 같은 나라 폴더 첫 페이지나 홈으로 보낸다.
- 옛 주소는 noindex + canonical(새 주소)로 바꿔 검색에서는 새 주소가 잡히게 한다.
사용: python3 build/retarget_calc_stubs.py _site   (cut_calc_links.py 보다 먼저)"""
import os, re, sys, html
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
MAP = {
 'mbti-test.html': '/fun/mbti-test.html', 'mbti.html': '/fun/mbti-test.html',
 'salary-net.html': '/life/salary-net.html', 'percent.html': '/life/percent.html',
 'calc.html': '/life/calculator.html', 'sci-calc.html': '/life/calculator.html',
 'fortune-2027.html': '/saju/newyear-2027.html', 'saju.html': '/saju/today.html',
 'couple-dday.html': '/calendar/dday.html', 'date.html': '/calendar/dday.html',
 'char-count.html': '/text/char-count.html', 'pyeong.html': '/life/pyeong.html',
 'yen.html': '/life/exchange-rate.html', 'leave.html': '/life/annual-leave-calc.html',
 'guide/annual-leave.html': '/life/annual-leave-calc.html', 'age-table.html': '/calendar/age.html',
 'games/omok.html': '/life/omok.html', 'games/sudoku.html': '/life/sudoku.html',
 'sev.html': '/sheet/severance.html', 'guide/severance-pay.html': '/sheet/severance.html',
 'guide/salary-net-how.html': '/life/salary-net.html', 'tax/vat.html': '/excel/howto/vat-from-total.html',
}
PREFIX = [('salary/', '/life/salary-net.html'), ('saju/', '/saju/today.html'), ('games/', '/'), ('yearend/', '/life/salary-net.html')]
def exists(p):
    f = os.path.join(root, p.lstrip('/').split('?')[0])
    return os.path.isfile(f) or os.path.isfile(os.path.join(f, 'index.html'))
def target(rel):
    if rel in MAP and exists(MAP[rel]): return MAP[rel]
    m = re.match(r'salary/(\d{4,5})\.html$', rel)
    if m and exists('/life/salary-net.html'): return '/life/salary-net.html?a=' + m.group(1)
    for pre, t in PREFIX:
        if rel.startswith(pre) and exists(t): return t
    top = rel.split('/')[0]
    if '/' in rel and os.path.isfile(os.path.join(root, top, 'index.html')):
        h = open(os.path.join(root, top, 'index.html'), encoding='utf-8', errors='ignore').read(3000)
        if 'honglifecalc.com' not in h: return '/' + top + '/'
    return '/'
n = 0
for dp, dn, fs in os.walk(root):
    if os.sep + 'assets' in dp + os.sep: continue
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf-8', errors='ignore').read()
        if len(s) > 4000 or 'http-equiv="refresh"' not in s or 'honglifecalc.com' not in s: continue
        rel = os.path.relpath(p, root).replace(os.sep, '/')
        t = target(rel); u = 'https://honglife.co.kr' + t
        lang = 'ko' if rel.split('/')[0] not in set('ar au br ca de es fr id in it jp ja mx ph th tr uk us vi en pl pt nl ru zh hi'.split()) else 'en'
        msg = '홍라이프 도구로 이동해요' if lang == 'ko' else 'Moving to Honglife Tools'
        out = (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow">'
               f'<link rel="canonical" href="{html.escape(u)}"><meta http-equiv="refresh" content="0;url={html.escape(t)}">'
               f'<title>{msg}</title></head><body><p><a href="{html.escape(t)}">{msg}</a></p>'
               f'<script>location.replace({t!r})</script></body></html>')
        open(p, 'w', encoding='utf-8').write(out); n += 1
print('retargeted', n)
