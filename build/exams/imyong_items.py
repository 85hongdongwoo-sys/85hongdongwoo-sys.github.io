#!/usr/bin/env python3
"""교원임용 서술형 회차(2014~) 문항 목록 뽑기 — 예시 답안 작성용 (2026-12-20)
입력: build/exams/data/imyong_papers.json (+ 저장소 PDF: /home/claude/<repo>/...)
출력: build/exams/data/imyong_items.json  [{id, slug, subj, year, label, pdf, total, n, items:[{no, kind(기입/서술/논술), pts, q}]}]
문제지 첫 쪽의 'N문항 M점'과 뽑은 문항 수·배점 합이 다르면 check=false 로 표시"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'newpages'))
import gichul_exams_imyong as M
ROOT = M.ROOT


def text(pdf):
    """2단 문제지: 쪽마다 왼쪽 단 → 오른쪽 단 순서로 읽기"""
    f = '/home/claude' + pdf
    info = subprocess.run(['pdfinfo', f], capture_output=True, text=True).stdout
    n = int(re.search(r'Pages:\s*(\d+)', info).group(1))
    out = []
    for pg in range(1, n + 1):
        sz = re.search(r'Page\s+%d size:\s*([\d.]+) x ([\d.]+)' % pg, subprocess.run(['pdfinfo', '-f', str(pg), '-l', str(pg), f], capture_output=True, text=True).stdout)
        w, h = (float(sz.group(1)), float(sz.group(2))) if sz else (595, 842)
        if w > h:  # 가로 쪽(A3 도판 등)은 통째로
            out.append(subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), f, '-'], capture_output=True, text=True).stdout)
            continue
        for x0 in (0, w / 2):
            out.append(subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), '-r', '72', '-x', str(int(x0)), '-y', '0', '-W', str(int(w / 2) + 1), '-H', str(int(h)), f, '-'], capture_output=True, text=True).stdout)
    return '\n'.join(out)


def kind_of(q, pts=None):
    if re.search(r'[Ee]xplain|[Dd]escribe|[Ii]dentify .* and explain', q):
        return '서술'
    if re.search(r'follow the directions', q):
        return '기입' if (pts or 0) <= 2 else '서술'
    if re.search(r'서술하시오|논하시오|설명하시오|<\s*작성\s*방법\s*>', q):
        return '서술'
    return '기입'


def parse(t):
    flat = re.sub(r'\s+', ' ', t)
    head = re.search(r'(\d+)\s*\S{0,1}항\s*(\d+)\s*\S{1}(?=\s|$)', flat)
    found = {}
    for m in re.finditer(r'(?<![\d.\w])(\d{1,2})\.\s+((?:(?!\s\d{1,2}\.\s).){4,700}?)(?:\[|【)\s*(\d+(?:\.\d+)?)\s*(?:점|points?|\S)\s*(?:\]|】)', flat):
        n = int(m.group(1))
        if n in found or n > 40:
            continue
        q = m.group(2).strip()
        found[n] = dict(no=n, kind=kind_of(q, float(m.group(3))), pts=float(m.group(3)) if '.' in m.group(3) else int(m.group(3)), q=q[:200])
    items = [found[k] for k in sorted(found)]
    return items, (int(head.group(1)), int(head.group(2))) if head else (None, None)


def main():
    out, bad = [], []
    for p in M.PAPERS:
        if p['y'] < 2014 or p.get('key'):
            continue
        T = (lambda: '\n'.join(open(x, errors='replace').read() for x in p['txt'] if os.path.exists(x))) if p.get('txt') else (lambda: text(p['pdf']))
        if p['label'] in ('교직논술',) or p['label'] == '논술':
            t = T(); m = re.search(r'다음은.*?\[\s*20\s*점\s*\]', re.sub(r'\s+', ' ', t))
            out.append(dict(id=M.pid(p), slug=p['slug'], subj=M.NAME.get(p['slug'], p['slug']), year=p['y'], label=p['label'], pdf=p['pdf'], total=20, n=1, check=bool(m),
                            items=[dict(no='논술', kind='논술', pts=20, q=(m.group(0)[:300] if m else ''))]))
            continue
        if p['slug'] == 'imyong-edu' or '교육학' in p['label'] and '특수' not in p['label']:
            t = T()
            m = re.search(r'다음은.*?\[20점\]', re.sub(r'\s+', ' ', t))
            out.append(dict(id=M.pid(p), slug=p['slug'], subj=M.NAME.get(p['slug'], p['slug']), year=p['y'], label=p['label'], pdf=p['pdf'], total=20, n=1, check=True,
                            items=[dict(no='논술', kind='논술', pts=20, q=(m.group(0)[:300] if m else ''))]))
            continue
        t = T()
        items, (hn, hp) = parse(t)
        ok = bool(items) and hn == len(items) and abs(sum(i['pts'] for i in items) - (hp or -1)) < 0.01
        if not ok:
            bad.append((M.pid(p), hn, len(items), hp, sum(i['pts'] for i in items)))
        out.append(dict(id=M.pid(p), slug=p['slug'], subj=M.NAME.get(p['slug'], p['slug']), year=p['y'], label=p['label'], pdf=p['pdf'], total=hp, n=hn, check=ok, items=items))
    json.dump(out, open(os.path.join(ROOT, 'build', 'exams', 'data', 'imyong_items.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    c = Counter(); ci = Counter()
    for o in out:
        c[o['subj']] += 1; ci[o['subj']] += len(o['items'])
    out.sort(key=lambda o: (o['slug'], o['year'], o['label']))
    print('papers', len(out), 'items', sum(ci.values()), 'unchecked', len(bad))
    for k in c: print(' ', k, c[k], ci[k])
    for b in bad[:40]: print('  ?', b)


if __name__ == '__main__':
    main()
