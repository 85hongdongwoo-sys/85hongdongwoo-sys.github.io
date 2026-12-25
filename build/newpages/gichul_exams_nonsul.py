"""대학 수시 논술(2026학년도, 인문·사회) — gen_gichul_exam.py EXAMS 에 더해지는 대학별 시험 정의 (2026-12-20)
입력: build/exams/data/nonsul_items.json (문항·제시문·PDF), build/exams/data/nonsul_model/<id>.json (예시 답안·채점 기준)
slug = 'nonsul-<univ_slug>', 연도 = 2026(학년도) 하나. 회차 페이지의 과목 행 = 계열·회차·문항, 버튼 = ▶ 답안 쓰기(/ipsi/nonsul.html?id=…).
문제 PDF: /gichul-gong/nonsul/<univ_slug>/2026/<계열>-<회차>.pdf (원본: /home/claude/nonsul_stage)
쓰기: write_data() — data/gosi/ 카탈로그·ans, overlay/ipsi/nonsul/data/<id>.json(풀기 창·첨삭 워커가 읽는 공개 데이터)"""
import html, json, os, re, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA = os.path.join(ROOT, 'build', 'exams', 'data')
PDFROOT = '/home/claude/gichul-gong'
WEB = '/gichul-gong/nonsul'
YEAR = 2026
SKIP_FLAGS = ('source_incomplete', 'source_broken', 'passage_only')
# PDF 다시 확인 후 뺀 문항: 상명대 A형 수학 9번 — 조건 (다)로 정하면 f(x)=x+4, g(x)=x+2 인데 두 그래프의 교점 C 의 x좌표가 -4/3 이라
# 문제의 'x ≥ 0 에서 정의된' 조건과 모순 (원문 PDF 43쪽 그대로, 대학 예시 답안 없음) (2026-12-20)
SKIP_IDS = {'smu-2026-inmun-Atype-math-01'}
TRACKS = ['인문', '인문사회', '사회']
ICO = {'연세대(미래)': '연미', '고려대(세종)': '고세', '홍익대(세종)': '홍세', '한국외대': '외대', '한국기술교육대': '한기', '한국항공대': '항공',
       '한국공학대': '공학', '서울시립대': '시립', '서울여대': '서여', '숙명여대': '숙명', '성신여대': '성신', '동덕여대': '동덕', '덕성여대': '덕성',
       '이화여대': '이화', '성균관대': '성균', '가톨릭대': '가톨'}


def _j(v):
    if isinstance(v, str):
        try:
            return json.loads(v)
        except Exception:
            return v
    return v


def target_chars(lim):
    """글자 수 제한 글에서 목표 글자 수(합계, 범위는 위쪽) — 못 읽으면 None"""
    s = str(lim or '')
    if '제한 없음' in s and not re.search(r'\d+\s*자', s.split('제한 없음')[0]):
        return None
    s = re.sub(r'\(?±\s*\d+\)?', '', s)
    s = re.sub(r'\([^)]*\)', '', s)
    s = re.sub(r'\d+-\d+\s*:', '', s)
    s = re.sub(r'(^|[ ,])\d+\)', ' ', s)
    s = s.replace(',', '')
    tot = 0
    for m in re.finditer(r'(\d+)\s*자?\s*(?:이상)?\s*[~\-]\s*(\d+)\s*자|(\d+)\s*자', s):
        tot += int(m.group(2) or m.group(3))
    if '각' in s and tot and re.search(r'\d+-\d+\s*,\s*\d+-\d+', str(lim)):
        tot *= len(re.findall(r'\d+-\d+', str(lim)))
    return tot or None


_PTF = os.path.join(DATA, 'nonsul_minutes.json')  # pdftotext 결과 캐시 {"<pdf>#<쪽>": 분|null}
try:
    _PT = json.load(open(_PTF, encoding='utf-8'))
except Exception:
    _PT = {}


