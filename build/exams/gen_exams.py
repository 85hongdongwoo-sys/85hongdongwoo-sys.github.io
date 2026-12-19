"""입시·시험: 수능·모의평가 기출 페이지 생성 (배포 때 실행, build/exams/data/kice.json 기반).
- /ipsi/gichul/               기출 전체 허브 (학년도 목록, 많이 본 기출, 실전 타이머)
- /ipsi/gichul/suneung-YYYY.html  학년도별: 수능 + 6월·9월 모의평가, 과목별 공식 PDF 링크
- /ipsi/ 허브를 '입시·시험'으로 바꾸고 시험별 섹션 추가, 사이트 분류 이름 '입시' → '입시·시험'
파일은 우리 서버에 두지 않고 평가원 공식 다운로드 주소로만 연결한다.
사용: python3 build/exams/gen_exams.py _site"""
import html, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import suneung_layout as LY

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
HERE = os.path.dirname(os.path.abspath(__file__))
K = json.load(open(os.path.join(HERE, 'data', 'kice.json'), encoding='utf-8'))
SITE = 'https://honglife.co.kr'
DL0 = 'https://www.suneung.re.kr/boardCnts/fileDown.do?fileSeq='
try:
    SNHOST = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'sn_hosted.json'))))
except Exception:
    SNHOST = set()
# 평가원이 문제지를 zip 으로만 올린 행: zip 안 PDF를 gichul-gong5 에 올린 것 (build/exams/host_sn_zips.py 가 만듦)
#   sn_hosted2.json {파일키(zipSeq 또는 zipSeq_na·_ans …): 경로}, sn_zip.json {zipSeq: [{key, kind, var, label}, ...]}
try:
    SNHOST2 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'sn_hosted2.json'), encoding='utf-8'))
except Exception:
    SNHOST2 = {}
try:
    SNZIP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'sn_zip.json'), encoding='utf-8'))
except Exception:
    SNZIP = {}
# zip 안에 HWP만 있던 회차를 PDF로 바꿔 올린 파일 (build/exams/host_sn_hwp.py)
SNHWP = {e['key'] for v in SNZIP.values() for e in v if e.get('hwp')}


class _DL(str):
    def __add__(self, seq):
        if seq in SNHOST2:
            return SNHOST2[seq]
        return ('/gichul-gong4/sn/%s.pdf' % seq) if seq in SNHOST else DL0 + seq


DL = _DL('')


def _jload(name):
    try:
        return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', name), encoding='utf-8'))
    except Exception:
        return {}


# 평가원 공식 정답표에서 뽑은 문제지별 정답·배점 (build/exams/extract_sn_keys.py 가 만듦)
SNKEY, SNPTS, SNMETA = _jload('sn_keys.json'), _jload('sn_pts.json'), _jload('sn_keys_meta.json')
BOARD = {'su': 'https://www.suneung.re.kr/boardCnts/list.do?boardID=1500234&m=0403&s=suneung',
         'mo': 'https://www.suneung.re.kr/boardCnts/list.do?boardID=1500236&m=0403&s=suneung'}
CHECKED = K.get('checked', '')
try:
    G = json.load(open(os.path.join(HERE, 'data', 'csat_grades.json'), encoding='utf-8'))
except Exception:
    G = {}
E = html.escape


def fmt_date(d):
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', d or '')
    return f'{int(m.group(1))}년 {int(m.group(2))}월 {int(m.group(3))}일' if m else ''


def man(n):
    return f'{n / 10000:.1f}만'.replace('.0만', '만') if n >= 10000 else f'{n:,}'


# ── 템플릿: 기존 페이지의 머리·바닥을 그대로 쓴다
TPL = open(os.path.join(root, 'ipsi', 'pyeonip-2027.html'), encoding='utf-8').read()
HEAD = TPL[:TPL.find('</head>')]
HEAD = re.sub(r'<script type="application/ld\+json">.*?</script>', '', HEAD, flags=re.S)
BODY_TOP = TPL[TPL.find('</head>'):TPL.find('<main')]
FOOT = TPL[TPL.find('<footer', TPL.find('</main>')):]

CSS = ('<style id="gc-css">'
       '.gc-ans{background:#F4F4FA;border:1px solid #E1E3F2;border-radius:12px;padding:12px 14px;margin:12px 0 0;line-height:1.65;font-size:14.5px}'
       '.qg{border:1px solid var(--line-s,#E3E7EE);border-radius:12px;margin:0 0 8px;background:#fff}'
       '.qg summary{cursor:pointer;padding:12px 14px;font-weight:700;color:var(--head,#111);font-size:15px;list-style-position:inside}'
       '.qg summary em{font-style:normal;font-weight:400;font-size:12.5px;color:var(--muted,#5B6B82);margin-left:4px}'
       '.qa{list-style:none;margin:0;padding:0 10px 8px}'
       '.qa li{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:9px 4px;border-top:1px solid var(--line-s,#E3E7EE)}'
       '.qa li>div{min-width:0}.qa li b{font-size:14.5px;color:var(--head,#111);word-break:keep-all}'
       '.qa li small{display:block;font-size:12px;color:var(--muted,#5B6B82);margin-top:2px}'
       '.ql{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end;flex:0 1 auto}'
       '.ql a{display:inline-block;padding:5px 9px;border-radius:7px;background:#ECEDF4;color:#3E4260;border:1px solid #D6D8E5;font-size:12.5px;font-weight:600;text-decoration:none;white-space:nowrap}'
       '.ql a.a{background:#EEEDF7;color:#4A4380}.ql a.l{background:#F3F4F8;color:#4D5480}'
       '.gy{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;list-style:none;margin:0;padding:0}'
       '.gy a{display:block;padding:12px;border:1px solid var(--line-s,#E3E7EE);border-radius:12px;text-decoration:none;color:inherit;background:#fff}'
       '.gy a b{display:block;font-size:16px;font-weight:700;color:var(--head,#111)}.gy a span{font-size:12.5px;color:var(--muted,#5B6B82);word-break:keep-all}'
       '.gc-t{width:100%;border-collapse:collapse;font-size:14px}.gc-t th,.gc-t td{padding:8px 6px;border-bottom:1px solid var(--line-s,#E3E7EE);text-align:left;vertical-align:top}'
       '.gc-t th{white-space:nowrap;color:var(--muted,#5B6B82);font-weight:600}.gc-t a{color:#3E4290}.gc-t td.n{text-align:right;white-space:nowrap}'
       '.gd{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;margin:0 0 6px}'
       '.gd>div{border:1px solid var(--line-s,#E3E7EE);border-radius:12px;padding:8px 10px;background:#fff;min-width:0}'
       '.gd h3{margin:2px 0 6px;font-size:15px;color:var(--head,#111)}'
       '.gt{width:100%;border-collapse:collapse;font-size:13.5px;font-variant-numeric:tabular-nums}.gt th,.gt td{padding:5px 4px;border-bottom:1px solid var(--line-s,#E3E7EE);text-align:right;white-space:nowrap}'
       '.gt th:first-child,.gt td:first-child{text-align:left}.gt thead th{color:var(--muted,#5B6B82);font-weight:700;font-size:12.5px}.gt td.c{font-weight:700;color:#4A4FB8}'
       '.gw{overflow-x:auto;-webkit-overflow-scrolling:touch}.gw .gt td:first-child{white-space:normal;word-break:keep-all;min-width:84px}'
       '.tm{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:8px;margin:0 0 12px}'
       '.tm button{padding:10px 8px;border:1px solid var(--line-s,#E3E7EE);border-radius:10px;background:#fff;font:inherit;font-size:14px;cursor:pointer}'
       '.tm button[aria-pressed=true]{background:#5E6286;color:#fff;border-color:#5E6286}'
       '.tm-o{text-align:center;padding:16px;border-radius:14px;background:#F6F6FB;border:1px solid var(--line-s,#E3E7EE)}'
       '.tm-o b{display:block;font-size:44px;font-weight:600;font-variant-numeric:tabular-nums;letter-spacing:1px;color:#1B1E3A}'
       '.tm-o span{font-size:13px;color:var(--muted,#5B6B82)}.tm-c{display:flex;gap:8px;justify-content:center;margin-top:10px}'
       '.tm-c button{padding:8px 16px;border-radius:10px;border:1px solid #5E6286;background:#5E6286;color:#fff;font:inherit;font-size:14px;font-weight:600;cursor:pointer}'
       '.tm-c button+button{background:#ECEDF4;color:#3E4260;border-color:#D6D8E5}'
       '.gc-nav{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap}.gc-nav a{font-weight:700}'
       '.gc-src{font-size:12.5px;color:var(--muted,#5B6B82);line-height:1.6}'
       '@media(max-width:640px){.qa li{flex-direction:column;align-items:stretch}.ql{justify-content:flex-start}.tm-o b{font-size:38px}'
       '.gc-t{font-size:13px}}'
       '</style>')

