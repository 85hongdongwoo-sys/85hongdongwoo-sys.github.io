#!/usr/bin/env python3
"""수능·평가원 모의평가 / 고1·고2 학력평가 / 검정고시 기출 → 공무원 기출과 같은 형식의 데이터 (2026-12-20)
읽는 것: build/exams/data/ (kice.json·sn_*.json — 수능, hp_catalog.json·hp_keys.json — 학평, gumjeong_answers.json·imyong.json — 검정고시)
쓰는 것: data/gosi/<slug>_catalog.json, data/gosi/ans/<slug>_<연도>.json  (PDF는 옮기지 않고 기존 gichul-gong4·5·8 / 평가원 주소 그대로)
그다음 gen_gichul_exam.py <slug> 로 /ipsi/g/<slug>.html 목록 + /ipsi/g/<slug>/<연도>.html 회차를 만든다.
연도: 수능·모의평가는 '학년도'(2025학년도 수능 = 2024년 11월 시행), 학평·검정고시는 '시행 연도'.
사용:
  python3 build/newpages/conv_sn_hp.py            # 데이터 쓰기 + 만든 slug 목록 출력
  python3 build/newpages/conv_sn_hp.py --gen      # 데이터 쓰기 + 페이지까지 생성 (검정고시는 우리 저장소 PDF가 생기면 --gumjeong 추가)"""
import collections, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
D = os.path.join(REPO, 'build', 'exams', 'data')
OUT = os.path.join(REPO, 'data', 'gosi')
HOME = os.path.dirname(REPO)   # gichul-gong4·5·8 저장소가 옆에 있으면 파일 크기를 적는다


def J(n, d=None):
    try:
        return json.load(open(os.path.join(D, n), encoding='utf-8'))
    except Exception:
        return {} if d is None else d


