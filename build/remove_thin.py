"""얇은 자동생성 값 페이지를 _site 에서 '삭제'한다(= GitHub Pages 404). 애드센스 footprint 정리용.
patch_noindex_thin.py 와 같은 THIN 폴더의 개별 값 페이지가 대상.
안전장치:
 - 폴더 첫 화면(index.html)은 남긴다 (허브).
 - sitemap.xml 에 들어 있는 URL은 절대 지우지 않는다 (색인을 노리는 페이지).
소스 묶음(tpkg)은 그대로라, 이 단계만 빼면 원상복구된다.

지운 페이지로 가는 링크 정리 (2026-12-27, prune_pages.py 와 같은 방식 + 허브가 비지 않게):
 - 표 칸·본문 속 링크 → 글자만 남긴다(안쪽 꾸밈 태그는 그대로).
 - 값 칩(a.chip) → 지운 페이지 제목의 답("1인치 = 2.54cm")을 적은 글자 칩으로. 허브가 값 표처럼 그대로 보인다.
 - 이모지 허브 타일 → 누르면 바로 복사되는 타일로(링크만 빠지고 모양·검색은 그대로).
 - '…페이지'·'…모음'처럼 딴 곳으로 가라는 글 링크, ' · '로 이은 링크 줄, 버튼 → 같은 내용을 보여 주는 상위 도구(UP)로.
 - 같은 쪽에 같은 이름의 칸(h2·h3)이 있으면 그 칸으로.
 - 이전/다음 이동 링크, 관련 도구 목록 칸(li)은 뺀다.
 - 허브 안내 글의 '누르면 자세한 페이지로 가요' 같은 문장은 고친다.
 - 사이트맵(*.xml)·검색/분류 JSON·구조화 데이터(JSON-LD)에서도 뺀다.
사용: python3 build/remove_thin.py _site          (지우기 + 링크 정리)
      python3 build/remove_thin.py _site relink   (지우지 않고 링크 정리만 — 뒤 단계가 링크를 다시 넣었을 때)"""
import json, os, re, sys, tempfile

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
RELINK = 'relink' in sys.argv[2:]
HERE = os.path.dirname(os.path.abspath(__file__))
B = 'https://honglife.co.kr'
THIN = ['text/emoji', 'life/length', 'life/weight', 'life/temp', 'life/pyeong', 'life/volume',
        'calendar/worldtime', 'text/romanize', 'text/symbol', 'dev/color', 'dev/mime', 'dev/http',
        'calendar/born', 'calendar/month', 'calendar/after']
# 지운 값 페이지 대신 보낼 상위 도구 (주소, 링크 글자)
UP = {
    'text/emoji': ('/text/emoji.html', '이모지 모음'),
    'text/symbol': ('/text/special-chars.html', '특수문자 모음'),
    'life/length': ('/life/length/', '길이 단위 변환'),
    'life/weight': ('/life/weight/', '무게 단위 변환'),
    'life/temp': ('/life/temp/', '온도 변환'),
    'life/volume': ('/life/volume/', '부피 단위 변환'),
    'life/pyeong': ('/life/pyeong.html', '평 ↔ 제곱미터 변환'),
    'calendar/worldtime': ('/calendar/world-clock.html', '세계 시간·시차 계산'),
    'calendar/month': ('/calendar/holidays.html', '공휴일 달력'),
    'calendar/born': ('/calendar/born/', '출생연도별 나이표'),
    'calendar/after': ('/calendar/date-add.html', '날짜 더하기·빼기'),
    'text/romanize': ('/text/romanize.html', '한글 이름 영문 변환'),
    'dev/color': ('/dev/color.html', '색상 코드 변환'),
    'dev/mime': ('/dev/mime/', 'MIME 타입 목록'),
    'dev/http': ('/dev/http/', 'HTTP 상태 코드 목록'),
}
ANS_CACHE = os.path.join(tempfile.gettempdir(), 'honglife_thin_answers.json')   # relink 때 칩 답을 다시 쓰려고

