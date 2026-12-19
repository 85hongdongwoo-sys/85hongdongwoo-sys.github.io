"""고1·고2 모의고사(전국연합학력평가) 기출 페이지 — 수능·모의평가 기출(gen_exams.py)과 같은 2단계·3단계 구성 (2026-12-19)
- /ipsi/gichul/go1/            고1 모의고사 목록(시험별·과목별·연도별 탭, 30줄씩)
- /ipsi/gichul/go1-<연도>.html  그해 3·6·9·10·11월 시험 카드: 과목별 문제 PDF + ▶ 바로 풀기(.omr-solve, 새 창 OMR)
- /ipsi/gichul/go2/ , go2-<연도>.html 도 같음
문제 PDF는 우리 저장소 gichul-gong8 에 둔다(/gichul-gong8/hp/<go1|go2>/<연도>/<월>-<과목>.pdf, host_hakpyeong.py 가 올림).
정답 키는 data/hp_keys.json(extract_hp_keys.py) 에 있으면 data-key/data-pts/data-sa 로 넣어 바로 채점, 없으면 OMR '정답 입력'으로 채점.

이 페이지들은 배포 때 만들지 않고 overlay/ipsi/gichul/ 에 정적 파일로 둔다(gen_exams.py 는 /ipsi/gichul/index.html 과
suneung-<연도>.html 만 쓰므로 겹치지 않음). 배포 때는 --register 로 사이트맵·기출 허브 링크만 붙인다.
사용:
  python3 -I build/exams/gen_hakpyeong.py                # overlay/ipsi/gichul/ 에 페이지 쓰기
  python3 build/exams/gen_hakpyeong.py --register _site   # (배포) 사이트맵 + /ipsi/gichul/·/ipsi/ 허브에 고1·고2 링크"""
import collections, html, importlib.util, json, os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
D = os.path.join(HERE, 'data')
SITE = 'https://honglife.co.kr'
E = html.escape
CHECKED = '2026-12-19'
GN = {'go1': '고1', 'go2': '고2'}
BASE_ORDER = {'kor': 0, 'math': 1, 'eng': 2, 'hist': 3}
VAR_ORDER = {'': 0, 'a': 1, 'b': 2, 'ga': 1, 'na': 2}
SRC_NOTE = '문제·정답: EBSi(한국교육방송공사) 전국연합학력평가 기출, 출제: 시·도교육청'
EBSI = 'https://www.ebsi.co.kr/'
MON_COL = {3: '#5B5FA0', 5: '#6E6A8E', 6: '#6E68A0', 9: '#52689E', 10: '#5E6A90', 11: '#4E5A8A'}


def jload(n):
    try:
        return json.load(open(os.path.join(D, n), encoding='utf-8'))
    except Exception:
        return {}


CAT = jload('hp_catalog.json')
KEYS = jload('hp_keys.json')


# ─────────────────────────── 배포 때: 사이트맵·허브 링크
def register(root):
    paths = []
    for g in ('go1', 'go2'):
        d = os.path.join(root, 'ipsi', 'gichul')
        if os.path.exists(os.path.join(d, g, 'index.html')):
            paths.append('/ipsi/gichul/%s/' % g)
        paths += ['/ipsi/gichul/' + f for f in sorted(os.listdir(d)) if re.fullmatch(g + r'-\d{4}\.html', f)] if os.path.isdir(d) else []
    sm = os.path.join(root, 'sitemap.xml')
    if os.path.exists(sm):
        s = open(sm, encoding='utf-8').read()
        add = ''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (SITE, p, CHECKED) for p in paths if '%s%s<' % (SITE, p) not in s)
        if add:
            open(sm, 'w', encoding='utf-8').write(s.replace('</urlset>', add + '</urlset>', 1))
    box = ('<section class="card" id="hp-links"><h2>고1·고2 모의고사(전국연합학력평가) 기출</h2><ul class="gy">'
           '<li><a href="/ipsi/gichul/go1/"><b>고1 모의고사</b><span>3·6·9·10·11월 학평 국어·수학·영어·한국사</span></a></li>'
           '<li><a href="/ipsi/gichul/go2/"><b>고2 모의고사</b><span>3·6·9·10·11월 학평 국어·수학·영어·한국사</span></a></li></ul></section>')
    hub = os.path.join(root, 'ipsi', 'gichul', 'index.html')
    if os.path.exists(hub):
        s = open(hub, encoding='utf-8').read()
        if 'id="hp-links"' not in s:
            i = s.find('<section class="card"><h2>수능·모의평가 기출 한눈에 보기')
            s = s[:i] + box + s[i:] if i > 0 else s.replace('</main>', box + '</main>', 1)
            open(hub, 'w', encoding='utf-8').write(s)
    ih = os.path.join(root, 'ipsi', 'index.html')
    if os.path.exists(ih):
        s = open(ih, encoding='utf-8').read()
        if '/ipsi/gichul/go1/' not in s and '<ul class="tlist" id="exam-list">' in s:
            li = ''.join('<li><a href="/ipsi/gichul/%s/"><b>%s 모의고사 기출 (전국연합학력평가)</b><span>연도별 3·6·9·11월 문제 PDF · 바로 풀기</span></a></li>' % (g, GN[g]) for g in ('go1', 'go2'))
            s = s.replace('<ul class="tlist" id="exam-list">', '<ul class="tlist" id="exam-list">' + li, 1)
            open(ih, 'w', encoding='utf-8').write(s)
    idx = os.path.join(root, 'index.html')
    if os.path.exists(idx):
        s = open(idx, encoding='utf-8').read()
        anchor = '"u":"/ipsi/gichul/"}'
        if '"u":"/ipsi/gichul/go1/"' not in s and anchor in s:
            ent = [{"t": "%s 모의고사 기출 (전국연합학력평가)" % GN[g], "d": "연도별 3·6·9·11월 학평 국어·수학·영어·한국사 문제 PDF, 바로 풀기",
                    "k": "%s 모의고사 %s모의고사 %s 학평 학력평가 전국연합 기출 %s 3월 모의고사 %s 6월 모의고사 %s 9월 모의고사 %s 11월 모의고사 기출문제 pdf" % ((GN[g],) * 7),
                    "c": "입시·시험", "u": "/ipsi/gichul/%s/" % g} for g in ('go1', 'go2')]
            e = ','.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in ent)
            open(idx, 'w', encoding='utf-8').write(s.replace(anchor, anchor + ',' + e, 1))
    print('hakpyeong registered:', len(paths), 'pages')


