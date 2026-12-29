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
_ORDER = ['국어', '수학', '영어', '한국사', '행정법총론', '행정학개론']
def _ok(d):
    n = (d.get('sname') or d['name'].split()[-1])
    b = n.split('(')[0].split()[0]
    return (_ORDER.index(b) if b in _ORDER else 99, n)
for _k in HS:
    HS[_k].sort(key=_ok)

CSS = ('<style id="hs-css">.hs-sec .note{margin-bottom:12px}.hs-sub{font-size:16px;margin:18px 0 8px}'
       '.hs-q{border:1px solid #C9CDE6;border-radius:10px;margin:8px 0;background:#fff}'
       '.hs-q>summary{cursor:pointer;list-style:none;padding:12px 14px;display:flex;gap:8px;flex-wrap:wrap;align-items:center;line-height:1.5}'
       '.hs-q>summary::-webkit-details-marker{display:none}.hs-q>summary b{color:#1B1E3A}'
       '.hs-q>summary .hs-a{font-size:13px;color:#4A4FB8}.hs-q>summary .hs-ar{font-size:12px;color:#5B5F86;border:1px solid #DADDF0;border-radius:999px;padding:1px 8px}'
       '.hs-q[open]>summary{border-bottom:1px dashed #DADDF0}.hs-b{padding:10px 14px 14px;line-height:1.7;overflow-wrap:anywhere}'
       '.hs-b p{margin:0 0 8px}.hs-b ul{margin:0 0 8px;padding-left:18px}.hs-b li{margin:3px 0}'
       '.hs-k{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.hs-k span{font-size:12px;background:#EEF0FF;color:#3F4499;border-radius:999px;padding:2px 9px}'
       '.hs-g{display:block;width:100%;max-width:420px;height:auto;margin:4px auto 10px;background:#F7F8FF;border-radius:8px}.hs-gt{font-size:12px;fill:#3F4499;paint-order:stroke;stroke:#F7F8FF;stroke-width:3px;stroke-linejoin:round}.hs-st{margin:0 0 8px;padding-left:20px}.hs-st li{margin:4px 0}.hs-q.hs-hit{outline:2px solid #4A4FB8}.gx-c.hs-has b:after{content:"·해설";font-size:10px;font-weight:400;color:#4A4FB8;margin-left:2px}</style>')

JS = ('<script id="hs-js">(function(){document.addEventListener("click",function(e){var c=e.target.closest&&e.target.closest(".gx-grid .gx-c");'
      'if(!c)return;var g=c.closest(".gx-grid");var d=document.getElementById("hs-"+g.getAttribute("data-s")+"-"+c.getAttribute("data-q"));'
      'if(!d)return;d.open=true;document.querySelectorAll(".hs-hit").forEach(function(x){x.classList.remove("hs-hit")});d.classList.add("hs-hit");'
      'setTimeout(function(){d.scrollIntoView({behavior:"smooth",block:"start"})},150)},true);'
      'document.querySelectorAll(".gx-grid").forEach(function(g){g.querySelectorAll(".gx-c").forEach(function(c){'
      'if(document.getElementById("hs-"+g.getAttribute("data-s")+"-"+c.getAttribute("data-q")))c.classList.add("hs-has")})})})();</script>')


import math
_SAFE = {k: getattr(math, k) for k in ('sin', 'cos', 'tan', 'exp', 'log', 'sqrt', 'pi', 'e', 'log2', 'log10', 'fabs', 'floor', 'ceil')}
_SAFE.update(abs=abs, max=max, min=min, float=float, pow=pow, round=round)


def _f(expr):
    code = compile(str(expr), '<g>', 'eval')
    for n in code.co_names:
        if n not in _SAFE and n != 'x':
            raise ValueError(n)
    return lambda x: eval(code, {'__builtins__': {}}, dict(_SAFE, x=x))


