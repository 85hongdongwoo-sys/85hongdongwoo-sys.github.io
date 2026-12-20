#!/usr/bin/env python3
"""검정고시(고졸·중졸·초졸, 제1·2회) 기출 → 공무원 기출과 같은 형식 데이터 (2026-12-20)
문제지·정답표: 한국교육과정평가원 검정고시 「기출문제」 게시판 공식 PDF를 우리 저장소(gichul-gong)에 올린 것.
  /gichul-gong/<slug>/<연도>/<md5(과목)[:8]>.pdf  · 정답표 /gichul-gong/<slug>/<연도>/dap.pdf
정답: build/exams/data/gumjeong_keys.json (평가원 정답표(확정) PDF에서 뽑음 — 0 = 복수 정답)
쓰는 것: data/gosi/gumjeong-<go|jung|cho>[-2]_catalog.json, data/gosi/ans/<slug>_<연도>.json
사용:
  python3 build/newpages/conv_gumjeong.py [--host 내려받은PDF폴더]   # --host: 폴더의 <fileSeq>.pdf 를 gichul-gong 저장소 자리로 복사
  python3 build/newpages/gen_gichul_exam.py gumjeong-go   (각 slug)"""
import hashlib, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
HOME = os.path.dirname(REPO)
D = os.path.join(REPO, 'build', 'exams', 'data')
OUT = os.path.join(REPO, 'data', 'gosi')
HID = lambda s: hashlib.md5(s.encode()).hexdigest()[:8]
GLV = {'고졸': 'go', '중졸': 'jung', '초졸': 'cho'}
K = json.load(open(os.path.join(D, 'gumjeong_keys.json'), encoding='utf-8'))
SRC = sys.argv[sys.argv.index('--host') + 1] if '--host' in sys.argv else None


def size(p):
    if not os.path.exists(p):
        return ''
    b = os.path.getsize(p)
    return '%.1fMB' % (b / 1048576) if b >= 1048576 else '%dKB' % max(1, b // 1024)


cats = {}
for k, v in sorted(K['keys'].items()):
    y, rn, lv = k.split('-')
    slug = 'gumjeong-%s%s' % (GLV[lv], '' if rn == '1' else '-2')
    files = K['files'].get(k, {})
    base = os.path.join(HOME, 'gichul-gong', slug, y)
    subs = [s for s in v['ans'] if s in files]
    if not subs:
        continue
    if SRC:
        os.makedirs(base, exist_ok=True)
        for s in subs:
            shutil.copyfile(os.path.join(SRC, files[s] + '.pdf'), os.path.join(base, HID(s) + '.pdf'))
        shutil.copyfile(os.path.join(SRC, v['dap'] + '.pdf'), os.path.join(base, 'dap.pdf'))
    subs = [s for s in subs if os.path.exists(os.path.join(base, HID(s) + '.pdf'))]  # 저장소에 없는 문제지는 줄을 만들지 않음
    if not subs:
        continue
    m = v['date'][:7].split('-')
    date = '%s년 %d월' % (m[0], int(m[1]))
    aj = dict(date=date, ans={s: v['ans'][s] for s in subs}, c={s: 4 for s in subs}, t={s: 40 for s in subs},
              sizes={s: size(os.path.join(base, HID(s) + '.pdf')) for s in subs}, bk={s: '-' for s in subs})
    if not os.path.exists(os.path.join(base, 'dap.pdf')):
        aj['dap'] = ''
    json.dump(aj, open(os.path.join(OUT, 'ans', '%s_%s.json' % (slug, y)), 'w', encoding='utf-8'), ensure_ascii=False)
    cats.setdefault(slug, {})[y] = dict(s=subs, bk=['-'], date=date, nans=0)
for slug, years in cats.items():
    json.dump(dict(code=slug, years=dict(sorted(years.items()))), open(os.path.join(OUT, slug + '_catalog.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(slug, len(years), min(years), '~', max(years))