def pdf_minutes(pdf, page):
    """선행학습 영향평가 보고서의 '예상 소요 시간 N분'"""
    k = '%s#%s' % (pdf, page)
    if k not in _PT:
        try:
            t = subprocess.run(['pdftotext', '-f', str(page), '-l', str(page), '-layout', pdf, '-'], capture_output=True, text=True, timeout=30).stdout
        except Exception:
            t = ''
        m = re.search(r'예상\s*소요\s*시간\s*([0-9]+)\s*분', t)
        _PT[k] = int(m.group(1)) if m else None
    return _PT[k]


def session_label(i):
    s, t = (i.get('session') or '').replace('-', ' ').strip(), i['track']
    if s.startswith(t):
        return s
    if not s or t.startswith(s):
        return t
    return t + ' ' + s


def load():
    items = {i['id']: i for i in json.load(open(os.path.join(DATA, 'nonsul_items.json'), encoding='utf-8'))}
    U, skipped = {}, []
    md = os.path.join(DATA, 'nonsul_model')
    for f in sorted(os.listdir(md)):
        if not f.endswith('.json'):
            continue
        m = json.load(open(os.path.join(md, f), encoding='utf-8'))
        i = items.get(m['id'])
        if not i:
            continue
        flags = [k for k in SKIP_FLAGS if m.get(k)]
        if flags or m['id'] in SKIP_IDS:
            skipped.append((m['id'], flags or ['조건 모순(PDF 확인)']))
            continue
        lim = str(m.get('limit') or i.get('limit') or '')
        if m['id'] == 'smu-2026-inmun-Atype-kor-07' or re.fullmatch(r'\d{1,2}자', lim):
            lim = '약 %d자' % max(10, int(round(int(m.get('length') or 0), -1)))  # '11자'는 잘못 뽑힌 값 → 예시 답안 길이 기준
        pages = _j(i.get('pages')) or [1, 1]
        stem = os.path.basename(i['pdf'])
        web = '%s/%s/%d/%s' % (WEB, i['univ_slug'], YEAR, stem)
        tc = target_chars(lim)
        mins = pdf_minutes(i['pdf'], pages[0])
        if not mins:
            mins = max(5, min(90, int(round(tc / 20.0)))) if tc else 40
        u = U.setdefault(i['univ_slug'], dict(slug=i['univ_slug'], univ=i['univ'], rows=[]))
        rub = _j(m.get('rubric')) or []
        u['rows'].append(dict(
            id=m['id'].lower(), src_id=m['id'], univ=i['univ'], univ_slug=i['univ_slug'], year=str(YEAR), track=i['track'], session=i.get('session') or '',
            sess=session_label(i), q_no=int(i.get('q_no') or 0), label='%s · 문항 %s' % (session_label(i), i.get('q_no')),
            prompt=m.get('prompt_clean') or i.get('prompt') or '', passages=i.get('passages') or '', limit=lim, target=tc, minutes=mins,
            points=i.get('points') or '', rubric=[dict(name=r.get('name', ''), max=r.get('max', 0), look=r.get('look', '')) for r in rub if isinstance(r, dict)],
            key_points=_j(m.get('key_points')) or [], checklist=_j(m.get('checklist')) or [], common_mistakes=_j(m.get('common_mistakes')) or [],
            model=m.get('model') or '', intent=m.get('intent') or '', length=m.get('length') or '', notice=m.get('data_note') or '',
            pdf=web, page=pages[0], pdf_local=os.path.join(PDFROOT, 'nonsul', i['univ_slug'], str(YEAR), stem)))
    for u in U.values():
        so = {}
        for r in u['rows']:
            so.setdefault(r['sess'], len(so))
        u['rows'].sort(key=lambda r: (TRACKS.index(r['track']) if r['track'] in TRACKS else 9, so[r['sess']], r['q_no']))
        u['tracks'] = sorted({r['track'] for r in u['rows']}, key=lambda t: TRACKS.index(t) if t in TRACKS else 9)
        u['sess'] = list(dict.fromkeys(r['sess'] for r in u['rows']))
    return U, skipped


U, SKIPPED = load()
ORDER = sorted(U, key=lambda s: U[s]['univ'])


def ico(n):
    return ICO.get(n, re.sub(r'\(.*', '', n)[:2])


