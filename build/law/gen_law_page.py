#!/usr/bin/env python3
"""법령으로 찾는 기출 — /ipsi/g/law.html + 과목별 데이터 /ipsi/g/law/<과목>.json (2026-12-20)
입력: build/law/law_stats.json · matched_questions.json (extract.py → match.py)
조문 원문: 워커 hl-rate /law/art (국가법령정보센터 Open API, 비밀 값 LAW_OC) — 응답이 없으면 조문 제목만.
개정 안내: 워커 /law/hist (시행예정·최근 개정). 헌법 조문은 1987년 전부개정 원문을 같이 넣어 둔다(개정 없음).
실행: python3 build/law/gen_law_page.py  → overlay/ipsi/g/law.html, overlay/ipsi/g/law/*.json
기출 목차(gxn)·사이드바(gxsb)는 배포 때 build/patch_gichul_nav.py 가 /ipsi/g/ 아래 페이지에 붙인다."""
import datetime, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.normpath(os.path.join(HERE, '..', '..'))
OV = os.path.join(R, 'overlay')
OUT = os.environ.get('LAW_PAGE_OUT', os.path.join(OV, 'ipsi', 'g', 'law.html'))
DDIR = os.environ.get('LAW_DATA_OUT', os.path.join(OV, 'ipsi', 'g', 'law'))
U = 'https://honglife.co.kr'
PATH = '/ipsi/g/law.html'
RECENT = (2024, 2025, 2026)
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
sys.path.insert(0, HERE)
from build_mock import CONST_TITLE, CONST_TEXT, LAW_TITLE, pretty  # 조문 제목·헌법 원문 표

# 과목 묶음: (키, 주소 조각, 탭 이름, 설명, 주 시험)
SUBJ = [('행정법', 'haengjeong', '행정법', '행정기본법·행정절차법·행정소송법·국가배상법', '국가직·지방직 9·7급, 군무원, 소방'),
        ('헌법', 'heonbeop', '헌법', '헌법 조문·헌법재판소법·공직선거법', '국가직 7급, 법원직, 국회직, 경찰'),
        ('형사법', 'hyeongsa', '형법·형사소송법', '형법·형사소송법·특별형법', '경찰 순경·경채, 법원직, 검찰·교정'),
        ('민사법', 'minsa', '민법·민사소송법', '민법·민사소송법·주택임대차보호법', '법원직, 공인중개사, 주택관리사'),
        ('부동산', 'budongsan', '공인중개사법·부동산공법', '공인중개사법·국토계획법·건축법·부동산등기법', '공인중개사, 감정평가사'),
        ('소방', 'sobang', '소방관계법규', '소방기본법·화재예방법·소방시설법·위험물안전관리법', '소방 공채·경채·승진'),
        ('노동법', 'nodong', '노동법', '근로기준법·노동조합법·최저임금법', '공인노무사, 국가직 노동법'),
        ('상법', 'sangbeop', '상법', '상법 총칙·회사편·어음수표', '법원직, 세무사'),
        ('세법', 'sebeop', '세법·관세법', '국세기본법·소득세법·법인세법·부가가치세법·관세법', '세무사, 관세사, 국가직 세무·관세'),
        ('경비업법', 'gyeongbi', '경비업법', '경비업법·청원경찰법', '경비지도사'),
        ('사회복지법제', 'sabok', '사회복지법제', '사회보장기본법·사회복지사업법·국민기초생활보장법', '사회복지사 1급'),
        ('교정학', 'gyojeong', '교정학', '형집행법(형의 집행 및 수용자의 처우에 관한 법률)·보호관찰법', '교정직 9·7급, 교정 승진'),
        ('경찰학', 'gyeongchal', '경찰학', '경찰관 직무집행법·경찰법·경찰공무원법', '경찰 순경·경위, 해경'),
        ('지방자치', 'jibangjachi', '지방자치론', '지방자치법·지방재정법·주민투표법', '지방직 7급'),
        ('행정학', 'haengjeonghak', '행정학(법령 문항)', '정부조직법·국가공무원법·국가재정법', '국가직·지방직 9·7급'),
        ('보건행정', 'bogeon', '보건행정', '의료법·국민건강보험법·지역보건법', '보건직')]
FORMAL = {'헌법': '대한민국헌법', '정보공개법': '공공기관의 정보공개에 관한 법률', '토지보상법': '공익사업을 위한 토지 등의 취득 및 보상에 관한 법률',
          '민원처리법': '민원 처리에 관한 법률', '집시법': '집회 및 시위에 관한 법률'}
WARN = {('헌법재판소법', 68): '2026.3.12 개정·시행(재판소원 도입) — 그 전 기출의 “법원의 재판을 제외하고는” 지문은 현행과 다를 수 있어요.'}
# 옛 조문 번호 → 현행 (수작업 대응표). 지방자치법 2021.1.12 전부개정(2022.1.13 시행) — 2021년까지 기출에 나온 번호
OLDNEW = {'지방자치법': dict(until=2021, src='지방자치법 2021.1.12 전부개정(2022.1.13 시행)', m={
    8: 12, 9: 13, 13: 17, 14: 18, 15: 19, 16: 21, 17: 22, 20: 25, 22: 28, 23: 29, 26: 32, 107: 120, 108: 121, 169: 188, 170: 189, 172: 192})}


# 조문 페이지 주소용 법령 슬러그 (한글 주소 금지) — 띄어쓰기 없는 이름으로 찾음
SLUG = {'헌법': 'hunbeop', '헌법재판소법': 'heonjae', '공직선거법': 'seongeo', '국회법': 'gukhoe', '정당법': 'jeongdang', '국적법': 'gukjeok', '법원조직법': 'beobwonjojik',
        '정부조직법': 'jeongbujojik', '감사원법': 'gamsawon', '청원법': 'cheongwon', '국민투표법': 'gukmintupyo', '정치자금법': 'jeongchijageum',
        '행정기본법': 'haenggi', '행정절차법': 'haengjeol', '행정소송법': 'haengso', '행정심판법': 'haengsim', '국가배상법': 'gukbae', '정보공개법': 'jeonggong',
        '개인정보보호법': 'gaeinjeongbo', '행정대집행법': 'daejiphaeng', '토지보상법': 'tobo', '질서위반행위규제법': 'jilseo', '행정조사기본법': 'haengjosa', '민원처리법': 'minwon',
        '행정규제기본법': 'gyuje', '지방자치법': 'jibangjachi', '국가공무원법': 'gukgamu', '지방공무원법': 'jibanggongmu', '경찰관직무집행법': 'gyeongjik',
        '형법': 'hyeongbeop', '형사소송법': 'hyeongso', '민법': 'minbeop', '민사소송법': 'minso', '민사집행법': 'minjip', '주택임대차보호법': 'jutaekimdae',
        '상가건물임대차보호법': 'sanggaimdae', '가등기담보등에관한법률': 'gadeunggi', '집합건물의소유및관리에관한법률': 'jiphap', '부동산실권리자명의등기에관한법률': 'silmyeong',
        '부동산등기법': 'deunggi', '공인중개사법': 'junggae', '부동산거래신고등에관한법률': 'georaesingo', '국토의계획및이용에관한법률': 'gukto', '도시개발법': 'dosigaebal',
        '도시및주거환경정비법': 'dosijeongbi', '주택법': 'jutaek', '건축법': 'geonchuk', '농지법': 'nongji', '공간정보의구축및관리등에관한법률': 'gonggan', '지방세법': 'jibangse',
        '소득세법': 'sodeukse', '종합부동산세법': 'jongbu', '소방기본법': 'sobanggibon', '화재의예방및안전관리에관한법률': 'hwajaeyebang', '소방시설설치및관리에관한법률': 'sobangsiseol',
        '소방시설공사업법': 'sobanggongsa', '위험물안전관리법': 'wiheommul', '다중이용업소의안전관리에관한특별법': 'dajung', '근로기준법': 'geungi', '노동조합및노동관계조정법': 'nojo',
        '최저임금법': 'choejeo', '남녀고용평등과일·가정양립지원에관한법률': 'gogyongpyeongdeung', '근로자퇴직급여보장법': 'toejik', '기간제및단시간근로자보호등에관한법률': 'gigan',
        '파견근로자보호등에관한법률': 'pagyeon', '산업안전보건법': 'sanan', '산업재해보상보험법': 'sanjae', '고용보험법': 'goyongbohum', '상법': 'sangbeop', '어음법': 'eoeum',
        '수표법': 'supyo', '국세기본법': 'guksegibon', '국세징수법': 'guksejingsu', '법인세법': 'beobinse', '부가가치세법': 'bugase', '상속세및증여세법': 'sangjeung', '관세법': 'gwanse',
        '경비업법': 'gyeongbi', '청원경찰법': 'cheongwongyeong', '사회보장기본법': 'sabogibon', '사회복지사업법': 'sabosaeop', '국민기초생활보장법': 'gicho', '국민연금법': 'yeongeum',
        '국민건강보험법': 'geonbo', '노인복지법': 'noin', '아동복지법': 'adong', '장애인복지법': 'jangae', '긴급복지지원법': 'gingeup', '의료급여법': 'uiryogeubyeo',
        '노인장기요양보험법': 'janggiyoyang', '사회보장급여의이용·제공및수급권자발굴에관한법률': 'sabogeubyeo',
        '형의집행및수용자의처우에관한법률': 'hyeongjiphaeng', '보호관찰등에관한법률': 'bohogwanchal', '소년법': 'sonyeon', '국가경찰과자치경찰의조직및운영에관한법률': 'gyeongchalbeop',
        '경찰공무원법': 'gyeonggongmu', '도로교통법': 'dorogyotong', '지방재정법': 'jibangjaejeong', '주민투표법': 'juminpyo', '국가재정법': 'gukgajaejeong', '공직자윤리법': 'gongjayunri',
        '의료법': 'uiryo', '지역보건법': 'jiyeokbogeon', '감염병의예방및관리에관한법률': 'gamyeombyeong', '특정범죄가중처벌등에관한법률': 'teukga', '성폭력범죄의처벌등에관한특례법': 'seongpok',
        '통신비밀보호법': 'tongbi', '형사소송규칙': 'hyeongsogyuchik', '집회및시위에관한법률': 'jipsi', '집시법': 'jipsi'}
