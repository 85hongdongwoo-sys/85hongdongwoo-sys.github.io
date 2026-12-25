"""고1·고2 전국연합학력평가(EBSi 기출) 문제 PDF → gichul-gong8/hp/<go1|go2>/<연도>/<월>-<과목>.pdf + data/hp_catalog.json
입력: EBSi 에서 받은 z_ebs_*.zip 을 풀어 둔 폴더들(각 폴더에 _manifest.txt: k|tg|title|label|stored|size, 줄바꿈 없이 이어진 경우도 처리)
tg: D100 = 고1, D200 = 고2 (제목의 '고1'·'고2'로 확인)
사용: python3 -I build/exams/host_hakpyeong.py /tmp/hp/raw/z0 /tmp/hp/raw/z1 /tmp/hp/raw/z2 [--dest /home/claude/gichul-gong8/hp]"""
import json, os, re, shutil, subprocess, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'data')
args = sys.argv[1:]
dest = '/home/claude/gichul-gong8/hp'
if '--dest' in args:
    i = args.index('--dest'); dest = args[i + 1]; del args[i:i + 2]
dirs = args
GR = {'D100': 'go1', 'D200': 'go2'}
SLUG = {'국어': 'kor', '국어A형': 'kor-a', '국어B형': 'kor-b', '수학': 'math', '수학A': 'math-a', '수학B': 'math-b',
        '수학가형': 'math-ga', '수학나형': 'math-na', '수리가형': 'math-ga', '수리나형': 'math-na',
        '영어': 'eng', '영어A': 'eng-a', '영어B': 'eng-b', '한국사': 'hist'}
GROUP = {'kor': '국어', 'math': '수학', 'eng': '영어', 'hist': '한국사'}
REGION = {'서울': '서울특별시교육청', '경기': '경기도교육청', '인천': '인천광역시교육청', '부산': '부산광역시교육청', '대구': '대구광역시교육청',
          '대전': '대전광역시교육청', '광주': '광주광역시교육청', '평가원': '한국교육과정평가원'}


def pages(p):
    out = subprocess.run(['pdfinfo', p], capture_output=True, text=True).stdout
    m = re.search(r'Pages:\s+(\d+)', out)
    return int(m.group(1)) if m else 0


def detect_n(p):
    t = subprocess.run(['pdftotext', p, '-'], capture_output=True, text=True).stdout
    s = {int(x) for x in re.findall(r'(?m)^\s*(\d{1,2})\s*\.\s', t)}
    for n in range(60, 0, -1):
        if n in s and len([i for i in range(1, n + 1) if i in s]) >= 0.8 * n:
            return n, len(t.strip())
    return 0, len(t.strip())


VALID = {'kor': (45, 50, 60), 'math': (30,), 'eng': (45, 50), 'hist': (20,)}
FIX = {('math', 29): 30, ('eng', 49): 50, ('kor', 44): 45}


def main():
    txt = ''
    files = {}
    for d in dirs:
        txt += open(os.path.join(d, '_manifest.txt'), encoding='utf-8').read() + '\n'
        for f in os.listdir(d):
            files[f] = os.path.join(d, f)
    recs = re.findall(r'(\d+)\|(D\d00)\|([^|\n]*)\|(문제|정답)\|(\d+_[qa]\.pdf)\|(\d+)', txt)
    cat = {}
    ans = {}
    for k, tg, title, lab, st, sz in recs:
        m = re.match(r'(\d{4}) (\d+)월 (\S+) (.*)$', title)
        y, held, rest = int(m.group(1)), int(m.group(2)), m.group(4)
        x = re.search(r'(\d+)월 (?:학력평가|학평)\s*\(([^)]*)\)\s*(?:_(\d+)\.(\d+) 시행)?\s*(\S+)$', rest)
        if x:
            mon, reg, sub = int(x.group(1)), x.group(2), x.group(5)
            note = '%d월 %d일 시행' % (int(x.group(3)), int(x.group(4))) if x.group(3) else ''
            kind = 'hp'
        else:
            x = re.search(r'(\d{4}) 수능 예비시행\((\S+)\)\s*(\S+)$', rest)
            mon, reg, sub, note, kind = held, x.group(2), x.group(3), '%d학년도 수능 예비시행' % int(x.group(1)), 'yebi'
        gm = re.search(r'고([12])', title)
        g = GR[tg]
        assert not gm or gm.group(1) == g[-1], title
        slug = SLUG[sub]
        base = slug.split('-')[0]
        rel = '%s/%d/%d-%s.pdf' % (g, y, mon, slug)
        if lab == '정답':
            ans[rel] = files[st]
            continue
        assert rel not in cat, (rel, title)
        n, chars = detect_n(files[st])
        n = FIX.get((base, n), n)
        cat[rel] = dict(k=int(k), g=g, y=y, mon=mon, held=held, sub=sub, cat=m.group(3), slug=slug, base=base,
                        region=reg, org=REGION.get(reg, reg + '교육청'), note=note, kind=kind, title=title,
                        size=int(sz), pages=pages(files[st]), n_det=n if n in VALID[base] else 0, scan=chars < 200, src=files[st])
    # 문항 수: 글자에서 읽은 값 → 같은 학년·연도·과목 다수값 → 시대 기본값
    maj = collections.defaultdict(collections.Counter)
    for v in cat.values():
        if v['n_det']:
            maj[(v['g'], v['y'], v['base'])][v['n_det']] += 1
    for v in cat.values():
        n = v['n_det'] or (maj[(v['g'], v['y'], v['base'])].most_common(1)[0][0] if maj[(v['g'], v['y'], v['base'])] else 0)
        if not n:
            n = {'kor': 45 if v['y'] >= 2014 else 50, 'math': 30, 'eng': 45 if v['y'] >= 2014 else 50, 'hist': 20}[v['base']]
        v['n'] = n
    os.makedirs(dest, exist_ok=True)
    tot = 0
    for rel, v in sorted(cat.items()):
        out = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if not os.path.exists(out) or os.path.getsize(out) != os.path.getsize(v['src']):
            shutil.copyfile(v['src'], out)
        tot += os.path.getsize(out)
        a = ans.get(rel)
        if a:
            ao = out[:-4] + '-ans.pdf'
            shutil.copyfile(a, ao)
            v['ans'] = rel[:-4] + '-ans.pdf'
            tot += os.path.getsize(ao)
        del v['src']
    json.dump(cat, open(os.path.join(D, 'hp_catalog.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    print('exams', len(cat), 'answers', len(ans), 'MB', round(tot / 1e6, 1))
    print(collections.Counter((v['g'], v['base']) for v in cat.values()))


if __name__ == '__main__':
    main()
