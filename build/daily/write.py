# -*- coding: utf-8 -*-
"""분야별 '오늘의 소식' 글 쓰기 (2026-12-26) — 매일 분야마다 1편
1) Bing 뉴스 RSS로 분야 기사 제목·링크를 모아 같은 사건끼리 묶고, 기사가 가장 많이 나온 사건 1개를 고름
2) 그 사건 기사 2~3개의 본문 문단을 직접 받아 옴 (제목만 보고 쓰지 않음)
3) 제미나이(무료)가 그 본문만 근거로 우리 말로 새로 씀 (복사·지어내기 금지)
4) 검사: 글 속 숫자가 모두 원문에 있는지 확인 — 하나라도 없으면 그날 그 분야는 쉼
결과: overlay/data/daily/<분야>/<날짜>.json  (사이트 페이지는 build/daily/render.py 가 빌드 때 만듦)
사용: GEMINI_API_KEY=... python3 build/daily/write.py [분야 ...]"""
import datetime, html, json, os, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'haeseol'))
KEY = os.environ.get('GEMINI_API_KEY', '')
G = 'https://generativelanguage.googleapis.com/v1beta/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'overlay', 'data', 'daily')
UA = {'User-Agent': 'Mozilla/5.0 (compatible; honglife-daily/1.0)'}
TODAY = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).date().isoformat()

CATS = {
    'ipsi':   ('시험·기출', ['공무원 시험', '국가자격시험', '수능 입시', '임용시험'], [('2027 시험 일정·공고', '/ipsi/g/calendar.html'), ('AI 해설 기출', '/ipsi/g/haeseol.html')]),
    'office': ('문서·파일', ['한글 HWP 업데이트', 'PDF 문서 보안', '엑셀 오피스 업데이트', '전자문서 정부'], [('문서·파일 도구', '/office/')]),
    'design': ('디자인', ['디자인 트렌드', '폰트 무료 배포', '캔바 포토샵 AI 디자인'], [('디자인 도구', '/design/')]),
    'living': ('생활·건강', ['건강보험 혜택', '생활 지원금 신청', '병원 약국 건강 정보', '난방비 전기요금'], [('생활·건강 도구', '/living/')]),
    'invest': ('투자·부동산', ['주택담보대출 금리', '청약 일정', '전세 사기 대책', '주식 세금 ISA'], [('투자·부동산 도구', '/invest/')]),
    'cartrip': ('자동차·여행', ['자동차세 연납', '고속도로 통행료', '항공권 여행 비자', '전기차 보조금'], [('자동차·여행 도구', '/cartrip/')]),
    'learn':  ('공부·학습지', ['초등 교육과정', '교육부 학습', '학생 문해력', '방학 공부'], [('공부·학습지 도구', '/learn/')]),
    'aidev':  ('AI·개발·PC', ['생성형 AI 서비스', '윈도우 업데이트', '챗GPT 클로드 제미나이', '개인정보 해킹 보안'], [('AI·개발·PC 도구', '/aidev/')]),
    'fun':    ('게임·테스트·운세', ['신작 게임 출시', '2027 운세 띠', '심리테스트 유행', '보드게임 퍼즐'], [('게임·테스트·운세', '/fun/')]),
}


# 분야와 상관있는 사건만 (제목에 이 말이 하나는 있어야) + 사고·범죄·참사 뉴스는 쓰지 않음 (2026-12-26)
REL = {'ipsi': r'시험|공무원|자격|수능|입시|임용|채용|합격|기출|모의고사|대입|원서', 'office': r'한글|HWP|PDF|엑셀|워드|문서|오피스|파일|전자문서|스캔',
       'design': r'디자인|폰트|서체|글꼴|캔바|포토샵|일러스트|색상|로고', 'living': r'건강|보험|지원금|바우처|요금|병원|약|생활|복지|신청|난방|전기',
       'invest': r'대출|금리|청약|전세|주식|부동산|세금|ISA|주택|아파트|투자', 'cartrip': r'자동차|차량|운전|고속도로|통행료|항공|여행|교통|전기차|비자|공항',
       'learn': r'교육|학습|학생|초등|중학|공부|교과|학교|방학|문해력', 'aidev': r'AI|인공지능|윈도우|업데이트|보안|해킹|개발|앱|챗GPT|클로드|제미나이|PC',
       'fun': r'게임|운세|띠|심리테스트|퍼즐|보드게임|테스트|타로'}
BAN = r'사망|숨져|숨진|살인|살해|화재|참사|사고|폭행|성범죄|자살|추락|실종|흉기|구속|체포'


