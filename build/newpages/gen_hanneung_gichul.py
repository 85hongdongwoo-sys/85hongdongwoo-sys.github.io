#!/usr/bin/env python3
"""한국사능력검정(심화) 기출 '풀면 바로 채점' 페이지 → overlay/ipsi/hanneung-gichul.html (주소 유지)
정답을 미리 세팅(hanneung_answers.json)해서, 방문자는 문제지만 열어 풀고 OMR 마킹하면 바로 채점.
(2026-12-20) 문제지·정답표는 국사편찬위 시험 자료실에서 받아 우리 저장소(/gichul-gong6/hanneung/<회차>/)에 둠 —
파일이 있는 회차만 싣고 바깥 링크 줄은 없앰. 새 형식 회차 페이지: /ipsi/g/hanneung.html (gen_gichul_exam.py hanneung). 실행:
    python3 build/newpages/gen_hanneung_gichul.py"""
import hashlib, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hwp'))
import gen_hwp_tools as G

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = json.load(open(os.path.join(ROOT, 'build/exams/data/hanneung_answers.json'), encoding='utf-8'))
ANS = dict(DATA['answers'])
for _f in os.listdir(os.path.join(ROOT, 'data', 'gosi', 'ans')):  # 공식 정답표 PDF에서 뽑은 회차 정답(63회 등 보탬, 0 = 전원 정답)
    if _f.startswith('hanneung_') and _f.endswith('.json'):
        ANS[_f[9:-5]] = list(json.load(open(os.path.join(ROOT, 'data', 'gosi', 'ans', _f), encoding='utf-8'))['ans']['한국사(심화)'])
QPDF = lambda r: '/gichul-gong6/hanneung/%d/%s.pdf' % (r, hashlib.md5('한국사(심화)'.encode()).hexdigest()[:8])
DAP = lambda r: '/gichul-gong6/hanneung/%d/dap.pdf' % r
ROUNDS = sorted((int(r) for r in ANS if os.path.exists('/home/claude' + QPDF(int(r)))), reverse=True)  # 우리 저장소에 문제지가 있는 회차만
R0, R1 = ROUNDS[-1], ROUNDS[0]
RNG = '%d~%d회' % (R0, R1)

# 회차 카드: 문제지·정답표(우리 저장소) + 풀기(정답 미리 세팅, 문제지 함께 열림)
_cards = []
for r in ROUNDS:
    key = ''.join(str(x) for x in ANS[str(r)])
    _cards.append(
        '<div class="hr-row"><b>제%d회</b><span class="hr-b">'
        '<a href="%s">문제지</a><a href="%s">정답표</a>'
        '<a class="btn omr-solve" data-n="50" data-c="5" data-t="80" data-key="%s" data-name="%s" data-pdf="%s" '
        'title="정답이 세팅돼 있어 풀고 마킹하면 바로 채점">▶ 풀고 채점</a>'
        '</span></div>' % (r, QPDF(r), DAP(r), key, '제%d회 한국사 심화' % r, QPDF(r)))

TOOL = ("""<section class="card tool" id="tool"><style>
#tool h2{margin:22px 0 10px}#tool h2:first-of-type{margin-top:0}
.hr-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:4px 14px;margin:8px 0}
.hr-row{display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid #F0F1F3}
.hr-row b{flex:none;width:58px;color:#1D4ED8}
.hr-b{margin-left:auto;display:flex;gap:8px;align-items:center}
.hr-b a{font-size:13px}
.hr-b .omr-solve{cursor:pointer;padding:5px 11px}
.omr-dock{padding:10px 12px}.omr-dock-bar{display:flex;align-items:center;gap:10px;margin-bottom:8px}
.omr-dock-bar b{font-size:16px}.omr-dock-bar .btn{margin-left:auto}
#omr-dock-frame{width:100%;height:88vh;border:1px solid #D9DDE3;border-radius:12px;background:#fff;display:block}
@media(max-width:820px){#omr-dock-frame{height:150vh}}
</style>
<h2 style="margin-top:0">회차 선택 → 바로 풀고 채점</h2>
<p class="note">정답이 <b>미리 세팅</b>돼 있어요. ‘<b>풀고 채점</b>’을 누르면 문제지와 OMR이 함께 열리고, 풀고 마킹한 뒤 <b>채점하기</b>를 누르면 — 정답 입력 없이 — 바로 점수가 나와요. ‘문제지’·‘정답표’는 국사편찬위원회 공식 PDF 원본이에요. 심화는 50문항·5지선다·80분이에요.</p>
<section class="card omr-dock" id="omr-dock" hidden>
<div class="omr-dock-bar"><b>⏱ 풀고 채점</b><button class="btn" id="omr-dock-x" type="button">닫기 ✕</button></div>
<p class="note" style="margin:0 0 8px">정답은 이미 세팅돼 있어요. 문제지를 보며 풀어 마킹 → <b>채점하기</b>만 누르면 끝.</p>
<iframe id="omr-dock-frame" title="OMR 풀기" loading="lazy"></iframe></section>
<h2>전체 회차 (심화 """ + RNG + """)</h2>
<div class="hr-grid">""" + ''.join(_cards) + """</div>
</section>""", """<script>
(function(){var d=document.getElementById('omr-dock');if(!d)return;var fr=document.getElementById('omr-dock-frame');
document.querySelectorAll('.omr-solve').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();
var p=new URLSearchParams();p.set('embed','1');['n','c','t','key','name','pdf'].forEach(function(k){if(a.dataset[k])p.set(k,a.dataset[k]);});
fr.src='/ipsi/omr.html?'+p.toString();d.hidden=false;d.scrollIntoView({behavior:'smooth',block:'start'});});});
var x=document.getElementById('omr-dock-x');if(x)x.addEventListener('click',function(){d.hidden=true;fr.src='about:blank';});})();
</script>""")

