# 가이드 없는 대학의 2027 정시모집요강 PDF 전체 텍스트 (Actions에서 실행)
import json, os, re, ssl, subprocess, urllib.request, urllib.parse, time
CTX = ssl.create_default_context(); CTX.options |= getattr(ssl, 'OP_LEGACY_SERVER_CONNECT', 0x4)
D = json.load(open('j.json', encoding='utf-8'))
have = set(os.listdir('guides'))
OVR = json.load(open('../build/yogang/override.json', encoding='utf-8'))
os.makedirs('full', exist_ok=True)
for u in D['univs']:
    if (u['id'] + '.json') in have: continue
    url = OVR.get(u['n']) or (u.get('s27') or {}).get('u')
    if not url:
        open('full/%s.txt' % u['id'], 'w').write('## %s\nNO_URL\n' % u['n']); continue
    p = urllib.parse.urlsplit(url)
    url = urllib.parse.urlunsplit((p.scheme, p.netloc, urllib.parse.quote(p.path), p.query, ''))
    data = None; last = None
    for k in range(3):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120, context=CTX).read(); break
        except Exception as e:
            last = e; time.sleep(5)
    if data is None or not data.startswith(b'%PDF'):
        open('full/%s.txt' % u['id'], 'w').write('## %s\nERR %s\n' % (u['n'], last or 'not pdf')); continue
    open('t.pdf', 'wb').write(data)
    txt = subprocess.run(['pdftotext', '-layout', 't.pdf', '-'], capture_output=True, text=True).stdout
    pages = txt.split('\f')
    body = '\n'.join('=== p%d ===\n%s' % (i + 1, re.sub(r'[ \t]{2,}', '  ', pg)) for i, pg in enumerate(pages) if pg.strip())
    open('full/%s.txt' % u['id'], 'w').write('## %s (%s)\n%s\n%s\n' % (u['n'], u['id'], url, body))
print('ok')
