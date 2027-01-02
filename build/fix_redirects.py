# -*- coding: utf-8 -*-
"""넘기는 페이지 정리 (2026-12-27) — 배포 맨 끝(prune_pages.py 다음)에 돈다.
1) 합친 도구의 옛 주소(merged_tools.json 'merged')를 사이트 넘김 페이지 형식(noindex + canonical + meta refresh)으로 바꾼다.
2) 사이트 안으로 넘기는 페이지를 모두 찾아
   - 넘김이 2번 이상 이어지면(사슬) 최종 주소로 바로 넘기고
   - 없는 페이지로 넘기면(깨짐) broken_fallback → 가장 가까운 상위 폴더 첫 화면 → 홈 순으로 바꾸고
   - noindex 가 없으면 넣는다.
   계산기 사이트(honglifecalc.com)로 넘기는 옛 주소는 prune_pages.py 가 정한 대로 둔다(일부러 noindex 없음).
3) 내부 링크(메뉴·관련 도구·본문·검색 목록 JSON)가 넘김 주소를 가리키면 최종 주소로 바꾼다.
   같은 페이지에 이미 최종 주소 링크가 있으면 목록 칸(li)·카드 링크는 빼서 같은 도구가 두 번 보이지 않게 한다.
4) 사이트맵·이미지 사이트맵·RSS 에서 넘김 주소를 뺀다.
넘김 페이지 자체는 지우지 않는다(검색·즐겨찾기 유입 보호).
사용: python3 build/fix_redirects.py _site"""
import json, os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, 'merged_tools.json'), encoding='utf-8'))
B = 'https://honglife.co.kr'

# hide_sections.py 가 숨긴 곳으로는 링크를 새로 만들지 않는다
HIDDEN = []
try:
    hs = open(os.path.join(HERE, 'hide_sections.py'), encoding='utf-8').read()
    m = re.search(r'^HIDE = \[([^\]]*)\]', hs, re.M)
    H = re.findall(r"'(\w+)'", m.group(1)) if m else []
    if 'trip' in H:
        HIDDEN.append('/trip/')
    if 'midae' in H:
        HIDDEN.append('/ipsi/midae-review.html')
except OSError:
    pass


def stub(u):
    """사이트 기존 넘김 페이지와 같은 형식 (tpkg 의 born/*.html 등). u = '/경로' 또는 '/경로#칸'"""
    c, _, h = u.partition('#')
    js = '"%s"+location.search+%s' % (B + c, '(location.hash||"#%s")' % h if h else 'location.hash')
    return ('<!doctype html><html><head><meta charset="utf-8"><meta name="robots" content="noindex">'
            '<title>새 주소로 이동했어요</title><link rel="canonical" href="%s">'
            '<meta http-equiv="refresh" content="0; url=%s"><script>location.replace(%s)</script>'
            '</head><body><p>이 페이지는 <a href="%s">새 주소</a>로 옮겼어요.</p></body></html>') % (B + c, B + u, js, B + u)


# ── 1) 합친 도구 옛 주소 → 넘김 페이지 ──
n_merge = 0
for rel, to in CFG.get('merged', {}).items():
    f = os.path.join(root, rel)
    if not os.path.isfile(f):
        continue
    tgt = to.split('#')[0].lstrip('/')
    if not os.path.isfile(os.path.join(root, tgt)):
        print('fix_redirects: target missing, keep page', rel, '->', to); continue
    open(f, 'w', encoding='utf-8').write(stub(to)); n_merge += 1

# ── 2) 넘김 페이지 찾기 ──
META = re.compile(r'<meta[^>]+http-equiv=["\']?refresh["\']?[^>]*content=["\']\s*\d+\s*;\s*url=([^"\'>]+)', re.I)
NOI = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', re.I)

files = set()
for dp, _, fs in os.walk(root):
    for fn in fs:
        if fn.endswith('.html'):
            files.add(os.path.relpath(os.path.join(dp, fn), root).replace(os.sep, '/'))


