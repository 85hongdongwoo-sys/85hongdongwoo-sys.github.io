# -*- coding: utf-8 -*-
"""애드센스 준비 (2026-12-25)
1) 기출 회차 페이지에 AI 해설(overlay/data/haeseol/*.json)을 HTML 본문으로 넣기 — 문항 지도 번호를 누르면 그 문항 해설이 펼쳐져요.
2) 해설이 아직 없는 기출 회차 페이지(/ipsi/g/<시험>/<회차>.html)는 noindex,follow + 사이트맵에서 빼기.
   해설이 붙으면 다음 빌드부터 자동으로 다시 검색에 열려요. 페이지는 그대로 열리고 링크도 그대로예요.
3) 면책 안내(/disclaimer.html) 만들기 + 모든 페이지 하단에 '가이드 모음 · 면책 안내' 링크.
4) 공식 기준이 있는 계산 도구에 '계산 기준·출처' 칸.
사용: python3 build/patch_adsense_ready.py _site"""
import glob, html, json, os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
HERE = os.path.dirname(os.path.abspath(__file__))
HDIR = os.path.join(HERE, '..', 'overlay', 'data', 'haeseol')
B = 'https://honglife.co.kr'
NUM = '①②③④⑤'
E = html.escape

# ── 해설 데이터 ──
HS = {}  # 'gukga9-2025' -> [json, ...]
for fp in sorted(glob.glob(os.path.join(HDIR, '*.json'))):
    try:
        d = json.load(open(fp, encoding='utf-8'))
    except Exception:
        continue
    if not any(x.get('status') == 'ok' for x in d.get('items', [])):
        continue
    HS.setdefault('%s-%s' % (d['exam'], d['year']), []).append(d)

CSS = ('<style id="hs-css">.hs-sec .note{margin-bottom:12px}.hs-sub{font-size:16px;margin:18px 0 8px}'
       '.hs-q{border:1px solid #C9CDE6;border-radius:10px;margin:8px 0;background:#fff}'
       '.hs-q>summary{cursor:pointer;list-style:none;padding:12px 14px;display:flex;gap:8px;flex-wrap:wrap;align-items:center;line-height:1.5}'
       '.hs-q>summary::-webkit-details-marker{display:none}.hs-q>summary b{color:#1B1E3A}'
       '.hs-q>summary .hs-a{font-size:13px;color:#4A4FB8}.hs-q>summary .hs-ar{font-size:12px;color:#5B5F86;border:1px solid #DADDF0;border-radius:999px;padding:1px 8px}'
       '.hs-q[open]>summary{border-bottom:1px dashed #DADDF0}.hs-b{padding:10px 14px 14px;line-height:1.7;overflow-wrap:anywhere}'
       '.hs-b p{margin:0 0 8px}.hs-b ul{margin:0 0 8px;padding-left:18px}.hs-b li{margin:3px 0}'
       '.hs-k{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.hs-k span{font-size:12px;background:#EEF0FF;color:#3F4499;border-radius:999px;padding:2px 9px}'
       '.hs-q.hs-hit{outline:2px solid #4A4FB8}.gx-c.hs-has b:after{content:"·해설";font-size:10px;font-weight:400;color:#4A4FB8;margin-left:2px}</style>')

JS = ('<script id="hs-js">(function(){document.addEventListener("click",function(e){var c=e.target.closest&&e.target.closest(".gx-grid .gx-c");'
      'if(!c)return;var g=c.closest(".gx-grid");var d=document.getElementById("hs-"+g.getAttribute("data-s")+"-"+c.getAttribute("data-q"));'
      'if(!d)return;d.open=true;document.querySelectorAll(".hs-hit").forEach(function(x){x.classList.remove("hs-hit")});d.classList.add("hs-hit");'
      'setTimeout(function(){d.scrollIntoView({behavior:"smooth",block:"center"})},120)});'
      'document.querySelectorAll(".gx-grid").forEach(function(g){g.querySelectorAll(".gx-c").forEach(function(c){'
      'if(document.getElementById("hs-"+g.getAttribute("data-s")+"-"+c.getAttribute("data-q")))c.classList.add("hs-has")})})})();</script>')


def wrong_list(x, ans):
    out = []
    raw = [w for w in (x.get('wrong') or []) if isinstance(w, str) and w.strip()]
    order = [i for i in range(1, 6) if i != ans]
    k = 0
    for w in raw:
        w = w.strip()
        m = NUM.find(w[0]) + 1 if w[0] in NUM else 0
        if m:
            if m == ans:
                continue
            out.append((m, w[1:].strip()))
        else:
            if k < len(order):
                out.append((order[k], w)); k += 1
    seen, res = set(), []
    for m, w in sorted(out):
        if m not in seen:
            seen.add(m); res.append((m, w))
    return res