# ── 1) 지우기 ──
sm_path = os.path.join(root, 'sitemap.xml')
insm = set()
if os.path.isfile(sm_path):
    sm = open(sm_path, encoding='utf-8').read()
    insm = set(re.findall(r'<loc>https://honglife\.co\.kr(/[^<]*)</loc>', sm))
answers = {}
if RELINK and os.path.isfile(ANS_CACHE):
    answers = json.load(open(ANS_CACHE, encoding='utf-8'))
removed = kept_sm = 0
TITLE = re.compile(r'<title>(.*?)</title>', re.S)
for d in THIN:
    dp = os.path.join(root, d)
    if RELINK or not os.path.isdir(dp):
        continue
    for f in os.listdir(dp):
        if not f.endswith('.html') or f == 'index.html':
            continue
        url = '/' + d + '/' + f
        if url in insm:            # 사이트맵에 있으면(색인 대상) 남긴다
            kept_sm += 1
            continue
        try:
            s = open(os.path.join(dp, f), encoding='utf-8', errors='ignore').read(4000)
            m = TITLE.search(s)
            if m:
                t = re.sub(r'\s*\|\s*홍라이프.*$', '', m.group(1)).strip()
                if '? ' in t:      # "1인치는 몇 cm? 1인치 = 2.54cm (화면 가로·세로)" → "1인치 = 2.54cm"
                    a = re.sub(r'\s*\(.*$', '', t.split('? ', 1)[1]).strip()
                    if a:
                        answers[url] = a
            os.remove(os.path.join(dp, f)); removed += 1
        except OSError:
            pass
if not RELINK:
    print('remove_thin: removed', removed, '| kept (in sitemap)', kept_sm)
    try:
        json.dump(answers, open(ANS_CACHE, 'w', encoding='utf-8'), ensure_ascii=False)
    except OSError:
        pass


# ── 2) 지운 페이지로 가는 링크 정리 ──
def folder_of(path):
    """'/text/emoji/1f600.html' 이 지워진 값 페이지면 그 폴더('text/emoji'), 아니면 None"""
    p = path[len(B):] if path.startswith(B) else path
    p = p.split('#')[0].split('?')[0]
    if not p.startswith('/'):
        return None
    q = p.lstrip('/')
    for d in THIN:
        if q.startswith(d + '/'):
            rest = q[len(d) + 1:]
            if rest in ('', 'index.html'):
                return None
            f = rest if rest.endswith('.html') else rest.rstrip('/') + '.html'
            if os.path.isfile(os.path.join(root, d, f)) or os.path.isfile(os.path.join(root, d, rest.rstrip('/'), 'index.html')):
                return None
            return d
    return None


def plain(x):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x)).strip()


A = re.compile(r'<a\b([^>]*?)\bhref="([^"]*)"([^>]*)>(.*?)</a>', re.S)
LI = re.compile(r'<li\b[^>]*>(?:(?!</?li\b).)*?</li>', re.S)
P = re.compile(r'<p\b[^>]*>(?:(?!</?p\b).)*?</p>', re.S)
SCRIPT = re.compile(r'<script\b[^>]*>.*?</script>', re.S | re.I)
LD = re.compile(r'(<script[^>]+application/ld\+json[^>]*>)(.*?)(</script>)', re.S | re.I)
SEP = r'\s*(?:·|\||,)\s*'

