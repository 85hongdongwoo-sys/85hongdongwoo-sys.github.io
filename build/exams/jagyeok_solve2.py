"""국가전문자격(큐넷) 추가 26종목 1차 객관식 문제지 → '바로 풀기' 설정표 (2026-12-29)
jagyeok_solve.py 의 rule()과 같은 역할을 종목별 표로 정리. 과목·문항수는 큐넷 시험과목 안내(qnet_info.json)와
문제지 본문(과목 머리글·문항 번호, 표지의 시험시간)을 직접 확인해 맞춘 것. 주관식·논술(2차·준학예사 1교시 등)은 넣지 않음.
사용: python3 build/exams/jagyeok_solve2.py <문제지 PDF 폴더>   → data/jagyeok_solve2.json
  PDF 폴더의 <fileSeq>_<n>.pdf 를 읽어 쪽수·문항 번호·⑤ 유무를 확인(텍스트 없는 스캔본은 쪽수만 확인).
jagyeok_solve.py 가 이 파일을 합쳐 jagyeok_solve.json 을 만든다."""
import json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data')
PDIR = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/qwork/pdf'
Q = json.load(open(os.path.join(D, 'qnet.json'), encoding='utf-8'))
PM = json.load(open(os.path.join(D, 'qnet_pdf.json'), encoding='utf-8'))
NEW = '07 33 34 35 36 37 38 39 40 41 42 45 46 49 50 54 56 57 61 62 63 64 66 67 72 73'.split()
Y0 = 2017


def S(*xs): return '|'.join(f'{a}:{b}' for a, b in xs)


def probe(fn):
    p = os.path.join(PDIR, fn)
    if not os.path.exists(p): return None
    info = subprocess.run(['pdfinfo', p], capture_output=True, text=True).stdout
    pg = int((re.search(r'Pages:\s+(\d+)', info) or [0, 0])[1])
    t = subprocess.run(['pdftotext', '-layout', p, '-'], capture_output=True, text=True).stdout
    qs = [int(m) for m in re.findall(r'(?m)^\s*(\d{1,3})\s*\.\s*\S', t) if int(m) <= 200]
    return {'pages': pg, 'text': len(t.strip()) > 1500, 'maxq': max(qs) if qs else 0, 'five': '⑤' in t, 'body': t}


