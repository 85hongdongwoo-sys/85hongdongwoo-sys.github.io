"""교원임용(중등) 1차 기출 — gen_gichul_exam.py EXAMS 에 더해지는 과목별 시험 정의 (2026-12-20)
입력: build/exams/data/imyong_papers.json (한국교육과정평가원 문제지 → 우리 저장소 PDF·공식 정답, build/exams/imyong_organize.py·imyong_build_pdfs.py)
      build/exams/data/imyong_model/*.py (문항별 예시 답안·인정 표현·핵심어 — 홍라이프 작성, 공식 답안 아님)
slug = imyong-edu(교육학)·imyong-kor·imyong-eng·imyong-math·imyong-art, 연도 = 학년도.
- 객관식 회차(교육학 2003~2013, 전공 2009~2013): 공식 정답으로 omr.html 바로 풀기 (공무원 회차와 같은 틀)
- 서술형 회차(2014~): 행마다 ▶ 답안 쓰기(/ipsi/imyong-dap.html?id=…) — 예시 답안 데이터가 있는 회차만. 없으면 문제지 PDF만.
- 옛 서답형(전공 2002~2008)·정답 없는 회차: 문제지 PDF만
쓰기: write_data() — data/gosi/ 카탈로그·ans, overlay/ipsi/imyong/data/<id>.json(답안 창이 읽는 공개 데이터)"""
import glob, hashlib, html, importlib.util, json, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA = os.path.join(ROOT, 'build', 'exams', 'data')
HID = lambda s: hashlib.md5(s.encode()).hexdigest()[:8]
SUBJ = [('imyong-edu', '교육학', '교육'), ('imyong-kor', '국어', '국어'), ('imyong-eng', '영어', '영어'), ('imyong-math', '수학', '수학'), ('imyong-art', '미술', '미술')]
PAPERS = json.load(open(os.path.join(DATA, 'imyong_papers.json'), encoding='utf-8'))
# 2차 내려받기(2026-12-20): 중등 나머지 전공 전부 + 초등·유치원·특수(유치원·초등) — imyong_organize2.py → imyong_build_pdfs2.py
try:
    _P2 = json.load(open(os.path.join(DATA, 'imyong_papers2.json'), encoding='utf-8'))
except Exception:
    _P2 = []
PAPERS += _P2
GROUP = {'imyong-cho': '초등', 'imyong-yu': '유치원', 'imyong-sp-cho': '특수', 'imyong-sp-yu': '특수'}  # 목록 묶음(나머지는 중등)
_ICO = {'imyong-sp-cho': '특초', 'imyong-sp-yu': '특유', 'imyong-special': '특수', 'imyong-cho': '초등', 'imyong-yu': '유치', 'imyong-csoc': '공사', 'imyong-csci': '공과'}
_seen = {s for s, _, _ in SUBJ}
for _p in sorted(_P2, key=lambda p: (p['slug'] in GROUP, list(GROUP).index(p['slug']) if p['slug'] in GROUP else 0, p['name'])):
    if _p['slug'] not in _seen:
        _seen.add(_p['slug']); SUBJ.append((_p['slug'], _p['name'], _ICO.get(_p['slug'], _p['name'].replace('·', '')[:2])))
NAME = {s: n for s, n, _ in SUBJ}
ICO = {s: i for s, _, i in SUBJ}
ORDER_LAB = ['교육학 논술', '교육학 논술(추가 시험)', '교육학', '교육학(공통)', '교육학(영양교사)', '특수교육학', '교직논술', '논술', '교육과정A', '교육과정B', '교육과정',
             '전공A', '전공B', '전공', '전공(객관식)', '전공(서답형)', '전공(전국)', '전공(서울·인천)']