P = dict(slug='hanneung-gichul', url='/ipsi/hanneung-gichul.html', sec=('시험·공부', '/ipsi/'), crumb3=' › 한국사능력검정 기출 채점', nosafe=True, warn='',
  name='한국사능력검정 심화 기출 풀고 바로 채점 — %s 문제지·정답 세팅 OMR (무료)' % RNG,
  h1='한국사능력검정 <b>기출 풀고 바로 채점</b>',
  lead='한국사능력검정시험 심화 기출(%s)을 실제처럼 풀고 바로 채점해요. 문제지와 정답이 들어 있어 따로 받거나 입력할 필요 없이, 풀고 OMR 마킹하면 몇 점인지·틀린 문항까지 바로 나와요.' % RNG,
  desc='한국사능력검정 심화 기출 %s를 풀고 자동 채점하는 무료 도구예요. 국사편찬위원회 공식 문제지를 열어 시간 맞춰 풀고 OMR에 마킹하면, 정답이 미리 세팅돼 있어 입력 없이 바로 점수·정답률·틀린 문항이 나와요. 50문항 5지선다 80분.' % RNG,
  tool=TOOL, rel=('<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul>'
    '<li><a href="/ipsi/g/hanneung.html"><b>한능검 심화 기출 (회차별)</b><span>문제지·정답표·배점 원점수</span></a></li>'
    '<li><a href="/ipsi/g/hanneung-gibon.html"><b>한능검 기본 기출 (회차별)</b><span>4·5·6급 문제·정답</span></a></li>'
    '<li><a href="/ipsi/hanneung.html"><b>한국사능력검정 급수·일정</b><span>시험 안내·합격 기준</span></a></li>'
    '<li><a href="/ipsi/omr.html"><b>OMR 채점기</b><span>어떤 시험이든 풀고 채점</span></a></li></ul></section>'),
  body=[
    ('어떻게 쓰나요', '<ol><li>회차 옆 <b>풀고 채점</b>을 누르면 그 자리에서 문제지와 OMR이 함께 열려요.</li>'
     '<li>시간(80분) 맞춰 풀고 OMR에 마킹해요.</li>'
     '<li><b>채점하기</b>를 누르면 정답이 이미 세팅돼 있어 <b>입력 없이</b> 점수·정답률·틀린 문항이 바로 나와요.</li>'
     '<li>종이로 풀고 싶으면 ‘문제지’·‘정답표’를 눌러 PDF를 받아 인쇄해요.</li></ol>'),
    ('급수·합격 기준', '<p>심화는 1·2·3급을 나눠요. 100점 만점에 <b>80점 이상 1급, 70~79점 2급, 60~69점 3급</b>이에요. 50문항이라 한 문항은 2점꼴(배점은 1~3점으로 조금씩 달라요).</p>'
     '<p>기본(4·5·6급)은 별도 시험이에요. 기본 기출은 <a href="/ipsi/g/hanneung-gibon.html">한능검 기본 기출</a>에 있어요.</p>'),
    ('문제지·정답은 어디서 온 거예요', '<p>국사편찬위원회 한국사능력검정시험 <b>시험 자료실</b>에 공개된 문제지와 정답표 원본이에요. 자료실에는 최근 15개 회차가 공개돼 있어서, 그 회차들을 실었어요.</p>'),
  ],
  faq=[('정답을 입력해야 하나요?', '아니요. 회차별 공식 정답이 미리 세팅돼 있어요. 문제 풀고 OMR 마킹한 뒤 채점하기만 누르면 바로 점수가 나와요.'),
       ('문제지는 어디서 받나요?', '회차 옆 ‘문제지’를 누르면 국사편찬위원회 공식 PDF가 열려요. 정답표도 바로 옆에 있어요.'),
       ('심화는 몇 문항인가요?', '50문항, 5지선다, 제한 시간 80분이에요. 80점 이상이면 1급이에요.'),
       ('몇 회차까지 채점되나요?', '심화 %d회부터 %d회까지 문제지와 공식 정답이 들어 있어 바로 채점돼요.' % (R0, R1))],
  src='<li>문제지·정답표: 국사편찬위원회 한국사능력검정시험 「시험 자료실」 (historyexam.go.kr, 2026-12-20 받음)</li><li>정답: 국사편찬위원회 공식 정답 (2026-11-28 확인)</li>')

if __name__ == '__main__':
    print('wrote', G.page(P), '| 회차', len(ROUNDS))