if __name__ == '__main__' and '--register' in sys.argv:
    register(sys.argv[sys.argv.index('--register') + 1])
    sys.exit(0)

# ─────────────────────────── 페이지 생성 (정적 overlay)
OUT = os.path.join(REPO, 'overlay')
if '--out' in sys.argv:
    OUT = sys.argv[sys.argv.index('--out') + 1]

# 기존 도구 페이지 틀(build/hwp/template.html: 배포 전 원본 머리·메뉴·바닥)에서 그 도구 전용 스크립트만 뺀다
_t = open(os.path.join(REPO, 'build', 'hwp', 'template.html'), encoding='utf-8').read()
_t = re.sub(r'<script src="/assets/js/hl(?:pdf|ocr|hwp)\.js[^"]*"></script>\s*', '', _t)
_t = re.sub(r'<script>\s*\(function\(\)\{var \$=HL\.\$;var items=\[\],stop=false.*?</script>', '', _t, flags=re.S)
_t = re.sub(r'<link rel="stylesheet" href="/assets/css/explain\.css[^"]*">', '', _t)
_t = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r'\1홍라이프 도구', _t)
_t = re.sub(r'(<meta name="twitter:image:alt" content=")[^"]*', r'\1홍라이프 도구', _t)
_t = re.sub(r'(<meta name="twitter:(?:title|description)" content=")[^"]*', r'\1', _t)
_t = _t.replace('/assets/og/pdf-hwp-to-pdf.png', '/assets/og/site.png')   # 수능·편입 페이지와 같은 사이트 공통 이미지
_tmp = tempfile.mkdtemp()
os.makedirs(os.path.join(_tmp, 'ipsi'))
open(os.path.join(_tmp, 'ipsi', 'pyeonip-2027.html'), 'w', encoding='utf-8').write(_t)
sys.path.insert(0, HERE)
_argv, sys.argv = sys.argv, [sys.argv[0], _tmp]
_spec = importlib.util.spec_from_file_location('gen_exams', os.path.join(HERE, 'gen_exams.py'))
GE = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(GE)   # build() 은 __main__ 에서만 돌아서 여기선 틀·도우미만 가져옴
sys.argv = _argv
GE.root = OUT
import suneung_layout as LY

# 기출 공통 틀(patch_gichul_nav)이 수능 학년도 페이지에만 붙이는 것 중 필요한 것: 새 창 풀기 + 저채도·얇은 글자
NEWWIN = r"""<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.omr-solve');if(!a)return;e.preventDefault();e.stopImmediatePropagation();
var p=new URLSearchParams();p.set('embed','1');['n','c','t','key','name','pdf','secs','sa','pts'].forEach(function(k){if(a.dataset[k])p.set(k,a.dataset[k])});
var u='/ipsi/omr.html?'+p.toString(),w=window.open(u,'sgsolve','width='+Math.min(1400,screen.availWidth)+',height='+screen.availHeight);if(!w)location.href=u;else try{w.focus()}catch(_){}},true);</script>"""
HP_CSS = ('<style id="hp-css">'
          'html body main h1{font-weight:600;letter-spacing:-.3px}html body main h1 b{font-weight:600}html body main h2{font-weight:600}html body main h3{font-weight:600}'
          '.sn-ex h2{font-weight:600}.sn-fl a.sn-n{font-weight:600}html body .sn-fl a.omr-solve{font-weight:600}'
          '.hp-k{display:inline-block;margin-left:6px;font-size:11.5px;font-weight:600;color:#4E5380;background:#F1F2F7;border:1px solid #DCDDE8;border-radius:6px;padding:0 6px;line-height:18px;vertical-align:1px}'
          '.hp-src{margin:10px 0 0;padding:9px 12px;border-radius:10px;background:#F6F6FB;border:1px solid #E6E7F2;font-size:12.5px;color:#3E4260;line-height:1.6}'
          '.hp-t{width:100%;border-collapse:collapse;font-size:14px}.hp-t th,.hp-t td{padding:8px 6px;border-bottom:1px solid #E3E7EE;text-align:left;vertical-align:top;word-break:keep-all}'
          '.hp-t th{color:#4D5480;font-weight:600;white-space:nowrap}'
          '</style>')

