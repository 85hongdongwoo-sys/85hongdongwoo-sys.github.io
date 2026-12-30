# -*- coding: utf-8 -*-
"""카테고리 개편 1단계 (2026-12-20): 기출(/ipsi/)과 같은 틀을 다른 카테고리에.
  hub    : 카테고리 첫 화면(/office/) 만들기 + 사이트맵 — 유사도 검사(simgate) 전에 돌린다
  inject : 그 카테고리 도구 페이지에 칩 줄·사이드바 자리·새 창(?w=1) 준비 — 본문 보강(deep2) 뒤에 돌린다
사이드바·다음 단계 카드·새 창 접기는 /assets/cx/cx.js 가 그린다(유사도 검사 본문에 안 들어감).
사용: python3 build/cx/gen_cx.py hub _site / python3 build/cx/gen_cx.py inject _site"""
import hashlib, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cats import CATS, NEW_NAMES, HUBS  # noqa: E402
from seo_cats import render as seo_render  # noqa: E402

mode, root = sys.argv[1], sys.argv[2]
B = 'https://honglife.co.kr'
E = lambda s: html.escape(s or '', quote=True)
APPS = json.load(open(os.path.join(HERE, 'apps.json'), encoding='utf-8'))          # 주소 → [앱 이름, 한 줄, 그림, 색1, 색2]
GBASE = json.load(open(os.path.join(HERE, 'glyph_base.json'), encoding='utf-8'))   # 메인 앱 그림
GNAMED = json.load(open(os.path.join(HERE, 'glyph_named.json'), encoding='utf-8')) # 겹치지 않게 새로 그린 그림(앱 이름 기준)
STATIC_N = 24
PAL = [  # 채도·밝기를 고루 섞은 색 (선명 · 진한 · 차분 · 밝은)
    ('#3182F6', '#14286A'), ('#EF4444', '#991B1B'), ('#F97316', '#9A3412'), ('#EC4899', '#9D174D'), ('#A855F7', '#6B21A8'), ('#14B8A6', '#115E59'),
    ('#1E3A8A', '#0B1A4A'), ('#7F1D1D', '#450A0A'), ('#4C1D95', '#2E1065'), ('#134E4A', '#042F2E'), ('#831843', '#500724'), ('#3730A3', '#1E1B4B'),
    ('#64748B', '#334155'), ('#8B7E74', '#5B4F47'), ('#7C8BA1', '#4A5568'), ('#9A7B9C', '#5E4A60'), ('#6B8E8E', '#3F5F5F'), ('#A1887F', '#6D4C41'),
    ('#F472B6', '#DB2777'), ('#60A5FA', '#2563EB'), ('#FDA4AF', '#E11D48'), ('#C084FC', '#9333EA'), ('#FB923C', '#EA580C'), ('#38BDF8', '#0284C7'),
    ('#F87171', '#DC2626'), ('#818CF8', '#4F46E5'), ('#2DD4BF', '#0D9488'), ('#E879F9', '#A21CAF')]


def fpath(u):
    return os.path.join(root, u.lstrip('/') + ('index.html' if u.endswith('/') else ''))


def read(u):
    p = fpath(u)
    return open(p, encoding='utf-8', errors='ignore').read() if os.path.isfile(p) else None


def meta(s):
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    d = re.search(r'<meta name="description" content="([^"]*)"', s)
    h = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    title = html.unescape(t.group(1)).split(' | ')[0].strip() if t else ''
    h1 = re.sub(r'<[^>]+>', '', h.group(1)).strip() if h else title
    return title, html.unescape(d.group(1)) if d else '', h1


def short(title):
    n = re.split(r'\s[\(—–-]\s?|\s\(|,\s|\s·\s|\s\|\s', title)[0].strip()
    rest = title[len(n):].strip(' ()—–-,·|')
    return n, rest


def label(title):
    """분류 줄에 쓸 짧고 쉬운 이름: '이력서 만들기' → '이력서'"""
    n = re.sub(r'\([^)]*\)', '', short(title)[0]).strip()
    for _ in range(2):
        n = re.sub(r'\s*(양식 작성|양식 만들기|수식 만들기|만들기|양식|작성|도우미|무료)$', '', n).strip()
    return n or short(title)[0]


def tools_of(cat):
    """그 카테고리 페이지(이동 페이지·목록 페이지 제외). 다른 폴더에서 빌려 오는 것(extra)·빼는 것(exclude) 반영"""
    out, seen = [], set(cat.get('exclude', []))
    def add(u, label):
        if u in seen:
            return
        s = read(u)
        if not s or 'http-equiv="refresh"' in s.lower() or '<title>' not in s:
            return
        title, desc, h1 = meta(s)
        seen.add(u)
        out.append({'u': u, 'c': cat.get('override', {}).get(u, label), 'title': title, 'desc': desc})
    dirs = list(cat['dirs'].items()) + list(cat.get('subdirs', {}).items())
    for d, label in dirs:
        base = os.path.join(root, d)
        if not os.path.isdir(base):
            continue
        for fn in sorted(os.listdir(base)):
            if fn.endswith('.html') and fn != 'index.html':
                add('/%s/%s' % (d, fn), label)
    for u, label in cat.get('extra', []):
        add(u, label)
    for u, nm, one, label in cat.get('anchors', []):  # 한 페이지 안의 탭(#)을 도구 하나로
        if u in seen or not read(u.split('#')[0]):
            continue
        seen.add(u)
        out.append({'u': u, 'c': label, 'title': '%s (%s)' % (nm, one), 'desc': one, 'nm': nm})
    if False and cat['key'] == 'office' and os.path.isfile(fpath('/shorts/')):
        title, desc, _ = meta(read('/shorts/'))
        seen.add('/shorts/')
        out.append({'u': '/shorts/', 'c': '디자인', 'title': '쇼츠 만들기 (영상 → 세로 쇼츠, 자동 자막)', 'desc': desc})
    first = cat.get('first') or []
    if first:  # 추천순 맨 앞에 둘 도구
        out.sort(key=lambda t: first.index(t['u']) if t['u'] in first else len(first))
    return out


