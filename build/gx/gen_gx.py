#!/usr/bin/env python3
"""기출 사이드바 데이터 + 새 페이지 4개 (2026-12-20)
만드는 것 (overlay/ 아래, 커밋해서 배포):
  assets/gx/sb.json      사이드바: 공식 주소(build/gx/links.json) · 시험 일정 · 새로 올라온 기출
  assets/gx/titles.json  기출 페이지 주소 → 제목 (인기 기출 이름 표시용)
  assets/gx/new_dates.json  기출 페이지가 처음 보인 날 (git 추가일, 없으면 처음 본 날) — 날짜가 바뀌지 않게 이어 씀
  ipsi/g/calendar.html · support.html · partners.html · stamp.html
실행: python3 build/gx/gen_gx.py   (새 기출 페이지를 만든 뒤 한 번 더 실행)"""
import datetime, glob, hashlib, html, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.normpath(os.path.join(H, '..', '..'))
OV = os.path.join(R, 'overlay')
GX = os.path.join(OV, 'assets', 'gx')
KST = datetime.timezone(datetime.timedelta(hours=9))
TODAY = datetime.datetime.now(KST).date().isoformat()
os.makedirs(GX, exist_ok=True)


def rj(p, d=None):
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return d


def wj(p, o, ind=None):
    s = json.dumps(o, ensure_ascii=False, separators=(',', ':') if ind is None else None, indent=ind)
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
    if old != s:
        open(p, 'w', encoding='utf-8').write(s)


# ── 1. 시험 일정: 확인된 공식 일정 + 큐넷 공개 일정
def qnet_events():
    d = rj(os.path.join(R, 'build', 'exams', 'data', 'qnet_info.json'), {}) or {}
    ck = d.get('_checked', '')
    out = []
    col = {'접수기간': '접수', '시험일정': '시험', '합격자발표기간': '발표'}
    DR = re.compile(r'(\d{4})\.(\d{2})\.(\d{2})(?:\s*~\s*(\d{4})\.(\d{2})\.(\d{2}))?')
    for v in d.values():
        if not isinstance(v, dict):
            continue
        m = re.search(r'<thead>(.*?)</thead>\s*<tbody>(.*?)</tbody>', v.get('html', ''), re.S)
        if not m:
            continue
        hd = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<th[^>]*>(.*?)</th>', m.group(1), re.S)]
        for tr in re.findall(r'<tr>(.*?)</tr>', m.group(2), re.S):
            td = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
            if len(td) != len(hd):
                continue
            gub = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', td[0])).strip()
            for i, h in enumerate(hd):
                k = col.get(h)
                if not k:
                    continue
                mm = DR.search(td[i])       # 첫 기간만 (빈자리 추가접수 등은 뺌)
                if not mm:
                    continue
                s = '%s-%s-%s' % mm.group(1, 2, 3)
                e = '%s-%s-%s' % mm.group(4, 5, 6) if mm.group(4) else s
                if k == '발표':
                    e = s
                if s < '2026-11-01' or s > '2027-12-31':
                    continue
                nm = {'접수': '원서접수', '시험': '시험', '발표': '합격자 발표'}[k]
                out.append(dict(t='%s %s %s' % (v['name'], gub.split(' ', 1)[-1] if ' ' in gub else gub, nm), k=k, s=s, e=e, g='자격증',
                                src='큐넷 공개 시험일정 (%s 확인)' % ck, u='https://www.q-net.or.kr'))
    return out


SCH = rj(os.path.join(R, 'data', 'gosi', 'schedule_2027.json'), {}) or {}
EV = SCH.get('events', []) + qnet_events()
EV.sort(key=lambda e: (e['s'], e['t']))

# ── 2. 새로 올라온 기출 (기출 회차 페이지가 처음 생긴 날) + 제목표
def h1(p):
    try:
        s = open(p, encoding='utf-8').read(60000)
    except Exception:
        return ''
    m = re.search(r'<h1>(.*?)</h1>', s, re.S)
    t = re.sub(r'<[^>]+>', '', m.group(1)) if m else ''
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()


def git_add_dates():
    try:
        out = subprocess.run(['git', '-C', R, 'log', '--diff-filter=A', '--name-only', '--format=@%cs', '--', 'overlay/ipsi/g', 'overlay/ipsi/gichul'],
                             capture_output=True, text=True, timeout=120).stdout
    except Exception:
        return {}
    dd, cur = {}, None
    for ln in out.splitlines():
        if ln.startswith('@'):
            cur = ln[1:]
        elif ln.strip() and cur:
            dd['/' + ln.strip()[len('overlay/'):]] = cur   # 최근 커밋이 먼저 → 같은 파일이 여러 번이면 가장 오래된 날로 덮어씀
    return dd


