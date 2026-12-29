#!/usr/bin/env python3
"""기출 공통 틀 (공기출과 같은 구성, 2026-12-19)
1) 모든 /ipsi/ 페이지 맨 위: 기출 검색줄 + 분류 6줄(연도별·공무원·자격증·대입·과목별·바로가기)
2) 회차 페이지 맨 아래: '○○ 전체' 연도별 목록(지금 회차 강조)
3) /ipsi/ 첫 화면: 새 기출 배너 + 분야별/직렬별/과목별 탭 + 최신 기출 목록 + 바로가기 + 많이 푼 기출
회차 페이지가 늘면 ROUNDS에 한 줄씩 더하면 위·아래·첫 화면에 자동으로 붙는다.
실행: python3 build/patch_gichul_nav.py _site"""
import json, html, json, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'

# 회차(바로 풀기) 페이지 — fam: 같은 시험 묶음, cat: 분야, jik: 직렬, subs: 과목
_GX = [('gukga9', '국가직 9급', '9급', '#5B5FA0'), ('jibang9', '지방직 9급', '지방', '#4A8577'), ('gyoyuk9', '교육청 9급', '교육', '#9A5A70'), ('gukga7', '국가직 7급', '7급', '#52689E'), ('jibang7', '지방직 7급', '지7', '#4F7A90'), ('jiyeok7', '지역인재 7급', '인7', '#5E6A90'), ('jiyeok9', '지역인재 9급', '인9', '#5E7A8A'), ('gisang9', '기상직 9급', '기상', '#4F7F8A'), ('ganho8', '간호 8급(지방)', '간호', '#8A6A80'), ('sabok9', '사회복지직 9급', '사복', '#6A7A60'), ('oegyo', '외교관후보자', '외교', '#5A6A9A'), ('mingan5', '5급 민간경력', '민5', '#6A6A98'), ('mingan7', '7급 민간경력', '민7', '#6A7898'), ('jibang9-gojol', '지방직 9급 고졸경채', '고졸', '#4E7F78'), ('seungjin5', '5급 일반승진', '승진', '#7A6A8A'), ('usuinjae', '우수인재 수습직원', '우수', '#5E7A8A'), ('gunmuwon9', '군무원 9급', '군9', '#5A7060'), ('gunmuwon7', '군무원 7급', '군7', '#5A6E70'), ('gunmuwon5', '군무원 5급', '군5', '#5E6A78'), ('gunmuwon-jiyeok', '국방부 지역인재 9급', '국인', '#5E7A70'), ('kcg', '해경 순경 공채', '해경', '#5A7088'), ('kcgh', '해경 순경 공채(3차)', '해경', '#5A7088'), ('kcg-hakgwa-hanghae', '해경 학과 경채(항해)', '해학', '#5A7088'), ('kcg-hakgwa-gigwan', '해경 학과 경채(기관)', '해학', '#5A7088'), ('kcg-gujo', '해경 구조·특공', '구조', '#5A7088'), ('kcg-gugeup', '해경 구급', '구급', '#5A7088'), ('kcg-bangje-hanghae', '해경 방제 9급(항해)', '방제', '#5A7088'), ('kcg-bangje-gigwan', '해경 방제 9급(기관)', '방제', '#5A7088'), ('kcg-bangje-gigwanh', '해경 방제 9급(기관·3차)', '방제', '#5A7088'), ('kcg-bangje-hwangyeong', '해경 방제 9급(환경)', '방제', '#5A7088'), ('kcg-bangje-hwagong', '해경 방제 9급(화공)', '방제', '#5A7088'), ('kcg-gwanje', '해경 관제 9급', '관제', '#5A7088'), ('kcg-gwanje-jeonsong', '해경 관제 9급(전송)', '관제', '#5A7088'), ('kcg-gwanje-boan', '해경 관제 9급(정보보안)', '관제', '#5A7088'), ('kcg-gyeongwi', '해경 경위 공채', '경위', '#5A7088'), ('kcg-haesusan', '해경 해수산계고 경채', '해수', '#5A7088'), ('kcg-hamjeong', '해경 함정요원 경채', '함정', '#5A7088'), ('kcg-susa', '해경 수사 경채', '수사', '#5A7088'), ('kcg-vts', '해경 VTS 순경', 'VTS', '#5A7088'), ('sobang', '소방 공채', '소방', '#5A7088'), ('sobang-gyeongchae', '소방 경채', '소경', '#5A7088'), ('sobang-ganbu', '소방간부후보생', '간부', '#5A7088'), ('sobang-seungjin', '소방 승진', '승진', '#5A7088'), ('gyojeong', '교정 승진', '교정', '#5A6E8A'),('beobwon', '법원직 9급', '법원', '#5A6E8A'), ('beobwon-2', '법원직 9급(하반기)', '법원', '#5A6E8A'), ('seoul9', '서울시 9급', '서울', '#5A6E8A'), ('seoul9-2', '서울시 9급(기술직 1회)', '서울', '#5A6E8A'), ('seoul7', '서울시 7급', '서7', '#5A6E8A'), ('seoul-ganho8', '서울시 간호 8급', '간호', '#5A6E8A'), ('seoul-gojol', '서울시 고졸 경채', '고졸', '#5A6E8A'), ('seoul-jido', '서울시 지도직', '지도', '#5A6E8A'), ('seoul-yeongu', '서울시 연구직', '연구', '#5A6E8A'), ('seoul-yeongu-2', '서울시 연구직(1회)', '연구', '#5A6E8A'), ('gukhoe9', '국회직 9급', '국9', '#5A6A8A'), ('gukhoe8', '국회직 8급', '국8', '#5A6A8A'), ('ipbeop', '입법고시 1차', '입법', '#5A6A8A'), ('police1', '경찰 순경 1차', '경찰', '#4F6A8A'), ('police2', '경찰 순경 2차', '경찰', '#4F6A8A'), ('police3', '경찰 순경 3차', '경찰', '#4F6A8A'), ('gyeongwi', '경위 공채(간부후보)', '경위', '#4F6A8A'), ('policegc', '경찰특공대·경채(상반기)', '경채', '#4F6A8A'), ('policegch', '경찰 경채(하반기)', '경채', '#4F6A8A'), ('gukga5', '국가직 5급 공채', '5급', '#52689E'), ('geunro7', '생활안전 7급(추가선발)', '생7', '#5E7A8A'), ('saenghwal9', '생활안전 9급(추가선발)', '생9', '#5E7A8A'), ('gyeri', '우정 9급 계리직', '계리', '#5A6E8A'), ('bisang', '비상대비업무담당자', '비상', '#5A6A8A'), ('bisang-2', '비상대비업무담당자(상반기)', '비상', '#5A6A8A')]
def _subs(sl, y):
    try:
        return ' '.join(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'gosi', 'ans', '%s_%d.json' % (sl, y)), encoding='utf-8'))['ans'])
    except Exception:
        return '국어 영어 한국사'


_JG = [('cpa', '공인회계사 1차', '회계', '#6E68A0'), ('haengjeongsa', '행정사 1차', '행정', '#6E68A0'), ('beopmusa', '법무사 1차', '법무', '#6E68A0'), ('byeonhosa', '변호사시험 선택형', '변시', '#6E68A0'),
       ('junggaesa', '공인중개사', '중개', '#6E68A0'), ('junggaesa-2', '공인중개사(제15회 추가)', '중개', '#6E68A0'), ('jutaek', '주택관리사보 1차', '주택', '#6E68A0'), ('sabok1', '사회복지사1급', '사복', '#6E68A0'),
       ('gamjeong', '감정평가사 1차', '감평', '#6E68A0'), ('gyeongbi', '경비지도사', '경비', '#6E68A0'), ('gwanse', '관세사 1차', '관세', '#6E68A0'), ('nomusa', '공인노무사 1차', '노무', '#6E68A0'), ('semusa', '세무사 1차', '세무', '#6E68A0'), ('byeonrisa', '변리사 1차', '변리', '#6E68A0'),
       ('hanneung', '한능검 심화', '심화', '#6E68A0'), ('hanneung-gibon', '한능검 기본', '기본', '#6E68A0'),
       # 큐넷 추가 26종목 (2026-12-29, conv_jagyeok.py)
       ('gamaeng', '가맹거래사', '가맹', '#6E68A0'), ('sobang-anjeon-gyoyuk', '소방안전교육사', '소교', '#6E68A0'), ('sobang-gwanri', '소방시설관리사', '소관', '#6E68A0'), ('junhakye', '준학예사', '학예', '#6E68A0'), ('hangugeo-gyoyuk', '한국어교육능력검정', '한교', '#6E68A0'), ('gwangwang-tongyeok', '관광통역안내사', '관통', '#6E68A0'), ('hotel-gwanri', '호텔관리사', '호관', '#6E68A0'), ('hotel-gyeongyeong', '호텔경영사', '호경', '#6E68A0'), ('gungnae-yeohaeng', '국내여행안내사', '국내', '#6E68A0'), ('hotel-service', '호텔서비스사', '호서', '#6E68A0'), ('gukgayusan-gisul', '국가유산수리기술자', '유산', '#6E68A0'), ('nongsanmul-pumjil', '농산물품질관리사', '농산', '#6E68A0'), ('gyeongmae', '경매사', '경매', '#6E68A0'), ('gyeongyeong-jido', '경영지도사', '경지', '#6E68A0'), ('gisul-jido', '기술지도사', '기지', '#6E68A0'), ('jeongsu-siseol', '정수시설운영관리사', '정수', '#6E68A0'), ('saneop-anjeon', '산업안전지도사', '산안', '#6E68A0'), ('saneop-bogeon', '산업보건지도사', '산보', '#6E68A0'), ('mulryu', '물류관리사', '물류', '#6E68A0'), ('geomsu', '검수사', '검수', '#6E68A0'), ('geomryang', '검량사', '검량', '#6E68A0'), ('gamjeongsa', '감정사', '감정', '#6E68A0'), ('cheongsonyeon-jido', '청소년지도사', '청지', '#6E68A0'), ('cheongsonyeon-sangdam', '청소년상담사', '청상', '#6E68A0'), ('susanmul-pumjil', '수산물품질관리사', '수산', '#6E68A0'), ('sonhae-pyeongga', '손해평가사', '손해', '#6E68A0')]
