"""도구 페이지 신뢰 요소 (2026-12-12, 10곳 분석 실행 목록 1번 — Omni Calculator 참고)
- 목차: 도구 아래 설명이 길어(h2 4개 이상) 읽을 거리가 많은 페이지에 '이 페이지에서 볼 수 있는 것' 목차 카드.
- 만든 곳·마지막 확인 상자: 본문 맨 끝에 만든 곳(홍라이프 도구)과 최근 수정 날짜(사이트맵 lastmod).
  사람 이름은 지어내지 않아요. 날짜를 모르면 날짜 없이 만든 곳만.
- 'N명이 도움 받음'은 별점 상자(hl-rate)가 실제 평가 수로 보여 줘요(지어낸 숫자 없음).
대상: 한국어(lang=ko) 도구 페이지(id=tool|bw|sk|hl-steps|out 이 있는 페이지). 이동 페이지·noindex 묶음 제외.
목차는 nav, 상자는 footer 요소라 유사도 검사(similarity.py)에서 본문으로 세지 않아요.
사용: python3 build/patch_trust.py _site"""
import html, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
B = 'https://honglife.co.kr'
sm = open(os.path.join(root, 'sitemap.xml'), encoding='utf-8').read() if os.path.isfile(os.path.join(root, 'sitemap.xml')) else ''
LM = {m.group(1): m.group(2) for m in re.finditer(r'<loc>https://honglife\.co\.kr(/[^<]*)</loc>\s*<lastmod>(\d{4}-\d{2}-\d{2})', sm)}
CSS = ('<style id="hl-trust-css">.hl-toc b{display:block;font-size:15px;margin:0 0 8px}.hl-toc ol{margin:0;padding-left:20px;columns:2;column-gap:28px}'
       '.hl-toc li{margin:4px 0;break-inside:avoid;line-height:1.5}.hl-toc a{text-decoration:none}.hl-toc a:hover{text-decoration:underline}'
       '@media(max-width:600px){.hl-toc ol{columns:1}}.hl-by p{margin:0;font-size:14px;color:var(--muted,#4E5968);line-height:1.6;overflow-wrap:anywhere}'
       '.hl-by p+p{margin-top:6px}.hl-by b{color:var(--text,#191F28)}</style>')
ANCH = re.compile(r'id="(tool|bw|sk|hl-steps|out)"')
def kdate(d):
    y, m, dd = d.split('-'); return f'{int(y)}년 {int(m)}월 {int(dd)}일'
n_toc = n_by = 0
BUMP = {}
for dp, dn, fn in os.walk(root):
    rel_dir = os.path.relpath(dp, root)
    if rel_dir.split(os.sep)[0] in ('assets', 'today', 'data', 'en') or '/.' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'): continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf-8').read()
        if 'hl-trust-css' in s or '<html lang="ko"' not in s or '</main>' not in s: continue
        head = s[:s.find('</head>')]
        if 'http-equiv="refresh"' in head or re.search(r'name="robots"[^>]*noindex', head): continue
        am = ANCH.search(s)
        if not am: continue
        url = '/' + os.path.relpath(p, root).replace(os.sep, '/')
        url = url[:-10] if url.endswith('/index.html') else url
        o = s
        # ── 목차 ──
        mstart = s.find('<main'); mend = s.rfind('</main>')
        first = re.search(r'<section\b', s[am.end():mend])
        if first:
            pos = am.end() + first.start()
            body = s[pos:mend]
            heads = list(re.finditer(r'<h2([^>]*)>(.*?)</h2>', body, re.S))
            items = []
            for k, h in enumerate(heads):
                t = re.sub(r'<[^>]+>', '', h.group(2)).strip()
                if not t or t in ('함께 쓰면 좋은 도구',): continue
                items.append((h, t))
            if len(items) >= 4:
                newbody = body; off = 0; lis = []
                for k, (h, t) in enumerate(items):
                    idm = re.search(r'\bid="([^"]+)"', h.group(1))
                    hid = idm.group(1) if idm else f'hl-s{k + 1}'
                    if not idm:
                        a, b = h.start() + off, h.start() + off + 3
                        newbody = newbody[:a] + f'<h2 id="{hid}"' + newbody[b:]
                        off += len(f' id="{hid}"')
                    lis.append(f'<li><a href="#{hid}">{html.escape(t)}</a></li>')
                toc = f'<nav class="card hl-toc" aria-label="목차"><b>이 페이지에서 볼 수 있는 것</b><ol>{"".join(lis[:12])}</ol></nav>'
                s = s[:pos] + toc + newbody + s[mend:]
                n_toc += 1
        # ── 만든 곳·마지막 확인 ──
        d = LM.get(url)
        gd = re.findall(r'(\d{4}-\d{2}-\d{2}) 업데이트', s)  # 붙은 도움말 글 날짜가 더 새로우면 그 날짜
        if gd and (not d or max(gd) > d):
            d = max(gd); BUMP[url] = d
        when = f' · <b>최근 수정</b> {kdate(d)}' if d else ''
        box = (f'<footer class="card hl-by" aria-label="만든 곳"><p><b>만든 곳</b> 홍라이프 도구{when}</p>'
               '<p>계산 방식이나 설명에 틀린 곳이 있으면 위의 \'이 도구 어땠나요?\' 칸에 남겨 주세요. 확인해서 고쳐요.</p></footer>')
        i = s.rfind('</main>')
        s = s[:i] + box + s[i:]
        n_by += 1
        s = s.replace('</head>', CSS + '</head>', 1)
        if s != o:
            open(p, 'w', encoding='utf-8').write(s)
if BUMP and sm:
    sp = os.path.join(root, 'sitemap.xml'); t = open(sp, encoding='utf-8').read()
    for u, dd in BUMP.items():
        t = re.sub(r'(<loc>https://honglife\.co\.kr' + re.escape(u) + r'</loc>\s*<lastmod>)\d{4}-\d{2}-\d{2}', lambda m: m.group(1) + dd, t)
    open(sp, 'w', encoding='utf-8').write(t)
print('trust: sitemap lastmod bumped', len(BUMP))
print('trust: toc', n_toc, '/ maker box', n_by)
