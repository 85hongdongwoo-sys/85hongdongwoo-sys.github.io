#!/usr/bin/env python3
"""공공데이터 수집 → <site>/data/pub/... (GitHub Actions 배포 때 실행)
키는 환경변수(GitHub Secrets): DATA_GO_KR_KEY, OPINET_KEY, EX_KEY. 키가 없거나 실패하면 지금 사이트에 올라가 있는 파일을 그대로 다시 쓴다."""
import json, os, sys, time, re, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

OUT = os.path.join(sys.argv[1] if len(sys.argv) > 1 else '_site', 'data', 'pub')
LIVE = 'https://honglife.co.kr/data/pub/'
KST = timezone(timedelta(hours=9)); NOW = datetime.now(KST)
DK = os.environ.get('DATA_GO_KR_KEY', '').strip(); OK = os.environ.get('OPINET_KEY', '').strip(); EK = os.environ.get('EX_KEY', '').strip()
FORCE = os.environ.get('PUB_FORCE', '')
EV_ONLY = os.environ.get('EV_ONLY', '')  # 낮 시간 30분 예약 실행: 전기차 충전소만 새로 받고 나머지는 배포된 파일 유지
SIDO = ['서울', '부산', '대구', '인천', '광주', '대전', '울산', '세종', '경기', '강원', '충북', '충남', '전북', '전남', '경북', '경남', '제주']
FULL = {'서울': '서울특별시', '부산': '부산광역시', '대구': '대구광역시', '인천': '인천광역시', '광주': '광주광역시', '대전': '대전광역시', '울산': '울산광역시',
        '세종': '세종특별자치시', '경기': '경기도', '강원': '강원특별자치도', '충북': '충청북도', '충남': '충청남도', '전북': '전북특별자치도', '전남': '전라남도',
        '경북': '경상북도', '경남': '경상남도', '제주': '제주특별자치도'}
ALIAS = {'서울특별시': '서울', '서울시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천', '광주광역시': '광주', '대전광역시': '대전', '울산광역시': '울산',
         '세종특별자치시': '세종', '세종시': '세종', '경기도': '경기', '강원도': '강원', '강원특별자치도': '강원', '충청북도': '충북', '충청남도': '충남', '전라북도': '전북',
         '전북특별자치도': '전북', '전라남도': '전남', '경상북도': '경북', '경상남도': '경남', '제주특별자치도': '제주', '제주도': '제주'}
LOG = []

def log(*a):
    m = ' '.join(str(x) for x in a); print(m, flush=True); LOG.append(m)

def sido_of(addr):
    t = (addr or '').strip().split(' ')[0] if addr else ''
    if t in ALIAS: return ALIAS[t]
    for k in SIDO:
        if t.startswith(k): return k
    return None

def get(url, params=None, tries=3, timeout=40):
    if params: url = url + ('&' if '?' in url else '?') + urllib.parse.urlencode(params, safe=':')
    last = None
    for i in range(tries):
        try:
            ua = 'HongLifeTools/1.0 (+https://honglife.co.kr)'
            if 'data.ex.co.kr' in url:  # 도로공사 방화벽이 프로그램 이름(User-Agent)을 막아 브라우저 이름으로 요청
                ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
            req = urllib.request.Request(url, headers={'User-Agent': ua, 'Accept': 'application/json,text/html'})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:
            last = e; time.sleep(2 + i * 3)
    raise last

def items(text):
    """data.go.kr 응답(JSON 또는 XML)에서 item 목록과 totalCount"""
    t = text.lstrip()
    if t.startswith('{'):
        j = json.loads(t)
        body = j.get('response', {}).get('body') or j.get('body') or j
        if 'response' in j and 'header' in j['response']:
            h = j['response']['header']; code = str(h.get('resultCode', '00'))
            if code not in ('00', '0', '000', '0000', 'INFO-000'): raise RuntimeError(f"API {code} {h.get('resultMsg')}")
        it = body.get('items', [])
        if isinstance(it, dict): it = it.get('item', [])
        if isinstance(it, dict): it = [it]
        return it or [], int(body.get('totalCount') or len(it or []))
    root = ET.fromstring(t)
    code = root.findtext('.//resultCode') or root.findtext('.//returnReasonCode')
    if code and code not in ('00', '0', '000', '0000'): raise RuntimeError(f"API {code} {root.findtext('.//resultMsg') or root.findtext('.//returnAuthMsg')}")
    out = [{c.tag: (c.text or '').strip() for c in it} for it in root.iter('item')]
    tc = root.findtext('.//totalCount')
    return out, int(tc) if tc and tc.isdigit() else len(out)

def paged(url, base, rows=1000, maxpage=200, key='serviceKey'):
    allit = []; page = 1
    while page <= maxpage:
        p = dict(base); p.update({key: DK, 'pageNo': page, 'numOfRows': rows})
        it, total = items(get(url, p))
        allit += it
        if not it or len(allit) >= total: break
        page += 1; time.sleep(0.3)
    return allit

def f(x):
    try: return round(float(x), 6)
    except Exception: return None

def write(name, obj):
    p = os.path.join(OUT, name); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as fp: json.dump(obj, fp, ensure_ascii=False, separators=(',', ':'))