def auto_rows(cat, tools):
    """분류 줄을 따로 정하지 않은 카테고리: 분류마다 앞쪽 도구 10개"""
    rows = []
    for f in cat['filters']:
        us = [t['u'] for t in tools if t['c'] == f]
        pin = cat.get('pin', {}).get(f, [])
        us.sort(key=lambda u: (0 if u in APPS else 1 if u in pin else 2, pin.index(u) if u in pin else 0, u))
        if us:
            rows.append((f, [(None, us[:10])]))
    return rows


def name_of(t):
    if t.get('nm'):
        return t['nm'], t['desc']
    a = APPS.get(t['u'])
    if a:
        return a[0], short(t['title'])[0]
    if t['u'] in NEW_NAMES:
        return NEW_NAMES[t['u']], short(t['title'])[0]
    n, rest = short(t['title'])
    return n, rest or (t['desc'][:40] + ('…' if len(t['desc']) > 40 else ''))

# ---- 아직 그림이 없는 도구: 도구 종류(바탕 그림) + 하는 일(오른쪽 아래 표시) + 색으로 겹치지 않게 그린다 ----
_W = '#fff'
def _p(d, w=3.2): return '<path d="%s" fill="none" stroke="#fff" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (d, w)
def _r(x, y, w, h, r=3, c=_W): return '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>' % (x, y, w, h, r, c)
BASES = {
 'doc': _r(13, 9, 26, 34) + _p('M19 19h14M19 26h14M19 33h9', 2.4).replace('#fff', 'C1'),
 'sheet': _r(10, 11, 32, 30, 3) + _p('M10 21h32M10 31h32M21 11v30M32 11v30', 1.6).replace('#fff', 'C1'),
 'pdf': _r(13, 9, 26, 34) + '<text x="26" y="31" text-anchor="middle" font-size="9.5" font-weight="900" fill="C1" font-family="system-ui,sans-serif">PDF</text>',
 'hwp': _r(13, 9, 26, 34) + '<text x="26" y="32" text-anchor="middle" font-size="12" font-weight="900" fill="C1" font-family="system-ui,sans-serif">한</text>',
 'img': _r(9, 13, 34, 26, 4) + '<path d="M14 34l7-9 5 6 4-4 7 7z" fill="C1"/><circle cx="34" cy="20" r="3" fill="C1"/>',
 'vid': _r(9, 14, 34, 24, 4) + '<path d="M22 20v12l10-6z" fill="C1"/>',
 'aud': _p('M12 26v4M18 20v16M24 14v28M30 20v16M36 23v10M42 26v4', 3.2),
 'zip': _r(12, 12, 28, 30, 3) + _p('M26 12v8M26 22v4M26 28v4', 2.4).replace('#fff', 'C1') + _r(22, 32, 8, 6, 2, 'C1'),
 'txt': '<text x="26" y="36" text-anchor="middle" font-size="24" font-weight="900" fill="#fff" font-family="system-ui,sans-serif">가</text>',
 'qr': _r(10, 10, 12, 12, 2) + _r(30, 10, 12, 12, 2) + _r(10, 30, 12, 12, 2) + _r(30, 30, 5, 5, 1) + _r(37, 37, 5, 5, 1),
 'chart': _r(12, 28, 7, 14, 2) + _r(23, 20, 7, 22, 2) + _r(34, 12, 7, 30, 2),
 'gov': '<path d="M26 8l18 9H8z" fill="#fff"/>' + _r(11, 19, 5, 18, 1) + _r(19, 19, 5, 18, 1) + _r(28, 19, 5, 18, 1) + _r(36, 19, 5, 18, 1) + _r(8, 39, 36, 5, 1),
 'shop': '<path d="M10 20l4-10h24l4 10z" fill="#fff"/>' + _r(12, 22, 28, 20, 2) + _r(22, 30, 8, 12, 1, 'C1'),
 'pen': '<path d="M12 40l4-12 18-18 8 8-18 18z" fill="#fff"/><path d="M12 40l4-12 8 8z" fill="C1"/>',
 'cube': '<path d="M26 8l16 9v18l-16 9-16-9V17z" fill="#fff"/><path d="M26 26l16-9M26 26v18M26 26L10 17" stroke="C1" stroke-width="2" fill="none"/>',
 'cal': _r(10, 12, 32, 30, 4) + _r(10, 12, 32, 8, 4, 'C1') + _p('M18 8v8M34 8v8', 3),
 'heart': '<path d="M26 44S8 33 8 20a9 9 0 0 1 18-4 9 9 0 0 1 18 4c0 13-18 24-18 24z" fill="#fff"/>' + _p('M14 25h7l3-6 5 11 3-5h7', 2.4).replace('#fff', 'C1'),
 'law': _p('M26 10v30M12 16h28M10 28l4-12 4 12M34 28l4-12 4 12', 2.8) + _r(18, 40, 16, 4, 2),
 'clock': '<circle cx="26" cy="27" r="16" fill="#fff"/>' + _p('M26 27V18M26 27l7 4', 3).replace('#fff', 'C1'),
 'game': _r(8, 16, 36, 22, 10) + _p('M16 27h8M20 23v8', 2.6).replace('#fff', 'C1') + '<circle cx="33" cy="25" r="2.4" fill="C1"/><circle cx="37" cy="30" r="2.4" fill="C1"/>',
 'brain': '<path d="M20 12a8 8 0 0 0-8 8 7 7 0 0 0 0 12 8 8 0 0 0 8 8h12a8 8 0 0 0 8-8 7 7 0 0 0 0-12 8 8 0 0 0-8-8z" fill="#fff"/>' + _p('M26 13v27M19 22h7M26 30h7', 2.2).replace('#fff', 'C1'),
 'moon': '<path d="M31 10a16 16 0 1 0 12 25A13 13 0 0 1 31 10z" fill="#fff"/><circle cx="38" cy="14" r="2" fill="#fff"/>',
 'car': '<path d="M8 30l5-11h26l5 11v8H8z" fill="#fff"/><circle cx="16" cy="38" r="4" fill="C1"/><circle cx="36" cy="38" r="4" fill="C1"/>',
 'pin': '<path d="M26 8c-8 0-13 6-13 13 0 10 13 23 13 23s13-13 13-23c0-7-5-13-13-13z" fill="#fff"/><circle cx="26" cy="21" r="5" fill="C1"/>',
 'ai': '<path d="M24 8l4 10 10 4-10 4-4 10-4-10-10-4 10-4z" fill="#fff"/><path d="M38 30l2 5 5 2-5 2-2 5-2-5-5-2 5-2z" fill="#fff" opacity=".8"/>',
 'code': _p('M18 16l-9 10 9 10M34 16l9 10-9 10M29 12l-6 28', 3),
 'globe': '<circle cx="26" cy="26" r="16" fill="#fff"/>' + _p('M10 26h32M26 10c-6 6-6 26 0 32M26 10c6 6 6 26 0 32', 2).replace('#fff', 'C1'),
 'chip': _r(14, 14, 24, 24, 4) + _r(20, 20, 12, 12, 2, 'C1') + _p('M19 8v6M26 8v6M33 8v6M19 38v6M26 38v6M33 38v6M8 19h6M8 26h6M8 33h6M38 19h6M38 26h6M38 33h6', 2),
 'book': '<path d="M10 12h13a5 5 0 0 1 5 5v25a4 4 0 0 0-4-4H10z" fill="#fff"/><path d="M42 12H31a5 5 0 0 0-5 5v25a4 4 0 0 1 4-4h12z" fill="#fff" opacity=".8"/>',
 'home': '<path d="M26 9l18 15v20H8V24z" fill="#fff"/>' + _r(21, 30, 10, 14, 1, 'C1'),
}
MARKS = [('합치|합하|이어 붙|모으', 'plus'), ('나누|분할|쪼개|자르|자름', 'cut'), ('압축|용량|줄이', 'down'), ('풀기|해제|꺼내|추출|뽑', 'up'), ('변환|바꾸|→|에서', 'right'),
 ('잠금|암호', 'lock'), ('서명|도장', 'sign'), ('삭제|지우|제거', 'x'), ('회전|돌리|뒤집', 'rot'), ('여백|크기|규격|맞추', 'frame'), ('찾|검색|비교', 'find'),
 ('편집|고치|수정', 'edit'), ('보기|뷰어|미리', 'eye'), ('글자 수|세기|개수|통계', 'hash'), ('번호|순서|순위', 'bars'), ('색|컬러', 'drop'), ('워터마크|넣기|붙이', 'tri'),
 ('인쇄|출력', 'print'), ('수식|계산|합계', 'eq'), ('차트|그래프', 'dia'), ('정리|정렬', 'lines'), ('복구|살리', 'heart'), ('만들|생성|작성', 'star'), ('양식|서식', 'sq')]
