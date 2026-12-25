#!/usr/bin/env python3
"""공고·뉴스 모으기 (하루 1번, .github/workflows/gx-feed.yml) — 2026-12-20
Google 뉴스 검색 RSS에서 제목·날짜·원문 링크만 받아 overlay/data/feed/notice.json · news.json 에 쓴다.
요청이 실패하면 기존 파일을 그대로 둔다. 본문은 저장하지 않는다.
실행: python3 build/feed/collect.py [출력 폴더]   ·  시험: python3 build/feed/collect.py --test"""
import datetime, email.utils, html, json, os, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, '..', '..', 'overlay', 'data', 'feed')
KST = datetime.timezone(datetime.timedelta(hours=9))
KEEP_DAYS, MAX_ITEMS = 21, 60


def gnews_url(q):
    return 'https://news.google.com/rss/search?' + urllib.parse.urlencode({'q': q + ' when:7d', 'hl': 'ko', 'gl': 'KR', 'ceid': 'KR:ko'})


def fetch(url, timeout=20):
    rq = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; honglife-feed/1.0)'})
    with urllib.request.urlopen(rq, timeout=timeout) as r:
        return r.read()


def head_of(t):
    if '합격' in t:
        return '합격자'
    if '장소' in t:
        return '장소'
    if re.search(r'변경|연기|정정|취소', t):
        return '변경'
    if re.search(r'일정|원서|접수', t):
        return '일정'
    return '공고'


def group_of(t):
    if re.search(r'수능|대입|수시|정시|모의평가|학력평가|검정고시|대학수학', t):
        return '대입'
    if re.search(r'자격|큐넷|한능검|한국사능력|공인중개사|기사 시험|기능사|세무사|노무사|감정평가', t):
        return '자격증'
    if re.search(r'공무원|9급|7급|5급|경찰|소방|군무원|순경|인사혁신처|지방직|국가직|교정직|해경|해양경찰', t):
        return '공무원'
    return ''


def parse_rss(data):
    """RSS(XML 바이트) → [{t,u,d,s}] — 제목 끝 ' - 언론사'는 s로 뗀다"""
    out = []
    root = ET.fromstring(data)
    for it in root.iter('item'):
        t = html.unescape((it.findtext('title') or '').strip())
        u = (it.findtext('link') or '').strip()
        if not t or not re.match(r'https?://', u):
            continue
        src = (it.findtext('source') or '').strip()
        if src and t.endswith(' - ' + src):
            t = t[:-len(' - ' + src)].strip()
        elif ' - ' in t and not src:
            t, src = t.rsplit(' - ', 1)
        d = ''
        pd = it.findtext('pubDate')
        if pd:
            try:
                d = email.utils.parsedate_to_datetime(pd).astimezone(KST).date().isoformat()
            except Exception:
                d = ''
        out.append(dict(t=re.sub(r'\s+', ' ', t)[:140], u=u[:600], d=d, s=src[:40]))
    return out


def norm(t):
    return re.sub(r'[^0-9A-Za-z가-힣]', '', t)[:40]


def toks(t):
    return set(re.findall(r'[가-힣A-Za-z]{2,}|\d{3,}', re.sub(r',(?=\d{3})', '', t)))


def same_topic(a, b):
    """뉴스 탭: 같은 사건을 여러 언론사가 쓴 기사는 하나만 (2026-12-26) — 큰 숫자(8901 등)가 같거나 단어가 많이 겹치면 같은 기사"""
    ta, tb = toks(a), toks(b)
    if any(len(w) >= 4 and w.isdigit() for w in ta & tb):
        return True
    return len(ta & tb) / max(1, len(ta | tb)) >= 0.4


def merge(old, new, kind, today):
    seen, out = set(), []
    for x in new + old:          # 새것 먼저
        k = norm(x['t'])
        if not k or k in seen:
            continue
        if kind == 'news' and any(same_topic(x['t'], y['t']) for y in out):
            continue
        seen.add(k)
        x = dict(x)
        if kind == 'notice':
            x['h'] = x.get('h') or head_of(x['t'])
        x['g'] = x.get('g') or group_of(x['t'])
        out.append(x)
    lim = (datetime.date.fromisoformat(today) - datetime.timedelta(days=KEEP_DAYS)).isoformat()
    out = [x for x in out if not x.get('d') or x['d'] >= lim]
    if kind == 'notice':        # 공고 탭에는 시험·공고 관련 제목만
        out = [x for x in out if re.search(r'공고|접수|합격|시험|일정|발표|선발|채용', x['t'])]
    out.sort(key=lambda x: x.get('d') or '', reverse=True)
    return out[:MAX_ITEMS]