ND_P = os.path.join(GX, 'new_dates.json')
ND = rj(ND_P, {}) or {}
GD = git_add_dates()
TITLES, NEW = {}, []
pages = sorted(glob.glob(os.path.join(OV, 'ipsi', 'g', '*', '*.html'))) + sorted(glob.glob(os.path.join(OV, 'ipsi', 'g', '*.html'))) + \
    sorted(glob.glob(os.path.join(OV, 'ipsi', 'gichul', '**', '*.html'), recursive=True)) + sorted(glob.glob(os.path.join(OV, 'ipsi', '*-gichul.html')))
SKIP = {'/ipsi/g/calendar.html', '/ipsi/g/support.html', '/ipsi/g/partners.html', '/ipsi/g/stamp.html'}
for p in pages:
    u = '/' + os.path.relpath(p, OV).replace(os.sep, '/')
    if u in SKIP:
        continue
    t = h1(p)
    if not t:
        continue
    TITLES[u] = t
    if u not in ND:     # git 에 아직 없는 새 파일은 파일 수정일(한국 시간)
        ND[u] = GD.get(u) or datetime.datetime.fromtimestamp(os.path.getmtime(p), KST).date().isoformat()
    if re.match(r'/ipsi/g/[^/]+/[^/]+\.html$', u):      # 회차 페이지만 '새로 올라온 기출'에
        NEW.append([t, u, ND[u], os.path.getmtime(p)])
ND = {k: v for k, v in ND.items() if k in TITLES}
# 최근 시험 위주(2026-12-20 사용자 요청): 시험(slug)마다 가장 최근 회차 1개만, 시험 연도 → 올라온 날 순
def _yr(u):
    m = re.search(r'/(\d{4})\.html$', u)
    return int(m.group(1)) if m else 0
_best = {}
for x in NEW:
    sl = x[1].split('/')[3]
    sl = 'nonsul' if sl.startswith('nonsul-') else re.sub(r'-(?:\d+|yebi)$', '', sl)   # 논술 40개 대학·고1/고2 회차는 한 묶음
    if sl not in _best or (_yr(x[1]), x[2]) > (_yr(_best[sl][1]), _best[sl][2]):
        _best[sl] = x
NEW = sorted(_best.values(), key=lambda x: (_yr(x[1]), x[2], x[3]), reverse=True)
NEW = [x[:3] for x in NEW]
wj(ND_P, ND, 0)
wj(os.path.join(GX, 'titles.json'), TITLES)
L = rj(os.path.join(H, 'links.json'))
SB = dict(links=L['links'], local=L['local'], rel=L['rel'], new=NEW[:30],
          ev=[dict(t=e['t'], k=e['k'], s=e['s'], e=e['e'], g=e['g']) for e in EV if e['e'] >= '2026-11-01'])
wj(os.path.join(GX, 'sb.json'), SB)

# ── 3. 새 페이지 4개 (사이트 기출 페이지 틀을 그대로 씀)
TPL = open(os.path.join(OV, 'ipsi', 'g', 'gukga9.html'), encoding='utf-8').read()
HEAD0 = TPL[:TPL.find('<script type="application/ld+json">')]
BRAND = re.search(r'<div class="brandbar">.*?</div></div>\n', TPL, re.S).group(0)
FOOT = re.search(r'<footer class="site">.*?</footer>\n<script>window\.HL_V=.*?</script>\n<script src="/assets/js/hl\.js[^"]*"></script>', TPL, re.S).group(0)
U = 'https://honglife.co.kr'


def ver(*names):
    h = hashlib.md5()
    for n in names:
        h.update(open(os.path.join(GX, n), 'rb').read())
    return h.hexdigest()[:8]


def head(path, title, desc):
    s = HEAD0
    full = title + ' | 홍라이프 도구'
    s = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % html.escape(full, quote=False), s, count=1, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc), s, count=1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + U + path, s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(full), s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc), s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + U + path, s, count=1)
    s = re.sub(r'(<meta (?:property="og:image:alt"|name="twitter:image:alt") content=")[^"]*', lambda m: m.group(1) + html.escape(title), s)
    return s