ROUNDS = [dict(url='/ipsi/g/%s/%d.html' % (_sl, _y), fam=_nm, cat=_ct, jik='전 직렬' if _ct == '공무원' else '전 과목', y=_y, date='%d' % _y,
              title='%d %s 전 과목 문제·정답' % (_y, _nm), ico=_ic, col=_co, subs=_subs(_sl, _y))
          for _ct, _G in (('공무원', _GX), ('자격증', _JG)) for _sl, _nm, _ic, _co in _G for _y in (range(99, 0, -1) if _sl.startswith('hanneung') else range(2026, 2006, -1))
          if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'overlay', 'ipsi', 'g', _sl, '%d.html' % _y))] + [
  dict(url='/ipsi/gong9-2026-gukga.html', fam='국가직 9급', cat='공무원', jik='일반행정', y=2026, date='2026.4.4.',
       title='2026 국가직 9급 일반행정 5과목 문제·정답', ico='9급', col='#4A4FB8', subs='국어 영어 한국사 행정법총론 행정학개론'),
]
# 한능검: 연도 대신 회차 번호 → 제목·날짜를 회차로, 연도별 줄에서는 뺀다 (2026-12-20)
for _x in ROUNDS:
    if _x['url'].startswith('/ipsi/g/hanneung'):
        try:
            _ld = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'gosi', _x['url'].split('/')[3] + '_catalog.json'), encoding='utf-8'))['years'][str(_x['y'])]['ldate']
        except Exception:
            _ld = '50문항'
        _x.update(title='제%d회 %s 문제·정답' % (_x['y'], _x['fam']), date=_ld, hn=1)
# 대입 회차 (수능·평가원 모의평가·고1·고2 학평·검정고시 — gen_gichul_exam.py + gichul_exams_ipsi.py, 2026-12-20). 수능·모평 연도는 학년도
_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    sys.path.insert(0, os.path.join(_HERE, 'newpages'))
    import gichul_exams_ipsi as _GI
    _IP = [(_s, _GI.EXAMS[_s]) for _s in _GI.ORDER]
except Exception:
    _IP = []
_IPC = {'suneung': '#5B5FA0', 'mopyeong9': '#52689E', 'mopyeong6': '#6E68A0', 'go1': '#4F7A90', 'go2': '#4A8577', 'gumjeong': '#8A6A5E', 'police': '#4F6A8A'}
_IPSL = {}  # slug → 있는 연도
_FAMO = [_E['name'] for _, _E in _IP]  # 대입 시험 순서 (수능·9월·6월·고1·고2·검정고시)
for _sl, _E in _IP:
    _d = os.path.join(_HERE, '..', 'overlay', 'ipsi', 'g', _sl)
    _IPSL[_sl] = sorted((int(f[:4]) for f in os.listdir(_d) if re.fullmatch(r'\d{4}\.html', f)), reverse=True) if os.path.isdir(_d) else []
    _hak = _sl in ('suneung', 'mopyeong6', 'mopyeong9', 'police-univ')
    ROUNDS += [dict(url='/ipsi/g/%s/%d.html' % (_sl, _y), fam=_E['name'], cat='대입', jik='전 과목', y=_y, date='%d%s' % (_y, '학년도' if _hak else '년'),
                    title='%d%s %s 전 과목 문제·정답' % (_y, '학년도' if _hak else '', _E['name']), ico=_E['ico'], col=_IPC.get(_sl.split('-')[0], '#5B5FA0'), subs=_subs(_sl, _y))
               for _y in _IPSL[_sl]]
# 대학 수시 논술 (2026학년도 인문·사회 — gen_nonsul.py, 2026-12-20). 버튼 글자는 '▶ 답안 쓰기'
try:  # [slug, 대학, 문항 수, 계열, ico]
    _NS = [(_r[0], _r[1], _r[4], _r[2]) for _r in json.load(open(os.path.join(_HERE, '..', 'overlay', 'ipsi', 'nonsul', 'data', '_index.json'), encoding='utf-8'))
           if os.path.exists(os.path.join(_HERE, '..', 'overlay', 'ipsi', 'g', 'nonsul-' + _r[0], '2026.html'))]
except Exception:
    _NS = []
ROUNDS += [dict(url='/ipsi/g/nonsul-%s/2026.html' % _s, fam='%s 논술' % _u, cat='대입', jik='인문·사회', y=2026, date='2026학년도 · 인문·사회 %d문항' % _n,
                title='2026학년도 %s 논술 문제·예시답안' % _u, ico=_ic, col='#6A6E9E', subs=_subs('nonsul-' + _s, 2026), go='▶ 답안 쓰기') for _s, _u, _ic, _n in _NS]
# 교원임용(중등) 1차 기출 (gen_imyong_gichul.py, 2026-12-20) — 분류 '임용', 연도 = 학년도. 서술형 회차는 '▶ 답안 쓰기'
_IMS = [('imyong-edu', '교육학', '교육', '#5B5FA0'), ('imyong-kor', '국어', '국어', '#52689E'), ('imyong-eng', '영어', '영어', '#6E68A0'), ('imyong-math', '수학', '수학', '#4F7A90'), ('imyong-art', '미술', '미술', '#7A6A9A')]
try:  # 전 과목 (중등 나머지 전공·초등·유치원·특수) — gichul_exams_imyong.SUBJ 순서
    import gichul_exams_imyong as _GMI
    _IMS += [(_s, _n, _i, '#5E6A90') for _s, _n, _i in _GMI.SUBJ if _s not in {x[0] for x in _IMS}]
except Exception:
    pass
_IMD = os.path.join(_HERE, '..', 'overlay', 'ipsi', 'imyong', 'data')
_IMM = {f[:-5] for f in os.listdir(_IMD) if f.endswith('.json')} if os.path.isdir(_IMD) else set()
for _sl, _nm, _ic, _co in _IMS:
    try:
        _cat = json.load(open(os.path.join(_HERE, '..', 'data', 'gosi', _sl + '_catalog.json'), encoding='utf-8'))['years']
    except Exception:
        _cat = {}
    for _y in sorted((int(k) for k in _cat), reverse=True):
        if not os.path.exists(os.path.join(_HERE, '..', 'overlay', 'ipsi', 'g', _sl, '%d.html' % _y)):
            continue
        _m = any(i.startswith('%s-%d' % (_sl, _y)) for i in _IMM)
        ROUNDS.append(dict(url='/ipsi/g/%s/%d.html' % (_sl, _y), fam='교원임용 %s' % _nm, cat='임용', jik='전 과목', y=_y, date='%d학년도 · %s' % (_y, '·'.join(_cat[str(_y)]['s'])),
                           title='%d학년도 임용 %s 문제%s' % (_y, _nm, '·예시답안' if _m else '·정답' if _cat[str(_y)].get('nans') else ''), ico=_ic, col=_co,
                           subs='임용 교원임용 %s %s' % (_nm, ' '.join(_cat[str(_y)]['s'])), go='▶ 답안 쓰기' if _m else '▶ 바로 풀기' if _cat[str(_y)].get('nans') else '문제지 PDF'))
# 옛 대입 기출 주소(그대로 둠) 맨 위에 새 형식 페이지 카드
def _old_cards(url):
    m = re.match(r'/ipsi/gichul/(suneung|go1|go2)-(\d{4})\.html$', url)
    if m:
        y = int(m.group(2))
        sls = ['suneung', 'mopyeong9', 'mopyeong6'] if m.group(1) == 'suneung' else [s for s, _ in _IP if s.startswith(m.group(1) + '-')]
        return [dict(url='/ipsi/g/%s/%d.html' % (s, y), title='%d%s %s' % (y, '학년도' if m.group(1) == 'suneung' else '', E['name']), date='전 과목 문제·정답 · ▶ 바로 풀기',
                     ico=E['ico'], col=_IPC.get(s.split('-')[0])) for s, E in _IP if s in sls and y in _IPSL.get(s, [])]
    if url == '/ipsi/hanneung-gichul.html':  # 옛 한능검 채점 페이지: 맨 위에 새 기출 페이지(심화·기본) 카드
        return [dict(url='/ipsi/g/%s.html' % s, title='%s 기출' % n, date='제%d~%d회 · 회차별 ▶ 바로 풀기' % (min(ys), max(ys)), ico=ic, col='#6E68A0')
                for s, n, ic in (('hanneung', '한능검 심화', '심화'), ('hanneung-gibon', '한능검 기본', '기본'))
                for ys in [[x['y'] for x in ROUNDS if x['url'].startswith('/ipsi/g/%s/' % s)]] if ys]
    pre = {'/ipsi/gichul/': ('suneung', 'mopyeong'), '/ipsi/gichul/go1/': ('go1-',), '/ipsi/gichul/go2/': ('go2-',), '/ipsi/gumjeong-gichul.html': ('gumjeong',), '/ipsi/gichul/sagwan.html': ('police-univ',)}.get(url)
    if not pre:
        return []
    return [dict(url='/ipsi/g/%s.html' % s, title='%s 기출' % E['name'], date='%d~%d · 연도별 ▶ 바로 풀기' % (min(_IPSL[s]), max(_IPSL[s])) if len(_IPSL[s]) > 1 else '%d · ▶ 바로 풀기' % _IPSL[s][0],
                 ico=E['ico'], col=_IPC.get(s.split('-')[0])) for s, E in _IP if s.startswith(pre) and _IPSL.get(s)]
# 바로 풀기가 있는 다른 기출 모음 페이지 (첫 화면 목록용)
MORE = [
  dict(url='/ipsi/hanneung-gichul.html', cat='자격증', title='한국사능력검정시험 심화 57~81회 문제·정답', date='공식 정답', ico='한능', col='#4A8577', y=2026),
  dict(url='/ipsi/g/gumjeong-go.html', cat='대입', title='검정고시 고졸·중졸·초졸 문제·정답', date='공식 정답', ico='검정', col='#8A6A5E', y=2026),
  dict(url='/ipsi/jagyeok-gichul.html', cat='자격증', title='공인중개사·주택관리사·사회복지사1급 문제·정답', date='공식 정답', ico='자격', col='#6E68A0', y=2026),
  dict(url='/ipsi/gichul/', cat='대입', title='수능·모의평가 기출 전체 (2005~2027학년도)', date='평가원 공식', ico='수능', col='#4E5370', y=2027),
]
def K(w):
    return '/ipsi/?k=%s#gx-list' % w