TIMER = [('국어', 80), ('수학', 100), ('영어', 70), ('한국사', 30)]
TIMER_HTML = ('<section class="card" id="timer"><h2>실전 타이머 (학력평가 시험 시간)</h2>'
              '<p class="gc-src" style="margin:0 0 10px">과목을 고르고 시작을 누르면 실제 시험 시간만큼 거꾸로 세요. 끝나면 소리와 진동으로 알려요. 화면을 닫아도 시작한 시각 기준으로 다시 맞춰져요.</p>'
              '<div class="tm" role="group" aria-label="과목">' +
              ''.join('<button type="button" data-m="%d" aria-pressed="%s">%s<br><small>%d분</small></button>' % (m, 'true' if i == 0 else 'false', n, m) for i, (n, m) in enumerate(TIMER)) +
              '</div><div class="tm-o"><b id="tmv">80:00</b><span id="tml">국어 · 80분</span></div>'
              '<div class="tm-c"><button type="button" id="tms">시작</button><button type="button" id="tmr">처음으로</button></div></section>')


def sname(v):
    s, y = v['sub'], v['y']
    if s == '국어':
        return '언어' if v['cat'] == '언어' and y <= 2013 else '국어'
    m = re.match(r'(국어|수학|수리|영어)(A|B|가|나)형?$', s)
    if m:
        return '%s %s형' % (m.group(1), m.group(2))
    return s


def time_of(v):
    if v['base'] == 'kor':
        return 90 if sname(v).startswith('언어') else 80
    return {'math': 100, 'eng': 70, 'hist': 30}[v['base']]


def pdf_url(rel):
    return '/gichul-gong8/hp/' + rel


def mb(n):
    return ('%.1fMB' % (n / 1e6)) if n >= 1e6 else ('%dKB' % max(1, round(n / 1e3)))


def exam_name(v, short=False):
    if v['kind'] == 'yebi':
        return '수능 예비시행' if short else v['note']
    return '%d월 모의고사' % v['mon'] if short else '%d월 전국연합학력평가' % v['mon']


def solve_btn(rel, v, text='▶ 바로 풀기', cls='btn omr-solve'):
    k = KEYS.get(rel)
    n = k['n'] if k else v['n']
    d = 'data-pdf="%s" data-n="%d" data-c="5" data-t="%d"' % (E(pdf_url(rel)), n, time_of(v))
    nm = '%d %s %s %s' % (v['y'], GN[v['g']], ('%d월' % v['mon']) if v['kind'] == 'hp' else '수능 예비시행', sname(v))
    if k:
        d += ' data-key="%s"' % E(k['key'])
        if k.get('pts'):
            d += ' data-pts="%s"' % E(k['pts'])
        if k.get('sa'):
            d += ' data-sa="%s"' % E(k['sa'])
    elif v['base'] == 'math' and n == 30 and v['y'] >= 2014:
        d += ' data-sa="22-30"'
    d += ' data-name="%s"' % E(nm)
    tip = 'OMR로 풀고 바로 채점 (EBSi 정답)' if k else 'OMR로 풀기 · 정답은 OMR의 정답 입력으로 넣어 채점'
    return '<a class="%s" %s title="%s">%s</a>' % (cls, d, tip, text)


def file_row(rel, v):
    u = pdf_url(rel)
    nm = E(sname(v))
    k = KEYS.get(rel)
    links = '<a href="%s" target="_blank" rel="noopener">문제 PDF</a>' % u
    if v.get('ans'):
        links += '<a class="a" href="/gichul-gong8/hp/%s" target="_blank" rel="noopener">정답</a>' % v['ans']
    else:
        links += '<a class="a" href="%s" target="_blank" rel="noopener nofollow">정답·해설 (EBSi)</a>' % EBSI
    meta = '%d쪽 · %s · %d문항 · %d분%s' % (v['pages'], mb(v['size']), (k or v)['n'], time_of(v), ' · 바로 채점' if k else '')
    return ('<div class="sn-f"><div class="sn-fl">%s<a class="sn-n" href="%s" target="_blank" rel="noopener" title="%d %s %s %s 문제 PDF">%s</a>'
            '<a class="sn-dl" href="%s" download aria-label="%s 문제 받기">%s</a>%s</div>'
            '<p class="sn-m">%s</p><div class="sn-l">%s</div></div>') % (
        LY.file_icon('pdf'), u, v['y'], GN[v['g']], exam_name(v, True), sname(v), nm, u, nm, LY.DLI, solve_btn(rel, v), meta, links)