def ld(path, title, desc, faq, kind='WebPage'):
    o = [{"@context": "https://schema.org", "@type": kind, "name": title, "url": U + path, "description": desc, "inLanguage": "ko", "dateModified": TODAY,
          "isPartOf": {"@type": "WebSite", "name": "홍라이프 도구", "url": U + "/"}},
         {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": U + "/"},
             {"@type": "ListItem", "position": 2, "name": "시험·자격증", "item": U + "/ipsi/"},
             {"@type": "ListItem", "position": 3, "name": title, "item": U + path}]},
         {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
             {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    return ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in o)


def ico(d, s=24):
    return '<svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg>' % (s, s, d)


def banner(crumb, tag, h1t, lead, btn, d, parent='<a href="/ipsi/">시험·자격증</a> › '):
    return ('<header class="gp-bn"><span class="gp-ic">%s</span><div class="gp-tx"><p class="crumb"><a href="/">홈</a> › %s%s</p>'
            '<small>%s</small><h1>%s</h1><p>%s</p></div>%s</header>') % (ico(d), parent, crumb, tag, h1t, lead, btn)


def guide(title, secs, faq, src):
    g = '<section class="card guide"><h2>%s</h2><p class="note">홍라이프 도구 · %s 업데이트</p>' % (title, TODAY)
    for h, body in secs:
        g += '<h3>%s</h3>%s' % (h, body)
    g += '<h3>참고한 자료</h3><ul class="src">%s</ul></section>' % ''.join('<li>%s</li>' % x for x in src)
    f = '<section class="card faq"><h2>자주 묻는 질문</h2>%s</section>' % ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    return g + f


def page(path, title, desc, body, faq, guide_html, extra_js='', foot_fix=None):
    v = ver('gx.css', 'gp.js')
    s = head(path, title, desc) + ld(path, title, desc, faq) + '<link rel="stylesheet" href="/assets/gx/gx.css?v=%s">\n</head>\n<body>\n' % v
    s += BRAND + '<main class="wrap wide gp">\n' + body + guide_html + '\n</main>\n'
    ft = FOOT
    if foot_fix:
        ft = ft.replace('파일과 입력한 내용은 서버로 전송되지 않고 이 기기의 브라우저 안에서만 처리돼요.', foot_fix)
    s += ft + '\n' + extra_js + '<script src="/assets/gx/gp.js?v=%s"></script>\n</body>\n</html>\n' % v
    out = os.path.join(OV, path.lstrip('/'))
    old = open(out, encoding='utf-8').read() if os.path.exists(out) else None
    if old != s:
        open(out, 'w', encoding='utf-8').write(s)


CAL_D = 'M4 6h16v14H4zM4 10h16M9 3v4M15 3v4'
n_q = len([e for e in EV if e['g'] == '자격증' and e['src'].startswith('큐넷')])
# 일정/공고
FAQ_CAL = [('2027 국가직 9급 필기시험은 언제예요?', '2027년 3월 27일(토)이에요. 원서접수는 1월 25일~29일, 필기 합격자 발표는 4월 30일, 최종 합격자 발표는 6월 16일이에요(인사혁신처 발표).'),
           ('2027 한국사능력검정시험 일정은요?', '제82회 2월 13일(심화), 제83회 5월 23일, 제84회 8월 7일(기본·심화), 제85회 10월 16일, 제86회 11월 27일(심화)이에요. 원서접수는 시험 약 한 달 전 일주일 동안이에요.'),
           ('2028학년도 수능은 언제예요?', '2027년 11월 18일(목)이고 성적 통지는 12월 10일이에요(교육부 발표).'),
           ('지방직·경찰·소방 일정은 왜 없나요?', '각 기관이 2027년 시험 공고를 내면 확인해서 넣어요. 확인되지 않은 날짜는 넣지 않아요.'),
           ('일정을 내 휴대폰 캘린더에 넣을 수 있나요?', '네. 날짜를 눌러 나온 일정 카드의 ‘캘린더’ 버튼을 누르면 .ics 파일이 받아지고, 열면 구글·아이폰 캘린더에 추가돼요.'),
           ('공고·뉴스 목록은 어디서 가져오나요?', '공식 공고와 뉴스의 제목·날짜·원문 링크만 하루에 한 번 모아요. 본문은 원문 사이트에서 보세요.')]
page('/ipsi/g/calendar.html', '2027 시험 일정 — 공무원·한능검·수능·자격증 원서접수·시험일·발표 달력',
     '2027 국가직 9급 3월 27일, PSAT, 7급, 한국사능력검정 82~86회, 2028학년도 수능, 큐넷 자격시험 일정을 한 달력에. 원서접수·시험·합격자 발표 D-day와 공고 목록, 캘린더(.ics) 추가까지.',
     banner('시험 일정·공고', '일정·공고', '2027 시험 <b>일정</b>과 공고', '원서접수부터 시험일·합격 발표까지 공식 발표로 확인한 날짜만 모았어요.', '<a class="gp-bt" href="#gp-dd">다가오는 시험 보기</a>', CAL_D) +
     '<section class="card" id="gp-cal"><div class="gp-row"><div class="gp-chips" data-g><button type="button" class="on" data-v="">전체</button><button type="button" data-v="공무원">공무원</button><button type="button" data-v="자격증">자격증</button><button type="button" data-v="대입">대입</button></div></div>'
     '<div class="gp-row"><input class="gp-inp" data-q type="search" placeholder="시험 이름으로 찾기 (예: 9급, 한능검, 공인중개사)" aria-label="시험 이름으로 찾기"><label class="gp-ck"><input type="checkbox" data-past> 지난 일정 숨김</label></div>'
     '<div class="gp-calhd"><button type="button" class="gp-bt2 sq" data-m="-1" aria-label="이전 달">‹</button><b data-ym></b><button type="button" class="gp-bt2 sq" data-m="1" aria-label="다음 달">›</button></div>'
     '<div class="gp-lg"><span><i class="k0"></i>원서접수</span><span><i class="k1"></i>시험</span><span><i class="k2"></i>발표</span></div><div class="gp-cal" data-cal></div></section>'
     '<section class="card"><div class="gp-hd"><h2 data-dt></h2><span data-dn></span></div><div class="gp-evs" data-evs></div></section>'
     '<section class="card" id="gp-dd"><h2>다가오는 시험</h2><div class="gp-dd" data-dd></div></section>'
     '<section class="card"><h2>공고·뉴스</h2><div class="gp-chips" data-hc><button type="button" class="on" data-h="">전체</button><button type="button" data-h="일정">일정</button><button type="button" data-h="공고">공고</button><button type="button" data-h="합격자">합격자</button><button type="button" data-h="장소">장소</button><button type="button" data-h="변경">변경</button><button type="button" data-h="뉴스">뉴스</button></div><div data-nl></div>'
     '<p class="gp-note">공고·뉴스는 제목·날짜와 원문 링크만 보여 줘요. 내용은 원문 사이트에서 확인하세요.</p></section>'
     '<script>window.GX_EV=%s;window.GX_HOL=%s;</script>' % (json.dumps([[e['t'], e['k'], e['s'], e['e'], e['g'], e['src'], e['u']] for e in EV], ensure_ascii=False, separators=(',', ':')),
                                                         json.dumps({d: n for y in ('2026', '2027', '2028') for d, n, *_ in (rj(os.path.join(R, 'build', 'newpages', 'data', 'kr_holidays_2025_2030.json'), {}) or {}).get(y, [])}, ensure_ascii=False, separators=(',', ':'))),
     FAQ_CAL,
     guide('2027 시험 일정 한눈에 보기', [
         ('공무원 (인사혁신처 2026-11-05 발표)', '<ul><li>PSAT 심화 2월 27일 · 기본 7월 10일 (5급·외교관 1차, 7급 1차를 PSAT 성적으로 대체)</li><li>국가직 9급: 원서접수 1월 25~29일 → 필기 3월 27일 → 필기 합격 4월 30일 → 면접 5월 27일~6월 1일 → 최종 6월 16일</li><li>국가직 7급: 원서접수 7월 12~16일 → 2차 10월 2일 → 최종 12월 9일</li><li>5급 공채·외교관후보자: 원서접수 3월 4~8일 → 2차 7월 → 최종 11월 5일</li></ul><p>2027년부터 9급 한국사는 한국사능력검정시험(3급 이상) 등급으로 대체돼요. 필기시험 전날까지 발표된 등급만 인정되니 2월·5월 한능검 일정을 함께 확인하세요.</p>'),
         ('한국사능력검정시험 (국사편찬위원회)', '<p>2027년에는 5번 치러요. 기본은 제83·84회에만 있어요.</p>'),
         ('수능 (교육부)', '<p>2028학년도 수능은 2027년 11월 18일, 성적 통지는 12월 10일이에요.</p>'),
         ('국가자격 (큐넷)', '<p>공인중개사·주택관리사·사회복지사 1급·감정평가사 등 전문자격 %d개 일정을 큐넷 공개 시험일정에서 가져와요.</p>' % len({e['t'].split(' ')[0] for e in EV if e['src'].startswith('큐넷')})),
         ('달력 쓰는 법', '<p>위에서 분야(공무원·자격증·대입)를 고르고, 점이 있는 날을 누르면 그날 일정이 아래에 떠요. 파란 점은 원서접수, 초록 점은 시험, 보라 점은 발표예요. 일정 카드의 ‘캘린더’를 누르면 휴대폰 캘린더에 넣을 수 있어요.</p>')],
         FAQ_CAL, ['인사혁신처 「2027년도 국가공무원 공채시험 일정」 (정책브리핑, 2026-11-05)', '국사편찬위원회 「2027년도 한국사능력검정시험 시행 일정」', '교육부 2028학년도 수능 시행 기본계획', '한국산업인력공단 큐넷 시험일정 (%s 확인)' % ((rj(os.path.join(R, 'build', 'exams', 'data', 'qnet_info.json'), {}) or {}).get('_checked', ''))]))

# 공지/요청
NOTICE = rj(os.path.join(H, 'notice.json'), []) or []
FAQ_SUP = [('로그인해야 요청을 남길 수 있나요?', '아니요. 분류·시험·내용만 적으면 로그인 없이 남길 수 있어요.'),
           ('남긴 요청은 누가 볼 수 있나요?', '목록에는 분류·제목·처리 상태·날짜만 공개돼요. 적은 내용과 이메일은 운영자만 봐요.'),
           ('해설이나 빠진 기출은 언제 올라오나요?', '요청이 많은 시험부터 처리해요. 처리 상태가 ‘접수 → 처리 중 → 완료’로 바뀌어요.'),
           ('이메일은 꼭 적어야 하나요?', '아니요, 선택이에요. 답장을 받고 싶을 때만 적어 주세요.')]
page('/ipsi/g/support.html', '기출 공지·요청 — 해설 요청·문제 요청·질문·기능 개선 남기기',
     '홍라이프 기출 공지사항과 요청 게시판. 빠진 기출 문제 요청, 해설 요청, 질문, 기능 개선을 로그인 없이 남기고 처리 상태(접수·처리 중·완료)를 확인해요.',
     banner('공지·요청', '공지·요청', '기출 <b>공지</b>와 요청', '빠진 기출이나 해설이 필요하면 로그인 없이 남겨 주세요. 처리 상태를 여기서 볼 수 있어요.', '<a class="gp-bt" href="#gp-form">요청 쓰기</a>', 'M4 10v4h3l6 4V6L7 10zM17 9a4 4 0 0 1 0 6') +
     '<section class="card"><div class="gp-chips" data-sc><button type="button" class="on" data-c="">전체</button><button type="button" data-c="공지">공지</button><button type="button" data-c="질문">질문</button><button type="button" data-c="해설 요청">해설 요청</button><button type="button" data-c="문제 요청">문제 요청</button><button type="button" data-c="기능 개선">기능 개선</button></div>'
     '<div class="gp-row"><input class="gp-inp" data-sq type="search" placeholder="제목으로 찾기" aria-label="제목으로 찾기"><span class="gp-ck"><i class="s0">접수</i><i class="s1">처리 중</i><i class="s2">완료</i></span></div><div data-sl></div></section>'
     '<section class="card" id="gp-form"><h2>요청 쓰기 <small style="font-size:12.5px;color:#4D5480;font-weight:400">로그인 없이</small></h2><form data-sform autocomplete="off"><div class="gp-fg">'
     '<label class="gp-lb">분류<select class="gp-sel gp-w" name="c"><option>문제 요청</option><option>해설 요청</option><option>기능 개선</option><option>질문</option></select></label>'
     '<label class="gp-lb">시험<input class="gp-inp gp-w" name="e" maxlength="40" placeholder="예: 2026 지방직 9급"></label>'
     '<label class="gp-lb">과목·문항<input class="gp-inp gp-w" name="s" maxlength="40" placeholder="예: 행정법총론 14번"></label>'
     '<label class="gp-lb full">내용<textarea class="gp-inp gp-w gp-ta" name="t" maxlength="1000" placeholder="무엇이 필요한지 적어 주세요 (내용은 운영자만 봐요)"></textarea></label>'
     '<label class="gp-lb full">답장 받을 이메일 <small>(선택 · 운영자만 봐요)</small><input class="gp-inp gp-w" name="m" type="email" maxlength="80" placeholder="비워 두어도 돼요"></label>'
     '<label class="gp-hp" aria-hidden="true">홈페이지<input name="hp" tabindex="-1" autocomplete="off"></label></div><div data-ts></div>'
     '<div class="gp-go"><span data-fmsg role="status" aria-live="polite"></span><button type="submit" class="gp-bt2 p">요청 보내기</button></div></form></section>'
     '<script>window.GX_NOTICE=%s;</script>' % json.dumps(NOTICE, ensure_ascii=False, separators=(',', ':')),
     FAQ_SUP,
     guide('공지·요청 게시판 이용 안내', [
         ('무엇을 요청할 수 있나요', '<ul><li><b>문제 요청</b> — 사이트에 없는 시험·연도·과목 기출</li><li><b>해설 요청</b> — 풀이가 궁금한 문항</li><li><b>기능 개선</b> — 불편한 점, 있으면 좋을 기능</li><li><b>질문</b> — 정답 출처, 사용법 등</li></ul>'),
         ('처리 상태', '<p>요청은 ‘접수’로 올라가고, 작업을 시작하면 ‘처리 중’, 올라가면 ‘완료’로 바뀌어요. 같은 요청이 여러 번 오면 먼저 처리해요.</p>'),
         ('개인정보', '<p>목록에는 분류·제목(시험·과목)·상태·날짜만 보여요. 적은 내용과 이메일은 운영자 화면에서만 보이고, 1년이 지나면 자동으로 지워져요. 같은 기기에서 짧은 시간에 너무 많이 보내면 잠시 막혀요.</p>')],
         FAQ_SUP, ['홍라이프 기출 운영 공지']),
     foot_fix='요청 게시판에 남긴 글은 운영자에게 전달되고, 다른 도구의 파일·입력 내용은 서버로 전송되지 않아요.')

# 도구 공지·요청 (카테고리 첫 화면 오른쪽 12칸의 공지·질문·도구 요청·기능 개선 — 기출 게시판과 글 목록을 나눔, 2026-12-21)
TNOTICE = rj(os.path.join(H, 'notice_tools.json'), []) or []
FAQ_TSUP = [('로그인해야 글을 남길 수 있나요?', '아니요. 분류·도구 이름·내용만 적으면 로그인 없이 남길 수 있어요.'),
            ('남긴 글은 누가 볼 수 있나요?', '목록에는 분류·제목·처리 상태·날짜만 공개돼요. 적은 내용과 이메일은 운영자만 봐요.'),
            ('없는 도구를 만들어 달라고 해도 되나요?', '네. ‘도구 요청’으로 남기면 요청이 많은 것부터 만들어요. 처리 상태가 ‘접수 → 처리 중 → 완료’로 바뀌어요.'),
            ('기출 문제 요청은 어디에 남기나요?', '시험 기출은 시험·기출 공지·요청 게시판(/ipsi/g/support.html)에 남겨 주세요.')]
page('/support.html', '홍라이프 도구 공지·요청 — 질문·도구 요청·기능 개선 남기기',
     '홍라이프 도구 공지사항과 요청 게시판. 문서·파일·디자인, 생활·건강, 자동차·여행, 공부, AI·개발·PC, 게임·테스트 도구에 대한 질문, 새 도구 요청, 기능 개선을 로그인 없이 남기고 처리 상태를 확인해요.',
     banner('공지·요청', '공지·요청', '도구 <b>공지</b>와 요청', '도구를 쓰다 궁금한 점, 있었으면 하는 도구, 불편한 점을 로그인 없이 남겨 주세요. 처리 상태를 여기서 볼 수 있어요.', '<a class="gp-bt" href="#gp-form">글 쓰기</a>', 'M4 10v4h3l6 4V6L7 10zM17 9a4 4 0 0 1 0 6', parent='') +
     '<section class="card"><div class="gp-chips" data-sc><button type="button" class="on" data-c="">전체</button><button type="button" data-c="공지">공지</button><button type="button" data-c="질문">질문</button><button type="button" data-c="문제 요청">도구 요청</button><button type="button" data-c="기능 개선">기능 개선</button></div>'
     '<div class="gp-row"><input class="gp-inp" data-sq type="search" placeholder="제목으로 찾기" aria-label="제목으로 찾기"><span class="gp-ck"><i class="s0">접수</i><i class="s1">처리 중</i><i class="s2">완료</i></span></div><div data-sl></div></section>'
     '<section class="card" id="gp-form"><h2>글 쓰기 <small style="font-size:12.5px;color:#4D5480;font-weight:400">로그인 없이</small></h2><form data-sform autocomplete="off"><div class="gp-fg">'
     '<label class="gp-lb">분류<select class="gp-sel gp-w" name="c"><option value="질문">질문</option><option value="문제 요청">도구 요청</option><option value="기능 개선">기능 개선</option></select></label>'
     '<label class="gp-lb">도구 이름<input class="gp-inp gp-w" name="e" maxlength="34" placeholder="예: PDF 합치기"></label>'
     '<label class="gp-lb">쓰던 곳·상황<input class="gp-inp gp-w" name="s" maxlength="40" placeholder="예: 휴대폰에서 저장이 안 돼요"></label>'
     '<label class="gp-lb full">내용<textarea class="gp-inp gp-w gp-ta" name="t" maxlength="1000" placeholder="궁금한 점이나 필요한 도구를 적어 주세요 (내용은 운영자만 봐요)"></textarea></label>'
     '<label class="gp-lb full">답장 받을 이메일 <small>(선택 · 운영자만 봐요)</small><input class="gp-inp gp-w" name="m" type="email" maxlength="80" placeholder="비워 두어도 돼요"></label>'
     '<label class="gp-hp" aria-hidden="true">홈페이지<input name="hp" tabindex="-1" autocomplete="off"></label></div><div data-ts></div>'
     '<div class="gp-go"><span data-fmsg role="status" aria-live="polite"></span><button type="submit" class="gp-bt2 p">보내기</button></div></form></section>'
     '<script>window.GX_BOARD="tools";window.GX_CLAB={"문제 요청":"도구 요청"};window.GX_NOTICE=%s;</script>' % json.dumps(TNOTICE, ensure_ascii=False, separators=(',', ':')),
     FAQ_TSUP,
     guide('도구 공지·요청 게시판 이용 안내', [
         ('무엇을 남길 수 있나요', '<ul><li><b>질문</b> — 도구 쓰는 법, 결과가 이상할 때</li><li><b>도구 요청</b> — 있었으면 하는 새 도구</li><li><b>기능 개선</b> — 불편한 점, 더 있었으면 하는 기능</li></ul>'),
         ('처리 상태', '<p>글은 ‘접수’로 올라가고, 작업을 시작하면 ‘처리 중’, 반영되면 ‘완료’로 바뀌어요. 같은 요청이 여러 번 오면 먼저 처리해요.</p>'),
         ('개인정보', '<p>목록에는 분류·제목(도구 이름·상황)·상태·날짜만 보여요. 적은 내용과 이메일은 운영자 화면에서만 보이고, 1년이 지나면 자동으로 지워져요. 같은 기기에서 짧은 시간에 너무 많이 보내면 잠시 막혀요.</p>')],
         FAQ_TSUP, ['홍라이프 도구 운영 공지']),
     foot_fix='요청 게시판에 남긴 글은 운영자에게 전달되고, 다른 도구의 파일·입력 내용은 서버로 전송되지 않아요.')

# 추천·제휴
PART = []
for t in ('공무원', '자격증', '대입'):
    for n, d, u in L['links'][t]:
        if u and not any(p['u'] == u for p in PART):
            PART.append(dict(n=n, d=d, u=u, k='공식 기관', tg=t))
for n, d, u in L['rel']:
    if not any(p['u'] == u for p in PART):
        PART.append(dict(n=n, d=d, u=u, k='공식 기관', tg='관련'))
OURS = [('기출 첫 화면', '공무원·자격증·대입 기출 문제·정답 바로 풀기', '/ipsi/', '기출'), ('국가직 9급 기출', '2007~2026 연도·직렬·과목별', '/ipsi/g/gukga9.html', '공무원'),
        ('수능 기출', '평가원 수능 문제·정답 바로 풀기', '/ipsi/g/suneung.html', '대입'), ('한능검 심화 기출', '회차별 문제·정답', '/ipsi/g/hanneung.html', '자격증'),
        ('2027 정시 합격예측', '수능 성적으로 대학별 환산점수', '/ipsi/jeongsi-2027.html', '대입'), ('미대 정시', '미대 정시 실기·수능 반영', '/ipsi/midae-jeongsi-2027.html', '대입'),
        ('전문대 정시', '전문대 정시 환산', '/ipsi/jeonmun-jeongsi-2027.html', '대입'), ('수능 등급컷', '과목별 등급컷', '/ipsi/suneung-2027.html', '대입'),
        ('OMR 답안카드 채점', '아무 기출이나 시간 재고 마킹·채점', '/ipsi/omr.html', '도구'), ('시험 일정·공고', '2027 원서접수·시험·발표 달력', '/ipsi/g/calendar.html', '일정')]
for n, d, u, t in OURS:
    if os.path.exists(os.path.join(OV, u.lstrip('/'), 'index.html') if u.endswith('/') else os.path.join(OV, u.lstrip('/'))) or u in ('/ipsi/', '/ipsi/jeongsi-2027.html', '/ipsi/midae-jeongsi-2027.html', '/ipsi/jeonmun-jeongsi-2027.html'):
        PART.append(dict(n=n, d=d, u=u, k='홍라이프 도구', tg=t))
FAQ_P = [('여기 있는 사이트는 어떻게 골랐나요?', '원서접수·시험 공고를 하는 공식 기관 누리집과 홍라이프의 기출·입시 도구만 모았어요. 주소는 하나씩 확인했어요.'),
         ('제휴 서비스는 없나요?', '아직 없어요. 수험생에게 도움이 되는 서비스라면 제휴 문의로 알려 주세요. 제휴 링크가 생기면 ‘제휴’라고 따로 표시해요.'),
         ('원서접수는 어디서 하나요?', '국가직은 국가공무원 채용시스템, 지방직·교육청은 지방자치단체 인터넷원서접수센터, 국가자격은 큐넷, 대학은 진학어플라이·유웨이어플라이에서 해요.')]
page('/ipsi/g/partners.html', '수험생 추천 사이트 — 공무원·자격증·대입 원서접수 공식 누리집 모음',
     '국가공무원 채용시스템, 지방자치단체 인터넷원서접수센터, 큐넷, 한국사능력검정시험, 수능, 대학 원서접수(진학어플라이·유웨이어플라이), 어디가까지 공식 주소를 확인해 모았어요. 홍라이프 기출·정시 도구도 함께.',
     banner('추천·제휴', '추천·제휴', '수험에 도움 되는 <b>곳</b>', '시험 공식 누리집과 홍라이프의 다른 도구를 모았어요. 주소는 하나씩 확인했어요.', '<a class="gp-bt" href="/ipsi/g/support.html#c=기능 개선">제휴 문의</a>', 'M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z') +
     '<section class="card"><div class="gp-row"><input class="gp-inp" data-pq type="search" placeholder="이름·설명 검색 (예: 원서접수, 큐넷, 수능)" aria-label="이름·설명 검색"></div><div class="gp-chips" data-pc></div></section><div class="gp-pg" data-pg></div>'
     '<section class="card"><h2>제휴</h2><p class="gp-empty">아직 제휴 서비스가 없어요. 수험생에게 도움이 되는 서비스라면 <a href="/ipsi/g/support.html#c=기능 개선">제휴 문의</a>로 알려 주세요.</p></section>'
     '<script>window.GX_PART=%s;</script>' % json.dumps(PART, ensure_ascii=False, separators=(',', ':')),
     FAQ_P,
     guide('원서접수·시험 공식 사이트 안내', [
         ('공무원', '<p>국가직 9·7·5급과 PSAT는 <b>국가공무원 채용시스템</b>(옛 사이버국가고시센터는 2026년 4월 30일 종료)에서, 지방직·교육청·서울시는 <b>지방자치단체 인터넷원서접수센터</b>에서 접수해요. 국회직·법원직·군무원은 각 기관 채용 누리집을 써요.</p>'),
         ('자격증', '<p>공인중개사·주택관리사 등 국가전문자격과 기사·기능사는 <b>큐넷</b>, 한국사능력검정은 <b>국사편찬위원회</b>, 컴활·워드는 <b>대한상공회의소</b>에서 접수해요.</p>'),
         ('대입', '<p>수능 응시원서는 출신 학교·시험지구 교육청에서 내고 시험 안내는 <b>한국교육과정평가원</b>에서 봐요. 대학 수시·정시 원서는 <b>진학어플라이·유웨이어플라이</b> 같은 대행 사이트로 내요. 대학별 전형과 지난 입시결과는 <b>어디가</b>에서 찾아요.</p>')],
         FAQ_P, ['각 기관 공식 누리집 (2026-12-20 주소 확인)', '정부24 정부/지자체 누리집 목록', '인사혁신처 기관별 채용안내']))

# 출석체크
FAQ_ST = [('출석 도장은 어디에 저장돼요?', '지금 쓰는 브라우저에만 저장돼요. 로그인이나 가입은 필요 없어요.'),
          ('기출을 풀면 자동으로 기록되나요?', '네. 기출 바로 풀기 창에서 채점하면 그날 푼 문항 수와 맞은 수가 달력에 같이 남고, 출석 도장도 찍혀요.'),
          ('연속 출석은 어떻게 세요?', '오늘(또는 어제)부터 거꾸로 하루도 빠지지 않고 도장이 찍힌 날 수예요.'),
          ('휴대폰과 컴퓨터 기록을 합칠 수 있나요?', '아직은 안 돼요. 기기마다 따로 쌓여요.')]
page('/ipsi/g/stamp.html', '공부 출석체크 — 하루 한 번 도장, 연속 출석·푼 문제 수 기록',
     '하루 한 번 출석 도장을 찍고 연속 출석일과 이번 달 출석, 기출 바로 풀기에서 푼 문항 수를 달력으로 봐요. 가입 없이 이 브라우저에 저장돼요.',
     banner('출석체크', '출석체크', '하루 한 번 출석 <b>도장</b>', '들어올 때 도장을 찍고, 기출을 풀어 채점한 날은 푼 문항 수도 같이 남아요.', '', 'M5 4h14v16H5zM9 12l2 2 4-4') +
     '<section class="card"><div class="gp-top"><div><small>지금</small><b data-clk></b></div><button type="button" class="gp-bt2 p" data-stp style="height:38px;padding:0 16px;font-size:14px">오늘 출석하기</button></div>'
     '<div class="gp-sum" data-ssum></div><div class="gp-calhd"><button type="button" class="gp-bt2 sq" data-sm="-1" aria-label="이전 달">‹</button><b data-sym></b><button type="button" class="gp-bt2 sq" data-sm="1" aria-label="다음 달">›</button></div><div data-scal></div>'
     '<p class="gp-note">도장과 기록은 이 브라우저에만 저장돼요. 기기를 바꾸면 이어지지 않아요.</p></section>',
     FAQ_ST,
     guide('출석체크 쓰는 법', [
         ('매일 도장 찍기', '<p>‘오늘 출석하기’를 누르면 달력에 도장이 찍혀요. 하루에 한 번만 찍혀요.</p>'),
         ('푼 문제 기록', '<p>기출 페이지에서 ▶ 바로 풀기로 풀고 채점하면, 그날 푼 문항 수와 맞은 수가 달력 칸에 초록 글씨로 남아요. 채점만 해도 그날 출석으로 쳐요.</p>'),
         ('연속 출석', '<p>매일 조금씩 푸는 습관이 시험 직전보다 훨씬 효과적이에요. 연속 출석 숫자가 끊기지 않게 하루 한 과목이라도 풀어 보세요.</p>')],
         FAQ_ST, ['홍라이프 기출 바로 풀기 기록']))
print('gx: %d events (qnet %d) · %d titles · new %d · links %d' % (len(EV), n_q, len(TITLES), len(NEW), len({x[2] for t in L['links'].values() for x in t} | {x[2] for x in L['local'] + L['rel']})))
