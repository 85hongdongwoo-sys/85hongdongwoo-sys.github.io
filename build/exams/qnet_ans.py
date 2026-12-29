"""큐넷 '최종정답' 게시판(cst00310) 공식 파일 → GitHub 릴리스(qnet-ans-<gId>)에 올리고 주소표(data/qnet_ans.json)를 만든다. (2026-12-29)
공공누리 제1유형(출처표시: 한국산업인력공단). 작업 세션은 q-net.or.kr에 못 붙어서 GitHub Actions(qnet-ans.yml)에서 실행.
주소표: {gId: [{title, date, seq, files: [[원래이름, 릴리스주소]]}]}  — 이미 올린 fileSeq는 건너뜀.
GIDS 환경변수(공백 구분)로 종목을 고를 수 있음. 비우면 qnet.json 의 전 종목."""
import html, json, os, re, subprocess, sys, tempfile, time, urllib.parse, urllib.request, http.cookiejar
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data')
REPO = os.environ.get('GITHUB_REPOSITORY', '85hongdongwoo-sys/85hongdongwoo-sys.github.io'); QN = 'https://www.q-net.or.kr'
OUT = os.path.join(D, 'qnet_ans.json')
M = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
Q = json.load(open(os.path.join(D, 'qnet.json'), encoding='utf-8'))
NAMES = {}
for r in Q['rows']: NAMES.setdefault(r['g'], r['q'])
GIDS = os.environ.get('GIDS', '').split() or sorted(NAMES)
UA = 'HongLifeTools/1.0 (+https://honglife.co.kr)'
cj = http.cookiejar.CookieJar(); op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def req(url, data=None, raw=False, tries=3):
    for i in range(tries):
        try:
            r = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data is not None else None, headers={'User-Agent': UA, 'Referer': QN + '/'})
            with op.open(r, timeout=120) as f:
                b = f.read(); return b if raw else b.decode('utf-8', 'ignore')
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(3 * (i + 1))
def gh(*a, check=True): return subprocess.run(['gh', *a], capture_output=True, text=True, check=check)
os.makedirs('ans_debug', exist_ok=True)
for g in GIDS:
    name = NAMES.get(g, ''); tag = f'qnet-ans-{g}'
    top = req(f'{QN}/cst003.do?id=cst00310&gSite=L&gId={g}')
    open(f'ans_debug/{g}_top.html', 'w').write(top)
    bid = re.search(r"boardId\s*[=:]\s*['\"]?(Q\d{3})", top); code = re.search(r"code\s*[=:]\s*['\"]?(\d{4})", top)
    bid = bid.group(1) if bid else 'Q006'; code = code.group(1) if code else ''
    posts, seen = [], set()
    for page in range(1, 10):
        h = req(f'{QN}/cst003.do?id=cst00301s01&gSite=L&gId={g}&gName={urllib.parse.quote(name)}&page={page}&schText=&schType=&boardId={bid}&code={code}')
        if page == 1: open(f'ans_debug/{g}_list1.html', 'w').write(h)
        rows = re.findall(r"goNext\('(\d+)'[^>]*>\s*([^<]+?)\s*</a>.*?(\d{4}\.\d{2}\.\d{2})", h, re.S)
        new = [x for x in rows if x[0] not in seen]
        if not new: break
        for a, t, d in new: seen.add(a); posts.append((a, re.sub(r'\s+', ' ', html.unescape(t)).strip(), d.replace('.', '-')))
        time.sleep(0.4)
    print('==', g, name, 'board', bid, code, 'posts', len(posts), flush=True)
    have = {e['seq']: e for e in M.get(g, [])}
    lst = []
    for a, t, d in posts:
        if a in have and all(u for _, u in have[a]['files']): lst.append(have[a]); continue
        h = req(f'{QN}/cst003.do?id=cst00302&gSite=L&gId={g}&artlSeq={a}&boardId={bid}')
        fl = [[html.unescape(nm), pth, sq] for pth, nm, sq in re.findall(r"fileDown\('([^']+)',\s*'([^']+)',\s*'(\d+)'\)", h)]
        e = {'title': t, 'date': d, 'seq': a, 'files': []}
        for nm, pth, sq in fl:
            ext = nm.lower().rsplit('.', 1)[-1]
            url = f'{QN}/cst003.do?id=cst00302s01&gSite=L&gId={g}&fileCode=R001&filePath={urllib.parse.quote(pth)}&fileName={urllib.parse.quote(nm)}&fileSeq={sq}'
            try:
                b = req(url, raw=True)
                if len(b) < 200 or b[:15].lower().startswith(b'<!doctype') or b[:6].lower().startswith(b'<html'):
                    print('  SKIP not file', nm, flush=True); e['files'].append([nm, '']); continue
                with tempfile.TemporaryDirectory() as td:
                    fp = os.path.join(td, f'{g}_{sq}.{ext}'); open(fp, 'wb').write(b)
                    if gh('release', 'view', tag, '-R', REPO, check=False).returncode != 0:
                        gh('release', 'create', tag, '-R', REPO, '-t', f'{name} 최종정답 (큐넷, 공공누리 제1유형)', '-n', '출처: 한국산업인력공단 큐넷(Q-Net) 최종정답 게시판. 공공누리 제1유형.', '--latest=false')
                    gh('release', 'upload', tag, fp, '-R', REPO, '--clobber')
                e['files'].append([nm, f'https://github.com/{REPO}/releases/download/{tag}/{g}_{sq}.{ext}'])
                print('  ', t, nm, len(b), flush=True)
            except Exception as ex:
                print('  FAIL', t, nm, ex, flush=True); e['files'].append([nm, ''])
            time.sleep(0.6)
        lst.append(e)
    M[g] = lst
    json.dump(M, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('done', {g: len(v) for g, v in M.items()})