# 허브 안내 글 고치기 (페이지, 옛 글 → 새 글). 없으면 그냥 지나간다.
FIX = {
    'text/emoji/index.html': [
        (r'이모지 (\d+)개 페이지 · ', r'이모지 \1개 · '),
        ('이모지를 찾아 누르면 자세한 페이지로 가요.', '이모지를 찾아 누르면 바로 복사돼요.'),
        (r'\s*페이지마다 복사 단추, 코드 포인트 표, 내 글에 넣기 도구가 있어요\.', ''),
        (r'(\d+)개에 하나씩 페이지를 만들었어요', r'\1개를 모았어요'),
        (r'기본 이모지 페이지 안에 표로 모았고, 나라 깃발은 <a href="[^"]*">[^<]*</a>, 숫자·#·\* 키캡은 <a href="[^"]*">[^<]*</a> 한 페이지에 정리했어요\.',
         '기본 이모지 하나로 모았어요. 나라 깃발과 숫자·#·* 키캡까지 분류별로 골라 복사하려면 <a href="/text/emoji.html">이모지 모음</a>을 쓰세요.'),
        ('기본 이모지 페이지 안에 표로 모았고', '기본 이모지 하나로 모았고'),
        (r'\s*Windows·Mac·iPhone·안드로이드에서 이모지를 넣는 방법과 FE0F·ZWJ·피부색 같은 공통 설명은 이모지 입력 방법에 모았어요\.', ''),
        ('각 페이지의 이름과 키워드는', '이름과 키워드는'),
    ],
    'life/pyeong/index.html': [
        (r'(<h3\b[^>]*>(?:평 → ㎡|㎡ → 평)) 페이지(</h3>)', r'\1 환산표\2'),
    ],
    'text/symbol/index.html': [
        ('기호 128개 페이지로 정리했어요', '기호 128개로 정리했어요'),
        ('모음 페이지에서는 기호를 눌러 바로 복사하고, 기호 페이지에서는 코드와 입력 방법, 헷갈리는 문자를 확인해요.',
         '표에서 기호와 코드를 확인하고, 눌러서 바로 복사하려면 <a href="/text/special-chars.html">특수문자 모음</a>을 쓰세요.'),
        ('모음에서 바로 복사하고, 기호별 페이지에서 코드와 입력 방법을 확인하세요.', '용도별 기호와 유니코드 코드를 한눈에 확인하세요.'),
        ('>기호별 페이지<', '>기호별 코드<'),
    ],
    'calendar/worldtime/index.html': [
        (r'도시 이름을 누르면 [^<]*?볼 수 있어요\.', '도시별 지금 시각과 서울과의 시차는 <a href="/calendar/world-clock.html">세계 시간·시차 계산</a>에서 바로 볼 수 있어요.'),
        (r'\s*표의 도시 이름을 누르면 자세한 시차 페이지로 가요\.', ''),
    ],
    'calendar/month/index.html': [
        ('아래 표에서 연도를 누르면 그해 요약, 월을 누르면 그달 달력으로 가요.',
         '달력 모양으로 보려면 <a href="/calendar/holidays.html">공휴일 달력</a>을, 인쇄하려면 <a href="/calendar/print.html">달력 인쇄</a>를 쓰세요.'),
    ],
    'calendar/born/index.html': [
        (r'출생연도를 누르면 만 나이, 띠, 그 연도에 해당하는 학교·법·연금 나이 기준을 볼 수 있어요\.\s*', ''),
        (r'\s*각 페이지에 그해 설날 날짜를 적어 두었어요\.', ''),
    ],
    'calendar/after/index.html': [
        ('각 페이지의 계산기에 원하는 시작일을 넣으면 바로 다시 계산해요.', '위 계산기에 원하는 시작일을 넣으면 바로 다시 계산해요.'),
    ],
    'dev/color/index.html': [
        (r'각 색 페이지에서 [^<]*?볼 수 있어요\.', '다른 색 코드로 바꿔 보려면 <a href="/dev/color.html">색상 코드 변환</a>을 쓰세요.'),
    ],
    'dev/mime/index.html': [
        (r', 각 페이지에 등록 참조, 흔히 쓰는 확장자, 파일 시그니처, Content-Type 헤더와 서버 설정 예를 정리했어요\.',
         '이고, 표에 흔히 쓰는 확장자와 등록 참조를 정리했어요.'),
    ],
    'text/romanize/index.html': [
        (r'\s*각 페이지에는 [^<]*?요\.', ''),
    ],
}

