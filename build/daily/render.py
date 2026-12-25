# -*- coding: utf-8 -*-
"""분야별 '오늘의 소식' 페이지 만들기 (빌드 때) — overlay/data/daily/<분야>/<날짜>.json → /news/<분야>/<날짜>.html
분야 목록 /news/<분야>/, 전체 /news/, 사이트맵, 하단 링크. 디자인은 사이트 안내 페이지(면책 안내) 틀 그대로.
사용: python3 build/daily/render.py _site   (patch_adsense_ready.py 다음)"""
import glob, html, json, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
HERE = os.path.dirname(os.path.abspath(__file__))
DD = os.path.join(HERE, '..', '..', 'overlay', 'data', 'daily')
B = 'https://honglife.co.kr'
E = html.escape
tp = os.path.join(root, 'disclaimer.html')
if not os.path.exists(tp):
    tp = os.path.join(root, 'privacy.html')
TPL = open(tp, encoding='utf-8').read()
ARTS = []
for f in sorted(glob.glob(os.path.join(DD, '*', '*.json'))):
    try: ARTS.append(json.load(open(f, encoding='utf-8')))
    except Exception: pass
ARTS.sort(key=lambda a: (a['date'], a['cat']), reverse=True)
CSS = ('<style id="dn-css">.dn-fig{margin:0 0 14px}.dn-fig img,.dn-fig svg{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:14px;background:#EEF0FF}'
       '.dn-fig figcaption{font-size:12px;color:#6B6F94;margin-top:6px}.dn-meta{font-size:13px;color:#5B5F86;margin:6px 0 0}.dn-pt li{margin:6px 0;line-height:1.7}'
       '.dn-rel{display:flex;flex-wrap:wrap;gap:8px}.dn-rel a{border:1px solid #C9CDE6;border-radius:999px;padding:6px 12px;text-decoration:none;font-size:14px;color:#3F4499;background:#fff}'
       '.dn-art p{line-height:1.85;margin:0 0 14px}.dn-lead{font-size:16.5px}.dn-box{background:#F4F5FF;border:1px solid #DADDF0;border-radius:12px;padding:12px 16px;margin:16px 0}.dn-box h2{margin-top:0}'
       '.dn-tw{overflow-x:auto;margin:6px 0 16px}.dn-tb{width:100%;border-collapse:collapse;font-size:14px;min-width:300px}.dn-tb caption{text-align:left;font-weight:500;margin-bottom:6px}.dn-tb th,.dn-tb td{border:1px solid #DADDF0;padding:8px 10px;text-align:left;vertical-align:top;overflow-wrap:anywhere}.dn-tb th{background:#EEF0FF;color:#2B2E63;font-weight:500}.dn-st li{margin:6px 0;line-height:1.75}'
       '.dn-src li{font-size:13px;overflow-wrap:anywhere}.dn-list a{display:grid;grid-template-columns:96px minmax(0,1fr);gap:12px;align-items:center;padding:10px 0;border-top:1px dashed #DADDF0;text-decoration:none;color:inherit}'
       '.dn-list img,.dn-list svg{width:96px;height:54px;object-fit:cover;border-radius:8px;background:#EEF0FF}.dn-list b{display:block;font-weight:500;line-height:1.45;overflow-wrap:anywhere}.dn-list small{font-size:12px;color:#5B5F86}</style>')
COL = {'ipsi': '#4A4FB8', 'office': '#3E6FB8', 'design': '#7A4FB8', 'living': '#2F8F84', 'invest': '#3D5AA8', 'cartrip': '#2F79A8', 'learn': '#5B62C8', 'aidev': '#4B3FA8', 'fun': '#8A4FB0'}


def card_svg(a, small=False):
    """대표 그림이 없을 때: 분야 색 카드 (글자 없이 무늬만 — 잘림 걱정 없음)"""
    c = COL.get(a['cat'], '#4A4FB8')
    return ('<svg viewBox="0 0 160 90" role="img" aria-label="%s 소식"><rect width="160" height="90" fill="%s"/>'
            '<circle cx="128" cy="18" r="40" fill="#fff" fill-opacity=".10"/><circle cx="24" cy="86" r="34" fill="#fff" fill-opacity=".08"/>'
            '<rect x="16" y="18" width="70" height="7" rx="3.5" fill="#fff" fill-opacity=".85"/><rect x="16" y="32" width="96" height="5" rx="2.5" fill="#fff" fill-opacity=".45"/>'
            '<rect x="16" y="42" width="84" height="5" rx="2.5" fill="#fff" fill-opacity=".45"/><rect x="16" y="52" width="60" height="5" rx="2.5" fill="#fff" fill-opacity=".45"/></svg>') % (E(a['catname']), c)