def graph_svg(g):
    """해설 그래프 — 기출 페이지 색(남색·보라) 그대로, 휴대폰 폭에 맞게 viewBox"""
    try:
        W, H, P = 340, 230, 22
        x0, x1, y0, y1 = float(g['xmin']), float(g['xmax']), float(g['ymin']), float(g['ymax'])
        sx = lambda x: P + (x - x0) / (x1 - x0) * (W - 2 * P)
        sy = lambda y: H - P - (y - y0) / (y1 - y0) * (H - 2 * P)
        o = ['<svg class="hs-g" viewBox="0 0 %d %d" role="img" aria-label="해설 그래프">' % (W, H)]
        boxes = []

        def lab(x, y, txt, anchor, fill='#3F4499'):
            w = sum(12 if ord(ch) > 0x2000 else 6.6 for ch in txt)
            for dy in (0, 16, -16, 30, -30, 44):
                yy = min(max(y + dy, 14), H - 4)
                x0b = x - (w if anchor == 'end' else 0); b = (x0b, yy - 12, x0b + w, yy + 2)
                if all(b[2] < q[0] or b[0] > q[2] or b[3] < q[1] or b[1] > q[3] for q in boxes):
                    break
            boxes.append(b)
            o.append('<text x="%.1f" y="%.1f" class="hs-gt" fill="%s" text-anchor="%s">%s</text>' % (x, yy, fill, anchor, E(txt)))
        if y0 < 0 < y1: o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#B9BDD8"/>' % (P, sy(0), W - P, sy(0)))
        if x0 < 0 < x1: o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#B9BDD8"/>' % (sx(0), P, sx(0), H - P))
        o.append('<text x="%d" y="%.1f" class="hs-gt">x</text>' % (W - P + 4, (sy(0) if y0 < 0 < y1 else H - P) + 4))
        sh = g.get('shade')
        if isinstance(sh, list): sh = sh[0] if sh and isinstance(sh[0], dict) else None
        if sh:
            ft, fb = _f(sh.get('top') or sh.get('expr') or sh.get('upper') or '0'), _f(sh.get('bottom') or sh.get('lower') or '0')
            a, b = float(sh.get('a', sh.get('from', sh.get('x1', x0)))), float(sh.get('b', sh.get('to', sh.get('x2', x1))))
            xs = [a + (b - a) * i / 80 for i in range(81)]
            pts = ['%.1f,%.1f' % (sx(x), sy(ft(x))) for x in xs] + ['%.1f,%.1f' % (sx(x), sy(fb(x))) for x in reversed(xs)]
            o.append('<polygon points="%s" fill="#4A4FB8" fill-opacity=".15"/>' % ' '.join(pts))
        cols = ['#4A4FB8', '#B4234A', '#1F8A70']
        for i, c in enumerate(g.get('curves') or []):
            f = _f(c['expr']); seg = []; segs = []; clip0 = 'max(' in c['expr'].replace(' ', '') and 'sqrt' in c['expr']
            for k in range(401):
                x = x0 + (x1 - x0) * k / 400
                try:
                    y = f(x)
                    if isinstance(y, complex) or y != y or abs(y) > 1e6: raise ValueError
                    if clip0 and abs(y) < 1e-12: raise ValueError
                    if y0 - (y1 - y0) <= y <= y1 + (y1 - y0): seg.append('%.1f,%.1f' % (sx(x), sy(max(min(y, y1 + (y1 - y0) * .2), y0 - (y1 - y0) * .2))))
                    else: raise ValueError
                except Exception:
                    if len(seg) > 1: segs.append(seg)
                    seg = []
            if len(seg) > 1: segs.append(seg)
            for sg in segs:
                o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.4"/>' % (' '.join(sg), cols[i % 3]))
            if c.get('label') and segs:
                lx, ly = segs[-1][-1].split(',')
                lab(min(float(lx), W - 4), max(float(ly) - 6, 12), pm(c['label']), 'end', cols[i % 3])
        for sg in g.get('segments') or []:
            if isinstance(sg, (list, tuple)):
                if len(sg) == 4: sg = dict(x1=sg[0], y1=sg[1], x2=sg[2], y2=sg[3])
                elif len(sg) == 2 and all(isinstance(q, (list, tuple)) for q in sg): sg = dict(x1=sg[0][0], y1=sg[0][1], x2=sg[1][0], y2=sg[1][1])
                else: continue
            sg = {k: float(sg.get(k, 0)) for k in ('x1', 'y1', 'x2', 'y2')}
            o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#7F77DD" stroke-dasharray="4 3"/>' % (sx(sg['x1']), sy(sg['y1']), sx(sg['x2']), sy(sg['y2'])))
        for pt in g.get('points') or []:
            X, Y = sx(float(pt['x'])), sy(float(pt['y']))
            o.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="#B4234A"/>' % (X, Y))
            if pt.get('label'):
                lab(X + (7 if X < W / 2 else -7), Y - 8, pm(pt['label']), 'start' if X < W / 2 else 'end')
        o.append('</svg>')
        return ''.join(o)
    except Exception as ex:
        print('graph fail', str(ex)[:80])
        return ''


