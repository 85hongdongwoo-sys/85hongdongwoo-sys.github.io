#!/usr/bin/env python3
"""고검색 시즌 페이지 2종: 2027 새해 카운트다운(/calendar/newyear-2027.html), 2027년 달력(/calendar/calendar-2027.html).
사실 출처: 우주항공청 「2027년 월력요항」(공고 제2026-0078호), 한국천문연구원 음양력 변환. 2026-12-02 확인. 로컬 실행:
    python3 build/newpages/gen_season4.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hwp'))
import gen_hwp_tools as G

PAGES = []

# 2027 공휴일 (월력요항): 날짜, 이름, 대체공휴일 여부
HOL = [('2027-01-01', '신정', 0), ('2027-02-06', '설 연휴', 0), ('2027-02-07', '설날', 0), ('2027-02-08', '설 연휴', 0),
       ('2027-02-09', '대체공휴일(설날)', 1), ('2027-03-01', '삼일절', 0), ('2027-05-01', '노동절', 0), ('2027-05-03', '대체공휴일(노동절)', 1),
       ('2027-05-05', '어린이날', 0), ('2027-05-13', '부처님오신날', 0), ('2027-06-06', '현충일', 0), ('2027-07-17', '제헌절', 0),
       ('2027-07-19', '대체공휴일(제헌절)', 1), ('2027-08-15', '광복절', 0), ('2027-08-16', '대체공휴일(광복절)', 1),
       ('2027-09-14', '추석 연휴', 0), ('2027-09-15', '추석', 0), ('2027-09-16', '추석 연휴', 0), ('2027-10-03', '개천절', 0),
       ('2027-10-04', '대체공휴일(개천절)', 1), ('2027-10-09', '한글날', 0), ('2027-10-11', '대체공휴일(한글날)', 1),
       ('2027-12-25', '성탄절', 0), ('2027-12-27', '대체공휴일(성탄절)', 1)]
HOL_JS = '{' + ','.join(f"'{d}':['{n}',{s}]" for d, n, s in HOL) + '}'

REL = ('<section class="card rel"><h2>함께 보면 좋은 도구</h2><ul>'
       '<li><a href="/calendar/seollal-2027.html"><b>2027 설날 날짜·연휴 D-day</b></a></li>'
       '<li><a href="/calendar/holidays.html"><b>공휴일·대체공휴일</b></a></li>'
       '<li><a href="/calendar/dday.html"><b>디데이 계산기</b></a></li>'
       '<li><a href="/calendar/lunar.html"><b>음력 양력 변환</b></a></li>'
       '<li><a href="/calendar/"><b>날짜·달력 도구 모음</b></a></li></ul></section>')

SRC = ('<li>우주항공청 「2027년 월력요항」(공고 제2026-0078호, 2026-06-29) — 2027 공휴일·대체공휴일 7일, 설날 2월 7일, 입춘 2월 4일 (2026-12-02 확인)</li>'
       '<li>한국천문연구원 천문우주지식정보 음양력 변환 — 2027년 음력 1월 1일 = 양력 2월 7일, 세차 정미(丁未) (2026-12-02 확인)</li>'
       '<li>인사혁신처 「관공서의 공휴일에 관한 규정」 — 대체공휴일 기준 (2026-12-02 확인)</li>')

# ── 1) 2027 새해 카운트다운 (/calendar/newyear-2027.html) ──
NY_TOOL = ("""<section class="card tool" id="tool"><style>#tool h2{margin:0 0 10px}
#nyc{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:8px 0 4px}
#nyc div{background:#EEF1FB;border-radius:14px;padding:14px 4px;text-align:center}
#nyc b{display:block;font-size:clamp(28px,8vw,46px);font-weight:800;color:#3B3FB6;font-variant-numeric:tabular-nums;line-height:1.1}
#nyc span{font-size:13px;color:#5B6B82;font-weight:600}
#nyt{text-align:center;font-size:15px;color:#5B6B82;margin:6px 0 2px}
#nyfs{display:block;margin:10px auto 0}</style>
<h2 id="nyh">2027년 새해까지</h2>
<div id="nyc"><div><b id="cd">0</b><span>일</span></div><div><b id="ch">00</b><span>시간</span></div><div><b id="cm">00</b><span>분</span></div><div><b id="cs">00</b><span>초</span></div></div>
<p id="nyt">기준: 한국 시간 2027년 1월 1일 0시 0분 0초</p>
<div class="tiles hk-tiles"><div class="tile"><div class="k">2027년</div><div class="v">정미년 · 붉은 양띠</div></div><div class="tile"><div class="k">설날 (양띠 시작)</div><div class="v">2월 7일 (일)</div></div><div class="tile light"><div class="k">입춘 (사주 기준)</div><div class="v">2월 4일 (목)</div></div></div>
<button class="btn" id="nyfs" type="button">전체 화면으로 보기</button>
<p class="note">시계는 이 기기의 시간으로 계산해요. 1초까지 정확히 맞추려면 <a href="/calendar/big-clock.html">서버시간·큰 시계</a>와 함께 보세요.</p>
</section>""", """<script>
(function(){var $=HL.$;var ny=new Date('2027-01-01T00:00:00+09:00'),sl=new Date('2027-02-07T00:00:00+09:00');
function p(n){return (n<10?'0':'')+n;}
function upd(){var now=new Date(),t=ny,h='2027년 새해까지';
 if(now>=ny){t=sl;h='2027 설날(양띠 시작)까지';}
 var ms=t-now;if(ms<0)ms=0;var s=Math.floor(ms/1000);
 $('#nyh').textContent=h;$('#cd').textContent=Math.floor(s/86400);$('#ch').textContent=p(Math.floor(s%86400/3600));
 $('#cm').textContent=p(Math.floor(s%3600/60));$('#cs').textContent=p(s%60);
 $('#nyt').textContent=now>=ny?'2027년이 시작됐어요! 기준: 한국 시간 2027년 2월 7일 0시':'기준: 한국 시간 2027년 1월 1일 0시 0분 0초';}
upd();setInterval(upd,250);
$('#nyfs').addEventListener('click',function(){var el=$('#tool');try{(el.requestFullscreen||el.webkitRequestFullscreen).call(el);}catch(e){}});
})();
</script>""")
PAGES.append(dict(slug='newyear-2027', url='/calendar/newyear-2027.html', sec=('날짜·달력', '/calendar/'), crumb3=' › 2027 새해 카운트다운', nosafe=True, warn='',
  name='2027 새해 카운트다운 (1월 1일 0시까지 남은 시간, 정미년 붉은 양띠)',
  h1='2027 새해 <b>카운트다운</b>',
  lead='2027년 1월 1일 0시까지 남은 시간을 초 단위로 보여 줘요. 2027년은 정미년(丁未年), 붉은 양띠의 해예요. 띠가 바뀌는 날과 새해 준비도 함께 정리했어요.',
  desc='2027년 새해(1월 1일 0시)까지 남은 일·시간·분·초를 실시간으로 보여 주는 카운트다운이에요. 2027 정미년 붉은 양띠의 뜻, 띠가 바뀌는 날(설날 2월 7일·입춘 2월 4일), 새해 준비를 정리했어요.',
  tool=NY_TOOL, rel=REL,
  body=[
    ('2027년은 무슨 해인가요 — 정미년 붉은 양띠', '<p>2027년은 육십갑자로 <b>정미년(丁未年)</b>이에요. 앞 글자 ‘정(丁)’은 오행에서 불(火)이라 붉은색과 이어지고, 뒤 글자 ‘미(未)’는 양을 뜻해요. 그래서 2027년을 <b>붉은 양띠의 해</b>라고 불러요.</p>'
     '<p>양은 무리 지어 순하게 지내는 모습에서 온순함과 평화를 상징해요. 60갑자에서 정미년은 44번째로, 같은 정미년은 60년 전인 1967년이었어요.</p>'),
    ('양띠는 언제부터인가요 — 1월 1일·설날·입춘', '<p>띠가 바뀌는 날은 보는 기준에 따라 달라요.</p>'
     '<table class="tbl"><thead><tr><th>기준</th><th>2027 양띠 시작</th><th>주로 쓰는 곳</th></tr></thead><tbody>'
     '<tr><td>양력 새해</td><td>1월 1일 (금)</td><td>일상 대화·연하장</td></tr>'
     '<tr><td>설날 (음력 1월 1일)</td><td>2월 7일 (일)</td><td>전통 띠 계산</td></tr>'
     '<tr><td>입춘</td><td>2월 4일 (목)</td><td>사주·명리</td></tr></tbody></table>'
     '<p>그래서 2027년 1월 1일~2월 6일에 태어난 아기는 설날 기준으로 보면 아직 <b>말띠(병오년)</b>예요. 출생연도별 띠는 <a href="/calendar/age.html">나이 계산기</a>로도 확인할 수 있어요.</p>'),
    ('새해 카운트다운 이렇게 쓰세요', '<ul><li><b>전체 화면</b> 버튼을 누르면 숫자가 크게 보여서 TV·모니터에 띄워 두기 좋아요.</li>'
     '<li>시간은 이 기기의 시계로 계산해요. 휴대폰·PC의 ‘자동 시간 설정’이 켜져 있으면 거의 정확해요.</li>'
     '<li>2027년 1월 1일 0시가 지나면 자동으로 <b>설날(2월 7일)까지 남은 시간</b>으로 바뀌어요.</li></ul>'),
    ('2027년 미리 알아 둘 날짜', '<ul><li><b>설날</b> 2월 7일(일), 연휴 2월 6~9일 4일 (2월 9일 대체공휴일)</li>'
     '<li><b>추석</b> 9월 15일(수), 연휴 9월 14~16일</li>'
     '<li><b>대체공휴일 7일</b> — 2/9, 5/3, 7/19, 8/16, 10/4, 10/11, 12/27</li>'
     '<li>노동절(5/1)·제헌절(7/17)이 공휴일로 들어가 주 5일 근무자는 119일을 쉬어요.</li></ul>'
     '<p>월별로 한눈에 보려면 <a href="/calendar/calendar-2027.html">2027년 달력</a>을 보세요.</p>'),
  ],
  faq=[('2027년은 무슨 띠인가요?', '양띠예요. 2027년은 정미년(丁未年)이고, 천간 정(丁)이 불(火)을 뜻해 붉은 양띠의 해라고 불러요.'),
       ('2027년 1월생도 양띠인가요?', '양력으로는 2027년생이지만, 설날(2월 7일) 기준으로 보면 1월 1일~2월 6일생은 말띠예요. 사주는 입춘(2월 4일)을 기준으로 봐요.'),
       ('새해까지 남은 시간은 어떻게 계산하나요?', '한국 시간 2027년 1월 1일 0시에서 지금 기기의 시각을 빼서 일·시간·분·초로 보여 줘요. 0.25초마다 새로 계산해요.'),
       ('2027년 설날은 며칠인가요?', '2월 7일 일요일이에요. 연휴는 2월 6일부터 9일까지 4일이고 2월 9일이 대체공휴일이에요.')],
  src=SRC))

# ── 2) 2027년 달력 (/calendar/calendar-2027.html) ──
CAL_TOOL = ("""<section class="card tool" id="tool"><style>#tool h2{margin:0 0 10px}
#cy{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.cm{border:1px solid #E3E6EB;border-radius:14px;padding:10px 10px 6px;break-inside:avoid}
.cm h3{margin:0 0 6px;font-size:17px;color:#2E3192}
.cm table{width:100%;border-collapse:collapse;table-layout:fixed}
.cm th{font-size:12px;color:#5B6B82;font-weight:600;padding:2px 0}
.cm td{text-align:center;font-size:14px;padding:4px 0;border-radius:8px;font-variant-numeric:tabular-nums}
.cm th:first-child,.cm td.sun,.cm td.hol{color:#D33B3B}.cm th:last-child,.cm td.sat{color:#3B5BD3}
.cm td.hol{background:#FDECEC;font-weight:700}.cm td.sub{background:#FFF4D6;color:#B4561B;font-weight:700}
.cm td.today{outline:2px solid #5B4FE0}
.cm ul{list-style:none;margin:6px 0 0;padding:0;font-size:12.5px;color:#46546A;min-height:18px}
.cm li{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#cleg{font-size:13px;color:#5B6B82;margin:10px 0 0}#cleg i{display:inline-block;width:12px;height:12px;border-radius:3px;vertical-align:-1px;margin:0 4px 0 10px}
@media print{body *{visibility:hidden}#tool,#tool *{visibility:visible}#tool{position:absolute;left:0;top:0;width:100%}#cprint,#tool .note{display:none}#cy{grid-template-columns:repeat(3,1fr);gap:8px}.cm{padding:6px}.cm td{padding:2px 0;font-size:12px}}</style>
<h2>2027년 달력 (정미년 · 공휴일 표시)</h2>
<div id="cy"></div>
<p id="cleg"><i style="background:#FDECEC"></i>공휴일<i style="background:#FFF4D6"></i>대체공휴일<i style="outline:2px solid #5B4FE0"></i>오늘</p>
<div class="btns"><button class="btn dl" id="cprint" type="button">달력 인쇄 · PDF 저장</button><a class="btn" href="/doc/calendar-print.html">원하는 달만 달력 만들기</a></div>
<p class="note">인쇄 창에서 ‘PDF로 저장’을 고르면 파일로 받을 수 있어요. 공휴일은 우주항공청 2027년 월력요항 기준이에요.</p>
</section>""", """<script>
(function(){var $=HL.$;var H=""" + HOL_JS + """;
function p(n){return (n<10?'0':'')+n;}
var now=new Date(),tk=now.getFullYear()+'-'+p(now.getMonth()+1)+'-'+p(now.getDate()),out='';
for(var m=0;m<12;m++){var first=new Date(2027,m,1).getDay(),days=new Date(2027,m+1,0).getDate(),rows='<tr>',li='';
 for(var i=0;i<first;i++)rows+='<td></td>';
 for(var d=1;d<=days;d++){var k='2027-'+p(m+1)+'-'+p(d),w=(first+d-1)%7,c=[];
  if(w===0)c.push('sun');if(w===6)c.push('sat');
  if(H[k]){c.push(H[k][1]?'sub':'hol');li+='<li>'+(m+1)+'/'+d+' '+H[k][0]+'</li>';}
  if(k===tk)c.push('today');
  rows+='<td class="'+c.join(' ')+'"'+(H[k]?' title="'+H[k][0]+'"':'')+'>'+d+'</td>';
  if(w===6&&d<days)rows+='</tr><tr>';}
 rows+='</tr>';
 out+='<div class="cm"><h3>'+(m+1)+'월</h3><table><thead><tr><th>일</th><th>월</th><th>화</th><th>수</th><th>목</th><th>금</th><th>토</th></tr></thead><tbody>'+rows+'</tbody></table><ul>'+li+'</ul></div>';}
$('#cy').innerHTML=out;
$('#cprint').addEventListener('click',function(){window.print();});
})();
</script>""")
HOL_ROWS = ''.join(
    f'<tr><td>{int(d[5:7])}월 {int(d[8:])}일 ({"월화수목금토일"[__import__("datetime").date.fromisoformat(d).weekday()]})</td><td>{"<b>" + n + "</b>" if s else n}</td></tr>'
    for d, n, s in HOL)
PAGES.append(dict(slug='calendar-2027', url='/calendar/calendar-2027.html', sec=('날짜·달력', '/calendar/'), crumb3=' › 2027년 달력', nosafe=True, warn='',
  name='2027년 달력 (공휴일·대체공휴일 7일 표시, 인쇄·PDF 무료)',
  h1='2027년 <b>달력</b>',
  lead='2027년 12달을 한 화면에 모았어요. 공휴일과 대체공휴일 7일을 색으로 표시했고, 버튼 하나로 인쇄하거나 PDF로 저장할 수 있어요.',
  desc='2027년 달력을 12개월 한 화면으로 보고 인쇄·PDF 저장까지 무료로 할 수 있어요. 설날 2월 7일·추석 9월 15일, 노동절·제헌절 포함 공휴일 24일과 대체공휴일 7일을 표시했어요.',
  tool=CAL_TOOL, rel=REL,
  body=[
    ('2027년 공휴일 한눈에 보기', '<p>2027년 달력의 빨간 날(공휴일)은 <b>대체공휴일 7일을 포함해 24일</b>이에요. 굵게 표시한 날이 대체공휴일이에요.</p>'
     '<table class="tbl"><thead><tr><th>날짜</th><th>공휴일</th></tr></thead><tbody>' + HOL_ROWS + '</tbody></table>'
     '<p>현충일(6월 6일)은 일요일이지만 대체공휴일 대상이 아니라 따로 쉬는 날이 생기지 않아요. 신정도 대체공휴일 대상이 아니에요.</p>'),
    ('2027년 달력에서 달라진 점', '<ul><li><b>노동절(5월 1일)</b>과 <b>제헌절(7월 17일)</b>이 관공서 공휴일로 들어갔어요. 두 날 모두 토요일이라 다음 월요일(5/3, 7/19)이 대체공휴일이에요.</li>'
     '<li>광복절·개천절(일요일), 한글날·성탄절(토요일)도 주말과 겹쳐 모두 다음 월요일이 대체공휴일이에요.</li>'
     '<li>주 5일 근무자 기준 쉬는 날은 <b>119일</b>이고, 3일 이상 이어지는 연휴가 <b>10번</b>이에요.</li></ul>'),
    ('연차 붙이기 좋은 날', '<ul><li><b>설 연휴</b> — 2월 10~12일 연차 3일이면 2월 6일~14일 9일 연휴</li>'
     '<li><b>추석</b> — 9월 13일(월)·17일(금) 연차 2일이면 9월 11일~19일 9일 연휴</li>'
     '<li><b>5월</b> — 5월 4일(화) 연차 1일이면 5월 1일~5일 5일 연휴, 5월 14일(금)을 쉬면 부처님오신날부터 4일 연휴</li></ul>'
     '<p>남은 날은 <a href="/calendar/dday.html">디데이 계산기</a>로 세어 보세요.</p>'),
    ('2027년은 정미년 붉은 양띠', '<p>2027년은 <b>정미년(丁未年)</b>, 붉은 양띠의 해예요. 전통 띠는 설날인 <b>2월 7일</b>부터 바뀌고, 사주에서는 입춘인 2월 4일을 기준으로 봐요. 새해까지 남은 시간은 <a href="/calendar/newyear-2027.html">2027 새해 카운트다운</a>에서 볼 수 있어요.</p>'),
  ],
  faq=[('2027년 공휴일은 며칠인가요?', '달력의 빨간 날 기준 24일이에요(대체공휴일 7일 포함). 일요일까지 더한 관공서 공휴일은 72일, 주 5일 근무자가 쉬는 날은 119일이에요.'),
       ('2027년 대체공휴일은 언제인가요?', '2월 9일(설날), 5월 3일(노동절), 7월 19일(제헌절), 8월 16일(광복절), 10월 4일(개천절), 10월 11일(한글날), 12월 27일(성탄절)로 모두 7일이에요.'),
       ('2027년 설날과 추석은 언제인가요?', '설날은 2월 7일(일), 연휴 2월 6~9일이에요. 추석은 9월 15일(수), 연휴 9월 14~16일이에요.'),
       ('달력을 인쇄하거나 PDF로 받을 수 있나요?', '‘달력 인쇄 · PDF 저장’ 버튼을 누르면 12개월이 한 장에 맞춰 인쇄돼요. 인쇄 창에서 PDF로 저장을 고르면 파일로 받을 수 있어요.')],
  src=SRC))

if __name__ == '__main__':
    for p in PAGES:
        print('wrote', G.page(p))
