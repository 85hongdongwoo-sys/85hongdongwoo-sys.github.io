# -*- coding: utf-8 -*-
"""정시 도구 이름: '정시 합격 가능성 계산기' / '정시 계산기' → '2027 정시 합격예측' (2026-12-26 사용자 요청).
전문대·미대 도구 이름은 그대로 둬요. <meta name="keywords"> 안의 검색어도 그대로 둬요.
usage: python3 build/patch_jeongsi_name.py _site
"""
import os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '_site'
NEW = '2027 정시 합격예측'
NB = r'(?<!전문대 )(?<!미대 )'

RULES = [
    (re.compile(r'2027 정시 <b>합격 가능성 계산기</b>'), '2027 정시 <b>합격예측</b>'),
    (re.compile(NB + r'(?:2027 )?정시 합격 가능성 계산기와'), NEW + '과'),
    (re.compile(NB + r'(?:2027 )?정시 합격 가능성 계산기'), NEW),
    (re.compile(NB + r'정시 계산기와'), NEW + '과'),
    (re.compile(NB + r'정시 계산기'), NEW),
]
KW = re.compile(r'<meta name="keywords"[^>]*>')


def fix(s):
    keep = {}
    def hold(m):
        k = '\x00KW%d\x00' % len(keep)
        keep[k] = m.group(0)
        return k
    s = KW.sub(hold, s)
    for r, t in RULES:
        s = r.sub(t, s)
    s = s.replace(NEW + ' 합격예측', NEW)  # 겹침 방지
    for k, v in keep.items():
        s = s.replace(k, v)
    return s


n = 0
for dp, dn, fn in os.walk(ROOT):
    for f in fn:
        if not f.endswith(('.html', '.js', '.json')):
            continue
        p = os.path.join(dp, f)
        try:
            s = open(p, encoding='utf-8').read()
        except Exception:
            continue
        if '계산기' not in s and '합격예측' not in s:
            continue
        t = fix(s)
        if t != s:
            open(p, 'w', encoding='utf-8').write(t)
            n += 1
print('jeongsi name', n)
