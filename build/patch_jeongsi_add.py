"""정시 계산기 데이터에 빠진 대학 추가 (대교협 대학어디가 2026 결과 + 2027 요강).
- 진주교육대: 나군 초등교육과, 수능 100% 800점, 국·수·탐(2평균) 백분위 ×2 + 영어 등급 환산 200
"""
import json, os, sys
SITE = sys.argv[1] if len(sys.argv) > 1 else '_site'
P = os.path.join(SITE, 'assets/data/jeongsi2027.json')
ADD = [{
  'u': {"id": "u0000260", "n": "진주교육대", "full": "진주교육대학교", "rg": "경남", "cp": "본교",
        "adm": "https://www.cue.ac.kr/enter", "home": "https://www.cue.ac.kr", "d": 1, "st": "ok",
        "s27": {"t": "진주교육대학교 2027학년도 정시모집 [나]군 모집요강 (대학어디가 대학정보 정시모집요강 파일)",
                "u": "https://www.adiga.kr/cmm/com/file/fileDown.do?fileId=00000000000000257866&fileSn=1&menuId=PCUVTINF2000&downLogYn=Y&unvCd=0000260&searchSyr=2027"},
        "s26": [{"t": "대학어디가(대교협 대입정보포털) 2027학년도 전형 평가기준 및 전년도(2026) 결과공개", "u": "https://www.adiga.kr/uct/acd/ade/criteriaAndResultView.do?menuId=PCUCTACD2000"}],
        "eg": [{"n": "수능(일반학생)", "gun": "나", "ic": 2, "na": ["한국사는 동점자 처리에만 반영"],
                "w": {"k": 25.0, "m": 25.0, "e": 25.0, "i": 25.0},
                "E": ["area", 200.0, [200.0, 194.0, 188.0, 160.0, 140.0, 100.0, 60.0, 20.0, 0.0]],
                "H": ["none", "한국사는 동점자 처리에만 반영"],
                "fx": {"j": "((((V.kp*2)+(V.mp*2))+ENG(V.eg))+(V.t1p+V.t2p))", "b": "pct", "sc": 800, "cmp": 1, "vf": "ok", "cv": 0,
                       "E": [200, 194, 188, 160, 140, 100, 60, 20, 0], "H": [None]*9, "T": {}}}]},
  'row': ['나', '초등교육과', '수능(일반학생)', 134, 4.07, 78.0, 'adiga70', 79.0, 653.0, 659.0, 3, 3.0, 3.0, 0, 0, '', None, 0, 0, 1,
          [75, 65, 96, 1, 95, 1, 3, 3], [83, 72, 70, 1, 85, 1, 6, 3], 27, None, 1, 0],
}]
EX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'jeongsi_add.json')
if os.path.exists(EX):
    ADD += json.load(open(EX, encoding='utf-8'))
if os.path.exists(P):
    D = json.load(open(P, encoding='utf-8'))
    have = {u['id'] for u in D['univs']}
    n = 0
    for a in ADD:
        if a['u']['id'] in have: continue
        D['univs'].append(a['u']); k = len(D['univs']) - 1
        for r in (a.get('rows') or [a['row']]): D['rows'].append([k] + r)
        n += 1
    json.dump(D, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    tot = len(D['univs'])
    h = os.path.join(SITE, 'ipsi/jeongsi-2027.html')
    if n and os.path.exists(h):
        s = open(h, encoding='utf-8').read().replace('202개 대학', '%d개 대학' % tot).replace('202개 4년제', '%d개 4년제' % tot)
        open(h, 'w', encoding='utf-8').write(s)
    print('jeongsi add:', n, 'total', tot)
