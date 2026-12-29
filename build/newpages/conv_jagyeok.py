#!/usr/bin/env python3
"""자격증(큐넷) 기출 9종목(+2026-12-29 추가 26종목) → 공무원 기출과 같은 형식(/ipsi/g/<slug>.html 목록 + /ipsi/g/<slug>/<연도>.html 회차) (2026-12-20)
입력(읽기만): build/exams/data/jagyeok_solve.json · jagyeok_solve_meta.json · jagyeok_keys.json
출력: data/gosi/<slug>_catalog.json, data/gosi/ans/<slug>_<y>.json  →  gen_gichul_exam.run()/run_list()
      + overlay/ipsi/jagyeok-gichul.html 위에 종목별 목록 카드(#jg-new)
PDF는 옮기지 않음: ans json "pdf": {과목: "/gichul-gong5|7/q/<fileSeq>_<n>.pdf"}, "dap": "" (공식 정답 PDF 없음 → 줄 숨김)
과목 = 같은 시험의 차수·교시·선택과목(meta part). 같은 해 다른 회차(제15회 추가)는 slug 분리.
데이터가 늘면 다시 실행만: python3 build/newpages/conv_jagyeok.py  (그다음 patch_gichul_nav.py 는 배포 때처럼)"""
import collections, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_gichul_exam as GE

ROOT = GE.ROOT
DD = os.path.join(ROOT, 'build', 'exams', 'data')
HOME = '/home/claude'
SRC = '한국산업인력공단 큐넷 「기출문제」 게시판 공식 문제지·「최종정답」 (공공누리 제1유형)'

# q(큐넷 종목명) → slug, EXAMS 항목
X = collections.OrderedDict([
  ('공인중개사', ('junggaesa', dict(name='공인중개사', long='공인중개사 자격', ico='중개', subj='부동산학개론·민법·공인중개사법령·부동산공법·부동산공시법령·부동산세법',
      ov='1차는 부동산학개론·민법 및 민사특별법, 2차는 공인중개사법령 및 중개실무·부동산공법(1교시)과 부동산공시법령 및 부동산세법(2교시)이에요. 한 과목은 40문항·5지선다예요. 예전 2차는 3과목을 한 교시에 봤어요.'))),
  ('감정평가사', ('gamjeong', dict(name='감정평가사 1차', long='감정평가사 제1차', ico='감평', subj='민법·경제학원론·부동산학원론·감정평가관계법규·회계학',
      ov='1차는 1교시 민법·경제학원론·부동산학원론, 2교시 감정평가관계법규·회계학이에요. 한 과목은 40문항·5지선다예요. 영어는 공인영어성적으로 대신해요.'))),
  ('경비지도사', ('gyeongbi', dict(name='경비지도사', long='경비지도사', ico='경비', subj='법학개론·민간경비론·경비업법·경호학·범죄학·소방학·기계경비개론',
      ov='1차는 법학개론·민간경비론(일반·기계 공통), 2차는 경비업법(청원경찰법 포함)과 선택 1과목(일반경비: 경호학·범죄학·소방학, 기계경비: 기계경비개론·기계경비기획 및 설계)이에요. 한 과목은 40문항·4지선다예요.'))),
  ('관세사', ('gwanse', dict(name='관세사 1차', long='관세사 제1차', ico='관세', subj='관세법개론·무역영어·내국소비세법·회계학',
      ov='1차는 1교시 관세법개론·무역영어, 2교시 내국소비세법·회계학이에요. 한 과목은 40문항·5지선다예요. 2020년까지는 4과목을 한 교시에 봤어요. 2009~2020년 문제지는 큐넷이 한 파일로 묶어 올린 것을 연도별로 나눴어요.'))),
  ('공인노무사', ('nomusa', dict(name='공인노무사 1차', long='공인노무사 제1차', ico='노무', subj='노동법·민법·사회보험법·경영학개론·경제학원론',
      ov='1차는 노동법(1)·노동법(2)·민법·사회보험법과 선택 1과목(경영학개론·경제학원론 중)이에요. 5지선다이고, 예전에는 한 과목 25문항을 한 교시에, 최근에는 40문항씩 두 교시로 나눠 봐요.'))),
  ('세무사', ('semusa', dict(name='세무사 1차', long='세무사 제1차', ico='세무', subj='재정학·세법학개론·회계학개론·민법·상법·행정소송법',
      ov='1차는 1교시 재정학·세법학개론, 2교시 회계학개론과 선택 1과목(민법·상법·행정소송법 중)이에요. 한 과목은 40문항·5지선다예요. 영어는 공인영어성적으로 대신해요.'))),
  ('변리사', ('byeonrisa', dict(name='변리사 1차', long='변리사 제1차', ico='변리', subj='산업재산권법·민법개론·자연과학개론',
      ov='1차는 1교시 산업재산권법, 2교시 민법개론, 3교시 자연과학개론이에요. 한 과목은 40문항·5지선다예요. 영어는 공인영어성적으로 대신해요.'))),
  ('주택관리사보', ('jutaek', dict(name='주택관리사보 1차', long='주택관리사보 제1차', ico='주택', subj='회계원리·공동주택시설개론·민법',
      ov='1차는 1교시 회계원리·공동주택시설개론, 2교시 민법이에요. 한 과목은 40문항·5지선다예요.'))),
  ('사회복지사1급', ('sabok1', dict(name='사회복지사1급', long='사회복지사 1급', ico='사복', subj='인간행동과 사회환경·사회복지조사론·사회복지실천론·사회복지정책론·사회복지법제론 등',
      ov='1교시 사회복지기초(인간행동과 사회환경·사회복지조사론), 2교시 사회복지실천(사회복지실천론·실천기술론·지역사회복지론), 3교시 사회복지정책과 제도(사회복지정책론·행정론·법제론)를 봐요. 한 과목은 25문항·5지선다예요.'))),
])

