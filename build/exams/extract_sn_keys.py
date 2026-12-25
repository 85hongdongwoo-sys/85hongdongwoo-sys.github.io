"""평가원 공식 정답표 PDF → 문제지별 정답 키 (build/exams/data/sn_keys.json + sn_keys_meta.json).
- 입력: 우리 저장소에 올린 평가원 파일(/gichul-gong4/sn/<fileSeq>.pdf, 로컬 경로는 인자 또는 SN_DIR)
- kice.json 행(학년도·시험·영역)마다 gen_exams.file_row 와 같은 규칙으로 '문제' 파일을 고르고,
  같은 행의 정답표에서 같은 유형(A/B·가/나형)·홀수형 표를 읽어 omr 문항 수와 정확히 맞을 때만 키를 만든다.
- 2022학년도 이후 국어·수학(공통+선택): 공통 + 첫 번째 선택과목(화법과 작문 / 확률과 통계) — meta.elective 에 기록.
- 글자가 없는(그림·윤곽선) 정답표는 data/sn_keys_manual.json 에 사람이 이미지를 보고 옮긴 표를 쓴다
  ({정답표 seq: {"<유형>|<홀짝>": "답,답,...", ...}}).
다시 돌려도 같은 결과가 나오게 만들어 두었다(파일이 더 올라오면 그만큼 늘어남).
사용: python3 build/exams/extract_sn_keys.py [/home/claude/gichul-gong4/sn]"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'data')
SN = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('SN_DIR', '/home/claude/gichul-gong4/sn')
SN2 = os.environ.get('SN2_DIR', '/home/claude/gichul-gong5/sn')
K = json.load(open(os.path.join(D, 'kice.json'), encoding='utf-8'))
# 문제지가 zip 으로만 올라온 행: host_sn_zips.py 가 압축 안 PDF를 gichul-gong5 에 올림 (키 = zipSeq, zipSeq_na, zipSeq_ans …)
try:
    HOST2 = json.load(open(os.path.join(D, 'sn_hosted2.json'), encoding='utf-8'))
    SNZIP = json.load(open(os.path.join(D, 'sn_zip.json'), encoding='utf-8'))
except Exception:
    HOST2, SNZIP = {}, {}
try:
    MANUAL = json.load(open(os.path.join(D, 'sn_keys_manual.json'), encoding='utf-8'))
except Exception:
    MANUAL = {}
CIRC = {'①': '1', '②': '2', '③': '3', '④': '4', '⑤': '5'}
FW = str.maketrans('０１２３４５６７８９', '0123456789')
ELECT = {'국어': ['화법과 작문', '언어와 매체'], '수학': ['확률과 통계', '미적분', '기하']}


def omr_ns(area):
    """그 영역에서 나올 수 있는 문항 수 (학년도마다 다름: 언어 2005~2007 60문항, 2008~2013 50문항)"""
    a = area or ''
    if a.startswith('국어'):
        return (45,)
    if a.startswith('언어'):
        return (50, 60)
    if a.startswith(('수학', '수리')):
        return (30,)
    if a.startswith('영어'):
        return (45,)
    if a.startswith('외국어'):
        return (50,)
    if a.startswith('한국사'):
        return (20,)
    return None


def label(fn):  # gen_exams.label 과 같은 판정(필요한 부분만)
    n = fn.rsplit('.', 1)[0]
    var = ''
    for pat, lab in ((r'[AＡ]\s*형|A형|_A_|A-|수학A|영어A|국어_?A', 'A형'), (r'[BＢ]\s*형|B형|_B_|B-|수학B|영어B|국어_?B', 'B형'),
                     (r'가\s*형|\(가\)|가형', '가형'), (r'나\s*형|\(나\)|나형', '나형')):
        if re.search(pat, n):
            var = lab
            break
    side = '짝수형' if '짝수' in n else ('홀수형' if '홀수' in n else '')
    if '듣기' in n or '음원' in n or 'MP3' in n.upper() or '대본' in n:
        return '듣기', 'l', var, side
    kind, cls = ('정답', 'a') if '정답' in n else ('문제', '')
    return kind + (' ' + var if var else '') + (' ' + side if side else ''), cls, var, side


def fpath(seq):
    return os.path.join(SN2 if seq in HOST2 else SN, seq + '.pdf')


def ptext(seq, page=None):
    p = fpath(seq)
    args = ['pdftotext', '-layout'] + (['-f', str(page), '-l', str(page)] if page else []) + [p, '-']
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return ''


def npages(seq):
    out = subprocess.run(['pdfinfo', fpath(seq)], capture_output=True, text=True).stdout
    m = re.search(r'Pages:\s+(\d+)', out)
    return int(m.group(1)) if m else 0


def head_info(t):
    """정답표 한 쪽의 머리: (유형, 홀짝)"""
    h = '\n'.join(t.strip().splitlines()[:6])
    h2 = re.sub(r'\s+', '', h)
    var = ''
    for pat, lab in ((r'\(A형\)|A형', 'A형'), (r'\(B형\)|B형', 'B형'), (r"[‘']?가[’']?\)?형", '가형'), (r"[‘']?나[’']?\)?형", '나형')):
        if re.search(pat, h2):
            var = lab
            break
    side = '짝수' if re.search(r'\(?짝\)?수', h2) else ('홀수' if re.search(r'\(?홀\)?수', h2) else '')
    return var, side


def parse_table(t):
    """쪽 글자 → 섹션 목록 [[(번호, 답), ...], ...] (열 순서대로 이어 붙여 번호가 끊기면 새 섹션). 실패면 None"""
    cols = {}
    for line in t.splitlines():
        if '학년도' in line:  # 머리글(2014 학년도 …)
            continue
        toks = re.sub(r'([①-⑤])\s*,\s*([①-⑤])', r'\1/\2', line.translate(FW)).split()
        if not toks or not toks[0].isdigit():
            continue
        if len(toks) % 3:
            return None
        for j in range(0, len(toks), 3):
            num, ans, pts = toks[j:j + 3]
            if not num.isdigit() or pts not in ('1', '2', '3', '4'):
                return None
            if ans in CIRC:
                a = CIRC[ans]
            elif re.fullmatch(r'[①-⑤](/[①-⑤])+', ans):
                a = '0'  # 복수 정답 → omr.html 의 0(모두 정답 처리)
            elif ans.isdigit():
                a = ans + '*'  # 단답형
            else:
                return None
            cols.setdefault(j // 3, []).append((int(num), a + '@' + pts))
    if not cols:
        return None
    secs, prev = [], None
    for j in sorted(cols):
        for num, a in cols[j]:
            if prev is None or num != prev + 1:
                secs.append([])
            secs[-1].append((num, a))
            prev = num
    return secs


def build_key(secs, n, area, y):
    """섹션 → (키 토큰 목록, 선택과목) — 1..n 으로 딱 맞을 때만"""
    if not secs or secs[0][0][0] != 1:
        return None, ''
    s0 = secs[0]
    if len(s0) == n and len(secs) == 1:
        return [a for _, a in s0], ''
    # 공통 + 선택: 열을 이어 붙이면 첫 선택과목까지 1..n 으로 이어지고, 나머지 선택과목이 따로 섹션이 됨
    if int(y) >= 2022 and area in ELECT and len(s0) == n and len(secs) == len(ELECT[area]) \
            and all(len(sx) == len(secs[1]) and sx[0][0] == n - len(secs[1]) + 1 for sx in secs[1:]):
        return [a for _, a in s0], ELECT[area][0]
    if int(y) >= 2022 and area in ELECT and len(secs) >= 2:
        s1 = secs[1]
        if s1[0][0] == len(s0) + 1 and len(s0) + len(s1) == n and len(secs) - 1 == len(ELECT[area]):
            return [a for _, a in s0 + s1], ELECT[area][0]
    return None, ''


OLD_EL = ['미분과 적분', '확률과 통계', '이산수학']


def elective_key(t, n):
    """2005~2011 수리 가형처럼 [ 공통 ] · [ 미분과 적분 ] · … 블록으로 나뉜 표 → 공통 + 첫 선택과목"""
    parts = re.split(r'\[\s*([^\]\n]+?)\s*\]', t)
    if len(parts) < 5 or re.sub(r'\s+', '', parts[1]) != '공통':
        return None, ''
    com = parse_table(parts[2])
    el_name = re.sub(r'\s+', '', parts[3])
    el = parse_table(parts[4])
    if not com or not el:
        return None, ''
    allk = sorted(sum(com, []), key=lambda qa: qa[0]) + sorted(sum(el, []), key=lambda qa: qa[0])
    if [q for q, _ in allk] != list(range(1, n + 1)):
        return None, ''
    name = next((e for e in OLD_EL if re.sub(r'\s+', '', e) == el_name), el_name)
    return [a for _, a in allk], name


def manual_key(aseq, var, side):
    """수동 표 → (토큰 목록('*'=단답형), 선택과목, 사용한 키)"""
    m = MANUAL.get(aseq) or {}
    for k in (var + '|' + side, var + '|', '|' + side, '|'):
        if k in m:
            v = m[k]
            a, el = v['a'], v.get('el', '')
            ps = [x.strip() for x in v['p'].split(',')]
            toks = []
            for t, pt in zip(a.split(','), ps):
                t = t.strip()
                if pt not in ('1', '2', '3', '4'):
                    raise ValueError('수동 표 배점 오류 %s %s: %r' % (aseq, k, pt))
                if t.startswith('s') and t[1:].isdigit():
                    toks.append(t[1:] + '*@' + pt)
                elif t in ('0', '1', '2', '3', '4', '5'):
                    toks.append(t + '@' + pt)
                else:
                    raise ValueError('수동 표 토큰 오류 %s %s: %r' % (aseq, k, t))
            return toks, el, k
    return None, '', ''


def text_circled(t):
    """글자 표에서 읽히는 객관식 답만 {번호: 답} (수동 표 교차 확인용)"""
    out = {}
    for m in re.finditer(r'(?<!\d)(\d{1,2})\s+([①-⑤])\s+[1-4１-４](?!\d)', t):
        out[int(m.group(1))] = CIRC[m.group(2)]
    return out


def main():
    have = set(f[:-4] for f in os.listdir(SN) if f.endswith('.pdf'))
    have |= set(k for k in HOST2 if os.path.exists(fpath(k)))
    keys, meta, skipped, ptsd = {}, {}, [], {}
    order = {'': 0, 'a': 1, 'l': 2}
    for b in ('su', 'mo'):
        for x in K['boards'][b]:
            y, mon, area = x['y'], x['mon'], x['area']
            if not re.fullmatch(r'\d{4}', y) or int(y) < 2005 or mon not in ('수능', '6월', '9월') or not x['files']:
                continue
            ns = omr_ns(area)
            items = []
            for name, seq in x['files']:
                if seq in SNZIP and seq in HOST2:
                    # zip → 올린 PDF들 (첫 항목은 zip 자리 그대로, 나머지는 덧붙임)
                    for i, e in enumerate(SNZIP[seq]):
                        c = 'a' if e['kind'] == 'a' else ''
                        items.append((order[c] + (0 if i == 0 else 0.5), e['label'], c, e['label'] + '.pdf', e['key'], e['var'], '홀수형'))
                    continue
                lab, c, var, side = label(name)
                items.append((order[c], lab, c, name, seq, var, side))
            items.sort(key=lambda t: (t[0], '짝수' in t[1], t[1]))
            first = next((t for t in items if t[2] == ''), items[0])
            papers = [first] + [t for t in items if t[2] == '' and t is not first and t[4] in HOST2 and t[4] != first[4]]
            if ns is None:
                continue
            for first in papers:
                one(first, items, y, mon, area, ns, have, keys, meta, skipped, ptsd)
    json.dump(keys, open(os.path.join(D, 'sn_keys.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    json.dump(ptsd, open(os.path.join(D, 'sn_pts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    json.dump(meta, open(os.path.join(D, 'sn_keys_meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print('keys:', len(keys))
    for k, v in sorted(meta.items(), key=lambda kv: (kv[1]['y'], kv[1]['mon'], kv[1]['area'], kv[1]['var'])):
        print('  OK', v['y'], v['mon'], v['area'], v['var'], v['src'], v['elective'], 'sa=' + v['sa'], len(keys[k].split(',')) if ',' in keys[k] else len(keys[k]), k[:8] + k[32:])
    print('skipped:', len(skipped))
    for t, w in skipped:
        print('  SKIP', t, '—', w)


def one(first, items, y, mon, area, ns, have, keys, meta, skipped, ptsd):
    if True:
        if True:
            pseq, pname = first[4], first[3]
            tag = '%s %s %s (%s)' % (y, mon, area, pname)
            if pseq not in have or not pname.lower().endswith('.pdf'):
                skipped.append((tag, '문제 PDF가 저장소에 없음(공식 zip 링크)'))
                return
            # 문제지 유형·홀짝 확인(문제지 1쪽 글자, 없으면 파일 이름)
            pt = ptext(pseq, 1)
            pvar = first[5]
            pside = '짝수' if '짝수' in pname else '홀수'
            if pt.strip():
                h = re.sub(r'\s+', '', pt[:600])
                if '짝수형' in h and '홀수형' not in h:
                    pside = '짝수'
            # 정답표 후보: 같은 행의 다른 PDF 중 이름에 '정답' 또는 1쪽에 '정답표'
            cands = [t for t in items if t[4] != pseq and t[4] in have and t[3].lower().endswith('.pdf') and t[2] != 'l']
            cands = [t for t in cands if t[2] == 'a' or t[4] in MANUAL or '정답' in re.sub(r'\s+', '', ptext(t[4], 1)[:400])]
            if not cands:
                skipped.append((tag, '같은 행에 정답표 PDF가 없음(zip 등)'))
                return
            got = None
            why = '정답표에서 맞는 표를 못 찾음'
            for c in cands:
                aseq = c[4]
                pages = npages(aseq)
                any_text = False
                for pg in range(1, pages + 1):
                    t = ptext(aseq, pg)
                    if not t.strip():
                        continue
                    any_text = True
                    var, side = head_info(t)
                    if var and pvar and var != pvar:
                        continue
                    if not var and pvar and c[5] and c[5] != pvar:
                        continue
                    if side and side != pside:
                        continue
                    secs = parse_table(t)
                    key, el = None, ''
                    for n in ns:
                        key, el = build_key(secs, n, area, y)
                        if not key and '[' in t:
                            key, el = elective_key(t, n)
                        if key:
                            break
                    if key:
                        got = (key, el, aseq, pg, 'text')
                        break
                    why = '정답표 글자 표 해석 실패 또는 문항 수 불일치 (%s p%d)' % (aseq, pg)
                if got:
                    break
                mk_, mel, mkey = manual_key(aseq, pvar, pside)
                if mk_:
                    if len(mk_) in ns:
                        # 글자가 일부라도 읽히면 객관식 답을 교차 확인
                        tc = text_circled(ptext(aseq))
                        bad = [q for q, a in tc.items() if q <= len(mk_) and mk_[q - 1].split('@')[0] != a]
                        if tc and bad and not mel:
                            raise ValueError('수동 표와 글자 표 불일치 %s 문항 %s' % (aseq, bad))
                        got = (mk_, mel, aseq, mkey, 'manual')
                        break
                    why = '수동 표 문항 수 불일치 (%s)' % aseq
                elif not any_text:
                    why = '정답표가 그림/윤곽선이라 글자 없음, 수동 표 없음 (%s)' % aseq
            if not got:
                skipped.append((tag, why))
                return
            key, el, aseq, pg, src = got
            pts = [a.split('@')[1] for a in key]
            key = [a.split('@')[0] for a in key]
            want = 50 if area.startswith('한국사') else 100
            if sum(map(int, pts)) != want:
                skipped.append((tag, '배점 합계 %d ≠ %d (%s)' % (sum(map(int, pts)), want, aseq)))
                return
            sa = [i + 1 for i, a in enumerate(key) if a.endswith('*')]
            toks = [a.rstrip('*') for a in key]
            if not area.startswith(('수학', '수리')) and sa:
                skipped.append((tag, '5지선다 과목인데 단답형 답이 섞임'))
                return
            keys[pseq] = ','.join(toks) if sa else ''.join(toks)
            ptsd[pseq] = ','.join(pts)
            rng = []
            for q in sa:
                if rng and rng[-1][1] == q - 1:
                    rng[-1][1] = q
                else:
                    rng.append([q, q])
            meta[pseq] = {'y': y, 'mon': mon, 'area': area, 'var': pvar, 'side': pside, 'answer_seq': aseq, 'page': pg,
                          'src': src, 'elective': el, 'sa': ','.join('%d-%d' % (a, b) if a != b else str(a) for a, b in rng)}


if __name__ == '__main__':
    main()
