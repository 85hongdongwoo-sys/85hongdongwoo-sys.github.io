#!/usr/bin/env python3
"""법령검색 1단계 ②: 문항 ↔ 법령·조문 매칭 → build/law/law_stats.json (2026-12-20, 시안용 — 배포 안 함)
매칭 등급
  확정   : 법령명 + 제n조 가 문항에 함께 있음 (법령명 바로 뒤 25자 안의 제n조, 또는 문항 속 법령이 하나뿐)
  확정(문맥): 헌법 과목에서 법령명 없이 '제n조'만 나온 경우 → 헌법 조문으로 봄
  법령   : 법령명만 나옴 (조문 번호 없음) → 법령 단위로만 셈
  추정   : 법령명·조문이 없고, 발문(첫 문장) 핵심어로 법령/헌법 조문을 짐작 — 화면에 '추정'으로만 표시
입력: build/law/questions.json (extract.py)"""
import collections, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
RECENT = (2024, 2025, 2026)

# 법령 정식 이름(띄어쓰기 없는 꼴) → 화면 이름
CANON = {
    '공공기관의정보공개에관한법률': '정보공개법', '정보공개법': '정보공개법',
    '공익사업을위한토지등의취득및보상에관한법률': '토지보상법', '토지보상법': '토지보상법',
    '개인정보보호법': '개인정보 보호법', '질서위반행위규제법': '질서위반행위규제법',
    '행정기본법': '행정기본법', '행정절차법': '행정절차법', '행정소송법': '행정소송법', '행정심판법': '행정심판법',
    '국가배상법': '국가배상법', '행정대집행법': '행정대집행법', '행정조사기본법': '행정조사기본법',
    '민원처리에관한법률': '민원처리법', '행정규제기본법': '행정규제기본법', '지방자치법': '지방자치법',
    '국가공무원법': '국가공무원법', '지방공무원법': '지방공무원법', '정부조직법': '정부조직법',
    '헌법재판소법': '헌법재판소법', '공직선거법': '공직선거법', '국회법': '국회법', '정당법': '정당법',
    '국적법': '국적법', '법원조직법': '법원조직법', '감사원법': '감사원법', '정치자금법': '정치자금법',
    '청원법': '청원법', '국민투표법': '국민투표법', '집회및시위에관한법률': '집시법', '대한민국헌법': '헌법', '헌법': '헌법',
}
CORE = {
    '행정법': ['행정기본법', '행정절차법', '행정소송법', '행정심판법', '국가배상법', '정보공개법', '개인정보 보호법',
            '행정대집행법', '토지보상법', '질서위반행위규제법', '행정조사기본법', '민원처리법', '행정규제기본법', '지방자치법'],
    '헌법': ['헌법', '헌법재판소법', '공직선거법', '국회법', '정당법', '국적법', '법원조직법', '정부조직법', '감사원법', '청원법', '국민투표법', '정치자금법'],
    '형사법': ['형법', '형사소송법', '형사소송규칙', '특정범죄가중처벌등에관한법률', '특정경제범죄가중처벌등에관한법률', '폭력행위등처벌에관한법률', '성폭력범죄의처벌등에관한특례법',
            '통신비밀보호법', '형사보상및명예회복에관한법률', '소년법', '형의실효등에관한법률', '도로교통법', '교통사고처리특례법', '아동·청소년의성보호에관한법률', '마약류관리에관한법률', '경찰관직무집행법'],
    '민사법': ['민법', '민사소송법', '민사집행법', '주택임대차보호법', '상가건물임대차보호법', '가등기담보등에관한법률', '집합건물의소유및관리에관한법률', '부동산실권리자명의등기에관한법률',
            '가족관계의등록등에관한법률', '이자제한법', '부동산등기법', '공탁법', '민사조정법', '소액사건심판법'],
    '부동산': ['공인중개사법', '부동산거래신고등에관한법률', '국토의계획및이용에관한법률', '도시개발법', '도시및주거환경정비법', '주택법', '건축법', '농지법',
            '공간정보의구축및관리등에관한법률', '부동산등기법', '지방세법', '소득세법', '종합부동산세법', '감정평가및감정평가사에관한법률', '부동산가격공시에관한법률', '토지보상법'],
    '소방': ['소방기본법', '화재의예방및안전관리에관한법률', '소방시설설치및관리에관한법률', '소방시설공사업법', '위험물안전관리법', '다중이용업소의안전관리에관한특별법',
           '소방공무원법', '소방시설설치·유지및안전관리에관한법률', '화재예방,소방시설설치·유지및안전관리에관한법률', '119구조·구급에관한법률', '재난및안전관리기본법'],
    '노동법': ['근로기준법', '노동조합및노동관계조정법', '최저임금법', '남녀고용평등과일·가정양립지원에관한법률', '근로자퇴직급여보장법', '기간제및단시간근로자보호등에관한법률',
            '파견근로자보호등에관한법률', '산업안전보건법', '산업재해보상보험법', '고용보험법', '근로자참여및협력증진에관한법률', '노동위원회법',
            '공무원의노동조합설립및운영등에관한법률', '교원의노동조합설립및운영등에관한법률', '직업안정법', '임금채권보장법', '외국인근로자의고용등에관한법률'],
    '상법': ['상법', '어음법', '수표법', '자본시장과금융투자업에관한법률'],
    '세법': ['국세기본법', '국세징수법', '소득세법', '법인세법', '부가가치세법', '상속세및증여세법', '지방세법', '지방세기본법', '관세법', '조세특례제한법', '종합부동산세법',
           '개별소비세법', '지방세징수법', '자유무역협정의이행을위한관세법의특례에관한법률'],
    '경비업법': ['경비업법', '청원경찰법'],
    '사회복지법제': ['사회보장기본법', '사회복지사업법', '국민기초생활보장법', '국민연금법', '국민건강보험법', '노인복지법', '아동복지법', '장애인복지법', '긴급복지지원법',
              '의료급여법', '사회보장급여의이용·제공및수급권자발굴에관한법률', '고용보험법', '산업재해보상보험법', '노인장기요양보험법', '한부모가족지원법', '기초연금법',
              '영유아보육법', '다문화가족지원법', '사회복지공동모금회법', '자원봉사활동기본법', '장애인연금법', '장애인활동지원에관한법률', '정신건강증진및정신질환자복지서비스지원에관한법률',
              '아동수당법', '국민연금법', '사회적기업육성법'],
}
CORE.update({
    '교정학': ['형의집행및수용자의처우에관한법률', '보호관찰등에관한법률', '형법', '형사소송법', '소년법', '치료감호등에관한법률', '전자장치부착등에관한법률', '보안관찰법',
            '민영교도소등의설치·운영에관한법률', '가석방', '수형자등호송규정', '형의실효등에관한법률', '사면법', '범죄피해자보호법', '교도관직무규칙'],
    '경찰학': ['경찰관직무집행법', '국가경찰과자치경찰의조직및운영에관한법률', '경찰공무원법', '도로교통법', '경범죄처벌법', '집회및시위에관한법률', '집시법', '경비업법', '청원경찰법',
            '공직자윤리법', '부정청탁및금품등수수의금지에관한법률', '공직자의이해충돌방지법', '해양경찰법', '총포·도검·화약류등의안전관리에관한법률', '가정폭력범죄의처벌등에관한특례법',
            '아동학대범죄의처벌등에관한특례법', '스토킹범죄의처벌등에관한법률', '출입국관리법', '경찰공무원징계령'],
    '지방자치': ['지방자치법', '지방재정법', '지방교육자치에관한법률', '주민투표법', '주민소환에관한법률', '지방공무원법', '지방분권균형발전법', '지방자치분권및지역균형발전에관한특별법',
             '지방세기본법', '지방교부세법', '주민조례발안에관한법률'],
    '행정학': ['정부조직법', '국가공무원법', '지방공무원법', '국가재정법', '공직자윤리법', '행정절차법', '정보공개법', '전자정부법', '공무원임용령', '공공기관의운영에관한법률',
            '부정청탁및금품등수수의금지에관한법률', '공직자의이해충돌방지법', '행정규제기본법', '정부업무평가기본법', '지방자치법', '국가회계법', '책임운영기관의설치·운영에관한법률'],
    '보건행정': ['의료법', '국민건강보험법', '지역보건법', '보건의료기본법', '감염병의예방및관리에관한법률', '국민건강증진법', '의료급여법', '노인장기요양보험법', '응급의료에관한법률',
             '공공보건의료에관한법률', '약사법', '식품위생법'],
})
# 짧은 법령 이름(3글자 이하): 앞 글자가 조사·문장부호일 때만 (예: '군형법'의 '형법'은 빼기)
SHORT = ['형법', '민법', '상법', '농지법', '주택법', '건축법', '관세법', '어음법', '수표법']
# 따옴표 없이 쓰이는 이름(긴 것부터) — '헌법'은 헌법재판소·헌법상 등과 겹치므로 따로 처리
BARE = sorted([k for k in CANON if k not in ('헌법',)], key=len, reverse=True)