# 추가 26종목 (2026-12-29, 큐넷 기출 게시판 1차 객관식만) — slug는 /ipsi/jagyeok/ 목록 페이지(gen_exams_more.QSLUG)와 같게
def _x(q, sl, name, long, ico, subj, ov):
    X[q] = (sl, dict(name=name, long=long, ico=ico, subj=subj, ov=ov))
_x('가맹거래사', 'gamaeng', '가맹거래사', '가맹거래사 제1차', '가맹', '경제법·민법·경영학',
   '1차는 경제법·민법·경영학 3과목을 한 교시(120분)에 봐요. 한 과목은 40문항·5지선다예요. 영어는 공인영어성적으로 대신하고, 2차는 논술형이라 여기엔 넣지 않았어요.')
_x('소방안전교육사', 'sobang-anjeon-gyoyuk', '소방안전교육사', '소방안전교육사 제1차', '소교', '소방학개론·구급 및 응급처치론·재난관리론·교육학개론',
   '1차는 소방학개론·구급 및 응급처치론·재난관리론·교육학개론 4과목 중 3과목을 골라 75분 동안 풀어요. 한 과목은 25문항이에요. 문제지에는 4과목 100문항이 다 들어 있어요.')
_x('소방시설관리사', 'sobang-gwanri', '소방시설관리사', '소방시설관리사 제1차', '소관', '소방안전관리론·소방수리학·소방관련법령·위험물·소방시설의 구조원리',
   '1차는 5과목을 한 교시(125분)에 봐요. 한 과목은 25문항·4지선다예요. 2차는 논술형이라 여기엔 넣지 않았어요.')
_x('박물관 및 미술관 준학예사', 'junhakye', '준학예사', '박물관 및 미술관 준학예사', '학예', '박물관학',
   '2교시 공통과목 박물관학은 40문항·4지선다 객관식이에요. 1교시 선택과목은 논술형이라 여기엔 넣지 않았어요.')
_x('한국어교육능력검정시험', 'hangugeo-gyoyuk', '한국어교육능력검정', '한국어교육능력검정시험', '한교', '한국어학·일반언어학 및 응용언어학',
   '1교시는 한국어학 60문항과 일반언어학 및 응용언어학 20문항, 모두 80문항·4지선다예요. 2교시는 주관식 문항이 섞여 있어 여기엔 넣지 않았어요.')
