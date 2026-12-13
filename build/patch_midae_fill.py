#!/usr/bin/env python3
"""미대 정시 판독기: 작년 결과가 비어 있던 116개 학과 채우기 (2026-12-13, 사용자: '성적없는곳 많음 · 실기쪽은 입학처 · 없는학교들도').
build/data/midae_fill.json (키: '대학|학과') 을 적용한다.
- r: 대학어디가 2026 실기전형 수능 성적(실기 점수 제외)
- ud: 입학처 발표 값(수능 백분위가 없으면 수능 판정 보류)
- gap: 2026 정시 미모집 / 실기 성적 비공개 / 공개 자료 없음 / 학과 개편 — 이유를 적어 빈칸 대신 보여줌
- cx: 공개된 경쟁률
이미 결과(r·ua·uc·ud)가 있는 학과는 건드리지 않는다.
사용: python3 build/patch_midae_fill.py _site"""
import json, os, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
here = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(root, 'assets', 'data', 'midae2027.json')
if not os.path.exists(p):
    print('midae fill: no json'); sys.exit(0)
F = json.load(open(os.path.join(here, 'data', 'midae_fill.json'), encoding='utf-8'))
d = json.load(open(p, encoding='utf-8'))
used = set(); n = 0
for x in d.get('units', []):
    if any(x.get(k) for k in ('r', 'ua', 'uc', 'ud')):
        continue
    key = '%s|%s' % (d['univs'][x['u']]['n'], x['unit'])
    f = F.get(key)
    if not f:
        continue
    if ('r' in f or 'ud' in f) and 'gap' not in f:
        x.pop('gap', None)   # 예전 '미발표·비공개' 안내가 새 결과와 어긋나지 않게
    for k, v in f.items():
        v = json.loads(json.dumps(v))
        if k == 'r':
            v['unit'] = v.get('unit') or x['unit']; v['gun'] = x.get('gun')
        x[k] = v
    used.add(key); n += 1
print('midae fill:', n, 'units; unused keys:', [k for k in F if k not in used][:10])
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# 결과 칸: 이유(gap)가 있으면 '같은 학과를 찾지 못했어요' 대신 그 이유를 보여 준다
hp = os.path.join(root, 'ipsi', 'midae-jeongsi-2027.html')
if os.path.exists(hp):
    h = open(hp, encoding='utf-8').read()
    old = "if(!r)return o.ua||o.uc||o.ud?'':'작년 결과 없음<small>2026학년도 결과 공시에서 같은 학과를 찾지 못했어요.</small>';"
    new = "if(!r)return o.ua||o.uc||o.ud?'':o.gap?esc(gapC(o.gap))+'<small>'+esc(o.gap.t||'')+'</small>':'작년 결과 없음<small>2026학년도 결과 공시에서 같은 학과를 찾지 못했어요.</small>';"
    if old in h:
        open(hp, 'w', encoding='utf-8').write(h.replace(old, new, 1)); print('midae fill: result cell uses gap reason')
    else:
        print('midae fill: result cell string not found')