# 추정용 핵심어(발문만 봄)
EST_ADMIN = [
    (r'정보공개', '정보공개법'), (r'개인정보', '개인정보 보호법'), (r'국가배상|손해배상|배상책임', '국가배상법'),
    (r'취소소송|항고소송|무효등확인|부작위위법|당사자소송|원고적격|피고적격|집행정지|소의이익|협의의소익|제소기간|행정소송|처분성|대상적격|판결의효력|기속력|사정판결', '행정소송법'), (r'행정심판|재결', '행정심판법'),
    (r'대집행', '행정대집행법'), (r'사전통지|의견제출|청문|이유제시|처분기준|행정절차|입법예고|행정예고|처분의신청', '행정절차법'),
    (r'과태료|질서위반', '질서위반행위규제법'), (r'행정조사', '행정조사기본법'), (r'손실보상|공용수용|수용재결', '토지보상법'),
    (r'이행강제금|과징금|기간의계산|법적용의기준|공법상계약|재심사|이의신청|자동적처분|처분의취소|처분의철회|직권취소|철회|부관|즉시강제|직접강제|행정상강제|신고|인허가의제|비례의원칙|신뢰보호|부당결부|평등의원칙|행정법의일반원칙', '행정기본법'),
    (r'지방자치|조례', '지방자치법'),
]
EST_CONST = [  # (핵심어, 헌법 조문)
    (r'헌법개정|헌법의개정|개헌', 128), (r'국민투표', 72), (r'정당', 8), (r'국적|국민의요건', 2), (r'영토|통일', 3), (r'국제법|조약|외국인의지위', 6),
    (r'공무원제도|직업공무원|공무원의정치적중립', 7), (r'지방자치', 117), (r'선거관리', 114), (r'선거권', 24), (r'공무담임', 25),
    (r'평등', 11), (r'신체의자유|적법절차|영장|진술거부|변호인', 12), (r'이중처벌|소급입법|연좌', 13), (r'거주[·ㆍ]?이전', 14),
    (r'직업의자유|직업선택', 15), (r'주거의자유', 16), (r'사생활|개인정보자기결정', 17), (r'통신의비밀|통신의자유', 18),
    (r'양심의자유', 19), (r'종교의자유|정교분리', 20), (r'표현의자유|언론[·ㆍ]?출판|집회|결사|사전검열|알권리', 21),
    (r'학문의자유|예술의자유|대학의자율', 22), (r'재산권', 23), (r'청원권|청원', 26), (r'재판청구|재판을받을권리|공정한재판', 27),
    (r'형사보상', 28), (r'국가배상', 29), (r'범죄피해자', 30), (r'교육을받을권리|교육기본권|교육권|교육의자주성|의무교육|교육제도', 31),
    (r'근로의권리|근로의의무', 32), (r'근로3권|노동3권|단결권|단체교섭|단체행동', 33), (r'인간다운생활|사회보장|사회적기본권', 34),
    (r'환경권', 35), (r'혼인|가족생활|모성', 36), (r'기본권의제한|기본권제한|과잉금지|본질적내용|법률유보', 37),
    (r'인간의존엄|행복추구|일반적행동자유|자기결정권|생명권', 10), (r'조세법률|부담금', 59), (r'납세의무|조세평등', 38), (r'국방의의무|병역', 39),
    (r'국회의원의특권|불체포|면책특권', 44), (r'국회의원', 46), (r'대통령선거|대통령의선거|대통령선출', 67), (r'국회의회의|정기회|임시회|정족수|의사원칙|회기', 47), (r'국정감사|국정조사', 61),
    (r'탄핵', 65), (r'국회의권한|국회의입법권', 40), (r'법률안거부|법률의제정|입법절차', 53), (r'예산|추가경정|결산', 54), (r'대통령의권한|대통령의지위|긴급명령|긴급재정', 76),
    (r'사면', 79), (r'행정입법|위임입법|포괄위임|대통령령|총리령|부령', 75), (r'국무총리|국무위원|국무회의', 86), (r'감사원', 97),
    (r'대법관|대법원장', 104), (r'법원|사법권|법관', 101), (r'명령[·ㆍ]?규칙.*심사|위헌법률심판|위헌법률', 107), (r'헌법재판소|헌법재판', 111), (r'헌법소원', 111),
    (r'권한쟁의', 111), (r'위헌정당해산|정당해산', 8), (r'경제질서|경제조항|경제의민주화', 119), (r'민주적기본질서|헌법전문|기본원리|법치국가|사회국가|문화국가', 1),
    (r'헌정사|개정헌법|제헌헌법|건국헌법', 0),
]
ART_HEAD = {0: '헌정사(조문 아님)'}


