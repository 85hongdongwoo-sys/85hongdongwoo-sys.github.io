"""'오늘의 도구 가이드' 글 만들기 (배포 때 실행, overlay 단계 다음).
글 원본: build/today/posts/YYYY-MM-DD-slug.html
  첫 줄: <!--meta {"title": "...", "desc": "...", "h1": "...", "tool": "/image/compress.html", "tool_label": "...", "kw": "검색어"} -->
  나머지: 본문(section.card.guide / section.card.faq 등). 사이트 공통 클래스를 그대로 쓴다.
틀: 배포본 /calendar/print.html 의 머리·꼬리(디자인·분석 태그 동일). 메인 화면에는 걸지 않는다.
결과: _site/today/<slug>.html, _site/today/index.html(목록), sitemap.xml 에 추가."""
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
for i, (m, body) in enumerate(posts):
    y, mo, d = m['date'].split('-')
    ld = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': '홈', 'item': f'{B}/'},
            {'@type': 'ListItem', 'position': 2, 'name': '도구 가이드', 'item': f'{B}/today/'},
            {'@type': 'ListItem', 'position': 3, 'name': m['title'], 'item': m['url']}]},
          {'@context': 'https://schema.org', '@type': 'Article', 'headline': re.sub('<[^>]+>', '', m.get('h1', m['title']))[:110],
           'description': m['desc'], 'inLanguage': 'ko-KR', 'mainEntityOfPage': m['url'],
           'datePublished': m['date'], 'dateModified': m.get('modified', m['date']),
           'author': {'@type': 'Organization', 'name': '홍라이프 도구', 'url': f'{B}/'},
           'publisher': {'@type': 'Organization', 'name': '홍라이프 도구', 'url': f'{B}/'}}]
    steps = re.findall(r'<li class="td-step"><b>(.*?)</b>(.*?)</li>', body, re.S)
    if len(steps) >= 2:
        ld.append({'@context': 'https://schema.org', '@type': 'HowTo', 'name': re.sub('<[^>]+>', '', m.get('h1', m['title'])),
                   'step': [{'@type': 'HowToStep', 'position': k + 1, 'name': re.sub('<[^>]+>', '', a).strip(),
                             'text': re.sub('<[^>]+>', '', b).strip()} for k, (a, b) in enumerate(steps)]})
    faqs = re.findall(r'<details><summary>(.*?)</summary>\s*<p>(.*?)</p></details>', body, re.S)
    if faqs:
        ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': re.sub('<[^>]+>', '', q).strip(),
             'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a).strip()}} for q, a in faqs]})
    nav = []
    if i + 1 < len(posts): nav.append(f'<a href="{posts[i+1][0]["slug"]}.html">← 이전 글: {esc(posts[i+1][0]["title"].split(" | ")[0])}</a>')
    if i > 0: nav.append(f'<a href="{posts[i-1][0]["slug"]}.html">다음 글: {esc(posts[i-1][0]["title"].split(" | ")[0])} →</a>')
    top = (f'<header class="top">{crumb([("홈", "/"), ("도구 가이드", "/today/"), (m["title"].split(" | ")[0], "")])}'
           f'<h1>{m.get("h1", esc(m["title"]))}</h1><p class="lead">{m.get("lead", esc(m["desc"]))}</p>'
           f'<p class="td-meta">{int(y)}년 {int(mo)}월 {int(d)}일 · 홍라이프 도구</p></header>')
    cta = (f'<section class="card td-cta"><a class="btn" href="{m["tool"]}">{esc(m.get("tool_label", "도구 바로 쓰기"))} →</a>'
           f'<span class="note">회원가입 없이 무료, 파일은 내 기기 안에서만 처리돼요.</span></section>') if m.get('tool') else ''
    pn = f'<nav class="card td-nav" aria-label="다른 글">{"".join(nav)}</nav>' if nav else ''
    page = make_head(m['title'], m['desc'], m['url'], ld) + body_open + top + '<article>' + body + '</article>' + cta + pn + tail
    open(os.path.join(root, 'today', m['slug'] + '.html'), 'w', encoding='utf-8').write(page)
items = ''.join(f'<li><a href="{m["slug"]}.html"><b>{esc(m["title"].split(" | ")[0])}</b></a><span>{m["date"]} · {esc(m["desc"][:70])}…</span></li>' for m, _ in posts)
lurl = f'{B}/today/'
lst = (make_head('도구 가이드 | 자주 찾는 문제를 무료 도구로 해결하는 방법', '사진 용량, PDF, 달력, 엑셀처럼 사람들이 많이 찾는 문제를 단계별로 설명하고 홍라이프 무료 도구로 바로 해결하는 글 모음이에요.', lurl,
                 [{'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': '도구 가이드', 'url': lurl, 'inLanguage': 'ko-KR'}])
       + body_open + '<header class="top">' + crumb([('홈', '/'), ('도구 가이드', '')])
       + '<h1>도구 가이드</h1><p class="lead">많이 찾는 문제를 차근차근 설명하고, 무료 도구로 바로 해결하는 글이에요. 매일 새 글이 올라와요.</p></header>'
       + f'<section class="card"><ol class="td-list">{items}</ol></section>' + tail)
open(os.path.join(root, 'today', 'index.html'), 'w', encoding='utf-8').write(lst)
smf = os.path.join(root, 'sitemap.xml')
if os.path.isfile(smf) and posts:
    sm = open(smf, encoding='utf-8').read()
    add = ''.join(f'<url><loc>{u}</loc><lastmod>{d}</lastmod></url>' for u, d in [(lurl, posts[0][0]['date'])] + [(m['url'], m['date']) for m, _ in posts] if f'<loc>{u}</loc>' not in sm)
    open(smf, 'w', encoding='utf-8').write(sm.replace('</urlset>', add + '</urlset>', 1))
print('today guides:', len(posts))