_SUBJ = [('국어', '국어'), ('영어', '영어'), ('한국사', '한국사'), ('헌법', '헌법'), ('행정법', '행정법'), ('행정학', '행정학'), ('경제학', '경제학'),
         ('세법', '세법'), ('회계학', '회계'), ('교육학', '교육학'), ('사회복지학', '사회복지'), ('컴퓨터일반', '컴퓨터'), ('정보보호', '정보보호'),
         ('형법', '형법'), ('형사소송법', '형사소송법'), ('교정학', '교정학'), ('간호관리', '간호관리'), ('보건행정', '보건행정'), ('건축', '건축'),
         ('토목', '토목'), ('기계', '기계'), ('전기', '전기'), ('화학', '화학'), ('물리', '물리'), ('생물', '생물'), ('지방자치론', '지방자치'),
         ('소방법령', '소방'), ('한국사능력검정', '한능검')]
def _G(sl, k):
    if sl == '' and k == '소방 승진':
        return '/ipsi/sobang-seungjin-gichul.html'
    if sl and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'overlay', 'ipsi', 'g', sl + '.html')):
        return '/ipsi/g/%s.html' % sl
    return K(k)


_ALL = ' '.join(x.get('subs', '') + ' ' + x['title'] for x in ROUNDS + MORE)
_YRS = sorted({x['y'] for x in ROUNDS if x['cat'] not in ('대입', '임용') and not x.get('hn')}, reverse=True)
_FAM = {x['fam'] for x in ROUNDS}
ROWS = [
  ('연도별', [(str(y), '/ipsi/?y=%d#gx-list' % y) for y in _YRS]),
  ('공무원', [(n, _G(sl, k)) for n, sl, k in [
             ('경찰', 'police1', '경찰'), ('국가직 9급', 'gukga9', '국가직 9급'), ('국가직 7급', 'gukga7', '국가직 7급'), ('국가직 5급', 'gukga5', '5급'),
             ('외교관', 'oegyo', '외교관'), ('국회직', 'gukhoe9', '국회'), ('군무원', 'gunmuwon9', '군무원'), ('기상직', 'gisang9', '기상'), ('법원직', 'beobwon', '법원'),
             ('비상대비', 'bisang', '비상대비'), ('서울시', 'seoul9', '서울시'), ('소방', 'sobang', '소방'), ('소방 승진', 'sobang-seungjin', '소방 승진'), ('지방직 9급', 'jibang9', '지방직 9급'),
             ('지방직 7급', 'jibang7', '지방직 7급'), ('교육청 9급', 'gyoyuk9', '교육청'), ('지역인재 7급', 'jiyeok7', '지역인재 7급'), ('지역인재 9급', 'jiyeok9', '지역인재 9급'), ('지방 고졸경채', 'jibang9-gojol', '고졸'), ('5급 승진', 'seungjin5', '5급 일반승진'), ('우수인재', 'usuinjae', '우수인재'),
             ('해경', 'kcg', '해경'), ('간호직', 'ganho8', '간호'), ('계리직', 'gyeri', '계리직'), ('교정 승진', 'gyojeong', '교정 승진'),
             ('근로감독·산업안전', 'geunro', '근로감독'), ('5급 민간경력', 'mingan5', '민간경력'), ('7급 민간경력', 'mingan7', '민간경력'), ('사복직(구)', 'sabok9', '사회복지직')]]),
  ('자격증', [('감정평가사', _G('gamjeong', '감정평가사')), ('경비지도사', _G('gyeongbi', '경비지도사')), ('공인중개사', _G('junggaesa', '공인중개사')), ('관세사', _G('gwanse', '관세사')), ('노무사', _G('nomusa', '노무사')),
             ('법무사', '/ipsi/g/beopmusa.html'), ('변리사', _G('byeonrisa', '변리사')), ('변호사', '/ipsi/g/byeonhosa.html'), ('세무사', _G('semusa', '세무사')), ('행정사', '/ipsi/g/haengjeongsa.html'), ('회계사', '/ipsi/g/cpa.html'),
             ('LEET·PSAT', K('PSAT')), ('주택관리사', _G('jutaek', '주택관리사')), ('사회복지사1급', _G('sabok1', '사회복지사')), ('한능검 심화', _G('hanneung', '한능검')), ('한능검 기본', _G('hanneung-gibon', '한능검')),
             ('가맹거래사', _G('gamaeng', '가맹거래사')), ('소방안전교육사', _G('sobang-anjeon-gyoyuk', '소방안전교육사')), ('소방시설관리사', _G('sobang-gwanri', '소방시설관리사')), ('준학예사', _G('junhakye', '준학예사')), ('한국어교육능력', _G('hangugeo-gyoyuk', '한국어교육능력')), ('관광통역안내사', _G('gwangwang-tongyeok', '관광통역안내사')), ('호텔관리사', _G('hotel-gwanri', '호텔관리사')), ('호텔경영사', _G('hotel-gyeongyeong', '호텔경영사')), ('국내여행안내사', _G('gungnae-yeohaeng', '국내여행안내사')), ('호텔서비스사', _G('hotel-service', '호텔서비스사')), ('국가유산수리', _G('gukgayusan-gisul', '국가유산수리')), ('농산물품질관리사', _G('nongsanmul-pumjil', '농산물품질관리사')), ('경매사', _G('gyeongmae', '경매사')), ('경영지도사', _G('gyeongyeong-jido', '경영지도사')), ('기술지도사', _G('gisul-jido', '기술지도사')), ('정수시설운영', _G('jeongsu-siseol', '정수시설운영')), ('산업안전지도사', _G('saneop-anjeon', '산업안전지도사')), ('산업보건지도사', _G('saneop-bogeon', '산업보건지도사')), ('물류관리사', _G('mulryu', '물류관리사')), ('검수사', _G('geomsu', '검수사')), ('검량사', _G('geomryang', '검량사')), ('감정사', _G('gamjeongsa', '감정사')), ('청소년지도사', _G('cheongsonyeon-jido', '청소년지도사')), ('청소년상담사', _G('cheongsonyeon-sangdam', '청소년상담사')), ('수산물품질관리사', _G('susanmul-pumjil', '수산물품질관리사')), ('손해평가사', _G('sonhae-pyeongga', '손해평가사'))]),
  ('과목별', [(n, K(k)) for n, k in _SUBJ if k in _ALL]),
  ('대입', [(n, '/ipsi/g/%s.html' % sl) for n, sl in [('수능', 'suneung'), ('9월 모평', 'mopyeong9'), ('6월 모평', 'mopyeong6')] + [
             ('%s %s' % (g, '예비시행' if m == 'yebi' else m + '월'), '%s-%s' % ({'고1': 'go1', '고2': 'go2'}[g], m)) for g in ('고1', '고2') for m in ('3', '6', '9', '10', '11', 'yebi')] + [
             ('%s 검정고시%s' % (l, '' if r == '' else ' 2회'), 'gumjeong-%s%s' % (c, r)) for l, c in (('고졸', 'go'), ('중졸', 'jung'), ('초졸', 'cho')) for r in ('', '-2')] + [('경찰대 1차', 'police-univ')] if _IPSL.get(sl)] + (
             [])  # 검정고시: 우리 저장소 PDF로 만든 /ipsi/g/gumjeong-*.html 만 (바깥 링크만 거는 옛 페이지로는 잇지 않음, 2026-12-20)
           or [('수능·모의평가', '/ipsi/gichul/'), ('고1 모의고사', '/ipsi/gichul/go1/'), ('고2 모의고사', '/ipsi/gichul/go2/')]),
]
# 임용 줄: 과목별 아래, 대입 위 (2026-12-20 사용자 결정 — 목차 순서 연도별·공무원·자격증·과목별·임용·대입)
_IMG = [('공통', ['imyong-edu']), ('국·영·수', ['imyong-kor', 'imyong-eng', 'imyong-math']),
        ('사회', ['imyong-soc', 'imyong-hist', 'imyong-geo', 'imyong-ethics', 'imyong-csoc']),
        ('과학', ['imyong-phys', 'imyong-chem', 'imyong-bio', 'imyong-earth', 'imyong-csci', 'imyong-env']),
        ('예체능', ['imyong-art', 'imyong-music', 'imyong-pe', 'imyong-drama']),
        ('외국어·한문', ['imyong-jpn', 'imyong-chn', 'imyong-ger', 'imyong-fra', 'imyong-spa', 'imyong-rus', 'imyong-arab', 'imyong-hanmun']),
        ('기술·가정·정보', ['imyong-techhome', 'imyong-tech', 'imyong-home', 'imyong-info']),
        ('비교과', ['imyong-health', 'imyong-nutr', 'imyong-lib', 'imyong-counsel']),
        ('초등·유치원·특수', ['imyong-cho', 'imyong-yu', 'imyong-special', 'imyong-sp-cho', 'imyong-sp-yu'])]
_IMN = {sl: n for sl, n, _, _ in _IMS if os.path.exists(os.path.join(_HERE, '..', 'overlay', 'ipsi', 'g', sl + '.html'))}
_used = {x for _, g in _IMG for x in g}
_IMG.insert(-1, ('전문교과', sorted([sl for sl in _IMN if sl not in _used], key=lambda x: _IMN[x])))
_imr = []
for _g, _ss in _IMG:  # 임용 줄: 과목 묶음 이름(작은 글씨) + 그 묶음 과목 전부 (2026-12-20 '임용 과목별로 정리해 전체')
    _it = [(_IMN[x], '/ipsi/g/%s.html' % x) for x in _ss if x in _IMN]
    if _it:
        _imr += [(_g, None)] + _it
if _imr:
    ROWS.insert([k for k, _ in ROWS].index('대입'), ('임용', _imr + [('전체', None), ('전체 과목 목록', '/ipsi/g/imyong.html'), ('선발·경쟁률', '/ipsi/imyong.html')]))
if _NS:  # 대입 줄: 수능·9월·6월 모평 다음에 '논술' (대학 논술 기출 목록)
    _dr = dict(ROWS)['대입']
    _dr.insert(min(3, len(_dr)), ('논술', '/ipsi/g/nonsul.html'))