_x('관광통역안내사', 'gwangwang-tongyeok', '관광통역안내사', '관광통역안내사 제1차', '관통', '국사·관광자원해설·관광법규·관광학개론',
   '1차는 국사·관광자원해설·관광법규·관광학개론 4과목, 한 과목 25문항·4지선다예요. 2022년까지는 1교시(국사·관광자원해설)와 2교시(관광법규·관광학개론)로 나눠 봤어요.')
_x('호텔관리사', 'hotel-gwanri', '호텔관리사', '호텔관리사 제1차', '호관', '관광법규·관광학개론·호텔관리론',
   '1차는 관광법규·관광학개론·호텔관리론 3과목, 한 과목 25문항·4지선다로 75분 동안 봐요.')
_x('호텔경영사', 'hotel-gyeongyeong', '호텔경영사', '호텔경영사 제1차', '호경', '관광법규·호텔회계론·호텔인사 및 조직관리론·호텔마케팅론',
   '1차는 관광법규·호텔회계론·호텔인사 및 조직관리론·호텔마케팅론 4과목, 한 과목 25문항·4지선다로 100분 동안 봐요.')
_x('국내여행안내사', 'gungnae-yeohaeng', '국내여행안내사', '국내여행안내사 제1차', '국내', '국사·관광자원해설·관광법규·관광학개론',
   '1차는 국사 15문항·관광자원해설 10문항·관광법규 10문항·관광학개론 15문항, 모두 50문항·4지선다예요.')
_x('호텔서비스사', 'hotel-service', '호텔서비스사', '호텔서비스사 제1차', '호서', '관광법규·호텔실무',
   '1차는 관광법규 15문항과 호텔실무 35문항, 모두 50문항·4지선다예요.')
_x('국가유산수리기술자', 'gukgayusan-gisul', '국가유산수리기술자', '국가유산수리기술자(문화재수리기술자) 1교시', '유산', '국가유산관련법령·한국건축사·화학·토양학·조경사',
   '1교시는 국가유산(문화재)관련법령과 종목별 전공 1과목(보수·단청·실측설계는 한국건축사, 보존과학은 화학, 식물보호는 토양학, 조경은 조경사)을 봐요. 한 과목은 25문항·4지선다예요. 2019년까지는 한국사도 함께 봤어요. 2·3교시는 주관식이라 넣지 않았어요.')
_x('농산물품질관리사', 'nongsanmul-pumjil', '농산물품질관리사', '농산물품질관리사 제1차', '농산', '농산물품질관리 관계법령·원예작물학·수확 후 품질관리론·농산물유통론',
   '1차는 4과목, 한 과목 25문항·4지선다예요. 2차는 서술형이라 여기엔 넣지 않았어요.')
_x('경매사', 'gyeongmae', '경매사', '경매사 제1차', '경매', '농수산물 유통 및 가격안정에 관한 법률·상품성 평가·농수산물 유통론',
   '1차는 농수산물 유통 및 가격안정에 관한 법률, 부류별 상품성 평가(청과·수산·양곡·축산·화훼·약용), 농수산물 유통론 3과목이에요. 한 과목은 25문항·4지선다예요.')
_x('경영지도사', 'gyeongyeong-jido', '경영지도사', '경영지도사 제1차', '경지', '중소기업관계법령·회계학개론·경영학·기업진단론·조사방법론',
   '1차는 중소기업관계법령·회계학개론·경영학·기업진단론·조사방법론 5과목, 한 과목 25문항·5지선다예요. 예전에는 1·2교시로 나눠 봤고, 2021년까지는 영어도 시험으로 봤어요.')
_x('기술지도사', 'gisul-jido', '기술지도사', '기술지도사 제1차', '기지', '중소기업관계법령·산업경영공학·자연과학개론·기업진단론·조사방법론',
   '1차는 중소기업관계법령·산업경영공학(예전 공업경영학)·자연과학개론·기업진단론·조사방법론 5과목, 한 과목 25문항·5지선다예요. 예전에는 1·2교시로 나눠 봤어요.')