def resolve(path):
    """'/a/b' 같은 주소 → 실제 파일(rel) 또는 None (GitHub Pages 규칙: .html 생략·폴더 index)"""
    q = path.split('#')[0].split('?')[0].lstrip('/')
    if q == '' or q.endswith('/'):
        c = [q + 'index.html']
    elif q.endswith('.html'):
        c = [q]
    else:
        c = [q + '.html', q + '/index.html']
    for x in c:
        if x in files:
            return x
    return None


def internal(u):
    """넘김 목적지 → ('/path#frag') 또는 None(다른 사이트)"""
    u = u.strip()
    if u.startswith(B):
        u = u[len(B):] or '/'
    elif u.startswith('http://honglife.co.kr'):
        u = u[len('http://honglife.co.kr'):] or '/'
    if re.match(r'^[a-z]+:', u) or u.startswith('//'):
        return None
    return u if u.startswith('/') else None


def url_of(rel):
    return '/' + (rel[:-10] if rel.endswith('index.html') else rel)


red = {}   # rel -> 목적지(내부 '/…')
for rel in files:
    f = os.path.join(root, rel)
    try:
        head = open(f, encoding='utf-8', errors='ignore').read(4000)
    except OSError:
        continue
    m = META.search(head)
    if not m:
        continue
    t = internal(m.group(1))
    if t is not None:
        red[rel] = t


def fallback(t):
    p = t.split('#')[0]
    for pre, to in CFG.get('broken_fallback', {}).items():
        if p.startswith(pre):
            return to
    d = p.rstrip('/').rsplit('/', 1)[0]
    while d:
        if resolve(d + '/'):
            return d + '/'
        d = d.rsplit('/', 1)[0]
    return '/'


def final(rel, depth=0):
    """넘김을 끝까지 따라간 최종 주소와 고친 종류"""
    t = red[rel]
    r = resolve(t)
    if r is None:
        return fallback(t), 'broken'
    if r in red and r != rel and depth < 10:
        f2, _ = final(r, depth + 1)
        if '#' in t and '#' not in f2:
            f2 += '#' + t.split('#', 1)[1]
        return f2, 'chain'
    return t, 'ok'


fixed = {'broken': 0, 'chain': 0, 'noindex': 0}
FINAL = {}
for rel in sorted(red):
    t2, kind = final(rel)
    FINAL[rel] = t2
    f = os.path.join(root, rel)
    s = open(f, encoding='utf-8', errors='ignore').read()
    if kind != 'ok':
        s2 = stub(t2) if len(s) < 6000 else None
        if s2 is None:   # 넘김 + 본문이 긴 페이지는 목적지 주소만 바꾼다
            old = red[rel]
            s2 = s.replace(B + old, B + t2).replace('"' + old + '"', '"' + t2 + '"')
        s = s2; fixed[kind] += 1
    if not NOI.search(s[:4000]):
        s = s.replace('<head>', '<head><meta name="robots" content="noindex">', 1); fixed['noindex'] += 1
    open(f, 'w', encoding='utf-8').write(s)

# 주소 → 최종 주소
U2F = {}
for rel, t in FINAL.items():
    if any(t.startswith(h) for h in HIDDEN):
        continue
    u = url_of(rel)
    alts = {u, '/' + rel}
    if u.endswith('.html'):
        alts.add(u[:-5])
    for a in alts:
        U2F[a] = t
        U2F[B + a] = t


def norm(h):
    if not h:
        return ''
    return h[len(B):] if h.startswith(B + '/') else h


