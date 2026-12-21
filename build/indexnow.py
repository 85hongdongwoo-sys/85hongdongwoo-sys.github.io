"""Notify Naver (Search Advisor IndexNow) and the shared IndexNow endpoint about new/changed pages.
MODE=all  -> every <loc> in https://honglife.co.kr/sitemap.xml
MODE=changed -> overlay/*.html files changed in the last commit (+ home, rss)."""
import glob, json, os, re, subprocess, urllib.request

HOST = 'honglife.co.kr'
KEY = [os.path.basename(p)[:-4] for p in glob.glob('overlay/*.txt') if re.fullmatch(r'[0-9a-f]{32}\.txt', os.path.basename(p))][0]
ENDPOINTS = ['https://searchadvisor.naver.com/indexnow', 'https://api.indexnow.org/indexnow']

def live_sitemap():
    req = urllib.request.Request(f'https://{HOST}/sitemap.xml', headers={'User-Agent': 'Mozilla/5.0 indexnow-ping'})
    xml = urllib.request.urlopen(req, timeout=60).read().decode('utf-8')
    return re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', xml)

def changed():
    out = subprocess.run(['git', 'diff', '--name-only', 'HEAD~1', 'HEAD'], capture_output=True, text=True).stdout.split()
    urls = []
    for f in out:
        if f.startswith('overlay/') and f.endswith('.html') and os.path.exists(f):
            p = f[len('overlay/'):]
            p = p[:-10] if p.endswith('index.html') else p
            urls.append(f'https://{HOST}/{p}')
    if os.path.exists('build/newcats') and any(f.startswith('build/newcats/') for f in out):
        urls += [u for u in live_sitemap() if '/gov/' in u]
    return urls + [f'https://{HOST}/', f'https://{HOST}/rss.xml']

mode = os.environ.get('MODE', 'changed')
# build/indexnow_prefix.txt 를 바꿔 올리면(push) 그 안의 경로(예: /ipsi/)로 시작하는 사이트맵 주소를 모두 보낸다
if mode == 'changed' and 'build/indexnow_prefix.txt' in subprocess.run(['git', 'diff', '--name-only', 'HEAD~1', 'HEAD'], capture_output=True, text=True).stdout.split():
    mode = 'prefix:' + open('build/indexnow_prefix.txt', encoding='utf-8').read().split()[0]
extra = os.environ.get('URLS', '').split()
if extra:
    urls = [u if u.startswith('http') else f'https://{HOST}/' + u.lstrip('/') for u in extra]
    mode = 'urls'
else:
    if mode.startswith('prefix:'):  # 예) prefix:/ipsi/ — 그 경로로 시작하는 사이트맵 주소만 (첫 화면·목록 → 최신 연도 순)
        pre = mode.split(':', 1)[1]
        def _rank(u):
            p = u.split(HOST, 1)[1]
            if p.count('/') <= 3 and not re.search(r'/20\d\d', p): return 0
            if re.search(r'202[67]', p): return 1
            if re.search(r'202[45]', p): return 2
            return 3
        urls = sorted([u for u in live_sitemap() if u.split(HOST, 1)[1].startswith(pre)], key=_rank)
    else:
        urls = live_sitemap() if mode == 'all' else changed()
urls = list(dict.fromkeys(u for u in urls if u.startswith(f'https://{HOST}/')))
if mode == 'urls':  # 직접 지정한 주소는 실제로 열리는지(200·검색 제외 없음) 먼저 확인하고 정상인 것만 보낸다
    ok = []
    for u in urls:
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 indexnow-check'}), timeout=30)
            h = r.read().decode('utf-8', 'ignore')
            ni = bool(re.search(r'<meta name="(robots|googlebot)" content="[^"]*noindex', h))
            print('live', r.status, 'NOINDEX' if ni else 'indexable', u)
            if r.status == 200 and not ni: ok.append(u)
        except Exception as e:
            print('live FAIL', u, e)
    urls = ok
print('mode', mode, 'urls', len(urls))
for ep in ENDPOINTS:
    for i in range(0, len(urls), 10000):
        body = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': f'https://{HOST}/{KEY}.txt',
                           'urlList': urls[i:i + 10000]}).encode()
        req = urllib.request.Request(ep, data=body, method='POST',
                                     headers={'Content-Type': 'application/json; charset=utf-8'})
        try:
            r = urllib.request.urlopen(req, timeout=60)
            print(ep, r.status, r.read()[:200])
        except urllib.error.HTTPError as e:
            print(ep, 'HTTP', e.code, e.read()[:300])
        except Exception as e:
            print(ep, 'ERR', e)
