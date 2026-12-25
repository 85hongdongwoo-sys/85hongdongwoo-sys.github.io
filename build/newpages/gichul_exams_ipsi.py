"""대입 기출(수능·평가원 모의평가·고1·고2 학력평가·검정고시) — gen_gichul_exam.py EXAMS 에 더해지는 시험 정의 (2026-12-20)
데이터는 conv_sn_hp.py 가 data/gosi/ 에 쓴다. 과목 순서(pri)는 카탈로그에서 읽는다.
'fix' = [(정규식, 바꿀 말)] — 공무원용 문구(필기시험·직렬·책형 등)를 대입 시험에 맞게 고친다."""
import json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
_ORD = ['국어', '언어', '수학', '수리', '영어', '외국어', '한국사', '사회', '과학', '도덕', '실과', '기술·가정', '가정', '체육', '음악', '미술']


def _pri(slug):
    try:
        cat = json.load(open(os.path.join(ROOT, 'data', 'gosi', slug + '_catalog.json'), encoding='utf-8'))
    except Exception:
        return []
    allS = {s for v in cat['years'].values() for s in v['s']}
    return sorted(allS, key=lambda s: (next((i for i, o in enumerate(_ORD) if s.startswith(o)), 99), s))


_GRP = [('국어', ('국어', '언어')), ('수학', ('수학', '수리')), ('영어', ('영어', '외국어')), ('한국사', ('한국사',))]


def _jik(slug):
    """목록 첫 탭(공무원 '직렬별' 자리) = 영역별 칩: 국어(언어)·수학(수리)·영어(외국어)·한국사 — 검정고시는 과목마다"""
    allS = _pri(slug)
    out = [(n, [s for s in allS if s.startswith(pre)]) for n, pre in _GRP]
    out += [(s, [s]) for s in allS if not any(s.startswith(p) for _, pr in _GRP for p in pr)]
    return [(n, v) for n, v in out if v]


# 모든 대입 기출 공통 문구 고치기
_COMMON = [
    (r'data-m="jik">직렬별</button>', 'data-m="jik">영역별</button>'),
    (r' 필기시험', ''), (r' 공채 필기', ''), (r'(\S) 필기 \(', r'\1 ('),
    (r'연도·직렬·과목별', '연도·과목별'), (r'직렬별', '과목별'),
    (r'공무원·자격증·수능 기출 한곳에', '수능·모의고사·공무원·자격증 기출 한곳에'),
    (r'<li><a href="/ipsi/exam-calendar\.html\?t=gong"><b>2027 공무원 시험 일정</b><span>[^<]*</span></a></li>',
     '<li><a href="/ipsi/exam-calendar.html?t=su"><b>2028학년도 수능 일정</b><span>2027년 11월 18일 시행</span></a></li>'),
    (r'2027 공무원 시험 일정', '2028학년도 수능 일정'),
    (r'(\d+월) 치른', r'\1에 치른'),
    (r'(학력평가|제\d회|예비시행)이에요', r'\1예요'),
    (r'(\d{4})~\1(?!\d)', r'\1'),
    (r'<p class="note" style="margin-top:10px">회색 줄은[^<]*</p>', ''),
]


def _sn(name, ico, mon, slug):
    """수능·6월/9월 모의평가 — 연도는 학년도"""
    held = {'수능': '11월', '6월': '6월', '9월': '9월'}[mon]
    yr_rule = '연도는 <b>학년도</b> 기준이에요. %s 시험은 그 학년도 바로 전해 %s에 치러요(예: 2025학년도 %s = 2024년 %s 시행).' % (name, held, name, held)
    return dict(
        name=name, long='대학수학능력시험' if mon == '수능' else '대학수학능력시험 %s 모의평가' % mon, il=[], org='한국교육과정평가원', repo='gichul-gong4', ico=ico,
        src='한국교육과정평가원 대학수학능력시험 「기출문제」 게시판 (문제지·정답표 원본)', pri=_pri(slug), jik=_jik(slug), listpri=True,
        subj='국어·수학·영어·한국사',
        ov=('국어·수학·영어·한국사 문제지와 평가원 공식 정답이에요. 2022학년도부터 국어·수학은 공통+선택과목 체제라 정답은 대표 선택과목(국어 화법과 작문, 수학 확률과 통계) 기준이고, '
            '2014~2016학년도는 A·B형, 2013학년도까지는 언어·수리(가/나형)·외국어 영역이에요. 수학 단답형은 답안지에 숫자를 직접 적고, 문항별 배점으로 원점수까지 나와요. '
            '탐구·제2외국어/한문은 평가원이 ZIP으로만 공개해 여기에는 없어요. ' + yr_rule.replace('<b>', '').replace('</b>', '')),
        fix=_COMMON + [
            (r'(?<![\d.])(20[0-3]\d) (%s)' % name, r'\1학년도 \2'),
            (r'(\d{4})년부터 (\d{4})년까지 치른', r'\1~\2학년도에 치른'),
            (r'(\d{4})년부터 (\d{4})년까지', r'\1~\2학년도'),
            (r'(\d+)년 치', r'\1개 학년도 치'),
            (r'(\d{4})~(\d{4}) 연도·과목별', r'\1~\2학년도 · 과목별'),
            (r'· (\d{4})~(\d{4}) · ', r'· \1~\2학년도 · '),
            (r'한국교육과정평가원가 ', '한국교육과정평가원이 '),
            (r'공식 최종정답', '평가원 공식 정답'), (r'최종정답\(이의제기 반영\)', '공식 정답(이의 신청 심사 반영)'), (r'최종정답', '공식 정답'),
            (r'정답은 공식 정답이에요\.', '정답은 평가원 공식 정답이에요. ' + yr_rule),
            (r'(<p class="note">\d+과목 문제지와 [^<]*?)이에요\.', r'\1이에요. ' + yr_rule.replace('<b>', '').replace('</b>', '')),
        ])