def section(lst, subs):
    parts = []
    total = 0
    for d in lst:
        sname = d['name'].split()[-1]
        si = subs.index(sname) if sname in subs else -1
        ok = [x for x in d['items'] if x.get('status') == 'ok']
        total += len(ok)
        parts.append('<h3 class="hs-sub">%s 해설 <small>(%d / %d문항)</small></h3>' % (E(sname), len(ok), len(d['items'])))
        for x in d['items']:
            if x.get('status') != 'ok':
                continue
            a = int(x['answer'])
            qid = ' id="hs-%d-%d"' % (si, x['n']) if si >= 0 else ''
            w = ''.join('<li><b>%s</b> %s</li>' % (NUM[m - 1], E(t)) for m, t in wrong_list(x, a) if m <= 5)
            keys = ''.join('<span>%s</span>' % E(k) for k in (x.get('key') or [])[:4])
            summ = ('<p><b>한 줄 정리</b> %s</p>' % E(x['summary'])) if x.get('summary') else ''
            parts.append('<details class="hs-q"%s><summary><b>%d번</b><span class="hs-a">정답 %s</span>%s</summary><div class="hs-b">'
                         '<p><b>정답 %s인 이유</b> %s</p>%s%s%s</div></details>' % (
                qid, x['n'], NUM[a - 1], ('<span class="hs-ar">%s</span>' % E(x['area'])) if x.get('area') else '',
                NUM[a - 1], E(x.get('why') or ''), ('<p><b>다른 선택지</b></p><ul>%s</ul>' % w) if w else '', summ,
                ('<div class="hs-k">%s</div>' % keys) if keys else ''))
    head = ('<section class="card guide hs-sec" id="haeseol"><h2>문항별 해설</h2>'
            '<p class="note">위 <b>문항 지도</b>에서 번호를 누르면 그 문항 해설이 바로 펼쳐져요. 해설은 AI가 정답을 모르는 상태로 먼저 풀어 '
            '공식 최종정답과 같은 답을 낸 문항만 골라 만들고, 운영자가 정리했어요. 틀린 곳을 발견하시면 '
            '<a href="/contact.html">문의하기</a>로 알려 주세요. 바로 고칠게요.</p>')
    return head + ''.join(parts) + '</section>', total


# ── 1·2) 기출 회차 페이지 ──
gdir = os.path.join(root, 'ipsi', 'g')
noidx, withhs = [], 0
for fp in glob.glob(os.path.join(gdir, '*', '*.html')):
    s = open(fp, encoding='utf-8').read()
    o = s
    url = '/' + os.path.relpath(fp, root).replace(os.sep, '/')
    m = re.search(r'class="gx-p"[^>]*data-ex="([^"]+)"', s)
    ex = m.group(1) if m else None
    if ex in HS and 'id="haeseol"' not in s:
        sm = re.search(r'class="gx-p"[^>]*data-subs="([^"]*)"', s)
        subs = html.unescape(sm.group(1)).split('|') if sm else []
        sec, total = section(HS[ex], subs)
        k = s.find('<section class="card guide">')
        if k < 0:
            k = s.rfind('</main>')
        s = s[:k] + sec + s[k:]
        s = s.replace('</head>', CSS + '</head>', 1).replace('</body>', JS + '</body>', 1)
        s = s.replace('<span>번호를 누르면 정답</span>', '<span>번호를 누르면 정답·해설</span>')
        withhs += 1
    elif ex not in HS:
        if re.search(r'<meta[^>]+name=["\']robots["\']', s, re.I):
            s = re.sub(r'(<meta[^>]+name=["\']robots["\'][^>]*content=["\'])[^"\']*', r'\1noindex,follow', s, count=1, flags=re.I)
        else:
            s = s.replace('<head>', '<head>\n<meta name="robots" content="noindex,follow">', 1)
        noidx.append(url)
    if s != o:
        open(fp, 'w', encoding='utf-8').write(s)