def pic(a, small=False):
    return ('<img src="%s" alt="%s" loading="lazy" width="1280" height="720">' % (E(a['img']), E(a['title']))) if a.get('img') else card_svg(a, small)


def url(a):
    return '/news/%s/%s.html' % (a['cat'], a['date'])


def kdate(d):
    y, m, dd = d.split('-'); return '%s년 %d월 %d일' % (y, int(m), int(dd))


def page(path, title, desc, body, ld=None):
    t = TPL
    i, j = t.find('<main'), t.find('</main>')
    t = t[:i] + '<main class="wrap">' + body + '</main>' + t[j + 7:]
    t = re.sub(r'<title>[^<]*</title>', '<title>%s | 홍라이프 도구</title>' % E(title), t, count=1)
    for k in ('name="description"', 'property="og:description"'):
        t = re.sub(r'(<meta %s content=")[^"]*' % re.escape(k), lambda m: m.group(1) + E(desc), t, count=1)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), t, count=1)
    for k in ('<link rel="canonical" href="', '<meta property="og:url" content="'):
        t = re.sub(re.escape(k) + r'[^"]*', lambda m: k + B + path, t, count=1)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', '', t, flags=re.S)
    if ld:
        t = t.replace('</head>', '<script type="application/ld+json">%s</script></head>' % json.dumps(ld, ensure_ascii=False), 1)
    t = t.replace('</head>', CSS + '</head>', 1)
    fp = os.path.join(root, path.lstrip('/'))
    if fp.endswith('/'): fp += 'index.html'
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(t)


cats = {}
for a in ARTS:
    cats.setdefault(a['cat'], []).append(a)
