#!/usr/bin/env python3
"""대학 수시 논술 기출(2026학년도 인문·사회) 페이지 만들기 (2026-12-20)
1) 문항 공개 데이터 overlay/ipsi/nonsul/data/<id>.json + data/gosi/nonsul-<대학>_catalog.json·ans  (gichul_exams_nonsul.write_data)
2) 대학별 목록 /ipsi/g/nonsul-<대학>.html + 회차 /ipsi/g/nonsul-<대학>/2026.html  (gen_gichul_exam.py 와 같은 틀)
3) 묶음 목록 /ipsi/g/nonsul.html (대학별·계열별 탭)
풀기 창 /ipsi/nonsul.html 은 손으로 쓴 정적 파일(overlay/ipsi/nonsul.html).
문제 PDF 는 /home/claude/gichul-gong/nonsul/<대학>/2026/ 에 미리 복사해 둔다 (원본 /home/claude/nonsul_stage).
실행: python3 build/newpages/gen_nonsul.py"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gichul_exams_nonsul as N
import gen_gichul_exam as GE
import gen_sobang_seungjin_gichul as S

G = S.G
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'


def cho(t):
    k = ord(t[0]) - 0xAC00
    if k < 0 or k > 11171:
        return ''
    c = CHO[k // 588]
    return {'ㄲ': 'ㄱ', 'ㄸ': 'ㄷ', 'ㅃ': 'ㅂ', 'ㅆ': 'ㅅ', 'ㅉ': 'ㅈ'}.get(c, c)


def bundle():
    U = N.U
    esc = html.escape
    tot = sum(len(U[s]['rows']) for s in N.ORDER)
    # 목록 한 줄 = 대학 (계열 표시) — 공무원 목록(gl-*)과 같은 모양
    data = [[U[s]['univ'], '/ipsi/g/nonsul-%s.html' % s, N.ico(U[s]['univ']), len(U[s]['rows']), '·'.join(U[s]['tracks']), cho(U[s]['univ']),
             ' '.join(sorted({r['sess'] for r in U[s]['rows']}))] for s in N.ORDER]
    chos = sorted({d[5] for d in data}, key=CHO.index)
    tracks = [t for t in N.TRACKS if any(t in U[s]['tracks'] for s in N.ORDER)]
    jik = [['전체', None]] + [[c, c] for c in chos]
    tool = ('''<section class="card tool" id="tool"><style>
#tool [hidden]{display:none!important}
.gl-hd{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin:0 0 8px}.gl-hd b{font-size:20px}.gl-hd span{font-size:13.5px;color:#4D5480}
.gl-tabs{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0}.gl-tabs button{min-height:34px;padding:0 12px;border:1px solid #C9CDE6;border-radius:8px;background:#fff;font:inherit;font-size:13.5px;color:#1B1E3A;cursor:pointer}.gl-tabs button.on{background:#1B1E3A;color:#fff;border-color:#1B1E3A}
.gl-chips{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding:4px 0 8px}.gl-chips::-webkit-scrollbar{display:none}.gl-chips button{flex:none;min-height:32px;padding:0 12px;border-radius:16px;border:1px solid #C9CDE6;background:#fff;font:inherit;font-size:13.5px;color:#2B2E5A;cursor:pointer;white-space:nowrap}.gl-chips button.on{background:#E4E8FF;border-color:#4A4FB8;color:#2F3590;font-weight:800}
@media(min-width:700px){.gl-chips{flex-wrap:wrap}}
.gl-i{display:flex;gap:12px;align-items:center;padding:11px 2px;border-bottom:1px solid #ECEEF8;text-decoration:none;color:#1B1E3A}
.gl-i i{flex:none;width:42px;height:42px;border-radius:10px;background:#4A4FB8;color:#fff;font-style:normal;font-weight:800;font-size:12.5px;display:flex;align-items:center;justify-content:center}
.gl-i span{min-width:0;font-size:14.5px;line-height:1.4}.gl-i em{font-style:normal;font-size:12px;font-weight:800;color:#2F8F72;white-space:nowrap}.gl-i small{display:block;font-size:12px;color:#4D5480}
.gl-q{width:100%%;box-sizing:border-box;height:38px;border:1px solid #C9CDE6;border-radius:19px;padding:0 14px;font:inherit;font-size:14px;margin:2px 0 6px;color:#1B1E3A}
</style>
<div class="gl-hd"><b>대학 논술</b><span>· 2026학년도 · 인문·사회 · %d개 대학 %d문항 · 문제·모범답안 · 답안 쓰기</span></div>
<div class="gl-tabs"><button type="button" class="on" data-m="u">대학별</button><button type="button" data-m="t">계열별</button><span style="flex:1"></span><span style="font-size:13px;color:#4D5480">가나다순</span></div>
<input class="gl-q" id="gl-q" type="search" placeholder="대학 이름으로 찾기 (예: 중앙대)" aria-label="대학 이름으로 찾기">
<div class="gl-chips" id="gl-jik"></div>
<div id="gl-list"></div></section>''' % (len(data), tot),
            '''<script>(function(){var D=%s,J=%s,T=%s,jk=0,m="u";
var L=document.getElementById("gl-list"),C=document.getElementById("gl-jik"),Q=document.getElementById("gl-q");
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function chips(){var a=m==="u"?J:[["전체",null]].concat(T.map(function(t){return[t,t]}));C.innerHTML=a.map(function(j,i){return '<button type="button" data-i="'+i+'"'+(i===jk?' class="on"':'')+'>'+j[0]+'</button>'}).join("");return a}
var A=chips();
function draw(){var j=A[jk][1],q=Q.value.replace(/\\s+/g,"");var R=D.filter(function(d){if(q&&d[0].indexOf(q)<0)return false;if(!j)return true;return m==="u"?d[5]===j:d[4].split("·").indexOf(j)>=0});
 L.innerHTML=R.map(function(d){return '<a href="'+d[1]+'" class="gl-i"><i>'+esc(d[2])+'</i><span><b>'+esc(d[0])+' 논술 기출 2026</b> <em>▶ 답안 쓰기</em><small>2026학년도 · '+esc(d[4])+' · '+d[3]+'문항 · 문제·모범답안</small></span></a>'}).join("")||'<p class="note">찾는 대학이 아직 없어요.</p>'}
C.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;jk=+b.dataset.i;C.querySelectorAll("button").forEach(function(o){o.classList.toggle("on",o===b)});draw()});
document.querySelectorAll(".gl-tabs button").forEach(function(b){b.addEventListener("click",function(){m=b.dataset.m;jk=0;document.querySelectorAll(".gl-tabs button").forEach(function(o){o.classList.toggle("on",o===b)});A=chips();draw()})});
Q.addEventListener("input",draw);draw();})();</script>''' % (json.dumps(data, ensure_ascii=False), json.dumps(jik, ensure_ascii=False), json.dumps(tracks, ensure_ascii=False)))
    names = '·'.join(U[s]['univ'] for s in N.ORDER[:8])
    P = dict(slug='g-nonsul', url='/ipsi/g/nonsul.html', sec=('시험·자격증', '/ipsi/'), crumb3=' › 대학 논술 기출', nosafe=True, warn='',
             name='대학 논술 기출 2026 — %d개 대학 인문·사회 문제·모범답안·첨삭' % len(data),
             h1='대학 논술 <b>기출</b>',
             lead='2026학년도 수시 논술고사 인문·사회 계열 기출을 대학별로 모았어요. 대학이 공개한 문제지와 채점 기준, 문항별 모범 답안이 있고, 답안을 직접 써서 첨삭받을 수 있어요.',
             desc='대학 논술 기출 2026학년도 %d개 대학 %d문항(%s 등) — 인문·사회 논술 문제지 PDF, 채점 기준, 모범 답안. 펜·키보드로 답안을 쓰고 첨삭받는 무료 연습.' % (len(data), tot, names),
             tool=tool,
             rel='<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul><li><a href="/ipsi/g/suneung.html"><b>수능 기출</b><span>수능 최저 대비 학년도별 문제·정답</span></a></li>'
                 '<li><a href="/ipsi/exam-calendar.html?t=su"><b>2028학년도 수능 일정</b><span>2027년 11월 18일 시행</span></a></li>'
                 '<li><a href="/ipsi/"><b>기출 전체 목록</b><span>수능·논술·공무원·자격증 기출 한곳에</span></a></li></ul></section>',
             body=[('대학 논술 기출, 무엇이 있나요',
                    '<p>2026학년도(2025년 11~12월 시행) 수시 논술고사 가운데 인문·사회 계열 문항을 대학별로 모았어요. 대학이 대입정보포털 어디가에 공개한 선행학습 영향평가 자료에서 문제지·출제 의도·채점 기준을 가져왔고, 문항마다 채점 기준에 맞춘 모범 답안을 정리했어요.</p>'),
                   ('대학마다 논술 유형이 달라요',
                    '<p>제시문을 읽고 요약·비교·평가하는 인문 제시문형, 도표·자료를 해석하는 사회 계열형, 짧은 답을 여러 개 쓰는 약술형(가천대·수원대·신한대·상명대 등), 인문 계열 수리 문항이 있어요. 가고 싶은 대학의 유형부터 확인하고, 같은 유형의 다른 대학 문항으로 연습량을 늘려요.</p>'),
                   ('답안 쓰기와 첨삭',
                    '<p>대학 페이지에서 문항 옆 ▶ 답안 쓰기를 누르면 새 창에 문제지와 원고지 답안지가 떠요. 펜이나 키보드로 쓰고 제출하면 첨삭(예상 점수·항목별 점수·고칠 문장)을 받고, 첨삭을 받을 수 없을 때는 채점 기준 체크리스트로 스스로 채점해요.</p>')],
             faq=[('논술 기출은 몇 개 대학이 있나요?', '2026학년도 인문·사회 논술 %d개 대학 %d문항이 있어요. 자연 계열과 다른 학년도는 이어서 넣을 예정이에요.' % (len(data), tot)),
                  ('문제지는 어디서 나온 건가요?', '각 대학이 대입정보포털 어디가에 공개한 2026학년도 선행학습 영향평가 자료예요. 해당 쪽을 그대로 PDF로 올렸어요.'),
                  ('모범 답안은 대학이 낸 건가요?', '대학이 공개한 채점 기준·예시 답안을 바탕으로 홍라이프가 문항별로 정리한 답안이에요.'),
                  ('첨삭은 무료인가요?', '네. 하루 한 번 무료로 받을 수 있고, 받을 수 없을 때는 채점 기준표로 스스로 점수를 매길 수 있어요.')],
             src='<li>대입정보포털 어디가(한국대학교육협의회) 「대학별 고사 자료」 — 각 대학 2026학년도 선행학습 영향평가 자료 (2026-12-20 확인)</li>')
    print('wrote', G.page(P))


if __name__ == '__main__':
    idx = N.write_data()
    print('data', len(idx), '대학', sum(len(u['rows']) for u in N.U.values()), '문항 · 뺀 문항', len(N.SKIPPED))
    for s in N.ORDER:
        GE.run('nonsul-' + s)
        GE.run_list('nonsul-' + s)
        fp = os.path.join(GE.ROOT, 'overlay', 'ipsi', 'g', 'nonsul-%s.html' % s)
        h = N.fix_list(open(fp, encoding='utf-8').read(), s)
        open(fp, 'w', encoding='utf-8').write(h)
    bundle()