def get(url, timeout=25):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def rss(q):
    u = 'https://www.bing.com/news/search?' + urllib.parse.urlencode({'q': q, 'format': 'rss', 'setlang': 'ko-kr', 'cc': 'kr', 'qft': 'interval="7"'})
    x = get(u).decode('utf-8', 'ignore'); out = []
    for it in re.findall(r'<item>(.*?)</item>', x, re.S):
        t = html.unescape(re.sub(r'<.*?>', '', (re.search(r'<title>(.*?)</title>', it, re.S) or [None, ''])[1]))
        l = html.unescape((re.search(r'<link>(.*?)</link>', it, re.S) or [None, ''])[1]).strip()
        d = (re.search(r'<pubDate>(.*?)</pubDate>', it) or [None, ''])[1]
        m = re.search(r'[?&]url=([^&]+)', l)
        if m: l = urllib.parse.unquote(m.group(1))
        src = (re.search(r'<News:Source>(.*?)</News:Source>', it) or [None, ''])[1]
        if t and l.startswith('http'): out.append(dict(t=t.strip(), u=l, d=d, s=html.unescape(src)))
    return out


def toks(t):
    return set(re.findall(r'[가-힣A-Za-z]{2,}|\d{3,}', re.sub(r',(?=\d{3})', '', t)))


def same(a, b):
    ta, tb = toks(a), toks(b)
    if any(len(w) >= 4 and w.isdigit() for w in ta & tb): return True
    return len(ta & tb) / max(1, len(ta | tb)) >= 0.35


def body(url):
    try:
        x = get(url, 20).decode('utf-8', 'ignore')
    except Exception:
        try: x = get(url, 20).decode('euc-kr', 'ignore')
        except Exception: return ''
    x = re.sub(r'(?is)<(script|style|noscript|header|footer|nav|aside)[^>]*>.*?</\1>', ' ', x)
    ps = [html.unescape(re.sub(r'<[^>]+>', ' ', p)) for p in re.findall(r'(?is)<p[^>]*>(.*?)</p>', x)]
    if sum(len(p) for p in ps) < 400:   # <p> 없는 기사: 본문 div 의 줄바꿈 글
        ps = [html.unescape(re.sub(r'<[^>]+>', ' ', p)) for p in re.split(r'(?i)<br\s*/?>', x)]
    ps = [re.sub(r'\s+', ' ', p).strip() for p in ps]
    ps = [p for p in ps if len(p) > 40 and not re.search(r'무단|저작권|ⓒ|©|기자\s*=|구독|광고|copyright', p, re.I)]
    return '\n'.join(ps)[:7000]


def pick_model():
    r = json.loads(get(G + 'models?pageSize=200&key=' + KEY))
    ms = [m['name'].split('/')[-1] for m in r.get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
    ok = [m for m in ms if 'flash' in m and not any(b in m for b in ('image', 'tts', 'live', 'audio', 'embed', 'exp', 'robot', 'computer', 'lite', 'nano'))]
    ok.sort(key=lambda m: -float((re.findall(r'(\d+(?:\.\d+)?)', m) or ['0'])[0]))
    return ok


MODELS = []


def ask(prompt):
    body_ = json.dumps({'contents': [{'role': 'user', 'parts': [{'text': prompt}]}],
                        'generationConfig': {'temperature': 0.4, 'maxOutputTokens': 16000, 'responseMimeType': 'application/json'}}).encode()
    for t in range(6):
        m = MODELS[0]
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(G + 'models/' + m + ':generateContent?key=' + KEY, body_, {'Content-Type': 'application/json'}), timeout=300).read())
            return json.loads(''.join(p.get('text', '') for p in r['candidates'][0]['content']['parts']))
        except urllib.error.HTTPError as e:
            print('  HTTP', e.code, m)
            if e.code == 429 and len(MODELS) > 1: MODELS.pop(0); continue
            time.sleep(20 * (t + 1))
        except Exception as e:
            print('  err', str(e)[:120]); time.sleep(10)
    return None