PMIN = int(os.environ.get('LAW_PAGE_MIN', '4'))  # 조문 페이지: 조문 명시 문항이 이 수 이상인 조문만 (얇은 페이지 금지)
PMAX = 300
ARTS = {}
try:
    ARTS = json.load(open(os.path.join(R, 'data', 'law', 'articles.json'), encoding='utf-8'))
except Exception:
    pass
try:
    from law_summary import SUMMARY  # 핵심 정리(직접 작성) {('헌법', 37): [줄, ...]}
except Exception:
    SUMMARY = {}


def nk(s):
    return re.sub(r'\s+', '', s)


def apage(law, art):
    sl = SLUG.get(nk(law)) or SLUG.get(law)
    return '/ipsi/g/law/%s-%d.html' % (sl, art) if sl else ''


def banner_css():
    """gx.css 의 .gp-bn 배너·.gp 제목 규칙을 그대로 뽑아 페이지 안에도 넣는다 (외부 CSS를 못 받는 미리보기에서도 배너가 보이게)"""
    try:
        g = open(os.path.join(OV, 'assets', 'gx', 'gx.css'), encoding='utf-8').read()
    except Exception:
        return ''
    out = []
    for m in re.finditer(r'(@media[^{]*\{)((?:[^{}]*\{[^}]*\})*)\s*\}|([^{}@]+)\{([^}]*)\}', g):
        if m.group(1):
            inner = ''.join(x.group(0) for x in re.finditer(r'[^{}]+\{[^}]*\}', m.group(2)) if re.search(r'\.gp-(bn|ic|tx|bt)\b|\.gp h2', x.group(0).split('{')[0]))
            if inner:
                out.append(m.group(1) + inner + '}')
        elif re.search(r'\.gp-(bn|ic|tx|bt)\b|\.gp h2', m.group(3)):
            out.append(m.group(3).strip() + '{' + m.group(4) + '}')
    return '<style id="lw-gp">' + '\n'.join(out) + '</style>'


def fname(law):
    return FORMAL.get(law, pretty(law))


def load():
    S = json.load(open(os.path.join(HERE, 'law_stats.json'), encoding='utf-8'))
    return S


def build_subject(g, st):
    est_law = {x['law']: x['n'] for x in st.get('est_laws') or []}
    laws = [dict(l=pretty(x['law']), n=x['n'], n3=x['n3'], e=est_law.get(x['law'], 0)) for x in st['laws'] if x['core'] and not (g != '헌법' and x['law'] == '헌법')]
    if g == '헌법':
        laws = [x for x in laws if x['l'] != '헌법']
    others = [dict(l=pretty(x['law']), n=x['n']) for x in st['laws'] if not x['core'] and x['law'] != '헌법'][:10]
    cards = {}

    def add(law, art, n3, item, how):
        mp = OLDNEW.get(law)
        old = 0
        if mp and item['y'] <= mp['until'] and art in mp['m']:
            old, art = art, mp['m'][art]
        k = (law, art)
        c = cards.setdefault(k, dict(law=law, art=art, n=0, n3=0, e=0, e3=0, items=[], keys=set()))
        key = (item['ex'], item['y'], item['s'], item['n'])
        if key in c['keys']:
            return
        c['keys'].add(key)
        if how == '추정':
            c['e'] += 1
            c['e3'] += item['y'] in RECENT
        else:
            c['n'] += 1
            c['n3'] += item['y'] in RECENT
        c['items'].append([item['y'], '%d %s %s %d번' % (item['y'], item['ex'], item['s'], item['n']), item['page'], item['omr'] + ('&q=%d' % item['n'] if item['omr'] else ''),
                           1 if how == '추정' else 0, item['stem'][:70], old])
    for a in st['articles']:
        if a['sub']:
            continue
        for it in a['items']:
            add(a['law'], a['art'], 0, it, it['how'] if it['how'] == '추정' else '확정')
    for a in st.get('est_articles') or []:
        if a['art'] == 0:
            continue
        for it in a['items'][:15]:
            add(a['law'], a['art'], 0, it, '추정')
    out = []
    for c in cards.values():
        if c['n'] + c['e'] < 2:
            continue
        law, art = c['law'], c['art']
        title = CONST_TITLE.get(art, '') if law == '헌법' else LAW_TITLE.get((law, art), '')
        c['items'].sort(key=lambda x: (-x[0], x[4], x[1]))
        out.append(dict(law=pretty(law), f=fname(law), art=art, title=title, text=CONST_TEXT.get(art, '') if law == '헌법' else '', n=c['n'], n3=c['n3'], e=c['e'], e3=c['e3'],
                        warn=WARN.get((law, art), ''), old=OLDNEW[law]['src'] if law in OLDNEW and any(i[6] for i in c['items']) else '', items=c['items']))
    out.sort(key=lambda x: (-x['n'], -x['e']))
    out = out[:60]
    s = st['stats']
    meta = dict(q=s['q'], lawq=s['with_art'] + s['law_only'], art=s['with_art'], est=s['est'], ex=len(s['exams']), exams=[e[0] for e in s['exams']], yr=s['years'])
    return meta, laws, others, out


def esc(x):
    return html.escape(str(x), quote=True)