_x('정수시설운영관리사', 'jeongsu-siseol', '정수시설운영관리사', '정수시설운영관리사 제1차', '정수', '수처리공정·수질분석 및 관리·설비운영·정수시설 수리학',
   '1차는 1·2·3급 모두 수처리공정·수질분석 및 관리·설비운영·정수시설 수리학 4과목, 한 과목 20문항·4지선다예요. 한 해에 두 번 치르는 해도 있어 회차와 급수로 나눴어요.')
_x('산업안전지도사', 'saneop-anjeon', '산업안전지도사', '산업안전지도사 제1차', '산안', '산업안전보건법령·산업안전일반·기업진단·지도',
   '1차는 산업안전보건법령·산업안전일반·기업진단·지도 3과목, 한 과목 25문항·5지선다예요.')
_x('산업보건지도사', 'saneop-bogeon', '산업보건지도사', '산업보건지도사 제1차', '산보', '산업안전보건법령·산업위생일반·기업진단·지도',
   '1차는 산업안전보건법령·산업위생일반·기업진단·지도 3과목, 한 과목 25문항·5지선다예요.')
_x('물류관리사', 'mulryu', '물류관리사', '물류관리사', '물류', '물류관리론·화물운송론·국제물류론·보관하역론·물류관련법규',
   '1교시는 물류관리론·화물운송론·국제물류론(120분), 2교시는 보관하역론·물류관련법규(80분)를 봐요. 한 과목은 40문항·5지선다예요.')
_x('검수사', 'geomsu', '검수사', '검수사 제1차', '검수', '검수에 관한 일반적 지식·영어',
   '1차는 검수에 관한 일반적 지식과 영어, 한 과목 25문항·4지선다로 50분 동안 봐요.')
_x('검량사', 'geomryang', '검량사', '검량사 제1차', '검량', '선박의 구조 및 흘수계산방법·검량에 관한 일반적 지식·영어',
   '1차는 선박의 구조 및 흘수계산방법·검량에 관한 일반적 지식·영어 3과목, 한 과목 25문항·4지선다로 75분 동안 봐요.')
_x('감정사', 'gamjeongsa', '감정사', '감정사 제1차', '감정', '전문분야 해당과목·감정에 관한 일반적 지식·유류오염손해배상·영어',
   '1차는 전문분야 해당과목·감정에 관한 일반적 지식·선박에 의한 유류오염손해배상에 관한 일반지식·영어 4과목, 한 과목 25문항·4지선다로 100분 동안 봐요.')
_x('청소년지도사', 'cheongsonyeon-jido', '청소년지도사', '청소년지도사 2급·3급 필기', '청지', '청소년육성제도론·청소년지도방법론·청소년심리 및 상담·청소년문화·청소년활동 등',
   '2급은 1교시 4과목·2교시 4과목, 3급은 1교시 4과목·2교시 3과목이고 한 과목은 20문항·5지선다예요. 1급은 주관식 문항이 섞여 있어 여기엔 넣지 않았어요.')
_x('청소년상담사', 'cheongsonyeon-sangdam', '청소년상담사', '청소년상담사 필기', '청상', '발달심리·상담이론·청소년상담의 이론과 실제·진로상담 등',
   '급수마다 필수과목과 선택과목이 달라요. 한 과목은 25문항·5지선다이고, 선택과목 교시는 문제지의 4과목 중 2과목을 골라 풀어요.')
_x('수산물품질관리사', 'susanmul-pumjil', '수산물품질관리사', '수산물품질관리사 제1차', '수산', '수산물품질관리 관련법령·수산물유통론·수확 후 품질관리론·수산일반',
   '1차는 4과목, 한 과목 25문항·4지선다로 120분 동안 봐요. 2차는 단답형·서술형이라 넣지 않았어요.')
