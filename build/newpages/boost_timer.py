#!/usr/bin/env python3
"""타이머·스톱워치(/calendar/timer.html) 보강 — 2027-01-02
경쟁(구글 타이머, 네이버 타이머, 뽀모도로 앱, 타임타이머) 대비 더한 것:
 타임타이머식 원형 남은 시간(빨간 원), 소리 고르기(삐삐·종·알람·조용히 진동), 화면 꺼짐 막기(Wake Lock),
 뽀모도로(25/5, 4번마다 긴 휴식, 오늘 몇 번 했는지), 인터벌·타바타(운동/휴식/라운드),
 여러 개 동시 타이머(라면·계란·빨래 등 요리·주방 타이머), 제목 칸에 남은 시간.
검색어(네이버, 2027-01): 타이머 111,400 / 스톱워치 44,300 / 뽀모도로타이머 16,750 / 공부타이머 4,460 / 구글타이머 2,510 /
 타이머시계 2,390 / 주방타이머 2,260 / 타임타이머 1,730 / 온라인타이머 770 / 요리타이머 620 / 공부시계 480 / 무소음뽀모도로타이머 250."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

SUBS = [
    ('<button type="button" class="chip" data-q="60">1분</button><button type="button" class="chip" data-q="180">3분</button><button type="button" class="chip" data-q="300">5분</button><button type="button" class="chip" data-q="600">10분</button><button type="button" class="chip" data-q="900">15분</button><button type="button" class="chip" data-q="1800">30분</button><button type="button" class="chip" data-q="3600">1시간</button>', '<button type="button" class="chip" data-q="10">10초</button><button type="button" class="chip" data-q="30">30초</button><button type="button" class="chip" data-q="60">1분</button><button type="button" class="chip" data-q="90">90초</button><button type="button" class="chip" data-q="120">2분</button><button type="button" class="chip" data-q="180">3분</button><button type="button" class="chip" data-q="300">5분</button><button type="button" class="chip" data-q="600">10분</button><button type="button" class="chip" data-q="900">15분</button><button type="button" class="chip" data-q="1200">20분</button><button type="button" class="chip" data-q="1800">30분</button><button type="button" class="chip" data-q="2400">40분</button><button type="button" class="chip" data-q="2700">45분</button><button type="button" class="chip" data-q="3600">1시간</button><button type="button" class="chip" data-q="5400">90분</button><button type="button" class="chip" data-q="7200">2시간</button>'),
    ("if($('#snd').checked)beep(4);", "if($('#snd').checked)beep(4);TMX.end&&TMX.end();"),
    ('<div class="bigclock" id="tv">05:00</div>', '<div id="tmLabel" style="text-align:center;font-size:17px;font-weight:600;color:#3b3fa8;min-height:1.3em"></div><div class="bigclock" id="tv">05:00</div>'),
    # 소리 고르기·진동을 위해 beep을 바깥에서 바꿀 수 있게
    ("function beep(n){var c=ac();if(!c)return;", "window.TMX=window.TMX||{};TMX.ac=ac;function beep(n){if(TMX.beep)return TMX.beep(n);var c=ac();if(!c)return;"),
    ("function show(){$('#tv').textContent=f2(left);", "TMX.st=function(){return{left:left,total:total,run:run}};function show(){TMX.draw&&TMX.draw(left,total,run);$('#tv').textContent=f2(left);"),
]

HTML = r'''
<div class="tx">
<style>
.tx{margin-top:14px;border-top:1px dashed #dfe3ee;padding-top:10px}
.tx-h{font-size:15px;font-weight:600;margin:16px 0 8px;color:#2b2f55;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.tx-dial{display:flex;justify-content:center;margin:6px 0}
.tx-dial canvas{width:220px;height:220px}
.tx-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.tx-row select{width:auto}
.tx-card{border:1px solid #e3e6f3;border-radius:14px;padding:12px 14px;margin-top:8px}
.tx-big{font-size:42px;font-weight:600;text-align:center;letter-spacing:1px;color:#2b2f55;font-variant-numeric:tabular-nums}
.tx-ph{text-align:center;font-size:15px;color:#556;margin-bottom:2px}
.tx-ph b{font-weight:600}
.tx-ph.work b{color:#c23a3a}.tx-ph.rest b{color:#1c7c54}
.tx-dots{text-align:center;font-size:18px;letter-spacing:4px;color:#d2d5ea}
.tx-dots i{font-style:normal;color:#e0565b}
.tx-in{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.tx-in .f{margin:0}
.tx-multi{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.tx-m{background:#f6f7fc;border-radius:12px;padding:10px;text-align:center;position:relative}
.tx-m b{display:block;font-size:14px;font-weight:600;color:#2b2f55;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tx-m span{display:block;font-size:24px;font-weight:600;font-variant-numeric:tabular-nums;color:#3b3fa8;margin:2px 0}
.tx-m.done{background:#ffe9e9}.tx-m.done span{color:#c23a3a}
.tx-m .x{position:absolute;right:4px;top:2px;border:0;background:none;color:#99a;cursor:pointer;font-size:14px}
.tx-m button.go{border:1px solid #cdd1ee;background:#fff;border-radius:8px;padding:3px 10px;font-size:13px;color:#3a3f7a;cursor:pointer}
@media(max-width:560px){.tx-in{grid-template-columns:repeat(2,1fr)}.tx-multi{grid-template-columns:repeat(2,1fr)}.tx-big{font-size:36px}}
</style>
<div class="tx-row" style="justify-content:center"><input id="tmName" placeholder="타이머 이름 (예: 라면, 수학 문제 풀이)" maxlength="24" style="flex:1;min-width:180px;max-width:360px"><label class="chk"><input type="checkbox" id="tmRep">끝나면 다시 시작 (반복)</label></div>
<p class="note" style="text-align:center">특정 날짜·시간까지 남은 시간은 <a href="/calendar/dday.html">디데이 계산</a>에서 볼 수 있어요.</p>
<div class="tx-h">타임타이머 보기 <span class="note" style="font-weight:400">— 남은 시간이 빨간 원으로 줄어들어요</span></div>
<div class="tx-dial"><canvas id="txDial" width="440" height="440" aria-label="남은 시간 원형 표시"></canvas></div>
<div class="tx-h">소리·화면</div>
<div class="tx-row"><select id="txSnd" aria-label="끝날 때 소리"><option value="beep">삐삐 (기본)</option><option value="bell">딩동 종소리</option><option value="alarm">알람 (크게, 길게)</option><option value="soft">부드럽게 (도서관)</option><option value="vib">소리 없이 진동·깜빡임</option></select>
<button class="btn ghost sm" type="button" id="txTest">소리 들어 보기</button><label class="chk"><input type="checkbox" id="txWake">화면 꺼짐 막기</label></div>
<p class="note" id="txWakeSt"></p>

<div class="tx-h">뽀모도로 타이머 <span class="note" style="font-weight:400">— 집중 → 휴식을 자동으로 번갈아요</span></div>
<div class="tx-card">
<div class="tx-ph work" id="pmPh"><b>집중</b> 1번째</div><div class="tx-big" id="pmV">25:00</div><div class="tx-dots" id="pmDots"></div>
<div class="tx-in" style="margin-top:8px"><div class="f"><label for="pmW">집중(분)</label><input id="pmW" type="number" min="1" max="120" value="25"></div><div class="f"><label for="pmS">짧은 휴식</label><input id="pmS" type="number" min="1" max="60" value="5"></div><div class="f"><label for="pmL">긴 휴식</label><input id="pmL" type="number" min="1" max="90" value="15"></div><div class="f"><label for="pmN">긴 휴식 간격</label><input id="pmN" type="number" min="2" max="8" value="4"></div></div>
<div class="btns" style="justify-content:center"><button class="btn dl" type="button" id="pmGo">시작</button><button class="btn ghost" type="button" id="pmSkip">다음 단계로</button><button class="btn ghost" type="button" id="pmReset">처음부터</button></div>
<p class="note" id="pmToday" style="text-align:center"></p></div>

<div class="tx-h">인터벌·타바타 타이머 <span class="note" style="font-weight:400">— 운동·휴식을 라운드마다 반복</span></div>
<div class="tx-card">
<div class="tx-ph" id="ivPh">준비</div><div class="tx-big" id="ivV">00:20</div><p class="note" id="ivR" style="text-align:center;margin:0"></p>
<div class="tx-in" style="margin-top:8px"><div class="f"><label for="ivW">운동(초)</label><input id="ivW" type="number" min="3" value="20"></div><div class="f"><label for="ivS">휴식(초)</label><input id="ivS" type="number" min="0" value="10"></div><div class="f"><label for="ivN">라운드</label><input id="ivN" type="number" min="1" value="8"></div><div class="f"><label for="ivP">준비(초)</label><input id="ivP" type="number" min="0" value="5"></div></div>
<div class="btns" style="justify-content:center"><button class="btn dl" type="button" id="ivGo">시작</button><button class="btn ghost" type="button" id="ivReset">처음부터</button><button class="btn ghost sm" type="button" data-iv="20,10,8">타바타 20/10×8</button><button class="btn ghost sm" type="button" data-iv="40,20,10">40/20×10</button><button class="btn ghost sm" type="button" data-iv="60,30,6">플랭크 60/30×6</button></div></div>

<div class="tx-h">여러 개 동시 타이머 <span class="note" style="font-weight:400">— 요리·빨래·주차처럼 따로 돌려요</span></div>
<div class="tx-row"><input id="mtN" placeholder="이름 (예: 라면)" style="flex:1;min-width:110px"><input id="mtM" type="number" min="0" placeholder="분" style="width:70px" aria-label="분"><input id="mtS" type="number" min="0" max="59" placeholder="초" style="width:64px" aria-label="초"><button class="btn sm" type="button" id="mtAdd">추가</button></div>
<div class="tx-row" style="margin-top:6px" id="mtPre"></div>
<div class="tx-multi" id="mtList" style="margin-top:10px"></div>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$;if(!window.TMX)return;
var O=HL.store.get('tm:opt',{});
/* 소리 */
function AC(){return TMX.ac&&TMX.ac()}
function tone(f,t0,d,v,type){var c=AC();if(!c)return;var o=c.createOscillator(),g=c.createGain();o.type=type||'sine';o.frequency.value=f;o.connect(g);g.connect(c.destination);var t=c.currentTime+t0;g.gain.setValueAtTime(0.0001,t);g.gain.exponentialRampToValueAtTime(v,t+0.02);g.gain.exponentialRampToValueAtTime(0.0001,t+d);o.start(t);o.stop(t+d+0.05)}
function flash(){var b=document.body;var n=0,iv=setInterval(function(){b.style.filter=(n%2?'':'invert(1)');if(++n>5){clearInterval(iv);b.style.filter=''}},250)}
function play(kind,n){n=n||3;kind=kind||$('#txSnd').value;if(kind==='vib'){try{navigator.vibrate&&navigator.vibrate([400,200,400,200,400])}catch(e){}flash();return}
 try{navigator.vibrate&&navigator.vibrate(300)}catch(e){}
 if(kind==='bell'){for(var i=0;i<n;i++){tone(988,i*1.2,1.0,.35);tone(784,i*1.2+.45,1.1,.3)}}
 else if(kind==='alarm'){for(var j=0;j<n*4;j++){tone(1040,j*.25,.18,.5,'square')}}
 else if(kind==='soft'){for(var k=0;k<2;k++)tone(660,k*.9,.8,.12)}
 else{for(var m=0;m<n;m++)tone(880,m*.6,.45,.4)}}
TMX.beep=function(n){play(null,n)};
$('#txSnd').value=O.snd||'beep';$('#txSnd').onchange=function(){O.snd=this.value;HL.store.set('tm:opt',O)};$('#txTest').onclick=function(){play(null,2)};
/* 화면 꺼짐 막기 */
var WL=null;async function wake(on){try{if(on){if(!('wakeLock' in navigator)){$('#txWakeSt').textContent='이 브라우저는 화면 꺼짐 막기를 지원하지 않아요. 휴대폰 설정에서 화면 자동 꺼짐 시간을 늘려 주세요.';$('#txWake').checked=false;return}WL=await navigator.wakeLock.request('screen');$('#txWakeSt').textContent='이 페이지를 보고 있는 동안 화면이 꺼지지 않아요.'}else{WL&&WL.release();WL=null;$('#txWakeSt').textContent=''}}catch(e){$('#txWakeSt').textContent='화면 꺼짐 막기를 켜지 못했어요(배터리 절약 모드일 수 있어요).';$('#txWake').checked=false}}
$('#txWake').onchange=function(){wake(this.checked)};document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible'&&$('#txWake').checked&&!WL)wake(true)});
/* 타임타이머 */
var cv=$('#txDial'),cx=cv.getContext('2d');
function dial(left,total,run){var W=440,R=190;cx.clearRect(0,0,W,W);cx.save();cx.translate(W/2,W/2);
 cx.beginPath();cx.arc(0,0,R+14,0,7);cx.fillStyle='#f6f7fc';cx.fill();
 var full=Math.max(total,60),tot=total<=3600?3600:Math.ceil(total/3600)*3600,frac=Math.max(0,left)/tot;
 cx.beginPath();cx.moveTo(0,0);cx.arc(0,0,R,-Math.PI/2,-Math.PI/2+frac*Math.PI*2,false);cx.closePath();cx.fillStyle=left<=0?'#f3b5b5':'#e0565b';cx.fill();
 cx.strokeStyle='#8a8fb5';for(var i=0;i<60;i++){var a=i/60*Math.PI*2-Math.PI/2,l=i%5?8:16;cx.lineWidth=i%5?1.5:3;cx.beginPath();cx.moveTo(Math.cos(a)*(R+12),Math.sin(a)*(R+12));cx.lineTo(Math.cos(a)*(R+12-l),Math.sin(a)*(R+12-l));cx.stroke()}
 cx.fillStyle='#4a4f7a';cx.font='500 22px sans-serif';cx.textAlign='center';cx.textBaseline='middle';var step=tot/12,unit=tot<=3600?60:3600;
 for(var k=0;k<12;k++){var b=k/12*Math.PI*2-Math.PI/2;var v=Math.round(k*step/unit);cx.fillText(k===0?(tot/unit)+'':''+v,Math.cos(b)*(R-22),Math.sin(b)*(R-22))}
 cx.beginPath();cx.arc(0,0,26,0,7);cx.fillStyle='#fff';cx.fill();cx.strokeStyle='#c9cce3';cx.lineWidth=3;cx.stroke();cx.restore()}
TMX.draw=dial;
var NM=HL.store.get('tm:name','');$('#tmName').value=NM;$('#tmLabel').textContent=NM;$('#tmName').addEventListener('input',function(){$('#tmLabel').textContent=this.value;HL.store.set('tm:name',this.value)});
$('#tmRep').checked=!!O.rep;$('#tmRep').onchange=function(){O.rep=this.checked;HL.store.set('tm:opt',O)};var REPN=0;
TMX.end=function(){var nm=$('#tmName').value.trim();if(nm){try{if(window.Notification&&Notification.permission==='granted')new Notification(nm+' 끝!')}catch(e){}document.title='⏰ '+nm+' 끝!'}if($('#tmRep').checked){REPN++;setTimeout(function(){$('#tgo').click()},1500);HL.toast('반복 '+REPN+'번째 끝 · 다시 시작해요')}};var s=TMX.st();dial(s.left,s.total,s.run);
/* 뽀모도로 */
var PM={i:0,ph:'w',left:0,end:0,run:false,iv:null},PDAY=new Date().toISOString().slice(0,10),PT=HL.store.get('pm:today',{d:PDAY,n:0});if(PT.d!==PDAY)PT={d:PDAY,n:0};
['pmW','pmS','pmL','pmN'].forEach(function(k){var v=(O.pm||{})[k];if(v)$('#'+k).value=v;$('#'+k).addEventListener('input',function(){O.pm=O.pm||{};O.pm[k]=this.value;HL.store.set('tm:opt',O);if(!PM.run&&!PM.started){PM.left=dur();pshow()}})});
function dur(){var n=+$('#pmN').value||4;return (PM.ph==='w'?+$('#pmW').value:PM.ph==='s'?+$('#pmS').value:+$('#pmL').value)*60||60}
function mmss(t){t=Math.max(0,Math.ceil(t));var h=Math.floor(t/3600),m=Math.floor(t%3600/60),x=t%60;return (h?h+':'+HL.pad(m):HL.pad(m))+':'+HL.pad(x)}
function pshow(){var n=+$('#pmN').value||4;$('#pmV').textContent=mmss(PM.left);$('#pmPh').className='tx-ph '+(PM.ph==='w'?'work':'rest');$('#pmPh').innerHTML=PM.ph==='w'?'<b>집중</b> '+(PM.i+1)+'번째':'<b>'+(PM.ph==='l'?'긴 휴식':'짧은 휴식')+'</b>';
 var d='';for(var k=0;k<n;k++)d+=k<PM.i%n||(PM.ph!=='w'&&k===PM.i%n)?'<i>●</i>':'●';$('#pmDots').innerHTML=d;$('#pmToday').textContent='오늘 집중 '+PT.n+'번 · 약 '+Math.round(PT.n*(+$('#pmW').value||25)/6)/10+'시간';
 if(PM.run)document.title=mmss(PM.left)+(PM.ph==='w'?' 🍅 집중':' ☕ 휴식')}
function pnext(auto){var n=+$('#pmN').value||4;if(PM.ph==='w'){if(auto){PT.n++;HL.store.set('pm:today',PT)}PM.ph=((PM.i+1)%n===0)?'l':'s'}else{PM.ph='w';PM.i++}PM.left=dur();if(PM.run)PM.end=Date.now()+PM.left*1000;pshow()}
function ptick(){PM.left=(PM.end-Date.now())/1000;if(PM.left<=0){play(null,PM.ph==='w'?3:2);try{if(window.Notification&&Notification.permission==='granted')new Notification(PM.ph==='w'?'집중 끝! 쉬는 시간이에요':'휴식 끝! 다시 집중해요')}catch(e){}pnext(true);return}pshow()}
$('#pmGo').onclick=function(){AC();if(PM.run){PM.run=false;clearInterval(PM.iv);this.textContent='계속';return}if(!PM.started){PM.left=dur();PM.started=1}PM.end=Date.now()+PM.left*1000;PM.run=true;this.textContent='일시정지';PM.iv=setInterval(ptick,250);ptick();try{if(window.Notification&&Notification.permission==='default')Notification.requestPermission()}catch(e){}};
$('#pmSkip').onclick=function(){pnext(false)};
$('#pmReset').onclick=function(){PM.run=false;clearInterval(PM.iv);PM.i=0;PM.ph='w';PM.started=0;PM.left=dur();$('#pmGo').textContent='시작';pshow()};
PM.left=dur();pshow();
/* 인터벌 */
var IV={run:false,seq:[],k:0,end:0,left:0,iv:null};
function build(){var W=+$('#ivW').value||20,S=+$('#ivS').value||0,N=+$('#ivN').value||1,P=+$('#ivP').value||0,q=[];if(P)q.push(['준비',P,0]);for(var r=1;r<=N;r++){q.push(['운동',W,r]);if(S&&r<N)q.push(['휴식',S,r])}return q}
function ishow(){var q=IV.seq[IV.k]||['준비',+$('#ivW').value||20,0];$('#ivPh').className='tx-ph '+(q[0]==='운동'?'work':q[0]==='휴식'?'rest':'');$('#ivPh').innerHTML='<b>'+q[0]+'</b>';$('#ivV').textContent=mmss(IV.run||IV.left?IV.left:q[1]);var N=+$('#ivN').value||1;$('#ivR').textContent=q[2]?'라운드 '+q[2]+' / '+N:'총 '+N+'라운드 · 약 '+mmss(build().reduce(function(a,b){return a+b[1]},0))}
function itick(){IV.left=(IV.end-Date.now())/1000;var l=Math.ceil(IV.left);if(l<=3&&l>0&&l!==IV.cd){IV.cd=l;tone(660,0,.12,.25)}if(IV.left<=0){IV.k++;if(IV.k>=IV.seq.length){IV.run=false;clearInterval(IV.iv);IV.left=0;$('#ivGo').textContent='시작';$('#ivPh').innerHTML='<b>끝! 수고했어요</b>';$('#ivV').textContent='00:00';play(null,3);return}var q=IV.seq[IV.k];tone(q[0]==='운동'?1046:523,0,.35,.4);IV.left=q[1];IV.end=Date.now()+q[1]*1000}ishow()}
$('#ivGo').onclick=function(){AC();if(IV.run){IV.run=false;clearInterval(IV.iv);this.textContent='계속';return}if(!IV.seq.length||IV.k>=IV.seq.length){IV.seq=build();IV.k=0;IV.left=IV.seq[0][1]}IV.end=Date.now()+IV.left*1000;IV.run=true;this.textContent='일시정지';tone(1046,0,.3,.4);IV.iv=setInterval(itick,100);ishow()};
$('#ivReset').onclick=function(){IV.run=false;clearInterval(IV.iv);IV.seq=[];IV.k=0;IV.left=0;$('#ivGo').textContent='시작';ishow()};
HL.$$('[data-iv]').forEach(function(b){b.onclick=function(){var v=b.dataset.iv.split(',');$('#ivW').value=v[0];$('#ivS').value=v[1];$('#ivN').value=v[2];$('#ivReset').click()}});
['ivW','ivS','ivN','ivP'].forEach(function(k){$('#'+k).addEventListener('input',function(){if(!IV.run){IV.seq=[];IV.k=0;IV.left=0;ishow()}})});ishow();
/* 여러 개 타이머 */
var MT=HL.store.get('tm:multi',[]),MP=[['라면',4,0],['반숙 계란',7,0],['완숙 계란',11,0],['파스타',9,0],['빨래 헹굼',20,0],['양치',3,0],['주차',60,0],['낮잠',20,0]];
$('#mtPre').innerHTML=MP.map(function(p,i){return'<button class="btn ghost sm" type="button" data-mp="'+i+'">'+p[0]+' '+p[1]+'분</button>'}).join('');
function madd(n,sec){MT.push({n:n||'타이머',t:sec,end:0,left:sec,run:false});msave();mdraw()}
function msave(){HL.store.set('tm:multi',MT.map(function(m){return{n:m.n,t:m.t,end:m.end,left:m.left,run:m.run}}))}
$('#mtAdd').onclick=function(){var sec=(+$('#mtM').value||0)*60+(+$('#mtS').value||0);if(!sec){HL.toast('분이나 초를 넣어 주세요');return}if(MT.length>=12){HL.toast('12개까지 만들 수 있어요');return}madd($('#mtN').value.trim().slice(0,12),sec);$('#mtN').value='';$('#mtM').value='';$('#mtS').value=''};
$('#mtPre').onclick=function(e){var b=e.target.closest('[data-mp]');if(!b||MT.length>=12)return;var p=MP[+b.dataset.mp];madd(p[0],p[1]*60+p[2]);var m=MT[MT.length-1];m.run=true;m.end=Date.now()+m.t*1000;AC();msave()};
function mdraw(){$('#mtList').innerHTML=MT.length?MT.map(function(m,i){var l=m.run?Math.max(0,(m.end-Date.now())/1000):m.left;return'<div class="tx-m'+(l<=0?' done':'')+'" data-i="'+i+'"><button class="x" type="button" data-x="'+i+'" aria-label="'+HL.esc(m.n)+' 지우기">✕</button><b>'+HL.esc(m.n)+'</b><span>'+mmss(l)+'</span><button class="go" type="button" data-g="'+i+'">'+(l<=0?'다시':m.run?'멈춤':'시작')+'</button></div>'}).join(''):'<p class="note" style="grid-column:1/-1;margin:0">위에서 이름과 시간을 넣거나, 버튼을 누르면 바로 시작해요.</p>'}
$('#mtList').onclick=function(e){var x=e.target.closest('[data-x]'),g=e.target.closest('[data-g]');if(x){MT.splice(+x.dataset.x,1);msave();mdraw();return}if(!g)return;AC();var m=MT[+g.dataset.g],l=m.run?(m.end-Date.now())/1000:m.left;
 if(l<=0){m.left=m.t;m.run=true;m.end=Date.now()+m.t*1000;m.rang=0}else if(m.run){m.left=l;m.run=false}else{m.run=true;m.end=Date.now()+m.left*1000}msave();mdraw()};
setInterval(function(){var ch=false;MT.forEach(function(m){if(m.run&&m.end<=Date.now()&&!m.rang){m.rang=1;m.left=0;m.run=false;ch=true;play(null,3);HL.toast('⏰ '+m.n+' 끝!');try{if(window.Notification&&Notification.permission==='granted')new Notification(m.n+' 타이머가 끝났어요')}catch(e){}}});if(ch)msave();if(MT.some(function(m){return m.run})||ch)mdraw()},250);
mdraw();
})();
</script>'''

BODY = [
('타이머 바로 쓰기 — 버튼 한 번이면 시작',
 '<p>위쪽 ‘1분·3분·5분·10분·15분·30분·1시간’ 버튼을 누르면 시간이 바로 맞춰지고, ‘시작’을 누르면 돌아가요. 원하는 시간은 시·분·초 칸에 직접 넣으면 돼요. 키보드 스페이스바로 시작·일시정지를 할 수 있고, 남은 시간은 브라우저 탭 제목에도 표시돼서 다른 탭에서 일하면서도 확인할 수 있어요.</p>'
 '<p>끝나면 고른 소리(삐삐·딩동 종소리·알람·부드럽게·진동)가 울리고, 알림을 허용했다면 다른 창을 보고 있어도 알림이 떠요. 타이머는 컴퓨터 시계를 기준으로 남은 시간을 다시 계산하기 때문에, 탭을 오래 두거나 다른 창을 봐도 시간이 밀리지 않아요.</p>'),
('타임타이머처럼 보기 — 남은 시간을 눈으로',
 '<p>‘타임타이머 보기’는 남은 시간을 빨간 원으로 보여 줘요. 시간이 지날수록 빨간 부분이 시계 방향 반대로 줄어들어서, 숫자를 읽지 않아도 얼마나 남았는지 한눈에 알 수 있어요. 시험 감독, 발표 시간 관리, 아이 숙제·양치 시간처럼 “얼마나 남았는지 같이 보는” 상황에 특히 좋아요. 1시간 이하는 60분 눈금, 그보다 길면 시간 단위 눈금으로 바뀌어요.</p>'
 '<p>교실이나 회의실에서는 ‘전체 화면’을 누르고 TV나 모니터에 띄워 보세요. 휴대폰을 거치대에 세워 두고 쓸 때는 ‘화면 꺼짐 막기’를 켜면 화면이 자동으로 꺼지지 않아요.</p>'),
('뽀모도로 타이머로 공부하는 법',
 '<p>뽀모도로 기법은 25분 집중하고 5분 쉬는 것을 한 세트로, 네 세트마다 15~30분 길게 쉬는 공부·업무 방법이에요. 짧게 끊어서 집중하면 지루함이 덜하고, 쉬는 시간이 정해져 있어 딴짓이 줄어요. ‘뽀모도로 타이머’에서 ‘시작’만 누르면 집중 → 짧은 휴식 → 집중…이 자동으로 이어지고, 네 번째 집중이 끝나면 긴 휴식으로 넘어가요.</p>'
 '<ul><li>집중·휴식 시간은 바꿀 수 있어요. 처음에는 25/5, 익숙해지면 50/10으로 늘리는 사람도 많아요.</li>'
 '<li>빨간 점(●)이 이번 세트에서 끝낸 집중 횟수예요. 아래에 오늘 집중한 횟수와 시간이 쌓여요(자정에 새로 시작).</li>'
 '<li>도서관·독서실에서는 소리를 ‘부드럽게’나 ‘진동·깜빡임’으로 바꾸면 무소음에 가깝게 쓸 수 있어요.</li>'
 '<li>집중이 깨지면 ‘다음 단계로’로 휴식에 먼저 들어가도 돼요. 그 세트는 횟수에 세지 않아요.</li></ul>'),
('인터벌·타바타 타이머',
 '<p>홈트레이닝이나 러닝 인터벌처럼 ‘운동 몇 초 → 휴식 몇 초’를 여러 번 반복할 때 쓰는 타이머예요. 타바타는 20초 전력 운동 + 10초 휴식을 8라운드(총 4분) 반복하는 방식이고, 버튼 하나로 맞출 수 있어요. 운동·휴식으로 바뀔 때마다 높은음·낮은음이 울리고, 바뀌기 3초 전부터 ‘삑삑삑’ 카운트다운 소리가 나서 화면을 안 봐도 돼요.</p>'
 '<p>준비 시간(기본 5초)은 시작 버튼을 누르고 자세를 잡을 여유예요. 운동 시간·휴식 시간·라운드를 바꾸면 전체 걸리는 시간이 바로 계산돼요. 플랭크 60초/30초 휴식 6세트, 줄넘기 40초/20초 10세트처럼 자주 쓰는 조합도 버튼으로 준비돼 있어요.</p>'),
('여러 개 동시 타이머 — 요리·주방 타이머',
 '<p>라면은 4분, 계란은 7분, 파스타는 9분처럼 여러 가지를 동시에 잴 때는 ‘여러 개 동시 타이머’를 쓰세요. ‘라면 4분’ 같은 버튼을 누르면 바로 돌아가고, 이름과 시간을 넣어 원하는 타이머를 12개까지 만들 수 있어요. 끝난 타이머는 빨갛게 바뀌고 소리와 함께 알려 줘요. 새로고침해도 남은 시간이 이어져요.</p>'
 '<p>주방 타이머가 없을 때 휴대폰이나 태블릿으로 바로 쓰기 좋고, 빨래 헹굼, 주차 시간, 아이 낮잠, 약 먹을 시간처럼 생활 속 시간을 따로따로 관리할 때도 편해요.</p>'),
('스톱워치 쓰는 법 — 랩 기록',
 '<p>‘스톱워치’ 탭에서 시작을 누르면 100분의 1초 단위로 시간을 재요. ‘랩’을 누르면 그 구간 시간과 누적 시간이 표에 쌓이고, 랩이 3개 이상이면 가장 빠른 구간은 파란색, 가장 느린 구간은 빨간색으로 표시돼요. ‘랩 기록 복사’를 누르면 엑셀이나 메모장에 그대로 붙여 넣을 수 있는 형태로 복사돼요. 달리기 구간 기록, 발표 리허설 시간, 작업 시간 측정에 쓰세요.</p>'),
('수업·시험·회의에서 쓰는 타이머',
 '<ul><li><b>시험 감독</b> — 시험 시간을 맞추고 전체 화면 + 타임타이머 보기로 띄우면 학생들이 남은 시간을 한눈에 봐요. 종료 5분 전 알림이 필요하면 여러 개 동시 타이머에 ‘5분 전’ 타이머를 따로 하나 더 만들어 두세요.</li>'
 '<li><b>발표·스피치 연습</b> — 발표 제한 시간을 타이머로, 실제 걸린 시간은 스톱워치 랩으로 재면 파트별 시간을 나눠 볼 수 있어요.</li>'
 '<li><b>회의 시간 관리</b> — 안건마다 10분·15분 타이머를 돌리면 회의가 늘어지지 않아요. 소리는 ‘부드럽게’가 회의실에 어울려요.</li>'
 '<li><b>아이 생활 습관</b> — 양치 3분, 정리 정돈 10분, 게임 30분처럼 약속한 시간을 타임타이머로 보여 주면 “언제 끝나?” 질문이 줄어요.</li>'
 '<li><b>수업 활동</b> — 모둠 토의 7분, 발표 준비 5분처럼 활동마다 타이머를 돌리고, 인터벌 타이머로 ‘활동 5분 → 정리 1분’을 반복할 수도 있어요.</li></ul>'),
('공부 타이머·스터디 타이머로 집중 시간 늘리기',
 '<p>공부 시간을 재는 가장 쉬운 방법은 타이머를 켜고 그 시간만큼은 휴대폰 알림을 보지 않는 거예요. 처음부터 길게 잡으면 금방 지치니, 25분 뽀모도로부터 시작해 익숙해지면 40분, 50분으로 늘려 보세요. 휴식 시간에는 자리에서 일어나 물을 마시거나 스트레칭을 하고, SNS나 영상은 휴식이 길어지기 쉬우니 피하는 게 좋아요.</p>'
 '<p>하루 목표를 ‘몇 시간 공부’ 대신 ‘뽀모도로 8번’처럼 횟수로 정하면 달성 여부가 분명해져요. 오늘 집중한 횟수는 뽀모도로 칸 아래에 쌓이니, 저녁에 확인하면서 내일 목표를 정해 보세요. 스톱워치로 과목별 공부 시간을 재고 랩 기록을 복사해 공부 기록표(엑셀·노션)에 붙여 넣는 방법도 있어요.</p>'),
('끝날 때 알림 제대로 받는 법',
 '<ol><li><b>소리 고르기</b> — ‘소리 들어 보기’로 미리 들어 보고 상황에 맞게 골라요. 시끄러운 주방은 ‘알람’, 사무실은 ‘딩동 종소리’, 도서관은 ‘부드럽게’나 ‘진동·깜빡임’이 좋아요.</li>'
 '<li><b>알림 허용</b> — 처음 시작할 때 브라우저가 알림을 물어보면 ‘허용’을 누르세요. 다른 탭이나 프로그램을 보고 있어도 화면 구석에 ‘타이머가 끝났어요’ 알림이 떠요.</li>'
 '<li><b>한 번 화면 누르기</b> — 휴대폰 브라우저는 사용자가 한 번이라도 화면을 눌러야 소리를 낼 수 있어요. 시작 버튼을 누르는 것으로 충분해요.</li>'
 '<li><b>화면 켜 두기</b> — 휴대폰은 화면이 꺼지면 소리가 늦게 나거나 안 날 수 있어요. ‘화면 꺼짐 막기’를 켜거나 충전기에 꽂아 두세요.</li></ol>'),
('초 단위 타이머와 반복 타이머',
 '<p>10초·30초·90초처럼 짧은 타이머는 발표 연습, 양치, 스트레칭, 운동 세트 사이 휴식에 많이 써요. 위쪽 버튼에 10초부터 2시간까지 자주 쓰는 시간을 모두 넣어 두었어요. ‘끝나면 다시 시작(반복)’을 켜면 시간이 끝날 때마다 소리가 나고 1.5초 뒤 같은 시간으로 다시 돌아가서, 30분마다 자세 바꾸기, 1시간마다 물 마시기처럼 정해진 간격 알림으로 쓸 수 있어요.</p>'
 '<p>‘타이머 이름’을 적어 두면 시계 위에 크게 보이고, 끝났을 때 탭 제목과 알림에도 이름이 나와서 여러 창을 띄워 둔 상태에서도 무엇이 끝났는지 바로 알 수 있어요. 특정 날짜·시각까지 남은 시간(예: 시험일, 전역일)은 디데이 계산 도구가 더 편해요.</p>'),
('구글 타이머·네이버 타이머와 비교',
 '<p>검색창에서 바로 뜨는 구글·네이버 타이머는 간단하지만, 검색 결과 페이지를 벗어나면 꺼지고 뽀모도로·인터벌·여러 개 동시 타이머는 없어요. 이 페이지는 북마크나 홈 화면에 추가해 두면 앱처럼 바로 열리고, 설정한 소리·뽀모도로 시간·여러 개 타이머가 저장돼요. 회원가입이나 설치 없이 PC와 휴대폰 어디서나 같은 기능을 쓸 수 있어요.</p>'),
]

FAQ = [
('휴대폰 화면이 꺼지면 타이머가 멈춰요', '‘화면 꺼짐 막기’를 켜면 이 페이지를 보는 동안 화면이 꺼지지 않아요. 지원하지 않는 브라우저라면 휴대폰 설정에서 화면 자동 꺼짐 시간을 늘려 주세요. 화면이 꺼져도 시간 계산은 이어지고, 다시 켜면 남은 시간이 맞게 나와요.'),
('뽀모도로 시간을 바꿀 수 있나요?', '집중·짧은 휴식·긴 휴식 시간과 긴 휴식 간격을 직접 바꿀 수 있고, 바꾼 값은 저장돼요.'),
('무소음 타이머로 쓸 수 있나요?', '소리를 ‘소리 없이 진동·깜빡임’으로 고르면 휴대폰은 진동, PC는 화면이 몇 번 깜빡여서 알려 줘요. 도서관·독서실에서 쓰기 좋아요.'),
('타바타는 몇 분이에요?', '기본 타바타는 20초 운동 + 10초 휴식 × 8라운드로 약 4분이에요. 이 타이머는 마지막 라운드 뒤 휴식을 빼고 준비 5초를 더해 3분 55초로 계산해요.'),
('타이머를 여러 개 동시에 켤 수 있나요?', '‘여러 개 동시 타이머’에서 12개까지 따로 돌릴 수 있어요. 위쪽 기본 타이머, 뽀모도로, 인터벌도 각각 동시에 쓸 수 있어요.'),
('소리가 작아요', '기기 볼륨을 확인하고, 소리를 ‘알람(크게, 길게)’으로 바꿔 보세요. 아이폰은 무음 스위치가 켜져 있으면 소리가 안 날 수 있어요.'),
('공부 시간 기록이 남나요?', '뽀모도로 아래에 오늘 집중한 횟수와 대략적인 시간이 남아요. 날짜가 바뀌면 새로 시작하고, 이 기기에만 저장돼요.'),
('타임타이머가 뭐예요?', '남은 시간을 빨간 원판 넓이로 보여 주는 시계예요. 숫자를 읽기 어려운 아이나, 여러 사람이 함께 남은 시간을 볼 때 좋아요.'),
('구글 타임타이머와 같은 기능이 있나요?', '‘타임타이머 보기’가 남은 시간을 빨간 원으로 보여 주는 같은 방식이에요. 기본 타이머를 시작하면 원이 함께 줄어들고, 전체 화면으로 크게 띄울 수 있어요.'),
('브라우저를 닫아도 타이머가 돌아가나요?', '창이나 탭을 닫으면 멈춰요. 다른 탭으로 옮기거나 창을 내려 두는 것은 괜찮고, 여러 개 동시 타이머는 새로고침해도 남은 시간이 이어져요.'),
]

H2 = '타이머 더 알아보기 — 뽀모도로·타바타·타임타이머·주방 타이머'

if __name__ == '__main__':
    print(boost('calendar/timer.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