PROMPT = '''너는 생활 도구 사이트 '홍라이프 도구'의 [{cat}] 분야 기자야.
아래 [원문]들은 같은 사건을 다룬 기사 본문이야. 이 원문에 있는 사실만 근거로, 진짜 신문 기사처럼 새 기사를 써.
기사 쓰는 법:
- 문체는 신문 기사체(~했다, ~이다, ~할 전망이다). 감탄·구어체·이모지 금지.
- 역피라미드: 첫 문단(리드)에 누가·언제·무엇을·왜를 2문장으로 담고, 다음 문단부터 배경 → 세부 내용 → 앞으로의 일정·전망 순서.
- 원문 문장을 그대로 옮기지 말고 완전히 새 문장으로 써. 직접 인용은 꼭 필요할 때 15자 이내로 1번만.
- 원문에 없는 숫자·날짜·이름·주장은 절대 넣지 마. 언론사·기자 이름 대신 "정부 발표에 따르면", "보도에 따르면"처럼 써.
- 본문 6~9문단, 합쳐 1800~2600자. 문단마다 3~5문장. 원문에 있는 세부 사항(대상·조건·금액·기간·장소·절차·예외·담당 기관·과거와 달라진 점)을 빠짐없이 구체적으로 담아.
- 소제목은 3~4개: 예) '무엇이 바뀌나', '누가 대상인가', '신청·이용 방법', '주의할 점', '앞으로 일정'.
- 원문에 표로 정리할 만한 숫자·항목(대상별 금액, 일정, 비교)이 있으면 table에 정리해(없으면 빈 배열). 절차가 있으면 steps에 순서대로.
- 제목: 신문 제목처럼 짧고 힘 있게(30자 안팎). 핵심 키워드를 앞에 두고, 가능하면 '신청·방법·언제·얼마·바뀌는 점·준비물' 같은 사람들이 검색하는 말을 넣어.
JSON 하나만 출력:
{{"title":"기사 제목","subtitle":"부제(40자 안팎, 핵심 숫자나 요점)","summary":"검색 결과 설명문(80자 안팎)",
"lead":"리드 문단 2문장","body":[{{"h":"소제목(없으면 빈칸)","p":"문단"}},{{"h":"","p":"문단"}}],
"table":{{"caption":"표 제목","head":["항목","내용"],"rows":[["…","…"]]}},"steps":["절차 1단계", "…"],
"points":["독자가 알아둘 점 4~6개, 각 1~2문장(신청·준비·확인 방법, 기한, 놓치기 쉬운 점)"],
"faq":[{{"q":"사람들이 검색창에 칠 법한 질문","a":"원문 근거 답 2~3문장"}},{{"q":"…","a":"…"}},{{"q":"…","a":"…"}},{{"q":"…","a":"…"}},{{"q":"…","a":"…"}}],
"keywords":["검색 키워드 4~6개"],"img_query":"대표 사진 검색어 영어 2~4단어(예: exam hall desk, highway toll gate)"}}
[원문]
{src}'''


IMG_PROMPT = ('뉴스 기사 대표 그림. 주제: {title}. 사실적인 사진 느낌의 일러스트, 밝고 깨끗한 색감(블루·바이올렛 계열), 16:9 가로 구도. '
              '글자·로고·워터마크·실존 인물 얼굴은 넣지 말 것.')


def make_image(title, path):
    """제미나이 무료 이미지 모델로 대표 그림 1장 (실패하면 없음 → 페이지에서 분야 카드 그림으로 대신)"""
    try:
        r = json.loads(get(G + 'models?pageSize=200&key=' + KEY))
        ims = [m['name'].split('/')[-1] for m in r.get('models', []) if 'image' in m['name'] and 'generateContent' in m.get('supportedGenerationMethods', [])]
        ims.sort(key=lambda m: -float((re.findall(r'(\d+(?:\.\d+)?)', m) or ['0'])[0]))
        for m in ims[:3]:
            b = json.dumps({'contents': [{'role': 'user', 'parts': [{'text': IMG_PROMPT.format(title=title)}]}],
                            'generationConfig': {'responseModalities': ['IMAGE', 'TEXT']}}).encode()
            try:
                rr = json.loads(urllib.request.urlopen(urllib.request.Request(G + 'models/' + m + ':generateContent?key=' + KEY, b, {'Content-Type': 'application/json'}), timeout=180).read())
            except Exception as e:
                print('  img fail', m, str(e)[:80]); continue
            for p_ in rr['candidates'][0]['content'].get('parts', []):
                d = p_.get('inlineData') or p_.get('inline_data')
                if d and d.get('data'):
                    import base64
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    open(path, 'wb').write(base64.b64decode(d['data'])); print('  img', m); return True
    except Exception as e:
        print('  img err', str(e)[:100])
    return False