def main():
    S = load()
    sys.path.insert(0, os.path.join(R, 'build', 'gx'))
    tpl = open(os.path.join(OV, 'ipsi', 'g', 'gukga9.html'), encoding='utf-8').read()
    head0 = tpl[:tpl.find('<script type="application/ld+json">')]
    brand = re.search(r'<div class="brandbar">.*?</div></div>\n', tpl, re.S).group(0)
    foot = re.search(r'<footer class="site">.*?</footer>\n<script>window\.HL_V=.*?</script>\n<script src="/assets/js/hl\.js[^"]*"></script>', tpl, re.S).group(0)
    os.makedirs(DDIR, exist_ok=True)
    idx, seo, done = [], [], []
    total_q = 0
    for g, slug, tab, desc, exams in SUBJ:
        if g not in S:
            idx.append(dict(k=g, s=slug, t=tab, d=desc, x=exams, off=1))
            continue
        meta, laws, others, cards = build_subject(g, S[g])
        if meta['q'] < 40 or not cards:
            idx.append(dict(k=g, s=slug, t=tab, d=desc, x=exams, off=1))
            continue
        total_q += meta['q']
        done.append((g, tab, meta, laws, cards))
        idx.append(dict(k=g, s=slug, t=tab, d=desc, x=exams, m=meta, laws=laws[:12], others=others, top=[[c['law'], c['art'], c['title'], c['n'], c['e']] for c in cards[:6]]))
    # 조문 페이지 대상: 과목을 합쳐(같은 조문이 여러 과목에 나오면 합침) 조문 명시 문항 PMIN 이상, 많은 순 PMAX 개
    pool = {}
    for g, tab, meta, laws, cards in done:
        for c in cards:
            if not apage(c['law'], c['art']):
                continue
            k = (nk(c['law']), c['art'])
            x = pool.setdefault(k, dict(c, items=[], subj=[], n=0, n3=0, e=0, e3=0, keys=set()))
            x['subj'].append(tab)
            for it in c['items']:
                kk = (it[1],)
                if kk in x['keys']:
                    continue
                x['keys'].add(kk)
                x['items'].append(it)
                if it[4]:
                    x['e'] += 1; x['e3'] += it[0] in RECENT
                else:
                    x['n'] += 1; x['n3'] += it[0] in RECENT
    pages = sorted([x for x in pool.values() if x['n'] >= PMIN], key=lambda x: (-x['n'], -x['n3']))[:PMAX]
    PG = {(nk(x['law']), x['art']): apage(x['law'], x['art']) for x in pages}
    for g, tab, meta, laws, cards in done:
        for c in cards:
            c['p'] = PG.get((nk(c['law']), c['art']), '')
            a = ARTS.get('%s|%d|0' % (c['f'], c['art']))
            if a and not c['text']:
                c['text'], c['title'] = a['text'], c['title'] or a.get('title', '')
        slug = next(x[1] for x in SUBJ if x[0] == g)
        data = dict(k=g, cards=cards, at=TODAY)
        p = os.path.join(DDIR, slug + '.json')
        sj = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
        if not os.path.exists(p) or open(p, encoding='utf-8').read() != sj:
            open(p, 'w', encoding='utf-8').write(sj)
    # 원문 받을 조문 목록(GitHub Actions law-text.yml 이 읽음)
    tg = sorted({(c['f'], c['art'], 0) for _, _, _, _, cards in done for c in cards if c['law'] != '헌법'} | {(x['f'], x['art'], 0) for x in pages if x['law'] != '헌법'})
    tp = os.path.join(R, 'data', 'law', 'targets.json')
    os.makedirs(os.path.dirname(tp), exist_ok=True)
    tj = json.dumps([list(t) for t in tg], ensure_ascii=False)
    if not os.path.exists(tp) or open(tp, encoding='utf-8').read() != tj:
        open(tp, 'w', encoding='utf-8').write(tj)
    # 검색어별 정적 요약(검색엔진·자바스크립트 없이도 보이게)
    for g, tab, meta, laws, cards in done:
        lis = ''.join('<li><b>%s</b>%s — 조문 명시 %d문항%s</li>' % (('<a href="%s">%s 제%d조</a>' % (c['p'], esc(c['law']), c['art'])) if c.get('p') else '%s 제%d조' % (esc(c['law']), c['art']), (' (%s)' % esc(c['title'])) if c['title'] else '', c['n'],
                                                                     (' · 최근 3년 %d' % c['n3']) if c['n3'] else '') for c in [c for c in cards if c['n']][:8])
        lw = ' · '.join('%s %d문항' % (esc(x['l']), x['n']) for x in laws[:6])
        seo.append('<h3>%s 기출 빈출 조문</h3><p>%s %d~%d년 기출 %s문항을 분석했어요. 자주 나온 법령: %s.</p><ul>%s</ul>' % (
            esc(tab), esc(', '.join(meta['exams'][:6])) + (' 등' if len(meta['exams']) > 6 else ''), meta['yr'][0], meta['yr'][1], format(meta['q'], ','), lw, lis))
    title = '법령으로 찾는 기출 — 행정법·헌법·형법·민법 조문별 빈출 순위와 기출 바로 풀기'
    desc = ('국가직·지방직·경찰·법원직·소방·공인중개사 등 공무원·자격증 기출 %s문항을 조문 단위로 분석했어요. 국가배상법 제2조, 헌법 제37조처럼 많이 나온 조문과 그 조문이 나온 '
            '기출 문항(시험·연도·번호)을 보고 바로 풀 수 있어요.') % format(total_q, ',')
    faq = [('법령검색은 어떻게 쓰나요?', '과목 탭을 고르고 많이 나온 조문 카드를 누르면 그 조문이 나온 실제 기출 문항(예: 2024 국가직 7급 행정법 7번)이 연도별로 펼쳐져요. ▶ 바로 풀기를 누르면 그 시험지가 열리고 해당 문항 칸으로 이동해요.'),
           ('국가배상법 제2조는 기출에 몇 번 나왔나요?', '행정법 기출에서 문항 안에 “국가배상법 제2조”가 그대로 나온 문항 수를 세요. 숫자와 문항 목록은 행정법 탭의 조문 카드에서 바로 볼 수 있어요.'),
           ('헌법에서 가장 많이 나온 조문은 무엇인가요?', '조문 번호가 문항에 그대로 나온 것만 세면 헌법재판소법 제68조(헌법소원), 헌법 제10조(인간의 존엄·행복추구권), 제37조 제2항(기본권 제한) 순으로 많아요. ‘주제로 짐작한 문항까지’를 누르면 발문 주제로 짐작한 문항까지 합쳐 봐요.'),
           ('문항 수는 어떻게 세나요?', '문항 안에 “○○법 제N조”가 함께 나온 경우만 ‘조문 명시’로 세고, 법령 이름만 나온 문항은 법령 순위에만 넣어요. 조문 번호 없이 발문 주제로 짐작한 문항은 ‘추정’으로 따로 표시해요. 한 문항에 같은 조문이 여러 번 나와도 1번만 세요.'),
           ('조문 원문은 어디서 가져오나요?', '법제처 국가법령정보센터 공동활용 Open API로 현행 조문을 불러와요. 불러오지 못하면 조문 제목만 보여요.'),
           ('예전 기출의 조문 번호가 지금과 다르면요?', '법이 전부개정되면 번호가 바뀌어요. 예를 들어 지방자치법은 2021년 전부개정으로 주민소송이 제17조에서 제22조로 옮겨졌어요. 대응표가 있는 법은 현행 번호로 모아 보여 주고 ‘옛 제17조’처럼 표시해요.'),
           ('법령이 개정되면 기출 답이 달라지나요?', '그럴 수 있어요. 헌법재판소법처럼 최근 개정된 법은 조문 카드에 개정 안내를 달아 두었어요. 시험 직전에는 시행일 기준 현행 법령을 꼭 확인하세요.'),
           ('어떤 시험 기출을 분석했나요?', '홍라이프 기출에 올라온 국가직·지방직·국회직·법원직·경찰·소방·군무원·해경 공무원 시험과 공인중개사·노무사·세무사·관세사·경비지도사·사회복지사 1급 등 자격증 기출 PDF를 최근 10년 위주로 분석했어요.')]
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": U + PATH, "description": desc, "inLanguage": "ko", "dateModified": TODAY,
           "isPartOf": {"@type": "WebSite", "name": "홍라이프 도구", "url": U + "/"}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": U + "/"},
              {"@type": "ListItem", "position": 2, "name": "시험·자격증", "item": U + "/ipsi/"},
              {"@type": "ListItem", "position": 3, "name": "법령으로 찾는 기출", "item": U + PATH}]},
          {"@context": "https://schema.org", "@type": "Dataset", "name": "공무원·자격증 기출 조문별 출제 빈도", "description": desc, "url": U + PATH, "inLanguage": "ko",
           "creator": {"@type": "Organization", "name": "홍라이프 도구"}, "dateModified": TODAY, "isAccessibleForFree": True},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    h = head0
    full = title + ' | 홍라이프 도구'
    h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % html.escape(full, quote=False), h, count=1, flags=re.S)
    for pat, val in [(r'(<meta name="description" content=")[^"]*', desc), (r'(<link rel="canonical" href=")[^"]*', U + PATH), (r'(<meta property="og:title" content=")[^"]*', full),
                     (r'(<meta property="og:description" content=")[^"]*', desc), (r'(<meta property="og:url" content=")[^"]*', U + PATH)]:
        h = re.sub(pat, lambda m, v=val: m.group(1) + html.escape(v), h, count=1)
    h = re.sub(r'(<meta (?:property="og:image:alt"|name="twitter:image:alt") content=")[^"]*', lambda m: m.group(1) + html.escape(title), h)
    h += ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld)
    h += banner_css() + CSS + '\n</head>\n<body>\n' + brand
    tabs = ''.join('<button type="button" class="lw-tab%s" data-k="%s" role="tab"%s>%s</button>' % (' on' if i == 0 else '', esc(x['k']), ' disabled title="준비 중"' if x.get('off') else '', esc(x['t']))
                   for i, x in enumerate(idx))
    body = BODY.replace('{TABS}', tabs).replace('{TOTAL}', format(total_q, ',')).replace('{NSUB}', str(len(done))).replace('{SEO}', ''.join(seo))
    body = body.replace('{FAQ}', ''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(a)) for q, a in faq)).replace('{TODAY}', TODAY)
    h += '<main class="wrap wide gp lw">\n' + body + '\n</main>\n' + foot + '\n'
    h += '<script>window.LW_IDX=%s;</script>\n' % json.dumps(dict(s=idx, at=TODAY), ensure_ascii=False, separators=(',', ':')) + JS + '\n</body>\n</html>\n'
    old = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else None
    if old != h:
        open(OUT, 'w', encoding='utf-8').write(h)
    gen_pages(pages, head0, brand, foot, done)
    print(OUT, len(h), 'pages', len(pages), 'subjects', [(g, m['q'], len(c)) for g, _, m, _, c in done])


