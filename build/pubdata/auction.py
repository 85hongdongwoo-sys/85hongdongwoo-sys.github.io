#!/usr/bin/env python3
"""법원경매 1회 유찰 물건 (서울·경기·인천, 아파트·오피스텔) → <site>/data/pub/auction/list.json

GitHub Actions 배포 때 실행:  python3 build/pubdata/auction.py _site
- 법원경매정보(courtauction.go.kr)에는 공식 OPEN API가 없어 사이트 화면이 쓰는 내부 JSON 요청을 그대로 부른다.
  · 물건 조건검색  POST /pgj/pgjsearch/searchControllerMain.on   (화면 PGJ151F00 물건상세검색)
  · 사건 단건 조회 POST /pgj/pgj15A/selectAuctnCsSrchRslt.on      (기일내역·배당요구종기·청구금액)
  · 물건 상세     POST /pgj/pgj15B/selectAuctnCsSrchRslt.on      (매각물건명세서 요약: 최선순위 설정일자·인수 권리·지상권·비고)
  · 현황조사서    POST /pgj/pgj15B/selectCurstExmndc.on          (점유자·전입일·보증금 — JSON)
  · 명세서 원문   POST /pgj/pgj15B/insertDspslGdsSpecArtcWdrwInf.on → 전자문서 뷰어(ecfs.scourt.go.kr) encParam
                  → selectDocVwrInf.on → getPdf.on → StreamDocs(pvo.scourt.go.kr) 페이지별 텍스트 (확정일자·배당요구일)
    명세서는 매각기일 약 1주(법원 화면 MseoViewDate=7) 전부터 공개 — 공개 전이면 dma_result 가 비어 specReady=false.
- 공개 목록만, 3일에 1번, 요청 사이 2.5~3.5초. 차단 신호(data.ipcheck=false·'차단')가 오면 바로 멈추고 재시도하지 않는다.
- 실패하면 라이브 사본(https://honglife.co.kr/data/pub/auction/list.json) 유지, 그것도 없으면 빈 목록.
- 표준 라이브러리만 사용 (urllib, http.cookiejar).
환경변수: AUC_FORCE=1 (오늘 이미 받았어도 다시), AUC_MAX_DETAIL (사건 조회 최대 건수, 기본 120),
          AUC_MAX_SPEC (명세서·현황조사서 조회 최대 물건 수, 기본 60), AUC_SPEC_PDF (명세서 원문 텍스트까지 받을 최대 수, 기본 20, 0=끔)
          AUC_SAMPLE=파일.json (네트워크 없이 저장된 응답으로 파서 시험), AUC_SALE_PAGES (매각결과 시도별 최대 쪽수, 기본 30)
- 매각결과(실제 낙찰): 매각결과검색 POST /pgj/pgjsearch/selectDspslSchdRsltSrch.on 을 시도별로 받아 sales.json 에 최근 183일 쌓고
  rates.json(시군구·시도·수도권 × 아파트/오피스텔 × 유찰 0/1/2회 이상 낙찰가율 중앙값·25~75%·건수, 시도별 월 추이)을 만든다.
  법원은 매각기일 다음날부터 7일만 결과를 보여 주므로 6개월치는 매일 쌓아야 채워진다."""
import json, os, re, sys, time, random, urllib.request, urllib.parse, http.cookiejar
from datetime import datetime, timedelta, timezone

SITE = sys.argv[1] if len(sys.argv) > 1 else '_site'
OUT = os.path.join(SITE, 'data', 'pub', 'auction')
LIVE = 'https://honglife.co.kr/data/pub/auction/list.json'
BASE = 'https://www.courtauction.go.kr'
KST = timezone(timedelta(hours=9)); NOW = datetime.now(KST)
FORCE = os.environ.get('AUC_FORCE', '')
MAX_DETAIL = int(os.environ.get('AUC_MAX_DETAIL', '120') or 120)
MAX_SPEC = int(os.environ.get('AUC_MAX_SPEC', '60') or 0)
MAX_SPEC_PDF = int(os.environ.get('AUC_SPEC_PDF', '20') or 0)
TIME_BUDGET = 20 * 60
SPEC_BUDGET = 40 * 60   # 초 — 명세서까지 포함한 전체 상한   # 초 — 이 시간을 넘기면 상세 조회를 멈추고 받은 것만 쓴다
SIDO = {'11': '서울', '28': '인천', '41': '경기'}
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
REF = {'search': '/pgj/index.on?w2xPath=/pgj/ui/pgj100/PGJ151F00.xml&pgjId=151F00',
       'case': '/pgj/index.on?w2xPath=/pgj/ui/pgj100/PGJ159M00.xml&pgjId=159M00'}
REF['gds'] = REF['curst'] = REF['speclog'] = REF['search']
EXTRA = {'search': {'submissionid': 'mf_wfm_mainFrame_sbm_selectGdsDtlSrch', 'sc-userid': 'SYSTEM'},
         'gds': {'sc-userid': 'SYSTEM'},
         'curst': {'sc-userid': 'NONUSER', 'submissionid': 'mf_wfm_mainFrame_curstExmndcPopUp_wframe_sbm_selectCurstExmn'},
         'speclog': {'sc-userid': 'NONUSER', 'sc-pgmid': 'PGJ15BM01', 'submissionid': 'mf_wfm_mainFrame_sbm_insertDspslGdsSpecLogInfo'}}
ECFS = 'https://ecfs.scourt.go.kr'; PVO = 'https://pvo.scourt.go.kr'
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
        gap = 3.0 + random.random()          # 3~4초 (요청 사이 3초 이상)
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
        h.update(EXTRA.get(kind, {}))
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

    def raw(self, url, body=None, headers=None, timeout=20):
        """법원 전자문서 뷰어(ecfs)·StreamDocs(pvo) 호출 — 같은 쿠키·같은 간격. 호스트는 두 곳만 허용"""
        if not (url.startswith(ECFS + '/') or url.startswith(PVO + '/')): raise RuntimeError('host')
        if self.calls >= self.max_calls: raise Blocked('budget')
        self._wait(); self.calls += 1
        h = {'User-Agent': UA, 'Accept-Language': 'ko-KR,ko;q=0.9'}; h.update(headers or {})
        data = None
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode('utf-8'); h.setdefault('Content-Type', 'application/json;charset=UTF-8')
        req = urllib.request.Request(url, data=data, headers=h, method='POST' if data else 'GET')
        try:
            with self.op.open(req, timeout=timeout) as r:
                b = r.read()
                if r.headers.get('Content-Encoding') == 'gzip':
                    import gzip; b = gzip.decompress(b)
                return b.decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code in (403, 429): raise Blocked('HTTP %s' % e.code)
            raise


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


AREA_MIN, AREA_MAX = 10.0, 300.0   # 아파트·오피스텔 전용면적으로 볼 수 있는 범위(㎡)
BBOX = (36.8, 38.4, 125.9, 127.95)   # 서울·경기·인천 대략 범위 (위도 min,max, 경도 min,max)


def in_bbox(lat, lng):
    return bool(lat and lng and BBOX[0] <= lat <= BBOX[1] and BBOX[2] <= lng <= BBOX[3])


def excl_area(txt):
    """'… 전유부분의 건물의 표시 … 철근콘크리트구조 20.7830㎡ 대지권의 …' → 20.78. 전유 표시가 없으면 None"""
    t = strip(txt)
    m = re.search(r'전유\s*부분.*?(\d+(?:\.\d+)?)\s*㎡', t)
    if m:
        v = float(m.group(1))
        if AREA_MIN <= v <= AREA_MAX: return round(v, 2)
    return None


