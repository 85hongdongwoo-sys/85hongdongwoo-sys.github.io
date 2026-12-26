#!/usr/bin/env python3
"""법원경매 1회 유찰 물건 (서울·경기·인천, 아파트·오피스텔) → <site>/data/pub/auction/list.json

GitHub Actions 배포 때 실행:  python3 build/pubdata/auction.py _site
- 법원경매정보(courtauction.go.kr)에는 공식 OPEN API가 없어 사이트 화면이 쓰는 내부 JSON 요청을 그대로 부른다.
  · 물건 조건검색  POST /pgj/pgjsearch/searchControllerMain.on   (화면 PGJ151F00 물건상세검색)
  · 사건 단건 조회 POST /pgj/pgj15A/selectAuctnCsSrchRslt.on      (기일내역·배당요구종기·청구금액)
- 공개 목록만, 하루 1번, 요청 사이 2.5~3.5초. 차단 신호(data.ipcheck=false·'차단')가 오면 바로 멈추고 재시도하지 않는다.
- 실패하면 라이브 사본(https://honglife.co.kr/data/pub/auction/list.json) 유지, 그것도 없으면 빈 목록.
- 표준 라이브러리만 사용 (urllib, http.cookiejar).
환경변수: AUC_FORCE=1 (오늘 이미 받았어도 다시), AUC_MAX_DETAIL (사건 조회 최대 건수, 기본 120),
          AUC_SAMPLE=파일.json (네트워크 없이 저장된 응답으로 파서 시험)"""
import json, os, re, sys, time, random, urllib.request, urllib.parse, http.cookiejar
from datetime import datetime, timedelta, timezone

SITE = sys.argv[1] if len(sys.argv) > 1 else '_site'
OUT = os.path.join(SITE, 'data', 'pub', 'auction')
LIVE = 'https://honglife.co.kr/data/pub/auction/list.json'
BASE = 'https://www.courtauction.go.kr'
KST = timezone(timedelta(hours=9)); NOW = datetime.now(KST)
FORCE = os.environ.get('AUC_FORCE', '')
MAX_DETAIL = int(os.environ.get('AUC_MAX_DETAIL', '120') or 120)
TIME_BUDGET = 20 * 60   # 초 — 이 시간을 넘기면 상세 조회를 멈추고 받은 것만 쓴다
SIDO = {'11': '서울', '28': '인천', '41': '경기'}
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
REF = {'search': '/pgj/index.on?w2xPath=/pgj/ui/pgj100/PGJ151F00.xml&pgjId=151F00',
       'case': '/pgj/index.on?w2xPath=/pgj/ui/pgj100/PGJ159M00.xml&pgjId=159M00'}
LOG = []
T0 = time.time()


def log(*a):
    m = ' '.join(str(x) for x in a); print('[auction]', m, flush=True); LOG.append(m)


class Blocked(Exception):
    pass


class Client:
    """세션 쿠키(JSESSIONID·WMONID) 유지 + 느린 호출 간격 + 호출 수 상한"""
    def __init__(self, max_calls=200):
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.last = 0.0; self.calls = 0; self.max_calls = max_calls; self.warm = set()

    def _wait(self):
        gap = 2.5 + random.random()          # 2.5~3.5초 (요청 사이 2초 이상)
        d = self.last + gap - time.time()
        if d > 0: time.sleep(d)
        self.last = time.time()

    def warmup(self, kind):
        if kind in self.warm: return
        self._wait()
        req = urllib.request.Request(BASE + REF[kind], headers={'User-Agent': UA, 'Accept': 'text/html', 'Accept-Language': 'ko-KR,ko;q=0.9'})
        with self.op.open(req, timeout=30) as r: r.read()
        self.warm.add(kind)

    def post(self, path, body, kind):
        if self.calls >= self.max_calls: raise Blocked('budget')
        self.warmup(kind); self._wait(); self.calls += 1
        h = {'User-Agent': UA, 'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Language': 'ko-KR,ko;q=0.9',
             'Content-Type': 'application/json; charset=UTF-8', 'Origin': BASE, 'Referer': BASE + REF[kind], 'X-Requested-With': 'XMLHttpRequest'}
        if kind == 'search':
            h['submissionid'] = 'mf_wfm_mainFrame_sbm_selectGdsDtlSrch'; h['sc-userid'] = 'SYSTEM'
        req = urllib.request.Request(BASE + path, data=json.dumps(body, ensure_ascii=False).encode('utf-8'), headers=h, method='POST')
        try:
            with self.op.open(req, timeout=40) as r:
                txt = r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code in (403, 429): raise Blocked('HTTP %s' % e.code)
            raise
        if '차단' in txt[:2000]: raise Blocked('차단 문구')
        j = json.loads(txt)
        d = j.get('data') if isinstance(j, dict) else None
        if isinstance(d, dict) and d.get('ipcheck') is False: raise Blocked('ipcheck=false')
        if isinstance(j, dict) and isinstance(j.get('errors'), dict) and j['errors'].get('errorMessage'):
            raise RuntimeError('upstream: ' + str(j['errors']['errorMessage'])[:200])
        return j