def commons_photo(q, path):
    """위키미디어 공용(자유 라이선스) 사진 1장 — 출처·라이선스 표시 정보도 같이 (AI 그림이 안 될 때)"""
    try:
        u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({
            'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': q + ' filetype:bitmap', 'gsrnamespace': 6, 'gsrlimit': 12,
            'prop': 'imageinfo', 'iiprop': 'url|extmetadata|size', 'iiurlwidth': 1280})
        r = json.loads(get(u))
        pages = sorted((r.get('query') or {}).get('pages', {}).values(), key=lambda p: p.get('index', 99))
        for p in pages:
            ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata', {})
            lic = re.sub('<.*?>', '', (md.get('LicenseShortName') or {}).get('value', ''))
            if not re.search(r'CC0|CC BY|Public domain|PD', lic, re.I) or re.search(r'NC|ND', lic): continue
            if ii.get('width', 0) < 800 or ii.get('width', 1) < ii.get('height', 0): continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path.replace('.png', '.jpg'), 'wb').write(get(ii.get('thumburl') or ii['url'], 40))
            art = re.sub('<.*?>', '', (md.get('Artist') or {}).get('value', '')).strip()[:60]
            return dict(credit='%s · %s · 위키미디어 공용' % (art or '작자 미상', lic), page=ii.get('descriptionurl', ''))
    except Exception as e:
        print('  commons fail', str(e)[:80])
    return None


def nums(t):
    return set(re.findall(r'\d[\d.]*', re.sub(r'(?<=\d),(?=\d{3})', '', t)))


def check(art, src):
    tb = art.get('table') or {}
    allt = ' '.join([art.get('title', ''), art.get('subtitle', ''), art.get('summary', ''), art.get('lead', '')] + [b.get('h', '') + ' ' + b.get('p', '') for b in art.get('body', [])] + art.get('points', []) + art.get('steps', []) +
                    [' '.join(map(str, r)) for r in (tb.get('rows') or [])] +
                    [f.get('q', '') + ' ' + f.get('a', '') for f in art.get('faq', [])])
    s = re.sub(r'(?<=\d),(?=\d{3})', '', src)
    bad = [n for n in nums(allt) if n not in s and n.rstrip('.') not in s and n not in ('1', '2', '3', '4', '5') and n not in TODAY.replace('-', ' ')]
    return bad


def one(cat):
    name, qs, links = CATS[cat]
    fn = os.path.join(OUT, cat, TODAY + '.json')
    if os.path.exists(fn) and not os.environ.get('FORCE'): print(cat, '이미 있음'); return
    items = []
    for q in qs:
        try: items += rss(q)
        except Exception as e: print('  rss fail', q, str(e)[:80])
        time.sleep(1)
    # 지난 글과 같은 사건은 건너뜀
    prev = []
    d = os.path.join(OUT, cat)
    if os.path.isdir(d):
        for f in [x for x in sorted(os.listdir(d)) if x != TODAY + '.json'][-7:]:
            try: prev.append(json.load(open(os.path.join(d, f), encoding='utf-8'))['title'])
            except Exception: pass
    groups = []
    for it in items:
        if any(same(it['t'], p) for p in prev): continue
        if not re.search(REL[cat], it['t'], re.I) or re.search(BAN, it['t']): continue
        for g in groups:
            if same(it['t'], g[0]['t']): g.append(it); break
        else: groups.append([it])
    groups.sort(key=lambda g: -len(g))
    for g in groups[:4]:
        texts, used = [], []
        seenu = set()
        for it in g[:6]:
            if it['u'] in seenu: continue
            seenu.add(it['u'])
            b = body(it['u'])
            if len(b) > 500:
                texts.append(b); used.append(it)
            if len(texts) >= 4: break
        if not texts: continue
        src = '\n\n---\n\n'.join(texts)
        art = ask(PROMPT.format(cat=name, src=src))
        if not art or not art.get('lead') or not art.get('body'): continue
        bad = check(art, src)
        if bad:
            print('  숫자 확인 실패', bad[:5], '→ 다른 사건'); continue
        art.update(cat=cat, catname=name, date=TODAY, links=links, sources=[dict(t=u['t'], u=u['u'], s=u['s']) for u in {x['u']: x for x in used}.values()], model=MODELS[0])
        os.makedirs(d, exist_ok=True)
        ip = os.path.join(OUT, '..', '..', 'assets', 'daily', cat, TODAY + '.png')
        if make_image(art['title'], ip):
            art['img'] = '/assets/daily/%s/%s.png' % (cat, TODAY); art['img_by'] = 'ai'
        else:
            ph = commons_photo(art.get('img_query') or 'news', ip)
            if ph:
                art['img'] = '/assets/daily/%s/%s.jpg' % (cat, TODAY); art['img_by'] = 'commons'; art.update(img_credit=ph['credit'], img_page=ph['page'])
        json.dump(art, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('MADE', cat, art['title']); return
    print(cat, '오늘은 쉼 (쓸 만한 사건 없음)')


if __name__ == '__main__':
    MODELS[:] = pick_model(); print('models', MODELS[:3])
    for c in (sys.argv[1:] or list(CATS)):
        try: one(c)
        except Exception as e: print(c, '실패', str(e)[:150])
        time.sleep(5)