CSS = r'''<style id="lw-css">
/* 법령검색 — 다른 기출 페이지(gx.css .gp 배너·카드·버튼)와 같은 색. 이 페이지 전용은 순위·조문 카드 정도 */
.lw{--ink:#14172F;--ink2:#1B1E3A;--sub:#33385E;--acc:#5E6286;--line:#E1E3F2;--bd:#D6D8E5;--soft:#ECEDF4;--soft2:#F1F2F7;--warn:#8A3A5C}
.lw b,.lw strong{font-weight:600}
.lw .card{min-width:0}
.lw-nums{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:0 0 14px}
.lw-num{background:#fff;border:1px solid var(--line);border-radius:14px;padding:10px 12px;min-width:0}.lw-num b{display:block;font-size:20px;color:#3A3AB0}.lw-num span{font-size:12.5px;color:var(--sub)}
@media(max-width:600px){.lw-nums{grid-template-columns:repeat(2,minmax(0,1fr))}}
.lw-tabs{display:flex;gap:6px;flex-wrap:wrap}
.lw-tab{min-height:34px;padding:0 13px;border-radius:17px;border:1px solid #C9CDE6;background:#fff;color:var(--ink2);cursor:pointer;font:inherit;font-size:14px}
.lw-tab.on{background:#4F4FC4;border-color:#4F4FC4;color:#fff;font-weight:500}.lw-tab:disabled{color:#3A3F63;background:#F4F5FB;cursor:default;border-style:dashed}
.lw-srch{display:flex;gap:6px;margin-top:12px;flex-wrap:wrap}.lw-srch input{flex:1;min-width:0;height:40px;border:1px solid #C9CDE6;border-radius:10px;padding:0 12px;font:inherit;font-size:15px;color:var(--ink);background:#fff}
.lw-srch input::placeholder{color:#4A4F75}
.lw-btn{height:32px;padding:0 12px;border-radius:8px;border:1px solid var(--bd);background:#fff;color:var(--ink2);font:inherit;font-size:13.5px;cursor:pointer;white-space:nowrap;text-decoration:none;display:inline-flex;align-items:center;gap:4px}
.lw-btn.big{height:40px;padding:0 16px;font-size:14.5px}.lw-btn.p{background:#4F4FC4;border-color:#4F4FC4;color:#fff}.lw-btn.on{background:var(--soft);border-color:#B9BCD3;color:var(--ink)}
.lw-hint{font-size:12.5px;color:var(--sub);margin:8px 2px 0}
.lw h2 small{font-size:12.5px;color:var(--sub);font-weight:400}
.lw-cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px}@media(max-width:760px){.lw-cols{grid-template-columns:minmax(0,1fr)}}
.lw-rank{list-style:none;margin:6px 0 0;padding:0}.lw-rank li{display:grid;grid-template-columns:24px minmax(0,1fr) auto;gap:8px;align-items:center;padding:7px 4px;border-bottom:1px dashed var(--line);cursor:pointer;border-radius:8px}
.lw-rank li:hover,.lw-rank li.sel{background:var(--soft2)}.lw-rank li:last-child{border-bottom:0}
.lw-rank li:nth-child(-n+3) .lw-rk{background:#4F4FC4}.lw-rk{font-size:13px;color:#fff;background:#5E6286;border-radius:7px;font-weight:600;text-align:center;line-height:22px}.lw-rn{min-width:0}.lw-rn b{font-weight:500;font-size:14.5px;color:var(--ink)}
.lw-bar{height:6px;border-radius:3px;background:#E6E7EF;margin-top:4px;overflow:hidden}.lw-bar i{display:block;height:100%;background:linear-gradient(90deg,#4F4FC4,#6A5BD6);border-radius:3px}
.lw-rc{font-size:12.5px;color:var(--sub);text-align:right;white-space:nowrap}.lw-rc b{font-size:14px;color:var(--ink)}
.lw-pill{display:inline-block;font-size:11.5px;color:#3E4260;background:#F1F2F7;border:1px solid #D6D8E5;border-radius:6px;padding:0 6px;line-height:18px;white-space:nowrap}
.lw-pill.r{color:#2F3160;background:#E9EAF6;border-color:#C9CDE6}.lw-pill.w{color:var(--warn);background:#FBF0F4;border-color:#F0D6E0}
.lw-oth{margin-top:10px;font-size:13px;color:var(--sub);line-height:1.9}.lw-oth span{display:inline-block;margin-right:10px;white-space:nowrap}
.lw-tog{display:flex;gap:6px;flex-wrap:wrap}
.lw-cards{display:grid;grid-template-columns:minmax(0,1fr);gap:10px;margin-top:12px}
.lw-ac{border:1px solid var(--line);border-radius:14px;padding:12px 14px;background:#fff}.lw-ac.open{border-color:#8F8FE0;box-shadow:0 2px 10px rgba(46,49,96,.07)}
.lw-ach{display:flex;gap:10px;align-items:flex-start}.lw-acn{flex:none;width:30px;height:30px;border-radius:9px;background:#4F4FC4;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:600;font-size:14px}
.lw-acb{flex:1;min-width:0}.lw-act{font-size:15.5px;font-weight:500;color:var(--ink)}.lw-act a{color:inherit;text-decoration:none}.lw-act a:hover{text-decoration:underline}.lw-act small{font-size:13px;color:var(--sub);font-weight:400;margin-left:4px}
.lw-acx{margin:6px 0 0;font-size:13.5px;color:var(--ink2);background:#F6F6FA;border-left:3px solid #8F92D0;border-radius:6px;padding:6px 10px;white-space:pre-line;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.lw-ac.open .lw-acx{-webkit-line-clamp:unset;display:block}
.lw-acm{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-top:8px;font-size:13px;color:var(--sub)}.lw-acm b{color:var(--ink)}
.lw-acw{margin-top:6px;font-size:12.5px;color:var(--warn)}
.lw-acf{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.lw-qs{margin-top:10px;border-top:1px solid var(--line);padding-top:6px}
.lw-qr{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;align-items:center;padding:8px 0;border-bottom:1px dashed var(--line)}.lw-qr:last-child{border-bottom:0}
.lw-qt{min-width:0}.lw-qt a{font-size:14px;color:#2B2E5A;text-decoration:none;font-weight:500;word-break:keep-all}.lw-qt p{margin:2px 0 0;font-size:12.5px;color:var(--sub);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;word-break:keep-all}
.lw-solve{height:28px;padding:0 10px;border-radius:8px;background:#EBEAFB;color:#3A36A0;border:1px solid #CFCDF2;font-size:13px;text-decoration:none;display:inline-flex;align-items:center;white-space:nowrap}
.lw-qyr{font-size:12px;color:var(--sub);margin:8px 0 2px;font-weight:500}
.lw-more{margin-top:8px}
.lw-upd{list-style:none;margin:6px 0 0;padding:0}.lw-upd li{padding:9px 0;border-bottom:1px dashed var(--line);font-size:14px;color:var(--ink)}.lw-upd li:last-child{border-bottom:0}.lw-upd p{margin:2px 0 0;font-size:12.5px;color:var(--sub)}
.lw-legend{font-size:12.5px;color:var(--sub);line-height:1.7;margin-top:8px}
.lw-empty{padding:16px;color:var(--sub);font-size:14px;text-align:center}
.lw-seo h3{font-size:15px;color:#2F3160;margin:16px 0 4px}.lw-seo p,.lw-seo li{font-size:14px;color:var(--ink2)}.lw-seo ul{margin:4px 0 0;padding-left:18px}
.lw-yr{display:flex;align-items:flex-end;gap:4px;height:90px;margin:10px 0 4px}.lw-yr div{flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%}
.lw-yr i{display:block;width:70%;max-width:26px;background:#6A63D6;border-radius:4px 4px 0 0}.lw-yr span{font-size:11px;color:var(--sub);margin-top:3px}.lw-yr b{font-size:11.5px;color:var(--ink);font-weight:500}
.lw-sum{margin:6px 0 0;padding-left:18px}.lw-sum li{margin:4px 0;color:var(--ink2);font-size:14.5px}
.lw-full{margin:4px 0 0;font-size:14.5px;color:var(--ink2);white-space:pre-line;line-height:1.75;background:#F6F6FA;border-left:3px solid #8F92D0;border-radius:8px;padding:10px 12px}
.lw-rel{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.lw-rel a{font-size:13.5px;color:#2B2E5A;border:1px solid var(--bd);border-radius:8px;padding:4px 10px;text-decoration:none;background:#fff}
@media(max-width:600px){.lw-srch input{flex-basis:100%}.lw-srch .lw-btn{flex:1;justify-content:center}.lw-ac{padding:12px 10px}.lw-acn{width:26px;height:26px;font-size:13px}.lw-ach{gap:8px}}
</style>'''