def norm_name(raw):
    s = re.sub(r'\s+', '', raw)
    s = re.sub(r'\(.*?\)', '', s)
    s = s.strip('‘’“”"\'()[]〈〉<>·,.')
    s = re.sub(r'^(구|舊|현행)', '', s)
    s = re.sub(r'(시행령|시행규칙)$', r'', s)
    if not re.search(r'(법|법률|헌법)$', s):
        return None
    return CANON.get(s, s)


SEEN = set()


def mentions(z):
    """(start, end, law) 목록 — z 는 공백 없앤 문항 글"""
    out, used = [], [False] * len(z)
    for m in re.finditer(r'[「｢『]([^」｣』]{2,80})[」｣』]', z):
        if re.search(r'(시행령|시행규칙|규칙|규정|령)\s*(\(.*\))?$', re.sub(r'\s+', '', m.group(1))) and not m.group(1).strip().endswith('법령'):
            out.append((m.start(), m.end(), '#하위법령'))
            for i in range(m.start(), m.end()):
                used[i] = True
            continue
        n = norm_name(m.group(1))
        if n:
            out.append((m.start(), m.end(), n))
            for i in range(m.start(), m.end()):
                used[i] = True
    for k in BARE + sorted(SEEN, key=len, reverse=True):
        for m in re.finditer(re.escape(k), z):
            if any(used[m.start():m.end()]):
                continue
            out.append((m.start(), m.end(), '#하위법령' if re.match(r'(시행령|시행규칙)', z[m.end():m.end() + 4]) else CANON.get(k, k)))
            for i in range(m.start(), m.end()):
                used[i] = True
    for k in SHORT:
        for m in re.finditer(r'(?:(?<=^)|(?<=[\s「｢『,.·ㆍ()\[\]①②③④⑤ㄱㄴㄷㄹㅁ은는이가을를의에로과와도및또만서고며면데다요상구])|(?<=“)|(?<=‘))' + k + r'(?![가-힣])|(?:(?<=^)|(?<=[^가-힣]))' + k + r'(?=상|의|제|에|은|는|이|과|와|을|조항|시행)', z):
            if any(used[m.start():m.end()]):
                continue
            out.append((m.start(), m.end(), k))
            for i in range(m.start(), m.end()):
                used[i] = True
    for m in re.finditer(r'헌법(?!재판)', z):
        if any(used[m.start():m.end()]):
            continue
        pre = z[max(0, m.start() - 6):m.start()]
        if re.search(r'(개정|제헌|건국|유신|구|\d차|년)$', pre):
            out.append((m.start(), m.end(), '#구헌법'))
        else:
            out.append((m.start(), m.end(), '헌법'))
    for m in re.finditer(r'(같은|동|이|위)법', z):
        if not any(used[m.start():m.end()]):
            out.append((m.start(), m.end(), '#같은법'))
    return sorted(out)