def size(path):
    p = os.path.join(HOME, path.lstrip('/'))
    if not os.path.exists(p):
        return ''
    b = os.path.getsize(p)
    return '%.1fMB' % (b / 1048576) if b >= 1048576 else '%dKB' % max(1, b // 1024)


CATS, ANS = collections.defaultdict(dict), {}


def put(slug, y, subs, aj):
    CATS[slug][str(y)] = dict(s=subs, bk=['-'], date=aj['date'], nans=0)
    ANS[(slug, y)] = aj


# ───────────── 수능·6월·9월 모의평가 (평가원) ─────────────
K = J('kice.json')
SNHOST = set(J('sn_hosted.json', []))
SNHOST2, SNZIP = J('sn_hosted2.json'), J('sn_zip.json')
SNKEY, SNPTS, SNMETA = J('sn_keys.json'), J('sn_pts.json'), J('sn_keys_meta.json')
SN_SLUG = {'수능': 'suneung', '6월': 'mopyeong6', '9월': 'mopyeong9'}
SN_MON = {'수능': 11, '6월': 6, '9월': 9}
CORE = ['국어', '언어', '수학', '수리', '영어', '외국어', '한국사']
TMIN = {'국어': 80, '언어': 80, '수학': 100, '수리': 100, '영어': 70, '외국어': 70, '한국사': 30}
NDEF = {'국어': 45, '언어': 45, '수학': 30, '수리': 30, '영어': 45, '외국어': 45, '한국사': 20}


def sn_path(seq):
    if seq in SNHOST2:
        return SNHOST2[seq]
    return '/gichul-gong4/sn/%s.pdf' % seq if seq in SNHOST else ''


def sn_var(n):
    for pat, lab in ((r'[AＡ]\s*형|_A_|A-|수학A|영어A|국어_?A', 'A형'), (r'[BＢ]\s*형|_B_|B-|수학B|영어B|국어_?B', 'B형'),
                     (r'가\s*형|\(가\)', '가형'), (r'나\s*형|\(나\)', '나형')):
        if re.search(pat, n):
            return lab
    return ''


def sn_kind(n):
    if '정답' in n or '답안지' in n:  # 2018학년도 9월 수학(나형)은 정답표가 '답안지'로 올라와 있음
        return 'a'
    if re.search(r'듣기|대본|음원|MP3|mp3', n):
        return 'l'
    return 'q'


def sn_date(items, y, mon):
    # 평가원 게시일은 시험일과 다를 때가 많아 '시행 연·월'만 적는다 (2021학년도 수능은 2020년 12월)
    return '%d년 %d월' % (y - 1, 12 if (y, mon) == (2021, '수능') else SN_MON[mon])


def suneung():
    groups = collections.defaultdict(list)
    for x in K['boards']['su'] + K['boards']['mo']:
        if re.fullmatch(r'\d{4}', x['y']) and int(x['y']) >= 2005 and x['mon'] in SN_SLUG and x['files']:
            groups[(int(x['y']), x['mon'])].append(x)
    for (y, mon), items in sorted(groups.items()):
        subs, aj = [], dict(date=sn_date(items, y, mon), ans={}, pdf={}, n={}, c={}, t={}, sa={}, pts={}, sizes={}, dap='', extra=[])
        dap_rows, listen = [], []
        for x in sorted([x for x in items if x['area'] in CORE], key=lambda x: CORE.index(x['area'])):
            area = x['area']
            qs, seen = [], set()
            for name, seq in x['files']:
                ents = [(e['label'], e['key'], e['kind'], e.get('var', '')) for e in SNZIP[seq] if e['key'] in SNHOST2] if seq in SNZIP \
                    else ([(name, seq, sn_kind(name), sn_var(name))] if sn_path(seq) and not name.lower().endswith(('.zip', '.hwp')) or seq in SNHOST2 else [])
                for lab, key, kind, var in ents:
                    if key in seen:
                        continue
                    seen.add(key)
                    kind = {'q': 'q', 'a': 'a'}.get(kind, kind)
                    if kind == 'q' and '짝수' in lab:
                        continue
                    if kind == 'q':
                        qs.append((key, var or sn_var(lab)))
                    elif kind == 'a':
                        dap_rows.append(('%s%s 정답표' % (area, (' ' + (var or sn_var(lab))) if (var or sn_var(lab)) else ''), sn_path(key)))
                    elif kind == 'l' and lab.endswith('.pdf') or '대본' in lab:
                        listen.append(('%s 듣기 대본' % area, sn_path(key)))
            for key, var in qs:
                mt = SNMETA.get(key, {})
                var = mt.get('var') or var
                nm = area + (' ' + var if var else '') + ('(%s)' % mt['elective'] if mt.get('elective') else '')
                while nm in subs:
                    nm += '′'
                subs.append(nm)
                k = SNKEY.get(key, '')
                aj['ans'][nm] = k
                aj['pdf'][nm] = sn_path(key)
                aj['c'][nm] = 5
                aj['t'][nm] = TMIN[area]
                if not k:
                    aj['n'][nm] = NDEF[area]
                if mt.get('sa'):
                    aj['sa'][nm] = mt['sa']
                elif not k and area in ('수학', '수리'):
                    aj['sa'][nm] = '16-22,29-30' if y >= 2022 else '22-30' if y >= 2014 else '18-25,30'
                if SNPTS.get(key):
                    aj['pts'][nm] = SNPTS[key]
                if size(aj['pdf'][nm]):
                    aj['sizes'][nm] = size(aj['pdf'][nm])
        if not subs:
            continue
        for n, p in dap_rows + listen:
            if p:
                aj['extra'].append([n, p, '평가원 공식 ' + ('정답표' if '정답' in n else '듣기 대본')])
        # 탐구·제2외국어/한문(평가원 ZIP)은 우리 저장소에 파일이 없어 줄을 두지 않는다 (링크만 있는 줄 금지, 2026-12-20)
        put(SN_SLUG[mon], y, subs, aj)


# ───────────── 고1·고2 전국연합학력평가 (EBSi) ─────────────
HPC, HPK = J('hp_catalog.json'), J('hp_keys.json')
HP_VAR = {'a': 'A형', 'b': 'B형', 'ga': '가형', 'na': '나형'}
HP_ORD = {'kor': 0, 'math': 1, 'eng': 2, 'hist': 3}


def hakpyeong():
    groups = collections.defaultdict(list)
    for rel, v in HPC.items():
        slug = '%s-%s' % (v['g'], 'yebi' if v['kind'] == 'yebi' else v['mon'])
        groups[(slug, v['y'])].append((rel, v))
    for (slug, y), its in sorted(groups.items()):
        its.sort(key=lambda t: (HP_ORD.get(t[1]['base'], 9), t[1]['slug']))
        v0 = its[0][1]
        m = re.match(r'(\d+)월 (\d+)일', v0.get('note') or '')
        date = ('%d년 %s월 %s일' % (y, m.group(1), m.group(2))) if m else '%d년 %d월' % (y, v0['held'])
        subs, aj = [], dict(date=date, ans={}, pdf={}, n={}, c={}, sa={}, pts={}, sizes={}, dap='', org=v0['org'])
        for rel, v in its:
            var = HP_VAR.get(v['slug'].split('-', 1)[1], '') if '-' in v['slug'] else ''
            nm = {'kor': '국어', 'math': '수학', 'eng': '영어', 'hist': '한국사'}.get(v['base'], v['sub']) + (' ' + var if var else '')
            while nm in subs:
                nm += '′'
            subs.append(nm)
            k = HPK.get(rel) or {}
            aj['ans'][nm] = k.get('key', '')
            aj['pdf'][nm] = '/gichul-gong8/hp/' + rel
            aj['c'][nm] = 5
            if not aj['ans'][nm]:
                aj['n'][nm] = int(k.get('n') or v.get('n') or NDEF.get(v['sub'], 30))
            sa = k.get('sa') or (('16-22,29-30' if y >= 2021 else '22-30') if v['base'] == 'math' and not k else '')
            if sa:
                aj['sa'][nm] = sa
            if k.get('pts'):
                aj['pts'][nm] = k['pts']
            if v.get('size'):
                b = v['size']
                aj['sizes'][nm] = '%.1fMB' % (b / 1048576) if b >= 1048576 else '%dKB' % max(1, b // 1024)
        put(slug, y, subs, aj)


# ───────────── 검정고시 (평가원, 공식 확정 정답이 있는 회차) ─────────────
KDL = 'https://www.kice.re.kr/boardCnts/fileDown.do?fileSeq='
GLV = {'고졸': 'go', '중졸': 'jung', '초졸': 'cho'}


def gumjeong():
    GA = J('gumjeong_answers.json').get('answers', {})
    board = J('imyong.json').get('boards', {}).get('gum', [])
    for k, subj in GA.items():
        y, rn, lv = k.split('-')
        y = int(y)
        slug = 'gumjeong-%s%s' % (GLV[lv], '' if rn == '1' else '-' + rn)
        its = [x for x in board if x['y'] == str(y) and any(c.startswith(lv) for c in x.get('cells', [])) and any(c.startswith(rn + '차') for c in x.get('cells', []))]
        dts = sorted(x['date'] for x in its if x.get('date'))
        m = re.match(r'(\d{4})-(\d\d)', dts[0]) if dts else None
        aj = dict(date=('%s년 %d월' % (m.group(1), int(m.group(2)))) if m else '%d년' % y, ans={}, pdf={}, c={}, t={}, dap='', extra=[])
        subs = []
        for s, arr in subj.items():
            subs.append(s)
            aj['ans'][s] = ''.join(str(a) for a in arr)
            f = next((x['files'][0] for x in its if s in x.get('cells', []) and x['files']), None)
            aj['pdf'][s] = (KDL + f[1]) if f else 'https://www.kice.re.kr/boardCnts/list.do?boardID=1500211&m=030603&s=kice'
            aj['c'][s] = 4
            aj['t'][s] = 40
        ans_it = next((x for x in its if '정답' in x.get('title', '') and x['files']), None)
        if ans_it:
            aj['extra'].append(['전 과목 확정 정답 (평가원)', KDL + ans_it['files'][0][1], '한국교육과정평가원 공식 PDF · 새 창'])
        put(slug, y, subs, aj)


def main():
    suneung(); hakpyeong()
    # 검정고시: 문제지 PDF가 우리 저장소에 없고 평가원 주소뿐이라 만들지 않는다 (링크만 있는 줄 금지). 파일을 올린 뒤 --gumjeong 으로
    if '--gumjeong' in sys.argv:
        gumjeong()
    os.makedirs(os.path.join(OUT, 'ans'), exist_ok=True)
    for slug, years in sorted(CATS.items()):
        json.dump(dict(code=slug, years=dict(sorted(years.items()))), open(os.path.join(OUT, slug + '_catalog.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    for (slug, y), aj in ANS.items():
        aj = {k: v for k, v in aj.items() if v or k in ('dap', 'ans', 'date')}
        json.dump(aj, open(os.path.join(OUT, 'ans', '%s_%d.json' % (slug, y)), 'w', encoding='utf-8'), ensure_ascii=False)
    slugs = sorted(CATS)
    print('slugs', len(slugs), 'rounds', len(ANS))
    for s in slugs:
        print(' ', s, len(CATS[s]), min(CATS[s]), '~', max(CATS[s]))
    if '--gen' in sys.argv:
        for s in slugs:
            subprocess.run([sys.executable, os.path.join(HERE, 'gen_gichul_exam.py'), s], check=True, stdout=subprocess.DEVNULL)
        print('pages generated')
    return slugs


if __name__ == '__main__':
    main()
