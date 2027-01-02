#!/usr/bin/env python3
"""음력 ↔ 양력 변환(/calendar/lunar.html) 보강 — 2027-01-02
경쟁 확인: 네이버 양력음력 변환(날짜 하나 변환), 한국천문연구원 음양력 변환(간지·율리우스적일), 만세력 앱(일진·절기·사주, 광고 많음).
우리 기존: 음력→양력·양력→음력, 윤달, 연 간지·띠·일진, 10~30년 음력 생일 양력 표, .ics·CSV.
+10%: 오늘 음력 날짜 바로 보기, 가족 음력 생일·기일 여러 명 한 번에(다음 양력 날짜·D-day·요일 순서대로, 제사는 전날 옵션, 만 나이),
 전체 가족 일정 한 번에 휴대폰 달력(.ics), 저장.
검색어(네이버, 2027-01): 음력달력 552,400 / 양력음력변환 41,640 / 음력생일 22,930 / 음력변환 12,460 / 음력양력변환 3,600."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

HTML = r'''
<div class="lx">
<style>
.lx{margin-top:16px;border-top:1px dashed #dfe3ee;padding-top:10px}
.lx-today{background:#f4f5ff;border-radius:12px;padding:10px 14px;font-size:15px;color:#2b2f55;margin-bottom:6px}
.lx-today b{font-weight:600}
.lx-h{font-size:15px;font-weight:600;margin:16px 0 8px;color:#2b2f55}
.lx-add{display:grid;grid-template-columns:1.4fr .9fr .8fr .8fr .9fr auto;gap:6px;align-items:end}
.lx-add .f{margin:0}
.lx-t{width:100%;border-collapse:collapse;font-size:14px}
.lx-t th,.lx-t td{border-bottom:1px solid #eef0f6;padding:6px;text-align:left}
.lx-t td.d{white-space:nowrap}
.lx-t tr.soon td{background:#fff8ec}
.lx-t button{border:0;background:none;color:#99a;cursor:pointer}
@media(max-width:620px){.lx-add{grid-template-columns:1fr 1fr}}
</style>
<div class="lx-h">가족 음력 생일·기일 한 번에 <span class="note" style="font-weight:400">— 올해·내년 양력 날짜를 가까운 순서로</span></div>
<div class="lx-add">
 <div class="f"><label for="lxN">이름</label><input id="lxN" placeholder="예: 아버지"></div>
 <div class="f"><label for="lxK">종류</label><select id="lxK"><option value="b">음력 생일</option><option value="j">기일(제사)</option><option value="e">기타 음력 날</option></select></div>
 <div class="f"><label for="lxM">음력 월</label><select id="lxM"></select></div>
 <div class="f"><label for="lxD">음력 일</label><select id="lxD"></select></div>
 <div class="f"><label for="lxY">태어난 해 (선택)</label><input id="lxY" inputmode="numeric" placeholder="예: 1958" maxlength="4"></div>
 <button class="btn" type="button" id="lxAdd">넣기</button>
</div>
<label class="chk" style="margin-top:6px"><input type="checkbox" id="lxEve">기일은 전날 저녁 제사로 표시 (전날 날짜도 함께)</label>
<div class="scroll" style="margin-top:8px"><table class="lx-t" id="lxT"></table></div>
<div class="btns"><button class="btn ghost" type="button" id="lxIcs">가족 일정 모두 휴대폰 달력에 (10년)</button><button class="btn ghost" type="button" id="lxCp">목록 복사</button></div>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$;if(!HL.lunar||!$('#tbl'))return;var G='갑을병정무기경신임계',J='자축인묘진사오미신유술해',Z=['쥐','소','호랑이','토끼','용','뱀','말','양','원숭이','닭','개','돼지'];
/* 오늘 음력 */
var td=HL.today(),TL=HL.lunar.toLunar(td);var box=document.createElement('div');box.className='lx-today';
if(TL){var jdn=Math.floor(Date.UTC(td.getFullYear(),td.getMonth(),td.getDate())/864e5)+2440588,k=((jdn+49)%60+60)%60;box.innerHTML='오늘 '+(td.getMonth()+1)+'월 '+td.getDate()+'일('+HL.WD[td.getDay()]+')은 <b>음력 '+(TL.leap?'윤':'')+TL.m+'월 '+TL.d+'일</b> · '+G[((TL.y-4)%10+10)%10]+J[((TL.y-4)%12+12)%12]+'년('+Z[((TL.y-4)%12+12)%12]+'띠) · '+G[k%10]+J[k%12]+'일'}
var tool=$('#tool');tool.insertBefore(box,tool.firstChild);
/* 가족 목록 */
for(var m=1;m<=12;m++)$('#lxM').appendChild(HL.el('option',{value:m,text:m+'월'}));for(var d=1;d<=30;d++)$('#lxD').appendChild(HL.el('option',{value:d,text:d+'일'}));
var L=HL.store.get('lunar:fam',[]),EVE=HL.store.get('lunar:eve',false);$('#lxEve').checked=!!EVE;
var KN={b:'생일',j:'기일',e:'음력 날'};
function next(p,fromY){for(var y=fromY;y<=Math.min(2049,fromY+2);y++){var len=HL.lunar.monthLen(y,p.m,false);if(!len)continue;var s=HL.lunar.toSolar(y,p.m,Math.min(p.d,len),false);if(s&&HL.diffDays(HL.today(),s)>=0)return{s:s,y:y,cut:p.d>len}}return null}
function draw(){var ty=HL.today().getFullYear()-1;var R=L.map(function(p,i){var n=next(p,ty);return{p:p,i:i,n:n}}).filter(function(r){return r.n}).sort(function(a,b){return a.n.s-b.n.s});
 if(!L.length){$('#lxT').innerHTML='<tr><td class="note">부모님·조부모님의 음력 생일, 제사(기일)를 넣어 두면 해마다 바뀌는 양력 날짜를 가까운 순서로 보여 줘요. 이 기기에만 저장돼요.</td></tr>';return}
 $('#lxT').innerHTML='<thead><tr><th>이름</th><th>음력</th><th>다음 양력 날짜</th><th>남은 날</th><th></th></tr></thead><tbody>'+R.map(function(r){var p=r.p,s=r.n.s,dd=HL.diffDays(HL.today(),s),eve=p.k==='j'&&$('#lxEve').checked,e2=eve?HL.addDays(s,-1):null,age=p.y&&p.k==='b'?' · 만 '+(r.n.y-(+p.y))+'세 (세는 나이 '+(r.n.y-(+p.y)+1)+'세)':'';
  return'<tr'+(dd<=30?' class="soon"':'')+'><td>'+HL.esc(p.n)+'<br><small class="note">'+KN[p.k]+age+'</small></td><td class="d">'+p.m+'월 '+p.d+'일'+(r.n.cut?'<br><small class="note">(그해 29일로)</small>':'')+'</td><td class="d">'+s.getFullYear()+'. '+(s.getMonth()+1)+'. '+s.getDate()+'. ('+HL.WD[s.getDay()]+')'+(eve?'<br><small class="note">제사: 전날 '+(e2.getMonth()+1)+'/'+e2.getDate()+' ('+HL.WD[e2.getDay()]+') 저녁</small>':'')+'</td><td class="d">'+(dd===0?'<b>오늘</b>':'D-'+dd)+'</td><td><button type="button" data-x="'+r.i+'" aria-label="'+HL.esc(p.n)+' 지우기">✕</button></td></tr>'}).join('')+'</tbody>'}
$('#lxAdd').onclick=function(){var n=$('#lxN').value.trim()||KN[$('#lxK').value],y=$('#lxY').value.replace(/\D/g,'');L.push({n:n.slice(0,20),k:$('#lxK').value,m:+$('#lxM').value,d:+$('#lxD').value,y:y&&+y>1899&&+y<=HL.today().getFullYear()?y:''});HL.store.set('lunar:fam',L);$('#lxN').value='';$('#lxY').value='';draw();HL.toast(n+' 넣었어요')};
$('#lxT').onclick=function(e){var b=e.target.closest('[data-x]');if(!b)return;L.splice(+b.dataset.x,1);HL.store.set('lunar:fam',L);draw()};
$('#lxEve').onchange=function(){HL.store.set('lunar:eve',this.checked);draw()};
/* 위 변환 결과를 가족 목록 칸으로 */
function sync(){var lm=$('#lm'),ld=$('#ld');if(lm&&ld){$('#lxM').value=lm.value;$('#lxD').value=ld.value}}['#lm','#ld'].forEach(function(s){var e=$(s);if(e)e.addEventListener('change',sync)});sync();
function f8(x){return x.getFullYear()+HL.pad(x.getMonth()+1)+HL.pad(x.getDate())}
$('#lxIcs').onclick=function(){if(!L.length){HL.toast('먼저 가족 날짜를 넣어 주세요');return}var ty=HL.today().getFullYear(),ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//honglife.co.kr//lunar-family//KO','CALSCALE:GREGORIAN'],n=0;
 L.forEach(function(p,i){for(var y=ty;y<ty+10&&y<=2049;y++){var len=HL.lunar.monthLen(y,p.m,false);if(!len)continue;var s=HL.lunar.toSolar(y,p.m,Math.min(p.d,len),false);if(!s)continue;var eve=p.k==='j'&&$('#lxEve').checked,d0=eve?HL.addDays(s,-1):s;
  ics.push('BEGIN:VEVENT','UID:lf-'+i+'-'+y+'@honglife.co.kr','DTSTAMP:'+new Date().toISOString().replace(/[-:]/g,'').slice(0,15)+'Z','DTSTART;VALUE=DATE:'+f8(d0),'DTEND;VALUE=DATE:'+f8(HL.addDays(d0,1)),'SUMMARY:'+p.n+' '+(eve?'제사(기일 전날)':KN[p.k])+' (음력 '+p.m+'/'+p.d+')','BEGIN:VALARM','TRIGGER:-P3D','ACTION:DISPLAY','DESCRIPTION:3일 뒤 '+p.n+' '+KN[p.k],'END:VALARM','END:VEVENT');n++}});
 ics.push('END:VCALENDAR');HL.download(new Blob([ics.join('\r\n')],{type:'text/calendar'}),'가족_음력일정.ics');HL.toast(n+'개 일정을 만들었어요 (3일 전 알림)')};
$('#lxCp').onclick=function(){var t=$('#lxT').innerText.trim();if(t)HL.copy('[가족 음력 일정]\n'+t,'목록을 복사했어요')};
draw();
})();
</script>'''

BODY = [
('양력 음력 변환, 이렇게 쓰면 빨라요',
 '<p>‘음력 → 양력’ 탭에서 음력 연·월·일을 고르면 그날이 양력으로 며칠인지, 무슨 요일인지, 오늘부터 며칠 남았는지 바로 나와요. 반대로 ‘양력 → 음력’ 탭에서 양력 날짜를 고르면 음력 날짜와 그해 간지·띠, 그날의 일진까지 보여 줘요. 맨 위에는 오늘이 음력으로 며칠인지 늘 표시돼요.</p>'
 '<p>음력 생일처럼 해마다 돌아오는 날은 아래 표에서 앞으로 10년·20년·30년 동안의 양력 날짜를 한 번에 볼 수 있어요. ‘달력 파일(.ics)로 받기’를 누르면 갤럭시·아이폰·구글 캘린더에 해마다 일정이 자동으로 들어가요.</p>'),
('가족 음력 생일·제사 날짜 한 번에 관리',
 '<p>부모님, 조부모님 생신을 음력으로 챙기는 집이 많지만, 해마다 양력 날짜가 바뀌어 달력을 다시 찾아봐야 해요. ‘가족 음력 생일·기일 한 번에’에 이름과 음력 날짜를 넣어 두면, 가까운 날부터 다음 양력 날짜와 남은 날(D-day)을 순서대로 보여 줘요. 30일 안에 다가온 날은 색으로 표시돼요. 태어난 해를 넣으면 그 생일에 만 몇 세가 되는지도 나와요.</p>'
 '<p>제사(기일)는 돌아가신 날 전날 저녁에 지내는 집과 당일에 지내는 집이 있어요. ‘기일은 전날 저녁 제사로 표시’를 켜면 전날 날짜를 함께 보여 주고, 휴대폰 달력에도 전날로 들어가요. ‘가족 일정 모두 휴대폰 달력에’를 누르면 모든 가족의 10년 치 일정이 3일 전 알림과 함께 한 파일로 만들어져요.</p>'),
('음력 생일은 왜 해마다 양력 날짜가 바뀔까',
 '<p>음력은 달이 차고 기우는 주기(약 29.5일)로 한 달을 세서 1년이 354일 안팎이에요. 양력(365일)보다 11일쯤 짧아서, 같은 음력 날짜가 양력으로는 해마다 11일 정도씩 당겨지다가 윤달이 든 해에 다시 한 달쯤 늦어져요. 그래서 음력 생일의 양력 날짜는 대략 19년이 지나야 다시 비슷한 날로 돌아와요.</p>'
 '<p>음력 30일이 생일인데 그해 그 달이 29일까지밖에 없는(작은달) 경우에는 보통 29일로 생일을 지내요. 표에 ‘그해 29일로’라고 표시해 줘요.</p>'),
('윤달이란 — 윤달 생일은 어떻게 할까',
 '<p>음력과 계절이 너무 어긋나지 않도록 약 3년에 한 번 한 달을 더 넣는데, 이 달을 윤달이라고 해요. 예를 들어 2028년에는 5월 다음에 윤5월이 한 번 더 있어요. 윤달에 태어난 사람은 윤달이 드는 해가 드물어서, 보통 평달(같은 숫자의 달) 날짜에 생일을 지내요. 변환기에서 ‘윤달’을 체크하면 윤달 날짜로 바꿔 주고, 그해에 윤달이 없으면 알려 줘요.</p>'
 '<p>윤달은 ‘덤으로 생긴 달’이라 해서 예로부터 이사·수의 마련·묘 이장처럼 평소 꺼리던 일을 하기 좋은 달로 여기기도 해요.</p>'),
('간지·띠·일진 보는 법',
 '<p>결과에 나오는 ‘정미년 · 양띠’ 같은 표시는 그해의 간지와 띠예요. 10개의 천간(갑을병정무기경신임계)과 12개의 지지(자축인묘진사오미신유술해)를 차례로 짝지어 60년마다 한 바퀴를 돌아요. 2027년은 정미년(양띠)이에요. 띠는 음력 설날이나 입춘을 기준으로 바뀌는데, 이 도구의 연 간지는 음력 연도를 기준으로 보여 줘요.</p>'
 '<p>‘일진’은 그날의 간지예요. 날마다 60일 주기로 돌아가서, 예전부터 날짜를 고를 때 참고했어요. 사주나 그날의 운세를 보려면 사주·운세 도구를 함께 쓰세요.</p>'),
('음력 변환 범위와 정확도',
 '<p>이 변환기는 한국천문연구원의 음양력 자료를 바탕으로 한 1900~2049년 음력 표로 계산해요. 한국 음력은 한국 표준시(서울 기준)로 정해서, 중국·일본 음력이나 일부 외국 사이트와 하루 차이가 나는 날이 드물게 있어요. 공식적인 날짜가 중요하다면 한국천문연구원 자료를 기준으로 보세요.</p>'),
]

FAQ = [
('음력 생일을 양력으로 바꾸려면요?', '‘음력 → 양력’에서 음력 월·일을 고르면 올해 양력 날짜가 나오고, 아래 표에 앞으로 10~30년 양력 날짜가 함께 나와요.'),
('가족 생일을 여러 명 한 번에 볼 수 있나요?', '‘가족 음력 생일·기일 한 번에’에 이름과 음력 날짜를 넣으면 다음 양력 날짜를 가까운 순서로 보여 줘요. 이 기기에 저장돼요.'),
('제사 날짜는 기일 당일인가요, 전날인가요?', '집마다 달라요. 전날 저녁에 지낸다면 ‘전날 저녁 제사로 표시’를 켜세요. 전날 날짜로 보여 주고 달력에도 그렇게 넣어요.'),
('오늘은 음력으로 며칠이에요?', '페이지 맨 위에 오늘의 음력 날짜와 간지·띠·일진이 늘 표시돼요.'),
('음력 생일 만 나이는 어떻게 봐요?', '가족 목록에 태어난 해를 넣으면 다음 생일에 만 몇 세(세는 나이 포함)가 되는지 보여 줘요.'),
]

H2 = '양력 음력 변환 더 알아보기 — 음력 생일·제사·윤달·간지'

if __name__ == '__main__':
    print(boost('calendar/lunar.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2))
