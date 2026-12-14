# -*- coding: utf-8 -*-
"""첫 화면 줄이기 (2026-12-15, 애드센스 재신청 준비)
첫 화면 카테고리 블록마다 '분류 카드 + 대표 도구 3칸 + 전체 보기'만 남기고 나머지 목록은 분류 페이지로 보낸다.
검색(상단 검색창)은 별도 데이터로 돌아가서 영향 없음.
사용: python3 build/patch_home_slim.py _site"""
import os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
KEEP = 3  # 분류 카드 다음에 남길 칸 수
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


out, pos, cats = [], 0, 0
for m in re.finditer(r'<h2 class="sec-h[^"]*" id="c-([a-z]+)">', s):
    cat = m.group(1)
    k = s.find('<div class="hl-cw">', m.end())
    if k < 0 or k - m.end() > 600:
        continue
    ke = close_of(s, k, 'div')
    blk = s[k:ke]
    u = blk.find('<ul')
    if u < 0:
        continue
    ue = close_of(blk, u, 'ul')
    ul = blk[u:ue]
    head = ul[:ul.find('>') + 1]
    lis, p = [], len(head)
    while True:
        a = ul.find('<li', p)
        if a < 0 or a >= len(ul) - 5:
            break
        b = close_of(ul, a, 'li')
        if b < 0:
            break
        lis.append(ul[a:b]); p = b
    if len(lis) <= KEEP + 2:
        continue
    total = re.search(r'<em>도구 (\d+)가지</em>', lis[0])
    n = total.group(1) if total else str(len(lis) - 1)
    more = (f'<li class="hl-more"><a href="/{cat}/"><b>전체 {n}개 보기</b>'
            f'<span>이 분류의 도구를 한곳에서 모두 볼 수 있어요</span><span class="go" aria-hidden="true">›</span></a></li>')
    new_ul = head + ''.join(lis[:KEEP + 1]) + more + '</ul>'
    new_blk = '<div class="hl-cw" data-slim="1">' + new_ul + '</div>'
    out.append(s[pos:k]); out.append(new_blk); pos = ke; cats += 1
out.append(s[pos:])
s = ''.join(out)
CSS = ('<style id="hl-slim-css">.hl-more a{display:flex;flex-direction:column;justify-content:center;gap:4px;height:100%;'
       'min-height:96px;padding:16px;border:1.5px dashed #9db4e8;border-radius:16px;background:#f5f8ff;color:#14286A;text-decoration:none}'
       '.hl-more b{font-size:1rem}.hl-more span{font-size:.85rem;color:#4b5b7a;word-break:keep-all}.hl-more .go{align-self:flex-end;font-size:1.2rem}</style>')
s = s.replace('</head>', CSS + '</head>', 1)
open(fp, 'w', encoding='utf-8').write(s)
print('home slim categories:', cats)
