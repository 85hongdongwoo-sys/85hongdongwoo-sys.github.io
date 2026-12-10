"""상단 메뉴 정리 (2026-12-10): '엑셀 수식'·'엑셀 양식' → '엑셀' 하나로, '입시·시험' → '시험·자격증'.
엑셀 허브(/excel/)와 양식 허브(/sheet/) 위에는 두 곳을 오가는 탭을 붙인다.
사용: python3 build/patch_nav.py _site"""
import os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
n = 0
for dp, _, fs in os.walk(root):
    for f in fs:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf-8', errors='ignore').read()
        i = s.find('<div class="brandbar">')
        if i < 0:
            continue
        j = s.find('</nav>', i)
        if j < 0:
            continue
        nav = s[i:j]
        new = re.sub(r'<a href="/excel/">엑셀 수식</a>\s*<a href="/sheet/">엑셀 양식</a>', '<a href="/excel/">엑셀</a>', nav)
        new = new.replace('>입시·시험</a>', '>시험·자격증</a>').replace('<a href="/ipsi/">입시</a>', '<a href="/ipsi/">시험·자격증</a>')
        if new != nav:
            open(p, 'w', encoding='utf-8').write(s[:i] + new + s[j:]); n += 1
print('nav merged:', n)
# 분류 줄(catbar)·전체 드로어·분류 카드·경로의 '시험·공부'도 '시험·자격증'으로 통일
m = 0
for dp, _, fs in os.walk(root):
    for f in fs:
        if f.endswith('.html'):
            p = os.path.join(dp, f)
            s = open(p, encoding='utf-8', errors='ignore').read()
            if '시험·공부' in s:
                s2 = re.sub(r'>(\s*)시험·공부', r'>\1시험·자격증', s)
                if s2 != s:
                    open(p, 'w', encoding='utf-8').write(s2); m += 1
print('시험·자격증 rename:', m)
TABS = ('<style>.hl-xtabs{{display:flex;gap:8px;margin:4px 0 18px}}.hl-xtabs a{{padding:9px 16px;border-radius:999px;border:1px solid #D9DEE7;background:#fff;color:#1F2937;font-weight:700;font-size:14px;text-decoration:none}}'
        '.hl-xtabs a[aria-current]{{background:#14286A;border-color:#14286A;color:#fff}}</style>'
        '<nav class="hl-xtabs" aria-label="엑셀 분류"><a href="/excel/"{a}>엑셀 수식·함수</a><a href="/sheet/"{b}>엑셀 양식 만들기</a></nav>')
for hub, cur in (('excel', 'a'), ('sheet', 'b')):
    p = os.path.join(root, hub, 'index.html')
    if not os.path.exists(p):
        continue
    s = open(p, encoding='utf-8').read()
    if 'class="hl-xtabs"' in s:
        continue
    k = s.find('</header>')
    if k < 0:
        continue
    t = TABS.format(a=' aria-current="page"' if cur == 'a' else '', b=' aria-current="page"' if cur == 'b' else '')
    s = s[:k + 9] + t + s[k + 9:]
    open(p, 'w', encoding='utf-8').write(s); print('tabs +', hub)

# '☰ 전체' 카테고리 드로어를 홈뿐 아니라 모든 한국어 페이지(분류 줄 있는 곳)에도 (2026-12-10)
hp = os.path.join(root, 'index.html')
H = open(hp, encoding='utf-8').read() if os.path.exists(hp) else ''
mc = re.search(r'<style id="hl-draw-css">.*?</style>', H, re.S)
mb = re.search(r'<button type="button" class="hl-dbtn".*?</button>', H, re.S)
mh = re.search(r'<div class="hl-dbd" id="hl-dbd"></div><aside class="hl-draw".*?</aside><script>\(function\(\)\{var b=document\.querySelector\("\.hl-dbtn"\).*?</script>', H, re.S)
if mc and mb and mh:
    css = mc.group(0).replace('</style>', '.brandbar .in{justify-content:flex-start!important;gap:10px}.brandbar .in nav{margin-left:auto}</style>')
    d = 0
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)
            if p == hp:
                continue
            s = open(p, encoding='utf-8', errors='ignore').read()
            if 'class="catbar"' not in s or 'hl-draw-css' in s or '<div class="in"><a class="logo" href="/">' not in s:
                continue
            s = s.replace('</head>', css + '</head>', 1)
            s = s.replace('<div class="in"><a class="logo" href="/">', '<div class="in">' + mb.group(0) + '<a class="logo" href="/">', 1)
            k = s.rfind('</body>')
            s = s[:k] + mh.group(0) + s[k:]
            open(p, 'w', encoding='utf-8').write(s); d += 1
    print('drawer pages:', d)
else:
    print('drawer: home parts not found', bool(mc), bool(mb), bool(mh))