def write_split(tool, rows, cols, extra=None):
    """rows: (sido, row) 목록 → data/pub/<tool>/<sido>.json + meta"""
    by = {s: [] for s in SIDO}
    for s, r in rows:
        if s in by: by[s].append(r)
    for s, rs in by.items(): write(f'{tool}/{s}.json', rs)
    meta = {'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'cols': cols, 'count': {s: len(v) for s, v in by.items()}}
    if extra: meta.update(extra)
    write(f'{tool}/meta.json', meta); log(tool, 'ok', sum(meta['count'].values()))

def keep_live(tool, split=True):
    """수집 안 하는 시간·실패 때: 지금 배포된 파일을 그대로 다시 올린다"""
    try:
        meta = json.loads(get(LIVE + f'{tool}/meta.json' if split else LIVE + tool, tries=2))
    except Exception:
        log(tool, 'no live copy'); return False
    if not split:
        write(tool, meta); log(tool, 'kept'); return True
    write(f'{tool}/meta.json', meta)
    for s in SIDO:
        try: write(f'{tool}/{s}.json', json.loads(get(LIVE + f'{tool}/' + urllib.parse.quote(s) + '.json', tries=2)))
        except Exception: write(f'{tool}/{s}.json', [])
    log(tool, 'kept', meta.get('updated')); return True

def ev_due():
    """전기차 충전소: 오전 8시~오후 6시는 30분마다, 그 밖에는 3시간마다.
    GitHub 예약 실행이 늦거나 빠져도 다음 실행에서 따라잡도록 '마지막 갱신 후 지난 시간'으로 정한다."""
    if FORCE: return True
    try:
        up = json.loads(get(LIVE + 'ev/meta.json', tries=2)).get('updated', '')
        age = (NOW - datetime.strptime(up, '%Y-%m-%d %H:%M').replace(tzinfo=KST)).total_seconds() / 60
    except Exception:
        return True
    return age >= (20 if 8 <= NOW.hour < 18 else 170)

def due(every_h, at=4):
    if FORCE: return True
    if every_h == 1: return True
    if every_h >= 24: return NOW.hour == at
    return NOW.hour % every_h == 0

# ── 1) 약국 (영업시간: 월~일·공휴일 8칸) ──
def pharmacy():
    it = paged('https://apis.data.go.kr/B552657/ErmctInsttInfoInqireService/getParmacyListInfoInqire', {}, rows=1000)
    rows = []
    for x in it:
        la, lo = f(x.get('wgs84Lat')), f(x.get('wgs84Lon'))
        if not la or not lo: continue
        hrs = [[x.get(f'dutyTime{i}s', ''), x.get(f'dutyTime{i}c', '')] for i in range(1, 9)]
        rows.append((sido_of(x.get('dutyAddr')), [x.get('dutyName', ''), la, lo, x.get('dutyAddr', ''), x.get('dutyTel1', ''), hrs]))
    write_split('pharmacy', rows, ['name', 'lat', 'lng', 'addr', 'tel', 'hours'])

# ── 2) 응급실 (위치는 하루 1번, 가용병상은 매시간) ──
def er():
    base = {}
    try: base = {r[0]: r for r in json.loads(get(LIVE + 'er/base.json', tries=1))}
    except Exception: pass
    if due(24) or not base:
        it = paged('https://apis.data.go.kr/B552657/ErmctInfoInqireService/getEgytListInfoInqire', {}, rows=500)
        base = {}
        for x in it:
            la, lo = f(x.get('wgs84Lat')), f(x.get('wgs84Lon'))
            if la and lo: base[x.get('hpid')] = [x.get('hpid'), x.get('dutyName', ''), la, lo, x.get('dutyAddr', ''), x.get('dutyTel3') or x.get('dutyTel1', ''), x.get('dutyEmclsName', '')]
    write('er/base.json', list(base.values()))
    beds = {}
    for s in SIDO:
        try:
            it = paged('https://apis.data.go.kr/B552657/ErmctInfoInqireService/getEmrrmRltmUsefulSckbdInfoInqire', {'STAGE1': FULL[s]}, rows=300, maxpage=3)
            for x in it: beds[x.get('hpid')] = [x.get('hvec'), x.get('hvidate', '')]
        except Exception as e: log('er beds', s, e)
    rows = []
    for hp, b in base.items():
        bd = beds.get(hp, [None, ''])
        rows.append((sido_of(b[4]), b[1:] + [bd[0], bd[1]]))
    write_split('er', rows, ['name', 'lat', 'lng', 'addr', 'tel', 'level', 'beds', 'bedtime'])

# ── 3) 전기차 충전소 (충전소별로 묶음) ──
ZC = {'서울': ['11'], '부산': ['26'], '대구': ['27'], '인천': ['28'], '광주': ['29'], '대전': ['30'], '울산': ['31'], '세종': ['36'], '경기': ['41'], '강원': ['51', '42'],
      '충북': ['43'], '충남': ['44'], '전북': ['52', '45'], '전남': ['46'], '경북': ['47'], '경남': ['48'], '제주': ['50']}
# 충전 방식 비트: 1 DC콤보, 2 차데모, 4 AC3상, 8 AC완속, 16 NACS(테슬라)
EVT = {'01': 2, '02': 8, '03': 6, '04': 1, '05': 3, '06': 7, '07': 4, '08': 1, '09': 16, '10': 17}
def ev():
    rows = []
    for s, zs in ZC.items():
        st = {}
        for z in zs:
            try: it = paged('https://apis.data.go.kr/B552584/EvCharger/getChargerInfo', {'zcode': z, 'dataType': 'JSON'}, rows=9999, maxpage=12)
            except Exception as e: log('ev', s, z, e); continue
            for x in it:
                sid = x.get('statId'); la, lo = f(x.get('lat')), f(x.get('lng'))
                if not sid or not la or not lo: continue
                a = st.setdefault(sid, [x.get('statNm', ''), la, lo, x.get('addr', ''), x.get('busiNm', ''), x.get('useTime', ''), 0, 0, 0, 0, x.get('parkingFree', ''), x.get('limitYn', ''), 0])
                fast = (x.get('chgerType') not in ('02', '08')) or (str(x.get('output') or '0').isdigit() and int(x.get('output') or 0) >= 50)
                ok = str(x.get('stat')) == '2'
                a[6] += 1; a[7] += ok
                a[12] |= EVT.get(str(x.get('chgerType') or '').zfill(2), 0)
                if fast: a[8] += 1; a[9] += ok
            if not st: log('ev', s, z, '받은 항목', len(it), '→ 충전소 0곳')
            if st: break
        if not st:  # 한도 초과·오류로 비면 그 지역은 지금 배포된 파일을 그대로 쓴다
            try: rows += [(s, v) for v in json.loads(get(LIVE + 'ev/' + urllib.parse.quote(s) + '.json', tries=2))]; log('ev', s, '이전 자료 유지')
            except Exception as e: log('ev', s, '이전 자료도 없음', e)
            continue
        rows += [(s, v) for v in st.values()]
    write_split('ev', rows, ['name', 'lat', 'lng', 'addr', 'op', 'time', 'total', 'avail', 'fast', 'fastAvail', 'parkFree', 'limit', 'ty'])

# ── 4) 주차장 (표준데이터) ──
def parking():
    it = paged('http://api.data.go.kr/openapi/tn_pubr_prkplce_info_api', {'type': 'json'}, rows=1000)
    rows = []
    for x in it:
        la, lo = f(x.get('latitude')), f(x.get('longitude'))
        if not la or not lo: continue
        addr = x.get('rdnmadr') or x.get('lnmadr') or ''
        hrs = [[x.get('weekdayOperOpenHhmm', ''), x.get('weekdayOperColseHhmm', '')], [x.get('satOperOperOpenHhmm', ''), x.get('satOperCloseHhmm', '')], [x.get('holidayOperOpenHhmm', ''), x.get('holidayCloseOpenHhmm', '')]]
        rows.append((sido_of(addr), [x.get('prkplceNm', ''), la, lo, addr, x.get('phoneNumber', ''), x.get('prkplceSe', ''), x.get('prkplceType', ''), x.get('prkcmprt', ''),
                                     x.get('parkingchrgeInfo', ''), x.get('basicTime', ''), x.get('basicCharge', ''), x.get('addUnitTime', ''), x.get('addUnitCharge', ''), x.get('dayCmmtkt', ''), hrs]))
    write_split('parking', rows, ['name', 'lat', 'lng', 'addr', 'tel', 'kind', 'type', 'spaces', 'fee', 'baseMin', 'baseWon', 'addMin', 'addWon', 'day', 'hours'])

# ── 5) 공중화장실 (표준데이터) ──
def toilet():
    it = paged('http://api.data.go.kr/openapi/tn_pubr_public_toilet_api', {'type': 'json'}, rows=1000, maxpage=120)
    rows = []
    for x in it:
        la, lo = f(x.get('latitude')), f(x.get('longitude'))
        if not la or not lo: continue
        addr = x.get('rdnmadr') or x.get('lnmadr') or ''
        hc = any(str(x.get(k) or '0').strip() not in ('', '0') for k in ('menHandicapToiletBowlNumber', 'ladiesHandicapToiletBowlNumber'))
        rows.append((sido_of(addr), [x.get('toiletNm', ''), la, lo, addr, x.get('phoneNumber', ''), x.get('openTime', ''), int(hc), x.get('diaperExhgTablYn', ''), x.get('emgBellYn', '')]))
    write_split('toilet', rows, ['name', 'lat', 'lng', 'addr', 'tel', 'open', 'handicap', 'diaper', 'bell'])

# ── 6) 대기질 (전국 측정소, 매시간) ──
def air():
    it = paged('https://apis.data.go.kr/B552584/ArpltnInforInqireSvc/getCtprvnRltmMesureDnsty', {'sidoName': '전국', 'returnType': 'json', 'ver': '1.3'}, rows=1000, maxpage=2)
    rows = [[x.get('sidoName'), x.get('stationName'), x.get('dataTime'), x.get('pm10Value'), x.get('pm25Value'), x.get('pm10Grade1h') or x.get('pm10Grade'),
             x.get('pm25Grade1h') or x.get('pm25Grade'), x.get('o3Value'), x.get('khaiGrade')] for x in it]
    write('air.json', {'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'cols': ['sido', 'station', 'time', 'pm10', 'pm25', 'pm10g', 'pm25g', 'o3', 'khai'], 'rows': rows}); log('air ok', len(rows))

# ── 6-3) 측정소별 최근 24시간 미세먼지 (air.json을 매시간 이어 붙임) ──
def air24():
    cur = json.load(open(os.path.join(OUT, 'air.json'), encoding='utf-8'))
    try: prev = json.loads(get(LIVE + 'air24.json', tries=2))
    except Exception: prev = {'t': [], 's': {}}
    t = cur.get('updated', '')[:13]
    T = [x for x in prev.get('t', []) if x != t][-23:] + [t]
    S = {}
    old = prev.get('s', {})
    def n(v):
        try: return int(float(v))
        except Exception: return None
    for r in cur.get('rows', []):
        k = f'{r[0]}|{r[1]}'
        o = old.get(k, [])
        idx = {x: i for i, x in enumerate(prev.get('t', []))}
        ser = [o[idx[x]] if x in idx and idx[x] < len(o) else None for x in T[:-1]] + [[n(r[3]), n(r[4])]]
        S[k] = ser
    write('air24.json', {'updated': cur.get('updated', ''), 't': T, 's': S}); log('air24 ok', len(S), len(T))

# ── 6-2) 미세먼지 예보 (오늘·내일·모레, 시도별 등급 + 예보 개황) ──
def airfc():
    out = {}
    for code in ('PM10', 'PM25'):
        it = paged('https://apis.data.go.kr/B552584/ArpltnInforInqireSvc/getMinuDustFrcstDspth', {'searchDate': NOW.strftime('%Y-%m-%d'), 'returnType': 'json', 'informCode': code}, rows=100, maxpage=1)
        it = sorted(it, key=lambda x: x.get('dataTime') or '', reverse=True)
        for x in it:
            d = (x.get('informData') or '')[:10]
            if not d or (code, d) in out: continue
            g = {}
            for part in (x.get('informGrade') or '').split(','):
                if ':' in part:
                    a, b = part.split(':', 1); g[a.strip()] = b.strip()
            out[(code, d)] = {'code': code, 'date': d, 'issued': x.get('dataTime', ''), 'grade': g, 'overall': x.get('informOverall', ''), 'cause': x.get('informCause', '')}
    days = sorted({d for _, d in out})
    write('airfc.json', {'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'days': [{'date': d, 'pm10': out.get(('PM10', d)), 'pm25': out.get(('PM25', d))} for d in days]}); log('airfc ok', len(days))

# ── 7) 축제 (한국관광공사) ──
def festival():
    start = (NOW - timedelta(days=0)).strftime('%Y%m%d')
    it = paged('https://apis.data.go.kr/B551011/KorService2/searchFestival2', {'MobileOS': 'ETC', 'MobileApp': 'HongLife', '_type': 'json', 'eventStartDate': (NOW - timedelta(days=60)).strftime('%Y%m%d'), 'arrange': 'A'}, rows=1000, maxpage=5)
    rows = []
    for x in it:
        if (x.get('eventenddate') or '0') < start: continue
        la, lo = f(x.get('mapy')), f(x.get('mapx'))
        if not la or not lo: continue
        rows.append((sido_of(x.get('addr1')), [x.get('title', ''), la, lo, x.get('addr1', ''), x.get('tel', ''), x.get('eventstartdate', ''), x.get('eventenddate', ''), x.get('firstimage2') or x.get('firstimage', ''), x.get('contentid', '')]))
    write_split('festival', rows, ['name', 'lat', 'lng', 'addr', 'tel', 'start', 'end', 'img', 'id'])

# ── 8) 캠핑장 (고캠핑) ──
def camping():
    it = paged('https://apis.data.go.kr/B551011/GoCamping/basedList', {'MobileOS': 'ETC', 'MobileApp': 'HongLife', '_type': 'json'}, rows=1000, maxpage=10)
    rows = []
    for x in it:
        la, lo = f(x.get('mapY')), f(x.get('mapX'))
        if not la or not lo: continue
        rows.append((sido_of(x.get('addr1')) or ALIAS.get((x.get('doNm') or '').strip()) or (x.get('doNm') or '')[:2], [x.get('facltNm', ''), la, lo, x.get('addr1', ''), x.get('tel', ''), x.get('induty', ''), x.get('animalCmgCl', ''),
                     x.get('firstImageUrl', ''), x.get('resveUrl') or x.get('homepage', ''), (x.get('lineIntro') or '')[:60], x.get('sbrsCl', '')]))
    write_split('camping', rows, ['name', 'lat', 'lng', 'addr', 'tel', 'type', 'pet', 'img', 'url', 'intro', 'fac'])

# ── 9) 주유소 최저가 (오피넷, 시군구별 상위 10곳) ──
OPI_SIDO = {'서울': '01', '경기': '02', '강원': '03', '충북': '04', '충남': '05', '전북': '06', '전남': '07', '경북': '08', '경남': '09', '부산': '10', '제주': '11', '대구': '14', '인천': '15', '광주': '16', '대전': '17', '울산': '18', '세종': '19'}
def fuel():
    from pyproj import Transformer
    tr = Transformer.from_crs('+proj=tmerc +lat_0=38 +lon_0=128 +k=0.9999 +x_0=400000 +y_0=600000 +ellps=bessel +units=m +towgs84=-115.80,474.99,674.11,1.16,-2.31,-1.63,6.43', 'EPSG:4326', always_xy=True)
    avg = json.loads(get('https://www.opinet.co.kr/api/avgSidoPrice.do', {'out': 'json', 'code': OK}))['RESULT']['OIL']
    # 오피넷 일반 키는 하루 300건: 시도별 최저가 상위 20곳 × 휘발유·경유 = 34건 + 평균 1건 (6시간마다 → 하루 140건)
    st = {}
    for s, c in OPI_SIDO.items():
        for prod in ('B027', 'D047'):
            try: oil = json.loads(get('https://www.opinet.co.kr/api/lowTop10.do', {'out': 'json', 'code': OK, 'prodcd': prod, 'area': c, 'cnt': 20}))['RESULT']['OIL']
            except Exception as e: log('fuel low', s, e); continue
            for o in oil:
                k = o['UNI_ID']
                if k not in st:
                    lo, la = tr.transform(float(o['GIS_X_COOR']), float(o['GIS_Y_COOR']))
                    adr = o.get('NEW_ADR') or o.get('VAN_ADR', '')
                    parts = adr.split()
                    st[k] = [s, [o.get('OS_NM', ''), round(la, 6), round(lo, 6), adr, o.get('POLL_DIV_CD', ''), None, None, parts[1] if len(parts) > 1 else s]]
                st[k][1][5 if prod == 'B027' else 6] = o.get('PRICE')
            time.sleep(0.2)
    write_split('fuel', [tuple(v) for v in st.values()], ['name', 'lat', 'lng', 'addr', 'brand', 'gasoline', 'diesel', 'area'],
                {'avg': [[x.get('SIDONM'), x.get('PRODCD'), x.get('PRICE')] for x in avg]})

# ── 10) 고속도로 휴게소 (도로공사: 위치·대표음식·기름값) ──
def rest():
    def ex(path, extra=None, pages=20):
        out = []
        for p in range(1, pages + 1):
            prm = {'key': EK, 'type': 'json', 'numOfRows': 99, 'pageNo': p}; prm.update(extra or {})
            j = json.loads(get('https://data.ex.co.kr/openapi/' + path, prm))
            lst = j.get('list') or []
            out += lst
            if len(lst) < 99 or len(out) >= int(j.get('count') or 0): break
        return out
    loc = ex('locationinfo/locationinfoRest', pages=10)
    food = ex('restinfo/restBestfoodList', pages=30)
    oil = ex('business/curStateStation', pages=10)
    def key(n): return re.sub(r'\(.*?\)|휴게소|주유소|\s', '', n or '')
    fd = {}
    for x in food: fd.setdefault(key(x.get('stdRestNm')), []).append([x.get('foodNm', ''), x.get('foodCost', ''), x.get('bestfoodyn', ''), x.get('recommendyn', '')])
    ol = {key(x.get('serviceAreaName')): [x.get('gasolinePrice', ''), x.get('diselPrice', ''), x.get('lpgPrice', ''), x.get('telNo', '')] for x in oil}
    rows = []
    for x in loc:
        la, lo = f(x.get('yValue')), f(x.get('xValue'))
        if not la or not lo: continue
        k = key(x.get('unitName'))
        rows.append([x.get('unitName', ''), la, lo, x.get('routeName', ''), (fd.get(k) or [])[:6], ol.get(k)])
    write('rest.json', {'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'cols': ['name', 'lat', 'lng', 'route', 'foods', 'oil'], 'rows': rows}); log('rest ok', len(rows))

# ── 로또6/45 당첨번호 (동행복권 공개 당첨결과, 1회~최신) → rank/lotto.json ──
def _won(n):
    n = int(n or 0)
    if not n: return '-'
    e, m = divmod(n // 10000, 10000)
    return ((f'{e}억 ' if e else '') + (f'{m:,}만 ' if m else '')).strip() + ' 원'
def lotto():
    U = 'https://www.dhlottery.co.kr/lt645/selectPstLt645InfoNew.do?srchDir=center&srchLtEpsd=%d'
    H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36',
         'X-Requested-With': 'XMLHttpRequest', 'Referer': 'https://www.dhlottery.co.kr/lt645/result', 'Accept': 'application/json'}
    def call(c):
        last = None
        for i in range(3):
            try:
                req = urllib.request.Request(U % c, headers=H)
                with urllib.request.urlopen(req, timeout=45) as r:
                    return (json.loads(r.read().decode('utf-8', 'replace')).get('data') or {}).get('list') or []
            except Exception as e:
                last = e; time.sleep(3 + i * 4)
        raise last
    try: prev = json.loads(get(LIVE + 'rank/lotto.json', tries=2))
    except Exception: prev = {}
    D = {d[0]: d for d in prev.get('draws', [])}
    # 처음이거나 빠진 회차: 저장소의 번호 씨앗(1~1256회)으로 먼저 채우고, 당첨금 등은 조금씩 받아 채운다
    try:
        seed = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lotto_seed.json')))
        for i, r in enumerate(seed):
            n = i + 1
            if n not in D:
                dt = (datetime(2002, 12, 7) + timedelta(days=7 * i)).strftime('%Y.%m.%d')
                D[n] = [n, dt, r[:6], r[6], '-', 0, None, None, 0, 0]
    except Exception as e: log('lotto seed', repr(e)[:100])
    est = 1 + (NOW.date() - datetime(2002, 12, 7, tzinfo=KST).date()).days // 7
    need = [n for n in range(1, est + 1) if n not in D or D[n][6] is None]
    t0 = time.time(); got = 0
    # 최신 회차를 먼저, 그다음 빠진 당첨금 자료를 최근 회차부터
    need.sort(reverse=True)
    done = set()
    for n in need:
        if n in done: continue
        if time.time() - t0 > 240: break
        c = n - 4 if n - 4 >= 1 else 5
        try: L = call(c)
        except Exception as e: log('lotto call', c, repr(e)[:120]); continue
        for x in L:
            k = int(x['ltEpsd']); y = str(x.get('ltRflYmd') or '')
            D[k] = [k, f'{y[:4]}.{y[4:6]}.{y[6:8]}', sorted(int(x[f'tm{i}WnNo']) for i in range(1, 7)), int(x['bnsWnNo']),
                    _won(x.get('rnk1WnAmt')), int(x.get('rnk1WnNope') or 0),
                    [int(x.get(q) or 0) for q in ('rnk2WnAmt', 'rnk2WnNope', 'rnk3WnAmt', 'rnk3WnNope', 'rnk4WnNope', 'rnk5WnNope')],
                    [int(x.get(q) or 0) for q in ('winType1', 'winType2', 'winType3')], int(x.get('rlvtEpsdSumNtslAmt') or 0), int(x.get('rnk1WnAmt') or 0)]
            done.add(k); got += 1
        done.add(n); time.sleep(0.4)
    if not D: raise RuntimeError('lotto: no data')
    ks = sorted(D); draws = [D[k] for k in ks]
    freq = [0] * 45; bfreq = [0] * 45
    for d in draws:
        for v in d[2]: freq[v - 1] += 1
        bfreq[d[3] - 1] += 1
    write('rank/lotto.json', {'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'latest': ks[-1], 'freq': freq, 'bfreq': bfreq, 'freqFrom': ks[0], 'drawsFrom': ks[0], 'draws': draws,
                              'detailMissing': sum(1 for d in draws if d[6] is None)})
    log('lotto ok', ks[0], ks[-1], len(ks), 'fetched', got, 'missing detail', sum(1 for d in draws if d[6] is None))

# ── 로또 1등 당첨 판매점 (회차별, 262회부터 공개) → rank/lotto-shops.json(화면용) + rank/lotto-shopagg.json(누적) ──
def lotto_shops():
    U = 'https://www.dhlottery.co.kr/wnprchsplcsrch/selectLtWnShp.do?srchWnShpRnk=1&srchLtEpsd=%d&srchShpLctn='
    H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36',
         'X-Requested-With': 'XMLHttpRequest', 'Referer': 'https://www.dhlottery.co.kr/wnprchsplcsrch/home', 'Accept': 'application/json'}
    latest = json.load(open(os.path.join(OUT, 'rank/lotto.json'), encoding='utf-8'))['latest']
    try: A = json.loads(get(LIVE + 'rank/lotto-shopagg.json', tries=2))
    except Exception: A = {}
    done = set(A.get('done', [])); S = A.get('S', {}); R = {int(k): v for k, v in A.get('R', {}).items()}
    todo = [n for n in range(latest, 261, -1) if n not in done][:350]
    t0 = time.time()
    for n in todo:
        if time.time() - t0 > 200: break
        try:
            req = urllib.request.Request(U % n, headers=H)
            with urllib.request.urlopen(req, timeout=30) as r:
                L = (json.loads(r.read().decode('utf-8', 'replace')).get('data') or {}).get('list') or []
        except Exception as e:
            log('lotto shops', n, repr(e)[:120]); time.sleep(3); continue
        row = []
        for x in L:
            i = str(x.get('ltShpId') or x.get('shpNm'))
            t = x.get('atmtPsvYn') or ''
            e = S.get(i) or [x.get('shpNm') or '', (x.get('shpAddr') or '').strip(), x.get('region') or '', x.get('shpLat'), x.get('shpLot'), 0, []]
            e[0] = x.get('shpNm') or e[0]; e[1] = (x.get('shpAddr') or e[1]).strip()
            if n not in e[6]: e[5] += 1; e[6].append(n)
            S[i] = e; row.append([i, t])
        R[n] = row; done.add(n); time.sleep(0.25)
    write('rank/lotto-shopagg.json', {'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'done': sorted(done), 'S': S, 'R': {str(k): v for k, v in R.items()}})
    rec = []
    for n in sorted(R, reverse=True)[:30]:
        rec.append([n, [[S[i][0], S[i][1], S[i][2], t, S[i][3], S[i][4], S[i][5]] for i, t in R[n] if i in S]])
    top = sorted(S.values(), key=lambda e: (-e[5], -max(e[6] or [0])))[:300]
    reg = {}
    for e in S.values(): reg[e[2] or '기타'] = reg.get(e[2] or '기타', 0) + e[5]
    write('rank/lotto-shops.json', {'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'latest': latest, 'from': min(done) if done else None, 'n': len(done),
                                    'recent': rec, 'top': [[e[0], e[1], e[2], e[3], e[4], e[5], sorted(e[6])[-5:]] for e in top], 'region': reg})
    log('lotto shops ok', len(done), len(S))

# ── 환율 (키 없는 공개 자료: open.er-api.com 최신, frankfurter.app(유럽중앙은행 기준) 1년 일별) → fx.json ──
FXC = ['USD', 'JPY', 'EUR', 'CNY', 'GBP', 'HKD', 'TWD', 'VND', 'THB', 'PHP', 'SGD', 'AUD', 'CAD', 'NZD', 'CHF', 'MYR', 'IDR', 'INR', 'MNT', 'KZT',
       'AED', 'SAR', 'TRY', 'MXN', 'BRL', 'RUB', 'SEK', 'NOK', 'DKK', 'CZK', 'HUF', 'PLN', 'ZAR', 'EGP', 'LAK', 'KHR', 'MOP']
def fx():
    j = json.loads(get('https://open.er-api.com/v6/latest/USD', tries=2))
    r = j.get('rates') or {}
    krw = float(r['KRW'])
    cur = {c: round(krw / float(r[c]), 6) for c in FXC if r.get(c)}
    out = {'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'src_time': j.get('time_last_update_utc', ''), 'krw': cur}
    try:
        start = (NOW - timedelta(days=370)).strftime('%Y-%m-%d')
        h = json.loads(get('https://api.frankfurter.app/%s..?from=USD&to=KRW,JPY,EUR,CNY,GBP,HKD,AUD,CAD,CHF,SGD,THB,PHP,IDR,INR,MYR,NZD,TRY,MXN,BRL,SEK,NOK,DKK,CZK,HUF,PLN,ZAR' % start, tries=2))
        days = sorted(h.get('rates', {}))
        ser = {}
        for c in ['USD', 'JPY', 'EUR', 'CNY', 'GBP', 'HKD', 'AUD', 'CAD', 'CHF', 'SGD', 'THB', 'PHP']:
            ser[c] = [round(h['rates'][d]['KRW'] / (1.0 if c == 'USD' else h['rates'][d][c]), 3) if c == 'USD' or h['rates'][d].get(c) else None for d in days]
        out['hist'] = {'d': days, 's': ser}
    except Exception as e:
        log('fx hist', repr(e)[:160])
        try: out['hist'] = json.loads(get(LIVE + 'fx.json', tries=1)).get('hist')
        except Exception: pass
    write('fx.json', out); log('fx ok', len(cur), len((out.get('hist') or {}).get('d', [])))

JOBS = [  # (이름, 함수, 필요한 키, 몇 시간마다, 나눠 저장?)
    ('pharmacy', pharmacy, DK, 24, True), ('er', er, DK, 1, True), ('ev', ev, DK, 3, True), ('parking', parking, DK, 24 * 7, True),
    ('toilet', toilet, DK, 24 * 7, True), ('air.json', air, DK, 1, False), ('air24.json', air24, DK, 1, False), ('airfc.json', airfc, DK, 3, False), ('festival', festival, DK, 24, True), ('camping', camping, DK, 24 * 7, True),
    ('fuel', fuel, OK, 6, True), ('rest.json', rest, EK, 6, False), ('fx.json', fx, 'fx', 1, False), ('rank/lotto.json', lotto, 'dh', 1, False), ('rank/lotto-shopagg.json', lambda: keep_live('rank/lotto-shopagg.json', False), 'dh', 1, False), ('rank/lotto-shops.json', lotto_shops, 'dh', 1, False)]

# ── 아파트 실거래가 (서울·경기·인천 전 시군구, 최근 12개월 매매 + 가능하면 전월세) ──
# 법정동코드 5자리(LAWD_CD). 구가 있는 시는 구 단위. 2026-02 화성 4개 구, 2026-07 인천 개편(제물포·영종·서해·검단) 반영.
SEOUL_GU = {'11110': '종로구', '11140': '중구', '11170': '용산구', '11200': '성동구', '11215': '광진구', '11230': '동대문구', '11260': '중랑구', '11290': '성북구', '11305': '강북구', '11320': '도봉구', '11350': '노원구', '11380': '은평구', '11410': '서대문구', '11440': '마포구', '11470': '양천구', '11500': '강서구', '11530': '구로구', '11545': '금천구', '11560': '영등포구', '11590': '동작구', '11620': '관악구', '11650': '서초구', '11680': '강남구', '11710': '송파구', '11740': '강동구'}
GG_GU = {'41111': '수원시 장안구', '41113': '수원시 권선구', '41115': '수원시 팔달구', '41117': '수원시 영통구',
         '41131': '성남시 수정구', '41133': '성남시 중원구', '41135': '성남시 분당구', '41150': '의정부시',
         '41171': '안양시 만안구', '41173': '안양시 동안구', '41192': '부천시 원미구', '41194': '부천시 소사구', '41196': '부천시 오정구',
         '41210': '광명시', '41220': '평택시', '41250': '동두천시', '41271': '안산시 상록구', '41273': '안산시 단원구',
         '41281': '고양시 덕양구', '41285': '고양시 일산동구', '41287': '고양시 일산서구', '41290': '과천시', '41310': '구리시',
         '41360': '남양주시', '41370': '오산시', '41390': '시흥시', '41410': '군포시', '41430': '의왕시', '41450': '하남시',
         '41461': '용인시 처인구', '41463': '용인시 기흥구', '41465': '용인시 수지구', '41480': '파주시', '41500': '이천시',
         '41550': '안성시', '41570': '김포시', '41591': '화성시 만세구', '41593': '화성시 효행구', '41595': '화성시 병점구',
         '41597': '화성시 동탄구', '41610': '광주시', '41630': '양주시', '41650': '포천시', '41670': '여주시',
         '41800': '연천군', '41820': '가평군', '41830': '양평군'}
IC_GU = {'28125': '제물포구', '28155': '영종구', '28177': '미추홀구', '28185': '연수구', '28200': '남동구', '28237': '부평구',
         '28245': '계양구', '28275': '서해구', '28290': '검단구', '28710': '강화군', '28720': '옹진군'}
APT_REG = {}
for _sd, _m in (('서울', SEOUL_GU), ('경기', GG_GU), ('인천', IC_GU)):
    for _c, _n in _m.items(): APT_REG[_c] = [_sd, _n]
APT_LEGACY = {'41590': ['41591', '41593', '41595', '41597']}  # 화성시 분구(2026-02-01) 전 거래는 옛 코드로 남아 있어 동 이름으로 새 구에 나눠 넣는다
APT_MONTHS = 12
APT_DEADLINE = 14 * 60  # 초. 배포 단계 25분 제한 안에 끝내기
CX_COLS = ['seq', 'apt', 'dong', 'jibun', 'road', 'year']
TR_COLS = ['c', 'amt', 'area', 'floor', 'date', 'bdong']   # date: YYMMDD 정수, amt: 만원
RT_COLS = ['c', 'dep', 'mon', 'area', 'floor', 'date', 'kind']  # kind: 1 신규, 2 갱신, 0 모름

def _i(x):
    try: return int(str(x).replace(',', '').strip())
    except Exception: return 0

def _recent_months(n=3):
    out = []; y, m = NOW.year, NOW.month
    for i in range(n):
        yy, mm = y, m - i
        while mm <= 0: mm += 12; yy -= 1
        out.append('%d%02d' % (yy, mm))
    return out

_APT_CALLS = [0]
def _rtms(base, code, ym):
    """한 시군구·한 달 전체(페이지 넘김 포함)"""
    out = []; page = 1
    while page <= 20:
        _APT_CALLS[0] += 1
        its, total = items(get(base, {'serviceKey': DK, 'LAWD_CD': code, 'DEAL_YMD': ym, 'pageNo': page, 'numOfRows': 1000}, tries=2, timeout=30))
        out += its
        if not its or len(out) >= total: break
        page += 1
    return out

def _date(x):
    return (_i(x.get('dealYear')) % 100) * 10000 + _i(x.get('dealMonth')) * 100 + _i(x.get('dealDay'))

class _Cx:
    """단지 표: 같은 단지(aptSeq, 없으면 동+지번+이름)는 한 번만 적는다"""
    def __init__(self): self.idx = {}; self.rows = []
    def get(self, x):
        nm = (x.get('aptNm') or '').strip(); dong = (x.get('umdNm') or '').strip(); jb = (x.get('jibun') or '').strip()
        seq = (x.get('aptSeq') or '').strip()
        k = seq or (dong + '|' + jb + '|' + nm)
        if k not in self.idx:
            road = (x.get('roadNm') or '').strip()
            bon, bu = _i(x.get('roadNmBonbun')), _i(x.get('roadNmBubun'))
            if road and bon: road += ' %d%s' % (bon, '-%d' % bu if bu else '')
            self.idx[k] = len(self.rows); self.rows.append([seq, nm, dong, jb, road, _i(x.get('buildYear'))])
        else:
            r = self.rows[self.idx[k]]
            if not r[4] and x.get('roadNm'): r[4] = x.get('roadNm').strip()
        return self.idx[k]
    def add(self, r):
        """이미 만든 단지 표의 한 줄(옛 파일)을 그대로 넣는다"""
        k = r[0] or (r[2] + '|' + r[3] + '|' + r[1])
        if k not in self.idx: self.idx[k] = len(self.rows); self.rows.append(list(r))
        return self.idx[k]

def _old_apt(code, suf=''):
    """이미 써 둔(또는 배포된) 지역 파일 — 이번에 못 받은 달을 채울 때 쓴다"""
    try:
        with open(os.path.join(OUT, 'apt', '%s%s.json' % (code, suf)), encoding='utf-8') as fp: j = json.load(fp)
        if j.get('rows'): return j
    except Exception: pass
    try: return json.loads(get(LIVE + 'apt/%s%s.json' % (code, suf), tries=1))
    except Exception: return None

def _ym(d):
    return '20%04d' % (int(d) // 100)   # YYMMDD → YYYYMM

def apt(only=None):
    """only: 이 시군구 코드만 다시 받는다(배포본에 빠진 지역 채우기). 나머지 지역·meta 합계는 이미 써 둔 파일 유지"""
    from concurrent.futures import ThreadPoolExecutor
    TB = 'https://apis.data.go.kr/1613000/RTMSDataSvcAptTradeDev/getRTMSDataSvcAptTradeDev'
    RB = 'https://apis.data.go.kr/1613000/RTMSDataSvcAptRent/getRTMSDataSvcAptRent'
    months = _recent_months(APT_MONTHS); t0 = time.time()
    raw_t, raw_r = {}, {}; errs = {'t': 0, 'r': 0}; ok = {'t': 0, 'r': 0}; gotm = {'t': {}, 'r': {}}
    rent_on = [True]
    def job(kind, code, ym):
        if time.time() - t0 > APT_DEADLINE: return kind, code, ym, None
        if kind == 'r' and not rent_on[0]: return kind, code, ym, None
        if kind == 't' and ok['t'] == 0 and errs['t'] >= 20: return kind, code, ym, None  # 연달아 실패 → 그만
        try:
            return kind, code, ym, _rtms(TB if kind == 't' else RB, code, ym)
        except Exception as e:
            errs[kind] += 1
            if errs[kind] <= 12: log('apt', kind, code, ym, 'err', repr(e)[:140])
            if kind == 'r' and ok['r'] == 0 and errs['r'] >= 6: rent_on[0] = False  # 전월세 키 미승인 → 조용히 건너뜀
            return kind, code, ym, None
    regs = [c for c in (only or APT_REG) if c in APT_REG]
    codes = regs + [o for o, news in APT_LEGACY.items() if any(n in regs for n in news)]
    # 매매도 먼저 한 번 시험: 키 미승인(403 등)이면 1,000번 헛호출하지 않고 바로 라이브 유지
    tb_ok = False
    for cand in (TB, 'https://apis.data.go.kr/1613000/RTMSDataSvcAptTrade/getRTMSDataSvcAptTrade'):
        try:
            items(get(cand, {'serviceKey': DK, 'LAWD_CD': '11680', 'DEAL_YMD': months[1], 'pageNo': 1, 'numOfRows': 10}, tries=1, timeout=20))
            TB = cand; tb_ok = True; log('apt', 'trade api', cand.rsplit('/', 1)[-1]); break
        except Exception as e:
            log('apt', 'trade probe fail', cand.rsplit('/', 1)[-1], repr(e)[:140])
    if not tb_ok:
        if not only: apt_keep()
        return
    tasks = [('t', c, ym) for c in codes for ym in months]
    # 전월세는 먼저 한 번 시험해 보고(강남구 이번 달), 되면 전부 받는다
    try:
        _rtms(RB, '11680', months[1]); ok['r'] = 1
    except Exception as e:
        rent_on[0] = False; log('apt', 'rent off', repr(e)[:140])
    if rent_on[0]: tasks += [('r', c, ym) for c in regs for ym in months]
    with ThreadPoolExecutor(max_workers=8) as ex:
        for kind, code, ym, its in ex.map(lambda t: job(*t), tasks):
            if its is None: continue
            ok[kind] += 1; gotm[kind].setdefault(code, set()).add(ym)
            (raw_t if kind == 't' else raw_r).setdefault(code, []).extend(its)
    log('apt', 'calls', _APT_CALLS[0], 'ok', ok, 'err', errs, 'sec', int(time.time() - t0))
    if ok['t'] == 0:  # 전부 실패(키 미승인 등) → 라이브 유지(없으면 빈 파일)
        if not only: apt_keep()
        return
    # 옛 화성시 코드 거래 → 동 이름으로 새 구에 넣기
    for old, news in APT_LEGACY.items():
        dmap = {}
        for nc in news:
            for x in raw_t.get(nc, []) + raw_r.get(nc, []): dmap.setdefault((x.get('umdNm') or '').strip(), nc)
        moved = 0
        for x in raw_t.pop(old, []):
            nc = dmap.get((x.get('umdNm') or '').strip())
            if nc and nc in regs: raw_t.setdefault(nc, []).append(x); moved += 1
        log('apt', 'legacy', old, 'moved', moved)
    summ = {}; total = 0; part = []
    for code in regs:
        sd, nm = APT_REG[code]
        cx = _Cx(); tr = []; seen = set()
        for x in raw_t.get(code, []):
            if (x.get('cdealType') or '').strip(): continue  # 해제된 거래 제외
            amt = _i(x.get('dealAmount'))
            if not amt: continue
            row = [cx.get(x), amt, round(float(x.get('excluUseAr') or 0), 2), _i(x.get('floor')), _date(x), (x.get('aptDong') or '').strip()]
            k = tuple(row[:5])
            if k in seen: continue
            seen.add(k); tr.append(row)
        rt = []
        for x in raw_r.get(code, []):
            dep = _i(x.get('deposit'))
            if not dep and not _i(x.get('monthlyRent')): continue
            ct = (x.get('contractType') or '').strip()
            rt.append([cx.get(x), dep, _i(x.get('monthlyRent')), round(float(x.get('excluUseAr') or 0), 2), _i(x.get('floor')), _date(x), 1 if ct == '신규' else 2 if ct == '갱신' else 0])
        # 시간 제한·연결 끊김으로 못 받은 달은 옛 파일(배포본)의 그 달 거래로 채운다 → 다음 실행에서 그 지역을 다시 받는다(meta.part)
        miss_t = set(months) - gotm['t'].get(code, set()); miss_r = set(months) - gotm['r'].get(code, set())
        if miss_t:
            part.append(code)
            old = _old_apt(code)
            if old and (old.get('cx') or {}).get('rows'):
                ocx = old['cx']['rows']
                for r in old.get('rows') or []:
                    if len(r) >= 5 and r[0] < len(ocx) and _ym(r[4]) in miss_t:
                        row = [cx.add(ocx[r[0]]), r[1], r[2], r[3], r[4], r[5] if len(r) > 5 else '']
                        if tuple(row[:5]) not in seen: seen.add(tuple(row[:5])); tr.append(row)
                if miss_r:
                    oldr = _old_apt(code, '.r')
                    for r in (oldr or {}).get('rows') or []:
                        if len(r) >= 6 and r[0] < len(ocx) and _ym(r[5]) in miss_r: rt.append([cx.add(ocx[r[0]])] + list(r[1:]))
        tr.sort(key=lambda r: -r[4]); rt.sort(key=lambda r: -r[5])
        got = code in raw_t or bool(tr)
        if not got:  # 이 지역만 실패 → 배포된 파일 유지 시도
            try:
                write('apt/%s.json' % code, json.loads(get(LIVE + 'apt/%s.json' % code, tries=1))); log('apt', code, 'kept')
                try: write('apt/%s.r.json' % code, json.loads(get(LIVE + 'apt/%s.r.json' % code, tries=1)))
                except Exception: write('apt/%s.r.json' % code, {'v': 2, 'code': code, 'cols': RT_COLS, 'rows': []})
                continue
            except Exception: pass
        write('apt/%s.json' % code, {'v': 2, 'code': code, 'sido': sd, 'gu': nm, 'months': months, 'cx': {'cols': CX_COLS, 'rows': cx.rows}, 'cols': TR_COLS, 'rows': tr})
        write('apt/%s.r.json' % code, {'v': 2, 'code': code, 'cols': RT_COLS, 'rows': rt, 'cxn': len(cx.rows)})
        pp = sorted(r[1] / (r[2] / 3.3058) for r in tr if r[2] > 0)
        amts = sorted(r[1] for r in tr)
        summ[code] = [len(tr), round(pp[len(pp) // 2]) if pp else 0, amts[len(amts) // 2] if amts else 0, len(cx.rows), len(rt)]
        total += len(tr)
    if only:   # 빠진 지역만 채웠으면 meta 는 이미 써 둔 것에 합친다
        try:
            with open(os.path.join(OUT, 'apt', 'meta.json'), encoding='utf-8') as fp: meta = json.load(fp)
            meta.setdefault('sum', {}).update(summ); meta['count'] = sum(v[0] for v in meta['sum'].values() if v)
            meta['part'] = sorted((set(meta.get('part') or []) - set(regs)) | set(part))
            meta['filled'] = sorted(summ); meta['filled_ever'] = sorted(set(meta.get('filled_ever') or []) | set(summ)); meta['fill_at'] = NOW.strftime('%Y-%m-%d %H:%M'); write('apt/meta.json', meta)
        except Exception as e: log('apt', 'meta merge failed', repr(e)[:120])
        log('apt', 'filled', sorted(summ), 'trades', total, 'part', len(part)); return
    write('apt/meta.json', {'v': 2, 'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'months': months, 'regions': APT_REG, 'sum': summ,
                            'rent': bool(rent_on[0] and ok['r'] > 1), 'count': total, 'part': sorted(part), 'cols': {'cx': CX_COLS, 'tr': TR_COLS, 'rt': RT_COLS}})
    log('apt', 'ok', total, 'regions', len(summ), 'part', len(part), part[:12])

def apt_empty():
    for code, (sd, nm) in APT_REG.items():
        write('apt/%s.json' % code, {'v': 2, 'code': code, 'sido': sd, 'gu': nm, 'months': [], 'cx': {'cols': CX_COLS, 'rows': []}, 'cols': TR_COLS, 'rows': []})
        write('apt/%s.r.json' % code, {'v': 2, 'code': code, 'cols': RT_COLS, 'rows': []})
    write('apt/meta.json', {'v': 2, 'updated': '', 'months': [], 'regions': APT_REG, 'sum': {}, 'rent': False, 'count': 0, 'empty': True,
                            'cols': {'cx': CX_COLS, 'tr': TR_COLS, 'rt': RT_COLS}})

APT_MISSING = []   # apt_keep 에서 배포본을 못 읽은(또는 빈 자리 파일인) 지역
APT_FILL_MAX = 20

def _fill_due(hours=3):
    try:
        with open(os.path.join(OUT, 'apt', 'meta.json'), encoding='utf-8') as fp: at = json.load(fp).get('fill_at') or ''
        return not at or (NOW.replace(tzinfo=None) - datetime.strptime(at, '%Y-%m-%d %H:%M')).total_seconds() >= hours * 3600
    except Exception:
        return True

def apt_keep():
    """배포된 파일을 그대로 다시 쓴다. 라이브 사본이 없거나 옛 형식이면 빈 파일이라도 써 두고 False"""
    try:
        meta = json.loads(get(LIVE + 'apt/meta.json', tries=2))
        if meta.get('v') != 2 or meta.get('empty'): raise ValueError('old/empty format')
    except Exception as e:
        log('apt', 'no live copy', repr(e)[:80]); apt_empty(); return False
    write('apt/meta.json', meta)
    del APT_MISSING[:]
    for code, (sd, nm) in APT_REG.items():
        for suf in ('', '.r'):
            try:
                j = json.loads(get(LIVE + 'apt/%s%s.json' % (code, suf), tries=2))
                # 배포본이 빈 자리 파일인데 meta 에는 거래가 있다고 돼 있으면(앞 배포에서 파일이 빠졌던 흔적) 다시 받을 지역으로
                # 또는 meta 에 거래 0건으로 적혔는데 아직 한 번도 다시 채워 본 적 없는 지역(옛 코드가 시간 제한으로 못 받은 지역을 0건으로 남긴 흔적)
                n0 = ((meta.get('sum') or {}).get(code) or [0])[0]
                if not suf and not j.get('rows') and (n0 > 0 or code not in (meta.get('filled_ever') or [])): APT_MISSING.append(code)
                write('apt/%s%s.json' % (code, suf), j)
            except Exception:
                if not suf: APT_MISSING.append(code)
                write('apt/%s%s.json' % (code, suf), {'v': 2, 'code': code, 'sido': sd, 'gu': nm, 'cx': {'cols': CX_COLS, 'rows': []}, 'cols': TR_COLS if not suf else RT_COLS, 'rows': []})
    for c in meta.get('part') or []:   # 앞 수집에서 일부 달을 못 받은 지역도 다시
        if c in APT_REG and c not in APT_MISSING: APT_MISSING.append(c)
    log('apt', 'kept', meta.get('updated'), 'missing', len(APT_MISSING), APT_MISSING[:12]); return True

# ── 오피스텔 매매 실거래가 (경매 도구용: 경매 오피스텔 물건이 있는 시군구만, 최근 12개월) ──
OFFI_URL = 'https://apis.data.go.kr/1613000/RTMSDataSvcOffiTrade/getRTMSDataSvcOffiTrade'
OFFI_DEADLINE = 4 * 60  # 초

def _offi_codes():
    """배포된 경매 목록(auction/list.json)에서 오피스텔 물건의 시군구 코드. 코드가 없으면 시군구 이름으로 APT_REG 에서 찾는다"""
    try:
        lst = json.loads(get(LIVE + 'auction/list.json', tries=2)).get('items') or []
    except Exception as e:
        log('offi', 'no auction list', repr(e)[:80]); return []
    name2 = {(sd, nm.replace(' ', '')): c for c, (sd, nm) in APT_REG.items()}
    out = set()
    for it in lst:
        if not isinstance(it, dict) or it.get('type') != 'ofc': continue
        key = (it.get('sido'), (it.get('sigungu') or '').replace(' ', ''))
        c = it.get('lawd') or name2.get(key) or (it.get('sgg') if it.get('sgg') in APT_REG else '')
        if c: out.add(c)
        else: out.update(OLD_GU_CODES.get(key, []))   # 옛 이름(인천 중구·서구, 화성시 등)이면 새 구 후보 모두
    return sorted(c for c in out if c in APT_REG)

# 법원 목록에 남은 개편 전 시군구 이름 → 새 구 코드 후보 (build/pubdata/auction.py 의 OLD_GU 와 같게)
OLD_GU_CODES = {('인천', '중구'): ['28155', '28125'], ('인천', '동구'): ['28125'], ('인천', '서구'): ['28275', '28290'],
                ('경기', '화성시'): ['41591', '41593', '41595', '41597'], ('경기', '부천시'): ['41192', '41194', '41196']}

def _file_dongs(kind, code):
    try:
        with open(os.path.join(OUT, kind, code + '.json'), encoding='utf-8') as fp:
            return {str(r[2]) for r in (json.load(fp).get('cx') or {}).get('rows') or [] if len(r) > 2 and r[2]}
    except Exception:
        return set()

def offi():
    from concurrent.futures import ThreadPoolExecutor
    codes = _offi_codes()
    if not codes: return offi_keep()
    months = _recent_months(APT_MONTHS); t0 = time.time()
    try:   # 키 미승인(403 등)이면 바로 건너뛴다
        _rtms(OFFI_URL, codes[0], months[1])
    except Exception as e:
        log('offi', 'probe fail (키 미승인? data.go.kr 에서 국토교통부_오피스텔 매매 실거래가 자료 활용신청 필요)', repr(e)[:140]); return offi_keep()
    raw = {}; errs = [0]
    def job(code, ym):
        if time.time() - t0 > OFFI_DEADLINE: return code, None
        try: return code, _rtms(OFFI_URL, code, ym)
        except Exception as e:
            errs[0] += 1
            if errs[0] <= 6: log('offi', code, ym, 'err', repr(e)[:120])
            return code, None
    legacy = {old: news for old, news in APT_LEGACY.items() if any(n in codes for n in news)}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for code, its in ex.map(lambda t: job(*t), [(c, ym) for c in codes + list(legacy) for ym in months]):
            if its is not None: raw.setdefault(code, []).extend(its)
    # 옛 화성시 코드(분구 전) 거래 → 동 이름으로 새 구에 (동 이름은 오피스텔 자료와 이미 써 둔 아파트 파일에서)
    for old, news in legacy.items():
        dmap = {}
        for nc in news:
            for x in raw.get(nc, []): dmap.setdefault((x.get('umdNm') or '').strip(), nc)
            for d in _file_dongs('apt', nc): dmap.setdefault(d, nc)
        moved = 0
        for x in raw.pop(old, []):
            nc = dmap.get((x.get('umdNm') or '').strip())
            if nc and nc in codes: raw.setdefault(nc, []).append(x); moved += 1
        log('offi', 'legacy', old, 'moved', moved)
    total = 0
    for code in codes:
        sd, nm = APT_REG.get(code, ['', ''])
        cx = _Cx(); tr = []; seen = set()
        for x in raw.get(code, []):
            if (x.get('cdealType') or '').strip(): continue  # 해제된 거래 제외
            amt = _i(x.get('dealAmount'))
            if not amt: continue
            y = {'aptNm': x.get('offiNm'), 'umdNm': x.get('umdNm'), 'jibun': x.get('jibun'), 'buildYear': x.get('buildYear')}
            row = [cx.get(y), amt, round(float(x.get('excluUseAr') or 0), 2), _i(x.get('floor')), _date(x), '']
            if tuple(row[:5]) in seen: continue
            seen.add(tuple(row[:5])); tr.append(row)
        tr.sort(key=lambda r: -r[4]); total += len(tr)
        write('offi/%s.json' % code, {'v': 2, 'kind': 'offi', 'code': code, 'sido': sd, 'gu': nm, 'months': months, 'cx': {'cols': CX_COLS, 'rows': cx.rows}, 'cols': TR_COLS, 'rows': tr})
    write('offi/meta.json', {'v': 2, 'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'months': months, 'codes': codes, 'count': total})
    log('offi', 'ok', total, 'codes', len(codes), 'err', errs[0], 'sec', int(time.time() - t0))

def offi_keep():
    """배포된 오피스텔 파일을 그대로 다시 쓴다(없으면 아무것도 안 씀 → 페이지는 '실거래 자료 준비 중')"""
    try:
        meta = json.loads(get(LIVE + 'offi/meta.json', tries=2))
    except Exception:
        log('offi', 'no live copy'); return False
    write('offi/meta.json', meta)
    for code in meta.get('codes') or []:
        try: write('offi/%s.json' % code, json.loads(get(LIVE + 'offi/%s.json' % code, tries=2)))
        except Exception: pass
    log('offi', 'kept', meta.get('updated')); return True

APT_ONLY = os.environ.get('APT_ONLY') == '1'
SKIP_APT = os.environ.get('SKIP_APT') == '1'
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn, key, every, split in ([] if APT_ONLY else JOBS):
        if EV_ONLY and name != 'ev': run = False
        elif name == 'ev': run = bool(key) and ev_due()
        else: run = bool(key) and (due(every) if every < 24 * 7 else (FORCE or (NOW.weekday() == 0 and NOW.hour == 4)))
        if run:
            try: fn(); continue
            except Exception as e: log(name, 'FAILED', repr(e)[:300])
        elif not key: log(name, 'no key')
        if not keep_live(name, split) and run is False and key and not FORCE:
            try: fn()  # 사이트에 아직 파일이 없으면 지금 한 번 받는다
            except Exception as e: log(name, 'FAILED(first)', repr(e)[:300])
    # 아파트 실거래가: 수동(FORCE) 또는 월요일 새벽에 수집, 그 외엔 라이브 유지. 라이브 사본이 없으면 바로 수집 (EV 전용 실행 때는 건너뜀)
    if EV_ONLY and not SKIP_APT:
        # 낮 시간 전기차 전용 실행에서도 아파트·오피스텔 파일은 배포본을 그대로 다시 써야 한다.
        # (예전엔 이 단계를 통째로 건너뛰어, 그 배포 동안 /data/pub/apt·offi 가 사이트에서 사라져 경매 도구 시세가 전부 '대기'가 됐다)
        try: apt_keep()
        except Exception as e: log('apt', 'keep FAILED', repr(e)[:200])
        try: offi_keep()
        except Exception as e: log('offi', 'keep FAILED', repr(e)[:200])
    if not EV_ONLY and not SKIP_APT:
        try:
            if DK and (FORCE or (NOW.weekday() == 0 and NOW.hour == 4)):
                apt()
            elif not apt_keep() and DK:
                apt()  # 사이트에 아직 파일이 없으면 지금 한 번 받는다
            elif APT_MISSING and DK and _fill_due():
                apt(only=list(APT_MISSING)[:APT_FILL_MAX])  # 배포본에서 빠진(일부 달 빠진) 지역만 다시 받는다 — 3시간에 한 번, 한 번에 20곳까지(하루 호출 한도 보호)
        except Exception as e:
            log('apt', 'FAILED', repr(e)[:300])
            try: apt_keep()
            except Exception: pass
        # 오피스텔 실거래가(경매 도구): 아파트와 같은 때 수집, 그 외엔 라이브 유지. 라이브 사본이 없으면 바로 수집
        try:
            if DK and (FORCE or (NOW.weekday() == 0 and NOW.hour == 4)):
                offi()
            elif not offi_keep() and DK:
                offi()
        except Exception as e:
            log('offi', 'FAILED', repr(e)[:300])
            try: offi_keep()
            except Exception: pass
    if not APT_ONLY:
        write('status.json', {'run': NOW.strftime('%Y-%m-%d %H:%M'), 'log': LOG[-80:]})
