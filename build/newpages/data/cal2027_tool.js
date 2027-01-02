<script src="/assets/js/kdata.js"></script>
<script>
(function(){var $=HL.$,$$=HL.$$,esc=HL.esc;
var G='갑을병정무기경신임계',J='자축인묘진사오미신유술해';
var TN=['춘분','청명','곡우','입하','소만','망종','하지','소서','대서','입추','처서','백로','추분','한로','상강','입동','소설','대설','동지','소한','대한','입춘','우수','경칩'];
var q=new URLSearchParams(location.search),Y0=+q.get('y')||2027;if(Y0<2025||Y0>2030)Y0=2027;
var now=new Date(),Y=Y0,M=(now.getFullYear()===Y0?now.getMonth():0),V='m';if(q.get('m')){var qm=+q.get('m');if(qm>=1&&qm<=12)M=qm-1}
var EV=HL.store.get('cv:ev',[]),TERMS={};
for(var y=2025;y<=2030;y++)$('#cv-y').appendChild(HL.el('option',{value:y,text:y+'년'}));$('#cv-y').value=Y;
['o-lunar','o-term','o-son','o-gz','o-mon'].forEach(function(id){var v=HL.store.get('cv:'+id,null);if(v!==null)$('#'+id).checked=v;$('#'+id).addEventListener('change',function(){HL.store.set('cv:'+id,this.checked);draw()})});
function key(d){return d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate()}
function hol(y){var m={};(HL.holidays(y)||[]).forEach(function(h){var k=key(h.date);(m[k]=m[k]||[]).push(h)});return m}
function gz(d){var j=Math.floor(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/864e5)+2440588,k=((j+49)%60+60)%60;return G[k%10]+J[k%12]}
function terms(y){if(TERMS[y])return TERMS[y];if(!window.Astronomy)return null;var out={};try{var st=new Date(Date.UTC(y,0,1,-9));for(var i=0;i<24;i++){var r=Astronomy.SearchSunLongitude(i*15,st,367);if(!r)continue;var kd=new Date(r.date.getTime()+9*36e5);if(kd.getUTCFullYear()===y)out[kd.getUTCFullYear()+'-'+(kd.getUTCMonth()+1)+'-'+kd.getUTCDate()]={n:TN[i],t:kd}}}catch(e){return null}TERMS[y]=out;return out}
function evs(y){var m={};EV.forEach(function(e,i){var d=null;if(e.k==='l'){try{d=HL.lunar.toSolar(y,e.m,e.d,false)}catch(x){d=null}}else d=new Date(y,e.m-1,e.d);if(d&&d.getFullYear()===y&&!isNaN(d)){var k=key(d);(m[k]=m[k]||[]).push(e.t+(e.k==='l'?' (음력 '+e.m+'.'+e.d+')':''))}});return m}
function lun(d){try{return HL.lunar.toLunar(d)}catch(e){return null}}
function cells(y,m){var f=new Date(y,m,1),mon=$('#o-mon').checked,off=(f.getDay()-(mon?1:0)+7)%7,n=new Date(y,m+1,0).getDate(),a=[];for(var i=0;i<off;i++)a.push(null);for(var d=1;d<=n;d++)a.push(new Date(y,m,d));while(a.length%7)a.push(null);return a}
function wh(){var w='일월화수목금토'.split('');if($('#o-mon').checked)w.push(w.shift());return w}
function month(){var H=hol(Y),T=$('#o-term').checked?terms(Y):null,E=evs(Y),tk=key(new Date()),c=cells(Y,M),w=wh();
 var h='<table class="cv-m"><thead><tr>'+w.map(function(x){return '<th class="'+(x==='일'?'su':x==='토'?'sa':'')+'">'+x+'</th>'}).join('')+'</tr></thead><tbody>';
 for(var i=0;i<c.length;i++){if(i%7===0)h+='<tr>';var d=c[i];if(!d){h+='<td class="o"></td>'}else{var k=key(d),hs=H[k]||[],L=$('#o-lunar').checked||$('#o-son').checked?lun(d):null,cl=[];if(d.getDay()===0)cl.push('su');if(d.getDay()===6)cl.push('sa');if(hs.some(function(x){return x.kind!=='e'}))cl.push('hd');if(k===tk)cl.push('td');
  var ln=L&&$('#o-lunar').checked?((L.d===1?(L.leap?'윤':'')+L.m+'.':'')+L.d):'';
  h+='<td class="'+cl.join(' ')+'"><b>'+d.getDate()+'</b>'+(ln?'<span class="l">'+ln+'</span>':'')+hs.map(function(x){return '<span class="n h">'+esc(x.name)+'</span>'}).join('')+(T&&T[k]?'<span class="n t">'+T[k].n+'</span>':'')+(L&&$('#o-son').checked&&/(9|0)$/.test(String(L.d))?'<span class="n s">손없는 날</span>':'')+(E[k]||[]).map(function(x){return '<span class="n e">'+esc(x)+'</span>'}).join('')+($('#o-gz').checked?'<span class="n g">'+gz(d)+'일</span>':'')+'</td>'}
  if(i%7===6)h+='</tr>'}
 $('#cv-body').innerHTML=h+'</tbody></table>';$('#cv-title').textContent=Y+'년 '+(M+1)+'월'}
function year(){var H=hol(Y),tk=key(new Date()),w=wh(),h='<div class="cv-y">';for(var m=0;m<12;m++){var c=cells(Y,m);h+='<div class="mm" data-m="'+m+'"><h4>'+(m+1)+'월</h4><table><tr>'+w.map(function(x){return '<td class="'+(x==='일'?'su':x==='토'?'sa':'')+'">'+x+'</td>'}).join('')+'</tr>';for(var i=0;i<c.length;i++){if(i%7===0)h+='<tr>';var d=c[i];if(!d)h+='<td></td>';else{var k=key(d),cl=[];if(d.getDay()===0)cl.push('su');if(d.getDay()===6)cl.push('sa');if((H[k]||[]).some(function(x){return x.kind!=='e'}))cl.push('hd');if(k===tk)cl.push('td');h+='<td class="'+cl.join(' ')+'">'+d.getDate()+'</td>'}if(i%7===6)h+='</tr>'}h+='</table></div>'}
 $('#cv-body').innerHTML=h+'</div>';$('#cv-title').textContent=Y+'년';$$('.cv-y .mm').forEach(function(x){x.onclick=function(){M=+x.dataset.m;V='m';seg();draw()}})}
function side(){var hs=HL.holidays(Y)||[],today=HL.today();$('#hol-h').textContent=Y+'년 공휴일 '+hs.filter(function(x){return x.kind!=='e'}).length+'일';
 $('#hol').innerHTML=hs.length?hs.map(function(x){var df=HL.diffDays(today,x.date);return '<div class="'+(df<0?'past':'')+'"><span>'+(x.date.getMonth()+1)+'.'+x.date.getDate()+' ('+'일월화수목금토'[x.date.getDay()]+') '+esc(x.name)+'</span><small>'+(df===0?'오늘':df>0?'D-'+df:'')+'</small></div>'}).join(''):'<p class="note">이 해의 공휴일 자료가 없어요.</p>';
 var T=terms(Y);$('#term-h').textContent=Y+'년 24절기';$('#terms').innerHTML=T?Object.keys(T).map(function(k){return T[k]}).sort(function(a,b){return a.t-b.t}).map(function(x){var t=x.t;return '<div><span>'+x.n+'</span><small>'+(t.getUTCMonth()+1)+'월 '+t.getUTCDate()+'일 ('+'일월화수목금토'[t.getUTCDay()]+') '+String(t.getUTCHours()).padStart(2,'0')+':'+String(t.getUTCMinutes()).padStart(2,'0')+'</small></div>'}).join(''):'<p class="note">절기를 계산하는 중이에요…</p>';
 $('#ev-list').innerHTML=EV.map(function(e,i){return '<div><span>'+(e.k==='l'?'음력 ':'')+e.m+'월 '+e.d+'일 · '+esc(e.t)+'</span><button type="button" data-x="'+i+'" aria-label="지우기">×</button></div>'}).join('')||'<span class="note">가족 생일·기념일을 넣으면 달력에 보라색으로 표시돼요.</span>';
 $$('#ev-list [data-x]').forEach(function(b){b.onclick=function(){EV.splice(+b.dataset.x,1);HL.store.set('cv:ev',EV);draw()}})}
function draw(){if(V==='m')month();else year();side()}
function seg(){$$('.cv-seg button').forEach(function(b){b.classList.toggle('on',b.dataset.v===V)})}
$$('.cv-seg button').forEach(function(b){b.onclick=function(){V=b.dataset.v;seg();draw()}});
$('#cv-prev').onclick=function(){if(V==='y'){if(Y>2025)Y--}else{M--;if(M<0){if(Y>2025){Y--;M=11}else M=0}}$('#cv-y').value=Y;draw()};
$('#cv-next').onclick=function(){if(V==='y'){if(Y<2030)Y++}else{M++;if(M>11){if(Y<2030){Y++;M=0}else M=11}}$('#cv-y').value=Y;draw()};
$('#cv-y').onchange=function(){Y=+this.value;draw()};
$('#cv-today').onclick=function(){var d=new Date();Y=Math.min(2030,Math.max(2025,d.getFullYear()));M=d.getMonth();V='m';seg();$('#cv-y').value=Y;draw()};
$('#ev-add').onclick=function(){var m=+$('#ev-m').value,d=+$('#ev-d').value,t=$('#ev-t').value.trim();if(!(m>=1&&m<=12&&d>=1&&d<=31)||!t){HL.toast('월·일·내용을 넣어 주세요');return}EV.push({k:$('#ev-k').value,m:m,d:d,t:t});HL.store.set('cv:ev',EV);$('#ev-t').value='';draw();HL.toast('기념일을 넣었어요')};
$('#ev-ics').onclick=function(){if(!EV.length){HL.toast('먼저 기념일을 넣어 주세요');return}var L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//honglife//calendar//KO'],st=HL.today().getFullYear();EV.forEach(function(e,i){for(var y=st;y<st+(e.k==='l'?10:1);y++){var d=e.k==='l'?HL.lunar.toSolar(y,e.m,e.d,false):new Date(y,e.m-1,e.d);if(!d)continue;var ds=d.getFullYear()+String(d.getMonth()+1).padStart(2,'0')+String(d.getDate()).padStart(2,'0');L.push('BEGIN:VEVENT','UID:hl-'+i+'-'+y+'@honglife.co.kr','DTSTART;VALUE=DATE:'+ds,'SUMMARY:'+e.t.replace(/[,;]/g,' '));if(e.k!=='l')L.push('RRULE:FREQ=YEARLY');L.push('END:VEVENT')}});L.push('END:VCALENDAR');HL.dlText(L.join('\r\n'),'기념일.ics','text/calendar')};
function astro(){var s=document.createElement('script');s.src=HL.url?HL.url('/assets/vendor/astronomy-engine-2.1.19/astronomy.browser.min.js'):'/assets/vendor/astronomy-engine-2.1.19/astronomy.browser.min.js';s.onload=draw;document.head.appendChild(s)}
draw();astro();
})();
</script>