_x('손해평가사', 'sonhae-pyeongga', '손해평가사', '손해평가사 제1차', '손해', '상법 보험편·농어업재해보험법령·재배학 및 원예작물학',
   '1차는 상법 보험편·농어업재해보험법령·농학개론 중 재배학 및 원예작물학 3과목, 한 과목 25문항·4지선다로 90분 동안 봐요.')
NEW_SLUGS = [v[0] for q, v in list(X.items())[9:]]
EXTRA = {'junggaesa-2': dict(name='공인중개사(제15회 추가)', long='공인중개사 자격(제15회 추가)', ico='중개', subj='부동산학개론·민법·공인중개사법령·부동산공법·부동산공시법령·부동산세법',
                             ov='2005년에는 제15회 추가시험과 제16회 시험을 따로 치렀어요. 1차는 부동산학개론·민법 및 민사특별법, 2차는 공인중개사법령 및 중개실무·부동산공시법령 및 부동산세법·부동산공법이에요. 한 과목은 40문항·5지선다예요.')}


# 과목 행 이름: 큐넷 차수·교시(meta part) + 문항 수가 맞을 때만 과목 이름을 붙임 (사람이 알아보게)
LBL = {
  'junggaesa': {('1차', 80): '1차 (부동산학개론·민법)', ('2차', 120): '2차 (중개사법령·공법·공시세법)',
                ('2차 1교시', 80): '2차 1교시 (중개사법령·부동산공법)', ('2차 2교시', 40): '2차 2교시 (공시법령·부동산세법)'},
  'jutaek': {('1차', 120): '1차 (회계원리·시설개론·민법)', ('1차 1교시', 80): '1차 1교시 (회계원리·시설개론)', ('1차 2교시', 40): '1차 2교시 (민법)'},
  'gamjeong': {('1차 1교시', 120): '1차 1교시 (민법·경제학·부동산학)', ('1차 2교시', 80): '1차 2교시 (관계법규·회계학)'},
  'gwanse': {('1차', 160): '1차 (관세법·무역영어·내국세법·회계학)', ('1차 1교시', 80): '1차 1교시 (관세법·무역영어)', ('1차 2교시', 80): '1차 2교시 (내국세법·회계학)'},
  'gyeongbi': {('1차', 80): '1차 (법학개론·민간경비론)'},
  'nomusa': {('1차 1교시', 80): '1차 1교시 (노동법1·노동법2)'},
  'semusa': {('1차 1교시', 80): '1차 1교시 (재정학·세법학개론)', ('1차 2교시 (민법 선택)', 80): '1차 2교시 (회계학·민법)',
             ('1차 2교시 (상법 선택)', 80): '1차 2교시 (회계학·상법)', ('1차 2교시 (행정소송법 선택)', 80): '1차 2교시 (회계학·행정소송법)'},
}
for _a, _b in (('경호학', '경호학'), ('범죄학', '범죄학'), ('소방학', '소방학')):
    LBL['gyeongbi'][('2차 일반경비 · ' + _a, 80)] = '2차 일반경비 (경비업법·%s)' % _b
LBL['gyeongbi'][('2차 기계경비 · 기계경비개론', 80)] = '2차 기계경비 (경비업법·기계경비개론)'
LBL['gyeongbi'][('2차 기계경비 · 기계경비기획 및 설계', 80)] = '2차 기계경비 (경비업법·기획 및 설계)'


def exams():
    out = {}
    for q, (sl, e) in X.items():
        out[sl] = dict(e, il=[], org='한국산업인력공단', repo='gichul-gong7', src=SRC)
    for sl, e in EXTRA.items():
        out[sl] = dict(e, il=[], org='한국산업인력공단', repo='gichul-gong7', src=SRC)
    return out


def size(p, b0=None):
    try:
        b = os.path.getsize(HOME + p)
    except OSError:
        if not b0: return ''
        b = b0
    return '%.1fMB' % (b / 1048576) if b >= 1048576 else '%dKB' % max(1, round(b / 1024))