# 현행 수능 시간표 (평가원 시행 기본계획 기준, 2027학년도)
TIMER = [('국어', 80), ('수학', 100), ('영어', 70), ('한국사', 30), ('탐구 1과목', 30), ('탐구 2과목', 30), ('제2외국어/한문', 40)]
TIMER_HTML = ('<section class="card" id="timer"><h2>실전 타이머 (수능 시간표 그대로)</h2>'
              '<p class="gc-src" style="margin:0 0 10px">과목을 고르고 시작을 누르면 실제 수능 시험 시간만큼 거꾸로 세요. 끝나면 소리와 진동으로 알려요. 화면을 닫아도 시작한 시각 기준으로 다시 맞춰져요.</p>'
              '<div class="tm" role="group" aria-label="과목">' +
              ''.join(f'<button type="button" data-m="{m}" aria-pressed="{"true" if i == 0 else "false"}">{n}<br><small>{m}분</small></button>' for i, (n, m) in enumerate(TIMER)) +
              '</div><div class="tm-o"><b id="tmv">80:00</b><span id="tml">국어 · 80분</span></div>'
              '<div class="tm-c"><button type="button" id="tms">시작</button><button type="button" id="tmr">처음으로</button></div></section>')
TIMER_JS = r'''<script>(function(){var bs=[].slice.call(document.querySelectorAll('.tm button')),v=document.getElementById('tmv'),l=document.getElementById('tml'),s=document.getElementById('tms'),r=document.getElementById('tmr');if(!v)return;
var K='hl-exam-timer',min=80,name='국어',end=0,left=80*60,t=null;
function p(n){return(n<10?'0':'')+n}function show(x){x=Math.max(0,Math.round(x));v.textContent=(x>=3600?Math.floor(x/3600)+':'+p(Math.floor(x%3600/60)):p(Math.floor(x/60)))+':'+p(x%60);}
function save(){try{localStorage.setItem(K,JSON.stringify({min:min,name:name,end:end,left:left}))}catch(e){}}
function beep(){try{var c=new(window.AudioContext||window.webkitAudioContext)(),o=c.createOscillator();o.connect(c.destination);o.frequency.value=880;o.start();setTimeout(function(){o.stop()},900)}catch(e){}try{navigator.vibrate&&navigator.vibrate([300,150,300])}catch(e){}}
function tick(){var x=(end-Date.now())/1000;show(x);if(x<=0){clearInterval(t);t=null;end=0;left=0;s.textContent='시작';l.textContent=name+' · 시간 종료';beep();save();}}
function pick(b){bs.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});min=+b.dataset.m;name=b.childNodes[0].textContent;stop();left=min*60;show(left);l.textContent=name+' · '+min+'분';save();}
function stop(){if(t){clearInterval(t);t=null}if(end){left=(end-Date.now())/1000;end=0}s.textContent=left<min*60&&left>0?'이어서':'시작';}
bs.forEach(function(b){b.addEventListener('click',function(){pick(b)})});
s.addEventListener('click',function(){if(t){stop();save();return}if(left<=0)left=min*60;end=Date.now()+left*1000;t=setInterval(tick,250);tick();s.textContent='멈춤';save();});
r.addEventListener('click',function(){stop();left=min*60;show(left);s.textContent='시작';l.textContent=name+' · '+min+'분';save();});
try{var o=JSON.parse(localStorage.getItem(K)||'null');if(o){bs.forEach(function(b){if(+b.dataset.m===o.min&&b.childNodes[0].textContent===o.name)pick(b)});if(o.end&&o.end>Date.now()){end=o.end;t=setInterval(tick,250);tick();s.textContent='멈춤';}else if(o.left>0&&o.left<o.min*60){left=o.left;show(left);s.textContent='이어서';}}}catch(e){}
})();</script>'''

# 과목별 OMR 설정(문항수·선택지·제한시간). 탐구/제2외국어는 묶음 PDF라 문항수는 비움(사용자가 과목 보고 지정)
def omr_preset(area):
    a = area or ''
    if a.startswith(('국어', '언어')):
        return (45, 5, 80)
    if a.startswith(('수학', '수리')):
        return (30, 5, 100)
    if a.startswith(('영어', '외국어')):
        return (45, 5, 70)
    if a.startswith('한국사'):
        return (20, 5, 30)
    return (None, 5, None)

# gichul 페이지에 '풀기'로 펼쳐지는 OMR 도크(그 자리에서 채점). 과거 연도 PDF는 정부 사이트 제한으로
# 자동 임베드가 안 되므로 pdf는 넘기지 않고, 도크 안 '📄 PDF 열기'로 받은 파일을 열어 푸는 흐름.
OMR_DOCK = ('<section class="card omr-dock" id="omr-dock" hidden><style>'
            '.omr-dock{padding:10px 12px}.omr-dock-bar{display:flex;align-items:center;gap:10px;margin-bottom:8px}'
            '.omr-dock-bar b{font-size:16px}.omr-dock-bar .btn{margin-left:auto}'
            '#omr-dock-frame{width:100%;height:88vh;border:1px solid #D9DDE3;border-radius:12px;background:#fff;display:block}'
            '@media(max-width:820px){#omr-dock-frame{height:150vh}}a.omr-solve{cursor:pointer}</style>'
            '<div class="omr-dock-bar"><b>⏱ 문제 풀고 채점</b><button class="btn" id="omr-dock-x" type="button">닫기 ✕</button></div>'
            '<p class="gc-src" style="margin:0 0 8px">받은 문제 PDF를 도크 안 <b>📄 PDF 열기</b>로 열면 왼쪽에 문제, 오른쪽에서 바로 풀고 채점돼요.</p>'
            '<iframe id="omr-dock-frame" title="OMR 풀기" loading="lazy"></iframe></section>')
OMR_DOCK_JS = ('<script>(function(){var d=document.getElementById("omr-dock");if(!d)return;var fr=document.getElementById("omr-dock-frame");'
               'document.querySelectorAll(".omr-solve").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();'
               'var p=new URLSearchParams();p.set("embed","1");["pdf","n","c","t","name","key","sa","pts"].forEach(function(k){if(a.dataset[k])p.set(k,a.dataset[k]);});'
               'fr.src="/ipsi/omr.html?"+p.toString();d.hidden=false;d.scrollIntoView({behavior:"smooth",block:"start"});});});'
               'var x=document.getElementById("omr-dock-x");if(x)x.addEventListener("click",function(){d.hidden=true;fr.src="about:blank";});})();</script>')


