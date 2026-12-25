"""평가원 게시판에서 문제지가 zip 으로만 올라온 행 → 압축 안의 PDF를 우리 저장소(gichul-gong5/sn)에 올린다.
입력: zip 안쪽을 풀어 둔 폴더 (<zipSeq>/ 아래 PDF들 + _name.txt) — 평가원 공식 zip 만 사용.
출력: <OUT>/<zipSeq>.pdf (대표 문제지: 홀수형 · 가형/A형/자연계 우선)
      <OUT>/<zipSeq>_na.pdf · _b.pdf · _inmun.pdf · _yeche.pdf (다른 유형 홀수형 문제지)
      <OUT>/<zipSeq>_ans.pdf · _na_ans.pdf · _b_ans.pdf … (zip 안 정답표, 홀수형)
      문제지가 아니라 정답표만 든 zip(2008 수능 수리 가형 선택과목별 정답)은 <zipSeq>.pdf 에 시험 순서로 합침.
      data/sn_hosted2.json {파일키: 경로}, data/sn_zip.json {zipSeq: [{key, kind(q/a), var, label}, ...]}
HWP·음원만 든 zip 은 건너뜀. 8MB 넘는 PDF 는 qpdf 로 다시 압축(작아질 때만).
사용: python3 -I build/exams/host_sn_zips.py /tmp/snz/in /home/claude/gichul-gong5/sn"""
import json, os, re, shutil, subprocess, sys
from pypdf import PdfReader, PdfWriter

IN, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'data')
URL = '/gichul-gong5/sn/%s.pdf'

VARS = [  # (정규식, 유형 이름, 꼬리표) — 첫 항목이 대표
    (r'가\s*형|수리가|_가_|가형|matha', '가형', ''), (r'mathb', '나형', 'na'), (r'나\s*형|수리나|나형', '나형', 'na'),
    (r'[A]\s*형|국어A|수학A|영어A|[^a-z]A[홀짝_\-]', 'A형', ''), (r'[B]\s*형|국어B|수학B|영어B|[^a-z]B[홀짝_\-]', 'B형', 'b'),
    (r'자연계', '자연계', ''), (r'인문계', '인문계', 'inmun'), (r'예체능계', '예체능계', 'yeche'),
]
# 2008 수능 수리 가형(홀수) 정답 zip: 선택과목별 정답표 → 문제지 순서(미분과 적분, 확률과 통계, 이산수학)
ELECT_ORDER = ['미분과적분', '확률과통계', '이산수학']


def info(fn):
    n = fn.rsplit('.', 1)[0]
    var, tag = '', ''
    for pat, v, t in VARS:
        if re.search(pat, n):
            var, tag = v, t
            break
    side = '짝' if '짝' in n else '홀'
    kind = 'a' if re.search(r'정답|답안|mo2010\w*E$', n) else 'q'
    return kind, var, tag, side


def pages(p):
    return len(PdfReader(p).pages)


def text1(p, pg):
    return subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), p, '-'], capture_output=True, text=True).stdout


def squeeze(dst):
    if os.path.getsize(dst) <= 8 * 1024 * 1024:
        return
    tmp = dst + '.q.pdf'
    subprocess.run(['qpdf', '--object-streams=generate', '--compress-streams=y', '--recompress-flate', dst, tmp], check=False)
    if os.path.exists(tmp) and os.path.getsize(tmp) < os.path.getsize(dst):
        os.replace(tmp, dst)
    elif os.path.exists(tmp):
        os.remove(tmp)


def put(src, key, first_pages=None):
    dst = os.path.join(OUT, key + '.pdf')
    if first_pages:
        w = PdfWriter()
        r = PdfReader(src)
        for i in range(first_pages):
            w.add_page(r.pages[i])
        w.write(dst)
    else:
        shutil.copyfile(src, dst)
    squeeze(dst)
    return dst


