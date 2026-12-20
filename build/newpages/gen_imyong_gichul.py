#!/usr/bin/env python3
"""교원임용(중등) 1차 기출 페이지 만들기 (2026-12-20)
1) 답안 창 데이터 overlay/ipsi/imyong/data/<id>.json + data/gosi/imyong-*_catalog.json·ans  (gichul_exams_imyong.write_data)
2) 과목별 목록 /ipsi/g/imyong-<과목>.html + 회차 /ipsi/g/imyong-<과목>/<학년도>.html  (gen_gichul_exam.py 와 같은 틀)
답안 창 /ipsi/imyong-dap.html 은 손으로 쓴 정적 파일(overlay/ipsi/imyong-dap.html).
문제 PDF: /gichul-gong/imyong-*/ (미술은 /gichul-gong2/imyong-art/) — build/exams/imyong_organize.py → imyong_build_pdfs.py
실행: python3 build/newpages/gen_imyong_gichul.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gichul_exams_imyong as M
import gen_gichul_exam as GE
import json

import html as _h
import gen_sobang_seungjin_gichul as S
GRP = [('교육학', ['imyong-edu']),
       ('중등 교과', ['imyong-kor', 'imyong-eng', 'imyong-math', 'imyong-art', 'imyong-phys', 'imyong-chem', 'imyong-bio', 'imyong-earth', 'imyong-csci', 'imyong-soc', 'imyong-hist', 'imyong-geo', 'imyong-csoc', 'imyong-ethics',
                  'imyong-pe', 'imyong-music', 'imyong-hanmun', 'imyong-tech', 'imyong-home', 'imyong-techhome', 'imyong-info', 'imyong-chn', 'imyong-jpn', 'imyong-ger', 'imyong-fra', 'imyong-spa', 'imyong-rus', 'imyong-arab']),
       ('보건·사서·상담·영양·특수', ['imyong-health', 'imyong-lib', 'imyong-counsel', 'imyong-nutr', 'imyong-special']),
       ('초등·유치원·특수학교', ['imyong-cho', 'imyong-yu', 'imyong-sp-cho', 'imyong-sp-yu'])]


def bundle():
    esc = _h.escape
    known = {s for _, ss in GRP for s in ss}
    grp = GRP[:3] + [('중등 전문교과(직업계)', [s for s, _, _ in M.SUBJ if s not in known])] + GRP[3:]
    rows = []
    for g, ss in grp:
        for s in ss:
            if s not in M.NAME or not os.path.exists(os.path.join(GE.ROOT, 'overlay', 'ipsi', 'g', s + '.html')):
                continue
            ys = M.years(s)
            nm = sum(1 for p in M.PAPERS if p['slug'] == s and M.has_model(p))
            rows.append([g, M.NAME[s], '/ipsi/g/%s.html' % s, M.ICO[s], '%d~%d학년도 · %d개 학년도%s' % (min(ys), max(ys), len(ys), ' · 예시 답안 %d회차' % nm if nm else '')])
    tabs = [g for g, _ in grp if any(r[0] == g for r in rows)]
    tool = ('''<section class="card tool" id="tool"><style>
#tool [hidden]{display:none!important}
.gl-hd{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin:0 0 8px}.gl-hd b{font-size:20px;font-weight:600}.gl-hd span{font-size:13.5px;color:#4D5480}
.gl-chips{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding:4px 0 8px}.gl-chips::-webkit-scrollbar{display:none}.gl-chips button{flex:none;min-height:32px;padding:0 12px;border-radius:16px;border:1px solid #C9CDE6;background:#fff;font:inherit;font-size:13.5px;color:#2B2E5A;cursor:pointer;white-space:nowrap}.gl-chips button.on{background:#E4E8FF;border-color:#4A4FB8;color:#2F3590;font-weight:700}
@media(min-width:700px){.gl-chips{flex-wrap:wrap}}
.gl-g{margin:14px 0 4px;font-size:13px;font-weight:600;color:#4A4FB8}
.gl-i{display:flex;gap:12px;align-items:center;padding:11px 2px;border-bottom:1px solid #ECEEF8;text-decoration:none;color:#1B1E3A}
.gl-i i{flex:none;width:42px;height:42px;border-radius:10px;background:#4A4FB8;color:#fff;font-style:normal;font-weight:700;font-size:12.5px;display:flex;align-items:center;justify-content:center}
.gl-i span{min-width:0;font-size:14.5px;line-height:1.4}.gl-i b{font-weight:600}.gl-i small{display:block;font-size:12px;color:#4D5480}
.gl-q{width:100%%;box-sizing:border-box;height:38px;border:1px solid #C9CDE6;border-radius:19px;padding:0 14px;font:inherit;font-size:14px;margin:2px 0 6px;color:#1B1E3A}
</style>
<div class="gl-hd"><b>교원임용 기출</b><span>· 중등 %d과목 · 초등·유치원·특수 · 한국교육과정평가원 문제지</span></div>
<input class="gl-q" id="gl-q" type="search" placeholder="과목 이름으로 찾기 (예: 물리, 보건, 초등)" aria-label="과목 이름으로 찾기">
<div class="gl-chips" id="gl-c"><button type="button" class="on" data-g="">전체</button>%s</div>
<div id="gl-list"></div></section>''' % (sum(1 for r in rows if not r[0].startswith('초등')), ''.join('<button type="button" data-g="%s">%s</button>' % (esc(t), esc(t)) for t in tabs)),
            '''<script>(function(){var D=%s,g="",L=document.getElementById("gl-list"),Q=document.getElementById("gl-q");
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function draw(){var q=Q.value.replace(/\\s+/g,""),h="",last="";D.forEach(function(d){if(g&&d[0]!==g)return;if(q&&d[1].replace(/\\s+/g,"").indexOf(q)<0)return;if(d[0]!==last){h+='<p class="gl-g">'+esc(d[0])+'</p>';last=d[0]}
 h+='<a class="gl-i" href="'+d[2]+'"><i>'+esc(d[3])+'</i><span><b>'+esc(d[1])+' 임용 기출</b><small>'+esc(d[4])+'</small></span></a>'});L.innerHTML=h||'<p class="note">찾는 과목이 아직 없어요.</p>'}
document.getElementById("gl-c").addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;g=b.dataset.g;this.querySelectorAll("button").forEach(function(o){o.classList.toggle("on",o===b)});draw()});
Q.addEventListener("input",draw);draw()})();</script>''' % json.dumps(rows, ensure_ascii=False))
    n = len(rows)
    P = dict(slug='g-imyong', url='/ipsi/g/imyong.html', sec=('시험·자격증', '/ipsi/'), crumb3=' › 교원임용 기출', nosafe=True, warn='',
             name='임용 기출 전 과목 — 중등·초등·유치원·특수 문제지·예시답안·채점', h1='교원임용 <b>기출</b>',
             lead='한국교육과정평가원이 공개한 교원임용 1차 기출 문제지를 과목별로 모았어요. 교육학 논술과 전공 A·B, 초등·유치원·특수학교 교직논술·교육과정까지 학년도별로 보고 받을 수 있고, 회원은 답안을 써서 채점·예시 답안까지 볼 수 있어요.',
             desc='교원임용 기출 전 과목 %d개 — 중등 교육학·국어·영어·수학·물리·화학·생물·지구과학·역사·지리·일반사회·도덕윤리·체육·음악·미술·보건·사서·상담·영양·특수·전문교과, 초등·유치원·특수(유치원·초등) 교직논술·교육과정 A·B 문제지 PDF와 채점.' % n,
             tool=tool,
             rel='<section class="card rel"><h2>함께 보면 좋은 페이지</h2><ul><li><a href="/ipsi/imyong.html"><b>교원임용 선발·경쟁률</b><span>과목별 선발 인원·합격선</span></a></li>'
                 '<li><a href="/ipsi/g/imyong-edu.html"><b>임용 교육학 기출</b><span>교육학 논술 2014~2027</span></a></li><li><a href="/ipsi/"><b>기출 전체 목록</b><span>공무원·임용·자격증·수능 기출 한곳에</span></a></li></ul></section>',
             body=[('임용 기출 전 과목, 무엇이 있나요', '<p>평가원 기출문제 게시판의 중등교사 임용 1차(교육학·전공)와 초등·유치원·특수학교 교사 임용 1차 문제지를 2001~2027학년도까지 과목·학년도별로 올렸어요. 2013학년도 이전 객관식 회차는 공식 정답으로 바로 채점할 수 있어요.</p>'),
                   ('중등 전공 과목', '<p>국어·영어·수학·과학(물리·화학·생물·지구과학)·사회(일반사회·역사·지리)·도덕윤리·체육·음악·미술·한문·기술·가정·정보컴퓨터·제2외국어와 보건·사서·전문상담·영양·특수, 기계·전기·건설 같은 전문교과까지 있어요. 2014학년도부터는 전공 A·B 기입형·서술형이에요.</p>'),
                   ('초등·유치원·특수학교', '<p>초등·유치원·특수학교(유치원·초등) 교사 임용 1차는 교직논술과 교육과정 A·B로 치러요. 2012학년도까지는 교육학(객관식)·논술·교육과정이었어요.</p>'),
                   ('답안 쓰기와 채점', '<p>문제지 보기·내려받기는 누구나 할 수 있어요. 회원(무료, 카카오·네이버·구글 로그인)은 답안을 써서 답안 제출을 누르면 기입형 채점, 서술형 예상 점수, 예시 답안과 채점 항목 체크리스트를 볼 수 있어요. 예시 답안은 홍라이프가 쓴 것으로 공식 답안이 아니에요.</p>')],
             faq=[('임용 기출은 몇 과목이 있나요?', '중등 전공과 초등·유치원·특수학교를 합쳐 %d개 과목이에요.' % n),
                  ('문제지는 어디서 나온 건가요?', '한국교육과정평가원 기출문제 게시판(중등교사임용시험·초등교사임용시험)에 공개된 문제지를 그대로 올렸어요.'),
                  ('채점은 무료인가요?', '네, 무료예요. 다만 답안 제출·채점·예시 답안 보기는 회원 로그인이 필요해요.'),
                  ('정답이 있나요?', '2013학년도 이전 객관식 회차는 평가원 정답표가 있어요. 서술형으로 바뀐 2014학년도부터는 평가원이 정답을 공개하지 않아요.')],
             src='<li>한국교육과정평가원 「기출문제」 중등교사임용시험·초등교사임용시험 게시판 (2026-12-20 확인)</li>')
    print('wrote', S.G.page(P), n)


if __name__ == '__main__':
    n = M.write_data()
    print('예시 답안 문항', n)
    for s, _, _ in M.SUBJ:
        GE.run(s)
        GE.run_list(s)
        fp = os.path.join(GE.ROOT, 'overlay', 'ipsi', 'g', s + '.html')
        h = open(fp, encoding='utf-8').read()
        open(fp, 'w', encoding='utf-8').write(M.fix_list(h, s))
    bundle()
