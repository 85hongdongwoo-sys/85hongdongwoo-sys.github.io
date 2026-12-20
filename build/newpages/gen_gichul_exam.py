#!/usr/bin/env python3
"""범용 3단계 회차 + 2단계 목록 — 카탈로그(json)로 시험별 생성. 사용: gen_gichul_exam.py <slug> [years]
(원본: gen_gichul_round.py 국가직 9급 전용) (2026-12-19)
순서: 제목 → 파일 목록(과목마다 ▶ 바로 풀기) → 일반행정 5과목 한 번에 → 어두운 문항 지도 → 체감 난이도 → (아래) 연도별 전체 목록.
입력: data/gosi/gukga9_catalog.txt, data/gosi/ans/gukga9_<y>.json {과목: "정답20자리"} (인사혁신처 최종정답 PDF에서 뽑음)
PDF 주소: BASE/<y>/<과목번호>.pdf  (과목번호 = 카탈로그 과목 목록 순서)"""
import html, json, os, re, sys
from urllib.parse import urlencode
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_sobang_seungjin_gichul as S
import gen_gichul_list as L
G = S.G
ROOT = L.ROOT
BASE = os.environ.get('GICHUL_BASE', '/gichul-gong/gukga9')
ILHAENG = ['국어', '영어', '한국사', '행정법총론', '행정학개론']
import hashlib
HID = lambda s: hashlib.md5(s.encode()).hexdigest()[:8]


def omr(pdf, n, key, name, ex, secs=None, c=None, t=None, sa=None, pts=None):
    q = dict(pdf=pdf, n=n, c=c or (5 if '5' in key else 4), t=t or (n if n < 40 else 120 if n == 40 else n), key=key, name=name, embed=1, ex=ex)
    if not key:
        del q['key']  # 정답 없는 과목(자격증 일부): 풀고 직접 채점
    if not str(pdf).startswith('/'):
        del q['pdf']  # 바깥 사이트 PDF(검정고시 평가원 등)는 창에 못 띄움 → OMR의 'PDF 열기'로
    if secs:
        q['secs'] = secs
    if sa:
        q['sa'] = sa  # 단답형 번호 (예: 22-30) — 수능·학평 수학
    if pts:
        q['pts'] = pts  # 문항별 배점 → 원점수
    return '/ipsi/omr.html?' + urlencode(q)


# 회차 ans json 선택 필드 (2026-12-20, 자격증 큐넷 이전용): "pdf": {과목: 경로}, "dap": 경로|""(숨김),
# "n"/"c"/"t"/"secs": {과목: 값} — ans 값이 ""(정답 없음)이어도 문항 수·구간으로 바로 풀기
AJ = {}
_AX = lambda f, s, d=None: (AJ.get(f) or {}).get(s, d)
# 정답 키: "1234…"(한 글자씩) 또는 "3,1,5,…,22,105"(쉼표 — 단답형 포함). "sa"/"pts": {과목: "22-30"/"2,3,…"} → 바로 풀기 주소 (2026-12-20 수능·학평)
_TK = lambda k: k.split(',') if ',' in k else list(k)


