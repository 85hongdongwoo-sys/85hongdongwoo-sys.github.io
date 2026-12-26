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
- 공개 목록만, 하루 1번, 요청 사이 2.5~3.5초. 차단 신호(data.ipcheck=false·'차단')가 오면 바로 멈추고 재시도하지 않는다.
- 실패하면 라이브 사본(https://honglife.co.kr/data/pub/auction/list.json) 유지, 그것도 없으면 빈 목록.
- 표준 라이브러리만 사용 (urllib, http.cookiejar).
환경변수: AUC_FORCE=1 (오늘 이미 받았어도 다시), AUC_MAX_DETAIL (사건 조회 최대 건수, 기본 120),
          AUC_MAX_SPEC (명세서·현황조사서 조회 최대 물건 수, 기본 60), AUC_SPEC_PDF (명세서 원문 텍스트까지 받을 최대 수, 기본 20, 0=끔)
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
        rows.append({'who': name_part[0] if name_part and name_part[0] else '', 'part': (name_part[1] if len(name_part) > 1 else '')[:20],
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
    """pgj15B 물건 상세 → 명세서 요약(최선순위 설정일자·인수 권리·지상권·비고) + 원문 문서 키"""
    r = ((j or {}).get('data') or {}).get('dma_result') or {}
    if not r: return {'specReady': False}
    bt = strip(find_key(r, 'tprtyRnkHypthcStngDts'))
    base, kind = base_of(bt)
    take_txt = strip(find_key(r, 'ndstrcRghCtt')); surf = strip(find_key(r, 'sprfcExstcDts'))
    rmk = strip(find_key(r, 'dspslGdsRmk'))
    sp = {'base': base, 'baseType': kind, 'takeTxt': '' if _none(take_txt) else take_txt[:300],
          'surfTxt': '' if _none(surf) else surf[:300], 'remark': '' if _none(rmk) else rmk[:400], 'src': 'api'}
    sp['take'] = take_keys(sp['takeTxt'], sp['surfTxt'], sp['remark'])
    amts = sorted({won(x) for x in re.findall(r'[\d,]{7,}\s*원|\d+\s*억[\d,\s]*(?:만\s*)?원', sp['takeTxt'])} - {0})
    sp['takeAmt'] = sum(amts)
    dx = r.get('dspslGdsDxdyInfo') or {}
    keys = {'orv': strip(dx.get('orvParam') or find_key(r, 'orvParam')), 'ecdoc': strip(dx.get('dspslGdsSpcfcEcdocId') or find_key(r, 'dspslGdsSpcfcEcdocId'))}
    ready = bool(base or sp['takeTxt'] or sp['remark'] or keys['ecdoc'])
    return {'specReady': ready, 'spec': sp if ready else None, '_keys': keys}


def parse_curst(j):
    """현황조사서 → 점유자 목록 (이름은 저장하지 않음; 배당요구·확정일자는 명세서에만 있어 '?' 로 둠)"""
    d = (j or {}).get('data') or {}
    out = []
    for t in d.get('dlt_ordTsLserLtn') or []:
        mv = ymd(t.get('mvinDtlCtt')); fix = ymd(t.get('rgstryCrtcpCfmtnCtt'))
        dep = won(strip(t.get('lesDposDts')))
        if not (mv or dep): continue
        out.append({'src': '현황조사', 'kind': '임차인', 'part': strip(t.get('lesPartCtt'))[:20], 'use': strip(t.get('lesUsgDts'))[:10],
                    'in': mv, 'fix': fix, 'dem': '?', 'demDate': '', 'dep': round(dep / 10000) if dep else 0})
    poss = ' '.join(strip(r.get('gdsPossCtt')) for r in (d.get('dlt_ordTsRlet') or []))[:200]
    return out[:8], poss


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
    if not g['specReady']: return
    sp = g.get('spec') or {}
    try:
        ten, poss = parse_curst(cl.post('/pgj/pgj15B/selectCurstExmndc.on', {'dma_srchCurstExmn': {
            'cortOfcCd': it['courtCode'], 'csNo': it['saNo'] or it['caseNo'], 'auctnInfOriginDvsCd': '2', 'ordTsCnt': ''}}, 'curst'))
        sp['ten'] = ten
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
            g = s.get('gds', {}).get(it['id'])           # {"id": pgj15B 응답}
            if g:
                gg = parse_gds(g); it['specReady'] = gg['specReady']
                if gg.get('spec'): it['spec'] = gg['spec']
            cu = s.get('curst', {}).get(it['id'])        # {"id": 현황조사서 응답}
            if cu and it.get('spec') is not None:
                ten, poss = parse_curst(cu); it['spec']['ten'] = ten
                if poss: it['spec']['poss'] = poss
            tx = s.get('spectext', {}).get(it['id'])     # {"id": 명세서 원문 텍스트}
            if tx:
                p = parse_spec_text(tx); sp = it.get('spec') or {}
                for k in ('base', 'baseType', 'deadline', 'takeTxt', 'surfTxt', 'remark', 'ten', 'take', 'takeAmt'):
                    if p[k]: sp[k] = p[k]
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
    # 매각물건명세서 요약·현황조사서 (매각기일 약 1주 전부터 공개) — 매각기일 가까운 것부터, 받은 것은 재사용
    ns = npdf = 0
    for it in items:
        o = old.get(it['id'])
        if o and o.get('spec') and (o['spec'].get('src') == 'pdf' or npdf >= MAX_SPEC_PDF):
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
