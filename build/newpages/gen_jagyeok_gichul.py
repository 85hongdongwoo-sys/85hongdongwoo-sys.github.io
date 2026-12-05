#!/usr/bin/env python3
"""국가전문자격 필기(객관식) 기출 '풀면 바로 채점' 페이지 → overlay/ipsi/jagyeok-gichul.html
공식 최종정답(jagyeok_answers.json)을 미리 세팅해서, 방문자는 과목 문제지만 받아 풀고
OMR 마킹하면 바로 채점. 큐넷 시행 전문자격. 2026년부터 37종목 문제지·정답 공공누리 개방.
문제지는 큐넷 공식 자료실로 연결, 정답은 공식 최종정답표 반영. 실행:
    python3 build/newpages/gen_jagyeok_gichul.py"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hwp'))
import gen_hwp_tools as G

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = json.load(open(os.path.join(ROOT, 'build/exams/data/jagyeok_answers.json'), encoding='utf-8'))
JONG = DATA['jong']
ANC = 'https://www.q-net.or.kr/anc002.do?id=anc00201'  # 큐넷 가답안/최종정답 공개

# 한 종목 섹션
def _jong_section(j):
    name = j['name']
    board = j.get('board', ANC)
    rounds = j.get('rounds') or {}
    # 과목 구조 안내 (차수별)
    rows = []
    for part, subs in (j.get('subjects') or {}).items():
        names = ' · '.join('%s(%d)' % (s[0], s[1]) for s in subs)
        rows.append('<tr><td class="jp">%s</td><td>%s</td></tr>' % (part, names))
    info_tbl = ('<table class="jq-tbl"><tbody>%s</tbody></table>' % ''.join(rows)) if rows else ''
    pass_line = ('<p class="note" style="margin:4px 0 0">합격: <b>%s</b></p>' % j['pass']) if j.get('pass') else ''

    # 회차별 풀고 채점 칩 (정답 세팅된 것만)
    rd_html = ''
    if rounds:
        c = j.get('c', 5)
        blocks = []
        for rlabel, subs in rounds.items():
            chips = []
            for sub, info in subs.items():
                d = info if isinstance(info, dict) else {'a': info}
                arr = d.get('a') or []
                t = d.get('t', 60)
                pdf = d.get('pdf', '')
                key = ''.join(str(x) for x in arr)
                n = len(arr) if arr else int(d.get('n', 0))
                # 정답이 세팅된 과목 → 입력 없이 바로 채점 / 아직이면 → 시험지 자동으로 띄우고 직접 채점
                graded = bool(arr)
                attrs = 'data-n="%d" data-c="%d" data-t="%d" data-name="%s %s %s"' % (n, c, t, name, rlabel, sub)
                if key:
                    attrs += ' data-key="%s"' % key
                if pdf:
                    attrs += ' data-pdf="%s"' % pdf
                tip = '공식 정답 세팅됨 · 풀고 마킹하면 바로 채점' if graded else '시험지가 바로 떠요 · 정답 입력해 채점'
                chips.append('<a class="btn omr-solve" %s title="%s">%s<i>%d문항</i></a>' % (attrs, tip, sub, n))
            blocks.append('<div class="gm-rd"><h4>%s</h4><div class="gm-chips">%s</div></div>' % (rlabel, ''.join(chips)))
        rd_html = ''.join(blocks)
    else:
        rd_html = ('<p class="jq-soon">📝 공식 최종정답 세팅 작업 중이에요. 문제지는 아래 ‘공식 자료실’에서 지금 바로 받아 풀 수 있어요. '
                   '정답이 세팅되면 여기서 바로 채점돼요.</p>')

    return ('<section class="jq-jong" id="j-%s"><h2>%s</h2>%s%s'
            '<p class="btns" style="margin:8px 0 0"><a class="btn" href="%s" target="_blank" rel="noopener nofollow">📂 공식 문제지·정답 자료실(큐넷) ↗</a></p>'
            '%s</section>'
            % (j['slug'], name, info_tbl, pass_line, board, rd_html))

_sections = ''.join(_jong_section(j) for j in JONG)
_ready = sum(1 for j in JONG if j.get('rounds'))

TOOL = ("""<section class="card tool" id="tool"><style>
#tool h2{margin:22px 0 8px;font-size:19px}#tool .jq-jong:first-of-type h2{margin-top:2px}
.jq-jong{padding:14px 0;border-top:1px solid #EEF0F3}.jq-jong:first-of-type{border-top:0}
.jq-tbl{width:100%;border-collapse:collapse;margin:6px 0 2px;font-size:13px}
.jq-tbl td{border:1px solid #EDEFF2;padding:5px 8px;vertical-align:top}
.jq-tbl .jp{white-space:nowrap;width:56px;font-weight:700;color:#1D4ED8;background:#F8FAFC}
.jq-soon{margin:8px 0 0;padding:10px 12px;background:#FFF7ED;border:1px solid #FED7AA;border-radius:10px;font-size:13px;color:#9A3412}
.gm-rd{margin:10px 0 6px}.gm-rd h4{margin:0 0 6px;font-size:14px;color:#1D4ED8}
.gm-chips{display:flex;flex-wrap:wrap;gap:7px}
.gm-chips .omr-solve{cursor:pointer;padding:7px 12px;font-size:13px;display:inline-flex;align-items:center;gap:6px;background:#F8FAFC;border:1px solid #D9DDE3;color:#111}
.gm-chips .omr-solve:hover{background:#EEF2FF;border-color:#1D4ED8}
.gm-chips .omr-solve i{font-style:normal;font-size:11px;color:#6B7280}
.omr-dock{padding:10px 12px}.omr-dock-bar{display:flex;align-items:center;gap:10px;margin-bottom:8px}
.omr-dock-bar b{font-size:16px}.omr-dock-bar .btn{margin-left:auto}
#omr-dock-frame{width:100%;height:88vh;border:1px solid #D9DDE3;border-radius:12px;background:#fff;display:block}
@media(max-width:820px){#omr-dock-frame{height:150vh}}
</style>
<h2 style="margin-top:0">자격증 선택 → 문제지 받고 바로 풀고 채점</h2>
<p class="note">국가전문자격 필기는 <b>객관식(대부분 5지선다)</b>이라 OMR 채점에 딱 맞아요. 큐넷이 문제지·최종정답을 공식 공개하고, 2026년부터 37개 전문자격은 <b>공공누리(출처표시)로 개방</b>됐어요. 과목 문제지를 받아 풀고 OMR에 마킹하면, 정답이 세팅된 종목은 <b>입력 없이 바로</b> 점수·틀린 문항이 나와요. 제한시간도 과목별로 들어가 있어요.</p>
<section class="card omr-dock" id="omr-dock" hidden>
<div class="omr-dock-bar"><b>⏱ 풀고 채점</b><button class="btn" id="omr-dock-x" type="button">닫기 ✕</button></div>
<p class="note" style="margin:0 0 8px">정답은 이미 세팅돼 있어요. 받은 문제지를 <b>📄 PDF 열기</b>로 열고 풀어 마킹 → <b>채점하기</b>만 누르면 끝.</p>
<iframe id="omr-dock-frame" title="OMR 풀기" loading="lazy"></iframe></section>
""" + _sections + """
</section>""", """<script>
(function(){var d=document.getElementById('omr-dock');if(!d)return;var fr=document.getElementById('omr-dock-frame');
document.querySelectorAll('.omr-solve').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();
var p=new URLSearchParams();p.set('embed','1');['n','c','t','key','name','pdf'].forEach(function(k){if(a.dataset[k])p.set(k,a.dataset[k]);});
fr.src='/ipsi/omr.html?'+p.toString();d.hidden=false;d.scrollIntoView({behavior:'smooth',block:'start'});});});
var x=document.getElementById('omr-dock-x');if(x)x.addEventListener('click',function(){d.hidden=true;fr.src='about:blank';});})();
</script>""")

P = dict(slug='jagyeok-gichul', url='/ipsi/jagyeok-gichul.html', sec=('시험·공부', '/ipsi/'), crumb3=' › 자격증 기출 채점', nosafe=True, warn='',
  name='자격증(국가전문자격) 기출 풀고 바로 채점 — 공인중개사·주택관리사·사회복지사1급 OMR (무료)',
  h1='자격증 <b>기출 풀고 바로 채점</b>',
  lead='공인중개사·주택관리사보·사회복지사1급 등 국가전문자격 필기(객관식)를 실제처럼 풀고 바로 채점해요. 공식 문제지를 받아 풀고 OMR 마킹하면, 정답이 세팅된 종목은 입력 없이 몇 점인지·틀린 문항까지 바로 나와요. 과목별 제한시간도 들어가 있어요.',
  desc='국가전문자격 필기(공인중개사·주택관리사보·사회복지사1급 등) 기출을 풀고 자동 채점하는 무료 도구예요. 큐넷 공식 문제지를 받아 풀고 OMR에 마킹하면, 공식 최종정답이 세팅된 종목은 입력 없이 점수·정답률·틀린 문항이 바로 나와요. 과목별 제한시간 제공.',
  tool=TOOL, rel=('<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul>'
    '<li><a href="/ipsi/gumjeong-gichul.html"><b>검정고시 기출 채점</b><span>초·중·고졸 풀고 채점</span></a></li>'
    '<li><a href="/ipsi/hanneung-gichul.html"><b>한국사능력검정 기출 채점</b><span>심화 44~81회</span></a></li>'
    '<li><a href="/ipsi/gichul/"><b>수능·모의평가 기출</b><span>2005~2027학년도 풀고 채점</span></a></li>'
    '<li><a href="/ipsi/omr.html"><b>OMR 채점기</b><span>어떤 시험이든 풀고 채점</span></a></li></ul></section>'),
  body=[
    ('어떻게 쓰나요', '<ol><li><b>문제지 받기</b> — 종목별 ‘공식 문제지·정답 자료실(큐넷)’에서 과목 문제지 PDF를 받아요. 2026년부터 37개 전문자격 문제지가 공공누리로 개방돼 자유롭게 활용할 수 있어요.</li>'
     '<li>정답이 세팅된 과목은 <b>풀고 채점</b> 버튼을 누르면 그 자리에서 OMR이 열려요. <b>📄 PDF 열기</b>로 문제지를 띄워요.</li>'
     '<li>과목별 제한시간에 맞춰 풀고 OMR에 마킹해요.</li>'
     '<li><b>채점하기</b>를 누르면 공식 정답이 세팅돼 있어 <b>입력 없이</b> 점수·정답률·틀린 문항이 바로 나와요.</li></ol>'),
    ('어떤 자격증이 채점되나요', '<p>큐넷(한국산업인력공단)이 시행하는 <b>국가전문자격 필기(객관식)</b>가 대상이에요. 공인중개사·주택관리사보·사회복지사1급·관광통역안내사·물류관리사·공인노무사(1차) 등 37개 종목 문제지·정답이 공식 공개돼 있어요.</p>'
     '<p>반면 <b>기사·산업기사·기능사(국가기술자격)</b>는 CBT 문제은행에서 응시자마다 다른 문제가 나오고 <b>문제가 공개되지 않아</b>, 공식 기출 채점 대상이 아니에요.</p>'),
    ('정답·문제지는 어디서 온 거예요', '<p>한국산업인력공단 큐넷의 <b>공식 최종정답표</b>를 종목·회차·과목별로 그대로 반영했어요(가답안이 아닌 확정 최종정답). 문제지는 2026년부터 공공누리 제1유형으로 개방돼, 출처(큐넷)를 표시하면 자유롭게 활용할 수 있어요. 지금은 큐넷 공식 자료실로 연결하고 있어요.</p>'),
  ],
  faq=[('어떤 자격증을 채점할 수 있나요?', '큐넷이 시행하는 국가전문자격 필기(공인중개사·주택관리사보·사회복지사1급 등 객관식)예요. 기사·산업기사·기능사는 문제가 공개되지 않아 대상이 아니에요.'),
       ('정답을 입력해야 하나요?', '아니요. 공식 최종정답이 세팅된 종목·회차는 문제 풀고 OMR 마킹한 뒤 채점하기만 누르면 바로 점수가 나와요.'),
       ('문제지는 어디서 받나요?', '종목별 ‘공식 문제지·정답 자료실(큐넷)’ 버튼으로 받아요. 2026년부터 37개 전문자격 문제지가 공공누리로 개방됐어요.'),
       ('합격 기준은요?', '대부분 과목당 40점 이상 + 전 과목 평균 60점 이상이면 합격이에요(종목별로 상대평가 선발인 경우도 있어요).')],
  src='<li>정답·문제지: 한국산업인력공단 큐넷 공식 최종정답·공개문제 (q-net.or.kr, 2026-11-29 확인) — 공공누리 제1유형(출처표시)</li>')

if __name__ == '__main__':
    print('wrote', G.page(P), '| 종목', len(JONG), '| 정답세팅완료', _ready)
