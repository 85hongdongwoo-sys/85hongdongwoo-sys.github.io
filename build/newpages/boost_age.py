#!/usr/bin/env python3
"""나이 계산기(/calendar/age.html) 보강 — 2027-01-03
경쟁 확인(브라우저로 직접 열어 봄): 육아크루 만 나이 계산기(생년월일·기준일 → 만 나이 크게, 연 나이·세는 나이·다음 생일 D-day·띠 칸, 출생연도별 만나이표),
 mecanik 나이 계산기(년·개월·일, 주·일·시간 환산), braindetox 2027 띠·나이표(연도 누르면 위에 결과).
기존: 만·연·세는 나이, 띠, 살아온 날, 나이 바뀌는 날(성년·정년·경로), 음력·윤달, 링크 복사.
+10%: 2027년 출생연도별 나이표(1930~2027, 생일 전·후 만 나이·세는 나이·간지·띠, 찾기, 누르면 위에 채움),
 살아온 시간 자세히(○년 ○개월 ○일·총 개월·주·시간, 아기는 생후 ○개월 ○일·100일·돌), 환갑·칠순·팔순·구순 날짜,
 가족 나이 한눈에(여러 명 저장, 다음 생일 순).
검색어(네이버 2027-01): 나이계산기 274,100 / 만나이계산 218,600 / 만나이계산기 122,300 / 만나이 70,500 / 나이계산 51,400 / 연나이 4,000 / 띠나이 1,720 / 나이표 230."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

HTML = r'''
<div class="ag">
<style>
.ag{margin-top:18px}
.ag-h{font-size:15px;font-weight:500;margin:18px 0 8px;color:#2b2f55}
.ag-box{border:1px solid #E3E6F5;border-radius:14px;padding:12px;background:#fff}
.ag-live{display:grid;grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:8px}
.ag-live div{background:#F4F5FF;border-radius:12px;padding:10px 12px}
.ag-live small{display:block;font-size:12px;color:#6B7192}.ag-live b{font-size:15.5px;font-weight:500;color:#2F33A6}
.ag-ev{list-style:none;margin:10px 0 0;padding:0;font-size:14px}
.ag-ev li{display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px 8px;padding:7px 0;border-top:1px dashed #E8EAF6}.ag-ev li span:first-child{font-weight:500;color:#2b2f55}
.ag-ev li span:last-child{color:#4E5968;font-size:13.5px}
.ag-ev li.past{opacity:.55}
.ag-fam .row{display:flex;gap:6px;flex-wrap:wrap;align-items:flex-end}
.ag-fam input{min-height:38px;border:1px solid #DCDFF3;border-radius:10px;padding:4px 10px;font:inherit;font-size:14.5px}
.ag-fam input[type=text]{width:110px}
.ag-fam table td,.ag-fam table th{white-space:nowrap}
.ag-fam .x{border:0;background:none;color:#9AA0BC;cursor:pointer;font-size:15px}
.ag-tb .top{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:8px}
.ag-tb input{min-height:36px;border:1px solid #DCDFF3;border-radius:10px;padding:4px 10px;font:inherit;font-size:14.5px;width:230px!important;max-width:100%}
.ag-tb .scroll{max-height:420px;overflow:auto}
.ag-tb tr{cursor:pointer}.ag-tb tr.me td{background:#EEF0FF;font-weight:500}
.ag-tb td,.ag-tb th{white-space:nowrap;text-align:center}
</style>
<div class="ag-h">살아온 시간 자세히</div>
<div class="ag-box"><div class="ag-live" id="agLive"></div><p class="note" id="agBaby" style="margin:8px 0 0"></p></div>
<div class="ag-h">환갑·칠순·팔순은 언제?</div>
<div class="ag-box"><ul class="ag-ev" id="agEv"></ul><p class="note" style="margin:6px 0 0">잔치 나이는 집안마다 달라요. 환갑은 만 60세 생일(태어난 해 간지가 돌아오는 해), 칠순·팔순·구순은 세는 나이 70·80·90세(만 69·79·89세) 생일로 많이 해요.</p></div>
<div class="ag-h">가족 나이 한눈에</div>
<div class="ag-box ag-fam">
 <div class="row"><div class="f" style="margin:0"><label for="agFn">이름</label><input type="text" id="agFn" maxlength="8" placeholder="예) 엄마"></div><div class="f" style="margin:0"><label for="agFb">생년월일(양력)</label><input type="date" id="agFb" min="1900-01-01"></div><button type="button" class="btn" id="agFadd">추가</button><button type="button" class="btn ghost" id="agFme">위 생년월일로 추가</button></div>
 <div class="scroll" style="margin-top:10px"><table class="t"><thead><tr><th>이름</th><th>만 나이</th><th>세는 나이</th><th>띠</th><th>다음 생일</th><th></th></tr></thead><tbody id="agFam"></tbody></table></div>
 <p class="note" id="agFn0" style="margin:6px 0 0">가족·친구를 넣어 두면 이 기기에 저장되고, 다음 생일이 가까운 순서로 보여요.</p>
</div>
<div class="ag-h">2027년 출생연도별 나이표</div>
<div class="ag-box ag-tb">
 <div class="top"><input id="agQ" inputmode="numeric" placeholder="출생연도 찾기 (예: 1985)"><span class="note">줄을 누르면 위 계산기에 그 해 생일이 들어가요</span></div>
 <div class="scroll"><table class="t"><thead><tr><th>출생연도</th><th>띠·간지</th><th>생일 전 만 나이</th><th>생일 후 만 나이</th><th>세는 나이</th></tr></thead><tbody id="agTab"></tbody></table></div>
</div>
</div>'''

JS = r'''<script>
(function(){var $=HL.$;if(!$('#agLive'))return;var ZZ=['쥐','소','호랑이','토끼','용','뱀','말','양','원숭이','닭','개','돼지'],G='갑을병정무기경신임계',J='자축인묘진사오미신유술해';
function bday(b,y){var d=new Date(y,b.getMonth(),b.getDate());if(d.getMonth()!==b.getMonth())d=new Date(y,2,1);return d}
function solar(){var v=HL.parseYmd($('#b').value);if(!v)return null;var c=$('#cal').value;return c==='s'?v:HL.lunar.toSolar(v.getFullYear(),v.getMonth()+1,v.getDate(),c==='ll')}
function man(b,r){var a=r.getFullYear()-b.getFullYear();if(r<bday(b,r.getFullYear()))a--;return a}
function ymdDiff(b,r){var y=r.getFullYear()-b.getFullYear(),m=r.getMonth()-b.getMonth(),d=r.getDate()-b.getDate();if(d<0){m--;d+=new Date(r.getFullYear(),r.getMonth(),0).getDate()}if(m<0){y--;m+=12}return [y,m,d]}
function tti(b){var ly=(HL.lunar.toLunar(b)||{y:b.getFullYear()}).y;return ZZ[((ly-4)%12+12)%12]}
function live(){var b=solar(),r=HL.parseYmd($('#ref').value);if(!b||!r||r<b){$('#agLive').innerHTML='';$('#agEv').innerHTML='';$('#agBaby').textContent='';return}
 var d=ymdDiff(b,r),days=HL.diffDays(b,r),mo=d[0]*12+d[1];
 $('#agLive').innerHTML=[['살아온 기간',d[0]+'년 '+d[1]+'개월 '+d[2]+'일'],['개월 수',HL.fmt(mo)+'개월'],['주',HL.fmt(Math.floor(days/7))+'주 '+(days%7)+'일'],['시간','약 '+HL.fmt(days*24)+'시간'],['분','약 '+HL.fmt(days*1440)+'분'],['다음 1만 일',(function(){var k=Math.ceil((days+1)/10000)*10000;return HL.krDate(HL.addDays(b,k-1),true)+' ('+HL.fmt(k)+'일째)'})()]].map(function(x){return '<div><small>'+x[0]+'</small><b>'+x[1]+'</b></div>'}).join('');
 if(d[0]<3){var d100=HL.addDays(b,99),dol=bday(b,b.getFullYear()+1);$('#agBaby').textContent='아기라면: 생후 '+mo+'개월 '+d[2]+'일(태어난 날 0일 기준 '+days+'일) · 100일 '+HL.krDate(d100,true)+(d100>r?' (D-'+HL.diffDays(r,d100)+')':'')+' · 첫돌 '+HL.krDate(dol,true)+(dol>r?' (D-'+HL.diffDays(r,dol)+')':'')}else $('#agBaby').textContent='';
 var ev=[['환갑 (만 60세)',60],['진갑 (만 61세)',61],['칠순 (세는 70세)',69],['희수 (세는 77세)',76],['팔순 (세는 80세)',79],['미수 (세는 88세)',87],['구순 (세는 90세)',89],['백수 (세는 99세)',98]];
 $('#agEv').innerHTML=ev.map(function(e){var dd=bday(b,b.getFullYear()+e[1]),p=dd<r,w=HL.WD[dd.getDay()];return '<li class="'+(p?'past':'')+'"><span>'+e[0]+'</span><span>'+HL.krDate(dd,true)+(p?' · 지났어요':' · <span style="white-space:nowrap">D-'+HL.fmt(HL.diffDays(r,dd))+'</span>')+'</span></li>'}).join('')}
var F=HL.store.get('ag:fam',[]);
function fam(){var r=HL.today();var rows=F.map(function(p,i){var b=HL.parseYmd(p.b);var nb=bday(b,r.getFullYear());if(nb<r&&HL.diffDays(nb,r)!==0)nb=bday(b,r.getFullYear()+1);return {i:i,n:p.n,b:b,nb:nb,dd:HL.diffDays(r,nb)}}).sort(function(a,b){return a.dd-b.dd});
 $('#agFam').innerHTML=rows.map(function(x){return '<tr><td>'+HL.esc(x.n||'-')+'</td><td>'+man(x.b,r)+'세</td><td>'+(r.getFullYear()-x.b.getFullYear()+1)+'세</td><td>'+tti(x.b)+'띠</td><td>'+HL.krDate(x.nb,true).replace(/^\d+년 /,'')+(x.dd===0?' 🎂 오늘':' (D-'+x.dd+')')+'</td><td><button type="button" class="x" data-x="'+x.i+'" aria-label="지우기">×</button></td></tr>'}).join('')||'<tr><td colspan="6" class="note">아직 없어요</td></tr>'}
function addF(n,b){if(!HL.parseYmd(b)){HL.toast('생년월일을 넣어 주세요');return}F.push({n:n||'가족'+(F.length+1),b:b});F=F.slice(-20);HL.store.set('ag:fam',F);fam()}
$('#agFadd').onclick=function(){addF($('#agFn').value.trim(),$('#agFb').value);$('#agFn').value=''};
$('#agFme').onclick=function(){var b=solar();if(!b)return;addF($('#agFn').value.trim()||'나',HL.ymd(b))};
$('#agFam').onclick=function(e){var x=e.target.closest('[data-x]');if(!x)return;F.splice(+x.dataset.x,1);HL.store.set('ag:fam',F);fam()};
function tab(){var Y=2027,me=(solar()||{getFullYear:function(){return 0}}).getFullYear(),h='';for(var y=Y;y>=1930;y--){var i=((y-4)%12+12)%12;h+='<tr data-y="'+y+'" class="'+(y===me?'me':'')+'"><td>'+y+'년생</td><td>'+G[((y-4)%10+10)%10]+J[i]+' '+ZZ[i]+'띠</td><td>'+Math.max(0,Y-y-1)+'세</td><td>'+(Y-y)+'세</td><td>'+(Y-y+1)+'세</td></tr>'}$('#agTab').innerHTML=h}
$('#agTab').onclick=function(e){var tr=e.target.closest('[data-y]');if(!tr)return;var cur=solar(),m=cur?cur.getMonth()+1:1,d=cur?cur.getDate():1;$('#cal').value='s';$('#b').value=tr.dataset.y+'-'+String(m).padStart(2,'0')+'-'+String(d).padStart(2,'0');['input','change'].forEach(function(t){$('#b').dispatchEvent(new Event(t,{bubbles:true}))});$('#tool').scrollIntoView({behavior:'smooth'})};
$('#agQ').addEventListener('input',function(){var y=this.value.replace(/\D/g,'');if(y.length===4){var tr=$('#agTab tr[data-y="'+y+'"]');if(tr){tr.scrollIntoView({block:'center'});tr.classList.add('me')}}});
['#b','#cal','#ref','#bq'].forEach(function(s){var e=$(s);if(e){e.addEventListener('input',function(){setTimeout(function(){live();tab()},30)});e.addEventListener('change',function(){setTimeout(function(){live();tab()},30)})}});
live();tab();fam();
})();
</script>'''


def T(*rows):
    return ('<div class="scroll"><table class="t"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in rows[0]) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows[1:]) + '</tbody></table></div>')


ZZ = ['쥐', '소', '호랑이', '토끼', '용', '뱀', '말', '양', '원숭이', '닭', '개', '돼지']
GG, JJ = '갑을병정무기경신임계', '자축인묘진사오미신유술해'
def row(y): i = (y - 4) % 12; return (f'{y}년생', f'{GG[(y-4)%10]}{JJ[i]}년 {ZZ[i]}띠', f'{max(0,2026-y)}세', f'{2027-y}세', f'{2028-y}세')
TAB = T(('출생연도', '띠·간지', '생일 전 만 나이', '생일 후 만 나이', '세는 나이'), *[row(y) for y in range(2027, 1939, -1)])

BODY = [
    ('나이 계산기 — 만 나이 계산 한 번에', '<p>생년월일만 넣으면 오늘 기준 <b>만 나이</b>와 연 나이, 세는 나이, 띠, 살아온 날, 다음 생일까지 남은 날이 한 화면에 나와요. 음력 생일이나 윤달 생일도 고를 수 있고, 기준일을 바꾸면 과거나 미래의 어느 날에 몇 살인지도 바로 계산돼요. 2023년 6월 28일부터 법령·계약·공문서의 나이는 특별한 규정이 없으면 만 나이로 통일됐어요.</p>'
     '<p>아래에는 살아온 기간을 년·개월·일과 개월 수·주·시간으로 풀어 보여 주고, 환갑·칠순·팔순 날짜, 가족 나이 한눈에 보기, 2027년 출생연도별 나이표가 이어져요. 나이표의 줄을 누르면 그 해 생일이 위 계산기에 들어가서 정확한 나이를 바로 볼 수 있어요.</p>'),
    ('2027년 출생연도별 만 나이표', '<p>2027년에 생일이 지나기 전과 지난 뒤의 만 나이, 세는 나이(옛 한국식), 태어난 해의 간지와 띠를 정리했어요. 띠는 설날 전에 태어났으면 앞 해의 띠가 될 수 있어요.</p>' + TAB),
    ('만 나이·연 나이·세는 나이 차이', '<ul><li><b>만 나이</b>: 태어난 날을 0살로 시작해 생일마다 한 살씩 더해요. 법·계약·병원·보험 같은 공식 나이예요.</li><li><b>연 나이</b>: 올해 연도 − 태어난 연도. 생일과 상관없이 1월 1일에 모두 한 살 먹어요. 청소년보호법(술·담배), 병역법, 초등학교 입학처럼 일부 법은 연 나이를 써요.</li><li><b>세는 나이</b>: 태어나자마자 1살, 새해마다 한 살 더하는 옛 방식이에요. 생활에서는 아직 쓰지만 공식 나이는 아니에요.</li></ul>'
     '<p>그래서 한 사람의 나이가 최대 두 살까지 다르게 나와요. 1990년 12월 25일생은 2027년 1월 3일에 만 36세, 연 나이 37세, 세는 나이 38세예요.</p>'),
    ('아기 개월 수·100일·돌 계산', '<p>아기는 나이보다 개월 수로 말하는 경우가 많아요. ‘살아온 시간 자세히’에 생후 ○개월 ○일이 나오고, 태어난 지 3년이 안 됐으면 100일과 첫돌 날짜, 남은 날도 함께 보여 줘요. 100일은 태어난 날을 1일로 세어 99일을 더한 날이에요. 영유아 건강검진·예방접종은 개월 수 기준이라 이 숫자를 보면 편해요.</p>'),
    ('환갑·칠순·팔순 나이와 날짜', '<p>환갑(還甲)은 태어난 해의 간지가 60년 만에 다시 돌아오는 해로, 만 60세 생일(세는 나이 61세)이에요. 칠순은 세는 나이 70세, 팔순은 80세, 구순은 90세 생일로 많이 해요. 77세 희수, 88세 미수, 99세 백수처럼 글자 모양에서 온 잔치 이름도 있어요. 집안에 따라 만 나이로 하거나 음력 생일로 하기도 하니 가족과 먼저 정하세요. 위 표에 생년월일 기준 날짜와 요일, 남은 날이 나와요.</p>'),
    ('가족 나이 한눈에 보기', '<p>이름과 생년월일을 넣어 두면 가족·친구의 만 나이, 세는 나이, 띠, 다음 생일을 한 표로 보여 주고, 생일이 가까운 순서로 줄을 세워요. 오늘이 생일인 사람은 🎂 표시가 붙어요. 목록은 이 기기에만 저장되고 다른 곳으로 보내지 않아요. 부모님 생신, 조카 나이처럼 자주 헷갈리는 나이를 한곳에 모아 두기 좋아요.</p>'),
    ('나이 기준이 중요한 때', T(('나이', '무엇이 바뀌나'), ('만 19세', '민법상 성년(혼자 계약), 선거권은 만 18세부터'), ('연 19세', '술·담배 구입, 청소년 관람불가 영화'), ('만 34세까지', '대부분의 청년 지원(청년도약계좌 등) 나이 기준'), ('만 60세', '정년 기준, 환갑'), ('만 65세', '기초연금, 지하철 무료, 노인 장기요양'), ('만 70세 이상', '운전면허 적성검사 3년마다')) +
     '<p>지원 사업마다 “신청일 기준 만 ○세”, “해당 연도 1월 1일 기준”처럼 기준일이 달라요. 위 계산기에서 기준일을 그 날로 바꾸면 그날의 만 나이를 정확히 볼 수 있어요.</p>'),
]

FAQ = [
    ('만 나이는 어떻게 계산해요?', '기준일 연도 − 태어난 연도를 한 뒤, 올해 생일이 아직 안 지났으면 1을 더 빼요. 생년월일만 넣으면 바로 나와요.'),
    ('2027년에 1985년생은 몇 살이에요?', '생일 전에는 만 41세, 생일부터 만 42세예요. 세는 나이로는 43세예요.'),
    ('연 나이는 언제 써요?', '청소년보호법(술·담배), 병역법, 초등학교 입학처럼 일부 법에서 써요. 올해 연도 − 출생 연도예요.'),
    ('음력 생일로도 계산돼요?', '네. ‘음력’이나 ‘음력(윤달)’을 고르면 양력으로 바꿔 만 나이를 계산해요.'),
    ('2월 29일생은 나이가 언제 바뀌어요?', '평년에는 3월 1일이 되는 순간 한 살 더해요(민법 제160조).'),
    ('환갑은 만 몇 살이에요?', '만 60세 생일이에요. 세는 나이로는 61세예요.'),
    ('아기 개월 수도 알 수 있어요?', '‘살아온 시간 자세히’에 생후 ○개월 ○일과 100일·첫돌 날짜가 나와요.'),
    ('가족 나이를 저장할 수 있어요?', '‘가족 나이 한눈에’에 이름과 생년월일을 넣으면 이 기기에 저장돼요.'),
    ('나이표는 어디 있어요?', '페이지 아래 ‘2027년 출생연도별 나이표’에 1930~2027년생의 만 나이·세는 나이·띠가 있어요.'),
]

if __name__ == '__main__':
    boost('calendar/age.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2='나이 계산 더 알아보기')