def parse_area(row):
    """목록 응답의 면적. maxArea·minArea·pjbBuldList 는 '1동 건물 전체 층별 면적'(예: 14층 867㎡)이라
    전유면적이 아니다(법원 화면 '목록내역'과 대조 확인). 전유 표시가 있거나 ㎡ 값이 딱 하나이고 전용면적 범위일 때만 쓴다.
    나머지는 물건 상세(pgj15B)의 목록내역에서 채운다."""
    txt = ' '.join(strip(row.get(k)) for k in ('convAddr', 'pjbBuldList', 'areaList', 'buldList'))
    a = excl_area(txt)
    if a: return a
    vals = sorted({round(float(x), 2) for x in re.findall(r'(\d+(?:\.\d+)?)\s*㎡', txt)})
    if len(vals) == 1 and AREA_MIN <= vals[0] <= AREA_MAX and not re.search(r'1동의\s*건물|지하\s*\d+층|\d+층\s*[\d.]+\s*㎡.*\d+층', txt):
        return vals[0]
    return None


def _katec(x, y):
    """법원 목록의 xCordi·yCordi(KATEC, Bessel TM 중앙경선 128°) → WGS84 (lat, lng). 서울·경기·인천 범위 밖이면 None"""
    import math
    try: x = float(x); y = float(y)
    except Exception: return None
    if not (100000 < x < 700000 and 300000 < y < 800000): return None
    a = 6377397.155; f = 1 / 299.1528128; e2 = 2 * f - f * f; k0 = 0.9999
    lat0 = math.radians(38.0); lon0 = math.radians(128.0); x0, y0 = 400000.0, 600000.0
    def M(p):
        return a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * math.sin(2 * p)
                    + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * math.sin(4 * p) - (35 * e2 ** 3 / 3072) * math.sin(6 * p))
    mu = (M(lat0) + (y - y0) / k0) / (a * (1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256))
    e1 = (1 - math.sqrt(1 - e2)) / (1 + math.sqrt(1 - e2))
    p1 = mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu) + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu) + (151 * e1 ** 3 / 96) * math.sin(6 * mu)
    ep2 = e2 / (1 - e2); C1 = ep2 * math.cos(p1) ** 2; T1 = math.tan(p1) ** 2
    N1 = a / math.sqrt(1 - e2 * math.sin(p1) ** 2); R1 = a * (1 - e2) / (1 - e2 * math.sin(p1) ** 2) ** 1.5
    D = (x - x0) / (N1 * k0)
    lat = p1 - (N1 * math.tan(p1) / R1) * (D * D / 2 - (5 + 3 * T1 + 10 * C1 - 4 * C1 * C1 - 9 * ep2) * D ** 4 / 24 + (61 + 90 * T1 + 298 * C1 + 45 * T1 * T1 - 252 * ep2 - 3 * C1 * C1) * D ** 6 / 720)
    lon = lon0 + (D - (1 + 2 * T1 + C1) * D ** 3 / 6 + (5 - 2 * C1 + 28 * T1 - 3 * C1 * C1 + 8 * ep2 + 24 * T1 * T1) * D ** 5 / 120) / math.cos(p1)
    N = a / math.sqrt(1 - e2 * math.sin(lat) ** 2)   # Bessel → WGS84 (한국 3변수)
    X = N * math.cos(lat) * math.cos(lon) - 146.43; Y = N * math.cos(lat) * math.sin(lon) + 507.89; Z = N * (1 - e2) * math.sin(lat) + 681.46
    a2 = 6378137.0; f2 = 1 / 298.257223563; e22 = 2 * f2 - f2 * f2
    lon2 = math.atan2(Y, X); pp = math.hypot(X, Y); lat2 = math.atan2(Z, pp * (1 - e22))
    for _ in range(6):
        lat2 = math.atan2(Z + e22 * (a2 / math.sqrt(1 - e22 * math.sin(lat2) ** 2)) * math.sin(lat2), pp)
    la, lo = round(math.degrees(lat2), 6), round(math.degrees(lon2), 6)
    return (la, lo) if in_bbox(la, lo) else None


def coords(row):
    """wgs84Xcordi·wgs84Ycordi 는 정수로 잘려 와서(37, 126) 못 쓴다. 소수 4자리 이상 있을 때만 쓰고, 아니면 KATEC 변환"""
    def dec(v):
        s = strip(v)
        return num(s) if re.fullmatch(r'\d{2,3}\.\d{4,}', s) else None
    lat, lng = dec(row.get('wgs84Ycordi')), dec(row.get('wgs84Xcordi'))
    if in_bbox(lat, lng): return lat, lng, 'wgs'
    k = _katec(row.get('xCordi'), row.get('yCordi'))
    if k: return k[0], k[1], 'katec'
    return None, None, ''


# 법원 목록에는 행정구역 개편 전 이름·코드가 남아 있다(인천 중구 28110·동구 28140·서구 28260 → 2026-07 제물포·영종·서해·검단구,
# 화성시 41590 → 2026-02 만세·효행·병점·동탄구, 부천시 41190 → 원미·소사·오정구). 이름만으로는 새 구를 모르니 동 이름으로 고른다.
OLD_GU = {('인천', '중구'): ['28155', '28125'], ('인천', '동구'): ['28125'], ('인천', '서구'): ['28275', '28290'],
          ('경기', '화성시'): ['41591', '41593', '41595', '41597'], ('경기', '부천시'): ['41192', '41194', '41196']}
# 실거래 파일을 못 읽을 때 쓰는 동 목록(법정동). 영종구 = 옛 중구 영종·용유 지역, 검단구 = 옛 서구 검단 지역
STATIC_DONG = {'28155': {'운남동', '운서동', '운북동', '중산동', '을왕동', '남북동', '덕교동', '무의동'},
               '28290': {'마전동', '당하동', '원당동', '불로동', '대곡동', '금곡동', '오류동', '왕길동'}}
OLD_DEFAULT = {('인천', '중구'): '28125', ('인천', '서구'): '28275'}   # 위 동 목록에 없으면 나머지 구
_DONGS = {}


def _dongs(code):
    """배포 폴더의 실거래 파일(apt·offi)에 나오는 그 구의 동 이름(읍·면은 첫 낱말)"""
    if code not in _DONGS:
        out = set()
        for kind in ('apt', 'offi'):
            try:
                with open(os.path.join(SITE, 'data', 'pub', kind, code + '.json'), encoding='utf-8') as f:
                    for r in (json.load(f).get('cx') or {}).get('rows') or []:
                        if len(r) > 2 and r[2]: out.add(str(r[2]).split(' ')[0])
            except Exception:
                pass
        _DONGS[code] = out
    return _DONGS[code]


def lawd_of(sido, sigungu, sgg, dong=''):
    """시군구 이름 → 국토부 실거래가 지역코드(LAWD_CD, fetch.py 의 APT_REG). 옛 이름이면 동 이름으로 새 구 코드,
    그 밖에 이름이 다르면 코드가 목록에 있을 때만 그대로"""
    reg = _apt_reg()
    nm = re.sub(r'\s+', ' ', sigungu or '').strip()
    for c, (sd, gnm) in reg.items():
        if sd == sido and gnm == nm: return c
    for c, (sd, gnm) in reg.items():   # '고양시덕양구'처럼 띄어쓰기만 다른 경우
        if sd == sido and gnm.replace(' ', '') == nm.replace(' ', ''): return c
    key = (sido, nm.replace(' ', ''))
    cands = OLD_GU.get(key)
    if cands:
        if len(cands) == 1: return cands[0]
        d = (dong or '').strip().split(' ')[0]
        if d:
            hits = [c for c in cands if d in _dongs(c)]
            if len(hits) == 1: return hits[0]
            st = [c for c in cands if d in STATIC_DONG.get(c, ())]
            if st: return st[0]
            if hits: return hits[0]
        return OLD_DEFAULT.get(key, '')
    return sgg if sgg in reg else ''


def fix_lawd(items):
    """목록을 쓸 때마다(새로 받든 라이브 사본을 유지하든) 실거래 지역코드를 다시 맞춘다"""
    reg = _apt_reg(); n = 0
    for it in items or []:
        if not isinstance(it, dict) or (it.get('lawd') and it['lawd'] in reg): continue
        c = lawd_of(it.get('sido'), it.get('sigungu'), it.get('sgg'), it.get('dong'))
        if c and c != it.get('lawd'): it['lawd'] = c; n += 1
    left = sum(1 for it in items or [] if isinstance(it, dict) and not it.get('lawd'))
    log('lawd fixed', n, 'still empty', left)