# 목차 순서 (2026-12-29 사용자 결정): 연도별 · 공무원 · 과목별 · 임용고사 · 자격증 · 대입
ROWS = [(('임용고사' if k == '임용' else k), v) for k, v in ROWS]
_ORD = ['연도별', '공무원', '과목별', '임용고사', '자격증', '대입']
ROWS.sort(key=lambda r: _ORD.index(r[0]) if r[0] in _ORD else len(_ORD))
CSS = '''<style id="gxn-css">
.hl-rv{opacity:1!important;transform:none!important}
.gxn{margin:0 0 14px;border:1px solid #E1E3F2;border-radius:16px;background:#fff;overflow:hidden}
.gxn-q{display:flex;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid #ECEEF8}
.gxn-q b{flex:none;font-size:15px;color:#1B1E3A}.gxn-q b a{color:inherit;text-decoration:none}
.gxn-in{flex:1;min-width:0;height:36px;border:0;border-radius:18px;background:#F2F3FA;padding:0 14px;font:inherit;font-size:14px;color:#1B1E3A;outline:0}
.gxn-r{display:flex;align-items:center;gap:10px;padding:6px 12px;border-bottom:1px solid #F0F1F8;font-size:14px}.gxn-r:last-child{border-bottom:0}
.gxn-r>b{flex:none;width:58px;font-size:13px;color:#1B1E3A}
.gxn-s{display:flex;gap:14px;overflow-x:auto;min-width:0;scrollbar-width:none;-webkit-mask-image:linear-gradient(90deg,#000 88%,transparent);mask-image:linear-gradient(90deg,#000 88%,transparent);padding-right:24px}
.gxn-s::-webkit-scrollbar{display:none}
.gxn-s a{flex:none;white-space:nowrap;color:#2B2E5A;text-decoration:none;padding:3px 0}.gxn-s a:hover{color:#4A4FB8}
.gxn-s a.on{color:#4A4FB8;font-weight:800;text-decoration:underline;text-underline-offset:4px}
.gxn-c{flex:none;width:26px;height:26px;border:1px solid #C9CDE6;border-radius:6px;background:#fff;font:inherit;font-size:13px;color:#2B2E5A;cursor:pointer;padding:0}.gxn-c.on{background:#1B1E3A;color:#fff;border-color:#1B1E3A}
.gxn-r[data-cho] .gxn-s{gap:8px 12px;align-items:center}.gxn-c+a{margin-left:6px}
.gxn-g{flex:none;font-style:normal;font-size:11.5px;color:#5A5FA8;background:#EEF0FB;border-radius:6px;padding:2px 7px;align-self:center;white-space:nowrap}.gxn-s .gxn-g~a{}
@media(min-width:700px){.gxn-s .gxn-g:not(:first-child){margin-left:6px}}
.gxn-res{display:none;padding:4px 12px 8px}.gxn-res a{display:block;padding:8px 0;border-top:1px dashed #D3D6EC;color:#1B1E3A;text-decoration:none;font-size:14px}
.gxn-res p{margin:8px 0;font-size:13px;color:#4D5480}
@media(min-width:700px){.gxn-s{flex-wrap:wrap;row-gap:4px;-webkit-mask-image:none;mask-image:none;overflow:visible;padding-right:0}}
@media(max-width:699px){.gxn-c{order:2}}
@media(max-width:420px){.gxn-r{font-size:13.5px;padding:6px 10px}.gxn-r>b{width:50px;font-size:12.5px}.gxn-s{gap:12px}}
.gxa{border:1px solid #E1E3F2;border-radius:16px;background:#fff;padding:12px 16px;margin:16px 0}
.gxa h2{margin:4px 0 4px;font-size:19px}.gxa .gxa-y{margin:12px 0 2px;font-size:13px;font-weight:800;color:#4A4FB8}
.gxa a.gxa-i{display:block;padding:10px 0;border-top:1px dashed #D3D6EC;color:#1B1E3A;text-decoration:none;font-size:14.5px;line-height:1.4}
.gxa a.gxa-i small{display:block;font-size:12px;color:#4D5480;font-weight:400}
.gxa a.gxa-i.cur{background:#E4E8FF;margin:0 -10px;padding:10px;border-radius:10px;font-weight:800}
</style>'''


CHO = 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'


def nav(cur):
    rows = ''.join('<div class="gxn-r"%s><b>%s</b><div class="gxn-s">%s%s</div></div>' % (
        ' data-cho="1"' if lab == '과목별' else '', lab,
        ''.join(('<i class="gxn-g">%s</i>' % t) if u is None else '<a href="%s"%s>%s</a>' % (u, ' class="on"' if u == cur else '', t) for t, u in items),
        ''.join('<button type="button" class="gxn-c" data-c="%s">%s</button>' % (c, c) for c in CHO) if lab == '과목별' else '') for lab, items in ROWS)
    data = json.dumps([[r['title'], r['url']] for r in ROUNDS + MORE] + [[t, u] for _, it in ROWS for t, u in it if u], ensure_ascii=False)
    return ('<nav class="gxn" id="gxn" aria-label="기출 찾기"><div class="gxn-q"><b><a href="/ipsi/">📚 기출</a></b>'
            '<input class="gxn-in" type="search" placeholder="기출·과목 검색 (예: 9급 국어, 소방, 한능검)" aria-label="기출 검색"></div>'
            '<div class="gxn-res" aria-live="polite"></div>%s</nav>'
            '<script>(function(){var D=%s,n=document.getElementById("gxn"),i=n.querySelector(".gxn-in"),r=n.querySelector(".gxn-res");'
            'i.addEventListener("input",function(){var q=i.value.toLowerCase().replace(/\\s+/g,"");if(!q){r.style.display="none";return}'
            'var seen={},h=D.filter(function(d){var k=d[0].toLowerCase().replace(/\\s+/g,"");if(seen[d[1]]||k.indexOf(q)<0)return false;seen[d[1]]=1;return true}).slice(0,8);'
            'r.style.display="block";r.innerHTML=h.length?h.map(function(d){return "<a href=\\""+d[1]+"\\">"+d[0]+"</a>"}).join(""):"<p>찾는 기출이 아직 없어요. 다른 이름으로 찾아보세요.</p>"});'
            'var CH="ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ",NM={"ㄲ":"ㄱ","ㄸ":"ㄷ","ㅃ":"ㅂ","ㅆ":"ㅅ","ㅉ":"ㅈ"};function cho(t){var k=t.charCodeAt(0)-44032;if(k<0||k>11171)return"";var x=CH[Math.floor(k/588)];return NM[x]||x}'
            'n.querySelectorAll(".gxn-c").forEach(function(b){b.addEventListener("click",function(){var on=!b.classList.contains("on"),row=b.parentNode;row.querySelectorAll(".gxn-c").forEach(function(o){o.classList.remove("on")});if(on)b.classList.add("on");'
            'row.querySelectorAll("a").forEach(function(a){a.style.display=!on||cho(a.textContent.trim())===b.dataset.c?"":"none"})})});'
            'var c=n.querySelector("a.on");if(c){var sc=c.parentNode;sc.scrollLeft=Math.max(0,c.getBoundingClientRect().left-sc.getBoundingClientRect().left+sc.scrollLeft-16)}'
            'var hm=location.hash.match(/s=(\\d)/);if(hm)setTimeout(function(){var b=document.querySelector(".gx-st[data-s=\\""+hm[1]+"\\"]");if(b){b.click();b.scrollIntoView({block:"center"})}},300);})();</script>') % (rows, data)


_ICO = {
 'like': '<svg viewBox="0 0 24 24"><path d="M7 10v10H4V10h3zm2 10h8.2a2 2 0 002-1.6l1.2-6A2 2 0 0018.4 10H14l.8-4a1.6 1.6 0 00-3-1L9 10v10z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>',
 'share': '<svg viewBox="0 0 24 24"><circle cx="18" cy="5" r="2.6" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="6" cy="12" r="2.6" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="18" cy="19" r="2.6" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M8.3 10.8l7.4-4.4M8.3 13.2l7.4 4.4" stroke="currentColor" stroke-width="1.7"/></svg>',
 'save': '<svg viewBox="0 0 24 24"><path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8L3.5 9.7l5.9-.9L12 3.5z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>',
 'link': '<svg viewBox="0 0 24 24"><path d="M10 14a4 4 0 005.7 0l3-3a4 4 0 00-5.7-5.7l-1 1M14 10a4 4 0 00-5.7 0l-3 3a4 4 0 005.7 5.7l1-1" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>',
 'yt': '<svg viewBox="0 0 24 24"><rect x="2.5" y="5.5" width="19" height="13" rx="3.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M10 9.2v5.6l4.8-2.8z" fill="currentColor"/></svg>',
 'app': '<svg viewBox="0 0 24 24"><rect x="6" y="2.5" width="12" height="19" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M12 7v7m-3-3l3 3 3-3" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>'}

ACT = ('<div class="gxk" id="gxk"><button type="button" data-a="yt">%s<span>해설 영상</span></button>'
       '<button type="button" data-a="save">%s<span>저장</span></button>'
       '<div class="gxk-d"><button type="button" data-a="share" aria-haspopup="true">%s<span>공유</span></button><div class="gxk-m" hidden>'
       '<button type="button" data-s="native">휴대폰 공유</button><button type="button" data-s="kakao">카카오톡</button><button type="button" data-s="band">밴드</button>'
       '<button type="button" data-s="blog">네이버 블로그</button><button type="button" data-s="x">X</button><button type="button" data-s="fb">페이스북</button><button type="button" data-s="th">스레드</button>'
       '<button type="button" data-a="link">링크 복사</button><button type="button" data-i="a">앱 설치 · 안드로이드</button><button type="button" data-i="i">앱 설치 · 아이폰</button><button type="button" data-i="p">앱 설치 · PC</button></div></div>'
       '<button type="button" data-a="like">%s<span>좋아요</span></button>'
       '<span class="gxk-t" role="status" aria-live="polite"></span></div>') % (_ICO['yt'], _ICO['save'], _ICO['share'], _ICO['like'])


def _card(x, cur=False):
    return '<a class="gxc%s" href="%s"><i style="background:%s">%s</i><span><b>%s</b><small>%s%s</small></span></a>' % (
        ' cur' if cur else '', x['url'], x.get('col', '#4A4FB8'), x.get('ico', ''), x['title'], x.get('date', ''), ' · 지금 보는 회차' if cur else '')


