/* 홍라이프 기출 — 일정/공고 · 공지/요청 · 추천 · 출석체크 페이지 (2026-12-20) */
(function(){
'use strict';
var API='https://hl-rate.85hongdongwoo.workers.dev';
var TS_KEY='';   // Cloudflare Turnstile 사이트 키 (만들면 여기에 넣기 — 비어 있으면 시간·허니팟 검사만)
function q(r,s){return r.querySelector(s)}function qa(r,s){return[].slice.call(r.querySelectorAll(s))}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function p2(n){return(n<10?'0':'')+n}
function ymd(d){return d.getFullYear()+'-'+p2(d.getMonth()+1)+'-'+p2(d.getDate())}
var NOW=new Date(),TODAY=ymd(NOW),WD=['일','월','화','수','목','금','토'];
function pd(s){var a=s.split('-');return new Date(+a[0],+a[1]-1,+a[2])}
function dd(s){return Math.round((pd(s)-pd(TODAY))/864e5)}
function lsG(k,d){try{var v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}}
function lsS(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
var tt;function toast(m){var t=document.querySelector('.gx-toast');if(!t){t=document.createElement('div');t.className='gx-toast';t.setAttribute('role','status');document.body.appendChild(t)}t.textContent=m;t.hidden=false;clearTimeout(tt);tt=setTimeout(function(){t.hidden=true},2600)}
function getJ(u){return fetch(u,{credentials:'omit'}).then(function(r){if(!r.ok)throw 0;return r.json()})}
var HOL=window.GX_HOL||{};
var KC={'접수':'k0','시험':'k1','발표':'k2'};

/* ── 일정/공고 */
var cal=document.getElementById('gp-cal');
if(cal&&window.GX_EV){(function(){
  var EV=window.GX_EV.map(function(a,i){return{i:i,t:a[0],k:a[1],s:a[2],e:a[3],g:a[4],src:a[5],u:a[6]}});
  var M=document.querySelector('main'),y=NOW.getFullYear(),m=NOW.getMonth(),g='',nh='';
  var sel=(EV.map(function(e){return e.s}).filter(function(s){return s>=TODAY}).sort()[0])||TODAY;
  var gm=(location.hash.match(/g=([^&]+)/)||[])[1];if(gm){g=decodeURIComponent(gm);qa(cal,'[data-g] button').forEach(function(b){b.classList.toggle('on',b.getAttribute('data-v')===g)})}
  function list(){var s=q(cal,'[data-q]').value.trim().replace(/\s+/g,'');return EV.filter(function(e){return(!g||e.g===g)&&(!s||e.t.replace(/\s+/g,'').indexOf(s)>=0)})}
  function on(d,L){return L.filter(function(e){return e.s<=d&&d<=e.e})}
  var NOT=[];
  function draw(){
    var L=list(),hp=q(cal,'[data-past]').checked;q(cal,'[data-ym]').textContent=y+'. '+p2(m+1);
    var f=new Date(y,m,1).getDay(),n=new Date(y,m+1,0).getDate(),h='';
    WD.forEach(function(w,i){h+='<div class="w'+(i===0?' su':i===6?' sa':'')+'">'+w+'</div>'});
    for(var i=0;i<f;i++)h+='<div class="d o"></div>';
    for(var d=1;d<=n;d++){var k=y+'-'+p2(m+1)+'-'+p2(d),E=on(k,L),wd=(f+d-1)%7;if(hp&&k<TODAY)E=[];
      var ks={};E.forEach(function(e){ks[e.k]=1});var st=E.filter(function(e){return e.s===k})[0];
      h+='<button type="button" class="d'+(wd===0?' su':wd===6?' sa':'')+(HOL[k]?' hol':'')+(k===TODAY?' today':'')+(k===sel?' sel':'')+(k<TODAY?' past':'')+'" data-d="'+k+'" aria-label="'+(m+1)+'월 '+d+'일 일정 '+E.length+'건"><span class="n">'+d+'</span>'+(HOL[k]?'<span class="hn">'+HOL[k]+'</span>':'')+(st?'<span class="t1">'+esc(st.t)+'</span>':'')+
        '<span class="ds">'+['접수','시험','발표'].map(function(x){return ks[x]?'<i class="'+KC[x]+'"></i>':''}).join('')+(E.length?'<small>'+E.length+'건</small>':'')+'</span></button>'}
    q(cal,'[data-cal]').innerHTML=h;
    qa(cal,'[data-cal] [data-d]').forEach(function(b){b.onclick=function(){sel=b.getAttribute('data-d');draw()}});
    var S=on(sel,L),sd=pd(sel);
    q(M,'[data-dt]').textContent=(sd.getMonth()+1)+'월 '+sd.getDate()+'일 '+WD[sd.getDay()]+'요일';
    q(M,'[data-dn]').textContent=S.length+'개 일정';
    q(M,'[data-evs]').innerHTML=S.length?S.map(function(e){return '<div class="gp-ev"><i class="'+KC[e.k]+'"></i><div><b>'+esc(e.t)+'</b><small>'+e.s.replace(/-/g,'.')+(e.e!==e.s?' – '+e.e.replace(/-/g,'.'):'')+' · <a href="'+esc(e.u)+'" target="_blank" rel="noopener nofollow">'+esc(e.src)+'</a></small></div><button type="button" class="gp-bt2" data-i="'+e.i+'">캘린더</button></div>'}).join(''):'<p class="gp-empty">이날은 일정이 없어요. 점이 있는 날을 눌러 보세요.</p>';
    qa(M,'.gp-ev [data-i]').forEach(function(b){b.onclick=function(){ics(EV[+b.getAttribute('data-i')])}});
    var up=L.filter(function(e){return e.k==='시험'&&e.s>=TODAY}).sort(function(a,b){return a.s<b.s?-1:a.s>b.s?1:0}).slice(0,8);
    q(M,'[data-dd]').innerHTML=up.length?up.map(function(e){var n=dd(e.s);return '<div class="gp-ddc"><b>'+(n?'D-'+n:'D-DAY')+'</b><p title="'+esc(e.t)+'">'+esc(e.t)+'</p><small>'+e.s.replace(/-/g,'.')+' ('+WD[pd(e.s).getDay()]+')</small></div>'}).join(''):'<p class="gp-empty">이 분야의 다가오는 시험 일정이 아직 없어요.</p>';
    nl();
  }
  function nl(){var N=NOT.filter(function(x){return(!nh||x.h===nh)&&(!g||!x.g||x.g===g)});
    q(M,'[data-nl]').innerHTML=N.length?N.slice(0,30).map(function(x){return '<div class="gp-nl"><i class="gs-hb">'+esc(x.h)+'</i>'+(x.u?'<a href="'+esc(x.u)+'" target="_blank" rel="noopener nofollow">'+esc(x.t)+'</a>':'<span>'+esc(x.t)+'</span>')+'<small>'+esc((x.d||'').replace(/-/g,'.'))+'</small></div>'}).join(''):'<p class="gp-empty">해당하는 공고가 없어요.</p>'}
  function ics(e){var a=e.s.replace(/-/g,''),b=ymd(new Date(pd(e.e).getTime()+864e5)).replace(/-/g,''),t=e.t.replace(/[,;\\]/g,' ');
    var s='BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//honglife//gichul//KO\r\nBEGIN:VEVENT\r\nUID:'+a+'-'+e.i+'@honglife.co.kr\r\nDTSTAMP:'+TODAY.replace(/-/g,'')+'T000000Z\r\nDTSTART;VALUE=DATE:'+a+'\r\nDTEND;VALUE=DATE:'+b+'\r\nSUMMARY:'+t+'\r\nDESCRIPTION:출처 '+e.src.replace(/[,;\\]/g,' ')+'\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n';
    var u=URL.createObjectURL(new Blob([s],{type:'text/calendar'})),l=document.createElement('a');l.href=u;l.download=t.slice(0,30)+'.ics';document.body.appendChild(l);l.click();l.remove();setTimeout(function(){URL.revokeObjectURL(u)},1000);toast('캘린더 파일(.ics)을 받았어요 — 열면 휴대폰·구글 캘린더에 추가돼요')}
  qa(cal,'[data-m]').forEach(function(b){b.onclick=function(){m+=+b.getAttribute('data-m');if(m<0){m=11;y--}if(m>11){m=0;y++}draw()}});
  qa(cal,'[data-g] button').forEach(function(b){b.onclick=function(){g=b.getAttribute('data-v');qa(cal,'[data-g] button').forEach(function(x){x.classList.toggle('on',x===b)});draw()}});
  q(cal,'[data-q]').oninput=draw;q(cal,'[data-past]').onchange=draw;
  qa(M,'[data-hc] button').forEach(function(b){b.onclick=function(){nh=b.getAttribute('data-h');qa(M,'[data-hc] button').forEach(function(x){x.classList.toggle('on',x===b)});nl()}});
  // 공고 = 일정에서 만든 [일정]/[합격자] 줄 + 매일 모은 공식 공고·뉴스(제목·링크만)
  EV.forEach(function(e){if(e.e<TODAY||dd(e.s)>60)return;NOT.push({h:e.k==='접수'?'일정':e.k==='발표'?'합격자':'일정',t:e.t+(e.k==='접수'?' '+e.s.slice(5).replace('-','.')+'~'+e.e.slice(5).replace('-','.'):''),d:e.s,u:e.u,g:e.g})});
  function srt(){NOT.sort(function(a,b){return a.d<b.d?1:a.d>b.d?-1:0})}
  srt();draw();
  getJ('/data/feed/notice.json?d='+TODAY).then(function(J){(J.items||[]).forEach(function(x){NOT.push({h:x.h||'공고',t:x.t,d:x.d,u:x.u,g:x.g})});srt();nl()}).catch(function(){});
  getJ('/data/feed/news.json?d='+TODAY).then(function(J){(J.items||[]).slice(0,15).forEach(function(x){NOT.push({h:'뉴스',t:x.t+(x.s?' — '+x.s:''),d:x.d,u:x.u,g:x.g})});srt();nl()}).catch(function(){});
})()}

/* ── 공지/요청 */
var sform=document.querySelector('[data-sform]');
if(sform){(function(){
  var M=document.querySelector('main'),cat='',PUB=[],STN=['접수','처리 중','완료'],T0=Date.now(),tsTok='';
  var NO=(window.GX_NOTICE||[]),BRD=window.GX_BOARD||'',CLAB=window.GX_CLAB||{};function clab(c){return CLAB[c]||c}
  function draw(){var qq=q(M,'[data-sq]').value.trim(),mine=lsG('gx_req_mine',[]),ids={};mine.forEach(function(x){ids[x.id]=1});
    var L=NO.map(function(x){return{c:x.c,t:x.t,d:x.d,pin:x.pin,b:x.b}}).concat(PUB.map(function(x){return{c:x.c,t:x.ti,d:x.d,st:x.st,me:ids[x.id]}}));
    L=L.filter(function(x){return(!cat||x.c===cat)&&(!qq||x.t.indexOf(qq)>=0)});
    q(M,'[data-sl]').innerHTML=L.length?L.map(function(x){var t=esc(x.t)+(x.me?' <small style="color:#3A8A72">· 내가 쓴 요청</small>':'');
      return '<div class="gp-sp"><i class="cat'+(x.pin?' pin':'')+'">'+esc(clab(x.c))+'</i>'+(x.b?'<details><summary>'+t+'</summary><p>'+esc(x.b)+'</p></details>':'<span>'+t+'</span>')+(x.c==='공지'?'':'<i class="s'+(x.st|0)+'">'+STN[x.st|0]+'</i>')+'<small>'+esc(String(x.d).slice(5).replace('-','.'))+'</small></div>'}).join(''):'<p class="gp-empty">'+(cat?'‘'+esc(clab(cat))+'’ 글이 아직 없어요.':'글이 없어요.')+'</p>'}
  function setCat(c){cat=c||'';qa(M,'[data-sc] button').forEach(function(x){x.classList.toggle('on',x.getAttribute('data-c')===cat)});if(cat&&cat!=='공지'){var o=[].slice.call(sform.c.options).filter(function(o){return o.value===cat})[0];if(o)sform.c.value=cat}draw()}
  qa(M,'[data-sc] button').forEach(function(b){b.onclick=function(){setCat(b.getAttribute('data-c'));try{history.replaceState(null,'',cat?'#c='+cat:location.pathname)}catch(e){}}});
  q(M,'[data-sq]').oninput=draw;
  function fromHash(){var h=decodeURIComponent(location.hash);var mm=h.match(/c=(.+)$/);setCat(mm?mm[1]:'')}
  window.addEventListener('hashchange',fromHash);fromHash();
  getJ(API+'/req/list').then(function(J){PUB=((J&&J.items)||[]).filter(function(x){var tl=/^\[도구\]/.test(x.ti||'');return BRD==='tools'?tl:!tl});draw()}).catch(function(){});
  if(TS_KEY){window.gxTs=function(t){tsTok=t};var s=document.createElement('script');s.src='https://challenges.cloudflare.com/turnstile/v0/api.js';s.async=true;document.head.appendChild(s);
    q(sform,'[data-ts]').innerHTML='<div class="cf-turnstile" data-sitekey="'+esc(TS_KEY)+'" data-callback="gxTs" style="margin-top:10px"></div>'}
  sform.onsubmit=function(ev){ev.preventDefault();var msg=q(sform,'[data-fmsg]'),bt=q(sform,'button[type=submit]');
    var d={c:sform.c.value,e:sform.e.value.trim(),s:sform.s.value.trim(),t:sform.t.value.trim(),m:sform.m.value.trim(),hp:sform.hp.value,el:Date.now()-T0,tk:tsTok};
    if(!d.e&&!d.s){msg.textContent=BRD==='tools'?'도구 이름이나 쓰던 곳 중 하나는 적어 주세요':'시험이나 과목·문항 중 하나는 적어 주세요';return}
    if(d.t.length<5){msg.textContent='내용을 5자 이상 적어 주세요';return}
    if(TS_KEY&&!tsTok){msg.textContent='봇 확인 상자를 먼저 눌러 주세요';return}
    if(BRD==='tools')d.e=('[도구] '+d.e).slice(0,40);bt.disabled=true;msg.textContent='보내는 중…';
    fetch(API+'/req',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(function(r){return r.json().then(function(j){return[r.status,j]})}).then(function(a){var j=a[1];bt.disabled=false;
      if(j&&j.ok){var mine=lsG('gx_req_mine',[]);mine.unshift({id:j.id,d:TODAY});lsS('gx_req_mine',mine.slice(0,30));sform.t.value='';msg.textContent='접수됐어요. 목록에서 처리 상태를 볼 수 있어요.';
        PUB.unshift({id:j.id,c:d.c,ti:j.ti,st:0,d:TODAY});setCat('')}
      else msg.textContent=(j&&j.msg)||'지금은 보내지 못했어요. 잠시 뒤 다시 눌러 주세요.'}).catch(function(){bt.disabled=false;msg.textContent='지금은 보내지 못했어요. 잠시 뒤 다시 눌러 주세요.'})};
})()}

/* ── 추천 */
var pg=document.querySelector('[data-pg]');
if(pg&&window.GX_PART){(function(){
  var P=window.GX_PART,k='',M=document.querySelector('main'),CL={'공무원':'#E6E9FF','자격증':'#EFE8FA','대입':'#E4F0EC','관련':'#E8EEF8'};
  var K=['','공식 기관','홍라이프 도구'];
  q(M,'[data-pc]').innerHTML=K.map(function(x){return '<button type="button" data-v="'+x+'"'+(x===k?' class="on"':'')+'>'+(x||'전체 '+P.length)+'</button>'}).join('');
  function draw(){var qq=q(M,'[data-pq]').value.trim().replace(/\s+/g,'');
    pg.innerHTML=P.filter(function(p){return(!k||p.k===k)&&(!qq||(p.n+p.d+p.tg).replace(/\s+/g,'').indexOf(qq)>=0)}).map(function(p){var ext=/^https?:/.test(p.u);
      return '<a class="gp-pc" href="'+esc(p.u)+'"'+(ext?' target="_blank" rel="noopener"':'')+'><div class="tm" style="background:'+(CL[p.tg]||'#ECEDF7')+'"><span class="bdg">'+esc(p.k)+'</span>'+esc(p.n.replace(/^[(\s]+/,'').slice(0,2))+'</div><div class="bd"><span class="tg">'+esc(p.tg)+'</span><b>'+esc(p.n)+'</b><p>'+esc(p.d)+'</p><span class="go">'+(ext?'공식 누리집 열기 ↗':'바로 가기 →')+'</span></div></a>'}).join('')||'<p class="gp-empty">찾는 곳이 없어요.</p>'}
  qa(M,'[data-pc] button').forEach(function(b){b.onclick=function(){k=b.getAttribute('data-v');qa(M,'[data-pc] button').forEach(function(x){x.classList.toggle('on',x===b)});draw()}});
  q(M,'[data-pq]').oninput=draw;draw();
})()}

/* ── 출석체크 (기록: gx_stamp = 날짜 목록, gx_rec = {날짜:{n:푼 문항,c:맞은 수}} — 기출 풀기 창(omr.html)이 채점할 때 함께 씀) */
var stp=document.querySelector('[data-stp]');
if(stp){(function(){
  var M=document.querySelector('main'),y=NOW.getFullYear(),m=NOW.getMonth();
  function st(){return lsG('gx_stamp',[])}
  function streak(){var s=st(),d=new Date(NOW),c=0;if(s.indexOf(ymd(d))<0)d.setDate(d.getDate()-1);while(s.indexOf(ymd(d))>=0){c++;d.setDate(d.getDate()-1)}return c}
  function mcal(){var s=st(),rec=lsG('gx_rec',{}),f=new Date(y,m,1).getDay(),n=new Date(y,m+1,0).getDate(),h='';
    WD.forEach(function(w){h+='<div class="w">'+w+'</div>'});for(var i=0;i<f;i++)h+='<div class="d o"></div>';
    for(var d=1;d<=n;d++){var k=y+'-'+p2(m+1)+'-'+p2(d),r=rec[k];h+='<div class="d'+(k===TODAY?' today':'')+'">'+d+(r?'<span class="sv">'+r.n+'문항 '+r.c+'정답</span>':'')+(s.indexOf(k)>=0?'<span class="sp">출석</span>':'')+'</div>'}
    return '<div class="gp-mc">'+h+'</div>'}
  function sum(){var s=st(),rec=lsG('gx_rec',{}),pre=y+'-'+p2(m+1),mc=s.filter(function(x){return x.indexOf(pre)===0}).length,tn=0;Object.keys(rec).forEach(function(k){if(k.indexOf(pre)===0)tn+=rec[k].n||0});
    return '<div><small>이번 달 출석</small><b>'+mc+'일</b></div><div><small>연속 출석</small><b>'+streak()+'일</b></div><div><small>이번 달 푼 문항</small><b>'+tn+'</b></div>'}
  function draw(){var on=st().indexOf(TODAY)>=0;stp.disabled=on;stp.textContent=on?'오늘 출석 완료 ✓':'오늘 출석하기';
    q(M,'[data-sym]').textContent=y+'. '+p2(m+1);q(M,'[data-scal]').innerHTML=mcal();q(M,'[data-ssum]').innerHTML=sum()}
  function clk(){var d=new Date();q(M,'[data-clk]').textContent=ymd(d)+' '+p2(d.getHours())+':'+p2(d.getMinutes())+':'+p2(d.getSeconds())}
  stp.onclick=function(){var s=st();if(s.indexOf(TODAY)<0){s.push(TODAY);lsS('gx_stamp',s.slice(-800));toast('출석 도장을 찍었어요 · 연속 '+streak()+'일')}draw()};
  qa(M,'[data-sm]').forEach(function(b){b.onclick=function(){m+=+b.getAttribute('data-sm');if(m<0){m=11;y--}if(m>11){m=0;y++}draw()}});
  clk();setInterval(clk,1000);draw();
})()}
})();