def search_body(sido, page, size=50, d_from='', d_to=''):
    """물건상세검색 화면(PGJ151F01)이 보내는 본문과 같은 모양. 지역=지번주소 시도, 용도=건물, 유찰 1~1회, 기일입찰+기간입찰"""
    return {
        'dma_pageInfo': {'pageNo': page, 'pageSize': size, 'bfPageNo': '', 'startRowNo': '', 'totalCnt': '', 'totalYn': 'Y', 'groupTotalCount': ''},
        'dma_srchGdsDtlSrchInfo': {
            'rletDspslSpcCondCd': '', 'bidDvsCd': '', 'mvprpRletDvsCd': '00031R', 'cortAuctnSrchCondCd': '0004601',
            'rprsAdongSdCd': sido, 'rprsAdongSggCd': '', 'rprsAdongEmdCd': '', 'rdnmSdCd': '', 'rdnmSggCd': '', 'rdnmNo': '',
            'mvprpDspslPlcAdongSdCd': '', 'mvprpDspslPlcAdongSggCd': '', 'mvprpDspslPlcAdongEmdCd': '',
            'rdDspslPlcAdongSdCd': '', 'rdDspslPlcAdongSggCd': '', 'rdDspslPlcAdongEmdCd': '',
            'cortOfcCd': '', 'jdbnCd': '', 'execrOfcDvsCd': '',
            'lclDspslGdsLstUsgCd': '20000', 'mclDspslGdsLstUsgCd': '', 'sclDspslGdsLstUsgCd': '',
            'cortAuctnMbrsId': '', 'aeeEvlAmtMin': '', 'aeeEvlAmtMax': '', 'lwsDspslPrcRateMin': '', 'lwsDspslPrcRateMax': '',
            'flbdNcntMin': 1, 'flbdNcntMax': 1, 'objctArDtsMin': '', 'objctArDtsMax': '',
            'mvprpArtclKndCd': '', 'mvprpArtclNm': '', 'mvprpAtchmPlcTypCd': '', 'notifyLoc': 'off', 'lafjOrderBy': '',
            'pgmId': 'PGJ151F01', 'csNo': '', 'cortStDvs': '2', 'statNum': 1,
            'bidBgngYmd': d_from, 'bidEndYmd': d_to, 'dspslDxdyYmd': '', 'fstDspslHm': '', 'scndDspslHm': '', 'thrdDspslHm': '', 'fothDspslHm': '',
            'dspslPlcNm': '', 'lwsDspslPrcMin': '', 'lwsDspslPrcMax': '', 'grbxTypCd': '', 'gdsVendNm': '', 'fuelKndCd': '',
            'carMdyrMax': '', 'carMdyrMin': '', 'carMdlNm': '', 'sideDvsCd': ''}}


# ── 파싱 ──
def strip(v):
    if v is None: return ''
    s = re.sub(r'<br\s*/?>', ' ', str(v), flags=re.I)
    s = re.sub(r'<[^>]+>', ' ', s).replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    return re.sub(r'\s+', ' ', s).strip()


def amt(v):
    m = re.search(r'\d{1,3}(?:,\d{3})+|\d+', strip(v))
    return int(m.group(0).replace(',', '')) if m else 0


def num(v):
    try: return float(strip(v).replace(',', ''))
    except Exception: return None


def ymd(v):
    s = re.sub(r'\D', '', strip(v))
    return '%s-%s-%s' % (s[:4], s[4:6], s[6:8]) if len(s) >= 8 else ''


FLAG_WORDS = ['유치권', '법정지상권', '별도등기', '대지권미등기', '대지권 미등기', '선순위', '재매각', '예고등기', '가처분', '가등기',
              '전세권', '지분', '위반건축물', '특별매각조건', '대항력', '임차권', '분묘기지권', '우선매수']


def usage_type(row):
    """아파트 'apt' / 오피스텔 'ofc' / 그 밖 None — 용도 이름 칸과 건물 내역 글자로 판단"""
    names = ' '.join(strip(row.get(k)) for k in ('dspslUsgNm', 'usgNm', 'mulUsgNm', 'sclsUtilNm', 'mclsUtilNm', 'printUsgNm', 'gdsUsgNm'))
    desc = ' '.join(strip(row.get(k)) for k in ('buldNm', 'buldList', 'pjbBuldList', 'printSt', 'realSt', 'mulBigo'))
    if '오피스텔' in desc or ('오피스텔' in names and '상가' not in names):
        return 'ofc'
    if '아파트' in names or re.search(r'아파트', desc):
        return 'apt'
    return None


