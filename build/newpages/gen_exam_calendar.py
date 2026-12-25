#!/usr/bin/env python3
"""2027 시험 일정 달력 (공무원 / 수능·모평 / 자격증) → overlay/ipsi/exam-calendar.html
날짜는 기관 발표로 확인한 것만 넣는다. 확정 전 일정은 '발표 전' 목록으로만 보여 준다. (2026-12-19)"""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_sobang_seungjin_gichul as S
G = S.G

# (분류, 시작, 끝(없으면 하루), 이름, 종류, 기출 링크)
EV = [
  ('gong', '2027-01-18', '2027-01-22', 'PSAT 심화 원서접수', '접수', '/ipsi/gong9.html'),
  ('gong', '2027-01-25', '2027-01-29', '국가직 9급 원서접수', '접수', '/ipsi/gong9-2026-gukga.html'),
  ('gong', '2027-02-27', None, 'PSAT 심화 시험 (5급·외교관 1차 대체)', '시험', '/ipsi/gongmuwon/'),
  ('gong', '2027-03-22', '2027-03-26', '지방직 9급 원서접수', '접수', '/ipsi/gongmuwon/'),
  ('gong', '2027-03-23', None, 'PSAT 심화 성적 발표', '발표', '/ipsi/gongmuwon/'),
  ('gong', '2027-03-27', None, '국가직 9급 필기시험', '시험', '/ipsi/gong9-2026-gukga.html'),
  ('gong', '2027-05-17', '2027-05-21', 'PSAT 기본 원서접수', '접수', '/ipsi/gongmuwon/'),
  ('gong', '2027-06-16', None, '국가직 9급 최종 합격자 발표', '발표', '/ipsi/gong9-2026-gukga.html'),
  ('gong', '2027-06-19', None, '지방직 9급 필기시험 (교육청 포함)', '시험', '/ipsi/gongmuwon/'),
  ('gong', '2027-07-10', None, 'PSAT 기본 시험 (7급 1차 대체)', '시험', '/ipsi/gongmuwon/'),
  ('gong', '2027-07-12', '2027-07-16', '국가직 7급 원서접수', '접수', '/ipsi/gongmuwon/'),
  ('gong', '2027-08-03', None, 'PSAT 기본 성적 발표', '발표', '/ipsi/gongmuwon/'),
  ('gong', '2027-10-02', None, '국가직 7급 필기시험', '시험', '/ipsi/gongmuwon/'),
  ('gong', '2027-10-16', None, '지방직 7급 필기시험', '시험', '/ipsi/gongmuwon/'),
  ('su', '2027-11-18', None, '2028학년도 수능', '시험', '/ipsi/gichul/'),
  ('su', '2027-12-10', None, '2028학년도 수능 성적 통지', '발표', '/ipsi/suneung-2027.html'),
  ('cert', '2027-01-12', '2027-01-19', '한능검 82회 원서접수', '접수', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-02-13', None, '한능검 82회 (심화)', '시험', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-02-26', None, '한능검 82회 발표', '발표', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-04-20', '2027-04-27', '한능검 83회 원서접수', '접수', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-05-23', None, '한능검 83회 (심화·기본)', '시험', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-06-04', None, '한능검 83회 발표', '발표', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-07-06', '2027-07-13', '한능검 84회 원서접수', '접수', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-08-07', None, '한능검 84회 (심화·기본)', '시험', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-08-20', None, '한능검 84회 발표', '발표', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-09-06', '2027-09-13', '한능검 85회 원서접수', '접수', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-10-16', None, '한능검 85회 (심화)', '시험', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-10-29', None, '한능검 85회 발표', '발표', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-11-02', '2027-11-09', '한능검 86회 원서접수', '접수', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-11-27', None, '한능검 86회 (심화)', '시험', '/ipsi/hanneung-gichul.html'),
  ('cert', '2027-12-10', None, '한능검 86회 발표', '발표', '/ipsi/hanneung-gichul.html'),
]
TBA = {
  'gong': ['경찰 순경 1차 필기 — 경찰청 2027 채용계획 공고 후 추가', '소방공무원 공채 필기 — 소방청 공고 후 추가', '군무원·해양경찰 — 각 기관 공고 후 추가'],
  'su': ['6월 모의평가 — 6월 초 시행 예정 (평가원 발표 후 날짜 추가)', '하반기 모의평가 — 2027년부터 9월이 아닌 8월 넷째·다섯째 주 시행 (날짜 발표 후 추가)', '전국연합학력평가(3·5·7·10월) — 교육청 일정 발표 후 추가'],
  'cert': ['공인중개사·주택관리사·사회복지사1급 등 — 큐넷 2027 시행계획 확인 후 추가'],
}
TABS = [('gong', '공무원'), ('su', '수능·모평·학평'), ('cert', '자격증')]

TOOL = ('''<section class="card tool" id="tool"><style>
.cl-tabs{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 10px}.cl-tabs button{min-height:36px;padding:0 14px;border-radius:18px;border:1px solid #C9CDE6;background:#fff;font:inherit;font-size:14px;color:#1B1E3A;cursor:pointer}.cl-tabs button.on{background:#1B1E3A;color:#fff;border-color:#1B1E3A;font-weight:800}
.cl-hd{display:flex;align-items:center;justify-content:center;gap:16px;margin:6px 0}.cl-hd b{font-size:20px;min-width:110px;text-align:center}.cl-hd button{width:38px;height:38px;border-radius:19px;border:1px solid #C9CDE6;background:#fff;font:inherit;font-size:18px;cursor:pointer}
.cl-g{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:3px}.cl-w{text-align:center;font-size:12px;font-weight:800;color:#4D5480;padding:4px 0}.cl-w:first-child{color:#B4234A}.cl-w:last-child{color:#2F55D4}
.cl-d{min-height:72px;border:1px solid #ECEEF8;border-radius:8px;padding:3px;background:#fff;min-width:0;cursor:pointer;text-align:left;font:inherit;color:#1B1E3A;display:flex;flex-direction:column;align-items:flex-start;justify-content:flex-start}.cl-d.x{background:transparent;border:0;cursor:default}.cl-d b{font-size:12px}.cl-d.sun b{color:#B4234A}.cl-d.sat b{color:#2F55D4}.cl-d.sel{border:2px solid #4A4FB8}.cl-d.today{background:#EEF0FF}
.cl-e{display:block;margin-top:2px;font-size:10.5px;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.cl-e.t1{color:#B4234A;font-weight:800}.cl-e.t0{color:#4A4FB8}.cl-e.t2{color:#2F8F72}
@media(max-width:620px){.cl-d{min-height:50px;flex-direction:row;flex-wrap:wrap;align-content:flex-start}.cl-d b{width:100%}.cl-e{display:inline-block;font-size:0;width:9px;height:9px;border-radius:5px;background:currentColor;margin:4px 2px 0 0}}
.cl-day{margin:12px 0 0;border:1px solid #E1E3F2;border-radius:14px;padding:6px 14px;background:#fff}.cl-day h3{margin:8px 0 4px;font-size:16px}
.cl-it{display:flex;gap:10px;align-items:baseline;padding:9px 0;border-top:1px dashed #D3D6EC;font-size:14.5px}.cl-it em{font-style:normal;font-size:12px;font-weight:800;padding:1px 7px;border-radius:8px;color:#fff;flex:none}.cl-it a{font-size:13px;margin-left:auto;white-space:nowrap}
.cl-tba{margin:12px 0 0;padding:10px 14px;border-radius:14px;background:#F2F3FA;font-size:13.5px;line-height:1.7}
</style>
<h2>2027 시험 일정 달력</h2><p class="note">날짜를 누르면 그날 일정과 지난 기출 바로 풀기가 나와요. 빨강 = 시험, 파랑 = 원서접수, 초록 = 발표.</p>
<div class="cl-tabs">''' + ''.join('<button type="button" data-t="%s"%s>%s</button>' % (k, ' class="on"' if i == 0 else '', v) for i, (k, v) in enumerate(TABS)) + '''</div>
<div class="cl-hd"><button type="button" id="cl-p" aria-label="이전 달">‹</button><b id="cl-m"></b><button type="button" id="cl-n" aria-label="다음 달">›</button></div>
<div class="cl-g" id="cl-g"></div><div class="cl-day" id="cl-day"></div><div class="cl-tba" id="cl-tba"></div></section>''',
 '''<script>(function(){var EV=%s,TBA=%s,K={'접수':0,'시험':1,'발표':2},C=['#4A4FB8','#B4234A','#2F8F72'];
var t=(location.search.match(/[?&]t=(gong|su|cert)/)||[])[1]||'gong',y=2027,m=0,sel=null;
function on(d,e){var a=e[1],b=e[2]||e[1];return d>=a&&d<=b}
function pad(n){return n<10?'0'+n:''+n}
function evs(d){return EV.filter(function(e){return e[0]===t&&on(d,e)})}
function first(){var x=EV.filter(function(e){return e[0]===t}).map(function(e){return e[1]}).sort()[0];if(x){y=+x.slice(0,4);m=+x.slice(5,7)-1}}
function draw(){var g=document.getElementById('cl-g'),h='';['일','월','화','수','목','금','토'].forEach(function(w){h+='<div class="cl-w">'+w+'</div>'});
 var f=new Date(y,m,1).getDay(),n=new Date(y,m+1,0).getDate(),td=new Date(),tk=td.getFullYear()+'-'+pad(td.getMonth()+1)+'-'+pad(td.getDate());
 for(var i=0;i<f;i++)h+='<div class="cl-d x"></div>';
 for(var d=1;d<=n;d++){var k=y+'-'+pad(m+1)+'-'+pad(d),w=(f+d-1)%%7,E=evs(k);
  h+='<button type="button" class="cl-d'+(w===0?' sun':w===6?' sat':'')+(k===sel?' sel':'')+(k===tk?' today':'')+'" data-k="'+k+'"><b>'+d+'</b>'+E.slice(0,2).map(function(e){return '<span class="cl-e t'+K[e[4]]+'">● '+e[3]+'</span>'}).join('')+(E.length>2?'<span class="cl-e">+'+(E.length-2)+'</span>':'')+'</button>'}
 g.innerHTML=h;document.getElementById('cl-m').textContent=y+'. '+pad(m+1);
 g.querySelectorAll('.cl-d[data-k]').forEach(function(b){b.addEventListener('click',function(){sel=b.dataset.k;draw();day()})});}
function day(){var el=document.getElementById('cl-day'),L=sel?evs(sel):EV.filter(function(e){return e[0]===t&&e[1].slice(0,7)===y+'-'+pad(m+1)});
 var ttl=sel?(+sel.slice(5,7))+'월 '+(+sel.slice(8))+'일':(m+1)+'월 전체 일정';
 el.innerHTML='<h3>'+ttl+'</h3>'+(L.length?L.map(function(e){var dt=(+e[1].slice(5,7))+'.'+(+e[1].slice(8))+(e[2]?'~'+(+e[2].slice(5,7))+'.'+(+e[2].slice(8)):'');
  return '<div class="cl-it"><em style="background:'+C[K[e[4]]]+'">'+e[4]+'</em><span><b>'+e[3]+'</b><br><small>'+dt+'</small></span><a href="'+e[5]+'">지난 기출 바로 풀기 ›</a></div>'}).join(''):'<p class="note">이날은 일정이 없어요.</p>');}
function tba(){document.getElementById('cl-tba').innerHTML='<b>발표 전 일정</b><br>'+TBA[t].map(function(x){return '· '+x}).join('<br>')}
document.querySelectorAll('.cl-tabs button').forEach(function(b){b.classList.toggle('on',b.dataset.t===t);b.addEventListener('click',function(){t=b.dataset.t;sel=null;first();draw();day();tba();document.querySelectorAll('.cl-tabs button').forEach(function(o){o.classList.toggle('on',o===b)})})});
document.getElementById('cl-p').onclick=function(){m--;if(m<0){m=11;y--}sel=null;draw();day()};document.getElementById('cl-n').onclick=function(){m++;if(m>11){m=0;y++}sel=null;draw();day()};
first();draw();day();tba();})();</script>''' % (json.dumps(EV, ensure_ascii=False), json.dumps(TBA, ensure_ascii=False)))

P = dict(slug='exam-calendar', url='/ipsi/exam-calendar.html', sec=('시험·공부', '/ipsi/'),
  crumb3=' › 2027 시험 일정', nosafe=True, warn='',
  name='2027 시험 일정 달력 — 공무원·수능·한능검 원서접수·시험일·발표',
  h1='2027 <b>시험 일정</b> 달력',
  lead='2027년 국가직·지방직 9급과 7급, PSAT, 2028학년도 수능, 한국사능력검정시험의 원서접수·시험일·발표를 달력 한 장에 모았어요. 날짜를 누르면 그 시험의 지난 기출을 바로 풀 수 있어요.',
  desc='2027 공무원 시험 일정(국가직 9급 3월 27일, 지방직 9급 6월 19일, 국가직 7급 10월 2일, PSAT), 2028학년도 수능 11월 18일, 한능검 82~86회 일정을 달력으로 확인하고 지난 기출을 바로 풀어 봐요.',
  tool=TOOL,
  rel=('<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>'
    '<li><a href="/ipsi/gong9-2026-gukga.html"><b>2026 국가직 9급 기출 바로 풀기</b><span>5과목 100분 실전·과목별 20분</span></a></li>'
    '<li><a href="/ipsi/hanneung-gichul.html"><b>한국사능력검정 기출</b><span>심화 44~81회 바로 채점</span></a></li>'
    '<li><a href="/ipsi/suneung-2027.html"><b>2027 수능 등급컷</b><span>확정 등급컷·백분위</span></a></li></ul></section>'),
  body=[
    ('2027 공무원 시험 일정 한눈에 보기',
     '<div class="scroll"><table><thead><tr><th>시험</th><th>원서접수</th><th>필기시험</th></tr></thead><tbody>'
     '<tr><td>국가직 9급</td><td>1월 25일~29일</td><td>3월 27일</td></tr>'
     '<tr><td>지방직 9급 (교육청 포함)</td><td>3월 22일~26일</td><td>6월 19일</td></tr>'
     '<tr><td>국가직 7급</td><td>7월 12일~16일</td><td>10월 2일</td></tr>'
     '<tr><td>지방직 7급</td><td>—</td><td>10월 16일</td></tr>'
     '<tr><td>PSAT 심화 / 기본</td><td>1월 18~22일 / 5월 17~21일</td><td>2월 27일 / 7월 10일</td></tr></tbody></table></div>'
     '<p>2027년부터 9급 필기의 한국사는 한국사능력검정시험 3급 이상으로 대체되고, 남은 과목은 과목당 25문항으로 늘어나요. 5급과 외교관 1차는 PSAT 심화, 7급 1차는 PSAT 기본 성적으로 대체돼요. 직렬별 선발 인원과 과목은 1월 초 시험계획 공고에서 확인하세요.</p>'),
    ('2028학년도 수능·모의평가 일정',
     '<p>2028학년도 수능은 <b>2027년 11월 18일(목)</b>에 치르고, 성적은 12월 10일에 통지돼요. 선택과목이 없는 통합형 수능의 첫해예요. 6월 모의평가는 예년처럼 6월에, 하반기 모의평가는 2027년부터 9월이 아닌 <b>8월 넷째·다섯째 주</b>에 치러요. 정확한 날짜가 발표되면 달력에 바로 넣어요.</p>'),
    ('한국사능력검정시험 2027 일정',
     '<p>2027년에는 82회(2월 13일)부터 86회(11월 27일)까지 다섯 번 치러요. 기본(4~6급)은 83회(5월 23일)와 84회(8월 7일)에만 있어요. 9급 공채에 쓰려면 필기시험 전날까지 발표된 3급 이상 성적이 필요해요.</p>'),
  ],
  faq=[('2027 국가직 9급 시험은 언제인가요?', '필기시험은 2027년 3월 27일(토)이고, 원서접수는 1월 25일부터 29일까지예요. 최종 합격자 발표는 6월 16일이에요.'),
       ('지방직 9급과 교육청 시험은 언제인가요?', '지방직 9급(시도교육청 교육행정직 포함) 필기는 6월 19일이에요. 접수 기간과 면접 일정은 시·도마다 다를 수 있으니 응시 지역 공고를 꼭 확인하세요.'),
       ('2028학년도 수능은 언제인가요?', '2027년 11월 18일(목)이에요. 성적은 12월 10일에 통지돼요.'),
       ('모의평가 일정은 왜 비어 있나요?', '평가원이 정확한 날짜를 아직 발표하지 않아서예요. 발표 전 일정은 달력 아래 \'발표 전 일정\'에 적어 두고, 발표되면 바로 넣어요.'),
       ('일정이 바뀔 수도 있나요?', '네. 기관 사정으로 바뀔 수 있어요. 응시 전에는 꼭 해당 기관의 최종 공고를 확인하세요.')],
  src=('<li>인사혁신처 「2027년도 공직적격성평가 시험계획·국가공무원 공개경쟁채용시험 일정」 (2026-11-05, 정책브리핑)</li>'
       '<li>지방공무원 시험 일정: 행정안전부 2027 지방공무원 시험 일정 발표 기준 (시·도 공고로 재확인)</li>'
       '<li>교육부 「2028학년도 대학수학능력시험 시행 일정」, 「2028학년도 하반기 수능 모의평가 일정 변경」</li>'
       '<li>국사편찬위원회 「2027년도 한국사능력검정시험 시행 일정」 (2026-11-03)</li>'))

if __name__ == '__main__':
    print('wrote', G.page(P))
