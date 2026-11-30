"""생활·행정·자동차·이미지·병원 도구 카드 썸네일을 도구별 화면 그림(overlay/assets/art/hl/lt/*.webp)으로 바꿔요. (2026-11-30)
카드 안 첫 cs-*.svg 썸네일만 바꾸고, 그림이 없는 도구는 그대로 둬요."""
import os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
art = os.path.join(root, 'assets/art/hl/lt')
have = {f[:-5] for f in os.listdir(art) if f.endswith('.webp')} if os.path.isdir(art) else set()
rx = re.compile(r'(<a\b[^>]*\bhref="(?:https://honglife\.co\.kr)?/(life|drive|image|medical|excel|pdf|doc|convert)/([a-z0-9\-/]*?)(\.html|/)"[^>]*>(?:(?!</a>).){0,600}?\bsrc=")/assets/art/hl/cs-[\w-]+\.svg(")', re.S)
def sub(m):
    seg, path = m.group(2), m.group(3) + ('/index' if m.group(4) == '/' else '')
    k = (path if seg == 'life' else f'{seg}/{path}').replace('/', '__')
    return f'{m.group(1)}/assets/art/hl/lt/{k}.webp{m.group(5)}' if k in have else m.group(0)
files = changed = 0
for d, _, fs in os.walk(root):
    if '/assets' in d.replace(root, '', 1):
        continue
    for f in fs:
        if not f.endswith('.html'):
            continue
        p = os.path.join(d, f)
        try:
            s = open(p, encoding='utf-8').read()
        except Exception:
            continue
        if not re.search(r'/(life|drive|image|medical|excel|pdf|doc|convert)/', s) or '/assets/art/hl/cs-' not in s:
            continue
        o, n = rx.subn(sub, s)
        if o != s:
            open(p, 'w', encoding='utf-8').write(o); files += 1; changed += n
print(f'life thumbs: {len(have)} images, {files} pages, {changed} cards')
