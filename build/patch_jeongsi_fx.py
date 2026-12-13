# -*- coding: utf-8 -*-
"""정시·미대 판독기: 2027 수능 성적 발표 후 자료 반영.
1) 화면: 탐구 '과목' 선택(과목별 표준점수 최고점용), 백분위→등급 추정(G9), 대학 변환표준점수표(VT)
2) 데이터: build/data/jeongsi_fx.json 의 계산식을 jeongsi2027.json 반영 그룹(eg)에 넣음
usage: python3 build/patch_jeongsi_fx.py _site
"""
import json, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '_site'
HERE = os.path.dirname(os.path.abspath(__file__))
FX = json.load(open(os.path.join(HERE, 'data', 'jeongsi_fx.json'), encoding='utf-8'))

# 2027 수능 탐구 과목별 표준점수 최고점 (평가원 2026.12.10 채점 결과)
SOC = {'생활과 윤리': 65, '윤리와 사상': 67, '한국지리': 67, '세계지리': 67, '동아시아사': 69,
       '세계사': 72, '경제': 68, '정치와 법': 77, '사회·문화': 67}
SCI = {'물리학Ⅰ': 69, '화학Ⅰ': 70, '생명과학Ⅰ': 70, '지구과학Ⅰ': 69,
       '물리학Ⅱ': 70, '화학Ⅱ': 75, '생명과학Ⅱ': 68, '지구과학Ⅱ': 67}
JOB = {'성공적인 직업생활': 80, '농업 기초 기술': 71, '공업 일반': 64, '상업 경제': 69,
       '수산·해운 산업 기초': 65, '인간 발달': 66}
ALL = {**SOC, **SCI, **JOB}


def opts():
    o = '<option value="">구분·과목</option><option value="사탐">사탐(과목 미선택)</option><option value="과탐">과탐(과목 미선택)</option>'
    for lab, d, k in (('사회탐구', SOC, '사탐'), ('과학탐구', SCI, '과탐'), ('직업탐구', JOB, '직탐')):
        o += '<optgroup label="%s">' % lab + ''.join('<option value="%s|%s">%s</option>' % (k, n, n) for n in d) + '</optgroup>'
    return o


JSADD = ("var SMX=%s;function G9(p){if(p==null)return null;return p>=96?1:p>=89?2:p>=77?3:p>=60?4:p>=40?5:p>=23?6:p>=11?7:p>=4?8:9}"
         "var VTT=%s;function VT(n,p){var t=VTT[n];if(!t||p==null)return null;var i=100-Math.round(p);return i>=0&&i<=100?t[i]:null}\n")


def patch_html(path, vt):
    if not os.path.exists(path):
        return 0
    s = open(path, encoding='utf-8').read()
    if 'function G9(' in s:
        return 0
    n0 = len(s)
    for i in ('1', '2'):
        s = re.sub(r'(<select id="ji%st" aria-label=")탐구%s 구분(">)<option value="">구분</option><option>사탐</option><option>과탐</option>' % (i, i),
                   r'\g<1>탐구%s 구분·과목\g<2>' % i + opts(), s)
        s = s.replace("t%sk:TY[$('#ji%st').value]||null" % (i, i),
                      "t%sk:TY[($('#ji%st').value||'').split('|')[0]]||null,t%sm:SMX[($('#ji%st').value||'').split('|')[1]]||null,t%sz:/Ⅱ/.test($('#ji%st').value||'')?2:1" % (i, i, i, i, i, i))
    s = s.replace("t2k:'탐구2 구분',", "t2k:'탐구2 구분',t1m:'탐구1 과목',t2m:'탐구2 과목',")
    s = s.replace("new Function('V','TOP','MX','MN','RD','ENG','HIS','TB','return '+F.j)",
                  "new Function('V','TOP','MX','MN','RD','ENG','HIS','TB','G9','VT','return '+F.j)")
    s = s.replace("function(n){return T9((F.T||{})[n])});", "function(n){return T9((F.T||{})[n])},G9,VT);")
    s = s.replace('var FXC={};', JSADD % (json.dumps(ALL, ensure_ascii=False), json.dumps(vt)) + 'var FXC={};', 1)
    s = s.replace('2026 기준 내 환산점수', '내 환산점수(2027 요강·올해 최고점)').replace('내 2026 기준 환산점수', '내 2027 기준 환산점수')
    open(path, 'w', encoding='utf-8').write(s)
    return len(s) - n0


def nine(a):
    if not isinstance(a, list) or len(a) < 3 or not isinstance(a[2] if a[0] == 'area' else a[3], list):
        return [0] * 9
    v = a[2] if a[0] == 'area' else a[3]
    return [x if x is not None else 0 for x in v]


def patch_data(path):
    if not os.path.exists(path):
        return 0, []
    D = json.load(open(path, encoding='utf-8'))
    byn = {u['n']: u for u in D['univs']}
    done, miss = 0, []
    for key, f in FX['groups'].items():
        un, gn = key.split('|', 1)
        u = byn.get(un)
        eg = None
        if u:
            for e in u.get('eg') or []:
                if e.get('n') == gn:
                    eg = e
        if eg is None:
            miss.append(key)
            continue
        fx = {'j': f['j'], 'b': f.get('b', 'std'), 'sc': f['sc'], 'cmp': f.get('cmp', 0 if eg.get('chg') else 1),
              'vf': f.get('vf', 'ok'), 'cv': 0,
              'E': f.get('E') or nine(eg.get('E')), 'H': f.get('H') or nine(eg.get('H')), 'T': f.get('T', {})}
        if f.get('note'):
            fx['note'] = f['note']
        eg['fx'] = fx
        eg.pop('fxp', None)
        eg['src27'] = f.get('src', '2027 정시모집요강 + 2027 수능 채점결과(표준점수 최고점)')
        done += 1
    D['asof'] = FX.get('asof', D.get('asof'))
    json.dump(D, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return done, miss


if __name__ == '__main__':
    vt = FX.get('vt', {})
    for p in ('ipsi/jeongsi-2027.html', 'ipsi/midae-jeongsi-2027.html'):
        print(p, patch_html(os.path.join(ROOT, p), vt))
    d, m = patch_data(os.path.join(ROOT, 'assets/data/jeongsi2027.json'))
    print('jeongsi fx', d, 'missing', m)