def head(title, desc, url, ld):
    h = HEAD
    h = re.sub(r'<title>.*?</title>', f'<title>{E(title)}</title>', h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{E(desc)}">', h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', h, count=1)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{E(title)}">', h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{E(desc)}">', h, count=1)
    lds = ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in ld)
    return h + CSS + lds


def page(path, title, desc, main, ld, extra_js='', css=''):
    url = SITE + path
    s = head(title, desc, url, ld) + css + BODY_TOP + '<main class="wrap wide">' + main + '</main>' + extra_js + FOOT
    out = os.path.join(root, path.lstrip('/') + ('index.html' if path.endswith('/') else ''))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(s)
    return path


def crumb(*items):
    parts = ['<a href="/">홈</a>', '<a href="/ipsi/">입시·시험</a>'] + [
        (f'<a href="{u}">{E(n)}</a>' if u else E(n)) for n, u in items]
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
        for i, (n, u) in enumerate([('홈', '/'), ('입시·시험', '/ipsi/')] + [(n, u) for n, u in items if u])]}
    return '<p class="crumb">' + ' › '.join(parts) + '</p>', ld


def faq_ld(qa):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in qa]}


def faq_html(qa):
    return '<section class="card"><h2>자주 묻는 질문</h2><dl class="pe-faq">' + ''.join(f'<dt>{E(q)}</dt><dd>{a}</dd>' for q, a in qa) + '</dl></section>'


# ── 파일 이름 → 버튼 이름
def label(fn):
    n = fn.rsplit('.', 1)[0]
    ext = fn.rsplit('.', 1)[-1].lower() if '.' in fn else ''
    var = ''
    for pat, lab in ((r'[AＡ]\s*형|A형|_A_|A-|수학A|영어A|국어_?A', 'A형'), (r'[BＢ]\s*형|B형|_B_|B-|수학B|영어B|국어_?B', 'B형'),
                     (r'가\s*형|\(가\)|가형', '가형'), (r'나\s*형|\(나\)|나형', '나형')):
        if re.search(pat, n):
            var = lab
            break
    side = '짝수형' if '짝수' in n else ('홀수형' if '홀수' in n else '')
    if '듣기' in n or '음원' in n or 'MP3' in n.upper():
        if '대본' in n:
            return '듣기 대본', 'l'
        return '듣기 MP3' + (' (' + var + ')' if var else ''), 'l'
    if '대본' in n:
        return '듣기 대본', 'l'
    kind, cls = ('정답', 'a') if '정답' in n else ('문제', '')
    lab = kind + (' ' + var if var else '') + (' ' + side if side else '')
    if ext == 'zip' and kind == '문제' and '듣기' not in n:
        lab += ' (ZIP)'
    elif ext == 'zip':
        lab += ' (ZIP)'
    return lab, cls


def file_links(files, area='', y=''):
    out = []
    order = {'': 0, 'a': 1, 'l': 2}
    items = []
    for name, seq in files:
        lab, cls = label(name)
        items.append((order[cls], lab, cls, name, seq))
    items.sort(key=lambda x: (x[0], x[1]))
    for _, lab, cls, name, seq in items:
        out.append(f'<a{" class=" + chr(34) + cls + chr(34) if cls else ""} href="{DL + seq}" target="_blank" rel="noopener nofollow" '
                   f'title="{E(name)} (한국교육과정평가원 공식 파일)">{E(lab)}</a>')
    # '풀기' 버튼 — 문제 링크 바로 뒤에. OMR을 과목 설정으로 열고, 받은 PDF를 열어 풀기
    if area:
        out.insert(1 if len(out) > 1 else len(out), solve_btn(area, y, '풀기'))
    return '<span class="ql">' + ''.join(out) + '</span>'


def solve_btn(area, y, text='▶ 바로 풀기', cls='btn omr-solve', pdf=''):
    """과목 OMR 프리셋(.omr-solve) — data-n/c/t/name/sa 는 patch_gichul_nav 의 새 창 풀기가 그대로 읽는다."""
    _n, _c, _t = omr_preset(area)
    _data = 'data-c="%d"' % _c
    if _n:
        _data += ' data-n="%d" data-t="%d"' % (_n, _t)
    _data += ' data-name="%s"' % E((str(y) + ' ' + sname(area)).strip())
    if pdf and pdf.startswith('/'):
        _data += ' data-pdf="%s"' % E(pdf)
    _m = re.search(r'/gichul-gong[45]/sn/([0-9a-f]+(?:_[a-z]+)?)\.pdf$', pdf or '')
    _key = SNKEY.get(_m.group(1)) if _m else None
    if _key:
        # 공식 정답이 있으면: 문항 수·단답형 범위는 정답표 그대로(옛 언어 60·50문항, 수리 18~25·30 단답형 등)
        _mt = SNMETA.get(_m.group(1), {})
        if '/gichul-gong5/' in pdf and _mt.get('var') and _mt['var'] not in _data:
            _data = re.sub(r'data-name="([^"]*)"', lambda mm: 'data-name="%s %s"' % (mm.group(1), E(_mt['var'])), _data, count=1)
        _nk = len(_key.split(',')) if ',' in _key else len(_key)
        _data = re.sub(r' data-n="\d+"', '', _data)
        _data = _data.replace('data-c="%d"' % _c, 'data-c="%d" data-n="%d"' % (_c, _nk) + ('' if _n else ' data-t="%d"' % (_t or 0)), 1)
        _data += ' data-key="%s"' % E(_key)
        if SNPTS.get(_m.group(1)):
            _data += ' data-pts="%s"' % E(SNPTS[_m.group(1)])
        if _mt.get('sa'):
            _data += ' data-sa="%s"' % E(_mt['sa'])
        if _mt.get('elective'):
            _data += ' data-el="%s"' % E(_mt['elective'])
            _data = re.sub(r'data-name="([^"]*)"', lambda mm: 'data-name="%s (%s 정답)"' % (mm.group(1), E(_mt['elective'])), _data, count=1)
        return '<a class="%s" %s title="OMR로 풀고 바로 채점 (평가원 공식 정답%s)">%s</a>' % (
            cls, _data, ' · 선택과목 ' + E(_mt['elective']) if _mt.get('elective') else '', text)
    if area.startswith('수학'):
        try:
            _yy = int(y)
        except Exception:
            _yy = 0
        if _yy >= 2022:
            _data += ' data-sa="16-22,29-30"'
        elif _yy >= 2014:
            _data += ' data-sa="22-30"'
    return '<a class="%s" %s title="OMR로 풀고 채점">%s</a>' % (cls, _data, text)


