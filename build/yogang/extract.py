# 2027 정시모집요강 PDF에서 '주요 변경사항' 부분 뽑기 (가이드 없는 대학) — Actions에서 실행
import json, os, re, subprocess, sys, urllib.request, urllib.parse
D = json.load(open('j.json', encoding='utf-8'))
have = set(os.listdir('guides')) if os.path.isdir('guides') else set()
os.makedirs('out', exist_ok=True)
KEY = re.compile(r'(주요\s*변경|변경\s*사항|달라지는|전년\s*대비|2026학년도\s*대비|변경\s*내용)')
done = 0
for u in D['univs']:
    if (u['id'] + '.json') in have:
        continue
    s27 = u.get('s27') or {}
    url = s27.get('u')
    if not url:
        open('out/%s.txt' % u['id'], 'w').write('## %s\nNO_URL\n' % u['n']); continue
    p = urllib.parse.urlsplit(url)
    url = urllib.parse.urlunsplit((p.scheme, p.netloc, urllib.parse.quote(p.path), p.query, ''))
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=60).read()
        open('t.pdf', 'wb').write(data)
        txt = subprocess.run(['pdftotext', '-layout', '-l', '12', 't.pdf', '-'], capture_output=True, text=True).stdout
    except Exception as e:
        open('out/%s.txt' % u['id'], 'w').write('## %s\nERR %s\n' % (u['n'], e)); continue
    pages = txt.split('\f')
    keep = []
    for i, pg in enumerate(pages):
        if KEY.search(pg):
            keep.append('--- p%d ---\n%s' % (i + 1, re.sub(r'[ \t]+', ' ', pg)[:4000]))
    open('out/%s.txt' % u['id'], 'w').write('## %s (%s)\n%s\n%s\n' % (u['n'], u['id'], url, '\n'.join(keep[:3]) if keep else 'NO_CHANGE_SECTION'))
    done += 1
print('done', done)
