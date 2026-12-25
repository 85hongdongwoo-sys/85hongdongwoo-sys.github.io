"""'오늘의 도구 가이드' 글 만들기 (배포 때 실행, overlay 단계 다음).
글 원본: build/today/posts/YYYY-MM-DD-slug.html
  첫 줄: <!--meta {"title": "...", "desc": "...", "h1": "...", "tool": "/image/compress.html", "tool_label": "...", "kw": "검색어"} -->
  나머지: 본문(section.card.guide / section.card.faq 등). 사이트 공통 클래스를 그대로 쓴다.
틀: 배포본 /calendar/print.html 의 머리·꼬리(디자인·분석 태그 동일). 메인 화면에는 걸지 않는다.
결과(2026-12-12부터): 글 내용은 도구 페이지 본문 끝에 붙고, /today/ 주소는 도구로 보내는 이동 페이지(noindex). 사이트맵에서 /today/ 제외."""
import glob, html, json, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
B = 'https://honglife.co.kr'
HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(root, 'calendar', 'print.html')
if not os.path.isfile(TPL):
    print('today: template missing, skipped'); sys.exit(0)
tpl = open(TPL, encoding='utf-8').read()
head, rest = tpl.split('</head>', 1)
head = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', '', head, flags=re.S)
head = re.sub(r'<link rel="alternate" hreflang[^>]*>', '', head)
head = re.sub(r'<meta (property|name)="(og:image[^"]*|twitter:image[^"]*)"[^>]*>', '', head)
head = head.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">')
head = head.replace('<meta name="twitter:card"', '<meta property="og:image" content="https://honglife.co.kr/assets/og/site.png"><meta name="twitter:image" content="https://honglife.co.kr/assets/og/site.png"><meta name="twitter:card"', 1)
body_open = rest[:rest.find('<main')] + '<main class="wrap">'
foot = rest[rest.find('<footer'):rest.find('</footer>') + 9]
hljs = (re.search(r'<script src="/assets/js/hl\.js[^"]*"></script>', rest) or [''])[0]
tail = '</main>' + foot + hljs + '</body></html>'
esc = lambda s: html.escape(s, quote=True)
CSS = ('<style id="td-css">.td-meta{font-size:13.5px;color:var(--muted);margin:8px 0 0}'
       '.td-cta{display:flex;flex-wrap:wrap;gap:10px;align-items:center}.td-cta .btn{white-space:normal;text-align:center}'
       '.td-mini{border:1px solid var(--line-s);border-radius:14px;padding:16px;background:var(--sunk,#F7F8FA);margin:10px 0}'
       '.td-mini input,.td-mini select{font:inherit;max-width:100%}.td-nav{display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between}'
       '.td-nav a{max-width:100%}.td-list{list-style:none;padding:0;margin:0}.td-list li{padding:12px 0;border-top:1px solid var(--line)}'
       '.td-list li:first-child{border-top:0}.td-list span{display:block;font-size:13.5px;color:var(--muted);margin-top:3px}'
       '.guide .scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}</style>')

def make_head(title, desc, url, ld):
    h = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', head, count=1, flags=re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(desc), h, count=1)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, h, count=1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(title), h, count=1)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + esc(desc), h, count=1)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, h, count=1)
    h = re.sub(r'<meta name="(robots|googlebot)"[^>]*>', '', h)
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    return h + lds + CSS + '</head>'

def crumb(items):
    return '<p class="crumb">' + ' › '.join(
        f'<a href="{u}">{esc(n)}</a>' if u else f'<span>{esc(n)}</span>' for n, u in items) + '</p>'

posts = []
for f in sorted(glob.glob(os.path.join(HERE, 'posts', '*.html'))):
    src = open(f, encoding='utf-8').read()
    m = re.match(r'\s*<!--meta\s*(\{.*?\})\s*-->', src, re.S)
    if not m: continue
    meta = json.loads(m.group(1)); body = src[m.end():]
    slug = os.path.basename(f)[:-5]
    meta.update(date=slug[:10], slug=slug, url=f'{B}/today/{slug}.html')
    posts.append((meta, body))
posts.sort(key=lambda p: p[0]['date'] + p[0]['slug'], reverse=True)
os.makedirs(os.path.join(root, 'today'), exist_ok=True)
if os.path.isdir(os.path.join(HERE, 'img')):  # 글 사진: build/today/img/<slug>/N.webp -> /today/img/<slug>/N.webp
    import shutil
    shutil.copytree(os.path.join(HERE, 'img'), os.path.join(root, 'today', 'img'), dirs_exist_ok=True)
