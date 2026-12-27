# -*- coding: utf-8 -*-
"""정리용 페이지 빼기 (2026-12-25, 애드센스 재심사 준비) — 배포할 때만 뺀다(tpkg 원본은 그대로, 이 단계만 지우면 되살아남).
1) 계산기 사이트(honglifecalc.com)로 넘겨주던 옛 주소 페이지 (2026-11-09 사이트 분리 때 만든 것)
2) 글이 짧아 검색 제외(noindex)해 둔 페이지 — 배포 마지막까지 noindex 인 것만
뺀 페이지를 가리키는 내부 링크는 목록 칸(li)째 빼거나 글자만 남기고, 사이트맵·RSS 에서도 뺀다.
사용: python3 build/prune_pages.py _site"""
import json, os, re, sys

root = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, 'prune_list.json'), encoding='utf-8'))
B = 'https://honglife.co.kr'

gone = set()
for p in L['redirect_to_calc']:
    f = os.path.join(root, p)
    if os.path.isfile(f):
        s = open(f, encoding='utf-8', errors='ignore').read(3000)
        if 'url=https://honglifecalc.com' in s:
            os.remove(f); gone.add(p)
n_red = len(gone)
for p in L['thin_noindex']:
    f = os.path.join(root, p)
    if os.path.isfile(f):
        s = open(f, encoding='utf-8', errors='ignore').read()
        if re.search(r'<meta name="robots" content="noindex', s):
            os.remove(f); gone.add(p)
n_thin = len(gone) - n_red


def urls(p):
    u = '/' + p
    out = {u, B + u}
    if u.endswith('.html'):
        out |= {u[:-5], B + u[:-5]}
    if u.endswith('/index.html'):
        out |= {u[:-10], B + u[:-10]}
    return out


dead = set()
for p in gone:
    dead |= urls(p)

A = re.compile(r'<a\b[^>]*\bhref="([^"#?]*)(?:[#?][^"]*)?"[^>]*>(.*?)</a>', re.S)
LI = re.compile(r'<li\b[^>]*>(?:(?!</?li\b).)*?</li>', re.S)
fixed = links = 0
for dp, _, fs in os.walk(root):
    for fn in fs:
        if not fn.endswith(('.html', '.xml')):
            continue
        f = os.path.join(dp, fn)
        s = open(f, encoding='utf-8', errors='ignore').read()
        if fn.endswith('.xml'):
            t = re.sub(r'<url>\s*<loc>([^<]+)</loc>.*?</url>\s*', lambda m: '' if m.group(1) in dead else m.group(0), s, flags=re.S)
            t = re.sub(r'<item>.*?<link>([^<]+)</link>.*?</item>\s*', lambda m: '' if m.group(1) in dead else m.group(0), t, flags=re.S)
        else:
            if not any(d in s for d in ('href="/', 'href="' + B)):
                continue
            def li(m):
                x = m.group(0)
                hs = [h for h, _ in A.findall(x)]
                return '' if hs and all(h in dead for h in hs) else x
            t = LI.sub(li, s)
            def a(m):
                global links
                if m.group(1) in dead:
                    links += 1
                    tag, inner = m.group(0)[:m.group(0).find('>') + 1], m.group(2)
                    txt = re.sub(r'<[^>]+>', '', inner)
                    # 칩·버튼·이전/다음 이동·블록 링크는 통째로 빼고, 표 칸·본문 속 글 링크만 글자를 남긴다
                    if ' class=' in tag or re.search(r'<(div|span|b|strong|img|i|small|em|p)\b', inner) or re.search(r'[←→‹›«»]|이전|다음', txt):
                        return ''
                    return txt
                return m.group(0)
            t = A.sub(a, t)
        if t != s:
            open(f, 'w', encoding='utf-8').write(t); fixed += 1
print(f'prune: removed {n_red} calc redirects + {n_thin} thin noindex pages; fixed {fixed} files, unlinked {links} links')

# 3) 구글에 실제로 나오던 옛 계산기 주소 + 영어 옛 주소는 계산기 사이트의 같은 페이지로 바로 넘긴다 (2026-12-27).
#    내용·링크·사이트맵 없이 이동만 한다. noindex 를 붙이지 않아야 구글이 '이사'로 읽는다.
#    목록에 없는 옛 주소는 404.html 의 스크립트가 넘긴다. 이미 진짜 도구가 있는 주소는 건드리지 않는다.
MV = json.load(open(os.path.join(HERE, 'moved_to_calc.json'), encoding='utf-8'))
n_mv = 0
for p, t in MV.items():
    f = os.path.join(root, p)
    if os.path.exists(f):
        continue
    u = 'https://honglifecalc.com' + t
    os.makedirs(os.path.dirname(f) or root, exist_ok=True)
    open(f, 'w', encoding='utf-8').write(
        '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>honglifecalc.com</title><link rel="canonical" href="{u}"><meta http-equiv="refresh" content="0; url={u}">'
        f'<script>location.replace("{u}"+location.search+location.hash)</script></head>'
        f'<body><p><a href="{u}">{u}</a></p></body></html>')
    n_mv += 1
print(f'prune: moved-to-calc stubs {n_mv}')
# robots.txt 가 폴더째 막아 둔 곳(patch_site.py)에 있는 이동 주소는 하나씩 열어 준다 — 막혀 있으면 구글이 이동을 못 읽는다.
rp = os.path.join(root, 'robots.txt')
if os.path.isfile(rp):
    r = open(rp, encoding='utf-8').read()
    blocked = re.findall(r'^Disallow: (/\S+)$', r, re.M)
    al = []
    for p in sorted(MV):
        ln = 'Allow: ' + re.sub(r'index\.html$', '', '/' + p) + '$'
        if any(('/' + p).startswith(b) for b in blocked) and ln not in r:
            al.append(ln)
    if al and 'Allow: /\n' in r:
        open(rp, 'w', encoding='utf-8').write(r.replace('Allow: /\n', 'Allow: /\n' + '\n'.join(al) + '\n', 1))
    print(f'prune: robots allow {len(al)}')