def _fixes(name, univ):
    nm = re.escape(name)
    return [
        (r'data-m="jik">직렬별</button>', 'data-m="jik">계열별</button>'), (r'data-m="sub">과목별</button>', 'data-m="sub">문항별</button>'),
        (r'과목 고르기', '문항 고르기'), (r'과목 전체', '문항 전체'),
        (r' 필기시험', ''), (r' 공채 필기', ''), (r'(\S) 필기 \(', r'\1 ('),
        (r'(\d{4})~\1(?!\d)', r'\1'),
        (r'(?<![\d.])2026 (%s)' % nm, r'2026학년도 \1'),
        (r'▶ 바로 풀기', '▶ 답안 쓰기'), (r'▶바로 풀기', '▶ 답안 쓰기'), (r'바로 풀기', '답안 쓰기'),
        (r'문제·정답', '문제·예시답안'), (r'전 과목', '전 문항'),
        (r'%s 기출 — 2026 연도·(?:직렬·)?과목별 문제·예시답안 답안 쓰기' % nm, '%s 기출 2026 — 인문·사회 문제·예시답안' % name),
        (r'<li><a href="/ipsi/exam-calendar\.html\?t=gong"><b>2027 공무원 시험 일정</b><span>[^<]*</span></a></li>',
         '<li><a href="/ipsi/g/nonsul.html"><b>대학 논술 기출 전체</b><span>대학별 2026학년도 인문·사회 논술</span></a></li>'),
        (r'<p class="note" style="margin-top:10px">회색 줄은[^<]*</p>', ''),
        (r'공무원·자격증·수능 기출 한곳에', '수능·논술·공무원·자격증 기출 한곳에'),
        (r'(%s)가 ' % re.escape(univ), r'\1가 '),
    ]


def _exam(u):
    name = '%s 논술' % u['univ']
    subs = [r['label'] for r in u['rows']]
    jik = [(t, [r['label'] for r in u['rows'] if r['track'] == t]) for t in u['tracks']]
    if len(u['sess']) > 1:
        jik += [(s, [r['label'] for r in u['rows'] if r['sess'] == s]) for s in u['sess'] if s not in u['tracks']]
    n = len(u['rows'])
    ov = ('%s 2026학년도 수시 논술고사(인문·사회 계열) %d문항이에요. 대학이 공개한 선행학습 영향평가 자료의 문제지를 그대로 올렸고, 문항마다 채점 기준·예시 답안을 정리했어요. '
          '▶ 답안 쓰기를 누르면 새 창에서 펜이나 키보드로 답안을 쓰고, 다 쓰면 예시 답안과 비교하고 채점 기준표로 스스로 점수를 매길 수 있어요. 2026학년도 논술은 2025년 11~12월에 치렀어요.') % (u['univ'], n)
    return dict(name=name, long='%s 수시 논술고사(인문·사회)' % u['univ'], il=[], org=u['univ'], repo='gichul-gong', ico=ico(u['univ']),
                src='대입정보포털 어디가 「대학별 고사 자료 · 선행학습 영향평가 자료」 — %s 2026학년도 논술고사 문항·채점 기준' % u['univ'],
                pri=subs, jik=jik, listpri=True, subj='인문·사회 논술', ov=ov, nonsul=u['slug'], fix=_fixes(name, u['univ']))


EXAMS = {'nonsul-' + s: _exam(U[s]) for s in ORDER}


def _grade(i):
    """규칙 채점 데이터(build/exams/data/nonsul_grade/<id>.json — nonsul_grade_build.js 가 만듦, src:hand 는 손 데이터)"""
    f = os.path.join(DATA, 'nonsul_grade', i + '.json')
    if not os.path.exists(f):
        return None
    g = json.load(open(f, encoding='utf-8'))
    g.pop('notes', None)
    return g


def pub(r):
    """풀기 창·첨삭 워커용 공개 데이터 (워커가 읽는 필드: prompt, passages, limit, rubric, key_points/model, univ, year, track) + grade(규칙 채점)"""
    d = _pub(r)
    g = _grade(r['id'])
    if g:
        for l in g.get('levels') or []:
            if l.get('text') == d.get('model'):
                l['text'] = '@model'
        d['grade'] = g
    return d