# ── 3) 내부 링크 바꾸기 ──
TOK = re.compile(r'(?:https://honglife\.co\.kr)?(/[^"\'\s<>\\#?]*)')
KEYS = set(k for k in U2F if k.startswith('/'))
HREF = re.compile(r'(href=")([^"#?]*)([?#][^"]*)?(")')
LI = re.compile(r'<li\b[^>]*>(?:(?!</?li\b).)*?</li>', re.S)
ACARD = re.compile(r'<a\b[^>]*\bclass="[^"]*"[^>]*\bhref="([^"#?]*)[^"]*"[^>]*>.*?</a>|<a\b[^>]*\bhref="([^"#?]*)[^"]*"[^>]*\bclass="[^"]*"[^>]*>.*?</a>', re.S)
n_links = n_drop = n_pages = 0
stubs = set(red)
for rel in files:
    if rel in stubs:
        continue
    f = os.path.join(root, rel)
    s = open(f, encoding='utf-8', errors='ignore').read()
    found = set(TOK.findall(s)) & KEYS   # 이 페이지에 나오는 넘김 주소만 (빠르게)
    if not found:
        continue
    have = set(norm(h).split('#')[0] for h in re.findall(r'href="([^"]*)"', s) if norm(h).split('#')[0].split('?')[0] not in U2F)

    def dup(h):
        t = U2F.get(norm(h))
        return t is not None and t.split('#')[0] in have

    def li(m):
        global n_drop
        x = m.group(0)
        hs = re.findall(r'href="([^"#?]*)', x)
        if hs and all(dup(h) for h in hs):
            n_drop += 1
            return ''
        return x
    t = LI.sub(li, s)

    def card(m):
        global n_drop
        h = m.group(1) or m.group(2) or ''
        if dup(h):
            n_drop += 1
            return ''
        return m.group(0)
    t = ACARD.sub(card, t)

    def a(m):
        global n_links
        h = norm(m.group(2))
        if h in U2F:
            n_links += 1
            to = U2F[h]
            q = m.group(3) or ''
            if '#' in to:
                q = ''
            return m.group(1) + to + q + m.group(4)
        return m.group(0)
    t = HREF.sub(a, t)
    # 페이지 안 검색 목록(JS 객체 {"u":"/old"…})
    for u in sorted(found):
        to = U2F[u]
        if ('"' + u + '"') not in t:
            continue
        if to.split('#')[0] in have or ('"u":"%s"' % to.split('#')[0]) in t:
            t = re.sub(r',\{[^{}]*?"(?:u|url)":"%s"[^{}]*\}' % re.escape(u), '', t)
            t = re.sub(r'\{[^{}]*?"(?:u|url)":"%s"[^{}]*\},?' % re.escape(u), '', t)
        else:
            t = t.replace('"u":"%s"' % u, '"u":"%s"' % to).replace('"url":"%s"' % u, '"url":"%s"' % to)
    # 분류 첫 화면의 구조화 데이터(ItemList)·스크립트 속 카드 문자열("<a … href=\"/old\" …>")
    for u in sorted(found):
        to = U2F[u]
        if u not in t:
            continue
        c = to.split('#')[0]
        has = ('"%s' % c) in t or ('"%s%s"' % (B, c)) in t or ('\\"%s\\"' % c) in t
        ld = r'\{"@type":\s*"WebApplication",\s*"name":\s*"[^"]*",\s*"url":\s*"%s"\}' % re.escape(B + u)
        if has:
            t = re.sub(r',\s*' + ld, '', t)
            t = re.sub(ld + r',?\s*', '', t)
            t = re.sub(r',\s*"<a (?:[^"\\]|\\.)*?href=\\"%s\\"(?:[^"\\]|\\.)*"' % re.escape(u), '', t)
            t = re.sub(r'"<a (?:[^"\\]|\\.)*?href=\\"%s\\"(?:[^"\\]|\\.)*",?\s*' % re.escape(u), '', t)
        t = t.replace('"%s%s"' % (B, u), '"%s%s"' % (B, to)).replace('href=\\"%s\\"' % u, 'href=\\"%s\\"' % to)
    if t != s:
        open(f, 'w', encoding='utf-8').write(t); n_pages += 1

# 검색·분류 목록 JSON (assets/**.json): 넘김 주소 항목은 빼고(대표가 이미 있으면) 아니면 주소만 바꾼다
n_json = 0