def _models():
    M = {}
    for f in sorted(glob.glob(os.path.join(DATA, 'imyong_model', '*.py'))):
        sp = importlib.util.spec_from_file_location('imm_' + os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        M.update(m.M)
    return M


MODELS = _models()


def pid(p):
    """답안 창 id: imyong-edu-2027, imyong-edu-2014-2(추가 시험), imyong-kor-2027-a"""
    base = '%s-%d' % (p['slug'], p['y'])
    if p['label'].startswith('교육학 논술'):
        return base + ('-2' if '추가' in p['label'] else '')
    if p['label'] in ('전공A', '전공B'):
        return base + '-' + p['label'][-1].lower()
    if p['label'] in ('교육과정A', '교육과정B'):
        return base + '-g' + p['label'][-1].lower()
    if p['label'] == '교직논술':
        return base + '-ns'
    return base + '-' + HID(p['label'])


def minutes(p):
    t = ''
    try:
        import subprocess
        t = subprocess.run(['pdftotext', '-l', '1', '/home/claude' + p['pdf'], '-'], capture_output=True, text=True, timeout=30).stdout
    except Exception:
        pass
    m = re.search(r'시험\s*시간\s*(\d+)\s*분', t)
    return int(m.group(1)) if m else (60 if p['slug'] == 'imyong-edu' else 90)


_RV = re.compile(r'\s*[\(\[（]?\s*(?:※\s*)?검토\s*필요[^)\]）\n]*[\)\]）]?')
_clean = lambda t: _RV.sub('', t or '').strip()


def _items(p, mo):
    """예시 답안 모듈 → 답안 창 문항 목록. 교육학은 1문항(논술), 전공은 문항 목록 그대로"""
    if 'items' in mo:
        out = []
        for it in mo['items']:
            d = dict(no=it['no'], kind=it['kind'], pts=it['pts'], q=_clean(it.get('q', '')), model=_clean(it['model']), check=[list(c) for c in it.get('check', [])])
            if it['kind'] == '기입':
                d['blanks'] = [dict(lab=b[0], ans=list(b[1])) for b in it['blanks']]
                if it.get('strict'):
                    d['strict'] = 1
            else:
                d['parts'] = [_part(x) for x in it.get('parts', [])]
            out.append(d)
        return out
    return [dict(no='논술', kind='논술', pts=20, q=mo['q'], model=mo['model'], check=[list(c) for c in mo['check']], parts=[_part(x) for x in mo['parts']])]


def _part(x):
    d = dict(name=x[0], pts=x[1], kw=[list(g) for g in x[2]], need=x[3])
    if len(x) > 4:
        d.update(form=1, len=x[4])
    return d


def rows_for(slug, y):
    rs = [p for p in PAPERS if p['slug'] == slug and p['y'] == y]
    return sorted(rs, key=lambda p: ORDER_LAB.index(p['label']) if p['label'] in ORDER_LAB else 99)


def years(slug):
    return sorted({p['y'] for p in PAPERS if p['slug'] == slug}, reverse=True)


def objective(slug, y):
    rs = rows_for(slug, y)
    return all(p.get('key') for p in rs)


def size(n):
    return ('%.1fMB' % (n / 1048576)) if n >= 1048576 else ('%dKB' % round(n / 1024))


def title(p):
    return '%d학년도 %s%s %s' % (p['y'], '' if p['slug'] in GROUP else '중등 ', NAME[p['slug']], p['label'] if p['slug'] != 'imyong-edu' else p['label'].replace('교육학 ', ''))


def write_data():
    gd = os.path.join(ROOT, 'data', 'gosi')
    od = os.path.join(ROOT, 'overlay', 'ipsi', 'imyong', 'data')
    os.makedirs(od, exist_ok=True)
    for f in os.listdir(od):
        if f.endswith('.json'):
            os.remove(os.path.join(od, f))
    idx, nmodel = [], 0
    for slug, nm, _ in SUBJ:
        cat = {'code': 'kice', 'years': {}}
        for y in years(slug):
            rs = rows_for(slug, y)
            labs = [p['label'] for p in rs]
            cat['years'][str(y)] = {'s': labs, 'bk': [], 'date': '%d학년도' % y, 'ldate': '%d학년도' % y, 'nans': 1 if objective(slug, y) else 0}
            aj = {'date': '%d학년도' % y, 'ans': {}, 'n': {}, 'pdf': {}, 'dap': '', 'pts': {}, 'extra': []}
            for p in rs:
                aj['ans'][p['label']] = p.get('key') or ''
                aj['n'][p['label']] = len(p.get('key') or '') or 1
                aj['pdf'][p['label']] = p['pdf']
                if p.get('pts'):
                    aj['pts'][p['label']] = p['pts']
                if p.get('script_pdf'):
                    aj['extra'].append(['%s 듣기 대본' % p['label'], p['script_pdf'], '공식 듣기 대본 PDF'])
                mo = MODELS.get(pid(p))
                if mo:
                    its = _items(p, mo)
                    d = dict(id=pid(p), slug=slug, subj=nm, year=y, label=p['label'], title=title(p), pdf=p['pdf'], pages=p.get('pages'),
                             minutes=mo.get('minutes') or minutes(p), total=sum(i['pts'] for i in its), items=its,
                             note=mo.get('note') or ('문항마다 답을 쓰고 맨 아래 답안 제출을 누르면 채점 결과와 예시 답안이 나와요. 기입형은 정답 표현과 비교해 바로 채점하고, 서술형은 핵심어로 예상 점수 범위를 보여 줘요.' if slug != 'imyong-edu' else '오른쪽 칸에 서론·본론·결론을 갖추어 논술하고 답안 제출을 누르면 배점 항목별 예상 점수와 예시 답안이 나와요.'),
                             page_url='/ipsi/g/%s/%d.html' % (slug, y))
                    json.dump(d, open(os.path.join(od, d['id'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
                    nmodel += len(its)
            json.dump(aj, open(os.path.join(gd, 'ans', '%s_%d.json' % (slug, y)), 'w', encoding='utf-8'), ensure_ascii=False)
        json.dump(cat, open(os.path.join(gd, slug + '_catalog.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        idx.append(['교원임용 %s 기출' % nm, '/ipsi/g/%s.html' % slug, '%d~%d학년도' % (min(years(slug)), max(years(slug)))])
    json.dump(idx, open(os.path.join(od, '_index.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return nmodel


def has_model(p):
    return pid(p) in MODELS


def solve_url(p):
    return '/ipsi/imyong-dap.html?id=' + pid(p)


def _fixes(nm):
    return [(r'2027 공무원 시험 일정', '교원임용 선발·경쟁률'), (r'/ipsi/exam-calendar\.html\?t=gong', '/ipsi/imyong.html'),
            (r'공무원·자격증·수능 기출 한곳에', '공무원·임용·자격증·수능 기출 한곳에'),
            (r'(\d{4}) 교원임용 (\S+) 필기 \(\d{4}학년도 시행\)', r'\1학년도 중등 임용 1차 \2 (객관식)'), (r'(?<![\d.])(\d{4}) 교원임용 ', r'\1학년도 임용 '),
            (r'\d+과목 문제지와 공식 최종정답', '문제지와 공식 정답'), (r' 필기시험 \d+과목 문제지와 최종정답', ' 문제지와 공식 정답'), (r'(\d{4})학년도 치른', r'\1학년도'),
            (r'최종정답', '정답'), (r'과목별로 바로 풀고 채점해요', '▶ 바로 풀기로 문제지와 OMR을 띄워 바로 채점해요'), (r'그 과목 문항만', '전 문항을'), (r'\(이의제기 반영\)', ''), (r' — \d+과목 문제·정답', ' — 문제·정답'),
            (r'과목 하나만 풀 수 있나요\?', '바로 풀기는 어떻게 하나요?'), (r'네\. 과목 옆', '문제지 옆'), (r'/ipsi/omr\.html\?(?!auth=1)', '/ipsi/omr.html?auth=1&')]


GFIX = [(r'중등학교교사 임용후보자 선정경쟁시험', '유치원·초등학교·특수학교 교사 임용후보자 선정경쟁시험'), (r'중등학교교사', '유치원·초등학교·특수학교 교사'),
        (r'중등교사임용시험', '초등교사임용시험'), (r'중등 임용 1차', '임용 1차'), (r'중등 1차', '1차'), (r'중등 임용', '임용')]


def _exam(slug, nm):
    ys = years(slug)
    ov = {'imyong-edu': '교육학은 1차 1교시(60분)에 봐요. 2014학년도부터는 20점짜리 논술형 1문항(논술의 내용 15점 + 구성·표현 5점)이고, 그 전에는 객관식(40~60문항)이었어요.',
          'imyong-kor': '국어는 1차 2교시 전공 A, 3교시 전공 B로 나뉘고 기입형·서술형 문항이 섞여 있어요. 2013학년도까지는 객관식 40문항이었어요.',
          'imyong-eng': '영어는 1차 전공 A·B로 나뉘고 기입형·서술형 문항이 섞여 있어요. 전공 A에는 듣기 문항이 있어요. 2013학년도까지는 객관식 40문항이었어요.',
          'imyong-math': '수학은 1차 전공 A·B로 나뉘고 기입형·서술형 문항이 섞여 있어요. 2013학년도까지는 객관식 40문항이었어요.',
          'imyong-art': '미술은 1차 전공 A·B로 나뉘고, 작품 도판(컬러)을 보고 답하는 문항이 많아요. 문제지 뒤에 컬러 도판을 붙여 한 파일로 올렸어요.'}.get(slug) or (
          '%s 임용 1차는 2013학년도부터 교직논술(1교시)과 교육과정 A·B(2·3교시)로 나뉘어요. 그 전에는 교육학(객관식)·논술·교육과정으로 봤어요.' % NAME[slug] if slug in GROUP else
          '%s 교사 임용 1차는 2014학년도부터 1교시 교육학 논술과 2·3교시 전공 A·B(기입형·서술형)로 치러요. 2009~2013학년도에는 객관식, 그 전에는 서답형 문항이었어요.' % NAME[slug])
    return dict(name='교원임용 %s' % nm, long='중등학교교사 임용후보자 선정경쟁시험 1차 %s' % nm, il=[], org='한국교육과정평가원', repo='gichul-gong2' if slug == 'imyong-art' else 'gichul-gong',
                ico=ICO[slug], src='한국교육과정평가원 「기출문제 · 중등교사임용시험」 게시판', listpri=True, pri=ORDER_LAB, subj='%s 1차' % nm, ov=ov,
                imyong=slug, fix=_fixes(nm) + (GFIX if slug in GROUP else []), gaan=0)


EXAMS = {s: _exam(s, n) for s, n, _ in SUBJ}


def build(eslug, y, S, VOTE, style, script, GE):
    """서술형·서답형 회차 페이지 P (공무원 회차 페이지와 같은 틀)"""
    esc = html.escape
    nm = NAME[eslug]
    rs = rows_for(eslug, y)
    go = lambda p: ('<a class="gx-omr sg-solve" href="%s" data-href="%s">▶ 답안 쓰기</a>' % (esc(solve_url(p)), esc(solve_url(p)))) if has_model(p) else ''
    def meta(p):
        mo = MODELS.get(pid(p))
        bits = []
        if mo:
            its = _items(p, mo)
            bits.append('%d문항 · %d점' % (len(its), sum(i['pts'] for i in its)))
        bits.append('%d쪽' % p['pages'] if p.get('pages') else '')
        bits.append(size(p['size']))
        if not mo:
            bits.append('문제지')
        return ' · '.join(b for b in bits if b)
    files = ''.join(S.frow('%s 문제' % p['label'], p['pdf'], esc(meta(p)), go(p)) for p in rs)
    for p in rs:
        if p.get('script_pdf'):
            files += S.frow('%s 듣기 대본' % p['label'], p['script_pdf'], '공식 듣기 대본')
    withm = [p for p in rs if has_model(p)]
    # 문항 요약 (공무원 '문항 지도' 자리, 같은 어두운 상자)
    sums, tabs = [], []
    for j, p in enumerate(withm):
        its = _items(p, MODELS[pid(p)])
        tabs.append('<button type="button" class="gx-st%s" data-s="%d">%s</button>' % (' on' if j == 0 else '', j, esc(p['label'].replace('교육학 ', ''))))
        li = ''.join('<li><span>%s%s · %s</span><b>%s점</b></li>' % (esc(str(i['no'])), '번' if str(i['no']).isdigit() else '', {'기입': '기입형', '논술': '논술형'}.get(i['kind'], '서술형'), i['pts']) for i in its) if len(its) > 1 else \
             ''.join('<li><span>%s</span><b>%s점</b></li>' % (esc(x['name']), x['pts']) for x in its[0]['parts'])
        sums.append('<div class="gx-grid ns-sum" data-s="%d"%s><p class="ns-lb">%s · %s</p><p class="ns-pr">%s</p><p class="ns-rh">%s</p><ul class="ns-rb">%s</ul>'
                    '<a class="gx-go ns-go sg-solve" href="%s" data-href="%s">▶ 답안 쓰기</a></div>' % (
                        j, '' if j == 0 else ' hidden', esc(title(p)), '%d문항' % len(its) if len(its) > 1 else '논술형 1문항 20점',
                        esc(its[0]['q'] if len(its) == 1 else '기입형은 정답 표현과 비교해 바로 채점하고, 서술형은 핵심어로 예상 점수 범위를 보여 줘요. 답안 제출을 누르면 문항별 예시 답안이 나와요.'),
                        '배점 항목' if len(its) == 1 else '문항별 배점', li, esc(solve_url(p)), esc(solve_url(p))))
    style = style.replace('</style>', '''.ns-sum{display:block!important;max-width:none}.ns-sum[hidden]{display:none!important}
.ns-lb{margin:0 0 6px;font-size:12.5px;color:#C9CDE6}.ns-pr{margin:0 0 10px;font-size:14px;line-height:1.65;color:#fff}
.ns-rh{margin:0 0 4px;font-size:12.5px;color:#C9CDE6}.ns-rb{list-style:none;margin:0 0 12px;padding:0;max-height:300px;overflow:auto}.ns-rb li{display:flex;justify-content:space-between;gap:10px;padding:7px 0;border-top:1px dashed rgba(255,255,255,.22);font-size:13.5px;color:#E4E6F5}
.ns-rb li b{flex:none;font-weight:600;color:#fff}.ns-rb li span{min-width:0;overflow-wrap:anywhere}
.ns-go{display:inline-flex!important;flex-direction:row!important;min-height:34px!important;padding:0 14px;border-radius:17px!important;font-size:13px!important;font-weight:600!important}
</style>''')
    mapbox = ''
    if withm:
        mapbox = ('<div class="gx-p" data-i="0" data-ex="%s-%d" data-per="1" data-subs="%s">' % (eslug, y, esc('|'.join(p['label'] for p in withm))) +
                  '<div class="gx-box gx-map"><div class="gx-bh"><h3>%s</h3><span>%s</span></div><div class="gx-stabs">%s</div>%s'
                  '<p class="gx-info">예시 답안은 홍라이프가 문제지의 배점 항목에 맞춰 쓴 것으로, 한국교육과정평가원 공식 답안이 아니에요.</p></div></div>' % (
                      '배점 항목' if eslug == 'imyong-edu' else '문항 구성', '답안 제출 → 예상 점수·예시 답안', ''.join(tabs), ''.join(sums)))
    if not withm:  # 투표 스크립트가 .gx-p 를 찾으므로 빈 상자를 둔다
        mapbox = '<div class="gx-p" data-i="0" data-ex="%s-%d" data-per="1" data-subs="" hidden></div>' % (eslug, y)
    n_items = sum(len(_items(p, MODELS[pid(p)])) for p in withm)
    note = ('문제지와 문항별 예시 답안이에요. <b>▶ 답안 쓰기</b>를 누르면 새 창에 문제지와 답안 칸이 함께 뜨고, 답을 쓴 뒤 <b>답안 제출</b>을 누르면 채점 결과와 예시 답안이 바로 나와요.' if withm else
            '한국교육과정평가원이 공개한 문제지예요. 이 학년도는 아직 예시 답안이 없어 문제지 PDF만 올렸어요.')
    tool = ('<section class="card tool" id="tool">' + style +
            '<h2>%d학년도 중등 임용 1차 %s</h2>' % (y, esc(nm)) + '<p class="note">%s</p>' % note +
            '<div class="gx-box gx-files">%s</div>' % files + mapbox +
            '<div class="gx-vt"><p>체감 난이도 <span class="gx-vn"></span></p><div class="gx-vs">%s</div></div></section>' % VOTE, script)
    labs = '·'.join(p['label'] for p in rs)
    kw = '교육학 논술' if eslug == 'imyong-edu' else '%s 전공' % nm
    P = dict(slug='g-%s-%d' % (eslug, y), url='/ipsi/g/%s/%d.html' % (eslug, y), sec=('시험·자격증', '/ipsi/'),
             crumb3=' › <a href="/ipsi/g/%s.html">교원임용 %s</a> › %d학년도' % (eslug, esc(nm), y), nosafe=True, warn='',
             name='%d학년도 임용 %s 기출 — 중등 1차 %s 문제%s' % (y, nm, labs, '·예시답안·채점' if withm else ''),
             h1='%d학년도 임용 %s <b>기출</b>' % (y, esc(nm)),
             lead='%d학년도 중등학교교사 임용 1차 %s(%s) 문제지예요.%s' % (y, esc(nm), esc(labs), ' 답안을 직접 써 보고 답안 제출을 누르면 기입형은 바로 채점되고, 서술형은 핵심어로 예상 점수 범위와 예시 답안을 보여 줘요.' if withm else ''),
             desc='%d학년도 중등 임용 %s 기출 %s — 한국교육과정평가원 문제지 PDF%s. AI 없이 바로 쓰는 무료 임용 답안 연습.' % (y, nm, labs, ', 문항별 예시 답안, 기입형 자동 채점·서술형 예상 점수(%d문항)' % n_items if withm else ''),
             tool=tool,
             rel='<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul><li><a href="/ipsi/g/%s.html"><b>교원임용 %s 기출 전체</b><span>학년도별 문제·예시답안</span></a></li>'
                 '<li><a href="/ipsi/imyong.html"><b>교원임용 선발·경쟁률</b><span>과목별 선발 인원·합격선</span></a></li>'
                 '<li><a href="/ipsi/g/imyong-edu.html"><b>임용 교육학 기출</b><span>교육학 논술 2014~2027 예시 답안</span></a></li></ul></section>' % (eslug, esc(nm)),
             body=[('%d학년도 임용 %s 1차 개요' % (y, esc(nm)), '<p>%s</p>' % esc(EXAMS[eslug]['ov'])),
                   ('답안 쓰기와 채점', '<p>행 옆 ▶ 답안 쓰기를 누르면 새 창 왼쪽(휴대폰은 위)에 문제지가, 오른쪽(아래)에 문항별 답안 칸이 떠요. 답을 쓰고 맨 아래 답안 제출을 누르면 AI 없이 바로 채점해요. 기입형은 정답과 인정 표현 목록으로 맞음·틀림을 보여 주고(목록에 없는 표현은 틀림 0점, 예시 답안과 비교해 보세요), 서술형과 교육학 논술은 배점 항목별 핵심어가 몇 개 들어갔는지로 예상 점수 범위를 보여 줘요. 그 아래 문항별 예시 답안과 채점 항목 체크리스트로 스스로 점수를 매길 수 있어요.</p>'),
                   ('예시 답안은 어떻게 만들었나요', '<p>한국교육과정평가원은 서술형 정답을 공개하지 않아요. 예시 답안은 홍라이프가 문제지에 적힌 배점 항목과 작성 방법에 맞춰 쓴 것으로 공식 답안이 아니에요. 키워드로 본 예상 점수는 실제 채점과 다를 수 있어요.</p>')],
             faq=[('%d학년도 임용 %s 문제지는 어디서 나온 건가요?' % (y, nm), '한국교육과정평가원 기출문제 게시판(중등교사임용시험)에 공개된 문제지를 그대로 올렸어요.'),
                  ('예시 답안은 공식 답안인가요?', '아니요. 홍라이프가 문제지의 배점 항목에 맞춰 쓴 예시 답안이에요. 한국교육과정평가원은 서술형 정답을 공개하지 않아요.'),
                  ('채점은 어떻게 하나요?', 'AI를 쓰지 않아요. 기입형은 정답·인정 표현과 비교하고, 서술형·논술은 핵심어 개수로 예상 점수 범위를 보여 줘요. 목록에 없는 표현은 틀림(0점)으로 처리하고, 예시 답안과 비교해 보도록 안내해요.'),
                  ('무료인가요?', '네, 문제지·답안 쓰기·채점·예시 답안 모두 무료예요. 답안은 이 기기에만 저장돼요.')],
             src='<li>한국교육과정평가원 「기출문제 · 중등교사임용시험」 %d학년도 1차 %s 문제지 (2026-12-20 확인)</li>' % (y, esc(nm)))
    return P


def fix_list(h, slug):
    """과목 목록 페이지(run_list 결과) — 검색어별 설명·롱테일 FAQ·구조화 데이터를 임용에 맞게"""
    nm = NAME[slug]
    ys = years(slug)
    # 목록 한 줄 = 학년도·문제지 (공무원 목록 틀, 버튼 글자는 회차 종류에 맞게)
    D = []
    for y in ys:
        for p in rows_for(slug, y):
            m, k = has_model(p), p.get('key')
            lab = p['label'] if slug != 'imyong-edu' or p['label'] == '교육학' else p['label'].replace('교육학 ', '')
            D.append([y, '%d학년도 임용 %s %s 문제%s' % (y, nm, lab, '·예시답안' if m else '·정답' if k else ''), '/ipsi/g/%s/%d.html' % (slug, y),
                      '%d학년도' % y, ('%d문항' % len(k)) if k else '', 1, p['label'], '▶ 답안 쓰기' if m else '▶ 바로 풀기' if k else '문제지 PDF'])
    h = re.sub(r'\(function\(\)\{var D=\[.*?\](?=,J=|,JK=|,S=|;)', lambda mm: '(function(){var D=' + json.dumps(D, ensure_ascii=False), h, count=1, flags=re.S)
    h = h.replace("(d[5]?'<em>▶ 바로 풀기</em>'", "(d[5]?'<em>'+(d[7]||'▶ 바로 풀기')+'</em>'")
    rng = '%d~%d학년도' % (ys[0] if False else min(ys), max(ys))
    nmod = sum(1 for p in PAPERS if p['slug'] == slug and has_model(p))
    nobj = sum(1 for y in ys if objective(slug, y))
    esc = html.escape
    kw = {'imyong-edu': ['임용 교육학 기출', '교육학 논술 기출', '교육학 논술 예시 답안', '교육학 논술 채점', '임용 교육학 객관식 기출'],
          'imyong-kor': ['국어 임용 기출', '국어 임용 기출 해설', '국어 임용 기입형 정답', '국어 전공 A B 기출'],
          'imyong-eng': ['영어 임용 기출', '영어 임용 기출 답', '영어 임용 전공 A B', '영어 임용 듣기 대본'],
          'imyong-math': ['수학 임용 기출', '수학 임용 기출 풀이', '수학 임용 전공 A B', '수학 임용 기입형 답'],
          'imyong-art': ['미술 임용 기출', '미술 임용 도판', '미술 임용 전공 A B', '미술 임용 기출 답']}.get(slug) or (
          ['%s 임용 기출' % nm, '%s 임용 교직논술' % nm, '%s 임용 교육과정 A B' % nm, '%s 임용 기출 답' % nm] if slug in GROUP else
          ['%s 임용 기출' % nm, '%s 임용 기출 답' % nm, '%s 임용 전공 A B' % nm, '%s 임용 기입형 정답' % nm])
    desc = '교원임용 %s 기출 %s — 중등 1차 %s 문제지 PDF(한국교육과정평가원)%s. 답안 제출을 누르면 기입형 채점·서술형 예상 점수·예시 답안이 바로 나오는 무료 임용 연습.' % (
        nm, rng, '교육학' if slug == 'imyong-edu' else nm + ' 전공 A·B', ', 객관식 %d개 학년도 공식 정답 바로 채점' % nobj if nobj else '')
    h = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*', lambda m: m.group(1) + esc(desc), h)
    h = re.sub(r'("@type": "WebApplication", "name": "[^"]*", "url": "[^"]*", "description": ")[^"]*', lambda m: m.group(1) + desc, h)
    tt = ('임용 교육학 기출 %s — 교육학 논술 예시답안·채점' if slug == 'imyong-edu' else '%s 임용 기출 %%s — 전공 A·B 문제·예시답안·채점' % nm) % rng.replace('학년도', '')
    h = re.sub(r'교원임용 %s 기출 — [^|<"]*?(?= \||"|<)' % nm, tt, h)
    h = re.sub(r'<p class="lead">.*?</p>', lambda m: '<p class="lead">%s 중등 임용 1차 %s 기출을 학년도별로 모았어요. 서술형 회차는 ▶ 답안 쓰기로 직접 써 보고 답안 제출을 누르면 채점 결과와 예시 답안이 바로 나오고, 객관식 회차는 공식 정답으로 바로 채점해요.</p>' % (rng, esc(nm)), h, count=1, flags=re.S)
    secs = [('%s 기출, 무엇이 있나요' % esc(kw[0]),
             '<p>한국교육과정평가원이 공개한 %s 중등학교교사 임용후보자 선정경쟁시험 1차 %s 문제지를 모두 올렸어요. %s</p>' % (rng, esc(nm), esc(EXAMS[slug]['ov']))),
            ('%s · 채점' % esc(kw[1]),
             '<p>2014학년도 이후 서술형 회차는 ▶ 답안 쓰기를 누르면 문제지와 답안 칸이 함께 뜨는 창이 열려요. 답을 쓰고 답안 제출을 누르면 AI 없이 바로 채점해요. 기입형은 정답과 인정 표현(띄어쓰기·동의어·한자·영문 병기)으로 맞음·틀림을, 서술형과 교육학 논술은 배점 항목별 핵심어 개수로 예상 점수 범위를 보여 줘요. 지금 예시 답안이 있는 회차는 %d개예요.</p>' % nmod),
            ('%s' % esc(kw[2]),
             '<p>예시 답안은 홍라이프가 문제지에 적힌 배점 항목과 작성 방법에 맞춰 쓴 것으로 한국교육과정평가원 공식 답안이 아니에요. 채점 항목 체크리스트로 내 답안에 들어간 내용을 하나씩 확인하며 스스로 점수를 매길 수 있어요.</p>'),
            ('%s' % esc(kw[3]),
             '<p>2013학년도 이전 객관식 회차는 공식 정답표로 ▶ 바로 풀기(문제지 + OMR)에서 다 칠하면 바로 채점돼요. 정답표에 배점이 있으면 원점수로 보여 줘요.</p>' if nobj else
             '<p>학년도별 문제지 PDF를 내려받아 실전처럼 시간을 재고 풀어 보세요. 교원임용 선발 인원과 경쟁률은 교원임용 선발·경쟁률 페이지에서 볼 수 있어요.</p>')]
    guide = '<section class="card guide"><h2>%s 기출 자세히 알아보기</h2><p class="note">홍라이프 도구 · 2026-12-20 업데이트</p>%s<h3>참고한 자료</h3><ul class="src"><li>한국교육과정평가원 「기출문제 · 중등교사임용시험」 게시판 (2026-12-20 확인)</li></ul></section>' % (
        '교원임용 ' + esc(nm), ''.join('<h3>%s</h3>%s' % (a, b) for a, b in secs))
    h = re.sub(r'<section class="card guide">.*?</section>', lambda m: guide, h, count=1, flags=re.S)
    faq = [('%s는 몇 학년도 치가 있나요?' % kw[0], '%s %d개 학년도 문제지가 있어요. 새 시험이 공개되면 이어서 넣어요.' % (rng, len(ys))),
           ('%s 정답은 공개되나요?' % kw[0], '한국교육과정평가원은 2013학년도까지 객관식 정답표를 공개했고, 서술형으로 바뀐 2014학년도부터는 정답을 공개하지 않아요. 서술형 예시 답안은 홍라이프가 배점 항목에 맞춰 쓴 것이에요.'),
           ('AI 없이 어떻게 채점하나요?', '기입형은 정답과 인정 표현 목록을 띄어쓰기·기호를 빼고 비교해 맞음·틀림으로 보여 줘요(목록에 없는 표현은 틀림으로 처리). 서술형·논술은 배점 항목별 핵심어가 몇 개 들어갔는지로 예상 점수 범위를 보수적으로 어림해요. 실제 채점과 다를 수 있어요.'),
           ('휴대폰에서도 답안을 쓸 수 있나요?', '네. 휴대폰에서는 위에 문제지, 아래에 넓은 답안 칸이 떠요. 가운데 막대를 끌어 크기를 바꿀 수 있고, 쓴 답안은 이 기기에 자동 저장돼요.'),
           ('무료인가요?', '네, 문제지·답안 쓰기·채점·예시 답안 모두 무료예요.')]
    h = re.sub(r'<section class="card faq">.*?</section>', lambda m: '<section class="card faq"><h2>자주 묻는 질문</h2>' + ''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(a)) for q, a in faq) + '</section>', h, count=1, flags=re.S)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    h = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', h, count=1, flags=re.S)
    if slug in GROUP:
        for a, b in GFIX:
            h = re.sub(a, b, h)
    rel = ('<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul>' + ''.join(
        '<li><a href="/ipsi/g/%s.html"><b>교원임용 %s 기출</b><span>%s</span></a></li>' % (s, n, '교육학 논술 예시 답안' if s == 'imyong-edu' else '전공 A·B 문제·예시답안') for s, n, _ in SUBJ if s != slug) +
        '<li><a href="/ipsi/imyong.html"><b>교원임용 선발·경쟁률</b><span>과목별 선발 인원·합격선</span></a></li></ul></section>')
    h = re.sub(r'<section class="card rel">.*?</section>', lambda m: rel, h, count=1, flags=re.S)
    return h