# 허브 스크립트가 지운 값 페이지 주소를 만들어 붙이는 곳 (스크립트 안이라 위 링크 정리로는 안 잡힘)
JSFIX = {
    'calendar/month/index.html': [
        ("<a href=\"/calendar/month/'+y+'-'+HL.pad(m)+'.html\">'+m+'월</a>", "'+m+'월"),
    ],
    'calendar/worldtime/index.html': [
        ("$('#ia').href='/calendar/worldtime/'+c[0]+'.html'", "$('#ia').href='/calendar/world-clock.html'"),
        ('id="ia" href="#">이 도시 자세히</a>', 'id="ia" href="/calendar/world-clock.html">세계 시간·시차 계산</a>'),
    ],
}

# 이모지 허브: 링크 빠진 타일을 누르면 복사
EMOJI_JS = ('<style>.em-rel a[data-cp]{cursor:pointer}.em-rel a[data-cp]:focus-visible{outline:2px solid var(--grass,#5b6cff)}'
            '#em-cp-t{position:fixed;left:50%;bottom:84px;transform:translateX(-50%);background:#2c2f6b;color:#fff;padding:8px 14px;'
            'border-radius:999px;font-size:14px;z-index:99;opacity:0;transition:opacity .2s;pointer-events:none}</style>'
            '<div id="em-cp-t" role="status" aria-live="polite"></div>'
            '<script>(function(){var t=document.getElementById("em-cp-t"),h;function cp(e){var a=e.target.closest&&e.target.closest(".em-rel a[data-cp]");'
            'if(!a)return;if(e.type==="keydown"&&e.key!=="Enter"&&e.key!==" ")return;e.preventDefault();var c=a.querySelector("span").textContent;'
            'function ok(){t.textContent=c+" 복사했어요";t.style.opacity=1;clearTimeout(h);h=setTimeout(function(){t.style.opacity=0},1400)}'
            'if(navigator.clipboard)navigator.clipboard.writeText(c).then(ok,ok);else{var x=document.createElement("textarea");x.value=c;'
            'document.body.appendChild(x);x.select();try{document.execCommand("copy")}catch(_){}x.remove();ok()}}'
            'document.addEventListener("click",cp);document.addEventListener("keydown",cp)})();</script>')

stat = dict.fromkeys(['files', 'unwrap', 'chip', 'tile', 'up', 'drop', 'li', 'anchor', 'xml', 'json', 'ld', 'js'], 0)


def has_dead(o):
    return isinstance(o, str) and o.startswith(('/', B)) and folder_of(o) is not None


def prune_obj(o):
    """JSON(검색·분류·구조화 데이터): 지운 주소를 가리키는 목록 항목을 뺀다. (새 객체, 뺀 수)"""
    n = 0
    if isinstance(o, list):
        out = []
        for x in o:
            if has_dead(x):
                n += 1; continue
            if isinstance(x, dict) and (any(has_dead(v) for v in x.values())
                                        or (isinstance(x.get('item'), dict) and any(has_dead(v) for v in x['item'].values()))):
                n += 1; continue
            if isinstance(x, list) and any(has_dead(v) for v in x):
                n += 1; continue
            y, k = prune_obj(x); n += k; out.append(y)
        if n and out and all(isinstance(x, dict) and 'position' in x for x in out):
            for i, x in enumerate(out, 1):
                x['position'] = i
        return out, n
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if has_dead(k):
                n += 1; continue
            y, c = prune_obj(v); n += c; out[k] = y
        return out, n
    return o, 0


