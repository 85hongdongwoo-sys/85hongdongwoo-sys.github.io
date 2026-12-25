#!/usr/bin/env python3
"""3단계 회차 페이지 (공기출 순서) — 국가직 9급 연도별. (2026-12-19)
순서: 제목 → 파일 목록(과목마다 ▶ 바로 풀기) → 일반행정 5과목 한 번에 → 어두운 문항 지도 → 체감 난이도 → (아래) 연도별 전체 목록.
입력: data/gosi/gukga9_catalog.txt, data/gosi/ans/gukga9_<y>.json {과목: "정답20자리"} (인사혁신처 최종정답 PDF에서 뽑음)
PDF 주소: BASE/<y>/<과목번호>.pdf  (과목번호 = 카탈로그 과목 목록 순서)"""
import html, json, os, re, sys
from urllib.parse import urlencode
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_sobang_seungjin_gichul as S
import gen_gichul_list as L
G = S.G
ROOT = L.ROOT
BASE = os.environ.get('GICHUL_BASE', '/gichul-gong/gukga9')
ILHAENG = ['국어', '영어', '한국사', '행정법총론', '행정학개론']


def omr(pdf, n, key, name, ex, secs=None):
    q = dict(pdf=pdf, n=n, c=4, t=n, key=key, name=name, embed=1, ex=ex)
    if secs:
        q['secs'] = secs
    return '/ipsi/omr.html?' + urlencode(q)