# 오른쪽 아래 작은 표시 — 글자 없이 그림만 (흰 동그라미 안, 색은 C1)
_B = lambda d, w=2.2: '<path d="%s" fill="none" stroke="C1" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (d, w)
_F = lambda d: '<path d="%s" fill="C1"/>' % d
BADGE = {'plus': _B('M43 38v10M38 43h10'), 'cut': _B('M38 48l10-10M38 38l3 3', 2) + '<circle cx="39" cy="47" r="1.8" fill="C1"/>', 'down': _B('M43 38v9M39 44l4 4 4-4'),
         'up': _B('M43 48v-9M39 42l4-4 4 4'), 'right': _B('M38 43h9M44 39l4 4-4 4'), 'lock': _F('M39 42h8v6h-8z') + _B('M40.5 42v-2a2.5 2.5 0 0 1 5 0v2', 1.6),
         'sign': _B('M38 47c2-4 3 1 5-2s3 1 5-1', 1.8), 'x': _B('M39 39l8 8M47 39l-8 8'), 'rot': _B('M47 42a4.5 4.5 0 1 1-1.5-3.4M47 37.5v3h-3', 1.8),
         'frame': _B('M38.5 38.5h9v9h-9z', 1.8), 'find': _B('M42 42m-3.2 0a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0M44.5 44.5l3 3', 1.8),
         'edit': _B('M39 47l1-3 6-6 2 2-6 6z', 1.6), 'eye': _B('M37.5 43c2.5-4 8.5-4 11 0-2.5 4-8.5 4-11 0z', 1.6) + '<circle cx="43" cy="43" r="1.6" fill="C1"/>',
         'hash': _B('M41 38.5l-1 9M46 38.5l-1 9M38.5 41.5h9M38 45h9', 1.5), 'bars': _F('M38.5 44h2.4v4h-2.4zM41.8 41h2.4v7h-2.4zM45.1 38.5h2.4v9.5h-2.4z'),
         'drop': _F('M43 37.5c3 3.5 4.5 5.5 4.5 7.3a4.5 4.5 0 0 1-9 0c0-1.8 1.5-3.8 4.5-7.3z'), 'tri': _F('M43 38l5 9h-10z'),
         'print': _F('M39.5 41h7v4h-7z') + _B('M40.5 41v-2.5h5V41M40.5 45v2.5h5V45', 1.4), 'eq': _B('M38.5 41h9M38.5 45h9'), 'dia': _F('M43 37.5l5.5 5.5-5.5 5.5-5.5-5.5z'),
         'lines': _B('M38.5 39.5h9M38.5 43h9M38.5 46.5h6', 1.6), 'heart': _F('M43 48s-5-3-5-6.2a2.7 2.7 0 0 1 5-1.4 2.7 2.7 0 0 1 5 1.4c0 3.2-5 6.2-5 6.2z'),
         'star': _F('M43 37.5l1.7 3.5 3.8.5-2.8 2.6.7 3.8-3.4-1.8-3.4 1.8.7-3.8-2.8-2.6 3.8-.5z'), 'sq': _F('M39.5 39.5h7v7h-7z'),
         'dot': '<circle cx="43" cy="43" r="3.2" fill="C1"/>', 'ring': '<circle cx="43" cy="43" r="3.4" fill="none" stroke="C1" stroke-width="1.8"/>',
         'half': _F('M43 38.5a4.5 4.5 0 0 1 0 9z'), 'two': '<circle cx="40.5" cy="43" r="2" fill="C1"/><circle cx="45.5" cy="43" r="2" fill="C1"/>'}