def collect(kind, queries, outdir, today, getter=fetch):
    p = os.path.join(outdir, kind + '.json')
    try:
        old = json.load(open(p, encoding='utf-8')).get('items', [])
    except Exception:
        old = []
    new, ok = [], 0
    for q in queries:
        try:
            new += parse_rss(getter(gnews_url(q)))
            ok += 1
        except Exception as e:
            print('  실패:', kind, q, type(e).__name__, file=sys.stderr)
    if not ok:
        print('%s: 모두 실패 — 기존 파일 유지 (%d개)' % (kind, len(old)))
        return False
    items = merge(old, new, kind, today)
    if not items and old:
        print('%s: 새 항목 0 — 기존 파일 유지' % kind)
        return False
    os.makedirs(outdir, exist_ok=True)
    json.dump(dict(updated=today, src='Google 뉴스 검색 RSS — 제목·날짜·원문 링크만', items=items), open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('%s: %d개 (요청 성공 %d/%d)' % (kind, len(items), ok, len(queries)))
    return True


def main(outdir):
    S = json.load(open(os.path.join(H, 'sources.json'), encoding='utf-8'))
    today = datetime.datetime.now(KST).date().isoformat()
    for kind in ('notice', 'news'):
        collect(kind, S[kind], outdir, today)


def _test():
    import tempfile, shutil
    rss = '''<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>t</title>
<item><title>2027년도 국가공무원 9급 공채 원서접수 1월 25일부터 - 가나일보</title><link>https://news.google.com/rss/articles/AAA</link><pubDate>Fri, 18 Dec 2026 01:00:00 GMT</pubDate><source url="https://a.kr">가나일보</source></item>
<item><title>지방직 9급 필기 합격자 발표 &amp; 면접 안내 - 다라뉴스</title><link>https://news.google.com/rss/articles/BBB</link><pubDate>Thu, 17 Dec 2026 23:30:00 GMT</pubDate></item>
<item><title>수능 성적 통지 이후 정시 전략</title><link>javascript:alert(1)</link><pubDate>Thu, 17 Dec 2026 10:00:00 GMT</pubDate></item>
<item><title>공인중개사 시험 장소 변경 공고 - 마바</title><link>https://news.google.com/rss/articles/CCC</link><pubDate>Wed, 16 Dec 2026 10:00:00 GMT</pubDate><source url="https://m.kr">마바</source></item>
</channel></rss>'''.encode()
    it = parse_rss(rss)
    assert len(it) == 3, it                                   # javascript: 링크는 버림
    assert it[0]['t'] == '2027년도 국가공무원 9급 공채 원서접수 1월 25일부터' and it[0]['s'] == '가나일보' and it[0]['d'] == '2026-12-18'
    assert it[1]['t'].startswith('지방직 9급 필기 합격자 발표 & 면접') and it[1]['s'] == '다라뉴스' and it[1]['d'] == '2026-12-18'   # 23:30 UTC → 한국 날짜
    m = merge([], it, 'notice', '2026-12-20')
    assert [x['h'] for x in m] == ['일정', '합격자', '장소'], m
    assert [x['g'] for x in m] == ['공무원', '공무원', '자격증'], m
    d = tempfile.mkdtemp()
    try:
        ok = collect('notice', ['a', 'b'], d, '2026-12-20', getter=lambda u: rss)
        assert ok and len(json.load(open(os.path.join(d, 'notice.json')))['items']) == 3
        def bad(u):
            raise OSError('net down')
        before = open(os.path.join(d, 'notice.json')).read()
        assert collect('notice', ['a'], d, '2026-12-21', getter=bad) is False
        assert open(os.path.join(d, 'notice.json')).read() == before      # 실패하면 기존 파일 유지
        assert collect('news', ['a'], d, '2026-12-20', getter=bad) is False and not os.path.exists(os.path.join(d, 'news.json'))
        ok = collect('notice', ['a'], d, '2027-01-30', getter=lambda u: b'<rss><channel></channel></rss>')
        assert ok is False                                                    # 오래된 것만 남아 0개 → 유지
        assert 'when%3A7d' in gnews_url('공무원 시험') and 'ceid=KR%3Ako' in gnews_url('x')
        g = merge([{'t': '옛 공고 접수', 'u': 'https://x', 'd': '2026-12-10', 'h': '일정'}], it, 'notice', '2026-12-20')
        assert len(g) == 4 and g[-1]['t'] == '옛 공고 접수'
    finally:
        shutil.rmtree(d)
    print('collect.py 테스트 통과')


if __name__ == '__main__':
    if '--test' in sys.argv:
        _test()
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(OUT))
