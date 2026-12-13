# -*- coding: utf-8 -*-
"""미대 판독기: 2027 요강 대조 수정분(build/data/midae_fix.json) 반영.
키 '대학|학과' → prac(실기 종목·시간·화지·출제·배점) 부분 병합, gun(모집군), fx(수능 계산식) 교체.
usage: python3 build/patch_midae_fix.py _site
"""
import json, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '_site'
HERE = os.path.dirname(os.path.abspath(__file__))
FIX = json.load(open(os.path.join(HERE, 'data', 'midae_fix.json'), encoding='utf-8'))


def main():
    p = os.path.join(ROOT, 'assets/data/midae2027.json')
    if not os.path.exists(p):
        print('no midae json'); return
    D = json.load(open(p, encoding='utf-8'))
    names = [u['n'] for u in D['univs']]
    idx = {}
    for o in D['units']:
        idx[names[o['u']] + '|' + o['unit']] = o
    done, miss = 0, []
    for k, f in FIX.items():
        o = idx.get(k)
        if o is None:
            miss.append(k); continue
        if 'gun' in f:
            o['gun'] = f['gun']
        if f.get('prac'):
            if not o.get('prac'):
                o['prac'] = {'types': [], 'cats': [], 'prof': [], 'choose': '', 'time': '', 'paper': '', 'mat': '', 'topic': '', 'pts': None}
            for kk, vv in f['prac'].items():
                o['prac'][kk] = vv
        if f.get('fx'):
            fx = dict(o.get('fx') or {})
            fx.update(f['fx'])
            o['fx'] = fx
        done += 1
    json.dump(D, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('midae fix', done, 'missing', miss)


if __name__ == '__main__':
    main()