def danji_name(row):
    b = strip(row.get('buldNm'))
    if b: return b
    s = strip(row.get('printSt')) or strip(row.get('realSt'))
    m = re.search(r'\(([^()]*)\)\s*$', s) or re.search(r'\(([^()]*)\)', s)
    if m:
        parts = [p.strip() for p in m.group(1).split(',')]
        if len(parts) > 1: return parts[-1]
    return ''


def parse_area(row):
    a = num(row.get('maxArea')) or num(row.get('minArea'))
    if a: return round(a, 2)
    txt = strip(row.get('areaList')) + ' ' + strip(row.get('pjbBuldList')) + ' ' + strip(row.get('buldList'))
    m = re.findall(r'(\d+(?:\.\d+)?)\s*㎡', txt)
    return round(float(m[0]), 2) if m else None


def parse_row(row):
    t = usage_type(row)
    if not t: return None
    appr = amt(row.get('gamevalAmt')); minp = amt(row.get('minmaePrice'))
    if not appr or not minp: return None
    sido_cd = strip(row.get('srchHjguSidoCd') or row.get('daepyoSidoCd'))[:2]
    sgg = strip(row.get('srchHjguSiguCd') or row.get('daepyoSiguCd'))[:5]
    addr = ' '.join(x for x in (strip(row.get(k)) for k in ('hjguSido', 'hjguSigu', 'hjguDong', 'hjguRd', 'daepyoLotno')) if x)
    full = strip(row.get('printSt')) or strip(row.get('realSt')) or addr
    remarks = strip(row.get('mulBigo'))
    lat = num(row.get('wgs84Ycordi')); lng = num(row.get('wgs84Xcordi'))
    if lat and lng and not (33 < lat < 39 and 124 < lng < 132): lat = lng = None
    case = strip(row.get('srnSaNo') or row.get('printCsNo')) or strip(row.get('saNo'))
    item = strip(row.get('maemulSer') or row.get('mokmulSer')) or '1'
    court = strip(row.get('jiwonNm')); cc = strip(row.get('boCd'))
    flags = sorted({w.replace(' ', '') for w in FLAG_WORDS if w in remarks})
    return {
        'id': '%s|%s|%s' % (cc, case, item), 'type': t, 'court': court, 'courtCode': cc, 'caseNo': case, 'saNo': strip(row.get('saNo')), 'itemNo': item,
        'sido': SIDO.get(sido_cd, strip(row.get('hjguSido'))[:2]), 'sidoCode': sido_cd, 'sgg': sgg,
        'sigungu': strip(row.get('hjguSigu')), 'dong': strip(row.get('hjguDong')), 'addr': full, 'danji': danji_name(row),
        'area': parse_area(row), 'appraisal': appr, 'minPrice': minp, 'rate': round(minp * 100.0 / appr, 1),
        'flbd': amt(row.get('yuchalCnt')), 'saleDate': ymd(row.get('maeGiil')), 'salePlace': strip(row.get('maePlace')),
        'dept': strip(row.get('jpDeptNm')), 'deptTel': strip(row.get('jpDeptTelNo') or row.get('jdbnTelno')),
        'bidType': strip(row.get('ipchalGbncd')), 'status': strip(row.get('mulStatcd')),
        'remarks': remarks[:400], 'flags': flags, 'lat': lat, 'lng': lng}


def parse_search(j):
    d = (j or {}).get('data') or {}
    rows = d.get('dlt_srchResult') or []
    total = amt((d.get('dma_pageInfo') or {}).get('totalCnt')) or len(rows)
    return rows, total


def parse_case(j):
    """사건 단건 조회 → 기일내역·배당요구종기·청구금액·사건접수·개시결정·관련사건"""
    d = (j or {}).get('data') or {}
    b = d.get('dma_csBasInf')
    if not b: return None
    out = {'caseName': strip(b.get('csNm')), 'rcpt': ymd(b.get('csRcptYmd')), 'start': ymd(b.get('csCmdcYmd')),
           'claim': amt(b.get('clmAmt')), 'hist': []}
    for r in d.get('dlt_rletCsGdsDtsDxdyInf') or []:
        out['hist'].append([strip(r.get('dspslGdsSeq')), ymd(r.get('dspslDxdyYmd')), amt(r.get('lwsDspslPrc')),
                            strip(r.get('rsltCd') or r.get('dxdyRsltNm') or r.get('auctnDxdyRsltNm'))])
    dl = d.get('dlt_dstrtDemnLstprdDts') or []
    if dl: out['claimDeadline'] = ymd(dl[0].get('dstrtDemnLstprdYmd'))
    rel = d.get('dlt_rletReltCsLst') or []
    if rel: out['related'] = [strip(r.get('userReltCsNo') or r.get('reltCsNo')) for r in rel][:5]
    hs = [h for h in out['hist'] if h[1]]
    # 재매각: 기일결과에 '매각' 뒤 다시 기일이 잡혔거나 '재매각' 문구
    txt = ' '.join(h[3] for h in hs)
    out['resale'] = ('재매각' in txt) or bool(re.search(r'매각.*(대금미납|미납)', txt))
    return out


