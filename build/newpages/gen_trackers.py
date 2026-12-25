# -*- coding: utf-8 -*-
"""홍라이프 도구 — 인터랙티브 트래커 4종 (기분/단식/감사/수면)
localStorage 자동저장 + 연속일 스트릭 + 차트. 사이트 템플릿(gen_hwp_tools.page) 사용."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

SEC = ('생활·행정', '/life/')

TKCSS = """<style>
.tk{--b:#2563EB;--bg:#F6F8FB;--line:#E5E8EC;--ink:#1F2430;--sub:#5B6475}
.tk,.tk *{box-sizing:border-box}
.tk-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px;margin:12px 0}
.tk-card h2.tk-h{font-size:17px;margin:0 0 10px}
.tk-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.tk-faces{display:flex;gap:6px}
.tk-face{flex:1;border:1px solid var(--line);background:#fff;border-radius:14px;padding:10px 4px;font-size:30px;cursor:pointer;text-align:center;transition:.15s;line-height:1.1}
.tk-face small{display:block;font-size:11px;color:var(--sub);margin-top:4px;font-weight:700}
.tk-face[aria-pressed=true]{transform:translateY(-2px);box-shadow:0 5px 14px rgba(0,0,0,.14)}
.tk-chip{border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:7px 13px;font-size:14px;font-weight:700;cursor:pointer;font-family:inherit}
.tk-chip[aria-pressed=true]{background:var(--b);border-color:var(--b);color:#fff}
.tk-btn{border:0;background:var(--b);color:#fff;border-radius:12px;padding:12px 18px;font-size:15px;font-weight:800;cursor:pointer;font-family:inherit}
.tk-btn:disabled{opacity:.5;cursor:default}
.tk-btn.gh{background:#fff;color:var(--ink);border:1px solid var(--line)}
.tk-btn.rd{background:#EF4444}
.tk-in,.tk-ta{width:100%;border:1px solid var(--line);border-radius:12px;padding:11px 13px;font-size:15px;font-family:inherit;background:#fff}
.tk-ta{min-height:60px;resize:vertical}
.tk-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(88px,1fr));gap:10px;margin:2px 0}
.tk-stat{background:var(--bg);border-radius:12px;padding:12px 8px;text-align:center}
.tk-stat b{display:block;font-size:22px;color:var(--ink);line-height:1.15}
.tk-stat span{font-size:12px;color:var(--sub)}
.tk-grid7{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;margin-top:8px}
.tk-cell{aspect-ratio:1;border-radius:6px;background:#EEF1F4;display:flex;align-items:center;justify-content:center;font-size:15px}
.tk-ring{display:block;margin:4px auto}
.tk-log{list-style:none;padding:0;margin:8px 0 0;max-height:300px;overflow:auto}
.tk-log li{display:flex;justify-content:space-between;gap:8px;padding:9px 2px;border-bottom:1px solid var(--line);font-size:14px;color:var(--ink)}
.tk-log li:last-child{border-bottom:0}
.tk-sub{color:var(--sub);font-size:13px}
.tk-bars{display:flex;align-items:flex-end;gap:3px;height:120px;margin-top:10px}
.tk-bars>div{flex:1;border-radius:4px 4px 0 0;min-height:2px;background:var(--b)}
.tk-lbl{display:flex;gap:3px;margin-top:4px}
.tk-lbl>span{flex:1;text-align:center;font-size:10px;color:var(--sub)}
.tk-toast{position:fixed;left:50%;bottom:28px;transform:translateX(-50%) translateY(20px);background:#1F2430;color:#fff;padding:11px 18px;border-radius:999px;font-size:14px;font-weight:700;opacity:0;pointer-events:none;transition:.25s;z-index:60}
.tk-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
.tk-phase{text-align:center;font-weight:800;font-size:15px;margin-top:4px}
.tk-note{font-size:13px;color:var(--sub);margin-top:6px}
.tk-gift{background:var(--bg);border-radius:12px;padding:14px;font-size:15px;line-height:1.6}
</style>"""

JSLIB = r"""
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var LS={g:function(k,d){try{var v=JSON.parse(localStorage.getItem(k));return v==null?d:v}catch(e){return d}},s:function(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
function pad(n){return (n<10?'0':'')+n}
function iso(d){d=d||new Date();return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())}
function addDays(s,n){var d=new Date(s+'T00:00:00');d.setDate(d.getDate()+n);return iso(d)}
function streak(dates){var set={};dates.forEach(function(x){set[x]=1});var n=0,c=iso();if(!set[c])c=addDays(c,-1);while(set[c]){n++;c=addDays(c,-1)}return n}
function dl(name,text){var b=new Blob([String.fromCharCode(0xFEFF)+text],{type:'text/csv;charset=utf-8'});var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();a.remove()}
function toast(m){var t=$('#tkt');if(!t){t=document.createElement('div');t.id='tkt';t.className='tk-toast';document.body.appendChild(t)}t.textContent=m;t.classList.add('on');clearTimeout(t._);t._=setTimeout(function(){t.classList.remove('on')},1900)}
function kdate(s){var d=new Date(s+'T00:00:00');return (d.getMonth()+1)+'/'+d.getDate()}
"""

# ─────────────────────────────────────────── 1) 기분 일기
MOOD_HTML = TKCSS + """
<div class="tk" id="tk">
 <div class="tk-card">
  <h2 class="tk-h">오늘 기분은 어땠나요?</h2>
  <div class="tk-faces" id="mFaces"></div>
  <div class="tk-row" id="mTags" style="margin-top:12px"></div>
  <textarea class="tk-ta" id="mNote" placeholder="한 줄 메모 (선택) — 무슨 일이 있었나요?" style="margin-top:12px"></textarea>
  <div class="tk-row" style="margin-top:12px">
   <button class="tk-btn" id="mSave">오늘 기분 저장</button>
   <span class="tk-sub" id="mToday"></span>
  </div>
 </div>
 <div class="tk-card">
  <h2 class="tk-h">내 기분 흐름</h2>
  <div class="tk-stats" id="mStats"></div>
  <p class="tk-sub" style="margin:14px 0 2px">최근 35일</p>
  <div class="tk-grid7" id="mGrid"></div>
  <div class="tk-row" style="margin-top:14px">
   <button class="tk-btn gh" id="mCsv">CSV 내보내기</button>
   <button class="tk-btn gh" id="mClr">전체 지우기</button>
  </div>
 </div>
</div>"""

MOOD_JS = JSLIB + r"""
(function(){
var K='hl_mood_v1';
var M=[{v:1,e:'😣',l:'아주 나쁨',c:'#EF4444'},{v:2,e:'😕',l:'나쁨',c:'#F97316'},{v:3,e:'😐',l:'보통',c:'#EAB308'},{v:4,e:'🙂',l:'좋음',c:'#84CC16'},{v:5,e:'😄',l:'아주 좋음',c:'#22C55E'}];
var TAGS=['수면','운동','일/공부','사람','건강','날씨','휴식','돈'];
var data=LS.g(K,{}),sel=0,tags={};
var faces=$('#mFaces');M.forEach(function(m){var b=document.createElement('button');b.className='tk-face';b.setAttribute('aria-pressed','false');b.innerHTML=m.e+'<small>'+m.l+'</small>';b.onclick=function(){sel=m.v;$$('.tk-face',faces).forEach(function(x,i){x.setAttribute('aria-pressed',M[i].v===sel?'true':'false')})};faces.appendChild(b)});
var tw=$('#mTags');TAGS.forEach(function(t){var b=document.createElement('button');b.className='tk-chip';b.textContent=t;b.setAttribute('aria-pressed','false');b.onclick=function(){tags[t]=!tags[t];b.setAttribute('aria-pressed',tags[t]?'true':'false')};tw.appendChild(b)});
var td=iso(),cur=data[td];
if(cur){sel=cur.v;$$('.tk-face',faces).forEach(function(x,i){x.setAttribute('aria-pressed',M[i].v===sel?'true':'false')});$('#mNote').value=cur.note||'';(cur.tags||[]).forEach(function(t){tags[t]=true});$$('.tk-chip',tw).forEach(function(b){b.setAttribute('aria-pressed',tags[b.textContent]?'true':'false')});$('#mToday').textContent='오늘 기록을 수정하는 중';}
$('#mSave').onclick=function(){if(!sel){toast('기분을 먼저 골라 주세요');return}var tl=[];for(var k in tags)if(tags[k])tl.push(k);data[iso()]={v:sel,note:$('#mNote').value.trim(),tags:tl};LS.s(K,data);render();toast('저장했어요 ✓')};
$('#mCsv').onclick=function(){var r=['날짜,기분(1-5),기분,메모,태그'];Object.keys(data).sort().forEach(function(d){var o=data[d];r.push([d,o.v,M[o.v-1].l,'"'+(o.note||'').replace(/"/g,'""')+'"',(o.tags||[]).join(' ')].join(','))});dl('기분일기.csv',r.join('\n'))};
$('#mClr').onclick=function(){if(confirm('모든 기분 기록을 지울까요? 되돌릴 수 없어요.')){data={};LS.s(K,data);render();toast('지웠어요')}};
function render(){
 var keys=Object.keys(data);var st=$('#mStats');
 var avg=keys.length?(keys.reduce(function(a,d){return a+data[d].v},0)/keys.length):0;
 var mon=iso().slice(0,7),mc=keys.filter(function(d){return d.slice(0,7)===mon}).length;
 st.innerHTML='<div class="tk-stat"><b>'+streak(keys)+'일</b><span>연속 기록</span></div>'+
  '<div class="tk-stat"><b>'+(avg?avg.toFixed(1):'–')+'</b><span>평균 기분</span></div>'+
  '<div class="tk-stat"><b>'+mc+'일</b><span>이번 달</span></div>'+
  '<div class="tk-stat"><b>'+keys.length+'일</b><span>전체</span></div>';
 var g=$('#mGrid');g.innerHTML='';var base=iso();for(var i=34;i>=0;i--){var d=addDays(base,-i);var o=data[d];var c=document.createElement('div');c.className='tk-cell';if(o){c.style.background=M[o.v-1].c;c.style.color='#fff';c.textContent=M[o.v-1].e;c.title=kdate(d)+' · '+M[o.v-1].l}else{c.title=kdate(d)}g.appendChild(c)}
}
render();
})();"""

# ─────────────────────────────────────────── 2) 간헐적 단식 타이머
FAST_HTML = TKCSS + """
<div class="tk" id="tk">
 <div class="tk-card">
  <h2 class="tk-h">단식 목표 고르기</h2>
  <div class="tk-row" id="fProto"></div>
  <div class="tk-row" id="fCustom" style="margin-top:10px;display:none">
   <label class="tk-sub">단식 시간(시간)</label>
   <input class="tk-in" id="fHrs" type="number" min="1" max="48" value="14" style="width:110px">
  </div>
 </div>
 <div class="tk-card" style="text-align:center">
  <svg class="tk-ring" id="fRing" width="220" height="220" viewBox="0 0 220 220" aria-hidden="true">
   <circle cx="110" cy="110" r="96" fill="none" stroke="#EEF1F4" stroke-width="16"></circle>
   <circle id="fArc" cx="110" cy="110" r="96" fill="none" stroke="#2563EB" stroke-width="16" stroke-linecap="round"
     transform="rotate(-90 110 110)" stroke-dasharray="603" stroke-dashoffset="603"></circle>
   <text id="fBig" x="110" y="104" text-anchor="middle" font-size="34" font-weight="800" fill="#1F2430">00:00:00</text>
   <text id="fSmall" x="110" y="134" text-anchor="middle" font-size="13" fill="#5B6475">시작 전</text>
  </svg>
  <div class="tk-phase" id="fPhase"></div>
  <div class="tk-row" style="justify-content:center;margin-top:12px">
   <button class="tk-btn" id="fStart">단식 시작</button>
   <button class="tk-btn rd" id="fStop" style="display:none">단식 종료</button>
  </div>
  <p class="tk-note" id="fGoal"></p>
 </div>
 <div class="tk-card">
  <h2 class="tk-h">기록</h2>
  <div class="tk-stats" id="fStats"></div>
  <p class="tk-sub" style="margin:14px 0 0">최근 10회 단식 시간</p>
  <div class="tk-bars" id="fBars"></div>
  <ul class="tk-log" id="fLog"></ul>
  <div class="tk-row" style="margin-top:12px"><button class="tk-btn gh" id="fCsv">CSV 내보내기</button></div>
 </div>
</div>"""

FAST_JS = JSLIB + r"""
(function(){
var K='hl_fast_v1';
var P=[{k:'16:8',h:16},{k:'18:6',h:18},{k:'20:4',h:20},{k:'OMAD 23:1',h:23},{k:'직접',h:0}];
var db=LS.g(K,{active:null,goalH:16,logs:[]}),tick=null;
var pr=$('#fProto');P.forEach(function(p){var b=document.createElement('button');b.className='tk-chip';b.textContent=p.k;b.setAttribute('aria-pressed',(db.goalH===p.h&&p.h)?'true':'false');b.onclick=function(){$$('.tk-chip',pr).forEach(function(x){x.setAttribute('aria-pressed','false')});b.setAttribute('aria-pressed','true');if(p.h===0){$('#fCustom').style.display='flex';db.goalH=+$('#fHrs').value||14}else{$('#fCustom').style.display='none';db.goalH=p.h}LS.s(K,db);paint()};pr.appendChild(b)});
$('#fHrs').oninput=function(){db.goalH=+this.value||14;LS.s(K,db);paint()};
function phase(h){if(h<4)return['소화 중','#F97316'];if(h<8)return['혈당 안정','#EAB308'];if(h<12)return['지방 연소 시작','#84CC16'];if(h<16)return['지방 연소 활발','#22C55E'];if(h<18)return['케토시스 진입','#14B8A6'];return['오토파지(자가포식) 구간','#2563EB']}
function fmt(ms){var s=Math.floor(ms/1000),h=Math.floor(s/3600),m=Math.floor(s%3600/60);return pad(h)+':'+pad(m)+':'+pad(s%60)}
function paint(){
 var arc=$('#fArc'),C=603;
 if(db.active){
  var el=Date.now()-db.active.start,goalMs=db.active.goalH*3600000,p=Math.min(el/goalMs,1),hrs=el/3600000;
  $('#fBig').textContent=fmt(el);
  $('#fSmall').textContent='목표 '+db.active.goalH+'시간 · '+Math.round(p*100)+'%';
  arc.setAttribute('stroke-dashoffset',C*(1-p));var ph=phase(hrs);arc.setAttribute('stroke',ph[1]);
  $('#fPhase').textContent=ph[0];$('#fPhase').style.color=ph[1];
  var rem=goalMs-el;$('#fGoal').textContent=rem>0?('목표까지 '+fmt(rem)+' 남음'):('목표 달성! +'+fmt(-rem)+' 추가 단식 중 🎉');
  $('#fStart').style.display='none';$('#fStop').style.display='inline-block';
 }else{
  $('#fBig').textContent='00:00:00';$('#fSmall').textContent='시작 전';arc.setAttribute('stroke-dashoffset',C);arc.setAttribute('stroke','#2563EB');
  $('#fPhase').textContent='';$('#fGoal').textContent='목표 '+db.goalH+'시간 단식';
  $('#fStart').style.display='inline-block';$('#fStop').style.display='none';
 }
 var logs=db.logs,st=$('#fStats');
 var done=logs.filter(function(l){return l.dur>=l.goalH*3600000}).length;
 var last7=logs.slice(-7),avg=last7.length?(last7.reduce(function(a,l){return a+l.dur},0)/last7.length/3600000):0;
 var days=logs.map(function(l){return iso(new Date(l.end))});
 st.innerHTML='<div class="tk-stat"><b>'+streak(days)+'일</b><span>연속</span></div>'+
  '<div class="tk-stat"><b>'+logs.length+'회</b><span>총 단식</span></div>'+
  '<div class="tk-stat"><b>'+done+'회</b><span>목표 달성</span></div>'+
  '<div class="tk-stat"><b>'+(avg?avg.toFixed(1):'–')+'h</b><span>최근 평균</span></div>';
 var recent=logs.slice(-10),mx=Math.max(16,Math.max.apply(null,recent.map(function(l){return l.dur/3600000}).concat([1])));
 $('#fBars').innerHTML=recent.map(function(l){var h=l.dur/3600000,ok=l.dur>=l.goalH*3600000;return '<div style="height:'+(h/mx*100)+'%;background:'+(ok?'#22C55E':'#94A3B8')+'" title="'+h.toFixed(1)+'시간"></div>'}).join('')||'<span class="tk-sub">아직 기록이 없어요</span>';
 $('#fLog').innerHTML=logs.slice(-10).reverse().map(function(l){var h=(l.dur/3600000).toFixed(1);return '<li><span>'+kdate(iso(new Date(l.start)))+'</span><b>'+h+'시간</b><span class="tk-sub">목표 '+l.goalH+'h</span></li>'}).join('');
}
$('#fStart').onclick=function(){db.active={start:Date.now(),goalH:db.goalH};LS.s(K,db);start();toast('단식 시작! 화이팅 💪')};
$('#fStop').onclick=function(){if(!db.active)return;var dur=Date.now()-db.active.start;db.logs.push({start:db.active.start,end:Date.now(),dur:dur,goalH:db.active.goalH});db.active=null;LS.s(K,db);if(tick){clearInterval(tick);tick=null}paint();toast('수고했어요! '+(dur/3600000).toFixed(1)+'시간 단식')};
$('#fCsv').onclick=function(){var r=['시작,종료,단식시간(시간),목표(시간),달성'];db.logs.forEach(function(l){r.push([new Date(l.start).toLocaleString('ko-KR'),new Date(l.end).toLocaleString('ko-KR'),(l.dur/3600000).toFixed(2),l.goalH,l.dur>=l.goalH*3600000?'O':'X'].join(','))});dl('단식기록.csv',r.join('\n'))};
function start(){if(tick)clearInterval(tick);tick=setInterval(paint,1000);paint()}
if(db.active)start();else paint();
})();"""

# ─────────────────────────────────────────── 3) 감사 일기
GRAT_HTML = TKCSS + """
<div class="tk" id="tk">
 <div class="tk-card">
  <h2 class="tk-h">오늘 감사한 세 가지</h2>
  <input class="tk-in" id="g1" placeholder="1. 오늘 고마웠던 사람이나 순간" style="margin-bottom:8px">
  <input class="tk-in" id="g2" placeholder="2. 당연하지만 감사한 작은 것" style="margin-bottom:8px">
  <input class="tk-in" id="g3" placeholder="3. 오늘의 나에게 칭찬 한마디">
  <div class="tk-row" style="margin-top:12px">
   <button class="tk-btn" id="gSave">오늘 감사 저장</button>
   <span class="tk-sub" id="gToday"></span>
  </div>
 </div>
 <div class="tk-card">
  <h2 class="tk-h">다시 꺼내 보는 감사</h2>
  <div class="tk-gift" id="gGift">저장을 시작하면 지난 감사를 무작위로 보여 드려요.</div>
  <div class="tk-row" style="margin-top:10px"><button class="tk-btn gh" id="gRand">무작위로 한 장</button></div>
 </div>
 <div class="tk-card">
  <h2 class="tk-h">기록</h2>
  <div class="tk-stats" id="gStats"></div>
  <ul class="tk-log" id="gLog"></ul>
  <div class="tk-row" style="margin-top:12px">
   <button class="tk-btn gh" id="gCsv">CSV 내보내기</button>
   <button class="tk-btn gh" id="gClr">전체 지우기</button>
  </div>
 </div>
</div>"""

GRAT_JS = JSLIB + r"""
(function(){
var K='hl_grat_v1',data=LS.g(K,{});
var td=iso(),cur=data[td];
if(cur){$('#g1').value=cur[0]||'';$('#g2').value=cur[1]||'';$('#g3').value=cur[2]||'';$('#gToday').textContent='오늘 기록을 수정하는 중'}
$('#gSave').onclick=function(){var a=[$('#g1').value.trim(),$('#g2').value.trim(),$('#g3').value.trim()].filter(Boolean);if(!a.length){toast('한 가지라도 적어 주세요');return}data[iso()]=a;LS.s(K,data);render();toast('감사를 저장했어요 🙏')};
$('#gRand').onclick=function(){var ks=Object.keys(data);if(!ks.length){toast('먼저 기록을 저장해 보세요');return}var d=ks[Math.floor(Math.random()*ks.length)];$('#gGift').innerHTML='<b class="tk-sub">'+kdate(d)+'</b><br>'+data[d].map(function(x){return '• '+x.replace(/</g,'&lt;')}).join('<br>')};
$('#gCsv').onclick=function(){var r=['날짜,감사1,감사2,감사3'];Object.keys(data).sort().forEach(function(d){var o=data[d];r.push([d].concat([0,1,2].map(function(i){return '"'+((o[i]||'').replace(/"/g,'""'))+'"'})).join(','))});dl('감사일기.csv',r.join('\n'))};
$('#gClr').onclick=function(){if(confirm('모든 감사 기록을 지울까요? 되돌릴 수 없어요.')){data={};LS.s(K,data);render();$('#gGift').textContent='저장을 시작하면 지난 감사를 무작위로 보여 드려요.';toast('지웠어요')}};
function render(){
 var ks=Object.keys(data).sort();var items=ks.reduce(function(a,d){return a+data[d].length},0);
 $('#gStats').innerHTML='<div class="tk-stat"><b>'+streak(ks)+'일</b><span>연속 기록</span></div>'+
  '<div class="tk-stat"><b>'+ks.length+'일</b><span>기록한 날</span></div>'+
  '<div class="tk-stat"><b>'+items+'개</b><span>감사의 수</span></div>';
 $('#gLog').innerHTML=ks.slice(-14).reverse().map(function(d){return '<li><span class="tk-sub">'+kdate(d)+'</span><span style="flex:1;text-align:right">'+data[d].map(function(x){return x.replace(/</g,'&lt;')}).join(' · ')+'</span></li>'}).join('');
}
render();
})();"""

# ─────────────────────────────────────────── 4) 수면 일기
SLEEP_HTML = TKCSS + """
<div class="tk" id="tk">
 <div class="tk-card">
  <h2 class="tk-h">어젯밤 수면 기록</h2>
  <div class="tk-row">
   <div style="flex:1;min-width:120px"><label class="tk-sub">잠든 시각</label><input class="tk-in" id="sBed" type="time" value="23:30"></div>
   <div style="flex:1;min-width:120px"><label class="tk-sub">깬 시각</label><input class="tk-in" id="sWake" type="time" value="07:00"></div>
  </div>
  <p class="tk-phase" id="sDur" style="color:#2563EB;margin-top:12px"></p>
  <label class="tk-sub" style="display:block;margin-top:6px">수면의 질</label>
  <div class="tk-faces" id="sQ" style="margin-top:6px"></div>
  <div class="tk-row" id="sTags" style="margin-top:12px"></div>
  <div class="tk-row" style="margin-top:12px">
   <button class="tk-btn" id="sSave">수면 저장</button>
   <span class="tk-sub" id="sToday"></span>
  </div>
 </div>
 <div class="tk-card">
  <h2 class="tk-h">내 수면 패턴</h2>
  <div class="tk-stats" id="sStats"></div>
  <p class="tk-sub" style="margin:14px 0 0">최근 14일 수면 시간</p>
  <div class="tk-bars" id="sBars"></div>
  <div class="tk-lbl" id="sLbl"></div>
  <p class="tk-note" id="sTip"></p>
  <div class="tk-row" style="margin-top:12px">
   <button class="tk-btn gh" id="sCsv">CSV 내보내기</button>
   <button class="tk-btn gh" id="sClr">전체 지우기</button>
  </div>
 </div>
</div>"""

SLEEP_JS = JSLIB + r"""
(function(){
var K='hl_sleep_v1',data=LS.g(K,{}),q=0,tags={};
var QS=[{v:1,e:'😫',l:'많이 뒤척'},{v:2,e:'😪',l:'얕음'},{v:3,e:'😐',l:'보통'},{v:4,e:'🙌',l:'잘 잠'},{v:5,e:'✨',l:'푹 잠'}];
var TG=['카페인','낮잠','운동','늦은 야식','스마트폰'];
function dur(b,w){var bm=b.split(':'),wm=w.split(':');var s=(+bm[0])*60+(+bm[1]),e=(+wm[0])*60+(+wm[1]);var d=e-s;if(d<=0)d+=1440;return d}
function fmtH(m){return Math.floor(m/60)+'시간 '+(m%60)+'분'}
function calc(){var m=dur($('#sBed').value,$('#sWake').value);$('#sDur').textContent='수면 시간 '+fmtH(m);return m}
$('#sBed').oninput=calc;$('#sWake').oninput=calc;
var qw=$('#sQ');QS.forEach(function(x){var b=document.createElement('button');b.className='tk-face';b.style.fontSize='24px';b.setAttribute('aria-pressed','false');b.innerHTML=x.e+'<small>'+x.l+'</small>';b.onclick=function(){q=x.v;$$('.tk-face',qw).forEach(function(y,i){y.setAttribute('aria-pressed',QS[i].v===q?'true':'false')})};qw.appendChild(b)});
var tw=$('#sTags');TG.forEach(function(t){var b=document.createElement('button');b.className='tk-chip';b.textContent=t;b.setAttribute('aria-pressed','false');b.onclick=function(){tags[t]=!tags[t];b.setAttribute('aria-pressed',tags[t]?'true':'false')};tw.appendChild(b)});
var td=iso(),cur=data[td];
if(cur){$('#sBed').value=cur.bed;$('#sWake').value=cur.wake;q=cur.q||0;$$('.tk-face',qw).forEach(function(y,i){y.setAttribute('aria-pressed',QS[i].v===q?'true':'false')});(cur.tags||[]).forEach(function(t){tags[t]=true});$$('.tk-chip',tw).forEach(function(b){b.setAttribute('aria-pressed',tags[b.textContent]?'true':'false')});$('#sToday').textContent='오늘 기록을 수정하는 중'}
calc();
$('#sSave').onclick=function(){var m=calc();var tl=[];for(var k in tags)if(tags[k])tl.push(k);data[iso()]={bed:$('#sBed').value,wake:$('#sWake').value,min:m,q:q,tags:tl};LS.s(K,data);render();toast('수면을 저장했어요 😴')};
$('#sCsv').onclick=function(){var r=['날짜,잠든시각,깬시각,수면시간(분),질(1-5),메모'];Object.keys(data).sort().forEach(function(d){var o=data[d];r.push([d,o.bed,o.wake,o.min,o.q||'',(o.tags||[]).join(' ')].join(','))});dl('수면일기.csv',r.join('\n'))};
$('#sClr').onclick=function(){if(confirm('모든 수면 기록을 지울까요? 되돌릴 수 없어요.')){data={};LS.s(K,data);render();toast('지웠어요')}};
function render(){
 var ks=Object.keys(data).sort();var last=ks.slice(-14).map(function(d){return data[d].min});
 var avg=last.length?last.reduce(function(a,b){return a+b},0)/last.length:0;
 var good=ks.filter(function(d){return data[d].min>=420&&data[d].min<=540}).length;
 $('#sStats').innerHTML='<div class="tk-stat"><b>'+streak(ks)+'일</b><span>연속 기록</span></div>'+
  '<div class="tk-stat"><b>'+(avg?fmtH(Math.round(avg)).replace(' ',''):'–')+'</b><span>평균(14일)</span></div>'+
  '<div class="tk-stat"><b>'+good+'일</b><span>7~9시간</span></div>'+
  '<div class="tk-stat"><b>'+ks.length+'일</b><span>전체</span></div>';
 var recent=ks.slice(-14);var mx=Math.max(540,Math.max.apply(null,recent.map(function(d){return data[d].min}).concat([1])));
 var col=['#EF4444','#F97316','#EAB308','#84CC16','#22C55E'];
 $('#sBars').innerHTML=recent.map(function(d){var o=data[d];var c=o.min<360?'#EF4444':(o.min>600?'#F59E0B':col[(o.q||3)-1]);return '<div style="height:'+(o.min/mx*100)+'%;background:'+c+'" title="'+kdate(d)+' · '+fmtH(o.min)+'"></div>'}).join('')||'<span class="tk-sub">아직 기록이 없어요</span>';
 $('#sLbl').innerHTML=recent.map(function(d){return '<span>'+new Date(d+'T00:00:00').getDate()+'</span>'}).join('');
 var tip='';if(avg){if(avg<390)tip='평균 수면이 7시간보다 짧아요. 성인 권장은 7~9시간이에요.';else if(avg>555)tip='평균 수면이 9시간보다 길어요. 피로가 계속되면 수면의 질을 함께 살펴보세요.';else tip='권장 범위(7~9시간) 안에서 잘 주무시고 있어요. 👍';}
 $('#sTip').textContent=tip;
}
render();
})();"""

# ─────────────────────────────────────────── 5) 집중 잠금 (폰 내려놓기)
FOCUS_HTML = TKCSS + """
<style>
.fk-stage{position:fixed;inset:0;z-index:9999;background:#0E1526;color:#fff;display:none;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:24px;text-align:center;font-family:inherit}
.fk-stage.on{display:flex}
.fk-ring{width:208px;height:208px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:conic-gradient(#22C55E 0deg,rgba(255,255,255,.12) 0deg)}
.fk-ring>span{display:flex;align-items:center;justify-content:center;width:176px;height:176px;border-radius:50%;background:#0E1526;font-size:76px;line-height:1;transition:font-size .4s}
.fk-time{font-size:62px;font-weight:800;font-variant-numeric:tabular-nums;letter-spacing:1px;margin-top:4px}
.fk-ph{font-size:15px;color:#9FB0CC}
.fk-leave{font-size:13px;color:#F59E0B;min-height:18px;font-weight:700}
.fk-giveup{margin-top:18px;border:1px solid rgba(255,255,255,.28);background:transparent;color:#fff;border-radius:12px;padding:11px 20px;font-size:14px;font-weight:700;cursor:pointer;font-family:inherit}
.fk-done{font-size:19px;font-weight:800}
@media(max-width:520px){.fk-time{font-size:50px}.fk-ring{width:180px;height:180px}.fk-ring>span{width:150px;height:150px;font-size:64px}}
</style>
<div class="tk" id="tk">
 <div class="tk-card">
  <h2 class="tk-h">얼마나 집중할까요?</h2>
  <div class="tk-row" id="fkProto"></div>
  <div class="tk-row" id="fkCustom" style="margin-top:10px;display:none">
   <label class="tk-sub">직접 입력(분)</label>
   <input class="tk-in" id="fkMin" type="number" min="1" max="240" value="30" style="width:120px">
  </div>
  <label class="tk-row" style="margin-top:14px;gap:8px;cursor:pointer;align-items:flex-start">
   <input type="checkbox" id="fkStrict" checked style="margin-top:3px">
   <span class="tk-sub">엄격 모드 — 집중 중 다른 앱·화면으로 나가면 ‘이탈’로 잡히고, 이탈 없이 끝내야 성공으로 기록돼요</span>
  </label>
  <div class="tk-row" style="margin-top:14px"><button class="tk-btn" id="fkStart">집중 시작 · 전체화면 잠금</button></div>
  <p class="tk-note">타이머가 화면 전체를 덮어요. 끝까지 버티면 🌳 완성! 중간에 나가면 바로 들키고, 식물이 시들어요.</p>
 </div>
 <div class="tk-card">
  <h2 class="tk-h">집중 기록</h2>
  <div class="tk-stats" id="fkStats"></div>
  <p class="tk-sub" style="margin:14px 0 0">최근 7일 집중 시간(분)</p>
  <div class="tk-bars" id="fkBars"></div>
  <div class="tk-lbl" id="fkLbl"></div>
  <ul class="tk-log" id="fkLog"></ul>
  <div class="tk-row" style="margin-top:12px">
   <button class="tk-btn gh" id="fkCsv">CSV 내보내기</button>
   <button class="tk-btn gh" id="fkClr">전체 지우기</button>
  </div>
 </div>
</div>
<div class="fk-stage" id="fkStage" aria-hidden="true">
 <div class="fk-ring" id="fkRing"><span id="fkEmoji">🌱</span></div>
 <div class="fk-time" id="fkTime">00:00</div>
 <div class="fk-ph" id="fkPh">집중 시작</div>
 <div class="fk-leave" id="fkLeave"></div>
 <button class="fk-giveup" id="fkGiveup">집중 끝내기</button>
</div>"""

FOCUS_JS = JSLIB + r"""
(function(){
var K='hl_focus_v1';
var P=[{k:'25분',m:25},{k:'50분',m:50},{k:'90분',m:90},{k:'직접',m:0}];
var db=LS.g(K,{min:25,logs:[]});
var run=null,timer=null,wake=null;
var stage=$('#fkStage'),ring=$('#fkRing'),emo=$('#fkEmoji'),tEl=$('#fkTime'),phEl=$('#fkPh'),lvEl=$('#fkLeave');
var pr=$('#fkProto');P.forEach(function(p){var b=document.createElement('button');b.className='tk-chip';b.textContent=p.k;b.setAttribute('aria-pressed',(db.min===p.m&&p.m)?'true':'false');b.onclick=function(){$$('.tk-chip',pr).forEach(function(x){x.setAttribute('aria-pressed','false')});b.setAttribute('aria-pressed','true');if(p.m===0){$('#fkCustom').style.display='flex';db.min=+$('#fkMin').value||30}else{$('#fkCustom').style.display='none';db.min=p.m}LS.s(K,db)};pr.appendChild(b)});
$('#fkMin').oninput=function(){db.min=+this.value||30;LS.s(K,db)};
function plant(p,wil){if(wil)return'🥀';if(p>=1)return'🌳';if(p>=.66)return'🌳';if(p>=.33)return'🌿';return'🌱'}
function mmss(s){var m=Math.floor(s/60);return pad(m)+':'+pad(Math.floor(s%60))}
function phase(f){if(f<.15)return'워밍업 — 숨 고르고 시작해요';if(f<.6)return'집중 흐름을 타는 중';if(f<.9)return'깊은 집중 구간 💪';return'마지막 스퍼트!'}
function paintStage(){if(!run)return;var el=(Date.now()-run.start)/1000,rem=Math.max(0,run.sec-el),f=Math.min(el/run.sec,1);
 tEl.textContent=mmss(rem);phEl.textContent=phase(f);
 ring.style.background='conic-gradient(#22C55E '+(f*360)+'deg,rgba(255,255,255,.12) 0deg)';
 emo.textContent=plant(f,run.leaves>0);emo.style.fontSize=(64+f*40)+'px';
 lvEl.textContent=run.leaves>0?('이탈 '+run.leaves+'회 — 식물이 시들었어요'):'';
 if(rem<=0)complete()}
function reqWake(){try{if('wakeLock'in navigator)navigator.wakeLock.request('screen').then(function(w){wake=w},function(){})}catch(e){}}
function relWake(){try{if(wake){wake.release();wake=null}}catch(e){}}
function onVis(){if(!run)return;if(document.hidden){if(run.strict){run.leaves++;toast('집중이 깨졌어요! 돌아와요 🌱');paintStage()}}else{reqWake()}}
function start(){var sec=(db.min||25)*60;run={start:Date.now(),sec:sec,leaves:0,strict:$('#fkStrict').checked};
 stage.classList.add('on');stage.setAttribute('aria-hidden','false');
 try{var r=stage.requestFullscreen||stage.webkitRequestFullscreen;if(r)r.call(stage).catch(function(){})}catch(e){}
 reqWake();document.addEventListener('visibilitychange',onVis);
 if(timer)clearInterval(timer);timer=setInterval(paintStage,1000);paintStage();toast('집중 시작! 폰 내려놓아요 🌳')}
function cleanup(){if(timer){clearInterval(timer);timer=null}relWake();document.removeEventListener('visibilitychange',onVis);
 stage.classList.remove('on');stage.setAttribute('aria-hidden','true');
 try{if(document.fullscreenElement&&document.exitFullscreen)document.exitFullscreen().catch(function(){})}catch(e){}}
function record(min,leaves,success){db.logs.push({ts:Date.now(),min:Math.round(min),leaves:leaves,success:success});LS.s(K,db);render()}
function complete(){var el=(Date.now()-run.start)/1000/60;var lv=run.leaves;cleanup();record(run.sec/60,lv,lv===0);run=null;
 setTimeout(function(){toast(lv===0?'완성! 나무를 키웠어요 🌳🎉':'끝까지 버텼어요! (이탈 '+lv+'회)')},100)}
$('#fkGiveup').onclick=function(){if(!run)return;var el=(Date.now()-run.start)/1000/60;var lv=run.leaves;cleanup();record(el,lv,false);run=null;toast('이번엔 여기까지 — '+Math.round(el)+'분 집중')};
$('#fkStart').onclick=start;
$('#fkCsv').onclick=function(){var r=['일시,집중(분),이탈,성공'];db.logs.forEach(function(l){r.push([new Date(l.ts).toLocaleString('ko-KR'),l.min,l.leaves,l.success?'O':'X'].join(','))});dl('집중기록.csv',r.join('\n'))};
$('#fkClr').onclick=function(){if(confirm('모든 집중 기록을 지울까요? 되돌릴 수 없어요.')){db.logs=[];LS.s(K,db);render();toast('지웠어요')}};
function render(){
 var logs=db.logs;var okDays=logs.filter(function(l){return l.success}).map(function(l){return iso(new Date(l.ts))});
 var td=iso(),todayMin=logs.filter(function(l){return iso(new Date(l.ts))===td}).reduce(function(a,l){return a+l.min},0);
 var done=logs.filter(function(l){return l.success}).length;
 $('#fkStats').innerHTML='<div class="tk-stat"><b>'+streak(okDays)+'일</b><span>연속 집중</span></div>'+
  '<div class="tk-stat"><b>'+todayMin+'분</b><span>오늘 집중</span></div>'+
  '<div class="tk-stat"><b>'+done+'회</b><span>완성</span></div>'+
  '<div class="tk-stat"><b>'+logs.length+'회</b><span>전체 시도</span></div>';
 var day=[],lbl=[];for(var i=6;i>=0;i--){var d=addDays(td,-i);day.push(logs.filter(function(l){return iso(new Date(l.ts))===d}).reduce(function(a,l){return a+l.min},0));lbl.push(new Date(d+'T00:00:00').getDate())}
 var mx=Math.max(60,Math.max.apply(null,day.concat([1])));
 $('#fkBars').innerHTML=day.map(function(v){return '<div style="height:'+(v/mx*100)+'%;background:'+(v?'#2563EB':'#E5E8EC')+'" title="'+v+'분"></div>'}).join('');
 $('#fkLbl').innerHTML=lbl.map(function(x){return '<span>'+x+'</span>'}).join('');
 $('#fkLog').innerHTML=logs.slice(-8).reverse().map(function(l){return '<li><span class="tk-sub">'+kdate(iso(new Date(l.ts)))+'</span><b>'+l.min+'분</b><span class="tk-sub">'+(l.success?'성공 🌳':'이탈 '+l.leaves+'회')+'</span></li>'}).join('');
}
render();
})();"""

def body_rel(items, cur):
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items if u != cur)
    return '<section class="card rel"><h2>다른 기록·습관 도구</h2><ul>' + li + '</ul></section>'

TRK = [
    ('/life/mood-tracker.html', '기분 일기 (무드 트래커)', '매일 기분을 이모지로 기록'),
    ('/life/fasting-timer.html', '간헐적 단식 타이머', '16:8·OMAD 공복 시간 실시간 측정'),
    ('/life/gratitude-journal.html', '감사 일기', '하루 세 가지 감사 기록'),
    ('/life/sleep-tracker.html', '수면 일기', '취침·기상 기록, 수면 시간 자동 계산'),
    ('/life/focus-lock.html', '집중 잠금 (폰 내려놓기)', '전체화면 집중 타이머·이탈 감지·식물 키우기'),
]

PAGES = [
 dict(slug='mood-tracker', url='/life/mood-tracker.html', sec=SEC, crumb3=' › 기분 일기', nosafe=True, warn='',
  name='기분 일기 (무드 트래커) — 오늘의 기분 기록',
  desc='오늘 기분을 이모지로 1초에 기록하는 무드 트래커. 연속 기록, 35일 달력, 평균 기분, 태그와 메모까지. 설치 없이 내 브라우저에만 저장돼요.',
  h1='기분 일기 <b>무드 트래커</b>',
  lead='오늘 기분을 이모지로 톡 누르면 끝. 연속 기록과 달력으로 내 마음의 흐름이 한눈에 보여요.',
  tool=(MOOD_HTML, '<script>'+MOOD_JS+'</script>'),
  body=[('기분 일기를 왜 쓰나요?','<p>기분을 매일 짧게 적어 두면, 좋았던 날과 힘들었던 날의 <b>패턴</b>이 보여요. 수면·운동·사람 같은 태그와 함께 기록하면 "무엇이 내 기분을 좌우하는지" 스스로 알아차리게 됩니다. 이 무드 트래커는 하루 한 번, 이모지 하나로 충분해요.</p>'),
        ('어떻게 쓰나요?','<p>① 오늘 기분에 맞는 얼굴을 고르고 ② (선택) 태그와 한 줄 메모를 더한 뒤 ③ <b>저장</b>을 누르면 끝이에요. 매일 기록하면 <b>연속 기록(스트릭)</b>이 쌓이고, 아래 달력이 색으로 채워집니다. 같은 날 다시 저장하면 그날 기록이 수정돼요.</p>'),
        ('내 기록은 어디에 저장되나요?','<p>모든 기록은 <b>이 브라우저(localStorage)에만</b> 남고 서버로 전송되지 않아요. 그래서 로그인도, 설치도 필요 없습니다. 다른 기기와 공유되지 않으니, 백업이 필요하면 <b>CSV 내보내기</b>로 저장해 두세요.</p>')],
  faq=[('기분 일기 앱을 꼭 설치해야 하나요?','아니요. 이 페이지가 바로 무드 트래커예요. 앱 설치나 회원가입 없이 웹에서 기록하고, 기록은 내 브라우저에만 저장됩니다.'),
       ('기록이 사라질 수 있나요?','브라우저 기록(쿠키·사이트 데이터)을 지우거나 시크릿 모드를 쓰면 사라질 수 있어요. 중요한 기록은 CSV로 내보내 보관하세요.'),
       ('하루에 여러 번 기록할 수 있나요?','하루 한 번(그날의 대표 기분)으로 설계했어요. 같은 날 다시 저장하면 최신 내용으로 바뀝니다.')],
  rel=body_rel(TRK, '/life/mood-tracker.html'),
  src='<li><a href="https://health.kdca.go.kr/" rel="noopener" target="_blank">국가건강정보포털 (질병관리청)</a> — 스트레스·정신건강 일반 정보</li>'),

 dict(slug='fasting-timer', url='/life/fasting-timer.html', sec=SEC, crumb3=' › 단식 타이머', nosafe=True, warn='',
  name='간헐적 단식 타이머 — 16:8·OMAD 공복 시간 측정',
  desc='단식 시작 버튼을 누르면 공복 시간이 실시간으로 올라가는 간헐적 단식 타이머. 16:8·18:6·20:4·OMAD, 지방연소·오토파지 구간 표시, 연속일과 주간 평균까지.',
  h1='간헐적 단식 <b>타이머</b>',
  lead='단식 시작을 누르면 공복 시간이 실시간으로 올라가요. 16:8부터 OMAD까지, 지금 내 몸이 어느 구간인지 한눈에.',
  tool=(FAST_HTML, '<script>'+FAST_JS+'</script>'),
  body=[('간헐적 단식이 뭔가요?','<p>하루 중 먹는 시간을 정해 두고 나머지는 공복으로 보내는 식사법이에요. 대표적으로 <b>16:8</b>(16시간 공복·8시간 식사), <b>18:6</b>, <b>20:4</b>, 하루 한 끼 <b>OMAD(23:1)</b>가 있어요. 이 타이머는 목표를 고르고 시작 버튼만 누르면 남은 시간과 달성률을 보여 줍니다.</p>'),
        ('공복 구간은 어떻게 나뉘나요?','<p>시작 후 대략 <b>4시간까지 소화</b>, <b>8시간 전후 혈당 안정</b>, <b>12시간부터 지방 연소</b>가 활발해지고, <b>16시간 이후 케토시스·오토파지(자가포식)</b> 구간으로 들어간다고 알려져 있어요. 타이머 가운데 링의 색과 문구로 지금 구간을 표시합니다. (개인차가 있으며 의학적 진단이 아니에요.)</p>'),
        ('기록은 어떻게 쌓이나요?','<p>단식을 종료하면 그 회차가 <b>기록</b>에 저장돼요. 연속 일수(스트릭), 총 단식 횟수, 목표 달성 횟수, 최근 평균 시간과 막대그래프를 볼 수 있어요. 기록은 이 브라우저에만 저장되고, <b>CSV 내보내기</b>로 백업할 수 있습니다.</p>')],
  faq=[('창을 닫아도 시간이 계속 재지나요?','네. 시작 시각을 저장해 두기 때문에, 창을 닫았다 다시 열어도 그동안 흐른 공복 시간이 그대로 반영돼요.'),
       ('간헐적 단식은 누구에게나 안전한가요?','임신·수유 중이거나 당뇨 등 지병이 있으면 전문의와 상담이 필요해요. 이 도구는 시간 측정·기록용이며 의학적 조언이 아닙니다.'),
       ('목표를 넘겨서 더 단식해도 되나요?','목표를 넘기면 "추가 단식 중"으로 표시돼요. 무리하지 말고 몸 상태에 맞춰 종료하세요.')],
  rel=body_rel(TRK, '/life/fasting-timer.html'),
  src='<li><a href="https://ko.wikipedia.org/wiki/%EA%B0%84%ED%97%90%EC%A0%81_%EB%8B%A8%EC%8B%9D" rel="noopener" target="_blank">간헐적 단식 — 위키백과</a> — 16:8·OMAD 등 방법 개요</li>'),

 dict(slug='gratitude-journal', url='/life/gratitude-journal.html', sec=SEC, crumb3=' › 감사 일기', nosafe=True, warn='',
  name='감사 일기 — 하루 세 가지 감사 쓰기',
  desc='하루 세 가지 감사를 적는 온라인 감사 일기. 연속 기록, 지난 감사 무작위로 다시 보기, CSV 저장. 설치 없이 내 브라우저에만 기록돼요.',
  h1='감사 일기 <b>하루 세 가지</b>',
  lead='잠들기 전 오늘 감사한 세 가지만 적어 보세요. 지난 감사를 무작위로 다시 꺼내 보는 재미도 있어요.',
  tool=(GRAT_HTML, '<script>'+GRAT_JS+'</script>'),
  body=[('감사 일기의 효과','<p>하루를 돌아보며 감사한 일을 적는 습관은 <b>긍정적인 면에 주의를 두게</b> 도와줘요. 거창하지 않아도 됩니다 — 따뜻한 커피 한 잔, 안부 문자 하나처럼 작은 것이면 충분해요. 매일 세 가지만 적어도 꾸준히 쌓이면 든든한 기록이 됩니다.</p>'),
        ('이렇게 써 보세요','<p>① 오늘 고마웠던 <b>사람이나 순간</b>, ② 당연하지만 <b>감사한 작은 것</b>, ③ 오늘의 나에게 건네는 <b>칭찬 한마디</b>. 한 가지만 적어도 저장돼요. 저장을 이어 가면 <b>연속 기록</b>이 쌓이고, "무작위로 한 장"으로 지난 감사를 다시 만날 수 있어요.</p>'),
        ('기록 보관','<p>기록은 <b>이 브라우저에만</b> 저장되고 서버로 전송되지 않아요. 로그인도 설치도 필요 없습니다. 오래 간직하고 싶으면 <b>CSV 내보내기</b>로 저장하세요.</p>')],
  faq=[('매일 세 가지를 꼭 채워야 하나요?','아니요. 한 가지만 적어도 저장돼요. 부담 없이 떠오르는 만큼만 쓰세요.'),
       ('지난 감사를 다시 볼 수 있나요?','네. "무작위로 한 장" 버튼을 누르면 지난 기록 중 하나를 꺼내 보여 줘요. 기록 목록에서도 최근 날짜를 확인할 수 있어요.'),
       ('기록이 안전한가요?','기록은 내 브라우저에만 남아요. 다만 브라우저 데이터를 지우면 사라질 수 있으니 CSV로 백업해 두는 것을 권해요.')],
  rel=body_rel(TRK, '/life/gratitude-journal.html'),
  src='<li><a href="https://ko.wikipedia.org/wiki/%EA%B0%90%EC%82%AC" rel="noopener" target="_blank">감사 — 위키백과</a> — 감사의 의미와 심리적 효과 개요</li>'),

 dict(slug='sleep-tracker', url='/life/sleep-tracker.html', sec=SEC, crumb3=' › 수면 일기', nosafe=True, warn='',
  name='수면 일기 — 취침·기상 기록, 수면 시간 자동 계산',
  desc='잠든 시각과 깬 시각만 넣으면 수면 시간을 자동 계산하는 수면 일기. 14일 막대그래프, 평균 수면, 7~9시간 권장 비교, 수면의 질과 카페인 태그까지.',
  h1='수면 일기 <b>수면 패턴 기록</b>',
  lead='잠든 시각과 깬 시각만 넣으면 수면 시간이 바로 계산돼요. 14일 그래프로 내 수면 패턴이 한눈에.',
  tool=(SLEEP_HTML, '<script>'+SLEEP_JS+'</script>'),
  body=[('수면 일기를 쓰면','<p>매일 취침·기상 시각을 적어 두면 내 <b>수면 시간과 규칙성</b>이 보여요. 카페인·운동·늦은 야식 같은 태그와 함께 기록하면, 잘 잔 날과 뒤척인 날의 차이를 스스로 찾을 수 있어요. 자정을 넘겨 자도 수면 시간은 자동으로 바르게 계산됩니다.</p>'),
        ('성인 권장 수면 시간','<p>성인은 보통 <b>하루 7~9시간</b> 수면이 권장돼요. 이 수면 일기는 최근 14일 평균을 권장 범위와 비교해 알려 주고, 막대그래프 색으로 수면의 질과 길이를 함께 보여 줍니다. (일반 정보이며 의학적 진단이 아니에요.)</p>'),
        ('기록 보관','<p>기록은 <b>이 브라우저에만</b> 저장돼요. 로그인·설치가 필요 없고, <b>CSV 내보내기</b>로 백업하거나 병원 상담 때 참고 자료로 쓸 수 있어요.</p>')],
  faq=[('자정을 넘겨서 자면 시간이 이상하게 나오지 않나요?','아니요. 잠든 시각이 깬 시각보다 늦으면 다음 날 아침으로 계산해, 수면 시간이 바르게 나와요.'),
       ('수면의 질은 어떻게 기록하나요?','얼굴 이모지 5단계로 간단히 고르면 돼요. 그래프 막대 색에도 반영됩니다.'),
       ('권장 수면 시간은 얼마인가요?','성인 기준 보통 7~9시간이 권장돼요. 다만 적정 수면은 사람마다 다르니 참고용으로 보세요.')],
  rel=body_rel(TRK, '/life/sleep-tracker.html'),
  src='<li><a href="https://health.kdca.go.kr/" rel="noopener" target="_blank">국가건강정보포털 (질병관리청)</a> — 수면·건강 생활 정보</li>'),

 dict(slug='focus-lock', url='/life/focus-lock.html', sec=SEC, crumb3=' › 집중 잠금', nosafe=True, warn='',
  name='집중 잠금 (폰 내려놓기) — 전체화면 집중 타이머',
  desc='집중 시작을 누르면 화면 전체가 타이머로 잠기는 집중 잠금 도구. 중간에 다른 앱으로 나가면 이탈 감지, 끝까지 버티면 식물 완성. 포모도로·공부 타이머, 연속일 기록까지.',
  h1='집중 잠금 <b>폰 내려놓기 타이머</b>',
  lead='집중 시작을 누르면 화면 전체가 타이머로 잠겨요. 중간에 나가면 바로 들키고, 끝까지 버티면 식물이 자라요.',
  tool=(FOCUS_HTML, '<script>'+FOCUS_JS+'</script>'),
  body=[('이 도구로 폰이 진짜 잠기나요?','<p>웹 페이지는 보안상 폰 자체나 다른 앱(카톡·유튜브 등)을 강제로 막을 수 없어요. 대신 이 도구는 <b>전체화면으로 타이머가 화면을 덮고</b>, 집중 중 다른 앱·화면으로 <b>나가는 순간을 감지</b>해 ‘이탈’로 기록해요. "나가면 바로 들키고 식물이 시든다"는 장치로, 스스로 폰을 내려놓게 돕는 <b>집중 잠금·공부 타이머</b>예요.</p>'),
        ('이렇게 쓰세요','<p>① 집중 시간(25·50·90분 또는 직접)을 고르고 ② <b>집중 시작</b>을 누르면 화면이 타이머로 잠겨요. 가운데 식물(🌱→🌳)이 시간에 따라 자라고, 화면도 꺼지지 않아요. ③ 끝까지 버티면 <b>성공</b>으로 기록되고, 중간에 다른 앱으로 나가면 <b>이탈</b>로 잡혀요. 포모도로처럼 25분씩 반복해도 좋아요.</p>'),
        ('기록과 동기부여','<p>집중을 마치면 <b>연속 집중일(스트릭)</b>, 오늘 집중한 시간, 완성 횟수, 최근 7일 그래프가 쌓여요. 열품타·포레스트처럼 "오늘도 이어 가자"는 힘이 생겨요. 기록은 이 브라우저에만 저장되고 <b>CSV 내보내기</b>로 백업할 수 있어요.</p>')],
  faq=[('정말로 다른 앱을 못 쓰게 막아 주나요?','아니요. 웹에서는 강제 차단이 불가능해요. 대신 다른 앱·화면으로 나가는 순간을 감지해 이탈로 기록해, 스스로 안 나가게 만드는 방식이에요. 완전 차단이 필요하면 아이폰 ‘집중 모드/스크린타임’, 안드로이드 ‘디지털 웰빙’을 함께 쓰세요.'),
       ('화면이 중간에 꺼지지 않나요?','집중이 도는 동안 화면 꺼짐 방지(Wake Lock)를 사용해요. 기기·브라우저에 따라 지원이 다를 수 있어요.'),
       ('엄격 모드가 뭔가요?','집중 중 다른 앱·화면으로 나가면 ‘이탈’로 세고, 이탈 없이 끝내야 성공으로 기록하는 모드예요. 끄면 이탈을 세지 않고 집중 시간만 기록해요.'),
       ('포모도로로도 쓸 수 있나요?','네. 25분으로 맞추고 반복하면 포모도로가 돼요. 50·90분 딥워크(몰입)에도 좋아요.')],
  rel=body_rel(TRK, '/life/focus-lock.html'),
  src='<li><a href="https://developer.mozilla.org/ko/docs/Web/API/Screen_Wake_Lock_API" rel="noopener" target="_blank">Screen Wake Lock API — MDN</a> — 화면 꺼짐 방지 기술 문서</li>'),
]

if __name__ == '__main__':
    for p in PAGES:
        print('wrote', G.page(p))
