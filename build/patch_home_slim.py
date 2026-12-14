# -*- coding: utf-8 -*-
"""첫 화면 줄이기 (2026-12-15, 애드센스 재신청 준비)
첫 화면의 분류별 긴 도구 목록을 '분류 카드 모음' 한 칸으로 바꾸고, 도구 목록은 각 분류 페이지에서 보게 한다.
검색(상단 검색창)은 별도 데이터로 돌아가서 영향 없음.
사용: python3 build/patch_home_slim.py _site"""
import os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
fp = os.path.join(root, 'index.html')
s = open(fp, encoding='utf-8').read()
if 'data-slim="1"' in s:
    print('home already slim'); sys.exit(0)


def close_of(s, i, tag):
    """s[i]가 <tag 로 시작할 때 짝이 맞는 </tag> 끝 위치"""
    depth, j = 0, i
    op, cl = re.compile(r'<' + tag + r'[\s>]'), '</' + tag + '>'
    while True:
        a = op.search(s, j)
        b = s.find(cl, j)
        if b < 0:
            return -1
        if a and a.start() < b:
            depth += 1; j = a.end()
        else:
            depth -= 1; j = b + len(cl)
            if depth == 0:
                return j


blocks, cards = [], []
for m in re.finditer(r'<h2 class="sec-h[^"]*" id="c-([a-z]+)">', s):
    cat = m.group(1)
    he = s.find('</h2>', m.end())
    k = s.find('<ul', he)
    if he < 0 or k < 0 or k - he > 40:
        continue
    ke = close_of(s, k, 'ul')
    ul = s[k:ke]
    a = ul.find('<li')
    b = close_of(ul, a, 'li') if a >= 0 else -1
    ft = ul[a:b] if b > 0 else ''
    if 'class="ft' not in ft[:30]:
        continue
    ft = ft.replace('<li class="ft', f'<li id="c-{cat}" class="ft', 1)
    cards.append(ft)
    blocks.append((m.start(), ke))
cats = len(blocks)
if blocks:
    grid = ('<h2 class="sec-h" id="cats">분류별로 찾기 <small class="tg">분류를 누르면 그 안의 도구를 모두 볼 수 있어요.</small></h2>'
            '<ul class="tlist hl-cards" data-slim="1">' + ''.join(cards) + '</ul>')
    out, pos = [], 0
    for i, (st, en) in enumerate(blocks):
        out.append(s[pos:st])
        if i == 0:
            out.append(grid)
        pos = en
    out.append(s[pos:])
    s = ''.join(out)
CSS = ('<style id="hl-slim-css">'
       'ul[data-slim]{display:grid!important;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;overflow:visible!important;scroll-snap-type:none!important;align-items:stretch}'
       'ul[data-slim]>li{width:auto!important;min-width:0!important;flex:none!important}'
       'ul[data-slim]>li,ul[data-slim]>li>a{height:100%!important;min-height:96px!important;aspect-ratio:auto!important}'
       'ul[data-slim]>li>a{padding:14px 14px 16px!important;overflow:hidden}'
       'ul[data-slim] .go,ul[data-slim] .fi{display:none!important}'
       'ul[data-slim] .fh b{font-size:1.1rem!important;line-height:1.3!important;word-break:keep-all}'
       '.hl-cw:has(>ul[data-slim])>.hl-ar{display:none!important}'
       '.hl-more a{display:flex;flex-direction:column;justify-content:center;gap:4px;height:100%;'
       'min-height:96px;padding:16px;border:1.5px dashed #9db4e8;border-radius:16px;background:#f5f8ff;color:#14286A;text-decoration:none}'
       '.hl-more b{font-size:1rem}.hl-more span{font-size:.85rem;color:#4b5b7a;word-break:keep-all}.hl-more .go{align-self:flex-end;font-size:1.2rem}</style>')
s = s.replace('</head>', CSS + '</head>', 1)
open(fp, 'w', encoding='utf-8').write(s)
print('home slim categories:', cats)