# ── 2026-12-12 (사용자): /today/ 따로 페이지를 만들지 않고, 글 내용을 해당 도구 페이지에 붙인다 ──
# 구글이 /today/ 글을 '크롤링됨-색인 안 됨'으로 두었다(도구와 내용이 겹침). 그래서
#  1) 글의 설명 섹션(계산기 미니 위젯·스크립트가 든 섹션 제외)을 도구 페이지 본문 끝에 붙이고
#  2) /today/<slug>.html 과 /today/ 는 도구 페이지로 보내는 이동 페이지(noindex)로 바꾸고
#  3) 사이트맵에는 /today/ 주소를 넣지 않는다.
def top_sections(b):
    depth = 0; start = None; res = []
    for mm in re.finditer(r'<(/?)section\b[^>]*>', b):
        if not mm.group(1):
            if depth == 0: start = mm.start()
            depth += 1
        else:
            depth -= 1
            if depth == 0 and start is not None: res.append(b[start:mm.end()])
    return res

def stub(url, title):
    canon = url.split('#')[0]
    return ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow">'
            f'<title>{esc(title)}</title><link rel="canonical" href="{canon}"><meta http-equiv="refresh" content="0; url={url}">'
            f'<script>location.replace("{url}")</script></head><body><p><a href="{url}">{esc(title)}</a>(으)로 옮겼어요.</p></body></html>')

TG_CSS = CSS.replace('id="td-css"', 'id="td-css-tool"')
by_tool = {}
for m, body in posts:
    t = m.get('tool') or ''
    tp = os.path.join(root, t.lstrip('/') + ('index.html' if t.endswith('/') else ''))
    if t and os.path.isfile(tp):
        by_tool.setdefault(t, []).append((m, body))
    else:
        print('today: tool page missing, post skipped:', m['slug'], t)
added = 0
for t, lst in by_tool.items():
    tp = os.path.join(root, t.lstrip('/') + ('index.html' if t.endswith('/') else ''))
    s = open(tp, encoding='utf-8').read()
    if 'hl-tg-' in s or '</main>' not in s:
        continue
    html_add = ''
    for m, body in sorted(lst, key=lambda x: x[0]['date']):
        secs = [x for x in top_sections(body) if 'td-mini' not in x and '<script' not in x and '<input' not in x
                and '함께 쓰면 좋은 도구' not in x]
        if not secs:
            continue
        secs = [x.replace('src="img/', 'src="/today/img/').replace('>자주 묻는 질문<', '>자주 묻는 질문 더 보기<') for x in secs]
        h = re.sub('<[^>]+>', '', m.get('h1', m['title'])).strip()
        lead = m.get('lead', m['desc'])
        intro = (f'<section class="card guide" id="hl-tg-{m["slug"][11:]}"><h2>{esc(h)}</h2><p>{lead}</p>'
                 f'<p class="td-meta">{m.get("modified", m["date"])} 업데이트 · 홍라이프 도구</p></section>')
        html_add += intro + ''.join(secs)
    if not html_add:
        continue
    s = s.replace('</head>', TG_CSS + '</head>', 1) if 'td-css-tool' not in s else s
    i = s.rfind('</main>')
    s = s[:i] + '<div class="hl-tg">' + html_add + '</div>' + s[i:]
    open(tp, 'w', encoding='utf-8').write(s); added += 1
for m, body in posts:
    t = m.get('tool') or '/'
    url = B + t + (f'#hl-tg-{m["slug"][11:]}' if t in by_tool else '')
    open(os.path.join(root, 'today', m['slug'] + '.html'), 'w', encoding='utf-8').write(stub(url, m['title'].split(' | ')[0]))
open(os.path.join(root, 'today', 'index.html'), 'w', encoding='utf-8').write(stub(B + '/', '홍라이프 도구'))
smf = os.path.join(root, 'sitemap.xml')
if os.path.isfile(smf):
    sm = open(smf, encoding='utf-8').read()
    sm2 = re.sub(r'<url>\s*<loc>https://honglife\.co\.kr/today/[^<]*</loc>.*?</url>\s*', '', sm, flags=re.S)
    if sm2 != sm: open(smf, 'w', encoding='utf-8').write(sm2)
print('today guides merged into tool pages:', added, 'tools,', len(posts), 'posts')