_REG = {}
def _apt_reg():
    if not _REG:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import fetch as _f
            _REG.update(_f.APT_REG)
        except Exception as e:
            log('no APT_REG', repr(e)[:80])
    return _REG


UNIT_RE = re.compile(r'(?:[가-힣A-Za-z0-9]+동\s*)?(?:제?\s*\d+층\s*)?제?\s*\d+호')


def min_price(row):
    """최저매각가격. minmaePrice 는 직전(유찰된) 회차 값이 남아 있는 일이 많아(실측: 감정가와 같음)
    다음 공고 기일 최저가 notifyMinmaePrice1 을 먼저 쓴다 (법원 사건 화면 '최저매각가격'과 대조 확인)"""
    n1 = amt(row.get('notifyMinmaePrice1'))
    return (n1, 'notify') if n1 else (amt(row.get('minmaePrice')), 'minmae')


def parse_row(row):
    t = usage_type(row)
    if not t: return None
    appr = amt(row.get('gamevalAmt')); minp, msrc = min_price(row)
    if not appr or not minp: return None
    sido_cd = strip(row.get('srchHjguSidoCd') or row.get('daepyoSidoCd'))[:2]
    sgg = strip(row.get('srchHjguSiguCd') or row.get('daepyoSiguCd'))[:5]
    addr = ' '.join(x for x in (strip(row.get(k)) for k in ('hjguSido', 'hjguSigu', 'hjguDong', 'hjguRd', 'daepyoLotno')) if x)
    full = strip(row.get('printSt')) or strip(row.get('realSt')) or addr
    remarks = strip(row.get('mulBigo'))
    lat, lng, llsrc = coords(row)
    case = strip(row.get('srnSaNo') or row.get('printCsNo')) or strip(row.get('saNo'))
    item = strip(row.get('maemulSer')) or '1'
    court = strip(row.get('jiwonNm')); cc = strip(row.get('boCd'))
    flags = sorted({w.replace(' ', '') for w in FLAG_WORDS if w in remarks})
    sido = SIDO.get(sido_cd, strip(row.get('hjguSido'))[:2])
    sigungu = strip(row.get('hjguSigu'))
    unit = strip(row.get('buldList'))
    if not unit:
        um = UNIT_RE.search(full); unit = um.group(0) if um else ''
    return {
        'id': '%s|%s|%s' % (cc, case, item), 'pv': 2, 'type': t, 'court': court, 'courtCode': cc, 'caseNo': case, 'saNo': strip(row.get('saNo')), 'itemNo': item,
        'sido': sido, 'sidoCode': sido_cd, 'sgg': sgg, 'lawd': lawd_of(sido, sigungu, sgg, strip(row.get('hjguDong'))),
        'sigungu': sigungu, 'dong': strip(row.get('hjguDong')), 'ri': strip(row.get('hjguRd')), 'jibun': strip(row.get('daepyoLotno')),
        'gq': addr, 'addr': full, 'unit': unit[:30], 'danji': danji_name(row),
        'area': parse_area(row), 'areaSrc': 'list', 'appraisal': appr, 'minPrice': minp, 'minSrc': msrc, 'rate': round(minp * 100.0 / appr, 1),
        'flbd': amt(row.get('yuchalCnt')), 'saleDate': ymd(row.get('maeGiil')), 'salePlace': strip(row.get('maePlace')),
        'dept': strip(row.get('jpDeptNm')), 'deptTel': strip(row.get('jpDeptTelNo') or row.get('tel')),
        'bidType': strip(row.get('ipchalGbncd')), 'status': strip(row.get('mulStatcd')),
        'remarks': remarks[:400], 'flags': flags, 'lat': lat, 'lng': lng, 'llsrc': llsrc}


DEBUG_KEYS = ('gamevalAmt', 'minmaePrice', 'notifyMinmaePrice1', 'notifyMinmaePriceRate1', 'yuchalCnt', 'maeGiil', 'maemulSer', 'mokmulSer',
              'minArea', 'maxArea', 'areaList', 'pjbBuldList', 'convAddr', 'buldList', 'xCordi', 'yCordi', 'wgs84Xcordi', 'wgs84Ycordi', 'cordiLvl',
              'srchHjguSiguCd', 'daepyoSiguCd', 'hjguSigu', 'dspslUsgNm')


def debug_row(r):
    """GitHub Actions 로그용: 첫 물건의 키 목록과 숫자·면적·좌표 칸만 (이름·비고는 찍지 않음)"""
    log('row keys', ','.join(sorted(r.keys()))[:900])
    log('row vals', json.dumps({k: strip(r.get(k))[:160] for k in DEBUG_KEYS}, ensure_ascii=False)[:1500])


def parse_search(j):
    d = (j or {}).get('data') or {}
    rows = d.get('dlt_srchResult') or []
    total = amt((d.get('dma_pageInfo') or {}).get('totalCnt')) or len(rows)
    return rows, total


RSLT = {'002': '유찰'}   # 사건 화면 기일결과 코드 — 확인된 것만 (그 밖은 코드를 숨김)


def parse_case(j, item_no=''):
    """사건 단건 조회 → 그 물건의 기일내역·배당요구종기·청구금액·사건접수·개시결정·관련사건.
    dlt_rletCsGdsDtsDxdyInf 는 물건번호(dspslGdsSeq)별 행이 섞여 오므로 그 물건 것만 남긴다.
    이 응답엔 회차별 최저가가 없어 0 → 물건 상세(gdsDspslDxdyLst)에서 채운다."""
    d = (j or {}).get('data') or {}
    b = d.get('dma_csBasInf')
    if not b: return None
    out = {'caseName': strip(b.get('csNm')), 'rcpt': ymd(b.get('csRcptYmd')), 'start': ymd(b.get('csCmdcYmd')),
           'claim': amt(b.get('clmAmt')), 'hist': []}
    for r in d.get('dlt_rletCsGdsDtsDxdyInf') or []:
        seq = strip(r.get('dspslGdsSeq'))
        if item_no and seq and seq != str(item_no): continue
        dt = ymd(r.get('dxdyYmd') or r.get('dspslDxdyYmd'))
        if not dt: continue
        rc = strip(r.get('auctnDxdyRsltCd'))
        out['hist'].append([seq, dt, amt(r.get('tsLwsDspslPrc') or r.get('lwsDspslPrc')),
                            strip(r.get('auctnDxdyRsltNm') or r.get('dxdyRslt')) or RSLT.get(rc, '')])
    out['hist'].sort(key=lambda h: h[1])
    dl = d.get('dlt_dstrtDemnLstprdDts') or []
    if dl: out['claimDeadline'] = ymd(dl[0].get('dstrtDemnLstprdYmd'))
    rel = d.get('dlt_rletReltCsLst') or []
    if rel: out['related'] = [strip(r.get('userReltCsNo') or r.get('reltCsNo')) for r in rel][:5]
    txt = ' '.join(h[3] for h in out['hist'])
    out['resale'] = ('재매각' in txt) or bool(re.search(r'매각.*(대금미납|미납)', txt))
    return out


# ── 매각물건명세서·현황조사서 ──
_D = r'(\d{4})\s*[.\-년]\s*(\d{1,2})\s*[.\-월]\s*(\d{1,2})\s*[.일]?'
NONE_RE = re.compile(r'^[\s\-–]*(?:해당\s*사항\s*없음|해당\s*없음|없음)?[\s.\-–]*$')
BASE_KINDS = ['근저당권', '근저당', '저당권', '가압류', '압류', '담보가등기', '경매개시결정', '임의경매', '강제경매']


def _d(m):
    return '%s-%02d-%02d' % (m.group(1), int(m.group(2)), int(m.group(3)))