def rule(g, r, lab, fn, fname, pr):
    """(n, t, secs, part) 또는 None"""
    T = r['title'] + ' ' + fname; y = int(r['y'] or 0)
    two = re.search(r'2\s*차', r['title'] + lab) and not re.search(r'1\s*차', r['title'] + lab)
    if pr and pr['pages'] < 5: return None          # 최종정답 한 장짜리 등
    if g == '07':
        if two or '2차' in lab: return None
        return 120, 120, S(('경제법', 40), ('민법', 40), ('경영학', 40)), '1차'
    if g == '33':
        if two or '2차' in lab: return None
        return 100, 75, S(('소방학개론', 25), ('구급 및 응급처치론', 25), ('재난관리론', 25), ('교육학개론', 25)), '1차 (4과목 중 3과목 선택)'
    if g == '34':
        if two or '2차' in lab: return None
        return 125, 125, S(('소방안전관리론 및 화재역학', 25), ('소방수리학·약제화학 및 소방전기', 25), ('소방관련법령', 25), ('위험물의 성상 및 시설기준', 25), ('소방시설의 구조원리', 25)), '1차'
    if g == '35':
        if '2교시' not in lab: return None           # 1교시는 선택과목 논술
        return 40, 40, S(('박물관학', 40)), '2교시 박물관학'
    if g == '36':
        if '1교시' not in lab: return None           # 2교시는 주관식 문항이 섞임
        return 80, 100, S(('한국어학', 60), ('일반언어학 및 응용언어학', 20)), '1교시'
    if g == '37':
        if y >= 2023: return 100, 100, S(('국사', 25), ('관광자원해설', 25), ('관광법규', 25), ('관광학개론', 25)), '1차'
        if '1교시' in lab: return 50, 50, S(('국사', 25), ('관광자원해설', 25)), '1차 1교시'
        if '2교시' in lab: return 50, 50, S(('관광법규', 25), ('관광학개론', 25)), '1차 2교시'
        return None
    if g == '38': return 75, 75, S(('관광법규', 25), ('관광학개론', 25), ('호텔관리론', 25)), '1차'
    if g == '39': return 100, 100, S(('관광법규', 25), ('호텔회계론', 25), ('호텔인사 및 조직관리론', 25), ('호텔마케팅론', 25)), '1차'
    if g == '40': return 50, 100, S(('국사', 15), ('관광자원해설', 10), ('관광법규', 10), ('관광학개론', 15)), '1차'
    if g == '41': return 50, 100, S(('관광법규', 15), ('호텔실무', 35)), '1차'
    if g == '42':
        if '1교시' not in lab or not pr or not pr['text']: return None
        b = pr['body']
        law = '국가유산관련법령' if '국가유산관련법령' in b else '문화재관련법령'
        maj = next((m for m in ('한국건축사', '화학', '토양학', '조경사') if re.search(r'(?m)^\s*' + r'\s*'.join(m) + r'\s*$', b)), None)
        if not maj: return None
        grp = {'한국건축사': '보수·단청·실측설계', '화학': '보존과학', '토양학': '식물보호', '조경사': '조경'}[maj]
        if pr['maxq'] > 60: return 75, 80, S((law, 25), ('한국사', 25), (maj, 25)), f'1교시 {grp} ({maj})'
        return 50, 55, S((law, 25), (maj, 25)), f'1교시 {grp} ({maj})'
    if g == '45':
        if two: return None
        return 100, 120, S(('농산물품질관리 관계법령', 25), ('원예작물학', 25), ('수확 후 품질관리론', 25), ('농산물유통론', 25)), '1차'
    if g == '46':
        b = pr['body'] if pr else ''
        m = re.search(r'상품성\s*평가\s*\((\S{2})\)', b) or re.search(r'(청과|수산|약용|양곡|축산|화훼)', lab + ' ' + fname)
        if not m: return None
        k = m.group(1)
        return 75, 90, S(('농수산물 유통 및 가격안정에 관한 법률', 25), (f'상품성 평가({k})', 25), ('농수산물 유통론', 25)), f'1차 {k}부류'
    if g in ('49', '50'):
        if two: return None
        sub2 = '회계학개론' if g == '49' else ('산업경영공학' if y >= 2022 else '공업경영학')
        sub3 = '경영학' if g == '49' else '자연과학개론'
        if y >= 2023: return 125, 125, S(('중소기업관계법령', 25), (sub2 if g == '50' else '회계학개론', 25), (sub3, 25), ('기업진단론', 25), ('조사방법론', 25)), '1차'
        k = 1 if '1교시' in lab else 2 if '2교시' in lab else 0
        if not k: return None
        per = 25 if y >= 2021 else 40
        if k == 1:
            a = [('중소기업관련법령', per)] + ([('회계학개론', per), ('경영학', per)] if g == '49' and y == 2022 else [('경영학', per), ('회계학개론', per)] if g == '49' else [(sub2, per), ('자연과학개론', per)])
            return 3 * per, 3 * per, S(*a), '1차 1교시'
        if y == 2022: return 50, 50, S(('기업진단론', 25), ('조사방법론', 25)), '1차 2교시'
        return 3 * per, 3 * per, S(('기업진단론', per), ('조사방법론', per), ('영어', per)), '1차 2교시'
    if g == '54':
        if two: return None
        gr = re.search(r'([123])\s*급', fname)
        if not gr: return None
        hoe = re.search(r'제\s*(\d+)\s*회', r['title'])
        return 80, 120, S(('수처리공정', 20), ('수질분석 및 관리', 20), ('설비운영', 20), ('정수시설 수리학', 20)), (f'제{hoe.group(1)}회 ' if hoe else '') + f'{gr.group(1)}급 1차'
    if g in ('56', '57'):
        if two: return None
        return 75, 90, S(('산업안전보건법령', 25), ('산업안전일반' if g == '56' else '산업위생일반', 25), ('기업진단·지도', 25)), '1차'
    if g == '61':
        if '1교시' in lab: return 120, 120, S(('물류관리론', 40), ('화물운송론', 40), ('국제물류론', 40)), '1교시'
        if '2교시' in lab: return 80, 80, S(('보관하역론', 40), ('물류관련법규', 40)), '2교시'
        return None
    if g == '62': return 50, 50, S(('검수에 관한 일반적 지식', 25), ('영어', 25)), '1차'
    if g == '63': return 75, 75, S(('선박의 구조 및 흘수계산방법', 25), ('검량에 관한 일반적 지식', 25), ('영어', 25)), '1차'
    if g == '64': return 100, 100, S(('전문분야의 해당과목', 25), ('감정에 관한 일반적 지식', 25), ('선박에 의한 유류오염손해배상', 25), ('영어', 25)), '1차'
    if g == '66':
        if not pr or not pr['text']: return None
        b = pr['body']
        if '(객관식)' in b: return None               # 1급은 주관식 문항이 섞임
        if pr['maxq'] == 80 and '청소년육성제도론' in b:
            m = re.search(r'([23])\s*급\s*(?:1차\s*)?1\s*교시', b) or re.search(r'([23])\s*급', fname)
            if not m: return None
            gr = m.group(1) + '급'
            return 80, 80, S(('청소년육성제도론', 20), ('청소년지도방법론', 20), ('청소년심리 및 상담', 20), ('청소년문화', 20)), f'{gr} 1교시'
        if pr['maxq'] == 80 and '청소년복지' in b: return 80, 80, S(('청소년활동', 20), ('청소년프로그램 개발과 평가', 20), ('청소년문제와 보호', 20), ('청소년복지', 20)), '2급 2교시'
        if pr['maxq'] == 60: return 60, 60, S(('청소년활동', 20), ('청소년프로그램 개발과 평가', 20), ('청소년문제와 보호', 20)), '3급 2교시'
        return None
    if g == '67':
        if not pr or not pr['text']: return None
        b = pr['body']
        if '사례지도' in b and pr['maxq'] == 75: return 75, 75, S(('상담사 교육 및 사례지도', 25), ('청소년 관련 법과 행정', 25), ('상담연구방법론의 실제', 25)), '1급 1교시'
        if '비행상담' in b: return 100, 50, S(('비행상담', 25), ('성상담', 25), ('약물상담', 25), ('위기상담', 25)), '1급 2교시 (4과목 중 2과목 선택)'
        if '이상심리' in b and pr['maxq'] == 100: return 100, 100, S(('청소년 상담의 이론과 실제', 25), ('상담연구방법론의 기초', 25), ('심리측정 평가의 활용', 25), ('이상심리', 25)), '2급 1교시'
        if '학업상담' in b and pr['maxq'] == 100: return 100, 50, S(('진로상담', 25), ('집단상담', 25), ('가족상담', 25), ('학업상담', 25)), '2급 2교시 (4과목 중 2과목 선택)'
        if '발달심리' in b and pr['maxq'] == 100: return 100, 100, S(('발달심리', 25), ('집단상담의 기초', 25), ('심리측정 및 평가', 25), ('상담이론', 25)), '3급 1교시'
        if '학습이론' in b and pr['maxq'] == 75: return 75, 75, S(('학습이론', 25), ('청소년이해론', 25), ('청소년수련활동론', 25)), '3급 2교시'
        return None
    if g == '72': return 100, 120, S(('수산물품질관리 관련법령', 25), ('수산물유통론', 25), ('수확 후 품질관리론', 25), ('수산일반', 25)), '1차'
    if g == '73': return 75, 90, S(('상법 보험편', 25), ('농어업재해보험법령', 25), ('재배학 및 원예작물학', 25)), '1차'
    return None