_used = set()
def auto_logo(u, title, h):
    d = u.split('/')[1]
    t = title
    DIRB = {'calendar': 'cal', 'medical': 'heart', 'legal': 'law', 'test': 'brain', 'game': 'game', 'games': 'game', 'saju': 'moon', 'car': 'car', 'drive': 'pin', 'trip': 'pin',
            'ai': 'ai', 'dev': 'code', 'net': 'globe', 'driver': 'chip', 'study': 'book', 'life': 'home'}
    if re.search('타이머|시계|알람|뽀모도로', t):
        b0 = 'clock'
    elif re.search('퍼즐|게임|지뢰|스도쿠|오목|체스|2048|스네이크|빙고|미로|주사위|사다리|룰렛|로또|뽑기', t):
        b0 = 'game'
    else:
        b0 = DIRB.get(d)
    base = b0 or ('hwp' if 'HWP' in t or '한글 파일' in t else 'pdf' if d == 'pdf' else 'sheet' if d in ('excel', 'sheet') else
            'vid' if re.search('영상|동영상|비디오|GIF|움짤|쇼츠', t) else 'aud' if re.search('오디오|MP3|소리|음성|음량|노래|녹음|BPM|코드|튜너|메트로놈|MIDI|드럼|피아노|기타', t) else
            'zip' if re.search('ZIP|압축|7z|RAR|TAR|GZ', t) else 'qr' if d == 'qr' or 'QR' in t or '바코드' in t else 'chart' if re.search('차트|그래프', t) else
            'img' if d == 'image' or re.search('사진|이미지|PNG|JPG|WEBP', t) else 'txt' if d == 'text' else 'gov' if d == 'gov' else 'shop' if d == 'shop' else
            'cube' if '3D' in t or 'STL' in t else 'pen' if d == 'design' else 'cal' if '달력' in t or '일정' in t else 'doc')
    marks = [m for k, m in MARKS if re.search(k, t)][:1] or ['', 'dot', 'ring', 'half', 'two', 'sq', 'tri', 'dia']  # 하는 일을 모르면 표시 없이, 겹치면 무늬만 바꿈
    found = None
    for mk in marks:
        for k in range(len(PAL)):
            c = PAL[(h + k) % len(PAL)]
            if (base, mk, c) not in _used:
                found = (mk, c); break
        if found:
            break
    if not found:
        found = (marks[-1], PAL[h % len(PAL)])
    mark, c = found
    _used.add((base, mark, c))
    badge = ('<circle cx="43" cy="43" r="9" fill="#fff"/>' + BADGE[mark]) if mark else ''
    return c, BASES[base] + badge