def by_grade():
    G = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    for rel, v in CAT.items():
        G[v['g']][v['y']][(v['mon'], v['kind'])].append((rel, v))
    for g in G:
        for y in G[g]:
            for m in G[g][y]:
                G[g][y][m].sort(key=lambda rv: (BASE_ORDER[rv[1]['base']], VAR_ORDER.get(rv[1]['slug'].split('-')[1] if '-' in rv[1]['slug'] else '', 9)))
    return G


def mons_of(exams):
    return sorted(exams, key=lambda mk: -mk[0])


def mon_label(mk):
    return '%d월' % mk[0] if mk[1] == 'hp' else '수능 예비시행'


def subj_list(items):
    out = []
    for _, v in items:
        n = sname(v)
        if n not in out:
            out.append(n)
    return '·'.join(out)


def year_page(g, y, exams, years):
    gn = GN[g]
    path = '/ipsi/gichul/%s-%d.html' % (g, y)
    ms = mons_of(exams)
    hp_ms = [m for m, k in sorted(exams) if k == 'hp']
    mtxt = '·'.join(str(m) for m in hp_ms)
    nkeys = sum(1 for mk in exams for rel, _ in exams[mk] if rel in KEYS)
    total = sum(len(exams[mk]) for mk in exams)
    title = '%s 모의고사 %d 기출 문제 PDF%s (%s월 학평)' % (gn, y, ' · 정답' if nkeys else '', mtxt) if hp_ms else '%s %d 수능 예비시행 기출 문제 PDF' % (gn, y)
    desc = ('%d년 %s 모의고사(전국연합학력평가) %s월 기출문제 PDF를 국어·수학·영어·한국사 과목별로 모았어요. '
            '문제 PDF를 바로 열거나 받고, ▶ 바로 풀기로 새 창에서 문제를 보며 OMR로 풀어 채점해요. 출제 시·도교육청과 시험 시간도 정리했어요.') % (y, gn, mtxt)
    cr, crld = GE.crumb(('수능·모의평가 기출', '/ipsi/gichul/'), ('%s 모의고사' % gn, '/ipsi/gichul/%s/' % g), ('%d년' % y, ''))
    cards, jump = [], []
    for i, mk in enumerate(ms):
        items = exams[mk]
        v0 = items[0][1]
        anc = 'm%d' % mk[0] if mk[1] == 'hp' else 'yebi'
        last = i == len(ms) - 1
        if mk[1] == 'hp':
            h2 = '%d년 %s %d월 전국연합학력평가 <span>(%s 출제%s)</span>' % (y, gn, mk[0], E(v0['org']), (' · ' + E(v0['note'])) if v0['note'] else '')
        else:
            h2 = '%s <span>(%d년 %d월 시행 · %s 대상 · %s)</span>' % (E(v0['note']), y, v0['held'], gn, E(v0['org']))
        kk = sum(1 for rel, _ in items if rel in KEYS)
        note = ('%s %d과목 문제지예요. 과목 이름을 누르면 문제 PDF가 열리고, <b>▶ 바로 풀기</b>를 누르면 새 창에서 문제를 보며 OMR로 풀어요. ' % (subj_list(items), len(items)) +
                ('정답이 들어 있어 다 풀면 바로 채점돼요.' if kk == len(items) else
                 '정답이 들어 있는 과목은 바로 채점되고, 나머지는 EBSi 정답표를 OMR의 <b>정답 입력</b>에 넣으면 채점돼요.' if kk else
                 'EBSi 정답표를 OMR의 <b>정답 입력</b>에 넣으면 원점수가 바로 나와요.'))
        src = '<p class="hp-src">%s</p>' % SRC_NOTE
        body = '<div class="sn-box">' + ''.join(file_row(rel, v) for rel, v in items) + '</div>'
        head = ('<section class="card sn-ex tool" id="tool"><span class="sn-anc" id="%s"></span>' % anc) if last else ('<section class="card sn-ex" id="%s">' % anc)
        cards.append(head + '<h2>%s</h2><p class="sn-note">%s</p>%s%s</section>' % (h2, note, body, src))
        jump.append('<a href="#%s">%s</a>' % (anc, mon_label(mk)))
    regions = ', '.join('%d월 %s' % (mk[0], exams[mk][0][1]['org']) for mk in sorted(exams) if mk[1] == 'hp')
    ans = ('<b>%d년 %s 모의고사</b>는 %s월 %d번 치러졌고, 이 페이지에 %d개 과목 문제지가 있어요. 출제는 %s이 맡았어요. ' % (y, gn, mtxt, len(hp_ms), total, regions) if hp_ms else '')
    if any(mk[1] == 'yebi' for mk in exams):
        ans += '2014학년도 수능 A·B형 도입을 앞두고 한국교육과정평가원이 %d년 5월 %s 학생을 대상으로 치른 <b>수능 예비시행</b> 문제도 함께 있어요. ' % (y, gn)
    ans += ('정답이 들어 있는 %d과목은 ▶ 바로 풀기에서 바로 채점돼요.' % nkeys) if nkeys else '▶ 바로 풀기는 문제 PDF와 OMR 답안지를 한 화면에 열어 줘요.'
    era = era_of(y)
    idx = years.index(y)
    newer = years[idx - 1] if idx > 0 else None
    older = years[idx + 1] if idx + 1 < len(years) else None
    nav = ('<nav class="gc-nav" aria-label="다른 연도">' +
           ('<a href="/ipsi/gichul/%s-%d.html">‹ %d년</a>' % (g, older, older) if older else '<span></span>') +
           '<a href="/ipsi/gichul/%s/">%s 모의고사 전체</a>' % (g, gn) +
           ('<a href="/ipsi/gichul/%s-%d.html">%d년 ›</a>' % (g, newer, newer) if newer else '<span></span>') + '</nav>')
    first = hp_ms[0] if hp_ms else 5
    qa = [('%s 모의고사 %d 기출은 어디서 받나요?' % (gn, y),
           '이 페이지에서 %d년 %s %s월 학력평가 문제 PDF를 과목별로 바로 열거나 받을 수 있어요. 원래 자료는 EBSi(한국교육방송공사) 기출문제 서비스에 있어요.' % (y, gn, mtxt)),
          ('%s 모의고사는 누가 출제하나요?' % gn,
           '전국연합학력평가는 시·도교육청이 돌아가며 출제해요. %d년에는 %s이 출제했어요.' % (y, regions) if regions else '이 시험은 한국교육과정평가원이 시행한 수능 예비시행이에요.'),
          ('%d년 %s 모의고사 과목과 시간은?' % (y, gn),
           '%s를 봤어요. 시험 시간은 국어 80분, 수학 100분, 영어 70분, 한국사 30분이에요(옛 언어 영역은 90분). 아래 실전 타이머로 같은 시간에 맞춰 풀 수 있어요.' % subj_list([iv for mk in exams for iv in exams[mk]])),
          ('바로 풀기는 어떻게 채점하나요?',
           '▶ 바로 풀기를 누르면 새 창에 문제 PDF와 OMR 답안지가 함께 열려요. ' + ('정답이 들어 있는 과목은 답을 다 고르면 원점수와 틀린 문항이 바로 나와요. ' if nkeys else '') +
           'EBSi 정답표를 OMR의 정답 입력 칸에 넣으면 문항별 배점으로 원점수를 계산해요.'),
          ('문제지를 인쇄해서 써도 되나요?',
           '개인 공부용으로 받아 인쇄해 푸는 것은 괜찮아요. 저작권은 출제한 시·도교육청에 있으니 다른 사람에게 배포하거나 판매하면 안 돼요.')]
    h1 = '%s 모의고사 %d <b>기출</b>' % (gn, y)
    lead = '%d년 %s 전국연합학력평가(%s월) 국어·수학·영어·한국사 문제 PDF를 시험별로 모았어요. 문제를 바로 열거나 받고, ▶ 바로 풀기로 OMR을 켜서 실전처럼 풀어 보세요.' % (y, gn, mtxt) if hp_ms else \
        '%d년 %s 대상 수능 예비시행 문제 PDF예요.' % (y, gn)
    jump_html = ''.join(jump) + '<a href="#timer">실전 타이머</a>'
    other = 'go2' if g == 'go1' else 'go1'
    main = ('<header class="top">%s<h1>%s</h1><p class="lead">%s</p><nav class="sn-jump" aria-label="바로 가기">%s</nav></header>' % (cr, h1, lead, jump_html)
            + ''.join(cards) +
            '<section class="card"><h2>%d년 %s 모의고사 한눈에 보기</h2><p class="sn-sum">%s</p></section>' % (y, gn, ans) +
            '<section class="card"><h2>%d년 %s 시험 체제</h2><p>%s</p></section>' % (y, gn, era) +
            TIMER_HTML +
            '<section class="card"><h2>%s 모의고사 기출, 이렇게 풀어 보세요</h2><ul>' % gn +
            '<li><b>시간 재고 한 번에:</b> 국어 80분, 수학 100분, 영어 70분, 한국사 30분 — 실제 시간에 맞춰 한 과목씩 끝까지 풀어요.</li>'
            '<li><b>OMR까지 실전처럼:</b> ▶ 바로 풀기로 답안지에 마킹하면 답 고르는 시간까지 연습돼요.</li>'
            '<li><b>틀린 문항만 다시:</b> 채점 뒤 틀린 번호를 적어 두었다가 일주일 뒤 다시 풀어요.</li>'
            '<li><b>3월 → 6월 → 9월 순서로:</b> 학기마다 범위가 넓어지니 같은 해 시험을 차례로 풀면 진도에 맞아요.</li></ul></section>'
            + GE.faq_html(qa) +
            '<section class="card">%s</section>' % nav +
            '<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul class="tlist">'
            '<li><a href="/ipsi/gichul/%s/"><b>%s 모의고사 전체</b><span>%d~%d년 시험별·과목별·연도별</span></a></li>' % (g, gn, years[-1], years[0]) +
            '<li><a href="/ipsi/gichul/%s/"><b>%s 모의고사 기출</b><span>전국연합학력평가 문제 PDF · 바로 풀기</span></a></li>' % (other, GN[other]) +
            '<li><a href="/ipsi/gichul/"><b>수능·모의평가 기출</b><span>평가원 수능·6월·9월 모평 문제·정답</span></a></li>'
            '<li><a href="/ipsi/omr.html"><b>OMR 답안지 채점기</b><span>정답 입력하고 원점수 바로 계산</span></a></li></ul></section>')
    ld = [crld, GE.faq_ld(qa), {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": SITE + path, "description": desc,
                                "inLanguage": "ko", "dateModified": CHECKED,
                                "isBasedOn": {"@type": "WebSite", "name": "EBSi 전국연합학력평가 기출문제", "url": EBSI},
                                "hasPart": [{"@type": "DigitalDocument", "name": '%d %s %s %s 문제' % (y, gn, mon_label(mk), sname(v)), "url": SITE + pdf_url(rel), "encodingFormat": "application/pdf"}
                                            for mk in ms for rel, v in exams[mk]]}]
    return GE.page(path, title + ' | 홍라이프 도구', desc, main, ld, GE.TIMER_JS + NEWWIN, LY.YEAR_CSS + HP_CSS)