def _hp(g, mon):
    gn = {'go1': '고1', 'go2': '고2'}[g]
    nm = '%s %s 모의고사' % (gn, '수능 예비시행' if mon == 'yebi' else '%s월' % mon)
    rule = '연도는 시험을 치른 해(시행 연도)예요.'
    return dict(
        name=nm, long='%s %s' % (gn, '대상 2014학년도 수능 예비시행' if mon == 'yebi' else '%s월 전국연합학력평가' % mon), il=[], org='시·도교육청', repo='gichul-gong8', ico=gn,
        src='EBSi(한국교육방송공사) 전국연합학력평가 기출 — 출제: 시·도교육청', pri=_pri('%s-%s' % (g, mon)), jik=_jik('%s-%s' % (g, mon)), listpri=True,
        subj='국어·수학·영어·한국사',
        ov=('%s 전국연합학력평가(학평) 국어·수학·영어·한국사 문제지예요. 시·도교육청이 돌아가며 출제하고 EBSi에 문제와 정답이 공개돼요. 정답이 정리된 과목은 바로 채점되고, 아직 정답이 없는 과목은 바로 풀기 창에서 정답을 직접 넣어 채점해요. '
            '수학 단답형은 숫자를 직접 적어요. %s' % (gn, rule)),
        fix=_COMMON + [
            (r'(?<![\d.])(20[0-3]\d) (%s)' % gn, r'\1년 \2'),
            (r'시·도교육청가 ', '시·도교육청이 '), (r'시·도교육청이 공개한 (최종정답|정답가안)(\(이의제기 반영\))?', 'EBSi에 공개된 정답'),
            (r'공식 최종정답', '공개 정답'), (r'최종정답', '정답'),
            (r'정답은 공식 정답이에요\.', '정답은 EBSi에 공개된 정답이에요. ' + rule),
            (r'정답은 정답이에요\.', '정답은 EBSi에 공개된 정답이에요. ' + rule),
        ])


def _gj(lv, rn):
    full = {'go': '고졸', 'jung': '중졸', 'cho': '초졸'}[lv]
    long_ = {'go': '고등학교', 'jung': '중학교', 'cho': '초등학교'}[lv]
    nm = '%s 검정고시 %s회' % (full, rn)
    return dict(
        name=nm, long='%s 졸업학력 검정고시 제%s회' % (long_, rn), il=[], org='한국교육과정평가원', repo='gichul-gong', ico=full,
        src='한국교육과정평가원 검정고시 「기출문제」 게시판 (문제지·확정 정답)', pri=_pri('gumjeong-%s%s' % (lv, '' if rn == '1' else '-' + rn)), jik=_jik('gumjeong-%s%s' % (lv, '' if rn == '1' else '-' + rn)), listpri=True,
        subj='국어·수학·영어·사회·과학·한국사 등',
        ov=('%s 검정고시는 과목마다 4지선다예요(고졸·중졸 보통 25문항·수학 20문항, 초졸 20문항). 문제지와 정답은 한국교육과정평가원이 공개한 공식 문제지·확정 정답이에요. 과목 옆 ▶ 바로 풀기를 누르면 문제지와 답안지가 함께 떠요. '
            '연도는 시험을 치른 해예요. 1년에 두 번(제1회 4월쯤, 제2회 8월쯤) 치러요.' % full),
        fix=_COMMON + [
            (r'(?<![\d.])(20[0-3]\d) (%s)' % full, r'\1년 \2'),
            (r'한국교육과정평가원가 ', '한국교육과정평가원이 '),
            (r'공식 최종정답', '평가원 확정 정답'), (r'최종정답\(이의제기 반영\)', '확정 정답'), (r'최종정답', '확정 정답'),
            (r'정답은 공식 정답이에요\.', '정답은 평가원 확정 정답이에요.'),
        ])