def logo(t, nm, s=42):
    """앱 로고: 바탕은 CSS 그라데이션(가볍게), 그림은 겹치지 않게 그린 것 · 메인 앱 그림, 없으면 이름 두 글자"""
    a = APPS.get(t['u'])
    h = int(hashlib.md5(t['u'].encode()).hexdigest()[:6], 16)
    c1, c2 = (a[3], a[4]) if a else PAL[h % len(PAL)]
    g = GNAMED.get(nm) or (GBASE.get(a[2]) if a else None)
    if not g:
        (c1, c2), g = auto_logo(t['u'], t['title'], h)
    if g:
        inner = '<svg width="%d" height="%d" viewBox="0 0 56 56" aria-hidden="true">%s</svg>' % (s, s, g.replace('C1', c2))
    else:  # 아직 그림을 안 그린 도구: 이름 두 글자 (나중에 하나씩 그림으로 바꾼다)
        inner = E(re.sub(r'[^\w가-힣]', '', short(t['title'])[0])[:2] or '도구')
    return '<span class="lg" style="background:linear-gradient(135deg,%s,%s)">%s</span>' % (c1, c2, inner)


def recent_guides():
    """매일 붙는 도움말 글(build/today/posts) — 새로 보강된 도구"""
    pd = os.path.join(HERE, '..', 'today', 'posts')
    out = []
    for fn in sorted(os.listdir(pd), reverse=True) if os.path.isdir(pd) else []:
        if not fn.endswith('.html'):
            continue
        m = re.match(r'<!--meta (\{.*?\}) -->', open(os.path.join(pd, fn), encoding='utf-8').read(), re.S)
        if m:
            j = json.loads(m.group(1))
            out.append([j.get('tool', ''), re.sub(r'<[^>]+>', '', j.get('h1', '')), fn[:10]])
    return out


def build_json(cat, tools):
    by = {t['u']: t for t in tools}
    nm = {t['u']: name_of(t)[0] for t in tools}
    bundles = []
    for title, us in cat['bundles']:
        us = [u for u in us if u in by]
        if len(us) >= 2:
            bundles.append({'t': title, 's': [[u, nm[u], short(by[u]['title'])[0]] for u in us]})
    rg = [[g[0], nm.get(g[0], ''), g[2]] for g in recent_guides() if g[0] in by][:10]
    same = {}
    for t in tools:
        same.setdefault(t['c'], []).append([t['u'], nm[t['u']]])
    j = {'key': cat['key'], 'url': cat['url'], 'name': cat['name'], 'grid': cat['grid'], 'acc': cat['acc'], 'month': cat['month'],
         'chips': cat['chips'], 'bundles': bundles, 'recent': rg, 'cats': {t['u']: t['c'] for t in tools}, 'same': same, 'hubs': HUBS}
    os.makedirs(os.path.join(root, 'assets', 'cx'), exist_ok=True)
    open(os.path.join(root, 'assets', 'cx', cat['key'] + '.json'), 'w', encoding='utf-8').write(json.dumps(j, ensure_ascii=False, separators=(',', ':')))


def asset_v():
    h = hashlib.md5()
    for f in ('cx.js', 'cx.css'):
        p = os.path.join(root, 'assets', 'cx', f)
        if os.path.isfile(p):
            h.update(open(p, 'rb').read())
    for c in CATS:
        p = os.path.join(root, 'assets', 'cx', c['key'] + '.json')
        if os.path.isfile(p):
            h.update(open(p, 'rb').read())
    return h.hexdigest()[:8]


def gx_v():
    h = hashlib.md5()
    for f in ('sb.js', 'gx.css', 'sb.json'):
        p = os.path.join(root, 'assets', 'gx', f)
        if os.path.isfile(p):
            h.update(open(p, 'rb').read())
    return h.hexdigest()[:8]


EARLY = '<script>if(/[?&]w=1(&|$)/.test(location.search))document.documentElement.classList.add("cx-w");</script>'


def heads(V):
    return ('<link rel="stylesheet" href="/assets/gx/gx.css?v=%s"><link rel="stylesheet" href="/assets/cx/cx.css?v=%s">' % (gx_v(), V))


def nav_html(cat, by):
    """기출처럼 맨 위 전체 폭: 검색칸 + 분류 줄 (<nav> 라 유사도 검사 본문에 안 들어감)"""
    rows = ''
    for rname, groups in (cat.get('rows') or auto_rows(cat, list(by.values()))):
        items = ''
        for g, us in groups:
            links = ''.join('<a href="%s">%s</a>' % (u, E(label(by[u]['title']))) for u in us if u in by)
            if links:
                items += ('<i class="gxn-g">%s</i>' % E(g) if g else '') + links
        if items:
            rows += '<div class="gxn-r"><b>%s</b><div class="gxn-s">%s</div></div>' % (E(rname), items)
    return ('<nav class="gxn" id="cxn" aria-label="%s 분류"><div class="gxn-q"><b><a href="%s">%s</a></b><input class="gxn-in" id="cxq" type="search" autocomplete="off" placeholder="도구 검색 (%s)" aria-label="도구 검색"></div>'
            '<div class="gxn-res" id="cxres"></div>%s</nav><!--cxn-end-->') % (E(cat['name']), cat['url'], E(cat['name']), E(cat['q']), rows)