def file_row(x, y):
    """3단계 파일 목록 한 줄: 아이콘 + 영역 이름(문제 파일) + 받기 + ▶ 바로 풀기 / 게시일·조회 / 문제·정답·듣기 작은 버튼"""
    order = {'': 0, 'a': 1, 'l': 2}

    def _lab(name, seq):
        # zip 으로만 올라온 문제지 → 우리 저장소에 올린 PDF(대표 문제지/정답표) 이름으로
        if seq in SNZIP and seq in SNHOST2:
            e0 = SNZIP[seq][0]
            return e0['label'], ('a' if e0['kind'] == 'a' else '')
        return label(name)
    items = sorted(((order[c], lab, c, name, seq) for name, seq in x['files'] for lab, c in [_lab(name, seq)]), key=lambda t: (t[0], '짝수' in t[1], t[1]))
    first = next((t for t in items if t[2] == ''), items[0])
    ext = first[3].rsplit('.', 1)[-1].lower() if '.' in first[3] else 'pdf'
    if first[4] in SNHOST2:
        ext = 'pdf'
    href = DL + first[4]
    # zip 안에 함께 있던 다른 유형 문제지(나형·B형 등)와 정답표
    extra = []
    for _, _, _, name, seq in items:
        if seq in SNZIP and seq in SNHOST2:
            for e in SNZIP[seq][1:]:
                if e['key'] in SNHOST2:
                    extra.append((0 if e['kind'] == 'q' else 1, e['label'], 'a' if e['kind'] == 'a' else '', name, e['key']))
    if extra:
        items = sorted(items + extra, key=lambda t: (t[0], '짝수' in t[1], t[1]))
    links = ''.join(f'<a{" class=" + chr(34) + c + chr(34) if c else ""} href="{DL + seq}" target="_blank" rel="noopener nofollow" '
                    f'title="{E(name)} (한국교육과정평가원 공식 파일{" · 압축 안 HWP를 PDF로 변환" if seq in SNHWP else (" · 압축 안 PDF" if seq in SNHOST2 else "")})">{E(lab)}</a>'
                    for _, lab, c, name, seq in items)
    links += ''.join(solve_btn(x['area'], y, '%s 풀기' % e[1].split()[1], cls='omr-solve', pdf=DL + e[4])
                     for e in extra if e[2] == '' and len(e[1].split()) > 1 and e[1].split()[1].endswith(('형', '계')))
    nm = E(x['area'])
    return (f'<div class="sn-f"><div class="sn-fl">{LY.file_icon(ext)}<a class="sn-n" href="{href}" target="_blank" rel="noopener nofollow" '
            f'title="{E(first[3])} (한국교육과정평가원 공식 파일)">{nm}</a>'
            f'<a class="sn-dl" href="{href}" target="_blank" rel="noopener nofollow" aria-label="{nm} 문제 받기">{LY.DLI}</a>'
            f'{solve_btn(x["area"], y, pdf=href)}</div>'
            f'<p class="sn-m">평가원 게시 {fmt_date(x["date"])} · 조회 {man(x["views"])}회</p>'
            f'<div class="sn-l">{links}</div></div>')


AREA_ORDER = ['국어', '언어', '수학', '수리', '영어', '외국어', '한국사', '사회탐구', '과학탐구', '직업탐구', '제2외국어/한문']
MON_ORDER = {'수능': 0, '9월': 1, '6월': 2, '예비': 3, '예시': 4, '모평': 5}
MON_NAME = {'수능': '대학수학능력시험(본 시험)', '9월': '9월 모의평가', '6월': '6월 모의평가', '예비': '예비평가', '예시': '예시문항', '모평': '모의평가'}


def era(y):
    y = int(y)
    if y <= 2013:
        return ('언어·수리(가/나형)·외국어(영어) 체제',
                '이 시기 수능은 언어·수리·외국어(영어)·탐구·제2외국어/한문 영역으로 치렀어요. 수리는 자연계 중심의 가형과 인문계 중심의 나형으로 나뉘었고, 언어·외국어 영역에는 듣기 평가가 있었어요.')
    if y <= 2016:
        return ('국어·수학 A/B형(수준별) 체제',
                '2014~2016학년도에는 영역 이름이 국어·수학·영어로 바뀌고, 쉬운 A형과 어려운 B형 중 하나를 고르는 수준별 시험을 치렀어요. 영어 수준별 시험은 2014학년도 한 해만 시행됐어요.')
    if y <= 2021:
        return ('국어 통합 · 수학 가/나형 · 한국사 필수 체제',
                '2017학년도부터 국어는 하나의 시험으로 합쳐지고 수학은 가형·나형으로 나뉘었어요. 한국사는 2017학년도부터 필수 영역이 되었고, 영어는 2018학년도부터 원점수 90점 이상이면 1등급인 절대평가로 바뀌었어요.')
    return ('공통+선택과목 체제 (문·이과 통합형)',
            '2022학년도부터 국어(화법과 작문/언어와 매체)와 수학(확률과 통계/미적분/기하)은 공통과목에 선택과목 하나를 더해 치르고, 탐구는 사회·과학 구분 없이 2과목까지 골라요. 영어·한국사는 절대평가예요.')


def build():
    su, mo = K['boards']['su'], K['boards']['mo']
    allp = [dict(x, b='su') for x in su] + [dict(x, b='mo') for x in mo]
    years = collections.defaultdict(list)
    for x in allp:
        # 2005학년도(7차 교육과정 수능) 이후 수능·6월·9월만 — 예비평가·예시문항은 게시판 학년도 표기가 섞여 있어 제외
        if re.fullmatch(r'\d{4}', x['y']) and int(x['y']) >= 2005 and x['mon'] in ('수능', '6월', '9월') and x['files']:
            years[x['y']].append(x)
    ys = sorted(years, reverse=True)
    made = []
    for i, y in enumerate(ys):
        made.append(year_page(y, years[y], ys))
    made.append(hub_page(ys, years, allp))
    return made


GKIND = {'수능': '수능', '9월': '9월 모의평가', '6월': '6월 모의평가'}


def sname(n):
    n = re.sub(r'\s+([ⅠⅡ])', r'\1', n)
    for a in ('한국 지리', '세계 지리', '생명 과학', '지구 과학', '물리 Ⅰ', '물리 Ⅱ'):
        n = n.replace(a, a.replace(' ', ''))
    return n.replace("‘", "'").replace("’", "'")


def is_core(n):
    return re.match(r'(국어|언어|수학|수리|영어|외국어|한국사)', n) is not None


def is_abs(y, n):
    yi = int(y)
    return ((n.startswith('영어') and yi >= 2018) or (n.startswith('한국사') and yi >= 2017)
            or (yi >= 2022 and re.match(r'(독일어|프랑스어|스페인어|중국어|일본어|러시아어|아랍어|베트남어|한문)', n) is not None))


def fnum(v):
    if isinstance(v, float):
        return f'{v:.2f}'.rstrip('0').rstrip('.')
    if isinstance(v, int):
        return f'{v:,}'
    return E(str(v))


def grade_tables(y, kind, d):
    subs = d['subjects']
    core = [k for k in subs if is_core(k)]
    rest = [k for k in subs if not is_core(k)]
    boxes = []
    for k in core:
        unit = '원점수' if is_abs(y, k) else '표준점수'
        cum, rows = 0.0, []
        for g, cut, n, pct in subs[k]:
            cum += pct if isinstance(pct, (int, float)) else 0
            rows.append(f'<tr><td>{g}등급</td><td class="c">{fnum(cut)}</td><td>{fnum(pct)}%</td><td>{cum:.2f}%</td></tr>')
        boxes.append(f'<div><h3>{E(sname(k))}</h3><table class="gt"><thead><tr><th>등급</th><th>{unit}</th><th>비율</th><th>누적</th></tr></thead>'
                     f'<tbody>{"".join(rows)}</tbody></table></div>')
    t = ''
    if rest:
        rr = []
        for k in rest:
            m = {g: (cut, pct) for g, cut, n, pct in subs[k]}
            cells = ''.join(f'<td{" class=c" if g == 1 else ""}>{fnum(m[g][0]) if g in m else "–"}</td>' for g in range(1, 6))
            rr.append(f'<tr><td>{E(sname(k))}{"<small> 원점수</small>" if is_abs(y, k) else ""}</td>{cells}<td>{fnum(m[1][1]) + "%" if 1 in m else "–"}</td></tr>')
        ab = any(is_abs(y, k) for k in rest)
        t = (f'<h3 style="font-size:15px;margin:14px 0 6px">탐구·제2외국어/한문 과목별 등급컷 (표준점수{", 제2외국어/한문은 절대평가 원점수" if ab else ""})</h3><div class="gw"><table class="gt"><thead><tr><th>과목</th>'
             + ''.join(f'<th>{g}등급</th>' for g in range(1, 6)) + '<th>1등급 비율</th></tr></thead><tbody>' + ''.join(rr) + '</tbody></table></div>')
    nm = GKIND[kind]
    return (f'<details class="qg"{" open" if kind == "수능" or (kind == "9월" and "수능" not in G.get(y, {})) else ""}><summary>{y}학년도 {nm} 등급컷 <em>평가원 {fmt_date(d["date"])} 발표</em></summary>'
            f'<div style="padding:0 12px 10px"><div class="gd">{"".join(boxes)}</div>{t}'
            f'<p class="gc-src" style="margin:8px 0 0">출처: <a href="{d["src"]}" target="_blank" rel="noopener nofollow">한국교육과정평가원 「{E(d["title"])}」</a> 첨부 등급 구분 표준점수 자료</p></div></details>')