def bottom(r, same_cards=None, same_title=None):
    fam = sorted([x for x in ROUNDS if x['fam'] == r.get('fam')], key=lambda x: -x['y'])
    same = same_cards if same_cards is not None else ''.join(_card(x, x['url'] == r['url']) for x in fam)
    tabs = [('공무원', [x for x in ROUNDS if x['cat'] == '공무원' and x['fam'] != r.get('fam')]), ('대입', [x for x in MORE if x['cat'] == '대입' and x['url'] != r['url']]),
            ('자격증', [x for x in MORE if x['cat'] == '자격증' and x['url'] != r['url']])]
    # 대입: 다른 대입 시험은 가장 최근 회차 하나씩 + 옛 모음 페이지, 대입 회차 페이지에서는 대입 탭을 맨 앞에
    _dl, _seen = [], set()
    for x in sorted([x for x in ROUNDS if x['cat'] == '대입' and x['fam'] != r.get('fam')], key=lambda x: -x['y']):
        if x['fam'] not in _seen:
            _seen.add(x['fam']); _dl.append(x)
    _nsr = r.get('fam', '').endswith(' 논술')  # 논술 회차 페이지: 다른 대학 논술 카드를 먼저
    tabs[1] = ('대입', sorted(_dl, key=lambda x: (not (_nsr and x['fam'].endswith(' 논술')), [f for f in _FAMO].index(x['fam']) if x['fam'] in _FAMO else 99)) + tabs[1][1])
    if r.get('cat') == '대입':
        tabs = [tabs[1], tabs[0], tabs[2]]
    tabs = [(n, it) for n, it in tabs if it]
    th =''.join('<button type="button" class="gxt%s" data-t="%d">%s <small>%d</small></button>' % (' on' if i == 0 else '', i, n, len(it)) for i, (n, it) in enumerate(tabs))
    tb = ''.join('<div class="gxl" data-t="%d"%s>%s</div>' % (i, '' if i == 0 else ' hidden', ''.join(_card(x) for x in it)) for i, (n, it) in enumerate(tabs))
    top = ('<section class="gxa gxs" id="gxa"><h2>%s</h2><div class="gxl gxl-p" data-per="6">%s</div><div class="gxpg"></div></section>' % (same_title or r.get('fam', '') + (' 다른 회차' if r.get('hn') else ' 다른 연도'), same)) if same else ''
    return top + ('<section class="gxa gxs"%s><h2>전체 기출 목록</h2>' % ('' if same else ' id="gxa"')) + ('<div class="gxts">%s</div>%s<div class="gxpg"></div>'
            '<p class="gxmore"><a href="/ipsi/">기출 첫 화면에서 더 보기 →</a></p></section>') % (th, tb)



SOFT = """<style id="gx-soft">
/* 기출 페이지 버튼: 저채도·작게 */
html body .gx-omr{background:#ECEDF4!important;color:#3E4260!important;border:1px solid #D6D8E5;font-weight:700!important;height:28px!important;padding:0 10px!important}
html body .gx-omr:hover{background:#E1E3EE!important}
html body .gx-full{background:#ECEDF4!important;color:#2F3352!important;border:1px solid #D6D8E5;min-height:44px!important;font-size:14.5px!important;font-weight:700!important;max-width:420px!important}
html body .gx-full:hover{background:#E1E3EE!important}
html body .gx-go{background:#E6E7EF!important;color:#3E4260!important}
html body .gx-map{background:#262A40!important;border-color:#262A40!important}
html body .gx-map .gx-go{background:#4A4E6A!important;color:#fff!important}
html body .gx-map .gx-st.on{background:#D9DBE6!important;border-color:#D9DBE6!important;color:#262A40!important}
html body .gx-st.on{background:#E6E7EF;border-color:#D6D8E5}
html body .gx-c.sel{outline-color:#8A8EAE!important}
html body .gx-v.on{border-color:#8A8EAE!important;background:#F1F2F7!important}
html body .gxn-s a.on,html body .gxn-s a:hover{color:#4E5380!important}
html body .gxn-c.on,html body .gxt.on,html body .gx-rk.on,html body .gl-tabs button.on,html body .gl-pg button.on{background:#5E6286!important;border-color:#5E6286!important;color:#fff!important}
html body .gxpg button.on{background:#5E6286!important;border-color:#5E6286!important}
html body .gl-chips button.on{background:#ECEDF4!important;border-color:#A3A6C0!important;color:#3E4260!important}
html body a.gxc:hover,html body a.gxc.cur{border-color:#A3A6C0!important}a.gxc.cur{background:#F1F2F7!important}
html body .gxmore a,html body details.gxd>summary:after{color:#5E6286!important}
html body .gl-i i{background:#6E72A0!important}
html body main h1{font-weight:600!important;letter-spacing:-.3px}html body main h1 b{font-weight:600!important}html body main h2{font-weight:600!important}html body main h3{font-weight:600!important}
html body a.omr-solve,html body .omr-solve{background:#ECEDF4!important;color:#3E4260!important;border:1px solid #D6D8E5!important;box-shadow:none!important;font-weight:700!important}
html body section#omr-dock{display:none!important}
html body #tool a.btn:not(.omr-solve),html body #timer .btn,html body #timer button.on,html body #timer .on{background:#5E6286!important;border-color:#5E6286!important;color:#fff!important;box-shadow:none!important}
html body #tool a.btn:not(.omr-solve){min-height:38px!important;font-size:14px!important;padding:0 14px!important}
html body .gx-map h3,html body .gx-map .gx-bh h3{color:#fff!important}
html body .gx-map .gx-ssel{width:auto!important;max-width:100%;display:inline-block;height:32px!important;min-height:32px!important;padding:0 30px 0 12px!important;background-color:#33384F!important;color:#fff!important;border:1px solid #4A4E6A!important;border-radius:16px!important;font-size:13px!important;margin:0 0 0 4px!important}
</style>"""

RCSS = r"""<style id="gxr-css">
section.hlrate,#hl-inst,.hl-dk-box,.hl-dk-fl,nav.hl-toc,.hl-toc{display:none!important}
.gxk{position:relative;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;align-items:center;margin:14px 0 4px;padding:10px 0;border-top:1px solid #E1E3F2;border-bottom:1px solid #E1E3F2}.gxk>button,.gxk-d>button{width:100%;justify-content:center}.gxk-t{grid-column:1/-1}.gxk-t:empty{display:none}
.gxk>button,.gxk-d>button{display:inline-flex;align-items:center;gap:4px;height:32px;padding:0 11px;border:1px solid #DCDDE8;border-radius:16px;background:#F7F7FA;color:#4A4E6A;font:inherit;font-size:13px;font-weight:600;cursor:pointer;white-space:nowrap}
.gxk svg{width:15px;height:15px;flex:none}.gxk button.on{background:#ECEDF4;border-color:#9A9EBA;color:#3E4260}
.gxk-d{position:relative}.gxk-m{position:absolute;left:0;top:44px;z-index:30;min-width:150px;background:#fff;border:1px solid #D3D6EC;border-radius:12px;box-shadow:0 10px 26px rgba(16,24,48,.16);padding:6px;display:flex;flex-direction:column}
.gxk-m[hidden]{display:none}.gxk-m button{border:0;background:none;text-align:left;padding:9px 10px;border-radius:8px;font:inherit;font-size:14px;color:#1B1E3A;cursor:pointer}.gxk-m button:hover{background:#F1F2FA}
.gxk-t{font-size:12.5px;color:#4E7F6E;font-weight:700}
@media(max-width:560px){.gxk>button span,.gxk-d>button span{font-size:12.5px}.gxk>button,.gxk-d>button{padding:0 9px;height:32px}.gxk-d .gxk-m{left:auto;right:0}}
.gxs h2{font-size:18px;margin:4px 0 10px}
.gxl{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:8px}.gxl[hidden]{display:none}
a.gxc{display:flex;gap:10px;align-items:center;padding:10px 12px;border:1px solid #E1E3F2;border-radius:12px;color:#1B1E3A;text-decoration:none;min-width:0}
a.gxc:hover{border-color:#4A4FB8}a.gxc.cur{background:#EEF0FF;border-color:#4A4FB8}
a.gxc i{flex:none;width:38px;height:38px;border-radius:10px;color:#fff;font-style:normal;font-size:12px;font-weight:800;display:grid;place-items:center}
a.gxc span{min-width:0}a.gxc b{display:block;font-size:14px;line-height:1.35;overflow-wrap:anywhere}a.gxc small{display:block;font-size:12px;color:#4D5480;margin-top:2px}
.gxts{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 10px}.gxt{height:34px;padding:0 14px;border:1px solid #D3D6EC;border-radius:17px;background:#fff;font:inherit;font-size:14px;cursor:pointer;color:#1B1E3A}.gxt small{color:#4D5480}.gxt.on{background:#1B1E3A;border-color:#1B1E3A;color:#fff}.gxt.on small{color:#C9CDE6}
.gxpg{display:flex;flex-wrap:wrap;justify-content:center;gap:4px;margin:12px 0 2px}.gxpg:empty{display:none}.gxpg button{min-width:34px;height:34px;border:1px solid #D3D6EC;border-radius:8px;background:#fff;font:inherit;font-size:14px;cursor:pointer;color:#1B1E3A}.gxpg button.on{background:#4A4FB8;border-color:#4A4FB8;color:#fff;font-weight:800}
.gxmore{margin:10px 0 0;font-size:14px}.gxmore a{color:#4A4FB8;font-weight:700}
details.gxd{border:1px solid #E1E3F2;border-radius:16px;background:#fff;margin:16px 0;padding:0 16px}
details.gxd>summary{cursor:pointer;list-style:none;padding:14px 0;font-size:16px;font-weight:800;color:#1B1E3A;display:flex;justify-content:space-between}details.gxd>summary::-webkit-details-marker{display:none}
details.gxd>summary:after{content:'펼치기 ▾';font-size:13px;color:#4A4FB8;font-weight:700}details.gxd[open]>summary:after{content:'접기 ▴'}
details.gxd>section{border:0!important;box-shadow:none!important;padding:0 0 10px!important;margin:0!important;background:none!important}
footer.hl-by{font-size:12.5px!important;padding:8px 0!important;margin:8px 0!important;background:none!important;border:0!important;box-shadow:none!important}
footer.hl-by *{font-size:12.5px!important;margin:0!important}footer.hl-by img,footer.hl-by svg{width:18px!important;height:18px!important;display:inline!important;vertical-align:middle}
</style>"""

