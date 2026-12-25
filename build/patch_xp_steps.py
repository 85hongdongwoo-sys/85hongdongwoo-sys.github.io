# -*- coding: utf-8 -*-
"""설명칸 '사용 방법' 단계 그림 정리 (2026-12-25)
- 그림은 overlay/assets/explain/ 의 새 그림(보라 점선 칸·칸 안쪽 번호)으로 바뀐다.
- 새 그림 크기에 맞춰 <img> width/height, 크게 보이도록 sizes 를 고친다.
- 그림 위·글 아래로 바꾼 explain.css 를 새 버전 값으로 불러오게 한다.
사용: python3 build/patch_xp_steps.py _site"""
import hashlib, json, os, re, sys

root = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
DIMS = json.load(open(os.path.join(HERE, 'xp_dims.json'), encoding='utf-8'))   # "cat/slug/n" -> {w, h}
css = os.path.join(root, 'assets', 'css', 'explain.css')
CV = hashlib.md5(open(css, 'rb').read()).hexdigest()[:8]

IMG = re.compile(r'<img src="/assets/explain/([a-z0-9-]+)/([a-z0-9-]+)-(\d+)-(\d+)\.webp"([^>]*)>')
SIZES = 'sizes="(max-width: 760px) calc(100vw - 66px), 560px"'


def fix(m):
    cat, slug, n, w, rest = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
    d = DIMS.get(f'{cat}/{slug}/{n}')
    if d:
        rest = re.sub(r'\swidth="\d+"', f' width="{d["w"]}"', rest)
        rest = re.sub(r'\sheight="\d+"', f' height="{d["h"]}"', rest)
    rest = re.sub(r'sizes="[^"]*"', SIZES, rest)
    return f'<img src="/assets/explain/{cat}/{slug}-{n}-{w}.webp"{rest}>'


pages = changed = 0
for dp, _, fs in os.walk(root):
    for f in fs:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf-8').read()
        if 'xp-shot' not in s and '/assets/css/explain.css' not in s:
            continue
        pages += 1
        t = IMG.sub(fix, s)
        t = re.sub(r'/assets/css/explain\.css\?v=[0-9a-f]+', '/assets/css/explain.css?v=' + CV, t)
        if t != s:
            open(p, 'w', encoding='utf-8').write(t)
            changed += 1
print(f'xp steps: {pages} pages, {changed} changed, css v={CV}')
