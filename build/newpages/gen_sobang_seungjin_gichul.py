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


CIR = '①②③④'
OV = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'overlay')


def size(path):
    try:
        n = os.path.getsize(OV + path)
    except OSError:
        return ''
    return ('%.1fMB' % (n / 1048576)) if n >= 1048576 else ('%dKB' % round(n / 1024))


PDFI = ('<svg class="gx-pi" width="18" height="22" viewBox="0 0 18 22" aria-hidden="true"><path d="M2 1h9l5 5v15H2z" fill="#fff" stroke="#1B1E3A" stroke-width="1.4"/>'
        '<rect x=".5" y="11" width="13" height="7" rx="1.5" fill="#B4234A"/><text x="7" y="16.6" font-size="5.6" font-family="sans-serif" font-weight="700" fill="#fff" text-anchor="middle">PDF</text></svg>')
DLI = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#4A4FB8" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>')


def frow(name, href, meta, extra=''):
    return ('<div class="gx-f"><div class="gx-fl">%s<a href="%s" download>%s</a><a class="gx-dl" href="%s" download aria-label="%s 받기">%s</a>%s</div>'
            '<p>%s</p></div>' % (PDFI, href, name, href, name, DLI, extra, meta))


panels, tabs = [], []
for i, e in enumerate(EXAMS):
    ex = 'sobang-%d-%s' % (e['y'], e['slug'])
    pdf = F + '%d-sobang-seungjin-%s.pdf' % (e['y'], e['slug'])
    dap = F + '%d-sobang-seungjin-%s-dap.pdf' % (e['y'], e['slug'])
    zp = F + '%d-sobang-seungjin-%s.zip' % (e['y'], e['slug'])
    su = html.escape(solve_url(e))
    tabs.append('<button type="button" class="gx-rk%s" data-i="%d" aria-pressed="%s">%s</button>' % (' on' if i == 0 else '', i, 'true' if i == 0 else 'false', e['rank']))
    stabs = ''.join('<button type="button" class="gx-st%s" data-s="%d">%s</button>' % (' on' if j == 0 else '', j, sb) for j, sb in enumerate(e['subs']))
    grids = []
    for j, sb in enumerate(e['subs']):
        cells = []
        for q in range(1, 26):
            ans = e['key'][j][q - 1] if e['key'] else ''
            cells.append('<button type="button" class="gx-c" data-q="%d" data-a="%s"><b>%d</b><span>%s</span></button>'
                         % (q, ans, q, ('정답 ' + CIR[int(ans) - 1]) if ans else '&nbsp;'))
            if q == 12:
                cells.append('<a class="gx-go sg-solve" href="%s" data-href="%s">▶<br>바로풀기</a>' % (su, su))
        grids.append('<div class="gx-grid" data-s="%d"%s>%s</div>' % (j, '' if j == 0 else ' hidden', ''.join(cells)))
    files = frow('%d 소방 승진시험 %s 문제' % (e['y'], e['rank']), pdf, '2026-11-09 · ' + size(pdf),
                 '<a class="gx-omr sg-solve" href="%s" data-href="%s">▶ 바로 풀기</a>' % (su, su))
    if e['key']:
        files += frow('%s 확정답안' % e['rank'], dap, '2026-11-16 · ' + size(dap))
    files += frow('문제+정답 한 번에 (ZIP)' if e['key'] else '문제 ZIP', zp, '2026-11-16 · ' + size(zp))
    note = ('정답은 소방청 확정답안이에요. 번호를 누르면 정답과 다른 사람들 정답률이 나와요.' if e['key']
            else '소방장 정답은 확인 중이에요. 바로 풀기에서 정답을 직접 넣어 채점할 수 있어요.')
    panels.append(
        '<div class="gx-p" data-i="%d" data-ex="%s" data-subs="%s"%s>'
        '<p class="gx-subs">%s <span>각 25문항 · 4지선다 · 75분</span></p>'
        '<div class="gx-box gx-files">%s</div>'
        '<div class="gx-box gx-map"><div class="gx-bh"><h3>문항 지도</h3><span>빨간 칸 = 정답률 50%% 아래</span></div>'
        '<div class="gx-stabs">%s</div>%s<p class="gx-info" aria-live="polite">%s</p></div>'
        '<div class="gx-box gx-wrong" hidden><h3>많이 틀린 문항</h3><div class="gx-wl"></div><p class="gx-small">바로 풀기로 채점한 사람들의 정답률이에요.</p></div>'
        '</div>' % (i, ex, html.escape('|'.join(e['subs'])), '' if i == 0 else ' hidden', ' · '.join(e['subs']), files, stabs, ''.join(grids), note))