def build(y, row, ans, subs_all, date, sizes, bks=None):
    bks = bks or {}
    subs = sorted([s for s in row['s'] if s in ans], key=lambda x: (x not in L.COMMON + ILHAENG[3:], (L.COMMON + ILHAENG[3:]).index(x) if x in L.COMMON + ILHAENG[3:] else 0, x))
    bk = row['bk'][0]
    pdf = lambda s: '%s/%d/%d.pdf' % (BASE, y, subs_all.index(s))
    one = {s: omr(pdf(s), len(ans[s]), ans[s], '%d 국가직 9급 %s' % (y, s), 'gukga9-%d-%d' % (y, subs_all.index(s))) for s in subs}
    full = None
    if all(s in ans for s in ILHAENG):
        full = omr('%s/%d/ilhaeng.pdf' % (BASE, y), 100, ''.join(ans[s] for s in ILHAENG), '%d 국가직 9급 일반행정 5과목' % y, 'gukga9-%d-ilhaeng' % y,
                   '|'.join('%s:20' % s for s in ILHAENG))
    go = lambda u, t='▶ 바로 풀기': '<a class="gx-omr sg-solve" href="%s" data-href="%s">%s</a>' % (html.escape(u), html.escape(u), t)
    files = ''.join(S.frow('%s 문제' % s, pdf(s), '%s책형 · %d문항%s' % (bks.get(s, bk), len(ans[s]), (' · ' + sizes[s]) if sizes.get(s) else ''), go(one[s])) for s in subs)
    files += S.frow('최종정답 (%d과목 전체)' % len(row['s']), '%s/%d/dap.pdf' % (BASE, y), '인사혁신처 공식')
    # 문항 지도: 공통·일반행정 과목은 버튼, 나머지는 고르기
    shown = [s for s in subs if s in ILHAENG]
    stabs = ''.join('<button type="button" class="gx-st%s" data-s="%d">%s</button>' % (' on' if j == 0 else '', subs.index(s), s) for j, s in enumerate(shown))
    sel = '<select class="gx-ssel" aria-label="다른 과목 문항 지도"><option value="">다른 과목 ▾</option>%s</select>' % ''.join(
        '<option value="%d">%s</option>' % (subs.index(s), s) for s in subs if s not in shown)
    grids = []
    first = subs.index(shown[0]) if shown else 0
    for j, s in enumerate(subs):
        k = ans[s]
        cells = []
        for q in range(1, len(k) + 1):
            a = k[q - 1]
            lab = S.CIR[int(a) - 1] if a in '1234' else '모두'
            cells.append('<button type="button" class="gx-c" data-q="%d" data-a="%s"><b>%d</b><span>정답 %s</span></button>' % (q, a, q, lab))
            if q == 12:
                u = html.escape(one[s])
                cells.append('<a class="gx-go sg-solve" href="%s" data-href="%s">▶<br>%s</a>' % (u, u, s if len(s) <= 3 else '바로'))
        grids.append('<div class="gx-grid" data-s="%d"%s>%s</div>' % (j, '' if j == first else ' hidden', ''.join(cells)))
    style = re.search(r'<style>.*?</style>', S.TOOL[0], re.S).group(0).replace('</style>', '''.gx-full{display:flex;align-items:center;justify-content:center;min-height:52px;margin:12px 0 0;border-radius:26px;background:#4A4FB8;color:#fff!important;font-size:16px;font-weight:800;text-decoration:none!important;max-width:460px}
.gx-ssel{height:34px;border:1px solid #3A4170;border-radius:17px;background:#1B1E3A;color:#fff;font:inherit;font-size:13.5px;padding:0 10px;margin:0 0 0 4px}
.gx-files{max-height:560px;overflow:auto}
</style>''')
    script = S.TOOL[1].replace("s*25+q-1", "s*(+p.getAttribute('data-per')||25)+q-1")
    script += '<script>document.querySelectorAll(".gx-ssel").forEach(function(sl){sl.addEventListener("change",function(){var p=sl.closest(".gx-map");if(!sl.value)return;p.querySelectorAll(".gx-st").forEach(function(b){b.classList.remove("on")});p.querySelectorAll(".gx-grid").forEach(function(g){g.hidden=g.dataset.s!==sl.value})})})</script>'
    full_btn = ('<a class="gx-full sg-solve" href="%s" data-href="%s">▶ 일반행정 5과목 한 번에 · 100문항 · 100분</a>' % (html.escape(full), html.escape(full))) if full else ''
    tool = ('<section class="card tool" id="tool">' + style +
            '<h2>%d 국가직 9급 공채 필기 (%s 시행)</h2>' % (y, date) +
            '<p class="note">%d과목 문제지와 인사혁신처 최종정답이에요. 과목 옆 <b>▶ 바로 풀기</b>를 누르면 새 창에 문제지와 OMR이 함께 뜨고, 다 칠하면 바로 채점돼요.</p>' % len(subs) +
            '<div class="gx-box gx-files">%s</div>%s' % (files, full_btn) +
            '<div class="gx-p" data-i="0" data-ex="gukga9-%d" data-per="20" data-subs="%s">' % (y, html.escape('|'.join(subs))) +
            '<div class="gx-box gx-map"><div class="gx-bh"><h3>문항 지도</h3><span>번호를 누르면 정답</span></div><div class="gx-stabs">%s%s</div>%s'
            '<p class="gx-info" aria-live="polite">번호를 누르면 정답이 나와요. 정답은 인사혁신처 최종정답이에요.</p></div>'
            '<div class="gx-box gx-wrong" hidden><h3>많이 틀린 문항</h3><div class="gx-wl"></div></div></div>' % (stabs, sel, ''.join(grids)) +
            '<div class="gx-vt"><p>체감 난이도 <span class="gx-vn"></span></p><div class="gx-vs">%s</div></div></section>' % S.VOTE, script)
    P = dict(slug='g-gukga9-%d' % y, url='/ipsi/g/gukga9/%d.html' % y, sec=('시험·자격증', '/ipsi/'), crumb3=' › <a href="/ipsi/g/gukga9.html">국가직 9급</a> › %d' % y,
             nosafe=True, warn='', name='%d 국가직 9급 기출 — %d과목 문제·정답 바로 풀고 채점' % (y, len(subs)),
             h1='%d 국가직 9급 <b>기출</b>' % y,
             lead='%s 치른 국가공무원 9급 공채 필기시험 %d과목 문제지와 최종정답이에요. 과목별로 바로 풀고 채점하거나, 일반행정 5과목을 100분 실전으로 풀어요.' % (date, len(subs)),
             desc='%d 국가직 9급 기출문제 %d과목(국어·영어·한국사·행정법총론·행정학개론·세법·회계학 등) 문제지와 인사혁신처 최종정답. 바로 풀기로 문제지와 OMR을 한 화면에 띄워 채점해요.' % (y, len(subs)),
             tool=tool,
             rel='<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul><li><a href="/ipsi/g/gukga9.html"><b>국가직 9급 기출 전체</b><span>2007~2026 연도·직렬별</span></a></li>'
                 '<li><a href="/ipsi/exam-calendar.html?t=gong"><b>2027 공무원 시험 일정</b><span>국가직 9급 3월 27일</span></a></li></ul></section>',
             body=[('%d 국가직 9급 시험 개요' % y, '<p>%s에 치른 국가공무원 9급 공개경쟁채용 필기시험이에요. 모든 직렬이 국어·영어·한국사를 공통으로 보고, 직렬마다 전공 2과목을 봐요. 과목마다 20문항, 문항당 5점이에요. 문제지는 %s책형 기준이에요.</p>' % (date, bk)),
                   ('바로 풀기 쓰는 법', '<p>과목 옆 ▶ 바로 풀기를 누르면 새 창에 문제지와 답안지(OMR)가 같이 떠요. 문제를 보며 답을 칠하고, 다 칠하면 바로 채점 결과와 틀린 번호가 나와요. 문제지에 펜·형광펜으로 표시도 할 수 있어요.</p>')],
             faq=[('%d 국가직 9급 정답은 어디서 나온 건가요?' % y, '인사혁신처가 공개한 최종정답(이의제기 반영)이에요.'),
                  ('과목 하나만 풀 수 있나요?', '네. 과목 옆 ▶ 바로 풀기를 누르면 그 과목 20문항만 새 창에서 풀고 채점해요.'),
                  ('문제지를 받을 수 있나요?', '과목 이름을 누르면 PDF를 받을 수 있어요.')],
             src='<li>인사혁신처 국가공무원 채용시스템 「선택형 문제/정답」</li>')
    return P