# ── 3) 면책 안내 ──
DIS = '''<p>홍라이프 도구는 생활·업무·시험 준비에 쓰는 계산기와 도구, 기출문제를 무료로 제공해요. 정확하게 만들려고 계속 확인하고 고치지만, 아래 내용을 꼭 알고 써 주세요.</p>
<h2>계산 결과는 참고용이에요</h2>
<p>세금, 4대 보험, 연금, 급여, 대출처럼 돈이 걸린 계산은 공공기관이 공개한 기준(세율·요율·공식)을 바탕으로 만들어요. 하지만 실제 금액은 공제 항목, 가입 이력, 회사 규정처럼 도구가 알 수 없는 개인 사정에 따라 달라질 수 있어요. 신고·계약·대출처럼 중요한 결정을 하기 전에는 담당 기관이나 전문가(세무사·노무사·금융기관 등)에게 한 번 더 확인해 주세요.</p>
<h2>해마다 바뀌는 값</h2>
<p>최저임금, 세율, 보험료율, 공휴일 같은 값은 해마다 바뀌어요. 발표가 나오면 확인해서 고치고 있지만, 바뀐 직후에는 반영이 늦을 수 있어요. 각 도구 아래 <b>계산 기준·출처</b>와 <b>마지막 확인 날짜</b>를 함께 봐 주세요.</p>
<h2>기출문제와 해설</h2>
<p>기출문제지와 정답은 시험을 주관한 기관이 공개한 자료를 그대로 쓰고, 정답은 공식 최종정답을 기준으로 해요. 문항별 해설은 AI가 정답을 모르는 상태로 먼저 풀어 공식 정답과 같은 답을 낸 문항에만 만들어요. 그래도 설명에 틀린 부분이 있을 수 있으니, 이상한 곳은 알려 주시면 바로 고칠게요. 문제의 저작권은 각 출제 기관에 있어요.</p>
<h2>법률·의료·투자 조언이 아니에요</h2>
<p>사이트의 설명과 결과는 일반적인 정보예요. 개인의 법률 문제, 건강 상태, 투자 판단에 대한 전문적인 조언을 대신하지 않아요.</p>
<h2>바깥 링크와 광고</h2>
<p>안내 글의 공공기관·법령 링크는 편의를 위한 것이고, 바깥 사이트 내용이 바뀌는 것까지 보장하지는 않아요. 사이트에 나오는 광고의 내용과, 광고를 눌러 이동한 곳에서의 거래는 그 광고주의 책임이에요.</p>
<h2>잘못된 곳을 발견하면</h2>
<p><a href="/contact.html">문의하기</a>로 페이지 주소와 넣은 값을 알려 주세요. 확인해서 고치고, 고친 내용은 그 페이지의 마지막 확인 날짜에 반영해요. 이용 조건은 <a href="/terms.html">이용약관</a>, 정보 처리는 <a href="/privacy.html">개인정보처리방침</a>에 적어 두었어요.</p>
<p class="note">시행일: 2026년 12월 25일</p>'''
tpl_p = os.path.join(root, 'privacy.html')
if os.path.exists(tpl_p):
    t = open(tpl_p, encoding='utf-8').read()
    i, j = t.find('<main'), t.find('</main>')
    body = ('<main class="wrap"><header class="top"><p class="crumb"><a href="/">홈</a></p><h1>면책<b> 안내</b></h1></header>'
            '<section class="card guide hl-legal">' + DIS + '</section></main>')
    t = t[:i] + body + t[j + 7:]
    title, desc = '면책 안내 | 홍라이프 도구', '홍라이프 도구 면책 안내 — 계산 결과는 참고용, 해마다 바뀌는 값, 기출문제와 AI 해설, 법률·의료·투자 조언 아님, 바깥 링크와 광고, 오류 알리기.'
    t = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, t, count=1)
    for k in ('name="description"', 'property="og:description"'):
        t = re.sub(r'(<meta %s content=")[^"]*' % re.escape(k), lambda m: m.group(1) + desc, t, count=1)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title, t, count=1)
    t = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + B + '/disclaimer.html', t, count=1)
    t = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + B + '/disclaimer.html', t, count=1)
    open(os.path.join(root, 'disclaimer.html'), 'w', encoding='utf-8').write(t)

