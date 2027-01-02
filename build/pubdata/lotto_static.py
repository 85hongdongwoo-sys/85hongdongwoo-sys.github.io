#!/usr/bin/env python3
"""로또 당첨번호 화면(/life/lotto-stats.html)에 최신 회차를 HTML로 미리 넣기 — 검색 로봇이 자바스크립트 없이도 번호를 읽게.
fetch.py 가 만든 <site>/data/pub/rank/lotto.json 을 읽어 제목·첫 카드·등수별 표·최근 회차 표를 채운다. 사용: python3 build/pubdata/lotto_static.py _site"""
import json, os, re, sys, html

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
P = os.path.join(root, 'life', 'lotto-stats.html')
J = os.path.join(root, 'data', 'pub', 'rank', 'lotto.json')
if not (os.path.exists(P) and os.path.exists(J)):
    print('lotto static: skip'); sys.exit(0)
D = json.load(open(J, encoding='utf-8'))
dr = D.get('draws') or []
if not dr:
    print('lotto static: no draws'); sys.exit(0)
d = dr[-1]
import datetime as _dt
_est = 1 + (_dt.date.today() - _dt.date(2002, 12, 7)).days // 7
if d[0] < _est - 1:
    print('lotto static: data not complete', d[0], _est); sys.exit(0)
E = html.escape


def cls(n):
    return 'c1' if n <= 10 else 'c2' if n <= 20 else 'c3' if n <= 30 else 'c4' if n <= 40 else 'c5'


def ball(n, s=False):
    return '<span class="lt-ball %s%s">%d</span>' % (cls(n), ' s' if s else '', n)


def won(n):
    n = int(n or 0)
    if not n: return '-'
    e, m = divmod(n // 10000, 10000)
    return ((f'{e}억 ' if e else '') + (f'{m:,}만 ' if m else '')).strip() + ' 원'


s = open(P, encoding='utf-8').read()
hero = ('<div id="ltHero"><small>제%d회 · %s 추첨</small><h3>이번 주 당첨번호</h3><div class="lt-row">%s<span class="lt-plus">+</span>%s</div>'
        '<div class="lt-meta">1등 %s명 · 1인당 %s</div></div>') % (d[0], E(d[1]), ''.join(ball(n) for n in d[2]), ball(d[3]), d[5], E(d[4]))
s = re.sub(r'<div id="ltHero">.*?</h3></div>', lambda m: hero, s, count=1, flags=re.S)
x = d[6] if len(d) > 6 else None
if x:
    rows = [(1, '6개 일치', won(d[9]) if len(d) > 9 else d[4], d[5]), (2, '5개+보너스', won(x[0]), x[1]), (3, '5개 일치', won(x[2]), x[3]), (4, '4개 일치', '5만 원', x[4]), (5, '3개 일치', '5천 원', x[5])]
    tb = ('<table><thead><tr><th>등수</th><th>조건</th><th>1게임 당첨금</th><th>당첨 게임</th></tr></thead><tbody>'
          + ''.join('<tr><td>%d등</td><td style="text-align:left">%s</td><td>%s</td><td>%s</td></tr>' % (r[0], r[1], E(str(r[2])), f'{int(r[3]):,}') for r in rows)
          + '</tbody></table><p>제%d회 총판매액 %s.</p>' % (d[0], won(d[8]) if len(d) > 8 and d[8] else '-'))
    s = s.replace('<div class="lt-prize" id="ltPrize"></div>', '<div class="lt-prize" id="ltPrize">' + tb + '</div>', 1)
hist = ''.join('<tr><td>%d회</td><td>%s</td><td><div class="lt-row">%s<span style="color:#596081">+</span>%s</div></td><td>%s명 · %s</td></tr>'
               % (r[0], E(r[1]), ''.join(ball(n, True) for n in r[2]), ball(r[3], True), r[5], E(r[4])) for r in reversed(dr[-20:]))
s = s.replace('<tbody id="ltHist"></tbody>', '<tbody id="ltHist">' + hist + '</tbody>', 1)
t = '로또 당첨번호 조회 — 제%d회 당첨번호·1등 당첨지역·번호 통계' % d[0]
s = re.sub(r'<title>[^<]*</title>', '<title>%s | 홍라이프 도구</title>' % t, s, count=1)
s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + t, s, count=1)
open(P, 'w', encoding='utf-8').write(s)
print('lotto static ok', d[0])