def won(s):
    """'2억5,000만원'·'200,000,000원'·'금 1억원' → 원. 없으면 0"""
    s = re.sub(r'\s', '', s or '')
    m = re.search(r'(\d+)억(?:([\d,]+)만)?', s)
    if m: return int(m.group(1)) * 100000000 + int((m.group(2) or '0').replace(',', '')) * 10000
    m = re.search(r'([\d,]+)만원', s)
    if m: return int(m.group(1).replace(',', '')) * 10000
    m = re.search(r'\d{1,3}(?:,\d{3}){1,}|\d{6,}', s)
    return int(m.group(0).replace(',', '')) if m else 0


def _none(s):
    return (not s) or bool(NONE_RE.match(s))


def base_of(txt):
    """'2019.5.3. 근저당권' → ('2019-05-03', '근저당권')"""
    m = re.search(_D, txt or '')
    if not m: return '', ''
    rest = (txt or '')[m.end():m.end() + 30].replace(' ', '')
    k = next((x for x in BASE_KINDS if x in rest), '')
    return _d(m), k


def take_keys(take_txt, surf_txt, remark):
    k = {}
    t = '' if _none(take_txt) else take_txt
    if '전세권' in t: k['jeonse'] = 1
    if '가처분' in t: k['gacheo'] = 1
    if '가등기' in t: k['gadeung'] = 1
    if '예고등기' in t: k['yego'] = 1
    if not _none(surf_txt) and '지상권' in (surf_txt + '지상권'): k['jisang'] = 1
    r = remark or ''
    if re.search(r'유치권', r) and not re.search(r'유치권\s*(?:신고\s*)?(?:없음|없다)', r): k['yuchi'] = 1
    if re.search(r'대지권\s*미등기', r): k['daeji'] = 1
    if re.search(r'토지\s*별도\s*등기|별도등기', r): k['tojib'] = 1
    if re.search(r'지분\s*매각|공유\s*지분|지분만', r + t): k['jibun'] = 1
    return k


def _seg(txt, start_pat, end_pats):
    m = re.search(start_pat, txt)
    if not m: return ''
    rest = txt[m.end():]
    cut = len(rest)
    for p in end_pats:
        e = re.search(p, rest)
        if e and e.start() < cut: cut = e.start()
    return rest[:cut].strip(' :：')


TOK = re.compile(_D + r'|미상|없음|(?<![\d.])-(?![\d])')


def parse_spec_text(txt):
    """매각물건명세서 원문 텍스트(줄바꿈 무관) → 최선순위·배당요구종기·임차인·인수 권리·지상권·비고.
    페이지의 JS parseSpec 과 같은 규칙."""
    t = re.sub(r'\s+', ' ', txt or '')
    out = {'base': '', 'baseType': '', 'deadline': '', 'ten': [], 'takeTxt': '', 'surfTxt': '', 'remark': '', 'take': {}, 'takeAmt': 0}
    m = re.search(r'최선순위\s*설정\s*(?:일자)?\s*[:：]?\s*((?:(?:토지|건물|집합건물|토지\s*및\s*건물)\s*[:：]?\s*)?' + _D + r'.{0,20})', t)
    if m: out['base'], out['baseType'] = base_of(m.group(1))
    # chk: 명세서에서 실제로 찾은 칸 — 못 찾은 칸을 '문제 없음'으로 보지 않도록 페이지가 이 값을 본다
    out['chk'] = {'base': bool(out['base']), 'take': bool(re.search(r'소멸되지\s*아니하는\s*것', t)),
                  'ten': bool(re.search(r'배당요구\s*일자|조사된\s*임차\s*내역\s*없|임차\s*내역\s*없음', t))}
    m = re.search(r'배당요구\s*종기\s*[:：]?\s*' + _D, t)
    if m: out['deadline'] = _d(m)
    # 임차인 표
    hs = [x.end() for x in re.finditer(r'배당요구\s*일자\s*\)|배당\s*요구\s*여부\s*\(?\s*배당\s*요구\s*일자\s*\)?', t)]
    end = re.search(r'<\s*비\s*고\s*>|※\s*최선순위|등기된\s*부동산에\s*관한\s*권리', t[hs[-1]:] if hs else t)
    if hs:
        sec = t[hs[-1]: hs[-1] + (end.start() if end else 1500)]
        out['ten'] = parse_tenants(sec, out['deadline'])
    out['takeTxt'] = _seg(t, r'소멸되지\s*아니하는\s*것', [r'매각에\s*따라\s*설정된\s*것으로\s*보는\s*지상권', r'비\s*고\s*란'])[:300]
    out['surfTxt'] = _seg(t, r'지상권의\s*개요', [r'비\s*고\s*란', r'주\s*1\s*[:：]'])[:300]
    out['remark'] = _seg(t, r'비\s*고\s*란', [r'주\s*1\s*[:：]', r'※\s*1\s*[:：]'])[:400]
    for k in ('takeTxt', 'surfTxt', 'remark'):
        if _none(out[k]): out[k] = ''
    out['take'] = take_keys(out['takeTxt'], out['surfTxt'], out['remark'])
    amts = sorted({won(x) for x in re.findall(r'[\d,]{7,}\s*원|\d+\s*억[\d,\s]*(?:만\s*)?원', out['takeTxt'])} - {0})
    out['takeAmt'] = sum(amts)
    return out


def _gap(a, b):
    try: return (datetime.strptime(b, '%Y-%m-%d') - datetime.strptime(a, '%Y-%m-%d')).days
    except Exception: return -1


PART_RE = re.compile(r'^(?:전부|일부|주거|주택|점포|사무실|상가|방\d*칸?|\d+층|지하\d*층?|제?\d+호|\d+동|일부\(.*?\)|[,·/]|및)$')


def part_words(s):
    """점유부분 칸에서 '전부·주거·제703호' 같은 낱말만 남긴다 (이름·기관명 등은 버림)"""
    return ' '.join(w for w in strip(s).split() if PART_RE.match(w))[:20]


def parse_tenants(sec, deadline=''):
    """'홍길동 전부 권리신고 주거 임차인 2018.3.1.~ 200,000,000 2018.03.02 2018.03.02 2025.01.15' 같은 줄 묶음 → 임차인 목록(이름은 버림)"""
    pos = [m for m in re.finditer(r'현황\s*조사|권리\s*신고', sec)]
    rows, prev_end = [], 0
    for i, m in enumerate(pos):
        pre = sec[prev_end:m.start()].strip()
        seg = sec[m.end(): pos[i + 1].start() if i + 1 < len(pos) else len(sec)]
        # 다음 줄의 '성명 점유부분'은 이 조각 끝에 붙어 있으므로 마지막 값 토큰 뒤에서 자른다
        last = None
        for x in TOK.finditer(seg): last = x
        for x in re.finditer(r'[\d,]{4,}\s*원?|\d+\s*억[\d,\s]*(?:만\s*)?원?', seg):
            if not last or x.end() > last.end(): last = x
        cut = last.end() if last else 0
        val, prev_end = seg[:cut], m.end() + cut
        name_part = pre.split(' ', 1)
        val2 = re.sub(_D + r'\s*[~∼]\s*(?:' + _D + r')?', ' ', val)   # 임대차기간 지우기
        val2 = re.sub(r'(?<=\s)(?:미상|-)\s*[~∼]\s*(?:미상|-)?', ' ', val2)
        first = TOK.search(val2)
        dep_txt = val2[:first.start()] if first else val2
        dep = won(dep_txt)
        toks = [x for x in TOK.finditer(val2)]
        dates = [(x.group(0), _d(x) if x.group(1) else '') for x in toks]
        # 앞쪽 '미상'은 보증금·차임 칸일 수 있음 → 첫 날짜를 전입일로 본다
        k0 = next((j for j, d in enumerate(dates) if d[1]), None)
        mv = dates[k0][1] if k0 is not None else ''
        after = dates[k0 + 1:] if k0 is not None else []
        fix = after[0][1] if len(after) > 0 else ''
        demd = after[1][1] if len(after) > 1 else ''
        if fix and not demd and len(after) == 1 and deadline and _gap(mv, fix) > 365 and 0 <= _gap(fix, deadline) <= 400:
            fix, demd = '', fix   # 날짜가 하나뿐이고 배당요구종기 직전이면 배당요구일로 본다
        src = '권리신고' if '권리' in m.group(0) else '현황조사'
        kind = (re.search(r'임차인|점유자|전세권자|소유자|채무자', val) or re.search(r'$', '')).group(0)
        rows.append({'who': name_part[0] if name_part and name_part[0] else '', 'part': part_words(name_part[1] if len(name_part) > 1 else ''),
                     'src': src, 'kind': kind, 'in': mv, 'fix': fix, 'dem': 'Y' if demd else ('N' if src == '권리신고' else '?'),
                     'demDate': demd, 'dep': round(dep / 10000) if dep else 0})
    # 같은 사람(현황조사 + 권리신고) 합치기 — 권리신고 값 우선
    merged = {}
    for r in rows:
        k = r['who'] or str(len(merged))
        o = merged.get(k)
        if not o: merged[k] = r; continue
        a, b = (r, o) if r['src'] == '권리신고' else (o, r)
        for f in ('in', 'fix', 'demDate', 'dep', 'part', 'kind'):
            if not a.get(f): a[f] = b.get(f)
        if a['src'] != '권리신고' and b['src'] == '권리신고': a['dem'] = b['dem']
        merged[k] = a
    out = []
    for r in merged.values():
        if r['kind'] in ('소유자', '채무자'): continue
        if not (r['in'] or r['dep']): continue
        r.pop('who', None); out.append(r)
    return out[:8]