NEWWIN = r"""<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.omr-solve');if(!a)return;e.preventDefault();e.stopImmediatePropagation();
var p=new URLSearchParams();p.set('embed','1');['n','c','t','key','name','pdf','secs','sa','pts'].forEach(function(k){if(a.dataset[k])p.set(k,a.dataset[k])});
var u='/ipsi/omr.html?'+p.toString(),w=window.open(u,'sgsolve','width='+Math.min(1400,screen.availWidth)+',height='+screen.availHeight);if(!w)location.href=u;else try{w.focus()}catch(_){}},true);</script>"""

RJS = r"""<script>(function(){
var T=document.querySelector('.gxk-t'),U=location.origin+location.pathname,TI=document.title.replace(/\s*[|·-]\s*홍라이프.*$/,'');
function say(m){if(!T)return;T.textContent=m;clearTimeout(say.t);say.t=setTimeout(function(){T.textContent=''},2600)}
function ls(k,v){try{if(v===undefined)return JSON.parse(localStorage.getItem(k)||'null');localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
var k=document.getElementById('gxk');if(k){
 var L=ls('gx_like')||{},S=ls('gx_save')||[];
 var bl=k.querySelector('[data-a=like]'),bs=k.querySelector('[data-a=save]');
 function paint(){bl.classList.toggle('on',!!L[U]);bl.querySelector('span').textContent='좋아요';var sv=S.some(function(x){return x.u===U});bs.classList.toggle('on',sv);bs.querySelector('span').textContent=sv?'저장됨':'저장'}
 paint();
 bl.onclick=function(){if(L[U])delete L[U];else{L[U]=1;}ls('gx_like',L);paint();say(L[U]?'좋아요를 눌렀어요':'좋아요를 취소했어요')};
 bs.onclick=function(){var i=-1;S.forEach(function(x,j){if(x.u===U)i=j});if(i>=0){S.splice(i,1);say('저장을 취소했어요')}else{S.unshift({u:U,t:TI,d:Date.now()});S=S.slice(0,50);say('저장했어요 · 기출 첫 화면 「내가 저장한 기출」에서 볼 수 있어요')}ls('gx_save',S);paint()};
 var yb=k.querySelector('[data-a=yt]');if(yb)yb.onclick=function(){var q=TI.split(/\s+[—–-]\s+/)[0].replace(/\s*·?\s*정답.*$/,'').replace(/\s*(기출|문제).*$/,'');window.open('https://www.youtube.com/results?search_query='+encodeURIComponent(q+' 해설'),'_blank','noopener')};
 k.querySelector('[data-a=link]').onclick=function(){var d=function(){say('링크를 복사했어요')};if(navigator.clipboard)navigator.clipboard.writeText(U).then(d,function(){prompt('링크',U)});else prompt('링크',U)};
 k.querySelectorAll('.gxk-d>button').forEach(function(b){b.onclick=function(e){e.stopPropagation();var m=b.nextElementSibling,o=m.hidden;k.querySelectorAll('.gxk-m').forEach(function(x){x.hidden=true});m.hidden=!o}});
 document.addEventListener('click',function(){k.querySelectorAll('.gxk-m').forEach(function(x){x.hidden=true})});
 var E=encodeURIComponent;
 k.querySelectorAll('[data-s]').forEach(function(b){b.onclick=function(){var s=b.dataset.s,w=function(u){window.open(u,'_blank','noopener,width=620,height=640')};
  var px=document.querySelector('.hl-dk-box [data-k="'+(s==='native'?'share':s)+'"]');if(px&&s!=='x'&&s!=='fb'){px.click();return}
  if(s==='native'||s==='kakao'){if(navigator.share){navigator.share({title:TI,url:U}).catch(function(){})}else{navigator.clipboard&&navigator.clipboard.writeText(U);say('링크를 복사했어요 · 카톡에 붙여 넣어 보내세요')}return}
  if(s==='band')w('https://band.us/plugin/share?body='+E(TI+'\n'+U)+'&route='+E(location.host));
  if(s==='blog')w('https://blog.naver.com/openapi/share?url='+E(U)+'&title='+E(TI));
  if(s==='x')w('https://twitter.com/intent/tweet?text='+E(TI)+'&url='+E(U));
  if(s==='fb')w('https://www.facebook.com/sharer/sharer.php?u='+E(U));
  if(s==='th')w('https://www.threads.net/intent/post?text='+E(TI+' '+U))}});
 k.querySelectorAll('[data-i]').forEach(function(b){b.onclick=function(){var x=document.querySelector('#hl-inst button.'+b.dataset.i);if(x){x.click();return}
  if(matchMedia('(display-mode: standalone)').matches){say('이미 앱으로 열려 있어요');return}
  say(b.dataset.i==='i'?'사파리 공유 버튼 → 홈 화면에 추가':'브라우저 메뉴(⋮) → 앱 설치 / 홈 화면에 추가')}})}
function pager(box,list,per){var it=[].slice.call(list.children),n=Math.ceil(it.length/per);box.innerHTML='';if(n<2){it.forEach(function(e){e.hidden=false});return}
 var cur=0;it.forEach(function(e,i){if(e.classList.contains('cur'))cur=Math.floor(i/per)});
 function go(p){it.forEach(function(e,i){e.hidden=Math.floor(i/per)!==p});box.querySelectorAll('button').forEach(function(b,i){b.classList.toggle('on',i===p)})}
 for(var i=0;i<n;i++){var b=document.createElement('button');b.type='button';b.textContent=i+1;(function(i){b.onclick=function(){go(i)}})(i);box.appendChild(b)}go(cur)}
document.querySelectorAll('section.gxs').forEach(function(sc){var pg=sc.querySelector('.gxpg'),ls_=sc.querySelectorAll('.gxl'),tb=sc.querySelectorAll('.gxt');
 function show(t){ls_.forEach(function(l,i){l.hidden=i!==t});tb.forEach(function(b,i){b.classList.toggle('on',i===t)});pager(pg,ls_[t],sc.querySelector('.gxl-p')?6:8)}
 tb.forEach(function(b,i){b.onclick=function(){show(i)}});show(0)});
})();</script>"""


UP = [('2028학년도 수능', '2027-11-18', '/ipsi/exam-calendar.html?t=su'), ('국가직 9급 필기', '2027-03-27', '/ipsi/exam-calendar.html?t=gong'),
      ('지방직 9급·교육청 필기', '2027-06-19', '/ipsi/exam-calendar.html?t=gong'), ('PSAT 심화', '2027-02-27', '/ipsi/exam-calendar.html?t=gong'),
      ('한능검 82회', '2027-02-13', '/ipsi/exam-calendar.html?t=cert'), ('한능검 83회', '2027-05-23', '/ipsi/exam-calendar.html?t=cert')]
UP.sort(key=lambda x: x[1])
ASIDE = ('<aside class="gxh-a"><h3>📅 다가오는 시험</h3><div id="gxh-up">%s</div>'
         '<h3>⭐ 바로 풀 수 있는 기출</h3><div>%s</div></aside>'
         '<script>(function(){var t=new Date();t.setHours(0,0,0,0);document.querySelectorAll("#gxh-up a").forEach(function(a){var d=Math.round((new Date(a.dataset.d+"T00:00:00")-t)/864e5);'
         'if(d<0)a.remove();else a.querySelector("em").textContent=d?"D-"+d:"D-day"})})();</script>') % (
    ''.join('<a href="%s" data-d="%s"><span>%s <small style="color:#4D5480">%s</small></span><em></em></a>' % (u, d, n, d[5:].replace('-', '.')) for n, d, u in UP),
    ''.join('<a href="%s"><span>%s</span></a>' % (x['url'], x['title']) for x in ROUNDS))


HUBCSS = '''<style>#gx-calc .note{margin:-4px 0 4px}#gx-calc .tlist{display:block!important;margin:0;padding:0;list-style:none}#gx-calc li{margin:0!important;padding:0!important;background:none!important;box-shadow:none!important;border:0!important;min-height:0!important}
#gx-calc li a{display:block!important;padding:10px 2px!important;border-top:1px dashed #D3D6EC;border-radius:0!important;background:none!important;box-shadow:none!important;min-height:0!important;color:#1B1E3A}
#gx-calc .th,#gx-calc .pg,#gx-calc li span{display:none!important}#gx-calc li b{font-size:14.5px;font-weight:700}#gx-calc h2 small{display:none}</style>'''


# 과목별 목록(/ipsi/?k=과목)이 법령 과목이면 위쪽에 '이 과목 자주 나온 조문 보기' 한 줄 → /ipsi/g/law.html#tab=<과목>
LAWLINK = ('<p class="gx-lawk" id="gx-lawk" hidden style="margin:0 0 12px;font-size:14.5px"><a href="/ipsi/g/law.html" style="color:#3A36A0;font-weight:500">⚖ 이 과목 자주 나온 조문 보기 →</a></p>'
           '<script>(function(){var k=new URLSearchParams(location.search).get("k")||"",M={"헌법":"헌법","행정법":"행정법","형법":"형사법","형사소송법":"형사법","세법":"세법","소방":"소방","교정학":"교정학",'
           '"지방자치":"지방자치","행정학":"행정학","보건행정":"보건행정","사회복지":"사회복지법제","공인중개사":"부동산","노무사":"노동법","관세사":"세법","세무사":"세법","경비지도사":"경비업법","경찰":"경찰학"};'
           'var t=M[k];if(!t)return;var p=document.getElementById("gx-lawk");p.querySelector("a").href="/ipsi/g/law.html#tab="+encodeURIComponent(t);p.hidden=false})()</script>')


