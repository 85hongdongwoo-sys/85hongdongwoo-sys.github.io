"""평가원 zip 안에 HWP만 있던 회차 → LibreOffice(+H2Orestart 확장)로 PDF 변환한 것을 gichul-gong5/sn 에 올린다.
변환: soffice --headless --convert-to pdf <문제.hwp>  (HWP 5.0 파일만 쓸 만함 — 2008~2009 언어·외국어)
  - HWP 3.0(2004~2006) 파일은 LibreOffice 기본 필터가 문항 번호·발문·수식을 빠뜨려 못 씀
  - 2008~2009 수리 문제지(HWP 5.0)는 변환 중 LibreOffice가 멈춤(abort) → 못 씀
입력: <IN>/<zipSeq>/ 아래 변환 PDF (이름에 '문제' / '답안'·'정답')
출력: <OUT>/<zipSeq>.pdf, <zipSeq>_ans.pdf, data/sn_hosted2.json · sn_zip.json 에 덧붙임(기존 항목 유지, 'hwp': 1 표시)
2008학년도 정답표는 배점 칸이 없어 data/sn_keys_manual.json 에 (정답표 글자 + 문제지의 [1점]/[3점] 표시) 로 넣는다 — 배점 합 100 확인.
사용: python3 -I build/exams/host_sn_hwp.py /tmp/hw/pdf /home/claude/gichul-gong5/sn"""
import json, os, re, shutil, subprocess, sys

IN, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'data')
URL = '/gichul-gong5/sn/%s.pdf'
# 사람이 쪽 그림으로 확인한 회차(문항 번호 1~50 모두 보이고 그림·지문 읽힘)
OK = {
    '3da3ef498dd93fec5265ed9796e77c68': '2008 6월 언어',
    '7dc86f73f423016338bc57dc573f560e': '2008 6월 외국어',
    '7aa08f2c41d77a77ebb5b86d17f21f95': '2008 9월 언어',
    '1f170021f4d8a6565512f7012fd34cbe': '2008 9월 외국어',
    '47c94e8a4a7319f7805733998d77da1c': '2009 6월 언어',
    '10a786f77cf8671d1ab4b50b44d54566': '2009 6월 외국어',
}
CIRC = {'①': '1', '②': '2', '③': '3', '④': '4', '⑤': '5'}


def text(p, layout=False):
    return subprocess.run(['pdftotext'] + (['-layout'] if layout else []) + [p, '-'], capture_output=True, text=True).stdout


def pts_from_paper(p, n=50):
    """문제지 글자에서 문항별 배점([1점]/[3점], 표시 없으면 2점)"""
    t = text(p).replace('［', '[').replace('］', ']')
    ms = [(int(m.group(1)), m.start()) for m in re.finditer(r'(?m)^\s*(\d{1,2})\s*\.\s*(?=\S)', t) if 1 <= int(m.group(1)) <= n]
    first = {}
    for q, s in ms:
        first.setdefault(q, s)
    if len(first) != n:
        return None
    starts = sorted(set(s for _, s in ms))
    out = []
    for q in range(1, n + 1):
        s = first[q]
        e = next((x for x in starts if x > s), len(t))
        m = re.search(r'\[\s*([1-4])\s*점\s*\]', t[s:e])
        out.append(m.group(1) if m else '2')
    return out


def horiz_key(p):
    """'문항번호 1 2 …' / '정 답 ② ① …' 가로 표 → 답 목록 (배점 칸 없음)"""
    t = text(p, True)
    nums, ans = [], []
    for line in t.splitlines():
        s = line.split()
        if s[:1] == ['문항번호']:
            nums += [int(x) for x in s[1:]]
        elif s[:2] == ['정', '답']:
            ans += [CIRC[x] for x in s[2:]]
    if nums != list(range(1, len(nums) + 1)) or len(ans) != len(nums):
        return None
    return ans


def copy_fix(src, dst):
    """복사 + 거의 검은 회색조 배경 그림(2008 문제지 1쪽 '수험생 유의 사항' 칸: 밝기 효과가 빠져 새까맣게 나옴)을 뒤집어 옅은 회색으로"""
    import io
    import pikepdf
    from pikepdf import PdfImage
    from PIL import ImageOps
    pdf = pikepdf.open(src)
    seen, n = set(), 0
    for pg in pdf.pages:
        for _, v in pg.Resources.get('/XObject', {}).items():
            if v.objgen in seen or v.get('/Subtype') != '/Image':
                continue
            seen.add(v.objgen)
            im = PdfImage(v).as_pil_image()
            if im.mode == 'L' and im.size[0] * im.size[1] > 100000 and im.getextrema()[1] < 40:
                b = io.BytesIO()
                ImageOps.invert(im).save(b, 'JPEG', quality=85)
                v.write(b.getvalue(), filter=pikepdf.Name.DCTDecode)
                n += 1
    pdf.save(dst)
    return n


def main():
    hosted = json.load(open(os.path.join(D, 'sn_hosted2.json'), encoding='utf-8'))
    zmeta = json.load(open(os.path.join(D, 'sn_zip.json'), encoding='utf-8'))
    manual = json.load(open(os.path.join(D, 'sn_keys_manual.json'), encoding='utf-8'))
    for z, nm in sorted(OK.items(), key=lambda kv: kv[1]):
        d = os.path.join(IN, z)
        fs = os.listdir(d)
        q = next(f for f in fs if '문제' in f and f.endswith('.pdf'))
        a = next(f for f in fs if re.search(r'답안|정답', f) and f.endswith('.pdf'))
        if copy_fix(os.path.join(d, q), os.path.join(OUT, z + '.pdf')):
            print('  검은 배경 그림 고침', nm)
        shutil.copyfile(os.path.join(d, a), os.path.join(OUT, z + '_ans.pdf'))
        hosted[z] = URL % z
        hosted[z + '_ans'] = URL % (z + '_ans')
        zmeta[z] = [{'key': z, 'kind': 'q', 'var': '', 'label': '문제 (HWP→PDF 변환본)', 'pages_cut': 0, 'hwp': 1},
                    {'key': z + '_ans', 'kind': 'a', 'var': '', 'label': '정답', 'hwp': 1}]
        hk = horiz_key(os.path.join(d, a))
        if hk:  # 배점 칸 없는 정답표 → 수동 표(문제지 배점)
            ps = pts_from_paper(os.path.join(d, q), len(hk))
            if not ps or sum(map(int, ps)) != 100:
                print('  배점 못 읽음', nm, ps and sum(map(int, ps)))
                continue
            manual[z + '_ans'] = {'|': {'a': ','.join(hk), 'p': ','.join(ps), 'src': 'HWP 정답표 + 문제지 [n점] 표시'}}
            print('  manual', nm, ''.join(hk), ''.join(ps))
        print('hosted', nm, z)
    json.dump(hosted, open(os.path.join(D, 'sn_hosted2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    json.dump(zmeta, open(os.path.join(D, 'sn_zip.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    json.dump(manual, open(os.path.join(D, 'sn_keys_manual.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == '__main__':
    main()