def find_key(o, key):
    if isinstance(o, dict):
        if key in o and o[key] not in (None, ''): return o[key]
        for v in o.values():
            r = find_key(v, key)
            if r not in (None, ''): return r
    elif isinstance(o, list):
        for v in o:
            r = find_key(v, key)
            if r not in (None, ''): return r
    return None


def parse_gds(j):
    """pgj15B 물건 상세 → 명세서 요약(dspslGdsDxdyInfo: 최선순위 설정일자·인수 권리·지상권·비고) + 원문 문서 키
    + 전유면적(gdsDspslObjctLst) + 회차별 최저가(gdsDspslDxdyLst)"""
    r = ((j or {}).get('data') or {}).get('dma_result') or {}
    if not r: return {'specReady': False}
    dx = r.get('dspslGdsDxdyInfo') or {}
    extra = {}
    # 전유면적: 목적물 목록의 면적 칸·상세 문구에서 '전유부분 … ㎡'
    objs = r.get('gdsDspslObjctLst') or []
    for o in objs if isinstance(objs, list) else []:
        a = excl_area(' '.join(strip(o.get(k)) for k in ('bldDtlDts', 'objctArDts', 'rletDtlDts', 'lstDtlDts')))
        if not a:
            ar = [float(x) for x in re.findall(r'(\d+(?:\.\d+)?)\s*㎡', strip(o.get('objctArDts')))]
            if len(ar) == 1 and AREA_MIN <= ar[0] <= AREA_MAX: a = round(ar[0], 2)
        if a: extra['area'] = a; break
    if 'area' not in extra:
        a = excl_area(json.dumps(r.get('bldSdtrDtlLstAll') or '', ensure_ascii=False))
        if a: extra['area'] = a
    # 회차별 최저가
    hist = []
    for x in r.get('gdsDspslDxdyLst') or []:
        dt = ymd(x.get('dxdyYmd')); p = amt(x.get('tsLwsDspslPrc'))
        if dt and p: hist.append([dt, p, strip(x.get('auctnDxdyRsltNm') or x.get('dxdyRslt')) or RSLT.get(strip(x.get('auctnDxdyRsltCd')), '')])
    if hist: extra['phist'] = sorted(hist)
    if not dx: return {'specReady': False, 'extra': extra}
    bt = strip(dx.get('tprtyRnkHypthcStngDts') or find_key(r, 'tprtyRnkHypthcStngDts'))
    base, kind = base_of(bt)
    take_txt = strip(dx.get('ndstrcRghCtt')); surf = strip(dx.get('sprfcExstcDts'))
    rmk = ' '.join(x for x in (strip(dx.get('gdsSpcfcRmk')), strip(dx.get('dspslGdsRmk'))) if x and not _none(x))
    sp = {'base': base, 'baseType': kind, 'takeTxt': '' if _none(take_txt) else take_txt[:300],
          'surfTxt': '' if _none(surf) else surf[:300], 'remark': rmk[:400], 'src': 'api',
          # 칸이 응답에 있었는지(값이 '없음'이어도 확인한 것) — 없으면 페이지가 '명세서 확인 필요'로 표시
          'chk': {'base': bool(base), 'take': 'ndstrcRghCtt' in dx, 'ten': False}}
    sp['take'] = take_keys(sp['takeTxt'], sp['surfTxt'], sp['remark'])
    amts = sorted({won(x) for x in re.findall(r'[\d,]{7,}\s*원|\d+\s*억[\d,\s]*(?:만\s*)?원', sp['takeTxt'])} - {0})
    sp['takeAmt'] = sum(amts)
    keys = {'orv': strip(dx.get('orvParam') or find_key(r, 'orvParam')), 'ecdoc': strip(dx.get('dspslGdsSpcfcEcdocId') or find_key(r, 'dspslGdsSpcfcEcdocId'))}
    ready = bool(base or sp['takeTxt'] or sp['remark'] or keys['ecdoc'])
    return {'specReady': ready, 'spec': sp if ready else None, '_keys': keys, 'extra': extra}


def apply_extra(it, ex):
    """물건 상세에서 얻은 전유면적·회차별 최저가를 목록 값보다 우선"""
    if not ex: return
    if ex.get('area'): it['area'] = ex['area']; it['areaSrc'] = 'detail'
    ph = ex.get('phist')
    if ph:
        it['phist'] = ph
        cur = next((p for d, p, _ in ph if d == it.get('saleDate')), 0)
        if cur and cur != it['minPrice']:
            log('minPrice fix', it['caseNo'], it['itemNo'], it['minPrice'], '->', cur)
            it['minPrice'] = cur; it['minSrc'] = 'detail'; it['rate'] = round(cur * 100.0 / it['appraisal'], 1)


def parse_curst(j):
    """현황조사서 → 점유자 목록 (이름은 저장하지 않음; 배당요구·확정일자는 명세서에만 있어 '?' 로 둠)"""
    d = (j or {}).get('data') or {}
    out = []
    for t in d.get('dlt_ordTsLserLtn') or []:
        mv = ymd(t.get('mvinDtlCtt')); fix = ymd(t.get('rgstryCrtcpCfmtnCtt'))
        dep = won(strip(t.get('lesDposDts')))
        if not (mv or dep): continue
        out.append({'src': '현황조사', 'kind': '임차인', 'part': part_words(t.get('lesPartCtt')), 'use': strip(t.get('lesUsgDts'))[:10],
                    'in': mv, 'fix': fix, 'dem': '?', 'demDate': '', 'dep': round(dep / 10000) if dep else 0})
    poss = ' '.join(strip(r.get('gdsPossCtt')) for r in (d.get('dlt_ordTsRlet') or []))[:200]
    return out[:8], poss, ('dlt_ordTsLserLtn' in d)