def fix_html(rel, s):
    me = '/' + rel
    selfs = {me}
    if rel.endswith('index.html'):
        selfs.add(me[:-len('index.html')])

    def ld(m):
        try:
            j = json.loads(m.group(2))
        except ValueError:
            return m.group(0)
        j2, n = prune_obj(j)
        if not n:
            return m.group(0)
        stat['ld'] += n
        return m.group(1) + json.dumps(j2, ensure_ascii=False) + m.group(3)
    s = LD.sub(ld, s)
    for a_, b_ in JSFIX.get(rel, []):
        if a_ in s:
            s = s.replace(a_, b_); stat['js'] += 1

    keep = []   # 스크립트 안 문자열은 건드리지 않는다

    def hold(m):
        keep.append(m.group(0)); return '\x00%d\x00' % (len(keep) - 1)
    t = SCRIPT.sub(hold, s)

    n_before = sum(stat[k] for k in ('unwrap', 'chip', 'tile', 'up', 'drop', 'li', 'anchor'))  # noqa
    heads = [(m.group(1), plain(m.group(2))) for m in re.finditer(r'<h[23]\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</h[23]>', t, re.S)]
    is_emoji_hub = rel == 'text/emoji/index.html'

    # (가) 목록 칸: 관련 도구 등 li 안 링크가 모두 지운 페이지면 칸째 뺀다 (이모지 타일·표 안 칸은 남김)
    def li(m):
        x = m.group(0)
        hs = [h for _, h, _, _ in A.findall(x)]
        if hs and all(folder_of(h) for h in hs):
            if (is_emoji_hub and 'data-k=' in x[:80]) or re.search(r'<t[dh]\b', x):
                return x
            stat['li'] += 1
            return ''
        return x
    t = LI.sub(li, t)

    # (나) ' · '로 이은 링크 줄: 지운 링크는 상위 도구 하나로 (이미 있으면 빼기)
    def pline(m):
        x = m.group(0)
        links = A.findall(x)
        if len(links) < 2 or not any(folder_of(h) for _, h, _, _ in links):
            return x
        inner_all = re.sub(r'^<p\b[^>]*>|</p>$', '', x)
        if plain(re.sub(SEP, '', A.sub('', inner_all))):   # 링크만 있는 줄이 아니면 일반 처리로
            return x
        seen = {h.split('#')[0] for _, h, _, _ in links if not folder_of(h)}
        parts = []
        for pre, h, post, inner in links:
            d = folder_of(h)
            if not d:
                parts.append('<a%shref="%s"%s>%s</a>' % (pre, h, post, inner)); continue
            u, lab = UP[d]
            if u in seen or u in selfs:
                stat['drop'] += 1; continue
            seen.add(u); stat['up'] += 1
            parts.append('<a href="%s">%s</a>' % (u, lab))
        if not parts:
            return ''
        return re.match(r'<p\b[^>]*>', x).group(0) + ' · '.join(parts) + '</p>'
    t = P.sub(pline, t)

    # (다) 남은 링크 하나씩
    def a(m):
        pre, h, post, inner = m.groups()
        d = folder_of(h)
        if not d:
            return m.group(0)
        tag = pre + post
        txt = plain(inner)
        u, lab = UP[d]
        cm = re.search(r'\bclass="([^"]*)"', tag)
        cls = cm.group(1) if cm else ''
        if is_emoji_hub and inner.strip().startswith('<span>') and '</span><span>' in inner:
            stat['tile'] += 1
            return '<a role="button" tabindex="0" data-cp title="눌러서 복사">%s</a>' % inner
        if 'chip' in cls.split():
            stat['chip'] += 1
            ans = answers.get(h[len(B):] if h.startswith(B) else h)
            return '<span class="chip chip-v">%s</span>' % (ans or txt)
        if re.search(r'[←→‹›«»]|이전|다음', txt):
            stat['drop'] += 1
            return ''
        if len(txt) >= 2:          # 같은 쪽 안에 같은 이름의 칸이 있으면 그 칸으로
            for hid, ht in heads:
                base = ht.split(' (')[0]
                if ht.startswith(txt) or (len(base) >= 2 and txt.startswith(base)):
                    stat['anchor'] += 1
                    return '<a href="#%s">%s</a>' % (hid, inner)
        btn = re.search(r'\b(btn|button)\b', cls)
        if u not in selfs and (btn or re.search(r'페이지$|모음$|달력$', txt)):
            stat['up'] += 1
            if btn:
                return '<a%shref="%s"%s>%s</a>' % (pre, u, post, lab)
            return '<a href="%s">%s</a>' % (u, lab)
        stat['unwrap'] += 1
        return '<span class="%s">%s</span>' % (cls, inner) if cls else inner
    t = A.sub(a, t)
    if sum(stat[k] for k in ('unwrap', 'chip', 'tile', 'up', 'drop', 'li', 'anchor')) == n_before:
        return s                      # (구조화 데이터·스크립트 고친 것만 남김)                      # 이 쪽에는 지운 페이지 링크가 없었다 — 그대로 둔다

    for pat, rep in FIX.get(rel, []):
        t = re.sub(pat, rep, t)
    t = re.sub(r'<(p|ul)\b(?![^>]*\bid=)[^>]*>\s*</\1>', '', t)   # 비게 된 문단·목록 (스크립트가 채우는 id 있는 칸은 둠)
    if is_emoji_hub and 'data-cp' in t and 'em-cp-t' not in t:
        t = t.replace('</body>', EMOJI_JS + '</body>', 1)
    if 'chip-v' in t and '.chip.chip-v{' not in t:
        t = t.replace('</head>', '<style>.chip.chip-v{cursor:default;background:transparent;border:1px dashed var(--line2,#d6d9ee);color:var(--ink,#222)}</style></head>', 1)
    return re.sub('\x00(\\d+)\x00', lambda m: keep[int(m.group(1))], t)