FACES = [('매우 어려움', '#B4234A', 'M8 17c2-2.5 6-2.5 8 0'), ('어려움', '#C2603A', 'M8.5 16.5c2-1.5 5-1.5 7 0'), ('보통', '#6E7394', 'M9 16h6'),
         ('쉬움', '#2F8F72', 'M8.5 15c2 1.5 5 1.5 7 0'), ('매우 쉬움', '#4A4FB8', 'M8 14.5c2 3 6 3 8 0')]
VOTE = ''.join('<button type="button" class="gx-v" data-v="%d"><svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10.5" fill="none" stroke="%s" stroke-width="1.6"/>'
               '<circle cx="8.8" cy="9.8" r="1.2" fill="%s"/><circle cx="15.2" cy="9.8" r="1.2" fill="%s"/><path d="%s" fill="none" stroke="%s" stroke-width="1.6" stroke-linecap="round"/></svg>'
               '<b>&nbsp;</b><span>%s</span></button>' % (k, c, c, c, m, c, l) for k, (l, c, m) in enumerate(FACES))

TOOL = ("""<section class="card tool" id="tool"><style>
#tool h2{margin:0 0 6px}#tool [hidden]{display:none!important}
.gx-rks{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0 4px}
.gx-rk{min-height:40px;padding:0 18px;border-radius:20px;border:1px solid #C9CDE6;background:#fff;color:#1B1E3A;font:inherit;font-size:15px;cursor:pointer}
.gx-rk.on{background:#1B1E3A;border-color:#1B1E3A;color:#fff;font-weight:800}
.gx-subs{margin:8px 0 0;font-size:14px;font-weight:700;color:#2B2E5A}.gx-subs span{font-weight:500;color:#4D5480;font-size:13px}
.gx-box{margin:12px 0 0;padding:14px;border-radius:16px;background:#fff;border:1px solid #E1E3F2}
.gx-bh{display:flex;align-items:baseline;justify-content:space-between;gap:8px;flex-wrap:wrap}.gx-box h3{margin:0;font-size:18px;color:#1B1E3A}.gx-bh span{font-size:12px;color:#4D5480}
.gx-stabs{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0 12px}
.gx-st{min-height:32px;padding:0 12px;border-radius:16px;border:1px solid #C9CDE6;background:#fff;font:inherit;font-size:13px;color:#1B1E3A;cursor:pointer}.gx-st.on{background:#DCE2FF;border-color:#DCE2FF;font-weight:800}
.gx-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;max-width:460px}
.gx-c,.gx-go{min-height:50px;border-radius:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;padding:2px}
.gx-c{border:1px solid #C9CDE6;background:#fff;font:inherit;color:#1B1E3A;cursor:pointer}.gx-c b{font-size:15px}.gx-c span{font-size:11px;color:#4D5480;white-space:nowrap}
.gx-c.low{border:2px solid #B4234A;background:#FFF3F5}.gx-c.low b,.gx-c.low span{color:#B4234A}.gx-c.sel{outline:2px solid #4A4FB8;outline-offset:1px}
.gx-go{background:#4A4FB8;color:#fff!important;text-decoration:none!important;font-weight:800;font-size:12px;line-height:1.25;text-align:center}
.gx-info{margin:10px 0 0;font-size:13px;color:#2B2E5A;line-height:1.55}
.gx-files{padding:2px 14px}.gx-f{padding:12px 0;border-bottom:1px dashed #C9CDE6}.gx-f:last-child{border-bottom:0}
.gx-fl{display:flex;align-items:center;gap:8px}.gx-fl>a:first-of-type{flex:1;min-width:0;font-weight:700;font-size:14.5px;line-height:1.35;text-decoration:none;color:#2B2E8A}
.gx-pi{flex:none}.gx-dl{flex:none;display:flex;padding:4px}.gx-omr{flex:none;height:26px;padding:0 10px;white-space:nowrap;border-radius:12px;background:#4A4FB8;color:#fff!important;font-size:11.5px;font-weight:800;display:flex;align-items:center;text-decoration:none!important}
.gx-f p{margin:3px 0 0 26px;font-size:12px;color:#4D5480}
.gx-wl div{display:flex;justify-content:space-between;gap:8px;padding:9px 0;border-top:1px dashed #C9CDE6;font-size:14px}.gx-wl div b:last-child{color:#B4234A}.gx-small{margin:6px 0 0;font-size:12px;color:#4D5480}
.gx-vt{margin:16px 0 0}.gx-vt p{margin:0 0 8px;font-size:14px;font-weight:700;color:#1B1E3A}.gx-vt p span{font-weight:500;color:#4D5480;font-size:12.5px}
.gx-vs{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;max-width:460px}
.gx-v{min-height:76px;border:1px solid #C9CDE6;border-radius:14px;background:#fff;font:inherit;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:2px;cursor:pointer}
.gx-v b{font-size:13px;color:#1B1E3A}.gx-v span{font-size:10.5px;color:#3F4568;white-space:nowrap}.gx-v.on{border:2px solid #4A4FB8;background:#EEF0FF}
@media(max-width:360px){.gx-v span{font-size:9.5px}}
.gx-map{background:#1B1E3A;border-color:#1B1E3A;color:#fff}.gx-map h3{color:#fff}.gx-map .gx-bh span{color:#C9CDE6}
.gx-map .gx-st{background:transparent;color:#fff;border-color:rgba(255,255,255,.35)}.gx-map .gx-st.on{background:#DCE2FF;color:#1B1E3A;border-color:#DCE2FF}
.gx-map .gx-c{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.28);color:#fff}.gx-map .gx-c span{color:#C9CDE6}
.gx-map .gx-c.low{background:rgba(209,42,74,.32);border-color:#FF8AA6}.gx-map .gx-c.low b,.gx-map .gx-c.low span{color:#FFD3DD}
.gx-map .gx-go{background:#6C73F0}.gx-map .gx-info{color:#E4E6F5}

</style>
<h2>2026 소방 승진시험 (위·장·교)</h2>
<p class="note">계급을 고르고 <b>▶ 바로풀기</b>(또는 <b>OMR</b>)를 누르면 새 창에 문제지와 OMR 카드, 75분 타이머가 함께 떠요. 제출하면 과목별 점수가 바로 나와요.</p>
<div class="gx-rks">""" + ''.join(tabs) + '</div>' + ''.join(panels) +
"""<div class="gx-vt"><p>체감 난이도 <span class="gx-vn"></span></p><div class="gx-vs">""" + VOTE + """</div></div>
</section>""", """<script>
(function(){var API='https://hl-rate.85hongdongwoo.workers.dev/x',CIR='①②③④',T=document.getElementById('tool');
document.querySelectorAll('.sg-solve').forEach(function(a){a.addEventListener('click',function(e){
 var w=window.open(a.getAttribute('data-href'),'sgsolve','width='+Math.min(1400,screen.availWidth)+',height='+screen.availHeight);
 if(w){e.preventDefault();try{w.focus();}catch(_){}}});});
var P=[].slice.call(T.querySelectorAll('.gx-p')),cur=0,X={};
function ex(){return P[cur].getAttribute('data-ex')}
function rate(p,qi){var x=X[p.getAttribute('data-ex')];if(!x||!x.q||!x.q[qi])return null;var r=x.q[qi],t=r[0]+r[1]+r[2]+r[3]+r[4]+(r[5]||0);return t?r:null}
function paint(p){var x=X[p.getAttribute('data-ex')];var subs=p.getAttribute('data-subs').split('|'),wl=[];
 p.querySelectorAll('.gx-grid').forEach(function(g){var s=+g.getAttribute('data-s');g.querySelectorAll('.gx-c').forEach(function(c){var q=+c.getAttribute('data-q'),a=+c.getAttribute('data-a'),r=rate(p,s*25+q-1);
  c.classList.remove('low');if(a&&r){var t=r.reduce(function(m,n){return m+n},0),pc=Math.round(r[a]/t*100);c.setAttribute('data-pc',pc);if(pc<50)c.classList.add('low');
   var w=0,bw=0;for(var k=1;k<5;k++)if(k!==a&&r[k]>bw){bw=r[k];w=k}wl.push([pc,subs[s]+' '+q+'번',w?CIR[w-1]:'']);}});});
 var box=p.querySelector('.gx-wrong');if(wl.length&&x&&x.n>=5){wl.sort(function(a,b){return a[0]-b[0]});box.querySelector('.gx-wl').innerHTML=wl.slice(0,5).map(function(w){return '<div><span><b>'+w[1]+'</b>'+(w[2]?' <small>많이 고른 오답 '+w[2]+'</small>':'')+'</span><b>'+w[0]+'%</b></div>'}).join('');box.hidden=false}else box.hidden=true;}
function votes(){var x=X[ex()],d=x&&x.d?x.d:null,t=d?d.reduce(function(a,b){return a+b},0):0;
 T.querySelectorAll('.gx-v').forEach(function(b){var v=+b.getAttribute('data-v');b.querySelector('b').innerHTML=d?d[v]:'&nbsp;';var m=null;try{m=localStorage.getItem('gxv:'+ex())}catch(_){}b.classList.toggle('on',m!==null&&+m===v)});
 T.querySelector('.gx-vn').textContent=t?'· '+t+'명 투표'+(x.n?' · '+x.n+'번 채점됨':''):'· 한 번 눌러 남겨 주세요';}
function load(p){var e=p.getAttribute('data-ex');if(X[e]){paint(p);votes();return}
 fetch(API+'?e='+e).then(function(r){return r.json()}).then(function(x){if(x&&x.d){X[e]=x;paint(p);}votes();}).catch(function(){votes()});}
T.querySelectorAll('.gx-rk').forEach(function(b){b.addEventListener('click',function(){cur=+b.getAttribute('data-i');
 T.querySelectorAll('.gx-rk').forEach(function(o){var on=o===b;o.classList.toggle('on',on);o.setAttribute('aria-pressed',on)});
 P.forEach(function(p,i){p.hidden=i!==cur});load(P[cur]);});});
P.forEach(function(p){p.querySelectorAll('.gx-st').forEach(function(b){b.addEventListener('click',function(){var s=b.getAttribute('data-s');
 p.querySelectorAll('.gx-st').forEach(function(o){o.classList.toggle('on',o===b)});p.querySelectorAll('.gx-grid').forEach(function(g){g.hidden=g.getAttribute('data-s')!==s});});});
 p.addEventListener('click',function(e){var c=e.target.closest('.gx-c');if(!c)return;p.querySelectorAll('.gx-c.sel').forEach(function(o){o.classList.remove('sel')});c.classList.add('sel');
  var sb=p.querySelector('.gx-st.on').textContent,a=+c.getAttribute('data-a'),pc=c.getAttribute('data-pc');
  p.querySelector('.gx-info').innerHTML='<b>'+sb+' '+c.getAttribute('data-q')+'번</b> · '+(a?'정답 <b>'+CIR[a-1]+'</b>':'정답 확인 중')+(pc?' · 정답률 '+pc+'%':' · 정답률은 채점한 사람이 모이면 나와요');});});
T.querySelectorAll('.gx-v').forEach(function(b){b.addEventListener('click',function(){var v=+b.getAttribute('data-v'),e=ex();try{localStorage.setItem('gxv:'+e,v)}catch(_){}
 votes();fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({e:e,k:'d',v:v})}).then(function(r){return r.json()}).then(function(j){if(j&&j.d){X[e]=X[e]||{n:0,q:[]};X[e].d=j.d;votes();}}).catch(function(){});});});
load(P[0]);})();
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