def cut1(subs, pat):
    for k, v in subs.items():
        if re.match(pat, k) and v and v[0][0] == 1:
            return sname(k), v[0][1]
    return None


def grade_section(y):
    d = G.get(y)
    if not d:
        return '', '', []
    blocks = [grade_tables(y, k, d[k]) for k in ('수능', '9월', '6월') if k in d]
    first = '수능' if '수능' in d else ('9월' if '9월' in d else '6월')
    subs = d[first]['subjects']
    picks = [c for c in (cut1(subs, r'(국어|언어)'), cut1(subs, r'(수학|수리)')) if c]
    more = [cut1(subs, r'수학 나형|수학 B형|수리.나') ] if any('나형' in k or 'B형' in k or "나'" in k for k in subs) else []
    for c in more:
        if c and c not in picks:
            picks.append(c)
    s1 = ', '.join(f'{n} {fnum(c)}점' for n, c in picks)
    summary = f'{y}학년도 {GKIND[first]} 1등급 컷(표준점수)은 {s1}이에요(평가원 채점 결과).' if s1 else ''
    yi = int(y)
    absn = []
    if yi >= 2018:
        absn.append('영어는 절대평가라 원점수 90점 이상 1등급, 80점 이상 2등급처럼 10점 간격으로 등급이 정해져요')
    if yi >= 2017:
        absn.append('한국사는 50점 만점에 40점 이상 1등급, 35점 이상 2등급처럼 5점 간격이에요')
    note = ('평가원은 국어·수학·탐구의 등급 컷을 <b>표준점수</b>로 발표하고 원점수 컷은 따로 내지 않아요. '
            '누적은 1등급부터 그 등급까지의 인원 비율을 더한 값이에요(상위 몇 %인지). ' + ('. '.join(absn) + '.' if absn else ''))
    if y == '2022' and '수능' in d and '재채점' in d['수능']['title']:
        note += ' 2022학년도 수능은 생명과학Ⅱ 정답 판결을 반영한 재채점 결과예요.'
    sec = (f'<section class="card" id="grade"><h2>{y}학년도 등급컷 (등급 구분 표준점수·비율)</h2>'
           f'<p class="sn-s" style="margin:0 0 10px;font-size:13.5px;color:var(--muted,#5B6B82);line-height:1.6">{note}</p>{"".join(blocks)}</section>')
    qa = []
    if s1:
        qa.append((f'{y}학년도 {GKIND[first]} 1등급 컷은 몇 점인가요?', summary + ' 등급별 표준점수와 비율은 이 페이지 등급컷 표에 있어요.'))
    return sec, summary, qa