def collect():
    S = json.load(open(os.path.join(DD, 'jagyeok_solve.json'), encoding='utf-8'))
    M = json.load(open(os.path.join(DD, 'jagyeok_solve_meta.json'), encoding='utf-8'))['files']
    K = {f: v for d in json.load(open(os.path.join(DD, 'jagyeok_keys.json'), encoding='utf-8')).values() for f, v in d.items()}
    G = collections.defaultdict(dict)   # (slug, y) → {과목: rec}
    miss = []
    for f, m in sorted(M.items(), key=lambda kv: kv[0]):
        if m['q'] not in X or f not in S or not S[f].get('pdf'):
            continue
        sv = S[f]
        if not os.path.exists(HOME + sv['pdf']) and not m.get('bytes'):
            miss.append(sv['pdf']); continue
        part = m['part']
        py = re.match(r'(\d{4})년 (.*)', part)
        y = int(py.group(1)) if py else int(m['y'])
        if py: part = py.group(2)
        sl = X[m['q']][0]
        if sl == 'junggaesa' and '추가' in m.get('title', ''):
            sl = 'junggaesa-2'
        part = LBL.get(sl if sl != 'junggaesa-2' else 'junggaesa', {}).get((part, sv['n']), part)
        key = K.get(f, '')
        if len(key) != sv['n'] or not re.fullmatch(r'[0-5]+', key or '0'):
            key = ''
        rec = dict(f=f, bytes=m.get('bytes'), pdf=sv['pdf'], n=sv['n'], c=sv['c'], t=sv['t'], secs=sv.get('secs', ''), key=key, title=m.get('title', ''))
        old = G[(sl, y)].get(part)
        # 같은 이름(1차 일반/기계 공통, 중복 게시) → 정답 있는 것, 그다음 먼저 올라온 것
        if old is None or (key and not old['key']):
            G[(sl, y)][part] = rec
    return G, miss


