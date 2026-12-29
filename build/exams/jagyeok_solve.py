"""국가전문자격(큐넷) 1차 객관식 문제지 → '바로 풀기'(omr.html) 설정표 만들기.
- 문제지 PDF: 큐넷 공식 파일(공공누리 제1유형)을 GitHub 릴리스(qnet-<g>)에서 받아 같은 도메인 저장소(gichul-gong7/q/)에 올린 것.
- 과목·문항수·시간: 각 종목 시험 체계(문제지 표지·큐넷 시험과목)를 따른다. 5지선다.
- 정답: data/jagyeok_keys.json ({gId: {PDF파일명: 정답열}}) — 큐넷 '최종정답' 게시판(cst00310) 파일에서만 채운다.
출력: data/jagyeok_solve.json  {PDF파일명: {g, pdf, n, t, c, secs, part}}  (생성기 gen_exams_more.py 가 읽음)
     data/jagyeok_solve_meta.json  (어느 저장소 폴더에 무엇이 있는지·크기·출처)
사용: python3 build/exams/jagyeok_solve.py [호스팅 폴더 루트=/home/claude]"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data')
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'
HOSTS = ['gichul-gong7', 'gichul-gong8']  # /<repo>/q/<fileSeq>_<n>.pdf
Q = json.load(open(os.path.join(D, 'qnet.json'), encoding='utf-8'))
PM = json.load(open(os.path.join(D, 'qnet_pdf.json'), encoding='utf-8'))
TARGET = {'60', '09', '08', '24', '05', '51', '22', '31', '59', '52'}
SKIP = {'2200822_3.pdf'}  # 같은 묶음의 중복 A형

def S(*xs): return '|'.join(f'{a}:{b}' for a, b in xs)

def rule(g, r, lab, fn):
    """(n, t, secs, part) 또는 None(주관식·모르는 형식)"""
    t = r['title']; idx = int(re.search(r'_(\d+)\.pdf$', fn).group(1)); seq = fn.split('_')[0]
    if 'B형' in lab: return None
    if g == '08':
        if '1차' in lab: return 80, 100, S(('부동산학개론', 40), ('민법 및 민사특별법', 40)), '1차'
        if '2차' in lab and '2교시' in lab: return 40, 50, S(('부동산공시법령 및 부동산세법', 40)), '2차 2교시'
        if '2차' in lab and '1교시' in lab: return 80, 100, S(('공인중개사법령 및 중개실무', 40), ('부동산공법', 40)), '2차 1교시'
        if '2차' in lab: return 120, 150, S(('공인중개사법령 및 중개실무', 40), ('부동산공시법령 및 부동산세법', 40), ('부동산공법', 40)), '2차'  # 2016년 이전 2차 문제지 순서: 41~80 공시·세법, 81~120 공법(최종정답표 확인)
        return None
    if g == '60':
        if not re.search(r'1\s*차', t): return None
        if '1교시' in lab and seq == '2121136':  # 2015년 1교시는 민법·경제원론 80문항(문제지·최종정답표 확인, 부동산학원론 없음)
            return 80, 80, S(('민법', 40), ('경제원론', 40)), '1차 1교시'
        if '2교시' in lab and seq == '2121136':  # 2015년 2교시 과목명은 부동산관계법규
            return 80, 80, S(('부동산관계법규', 40), ('회계학', 40)), '1차 2교시'
        if '1교시' in lab: return 120, 120, S(('민법', 40), ('경제학원론', 40), ('부동산학원론', 40)), '1차 1교시'
        if '2교시' in lab: return 80, 80, S(('감정평가관계법규', 40), ('회계학', 40)), '1차 2교시'
        return None
    if g == '09':
        if re.search(r'1\s*차', t): return 80, 80, S(('법학개론', 40), ('민간경비론', 40)), '1차'
        if re.search(r'2\s*차', t):
            el = (['경호학', '범죄학', '소방학'] if '일반' in t else ['기계경비개론', '기계경비기획 및 설계'] if '기계' in t else [])
            if idx > len(el): return None
            kind = '일반' if '일반' in t else '기계'
            return 80, 80, S(('경비업법(청원경찰법 포함)', 40), (el[idx - 1], 40)), f'2차 {kind}경비 · {el[idx - 1]}'
        return None
    if g == '24':
        if not re.search(r'1\s*차', t): return None
        if seq == '2195189' and idx == 1:  # 2009년은 과목 체계가 달랐음(최종정답표·문제지 확인)
            return 160, 160, S(('관세법개론', 40), ('대외무역법 및 외국환거래법', 40), ('행정법개론', 40), ('무역영어', 40)), '2009년 1차'
        if seq == '2195189':  # 2009~2020년 1차 묶음(파일 순서 = 연도 순, 끝장 표기로 2018~2020 확인)
            return 160, 160, S(('관세법개론', 40), ('무역영어', 40), ('내국소비세법', 40), ('회계학', 40)), f'{2008 + idx}년 1차'
        if '1교시' in lab: return 80, 80, S(('관세법개론', 40), ('무역영어', 40)), '1차 1교시'
        if '2교시' in lab: return 80, 80, S(('내국소비세법', 40), ('회계학', 40)), '1차 2교시'
        return None
    if g == '05':
        el = {'2182807_1.pdf': '경영학개론', '2182807_2.pdf': '경제학원론', '2186568_1.pdf': '경영학개론', '2186569_1.pdf': '경제학원론'}.get(fn)
        if not el: return None
        return 125, 125, S(('노동법(1)', 25), ('노동법(2)', 25), ('민법', 25), ('사회보험법', 25), (el, 25)), f'1차 ({el} 선택)'
    if g == '51':
        if not re.search(r'1\s*차', t): return None
        sub = {'2198302_1.pdf': '민법개론', '2198302_3.pdf': '산업재산권법', '2198302_5.pdf': '자연과학개론'}.get(fn)
        if not sub:
            m = re.search(r'([123])교시', lab)
            if not m: return None
            sub = ['산업재산권법', '민법개론', '자연과학개론'][int(m.group(1)) - 1]
        kyo = {'산업재산권법': 1, '민법개론': 2, '자연과학개론': 3}[sub]
        return 40, (60 if kyo == 3 else 70), S((sub, 40)), f'1차 {kyo}교시 {sub}'
    if g == '22':
        if not re.search(r'1\s*차', t): return None
        if '1교시' in lab: return 80, 80, S(('재정학', 40), ('세법학개론', 40)), '1차 1교시'
        if '2교시' in lab:
            # 같은 묶음 안 2교시 A형 순서 = 선택과목 민법·상법·행정소송법 (2024년 파일명으로 확인)
            same = [u.rsplit('/', 1)[1] for l, u in PM.get(seq, []) if '2교시' in l and 'B형' not in l]
            el = ['민법', '상법', '행정소송법']
            k = same.index(fn) if fn in same else -1
            if not 0 <= k < 3: return None
            return 80, 80, S(('회계학개론', 40), (el[k], 40)), f'1차 2교시 ({el[k]} 선택)'
        return None
    if g == '59':
        if not re.search(r'1\s*차', t): return None
        if '1교시' in lab: return 80, 100, S(('회계원리', 40), ('공동주택시설개론', 40)), '1차 1교시'
        if '2교시' in lab: return 40, 50, S(('민법', 40)), '1차 2교시'
        return None
    if g == '52':
        if '1교시' in lab: return 50, 50, S(('인간행동과 사회환경', 25), ('사회복지조사론', 25)), '1교시 사회복지기초'
        if '2교시' in lab: return 75, 75, S(('사회복지실천론', 25), ('사회복지실천기술론', 25), ('지역사회복지론', 25)), '2교시 사회복지실천'
        if '3교시' in lab: return 75, 75, S(('사회복지정책론', 25), ('사회복지행정론', 25), ('사회복지법제론', 25)), '3교시 사회복지정책과 제도'
        return None
    return None

out, meta = {}, {'source': '한국산업인력공단 큐넷(Q-Net) 기출문제 게시판 공식 파일 (공공누리 제1유형, 출처표시)', 'hosts': {}, 'files': {}}
for r in Q['rows']:
    g = r['g']
    if g not in TARGET: continue
    for name, path, seq in r['files']:
        for lab, u in PM.get(seq, []):
            fn = u.rsplit('/', 1)[1]
            if fn in SKIP or not fn.lower().endswith('.pdf'): continue   # 한글 파일(hwp)은 풀이 대상 아님
            x = rule(g, r, lab, fn)
            if not x: continue
            host = next((h for h in HOSTS if os.path.exists(os.path.join(ROOT, h, 'q', fn))), None)
            n, t, secs, part = x
            assert sum(int(s.split(':')[1]) for s in secs.split('|')) == n, (fn, secs, n)
            rec = {'g': g, 'n': n, 't': t, 'c': 5, 'secs': secs, 'part': part, 'row': r['seq'], 'release': u}
            if host:
                rec['pdf'] = f'/{host}/q/{fn}'
                sz = os.path.getsize(os.path.join(ROOT, host, 'q', fn))
                meta['hosts'].setdefault(host, {'files': 0, 'bytes': 0}); meta['hosts'][host]['files'] += 1; meta['hosts'][host]['bytes'] += sz
            out[fn] = rec
            meta['files'][fn] = {'host': host, 'q': r['q'], 'y': r['y'], 'title': r['title'], 'part': part}
# 추가 26종목 (2026-12-29): jagyeok_solve2.py 가 만든 표. 문제지는 gichul-gong3·4·7·8 /q/ 에 올려 둠(로컬 사본 없음 → 크기는 표에 적힌 값)
S2 = json.load(open(os.path.join(D, 'jagyeok_solve2.json'), encoding='utf-8')) if os.path.exists(os.path.join(D, 'jagyeok_solve2.json')) else {}
ROWS = {r['seq']: r for r in Q['rows']}
for fn, v in S2.items():
    r = ROWS[v['row']]
    out[fn] = {k: v[k] for k in ('g', 'n', 't', 'c', 'secs', 'part', 'row', 'release')}
    out[fn]['pdf'] = f"/{v['host']}/q/{fn}"
    meta['hosts'].setdefault(v['host'], {'files': 0, 'bytes': 0}); meta['hosts'][v['host']]['files'] += 1; meta['hosts'][v['host']]['bytes'] += v['bytes']
    meta['files'][fn] = {'host': v['host'], 'q': r['q'], 'y': v['y'], 'title': r['title'], 'part': v['part'], 'bytes': v['bytes']}
json.dump(out, open(os.path.join(D, 'jagyeok_solve.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
K = json.load(open(os.path.join(D, 'jagyeok_keys.json'), encoding='utf-8'))
meta['keys'] = {g: len(v) for g, v in K.items()}
for g, v in K.items():
    for fn, key in v.items():
        if fn in out: assert len(key) == out[fn]['n'], (fn, len(key), out[fn]['n'])
json.dump(meta, open(os.path.join(D, 'jagyeok_solve_meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
print('solve rows', len(out), 'hosted', sum(1 for v in out.values() if v.get('pdf')), meta['hosts'])