def fetch_spec_pdf_text(cl, it, keys):
    """명세서 원문 텍스트 (법원 전자문서 뷰어 → StreamDocs). 실패하면 ('', '')"""
    if not keys.get('orv') or not keys.get('ecdoc'): return '', ''
    lg = cl.post('/pgj/pgj15B/insertDspslGdsSpecArtcWdrwInf.on', {'dma_dspslGdsSpecLog': {
        'cortOfcCd': it['courtCode'], 'csNo': it['saNo'] or it['caseNo'], 'dspslGdsSeq': int(it['itemNo']) if it['itemNo'].isdigit() else it['itemNo'],
        'orvParam': keys['orv'], 'dspslGdsSpcfcEcdocId': keys['ecdoc'], 'cortAuctnMbrsId': 'NONUSER', 'docFlag': '1', 'dspslDxdyPbancEcdocId': ''}}, 'speclog')
    info = (lg.get('data') or {}).get('dma_dspslSpcfcInfo') or {}
    url, enc = str(info.get('url') or ''), str(info.get('encParam') or '')
    if not url.startswith(ECFS + '/') or not enc: return '', ''
    import base64
    viewer = url + '?paramData=' + base64.b64encode(json.dumps({'encParam': enc, 'pspTkn': 'NA', 'pspSid': 'NA'}).encode()).decode()
    if MAX_SPEC_PDF <= 0: return '', viewer
    hh = {'Accept': 'application/json', 'Referer': viewer, 'sc-token': 'NA', 'sc-pgmid': 'SGVO201', 'sc-userid': 'NONUSER'}
    cl.raw(viewer, headers={'Accept': 'text/html'})
    cl.raw(ECFS + '/sgvo/sgvomain/selectDocVwrInf.on', {'dma_parm': {'encParam': enc, 'sidParam': 'NA'}}, hh)
    cc = it['courtCode'][1:] if it['courtCode'][:1].isalpha() else it['courtCode']
    body = {'dma_srchEdms': {'ecdocId': keys['ecdoc'], 'ecdocDtlSeq': '1', 'ecdocFileSeq': '', 'dcmevdSeq': '', 'csNo': it['saNo'] or it['caseNo'],
            'rdngLimtFileYn': '', 'extnlUserYn': 'Y', 'bubviewerYn': 'N', 'jobKind': 'JH', 'edmsUsePurpDvsCd': '', 'fileEdmsDocId': '', 'vwrSoltnDocId': '',
            'rdngLimtScopDvsCd': '06', 'pin': '', 'urlDvs': '', 'searDvs': '', 'docNm': '매각물건명세서', 'userId': 'NONUSER', 'cortCd': cc,
            'comTaskTypCd': '', 'ecdocCrtHstDvsCd': '', 'scPgmId': '', 'docuStartPageNo': '', 'docuLstPageNo': '', 'docuPageNoYn': '', 'csNoR': '', 'cortCdR': '',
            'mngrUserId': '', 'passFlag': '', 'scinMode': ''},
            'dma_header': {'SC-Userid': 'NONUSER', 'SC-Pgmid': 'SGVO201', 'SC-Token': 'NA', 'LifeSpan': '', 'SID': ''}, 'dma_downloadOtpt': {}, 'dma_downloadOtptDcmevd': {}}
    pd = json.loads(cl.raw(ECFS + '/sgvo/sgvomain/getPdf.on', body, hh)).get('data') or {}
    sid, tok = str(pd.get('streamdocsId') or ''), str(pd.get('accessToken') or '')
    if not sid or not tok or not re.fullmatch(r'[A-Za-z0-9._-]+', sid): return '', viewer
    auth = {'Authorization': 'Access-Token ' + tok, 'Accept': 'application/json, text/plain, */*', 'Referer': PVO + '/streamdocs/view/sd'}
    lines = []
    for page in range(6):   # 명세서는 보통 1~3쪽
        try:
            runs = json.loads(cl.raw(PVO + '/streamdocs/v4/documents/%s/texts/%d' % (sid, page), headers=auth, timeout=15))
        except Blocked: raise
        except Exception: break
        if not runs: break
        bands = {}
        for rn in runs:
            rc = (rn.get('rect') or [{}])[0]
            if rc.get('top') is None or rc.get('left') is None: continue
            bands.setdefault(round(rc['top'] / 3) * 3, []).append((rc['left'], rn.get('text', '')))
        for top in sorted(bands, reverse=True):
            ln = ''.join(x for _, x in sorted(bands[top])).strip()
            if ln: lines.append(ln)
    return '\n'.join(lines), viewer


def add_spec(cl, it, use_pdf):
    """한 물건의 명세서 요약·현황조사서·(가능하면) 원문 텍스트를 it 에 붙인다. 실패는 그 물건만 건너뜀"""
    g = parse_gds(cl.post('/pgj/pgj15B/selectAuctnCsSrchRslt.on', {'dma_srchGdsDtlSrch': {
        'csNo': it['saNo'] or it['caseNo'], 'cortOfcCd': it['courtCode'], 'dspslGdsSeq': it['itemNo'], 'pgmId': 'PGJ151F01'}}, 'gds'))
    it['specReady'] = g['specReady']
    apply_extra(it, g.get('extra'))
    if not g['specReady']: return
    sp = g.get('spec') or {}
    try:
        ten, poss, ten_ok = parse_curst(cl.post('/pgj/pgj15B/selectCurstExmndc.on', {'dma_srchCurstExmn': {
            'cortOfcCd': it['courtCode'], 'csNo': it['saNo'] or it['caseNo'], 'auctnInfOriginDvsCd': '2', 'ordTsCnt': ''}}, 'curst'))
        sp['ten'] = ten
        if ten_ok: sp['chk']['ten'] = True
        if poss: sp['poss'] = poss
    except Blocked: raise
    except Exception as e:
        log('curst err', it['caseNo'], repr(e)[:100])
    if use_pdf:
        try:
            txt, viewer = fetch_spec_pdf_text(cl, it, g['_keys'])
            if viewer: sp['url'] = viewer
            if txt:
                p = parse_spec_text(txt)
                for k in ('base', 'baseType', 'deadline', 'takeTxt', 'surfTxt', 'remark'):
                    if p[k]: sp[k] = p[k]
                if p['ten']: sp['ten'] = p['ten']      # 원문 표가 확정일자·배당요구까지 있어 우선
                c0 = sp.get('chk') or {}
                sp['chk'] = {k: bool(c0.get(k) or p['chk'].get(k)) for k in ('base', 'take', 'ten')}
                sp['take'] = dict(sp.get('take') or {}, **p['take'])
                if p['takeAmt']: sp['takeAmt'] = p['takeAmt']
                sp['src'] = 'pdf'
        except Blocked: raise
        except Exception as e:
            log('spec pdf err', it['caseNo'], repr(e)[:100])
    if sp.get('deadline') and not it.get('claimDeadline'): it['claimDeadline'] = sp['deadline']
    sp['at'] = NOW.strftime('%Y-%m-%d')
    it['spec'] = sp


# ── 저장·라이브 유지 ──
def write(obj):
    try: fix_lawd(obj.get('items'))
    except Exception as e: log('fix_lawd err', repr(e)[:120])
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


COLLECT_EVERY_DAYS = 3


def _age_days(upd):
    try: return (NOW.date() - datetime.strptime(str(upd)[:10], '%Y-%m-%d').date()).days
    except Exception: return 999


def keep(lv, why):
    if lv and isinstance(lv.get('items'), list):
        # 수집하지 않는 날에도 매각기일이 지난 물건은 목록에서 뺀다 (3일에 1번 수집이라 지난 물건이 남지 않게)
        td = NOW.strftime('%Y-%m-%d')
        its = [x for x in lv['items'] if not (isinstance(x, dict) and len(str(x.get('saleDate') or '')) == 10 and str(x.get('saleDate')) < td)]
        if len(its) != len(lv['items']): lv = dict(lv, items=its, count=len(its))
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
            if rows and page == 1: debug_row(rows[0])
            for r in rows:
                it = parse_row(r)
                if it and it['flbd'] == 1 and it['id'] not in items: items[it['id']] = it
            log(SIDO[sd], 'page', page, 'rows', len(rows), 'total', total, 'kept', len(items))
            if not rows or page * 50 >= total: break
            page += 1
    out = list(items.values())
    hi = sum(1 for x in out if x['rate'] >= 99)
    log('rate>=99%', hi, 'of', len(out), 'minSrc', {k: sum(1 for x in out if x['minSrc'] == k) for k in ('notify', 'minmae')},
        'area', sum(1 for x in out if x['area']), 'coords', sum(1 for x in out if x['lat']))
    return out