def write(G):
    by = collections.defaultdict(dict)
    for (sl, y), subs in G.items():
        by[sl][y] = subs
    gd = os.path.join(ROOT, 'data', 'gosi')
    for sl, yd in by.items():
        cat = {'code': 'qnet-' + sl, 'years': {}}
        for y in sorted(yd):
            subs = sorted(yd[y])
            nk = sum(1 for s in subs if yd[y][s]['key'])
            cat['years'][str(y)] = dict(s=subs, bk=['-'], date=str(y), nans=0, nkey=nk)
            aj = dict(date=str(y), ans={s: yd[y][s]['key'] for s in subs},
                      n={s: yd[y][s]['n'] for s in subs}, c={s: yd[y][s]['c'] for s in subs}, t={s: yd[y][s]['t'] for s in subs},
                      secs={s: yd[y][s]['secs'] for s in subs if yd[y][s]['secs']}, pdf={s: yd[y][s]['pdf'] for s in subs}, dap='',
                      sizes={s: size(yd[y][s]['pdf'], yd[y][s].get('bytes')) for s in subs}, bk={}, tn=exams()[sl]['long'], src='qnet')
            json.dump(aj, open(os.path.join(gd, 'ans', '%s_%d.json' % (sl, y)), 'w', encoding='utf-8'), ensure_ascii=False)
        json.dump(cat, open(os.path.join(gd, sl + '_catalog.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        # 데이터에서 빠진 연도 → 예전에 만든 회차 페이지·ans 지움(이 스크립트가 만든 것만)
        for p in glob.glob(os.path.join(ROOT, 'overlay', 'ipsi', 'g', sl, '*.html')):  # (JAG_ONLY 면 그 종목만)
            if int(os.path.basename(p)[:4]) not in yd:
                os.remove(p)
        for p in glob.glob(os.path.join(gd, 'ans', sl + '_*.json')):
            yy = os.path.basename(p)[len(sl) + 1:-5]
            if yy.isdigit() and int(yy) not in yd and json.load(open(p, encoding='utf-8')).get('src') == 'qnet':
                os.remove(p)
    return by


def fix_round(p, aj):
    """정답 없는 과목이 있는 회차: '최종정답으로 바로 채점' 문구를 사실대로"""
    h = open(p, encoding='utf-8').read()
    keys = aj['ans']; nk = sum(1 for v in keys.values() if v); n = len(keys)
    if nk == n:
        return
    if nk == 0:
        note = '문제지와 바로 풀기예요. 이 해는 공식 최종정답을 아직 넣지 못해, 다 풀고 나서 큐넷 최종정답으로 직접 채점해요.'
        h = re.sub(r'(<div class="gx-box gx-map")', r'\1 style="display:none"', h, count=1)
        h = re.sub(r'<div class="gx-vt">', '<div class="gx-vt" style="margin-top:12px">', h, count=1)
    else:
        note = '문제지와 바로 풀기예요. 공식 최종정답을 넣은 %d개는 다 칠하면 바로 채점되고, 나머지는 풀고 나서 직접 채점해요.' % nk
    h = re.sub(r'(<p class="note">)\d+과목 문제지와 [^<]*?이에요\. ', lambda m: m.group(1) + note + ' ', h, count=1)
    if nk:
        h = h.replace('뜨고, 다 칠하면 바로 채점돼요.</p>', '뜨고, 정답이 있는 과목은 다 칠하면 바로 채점돼요.</p>', 1)
    else:
        h = h.replace('뜨고, 다 칠하면 바로 채점돼요.</p>', '떠요.</p>', 1).replace('과목 문제지와 최종정답이에요.', '과목 문제지예요.')
        h = h.replace(') 문제지와 공식 최종정답.', ') 문제지.').replace('한국산업인력공단이 공개한 최종정답(이의제기 반영)이에요.', '이 해는 공식 최종정답을 아직 넣지 못했어요. 큐넷 「가답안/최종정답」에서 확인해 직접 채점해요.')
    open(p, 'w', encoding='utf-8').write(h)


JG_CARD = '<section class="card" id="jg-new"><style>#jg-new h2{margin:2px 0 4px;font-size:18px}#jg-new p{margin:0 0 10px;font-size:13.5px;color:#4D5480}' \
          '#jg-new .jgl{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px}' \
          '#jg-new a.gxc{display:flex;gap:10px;align-items:center;padding:10px 12px;border:1px solid #E1E3F2;border-radius:12px;color:#1B1E3A;text-decoration:none;min-width:0;background:#fff}' \
          '#jg-new a.gxc:hover{border-color:#A3A6C0}#jg-new a.gxc i{flex:none;width:38px;height:38px;border-radius:10px;background:#6E68A0;color:#fff;font-style:normal;font-size:12px;font-weight:700;display:grid;place-items:center}' \
          '#jg-new a.gxc span{min-width:0}#jg-new a.gxc b{display:block;font-size:14px;font-weight:600;line-height:1.35;overflow-wrap:anywhere}#jg-new a.gxc small{display:block;font-size:12px;color:#4D5480;margin-top:2px}</style>' \
          '<h2>종목별 기출 바로 풀기</h2><p>공무원 기출처럼 종목을 고르면 연도별 회차 페이지에서 문제지와 ▶ 바로 풀기를 쓸 수 있어요.</p><div class="jgl">%s</div></section>'


def patch_hub(by):
    fp = os.path.join(ROOT, 'overlay', 'ipsi', 'jagyeok-gichul.html')
    if not os.path.exists(fp):
        return
    E = exams()
    order = ['junggaesa', 'jutaek', 'sabok1', 'gamjeong', 'gyeongbi', 'gwanse', 'nomusa', 'semusa', 'byeonrisa', 'cpa', 'haengjeongsa', 'beopmusa', 'byeonhosa'] + NEW_SLUGS
    old = {'cpa': ('공인회계사 1차', '회계'), 'haengjeongsa': ('행정사 1차', '행정'), 'beopmusa': ('법무사 1차', '법무'), 'byeonhosa': ('변호사시험 선택형', '변시')}
    cards = []
    for sl in order:
        if sl in by:
            ys = sorted(by[sl]); nm, ic = E[sl]['name'], E[sl]['ico']
        elif (sl in old or sl in E) and os.path.exists(os.path.join(ROOT, 'data', 'gosi', sl + '_catalog.json')):
            ys = sorted(int(y) for y in json.load(open(os.path.join(ROOT, 'data', 'gosi', sl + '_catalog.json'), encoding='utf-8'))['years']); nm, ic = old[sl] if sl in old else (E[sl]['name'], E[sl]['ico'])
        else:
            continue
        cards.append('<a class="gxc" href="/ipsi/g/%s.html"><i>%s</i><span><b>%s 기출</b><small>%d~%d · %d개 연도</small></span></a>' % (sl, ic, nm, ys[0], ys[-1], len(ys)))
    sec = JG_CARD % ''.join(cards)
    h = open(fp, encoding='utf-8').read()
    h = re.sub(r'<section class="card" id="jg-new">.*?</section>(?=<section class="card tool"| *\n?<section class="card tool")', '', h, count=1, flags=re.S)
    i = h.find('<section class="card tool" id="tool">')
    if i < 0:
        print('jagyeok-gichul.html: tool 섹션 못 찾음'); return
    h = h[:i] + sec + h[i:]
    open(fp, 'w', encoding='utf-8').write(h)
    print('patched', fp, len(cards), 'cards')


def fix_list(sl, yd):
    p = os.path.join(ROOT, 'overlay', 'ipsi', 'g', sl + '.html')
    tot = sum(len(v) for v in yd.values()); nk = sum(1 for v in yd.values() for r in v.values() if r['key'])
    h = open(p, encoding='utf-8').read().replace(' 공채 기출문제 ', ' 기출문제 ')
    # 줄 아래 작은 글씨: 책형이 없으면 '2026 ·' 처럼 점만 남지 않게
    h = h.replace("esc(d[3])+' · '+esc(d[4])", "esc(d[3])+(d[4]?' · '+esc(d[4]):'')")
    # 정답을 못 넣은 과목 줄은 '문제·정답' 대신 '문제'
    nm = exams()[sl]['name']
    for y, subs in yd.items():
        for s, r in subs.items():
            if not r['key']:
                t = '%d %s %s 문제' % (y, nm, s)
                h = h.replace(json.dumps(t + '·정답', ensure_ascii=False), json.dumps(t, ensure_ascii=False))
    if nk == tot:
        open(p, 'w', encoding='utf-8').write(h); return
    h = h.replace('최종정답으로 바로 채점할 수 있어요.', '최종정답을 넣은 과목은 바로 채점되고, 나머지는 풀고 나서 직접 채점해요.')
    h = h.replace('공개한 문제지와 최종정답 그대로, 바로 풀기로 실전처럼 풀고 채점해요.', '공개한 문제지 그대로, 바로 풀기로 실전처럼 풀어요. 공식 최종정답을 넣은 과목은 바로 채점돼요.')
    open(p, 'w', encoding='utf-8').write(h)


def main():
    G, miss = collect()
    only = set(os.environ.get('JAG_ONLY', '').split())   # 일부 종목만 다시 만들 때 (로컬에 PDF 없는 옛 종목 페이지를 지우지 않게)
    if only: G = {k: v for k, v in G.items() if k[0] in only}
    if miss:
        print('PDF 없음(건너뜀):', len(miss), miss[:5])
    by = write(G)
    GE.EXAMS.update(exams())
    GE.JAG |= set(exams())
    for sl in [v[0] for v in X.values()] + list(EXTRA):
        if sl not in by:
            continue
        GE.run(sl)
        GE.run_list(sl)
        for y in by[sl]:
            p = os.path.join(ROOT, 'overlay', 'ipsi', 'g', sl, '%d.html' % y)
            fix_round(p, json.load(open(os.path.join(ROOT, 'data', 'gosi', 'ans', '%s_%d.json' % (sl, y)), encoding='utf-8')))
        fix_list(sl, by[sl])
        print('==', sl, len(by[sl]), '개 연도', sorted(by[sl]))
    patch_hub(by)


if __name__ == '__main__':
    main()
