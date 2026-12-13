#!/usr/bin/env python3
"""미대 정시 판독기: 작년 결과가 어느 전형 것인지 분명히 적기 (2026-12-13, 사용자 지시).
'니가 올린것 수능전형이라고 적어놔야함 / 수능100%면 수능100%'
- 실기(수능+실기·단계별) 학과인데 작년 결과가 수능전형 것이면 → '2026 수능전형 결과 (실기 없이 수능으로 뽑은 전형 · 실기전형 결과 아님)'
- 수능만 보는 학과 → '2026 수능전형 결과 · 올해 반영: <2027 전형요소>' (2027이 수능 100%면 '수능 100%')
- 수능100 학과에 잘못 붙은 '2027 실기 포함 … 작년 결과는 수능 전형' 문구는 지운다(실기 없는 학과).
사용: python3 build/patch_midae_label.py _site"""
import json, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
p = os.path.join(root, 'assets', 'data', 'midae2027.json')
if not os.path.exists(p):
    print('midae label: no json'); sys.exit(0)
d = json.load(open(p, encoding='utf-8'))
n1 = n2 = 0
for x in d.get('units', []):
    r = x.get('r')
    if not r or r.get('_lab'):
        continue
    grp = r.get('grp') or ''
    if '수능' not in grp:
        continue
    typ = x.get('type') or ''
    sel = (x.get('sel') or '').strip()
    if typ == '수능100':
        if re.search(r'실기\s*포함', r.get('ctx') or ''):
            r['ctx'] = ''
        only = not re.search(r'학생부|출결|면접|실기|서류', sel)
        now = '수능 100%' if only else sel
        r['grp'] = '%s — 수능전형 결과 · 올해 반영 %s' % (grp, now) if now else '%s — 수능전형 결과' % grp
        n2 += 1
    else:
        r['grp'] = '%s — 수능전형 결과 (실기 없이 수능으로 뽑은 전형 · 실기전형 결과 아님)' % grp
        n1 += 1
    r['_lab'] = 1
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('midae label: 실기학과', n1, '/ 수능학과', n2)
