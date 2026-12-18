#!/usr/bin/env python3
"""소방공무원 승진시험 기출 — 문제지 PDF 받기 + 새 창에서 바로 풀기(문제지·OMR·75분 타이머·과목별 점수)
→ overlay/ipsi/sobang-seungjin-gichul.html
문제지·정답은 소방청 공식 공개 자료(공지사항 '승진시험 문제 공개'·'확정답안 공개')를 받아 우리 사이트에 올려 둔다
(overlay/gichul/sobang/). 실행:
    python3 build/newpages/gen_sobang_seungjin_gichul.py"""
import html, json, os, sys
from urllib.parse import urlencode
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hwp'))
import gen_hwp_tools as G

F = '/gichul/sobang/'
# 소방청 확정답안 (2026-11-16 공개) — 과목 순서는 문제지 편철 순서와 같음
EXAMS = [
  dict(y=2026, rank='소방위', slug='wi', subs=['행정법', '소방법령Ⅳ', '소방전술'],
       key=['3244334133212224332131144', '3142314221342343234122132', '1342142434233124221133432']),
  dict(y=2026, rank='소방장', slug='jang', subs=['소방법령Ⅱ', '소방법령Ⅲ', '소방전술'], key=None),
  dict(y=2026, rank='소방교', slug='gyo', subs=['소방법령Ⅰ', '소방법령Ⅱ', '소방전술'],
       key=['1211434324132124143223243', '3344214333442421124123131', '4213234144341123132432232']),
]
NFA = 'https://www.nfa.go.kr/nfa/news/notice/?boardId=bbs_0000000000000009&mode=view&cntId='


def solve_url(e):
    q = dict(pdf=F + '%d-sobang-seungjin-%s.pdf' % (e['y'], e['slug']), n=75, c=4, t=75,
             secs='|'.join('%s:25' % s for s in e['subs']),
             name='%d 소방 승진시험 %s' % (e['y'], e['rank']), embed=1, ex='sobang-%d-%s' % (e['y'], e['slug']))
    if e['key']:
        q['key'] = ''.join(e['key'])
    return '/ipsi/omr.html?' + urlencode(q)


cards = []
for e in EXAMS:
    pdf = F + '%d-sobang-seungjin-%s.pdf' % (e['y'], e['slug'])
    dap = F + '%d-sobang-seungjin-%s-dap.pdf' % (e['y'], e['slug'])
    subs = ' · '.join(e['subs'])
    dap_btn = ('<a class="btn" href="%s" download>정답표 PDF</a>' % dap) if e['key'] else ''
    note = '정답 세팅됨 · 제출하면 바로 점수' if e['key'] else '정답 반영 준비 중 · 지금은 풀고 정답을 직접 넣어 채점'
    cards.append(
        '<div class="sg-card"><div class="sg-h"><b>%s</b><span>%d년 11월 7일 시행</span></div>'
        '<p class="sg-sub">%s <i>각 25문항 · 4지선다 · 75분</i></p>'
        '<div class="sg-btns"><a class="btn pri sg-solve" href="%s" data-href="%s">▶ 바로 풀기</a>'
        '<a class="btn" href="%s" download>문제지 PDF</a>%s<a class="btn" href="%s" download>ZIP 한 번에</a></div>'
        '<p class="sg-note">%s</p><p class="sg-diff" data-ex="%s"></p></div>' % (e['rank'], e['y'], subs, html.escape(solve_url(e)), html.escape(solve_url(e)), pdf, dap_btn, F + '%d-sobang-seungjin-%s.zip' % (e['y'], e['slug']), note, 'sobang-%d-%s' % (e['y'], e['slug'])))

