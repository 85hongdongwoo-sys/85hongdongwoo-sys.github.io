#!/usr/bin/env python3
"""2026 국가직 9급 공채(일반행정) 기출 — 5과목 한 번에(100문항·100분) + 과목만 풀기(20문항·20분)
→ overlay/ipsi/gong9-2026-gukga.html
문제지·최종정답: 인사혁신처 국가공무원 채용시스템(gongmuwon.gosi.kr) 공식 공개 자료 → overlay/gichul/gong9/
회차 페이지 틀(문항 지도·파일 목록·체감 난이도)은 소방 승진 기출 페이지와 같은 코드를 씀.
실행: python3 build/newpages/gen_gong9_gukga_2026.py"""
import html, json, os, re, sys
from urllib.parse import urlencode
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_sobang_seungjin_gichul as S
G = S.G

F = '/gichul/gong9/'
Y = 2026
# 인사혁신처 최종정답(2026-04-13 공개) — 가책형
SUBS = [('국어', 'kor', '공통', '31432314422342421431'),
        ('영어', 'eng', '공통', '23112433321144423124'),
        ('한국사', 'his', '공통', '31344412244231114342'),
        ('행정법총론', 'admlaw', '전문', '21334113434243231122'),
        ('행정학개론', 'admin', '전문', '23344241123413214322')]
EXF = 'gukga9-2026-ilhaeng'


def url(pdf, n, t, key, name, ex, secs=None):
    q = dict(pdf=pdf, n=n, c=4, t=t, key=key, name=name, embed=1, ex=ex)
    if secs:
        q['secs'] = secs
    return '/ipsi/omr.html?' + urlencode(q)


FULL = url(F + '%d-gukga9-ilhaeng.pdf' % Y, 100, 100, ''.join(k for *_, k in SUBS), '2026 국가직 9급 일반행정 5과목', EXF,
           '|'.join('%s:20' % s for s, *_ in SUBS))
one = {c: url(F + '%d-gukga9-%s.pdf' % (Y, c), 20, 20, k, '2026 국가직 9급 %s' % s, 'gukga9-2026-' + c) for s, c, _, k in SUBS}

# 문항 지도 (과목 탭 + 20칸, 가운데 바로풀기)
stabs = ''.join('<button type="button" class="gx-st%s" data-s="%d">%s</button>' % (' on' if j == 0 else '', j, s) for j, (s, *_) in enumerate(SUBS))
grids = []
for j, (s, c, _, k) in enumerate(SUBS):
    cells = []
    for q in range(1, 21):
        cells.append('<button type="button" class="gx-c" data-q="%d" data-a="%s"><b>%d</b><span>정답 %s</span></button>' % (q, k[q - 1], q, S.CIR[int(k[q - 1]) - 1]))
        if q == 12:
            u = html.escape(one[c])
            cells.append('<a class="gx-go sg-solve" href="%s" data-href="%s">▶<br>%s만</a>' % (u, u, s if len(s) <= 3 else '이 과목'))
    grids.append('<div class="gx-grid" data-s="%d"%s>%s</div>' % (j, '' if j == 0 else ' hidden', ''.join(cells)))

FU = html.escape(FULL)
solo = ''.join('<a class="gx-solo sg-solve" href="%s" data-href="%s"><b>%s</b><span>%s · 20문항 · 20분</span></a>'
               % (html.escape(one[c]), html.escape(one[c]), s, kind) for s, c, kind, _ in SUBS)
files = (S.frow('2026 국가직 9급 일반행정 5과목 문제 (한 파일)', F + '2026-gukga9-ilhaeng.pdf', '2026-04-04 · 가책형 · ' + S.size(F + '2026-gukga9-ilhaeng.pdf'),
                '<a class="gx-omr sg-solve" href="%s" data-href="%s">▶ 바로 풀기</a>' % (FU, FU))
         + ''.join(S.frow('%s 문제' % s, F + '2026-gukga9-%s.pdf' % c, '가책형 · 20문항 · ' + S.size(F + '2026-gukga9-%s.pdf' % c),
                          '<a class="gx-omr sg-solve" href="%s" data-href="%s">▶ 바로 풀기</a>' % (html.escape(one[c]), html.escape(one[c]))) for s, c, _, _ in SUBS)
         + S.frow('최종정답 (51과목 전체)', F + '2026-gukga9-dap.pdf', '2026-04-13 · 인사혁신처 · ' + S.size(F + '2026-gukga9-dap.pdf'))
         + S.frow('문제+정답 한 번에 (ZIP)', F + '2026-gukga9-ilhaeng.zip', S.size(F + '2026-gukga9-ilhaeng.zip')))