EXAMS = {'suneung': _sn('수능', '수능', '수능', 'suneung'), 'mopyeong6': _sn('6월 모의평가', '6모', '6월', 'mopyeong6'), 'mopyeong9': _sn('9월 모의평가', '9모', '9월', 'mopyeong9')}
for _g in ('go1', 'go2'):
    for _m in ('3', '5', '6', '9', '10', '11', 'yebi'):
        if os.path.exists(os.path.join(ROOT, 'data', 'gosi', '%s-%s_catalog.json' % (_g, _m))):
            EXAMS['%s-%s' % (_g, _m)] = _hp(_g, _m)
for _lv in ('go', 'jung', 'cho'):
    for _rn in ('1', '2'):
        _s = 'gumjeong-%s%s' % (_lv, '' if _rn == '1' else '-2')
        if os.path.exists(os.path.join(ROOT, 'data', 'gosi', _s + '_catalog.json')):
            EXAMS[_s] = _gj(_lv, _rn)
# 경찰대학 1차 시험 (영어·수학 — 국어는 경찰대가 저작권 문제로 문제지를 공개하지 않음, 2026-12-20)
if os.path.exists(os.path.join(ROOT, 'data', 'gosi', 'police-univ_catalog.json')):
    EXAMS['police-univ'] = dict(
        name='경찰대학 1차', long='경찰대학 신입생 입학전형 1차 시험', il=[], org='경찰대학', repo='gichul-gong6', ico='경대',
        src='경찰대학 입학 누리집 「신입학 모집 › 기출문제」 게시판 (문제지·정답 원본)', pri=['영어', '수학'], jik=[('영어', ['영어']), ('수학', ['수학'])], listpri=True,
        subj='영어·수학',
        ov=('경찰대학 1차 시험 영어·수학 문제지와 경찰대학이 공개한 정답이에요. 국어는 경찰대학이 저작권 문제로 문제지를 올리지 않고 정답만 공개해 여기에는 없어요. '
            '영어는 45문항(2013학년도까지 50문항), 수학은 25문항이고, 2014학년도부터 수학 21~25번은 답을 숫자로 적는 단답형이에요. 연도는 학년도 기준이에요(예: 2027학년도 시험은 2026년에 치러요).'),
        fix=_COMMON + [
            (r' \((\d{4})학년도 시행\)', ''),
            (r'(?<![\d.])(20[0-3]\d) (경찰대학 1차)', r'\1학년도 \2'),
            (r'(\d{4})학년도 치른', r'\1학년도'),
            (r'(\d{4})학년도에 치른', r'\1학년도'),
            (r'(\d{4})년부터 (\d{4})년까지 치른', r'\1~\2학년도'),
            (r'(\d{4})년부터 (\d{4})년까지', r'\1~\2학년도'),
            (r'(\d+)년 치', r'\1개 학년도 치'),
            (r'(\d{4})~(\d{4}) 연도·과목별', r'\1~\2학년도 · 과목별'),
            (r'· (\d{4})~(\d{4}) · ', r'· \1~\2학년도 · '),
            (r'경찰대학가 ', '경찰대학이 '),
            (r'공식 최종정답', '경찰대학 공개 정답'), (r'최종정답\(이의제기 반영\)', '정답'), (r'최종정답', '정답'),
            (r'정답 \(2과목 전체\)', '정답 (국어·영어·수학)'), (r' 공채 기출', ' 기출'),
            (r'(\d{4})~(\d{4})년 \d+과목 목록', r'\1~\2학년도 영어·수학 문제지 목록'),
            (r'<li><a href="/ipsi/exam-calendar\.html\?t=su"><b>2028학년도 수능 일정</b><span>[^<]*</span></a></li>',
             '<li><a href="/ipsi/gichul/sagwan.html"><b>사관학교·경찰대 1차 기출</b><span>학교별 기출 모음</span></a></li>'),
        ])
# 목록(cat='대입')·위쪽 메뉴에 쓰는 순서와 색
ORDER = [s for s in ['suneung', 'mopyeong9', 'mopyeong6'] + sorted([k for k in EXAMS if k.startswith('go')], key=lambda k: (k[:3], {'yebi': 99}.get(k[4:], 0) or int(k[4:]))) +
         [k for k in EXAMS if k.startswith('gumjeong')] + ['police-univ'] if s in EXAMS]