for a in ARTS:
    u = url(a)
    same = [x for x in cats[a['cat']] if x is not a][:4]
    def _bd(a):
        if a.get('body'):
            tb = a.get('table') or {}
            tbl = ''
            if tb.get('rows'):
                tbl = ('<div class="dn-tw"><table class="dn-tb"><caption>%s</caption>%s<tbody>%s</tbody></table></div>' % (
                    E(tb.get('caption', '')), ('<thead><tr>%s</tr></thead>' % ''.join('<th>%s</th>' % E(str(h)) for h in tb['head'])) if tb.get('head') else '',
                    ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % E(str(c)) for c in r) for r in tb['rows'])))
            st = ('<h2>단계별로 보면</h2><ol class="dn-st">%s</ol>' % ''.join('<li>%s</li>' % E(x) for x in a['steps'])) if a.get('steps') else ''
            bd = [('<h2>%s</h2>' % E(b['h']) if b.get('h') else '') + '<p>%s</p>' % E(b.get('p', '')) for b in a['body']]
            k = min(2, len(bd))
            return '<p class="dn-lead"><b>%s</b></p>' % E(a.get('lead', '')) + ''.join(bd[:k]) + tbl + ''.join(bd[k:]) + st
        return '<h2>무슨 일인가요</h2><p>%s</p><p>%s</p>' % (E(a.get('what', '')), E(a.get('forme', '')))
    body = ('<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/news/">오늘의 소식</a> › <a href="/news/%s/">%s</a></p>'
            '<h1>%s</h1><p class="lead">%s</p><p class="dn-meta">%s · 홍라이프 도구 %s팀</p></header>'
            '<section class="card guide dn-art"><figure class="dn-fig">%s<figcaption>%s</figcaption></figure>%s'
            '<div class="dn-box"><h2>알아둘 점</h2><ul class="dn-pt">%s</ul></div>'
            '<h2>함께 쓰면 좋은 도구</h2><div class="dn-rel">%s</div></section>'
            '<section class="card faq"><h2>자주 묻는 질문</h2>%s</section>'
            '<section class="card guide"><h2>원문 기사</h2><p class="note">이 기사는 아래 보도를 바탕으로 홍라이프 도구가 새로 작성했어요. 자세한 내용은 원문에서 확인하세요.</p><ul class="dn-src">%s</ul>%s</section>') % (
        a['cat'], E(a['catname']), E(a['title']), E(a.get('subtitle') or a.get('summary', '')), kdate(a['date']), E(a['catname']),
        pic(a), ('AI로 만든 그림이에요' if a.get('img_by') == 'ai' else ('사진: <a href="%s" target="_blank" rel="noopener nofollow">%s</a> (기사 내용과 직접 관련 없는 참고 사진)' % (E(a.get('img_page', '')), E(a.get('img_credit', ''))) if a.get('img') else '')),
        _bd(a), ''.join('<li>%s</li>' % E(p) for p in a.get('points', [])),
        ''.join('<a href="%s">%s</a>' % (E(l[1]), E(l[0])) for l in a.get('links', [])),
        ''.join('<details><summary>%s</summary><p>%s</p></details>' % (E(f.get('q', '')), E(f.get('a', ''))) for f in a.get('faq', [])),
        ''.join('<li><a href="%s" target="_blank" rel="noopener nofollow">%s</a>%s</li>' % (E(s['u']), E(s['t']), (' · ' + E(s['s'])) if s.get('s') else '') for s in a.get('sources', [])),
        ('<h2>%s 소식 더 보기</h2><div class="dn-list">%s</div>' % (E(a['catname']), ''.join('<a href="%s">%s<span><b>%s</b><small>%s</small></span></a>' % (url(x), pic(x, 1), E(x['title']), kdate(x['date'])) for x in same))) if same else '')
    ld = [{'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': a['title'], 'description': a.get('summary', ''), 'datePublished': a['date'], 'dateModified': a['date'],
           'inLanguage': 'ko', 'keywords': ', '.join(a.get('keywords', [])), 'url': B + u, 'mainEntityOfPage': B + u,
           'author': {'@type': 'Organization', 'name': '홍라이프 도구', 'url': B + '/'}, 'publisher': {'@type': 'Organization', 'name': '홍라이프 도구', 'url': B + '/'},
           **({'image': B + a['img']} if a.get('img') else {})},
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': f.get('q', ''), 'acceptedAnswer': {'@type': 'Answer', 'text': f.get('a', '')}} for f in a.get('faq', [])]}]
    page(u, a['title'], a.get('summary', '') or a['title'], body, ld)


def listing(lst):
    return '<div class="dn-list">' + ''.join('<a href="%s">%s<span><b>%s</b><small>%s · %s</small></span></a>' % (url(x), pic(x, 1), E(x['title']), E(x['catname']), kdate(x['date'])) for x in lst) + '</div>'


for c, lst in cats.items():
    nm = lst[0]['catname']
    page('/news/%s/' % c, '%s 소식' % nm, '%s 분야 오늘의 소식 — 홍라이프 도구가 매일 1편씩 쉽게 정리해요.' % nm,
         '<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/news/">오늘의 소식</a> › %s</p><h1>%s <b>소식</b></h1><p class="lead">매일 1편, 이 분야에서 가장 많이 보도된 소식을 원문을 읽고 쉽게 정리해요.</p></header><section class="card guide">%s</section>' % (E(nm), E(nm), listing(lst)))
if ARTS:
    page('/news/', '오늘의 소식', '시험·생활·투자·자동차·AI 등 분야별 오늘의 소식을 매일 쉽게 정리해요.',
         '<header class="top"><p class="crumb"><a href="/">홈</a> › 오늘의 소식</p><h1>오늘의 <b>소식</b></h1><p class="lead">분야마다 하루 1편, 가장 많이 보도된 소식을 원문을 읽고 새로 정리해요. 원문 기사 링크도 함께 달아요.</p></header>'
         '<section class="card guide"><div class="dn-rel" style="margin-bottom:10px">%s</div>%s</section>' % (''.join('<a href="/news/%s/">%s</a>' % (c, E(l[0]['catname'])) for c, l in cats.items()), listing(ARTS[:60])))
# 사이트맵
sp = os.path.join(root, 'sitemap.xml')
if os.path.exists(sp) and ARTS:
    sm = open(sp, encoding='utf-8').read(); add = []
    for u, d in [('/news/', ARTS[0]['date'])] + [('/news/%s/' % c, l[0]['date']) for c, l in cats.items()] + [(url(a), a['date']) for a in ARTS]:
        if '<loc>%s%s</loc>' % (B, u) not in sm: add.append('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>' % (B, u, d))
    sm = sm.replace('</urlset>', '\n'.join(add) + '\n</urlset>', 1); open(sp, 'w', encoding='utf-8').write(sm)
print('daily news pages', len(ARTS), 'cats', len(cats))
# 하단 링크에 '오늘의 소식'
if ARTS:
    n = 0
    for dp, dn, fns in os.walk(root):
        if os.path.relpath(dp, root).split(os.sep)[0] in ('assets', 'data'): continue
        for f in fns:
            if not f.endswith('.html'): continue
            fp = os.path.join(dp, f)
            try: s = open(fp, encoding='utf-8').read()
            except Exception: continue
            k = '<a href="/disclaimer.html">면책 안내</a>'
            if k in s and 'href="/news/">오늘의 소식' not in s:
                open(fp, 'w', encoding='utf-8').write(s.replace(k, k + '<a href="/news/">오늘의 소식</a>', 1)); n += 1
    print('footer news link', n)