def hub(cat, only=None):
    tools = tools_of(cat)
    allby = {t['u']: t for t in tools}
    if only:  # 옛 분류 첫 화면(/excel/ 등): 주소·제목은 그대로, 틀·사이드바는 카테고리와 같게, 목록은 그 폴더 도구만
        old = read(only['url'])
        o_title, o_desc, o_h1 = meta(old)
        o_t = re.search(r'<title>(.*?)</title>', old, re.S)
        o_lead = re.search(r'<p class="lead"[^>]*>(.*?)</p>', old, re.S)
        o_intro = html.unescape(re.sub(r'<[^>]+>', '', o_lead.group(1))).strip() if o_lead else ''
        if not o_intro:  # 설명이 중간에 끊긴 경우 마지막 문장까지만
            k = max(o_desc.rfind('.'), o_desc.rfind('요'))
            o_intro = o_desc[:k + 1] if k > 20 else o_desc
        tools = [t for t in tools if t['u'].startswith(only['url'])]
        if not tools:
            return
        cat = dict(cat, url=only['url'], title=html.unescape(o_t.group(1)).strip() if o_t else cat['title'],
                   desc=o_desc or cat['desc'], intro=o_intro or cat['intro'], sub=o_h1 or o_title, guide=None)
    else:
        build_json(cat, tools)
    V = asset_v()
    tpl = None
    for u in ('/doc/estimate.html', '/doc/resume.html', '/pdf/merge.html'):
        tpl = read(u)
        if tpl and '<main' in tpl:
            break
    if not tpl:
        print('cx hub: no template'); return
    i, j = tpl.find('<main'), tpl.rfind('</main>') + len('</main>')
    head, tail = tpl[:i], tpl[j:]
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    head = re.sub(r'<meta\s+name="robots"[^>]*>', '', head)
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(cat['title']), head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % E(cat['desc']), head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s%s">' % (B, cat['url']), head, count=1)
    head = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s%s">' % (B, cat['url']), head)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % E(cat['title']), head, count=1)
    head = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % E(cat['desc']), head, count=1)
    head = re.sub(r'<link rel="alternate" hreflang[^>]*>', '', head)
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': cat['name'] + ' 도구', 'url': B + cat['url'], 'description': cat['desc'],
          'hasPart': [{'@type': 'WebApplication', 'name': short(t['title'])[0], 'url': B + t['u']} for t in tools[:60]]}
    head = head.replace('</head>', '<script type="application/ld+json">%s</script>%s</head>' % (json.dumps(ld, ensure_ascii=False), heads(V)), 1)
    # 꼬리: 바닥글 + 공통 스크립트(hl.js 앞뒤 인라인)까지만. 도구 전용 스크립트는 뺀다
    fm = re.search(r'<footer class="site">.*?</footer>', tail, re.S)
    scripts = re.findall(r'<script[^>]*>.*?</script>', tail, re.S)
    keep, st = [], 0
    for sc in scripts:
        if st == 0 and 'src="/assets/js/hl.js' in sc:
            keep.append(sc); st = 1; continue
        if st == 0 and 'src=' not in sc:
            keep.append(sc); continue
        if st == 1:
            if 'src=' not in sc:
                keep.append(sc)
            break
    tail = '\n' + (fm.group(0) if fm else '') + '\n' + '\n'.join(keep) + '\n<script src="/assets/cx/cx.js?v=%s" defer></script>\n</body>\n</html>\n' % V
    by = {t['u']: t for t in tools}
    pri = {}
    for u in (cat.get('first') or []):  # 추천 맨 앞 (cats.py 'first')
        pri.setdefault(u, len(pri))
    for _, groups in (cat.get('rows') or auto_rows(cat, tools)):
        for _, us in groups:
            for u in us:
                pri.setdefault(u, len(pri))
    tools = sorted(tools, key=lambda t: (pri.get(t['u'], 10000 + (0 if t['u'] in APPS else 5000)), t['u']))
    li = ''
    rest = []
    for n, t in enumerate(tools):
        nm, ds = name_of(t)
        one = ('<a class="gxh-i cx-i" href="%s" data-c="%s" data-k="%s">%s<span><b>%s</b> <span class="ar">→</span> %s <em>▶ 바로 쓰기</em></span><span class="fm">%s</span></a>' % (
            t['u'], E(t['c']), E(nm + ' ' + t['title']), logo(t, nm), E(nm), E(ds), E(t['c'])))
        # 처음 화면 몫만 글로 두고 나머지는 목록 자료로(화면에서 바로 펼침) — 기존 분류 모음과 글이 겹치지 않게
        if n < STATIC_N:
            li += one
        else:
            rest.append(one)
    if rest:
        li += '<script type="application/json" id="cxld">%s</script>' % json.dumps(rest, ensure_ascii=False).replace('</', '<\\/')
    rg = recent_guides()
    new = next(((u, h) for u, h, _ in rg if u in by), None)
    flt = ''.join('<button type="button" data-f="%s">%s</button>' % (E(f), E(f)) for f in cat['filters'] if any(t['c'] == f for t in tools))
    if cat.get('sub'):
        crumb = '<a href="%s">%s</a> › %s' % (HUBURL[cat['key']], E(cat['name']), E(cat['sub']))
        h1 = E(cat['sub'])
    else:
        crumb, h1 = E(cat['name']), E(cat['name']) + ' <b>도구</b>'
    main = ('<main class="wrap wide cx-hub" data-cat="%s">'
            '<header class="top hub"><p class="crumb"><a href="/">홈</a> › %s</p><h1>%s</h1><p class="lead">%s</p></header>'
            '%s'
            '<section class="card" id="cx-list">%s'
            '<div class="gxh-t" id="cxf"><button type="button" class="on" data-f="">전체</button>%s<span style="flex:1"></span>'
            '<span class="cx-srt" id="cxs"><button type="button" class="on" data-s="0">추천순</button><button type="button" data-s="1">가나다순</button></span></div>'
            '<div class="gxh-l" id="cxl">%s</div><p class="gxh-none" id="cxnone">이 분류 도구는 준비 중이에요. 도구 요청을 남기면 먼저 만들어요.</p><div class="cx-pg" id="cxpg"></div></section>'
            '%s</main>') % (cat['key'], crumb, h1, E(cat['intro']), nav_html(cat, allby),
                          ('<a class="gxh-b" href="%s"><b>새로 보강된 도구</b> · %s ▶</a>' % (new[0], E(new[1]))) if new else '', flt, li,
                          ('<section class="card cx-guide"><h2>%s 도구 쓰는 법</h2>%s</section>' % (E(cat['name']), ''.join('<p>%s</p>' % E(x) for x in cat['guide']))) if cat.get('guide') else '')
    page = hub_look(head + main + tail, cat)
    # 검색 설명글 (2026-12-30): 출처 줄은 머리말 아래, 목차·섹션·자주 묻는 질문은 도구 목록 아래(도구가 먼저 보이게)
    seo = None if cat.get('sub') else seo_render(cat['key'], cat['name'], cat['url'], B)
    if seo:
        top, body, ldh = seo
        k = page.find('</header>', page.find('<main'))
        if k > 0:
            k += len('</header>'); page = page[:k] + top + page[k:]
        k = page.find('<section class="card cx-guide">')
        if k < 0:
            k = page.rfind('</main>')
        page = page[:k] + body + page[k:]
        page = page.replace('</head>', ldh + '</head>', 1)
    out = fpath(cat['url'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(page)
    smf = os.path.join(root, 'sitemap.xml')
    if os.path.isfile(smf):
        sm = open(smf, encoding='utf-8').read()
        loc = B + cat['url']
        if loc + '<' not in sm:
            sm = sm.replace('</urlset>', '<url><loc>%s</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>\n</urlset>' % loc, 1)
            open(smf, 'w', encoding='utf-8').write(sm)
    print('cx hub:', cat['url'], len(tools), 'tools')


HUBURL = {c['key']: c['url'] for c in CATS}
# 위쪽 머리말을 시험·기출(/ipsi/)과 똑같이: 흐르는 연한 배경 + 가운데 흰 네모 속 회색 선 그림 + 가운데 제목 (2026-12-21)
ART_NEW = {'office': 'ln-doc', 'design': 'ln-design', 'living': 'ln-life', 'invest': 'ln-invest', 'cartrip': 'ln-drive', 'learn': 'ln-study', 'aidev': 'ln-ai', 'fun': 'ln-test'}
_FLOW = '<div class="hl-flow" aria-hidden="true"><i class="f1"></i><i class="f2"></i><i class="f3"></i></div>'
_ARTCSS = ('.top.hub .hub-art{display:block;width:84px;height:63px;padding:16px 20px;box-sizing:content-box;background:#fff;'
           'border:1px solid rgba(20,30,60,.08);border-radius:24px;box-shadow:0 10px 24px -14px rgba(16,24,48,.28);margin:6px auto 12px}'
           '.top.hub h1{font-size:clamp(24px,5vw,32px)!important;line-height:1.25}'
           '.top.hub .lead{font-size:15px!important;line-height:1.65}')


def _flow_css():
    """patch_site.py 의 분류 첫 화면 CSS 중 배경·머리말 부분만 (목록 카드 꾸밈은 빼서 기출 목록 모양 유지)"""
    src = open(os.path.join(HERE, '..', 'patch_site.py'), encoding='utf-8').read()
    m = re.search(r'HUBCSS = """<style id="hl-hub-css">(.*?)</style>"""', src, re.S)
    keep = []
    if m:
        lines = m.group(1).split('\n')
        k = 0
        while k < len(lines):
            ln = lines[k]
            if ln.startswith(('body{', '.hl-flow', '@keyframes hlf', '@media (prefers-reduced-motion', '.brandbar', 'main.wrap', 'header.top.hub')):
                keep.append(ln)
            k += 1
    return '<style id="hl-hub-css">' + '\n'.join(keep) + _ARTCSS + '</style>'


_FCSS = None


def hub_look(s, cat):
    global _FCSS
    if _FCSS is None:
        _FCSS = _flow_css()
    d = cat['url'].strip('/')
    art = ART_NEW.get(cat['key']) if not cat.get('sub') else 'ln-' + d
    if not art or not os.path.isfile(os.path.join(root, 'assets', 'art', 'hl', art + '.svg')):
        art = ART_NEW.get(cat['key'])
    if 'hl-hub-css' not in s:
        s = s.replace('</head>', _FCSS + '</head>', 1)
    if 'class="hl-flow"' not in s:
        s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + _FLOW, s, count=1)
    if art and 'class="hub-art"' not in s:
        s = s.replace('<header class="top hub">', '<header class="top hub"><img class="hub-art" src="/assets/art/hl/%s.svg" alt="" width="120" height="90">' % art, 1)
    return s
# 옛 분류 첫 화면 → 같은 틀로 (이동 페이지·여행픽처럼 따로 만든 첫 화면은 뺌)
OLD_SKIP = {'trip', 'car', 'games', 'saju/ilju'}


def old_hubs(cat):
    out = []
    for d in list(cat['dirs']) + list(cat.get('subdirs', {})):
        u = '/%s/' % d
        s = read(u)
        if d in OLD_SKIP or u == cat['url'] or not s or 'http-equiv="refresh"' in s.lower():
            continue
        out.append({'url': u})
    return out


def inject(cat):
    global BY
    tools = tools_of(cat)
    BY = {t['u']: t for t in tools}
    V = asset_v()
    n = 0
    for t in tools + [{'u': cat['url']}] + [{'u': o['url']} for o in old_hubs(cat)]:
        if '#' in t['u']:
            continue
        p = fpath(t['u'])
        s = open(p, encoding='utf-8', errors='ignore').read()
        if 'id="cxsb"' in s or 'id="gxsb"' in s or '</main>' not in s:
            continue
        m = re.search(r'<main([^>]*)>', s)
        k = s.rfind('</main>')
        if not m:
            continue
        hub_page = t['u'] == cat['url'] or 'cx-hub' in s[:s.find('<main') + 200]
        cls = re.search(r'class="([^"]*)"', m.group(1))
        newmain = '<main class="%s gxsb-on cx-on%s"%s>' % (cls.group(1) if cls else 'wrap', '' if hub_page else ' cx-tool', re.sub(r'\s*class="[^"]*"', '', m.group(1)))
        body = s[m.end():k]
        if '<!--cxn-end-->' in body:  # 첫 화면: 머리말·검색·분류 줄은 위 전체 폭, 사이드바는 목록 옆부터 (기출과 같음)
            q = body.index('<!--cxn-end-->') + len('<!--cxn-end-->')
            top, body = body[:q], body[q:]
        else:  # 도구 페이지: 기출 회차 페이지처럼 맨 위에 검색·분류 줄
            top = nav_html(cat, BY)
        s = (s[:m.start()] + newmain + top + '<nav class="gxsb-c" id="cxsb-c" aria-label="%s 도구"></nav><div class="gxsb-w"><div class="gxsb-m">' % E(cat['name'])
             + body + '</div><aside class="gxsb" id="cxsb" aria-label="%s 사이드바" data-cat="%s" data-v="%s"></aside></div>' % (E(cat['name']), cat['key'], V) + s[k:])
        if '/assets/cx/cx.css' not in s:
            s = s.replace('</head>', heads(V) + '</head>', 1)
        s = re.sub(r'(<head[^>]*>)', r'\1' + EARLY, s, count=1)
        if '/assets/cx/cx.js' not in s:
            _i = s.rfind('</body>')
            s = s[:_i] + '<script src="/assets/cx/cx.js?v=%s" defer></script>\n' % V + s[_i:]
        open(p, 'w', encoding='utf-8').write(s)
        n += 1
    print('cx inject:', cat['key'], n, 'pages')


MENU = {'/excel/': '/office/?f=엑셀', '/sheet/': '/office/?f=엑셀', '/doc/': '/office/?f=양식', '/pdf/': '/office/?f=PDF',
        '/image/': '/office/?f=이미지'}


def menu():
    """위 메뉴(brandbar)의 문서·PDF·엑셀·이미지·디자인 → 새 카테고리 화면의 해당 분류. 메뉴 글자는 그대로"""
    n = 0
    for dp, _, fs in os.walk(root):
        if os.sep + 'assets' in dp:
            continue
        for f in fs:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)
            s = open(p, encoding='utf-8', errors='ignore').read()
            i = s.find('<div class="brandbar">')
            j = s.find('</nav>', i) if i >= 0 else -1
            if j < 0:
                continue
            nav = s[i:j]
            new = re.sub(r'<a href="(/excel/|/sheet/|/doc/|/pdf/|/image/|/design/)"', lambda m: '<a href="%s"' % MENU.get(m.group(1), m.group(1)), nav)
            s2 = s[:i] + new + s[j:]
            s2 = CATBAR_RE.sub(lambda m: m.group(1) + catbar_links(p) + m.group(2), s2, count=1)
            if s2 != s:
                open(p, 'w', encoding='utf-8').write(s2); n += 1
    print('cx menu:', n, 'pages')


