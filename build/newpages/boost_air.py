#!/usr/bin/env python3
"""우리 동네 미세먼지(/life/air-quality.html) 보강 — 2027-01-02
경쟁(네이버 미세먼지, 에어코리아, 미세미세 앱) 대비 더한 것:
 내 측정소 큰 카드(얼굴·농도·오존·통합대기), 환경부 4단계 ↔ 세분 8단계(WHO 권고 반영) 기준 전환,
 오늘·내일·모레 예보(에어코리아 예보, 시도별), 지금 해도 될까(환기·운동·빨래·마스크) 행동 안내,
 측정소 즐겨찾기(★)·나쁜 순 정렬, 시도별 순위.
검색어(네이버, 2027-01): 미세먼지 578,100 / 서울초미세먼지 58,590 / 서울미세먼지 55,890 / 오늘미세먼지 37,330 /
 미세먼지농도 34,650 / 초미세먼지 33,300 / 부산미세먼지 13,290 / 인천미세먼지 9,360 / 내일미세먼지 1,450 /
 미세먼지공기청정기 650 / 미세먼지측정기 640 / 미세먼지방충망 430 / 미세먼지기준 250."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

HTML = r'''
<div class="ax">
<style>
.ax{margin-top:16px;border-top:1px dashed #dfe3ee;padding-top:14px}
.ax-h{font-size:15px;font-weight:600;margin:14px 0 8px;color:#2b2f55;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.ax-seg{display:inline-flex;border:1px solid #d7dbf0;border-radius:999px;overflow:hidden}
.ax-seg button{border:0;background:#fff;padding:4px 11px;font-size:13px;color:#4a4f7a;cursor:pointer}
.ax-seg button.on{background:#eceeff;color:#3b3fa8}
.ax-me{display:grid;grid-template-columns:120px 1fr;gap:14px;align-items:center;border-radius:16px;padding:16px;color:#fff}
.ax-face{font-size:64px;line-height:1;text-align:center}
.ax-face b{display:block;font-size:20px;font-weight:600;margin-top:6px}
.ax-me h3{margin:0 0 4px;font-size:17px;font-weight:600;color:#fff}
.ax-me p{margin:2px 0;font-size:14px;opacity:.95}
.ax-vals{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:8px}
.ax-vals div{background:rgba(255,255,255,.18);border-radius:10px;padding:6px 8px;font-size:12.5px}
.ax-vals b{display:block;font-size:16px;font-weight:600}
.ax24{margin-top:10px;background:#f6f7fc;border-radius:12px;padding:10px 12px}.ax24 svg{width:100%;height:120px;display:block}.ax24 .lg{font-size:12.5px;color:#556;display:flex;gap:12px;flex-wrap:wrap}.ax24 .lg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.ax-do{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.ax-do div{background:#f6f7fc;border-radius:12px;padding:10px;text-align:center;font-size:13px;color:#445}
.ax-do div b{display:block;font-size:15px;font-weight:600;margin:4px 0 2px}
.ax-do .ok b{color:#1c7c54}.ax-do .mid b{color:#b26a00}.ax-do .no b{color:#c23a3a}
.ax-fc{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.ax-fc div{border:1px solid #e3e6f3;border-radius:12px;padding:10px;font-size:13px;color:#445}
.ax-fc div b{display:block;font-size:14px;font-weight:600;color:#2b2f55;margin-bottom:4px}
.ax-fc span{display:inline-block;border-radius:6px;color:#fff;padding:1px 7px;font-size:12.5px;margin:2px 0}
.ax-ov{font-size:13.5px;color:#556;line-height:1.6;margin:8px 0 0}
.ax-rank{display:grid;grid-template-columns:repeat(2,1fr);gap:4px 14px;font-size:13.5px;padding:0;margin:0;list-style:none}
.ax-rank li{display:flex;justify-content:space-between;border-bottom:1px solid #eef0f6;padding:4px 0}
.ax-rank i{font-style:normal;border-radius:6px;color:#fff;padding:0 7px;font-size:12.5px}
ul.aq li{cursor:pointer}
ul.aq li .ax-star{border:0;background:none;font-size:16px;color:#c4c8dc;cursor:pointer;padding:0 4px 0 0;vertical-align:-1px}
ul.aq li .ax-star.on{color:#f2a900}
@media(max-width:560px){.ax-me{grid-template-columns:1fr;text-align:center}.ax-do{grid-template-columns:repeat(2,1fr)}.ax-fc{grid-template-columns:1fr}.ax-rank{grid-template-columns:1fr}}
</style>
<div class="ax-h">내 측정소 <span class="ax-seg" id="axStd"><button type="button" data-s="4" class="on">환경부 4단계</button><button type="button" data-s="8">세분 8단계</button></span></div>
<div id="axMe"><p class="note">아래 목록에서 측정소를 누르면 여기에 크게 보여요. ★를 누르면 다음에 들어와도 그 측정소가 먼저 나와요.</p></div>
<div id="ax24"></div>
<div class="ax-h">지금 해도 될까?</div>
<div class="ax-do" id="axDo"></div>
<div class="ax-h">미세먼지 예보 <span class="note" style="font-weight:400" id="axFcSt"></span></div>
<div class="ax-fc" id="axFc"><div>예보를 불러오는 중…</div></div>
<p class="ax-ov" id="axOv"></p>
<div class="ax-h">시도별 초미세먼지 순위 <span class="note" style="font-weight:400">— 지금 평균, 좋은 순</span></div>
<ul class="ax-rank" id="axRank"></ul>
<div class="btns" style="margin-top:10px"><button class="btn ghost" type="button" id="axSort">목록 나쁜 순으로 보기</button></div>
</div>
'''

JS = r'''<script>
(function(){var $=function(i){return document.getElementById(i)};if(!$('a-list'))return;
var D=null,F=null,STD=HL.store.get('aq:std','4'),FAV=HL.store.get('aq:fav',null),SORT=false;
var G4=[['좋음','#3182F6','😀'],['보통','#12B886','🙂'],['나쁨','#F59F00','😷'],['매우나쁨','#F04452','🤢']];
var G8=[['최고','#1E6FD9','😍'],['좋음','#3D8BF2','😀'],['양호','#22A6B3','😊'],['보통','#12B886','🙂'],['나쁨','#F59F00','😐'],['상당히 나쁨','#F07C24','😷'],['매우 나쁨','#F04452','😫'],['최악','#8A2BE2','🤢']];
function gi(v,c){v=parseFloat(v);if(isNaN(v))return -1;
 if(STD==='8'){var t=c==='pm25'?[8,15,20,25,37,50,75]:[15,30,40,50,75,100,150];for(var i=0;i<7;i++)if(v<=t[i])return i;return 7}
 var t4=c==='pm25'?[15,35,75]:c==='o3'?[0.03,0.09,0.15]:[30,80,150];for(var j=0;j<3;j++)if(v<=t4[j])return j;return 3}
function GG(){return STD==='8'?G8:G4}
function lvl(g){if(g<0)return -1;return STD==='8'?(g<=3?0:g<=4?1:g<=6?2:3):g}
function rows(){if(!D)return[];return D.rows.map(function(r){var o={};D.cols.forEach(function(c,i){o[c]=r[i]});return o})}
function worst(o){return Math.max(lvl(gi(o.pm10,'pm10')),lvl(gi(o.pm25,'pm25')))}
function esc(s){return String(s||'').replace(/[<>&"]/g,'')}
function me(){var R=rows(),o=null;if(FAV&&FAV[0]===$('a-sido').value)o=R.filter(function(x){return x.sido===FAV[0]&&x.station===FAV[1]})[0];
 if(!o){var s=$('a-sido').value;var L=R.filter(function(x){return x.sido===s});if(!L.length){$('axMe').innerHTML='';doit(-1);return}
  var a=function(k){var v=L.map(function(x){return parseFloat(x[k])}).filter(function(x){return !isNaN(x)});return v.length?Math.round(v.reduce(function(p,q){return p+q},0)/v.length):NaN};
  o={sido:s,station:s+' 평균',pm10:a('pm10'),pm25:a('pm25'),o3:'',time:D.updated,avg:1}}
 var g10=gi(o.pm10,'pm10'),g25=gi(o.pm25,'pm25'),gw=g25>g10?g25:g10,wc=g25>g10?'pm25':'pm10',C=GG(),c=gw<0?['점검중','#ADB5BD','❔']:C[gw],g3=gi(o.o3,'o3');
 $('axMe').innerHTML='<div class="ax-me" style="background:'+c[1]+'"><div class="ax-face">'+c[2]+'<b>'+c[0]+'</b></div><div><h3>'+(o.avg?'':esc(o.sido)+' ')+esc(o.station)+(FAV&&!o.avg?' ★':'')+'</h3><p>'+(gw<0?'지금 측정값이 없어요':(wc==='pm25'?'초미세먼지':'미세먼지')+' 기준 ‘'+c[0]+'’이에요')+'</p><p style="font-size:12.5px">'+esc(o.time||'')+' 측정'+(o.avg?' · 시도 측정소 평균':'')+'</p>'
  +'<div class="ax-vals"><div>미세먼지<b>'+(isNaN(parseFloat(o.pm10))?'-':o.pm10)+'</b>'+(g10<0?'':C[g10][0])+'</div><div>초미세먼지<b>'+(isNaN(parseFloat(o.pm25))?'-':o.pm25)+'</b>'+(g25<0?'':C[g25][0])+'</div><div>오존<b>'+(o.o3&&!isNaN(parseFloat(o.o3))?o.o3:'-')+'</b>'+(g3<0?'ppm':G4[g3][0])+'</div></div></div></div>';
 doit(lvl(gw));g24(o)}
var A24=null;function g24(o){var el=$('ax24');if(!A24||!o||o.avg){el.innerHTML='';return}var ser=A24.s[o.sido+'|'+o.station];if(!ser||ser.filter(Boolean).length<2){el.innerHTML='';return}
 var T=A24.t,W=600,H=120,P=22,n=T.length,mx=Math.max(80,Math.max.apply(null,ser.map(function(x){return x?Math.max(x[0]||0,x[1]||0):0})));var bw=(W-P)/n;
 var b='',l='',pts=[];ser.forEach(function(x,i){var X=P+i*bw;if(x&&x[1]!=null){var h=x[1]/mx*(H-20);b+='<rect x="'+(X+1).toFixed(1)+'" y="'+(H-14-h).toFixed(1)+'" width="'+Math.max(2,bw-2).toFixed(1)+'" height="'+h.toFixed(1)+'" rx="2" fill="'+GG()[Math.max(0,gi(x[1],'pm25'))][1]+'"/>'}if(x&&x[0]!=null)pts.push((X+bw/2).toFixed(1)+','+(H-14-x[0]/mx*(H-20)).toFixed(1))});
 var lab='';T.forEach(function(t,i){if(i%6===0||i===n-1)lab+='<text x="'+(P+i*bw+bw/2).toFixed(1)+'" y="'+(H-2)+'" font-size="10" text-anchor="middle" fill="#778">'+t.slice(11,13)+'시</text>'});
 el.innerHTML='<div class="ax24"><div class="lg"><b style="font-weight:600;color:#2b2f55">최근 24시간</b><span><i style="background:#12B886"></i>초미세먼지(막대)</span><span><i style="background:#4a4f7a;height:2px"></i>미세먼지(선)</span></div><svg viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" aria-label="최근 24시간 미세먼지 그래프">'+b+'<polyline points="'+pts.join(' ')+'" fill="none" stroke="#4a4f7a" stroke-width="2"/>'+lab+'</svg></div>'}
function doit(l){var A=[['🪟','창문 환기',['좋아요','짧게 10분','닫아 두세요','닫아 두세요'],['ok','ok','no','no']],['🏃','바깥 운동',['좋아요','괜찮아요','실내로','쉬세요'],['ok','ok','no','no']],['👕','빨래 널기',['밖도 OK','밖도 OK','실내 건조','실내 건조'],['ok','ok','mid','no']],['😷','마스크',['필요 없어요','민감하면 KF80','KF80 이상','KF94 권장'],['ok','mid','no','no']]];
 $('axDo').innerHTML=A.map(function(a){if(l<0)return'<div>'+a[0]+'<b>-</b>'+a[1]+'</div>';return'<div class="'+a[3][l]+'">'+a[0]+'<b>'+a[2][l]+'</b>'+a[1]+'</div>'}).join('')}
var FCR={'강원':['영서','영동'],'경기':['경기남부','경기북부']};
var FG={'좋음':'#3182F6','보통':'#12B886','나쁨':'#F59F00','매우나쁨':'#F04452'};
function fc(){if(!F||!F.days||!F.days.length){$('axFc').innerHTML='<div>예보 자료를 준비하고 있어요</div>';return}var s=$('a-sido').value,keys=FCR[s]||[s],W=['일','월','화','수','목','금','토'],today=new Date(Date.now()+9*36e5).toISOString().slice(0,10);
 var ds=F.days.filter(function(d){return d.date>=today}).slice(0,3);if(!ds.length)ds=F.days.slice(-3);
 $('axFc').innerHTML=ds.map(function(d,i){var dt=new Date(d.date+'T00:00:00+09:00');var lab=d.date===today?'오늘':(i===1||d.date>today&&i===0?'내일':'모레');if(d.date>today){var diff=Math.round((dt-new Date(today+'T00:00:00+09:00'))/864e5);lab=diff===1?'내일':diff===2?'모레':(d.date.slice(5))}
  var line=function(p,n){if(!p||!p.grade)return'';return keys.map(function(k){var g=p.grade[k];return g?'<div style="border:0;padding:0">'+n+(keys.length>1?' ('+k+')':'')+' <span style="background:'+(FG[g]||'#adb5bd')+'">'+g+'</span></div>':''}).join('')};
  return'<div><b>'+lab+' '+(dt.getMonth()+1)+'/'+dt.getDate()+'('+W[dt.getDay()]+')</b>'+line(d.pm10,'미세먼지')+line(d.pm25,'초미세먼지')+'</div>'}).join('');
 var p=(ds[0]&&(ds[0].pm25||ds[0].pm10))||{};$('axOv').textContent=(p.overall||'').replace(/^○\s*/,'')+(p.cause?' '+p.cause.replace(/^○\s*/,''):'');$('axFcSt').textContent=p.issued?'— '+p.issued+' (에어코리아)':''}
function rank(){var R=rows(),by={};R.forEach(function(o){var v=parseFloat(o.pm25);if(isNaN(v))return;(by[o.sido]=by[o.sido]||[]).push(v)});
 var L=Object.keys(by).map(function(k){var a=by[k];return[k,Math.round(a.reduce(function(p,q){return p+q},0)/a.length)]}).sort(function(a,b){return a[1]-b[1]});
 $('axRank').innerHTML=L.map(function(a,i){var g=gi(a[1],'pm25'),c=GG()[g]||['','#adb5bd'];return'<li><span>'+(i+1)+'. '+a[0]+'</span><span>'+a[1]+' <i style="background:'+c[1]+'">'+c[0]+'</i></span></li>'}).join('')}
function deco(){var L=$('a-list').children,R=rows(),s=$('a-sido').value;[].forEach.call(L,function(li){if(li.querySelector('.ax-star'))return;var bb0=li.querySelector('b'),nm='';if(bb0){[].forEach.call(bb0.childNodes,function(n){if(n.nodeType===3)nm+=n.textContent})}nm=nm.trim();li.dataset.st=nm;
  var b=document.createElement('button');b.type='button';b.className='ax-star'+(FAV&&FAV[0]===s&&FAV[1]===nm?' on':'');b.textContent='★';b.title='내 측정소로';b.setAttribute('aria-label',nm+' 즐겨찾기');var bb=li.querySelector('b');bb.insertBefore(b,bb.firstChild)});
 if(SORT&&!SORTING){var arr=[].slice.call(L);var m={};R.forEach(function(o){if(o.sido===s)m[o.station]=o});arr.sort(function(a,b){var x=m[a.dataset.st],y=m[b.dataset.st];return (y?parseFloat(y.pm25)||0:0)-(x?parseFloat(x.pm25)||0:0)});arr.forEach(function(li){$('a-list').appendChild(li)})}}var SORTING=false;
var MO=new MutationObserver(function(){MO.disconnect();deco();MO.observe($('a-list'),{childList:true});me();fc()});MO.observe($('a-list'),{childList:true});
$('a-list').addEventListener('click',function(e){var li=e.target.closest('li');if(!li)return;var s=$('a-sido').value,nm=li.dataset.st;
 if(FAV&&FAV[0]===s&&FAV[1]===nm&&e.target.classList.contains('ax-star'))FAV=null;else FAV=[s,nm];HL.store.set('aq:fav',FAV);
 [].forEach.call($('a-list').querySelectorAll('.ax-star'),function(b){b.classList.toggle('on',!!FAV&&b.parentNode.dataset.st===FAV[1]&&FAV[0]===s)});me();$('axMe').scrollIntoView({behavior:'smooth',block:'nearest'})});
$('axStd').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;STD=b.dataset.s;HL.store.set('aq:std',STD);[].forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});me();rank()});
[].forEach.call($('axStd').children,function(x){x.classList.toggle('on',x.dataset.s===STD)});
$('axSort').onclick=function(){SORT=!SORT;this.textContent=SORT?'목록 이름 순으로 보기':'목록 나쁜 순으로 보기';$('a-q').dispatchEvent(new Event('input'))};
$('a-sido').addEventListener('change',function(){fc()});
fetch('/data/pub/air.json',{cache:'no-cache'}).then(function(r){return r.json()}).then(function(j){D=j;
 if(FAV&&$('a-sido').value!==FAV[0]){$('a-sido').value=FAV[0];$('a-q').dispatchEvent(new Event('input'))}
 deco();me();rank();fc()}).catch(function(){});
fetch('/data/pub/air24.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){A24=j;me()}).catch(function(){});
fetch('/data/pub/airfc.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){F=j;fc()}).catch(function(){fc()});
})();
</script>'''

BODY = [
('오늘 미세먼지, 이렇게 보면 빨라요',
 '<p>이 페이지는 한국환경공단 에어코리아가 전국 측정소에서 매시간 재는 값을 모아 보여 줘요. 처음 열면 지역(시도)을 고르고, 동네 이름이나 측정소 이름을 찾기 칸에 넣으면 그 측정소만 남아요. ‘내 위치’를 누르면 지금 있는 곳의 시도와 가까운 동네 측정소를 찾아 줘요.</p>'
 '<ol><li>목록에서 우리 동네 측정소를 누르면 위쪽 ‘내 측정소’ 카드에 크게 나와요.</li>'
 '<li>☆를 눌러 ★로 바꾸면 즐겨찾기가 돼요. 다음에 들어오면 그 측정소가 먼저 보여요. 출퇴근길, 아이 학교 근처처럼 자주 보는 곳을 정해 두세요.</li>'
 '<li>‘지금 해도 될까?’에서 환기·바깥 운동·빨래·마스크를 바로 판단하고, 아래 예보로 내일 계획을 세워요.</li></ol>'
 '<p>측정값은 ‘확정 전 실시간 자료’라서 나중에 조금 바뀔 수 있고, 측정기 점검 시간에는 ‘점검중’으로 나와요. 한 측정소 값이 비어 있으면 같은 시도의 다른 측정소나 시도 평균을 참고하세요.</p>'),
('미세먼지 농도와 등급 기준 — 환경부 4단계',
 '<p>우리나라 미세먼지 예보와 경보는 환경부 기준 4단계를 써요. 숫자의 단위는 공기 1㎥에 들어 있는 먼지의 무게(㎍, 마이크로그램)예요.</p>'
 '<table class="tbl"><thead><tr><th>등급</th><th>미세먼지<br>PM10</th><th>초미세<br>PM2.5</th><th>오존<br>ppm</th></tr></thead><tbody>'
 '<tr><td>좋음</td><td>0~30</td><td>0~15</td><td>~0.030</td></tr>'
 '<tr><td>보통</td><td>31~80</td><td>16~35</td><td>~0.090</td></tr>'
 '<tr><td>나쁨</td><td>81~150</td><td>36~75</td><td>~0.150</td></tr>'
 '<tr><td>매우<br>나쁨</td><td>151~</td><td>76~</td><td>0.151~</td></tr></tbody></table>'
 '<p>미세먼지(PM10)는 지름 10㎛ 이하, 초미세먼지(PM2.5)는 2.5㎛ 이하 입자예요. 초미세먼지는 머리카락 굵기의 약 30분의 1이라 코와 기관지에서 걸러지지 않고 폐 깊숙이 들어가기 때문에, 같은 날이라도 초미세먼지 등급을 더 중요하게 보는 게 좋아요. ‘내 측정소’ 카드는 두 값 중 더 나쁜 쪽 등급으로 얼굴과 색을 정해요.</p>'),
('세분 8단계 기준 — 더 꼼꼼하게 보고 싶을 때',
 '<p>환경부 4단계의 ‘보통’은 범위가 넓어서, 초미세먼지 16과 35가 똑같이 ‘보통’으로 나와요. 세계보건기구(WHO)는 2021년 권고에서 초미세먼지 하루 평균 15㎍/㎥, 미세먼지 45㎍/㎥를 넘지 않도록 권하고 있어서, 민감한 사람은 더 잘게 나눈 기준을 보기도 해요. 위쪽에서 ‘세분 8단계’를 누르면 아래처럼 바뀌어요.</p>'
 '<table class="tbl"><thead><tr><th>단계</th><th>미세먼지</th><th>초미세먼지</th></tr></thead><tbody>'
 '<tr><td>최고</td><td>0~15</td><td>0~8</td></tr><tr><td>좋음</td><td>16~30</td><td>9~15</td></tr><tr><td>양호</td><td>31~40</td><td>16~20</td></tr><tr><td>보통</td><td>41~50</td><td>21~25</td></tr>'
 '<tr><td>나쁨</td><td>51~75</td><td>26~37</td></tr><tr><td>상당히 나쁨</td><td>76~100</td><td>38~50</td></tr><tr><td>매우 나쁨</td><td>101~150</td><td>51~75</td></tr><tr><td>최악</td><td>151 이상</td><td>76 이상</td></tr></tbody></table>'
 '<p>세분 기준은 참고용이고, 공식 예보·경보와 학교·회사의 야외활동 조정은 환경부 4단계를 따라요. 아이가 어리거나 천식·알레르기가 있으면 세분 기준의 ‘나쁨’부터 바깥 활동을 줄이는 식으로 쓰면 편해요.</p>'),
('측정소별 24시간 미세먼지 그래프',
 '<p>목록에서 측정소를 누르면 ‘내 측정소’ 카드 아래에 최근 24시간 동안의 초미세먼지(막대)와 미세먼지(선) 변화가 그래프로 나와요. 막대 색은 그 시각의 등급 색이라, 밤사이 나빠졌는지, 오후에 좋아지고 있는지 한눈에 알 수 있어요. 창문을 열거나 산책 나갈 시간을 정할 때, 지금 숫자 하나보다 흐름을 보는 게 더 정확해요.</p>'
 '<p>그래프는 에어코리아 실시간 값을 매시간 모아 만든 것이라 처음에는 몇 시간치만 보이다가 하루가 지나면 24시간이 다 채워져요. 측정기 점검 시간에는 그 칸이 비어 있어요.</p>'),
('내일 미세먼지 예보 보는 법',
 '<p>예보는 에어코리아가 하루 네 번(5시·11시·17시·23시) 발표하는 시도별 ‘오늘·내일·모레’ 등급이에요. 강원은 영서·영동, 경기는 남부·북부로 나뉘어 나오고, 예보 아래에는 먼지가 왜 늘거나 줄어드는지(국외 유입, 대기 정체, 비 등) 설명이 붙어요.</p>'
 '<p>실시간 측정값은 ‘지금 이 순간’이고 예보는 ‘그날 하루 평균’이라서, 아침에는 좋았다가 오후에 예보대로 나빠지는 일이 흔해요. 나들이·운동·캠핑 계획은 예보를, 지금 창문을 열지는 실시간 값을 보는 게 맞아요. 겨울과 봄(12~4월)에는 난방과 황사, 대기 정체로 ‘나쁨’이 잦고, 여름·가을은 비와 바람 덕분에 비교적 깨끗한 날이 많아요.</p>'),
('미세먼지 나쁨일 때 행동 요령',
 '<ul><li><b>환기</b> — 나쁨 이상이어도 집 안 공기가 탁하면 하루 2~3번, 한 번에 10분 안쪽으로 짧게 환기하는 것이 권장돼요. 요리한 뒤에는 꼭 환기하세요. 미세먼지 방충망을 달면 바깥 먼지가 조금 덜 들어와요.</li>'
 '<li><b>마스크</b> — 식약처 인증 보건용 마스크(KF80, KF94)를 써야 걸러져요. 얼굴에 빈틈 없이 밀착해야 효과가 있고, 숨쉬기 힘든 어린이·노약자·호흡기 질환자는 무리하지 마세요.</li>'
 '<li><b>바깥 운동</b> — 격한 운동은 숨을 깊고 빠르게 쉬어 먼지를 더 많이 마셔요. 나쁨이면 실내 운동으로 바꾸세요.</li>'
 '<li><b>집 안</b> — 공기청정기는 창문을 닫고 켜고, 필터 교체 주기를 지켜야 해요. 물걸레 청소가 먼지를 덜 날려요. 미세먼지 측정기로 집 안 수치를 보며 환기 시간을 정하는 집도 많아요.</li>'
 '<li><b>귀가 후</b> — 손·얼굴을 씻고 겉옷은 털어서 들어오세요. 물을 자주 마시면 호흡기가 마르지 않아요.</li></ul>'),
('서울·부산·인천 미세먼지, 시도별로 비교하기',
 '<p>‘시도별 초미세먼지 순위’는 지금 시각 시도마다 측정소 값을 평균 내서 좋은 순으로 줄을 세워요. 서울 초미세먼지가 궁금하면 지역을 서울로 고르고, 강남·송파·마포처럼 구 이름을 넣으면 그 구 측정소만 보여요. 같은 시 안에서도 도로 옆 측정소는 주거지 측정소보다 높게 나오는 경우가 많아서, 사는 동네에 가까운 측정소를 즐겨찾기 해 두는 게 정확해요.</p>'
 '<p>서해안(인천·경기·충남)은 중국 등 국외에서 먼지가 들어올 때 먼저 높아지고, 동해안(강원 영동·경북 동해안)은 산맥에 막혀 상대적으로 낮은 날이 많아요. 분지 지형인 대구·청주 같은 곳은 바람이 약한 날 먼지가 쌓이기 쉬워요.</p>'),
('미세먼지 예보 자주 헷갈리는 것',
 '<p>“앱마다 숫자가 달라요”는 흔한 질문이에요. 어느 측정소 값을 보여 주는지, 1시간 값인지 24시간 평균인지, 어떤 등급 기준을 쓰는지가 다르기 때문이에요. 이 페이지는 에어코리아의 1시간 실시간 값을 그대로 쓰고, 측정소 이름과 측정 시각을 함께 보여 줘서 어느 값인지 분명하게 알 수 있어요.</p>'
 '<p>‘통합대기환경지수’는 미세먼지·초미세먼지·오존·이산화질소 등 여러 물질을 합쳐 점수를 낸 값이라, 미세먼지 등급과 다를 수 있어요. 여름 오후에 먼지는 좋은데 오존이 ‘나쁨’인 날도 있으니 ‘내 측정소’의 오존 값도 함께 보세요.</p>'),
]

FAQ = [
('오늘 미세먼지는 몇 시 값이에요?', '목록과 내 측정소 카드에 측정 시각이 나와요. 에어코리아가 매시간 정각 값을 발표하고, 이 페이지는 그 값을 한 시간마다 받아와요.'),
('서울 초미세먼지만 보고 싶어요', '지역을 서울로 고르면 서울 측정소만 나오고, 찾기 칸에 구 이름(예: 송파)을 넣으면 그 구 측정소만 남아요. ★를 눌러 두면 다음부터 바로 보여요.'),
('내일 미세먼지는 어디서 봐요?', '‘미세먼지 예보’ 칸에 오늘·내일·모레 시도별 등급이 나와요. 에어코리아가 하루 네 번 발표하는 예보를 받아와요.'),
('환경부 4단계와 세분 8단계는 뭐가 달라요?', '4단계는 공식 예보·경보 기준이고, 8단계는 보통 구간을 더 잘게 나눠 민감한 사람이 참고하기 좋게 만든 기준이에요. 버튼 하나로 바꿀 수 있고 선택은 저장돼요.'),
('미세먼지 나쁨이면 환기하면 안 되나요?', '오래 열어 두는 것은 피하되, 실내 공기가 탁하면 10분 안쪽으로 짧게 환기하는 것이 권장돼요. 요리 뒤에는 꼭 환기하세요.'),
('마스크는 KF80이면 되나요?', '나쁨이면 KF80 이상, 매우나쁨이면 KF94를 권해요. 얼굴에 밀착해야 걸러지고, 숨이 차면 벗고 쉬세요.'),
('측정소가 점검중으로 나와요', '장비 점검이나 통신 문제로 그 시각 값이 없는 거예요. 같은 시도의 가까운 측정소 값을 보거나 잠시 뒤 다시 확인하세요.'),
('공기청정기는 언제 켜요?', '바깥 미세먼지가 나쁨 이상이거나 요리·청소 뒤 실내가 탁할 때 창문을 닫고 켜요. 필터를 제때 바꿔야 효과가 유지돼요.'),
('미세먼지와 황사는 다른가요?', '황사는 사막 흙먼지가 바람을 타고 오는 자연 현상이고, 미세먼지는 자동차·공장·난방 등에서 나오는 입자까지 포함한 말이에요. 황사가 오면 미세먼지(PM10) 수치가 크게 올라가요.'),
('오존은 왜 같이 봐요?', '오존은 햇빛이 강한 5~8월 오후에 높아지는 기체라 마스크로 걸러지지 않아요. 오존 나쁨이면 한낮 바깥 활동을 줄이는 게 좋아요.'),
]

H2 = '미세먼지 더 알아보기 — 농도 기준·예보·서울 초미세먼지·행동 요령'

if __name__ == '__main__':
    print(boost('life/air-quality.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2))