BODY = r'''<header class="gp-bn"><span class="gp-ic"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v16M5 8h14M7 8l-3 6h6zM17 8l-3 6h6zM8 20h8"/></svg></span><div class="gp-tx"><p class="crumb"><a href="/">홈</a> › <a href="/ipsi/">시험·자격증</a> › 법령검색</p><small>법령검색</small><h1>법령으로 찾는 <b>기출</b></h1><p>어떤 조문이 몇 번 나왔는지 보고, 조문을 누르면 그 조문이 나온 실제 기출 문항과 ▶ 바로 풀기가 펼쳐져요.</p></div><a class="gp-bt" href="#lw-artsec">많이 나온 조문 보기</a></header>
<div class="lw-nums" id="lw-nums"></div>
<section class="card">
<div class="lw-tabs" role="tablist" id="lw-tabs">{TABS}</div>
<form class="lw-srch" id="lw-srch" role="search"><input id="lw-q" type="search" placeholder="예: 국가배상법 2조, 헌법 37조, 근로기준법" aria-label="법령·조문 찾기"><button class="lw-btn big p" type="submit">찾기</button><button class="lw-btn big ghost" type="button" id="lw-clr">처음으로</button></form>
<p class="lw-hint" id="lw-exams"></p>
</section>
<div class="lw-cols">
<section class="card"><h2>자주 나온 법령 <small id="lw-lawsub">법령 이름이 나온 문항 수</small></h2><ul class="lw-rank" id="lw-laws"></ul><div class="lw-oth" id="lw-others"></div></section>
<section class="card"><h2>법령 개정·시행 안내 <small>기출 지문이 바뀔 수 있는 개정</small></h2>
<ul class="lw-upd" id="lw-upd"><li><span class="lw-pill w">개정·시행</span> <b>헌법재판소법</b> — 재판소원 도입 (2026.3.12 공포·시행)<p>법원 확정 재판도 헌법소원 대상(제68조·제69조 관련). 2026년 이전 기출의 “법원의 재판을 제외하고는” 지문 주의 · 출처: 법률신문 2026.3.12 보도</p></li>
<li><span class="lw-pill">개정</span> <b>지방자치법</b> — 2021.1.12 전부개정(2022.1.13 시행)<p>조문 번호가 크게 바뀌었어요(주민소송 제17조 → 제22조 등). 2021년까지 기출의 조문 번호는 현행 번호로 모아 보여 줘요.</p></li></ul>
<p class="lw-hint" id="lw-updh">과목을 고르면 그 과목 주요 법령의 시행 예정·최근 개정을 국가법령정보센터에서 불러와요.</p></section>
</div>
<section class="card" id="lw-artsec"><h2>많이 나온 조문 <small id="lw-artsub"></small></h2>
<div class="lw-tog" id="lw-tog"><button class="lw-btn on" data-m="0" type="button">조문 번호가 나온 문항만</button><button class="lw-btn" data-m="1" type="button">주제로 짐작한 문항까지</button></div>
<div class="lw-cards" id="lw-cards"><div class="lw-empty">불러오는 중…</div></div><div class="lw-more"><button class="lw-btn ghost" id="lw-moreC" type="button" hidden>조문 더 보기</button></div>
<p class="lw-legend"><b>세는 방법</b> · <span class="lw-pill r">조문 명시</span> 문항 안에 “○○법 제N조”가 그대로 나온 경우 · <span class="lw-pill">추정</span> 조문 번호는 없지만 발문 주제(예: “재산권에 대한 설명”)로 짐작한 경우 — 따로 표시해요. 한 문항에 같은 조문이 여러 번 나와도 1번만 세요. 조문 원문은 국가법령정보센터 Open API로 불러와요.</p>
</section>
<section class="card lw-seo guide"><h2>과목별 빈출 조문 한눈에</h2><p class="lw-hint">홍라이프 기출 {TOTAL}문항({NSUB}과목) 분석 · {TODAY} 업데이트</p>{SEO}
<h3>이렇게 활용해요</h3><ul><li>시험 직전: ‘최근 3년’ 숫자가 큰 조문부터 원문을 읽고 그 조문 기출을 바로 풀어 보기</li><li>오답 정리: 틀린 문항의 조문을 검색해 같은 조문이 나온 다른 시험 문항까지 한 번에 풀기</li><li>개정 확인: 개정·시행 안내에 뜬 법은 옛 기출 지문이 현행과 다를 수 있으니 원문으로 확인</li></ul></section>
<section class="card faq"><h2>자주 묻는 질문</h2>{FAQ}</section>'''

