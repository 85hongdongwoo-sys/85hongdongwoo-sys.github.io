#!/usr/bin/env python3
"""D-day·날짜 계산기(/calendar/dday.html) 보강 — 2027-01-02
경쟁 확인: 네이버 날짜 계산기(기간 일수·○일 후 날짜, 시작일 포함 옵션), timeanddate(영업일·기간 년월일·카운트다운),
 디데이 앱 TheDayBefore·Days Matter(위젯·반복 기념일·여러 개 목록).
우리 기존: D-day·D+, 주·일·평일·주말 수, 기념일 N일째·다가오는 기념일·.ics, 목록 저장, 링크 복사, PC 디데이판(별도 페이지).
+10%: 날짜 더하기·빼기(일·주·개월·년, 평일만 세기=영업일, 공휴일 빼기), 두 날짜 사이 기간 ‘○년 ○개월 ○일’·시간·분,
 시·분·초 실시간 카운트다운, 자주 쓰는 날(+7·+30·+100·+1년·−100) 버튼, PC 디데이판·만 나이 연결.
검색어(네이버 2027-01): 날짜계산기 462,400 / 디데이계산기 254,400 / 만나이계산기 122,300 / 디데이 59,400 / 날짜계산 53,600 /
 기념일계산기 34,630 / 100일계산기 10,050 / d-day계산기 3,690 / 디데이위젯 230."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

HTML = r'''
<div class="dx">
<div class="dx-h">날짜 계산기 <span class="note" style="font-weight:400">— ○일 후 날짜, 두 날짜 사이 기간, 남은 시간</span></div>
<style>
.dx{margin-top:16px;border-top:1px dashed #dfe3ee;padding-top:10px}
.dx-tabs{display:flex;gap:4px;border-bottom:1.5px solid #E3E6F5;margin:6px 0 10px;overflow-x:auto;scrollbar-width:none}
.dx-tabs button{flex:none;font:inherit;font-size:14px;padding:9px 12px;border:0;background:none;color:#6B7192;cursor:pointer;border-bottom:2.5px solid transparent;margin-bottom:-1.5px}
.dx-tabs button.on{color:#3C45C8;border-bottom-color:#5157D6;font-weight:500}
.dx-cal{margin-top:10px;border:1px solid #E3E6F5;border-radius:12px;padding:8px;max-width:340px}
.dx-cal h5{margin:0 0 6px;font-size:13.5px;font-weight:500;text-align:center;color:#2b2f55}
.dx-cal .g{display:grid;grid-template-columns:repeat(7,1fr);gap:2px;text-align:center;font-size:12.5px}
.dx-cal .g span{padding:5px 0;border-radius:8px;color:#333}
.dx-cal .g .w{color:#8B95A1;font-size:11.5px}.dx-cal .g .su,.dx-cal .g .ho{color:#D9534F}.dx-cal .g .sa{color:#3C6FD6}
.dx-cal .g .in{background:#EEF0FF}.dx-cal .g .st{outline:1.5px solid #A6ACF5}.dx-cal .g .en{background:#5157D6;color:#fff!important;font-weight:500}
.dx-h{font-size:15px;font-weight:500;margin:16px 0 8px;color:#2b2f55}
.dx-box{border:1px solid #E3E6F5;border-radius:14px;padding:12px;background:#fff}
.dx-row{display:flex;gap:6px;flex-wrap:wrap;align-items:flex-end}
.dx-row .f{margin:0}
.dx-row input[type=number]{width:96px}
.dx-row select{width:auto}
.dx-chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.dx-chips button{font:inherit;font-size:12.5px;padding:5px 10px;border-radius:999px;border:1px solid #DCDFF3;background:#fff;cursor:pointer;color:#333}
.dx-r{margin-top:10px;background:#F4F5FF;border-radius:12px;padding:10px 12px;font-size:14px;line-height:1.6;color:#2b2f55}
.dx-r b{font-size:20px;font-weight:500;color:#3C45C8;display:block}
.dx-ck{display:flex;gap:12px;flex-wrap:wrap;font-size:13.5px;color:#4E5968;margin-top:8px}
.dx-cd{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:10px;text-align:center}
.dx-cd div{background:#F4F5FF;border-radius:12px;padding:8px 4px}
.dx-cd b{display:block;font-size:24px;font-weight:500;color:#2F33A6;font-variant-numeric:tabular-nums}
.dx-cd small{font-size:12px;color:#6B7192}
.dx-pc{display:flex;gap:12px;align-items:center;margin-top:16px;border:1px solid #CDD2EE;background:#F5F6FE;border-radius:14px;padding:12px 14px}
.dx-pc img{width:46px;height:46px;border-radius:12px;flex:none}
.dx-pc p{margin:2px 0 0;font-size:13px;color:#4E5478;line-height:1.55}
.dx-pc a.b{flex:none;padding:8px 12px;border-radius:10px;background:#5157D6;color:#fff;font-size:13.5px;text-decoration:none}
@media(max-width:560px){.dx-pc{flex-wrap:wrap}.dx-cd b{font-size:20px}}
</style>
<div class="dx-tabs" role="tablist"><button type="button" data-t="0" class="on">○일 후 날짜</button><button type="button" data-t="1">기간 계산</button><button type="button" data-t="2">카운트다운</button></div>
<div class="dx-box dx-p" data-p="0">
 <div class="dx-row">
  <div class="f"><label for="dxA">기준일</label><input type="date" id="dxA"></div>
  <div class="f"><label for="dxS">더하기/빼기</label><select id="dxS"><option value="1">+ 후</option><option value="-1">− 전</option></select></div>
  <div class="f"><label for="dxN">숫자</label><input type="number" id="dxN" value="100" min="0" inputmode="numeric"></div>
  <div class="f"><label for="dxU">단위</label><select id="dxU"><option value="d">일</option><option value="w">주</option><option value="m">개월</option><option value="y">년</option><option value="b">평일(영업일)</option></select></div>
 </div>
 <div class="dx-chips" id="dxChips"><button type="button" data-q="1,7,d">+7일</button><button type="button" data-q="1,30,d">+30일</button><button type="button" data-q="1,100,d">+100일</button><button type="button" data-q="1,1000,d">+1000일</button><button type="button" data-q="1,3,m">+3개월</button><button type="button" data-q="1,1,y">+1년</button><button type="button" data-q="1,10,b">평일 10일 후</button><button type="button" data-q="-1,100,d">−100일</button></div>
 <div class="dx-r" id="dxR"></div><div class="dx-cal" id="dxCal"></div>
</div>
<div class="dx-box dx-p" data-p="1" hidden>
 <div class="dx-row">
  <div class="f"><label for="dxP">시작일</label><input type="date" id="dxP"></div>
  <div class="f"><label for="dxQ">끝날</label><input type="date" id="dxQ"></div>
 </div>
 <div class="dx-ck"><label><input type="checkbox" id="dxI"> 시작일도 1일로 세기(근무·여행 일수)</label><label><input type="checkbox" id="dxH"> 주말·공휴일 빼고 세기</label></div>
 <div class="dx-r" id="dxR2"></div>
</div>
<div class="dx-box dx-p" data-p="2" hidden>
 <div class="dx-row">
  <div class="f"><label for="dxT">날짜</label><input type="date" id="dxT"></div>
  <div class="f"><label for="dxTm">시각</label><input type="time" id="dxTm" value="00:00"></div>
 </div>
 <div class="dx-cd" id="dxCd"><div><b>0</b><small>일</small></div><div><b>0</b><small>시간</small></div><div><b>0</b><small>분</small></div><div><b>0</b><small>초</small></div></div>
 <p class="note" id="dxCdN" style="margin:6px 0 0"></p>
</div>
<div class="dx-pc"><img src="/assets/app/dday/icon.png" alt="" width="46" height="46" loading="lazy"><div><b>PC 바탕화면에 디데이 띄우기 — 디데이판</b><p>시험·기념일·전역일 같은 디데이 여러 개를 윈도우 바탕화면에 작게 띄워 두는 무료 프로그램이에요.</p></div><a class="b" href="/calendar/dday-widget.html">PC 앱 받기</a></div>
</div>'''

JS = r'''<script>
(function(){var $=HL.$;if(!$('#dxA'))return;var t=HL.today(),W='일월화수목금토';
function ymd(d){return HL.ymd(d)}function P(v){if(!v)return null;var a=v.split('-');return new Date(+a[0],a[1]-1,+a[2])}
function fmt(d){return d.getFullYear()+'년 '+(d.getMonth()+1)+'월 '+d.getDate()+'일 ('+W[d.getDay()]+')'}
var HC={};function hol(d){var y=d.getFullYear();if(!HC[y]){HC[y]={};(HL.holidays(y)||[]).forEach(function(h){HC[y][ymd(h.date)]=h.name})}return HC[y][ymd(d)]}
function off(d){var w=d.getDay();return w===0||w===6||!!hol(d)}
function addM(d,n){var y=d.getFullYear(),m=d.getMonth()+n,dd=d.getDate(),r=new Date(y,m,1),last=new Date(r.getFullYear(),r.getMonth()+1,0).getDate();r.setDate(Math.min(dd,last));return r}
function diff(a,b){return Math.round((b-a)/864e5)}
function dd(n){return n===0?'D-day':n>0?'D-'+n:'D+'+(-n)}
function one(){var a=P($('#dxA').value),s=+$('#dxS').value,n=Math.max(0,parseInt($('#dxN').value,10)||0),u=$('#dxU').value,r;if(!a){$('#dxR').textContent='기준일을 골라 주세요';return}
 if(u==='d')r=HL.addDays(a,s*n);else if(u==='w')r=HL.addDays(a,s*n*7);else if(u==='m')r=addM(a,s*n);else if(u==='y')r=addM(a,s*n*12);
 else{r=new Date(a);var k=0;while(k<n){r=HL.addDays(r,s);if(!off(r))k++}}
 var fromT=diff(t,r),h=hol(r),wk=r.getDay()===0||r.getDay()===6;
 $('#dxR').innerHTML='<b>'+fmt(r)+'</b>'+fmt(a).replace(/ \(.\)$/,'')+'에서 '+(u==='b'?'평일 '+n+'일(주말·공휴일 빼고)':n+(u==='d'?'일':u==='w'?'주':u==='m'?'개월':'년'))+' '+(s>0?'후':'전')+'예요. 오늘 기준 '+dd(fromT)+(fromT>0?' (앞으로 '+fromT+'일)':fromT<0?' ('+(-fromT)+'일 지남)':'')+(h?' · 이날은 '+h+'이에요':wk?' · 주말이에요':'')+(u==='m'||u==='y'?'<br><span class="note">달마다 날수가 달라 31일이 없는 달은 그달 마지막 날로 맞췄어요.</span>':'');cal(a,r)}
function cal(a,r){var y=r.getFullYear(),m=r.getMonth(),f=new Date(y,m,1).getDay(),n=new Date(y,m+1,0).getDate(),lo=a<r?a:r,hi=a<r?r:a,o='<h5>'+y+'년 '+(m+1)+'월</h5><div class="g">'+W.split('').map(function(x){return '<span class="w">'+x+'</span>'}).join('');for(var i=0;i<f;i++)o+='<span></span>';
 for(var d=1;d<=n;d++){var c=new Date(y,m,d),k=[],h=hol(c);if(c.getDay()===0)k.push('su');if(c.getDay()===6)k.push('sa');if(h)k.push('ho');if(c>lo&&c<hi)k.push('in');if(+c===+a)k.push('st');if(+c===+r)k.push('en');o+='<span class="'+k.join(' ')+'"'+(h?' title="'+h+'"':'')+'>'+d+'</span>'}$('#dxCal').innerHTML=o+'</div>'}
function two(){var a=P($('#dxP').value),b=P($('#dxQ').value);if(!a||!b){$('#dxR2').textContent='두 날짜를 골라 주세요';return}var sw=a>b;if(sw){var x=a;a=b;b=x}
 var inc=$('#dxI').checked,n=diff(a,b)+(inc?1:0),y=b.getFullYear()-a.getFullYear(),m=b.getMonth()-a.getMonth(),d=b.getDate()-a.getDate()+(inc?1:0);
 if(d<0){m--;d+=new Date(b.getFullYear(),b.getMonth(),0).getDate()}if(m<0){y--;m+=12}
 var wd=0,c=inc?new Date(a):HL.addDays(a,1);while(c<=b){if(!off(c))wd++;c=HL.addDays(c,1)}
 var ex=$('#dxH').checked;
 $('#dxR2').innerHTML='<b>'+(ex?'평일 '+wd.toLocaleString()+'일':(y?y+'년 ':'')+(m?m+'개월 ':'')+d+'일')+'</b>'+(ex?'전체 '+n.toLocaleString()+'일 중 주말·공휴일 '+(n-wd).toLocaleString()+'일을 뺐어요':'총 '+n.toLocaleString()+'일 · '+Math.floor(n/7)+'주 '+(n%7)+'일 · 약 '+(n/30.4375).toFixed(1)+'개월')+'<br>'+(n*24).toLocaleString()+'시간 · '+(n*1440).toLocaleString()+'분'+(sw?' <span class="note">(날짜 순서를 바꿔서 셌어요)</span>':'')+(inc?'':' <span class="note">· 시작일은 세지 않았어요</span>')}
var TM=null;function cd(){var v=$('#dxT').value;if(!v)return;var tm=($('#dxTm').value||'00:00').split(':'),a=v.split('-'),T=new Date(+a[0],a[1]-1,+a[2],+tm[0],+tm[1]),ms=T-new Date(),past=ms<0;ms=Math.abs(ms);
 var D=Math.floor(ms/864e5),H=Math.floor(ms%864e5/36e5),M=Math.floor(ms%36e5/6e4),S=Math.floor(ms%6e4/1e3);
 var bs=document.querySelectorAll('#dxCd b');[D,H,M,S].forEach(function(x,i){bs[i].textContent=i?String(x).padStart(2,'0'):x.toLocaleString()});
 $('#dxCdN').textContent=fmt(T)+' '+$('#dxTm').value+(past?'에서 지난 시간이에요':'까지 남은 시간이에요')}
$('#dxA').value=ymd(t);$('#dxP').value=ymd(t);var d2=$('#d2');$('#dxQ').value=(d2&&d2.value)||ymd(new Date(t.getFullYear(),11,31));$('#dxT').value=(d2&&d2.value)||ymd(new Date(t.getFullYear()+1,0,1));
['#dxA','#dxS','#dxN','#dxU'].forEach(function(s){$(s).addEventListener('input',one);$(s).addEventListener('change',one)});
['#dxP','#dxQ','#dxI','#dxH'].forEach(function(s){$(s).addEventListener('change',two);$(s).addEventListener('input',two)});
['#dxT','#dxTm'].forEach(function(s){$(s).addEventListener('change',cd);$(s).addEventListener('input',cd)});
$('#dxChips').onclick=function(e){var b=e.target.closest('[data-q]');if(!b)return;var q=b.dataset.q.split(',');$('#dxS').value=q[0];$('#dxN').value=q[1];$('#dxU').value=q[2];one()};
if(d2)d2.addEventListener('change',function(){if(d2.value){$('#dxT').value=d2.value;cd()}});
document.querySelectorAll('.dx-tabs button').forEach(function(b){b.onclick=function(){document.querySelectorAll('.dx-tabs button').forEach(function(x){x.classList.toggle('on',x===b)});document.querySelectorAll('.dx-p').forEach(function(p){p.hidden=p.dataset.p!==b.dataset.t})}});
one();two();cd();TM=setInterval(cd,1000);
})();
</script>'''


def T(*rows):
    return ('<div class="scroll"><table class="t"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in rows[0]) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows[1:]) + '</tbody></table></div>')


BODY = [
    ('날짜 계산기 — ○일 후·○개월 전 날짜', '<p>‘날짜 더하기·빼기’는 기준일에서 며칠·몇 주·몇 개월·몇 년 뒤(또는 전)가 언제인지 바로 알려 줘요. 기준일에는 오늘이 들어가 있고, +7일·+30일·+100일·+1000일·+3개월·+1년 버튼을 누르면 한 번에 계산돼요. 결과 날짜의 요일, 오늘 기준 D-day, 그날이 주말이나 공휴일인지도 같이 보여 줘요.</p>'
     '<p>개월·년 단위는 달력의 같은 날짜로 옮겨요. 1월 31일의 1개월 후처럼 그 날짜가 없는 달이면 그달의 마지막 날(2월 28일 또는 29일)로 맞춰요. 일 단위로 정확히 세야 하는 계약·보증 기간이라면 “30일 후”와 “1개월 후”가 다를 수 있으니 계약서의 표현을 꼭 확인하세요.</p>'),
    ('영업일 계산 — 평일만 세기', '<p>단위를 ‘평일(영업일)’로 고르면 토·일요일과 공휴일(대체공휴일 포함)을 빼고 날을 세요. “영업일 기준 10일 이내 환불”, “평일 5일 후 배송”, “근무일 3일 뒤 마감” 같은 날짜를 구할 때 써요. 기준일 다음 날부터 하나씩 넘기며 쉬는 날을 건너뛰기 때문에, 금요일에 ‘평일 1일 후’를 구하면 다음 주 월요일이 나와요. 회사 창립기념일이나 근로자의 날(5월 1일)처럼 회사마다 다른 휴일은 따로 빼 주세요.</p>'),
    ('두 날짜 사이 기간 — 몇 년 몇 개월 며칠', '<p>‘두 날짜 사이 기간’은 시작일과 끝날의 차이를 <b>○년 ○개월 ○일</b>로 보여 주고, 총 일수·주·개월과 시간·분까지 함께 계산해요. 재직 기간, 교제 기간, 아이가 태어난 지 얼마나 됐는지, 여행·출장 일수를 셀 때 쓰기 좋아요.</p>'
     '<p>‘시작일도 1일로 세기’를 켜면 첫날을 포함해요. 1월 1일부터 1월 3일까지는 그냥 세면 2일이지만, 여행·근무처럼 첫날도 하루로 치면 3일이에요. ‘주말·공휴일 빼고 세기’를 켜면 그 기간의 평일 수만 보여 줘서 근무일·수업일을 셀 때 편해요.</p>'),
    ('D-day 계산 방법 — D-와 D+', '<p>D-day는 목표일 당일이고, 그 전은 <b>D-숫자</b>(남은 날), 지난 뒤는 <b>D+숫자</b>(지난 날)로 써요. 오늘이 1월 2일이고 목표가 1월 12일이면 D-10이에요. 시험·마감·출국처럼 “그날까지 남은 날”은 오늘을 빼고 세고, 연애·금연·아기 탄생처럼 “시작한 지 며칠째”는 시작일을 1일로 세는 게 보통이에요. 위 D-day 계산기의 ‘기준일을 1일로 세기’가 그 차이를 맞춰 줘요.</p>'),
    ('100일 계산기·기념일 계산기', '<p>연인·부부·아기의 100일, 200일, 1주년은 보통 <b>처음 만난 날(태어난 날)을 1일</b>로 세요. 그래서 1월 1일에 만났다면 100일은 4월 10일이에요(1월 1일 + 99일). 위 ‘기념일·N일째’에 시작일을 넣으면 100일·200일·300일·1000일과 1주년·2주년이 날짜와 남은 날로 한꺼번에 나오고, 달력 파일(.ics)로 휴대폰 달력에 넣을 수 있어요.</p>'
     + T(('기념일', '만난 날이 2027년 1월 1일이면', '세는 법'), ('100일', '2027년 4월 10일', '첫날 포함 100번째 날'), ('200일', '2027년 7월 19일', '첫날 포함'),
         ('300일', '2027년 10월 27일', '첫날 포함'), ('1주년', '2028년 1월 1일', '같은 날짜'), ('1000일', '2029년 9월 26일', '첫날 포함'))),
    ('시·분·초 카운트다운', '<p>‘시·분·초 카운트다운’에 날짜와 시각을 넣으면 남은 시간이 일·시간·분·초로 실시간으로 줄어들어요. 수능·공무원 시험 시작 시각, 콘서트 예매 오픈, 비행기 출발, 새해 0시처럼 시각이 중요한 순간을 기다릴 때 써요. 위 D-day 계산기에서 목표일을 바꾸면 카운트다운 날짜도 같이 바뀌어요. 지난 시각을 넣으면 그때부터 지난 시간을 세어 줘요.</p>'),
    ('엑셀로 날짜 계산하기', '<p>엑셀·구글 시트에서도 날짜는 숫자처럼 더하고 뺄 수 있어요. <b>=B2-A2</b>는 두 날짜 사이 일수, <b>=A2+100</b>은 100일 후 날짜예요. 개월은 <b>=EDATE(A2,3)</b>(3개월 후), 기간을 년·개월로 나누려면 <b>=DATEDIF(A2,B2,"Y")</b>(년), <b>"YM"</b>(남은 개월), <b>"MD"</b>(남은 일)을 써요. 영업일은 <b>=WORKDAY(A2,10,공휴일범위)</b>로 10영업일 후, <b>=NETWORKDAYS(A2,B2,공휴일범위)</b>로 두 날짜 사이 평일 수를 구해요. 엑셀은 공휴일을 모르기 때문에 공휴일 목록을 따로 넣어야 정확해요.</p>'),
    ('만 나이·날짜 관련 계산은 따로', '<p>태어난 날로 지금 나이를 구하는 <b>만 나이</b>는 만 나이 계산 페이지에서, 입사일로 근속 기간과 퇴직금 기준일을 보는 것은 근속 기간 계산에서, 군 입대일로 전역일을 보는 것은 전역일 계산에서 더 자세히 볼 수 있어요. 이 페이지는 날짜 사이의 날수와 D-day, 날짜 더하기·빼기에 집중해요.</p>'),
    ('PC 바탕화면 디데이 위젯 — 디데이판', '<p>시험 날짜나 기념일을 매일 보고 싶다면 PC 프로그램 ‘디데이판’을 받아 보세요. 윈도우 바탕화면에 디데이 여러 개를 작은 판으로 띄워 두고, 날이 바뀌면 숫자가 저절로 바뀌어요. 무료이고 광고가 없어요. 휴대폰에서는 이 페이지를 홈 화면에 추가하면 앱처럼 바로 열 수 있어요.</p>'),
    ('2027년 주요 날짜 D-day', '<p>2027년에 많이 세는 날이에요. 설날 연휴는 2월 6일~8일이고 9일이 대체공휴일이에요. 어린이날 5월 5일, 현충일 6월 6일, 광복절 8월 15일, 추석 연휴 9월 14일~16일, 개천절 10월 3일, 한글날 10월 9일, 크리스마스 12월 25일이에요. 위 D-day 계산기의 설날·추석·크리스마스·새해 버튼으로 바로 남은 날을 볼 수 있어요.</p>'),
]

FAQ = [
    ('○일 후 날짜는 어떻게 계산해요?', '‘날짜 더하기·빼기’에 기준일과 숫자를 넣으면 바로 나와요. 100일 후는 +100일 버튼을 눌러도 돼요.'),
    ('영업일(평일)로 며칠 후를 알 수 있어요?', '단위를 ‘평일(영업일)’로 고르면 주말과 공휴일을 빼고 세요.'),
    ('두 날짜 사이가 몇 년 몇 개월인지 알고 싶어요.', '‘두 날짜 사이 기간’에 두 날짜를 넣으면 ○년 ○개월 ○일과 총 일수가 나와요.'),
    ('시작일을 포함해서 세야 하나요?', '시험·마감은 빼고, 근무·여행·기념일은 포함해서 세는 경우가 많아요. 체크 칸으로 고를 수 있어요.'),
    ('100일은 어떻게 세요?', '만난 날을 1일로 세서 99일을 더한 날이 100일이에요. 1월 1일에 만났다면 4월 10일이에요.'),
    ('1개월 후와 30일 후는 같아요?', '아니요. 1개월 후는 달력의 같은 날짜, 30일 후는 날수로 30일이라 달에 따라 하루이틀 달라요.'),
    ('남은 시간을 초 단위로 볼 수 있어요?', '‘시·분·초 카운트다운’에 날짜와 시각을 넣으면 실시간으로 줄어들어요.'),
    ('바탕화면에 디데이를 띄울 수 있어요?', '무료 PC 프로그램 디데이판을 받으면 윈도우 바탕화면에 디데이 여러 개를 띄울 수 있어요.'),
]

if __name__ == '__main__':
    boost('calendar/dday.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2='날짜 계산기·D-day 더 알아보기')