def main():
    lv = live()
    sample = os.environ.get('AUC_SAMPLE')
    fresh = lv and lv.get('items') and all(isinstance(x, dict) and x.get('pv') == 2 for x in lv['items'][:20])
    if not sample and not FORCE and fresh and _age_days(lv.get('updated', '')) < COLLECT_EVERY_DAYS:
        return keep(lv, 'within %d days' % COLLECT_EVERY_DAYS)   # 3일에 1번만 수집 (2026-12-30 사용자 결정, 옛 형식이면 다시)
    # 어제 받은 상세는 재사용 — 단 이번 형식(pv 2)으로 받은 것만 (옛 값은 최저가·면적·기일·명세서 칸이 틀렸음)
    old = {x['id']: x for x in (lv or {}).get('items', []) if isinstance(x, dict) and 'id' in x and x.get('pv') == 2}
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
                cd = parse_case(c, it['itemNo'])
                if cd: it.update(cd)
            g = s.get('gds', {}).get(it['id'])           # {"id": pgj15B 응답}
            if g:
                gg = parse_gds(g); it['specReady'] = gg['specReady']; apply_extra(it, gg.get('extra'))
                if gg.get('spec'): it['spec'] = gg['spec']
            cu = s.get('curst', {}).get(it['id'])        # {"id": 현황조사서 응답}
            if cu and it.get('spec') is not None:
                ten, poss, ten_ok = parse_curst(cu); it['spec']['ten'] = ten
                if ten_ok: it['spec']['chk']['ten'] = True
                if poss: it['spec']['poss'] = poss
            tx = s.get('spectext', {}).get(it['id'])     # {"id": 명세서 원문 텍스트}
            if tx:
                p = parse_spec_text(tx); sp = it.get('spec') or {}
                for k in ('base', 'baseType', 'deadline', 'takeTxt', 'surfTxt', 'remark', 'ten', 'take', 'takeAmt'):
                    if p[k]: sp[k] = p[k]
                c0 = sp.get('chk') or {}
                sp['chk'] = {k: bool(c0.get(k) or p['chk'].get(k)) for k in ('base', 'take', 'ten')}
                sp['src'] = 'pdf'; sp['at'] = NOW.strftime('%Y-%m-%d'); it['spec'] = sp; it['specReady'] = True
        return finish(items, 'sample')
    cl = Client(max_calls=40 + MAX_DETAIL + MAX_SPEC * 3 + MAX_SPEC_PDF * 8)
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
    n = 0; case_cache = {}
    for it in items:
        o = old.get(it['id'])
        if o:   # 물건 상세에서 얻은 전유면적·회차별 최저가
            apply_extra(it, {'area': o.get('area') if o.get('areaSrc') == 'detail' else None, 'phist': o.get('phist')})
        if o and o.get('hist') is not None:
            for k in ('caseName', 'rcpt', 'start', 'claim', 'hist', 'claimDeadline', 'related', 'resale'):
                if k in o: it[k] = o[k]
            continue
        ck = it['courtCode'] + '|' + it['caseNo']
        if ck not in case_cache and (n >= MAX_DETAIL or time.time() - T0 > TIME_BUDGET): continue
        try:
            if ck not in case_cache:   # 물건번호만 다른 같은 사건은 한 번만 부른다
                case_cache[ck] = cl.post('/pgj/pgj15A/selectAuctnCsSrchRslt.on', {'dma_srchCsDtlInf': {'cortOfcCd': it['courtCode'], 'csNo': it['caseNo']}}, 'case'); n += 1
            cd = parse_case(case_cache[ck], it['itemNo'])
            if cd: it.update(cd)
        except Blocked as e:
            log('BLOCKED at case', e, 'stop details'); break
        except Exception as e:
            log('case err', it['caseNo'], repr(e)[:120])
    log('details', n)
    # 매각물건명세서 요약·현황조사서 (매각기일 약 1주 전부터 공개) — 매각기일 가까운 것부터, 받은 것은 재사용
    ns = npdf = 0
    for it in items:
        o = old.get(it['id'])
        if o and o.get('spec') and o['spec'].get('chk') and (o['spec'].get('src') == 'pdf' or npdf >= MAX_SPEC_PDF):
            it['spec'] = o['spec']; it['specReady'] = True; continue
        if ns >= MAX_SPEC or time.time() - T0 > SPEC_BUDGET:
            if o and o.get('spec'): it['spec'] = o['spec']; it['specReady'] = True
            continue
        try:
            use_pdf = npdf < MAX_SPEC_PDF
            add_spec(cl, it, use_pdf); ns += 1
            if use_pdf and it.get('specReady'): npdf += 1   # 원문 시도 횟수
        except Blocked as e:
            log('BLOCKED at spec', e, 'stop spec'); break
        except Exception as e:
            log('spec err', it['caseNo'], repr(e)[:120])
            if o and o.get('spec'): it['spec'] = o['spec']; it['specReady'] = True
    log('spec', ns, 'pdf tried', npdf, 'pdf ok', sum(1 for x in items if (x.get('spec') or {}).get('src') == 'pdf'), 'ready', sum(1 for x in items if x.get('spec')))
    finish(items, 'ok')


# ── 매각결과(실제 낙찰) → 낙찰가율 표 /data/pub/auction/rates.json ──
# 화면: 경매물건 > 매각결과검색 (PGJ158M01 → PGJ158M02). 요청은 물건상세검색과 같은 본문 모양(statNum 3)으로
#   POST /pgj/pgjsearch/selectDspslSchdRsltSrch.on  {dma_pageInfo, dma_srchGdsDtlSrchInfo}
# 법원은 매각기일 다음날부터 7일 동안만 그 기일의 결과를 보여 준다 → 매일 받은 결과를 sales.json 에 쌓아(최근 183일) 표를 만든다.
SALES_LIVE = 'https://honglife.co.kr/data/pub/auction/sales.json'
RATES_LIVE = 'https://honglife.co.kr/data/pub/auction/rates.json'
SALE_DAYS = 183
SALE_PAGES = int(os.environ.get('AUC_SALE_PAGES', '30') or 30)
MIN_N = 5
REF['sale'] = '/pgj/index.on?w2xPath=/pgj/ui/pgj100/PGJ158M00.xml'
EXTRA['sale'] = {'submissionid': 'mf_wfm_mainFrame_sbm_selectDspslRsltSrch', 'sc-userid': 'SYSTEM'}


def sale_body(sido, page, size=50):
    """매각결과검색 화면(PGJ158M01)이 넘기는 srchInfo 와 같은 키. 소재지(지번)=시도, 용도 대분류=건물, 매각결과=전체(매각가로 걸러냄)"""
    return {
        'dma_pageInfo': {'pageNo': page, 'pageSize': size, 'bfPageNo': '', 'startRowNo': '', 'totalCnt': '', 'totalYn': 'Y', 'groupTotalCount': ''},
        'dma_srchGdsDtlSrchInfo': {
            'pgmId': 'PGJ158M01', 'statNum': '3', 'cortStDvs': '2', 'cortOfcCd': '', 'jdbnCd': '', 'csNo': '',
            'rprsAdongSdCd': sido, 'rprsAdongSggCd': '', 'rprsAdongEmdCd': '', 'rdnmSdCd': '', 'rdnmSggCd': '', 'consonant': '', 'rdnmNo': '',
            'auctnGdsStatCd': '', 'lclDspslGdsLstUsgCd': '20000', 'mclDspslGdsLstUsgCd': '', 'sclDspslGdsLstUsgCd': '',
            'dspslAmtMin': '', 'dspslAmtMax': '', 'aeeEvlAmtMin': '', 'aeeEvlAmtMax': '', 'flbdNcntMin': '', 'flbdNcntMax': '', 'lafjOrderBy': ''}}