style = re.search(r'<style>.*?</style>', S.TOOL[0], re.S).group(0)
style = style.replace('</style>', '''.gx-full{display:flex;align-items:center;justify-content:center;min-height:52px;margin:12px 0 0;border-radius:26px;background:#4A4FB8;color:#fff!important;font-size:16px;font-weight:800;text-decoration:none!important;max-width:460px}
.gx-solos{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:6px;margin:8px 0 0;max-width:680px}
.gx-solo{min-height:54px;border:1px solid #C9CDE6;border-radius:14px;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;text-decoration:none!important;color:#1B1E3A!important;padding:4px}
.gx-solo b{font-size:14.5px}.gx-solo span{font-size:11.5px;color:#4D5480}.gx-solo:hover{border-color:#4A4FB8}
.gx-h4{margin:16px 0 0;font-size:15px;font-weight:800;color:#1B1E3A}
</style>''')
script = S.TOOL[1].replace("s*25+q-1", "s*(+p.getAttribute('data-per')||25)+q-1")

TOOL = ('<section class="card tool" id="tool">' + style +
        '<h2>2026 국가직 9급 일반행정 (4월 4일 시행)</h2>'
        '<p class="note">국어·영어·한국사·행정법총론·행정학개론 5과목, 과목마다 20문항이에요. 실제처럼 <b>100분 동안 한 번에</b> 풀거나, <b>과목 하나만 20분</b>으로 풀 수 있어요. 문제지와 OMR이 새 창에 함께 뜨고, 다 칠하면 바로 채점돼요.</p>'
        '<div class="gx-box gx-files">%s</div>'
        '<a class="gx-full sg-solve" href="%s" data-href="%s">▶ 5과목 한 번에 · 100문항 · 100분</a>'
        '<p class="gx-h4">과목만 풀기</p><div class="gx-solos">%s</div>'
        '<div class="gx-p" data-i="0" data-ex="%s" data-per="20" data-subs="%s">'
        '<div class="gx-box gx-map"><div class="gx-bh"><h3>문항 지도</h3><span>빨간 칸 = 정답률 50%% 아래</span></div>'
        '<div class="gx-stabs">%s</div>%s<p class="gx-info" aria-live="polite">번호를 누르면 정답과 다른 사람들 정답률이 나와요. 정답은 인사혁신처 최종정답이에요.</p></div>'
        '<div class="gx-box gx-wrong" hidden><h3>많이 틀린 문항</h3><div class="gx-wl"></div><p class="gx-small">5과목 한 번에 풀기로 채점한 사람들의 정답률이에요.</p></div></div>'
        '<div class="gx-vt"><p>체감 난이도 <span class="gx-vn"></span></p><div class="gx-vs">%s</div></div></section>'
        % (files, FU, FU, solo, EXF, html.escape('|'.join(s for s, *_ in SUBS)), stabs, ''.join(grids), S.VOTE), script)