# ── 저장·라이브 유지 ──
def write(obj):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'list.json'), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))


def live():
    try:
        req = urllib.request.Request(LIVE, headers={'User-Agent': 'HongLifeTools/1.0 (+https://honglife.co.kr)'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as e:
        log('no live copy', repr(e)[:120]); return None


def keep(lv, why):
    if lv and isinstance(lv.get('items'), list):
        write(lv); log('kept live', lv.get('updated'), len(lv['items']), why)
    else:
        write({'updated': '', 'source': '법원경매정보', 'items': [], 'note': why}); log('empty', why)


def collect(cl):
    items = {}
    d_from = NOW.strftime('%Y%m%d'); d_to = (NOW + timedelta(days=14)).strftime('%Y%m%d')
    for sd in SIDO:
        page = 1
        while page <= 20:
            rows, total = parse_search(cl.post('/pgj/pgjsearch/searchControllerMain.on', search_body(sd, page, 50, d_from, d_to), 'search'))
            for r in rows:
                it = parse_row(r)
                if it and it['flbd'] == 1 and it['id'] not in items: items[it['id']] = it
            log(SIDO[sd], 'page', page, 'rows', len(rows), 'total', total, 'kept', len(items))
            if not rows or page * 50 >= total: break
            page += 1
    return list(items.values())


def main():
    lv = live()
    sample = os.environ.get('AUC_SAMPLE')
    if not sample and not FORCE and lv and str(lv.get('updated', ''))[:10] == NOW.strftime('%Y-%m-%d'):
        return keep(lv, 'already today')          # 하루 1번만 수집
    old = {x['id']: x for x in (lv or {}).get('items', []) if isinstance(x, dict) and 'id' in x}
    if sample:   # 저장된 응답으로 시험: {"search":[응답...], "case":{"법원|사건":응답}}
        s = json.load(open(sample, encoding='utf-8'))
        items = []
        for j in s.get('search', []):
            for r in parse_search(j)[0]:
                it = parse_row(r)
                if it and it['flbd'] == 1: items.append(it)
        for it in items:
            c = s.get('case', {}).get(it['courtCode'] + '|' + it['caseNo'])
            if c:
                cd = parse_case(c)
                if cd: it.update(cd)
        return finish(items, 'sample')
    cl = Client(max_calls=40 + MAX_DETAIL)
    try:
        items = collect(cl)
    except Blocked as e:
        log('BLOCKED at list', e); return keep(lv, 'blocked')
    except Exception as e:
        log('list FAILED', repr(e)[:300]); return keep(lv, 'list failed')
    if not items:
        return keep(lv, 'no items')
    # 사건 상세 (기일내역 등) — 매각기일 가까운 것부터, 어제 받은 것은 재사용
    items.sort(key=lambda x: x['saleDate'] or '9999')
    n = 0
    for it in items:
        o = old.get(it['id'])
        if o and o.get('hist') is not None:
            for k in ('caseName', 'rcpt', 'start', 'claim', 'hist', 'claimDeadline', 'related', 'resale'):
                if k in o: it[k] = o[k]
            continue
        if n >= MAX_DETAIL or time.time() - T0 > TIME_BUDGET: continue
        try:
            j = cl.post('/pgj/pgj15A/selectAuctnCsSrchRslt.on', {'dma_srchCsDtlInf': {'cortOfcCd': it['courtCode'], 'csNo': it['caseNo']}}, 'case')
            cd = parse_case(j); n += 1
            if cd: it.update(cd)
        except Blocked as e:
            log('BLOCKED at case', e, 'stop details'); break
        except Exception as e:
            log('case err', it['caseNo'], repr(e)[:120])
    log('details', n)
    finish(items, 'ok')


def finish(items, how):
    items.sort(key=lambda x: (x['saleDate'] or '9999', x['sido'], x['addr']))
    write({'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'source': '법원경매정보(courtauction.go.kr) 물건상세검색 공개 목록',
           'filter': '서울·경기·인천 · 아파트·오피스텔 · 유찰 1회 · 매각기일 오늘~14일', 'count': len(items), 'items': items,
           'log': LOG[-30:]})
    log(how, 'wrote', len(items))


if __name__ == '__main__':
    try:
        main()
    except Exception as e:   # 어떤 경우에도 배포를 막지 않는다
        log('FAILED', repr(e)[:300])
        try: keep(live(), 'exception')
        except Exception: pass
