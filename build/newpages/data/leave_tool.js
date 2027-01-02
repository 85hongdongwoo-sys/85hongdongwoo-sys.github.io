<script>
(function(){var $=function(s){return document.querySelector(s)};if(!$('#lvIn'))return;
var MODE='now',BASE='hire',LAST=null;
function P(s){if(!s)return null;var m=/^(\d{4})-(\d{2})-(\d{2})$/.exec(s);return m?new Date(+m[1],+m[2]-1,+m[3]):null}
function F(d){return d.getFullYear()+'.'+(d.getMonth()+1)+'.'+d.getDate()+'.'}
function iso(d){return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}
function addM(d,m){var y=d.getFullYear(),mo=d.getMonth()+m,day=d.getDate();var t=new Date(y,mo,1);var last=new Date(t.getFullYear(),t.getMonth()+1,0).getDate();t.setDate(Math.min(day,last));return t}
function addY(d,y){return addM(d,12*y)}
function days(a,b){return Math.round((b-a)/864e5)}
function yr(k){return Math.min(25,15+Math.floor((k-1)/2))}
function won(n){return Math.round(n).toLocaleString('ko-KR')+'원'}
function num(s){return +String(s||'').replace(/[^\d.]/g,'')||0}
function fmt(x){return Math.abs(x-Math.round(x))<1e-9?String(Math.round(x)):x.toFixed(1)}
/* 입사일 기준 발생 목록 */
function hireEvents(E,until){var L=[];for(var m=1;m<=11;m++){var d=addM(E,m);if(d>until)break;L.push({d:d,n:1,t:'1년 미만 월차 ('+m+'개월 개근)',kind:'m',exp:addY(E,1)})}
 for(var k=1;k<=40;k++){var a=addY(E,k);if(a>until)break;L.push({d:a,n:yr(k),t:k+'년 근속 연차'+(k>=3?' (가산 +'+(yr(k)-15)+')':''),kind:'y',k:k,exp:addY(E,k+1)})}return L}
/* 회계연도 기준 발생 목록 */
function fyEvents(E,until,sm){var L=[];for(var m=1;m<=11;m++){var d=addM(E,m);if(d>until)break;L.push({d:d,n:1,t:'1년 미만 월차 ('+m+'개월 개근)',kind:'m',exp:addY(E,1)})}
 var f=new Date(E.getFullYear(),sm-1,1);if(f<=E)f=new Date(E.getFullYear()+1,sm-1,1);var j=1;
 while(f<=until&&j<60){var n,t;if(j===1){var dd=days(E,f),full=days(new Date(f.getFullYear()-1,f.getMonth(),1),f);if(dd>=full){n=15;t='회계연도 첫해 연차'}else{n=15*dd/365;t='입사 연도 비례 연차 (15 × '+dd+'/365)'}}else{var c=j-1;n=Math.min(25,15+Math.floor((c-1)/2));t=(f.getFullYear())+' 회계연도 연차'+(n>15?' (가산 +'+(n-15)+')':'')}
  L.push({d:new Date(f),n:n,t:t,kind:'f',exp:new Date(f.getFullYear()+1,f.getMonth(),f.getDate()-1)});f=new Date(f.getFullYear()+1,sm-1,1);j++}return L}
function nextEv(list){return list[0]||null}
function calc(){var E=P($('#lvIn').value),D=P($('#lvAt').value);if(!E||!D){$('#lvBig').innerHTML='';return}
 if(D<E){$('#lvBig').innerHTML='<div style="grid-column:1/-1">기준일이 입사일보다 빨라요.</div>';return}
 var sm=+$('#lvFy').value,used=num($('#lvUsed').value),pay=num($('#lvPay').value),hr=+$('#lvHr').value,small=$('#lvSm').value==='4';
 var mh=hr===8?209:Math.round(hr*6*365/7/12*10)/10,daily=pay?pay/mh*hr:0;
 var far=addY(D,3),H=hireEvents(E,far),Y=fyEvents(E,far,sm);
 var gotH=H.filter(function(e){return e.d<=D}),gotY=Y.filter(function(e){return e.d<=D});
 var L=BASE==='hire'?H:Y,got=BASE==='hire'?gotH:gotY;
 /* 지금 연차 기간: 마지막 연간 발생 + (1년 안이면) 월차 */
 var lastY=got.filter(function(e){return e.kind!=='m'}).pop(),mon=got.filter(function(e){return e.kind==='m'&&e.exp>D}),cur=0,from,to;
 if(lastY&&(lastY.kind==='y'?lastY.exp>D:lastY.exp>=D)){cur+=lastY.n;from=lastY.d;to=lastY.kind==='y'?new Date(lastY.exp-864e5):lastY.exp}
 if(mon.length){cur+=mon.length;if(!from){from=E;to=new Date(addY(E,1)-864e5)}}
 if(!from){from=E;to=new Date(addY(E,1)-864e5)}
 var left=Math.max(0,cur-used),nx=L.filter(function(e){return e.d>D})[0];
 var svc=days(E,D)+1,sy=Math.floor(svc/365.25),smo=Math.floor((svc-sy*365.25)/30.44);
 if(small){$('#lvBig').innerHTML='<div class="k" style="grid-column:1/-1"><small>상시 5명 미만 사업장</small><b>법정 연차 없음</b><em>근로기준법 연차 규정(제60조)은 5명 미만 사업장에 적용되지 않아요. 회사 규정이나 근로계약서에 정한 휴가를 확인하세요.</em></div>';$('#lvCmp').innerHTML='';$('#lvCmpH').hidden=true;$('#lvTbl').innerHTML='';$('#lvMsg').innerHTML='';LAST=null;return}
 $('#lvCmpH').hidden=false;
 var T=[];T.push('<div class="k"><small>'+(MODE==='out'?'퇴사 시점 연차 기간':'지금 쓸 수 있는 연차')+'</small><b>'+fmt(cur)+'일</b><em>'+F(from)+' ~ '+F(to)+'</em></div>');
 T.push('<div><small>남은 연차</small><b>'+fmt(left)+'일</b><em>쓴 연차 '+fmt(used)+'일 빼고</em></div>');
 T.push('<div><small>'+(MODE==='out'?'미사용 연차수당 (예상)':'남은 연차를 돈으로 치면')+'</small><b>'+(daily?won(left*daily):'-')+'</b><em>1일 통상임금 '+(daily?won(daily):'-')+'</em></div>');
 T.push('<div><small>근속 기간</small><b>'+sy+'년 '+smo+'개월</b><em>'+svc.toLocaleString()+'일째</em></div>');
 $('#lvBig').innerHTML=T.join('');
 var msg='';if(MODE==='now'&&nx){var dl=days(D,nx.d);msg='<div class="lv-note"><b>다음 연차는 '+F(nx.d)+'</b> (D-'+dl+')에 <b>'+fmt(nx.n)+'일</b> 생겨요 · '+nx.t+'</div>'}
 if(MODE==='out'){var tH=gotH.reduce(function(s,e){return s+e.n},0),tY=gotY.reduce(function(s,e){return s+e.n},0);
  msg='<div class="lv-note">퇴사할 때는 회계연도 기준으로 관리했더라도 <b>입사일 기준으로 다시 계산해서 근로자에게 불리하지 않은 쪽</b>으로 정산해야 해요. 마지막 근무일('+F(D)+') 기준으로 입사 후 생긴 연차 합계는 입사일 기준 <b>'+fmt(tH)+'일</b>, 회계연도 기준 <b>'+fmt(tY)+'일</b>이에요.'+(daily?' 미사용 연차수당은 보통 퇴사 후 14일 안에 임금·퇴직금과 함께 받아요.':'')+'</div>'}
 if(lastY&&lastY.kind==='y'&&lastY.k===1&&MODE==='out'&&days(addY(E,1),D)===0)msg+='<div class="lv-note">입사 1년이 되는 날까지 근무해야 1년 차 15일이 생겨요(1년 근로 뒤 근로관계가 이어질 때 발생). 딱 1년째 되는 날이 마지막 근무일이면 15일을 인정받을 수 있는지 회사와 확인하세요.</div>';
 $('#lvMsg').innerHTML=msg;
 /* 비교 */
 function sumTo(list,lim){return list.filter(function(e){return e.d<=lim}).reduce(function(s,e){return s+e.n},0)}
 var yrsShow=[1,2,3,5,10].filter(function(y){return addY(E,y)<=addY(D,3)||y<=3});
 var hT=sumTo(H,D),yT=sumTo(Y,D);
 $('#lvCmp').innerHTML='<div class="'+(hT>=yT?'win':'')+'"><b>입사일 기준</b><br>기준일까지 생긴 연차 합계 <b>'+fmt(hT)+'일</b><br>입사일마다 연차가 생겨요. 법의 원칙이에요.</div><div class="'+(yT>hT?'win':'')+'"><b>회계연도 기준 ('+sm+'월 1일)</b><br>기준일까지 생긴 연차 합계 <b>'+fmt(yT)+'일</b><br>모든 직원이 같은 날 연차를 받아요. 입사 연도는 근무한 날만큼 비례로 받아요.</div>';
 /* 표 */
 var rows=L.filter(function(e){return e.d<=addY(D,2)}),h='<thead><tr><th>생기는 날</th><th>내용</th><th class="n">일수</th><th>쓸 수 있는 기간</th></tr></thead><tbody>';
 var ms=rows.filter(function(e){return e.kind==='m'}),rest=rows.filter(function(e){return e.kind!=='m'});
 if(ms.length){var mg=ms.filter(function(e){return e.d<=D}).length;h+='<tr'+(addY(E,1)>D?' class="now"':'')+'><td>'+F(ms[0].d)+' ~ '+F(ms[ms.length-1].d)+'</td><td>1년 미만 월차 (매월 1일)'+(mg?' · 지금까지 '+mg+'일':'')+'</td><td class="n">'+ms.length+'일</td><td>입사 1년까지 ('+F(new Date(addY(E,1)-864e5))+')</td></tr>'}
 rest.forEach(function(e){var isCur=e.d<=D&&e.exp>D;h+='<tr'+(isCur?' class="now"':'')+'><td>'+F(e.d)+(e.d>D?' <span class="note">예정</span>':'')+'</td><td>'+e.t+'</td><td class="n">'+fmt(e.n)+'일</td><td>~ '+F(new Date(e.exp-(e.kind==='y'?864e5:0)))+'</td></tr>'});
 $('#lvTbl').innerHTML=h+'</tbody>';
 LAST={cur:cur,left:left,daily:daily,from:from,to:to,nx:nx,E:E,D:D,hT:hT,yT:yT};
 try{localStorage.setItem('hlt:lv:in',JSON.stringify({i:$('#lvIn').value,p:$('#lvPay').value,h:$('#lvHr').value,b:BASE,f:sm}))}catch(e){}}
$('#lvMode').onclick=function(e){var b=e.target.closest('button');if(!b)return;MODE=b.dataset.m;[].forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});$('label[for=lvAt]').textContent=MODE==='out'?'마지막 근무일 (퇴사일)':'기준일 (오늘)';calc()};
$('#lvBase').onclick=function(e){var b=e.target.closest('button');if(!b)return;BASE=b.dataset.b;[].forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});$('#lvFyBox').hidden=BASE!=='fy';calc()};
['lvIn','lvAt','lvUsed','lvPay','lvHr','lvSm','lvFy'].forEach(function(i){var el=document.getElementById(i);el.addEventListener('input',calc);el.addEventListener('change',calc)});
$('#lvPay').addEventListener('blur',function(){var n=num(this.value);this.value=n?n.toLocaleString('ko-KR'):''});
$('#lvCp').onclick=function(){if(!LAST)return;var t='[연차 계산] 입사 '+F(LAST.E)+' · 기준 '+F(LAST.D)+'\n연차 '+fmt(LAST.cur)+'일 (남은 '+fmt(LAST.left)+'일)'+(LAST.daily?'\n1일 통상임금 '+won(LAST.daily)+' · 남은 연차 환산 '+won(LAST.left*LAST.daily):'')+(LAST.nx?'\n다음 연차 '+F(LAST.nx.d)+' '+fmt(LAST.nx.n)+'일':'')+'\n입사일 기준 합계 '+fmt(LAST.hT)+'일 / 회계연도 기준 합계 '+fmt(LAST.yT)+'일\n— honglife.co.kr';if(window.HL&&HL.copy)HL.copy(t,'결과를 복사했어요');else navigator.clipboard.writeText(t)};
$('#lvIcs').onclick=function(){if(!LAST||!LAST.nx){window.HL&&HL.toast&&HL.toast('다음 연차 발생일이 없어요');return}var d=LAST.nx.d,s=iso(d).replace(/-/g,''),e=iso(new Date(d.getTime()+864e5)).replace(/-/g,'');
 var ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//honglife//leave//KO','BEGIN:VEVENT','UID:lv-'+s+'@honglife.co.kr','DTSTAMP:'+new Date().toISOString().replace(/[-:]/g,'').slice(0,15)+'Z','DTSTART;VALUE=DATE:'+s,'DTEND;VALUE=DATE:'+e,'SUMMARY:연차 '+fmt(LAST.nx.n)+'일 생기는 날','DESCRIPTION:'+LAST.nx.t,'END:VEVENT','END:VCALENDAR'].join('\r\n');
 var b=new Blob([ics],{type:'text/calendar'});var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='연차발생일.ics';a.click()};
var t=new Date();$('#lvAt').value=iso(t);
try{var sv=JSON.parse(localStorage.getItem('hlt:lv:in')||'null');if(sv){if(sv.i)$('#lvIn').value=sv.i;if(sv.p)$('#lvPay').value=sv.p;if(sv.h)$('#lvHr').value=sv.h;if(sv.f)$('#lvFy').value=sv.f;if(sv.b==='fy')$('#lvBase [data-b=fy]').click()}}catch(e){}
var q=new URLSearchParams(location.search);if(q.get('in'))$('#lvIn').value=q.get('in');if(q.get('out')){$('#lvAt').value=q.get('out');$('#lvMode [data-m=out]').click()}
calc();
})();
</script>