def era_of(y):
    if y <= 2011:
        return '이 시기 학력평가는 언어·수리·외국어(영어) 영역 체제였어요. 고2 수리는 가형(자연계)과 나형(인문계)으로 나뉘었고, 언어·외국어에는 듣기 평가가 있었어요. 지금 시험과 과목 구성이 다르니 같은 개념을 묻는 문항 위주로 풀면 좋아요.'
    if y <= 2013:
        return '2014학년도 수능 A·B형(수준별) 도입을 앞둔 시기라, 고2 학력평가 일부는 국어·수학·영어 A형·B형으로 나뉘어 치러졌어요. 고1은 국어(언어)·수학·영어 공통 시험이었어요.'
    if y <= 2016:
        return '수능이 국어·수학·영어 A/B형(수준별)으로 치러지던 시기예요. 고2 학력평가도 수학 A·B형처럼 나뉜 과목이 있고, 고1은 공통 시험이에요. 한국사는 사회탐구 시간에 함께 치렀어요.'
    if y <= 2021:
        return '국어는 하나로 합쳐지고, 고2 수학은 가형·나형으로 나뉘어 치른 시기예요(고1은 공통 수학). 한국사는 필수 과목으로 따로 봤고, 영어는 절대평가로 바뀌었어요.'
    return '문·이과 통합 교육과정 시기예요. 고1은 공통 국어·수학·영어·한국사를, 고2도 선택과목 없이 국어·수학·영어·한국사를 봐요. 영어·한국사는 절대평가예요.'