def year_page(y, items, ys):
    yi = int(y)
    path = f'/ipsi/gichul/suneung-{y}.html'
    groups = collections.defaultdict(list)
    for x in items:
        groups[x['mon']].append(x)
    mons = sorted(groups, key=lambda m: MON_ORDER.get(m, 9))
    has_su = '수능' in groups
    # 평가원 게시판에 아직 안 올라온 최신 수능: 수능 당일 평가원 공식 CDN(cdn.kice.re.kr)에 올라온 문제·정답 링크를 그해 등급컷 페이지에서 가져온다
    cdn_su = ''
    if not has_su:
        try:
            sp = open(os.path.join(root, 'ipsi', f'suneung-{y}.html'), encoding='utf-8').read()
            i = sp.find('id="exam"'); j = sp.find('</section>', i)
            blocks = re.findall(r'<details class="qg".*?</details>', sp[i:j], re.S) if i > 0 else []
            blocks = [b for b in blocks if 'cdn.kice.re.kr' in b]
            if blocks:
                blocks = [re.sub(r'<details class="qg"( open)?><summary>', f'<details class="qg"{{1}}><summary>{y}학년도 수능 · '.replace('{1}', ' open' if k == 0 else ''), b, count=1)
                          .replace('rel="noopener"', 'rel="noopener nofollow"') for k, b in enumerate(blocks)]
                cdn_su = ''.join(blocks)
        except Exception:
            cdn_su = ''
    era_t, era_d = era(y)
    total_views = sum(x['views'] for x in items)
    su_date = fmt_date(groups['수능'][0]['date']) if has_su else ''
    gsec, gsum, gqa = grade_section(y)
    gc = '·등급컷' if gsec else ''
    title = f'{y}학년도 수능 기출문제 PDF·정답{gc} ({int(y) - 1}년 11월 시행) + 6월·9월 모의평가 PDF'
    if not has_su and not cdn_su:
        title = f'{y}학년도 6월·9월 모의평가 기출문제 PDF·정답{gc} (평가원 공식)'
    desc = (f'{y}학년도 ' + (f'수능({int(y) - 1}년 11월 시행)과 ' if has_su or cdn_su else '') + '6월·9월 모의평가 기출문제 PDF·정답표 PDF·영어 듣기 파일을 과목별로 정리했어요. ' +
            (f'평가원 채점 결과 등급컷(등급 구분 표준점수·비율)도 표로 정리했어요. {gsum} ' if gsec else '') +
            f'한국교육과정평가원 공식 다운로드로 바로 연결되고, 실제 시험 시간 타이머와 그해 시험 체제({era_t}) 설명을 함께 담았어요.')
    cr, crld = crumb(('수능·모의평가 기출', '/ipsi/gichul/'), (f'{y}학년도', ''))
    # 시험마다 카드 하나(공무원 회차 페이지의 파일 목록과 같은 모양). 마지막 카드가 id="tool" — patch_gichul_nav 가 그 뒤에 좋아요·공유 줄을 붙인다
    ANC = {'수능': 'su', '9월': 'm9', '6월': 'm6'}
    exams = []   # (anchor, h2, note, body, src)
    if cdn_su:
        exams.append(('su', f'{y}학년도 대학수학능력시험 <span>({yi - 1}년 11월 시행)</span>',
                      '수능 당일 평가원이 공식 사이트에 올린 문제지·정답 파일이에요. 평가원 기출 게시판에 정리되면 영역별 목록으로 바뀌어요.', cdn_su, ''))
    for m in mons:
        g = sorted(groups[m], key=lambda x: (AREA_ORDER.index(x['area']) if x['area'] in AREA_ORDER else 99, -x['views']))
        board = BOARD['su' if m == '수능' else 'mo']
        mm = {'수능': 11, '9월': 9, '6월': 6}.get(m)
        nm = '대학수학능력시험' if m == '수능' else MON_NAME.get(m, m)
        exams.append((ANC.get(m, 'x' + m), f'{y}학년도 {nm}' + (f' <span>({yi - 1}년 {mm}월 시행)</span>' if mm else ''),
                      f'{len(g)}개 영역 문제지와 정답표예요. 영역 이름을 누르면 평가원 공식 파일이 열리고, <b>▶ 바로 풀기</b>를 누르면 새 창에서 OMR로 풀고 채점해요.',
                      '<div class="sn-box">' + ''.join(file_row(x, y) for x in g) + '</div>',
                      f'<p class="sn-src">출처: <a href="{board}" target="_blank" rel="noopener nofollow">한국교육과정평가원 기출문제 게시판</a> · '
                      f'파일은 홍라이프 서버에 없고 평가원 공식 주소로 열려요(마지막 확인 {fmt_date(CHECKED)}). 문제지 저작권은 한국교육과정평가원에 있어요.</p>'))
    cards = []
    for k, (anc, h2, note, body, src) in enumerate(exams):
        last = k == len(exams) - 1
        cards.append((f'<section class="card sn-ex tool" id="tool"><span class="sn-anc" id="{anc}"></span>' if last else f'<section class="card sn-ex" id="{anc}">')
                     + f'<h2>{h2}</h2><p class="sn-note">{note}</p>{body}{src}</section>')
    jump = ''.join(f'<a href="#{anc}">{re.sub(r"<span>.*?</span>", "", h2).replace(y + "학년도 ", "").replace("대학수학능력시험", "수능").replace("모의평가", "모평").strip()}</a>' for anc, h2, *_ in exams)
    lead = (f'{y}학년도 ' + ('대학수학능력시험(수능)과 ' if has_su or cdn_su else '') + '6월·9월 모의평가의 문제지 PDF와 정답표 PDF를 영역별로 모았어요. '
            '버튼을 누르면 한국교육과정평가원 공식 PDF 파일이 바로 열려요.')
    ans = (f'<b>{y}학년도 수능</b>은 {yi - 1}년 11월에 치러졌고, 평가원은 {su_date}에 문제지와 정답표를 공개했어요. '
           if has_su else (f'<b>{y}학년도 수능</b>은 {yi - 1}년 11월에 치러졌고, 문제지와 정답표는 평가원 공식 파일로 바로 받을 수 있어요(평가원 기출 게시판에는 곧 정리돼 올라와요). ' if cdn_su else f'<b>{y}학년도 수능</b> 문제는 평가원 게시판에 아직 올라오지 않았어요. '))
    ans += (f'이 페이지의 {len(items)}개 영역 게시글은 평가원 사이트에서 모두 {man(total_views)}회 조회됐어요. '
            f'그해 시험은 <b>{era_t}</b>였어요.')
    if gsum:
        ans += f' {gsum} <a href="#grade">등급컷 표 보기</a>'
    if y == '2027':
        ans += ' 2027학년도 수능(2026년 11월 19일) 문제·정답과 예상 등급컷은 <a href="/ipsi/suneung-2027.html">2027 수능 등급컷 페이지</a>에 있어요.'
    idx = ys.index(y)
    newer = ys[idx - 1] if idx > 0 else None
    older = ys[idx + 1] if idx + 1 < len(ys) else None
    nav = ('<nav class="gc-nav" aria-label="다른 학년도">' +
           (f'<a href="/ipsi/gichul/suneung-{older}.html">‹ {older}학년도</a>' if older else '<span></span>') +
           '<a href="/ipsi/gichul/">전체 학년도</a>' +
           (f'<a href="/ipsi/gichul/suneung-{newer}.html">{newer}학년도 ›</a>' if newer else '<span></span>') + '</nav>')
    how = ('<section class="card"><h2>기출문제 이렇게 활용하세요</h2><ul>'
           '<li><b>실전처럼 시간 재기:</b> 아래 실전 타이머로 국어 80분, 수학 100분, 영어 70분처럼 실제 시간에 맞춰 풀어 보세요.</li>'
           '<li><b>정답표로 채점:</b> 정답 버튼을 열어 맞춰 보고, 틀린 문항 번호를 따로 적어 두었다가 일주일 뒤 다시 풀어요.</li>'
           '<li><b>체제가 다른 해는 골라서:</b> ' + E(era_t) + ' 시기 문제예요. 지금 수능과 과목 구성이 다르면 같은 개념을 묻는 문항 위주로 풀면 돼요.</li>'
           '<li><b>탐구·제2외국어는 ZIP:</b> 과목이 많은 영역은 압축 파일 하나에 과목별 PDF가 들어 있어요.</li></ul></section>')
    qa = [(f'{y}학년도 수능 기출문제는 어디서 받나요?',
           f'한국교육과정평가원 수능 홈페이지의 기출문제 게시판에서 무료로 받을 수 있어요. 이 페이지에서도 평가원이 공개한 원본 PDF를 그대로 받거나 바로 풀 수 있어요.'),
          (f'{y}학년도 수능은 언제 시행됐나요?',
           f'학년도는 대학에 들어가는 해를 뜻해서, {y}학년도 수능은 그 전해인 {yi - 1}년 11월에 치러졌어요.'),
          ('문제지 저작권은 누구에게 있나요?',
           '문제지 저작권은 한국교육과정평가원에 있어요. 개인 공부용으로 내려받아 풀 수 있지만, 허락 없이 복제해 배포하거나 출판하면 안 돼요. 홍라이프는 파일을 올리지 않고 공식 주소로만 연결해요.'),
          ('6월·9월 모의평가는 수능과 어떻게 다른가요?',
           '6월·9월 모의평가는 평가원이 그해 수능과 같은 방식으로 출제하는 시험이에요. 난이도와 출제 경향을 가늠할 수 있어서 수능 기출 다음으로 많이 풀어요.'),
          *gqa,
          ('수능 시험 시간은 과목별로 얼마인가요?',
           '현행 수능은 국어 80분, 수학 100분, 영어 70분, 한국사 30분, 탐구 과목당 30분, 제2외국어/한문 40분이에요.')]
    h1 = E(title.split(' 기출문제')[0]) + ' <b>기출문제</b>'
    jump += ('<a href="#grade">등급컷</a>' if gsec else '') + '<a href="#timer">실전 타이머</a>'
    main = (f'<header class="top">{cr}<h1>{h1}</h1><p class="lead">{lead}</p><nav class="sn-jump" aria-label="바로 가기">{jump}</nav></header>'
            + ''.join(cards) + OMR_DOCK +
            f'<section class="card"><h2>{y}학년도 수능·모의평가 한눈에 보기</h2><p class="sn-sum">{ans}</p></section>' + gsec +
            f'<section class="card"><h2>{y}학년도 시험 체제: {E(era_t)}</h2><p>{era_d}</p></section>'
            + TIMER_HTML + how + faq_html(qa) +
            f'<section class="card">{nav}</section>'
            '<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul class="tlist">'
            f'<li><a href="/ipsi/gichul/"><b>수능·모의평가 기출 전체</b><span>{ys[-1]}~{ys[0]}학년도 학년도별 모음</span></a></li>'
            '<li><a href="/ipsi/suneung-2027.html"><b>2027 수능 확정 등급컷·백분위</b><span>표준점수 정방향·역방향 환산</span></a></li>'
            '<li><a href="/ipsi/jeongsi-2027.html"><b>2027 정시 합격 가능성 계산기</b><span>4년제 202개 대학 입결 비교</span></a></li></ul></section>')
    ld = [crld, faq_ld(qa), {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": SITE + path,
                             "description": desc, "inLanguage": "ko",
                             "isBasedOn": {"@type": "WebSite", "name": "한국교육과정평가원 대학수학능력시험", "url": "https://www.suneung.re.kr/"}}]
    return page(path, title + ' | 홍라이프 도구', desc, main, ld, TIMER_JS + OMR_DOCK_JS, LY.YEAR_CSS)


