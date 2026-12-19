"""고1·고2 전국연합학력평가 정답표 PDF → 문제지별 정답 키 (build/exams/data/hp_keys.json)
extract_sn_keys.py 와 같은 방식:
- 정답표 글자(pdftotext -layout)에서 '번호 정답 배점' 3칸 묶음을 읽어 1..n 으로 딱 맞을 때만 키를 만든다
  (parse_table / build_key / elective_key 를 그대로 가져다 씀).
- 글자가 없는(스캔) 정답표는 data/hp_keys_manual.json 에 사람이 쪽 그림을 보고 옮긴 표를 쓴다
  ({문제 경로: {"a": "4,2,s12,...", "p": "2,3,..."}}, s=단답형). 쪽 그림은 --img 로 /tmp/hp/ansimg 에 뽑아 둔다.
- 배점 합이 100(한국사 50)일 때만 남긴다. 수학 단답형은 '12*' → 쉼표 토큰 + sa 범위.
입력: data/hp_catalog.json 의 각 항목 'ans'(gichul-gong8/hp 아래 정답 PDF 경로) — host_hakpyeong.py 가 채움.
출력: data/hp_keys.json {경로(go1/2025/3-kor.pdf): {key, pts, sa, n}}
사용: python3 -I build/exams/extract_hp_keys.py [/home/claude/gichul-gong8/hp] [--img]"""
import importlib.util, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'data')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
HP = args[0] if args else '/home/claude/gichul-gong8/hp'
IMG = '--img' in sys.argv
_spec = importlib.util.spec_from_file_location('_snk', os.path.join(HERE, 'extract_sn_keys.py'))
_argv, sys.argv = sys.argv, sys.argv[:1]
SNK = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SNK)
sys.argv = _argv
CAT = json.load(open(os.path.join(D, 'hp_catalog.json'), encoding='utf-8'))
try:
    MANUAL = json.load(open(os.path.join(D, 'hp_keys_manual.json'), encoding='utf-8'))
except Exception:
    MANUAL = {}
AREA = {'kor': '국어', 'math': '수학', 'eng': '영어', 'hist': '한국사'}


def ptext(p, page=None):
    a = ['pdftotext', '-layout'] + (['-f', str(page), '-l', str(page)] if page else []) + [p, '-']
    return subprocess.run(a, capture_output=True, text=True, timeout=60).stdout


def npages(p):
    m = re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', p], capture_output=True, text=True).stdout)
    return int(m.group(1)) if m else 0


def var_of(v):
    s = v['slug'].split('-')[1] if '-' in v['slug'] else ''
    return {'a': 'A형', 'b': 'B형', 'ga': '가형', 'na': '나형'}.get(s, '')


def manual(rel):
    m = MANUAL.get(rel)
    if not m:
        return None
    toks = []
    for t, pt in zip(m['a'].split(','), m['p'].split(',')):
        t, pt = t.strip(), pt.strip()
        if t.startswith('s') and t[1:].isdigit():
            toks.append(t[1:] + '*@' + pt)
        elif t in '012345' and len(t) == 1:
            toks.append(t + '@' + pt)
        else:
            raise ValueError('수동 표 토큰 오류 %s %r' % (rel, t))
    return toks


def one(rel, v):
    n, area, y = v['n'], AREA[v['base']], str(v['y'])
    ap = os.path.join(HP, v['ans'])
    got, why = None, '정답표에서 맞는 표를 못 찾음'
    any_text = False
    for pg in range(1, npages(ap) + 1):
        t = ptext(ap, pg)
        if not t.strip():
            continue
        any_text = True
        var, side = SNK.head_info(t)
        if var and var_of(v) and var != var_of(v):
            continue
        if side == '짝수':
            continue
        secs = SNK.parse_table(t)
        for nn in sorted({n, 45, 50, 60, 30, 20} if v['base'] == 'kor' else {n}):
            key, _el = SNK.build_key(secs, nn, area, y)
            if not key and '[' in t:
                key, _el = SNK.elective_key(t, nn)
            if key:
                got = key
                break
        if got:
            break
        why = '글자 표 해석 실패 또는 문항 수 불일치 (p%d)' % pg
    if not got:
        got = manual(rel)
        if not got:
            if not any_text:
                why = '정답표가 그림(스캔)이라 글자 없음 — hp_keys_manual.json 필요'
                if IMG:
                    od = '/tmp/hp/ansimg'
                    os.makedirs(od, exist_ok=True)
                    subprocess.run(['pdftoppm', '-r', '110', '-png', ap, os.path.join(od, rel.replace('/', '_')[:-4])])
            return None, why
    pts = [a.split('@')[1] for a in got]
    key = [a.split('@')[0] for a in got]
    want = 50 if v['base'] == 'hist' else 100
    if sum(map(int, pts)) != want:
        return None, '배점 합계 %d ≠ %d' % (sum(map(int, pts)), want)
    sa = [i + 1 for i, a in enumerate(key) if a.endswith('*')]
    if sa and v['base'] != 'math':
        return None, '5지선다 과목인데 단답형 답이 섞임'
    toks = [a.rstrip('*') for a in key]
    rng = []
    for q in sa:
        if rng and rng[-1][1] == q - 1:
            rng[-1][1] = q
        else:
            rng.append([q, q])
    return {'key': ','.join(toks) if sa else ''.join(toks), 'pts': ','.join(pts),
            'sa': ','.join('%d-%d' % (a, b) if a != b else str(a) for a, b in rng), 'n': len(toks)}, ''


def main():
    keys, skipped, noans = {}, [], 0
    for rel, v in sorted(CAT.items()):
        if not v.get('ans') or not os.path.exists(os.path.join(HP, v['ans'])):
            noans += 1
            continue
        k, why = one(rel, v)
        if k:
            keys[rel] = k
        else:
            skipped.append((rel, why))
    json.dump(keys, open(os.path.join(D, 'hp_keys.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    by = {}
    for rel in keys:
        g = rel.split('/')[0] + ' ' + AREA[CAT[rel]['base']]
        by[g] = by.get(g, 0) + 1
    print('keys:', len(keys), by, '| 정답 PDF 없음:', noans, '| skipped:', len(skipped))
    for rel, w in skipped:
        print('  SKIP', rel, '—', w)


if __name__ == '__main__':
    main()