def _pub(r):
    return dict(id=r['id'], univ=r['univ'], univ_slug=r['univ_slug'], year=r['year'], track=r['track'], session=r['session'], label=r['label'],
                prompt=r['prompt'], passages=r['passages'], limit=r['limit'], target=r['target'], minutes=r['minutes'], points=r['points'],
                rubric=r['rubric'], key_points=r['key_points'], checklist=r['checklist'], common_mistakes=r['common_mistakes'], model=r['model'],
                intent=r['intent'], notice=r['notice'], pdf=r['pdf'], page=r['page'], page_url='/ipsi/g/nonsul-%s/%d.html' % (r['univ_slug'], YEAR))


def write_data():
    gd = os.path.join(ROOT, 'data', 'gosi')
    od = os.path.join(ROOT, 'overlay', 'ipsi', 'nonsul', 'data')
    os.makedirs(od, exist_ok=True)
    for f in os.listdir(od):
        if f.endswith('.json'):
            os.remove(os.path.join(od, f))
    idx = []
    for s in ORDER:
        u = U[s]
        sl = 'nonsul-' + s
        labels = [r['label'] for r in u['rows']]
        json.dump({'code': 'adiga', 'years': {str(YEAR): {'s': labels, 'bk': [], 'date': '2025년 11월', 'nans': 0}}},
                  open(os.path.join(gd, sl + '_catalog.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        json.dump({'date': '2025년 11~12월', 'ans': {l: '' for l in labels}, 'n': {l: 1 for l in labels},
                   'pdf': {r['label']: r['pdf'] for r in u['rows']}, 'dap': ''},
                  open(os.path.join(gd, 'ans', '%s_%d.json' % (sl, YEAR)), 'w', encoding='utf-8'), ensure_ascii=False)
        for r in u['rows']:
            json.dump(pub(r), open(os.path.join(od, r['id'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        idx.append([s, u['univ'], len(u['rows']), '·'.join(u['tracks']), ico(u['univ'])])
    json.dump(idx, open(os.path.join(od, '_index.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(_PT, open(_PTF, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return idx


def size(p):
    try:
        n = os.path.getsize(p)
    except OSError:
        return ''
    return ('%.1fMB' % (n / 1048576)) if n >= 1048576 else ('%dKB' % round(n / 1024))


def solve_url(r):
    return '/ipsi/nonsul.html?id=' + r['id']


def build(eslug, y, S, VOTE, style, script):
    """회차 페이지 P (공무원 회차 페이지와 같은 틀). S = gen_sobang_seungjin_gichul 모듈"""
    u = U[EXAMS[eslug]['nonsul']]
    rows = u['rows']
    esc = html.escape
    go = lambda r: '<a class="gx-omr sg-solve" href="%s" data-href="%s">▶ 답안 쓰기</a>' % (esc(solve_url(r)), esc(solve_url(r)))
    meta = lambda r: ' · '.join(x for x in [r['limit'], ('%s점' % r['points']) if str(r['points']).strip() not in ('', 'None') else '', '예상 %d분' % r['minutes'], size(r['pdf_local'])] if x)
    files = ''.join(S.frow(r['label'], r['pdf'] + ('#page=%d' % r['page'] if r['page'] > 1 else ''), esc(meta(r)), go(r)) for r in rows)
    # 논제·채점 기준 요약 (공무원 '문항 지도' 자리, 같은 어두운 상자)
    shown = rows[:6] if len(rows) > 6 else rows
    stabs = ''.join('<button type="button" class="gx-st%s" data-s="%d">%s</button>' % (' on' if j == 0 else '', j, '문항 %d' % r['q_no'] if len(u['sess']) == 1 else esc(r['label'].replace(' · 문항 ', ' '))) for j, r in enumerate(shown))
    sel = ('<select class="gx-ssel" aria-label="다른 문항 고르기"><option value="">다른 문항 ▾</option>%s</select>' % ''.join(
        '<option value="%d">%s</option>' % (j, esc(r['label'])) for j, r in enumerate(rows) if j >= len(shown))) if len(rows) > len(shown) else ''
    sums = []
    for j, r in enumerate(rows):
        p = re.sub(r'\s+', ' ', r['prompt']).strip()
        p = p if len(p) <= 260 else p[:258].rstrip() + '…'
        rb = ''.join('<li><span>%s</span><b>%s점</b></li>' % (esc(re.sub(r'\s+', ' ', str(x['name']))), esc(str(x['max']))) for x in r['rubric'])
        sums.append('<div class="gx-grid ns-sum" data-s="%d"%s><p class="ns-lb">%s · %s</p><p class="ns-pr">%s</p>%s'
                    '<a class="gx-go ns-go sg-solve" href="%s" data-href="%s">▶ 이 문항 답안 쓰기</a></div>' % (
                        j, '' if j == 0 else ' hidden', esc(r['label']), esc(r['limit']), esc(p),
                        ('<p class="ns-rh">채점 항목 (100점 기준)</p><ul class="ns-rb">%s</ul>' % rb) if rb else '', esc(solve_url(r)), esc(solve_url(r))))
    style = style.replace('</style>', '''.ns-sum{display:block!important;max-width:none}.ns-sum[hidden]{display:none!important}
.ns-lb{margin:0 0 6px;font-size:12.5px;color:#C9CDE6}.ns-pr{margin:0 0 10px;font-size:14px;line-height:1.65;color:#fff}
.ns-rh{margin:0 0 4px;font-size:12.5px;color:#C9CDE6}.ns-rb{list-style:none;margin:0 0 12px;padding:0}.ns-rb li{display:flex;justify-content:space-between;gap:10px;padding:7px 0;border-top:1px dashed rgba(255,255,255,.22);font-size:13.5px;color:#E4E6F5}
.ns-rb li b{flex:none;font-weight:600;color:#fff}.ns-rb li span{min-width:0;overflow-wrap:anywhere}
.ns-go{display:inline-flex!important;flex-direction:row!important;min-height:34px!important;padding:0 14px;border-radius:17px!important;font-size:13px!important;font-weight:600!important}
</style>''')
    n = len(rows)
    tool = ('<section class="card tool" id="tool">' + style +
            '<h2>%d학년도 %s 논술 (인문·사회)</h2>' % (y, esc(u['univ'])) +
            '<p class="note">%d문항 문제지와 채점 기준·예시 답안이에요. 문항 옆 <b>▶ 답안 쓰기</b>를 누르면 새 창에 문제지와 답안지가 함께 뜨고, 펜이나 키보드로 쓴 뒤 예시 답안과 비교하고 채점 기준표로 스스로 채점해요.</p>' % n +
            '<div class="gx-box gx-files">%s</div>' % files +
            '<div class="gx-p" data-i="0" data-ex="nonsul-%s-%d" data-per="1" data-subs="%s">' % (u['slug'], y, esc('|'.join(r['label'] for r in rows))) +
            '<div class="gx-box gx-map"><div class="gx-bh"><h3>논제·채점 기준 요약</h3><span>문항을 누르면 논제와 채점 항목</span></div><div class="gx-stabs">%s%s</div>%s'
            '<p class="gx-info">채점 항목은 대학이 공개한 채점 기준을 100점으로 맞춰 정리한 거예요. 예시 답안은 답안 쓰기 창에서 제출한 뒤 볼 수 있어요.</p></div></div>' % (stabs, sel, ''.join(sums)) +
            '<div class="gx-vt"><p>체감 난이도 <span class="gx-vn"></span></p><div class="gx-vs">%s</div></div></section>' % VOTE, script)
    tr = '·'.join(u['tracks'])
    first = rows[0]
    P = dict(slug='g-nonsul-%s-%d' % (u['slug'], y), url='/ipsi/g/nonsul-%s/%d.html' % (u['slug'], y), sec=('시험·자격증', '/ipsi/'),
             crumb3=' › <a href="/ipsi/g/nonsul.html">논술</a> › <a href="/ipsi/g/nonsul-%s.html">%s</a> › %d학년도' % (u['slug'], esc(u['univ']), y),
             nosafe=True, warn='', name='%d학년도 %s 논술 기출 — 인문·사회 %d문항 문제·예시답안' % (y, u['univ'], n),
             h1='%d학년도 %s <b>논술 기출</b>' % (y, esc(u['univ'])),
             lead='%s %d학년도 수시 논술고사(%s) %d문항이에요. 문제지 PDF를 받고, 문항마다 답안을 직접 써 보고 예시 답안·채점 기준으로 스스로 채점해요.' % (esc(u['univ']), y, tr, n),
             desc='%s 논술 기출 %d학년도(2025년 시행) %s 계열 %d문항 — 문제지 PDF, 출제 의도, 채점 기준, 예시 답안. 펜·키보드로 답안을 쓰고 예시 답안과 비교하는 무료 연습 창.' % (u['univ'], y, tr, n),
             tool=tool,
             rel='<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul><li><a href="/ipsi/g/nonsul.html"><b>대학 논술 기출 전체</b><span>대학별 2026학년도 인문·사회</span></a></li>'
                 '<li><a href="/ipsi/g/suneung.html"><b>수능 기출</b><span>수능 최저 대비 학년도별</span></a></li></ul></section>',
             body=[('%d학년도 %s 논술 개요' % (y, esc(u['univ'])),
                    '<p>%s 수시 논술전형 %s 계열 문항이에요. 대학이 대입정보포털 어디가에 올린 선행학습 영향평가 자료에서 문제지·출제 의도·채점 기준을 옮겨 왔어요. 회차·계열별로 문항이 나뉘어 있고, 글자 수 제한과 배점이 문항마다 달라요.</p>' % (esc(u['univ']), tr)),
                   ('답안 쓰기 쓰는 법', '<p>문항 옆 ▶ 답안 쓰기를 누르면 새 창에 문제지와 답안지가 함께 떠요. 답안지는 원고지 줄 위에 펜(터치·태블릿 펜)으로 쓰거나 키보드로 입력할 수 있어요. 글자 수가 제한 대비 몇 %인지 바로 보이고, 남은 시간 타이머로 실전처럼 연습해요. 제출하면 예시 답안·핵심 요소·자주 하는 실수를 볼 수 있어요.</p>'),
                   ('채점 기준 보는 법', '<p>위의 「논제·채점 기준 요약」에서 문항을 누르면 논제와 채점 항목별 배점이 나와요. 대학마다 배점 방식이 달라 100점 기준으로 맞췄어요. 답안을 쓰기 전에 어떤 항목에 점수가 걸려 있는지 먼저 보면 구성을 잡기 쉬워요.</p>')],
             faq=[('%s 논술 기출 문제는 어디서 나온 건가요?' % u['univ'], '%s이 대입정보포털 어디가에 공개한 %d학년도 선행학습 영향평가 자료(논술고사 문항·출제 의도·채점 기준)예요. 문제지는 그 자료의 해당 쪽을 그대로 올렸어요.' % (u['univ'], y)),
                  ('예시 답안은 대학이 낸 건가요?', '아니요. 대학이 공개한 예시 답안·채점 기준을 바탕으로 홍라이프가 정리한 답안이에요. 채점 기준의 핵심 요소가 모두 들어가도록 썼고, 글자 수 제한에 맞췄어요.'),
                  ('무료인가요?', '네, 모두 무료예요. 답안을 쓴 뒤 예시 답안과 비교하고, 채점 기준 체크리스트로 스스로 점수를 매길 수 있어요.'),
                  ('손으로 쓴 답안도 되나요?', '네. 답안지 위에 펜(터치·태블릿 펜)으로 쓰고, 다 쓰면 예시 답안과 나란히 놓고 비교할 수 있어요.')],
             src='<li>대입정보포털 어디가(한국대학교육협의회) 「대학별 고사 자료」 — %s %d학년도 선행학습 영향평가 자료 (2026-12-20 확인)</li>' % (esc(u['univ']), y))
    P['faq'][0] = (P['faq'][0][0], _josa_i(P['faq'][0][1], u['univ']))
    return P


def _josa_i(t, org):
    c = org[-1]
    if '가' <= c <= '힣' and not (ord(c) - 0xAC00) % 28:
        t = t.replace(org + '이 ', org + '가 ')
    return t


def fix_list(h, s):
    """대학별 목록 페이지(run_list 결과)에서 공무원용 문구(최종정답·연도별 채점 등)를 논술에 맞게 바꾼다"""
    u = U[s]
    n, tr, nm = len(u['rows']), '·'.join(u['tracks']), u['univ']
    ses = ', '.join(u['sess']) if set(u['sess']) != set(u['tracks']) else ''
    desc = ('%s 논술 기출 2026학년도(2025년 시행) %s 계열 %d문항 — 문제지 PDF, 출제 의도, 채점 기준, 문항별 예시 답안. 답안을 펜·키보드로 직접 쓰고 예시 답안과 비교하는 무료 연습.' % (nm, tr, n))
    h = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*', lambda m: m.group(1) + html.escape(desc), h)
    h = re.sub(r'("@type": "WebApplication", "name": "[^"]*", "url": "[^"]*", "description": ")[^"]*', lambda m: m.group(1) + desc, h)
    h = re.sub(r'<p class="lead">.*?</p>', lambda m: '<p class="lead">%s 2026학년도 수시 논술고사(%s) %d문항을 모았어요. 대학이 공개한 문제지와 채점 기준, 문항별 예시 답안이 있고, ▶ 답안 쓰기로 직접 써 보고 예시 답안과 비교해요.</p>' % (html.escape(nm), tr, n), h, count=1, flags=re.S)
    h = re.sub(r'(<h3>[^<]*기출, 무엇이 있나요</h3>)<p>.*?</p>', lambda m: m.group(1) + '<p>2026학년도(2025년 11~12월 시행) %s 수시 논술고사 %s 계열 문항이에요. %s모두 %d문항이에요. 대학이 공개한 선행학습 영향평가 자료의 문제지를 그대로 올리고, 채점 기준에 맞춘 예시 답안을 문항마다 정리했어요.</p>' % (html.escape(nm), tr, ('회차·유형은 %s이고, ' % html.escape(ses)) if ses else '', n), h, count=1, flags=re.S)
    faq = [('%s 논술 기출은 어떤 문항이 있나요?' % nm, '2026학년도 %s 계열 %d문항%s이 있어요. 다른 학년도와 자연 계열은 이어서 넣을 예정이에요.' % (tr, n, ('(%s)' % ses) if ses else '')),
           ('예시 답안은 어디서 나온 건가요?', '대학 공식 답안이 아니라, %s 공개한 채점 기준·예시 답안을 바탕으로 홍라이프가 문항별로 정리한 답안이에요. 답안 쓰기 창에서 제출한 뒤 볼 수 있어요.' % _josa_ga(nm)),
           ('답안 쓰기는 어떻게 열리나요?', '새 창에 문제지와 원고지 답안지가 함께 열려요. 펜이나 키보드로 쓰고 제출하면 예시 답안과 비교하고 채점 기준표로 스스로 채점해요. 원래 목록 페이지는 그대로 남아 있어요.'),
           ('무료인가요?', '네, 모두 무료예요. 채점 기준 체크리스트로 스스로 점수를 매길 수 있어요.')]
    h = re.sub(r'<section class="card faq">.*?</section>', lambda m: '<section class="card faq"><h2>자주 묻는 질문</h2>' + ''.join('<details><summary>%s</summary><p>%s</p></details>' % (html.escape(q), html.escape(a)) for q, a in faq) + '</section>', h, count=1, flags=re.S)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    h = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', h, count=1, flags=re.S)
    h = re.sub(r'(<b>2026학년도 [^<]* 논술 답안 쓰기</b><span>)[^<]*', lambda m: m.group(1) + '문항별 문제·예시답안', h)
    h = h.replace('<b>2026학년도 %s 논술 답안 쓰기</b>' % html.escape(nm), '<b>2026학년도 %s 논술 기출</b>' % html.escape(nm))
    return h


def _josa_ga(org):
    c = org[-1]
    return org + ('이 ' if '가' <= c <= '힣' and (ord(c) - 0xAC00) % 28 else '가 ')