def hub_page(ys, years, allp):
    path = '/ipsi/gichul/'
    lo, hi = ys[-1], ys[0]
    title = f'수능·모의평가 기출문제 PDF 전체 ({lo}~{hi}학년도) · 정답 PDF·듣기 파일 모음'
    desc = (f'{lo}학년도부터 {hi}학년도까지 수능과 6월·9월 모의평가 기출문제 PDF·정답표 PDF·영어 듣기 파일을 학년도별로 정리했어요. '
            '한국교육과정평가원 공식 파일로 바로 연결되고, 가장 많이 본 기출 순위와 실전 타이머도 있어요.')
    cr, crld = crumb(('수능·모의평가 기출', ''))
    cards = []
    for y in ys:
        it = years[y]
        ms = sorted({x['mon'] for x in it}, key=lambda m: MON_ORDER.get(m, 9))
        if '수능' not in ms:
            try:
                if 'cdn.kice.re.kr' in open(os.path.join(root, 'ipsi', f'suneung-{y}.html'), encoding='utf-8').read(): ms = ['수능'] + ms
            except Exception: pass
        cards.append(f'<li><a href="/ipsi/gichul/suneung-{y}.html"><b>{y}학년도</b><span>{" · ".join("수능" if m == "수능" else (m + " 모평" if m in ("6월", "9월") else m) for m in ms)}</span></a></li>')
    allp = [x for v in years.values() for x in v]
    top = sorted(allp, key=lambda x: -x['views'])[:15]
    rows = ''.join(f'<tr><td>{i + 1}</td><td><a href="/ipsi/gichul/suneung-{x["y"]}.html#{ {"수능": "su", "9월": "m9", "6월": "m6"}.get(x["mon"], "")}">{x["y"]}학년도 {E(MON_NAME.get(x["mon"], x["mon"]).replace("대학수학능력시험(본 시험)", "수능"))} {E(x["area"])}</a></td><td class="n">{x["views"]:,}회</td></tr>'
                   for i, x in enumerate(top))
    su_v = sum(x['views'] for x in allp if x['b'] == 'su')
    mo_v = sum(x['views'] for x in allp if x['b'] == 'mo')
    n_su = len({x['y'] for x in allp if x['b'] == 'su' and x['files']})
    ans = (f'평가원 게시판에 올라온 <b>수능 {n_su}개 학년도</b>와 6월·9월 모의평가 기출을 학년도별로 묶었어요. '
           f'수능 기출 게시글은 평가원 사이트에서 모두 <b>{man(su_v)}회</b>, 모의평가는 <b>{man(mo_v)}회</b> 조회됐어요 ({fmt_date(CHECKED)} 확인). '
           '버튼은 평가원 공식 파일로 바로 연결돼요.')
    qa = [('수능 기출문제는 몇 년도 것부터 받을 수 있나요?',
           f'평가원 게시판에는 2005학년도 수능부터, 모의평가는 그보다 앞선 학년도부터 올라와 있어요. 이 페이지는 2005학년도부터 정리하고, 그 게시판을 매주 확인해서 학년도별로 정리해요. 2004학년도 이전 시험과 예비평가는 평가원 게시판에서 직접 볼 수 있어요.'),
          ('기출은 몇 년 치를 푸는 게 좋나요?',
           '지금 체제와 같은 2022학년도 이후 수능·모의평가를 먼저 모두 풀고, 그 다음 2017~2021학년도처럼 과목 구성이 비슷한 해로 넓히는 방법을 많이 써요. 영역마다 바뀐 범위가 다르니 출제 범위를 확인하며 고르세요.'),
          ('문제지를 인쇄해서 써도 되나요?',
           '개인 공부를 위해 내려받아 인쇄해 푸는 것은 괜찮아요. 다만 저작권은 평가원에 있으니 다른 사람에게 배포하거나 판매하면 안 돼요.'),
          ('파일이 안 열려요.',
           '탐구·제2외국어처럼 과목이 많은 영역은 ZIP 압축 파일이라 압축을 풀어야 PDF가 보여요. 휴대폰에서는 파일 앱의 압축 풀기 기능을 쓰면 돼요. 그래도 안 되면 평가원 게시판에서 직접 받아 보세요.')]
    # 2단계 목록 (공무원 기출 목록과 같은 구성): 시험별·과목별·연도별 탭 + 칩, 30줄씩 넘김. 줄은 HTML에 모두 넣고(검색 노출) 스크립트로 거른다
    EK = {'수능': ('su', '수능', '#5B5FA0'), '9월': ('m9', '9월', '#52689E'), '6월': ('m6', '6월', '#6E68A0')}
    def sgrp(a):
        if a.startswith(('국어', '언어')): return '국어'
        if a.startswith(('수학', '수리')): return '수학'
        if a.startswith(('영어', '외국어')): return '영어'
        if a.startswith('한국사'): return '한국사'
        if '탐구' in a: return '탐구'
        return '제2외국어'
    lrows = []
    for y in ys:
        it = years[y]
        ms = {x['mon'] for x in it}
        if '수능' not in ms:
            try:
                if 'cdn.kice.re.kr' in open(os.path.join(root, 'ipsi', f'suneung-{y}.html'), encoding='utf-8').read():
                    lrows.append(f'<a class="gl-i" href="/ipsi/gichul/suneung-{y}.html#su" data-y="{y}" data-e="su" data-s="전체"><i style="background:#5B5FA0">수능</i>'
                                 f'<span><b>{y}학년도 수능 전 영역 문제·정답</b><small>평가원 공식 파일 · 수능 당일 공개</small></span></a>')
            except Exception:
                pass
        for x in sorted(it, key=lambda x: (MON_ORDER.get(x['mon'], 9), AREA_ORDER.index(x['area']) if x['area'] in AREA_ORDER else 99)):
            ek, ic, col = EK.get(x['mon'], ('x', x['mon'], '#6E72A0'))
            ex = '수능' if x['mon'] == '수능' else MON_NAME.get(x['mon'], x['mon'])
            go = ' <em>▶ 바로 풀기</em>' if omr_preset(x['area'])[0] else ''
            lrows.append(f'<a class="gl-i" href="/ipsi/gichul/suneung-{y}.html#{ek}" data-y="{y}" data-e="{ek}" data-s="{sgrp(x["area"])}"><i style="background:{col}">{ic}</i>'
                         f'<span><b>{y}학년도 {E(ex)} {E(x["area"])} 문제·정답</b>{go}<small>평가원 게시 {E(x["date"][:10].replace("-", "."))}. · 조회 {man(x["views"])}회</small></span></a>')
    chips = lambda m, items: (f'<div class="gl-chips" data-m="{m}"{"" if m == "e" else " hidden"}>' +
                              ''.join(f'<button type="button" data-v="{v}"{" class=on" if not v else ""}>{n}</button>' for n, v in items) + '</div>')
    tool = ('<section class="card tool" id="tool">'
            f'<div class="gl-hd"><b>수능·모의평가</b><span>· {lo}~{hi}학년도 · 문제·정답 · 바로 풀기</span></div>'
            '<div class="gl-tabs"><button type="button" class="on" data-m="e">시험별</button><button type="button" data-m="s">과목별</button>'
            f'<button type="button" data-m="y">연도별</button><span class="gl-st">{len(lrows)}개 · 최신순</span></div>'
            + chips('e', [('전체', ''), ('수능', 'su'), ('9월 모평', 'm9'), ('6월 모평', 'm6')])
            + chips('s', [('전체', ''), ('국어', '국어'), ('수학', '수학'), ('영어', '영어'), ('한국사', '한국사'), ('탐구', '탐구'), ('제2외국어', '제2외국어')])
            + chips('y', [('전체', '')] + [(f'{y}', y) for y in ys])
            + '<div class="gl-list">' + ''.join(lrows) + '</div><p class="gl-none" hidden>조건에 맞는 기출이 없어요.</p><div class="gl-pg"></div>'
            '<p class="note">줄을 누르면 그 학년도 페이지에서 영역별 평가원 공식 문제지·정답표가 열려요. <b>▶ 바로 풀기</b>는 국어·수학·영어·한국사처럼 문항 수가 정해진 영역을 OMR로 바로 풀고 채점할 수 있다는 표시예요.</p></section>')
    main = (f'<header class="top">{cr}<h1>수능·모의평가 <b>기출</b></h1>'
            '<p class="lead">수능과 6월·9월 모의평가 기출문제 PDF·정답표 PDF·영어 듣기 파일을 시험·과목·학년도별로 정리했어요. 줄을 누르면 평가원 공식 파일과 ▶ 바로 풀기가 나와요.</p></header>'
            + tool +
            f'<section class="card"><h2>수능·모의평가 기출 한눈에 보기</h2><p class="sn-sum">{ans}</p></section>'
            f'<section class="card"><h2>학년도별 기출 ({len(ys)}개 학년도)</h2><ul class="gy">{"".join(cards)}</ul></section>'
            f'<section class="card"><h2>가장 많이 본 기출 TOP 15</h2><p class="gc-src" style="margin:0 0 8px">평가원 기출문제 게시판의 게시글 조회수 기준이에요 ({fmt_date(CHECKED)}).</p>'
            f'<div style="overflow-x:auto"><table class="gc-t"><thead><tr><th>순위</th><th>시험</th><th style="text-align:right">조회</th></tr></thead><tbody>{rows}</tbody></table></div></section>'
            '<section class="card"><h2>시험 체제가 바뀐 해</h2><div style="overflow-x:auto"><table class="gc-t"><thead><tr><th>학년도</th><th>체제</th></tr></thead><tbody>'
            + ''.join(f'<tr><td>{a}</td><td>{era(b)[0]}</td></tr>' for a, b in (('2005~2013', 2013), ('2014~2016', 2016), ('2017~2021', 2021), ('2022~', 2027)))
            + '</tbody></table></div></section>'
            + TIMER_HTML + faq_html(qa) +
            '<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul class="tlist">'
            '<li><a href="/ipsi/suneung-2027.html"><b>2027 수능 확정 등급컷·백분위</b><span>표준점수 정방향·역방향 환산</span></a></li>'
            '<li><a href="/ipsi/jeongsi-2027.html"><b>2027 정시 합격 가능성 계산기</b><span>4년제 202개 대학 입결 비교</span></a></li>'
            '<li><a href="/ipsi/"><b>입시·시험 도구 모음</b><span>입시 도구와 시험별 기출 전체</span></a></li></ul></section>')
    ld = [crld, faq_ld(qa), {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": SITE + path,
                             "description": desc, "inLanguage": "ko",
                             "hasPart": [{"@type": "WebPage", "url": f"{SITE}/ipsi/gichul/suneung-{y}.html", "name": f"{y}학년도 수능·모의평가 기출"} for y in ys]}]
    return page(path, title + ' | 홍라이프 도구', desc, main, ld, TIMER_JS + LY.LIST_JS, LY.LIST_CSS)