def stem_of(t):
    z = re.sub(r'\s+', ' ', t).strip()
    i = z.find('?')
    return z[:i + 1] if 0 < i < 200 else z[:90]


def match_q(text, group, dl=None):
    z = re.sub(r'\s+', '', text)
    M = mentions(z)
    laws = []
    last = None
    for s, e, n in M:
        if n == '#같은법':
            continue
        laws.append(n)
    real = [n for n in laws if not n.startswith('#')]
    arts = []
    for m in re.finditer(r'제(\d{1,3})조(?:의(\d{1,2}))?', z):
        p = m.start()
        prev = [x for x in M if x[1] <= p]
        law, how = None, None
        if prev:
            s, e, n = prev[-1]
            if n == '#같은법':
                older = [x for x in prev[:-1] if not x[2].startswith('#')]
                n = older[-1][2] if older else None
            if n and p - e <= 25:
                law, how = n, '확정'
            elif n and len(set(real)) == 1:
                law, how = real[0], '확정'
        elif dl and not real and not re.search(r'[가-힣](법|령|규칙|규정|조약|협약)$', z[max(0, p - 8):p]):
            law, how = dl, '확정(문맥)'
        if law is None or law.startswith('#'):
            continue
        between = z[prev[-1][1]:p] if prev else ''
        if '시행령' in between[:8] or '시행규칙' in between[:8]:
            continue  # 하위법령 조문은 법률 조문과 섞지 않음
        a = int(m.group(1))
        if law == '헌법' and not (1 <= a <= 130) or a > 1500:
            continue
        arts.append((law, a, int(m.group(2)) if m.group(2) else 0, how))
    # 문항 하나에서 같은 조문은 한 번만
    seen, A = set(), []
    for x in arts:
        if (x[0], x[1], x[2]) not in seen:
            seen.add((x[0], x[1], x[2]))
            A.append(x)
    est = []
    st = stem_of(text)
    stz = re.sub(r'\s+', '', st)
    if group == '행정법' and not real:
        for pat, law in EST_ADMIN:
            if re.search(pat, stz):
                est.append(('law', law))
                break
    if group == '헌법' and not [x for x in A if x[0] == '헌법']:
        for pat, a in EST_CONST:
            if re.search(pat, stz):
                est.append(('art', '헌법', a))
                break
    return dict(laws=sorted(set(real)), arts=A, est=est, stem=st)