def hub_extra():
    items = sorted(ROUNDS + MORE, key=lambda x: -x['y'])
    li = ''.join('<a class="gxh-i" href="%s" data-y="%d" data-c="%s" data-k="%s"><i style="background:%s">%s</i><span><b>%s</b>%s<small>%s</small></span></a>' % (
        x['url'], x['y'], x['cat'], html.escape(x['title'] + ' ' + x.get('subs', '') + ' ' + x.get('fam', '') + ' ' + x.get('jik', ''), quote=True), x['col'], x['ico'], x['title'], ' <em>%s</em>' % x.get('go', '▶ 바로 풀기') if x in ROUNDS else '', x['date']) for x in items)
    new = ROUNDS[0]
    return ('''<style>.gxh-b{display:block;margin:0 0 12px;padding:14px 16px;border-radius:14px;background:linear-gradient(120deg,#DFE5FF,#EFE7FF);color:#1B1E3A;text-decoration:none;font-size:14.5px}
.gxh-t{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin:0 0 4px}.gxh-t button{min-height:34px;padding:0 12px;border:1px solid #C9CDE6;border-radius:8px;background:#fff;font:inherit;font-size:13.5px;color:#1B1E3A;cursor:pointer}.gxh-t button.on{background:#1B1E3A;color:#fff;border-color:#1B1E3A}
.gxh-i{display:flex;gap:12px;align-items:center;padding:11px 2px;border-bottom:1px solid #ECEEF8;text-decoration:none;color:#1B1E3A}
.gxh-i i{flex:none;width:42px;height:42px;border-radius:10px;color:#fff;font-style:normal;font-weight:800;font-size:12.5px;display:flex;align-items:center;justify-content:center}
.gxh-i span{min-width:0;font-size:14.5px;line-height:1.4}.gxh-i b{font-weight:700}.gxh-i em{font-style:normal;font-size:12px;font-weight:800;color:#2F8F72}.gxh-i small{display:block;font-size:12px;color:#4D5480}
.gxh-w{display:grid;gap:14px}.gxh-w>section{margin:0}
.gxh-a{border:1px solid #E1E3F2;border-radius:16px;background:#fff;padding:12px 14px}.gxh-a h3{margin:2px 0 6px;font-size:15px}.gxh-a h3+div,.gxh-a>div{margin-bottom:12px}
.gxh-a a{display:flex;justify-content:space-between;gap:8px;padding:8px 0;border-top:1px dashed #D3D6EC;color:#1B1E3A;text-decoration:none;font-size:14px}.gxh-a a em{font-style:normal;font-weight:800;color:#B4234A;white-space:nowrap}
.gxh-none{display:none;padding:12px 0;font-size:14px;color:#4D5480}
.gxh-pg{display:flex;gap:4px;justify-content:center;align-items:center;flex-wrap:wrap;margin:14px 0 4px}.gxh-pg button{min-width:36px;height:36px;padding:0 8px;border:1px solid #C9CDE6;border-radius:8px;background:#fff;font:inherit;font-size:14px;cursor:pointer;color:#1B1E3A}.gxh-pg button.on{background:#1B1E3A;color:#fff;border-color:#1B1E3A}.gxh-pg span{color:#8A90B4;padding:0 2px}
#gx-list.hl-rv{opacity:1!important;transform:none!important}</style>'''
            '<div class="gxh-w"><section class="card" id="gx-list"><a class="gxh-b" href="%s"><b>새로 올라온 기출</b> · %s ▶</a>'
            '<div class="gxh-t"><button type="button" class="on" data-f="">전체</button><button type="button" data-f="공무원">공무원</button>'
            '<button type="button" data-f="임용">임용고사</button><button type="button" data-f="자격증">자격증</button><button type="button" data-f="대입">대입</button><span style="flex:1"></span>'
            '<span class="gxh-yl" style="font-size:13px;color:#4D5480"></span></div><div class="gxh-l">%s</div><p class="gxh-none">이 기출은 지금 공식 사이트에서 문제·정답을 받아 정리하는 중이에요. 준비되면 여기에 바로 풀기로 올라와요.</p><nav class="gxh-pg" aria-label="기출 목록 쪽"></nav></section>'
            '%s</div>'
            '<script>(function(){var s=document.getElementById("gx-list"),y=(location.search.match(/[?&]y=(\\d{4})/)||[])[1]||"",kw=decodeURIComponent((location.search.match(/[?&]k=([^&#]+)/)||[])[1]||""),f="",pg=1,PER=30,A=[].slice.call(s.querySelectorAll(".gxh-i")),P=s.querySelector(".gxh-pg");'
            'function btn(t,p,on,lb){return \'<button type="button" data-p="\'+p+\'"\'+(on?\' class="on" aria-current="page"\':"")+(lb?\' aria-label="\'+lb+\'"\':"")+">"+t+"</button>"}'
            'function go(sc){var M=A.filter(function(a){return(!f||a.dataset.c===f)&&(!y||a.dataset.y===y)&&(!kw||a.dataset.k.indexOf(kw)>=0)}),N=Math.max(1,Math.ceil(M.length/PER));if(pg>N)pg=N;'
            'A.forEach(function(a){a.style.display="none"});M.slice((pg-1)*PER,pg*PER).forEach(function(a){a.style.display=""});'
            's.querySelector(".gxh-none").style.display=M.length?"none":"block";s.querySelector(".gxh-yl").textContent=(kw?"‘"+kw+"’ 기출":y?y+"년 기출":"최신순")+(M.length?" · "+M.length.toLocaleString()+"개":"");'
            'var h="";if(N>1){if(pg>1)h+=btn("‹ 이전",pg-1,0,"이전 쪽");var L=[1,N];for(var k=pg-2;k<=pg+2;k++)if(k>1&&k<N)L.push(k);L.sort(function(a,b){return a-b});var last=0;L.forEach(function(k){if(k===last)return;if(k-last>1)h+="<span>…</span>";h+=btn(k,k,k===pg,k+"쪽");last=k});if(pg<N)h+=btn("다음 ›",pg+1,0,"다음 쪽")}P.innerHTML=h;'
            'if(sc){var t=s.getBoundingClientRect().top+scrollY-70;scrollTo({top:t,behavior:"smooth"})}}'
            'P.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;pg=+b.dataset.p;go(1)});'
            's.querySelectorAll(".gxh-t button").forEach(function(b){b.addEventListener("click",function(){f=b.dataset.f;pg=1;s.querySelectorAll(".gxh-t button").forEach(function(o){o.classList.toggle("on",o===b)});go()})});go();'
            'document.querySelectorAll("#gxn .gxn-s a").forEach(function(a){var h=decodeURIComponent(a.getAttribute("href"));if((y&&h.indexOf("y="+y+"#")>=0)||(kw&&h.indexOf("k="+kw+"#")>=0))a.classList.add("on")});})();</script>'
            % (new['url'], new['title'], li, ''))   # 오른쪽 칸은 기출 사이드바(#gxsb)가 대신함 (2026-12-20)


# 기출 사이드바 (2026-12-20): PC는 본문 오른쪽, 휴대폰은 본문 아래 + 본문 위 기능 칩 줄. 내용은 /assets/gx/sb.js 가 그린다
def _gxv():
    import hashlib
    h = hashlib.md5()
    for f in ('sb.js', 'gx.css', 'sb.json'):
        try:
            h.update(open(os.path.join(root, 'assets', 'gx', f), 'rb').read())
        except Exception:
            pass
    return h.hexdigest()[:8]
GXV = _gxv()
_SLC = {}
for _x in ROUNDS:
    if _x['url'].startswith('/ipsi/g/'):
        _SLC.setdefault(_x['url'].split('/')[3].split('.')[0], _x['cat'])
def _gx_cat(url):
    if url == '/ipsi/g/imyong.html':
        return '임용'
    if url.startswith('/ipsi/gichul/') or url in ('/ipsi/gumjeong-gichul.html', '/ipsi/g/nonsul.html'):
        return '대입'
    if url in ('/ipsi/hanneung-gichul.html', '/ipsi/jagyeok-gichul.html'):
        return '자격증'
    m = re.match(r'/ipsi/g/([^/.]+)', url)
    return _SLC.get(m.group(1), '공무원') if m else '공무원'
# OMR 표현: '칠하다' 대신 '마킹하다' (2026-12-20 사용자 요청) — 정해진 문구만 바꿈(미술 문제 내용 등은 건드리지 않음)
_MARK = [('다 칠하면', '다 마킹하면'), ('답을 칠하고', '답을 마킹하고'), ('②=×로 칠해요', '②=×로 마킹해요'), ('칠한 문항', '마킹한 문항'),
         ('마지막 칸까지 칠하면', '마지막 칸까지 마킹하면'), ('마지막 칸까지 칠했어요', '마지막 칸까지 마킹했어요'), ('칠한 답', '마킹한 답')]


def mark(s):
    for a, b in _MARK:
        s = s.replace(a, b)
    return s


def sidebar(s, url):
    s = mark(s)
    if 'id="gxsb"' in s or not (url == '/ipsi/' or url.startswith('/ipsi/g/') or url.startswith('/ipsi/gichul/') or url.endswith('-gichul.html')):
        return s
    i = s.find('id="gxn"')
    j = s.find('</script>', i) + len('</script>') if i > 0 else -1
    k = s.rfind('</main>')
    if j < len('</script>') or k < j:
        return s
    s = s[:j] + '<nav class="gxsb-c" id="gxsb-c" aria-label="기출 도구"></nav><div class="gxsb-w"><div class="gxsb-m">' + s[j:k] + \
        '</div><aside class="gxsb" id="gxsb" aria-label="기출 사이드바" data-cat="%s" data-v="%s"></aside></div>' % (_gx_cat(url), GXV) + s[k:]
    s = re.sub(r'<main class="([^"]*)"', lambda m: '<main class="%s gxsb-on"' % m.group(1), s, count=1)
    if '/assets/gx/gx.css' not in s:
        s = s.replace('</head>', '<link rel="stylesheet" href="/assets/gx/gx.css?v=%s">\n</head>' % GXV, 1)
    return s.replace('</body>', '<script src="/assets/gx/sb.js?v=%s" defer></script>\n</body>' % GXV, 1)