# ── /ipsi/ 허브: '입시·시험' + 시험별 섹션
def patch_hub(ys):
    p = os.path.join(root, 'ipsi', 'index.html')
    s = open(p, encoding='utf-8').read()
    if 'id="exam-sec"' in s:
        return
    s = s.replace('<title>입시 도구 모음 | 홍라이프 도구</title>', '<title>입시·시험 도구 모음 (수능·모의평가 기출, 정시 계산기) | 홍라이프 도구</title>', 1)
    s = s.replace('› 입시</p><h1>입시</h1>', '› 입시·시험</p><h1>입시·시험</h1>', 1)
    s = re.sub(r'(<meta (?:name="description"|property="og:description") content=")',
               lambda m: m.group(1) + f'수능·모의평가 기출문제({ys[-1]}~{ys[0]}학년도)를 평가원 공식 파일로 바로 받고, ', s, count=2)
    s = s.replace('<h2>입시 도구', '<h2>대학 입시 도구', 1)
    recent = ''.join(f'<li><a href="/ipsi/gichul/suneung-{y}.html"><b>{y}학년도 수능·모의평가 기출</b><span>문제지·정답표·듣기 파일 (평가원 공식)</span></a></li>' for y in ys[:4])
    sec = ('<section class="card" id="exam-sec"><h2>시험별 기출문제</h2>'
           '<ul class="tlist" id="exam-list">'
           f'<li><a href="/ipsi/gichul/"><b>수능·모의평가 기출문제 전체 ({ys[-1]}~{ys[0]}학년도)</b><span>학년도별 문제지·정답·듣기, 많이 본 기출 순위, 실전 타이머</span></a></li>'
           + '</ul></section>')
    i = s.find('<section class="card rel">')
    s = s[:i] + sec + ' ' + s[i:] if i > 0 else s.replace('</main>', sec + '</main>', 1)
    open(p, 'w', encoding='utf-8').write(s)
    print('ipsi hub: 입시·시험 + exam section')


def rename_category():
    n = 0
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith('.html'):
                continue
            fp = os.path.join(dp, f)
            s = open(fp, encoding='utf-8', errors='ignore').read()
            s2 = re.sub(r'(<a href="/ipsi/"[^>]*>)입시(</a>)', r'\1입시·시험\2', s)
            s2 = s2.replace('"c":"입시"', '"c":"입시·시험"')
            s2 = re.sub(r'(<a href="/ipsi/"><img[^>]*><b>)입시(</b>)', r'\1입시·시험\2', s2)
            s2 = re.sub(r'(href="/ipsi/"[^>]*>.{0,400}?<b>)입시(</b>)', r'\1입시·시험\2', s2, flags=re.S)
            if s2 != s:
                open(fp, 'w', encoding='utf-8').write(s2)
                n += 1
    print('category label 입시 → 입시·시험 in', n, 'files')


def register(paths):
    sm = os.path.join(root, 'sitemap.xml')
    s = open(sm, encoding='utf-8').read()
    add = ''.join(f'<url><loc>{SITE}{p}</loc><lastmod>{CHECKED}</lastmod></url>\n' for p in paths if f'{SITE}{p}<' not in s)
    if add:
        open(sm, 'w', encoding='utf-8').write(s.replace('</urlset>', add + '</urlset>', 1))
    idx = os.path.join(root, 'index.html')
    s = open(idx, encoding='utf-8').read()
    TRIP = '"u":"/trip/"}'
    if '"u":"/ipsi/gichul/"' not in s and TRIP in s:
        ent = [{"t": "수능·모의평가 기출문제 전체 (학년도별)", "d": "학년도별 문제지·정답·듣기 파일, 많이 본 기출, 실전 타이머",
                "k": "수능 기출 기출문제 수능기출 모의고사 모의평가 모평 6월 모평 9월 모평 수능 정답 정답표 평가원 기출 다운로드 수능 듣기 파일 기출 pdf 시험지 문제지 수능 타이머",
                "c": "입시·시험", "u": "/ipsi/gichul/"}]
        for p in sorted([p for p in paths if 'suneung-' in p], reverse=True):
            y = re.search(r'(\d{4})', p).group(1); y2 = y[2:]
            ent.append({"t": f"{y}학년도 수능·모의평가 기출문제", "d": f"{y}학년도 수능·6월·9월 모평 문제지·정답·듣기 (평가원 공식)",
                        "k": f"{y} 수능 {y}수능 {y2}수능 {y} 기출 {y}학년도 수능 기출 {y} 6월 모평 {y} 9월 모평 {y} 모의고사 {y} 수능 정답 {int(y) - 1} 수능 기출문제 시험지",
                        "c": "입시·시험", "u": p})
        e = ','.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in ent)
        open(idx, 'w', encoding='utf-8').write(s.replace(TRIP, TRIP + ',' + e, 1))
    print('exam pages registered:', len(paths), 'sitemap +', add.count('<url>'))


if __name__ == '__main__':
    made = build()
    ys = sorted({re.search(r'(\d{4})', p).group(1) for p in made if 'suneung-' in p}, reverse=True)
    patch_hub(ys)
    rename_category()
    register(made)