# 맨 위 분류 줄(catbar): 옛 분류(엑셀·문서·양식…) 대신 새 카테고리 7개 (2026-12-21)
CATBAR_RE = re.compile(r'(<div class="catbar"[^>]*><div class="in2">).*?(</div></div>)', re.S)
DIR2KEY = {'ipsi': 'ipsi'}
for _c in CATS:
    DIR2KEY[_c['url'].strip('/')] = _c['key']
    for _d in list(_c['dirs']) + list(_c.get('subdirs', {})):
        DIR2KEY.setdefault(_d.split('/')[0], _c['key'])
KEY2URL = dict([('ipsi', '/ipsi/')] + [(c['key'], c['url']) for c in CATS])
PAGE2KEY = {u: c['key'] for c in CATS if c['key'] == 'invest' for u, _ in c.get('extra', [])}  # 다른 폴더에서 빌려 온 투자 도구는 투자·부동산으로 표시


def catbar_links(p):
    rel = os.path.relpath(p, root).replace(os.sep, '/')
    cur = PAGE2KEY.get('/' + rel) or (DIR2KEY.get(rel.split('/')[0]) if '/' in rel else None)
    out = ''
    for nm, u in HUBS:
        k = next((kk for kk, uu in KEY2URL.items() if uu == u), '')
        out += '<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if k == cur else '', E(nm))
    return out


if mode == 'menu':
    menu()
else:
    for c in CATS:
        (hub if mode == 'hub' else inject)(c)
        if mode == 'hub':
            for o in old_hubs(c):
                hub(c, o)
                print('cx old hub:', o['url'])