JS = r'''<script>
(function(){
var API='https://hl-rate.85hongdongwoo.workers.dev';
var IDX=window.LW_IDX,SUB={},G=null,M=0,LAW='',QUERY='',SHOW=10,OPEN={},ART={},HIST={};
var $=function(s){return document.querySelector(s)};
var esc=function(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var fmt=function(n){return Number(n).toLocaleString('ko-KR')};
function S(k){for(var i=0;i<IDX.s.length;i++)if(IDX.s[i].k===k)return IDX.s[i]}
function load(k){var s=S(k);if(SUB[k])return Promise.resolve(SUB[k]);return fetch('/ipsi/g/law/'+s.s+'.json?v='+IDX.at).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){SUB[k]=d;return d})}
function nums(){var d=S(G).m;$('#lw-nums').innerHTML=[[fmt(d.q),S(G).t+' 기출 문항 ('+d.yr[0]+'~'+d.yr[1]+')'],[fmt(d.lawq),'법령 이름이 나온 문항'],[fmt(d.art),'조문 번호까지 나온 문항'],[d.ex+'종','분석한 시험']].map(function(x){return '<div class="lw-num"><b>'+x[0]+'</b><span>'+esc(x[1])+'</span></div>'}).join('');
 $('#lw-exams').textContent='분석한 시험: '+d.exams.join(' · ');}
function laws(){var s=S(G),L=s.laws.slice().sort(function(a,b){return (b.n+(M?b.e:0))-(a.n+(M?a.e:0))}).slice(0,10),mx=Math.max.apply(null,L.map(function(x){return x.n+(M?x.e:0)}).concat([1]));
 $('#lw-lawsub').textContent=M?'법령 이름이 나온 문항 + 주제 추정':'법령 이름이 나온 문항 수';
 $('#lw-laws').innerHTML=L.length?L.map(function(x,i){var v=x.n+(M?x.e:0);return '<li data-law="'+esc(x.l)+'" class="'+(LAW==x.l?'sel':'')+'"><span class="lw-rk">'+(i+1)+'</span><div class="lw-rn"><b>'+esc(x.l)+'</b>'+(M&&x.e?' <span class="lw-pill">추정 +'+x.e+'</span>':'')+'<div class="lw-bar"><i style="width:'+Math.round(v/mx*100)+'%"></i></div></div><span class="lw-rc"><b>'+fmt(v)+'</b>문항<br>최근 3년 '+x.n3+'</span></li>'}).join(''):'<li><span></span><span>법령 이름이 나온 문항이 적어요</span><span></span></li>';
 $('#lw-others').innerHTML=s.others&&s.others.length?'판례·지문 속 다른 법률: '+s.others.slice(0,8).map(function(x){return '<span>'+esc(x.l)+' '+x.n+'</span>'}).join(''):'';}
var nk=function(s){return String(s).replace(/\s+/g,'')};
function match(c){if(LAW&&c.law!=LAW)return false;if(!QUERY)return true;var q=nk(QUERY),m=q.match(/^(.*?)(?:제)?(\d+)조?$/);
 if(m&&m[2]){var lw=m[1].replace(/법$/,'');return (!lw||nk(c.law).indexOf(lw)>=0||nk(c.f).indexOf(lw)>=0)&&c.art==+m[2]}return nk(c.law+c.f+'제'+c.art+'조'+c.title+c.text).indexOf(q)>=0}
function lbl(c){return c.law+' 제'+c.art+'조'}
function cards(){var d=SUB[G];if(!d)return;var C=d.cards.filter(function(c){return M?(c.n+c.e)>0:c.n>0}).filter(match);
 C.sort(function(a,b){return M?(b.n+b.e)-(a.n+a.e):(b.n-a.n)||(b.e-a.e)});
 $('#lw-artsub').textContent=(LAW?LAW+' · ':'')+(M?'조문 명시 + 주제 추정':'조문 번호가 나온 문항 수')+' · 누르면 기출 목록';
 if(!C.length){$('#lw-cards').innerHTML='<div class="lw-empty">찾는 조문이 기출에 조문 번호로 나온 적이 없어요. “주제로 짐작한 문항까지”를 눌러 보세요.</div>';$('#lw-moreC').hidden=true;return}
 $('#lw-cards').innerHTML=C.slice(0,SHOW).map(function(c,i){var k=c.law+'|'+c.art,op=OPEN[k],its=c.items.filter(function(t){return M||!t[4]}),a=ART[k];
  var tt=c.title||(a&&a.title)||'',tx=c.text||(a&&a.text)||'';
  var h='<article class="lw-ac'+(op?' open':'')+'"><div class="lw-ach"><span class="lw-acn">'+(i+1)+'</span><div class="lw-acb"><div class="lw-act">'+esc(lbl(c))+(tt?'<small>'+esc(tt)+'</small>':'')+'</div>'+
  (tx?'<div class="lw-acx">'+esc(tx)+'</div>':'')+
  '<div class="lw-acm"><span class="lw-pill r">조문 명시 <b>'+c.n+'</b>문항</span><span>최근 3년 <b>'+(M?c.n3+c.e3:c.n3)+'</b></span>'+(c.e?'<span class="lw-pill">주제 추정 '+c.e+'</span>':'')+(a&&a.ef?'<span class="lw-pill">현행 시행 '+esc(String(a.ef).replace(/^(\d{4})(\d{2})(\d{2})$/,'$1.$2.$3'))+'</span>':'')+'</div>'+
  (c.warn?'<div class="lw-acw">⚠ '+esc(c.warn)+'</div>':'')+(c.old?'<div class="lw-acw">옛 번호로 나온 기출도 현행 번호로 모았어요 ('+esc(c.old)+')</div>':'')+
  '<div class="lw-acf"><button class="lw-btn" type="button" data-open="'+esc(k)+'">'+(op?'기출 목록 접기 ▴':'기출 '+its.length+'개 보기 ▾')+'</button>'+(c.p?'<a class="lw-btn" href="'+esc(c.p)+'">조문 페이지 →</a>':'')+'</div>';
  if(op){var lim=op===2?its.length:8,yy=0;h+='<div class="lw-qs">';its.slice(0,lim).forEach(function(t){if(t[0]!=yy){yy=t[0];h+='<div class="lw-qyr">'+yy+'년</div>'}
   h+='<div class="lw-qr"><div class="lw-qt"><a href="'+esc(t[2])+'">'+esc(t[1])+'</a>'+(t[4]?' <span class="lw-pill">추정</span>':'')+(t[6]?' <span class="lw-pill">옛 제'+t[6]+'조</span>':'')+'<p>'+esc(t[5])+'</p></div><div>'+(t[3]?'<a class="lw-solve" href="'+esc(t[3])+'">▶ 바로 풀기</a>':'<a class="lw-solve" href="'+esc(t[2])+'">문제 보기</a>')+'</div></div>'});
   if(its.length>lim)h+='<div class="lw-more"><button class="lw-btn ghost" type="button" data-all="'+esc(k)+'">'+(its.length-lim)+'개 더 보기</button></div>';h+='</div>'}
  return h+'</div></div></article>'}).join('');
 $('#lw-moreC').hidden=C.length<=SHOW;}
function art(c){var k=c.law+'|'+c.art;if(ART[k]!==undefined||c.text)return;ART[k]=null;
 fetch(API+'/law/art?law='+encodeURIComponent(c.f)+'&jo='+c.art,{credentials:'omit'}).then(function(r){return r.ok?r.json():null}).then(function(j){if(j&&j.ok&&j.text){ART[k]={title:j.title,text:j.text,ef:j.eff};cards()}}).catch(function(){})}
function hist(){var s=S(G),names=(SUB[G]&&SUB[G].cards||[]).map(function(c){return c.f}).filter(function(v,i,a){return a.indexOf(v)===i}).slice(0,6);if(!names.length||HIST[G]!==undefined)return;HIST[G]=null;
 fetch(API+'/law/hist?laws='+encodeURIComponent(names.join(',')),{credentials:'omit'}).then(function(r){return r.ok?r.json():null}).then(function(j){if(!j||!j.ok||!j.items||!j.items.length)return;HIST[G]=j.items;
  var ul=$('#lw-upd'),f=function(d){return String(d).replace(/^(\d{4})(\d{2})(\d{2})$/,'$1.$2.$3')};
  ul.insertAdjacentHTML('beforeend',j.items.filter(function(x){return x.kind==='예정'||x.ef>=String(new Date().getFullYear()-1)+'0101'}).slice(0,8).map(function(x){return '<li data-g="'+esc(G)+'"><span class="lw-pill'+(x.kind==='예정'?' w':'')+'">'+(x.kind==='예정'?'시행 예정':'개정')+'</span> <b>'+esc(x.name)+'</b> — '+esc(x.rr||'')+' (공포 '+f(x.anc)+' · 시행 '+f(x.ef)+')</li>'}).join(''));
  $('#lw-updh').textContent='국가법령정보센터 기준 · '+j.at}).catch(function(){})}
function show(k){G=k;LAW='';SHOW=10;OPEN={};[].forEach.call(document.querySelectorAll('.lw-tab'),function(x){x.classList.toggle('on',x.dataset.k===k)});
 nums();laws();$('#lw-cards').innerHTML='<div class="lw-empty">불러오는 중…</div>';
 [].forEach.call(document.querySelectorAll('#lw-upd li[data-g]'),function(li){li.hidden=li.dataset.g!==G});
 return load(k).then(function(){cards();hist()}).catch(function(){$('#lw-cards').innerHTML='<div class="lw-empty">지금은 불러오지 못했어요. 잠시 뒤 다시 열어 주세요.</div>'})}
$('#lw-tabs').addEventListener('click',function(e){var b=e.target.closest('.lw-tab');if(!b||b.disabled)return;QUERY='';$('#lw-q').value='';history.replaceState(null,'','#tab='+encodeURIComponent(b.dataset.k));show(b.dataset.k)});
$('#lw-tog').addEventListener('click',function(e){var b=e.target.closest('[data-m]');if(!b)return;M=+b.dataset.m;[].forEach.call(document.querySelectorAll('#lw-tog .lw-btn'),function(x){x.classList.toggle('on',x===b)});laws();cards()});
$('#lw-laws').addEventListener('click',function(e){var li=e.target.closest('li[data-law]');if(!li)return;LAW=LAW==li.dataset.law?'':li.dataset.law;laws();cards();if(LAW)$('#lw-artsec').scrollIntoView({behavior:'smooth',block:'start'})});
$('#lw-cards').addEventListener('click',function(e){var b=e.target.closest('[data-open]');if(b){var k=b.dataset.open;if(OPEN[k])delete OPEN[k];else{OPEN[k]=1;var c=SUB[G].cards.filter(function(c){return c.law+'|'+c.art===k})[0];if(c)art(c)}cards();return}
 var a=e.target.closest('[data-all]');if(a){OPEN[a.dataset.all]=2;cards()}});
$('#lw-moreC').addEventListener('click',function(){SHOW+=10;cards()});
$('#lw-srch').addEventListener('submit',function(e){e.preventDefault();QUERY=$('#lw-q').value.trim();LAW='';SHOW=10;if(!QUERY){cards();return}
 var cnt=function(k){return (SUB[k]?SUB[k].cards:[]).filter(match).reduce(function(t,c){return t+c.n+c.e/10},0)};
 var ks=IDX.s.filter(function(s){return !s.off}).map(function(s){return s.k});
 Promise.all(ks.map(function(k){return load(k).catch(function(){})})).then(function(){var best=G,bv=cnt(G);ks.forEach(function(k){var v=cnt(k);if(v>bv*1.5&&v>bv){best=k;bv=v}});
  if(best!==G){var q=QUERY;show(best).then(function(){QUERY=q;$('#lw-q').value=q;fin()})}else fin()});
 function fin(){if(!SUB[G].cards.filter(function(c){return c.n>0}).filter(match).length){M=1;[].forEach.call(document.querySelectorAll('#lw-tog .lw-btn'),function(x){x.classList.toggle('on',x.dataset.m==='1')})}laws();cards();$('#lw-artsec').scrollIntoView({behavior:'smooth',block:'start'})}});
$('#lw-clr').addEventListener('click',function(){QUERY='';LAW='';$('#lw-q').value='';SHOW=10;OPEN={};laws();cards()});
var AL={'형법':'형사법','형사소송법':'형사법','민법':'민사법','민사소송법':'민사법','소방법령':'소방','소방관계법규':'소방','지방자치론':'지방자치','공인중개사':'부동산','관세법':'세법','근로기준법':'노동법','사회복지':'사회복지법제'};
var h=decodeURIComponent(location.hash.slice(1)).replace(/^tab=/,'');h=AL[h]||h;show(S(h)&&!S(h).off?h:IDX.s[0].k);
})();
</script>'''