_SUP = str.maketrans('0123456789-n+xatkmb/', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻ⁿ⁺ˣᵃᵗᵏᵐᵇᐟ')


def pm(t):
    """수식 보통 글자 → 읽기 쉬운 표기 (x^2 → x², sqrt(3) → √3, <= → ≤)"""
    t = str(t or '')
    t = re.sub(r'\^\(([-+0-9nxatkmb/]{1,6})\)', lambda m: m.group(1).translate(_SUP), t)
    t = re.sub(r'\^([-+]?(?:[0-9]{1,3}|[nxatkmb])(?![a-z]))', lambda m: m.group(1).translate(_SUP), t)
    t = re.sub(r'sqrt\(([^()]{1,12})\)', lambda m: '√' + (m.group(1) if re.fullmatch(r'[0-9a-z]+', m.group(1)) else '(' + m.group(1) + ')'), t)
    t = re.sub(r'sqrt([0-9]+)', r'√\1', t)
    t = re.sub(r'log_([0-9]+)', lambda m: 'log' + m.group(1).translate(str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')), t)
    t = t.replace('<=', '≤').replace('>=', '≥').replace('!=', '≠').replace('**', '^')
    return t


def ans_txt(a):
    return NUM[a - 1] if 1 <= a <= 5 else str(a)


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
        sname = d.get('sname') or d['name'].split()[-1]
        si = subs.index(sname) if sname in subs else -1
        ok = [x for x in d['items'] if x.get('status') == 'ok']
        total += len(ok)
        parts.append('<h3 class="hs-sub">%s 해설 <small>(%d / %d문항)</small></h3>' % (E(sname), len(ok), len(d['items'])))
        for x in d['items']:
            if x.get('status') != 'ok':
                continue
            a = int(x['answer'])
            qid = ' id="hs-%d-%d"' % (si, x['n']) if si >= 0 else ''
            w = ''.join('<li><b>%s</b> %s</li>' % (NUM[m - 1], E(t)) for m, t in wrong_list(x, a) if m <= 5) if a <= 5 else ''
            stp = ''.join('<li>%s</li>' % E(pm(re.sub(r'^\s*\d+\s*단계[:.)]?\s*', '', t))) for t in (x.get('steps') or []))
            gs = graph_svg(x['graph']) if x.get('graph') else ''
            keys = ''.join('<span>%s</span>' % E(k) for k in (x.get('key') or [])[:4])
            summ = ('<p><b>한 줄 정리</b> %s</p>' % E(pm(x['summary']))) if x.get('summary') else ''
            parts.append('<details class="hs-q"%s><summary><b>%d번</b><span class="hs-a">정답 %s</span>%s</summary><div class="hs-b">'
                         '%s%s<p><b>정답 %s인 이유</b> %s</p>%s%s%s</div></details>' % (
                qid, x['n'], ans_txt(a), ('<span class="hs-ar">%s</span>' % E(x['area'])) if x.get('area') else '',
                gs, ('<p><b>풀이</b></p><ol class="hs-st">%s</ol>' % stp) if stp else '',
                ans_txt(a), E(pm(x.get('why'))), ('<p><b>다른 선택지</b></p><ul>%s</ul>' % w) if w else '', summ,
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
        k = s.find('<details class="gxd">')  # '시험 안내 · 자주 묻는 질문' 접기 상자 밖, 바로 위에
        if k < 0:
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


# ── AI 해설 모음 (/ipsi/g/haeseol.html) — 기출 도구 칸 'AI 해설' 버튼이 여는 곳 ──
tpl = os.path.join(root, 'ipsi', 'g', 'gukga9.html')
if HS and os.path.exists(tpl):
    t = open(tpl, encoding='utf-8').read()
    rows, tot_ok, tot_n = [], 0, 0
    def _sort(k):
        o = {'suneung': 0, 'mopyeong9': 1, 'mopyeong6': 2}
        return (-int(HS[k][0]['year']), o.get(HS[k][0]['exam'], 5), k)
    for ex in sorted(HS, key=_sort):
        lst = HS[ex]; e0 = lst[0]
        ok = sum(1 for d in lst for x in d['items'] if x.get('status') == 'ok'); n = sum(len(d['items']) for d in lst)
        tot_ok += ok; tot_n += n
        subs = '·'.join(d.get('sname') or d['name'].split()[-1] for d in lst)
        title = re.sub(r'\s*\S+$', '', e0['name']) if not e0.get('sname') else e0['name'].replace(' ' + e0['sname'], '')
        kind = '수능' if e0['exam'].startswith('suneung') else ('모의평가' if e0['exam'].startswith('mopyeong') else ('학력평가' if e0['exam'].startswith('go') else ('한능검' if e0['exam'].startswith('hanneung') else ('자격증' if e0['exam'] in ('junggaesa','junggaesa-2','gyeongbi','jutaek','sabok1','gamjeong','semusa','nomusa','beopmusa','haengjeongsa','gwanse','byeonrisa','cpa','gyeri','gamaeng','sobang-anjeon-gyoyuk','sobang-gwanri','junhakye','hangugeo-gyoyuk','gwangwang-tongyeok','hotel-gwanri','hotel-gyeongyeong','gungnae-yeohaeng','hotel-service','gukgayusan-gisul','nongsanmul-pumjil','gyeongmae','gyeongyeong-jido','gisul-jido','jeongsu-siseol','saneop-anjeon','saneop-bogeon','mulryu','geomsu','geomryang','gamjeongsa','cheongsonyeon-jido','cheongsonyeon-sangdam','susanmul-pumjil','sonhae-pyeongga') else '공무원'))))
        graph = any(x.get('graph') for d in lst for x in d['items'])
        rows.append('<a class="hz-r" data-k="%s" data-s="%s" href="/ipsi/g/%s/%s.html#haeseol"><span><b>%s</b><small>%s</small></span><em>%d/%d문항%s</em></a>' % (
            kind, E(subs), E(e0['exam']), E(e0['year']), E(title), E(subs), ok, n, ' · 그래프' if graph else ''))
    kinds = ['전체', '공무원', '수능', '모의평가', '학력평가', '한능검', '자격증', '국어', '영어', '한국사', '행정법', '행정학', '수학']
    body = ('<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/ipsi/">시험·기출</a> › AI 해설</p>'
            '<h1>AI 해설 <b>기출</b></h1><p class="lead">문항마다 정답 이유·다른 선택지·한 줄 정리가 붙은 기출이에요. 수학은 그래프와 단계별 풀이까지 보여 줘요. 회차를 누르면 그 페이지의 해설로 바로 가요.</p></header>'
            '<section class="card tool" id="tool"><style>.hz-c{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 12px}.hz-c button{border:1px solid #C9CDE6;background:#fff;border-radius:999px;padding:5px 12px;font:inherit;font-size:13px;color:#3F4499;cursor:pointer}'
            '.hz-c button.on{background:#EEF0FF;border-color:#8B90F0}.hz-r{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:12px 4px;border-top:1px dashed #DADDF0;text-decoration:none;color:inherit}'
            '.hz-r span{min-width:0}.hz-r b{display:block;font-weight:500;overflow-wrap:anywhere}.hz-r small{display:block;font-size:12px;color:#5B5F86;overflow-wrap:anywhere}.hz-r em{font-style:normal;font-size:12.5px;color:#4A4FB8;white-space:nowrap}'
            '.hz-sum{font-size:14px;color:#4D5480;margin:0 0 6px}</style>'
            '<div class="gl-hd"><b>AI 해설</b><span>· %d개 회차 · %d문항 해설</span></div>' % (len(rows), tot_ok) +
            '<div class="hz-c">' + ''.join('<button type="button"%s data-f="%s">%s</button>' % (' class="on"' if k == '전체' else '', k, k) for k in kinds) + '</div>'
            '<div id="hz-list">' + ''.join(rows) + '</div>'
            '<p class="note" style="margin-top:10px">해설은 AI가 정답을 모르는 상태로 먼저 풀어 공식 최종정답과 같은 답을 낸 문항만 골라 만들었어요. 그림·표가 빠져 확인하지 못한 문항은 해설 없이 정답만 보여요. 해설은 날마다 늘어나요.</p>'
            '<script>(function(){var bs=document.querySelectorAll(".hz-c button"),rs=document.querySelectorAll(".hz-r");bs.forEach(function(b){b.onclick=function(){bs.forEach(function(x){x.classList.toggle("on",x===b)});var f=b.getAttribute("data-f");'
            'rs.forEach(function(r){r.hidden=!(f==="전체"||r.getAttribute("data-k")===f||r.getAttribute("data-s").indexOf(f)>=0)})}})})();</script></section>')
    a = t.find('<header class="top">'); b = t.find('</section>', t.find('<section class="card tool" id="tool">')) + 10
    t = t[:a] + body + t[b:]
    t = re.sub(r'<details class="gxd">.*?</details>', '', t, flags=re.S)
    title, desc = 'AI 해설 기출 — 공무원·수능 문항별 해설 모음 | 홍라이프 도구', '국가직·지방직 9급, 수능 수학 기출 문항별 AI 해설 모음 — 정답 이유, 다른 선택지, 한 줄 정리, 수학 그래프·단계별 풀이.'
    t = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, t, count=1)
    for k in ('name="description"', 'property="og:description"'):
        t = re.sub(r'(<meta %s content=")[^"]*' % re.escape(k), lambda m: m.group(1) + desc, t, count=1)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title, t, count=1)
    for k in ('<link rel="canonical" href="', '<meta property="og:url" content="'):
        t = re.sub(re.escape(k) + r'[^"]*', lambda m: k + B + '/ipsi/g/haeseol.html', t, count=1)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', '', t, flags=re.S)
    open(os.path.join(root, 'ipsi', 'g', 'haeseol.html'), 'w', encoding='utf-8').write(t)
    print('haeseol hub rows', len(rows), tot_ok)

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
    '/life/yearend-tax.html': NTS, '/life/invest/us-stock-tax.html': NTS, '/life/invest/pension-tax-credit.html': NTS,
    '/life/car-tax-yearly.html': ('위택스(지방세)', 'https://www.wetax.go.kr'),
    '/life/severance-2027.html': ('고용노동부', 'https://www.moel.go.kr'), '/sheet/severance.html': ('고용노동부', 'https://www.moel.go.kr'),
    '/sheet/annual-leave.html': ('고용노동부', 'https://www.moel.go.kr'),
    '/life/min-wage-2027.html': ('최저임금위원회', 'https://www.minimumwage.go.kr'),
    '/sheet/insurance-table.html': ('4대사회보험 정보연계센터', 'https://www.4insure.or.kr'),
    '/sheet/payroll.html': NTS,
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
    if HS and '<loc>%s/ipsi/g/haeseol.html</loc>' % B not in sm:
        sm = sm.replace('</urlset>', '<url><loc>%s/ipsi/g/haeseol.html</loc><lastmod>2026-12-25</lastmod></url>\n</urlset>' % B, 1)
    if '<loc>%s/disclaimer.html</loc>' % B not in sm:
        sm = sm.replace('</urlset>', '<url><loc>%s/disclaimer.html</loc><lastmod>2026-12-25</lastmod></url>\n</urlset>' % B, 1)
    for u in ['/design/screen-light.html', '/life/insta-follow.html', '/life/auction-1st.html', '/life/apt-price.html', '/ipsi/g/fsm.html'] + ['/ipsi/g/fsm/g%d-%d.html' % (g, r) for g in (1, 2, 3) for r in (1, 2, 3)]:
        if os.path.exists(os.path.join(root, u.lstrip('/'))) and '<loc>%s%s</loc>' % (B, u) not in sm:
            sm = sm.replace('</urlset>', '<url><loc>%s%s</loc><lastmod>2026-12-26</lastmod></url>\n</urlset>' % (B, u), 1)
    for u in ['/life/baby-name-rank.html', '/life/kakao-chat-analysis.html', '/life/insta-follow.html']:   # 2026-12-27 새 페이지·제목 바꾼 페이지
        if os.path.exists(os.path.join(root, u.lstrip('/'))):
            if '<loc>%s%s</loc>' % (B, u) not in sm:
                sm = sm.replace('</urlset>', '<url><loc>%s%s</loc><lastmod>2026-12-27</lastmod></url>\n</urlset>' % (B, u), 1)
            else:
                sm = re.sub(r'(<loc>%s</loc>\s*<lastmod>)[^<]*' % re.escape(B + u), r'\g<1>2026-12-27', sm, count=1)
    open(sp, 'w', encoding='utf-8').write(sm)
    print('sitemap urls', n0, '->', sm.count('<url>'))
print('haeseol pages', withhs, '| noindex 기출', len(noidx), '| 출처 칸', nsrc, '| 하단 링크', nfoot)