TOOL = ("""<section class="card tool" id="tool"><style>
#tool h2{margin:20px 0 10px}#tool h2:first-of-type{margin-top:0}
.sg-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px;margin:10px 0}
.sg-card{padding:14px 16px;border-radius:16px;background:linear-gradient(135deg,#EEF0FF,#F5EEFF);border:1px solid #DAD6F7}
.sg-h{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}.sg-h b{font-size:20px;color:#1B1E3A}.sg-h span{font-size:13px;color:#4D5480}
.sg-sub{margin:6px 0 10px;font-size:14px;color:#2B2E5A;font-weight:600}.sg-sub i{display:block;font-style:normal;font-weight:500;color:#4D5480;font-size:13px;margin-top:2px}
.sg-btns{display:flex;flex-wrap:wrap;gap:6px}.sg-btns .btn{font-size:14px;padding:8px 13px}
.sg-btns .pri{background:#5B54B0;border-color:#5B54B0;color:#fff;font-weight:800}
.sg-note{margin:8px 0 0;font-size:12.5px;color:#4D5480}.sg-diff{margin:4px 0 0;font-size:12.5px;color:#2B2E5A;font-weight:700}.sg-diff:empty{display:none}
</style>
<h2 style="margin-top:0">2026 소방 승진시험 (위·장·교)</h2>
<p class="note"><b>▶ 바로 풀기</b>를 누르면 새 창에 <b>왼쪽 문제지 · 오른쪽 OMR 카드</b>가 함께 떠요. <b>시험 시작</b>을 누르면 75분 타이머가 돌고, 제출하면 과목별 점수와 평균, 틀린 문항이 바로 나와요. 문제지는 PDF로 받아 둘 수도 있어요.</p>
<div class="sg-grid">""" + ''.join(cards) + """</div>
</section>""", """<script>
document.querySelectorAll('.sg-solve').forEach(function(a){a.addEventListener('click',function(e){
 var w=window.open(a.getAttribute('data-href'),'sgsolve','width='+Math.min(1400,screen.availWidth)+',height='+screen.availHeight);
 if(w){e.preventDefault();try{w.focus();}catch(_){}}});});
var DL=['매우 어려움','어려움','보통','쉬움','매우 쉬움'];
document.querySelectorAll('.sg-diff').forEach(function(p){fetch('https://hl-rate.85hongdongwoo.workers.dev/x?e='+p.getAttribute('data-ex')).then(function(r){return r.json()}).then(function(x){
 if(!x||!x.d)return;var t=x.d.reduce(function(a,b){return a+b},0);var bits=[];if(t){var m=0;for(var i=1;i<5;i++)if(x.d[i]>x.d[m])m=i;bits.push('체감 난이도 '+DL[m]+' ('+t+'명 투표)');}
 if(x.n)bits.push(x.n+'번 채점됨');p.textContent=bits.join(' · ');}).catch(function(){});});
</script>""")