# ── 4) 계산 기준·출처 ──
NTS = ('국세청 홈택스', 'https://www.hometax.go.kr')
SRC = {
    '/tax/': NTS, '/ptax.html': NTS, '/side-tax.html': NTS, '/salary-net.html': NTS, '/salary/': NTS, '/eitc.html': NTS,
    '/salary-rank.html': ('국세청 국세통계', 'https://stats.nts.go.kr'),
    '/car-tax.html': ('위택스(지방세)', 'https://www.wetax.go.kr'),
    '/nps.html': ('국민연금공단', 'https://www.nps.or.kr'),
    '/nhis.html': ('국민건강보험공단', 'https://www.nhis.or.kr'),
    '/unemp.html': ('고용24', 'https://www.work24.go.kr'),
    '/sev.html': ('고용노동부', 'https://www.moel.go.kr'), '/wage.html': ('고용노동부', 'https://www.moel.go.kr'),
    '/leave.html': ('고용노동부', 'https://www.moel.go.kr'), '/parental.html': ('고용24', 'https://www.work24.go.kr'),
    '/gw-pension.html': ('공무원연금공단', 'https://www.geps.or.kr'),
    '/gw-pay.html': ('인사혁신처', 'https://www.mpm.go.kr'), '/gw-overtime.html': ('인사혁신처', 'https://www.mpm.go.kr'),
    '/dsr.html': ('금융위원회', 'https://www.fsc.go.kr'),
    '/elec.html': ('한국전력공사', 'https://cyber.kepco.co.kr'),
    '/youth-savings.html': ('서민금융진흥원', 'https://www.kinfa.or.kr'),
    '/suneung.html': ('한국교육과정평가원', 'https://www.kice.re.kr'),
}
nsrc = 0
for key, (org, link) in SRC.items():
    fps = glob.glob(os.path.join(root, key.strip('/'), '*.html')) if key.endswith('/') else [os.path.join(root, key.lstrip('/'))]
    for fp in fps:
        if not os.path.isfile(fp):
            continue
        s = open(fp, encoding='utf-8').read()
        if 'hl-src' in s or '</main>' not in s or re.search(r'name="robots"[^>]*noindex', s[:s.find('</head>')]):
            continue
        box = ('<section class="card guide hl-src"><h2>계산 기준·출처</h2><p>이 도구는 <a href="%s" target="_blank" rel="noopener">%s</a>에서 공개한 '
               '기준(세율·요율·계산식)을 바탕으로 계산해요. 해마다 바뀌는 값은 발표를 확인해서 고치고 있어요. 실제 금액은 개인 사정에 따라 달라질 수 있으니, '
               '중요한 결정 전에는 %s에서 한 번 더 확인해 주세요. 자세한 내용은 <a href="/disclaimer.html">면책 안내</a>에 있어요.</p></section>') % (link, org, org)
        k = s.find('<section class="card faq"')
        if k < 0:
            k = s.rfind('</main>')
        s = s[:k] + box + s[k:]
        open(fp, 'w', encoding='utf-8').write(s); nsrc += 1

# ── 하단 링크 ──
nfoot = 0
PRIV = '<a href="/privacy.html">개인정보처리방침</a>'
ADD = '<a href="/guide/">가이드 모음</a><a href="/disclaimer.html">면책 안내</a>'
for dp, dn, fns in os.walk(root):
    if os.path.relpath(dp, root).split(os.sep)[0] in ('assets', 'data'):
        continue
    for f in fns:
        if not f.endswith('.html'):
            continue
        fp = os.path.join(dp, f)
        try:
            s = open(fp, encoding='utf-8').read()
        except Exception:
            continue
        i = s.rfind('<footer')
        if i < 0 or 'href="/disclaimer.html"' in s[i:]:
            continue
        j = s.find(PRIV, i)
        if j < 0:
            continue
        j += len(PRIV)
        s = s[:j] + ADD + s[j:]
        open(fp, 'w', encoding='utf-8').write(s); nfoot += 1

# ── 사이트맵 ──
sp = os.path.join(root, 'sitemap.xml')
if os.path.exists(sp):
    sm = open(sp, encoding='utf-8').read()
    drop = set(B + u for u in noidx)
    n0 = sm.count('<url>')
    sm = re.sub(r'<url>\s*<loc>([^<]+)</loc>.*?</url>\s*', lambda m: '' if m.group(1) in drop else m.group(0), sm, flags=re.S)
    if '<loc>%s/disclaimer.html</loc>' % B not in sm:
        sm = sm.replace('</urlset>', '<url><loc>%s/disclaimer.html</loc><lastmod>2026-12-25</lastmod></url>\n</urlset>' % B, 1)
    open(sp, 'w', encoding='utf-8').write(sm)
    print('sitemap urls', n0, '->', sm.count('<url>'))
print('haeseol pages', withhs, '| noindex 기출', len(noidx), '| 출처 칸', nsrc, '| 하단 링크', nfoot)