def build(y, row, ans, subs_all, date, sizes, bks=None):
    bks = bks or {}
    _P = PRI or (L.COMMON + ILHAENG[3:])
    subs = sorted([s for s in row['s'] if s in ans], key=lambda x: (x not in _P, _P.index(x) if x in _P else 0, x))
    bk = row['bk'][0]
    pdf = lambda s: _AX('pdf', s) or '%s/%d/%s.pdf' % (BASE, y, HID(s))
    NQ = lambda s: len(_TK(ans[s])) or int(_AX('n', s, 0))
    one = {s: omr(pdf(s), NQ(s), ans[s], _fx('%d %s %s' % (y, ENAME, s), EXAMS[ESLUG], y), '%s-%d-%s' % (ESLUG, y, HID(s)), _AX('secs', s), _AX('c', s), _AX('t', s), _AX('sa', s), _AX('pts', s)) for s in subs}
    full = None
    # 5과목 한 파일(ilhaeng.pdf)이 우리 저장소에 실제로 있을 때만 버튼 (없으면 404 → 빼기, 2026-12-20)
    if all(s in ans for s in ILHAENG) and (not os.path.isdir('/home/claude' + BASE) or os.path.exists('/home/claude%s/%d/ilhaeng.pdf' % (BASE, y))):
        full = omr('%s/%d/ilhaeng.pdf' % (BASE, y), 100, ''.join(ans[s] for s in ILHAENG), '%d %s 일반행정 5과목' % (y, ENAME), '%s-%d-ilhaeng' % (ESLUG, y),
                   '|'.join('%s:20' % s for s in ILHAENG))
    go = lambda u, t='▶ 바로 풀기': '<a class="gx-omr sg-solve" href="%s" data-href="%s">%s</a>' % (html.escape(u), html.escape(u), t)
    files = ''.join(S.frow('%s 문제' % s, pdf(s), '%s책형 · %d문항%s' % (bks.get(s, bk), NQ(s), (' · ' + sizes[s]) if sizes.get(s) else ''), go(one[s])) for s in subs)
    if 'dap' in AJ and not AJ['dap']:
        pass
    elif 'dap' not in AJ and not BASE.startswith('/gichul-gong/gukga9') and not os.path.exists('/home/claude' + BASE + '/%d/dap.pdf' % y) and os.path.isdir('/home/claude' + BASE):
        pass
    else:
        files += S.frow('최종정답 (%d과목 전체)' % len(row['s']), AJ.get('dap') or '%s/%d/dap.pdf' % (BASE, y), '공식 최종정답')
    # "extra": [[이름, 주소, 설명], ...] — 정답표·듣기 대본 PDF 줄, PDF가 아니면 그냥 링크 줄
    for _n, _h, _m in AJ.get('extra') or []:
        files += S.frow(_n, _h, _m) if _h.endswith('.pdf') else '<div class="gx-f"><div class="gx-fl"><a href="%s">%s</a></div><p>%s</p></div>' % (html.escape(_h), _n, _m)
    # 문항 지도: 공통·일반행정 과목은 버튼, 나머지는 고르기
    shown = [s for s in subs if s in ILHAENG] or [s for s in subs if s in PRI][:6] or subs[:5]
    shown = [s for s in shown if ans[s]] or [s for s in subs if ans[s]][:5]  # 정답 없는 과목은 문항 지도에서 뺌
    stabs = ''.join('<button type="button" class="gx-st%s" data-s="%d">%s</button>' % (' on' if j == 0 else '', subs.index(s), s) for j, s in enumerate(shown))
    sel = '<select class="gx-ssel" aria-label="다른 과목 문항 지도"><option value="">다른 과목 ▾</option>%s</select>' % ''.join(
        '<option value="%d">%s</option>' % (subs.index(s), s) for s in subs if s not in shown and ans[s])
    if not [s for s in subs if s not in shown and ans[s]]:
        sel = ''  # 고를 과목이 없으면 '다른 과목 ▾' 빼기
    grids = []
    first = subs.index(shown[0]) if shown else 0
    for j, s in enumerate(subs):
        k = _TK(ans[s])
        cells = []
        for q in range(1, len(k) + 1):
            a = k[q - 1]
            lab = '①②③④⑤'[int(a) - 1] if a in ('1', '2', '3', '4', '5') else '모두' if a in ('0', '') else html.escape(a)  # 단답형은 숫자 그대로
            cells.append('<button type="button" class="gx-c" data-q="%d" data-a="%s"><b>%d</b><span>정답 %s</span></button>' % (q, a, q, lab))
            if q == 12:
                u = html.escape(one[s])
                cells.append('<a class="gx-go sg-solve" href="%s" data-href="%s">▶<br>%s</a>' % (u, u, s if len(s) <= 3 else '바로'))
        grids.append('<div class="gx-grid" data-s="%d"%s>%s</div>' % (j, '' if j == first else ' hidden', ''.join(cells)))
    style = re.search(r'<style>.*?</style>', S.TOOL[0], re.S).group(0).replace('</style>', '''.gx-full{display:flex;align-items:center;justify-content:center;min-height:52px;margin:12px 0 0;border-radius:26px;background:#4A4FB8;color:#fff!important;font-size:16px;font-weight:800;text-decoration:none!important;max-width:460px}
.gx-ssel{height:34px;border:1px solid #3A4170;border-radius:17px;background:#1B1E3A;color:#fff;font:inherit;font-size:13.5px;padding:0 10px;margin:0 0 0 4px}
.gx-files{max-height:560px;overflow:auto}
</style>''')
    script = S.TOOL[1].replace("s*25+q-1", "s*(+p.getAttribute('data-per')||25)+q-1").replace("CIR='①②③④'", "CIR='①②③④⑤'").replace("'정답 <b>'+CIR[a-1]+'</b>'", "'정답 <b>'+(CIR[a-1]||a)+'</b>'")
    script += '<script>document.querySelectorAll(".gx-ssel").forEach(function(sl){sl.addEventListener("change",function(){var p=sl.closest(".gx-map");if(!sl.value)return;p.querySelectorAll(".gx-st").forEach(function(b){b.classList.remove("on")});p.querySelectorAll(".gx-grid").forEach(function(g){g.hidden=g.dataset.s!==sl.value})})})</script>'
    full_btn = ('<a class="gx-full sg-solve" href="%s" data-href="%s">▶ 일반행정 5과목 한 번에 · 100문항 · 100분</a>' % (html.escape(full), html.escape(full))) if full else ''
    if EXAMS[ESLUG].get('imyong') and not _GM.objective(ESLUG, y):  # 임용 서술형·서답형 회차: 행마다 ▶ 답안 쓰기 (gichul_exams_imyong.py)
        return _GM.build(ESLUG, y, S, S.VOTE, style, script, None)
    if EXAMS[ESLUG].get('nonsul'):  # 대학 논술: 행마다 ▶ 답안 쓰기, 문항 지도 대신 논제·채점 기준 요약 (gichul_exams_nonsul.py)
        return _GN.build(ESLUG, y, S, S.VOTE, style, script)
    tool = ('<section class="card tool" id="tool">' + style +
            '<h2>%d 국가직 9급 공채 필기 (%s 시행)</h2>' % (y, date) +
            '<p class="note">%d과목 문제지와 인사혁신처 최종정답이에요. 과목 옆 <b>▶ 바로 풀기</b>를 누르면 새 창에 문제지와 OMR이 함께 뜨고, 다 칠하면 바로 채점돼요.</p>' % len(subs) +
            '<div class="gx-box gx-files">%s</div>%s' % (files, full_btn) +
            '<div class="gx-p" data-i="0" data-ex="gukga9-%d" data-per="%d" data-subs="%s">' % (y, max(set(NQ(x) for x in subs), key=[NQ(x) for x in subs].count), html.escape('|'.join(subs))) +
            '<div class="gx-box gx-map"><div class="gx-bh"><h3>문항 지도</h3><span>번호를 누르면 정답</span></div><div class="gx-stabs">%s%s</div>%s'
            '<p class="gx-info" aria-live="polite">번호를 누르면 정답이 나와요. 정답은 인사혁신처 최종정답이에요.</p></div>'
            '<div class="gx-box gx-wrong" hidden><h3>많이 틀린 문항</h3><div class="gx-wl"></div></div></div>' % (stabs, sel, ''.join(grids)) +
            '<div class="gx-vt"><p>체감 난이도 <span class="gx-vn"></span></p><div class="gx-vs">%s</div></div></section>' % S.VOTE, script)
    P = dict(slug='g-gukga9-%d' % y, url='/ipsi/g/gukga9/%d.html' % y, sec=('시험·자격증', '/ipsi/'), crumb3=' › <a href="/ipsi/g/gukga9.html">국가직 9급</a> › %d' % y,
             nosafe=True, warn='', name='%d 국가직 9급 기출 — %d과목 문제·정답 바로 풀고 채점' % (y, len(subs)),
             h1='%d 국가직 9급 <b>기출</b>' % y,
             lead='%s 치른 국가공무원 9급 공채 필기시험 %d과목 문제지와 최종정답이에요. 과목별로 바로 풀고 채점하거나, 일반행정 5과목을 100분 실전으로 풀어요.' % (date, len(subs)),
             desc='%d 국가직 9급 기출문제 %d과목(국어·영어·한국사·행정법총론·행정학개론·세법·회계학 등) 문제지와 인사혁신처 최종정답. 바로 풀기로 문제지와 OMR을 한 화면에 띄워 채점해요.' % (y, len(subs)),
             tool=tool,
             rel='<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul><li><a href="/ipsi/g/gukga9.html"><b>국가직 9급 기출 전체</b><span>2007~2026 연도·직렬별</span></a></li>'
                 '<li><a href="/ipsi/exam-calendar.html?t=gong"><b>2027 공무원 시험 일정</b><span>국가직 9급 3월 27일</span></a></li></ul></section>',
             body=[('%d 국가직 9급 시험 개요' % y, '<p>%s에 치른 국가공무원 9급 공개경쟁채용 필기시험이에요. 모든 직렬이 국어·영어·한국사를 공통으로 보고, 직렬마다 전공 2과목을 봐요. 과목마다 20문항, 문항당 5점이에요. 문제지는 %s책형 기준이에요.</p>' % (date, bk)),
                   ('바로 풀기 쓰는 법', '<p>과목 옆 ▶ 바로 풀기를 누르면 새 창에 문제지와 답안지(OMR)가 같이 떠요. 문제를 보며 답을 칠하고, 다 칠하면 바로 채점 결과와 틀린 번호가 나와요. 문제지에 펜·형광펜으로 표시도 할 수 있어요.</p>')],
             faq=[('%d 국가직 9급 정답은 어디서 나온 건가요?' % y, '인사혁신처가 공개한 최종정답(이의제기 반영)이에요.'),
                  ('과목 하나만 풀 수 있나요?', '네. 과목 옆 ▶ 바로 풀기를 누르면 그 과목 20문항만 새 창에서 풀고 채점해요.'),
                  ('문제지를 받을 수 있나요?', '과목 이름을 누르면 PDF를 받을 수 있어요.')],
             src='<li>인사혁신처 국가공무원 채용시스템 「선택형 문제/정답」</li>')
    return P


def parse_answers(pdf_path):
    import pdfplumber
    out = {}
    with pdfplumber.open(pdf_path) as p:
        for pg in p.pages:
            for ln in (pg.extract_text() or '').split('\n'):
                m = re.match(r'^\d+\s+(.+?)\s+([가-힣A-Za-z0-9])\s+((?:[1-4]|[1-4][,·][1-4](?:[,·][1-4])*|전항|모두)(?:\s+(?:[1-4]|[1-4][,·][1-4](?:[,·][1-4])*|전항|모두)){19,24})\s*$', ln.strip())
                if m:
                    toks = m.group(3).split()
                    key = ''.join(t if t in '1234' else '0' for t in toks)   # 0 = 복수정답(모두 정답 처리)
                    out[re.sub(r'[\s·ㆍ]', '', m.group(1))] = key
    return out