n = 0
base = os.path.join(root, 'ipsi')
for dp, _, fs in os.walk(base):
    for f in fs:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        rel = '/' + os.path.relpath(p, root).replace(os.sep, '/')
        if rel in ('/ipsi/omr.html', '/ipsi/nonsul.html'):  # 새 창(풀기·답안 쓰기)에는 기출 메뉴를 붙이지 않는다
            continue
        url = rel[:-len('index.html')] if rel.endswith('/index.html') else rel
        s = open(p, encoding='utf-8').read()
        if 'id="gxn"' in s:
            continue
        m = re.search(r'<main[^>]*>\s*', s)
        if not m:
            continue
        add = nav(url)
        if url == '/ipsi/':
            add += hub_extra()
            add += LAWLINK  # 과목별(?k=헌법 등) 목록 위: 법령검색 해당 탭 링크 (2026-12-20)
            # 공기출처럼: 큰 머리말·중복 카드 묶음 빼고, 계산기는 짧은 목록으로
            s = re.sub(r'<section class="card gx-grp[^"]*" id="gx-(?:gong|dae|cert|etc|calc)">.*?</section>\n?', '', s, flags=re.S)
            s = re.sub(r'<li[^>]*><a href="/ipsi/omr\.html".*?</li>', '', s, flags=re.S)
            extra = ''.join('<li><a href="%s"><b>%s</b></a></li>' % (u, t) for u, t in [
                ('/ipsi/imyong.html', '교원임용 선발·경쟁률·합격선'), ('/ipsi/hanneung.html', '한국사능력검정 급수 기준'),
                ('/ipsi/gumjeong.html', '검정고시 합격 계산'), ('/ipsi/gongmuwon/', '공무원 기출 PDF 받는 곳'), ('/ipsi/jagyeok/', '국가기술자격 기출 PDF')])
            s = re.sub(r'(<section class="card gx-grp[^"]*" id="gx-calc"><h2>)입시 계산기(.*?)</ul>', lambda mm: mm.group(1) + '입시 계산기·시험 정보' + mm.group(2) + extra + '</ul>', s, count=1, flags=re.S)
            hm = re.search(r'<header class="top hub">.*?</header>', s, re.S)
            if hm:
                hd = hm.group(0)
                s = s[:hm.start()] + s[hm.end():]
                m = re.search(r'<main[^>]*>\s*', s)
                add = hd + HUBCSS + add
            add += ('<section class="gxa" id="gx-saved" hidden><h2>⭐ 내가 저장한 기출</h2><div class="gxl"></div></section>'
                    '<script>(function(){try{var S=JSON.parse(localStorage.getItem("gx_save")||"[]");if(!S.length)return;var b=document.getElementById("gx-saved");'
                    'b.querySelector(".gxl").innerHTML=S.slice(0,12).map(function(x){var a=document.createElement("a");a.className="gxc";a.href=x.u;a.textContent=x.t;return a.outerHTML}).join("");b.hidden=false}catch(e){}})()</script>'
                    '<style>#gx-saved .gxl{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:8px}#gx-saved a.gxc{display:block;padding:10px 12px;border:1px solid #E1E3F2;border-radius:12px;color:#1B1E3A;text-decoration:none;font-size:14px;font-weight:700}</style>')
        oc = _old_cards(url)
        if oc:  # 옛 대입 기출 주소: 맨 위에 새 형식(공무원 기출과 같은) 페이지 카드
            add += ('<section class="gxa gxs" id="gx-newfmt"><h2>%s</h2><div class="gxl">%s</div></section>' % (
                '이 학년도 바로 풀기 (새 기출 페이지)' if url.endswith('.html') and '-20' in url else '새 기출 페이지 · 회차별 바로 풀기' if 'hanneung' in url else '새 기출 페이지 · 연도별 바로 풀기', ''.join(_card(x) for x in oc)))
        s = s[:m.end()] + add + s[m.end():]
        if oc and 'id="gxr-css"' not in s:  # 카드 모양(.gxc) — m 위치를 쓴 뒤에 넣는다
            s = s.replace('</head>', RCSS + '</head>', 1)
        # 기출 페이지에서 앱 설치하면 기출 메인(/ipsi/)으로 열리게
        s = re.sub(r'href="/app/m/[^"]+\.webmanifest"', 'href="/app/m/ipsi.webmanifest"', s)
        if '</head>' in s and 'id="gxn-css"' not in s:
            s = s.replace('</head>', CSS + '</head>', 1)
        if url.startswith('/ipsi/g/') and 'id="gx-soft"' not in s:
            s = s.replace('</head>', SOFT + '</head>', 1)
        r = next((x for x in ROUNDS if x['url'] == url), None)
        if r and 'id="gxa"' not in s:
            s = re.sub(r'<nav class="card hl-toc".*?</nav>\s*', '', s, flags=re.S)
            gi = s.find('<div class="gx-p"')
            if gi > 0 and 'id="gxk"' not in s:
                s = s[:gi] + ACT + s[gi:]
            gm = re.search(r'<section class="card guide">.*?</section>\s*(<section class="card faq">.*?</section>)?', s, re.S)
            if gm:
                s = s[:gm.start()] + '<details class="gxd"><summary>시험 안내 · 자주 묻는 질문</summary>' + gm.group(0) + '</details>' + s[gm.end():]
            s = re.sub(r'<section class="card rel">.*?</section>\s*', '', s, count=1, flags=re.S)
            k = s.find('<details class="gxd"')
            if k < 0:
                k = s.rfind('</main>')
            s = s[:k] + bottom(r) + s[k:]
            s = s.replace('</head>', RCSS + '</head>', 1).replace('</body>', RJS + '</body>', 1)
        mo = next((x for x in MORE if x['url'] == url), None)
        if not r and 'id="gxa"' not in s and (mo or re.match(r'/ipsi/gichul/suneung-\d{4}\.html$', url)) and 'omr-solve' in s:
            s = re.sub(r'<nav class="card hl-toc".*?</nav>\s*', '', s, flags=re.S)
            s = re.sub(r'<section class="card rel">.*?</section>\s*', '', s, flags=re.S)
            s = re.sub(r'<section class="card"><nav class="gc-nav".*?</nav></section>\s*', '', s, flags=re.S)
            secs = list(re.finditer(r'<section class="card(?: guide| faq)?"[^>]*>(?:(?!</section>).)*?<h2>[^<]*(?:자세히 알아보기|자주 묻는 질문|이렇게 활용|시험 체제)[^<]*</h2>.*?</section>\s*', s, re.S))
            moved = ''.join(m.group(0) for m in secs)
            for m in reversed(secs):
                s = s[:m.start()] + s[m.end():]
            fm = re.search(r'<section class="card[^"]*" id="tool">', s) or re.search(r'<section class="card"><h2>\d{4}학년도 문제지·정답표</h2>', s)
            if fm:
                e = s.find('</section>', fm.end()) + len('</section>')
                s = s[:e] + ACT + s[e:]
            same, st = None, None
            if url.startswith('/ipsi/gichul/suneung-'):
                yrs = sorted([int(f[8:12]) for f in os.listdir(os.path.join(root, 'ipsi', 'gichul')) if re.match(r'suneung-\d{4}\.html$', f)], reverse=True)
                same = ''.join(_card(dict(url='/ipsi/gichul/suneung-%d.html' % y, title='%d학년도 수능·6월·9월 모의평가' % y, date='평가원 공식', ico='수능', col='#4E5370'),
                                     url.endswith('%d.html' % y)) for y in yrs)
                st = '수능·모의평가 다른 학년도'
            k = s.rfind('</main>')
            s = s[:k] + bottom(dict(url=mo['url'] if mo else '/ipsi/gichul/', fam=''), same, st) + (
                '<details class="gxd"><summary>시험 안내 · 자주 묻는 질문</summary>' + moved + '</details>' if moved else '') + s[k:]
            if 'id="gx-soft"' not in s:
                s = s.replace('</head>', SOFT + '</head>', 1)
            s = s.replace('</head>', RCSS + '</head>', 1).replace('</body>', RJS + NEWWIN + '</body>', 1)
        s = sidebar(s, url)
        open(p, 'w', encoding='utf-8').write(s)
        n += 1
print('gichul nav: %d pages' % n)


# 검정고시 (2026-12-20): 평가원 문제지를 우리 저장소(gichul-gong)에 올리고 /ipsi/g/gumjeong-*.html 로 옮김.
# 바깥(평가원) 링크만 걸던 옛 페이지(/ipsi/gumjeong-gichul.html, /ipsi/gumjung/)는 새 페이지로 넘기고, 사이트 안 링크·검색 목록·사이트맵도 새 주소로.
if os.path.exists(os.path.join(root, 'ipsi', 'g', 'gumjeong-go.html')):
    GJ = {'/ipsi/gumjeong-gichul.html': '/ipsi/g/gumjeong-go.html', '/ipsi/gumjung/': '/ipsi/g/gumjeong-go.html',
          '/ipsi/gumjung/index.html': '/ipsi/g/gumjeong-go.html', '/ipsi/gumjung/gojol.html': '/ipsi/g/gumjeong-go.html',
          '/ipsi/gumjung/jungjol.html': '/ipsi/g/gumjeong-jung.html', '/ipsi/gumjung/chojol.html': '/ipsi/g/gumjeong-cho.html'}
    _gre = re.compile(r'(href="|"u":\s*"|<loc>https://honglife\.co\.kr)(%s)(?=["<#?])' % '|'.join(re.escape(k) for k in sorted(GJ, key=len, reverse=True)))
    STUB = ('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow">'
            '<link rel="canonical" href="https://honglife.co.kr%s"><meta http-equiv="refresh" content="0;url=%s"><title>검정고시 기출 — 홍라이프 도구</title>'
            '<script>location.replace(%r+location.hash)</script></head><body><p><a href="%s">검정고시 기출 (고졸·중졸·초졸) 바로 가기</a></p></body></html>')
    ng = 0
    for old, new in GJ.items():
        fp = os.path.join(root, old.lstrip('/'))
        if old.endswith('/'):
            continue
        if os.path.exists(fp):
            open(fp, 'w', encoding='utf-8').write(STUB % (new, new, new, new)); ng += 1
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith(('.html', '.json', '.xml')):
                continue
            p = os.path.join(dp, f)
            try:
                s = open(p, encoding='utf-8').read()
            except Exception:
                continue
            if '/ipsi/gumj' not in s:
                continue
            if f == 'sitemap.xml':
                s2 = re.sub(r'\s*<url>\s*<loc>https://honglife\.co\.kr/ipsi/(gumjeong-gichul\.html|gumjung/[^<]*)</loc>.*?</url>', '', s, flags=re.S)
            elif 'http-equiv="refresh"' in s[:600]:
                continue
            else:
                s2 = _gre.sub(lambda m: m.group(1) + GJ[m.group(2)], s)
            if s2 != s:
                open(p, 'w', encoding='utf-8').write(s2); ng += 1
    print('gumjeong: old pages → /ipsi/g/gumjeong-*.html, %d files' % ng)
