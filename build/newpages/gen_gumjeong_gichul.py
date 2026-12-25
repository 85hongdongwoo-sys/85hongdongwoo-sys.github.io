#!/usr/bin/env python3
"""검정고시(초·중·고졸) 기출 '풀면 바로 채점' 페이지 → overlay/ipsi/gumjeong-gichul.html
공식 확정 정답(gumjeong_answers.json)을 미리 세팅해서, 방문자는 과목 문제지만 받아 풀고
OMR 마킹하면 바로 채점. 검정고시는 4지선다. 문항수는 과목마다 달라 정답 배열 길이로 세팅.
문제지 PDF는 저작권상 호스팅하지 않고 평가원 공식 자료실로 연결. 실행:
    python3 build/newpages/gen_gumjeong_gichul.py"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hwp'))
import gen_hwp_tools as G

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = json.load(open(os.path.join(ROOT, 'build/exams/data/gumjeong_answers.json'), encoding='utf-8'))
ANS = DATA['answers']
BOARD = 'https://www.kice.re.kr/boardCnts/list.do?boardID=1500211&m=030603&s=kice'  # 평가원 검정고시 기출·정답 자료실

LV = [('고졸', '고등학교 졸업학력'), ('중졸', '중학교 졸업학력'), ('초졸', '초등학교 졸업학력')]
TMIN = {'수학': 40}  # 과목별 제한시간(분); 기본 40분

def _round_label(y, rn):
    return '%s년 제%s회' % (y, rn)

# key 예: "2026-2-고졸" → (연도, 회차, 학력)
def _parse(k):
    y, rn, lv = k.split('-')
    return y, rn, lv

# 학력별 → 회차별 → 과목 버튼
_by_lv = {lv: [] for lv, _ in LV}
for k in ANS:
    y, rn, lv = _parse(k)
    _by_lv.setdefault(lv, []).append((y, rn, k))

def _round_block(y, rn, k):
    subs = ANS[k]
    chips = []
    for sub, arr in subs.items():
        key = ''.join(str(x) for x in arr)
        n = len(arr)
        t = TMIN.get(sub, 40)
        chips.append(
            '<a class="btn omr-solve" data-n="%d" data-c="4" data-t="%d" data-key="%s" '
            'data-name="%s %s 검정고시 %s" title="정답 세팅됨 · 풀고 마킹하면 바로 채점">%s<i>%d문항</i></a>'
            % (n, t, key, y, _round_label(y, rn).replace(str(y)+'년 ', ''), sub, sub, n))
    return ('<div class="gm-rd"><h3>%s</h3><div class="gm-chips">%s</div></div>'
            % (_round_label(y, rn), ''.join(chips)))

_lv_sections = []
for lv, lvfull in LV:
    rounds = sorted(_by_lv.get(lv, []), key=lambda t: (t[0], t[1]), reverse=True)
    if not rounds:
        continue
    blocks = ''.join(_round_block(y, rn, k) for y, rn, k in rounds)
    _lv_sections.append(
        '<section class="gm-lv" id="lv-%s"><h2>%s <small>(%s)</small></h2>%s</section>'
        % (lv, lv, lvfull, blocks))

TOOL = ("""<section class="card tool" id="tool"><style>
#tool h2{margin:24px 0 10px}#tool .gm-lv:first-of-type h2{margin-top:4px}
.gm-lv h2 small{font-weight:600;color:#6B7280;font-size:14px}
.gm-rd{margin:10px 0 14px}.gm-rd h3{margin:0 0 7px;font-size:15px;color:#1D4ED8}
.gm-chips{display:flex;flex-wrap:wrap;gap:7px}
.gm-chips .omr-solve{cursor:pointer;padding:7px 12px;font-size:13px;display:inline-flex;align-items:center;gap:6px;background:#F8FAFC;border:1px solid #D9DDE3;color:#111}
.gm-chips .omr-solve:hover{background:#EEF2FF;border-color:#1D4ED8}
.gm-chips .omr-solve i{font-style:normal;font-size:11px;color:#6B7280}
.omr-dock{padding:10px 12px}.omr-dock-bar{display:flex;align-items:center;gap:10px;margin-bottom:8px}
.omr-dock-bar b{font-size:16px}.omr-dock-bar .btn{margin-left:auto}
#omr-dock-frame{width:100%;height:88vh;border:1px solid #D9DDE3;border-radius:12px;background:#fff;display:block}
@media(max-width:820px){#omr-dock-frame{height:150vh}}
</style>
<h2 style="margin-top:0">학력·회차·과목 선택 → 바로 풀고 채점</h2>
<p class="note">공식 확정 정답이 <b>미리 세팅</b>돼 있어요. ‘<b>문제지 자료실</b>’에서 과목 문제지 PDF를 받아, 과목 버튼을 누르면 그 자리에서 OMR이 열려요. 문제지를 <b>📄 PDF 열기</b>로 불러와 풀고 마킹한 뒤 <b>채점하기</b>를 누르면 — 정답 입력 없이 — 바로 점수가 나와요. 검정고시는 <b>4지선다</b>, 과목당 보통 25문항(초졸·수학 등은 20문항)이에요.</p>
<p class="btns"><a class="btn" href='""" + BOARD + """' target="_blank" rel="noopener nofollow">📂 공식 문제지·정답 자료실(평가원) ↗</a></p>
<section class="card omr-dock" id="omr-dock" hidden>
<div class="omr-dock-bar"><b>⏱ 풀고 채점</b><button class="btn" id="omr-dock-x" type="button">닫기 ✕</button></div>
<p class="note" style="margin:0 0 8px">정답은 이미 세팅돼 있어요. 받은 문제지를 <b>📄 PDF 열기</b>로 열고 풀어 마킹 → <b>채점하기</b>만 누르면 끝.</p>
<iframe id="omr-dock-frame" title="OMR 풀기" loading="lazy"></iframe></section>
""" + ''.join(_lv_sections) + """
</section>""", """<script>
(function(){var d=document.getElementById('omr-dock');if(!d)return;var fr=document.getElementById('omr-dock-frame');
document.querySelectorAll('.omr-solve').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();
var p=new URLSearchParams();p.set('embed','1');['n','c','t','key','name'].forEach(function(k){if(a.dataset[k])p.set(k,a.dataset[k]);});
fr.src='/ipsi/omr.html?'+p.toString();d.hidden=false;d.scrollIntoView({behavior:'smooth',block:'start'});});});
var x=document.getElementById('omr-dock-x');if(x)x.addEventListener('click',function(){d.hidden=true;fr.src='about:blank';});})();
</script>""")

RD_N = len(ANS)
P = dict(slug='gumjeong-gichul', url='/ipsi/gumjeong-gichul.html', sec=('시험·공부', '/ipsi/'), crumb3=' › 검정고시 기출 채점', nosafe=True, warn='',
  name='검정고시 기출 풀고 바로 채점 — 초·중·고졸 공식 정답 세팅 OMR (무료)',
  h1='검정고시 <b>기출 풀고 바로 채점</b>',
  lead='초졸·중졸·고졸 검정고시 기출을 실제처럼 풀고 바로 채점해요. 공식 확정 정답이 미리 들어 있어 따로 입력할 필요 없이, 과목 문제지 받아서 풀고 OMR 마킹하면 몇 점인지·틀린 문항까지 바로 나와요.',
  desc='초·중·고졸 검정고시 기출(2025~2026)을 풀고 자동 채점하는 무료 도구예요. 평가원 공식 문제지를 열어 풀고 OMR에 마킹하면, 확정 정답이 미리 세팅돼 있어 입력 없이 바로 점수·정답률·틀린 문항이 나와요. 4지선다, 과목당 20~25문항.',
  tool=TOOL, rel=('<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul>'
    '<li><a href="/ipsi/hanneung-gichul.html"><b>한국사능력검정 기출 채점</b><span>심화 44~81회 풀고 채점</span></a></li>'
    '<li><a href="/ipsi/gichul/"><b>수능·모의평가 기출</b><span>2005~2027학년도 풀고 채점</span></a></li>'
    '<li><a href="/ipsi/omr.html"><b>OMR 채점기</b><span>어떤 시험이든 풀고 채점</span></a></li></ul></section>'),
  body=[
    ('어떻게 쓰나요', '<ol><li><b>문제지 받기</b> — 위 ‘공식 문제지·정답 자료실’에서 학력·회차·과목 문제지 PDF를 받아요. 평가원이 회차별로 공식 제공해요.</li>'
     '<li>원하는 <b>학력 → 회차 → 과목</b> 버튼을 누르면 그 자리에서 OMR이 열려요. <b>📄 PDF 열기</b>로 받은 문제지를 왼쪽에 띄워요.</li>'
     '<li>풀고 OMR에 마킹해요. 검정고시는 모두 4지선다예요.</li>'
     '<li><b>채점하기</b>를 누르면 공식 정답이 이미 세팅돼 있어 <b>입력 없이</b> 점수·정답률·틀린 문항이 바로 나와요.</li></ol>'),
    ('합격 기준', '<p>검정고시는 <b>과목당 100점 만점에 평균 60점 이상</b>이면 합격이에요(과락 없음, 평균제). 한 과목이 낮아도 다른 과목으로 평균을 채우면 돼요. 이미 합격한 과목은 다음 회차에서 <b>과목 면제</b>를 신청할 수 있어요.</p>'
     '<p>과목당 문항수는 보통 25문항(고졸·중졸), 초졸은 20문항, 고졸·중졸 수학은 20문항이에요. 버튼에 문항수를 표시해 뒀어요.</p>'),
    ('정답은 어디서 온 거예요', '<p>한국교육과정평가원(KICE) 검정고시 <b>공식 확정 정답표</b>를 회차·과목별로 그대로 반영했어요. 그래서 따로 입력할 필요가 없어요. 문제지 저작권은 평가원에 있어 PDF는 공식 자료실로만 연결해요.</p>'),
  ],
  faq=[('정답을 입력해야 하나요?', '아니요. 회차·과목별 공식 확정 정답이 미리 세팅돼 있어요. 문제 풀고 OMR 마킹한 뒤 채점하기만 누르면 바로 점수가 나와요.'),
       ('검정고시는 몇 지선다인가요?', '모든 과목이 4지선다(①~④)예요. 과목당 보통 25문항, 초졸과 고졸·중졸 수학은 20문항이에요.'),
       ('합격 점수는 몇 점인가요?', '전 과목 평균 60점 이상이면 합격이에요. 과락은 없고 평균으로 봐요. 합격한 과목은 다음 회차에 면제받을 수 있어요.'),
       ('어느 회차까지 채점되나요?', '2025년 2회부터 2026년 1·2회까지 초·중·고졸 전 과목 공식 정답이 들어 있어 바로 채점돼요. 이후 회차도 공개되는 대로 추가해요.')],
  src='<li>정답: 한국교육과정평가원 검정고시 공식 확정 정답표 (kice.re.kr, 2026-11-29 확인)</li><li>문제지: 평가원 공식 자료실로 연결(저작권 원저작자)</li>')

if __name__ == '__main__':
    print('wrote', G.page(P), '| 회차-학력', RD_N)