GROUPS = ['행정법', '헌법', '형사법', '민사법', '부동산', '소방', '노동법', '상법', '세법', '경비업법', '사회복지법제', '교정학', '경찰학', '지방자치', '행정학', '보건행정']


def main():
    R = json.load(open(os.path.join(HERE, 'questions.json'), encoding='utf-8'))
    for r in R:  # 따옴표 안 법령 이름 모으기(4글자 이상만 — 형법·민법처럼 짧은 이름은 다른 낱말 속에 끼기 쉬움)
        for t in (r.get('qs') or {}).values():
            for m in re.finditer(r'[「｢『]([^」｣』]{2,80})[」｣』]', re.sub(r'\s+', '', t)):
                n = norm_name(m.group(1))
                k = re.sub(r'\(.*?\)', '', re.sub(r'^(구|舊|현행)', '', re.sub(r'\s+', '', m.group(1))))
                k = k.strip('‘’“”"\'()[]〈〉<>·,.')
                k = re.sub(r'(시행령|시행규칙)$', '', k)
                if n and len(k) >= 4 and k not in CANON and k != '헌법재판소법':
                    SEEN.add(k)
    Q = []
    seenpdf = set()
    for r in R:
        if 'qs' not in r or r['pdf'] in seenpdf:  # 같은 PDF가 과목 이름 두 개로 걸린 경우(형사소송법·형사소송법개론) 한 번만
            continue
        seenpdf.add(r['pdf'])
        group = r.get('g') or ('헌법' if r['s'].startswith('헌법') else '행정법')
        nmax = int((re.search(r'[?&]n=(\d+)', r['omr']) or [0, 125])[1]) if r['omr'] else 125
        qr = r.get('qr')
        for k, t in r['qs'].items():
            k = int(k)
            if k > nmax or len(t) < 15 or (qr and not qr[0] <= k <= qr[1]):
                continue
            m = match_q(t, group, r.get('dl'))
            if group in ('행정학', '보건행정') and not (m['laws'] or m['arts']):
                continue  # 법령 과목이 아닌 과목은 법령이 나온 문항만
            Q.append(dict(id='%s-%d-%s-%d' % (r['slug'], r['y'], r['s'], k), g=group, slug=r['slug'], ex=r['ename'], y=r['y'], s=r['s'], n=k,
                          page=r['page'], omr=r['omr'], **m))
    json.dump(Q, open(os.path.join(HERE, 'matched_questions.json'), 'w', encoding='utf-8'), ensure_ascii=False)

    out = {}
    for g in GROUPS:
        G = [q for q in Q if q['g'] == g]
        if not G:
            continue
        law_n, law_r = collections.Counter(), collections.Counter()
        art = collections.defaultdict(list)
        est_law, est_art = collections.defaultdict(list), collections.defaultdict(list)
        for q in G:
            ls = set(q['laws']) | {a[0] for a in q['arts']}
            for l in ls:
                law_n[l] += 1
                law_r[l] += q['y'] in RECENT
            for a in q['arts']:
                art[(a[0], a[1], a[2])].append((q, a[3]))
            for e in q['est']:
                if e[0] == 'law':
                    est_law[e[1]].append(q)
                else:
                    est_art[(e[1], e[2])].append(q)
        item = lambda q, how='': dict(ex=q['ex'], y=q['y'], s=q['s'], n=q['n'], page=q['page'], omr=q['omr'], how=how, stem=q['stem'][:90])
        laws = [dict(law=l, n=c, n3=law_r[l], core=l in CORE[g]) for l, c in law_n.most_common()]
        arts = sorted([dict(law=k[0], art=k[1], sub=k[2], n=len(v), n3=sum(1 for q, _ in v if q['y'] in RECENT),
                            ctx=sum(1 for _, h in v if h != '확정'), core=k[0] in CORE[g],
                            items=sorted([item(q, h) for q, h in v], key=lambda x: (-x['y'], x['ex'], x['n']))) for k, v in art.items()],
                      key=lambda x: (-x['n'], -x['n3']))
        ests = [dict(law=l, n=len(v), n3=sum(1 for q in v if q['y'] in RECENT)) for l, v in sorted(est_law.items(), key=lambda kv: -len(kv[1]))]
        esta = [dict(law=k[0], art=k[1], n=len(v), n3=sum(1 for q in v if q['y'] in RECENT),
                     items=sorted([item(q, '추정') for q in v], key=lambda x: (-x['y'], x['ex'], x['n']))[:40]) for k, v in sorted(est_art.items(), key=lambda kv: -len(kv[1]))]
        stats = dict(q=len(G), with_art=sum(1 for q in G if q['arts']), with_art_strict=sum(1 for q in G if any(a[3] == '확정' for a in q['arts'])),
                     law_only=sum(1 for q in G if q['laws'] and not q['arts']), est=sum(1 for q in G if not q['laws'] and not q['arts'] and q['est']),
                     none=sum(1 for q in G if not q['laws'] and not q['arts'] and not q['est']),
                     exams=sorted({(q['ex'], q['slug']) for q in G}), years=[min(q['y'] for q in G), max(q['y'] for q in G)])
        out[g] = dict(stats=stats, laws=laws, articles=arts, est_laws=ests, est_articles=esta)
    json.dump(out, open(os.path.join(HERE, 'law_stats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for g in out:
        S = out[g]['stats']
        print(g, {k: v for k, v in S.items() if k != 'exams'}, len(S['exams']), '시험')
        print(' 법령', [(x['law'], x['n'], x['n3']) for x in out[g]['laws'][:15]])
        print(' 조문', [('%s %d%s' % (x['law'], x['art'], '의%d' % x['sub'] if x['sub'] else ''), x['n'], x['n3']) for x in out[g]['articles'][:25]])
        print(' 추정법령', [(x['law'], x['n']) for x in out[g]['est_laws'][:10]])
        print(' 추정조문', [(x['art'], x['n']) for x in out[g]['est_articles'][:15]])


if __name__ == '__main__':
    main()