P = dict(slug='sobang-seungjin-gichul', url='/ipsi/sobang-seungjin-gichul.html', sec=('시험·공부', '/ipsi/'),
  crumb3=' › 소방 승진시험 기출', nosafe=True, warn='',
  name='소방 승진시험 기출 2026 — 문제 PDF·정답, 바로 풀고 채점',
  h1='소방 승진시험 <b>기출 바로 풀기</b>',
  lead='2026년 소방위·소방장·소방교 승진시험 문제를 실제 시험처럼 풀어 봐요. 문제지 PDF를 받거나, 바로 풀기로 문제지와 OMR 카드를 한 화면에 띄워 75분 안에 풀고 과목별 점수를 확인할 수 있어요.',
  desc='2026 소방 승진시험(소방위·소방장·소방교) 기출 문제지 PDF와 확정 정답. 바로 풀기를 누르면 문제지와 OMR 카드, 75분 타이머가 한 화면에 떠요. 제출하면 과목별 점수와 틀린 문항이 바로 나와요.',
  tool=TOOL,
  rel=('<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>'
    '<li><a href="/ipsi/omr.html"><b>OMR 채점기</b><span>어떤 시험이든 풀고 채점</span></a></li>'
    '<li><a href="/ipsi/jagyeok-gichul.html"><b>자격증 기출 채점</b><span>공인중개사·주택관리사 등</span></a></li>'
    '<li><a href="/ipsi/hanneung-gichul.html"><b>한국사능력검정 기출</b><span>심화 44~81회 바로 채점</span></a></li></ul></section>'),
  body=[
    ('2026 소방 승진시험 한눈에 보기',
     '<p>2026년 소방공무원 승진시험은 <b>11월 7일(토) 오전 10시부터 11시 15분까지 75분</b> 동안 치러졌어요. 계급마다 3과목을 보고, 과목마다 25문제씩 모두 75문제예요. 문항은 ①~④ 가운데 하나를 고르는 4지선다예요.</p>'
     '<div class="scroll"><table><thead><tr><th>승진 계급</th><th>제1과목</th><th>제2과목</th><th>제3과목</th></tr></thead><tbody>'
     '<tr><td>소방위</td><td>행정법</td><td>소방법령Ⅳ</td><td>소방전술</td></tr>'
     '<tr><td>소방장</td><td>소방법령Ⅱ</td><td>소방법령Ⅲ</td><td>소방전술</td></tr>'
     '<tr><td>소방교</td><td>소방법령Ⅰ</td><td>소방법령Ⅱ</td><td>소방전술</td></tr></tbody></table></div>'
     '<p>과목 순서는 실제 문제지의 편철 순서와 같아요. OMR 카드도 같은 순서로 과목마다 1번부터 다시 매겨져 있어요.</p>'),
    ('바로 풀기는 이렇게 써요',
     '<ol><li>원하는 계급의 <b>▶ 바로 풀기</b>를 눌러요. 새 창이 열리고 왼쪽에 문제지, 오른쪽에 OMR 카드가 떠요.</li>'
     '<li><b>시험 시작</b>을 누르면 75분 타이머가 돌아요. 화면을 내려도 타이머는 위에 붙어 있어요.</li>'
     '<li>문제를 보면서 OMR에 답을 찍어요. 같은 칸을 다시 누르면 지워져요.</li>'
     '<li><b>채점하기</b>를 누르거나 시간이 끝나면 과목별 점수(100점 만점)와 평균, 틀린 문항이 나와요. 초록 테두리가 정답, 빨간 칸이 내가 고른 오답이에요.</li></ol>'
     '<p>채점하면 OMR 옆에 <b>다른 사람들의 문항별 정답률</b>과 <b>많이 틀린 문항</b>이 나오고, 체감 난이도도 한 번 눌러 남길 수 있어요. 이름이나 점수는 모으지 않고, 문항마다 고른 번호만 합쳐서 세요. 문제지를 종이로 풀고 싶으면 <b>문제지 PDF</b>나 <b>ZIP 한 번에</b>(문제지+정답)를 받아 인쇄하면 돼요.</p>'),
    ('점수는 어떻게 계산되나요',
     '<p>과목마다 25문항이라 한 문항은 4점이에요. 예를 들어 행정법에서 21개를 맞히면 84점, 소방법령Ⅳ 19개면 76점, 소방전술 22개면 88점이고 세 과목 평균은 82.67점이에요.</p>'
     '<p>정답은 소방청이 이의제기를 받은 뒤 발표한 <b>확정답안</b> 기준이에요. 실제 승진 합격은 시험 점수만이 아니라 근무성적 등과 함께 정해지니, 여기 점수는 실력 점검용으로 보면 돼요.</p>'),
  ],
  faq=[('문제지는 공식 자료인가요?', '네. 소방청이 공지사항에 공개한 2026년 소방공무원 승진시험 문제지 원본 PDF예요.'),
       ('정답은 가답안인가요, 확정답안인가요?', '소방청이 2026년 11월 16일 공개한 확정답안을 넣었어요. 소방장은 정답을 확인하는 중이라 지금은 풀고 정답을 직접 넣어 채점할 수 있어요.'),
       ('시험 시간은 몇 분인가요?', '75분이에요. 2026년 시험은 오전 10시부터 11시 15분까지 치러졌고, 바로 풀기 타이머도 75분으로 맞춰져 있어요.'),
       ('휴대폰에서도 풀 수 있나요?', '네. 화면이 좁으면 문제지 아래에 OMR 카드가 이어서 나와요. 문제를 크게 보려면 PC나 태블릿이 편해요.'),
       ('과락이 있나요?', '이 화면은 과목별 점수와 평균만 보여 줘요. 실제 합격 기준은 그해 소방청 승진시험 공고를 확인하세요.')],
  src=('<li>문제지: 소방청 공지사항 「2026년 소방공무원 승진시험 문제 공개」 (2026-11-09 게시, 2026-12-18 확인)</li>'
       '<li>정답: 소방청 공지사항 「2026년 소방공무원 승진시험(위, 장, 교) 확정답안 공개」 (2026-11-16 게시)</li>'
       '<li>시험 시간·문항 수: 소방청 보도자료 「2026년 소방공무원 승진시험 11월 7일 전국 동시 실시」 (2026-11-05)</li>'))

if __name__ == '__main__':
    print('wrote', G.page(P))