NEEDLES = tuple('/' + d + '/' for d in THIN)
for dp, dns, fs in os.walk(root):
    dns[:] = [x for x in dns if not x.startswith('.')]
    for fn in fs:
        if not fn.endswith(('.html', '.xml', '.json')):
            continue
        f = os.path.join(dp, fn)
        rel = os.path.relpath(f, root).replace(os.sep, '/')
        try:
            if os.path.getsize(f) > 40_000_000:
                continue
            s = open(f, encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        if not any(x in s for x in NEEDLES):
            continue
        if fn.endswith('.html'):
            t = fix_html(rel, s)
        elif fn.endswith('.xml'):
            def drop(m):
                if folder_of(m.group(1).strip()):
                    stat['xml'] += 1; return ''
                return m.group(0)
            t = re.sub(r'<url>\s*<loc>([^<]+)</loc>.*?</url>\s*', drop, s, flags=re.S)
            t = re.sub(r'<item>(?:(?!</item>).)*?<link>([^<]+)</link>.*?</item>\s*', drop, t, flags=re.S)
        else:
            try:
                j = json.loads(s)
            except ValueError:
                continue
            j2, n = prune_obj(j)
            if not n:
                continue
            stat['json'] += n
            pretty = '\n' in s.strip()[:300]
            t = json.dumps(j2, ensure_ascii=False, indent=1 if pretty else None, separators=None if pretty else (',', ':'))
        if t != s:
            open(f, 'w', encoding='utf-8').write(t); stat['files'] += 1
print('remove_thin links%s: 고친 파일 %d | 글자만 %d · 값 칩 %d · 복사 타일 %d · 상위 도구로 %d · 같은 쪽 칸으로 %d · 뺀 링크 %d · 뺀 목록 칸 %d | 사이트맵 %d · JSON %d · 구조화 %d · 스크립트 %d' % (
    ' (relink)' if RELINK else '', stat['files'], stat['unwrap'], stat['chip'], stat['tile'], stat['up'], stat['anchor'], stat['drop'], stat['li'],
    stat['xml'], stat['json'], stat['ld'], stat['js']))