def clean(o, present):
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if k in U2F:
                to = U2F[k].split('#')[0]
                if to in present or to in o:
                    continue
                out[to] = clean(v, present); continue
            if k in ('u', 'url') and isinstance(v, str) and v in U2F:
                v = U2F[v]
            out[k] = clean(v, present)
        return out
    if isinstance(o, list):
        out = []
        for x in o:
            key = x[0] if isinstance(x, list) and x and isinstance(x[0], str) else (x.get('u') or x.get('url')) if isinstance(x, dict) else x if isinstance(x, str) else None
            if isinstance(key, str) and key in U2F:
                to = U2F[key].split('#')[0]
                if to in present:
                    continue
                if isinstance(x, list):
                    x = [to] + x[1:]
                elif isinstance(x, dict):
                    x = dict(x); x['u' if 'u' in x else 'url'] = to
                else:
                    x = to
            out.append(clean(x, present))
        return out
    return o


for dp, _, fs in os.walk(os.path.join(root, 'assets')):
    for fn in fs:
        if not fn.endswith('.json'):
            continue
        f = os.path.join(dp, fn)
        try:
            raw = open(f, encoding='utf-8').read()
        except (OSError, UnicodeDecodeError):
            continue
        if not (set(TOK.findall(raw)) & KEYS):
            continue
        try:
            o = json.loads(raw)
        except ValueError:
            continue
        present = set(re.findall(r'"(/[^"]+\.html|/[^"]*/)"', raw)) - set(U2F)
        o2 = clean(o, present)
        if o2 != o:
            open(f, 'w', encoding='utf-8').write(json.dumps(o2, ensure_ascii=False, separators=(',', ':'))); n_json += 1

# ── 4) 사이트맵·RSS 에서 넘김 주소 빼기 ──
n_sm = 0
for x in ('sitemap.xml', 'sitemap-images.xml', 'rss.xml'):
    f = os.path.join(root, x)
    if not os.path.isfile(f):
        continue
    s = open(f, encoding='utf-8').read()

    def gone(u):
        global n_sm
        if norm(u.strip()) in U2F or (internal(u) is not None and resolve(internal(u)) in stubs):
            n_sm += 1
            return True
        return False
    t = re.sub(r'<url>\s*<loc>([^<]+)</loc>.*?</url>\s*', lambda m: '' if gone(m.group(1)) else m.group(0), s, flags=re.S)
    t = re.sub(r'<item>(?:(?!</item>).)*?<link>([^<]+)</link>.*?</item>\s*', lambda m: '' if gone(m.group(1)) else m.group(0), t, flags=re.S)
    if t != s:
        open(f, 'w', encoding='utf-8').write(t)

print('fix_redirects: merged %d | internal redirects %d (chain fixed %d, broken fixed %d, noindex added %d) | links rewritten %d, duplicate items dropped %d on %d pages | json %d | sitemap/rss removed %d'
      % (n_merge, len(red), fixed['chain'], fixed['broken'], fixed['noindex'], n_links, n_drop, n_pages, n_json, n_sm))

# ── 마지막) 합친 도구의 옛 페이지 파일은 지운다 (2026-12-27 사용자 요청 "합친 거 없애고 지우고") ──
# 사이트 안 링크·사이트맵·검색 목록은 위에서 이미 대표 주소로 바뀌었다.
# 검색·즐겨찾기로 옛 주소에 들어온 사람은 404.html 이 대표 주소로 바로 보내 준다.
n_del = 0
for rel in CFG.get('merged', {}):
    f = os.path.join(root, rel)
    if os.path.isfile(f):
        os.remove(f); n_del += 1
p404 = os.path.join(root, '404.html')
if os.path.isfile(p404) and CFG.get('merged'):
    mp = {'/' + k: v for k, v in CFG['merged'].items()}
    js = ('<script>(function(){var M=%s,p=location.pathname;if(M[p]){var t=M[p],h=t.indexOf("#");'
          'location.replace(h<0?t+location.search+location.hash:t.slice(0,h)+location.search+(location.hash||t.slice(h)))}})()</script>'
          % json.dumps(mp, ensure_ascii=False))
    s = open(p404, encoding='utf-8').read()
    if 'hl-merged-404' not in s:
        s = s.replace('<head>', '<head><!--hl-merged-404-->' + js, 1) if '<head>' in s else js + s
        open(p404, 'w', encoding='utf-8').write(s)
print('fix_redirects: merged old pages deleted %d (404.html sends old addresses to the new page)' % n_del)
