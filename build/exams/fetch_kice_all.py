#!/usr/bin/env python3
"""평가원 공식 기출(수능·모의평가 / 임용 중등·초등 / 검정고시) 원본 파일 전부 받기 → out/<묶음>_<연도>.zip + manifest.json
목록: build/exams/data/dl_suneung.json (suneung.re.kr), dl_kice.json (kice.re.kr) — [저장이름, fileSeq]"""
import json, os, re, sys, time, zipfile, urllib.request, collections
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
SRC = [('dl_suneung.json', 'https://www.suneung.re.kr/boardCnts/fileDown.do?fileSeq=', 'https://www.suneung.re.kr/'),
       ('dl_kice.json', 'https://www.kice.re.kr/boardCnts/fileDown.do?fileSeq=', 'https://www.kice.re.kr/')]
os.makedirs('out/files', exist_ok=True)
man, groups, fail = [], collections.defaultdict(list), []
for lst, base, ref in SRC:
    for name, seq in json.load(open(os.path.join(D, lst), encoding='utf-8')):
        p = os.path.join('out/files', name)
        ok = False
        for t in range(4):
            try:
                rq = urllib.request.Request(base + seq, headers={'User-Agent': 'Mozilla/5.0', 'Referer': ref})
                b = urllib.request.urlopen(rq, timeout=60).read()
                if len(b) > 1000 and not b[:15].lower().startswith(b'<!doctype') and b[:5] != b'<html':
                    open(p, 'wb').write(b); ok = True; break
            except Exception as e:
                pass
            time.sleep(2 + t * 3)
        if not ok:
            fail.append(name); continue
        g = re.match(r'^([^_]+)_(\d{4})', name)
        key = '%s_%s' % (g.group(1), g.group(2)) if g else 'etc'
        groups[key].append(name)
        man.append(dict(name=name, seq=seq, size=len(b), zip=key + '.zip'))
        time.sleep(0.4)
for k, names in groups.items():
    with zipfile.ZipFile('out/%s.zip' % k, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.write(os.path.join('out/files', n), n)
json.dump(dict(files=man, fail=fail), open('out/manifest.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(man), 'fail', len(fail), 'zips', len(groups))