def parse_sale(row):
    """매각결과 한 줄 → {id,t,sd,sg,ap,sold,mn,d,f} (주소·이름은 저장하지 않음). 매각가가 없으면(유찰 등) None"""
    t = usage_type(row)
    if not t: return None
    ap = amt(row.get('gamevalAmt')); sold = amt(row.get('maeAmt'))
    if not ap or not sold: return None
    r = sold / ap
    if not (0.2 <= r <= 3.0): return None          # 지분·일괄매각 오류값 등
    remarks = strip(row.get('mulBigo'))
    if re.search(r'지분\s*매각|공유\s*지분|지분만', remarks): return None   # 지분 매각은 낙찰가율이 크게 낮아 표를 흐림
    sd_cd = strip(row.get('srchHjguSidoCd') or row.get('daepyoSidoCd'))[:2]
    sd = SIDO.get(sd_cd, strip(row.get('hjguSido'))[:2])
    if sd not in ('서울', '경기', '인천'): return None
    mn = amt(row.get('minmaePrice'))
    f = row.get('yuchalCnt')
    f = amt(f) if strip(f) != '' else None
    if f is None and mn:   # 유찰횟수 칸이 비면 최저가율로 추정 (20%·30% 저감)
        q = mn / ap
        import math
        f = 0 if q > 0.97 else max(1, min(5, round(math.log(q) / math.log(0.7 if sd == '인천' else 0.8))))
    d = ymd(row.get('maeGiil'))
    if not d: return None
    case = strip(row.get('srnSaNo') or row.get('printCsNo')) or strip(row.get('saNo'))
    return {'id': '%s|%s|%s' % (strip(row.get('boCd')), case, strip(row.get('maemulSer')) or '1'), 't': t, 'sd': sd,
            'sg': strip(row.get('hjguSigu')), 'ap': ap, 'sold': sold, 'mn': mn, 'd': d, 'f': f or 0}


def _q(v, p):
    """정렬된 v 의 p 분위수(선형 보간)"""
    if not v: return None
    k = (len(v) - 1) * p; lo = int(k); hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def _stat(rs):
    v = sorted(round(s['sold'] * 100.0 / s['ap'], 1) for s in rs)
    return {'n': len(v), 'med': round(_q(v, .5), 1), 'p25': round(_q(v, .25), 1), 'p75': round(_q(v, .75), 1)}


def fb(f):
    return '0' if f <= 0 else '1' if f == 1 else '2'   # 유찰 0회·1회·2회 이상


def build_rates(sales):
    """시군구×용도×유찰(0/1/2+) → 중앙값·건수·25~75%. 시도×용도×유찰·수도권×용도×유찰도 같이(페이지가 5건 미만이면 위로 올려 씀).
    월별 추이는 시도×용도(유찰 구분 없이)."""
    g = {'sgg': {}, 'sido': {}, 'cap': {}}
    for s in sales:
        b = fb(s['f'])
        g['sgg'].setdefault('|'.join((s['sd'], s['sg'], s['t'], b)), []).append(s)
        g['sido'].setdefault('|'.join((s['sd'], s['t'], b)), []).append(s)
        g['cap'].setdefault('|'.join((s['t'], b)), []).append(s)
    out = {k: {kk: _stat(v) for kk, v in d.items()} for k, d in g.items()}
    tr = {}
    for s in sales:
        tr.setdefault(s['sd'] + '|' + s['t'], {}).setdefault(s['d'][:7], []).append(s)
    out['trend'] = {k: [dict(m=m, **_stat(v)) for m, v in sorted(d.items())] for k, d in tr.items()}
    ds = sorted(s['d'] for s in sales)
    out.update({'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'n': len(sales), 'from': ds[0] if ds else '', 'to': ds[-1] if ds else '',
                'minN': MIN_N, 'source': '법원경매정보 매각결과검색(매각된 물건의 감정가·매각가)',
                'def': '낙찰가율 = 매각가 ÷ 감정가. 유찰 = 그 매각기일 전까지 유찰된 횟수'})
    return out


def fetch_json(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'HongLifeTools/1.0 (+https://honglife.co.kr)'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as e:
        log('no live', url.rsplit('/', 1)[-1], repr(e)[:100]); return None


def write_named(name, obj):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))


def rates_log(r):
    log('rates: sales', r['n'], r['from'], '~', r['to'])
    for k in sorted(r['sido']):
        x = r['sido'][k]; log('  sido', k, 'n', x['n'], 'med', x['med'], '(%s~%s)' % (x['p25'], x['p75']))
    top = sorted(r['sgg'].items(), key=lambda kv: -kv[1]['n'])[:12]
    for k, x in top:
        log('  sgg', k, 'n', x['n'], 'med', x['med'], '(%s~%s)' % (x['p25'], x['p75']))


def sales_main():
    live_s = fetch_json(SALES_LIVE); live_r = fetch_json(RATES_LIVE)
    old = [x for x in ((live_s or {}).get('sales') or []) if isinstance(x, dict) and x.get('ap') and x.get('sold')]
    def keep_live(why):
        if live_s: write_named('sales.json', live_s)
        if live_r: write_named('rates.json', live_r)
        log('sales kept live', why, len(old))
    sample = os.environ.get('AUC_SAMPLE')
    new = []
    if sample:
        s = json.load(open(sample, encoding='utf-8'))
        for j in s.get('sales', []):
            new += [x for x in (parse_sale(r) for r in parse_search(j)[0]) if x]
        if not s.get('sales') and not old: return keep_live('sample has no sales')
    else:
        if not FORCE and live_r and str(live_r.get('updated', ''))[:10] == NOW.strftime('%Y-%m-%d'):
            return keep_live('already today')
        cl = Client(max_calls=SALE_PAGES * 3 + 6)
        try:
            for sd in SIDO:
                page = 1; got = 0
                while page <= SALE_PAGES:
                    rows, total = parse_search(cl.post('/pgj/pgjsearch/selectDspslSchdRsltSrch.on', sale_body(sd, page), 'sale'))
                    if rows and page == 1:
                        log('sale row keys', ','.join(sorted(rows[0].keys()))[:600])
                        log('sale row vals', json.dumps({k: strip(rows[0].get(k))[:40] for k in ('gamevalAmt', 'maeAmt', 'minmaePrice', 'yuchalCnt', 'maeGiil', 'mulStatcd', 'dspslUsgNm', 'hjguSigu')}, ensure_ascii=False))
                    ps = [x for x in (parse_sale(r) for r in rows) if x]; new += ps; got += len(ps)
                    log(SIDO[sd], 'sale page', page, 'rows', len(rows), 'total', total, 'apt/ofc sold', got)
                    if not rows or page * 50 >= total: break
                    page += 1
        except Blocked as e:
            log('BLOCKED at sales', e)
        except Exception as e:
            log('sales FAILED', repr(e)[:200])
        if not new:
            return keep_live('no new sales')
    cut = (NOW - timedelta(days=SALE_DAYS)).strftime('%Y-%m-%d')
    allm = {}
    for x in old + new:
        allm[x['id'] + '|' + x['d']] = x          # 같은 물건·같은 기일은 하나
    sales = sorted((x for x in allm.values() if x['d'] >= cut), key=lambda x: x['d'])
    log('sales new', len(new), 'old', len(old), 'kept', len(sales))
    r = build_rates(sales)
    write_named('sales.json', {'updated': NOW.strftime('%Y-%m-%d %H:%M'), 'source': r['source'], 'days': SALE_DAYS, 'sales': sales})
    write_named('rates.json', r)
    rates_log(r)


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
    try:   # 매각결과·낙찰가율 표 — 목록과 따로, 실패해도 라이브 사본 유지
        sales_main()
    except Exception as e:
        log('sales exception', repr(e)[:300])
        try:
            for nm, u in (('sales.json', SALES_LIVE), ('rates.json', RATES_LIVE)):
                j = fetch_json(u)
                if j: write_named(nm, j)
        except Exception: pass