def main():
    os.makedirs(OUT, exist_ok=True)
    hosted, zmeta, skipped = {}, {}, []
    for z in sorted(os.listdir(IN)):
        d = os.path.join(IN, z)
        name = open(os.path.join(d, '_name.txt')).read().strip()
        pdfs = sorted(f for f in os.listdir(d) if f.lower().endswith('.pdf') and not re.search(r'듣기|대본', f))
        if not pdfs:
            skipped.append((z, name, 'PDF 없음(HWP·음원만)'))
            continue
        ent = []
        if all(info(f)[0] == 'q' for f in pdfs) and all(re.search('|'.join(ELECT_ORDER), f) for f in pdfs):
            # 선택과목별 정답표 묶음 → 한 파일
            w = PdfWriter()
            for el in ELECT_ORDER:
                for f in pdfs:
                    if el in f:
                        for pg in PdfReader(os.path.join(d, f)).pages:
                            w.add_page(pg)
            w.write(os.path.join(OUT, z + '.pdf'))
            hosted[z] = URL % z
            zmeta[z] = [{'key': z, 'kind': 'a', 'var': '가형', 'label': '정답 가형 홀수형 (선택과목별)'}]
            continue
        qs, ans = {}, {}
        for f in pdfs:
            kind, var, tag, side = info(f)
            p = os.path.join(d, f)
            if kind == 'q':
                if side == '짝':
                    continue
                qs.setdefault(tag, (var, p))
            else:
                if side == '짝' and re.search(r'짝수형', f):
                    continue
                ans.setdefault(tag, (var, p))
        if '' not in qs:
            skipped.append((z, name, '대표 문제지 없음 %s' % pdfs))
            continue
        for tag in sorted(qs, key=lambda t: (t != '', t)):
            var, p = qs[tag]
            key = z + ('_' + tag if tag else '')
            fp = None
            n = pages(p)
            if n >= 16 and '짝수형' in re.sub(r'\s+', '', text1(p, n // 2 + 1)[:300]) and '홀수형' in re.sub(r'\s+', '', text1(p, 1)[:300]):
                fp = n // 2  # 홀수형+짝수형이 한 파일 → 홀수형 쪽만
            put(p, key, fp)
            hosted[key] = URL % key
            ent.append({'key': key, 'kind': 'q', 'var': var, 'label': '문제' + (' ' + var if var else '') + ' 홀수형', 'pages_cut': fp or 0})
        for tag in sorted(ans, key=lambda t: (t != '', t)):
            var, p = ans[tag]
            key = z + ('_' + tag if tag else '') + '_ans'
            put(p, key)
            hosted[key] = URL % key
            ent.append({'key': key, 'kind': 'a', 'var': var, 'label': '정답' + (' ' + var if var else '')})
        zmeta[z] = ent
    # host_sn_hwp.py 가 덧붙인 HWP→PDF 변환 항목('hwp': 1)은 그대로 둔다
    try:
        old = json.load(open(os.path.join(D, 'sn_zip.json'), encoding='utf-8'))
        for z, ent in old.items():
            if z not in zmeta and ent and all(e.get('hwp') for e in ent):
                zmeta[z] = ent
                for e in ent:
                    hosted[e['key']] = URL % e['key']
    except Exception:
        pass
    json.dump(hosted, open(os.path.join(D, 'sn_hosted2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    json.dump(zmeta, open(os.path.join(D, 'sn_zip.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    tot = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print('hosted files:', len(hosted), 'zips:', len(zmeta), 'MB: %.1f' % (tot / 1048576))
    for z, e in sorted(zmeta.items()):
        print(' ', z[:8], ' | '.join('%s:%s:%s' % (x['key'][len(z):] or '-', x['kind'], x['var']) for x in e))
    print('skipped:', len(skipped))
    for s in skipped:
        print('  SKIP', s[0][:8], s[1].split('__')[1], s[2])


if __name__ == '__main__':
    main()