def hub_page(g, Y):
    gn = GN[g]
    path = '/ipsi/gichul/%s/' % g
    years = sorted(Y, reverse=True)
    lo, hi = years[-1], years[0]
    n_all = sum(len(Y[y][mk]) for y in Y for mk in Y[y])
    n_keys = sum(1 for rel, v in CAT.items() if v['g'] == g and rel in KEYS)
    allm = sorted({mk[0] for y in Y for mk in Y[y] if mk[1] == 'hp'})
    title = '%s 모의고사 기출 문제 PDF%s %d~%d (3·6·9·11월 학평)' % (gn, ' · 정답' if n_keys else '', lo, hi)
    desc = ('%s 모의고사(전국연합학력평가) %d~%d년 기출 %d개 과목 문제 PDF를 시험별·과목별·연도별로 모았어요. '
            '3월·6월·9월·10월·11월 학평 국어·수학·영어·한국사 문제를 바로 열고, ▶ 바로 풀기로 OMR 채점까지 해요.') % (gn, lo, hi, n_all)
    cr, crld = GE.crumb(('수능·모의평가 기출', '/ipsi/gichul/'), ('%s 모의고사' % gn, ''))
    SG = {'kor': '국어', 'math': '수학', 'eng': '영어', 'hist': '한국사'}
    rows = []
    for y in years:
        for mk in mons_of(Y[y]):
            for rel, v in Y[y][mk]:
                e = 'm%d' % mk[0] if mk[1] == 'hp' else 'yebi'
                ic = '%d월' % mk[0] if mk[1] == 'hp' else '예비'
                rows.append('<a class="gl-i" href="/ipsi/gichul/%s-%d.html#%s" data-y="%d" data-e="%s" data-s="%s"><i style="background:%s">%s</i>'
                            '<span><b>%d %s %s %s 문제</b> <em>▶ 바로 풀기</em><small>%s 출제 · %d쪽 · %d문항%s</small></span></a>' % (
                                g, y, e, y, e, SG[v['base']], MON_COL.get(mk[0], '#6E72A0'), ic, y, gn,
                                ('%d월 모의고사' % mk[0]) if mk[1] == 'hp' else '수능 예비시행', E(sname(v)),
                                E(v['org']), v['pages'], (KEYS.get(rel) or v)['n'], ' · 정답 포함' if rel in KEYS else ''))
    echips = [('전체', '')] + [('%d월' % m, 'm%d' % m) for m in allm] + ([('수능 예비시행', 'yebi')] if any(mk[1] == 'yebi' for y in Y for mk in Y[y]) else [])
    chips = lambda m, items: ('<div class="gl-chips" data-m="%s"%s>' % (m, '' if m == 'e' else ' hidden') +
                              ''.join('<button type="button" data-v="%s"%s>%s</button>' % (v, ' class=on' if not v else '', n) for n, v in items) + '</div>')
    tool = ('<section class="card tool" id="tool">'
            '<div class="gl-hd"><b>%s 모의고사</b><span>· %d~%d년 · 문제 PDF · 바로 풀기</span></div>' % (gn, lo, hi) +
            '<div class="gl-tabs"><button type="button" class="on" data-m="e">시험별</button><button type="button" data-m="s">과목별</button>'
            '<button type="button" data-m="y">연도별</button><span class="gl-st">%d개 · 최신순</span></div>' % len(rows)
            + chips('e', echips) + chips('s', [('전체', ''), ('국어', '국어'), ('수학', '수학'), ('영어', '영어'), ('한국사', '한국사')])
            + chips('y', [('전체', '')] + [(str(y), str(y)) for y in years])
            + '<div class="gl-list">' + ''.join(rows) + '</div><p class="gl-none" hidden>조건에 맞는 기출이 없어요.</p><div class="gl-pg"></div>'
            '<p class="note">줄을 누르면 그 연도 페이지에서 과목별 문제 PDF와 <b>▶ 바로 풀기</b>가 나와요. 바로 풀기는 문제와 OMR 답안지를 새 창에 함께 열어 줘요.</p>'
            '<p class="hp-src">%s</p></section>' % SRC_NOTE)
    nm = {'e': {'m%d' % m: '%d월' % m for m in allm}}
    nm['e']['yebi'] = '수능 예비시행'
    js = LY.LIST_JS.replace('var NM={e:{su:"수능",m9:"9월 모평",m6:"6월 모평"}};', 'var NM=%s;' % json.dumps(nm, ensure_ascii=False)).replace('F.y+"학년도"', 'F.y+"년"')
    assert js != LY.LIST_JS
    cards = ''.join('<li><a href="/ipsi/gichul/%s-%d.html"><b>%d년</b><span>%s</span></a></li>' % (
        g, y, y, ' · '.join(mon_label(mk) for mk in sorted(Y[y]))) for y in years)
    # 시험별 출제 교육청(가장 최근 해 기준)
    org = {}
    for y in sorted(Y):
        for mk in Y[y]:
            if mk[1] == 'hp':
                org[mk[0]] = (Y[y][mk][0][1]['org'], y)
    orgt = ''.join('<tr><td>%d월</td><td>%s</td><td>%d년 기준</td></tr>' % (m, E(o), yy) for m, (o, yy) in sorted(org.items()))
    cnt = collections.Counter(v['base'] for rel, v in CAT.items() if v['g'] == g)
    ans = ('<b>%s 모의고사(전국연합학력평가)</b> 기출을 %d년부터 %d년까지 %d개 연도, %d개 과목 문제지로 모았어요 — 국어 %d · 수학 %d · 영어 %d · 한국사 %d. ' % (
        gn, lo, hi, len(years), n_all, cnt['kor'], cnt['math'], cnt['eng'], cnt['hist']) +
           ('그중 %d과목은 정답이 들어 있어 바로 채점돼요. ' % n_keys if n_keys else '') +
           '문제 PDF는 홍라이프 서버에서 바로 열리고, ▶ 바로 풀기로 OMR 답안지를 함께 열어 실전처럼 풀 수 있어요.')
    other = 'go2' if g == 'go1' else 'go1'
    qa = [('%s 모의고사 기출은 몇 년 치가 있나요?' % gn,
           '%d년부터 %d년까지 %d개 연도의 %s 전국연합학력평가 문제지 %d개가 있어요. 연도별 탭이나 아래 연도 목록에서 고르면 돼요.' % (lo, hi, len(years), gn, n_all)),
          ('%s 모의고사는 1년에 몇 번 보나요?' % gn,
           '해마다 3월·6월·9월에 보고, 2학기 마지막 시험은 11월(최근에는 10월)에 봐요. %d년에는 %s월에 치렀어요.' % (hi, '·'.join(str(mk[0]) for mk in sorted(Y[hi]) if mk[1] == 'hp'))),
          ('%s 모의고사는 누가 출제하나요?' % gn,
           '시·도교육청이 돌아가며 출제해요. 최근에는 ' + ', '.join('%d월 %s' % (m, o) for m, (o, yy) in sorted(org.items()) if yy == hi) + '이 맡았어요.'),
          ('수능 모의평가와 무엇이 다른가요?',
           '6월·9월 모의평가는 한국교육과정평가원이 고3·재수생을 대상으로 내는 시험이고, 전국연합학력평가는 시·도교육청이 고1·고2·고3 재학생을 대상으로 내는 시험이에요. %s 학평은 그 학년 진도에 맞춘 범위로 나와요.' % gn),
          ('정답과 해설은 어디서 보나요?',
           '정답이 들어 있는 과목은 ▶ 바로 풀기에서 바로 채점돼요. 나머지 과목의 정답표와 해설은 EBSi 기출문제 서비스에서 볼 수 있고, 정답을 OMR의 정답 입력 칸에 넣으면 원점수가 나와요.'),
          ('문제지를 인쇄해서 써도 되나요?',
           '개인 공부용으로 받아 인쇄해 푸는 것은 괜찮아요. 저작권은 출제한 시·도교육청에 있으니 다른 사람에게 배포하거나 판매하면 안 돼요.')]
    main = ('<header class="top">%s<h1>%s 모의고사 <b>기출</b></h1>' % (cr, gn) +
            '<p class="lead">%s 전국연합학력평가(학평) 기출 문제 PDF를 시험·과목·연도별로 정리했어요. 줄을 누르면 과목별 문제 PDF와 ▶ 바로 풀기가 나와요.</p></header>' % gn
            + tool +
            '<section class="card"><h2>%s 모의고사 기출 한눈에 보기</h2><p class="sn-sum">%s</p></section>' % (gn, ans) +
            '<section class="card"><h2>연도별 기출 (%d개 연도)</h2><ul class="gy">%s</ul></section>' % (len(years), cards) +
            '<section class="card"><h2>시험별 출제 교육청</h2><div style="overflow-x:auto"><table class="hp-t"><thead><tr><th>시험</th><th>출제</th><th>기준</th></tr></thead><tbody>%s</tbody></table></div>'
            '<p class="gc-src" style="margin:8px 0 0">EBSi 기출 자료에 적힌 출제 교육청이에요. 해마다 바뀔 수 있어요.</p></section>' % orgt +
            '<section class="card"><h2>시기별 시험 체제</h2><div style="overflow-x:auto"><table class="hp-t"><thead><tr><th>연도</th><th>체제</th></tr></thead><tbody>' +
            ''.join('<tr><td>%s</td><td>%s</td></tr>' % (a, era_of(b).split('.')[0] + '.') for a, b in (('~2011', 2011), ('2012~2013', 2013), ('2014~2016', 2016), ('2017~2021', 2021), ('2022~', 2026))) +
            '</tbody></table></div></section>'
            + TIMER_HTML + GE.faq_html(qa) +
            '<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul class="tlist">'
            '<li><a href="/ipsi/gichul/%s/"><b>%s 모의고사 기출</b><span>전국연합학력평가 문제 PDF · 바로 풀기</span></a></li>' % (other, GN[other]) +
            '<li><a href="/ipsi/gichul/"><b>수능·모의평가 기출</b><span>평가원 수능·6월·9월 모평 문제·정답</span></a></li>'
            '<li><a href="/ipsi/suneung-2027.html"><b>2027 수능 등급컷·백분위</b><span>표준점수 정방향·역방향 환산</span></a></li>'
            '<li><a href="/ipsi/omr.html"><b>OMR 답안지 채점기</b><span>정답 입력하고 원점수 바로 계산</span></a></li></ul></section>')
    ld = [crld, GE.faq_ld(qa), {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": SITE + path,
                                "description": desc, "inLanguage": "ko", "dateModified": CHECKED,
                                "isBasedOn": {"@type": "WebSite", "name": "EBSi 전국연합학력평가 기출문제", "url": EBSI},
                                "hasPart": [{"@type": "WebPage", "url": "%s/ipsi/gichul/%s-%d.html" % (SITE, g, y), "name": "%s 모의고사 %d 기출" % (gn, y)} for y in years]}]
    return GE.page(path, title + ' | 홍라이프 도구', desc, main, ld, GE.TIMER_JS + js, LY.LIST_CSS + HP_CSS)


def main():
    G = by_grade()
    made = []
    for g in ('go1', 'go2'):
        years = sorted(G[g], reverse=True)
        for y in years:
            made.append(year_page(g, y, G[g][y], years))
        made.append(hub_page(g, G[g]))
    print('hakpyeong pages:', len(made), '→', os.path.join(OUT, 'ipsi', 'gichul'))
    return made


if __name__ == '__main__':
    main()