PRI = []
ENAME = '국가직 9급'
ESLUG = 'gukga9'
EXAMS = {
  'jibang9': dict(name='지방직 9급', long='지방공무원 9급 공개경쟁임용', il=['국어', '영어', '한국사', '행정법총론', '행정학개론(지방행정포함)'], org='각 시·도'),
  'gyoyuk9': dict(name='교육청 9급', long='시·도교육청 지방공무원 9급 공개경쟁임용', il=['국어', '영어', '한국사', '교육학개론', '행정법총론'], org='시·도교육청', repo='gichul-gong2'),
  'jibang9-2': dict(name='지방직 9급(2회)', long='지방공무원 9급 제2회 임용', il=[], org='각 시·도', repo='gichul-gong2'),
  'jibang7': dict(name='지방직 7급', long='제2회 지방공무원 7급·9급(고졸 경채 등) 임용', il=[], org='각 시·도', repo='gichul-gong2',
                 subj='국어·영어·한국사·헌법·행정법·행정학·경제학원론·지방자치론 등', pri=['국어(한문포함)', '영어', '한국사', '헌법', '행정법', '행정학', '경제학원론'], ico='7급',
                 jik=[('공통과목', ['국어(한문포함)', '영어', '한국사', '헌법']), ('행정', ['행정법', '행정학', '경제학원론']), ('지방자치', ['지방자치론', '지역개발론']), ('9급 고졸 경채', '*9')],
                 ov='7급은 국어(한문 포함)·영어·한국사·헌법에 직렬별 전공 과목을 보고, 같은 날 9급 고졸 경채 등 일부 과목도 함께 치러요. 과목마다 20문항이에요.'),
  'sabok9': dict(name='사회복지직 9급', long='지방공무원 사회복지직 9급 공개경쟁임용', il=['국어', '영어', '한국사', '사회복지학개론', '행정법총론'], org='각 시·도', repo='gichul-gong2', ico='사복'),
  'jiyeok9': dict(name='지역인재 9급', long='지역인재 9급 수습직원 선발', il=[], org='인사혁신처', repo='gichul-gong2', ico='지9', pri=['국어', '영어', '한국사'],
                 ov='고등학교·전문대 졸업(예정)자 중 학교장 추천을 받은 사람이 보는 시험이에요. 국어·영어·한국사 3과목, 과목마다 20문항이에요.'),
  'jiyeok7': dict(name='지역인재 7급', long='지역인재 7급 수습직원 선발', il=[], org='인사혁신처', repo='gichul-gong2', ico='지7', pri=['헌법', '언어논리영역', '자료해석영역', '상황판단영역'],
                 ov='대학 졸업(예정)자 중 학교장 추천을 받은 사람이 보는 시험이에요. PSAT(언어논리·자료해석·상황판단, 영역마다 40문항·5지선다)와 헌법(25문항)을 봐요.'),
  'gisang9': dict(name='기상직 9급', long='기상직 9급 공개경쟁채용', il=[], org='인사혁신처', repo='gichul-gong2', ico='기상'),
  'ganho8': dict(name='간호 8급(지방)', long='지방공무원 간호 8급 공개경쟁임용', il=[], org='각 시·도', repo='gichul-gong2', ico='간호', pri=['간호관리', '지역사회간호', '국어', '영어', '한국사']),
  'oegyo': dict(name='외교관후보자', long='외교관후보자 선발 제1차', il=[], org='인사혁신처', repo='gichul-gong3', ico='외교', pri=['헌법', '언어논리영역', '자료해석영역', '상황판단영역'],
                ov='1차는 PSAT(언어논리·자료해석·상황판단, 영역마다 40문항·5지선다)와 헌법(25문항)이에요. 영어·한국사는 검정시험 성적으로 대신해요.'),
  'mingan5': dict(name='5급 민간경력', long='5급 민간경력자 일괄채용', il=[], org='인사혁신처', repo='gichul-gong3', ico='민5', pri=['헌법', '언어논리영역', '자료해석영역', '상황판단영역'],
                ov='1차 필기는 PSAT(언어논리·자료해석·상황판단, 영역마다 25문항 또는 40문항·5지선다)예요.'),
  'mingan7': dict(name='7급 민간경력', long='7급 민간경력자 일괄채용', il=[], org='인사혁신처', repo='gichul-gong3', ico='민7', pri=['헌법', '언어논리영역', '자료해석영역', '상황판단영역'],
                ov='1차 필기는 PSAT(언어논리·자료해석·상황판단, 5지선다)예요.'),
  'jibang9-gojol': dict(name='지방직 9급 고졸경채', long='지방공무원 9급 고졸 경력경쟁임용(제2회)', il=[], org='각 시·도', repo='gichul-gong3', ico='고졸'),
  'seungjin5': dict(name='5급 일반승진', long='국가공무원 5급 일반승진시험', il=[], org='인사혁신처', repo='gichul-gong3', ico='승진'),
  'usuinjae': dict(name='우수인재 수습직원', long='우수인재 수습직원 선발', il=[], org='인사혁신처', repo='gichul-gong3', ico='우수', pri=['헌법', '언어논리영역', '자료해석영역', '상황판단영역']),
  'gukga7': dict(name='국가직 7급', long='국가공무원 7급 공개경쟁채용', il=[], org='인사혁신처', repo='gichul-gong2', ico='7급',
                subj='헌법·행정법·행정학·경제학·국어·영어·한국사·세법·회계학 등',
                pri=['헌법', '행정법', '행정학', '경제학', '국어(한문포함)', '영어', '한국사'],
                ov='2021년부터는 1차에 PSAT(언어논리·자료해석·상황판단)와 헌법, 2차에 직렬별 전공 4과목을 보고, 영어·한국사는 검정시험 성적으로 대신해요. 그 전에는 국어·영어·한국사·헌법과 전공 과목을 함께 봤어요. 전공 과목은 2021년부터 과목마다 25문항(그 전에는 20문항)이에요.',
                jik=[('공통과목', ['국어(한문포함)', '영어', '한국사', '헌법']), ('일반행정', ['행정법', '행정학', '경제학', '정치학']),
                     ('세무·관세', ['세법', '회계학', '관세법', '무역학']), ('외무·국제', ['국제법', '국제정치학']), ('교정·보호', ['교정학', '형법', '형사소송법']),
                     ('전산·정보', ['데이터베이스론', '자료구조론', '소프트웨어공학', '정보보호론', '네트워크보안', '컴퓨터일반'])]),
  'gunmuwon9': dict(jik=[('공통', ['국어', '영어', '한국사']), ('행정·경영', ['행정법', '행정학', '경영학', '경제학']), ('수사', ['형법', '형사소송법']), ('전산·정보', ['컴퓨터일반', '정보보호론', '네트워크보안', '데이터베이스론', '자료구조론', '소프트웨어공학', '디지털공학']), ('사서', ['자료조직론', '정보봉사론', '도서관경영론']), ('전기·전자·통신', ['전기공학', '전기기기', '전기자기학', '전자공학', '전자회로', '회로이론', '통신공학']), ('건축·토목', ['건축계획학', '건축구조학', '건축시공학', '응용역학', '토목설계', '측량학', '토질역학']), ('기계·환경', ['공기조화', '냉동공학', '기계열역학', '환경공학', '환경화학', '환경계획', '생태학'])], subj='국어·행정법·행정학·형법·컴퓨터일반·전기·전자·건축 등', nq=25, gaan=1, name='군무원 9급', long='국방부 군무원 9급 공개경쟁채용', il=[], org='국방부', repo='gichul-gong3', ico='군9', pri=['국어', '행정법', '행정학'],
                ov='국어와 직렬별 전공 과목을 봐요. 영어·한국사는 검정시험 성적으로 대신해요. 과목마다 25문항이에요. 정답은 국방부가 공개한 정답가안 기준이에요.'),
  'gunmuwon7': dict(jik=[('공통', ['국어', '영어', '한국사']), ('행정·경영', ['행정법', '행정학', '경영학', '경제학']), ('수사', ['형법', '형사소송법']), ('전산·정보', ['컴퓨터일반', '정보보호론', '네트워크보안', '데이터베이스론', '자료구조론', '소프트웨어공학', '디지털공학']), ('사서', ['자료조직론', '정보봉사론', '도서관경영론']), ('전기·전자·통신', ['전기공학', '전기기기', '전기자기학', '전자공학', '전자회로', '회로이론', '통신공학']), ('건축·토목', ['건축계획학', '건축구조학', '건축시공학', '응용역학', '토목설계', '측량학', '토질역학']), ('기계·환경', ['공기조화', '냉동공학', '기계열역학', '환경공학', '환경화학', '환경계획', '생태학'])], subj='국어·행정법·행정학·경영학·경제학·전산·기술 직렬 전공 등', nq=25, gaan=1, name='군무원 7급', long='국방부 군무원 7급 공개경쟁채용', il=[], org='국방부', repo='gichul-gong3', ico='군7', pri=['국어', '행정법', '행정학', '경영학', '경제학'],
                ov='국어와 직렬별 전공 과목을 봐요. 영어·한국사는 검정시험 성적으로 대신해요. 과목마다 25문항이에요. 정답은 국방부가 공개한 정답가안 기준이에요.'),
  'gunmuwon5': dict(jik=[('공통', ['국어', '영어', '한국사']), ('행정·경영', ['행정법', '행정학', '경영학', '경제학']), ('수사', ['형법', '형사소송법']), ('전산·정보', ['컴퓨터일반', '정보보호론', '네트워크보안', '데이터베이스론', '자료구조론', '소프트웨어공학', '디지털공학']), ('사서', ['자료조직론', '정보봉사론', '도서관경영론']), ('전기·전자·통신', ['전기공학', '전기기기', '전기자기학', '전자공학', '전자회로', '회로이론', '통신공학']), ('건축·토목', ['건축계획학', '건축구조학', '건축시공학', '응용역학', '토목설계', '측량학', '토질역학']), ('기계·환경', ['공기조화', '냉동공학', '기계열역학', '환경공학', '환경화학', '환경계획', '생태학'])], subj='행정법·경영학·형법·전기자기학·전자회로 등', nq=25, gaan=1, name='군무원 5급', long='국방부 군무원 5급 공개경쟁채용', il=[], org='국방부', repo='gichul-gong3', ico='군5',
                ov='직렬별 전공 과목을 봐요. 과목마다 25문항이에요. 정답은 국방부가 공개한 정답가안 기준이에요.'),
  'gunmuwon-jiyeok': dict(subj='국어·영어·한국사', nq=25, name='국방부 지역인재 9급', long='국방부 지역인재 9급 수습직원 선발', il=[], org='국방부', repo='gichul-gong3', ico='국인', pri=['국어', '영어', '한국사'],
                ov='고등학교 졸업(예정)자 중 학교장 추천을 받은 사람이 보는 시험이에요. 국어·영어·한국사 3과목, 과목마다 25문항이에요.'),
  'kcg': dict(name='해경 순경 공채', long='해양경찰 순경 공개경쟁채용', il=[], org='해양경찰청', repo='gichul-gong3', ico='해경', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcgh': dict(name='해경 순경 공채(3차)', long='해양경찰 순경 공개경쟁채용(3차)', il=[], org='해양경찰청', repo='gichul-gong3', ico='해경', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-hakgwa-hanghae': dict(name='해경 학과 경채(항해)', long='해양경찰 해양경찰학과 경력경쟁채용(항해)', il=[], org='해양경찰청', repo='gichul-gong3', ico='해학', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-hakgwa-gigwan': dict(name='해경 학과 경채(기관)', long='해양경찰 해양경찰학과 경력경쟁채용(기관)', il=[], org='해양경찰청', repo='gichul-gong3', ico='해학', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-gujo': dict(name='해경 구조·특공', long='해양경찰 구조·특공 경력경쟁채용', il=[], org='해양경찰청', repo='gichul-gong3', ico='구조', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-gugeup': dict(name='해경 구급', long='해양경찰 구급 경력경쟁채용', il=[], org='해양경찰청', repo='gichul-gong3', ico='구급', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-bangje-hanghae': dict(name='해경 방제 9급(항해)', long='해양경찰청 일반직 9급 해양오염방제(항해)', il=[], org='해양경찰청', repo='gichul-gong3', ico='방제', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-bangje-gigwan': dict(name='해경 방제 9급(기관)', long='해양경찰청 일반직 9급 해양오염방제(기관)', il=[], org='해양경찰청', repo='gichul-gong3', ico='방제', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-bangje-gigwanh': dict(name='해경 방제 9급(기관·3차)', long='해양경찰청 일반직 9급 해양오염방제(기관, 3차)', il=[], org='해양경찰청', repo='gichul-gong3', ico='방제', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-bangje-hwangyeong': dict(name='해경 방제 9급(환경)', long='해양경찰청 일반직 9급 해양오염방제(환경)', il=[], org='해양경찰청', repo='gichul-gong3', ico='방제', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-bangje-hwagong': dict(name='해경 방제 9급(화공)', long='해양경찰청 일반직 9급 해양오염방제(화공)', il=[], org='해양경찰청', repo='gichul-gong3', ico='방제', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-gwanje': dict(name='해경 관제 9급', long='해양경찰청 일반직 9급 선박교통관제', il=[], org='해양경찰청', repo='gichul-gong3', ico='관제', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-gwanje-jeonsong': dict(name='해경 관제 9급(전송)', long='해양경찰청 일반직 9급 선박교통관제(전송기술)', il=[], org='해양경찰청', repo='gichul-gong3', ico='관제', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-gwanje-boan': dict(name='해경 관제 9급(정보보안)', long='해양경찰청 일반직 9급 선박교통관제(정보보안)', il=[], org='해양경찰청', repo='gichul-gong3', ico='관제', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-gyeongwi': dict(name='해경 경위 공채', long='해양경찰 경위 공개경쟁채용', il=[], org='해양경찰청', repo='gichul-gong3', ico='경위', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=40),
  'kcg-haesusan': dict(name='해경 해수산계고 경채', long='해양경찰 해수산계고 경력경쟁채용', il=[], org='해양경찰청', repo='gichul-gong3', ico='해수', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-hamjeong': dict(name='해경 함정요원 경채', long='해양경찰 함정요원 경력경쟁채용', il=[], org='해양경찰청', repo='gichul-gong3', ico='함정', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-susa': dict(name='해경 수사 경채', long='해양경찰 수사 경력경쟁채용', il=[], org='해양경찰청', repo='gichul-gong3', ico='수사', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'kcg-vts': dict(name='해경 VTS 순경', long='해양경찰 해상교통관제(VTS) 순경 경력경쟁채용', il=[], org='해양경찰청', repo='gichul-gong3', ico='VTS', src='해양경찰청 채용 공지 「필기시험 기출문제 및 정답안」', nq=20),
  'sobang': dict(name='소방 공채', long='소방공무원 공개경쟁채용', il=[], org='소방청', repo='gichul-gong3', ico='소방', src='소방청 119고시 「필기시험 최종정답 공개」', nq=25),
  'sobang-gyeongchae': dict(name='소방 경채', long='소방공무원 경력경쟁채용', il=[], org='소방청', repo='gichul-gong3', ico='소경', src='소방청 119고시 「필기시험 최종정답 공개」'),
  'sobang-ganbu': dict(name='소방간부후보생', long='소방간부후보생 선발', il=[], org='소방청', repo='gichul-gong3', ico='간부', src='소방청 119고시 「필기시험 최종정답 공개」', nq=25),
  'sobang-seungjin': dict(name='소방 승진', long='소방공무원 승진시험(소방위·소방장·소방교)', il=[], org='소방청', repo='gichul-gong6', ico='승진', src='소방청 공지사항 「소방공무원 승진시험 문제 공개」·「확정답안 공개」', nq=25,
                          subj='행정법·소방법령Ⅰ~Ⅳ·소방전술',
                          pri=['행정법(소방위)', '소방법령Ⅳ(소방위)', '소방전술(소방위)', '소방법령Ⅱ(소방장)', '소방법령Ⅲ(소방장)', '소방전술(소방장)', '소방법령Ⅰ(소방교)', '소방법령Ⅱ(소방교)', '소방전술(소방교)'],
                          jik=[('소방위', ['행정법(소방위)', '소방법령Ⅳ(소방위)', '소방전술(소방위)']), ('소방장', ['소방법령Ⅱ(소방장)', '소방법령Ⅲ(소방장)', '소방전술(소방장)']), ('소방교', ['소방법령Ⅰ(소방교)', '소방법령Ⅱ(소방교)', '소방전술(소방교)'])],
                          ov='소방위는 행정법·소방법령Ⅳ·소방전술, 소방장은 소방법령Ⅱ·Ⅲ·소방전술, 소방교는 소방법령Ⅰ·Ⅱ·소방전술을 봐요. 과목마다 25문항·4지선다예요. 소방청은 2025년부터 승진시험 문제지를 공개하고 있어요.'),
  'beobwon': dict(name='법원직 9급', long='법원공무원 9급 공개경쟁채용', il=[], org='법원행정처', repo='gichul-gong6', ico='법원', src='대법원 시험정보 「9급 공개경쟁채용시험」 자료실'),
  'beobwon-2': dict(name='법원직 9급(하반기)', long='법원공무원 9급 공개경쟁채용(하반기)', il=[], org='법원행정처', repo='gichul-gong6', ico='법원', src='대법원 시험정보 「9급 공개경쟁채용시험」 자료실'),
  'seoul9': dict(name='서울시 9급', long='서울특별시 지방공무원 9급 공개경쟁임용', il=[], org='서울특별시', repo='gichul-gong6', ico='서울', src='지방자치단체 인터넷원서접수센터 「시험문제 및 정답」'),
  'seoul9-2': dict(name='서울시 9급(기술직 1회)', long='서울특별시 지방공무원 9급 임용(제1회)', il=[], org='서울특별시', repo='gichul-gong6', ico='서울', src='지방자치단체 인터넷원서접수센터 「시험문제 및 정답」'),
  'seoul7': dict(name='서울시 7급', long='서울특별시 지방공무원 7급 공개경쟁임용', il=[], org='서울특별시', repo='gichul-gong6', ico='서7', src='지방자치단체 인터넷원서접수센터 「시험문제 및 정답」'),
  'seoul-ganho8': dict(name='서울시 간호 8급', long='서울특별시 지방공무원 간호 8급 임용', il=[], org='서울특별시', repo='gichul-gong6', ico='간호', src='지방자치단체 인터넷원서접수센터 「시험문제 및 정답」'),
  'seoul-gojol': dict(name='서울시 고졸 경채', long='서울특별시 지방공무원 9급 고졸 경력경쟁임용', il=[], org='서울특별시', repo='gichul-gong6', ico='고졸', src='지방자치단체 인터넷원서접수센터 「시험문제 및 정답」'),
  'seoul-jido': dict(name='서울시 지도직', long='서울특별시 지방공무원 지도직 임용', il=[], org='서울특별시', repo='gichul-gong6', ico='지도', src='지방자치단체 인터넷원서접수센터 「시험문제 및 정답」'),
  'seoul-yeongu': dict(name='서울시 연구직', long='서울특별시 지방공무원 연구직 임용', il=[], org='서울특별시', repo='gichul-gong6', ico='연구', src='지방자치단체 인터넷원서접수센터 「시험문제 및 정답」'),
  'seoul-yeongu-2': dict(name='서울시 연구직(1회)', long='서울특별시 지방공무원 연구직 임용(제1회)', il=[], org='서울특별시', repo='gichul-gong6', ico='연구', src='지방자치단체 인터넷원서접수센터 「시험문제 및 정답」'),
  'gukhoe9': dict(name='국회직 9급', long='국회사무처 9급 공개경쟁채용', il=[], org='국회사무처', repo='gichul-gong7', ico='국9', src='국회채용시스템 「자료실」'),
  'gukhoe8': dict(name='국회직 8급', long='국회사무처 8급 공개경쟁채용', il=[], org='국회사무처', repo='gichul-gong7', ico='국8', src='국회채용시스템 「자료실」'),
  'ipbeop': dict(name='입법고시 1차', long='국회 입법고시 제1차', il=[], org='국회사무처', repo='gichul-gong7', ico='입법', src='국회채용시스템 「자료실」'),
  'police1': dict(gaan=1, name='경찰 순경 1차', long='경찰공무원(순경) 공개경쟁채용 1차', il=[], org='경찰청', repo='gichul-gong3', ico='경찰', src='사이버경찰청 채용 「필기시험 문제 및 가답안」'),
  'police2': dict(gaan=1, name='경찰 순경 2차', long='경찰공무원(순경) 공개경쟁채용 2차', il=[], org='경찰청', repo='gichul-gong3', ico='경찰', src='사이버경찰청 채용 「필기시험 문제 및 가답안」'),
  'police3': dict(gaan=1, name='경찰 순경 3차', long='경찰공무원(순경) 공개경쟁채용 3차', il=[], org='경찰청', repo='gichul-gong3', ico='경찰', src='사이버경찰청 채용 「필기시험 문제 및 가답안」'),
  'gyeongwi': dict(gaan=1, name='경위 공채(간부후보)', long='경찰 경위 공개경쟁채용(경찰간부후보생)', il=[], org='경찰청', repo='gichul-gong3', ico='경위', src='사이버경찰청 채용 「필기시험 문제 및 가답안」'),
  'policegc': dict(gaan=1, name='경찰특공대·경채(상반기)', long='경찰특공대·경력경쟁채용(상반기)', il=[], org='경찰청', repo='gichul-gong3', ico='경채', src='사이버경찰청 채용 「필기시험 문제 및 가답안」'),
  'policegch': dict(gaan=1, name='경찰 경채(하반기)', long='경찰공무원 경력경쟁채용(하반기)', il=[], org='경찰청', repo='gichul-gong3', ico='경채', src='사이버경찰청 채용 「필기시험 문제 및 가답안」'),
  'gukga5': dict(name='국가직 5급 공채', long='국가공무원 5급 공개경쟁채용 제1차', il=[], org='인사혁신처', repo='gichul-gong8', ico='5급', pri=['헌법', '언어논리영역', '자료해석영역', '상황판단영역'], ov='1차는 PSAT(언어논리·자료해석·상황판단, 영역마다 40문항·5지선다)와 헌법(25문항, 2017년부터)이에요. 영어·한국사는 검정시험 성적으로 대신해요.'),
  'geunro7': dict(name='생활안전 7급(추가선발)', long='생활안전분야 국가공무원 공채 추가선발 7급', il=[], org='인사혁신처', repo='gichul-gong2', ico='생7'),
  'saenghwal9': dict(name='생활안전 9급(추가선발)', long='생활안전분야 국가공무원 공채 추가선발 9급', il=[], org='인사혁신처', repo='gichul-gong3', ico='생9'),
  'gisang7': dict(name='기상직 7급', long='기상직 7급 공개경쟁채용 제1차', il=[], org='인사혁신처', repo='gichul-gong2', ico='기7'),
  'cpa': dict(name='공인회계사 1차', long='공인회계사 제1차시험', il=[], org='금융감독원', repo='gichul-gong3', ico='회계', src='금융감독원 공인회계사시험 「자료실 › 기출문제」 (문제 및 확정답안)',
              subj='경영학·경제원론·상법(기업법)·세법개론·회계학', pri=['경영학', '경제원론', '상법', '기업법', '세법개론', '회계학'],
              ov='1교시 경영학·경제원론, 2교시 상법(2025년부터 기업법)·세법개론, 3교시 회계학을 봐요. 5지선다이고 경영학·경제원론·상법·세법개론은 40문항씩(2025년부터 경영학·경제원론 32문항), 회계학은 50문항이에요. 영어는 토익 등 공인영어성적으로 대신해요. 문제지와 정답은 1형 기준이에요.'),
  'haengjeongsa': dict(name='행정사 1차', long='행정사 제1차시험', il=[], org='한국산업인력공단', repo='gichul-gong3', ico='행정', src='한국산업인력공단 큐넷 「기출문제」·「최종정답」 게시판 (공공누리 제1유형)',
                       subj='민법(총칙)·행정법·행정학개론', pri=['민법·행정법·행정학'],
                       ov='1차는 민법(총칙)·행정법·행정학개론(지방자치행정 포함) 3과목을 한 교시에 봐요. 2017년부터는 3과목 75문항을 75분 동안(그 전에는 60문항·60분) 풀어요. 5지선다예요.'),
  'beopmusa': dict(name='법무사 1차', long='법무사 제1차', il=[], org='법원행정처', repo='gichul-gong', ico='법무', src='대법원 법원 시험정보 「시험자료실 › 법무사시험」 (문제·확정정답)', nq=50,
                   subj='헌법·상법·민법·민사집행법·부동산등기법·공탁법 등',
                   ov='1차는 객관식 4과목, 과목마다 50문항·5지선다예요. 1과목 헌법·상법, 2과목 민법·가족관계등록법, 3과목 민사집행법·상업등기법·비송사건절차법, 4과목 부동산등기법·공탁법이에요. 문제지와 정답은 ①책형 기준이에요.'),
  'byeonhosa': dict(name='변호사시험 선택형', long='변호사시험 선택형', il=[], org='법무부', repo='gichul-gong', ico='변시', src='법무부 「변호사시험」 기출문제·정답 게시판 (공공누리 제1유형)',
                    subj='공법·민사법·형사법', pri=['공법', '민사법', '형사법'],
                    ov='선택형은 공법 40문항·민사법 70문항·형사법 40문항, 5지선다예요. 정답은 법무부 최종정답(제13~15회는 정답가안과 같다고 공지된 확정정답)이고, 제9회까지는 1책형 기준이에요.'),
  'gyeri': dict(name='우정 9급 계리직', long='우정9급(계리) 공무원 공개경쟁채용', il=[], org='우정사업본부', repo='gichul-gong5', ico='계리', src='우정사업본부 「채용정보 › 채용공고·시험자료」 및 인사혁신처 국가공무원 채용시스템 「문제/정답 안내」',
                subj='우편일반·예금일반·보험일반·컴퓨터일반(2024~), 한국사·우편상식·금융상식·컴퓨터일반(2022~2023)', pri=['우편일반', '예금일반', '보험일반', '한국사', '우편상식', '금융상식', '우편 및 금융상식', '컴퓨터일반'],
                ov='2024년부터는 우편일반·예금일반·보험일반·컴퓨터일반(기초영어 포함) 4과목, 2022~2023년은 한국사(상용한자 포함)·우편상식·금융상식·컴퓨터일반, 2021년 이전은 한국사·우편 및 금융상식·컴퓨터일반 3과목이에요. 과목마다 20문항·4지선다예요. 2012년은 기능직 10급(계리직) 시험이에요. 2014~2021년 문제지는 공식 한글(HWP) 파일을 PDF로 바꾼 것이에요.'),
  'bisang': dict(name='비상대비업무담당자', long='비상대비업무담당자 선발시험', il=[], org='인사혁신처', repo='gichul-gong5', ico='비상', src='인사혁신처 국가공무원 채용시스템 「문제/정답 안내」 (비상대비업무담당자 선발시험 문제 및 정답 공지)',
                 subj='비상대비 관계법령·헌법', pri=['비상대비 관계법령', '헌법'],
                 ov='법령시험은 비상대비 및 재난관리 관계 법령(비상대비자원 관리법·민방위기본법·향토예비군 설치법·재난 및 안전관리 기본법) 35문항과 헌법 15문항이에요. ○·× 문항은 답안지에서 ①=○, ②=×로 칠해요. 논술시험은 정답이 없어 싣지 않았어요. 문제지는 공식 한글(HWP) 파일을 PDF로 바꾼 것이에요.'),
  'bisang-2': dict(name='비상대비업무담당자(상반기)', long='비상대비업무담당자 선발시험(상반기)', il=[], org='인사혁신처', repo='gichul-gong5', ico='비상', src='인사혁신처 국가공무원 채용시스템 「문제/정답 안내」 (비상대비업무담당자 선발시험 문제 및 정답 공지)',
                   subj='비상대비 관계법령·헌법', pri=['비상대비 관계법령', '헌법'],
                   ov='같은 해 하반기 시험은 비상대비업무담당자 기출(하반기·2012년 상반기)에 있어요. 법령시험은 비상대비 및 재난관리 관계 법령 35문항과 헌법 15문항이에요. ○·× 문항은 답안지에서 ①=○, ②=×로 칠해요. 문제지는 공식 한글(HWP) 파일을 PDF로 바꾼 것이에요.'),
}
# 대입(수능·모의평가·고1·고2 학평·검정고시) 시험 — 카탈로그에서 과목 순서를 읽어 따로 둔 모듈 (2026-12-20)
try:
    import gichul_exams_ipsi as _GI
    EXAMS.update(_GI.EXAMS)
except ImportError:
    pass
# 한국사능력검정(심화·기본) — 연도 대신 회차 번호가 키 (2026-12-20)
try:
    import gichul_exams_hanneung as _GH
    EXAMS.update(_GH.EXAMS)
except ImportError:
    pass
# 교원임용(중등) 1차 — imyong-edu·kor·eng·math·art. 서술형 회차는 ▶ 답안 쓰기(imyong-dap.html) (2026-12-20)
try:
    import gichul_exams_imyong as _GM
    EXAMS.update(_GM.EXAMS)
except ImportError:
    pass
# 대학 수시 논술(2026학년도 인문·사회) — 대학마다 slug 'nonsul-<대학>' (2026-12-20)
try:
    import gichul_exams_nonsul as _GN
    EXAMS.update(_GN.EXAMS)
except ImportError:
    pass


def _fx(t, E, y=None):
    """EXAMS 'fix': [(정규식, 바꿀 말), ...] — 공무원 문구를 시험에 맞게 (바꿀 말 안 {y} 는 회차 연도)"""
    for a, b in E.get('fix') or []:
        t = re.sub(a, b.replace('{y}', str(y or '')), t)
    return t


def deep(o, f):
    if isinstance(o, str): return f(o)
    if isinstance(o, list): return [deep(x, f) for x in o]
    if isinstance(o, tuple): return tuple(deep(x, f) for x in o)
    if isinstance(o, dict): return {k: deep(v, f) for k, v in o.items()}
    return o


def run_list(slug):
    E = EXAMS[slug]
    cat = json.load(open(os.path.join(ROOT, 'data', 'gosi', slug + '_catalog.json'), encoding='utf-8'))
    rows = [dict(y=int(y), ans='1' if v.get('nans') else '', bk=v['bk'] or ['-'], s=v['s']) for y, v in cat['years'].items()]
    L.ROUND = {y: '/ipsi/g/%s/%d.html' % (slug, y) for y in sorted(set(range(2000, 2030)) | {int(k) for k in cat['years']}) if os.path.exists(os.path.join(ROOT, 'overlay', 'ipsi', 'g', slug, '%d.html' % y))}
    L.DATES = {}
    for y, v in cat['years'].items():
        m = re.match(r'(\d+)년 (\d+)월 (\d+)일', v.get('date', ''))
        if m: L.DATES[int(y)] = '%s.%s.%s.' % m.groups()
        elif E.get('listpri') and re.match(r'\d+년 \d+월$', v.get('date', '')):
            L.DATES[int(y)] = '%s.%s. 시행' % re.match(r'(\d+)년 (\d+)월', v['date']).groups()  # 대입: 시행 연·월만 (학년도와 다를 수 있음)
        if v.get('ldate'): L.DATES[int(y)] = v['ldate']  # 날짜 글자 그대로 (한능검: 자료실 공개일)
    _J, _C = L.JIK, L.COMMON
    if E.get('listpri'):
        L.COMMON = E['pri']  # 대입: 목록 안 과목 순서 = 국어·수학·영어·한국사…
    if not E.get('jik'):
        L.JIK = [('전체', None)]
    if E.get('jik'):
        allS = sorted({x for r in rows for x in r['s']})
        L.JIK = [('전체', None)] + [(n, v if v != '*9' else [x for x in allS if '(9급 고졸)' in x]) for n, v in E['jik']]
    L.IL = bool(E['il'])
    P = dict(L.P); P['tool'] = L.tool(rows)
    L.IL = True
    L.JIK, L.COMMON = _J, _C
    if E.get('listpri'):  # 책형 없는 시험: 날짜 뒤 ' · ' 빼기
        P['tool'] = deep(P['tool'], lambda t: t.replace("esc(d[3])+' · '+esc(d[4])", "esc(d[3])+(d[4]?' · '+esc(d[4]):'')"))
    if E.get('ico'):
        P['tool'] = deep(P['tool'], lambda t: t.replace('<i>9급</i>', '<i>%s</i>' % E['ico']))
    ys = sorted(int(y) for y in cat['years'])
    rng = '%d~%d' % (ys[0], ys[-1])
    ns = sum(len(r['s']) for r in rows)
    f = lambda t: (t.replace('%d과목' % L.nsub, '%d과목' % ns).replace('2007~2026', rng).replace('국가공무원 9급 공채 필기시험', E['long'] + ' 필기시험').replace('국가공무원 9급 공채', E['long']).replace('인사혁신처 최종정답', '공식 최종정답' if E['org'] != '인사혁신처' else '인사혁신처 최종정답').replace('국가직 9급', E['name']).replace('gukga9', slug)
                   .replace('인사혁신처가 공개한', E['org'] + '가 공개한').replace('2007년 34과목에서 2025·2026년 51과목까지 늘었어요. 2013년부터는 인사혁신처 최종정답도 함께 공개돼 바로 채점할 수 있어요.', '해마다 과목별 문제지와 최종정답이 공개돼 바로 채점할 수 있어요.'))
    P = deep(P, f)
    out = G.page(P)
    print('wrote', out)
    if slug != 'gukga9':
        fixlist(slug, E, cat, ys)


JAG = {'cpa', 'haengjeongsa', 'beopmusa', 'byeonhosa'}


def _jagfix(h):
    h = re.sub(r'<li><a href="/ipsi/exam-calendar\.html\?t=gong"><b>2027 공무원 시험 일정</b><span>[^<]*</span></a></li>',
               '<li><a href="/ipsi/jagyeok-gichul.html"><b>자격증 기출 더 보기</b><span>공인중개사·세무사·관세사 등</span></a></li>', h)
    return h.replace('연도·직렬·과목별', '연도·과목별')


def fixlist(slug, E, cat, ys):
    import html as _h
    fp = os.path.join(ROOT, 'overlay', 'ipsi', 'g', slug + '.html')
    h = open(fp, encoding='utf-8').read()
    org = E['org']; nm = E['name']; ans = '정답가안' if E.get('gaan') else '최종정답'
    src = E.get('src') or {'인사혁신처': '인사혁신처 국가공무원 채용시스템 「선택형 문제/정답」', '국방부': '국방부 군무원 채용 홈페이지 공지사항', '각 시·도': '지방자치단체 인터넷원서접수센터 「시험문제 및 정답」', '시·도교육청': '각 시·도교육청 시험 공고 게시판'}.get(org, org + ' 공식 게시판')
    nyear = len(ys); ns = [len(cat['years'][str(y)]['s']) for y in ys]
    yr = '%d년부터 %d년까지' % (ys[0], ys[-1]) if nyear > 1 else '%d년' % ys[0]
    ov = E.get('ov', '')
    guide = ('<section class="card guide"><h2>%s 기출 자세히 알아보기</h2><p class="note">홍라이프 도구 · 2026-12-19 업데이트</p>'
             '<h3>%s 기출, 무엇이 있나요</h3><p>%s 치른 %s 필기시험 문제지를 %s별로 모았어요. 해마다 %s과목이 있고, %s가 공개한 %s으로 바로 채점할 수 있어요.</p>'
             '%s<h3>참고한 자료</h3><ul class="src"><li>%s (2026-12-19 확인)</li></ul></section>') % (
        nm, nm, yr, E['long'], '연도·과목', '~'.join(sorted({str(min(ns)), str(max(ns))}, key=int)), org, ans,
        ('<h3>시험 구성</h3><p>%s</p>' % _h.escape(ov)) if ov else '', _h.escape(src))
    faq = ('<section class="card faq"><h2>자주 묻는 질문</h2>'
           '<details><summary>%s 기출은 몇 년 치가 있나요?</summary><p>%s %d년 치가 있어요. 공식 게시판에 새 시험이 올라오면 이어서 넣어요.</p></details>'
           '<details><summary>정답은 어디서 나온 건가요?</summary><p>%s가 공개한 %s이에요.</p></details>'
           '<details><summary>바로 풀기는 어떻게 열리나요?</summary><p>새 창으로 문제지와 답안지가 같이 열리고, 다 풀면 바로 채점돼요. 원래 목록 페이지는 그대로 남아 있어요.</p></details>'
           '</section>') % (nm, yr, nyear, org, ans)
    h = re.sub(r'<section class="card guide">.*?</section>', lambda m: guide, h, count=1, flags=re.S)
    h = re.sub(r'<section class="card faq">.*?</section>', lambda m: faq, h, count=1, flags=re.S)
    rel = ('<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul>'
           '<li><a href="/ipsi/g/%s/%d.html"><b>%d %s 바로 풀기</b><span>최신 시험 과목별 문제·채점</span></a></li>'
           '<li><a href="/ipsi/exam-calendar.html?t=gong"><b>2027 공무원 시험 일정</b><span>시험별 원서접수·필기 날짜</span></a></li>'
           '<li><a href="/ipsi/"><b>기출 전체 목록</b><span>공무원·자격증·수능 기출 한곳에</span></a></li></ul></section>') % (slug, ys[-1], ys[-1], nm)
    h = re.sub(r'<section class="card rel">.*?</section>', lambda m: rel, h, count=1, flags=re.S)
    h = h.replace('회색 줄은 인사혁신처 공식 문제지를', '회색 줄은 공식 문제지를').replace('"인사혁신처 · ', '"%s · ' % org)
    if E.get('gaan'):
        h = h.replace('전과목 최종정답', '전과목 정답가안').replace('문제지와 최종정답', '문제지와 정답가안').replace('공식 최종정답', '공식 정답가안')
    # FAQ JSON-LD
    def _ld(m):
        import json as _j
        d = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": "%s 기출은 몇 년 치가 있나요?" % nm, "acceptedAnswer": {"@type": "Answer", "text": "%s %d년 치가 있어요." % (yr, nyear)}},
            {"@type": "Question", "name": "정답은 어디서 나온 건가요?", "acceptedAnswer": {"@type": "Answer", "text": "%s가 공개한 %s이에요." % (org, ans)}}]}
        return m.group(1) + _j.dumps(d, ensure_ascii=False) + m.group(3)
    h = re.sub(r'(<script type="application/ld\+json">)(\{"@context": "https://schema.org", "@type": "FAQPage".*?)(</script>)', _ld, h, count=1, flags=re.S)
    h = h.replace('국어·영어·한국사 공통과목과 일반행정·세무·교육행정·전산 등 직렬별 전공과목 문제·정답을', '과목별 문제·%s을' % ans)
    if not E.get('jik'):
        h = h.replace('<button type="button" class="on" data-m="jik">직렬별</button><button type="button" data-m="sub">과목별</button>', '<button type="button" class="on" data-m="sub">과목별</button>')
        h = h.replace('pg=1,jk=0,m="jik"', 'pg=1,jk=0,m="sub"')
    h = _josa(h, org)
    if slug in JAG:
        h = _jagfix(h)
    h = _fx(h, E)
    open(fp, 'w', encoding='utf-8').write(h)


def _josa(t, org):
    c = org[-1]
    if '가' <= c <= '힣' and (ord(c) - 0xAC00) % 28:
        t = t.replace(org + '가 ', org + '이 ')
    return t


def _src(E):
    return E.get('src') or {'인사혁신처': '인사혁신처 국가공무원 채용시스템 「선택형 문제/정답」', '국방부': '국방부 군무원 채용 홈페이지 공지사항', '각 시·도': '지방자치단체 인터넷원서접수센터 「시험문제 및 정답」', '시·도교육청': '각 시·도교육청 시험 공고 게시판'}.get(E['org'], E['org'] + ' 공식 게시판')


def run(slug, years=None):
    global BASE, ILHAENG, PRI, ENAME, ESLUG, AJ
    ENAME = EXAMS[slug]['name']; ESLUG = slug
    PRI = EXAMS[slug].get('pri', [])
    E = EXAMS[slug]; BASE = '/%s/%s' % (E.get('repo', 'gichul-gong'), slug); ILHAENG = E['il'] or ['__none__']
    cat = json.load(open(os.path.join(ROOT, 'data', 'gosi', slug + '_catalog.json'), encoding='utf-8'))
    done = []
    for ys in sorted(cat['years'], reverse=True):
        y = int(ys)
        if years and y not in years: continue
        aj = json.load(open(os.path.join(ROOT, 'data', 'gosi', 'ans', '%s_%d.json' % (slug, y)), encoding='utf-8'))
        AJ = aj
        if len(aj['ans']) < 1: continue
        row = dict(y=y, s=cat['years'][ys]['s'], bk=cat['years'][ys]['bk'] or ['-'])
        P = build(y, row, aj['ans'], row['s'], (aj['date'] + '년' if str(aj['date']).isdigit() else aj['date']), aj.get('sizes', {}), aj.get('bk', {}))
        f = lambda t: (t.replace('국가공무원 9급 공개경쟁채용', E['long']).replace('국가공무원 9급 공채 필기시험', E['long'] + ' 필기시험').replace('인사혁신처 최종정답', '공식 최종정답' if E['org'] != '인사혁신처' else '인사혁신처 최종정답').replace('국가직 9급', E['name']).replace('gukga9', slug)
                       .replace('인사혁신처가 공개한 최종정답(이의제기 반영)', E['org'] + '가 공개한 최종정답(이의제기 반영)'))
        P = deep(P, f)
        if E.get('gaan'):
            P = deep(P, lambda t: t.replace('최종정답(이의제기 반영)', '정답가안').replace('공식 최종정답', '공식 정답가안').replace('최종정답', '정답가안'))
        P = deep(P, lambda t: t.replace('-책형 · ', '').replace(' 문제지는 -책형 기준이에요.', '').replace('문제지는 -책형 기준이에요.', ''))
        if E.get('nq'):
            P = deep(P, lambda t: t.replace('과목마다 20문항', '과목마다 %d문항' % E['nq']).replace('그 과목 20문항', '그 과목 %d문항' % E['nq']))
        if E.get('subj'):
            P = deep(P, lambda t: t.replace('국어·영어·한국사·행정법총론·행정학개론·세법·회계학 등', E['subj']))
        if E.get('ov'):
            P = deep(P, lambda t: re.sub(r'모든 직렬이 국어·영어·한국사를 공통으로 보고, 직렬마다 전공 2과목을 봐요\. 과목마다 \d+문항, 문항당 5점이에요\.', lambda m: E['ov'], t))
        if not E['il']:
            P = deep(P, lambda t: t.replace('과목별로 바로 풀고 채점하거나, 일반행정 5과목을 100분 실전으로 풀어요.', '과목별로 바로 풀고 채점해요.'))
        if not E.get('ov'):
            _sl = row['s'] if len(row['s']) <= 8 else row['s'][:8] + ['…']
            P = deep(P, lambda t: re.sub(r'모든 직렬이 국어·영어·한국사를 공통으로 보고, 직렬마다 전공 2과목을 봐요\. 과목마다 (\d+)문항, 문항당 5점이에요\.', lambda m: '과목은 %s이에요. 과목마다 %s문항이에요.' % ('·'.join(_sl), m.group(1)), t))
        P = deep(P, lambda t: _josa(t.replace(E['name'] + ' 공채 필기', E['name'] + ' 필기'), E['org']))
        if slug != 'gukga9':
            _ls = sorted({(len(v.split(',')) if ',' in v else len(v)) or int((aj.get('n') or {}).get(k_, 0)) for k_, v in aj['ans'].items()})
            _nq = ('%d' % _ls[0]) if len(_ls) == 1 else ('%d~%d' % (_ls[0], _ls[-1]))
            P = deep(P, lambda t: re.sub(r'과목마다 \d+문항', '과목마다 %s문항' % _nq, t).replace('그 과목 20문항만', '그 과목 문항만').replace('그 과목 25문항만', '그 과목 문항만').replace('그 과목 40문항만', '그 과목 문항만'))
        if slug != 'gukga9':
            src = _src(E); yrs = sorted(int(k) for k in cat['years']); rng = '%d~%d' % (yrs[0], yrs[-1]) if len(yrs) > 1 else str(yrs[0])
            P = deep(P, lambda t: re.sub(re.escape(E['name']) + r' \d+월 \d+일( 필기)?', '시험별 원서접수·필기 날짜', t.replace('인사혁신처 국가공무원 채용시스템 「선택형 문제/정답」', src).replace('2007~2026 연도·직렬별', rng + ' 연도·과목별')))
        if slug in JAG:
            P = deep(P, _jagfix)
        P = deep(P, lambda t: _fx(t, E, y))
        print('wrote', G.page(P), len(aj['ans'])); done.append(y)
    return done


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in EXAMS:
        run(sys.argv[1], [int(x) for x in sys.argv[2:]] or None); run_list(sys.argv[1]); sys.exit()
    rows = {r['y']: r for r in L.load('gukga9_catalog.txt')}
    subs_all = open(os.path.join(ROOT, 'data', 'gosi', 'gukga9_catalog.txt'), encoding='utf-8').readline()[2:].strip().split(',')
    for y in map(int, sys.argv[1:]):
        aj = json.load(open(os.path.join(ROOT, 'data', 'gosi', 'ans', 'gukga9_%d.json' % y), encoding='utf-8'))
        norm = {re.sub(r'[\s·ㆍ]', '', s): s for s in subs_all}
        ans = {norm[re.sub(r'[\s·ㆍ]', '', k)]: v for k, v in aj['ans'].items() if re.sub(r'[\s·ㆍ]', '', k) in norm}
        print('wrote', G.page(build(y, rows[y], ans, subs_all, aj['date'], aj.get('sizes', {}), aj.get('bk', {}))), len(ans))