out, skipped = {}, []
for r in Q['rows']:
    g = r['g']
    if g not in NEW: continue
    yy = r['y'] or next((m.group(1) for f in r['files'] for m in [re.search(r'(20\d\d)\s*년', f[0])] if m), '')
    if not yy or int(yy) < Y0: continue
    r = dict(r, y=yy)
    if re.search(r'2\s*차', r['title']) and not re.search(r'1\s*차', r['title']) and g not in ('36',): continue
    for fname, path, seq in r['files']:
        for lab, u in PM.get(seq, []):
            fn = u.rsplit('/', 1)[1]
            if not fn.lower().endswith('.pdf') or re.search(r'B형|[bB]$', lab) or '정답' in lab: continue
            pr = probe(fn)
            x = rule(g, r, lab, fn, fname, pr)
            if not x: skipped.append(fn); continue
            n, t, secs, part = x
            assert sum(int(s.split(':')[1]) for s in secs.split('|')) == n, (fn, secs, n)
            if pr and pr['text'] and pr['maxq'] and abs(pr['maxq'] - n) > 3 and g != '54':   # 정수시설은 본문 계산식 숫자가 문항 번호처럼 잡혀 제외   # 본문 문항 번호와 안 맞으면 넣지 않음
                skipped.append(fn + f' (문항 {pr["maxq"]}≠{n})'); continue
            out[fn] = {'g': g, 'n': n, 't': t, 'c': 5 if (pr and pr['five']) else 4, 'secs': secs, 'part': part, 'row': r['seq'], 'y': yy, 'release': u,
                       'pages': pr['pages'] if pr else 0, 'scan': bool(pr and not pr['text'])}
json.dump(out, open(os.path.join(D, 'jagyeok_solve2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
print('rows', len(out), 'skipped', len(skipped))
import collections
print(dict(collections.Counter(v['g'] for v in out.values())))