def gen_pages(pages, head0, brand, foot, done):
    """조문별 정적 페이지 /ipsi/g/law/<슬러그>-<조>.html — 원문·출제 통계·기출 목록(▶ 바로 풀기)·핵심 정리·FAQ (JS 없이 보임)"""
    want = set()
    bylaw = {}
    for x in pages:
        bylaw.setdefault(nk(x['law']), []).append(x)
    for x in pages:
        law, art = x['law'], x['art']
        url = apage(law, art)
        want.add(os.path.basename(url))
        a = ARTS.get('%s|%d|0' % (x['f'], art))
        title = x['title'] or (a or {}).get('title', '')
        text = (CONST_TEXT.get(art, '') if law == '헌법' else '') or (a or {}).get('text', '')
        eff = (a or {}).get('eff', '')
        lab = '%s 제%d조' % (law, art)
        its = sorted(x['items'], key=lambda t: (t[4], -t[0], t[1]))
        fx = [t for t in its if not t[4]]
        es = [t for t in its if t[4]]
        yrs = {}
        for t in fx:
            yrs[t[0]] = yrs.get(t[0], 0) + 1
        exs = {}
        for t in fx:
            e = re.sub(r'^\d{4} ', '', t[1]).rsplit(' ', 2)[0]
            exs[e] = exs.get(e, 0) + 1
        ptitle = '%s 기출 — 출제 %d회·최근 3년 %d회, 조문·기출문제 바로 풀기' % (lab, x['n'], x['n3'])
        desc = '%s%s 기출문제 %d문항(최근 3년 %d문항)을 시험·연도·번호별로 모았어요. %s 조문 내용과 출제 경향을 보고 ▶ 바로 풀기로 그 문항을 풀어 보세요.' % (
            lab, ('(%s)' % title) if title else '', x['n'], x['n3'], ', '.join(list(exs)[:3]) + (' 등' if len(exs) > 3 else '') + ' 기출 포함.')
        summ = SUMMARY.get((nk(law), art)) or SUMMARY.get((law, art)) or []
        faq = [('%s는 기출에 몇 번 나왔나요?' % lab, '홍라이프가 분석한 %d~%d년 공무원·자격증 기출에서 문항 안에 “%s”가 그대로 나온 문항이 %d개예요(최근 3년 %d개). 아래 목록에서 시험·연도·번호를 보고 바로 풀 수 있어요.' % (
                    min(yrs) if yrs else 2017, max(yrs) if yrs else 2026, lab, x['n'], x['n3'])),
               ('%s는 어떤 시험에 많이 나오나요?' % lab, '많이 나온 시험은 %s 순이에요.' % ', '.join('%s %d문항' % (k, v) for k, v in sorted(exs.items(), key=lambda kv: -kv[1])[:4])),
               ('%s 원문은 어디서 확인하나요?' % lab, '이 페이지의 조문 내용은 법제처 국가법령정보센터 Open API로 받은 현행 조문이에요%s. 시험 직전에는 시행일 기준 현행 법령을 다시 확인하세요.' % (' (조문 시행 %s)' % re.sub(r'^(\d{4})(\d{2})(\d{2})$', r'\1.\2.\3', eff) if eff else '')),
               ('예전 기출과 지금 조문이 다를 수 있나요?', '네. 법이 개정되면 조문 번호나 내용이 바뀌어 옛 기출의 정답이 달라질 수 있어요. %s' % (x['warn'] or x['old'] or '개정 여부는 국가법령정보센터 연혁에서 확인하세요.'))]
        if law == '헌법':
            faq[2] = ('%s 원문은 어디서 확인하나요?' % lab, '대한민국헌법은 1987년 10월 29일 전부개정(1988년 2월 25일 시행) 뒤 바뀌지 않았어요. 이 페이지의 조문 내용은 그 원문이에요.')
        ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": U + "/"},
                  {"@type": "ListItem", "position": 2, "name": "시험·자격증", "item": U + "/ipsi/"},
                  {"@type": "ListItem", "position": 3, "name": "법령으로 찾는 기출", "item": U + PATH},
                  {"@type": "ListItem", "position": 4, "name": lab + ' 기출', "item": U + url}]},
              {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": aa}} for q, aa in faq]}]
        h = head0
        full = ptitle + ' | 홍라이프 도구'
        h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % html.escape(full, quote=False), h, count=1, flags=re.S)
        for pat, val in [(r'(<meta name="description" content=")[^"]*', desc), (r'(<link rel="canonical" href=")[^"]*', U + url), (r'(<meta property="og:title" content=")[^"]*', full),
                         (r'(<meta property="og:description" content=")[^"]*', desc), (r'(<meta property="og:url" content=")[^"]*', U + url)]:
            h = re.sub(pat, lambda m, v=val: m.group(1) + html.escape(v), h, count=1)
        h = re.sub(r'(<meta (?:property="og:image:alt"|name="twitter:image:alt") content=")[^"]*', lambda m: m.group(1) + html.escape(ptitle), h)
        h += ''.join('<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False) for o in ld) + banner_css() + CSS + '\n</head>\n<body>\n' + brand
        b = ('<header class="gp-bn"><span class="gp-ic"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v16M5 8h14M7 8l-3 6h6zM17 8l-3 6h6zM8 20h8"/></svg></span>'
             '<div class="gp-tx"><p class="crumb"><a href="/">홈</a> › <a href="/ipsi/">시험·자격증</a> › <a href="%s">법령검색</a> › %s</p><small>조문별 기출 · %s</small><h1>%s <b>기출</b>%s</h1>'
             '<p>출제 %d회 · 최근 3년 %d회 — 이 조문이 나온 기출 문항을 모두 모았어요.</p></div><a class="gp-bt" href="#lw-q">기출 바로 풀기</a></header>') % (
            PATH, esc(lab), esc(' · '.join(dict.fromkeys(x['subj']))), esc(lab), (' <span style="font-size:15px;font-weight:400">(%s)</span>' % esc(title)) if title else '', x['n'], x['n3'])
        b += '<div class="lw-nums"><div class="lw-num"><b>%d</b><span>조문 명시 문항</span></div><div class="lw-num"><b>%d</b><span>최근 3년(2024~26)</span></div><div class="lw-num"><b>%d종</b><span>출제된 시험</span></div><div class="lw-num"><b>%s</b><span>마지막 출제</span></div></div>' % (
            x['n'], x['n3'], len(exs), max(yrs) if yrs else '-')
        if text:
            b += '<section class="card"><h2>%s 조문 내용%s</h2>' % (esc(lab), (' <small>%s</small>' % esc(title)) if title else '')
            if text:
                b += '<div class="lw-full">%s</div><p class="lw-hint">%s</p>' % (esc(text), '대한민국헌법(1987.10.29 전부개정, 1988.2.25 시행) 원문' if law == '헌법' else '출처: 법제처 국가법령정보센터 Open API · 현행 조문%s · %s 받음' % (
                    (' (시행 %s)' % re.sub(r'^(\d{4})(\d{2})(\d{2})$', r'\1.\2.\3', eff)) if eff else '', (a or {}).get('at', TODAY)))
            b += '</section>'
        if summ:
            b += '<section class="card"><h2>핵심 정리 <small>예시 정리 · 시험 전 원문으로 확인하세요</small></h2><ul class="lw-sum">%s</ul></section>' % ''.join('<li>%s</li>' % esc(l) for l in summ)
        if x['warn'] or x['old']:
            b += '<section class="card"><h2>개정 주의</h2><p class="lw-acw" style="font-size:14px">⚠ %s</p></section>' % esc(x['warn'] or ('옛 조문 번호로 나온 기출도 현행 번호로 모았어요 — ' + x['old']))
        mx = max(yrs.values()) if yrs else 1
        b += '<section class="card"><h2>출제 경향 <small>조문 명시 문항 · 연도별</small></h2><div class="lw-yr" role="img" aria-label="연도별 출제 수">%s</div>' % ''.join(
            '<div><b>%s</b><i style="height:%dpx"></i><span>%s</span></div>' % (yrs.get(y, '') or '', max(2, round(60 * yrs.get(y, 0) / mx)) if yrs.get(y) else 2, str(y)[2:]) for y in range(2017, 2027))
        b += '<p class="lw-hint">시험별: %s</p></section>' % esc(' · '.join('%s %d' % (k, v) for k, v in sorted(exs.items(), key=lambda kv: -kv[1])))
        def rows(L):
            out, yy = '', 0
            for t in L:
                if t[0] != yy:
                    yy = t[0]
                    out += '<div class="lw-qyr">%d년</div>' % yy
                out += '<div class="lw-qr"><div class="lw-qt"><a href="%s">%s</a>%s<p>%s</p></div><div>%s</div></div>' % (
                    esc(t[2]), esc(t[1]), (' <span class="lw-pill">옛 제%d조</span>' % t[6]) if t[6] else '', esc(t[5]),
                    ('<a class="lw-solve" href="%s">▶ 바로 풀기</a>' % esc(t[3])) if t[3] else '<a class="lw-solve" href="%s">문제 보기</a>' % esc(t[2]))
            return out
        b += '<section class="card" id="lw-q"><h2>%s 기출문제 <small>%d문항 · ▶ 바로 풀기를 누르면 그 문항 칸으로 이동해요</small></h2><div class="lw-qs" style="border-top:0">%s</div></section>' % (esc(lab), len(fx), rows(fx))
        if es:
            b += '<section class="card"><h2>주제가 같은 기출 <small>조문 번호는 없지만 발문 주제로 짐작한 문항(추정) %d개</small></h2><div class="lw-qs" style="border-top:0">%s</div></section>' % (len(es[:20]), rows(es[:20]))
        rel = [y for y in bylaw.get(nk(law), []) if y['art'] != art][:10]
        b += '<section class="card"><h2>관련 조문</h2><div class="lw-rel">%s<a href="%s">법령검색 첫 화면 →</a></div></section>' % (
            ''.join('<a href="%s">%s 제%d조%s · %d</a>' % (apage(y['law'], y['art']), esc(y['law']), y['art'], (' ' + esc(y['title'])) if y['title'] else '', y['n']) for y in rel), PATH)
        b += '<section class="card faq"><h2>자주 묻는 질문</h2>%s</section>' % ''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(aa)) for q, aa in faq)
        page = h + '<main class="wrap wide gp lw">\n' + b + '\n</main>\n' + foot + '\n</body>\n</html>\n'
        out = os.path.join(DDIR, os.path.basename(url))
        if not os.path.exists(out) or open(out, encoding='utf-8').read() != page:
            open(out, 'w', encoding='utf-8').write(page)
    # 더는 대상이 아닌 옛 조문 페이지 지우기 (이 생성기가 만든 꼴만)
    for f in os.listdir(DDIR):
        if f.endswith('.html') and re.fullmatch(r'[a-z]+-\d+\.html', f) and f not in want:
            os.remove(os.path.join(DDIR, f))


if __name__ == '__main__':
    main()