P = dict(slug='gong9-2026-gukga', url='/ipsi/gong9-2026-gukga.html', sec=('시험·공부', '/ipsi/'),
  crumb3=' › 2026 국가직 9급 기출', nosafe=True, warn='',
  name='2026 국가직 9급 기출 — 일반행정 5과목 문제·정답, 바로 풀고 채점',
  h1='2026 국가직 9급 <b>기출 바로 풀기</b>',
  lead='2026년 4월 4일 치른 국가공무원 9급 공채 필기시험(일반행정) 5과목을 실제 시험처럼 풀어 봐요. 5과목을 100분에 한 번에 풀거나 과목 하나만 20분에 풀고, 인사혁신처 최종정답으로 바로 채점해요.',
  desc='2026 국가직 9급 공채 필기 기출 문제 PDF와 최종정답(국어·영어·한국사·행정법총론·행정학개론). 바로 풀기로 문제지와 OMR을 한 화면에 띄워 100분 실전 또는 과목별 20분으로 풀고 과목별 점수를 바로 확인해요.',
  tool=TOOL,
  rel=('<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>'
    '<li><a href="/ipsi/gong9.html"><b>공무원 9급 기출 모음</b><span>연도·과목별 공식 PDF 받는 곳</span></a></li>'
    '<li><a href="/ipsi/sobang-seungjin-gichul.html"><b>소방 승진시험 기출</b><span>소방위·장·교 바로 풀기</span></a></li>'
    '<li><a href="/ipsi/omr.html"><b>OMR 채점기</b><span>어떤 시험이든 풀고 채점</span></a></li></ul></section>'),
  body=[
    ('2026 국가직 9급 필기시험 한눈에 보기',
     '<p>2026년 국가공무원 9급 공개경쟁채용 필기시험은 <b>4월 4일(토)</b>에 치러졌어요. 일반행정직은 <b>국어·영어·한국사</b>(공통 3과목)와 <b>행정법총론·행정학개론</b>(전문 2과목)을 보고, 과목마다 20문항씩 모두 100문항을 <b>100분</b> 동안 풀어요. 모든 문항은 ①~④ 가운데 하나를 고르는 4지선다예요.</p>'
     '<div class="scroll"><table><thead><tr><th>과목</th><th>구분</th><th>문항</th><th>바로 풀기</th></tr></thead><tbody>'
     + ''.join('<tr><td>%s</td><td>%s</td><td>20문항</td><td>20분</td></tr>' % (s, k) for s, _, k, _ in SUBS) +
     '</tbody></table></div>'
     '<p>직렬마다 전문과목이 다르니, 다른 직렬은 공식 사이트의 과목별 문제를 참고하세요.</p>'),
    ('바로 풀기는 이렇게 써요',
     '<ol><li><b>▶ 5과목 한 번에</b>를 누르면 5과목 문제지가 한 파일로 열리고, OMR도 과목마다 1~20번으로 나뉘어 나와요.</li>'
     '<li>약한 과목만 연습하려면 <b>과목만 풀기</b>에서 과목을 골라요. 그 과목 문제지와 20칸 OMR, 20분 타이머가 떠요.</li>'
     '<li>문제지 위에 펜·형광펜으로 필기할 수 있고, 필기는 그 기기에 남아요.</li>'
     '<li>마지막 칸까지 칠하면 <b>바로 채점</b> 버튼이 떠요. 과목별 100점 환산 점수와 평균, 틀린 문항이 바로 나와요.</li></ol>'),
    ('점수 계산과 합격선',
     '<p>과목마다 20문항이라 한 문항은 5점이에요. 예를 들어 국어 17개(85점), 영어 16개(80점), 한국사 18개(90점), 행정법총론 15개(75점), 행정학개론 16개(80점)를 맞히면 평균 82점이에요.</p>'
     '<p>실제 합격선은 직렬·지역마다 다르고, 선택과목이 있는 경우 조정점수를 쓰기도 해요. 여기 점수는 원점수 기준이라 실력 점검용으로 보고, 합격선은 인사혁신처 발표를 확인하세요. 한 과목이라도 40점 미만이면 과락이에요.</p>'),
  ],
  faq=[('문제지와 정답은 공식 자료인가요?', '네. 인사혁신처 국가공무원 채용시스템에 공개된 2026년 9급 공채 필기시험 가책형 문제지와 최종정답(2026-04-13 공개)이에요.'),
       ('시험 시간은 몇 분인가요?', '5과목 100문항을 100분 동안 풀어요. 과목만 풀기는 과목당 20분으로 맞춰 두었어요.'),
       ('책형이 다르면 정답도 다른가요?', '네. 책형마다 문항 순서가 달라요. 여기 문제지와 정답은 모두 가책형이에요.'),
       ('다른 직렬 과목도 있나요?', '지금은 일반행정 5과목부터 올렸어요. 다른 전문과목과 지난 연도는 차례로 늘려 갈 예정이에요.'),
       ('휴대폰에서도 풀 수 있나요?', '네. 화면이 좁으면 문제지 아래에 OMR이 이어서 나와요. 문제를 크게 보려면 PC나 태블릿이 편해요.')],
  src=('<li>문제지: 인사혁신처 국가공무원 채용시스템 「선택형 문제/정답」 9급 공개경쟁채용시험 2026 가책형 (2026-12-19 확인)</li>'
       '<li>정답: 인사혁신처 「2026년도 국가공무원 9급 공개경쟁채용 필기시험 최종정답 공개」 (2026-04-13 게시)</li>'))

if __name__ == '__main__':
    print('wrote', G.page(P))