def parse_answers(pdf_path):
    import pdfplumber
    out = {}
    with pdfplumber.open(pdf_path) as p:
        for pg in p.pages:
            for ln in (pg.extract_text() or '').split('\n'):
                m = re.match(r'^\d+\s+(.+?)\s+([가-힣A-Za-z0-9])\s+((?:[1-4]|[1-4][,·][1-4](?:[,·][1-4])*|전항|모두)(?:\s+(?:[1-4]|[1-4][,·][1-4](?:[,·][1-4])*|전항|모두)){19,24})\s*$', ln.strip())
                if m:
                    toks = m.group(3).split()
                    key = ''.join(t if t in '1234' else '0' for t in toks)   # 0 = 복수정답(모두 정답 처리)
                    out[re.sub(r'[\s·ㆍ]', '', m.group(1))] = key
    return out


if __name__ == '__main__':
    rows = {r['y']: r for r in L.load('gukga9_catalog.txt')}
    subs_all = open(os.path.join(ROOT, 'data', 'gosi', 'gukga9_catalog.txt'), encoding='utf-8').readline()[2:].strip().split(',')
    for y in map(int, sys.argv[1:]):
        aj = json.load(open(os.path.join(ROOT, 'data', 'gosi', 'ans', 'gukga9_%d.json' % y), encoding='utf-8'))
        norm = {re.sub(r'[\s·ㆍ]', '', s): s for s in subs_all}
        ans = {norm[re.sub(r'[\s·ㆍ]', '', k)]: v for k, v in aj['ans'].items() if re.sub(r'[\s·ㆍ]', '', k) in norm}
        print('wrote', G.page(build(y, rows[y], ans, subs_all, aj['date'], aj.get('sizes', {}), aj.get('bk', {}))), len(ans))
