/* 홍라이프 기출 사이드바 (2026-12-20) — 방문자 수·원서접수 바로가기·기능 버튼·인기/새 기출·일정/공고/뉴스
   PC는 본문 오른쪽, 휴대폰은 본문 아래(+본문 위 기능 칩 줄). 데이터: /assets/gx/sb.json · /data/feed/*.json · 워커 /v */
(function(){
'use strict';
var API='https://hl-rate.85hongdongwoo.workers.dev';
var A=document.getElementById('gxsb'),C=document.getElementById('gxsb-c');if(!A)return;
var V=A.getAttribute('data-v')||'',CAT=A.getAttribute('data-cat')||'공무원',HERE=location.pathname;
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function p2(n){return(n<10?'0':'')+n}
function ymd(d){return d.getFullYear()+'-'+p2(d.getMonth()+1)+'-'+p2(d.getDate())}
var TODAY=ymd(new Date());
function dd(s){var a=s.split('-');return Math.round((new Date(+a[0],+a[1]-1,+a[2])-new Date(TODAY.slice(0,4),+TODAY.slice(5,7)-1,+TODAY.slice(8)))/864e5)}
function getJ(u){return fetch(u,{credentials:'omit'}).then(function(r){if(!r.ok)throw 0;return r.json()})}
var tt;function toast(m){var t=document.querySelector('.gx-toast');if(!t){t=document.createElement('div');t.className='gx-toast';t.setAttribute('role','status');document.body.appendChild(t)}t.textContent=m;t.hidden=false;clearTimeout(tt);tt=setTimeout(function(){t.hidden=true},2600)}
function ico(d,s){s=s||18;return '<svg width="'+s+'" height="'+s+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+d+'"/></svg>'}
/* 기능 버튼 15칸 (3열 × 5줄). 준비 중인 기능은 누르면 짧은 안내 */
var F={
 ai:['/ipsi/g/haeseol.html','AI 해설','M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8zM19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z'],
 cal:['/ipsi/g/calendar.html','일정/공고','M4 6h16v14H4zM4 10h16M9 3v4M15 3v4'],
 rnd:['','랜덤 문제','M4 7h4l8 10h4M4 17h4l2-2.5M14 9.5 16 7h4M18 5l2 2-2 2M18 15l2 2-2 2','랜덤 문제는 문항 나누기 작업 뒤에 열어요'],
 my:['','나만의 기출','M6 3h9l4 4v14H6zM14 3v5h5M9 13h7M9 17h5','나만의 기출 PDF 만들기는 준비 중이에요'],
 law:['/ipsi/g/law.html','법령검색','M12 4v16M5 8h14M7 8l-3 6h6zM17 8l-3 6h6zM8 20h8'],
 map:['','기출 연결 지도','M4 6a2 2 0 1 0 4 0a2 2 0 1 0-4 0M16 8a2 2 0 1 0 4 0a2 2 0 1 0-4 0M10 18a2 2 0 1 0 4 0a2 2 0 1 0-4 0M8 7l8 1M7 8l4 8M17 10l-4 6','기출 연결 지도는 개념 태그 작업 뒤에 열어요'],
 ox:['','OX카드','M4 5h16v14H4zM8 9l4 6M12 9l-4 6M14 12a2 2 0 1 0 4 0a2 2 0 1 0-4 0','OX카드는 준비 중이에요'],
 nt:['/ipsi/g/support.html#c=공지','공지','M4 10v4h3l6 4V6L7 10zM17 9a4 4 0 0 1 0 6'],
 qa:['/ipsi/g/support.html#c=질문','질문','M12 21a9 9 0 1 0-9-9c0 1.6.4 3 1.1 4.3L3 21l4.7-1.1A9 9 0 0 0 12 21zM9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .8-1 1.5M12 16h.01'],
 rq:['/ipsi/g/support.html#c=문제 요청','문제 요청','M6 3h12v18H6zM9 8h6M9 12h6M12 15v4M10 17h4'],
 fx:['/ipsi/g/support.html#c=기능 개선','기능 개선','M14.7 6.3a4 4 0 0 0-5.4 5.4L4 17l3 3 5.3-5.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.5-2.5z'],
 st:['/ipsi/g/stamp.html','출석체크','M5 4h14v16H5zM9 12l2 2 4-4'],
 js:['/ipsi/jeongsi-2027.html','정시 합격예측','M5 3h14v18H5zM8 7h8M8 11h2M12 11h2M16 11h0M8 15h2M12 15h2M8 18h8',0,1],
 md:['/ipsi/midae-jeongsi-2027.html','미대 정시','M12 3a9 9 0 1 0 0 18c1.1 0 1.6-.8 1.6-1.6 0-1-.8-1.4-.8-2.2 0-.9.7-1.6 1.6-1.6H17a4 4 0 0 0 4-4C21 6.6 17 3 12 3zM7.5 11a1 1 0 1 0 0-.1M10 7.5a1 1 0 1 0 0-.1M14.5 7.5a1 1 0 1 0 0-.1',0,1],
 jm:['/ipsi/jeonmun-jeongsi-2027.html','전문대 정시','M3 9l9-5 9 5-9 5zM7 11.5V16c1.5 1.4 3.2 2 5 2s3.5-.6 5-2v-4.5M21 9v6',0,1],
 gc:['/ipsi/suneung-2027.html','수능 등급컷','M4 20V10M10 20V4M16 20v-7M22 20H2',0,1]
};
var ORD=['ai','cal','law','nt','qa','rq','fx','st','js','jm','gc'];  // 2026-12-25: 미대 정시·OX카드 빼고 AI 해설 맨 앞 (사용자 요청)
  // 모든 페이지 같은 12칸 (2026-12-20) — 랜덤 문제·나만의 기출·기출 연결 지도는 뺌
function isOn(u){if(!u)return false;var p=u.split('#')[0];return p===HERE&&(!/#/.test(u)||decodeURIComponent(location.hash)===('#'+u.split('#')[1]))}
var grid='<div class="gs-grid">'+ORD.map(function(k){var f=F[k];var a=f[0]?'a href="'+f[0]+'"':'button type="button" data-soon="'+esc(f[3])+'"';
  return '<'+a+' class="gs-f'+(k==='ai'?' wide':'')+(f[4]?' calc':'')+(isOn(f[0])?' on':'')+'">'+ico(f[2])+'<span>'+f[1]+'</span>'+(f[0]?'':'<em>준비 중</em>')+'</'+(f[0]?'a':'button')+'>'}).join('')+'</div>';
var MORD=['ai','cal','js'].concat(ORD.filter(function(k){return k!=='ai'&&k!=='cal'&&k!=='js'}));  // 휴대폰 칩 줄: 정시 계산기를 2번째로 (2026-12-20)
if(C)C.innerHTML=MORD.filter(function(k){return F[k][0]}).map(function(k){var f=F[k];return '<a href="'+f[0]+'"'+(isOn(f[0])?' class="on"':'')+'>'+ico(f[2],15)+f[1]+'</a>'}).join('');
var LTAB=CAT==='대입'?'대입':CAT==='자격증'?'자격증':'공무원';
A.innerHTML='<div class="gs-box gs-vis" hidden><div><small>현재</small><b data-v="now"></b></div><div><small>오늘</small><b data-v="today"></b></div><div><small>어제</small><b data-v="yday"></b></div></div>'+
 '<div class="gs-box"><div class="gs-acc"><button type="button" data-acc="apply">원서접수 <i>+</i></button><button type="button" data-acc="local">지방청 <i>+</i></button><button type="button" data-acc="rel">관련 주소 <i>+</i></button></div>'+
 '<div class="gs-list" data-accl="apply" hidden><div class="gs-st">'+['공무원','자격증','대입'].map(function(t){return '<button type="button" data-lt="'+t+'"'+(t===LTAB?' class="on"':'')+'>'+t+'</button>'}).join('')+'</div><div data-ll></div></div>'+
 '<div class="gs-list" data-accl="local" hidden></div><div class="gs-list" data-accl="rel" hidden></div></div>'+
 '<div class="gs-box">'+grid+'</div>'+
 '<div class="gs-box"><div class="gs-tabs" data-tabs><button type="button" data-t="pop">인기 기출</button><button type="button" data-t="new">새로 올라온 기출</button></div><ol class="gs-ol" data-p="pop" hidden></ol><ol class="gs-ol" data-p="new" hidden></ol></div>'+
 '<div class="gs-box"><div class="gs-tabs" data-tabs><button type="button" data-t="news">뉴스</button><button type="button" class="on" data-t="dday">일정</button><button type="button" data-t="notice">공고</button></div>'+
 '<ul class="gs-ul" data-p="news" hidden></ul><ul class="gs-ul" data-p="dday"></ul><ul class="gs-ul" data-p="notice" hidden></ul><a class="gs-more" href="/ipsi/g/calendar.html">일정·공고 전체 보기 →</a></div>';
function q(s){return A.querySelector(s)}function qa(r,s){return[].slice.call(r.querySelectorAll(s))}
function tabs(box,t){qa(box,'[data-tabs] button').forEach(function(b){b.classList.toggle('on',b.getAttribute('data-t')===t)});qa(box,'[data-p]').forEach(function(p){p.hidden=p.getAttribute('data-p')!==t})}
qa(A,'[data-tabs]').forEach(function(tb){qa(tb,'button').forEach(function(b){b.onclick=function(){tabs(tb.parentNode,b.getAttribute('data-t'))}})});
qa(A,'[data-soon]').forEach(function(b){b.onclick=function(){toast(b.getAttribute('data-soon'))}});
qa(A,'[data-acc]').forEach(function(b){b.onclick=function(){var k=b.getAttribute('data-acc'),l=q('[data-accl="'+k+'"]'),open=l.hidden;
  qa(A,'[data-accl]').forEach(function(x){x.hidden=true});qa(A,'[data-acc]').forEach(function(x){x.classList.remove('on');x.querySelector('i').textContent='+'});
  if(open){l.hidden=false;b.classList.add('on');b.querySelector('i').textContent='−'}}});
function lk(x){return '<a href="'+esc(x[2])+'" target="_blank" rel="noopener">'+esc(x[0])+(x[1]?'<small>'+esc(x[1])+'</small>':'')+'</a>'}
getJ('/assets/gx/sb.json?v='+V).then(function(D){
  var L=D.links||{};
  function ll(t){q('[data-ll]').innerHTML=(L[t]||[]).map(lk).join('');qa(A,'[data-lt]').forEach(function(b){b.classList.toggle('on',b.getAttribute('data-lt')===t)})}
  qa(A,'[data-lt]').forEach(function(b){b.onclick=function(){ll(b.getAttribute('data-lt'))}});ll(LTAB);
  q('[data-accl="local"]').innerHTML=(D.local||[]).map(lk).join('');
  q('[data-accl="rel"]').innerHTML=(D.rel||[]).map(lk).join('');
  var up=(D.ev||[]).filter(function(e){return e.k==='시험'&&e.s>=TODAY}).sort(function(a,b){var ca=a.g===CAT?0:1,cb=b.g===CAT?0:1;return a.s<b.s?-1:a.s>b.s?1:ca-cb}).slice(0,8);
  q('[data-p="dday"]').innerHTML=up.length?up.map(function(e){var n=dd(e.s);return '<li><i class="gs-dch'+(n<=14?' near':'')+'">'+(n?'D-'+n:'D-DAY')+'</i><span title="'+esc(e.t)+'">'+esc(e.t)+'</span><small>'+e.s.slice(5).replace('-','/')+'</small></li>'}).join(''):'<li><span>다가오는 시험 일정이 아직 없어요</span></li>';
  var nw=D.new||[];
  q('[data-p="new"]').innerHTML=nw.slice(0,10).map(function(x){return '<li><a href="'+esc(x[1])+'" title="'+esc(x[0])+'">'+esc(x[0])+'</a><small>'+esc(x[2].slice(5).replace('-','.'))+'</small></li>'}).join('');
  // 인기: 실제 풀이 횟수(워커 /v/top). 모인 수가 적으면 '새로 올라온 기출'을 먼저
  var pop=A.querySelector('[data-p="pop"]').parentNode;tabs(pop,'new');
  getJ(API+'/v/top').then(function(T){var top=(T&&T.top||[]).filter(function(x){return x[1]>0});if(!top.length){q('[data-p="pop"]').innerHTML='<li><span>풀이 기록이 모이면 많이 푼 순서로 보여 줘요</span></li>';return}
    return getJ('/assets/gx/titles.json?v='+V).then(function(TI){var rows=top.filter(function(x){return TI[x[0]]}).slice(0,10);
      q('[data-p="pop"]').innerHTML=rows.length?rows.map(function(x){return '<li><a href="'+esc(x[0])+'" title="'+esc(TI[x[0]])+'">'+esc(TI[x[0]])+'</a><small>'+x[1].toLocaleString()+'회</small></li>'}).join(''):'<li><span>풀이 기록이 모이면 많이 푼 순서로 보여 줘요</span></li>';
      var sum=top.reduce(function(s,x){return s+x[1]},0);if(rows.length>=5&&sum>=30)tabs(pop,'pop')})}).catch(function(){q('[data-p="pop"]').innerHTML='<li><span>지금은 인기 기출을 불러오지 못했어요</span></li>'});
}).catch(function(){});
function feed(name,sel,fn){getJ('/data/feed/'+name+'.json?d='+TODAY).then(function(J){var it=(J&&J.items||[]).slice(0,8);q(sel).innerHTML=it.length?it.map(fn).join(''):'<li><span>새 소식이 없어요</span></li>'}).catch(function(){q(sel).innerHTML='<li><span>지금은 불러오지 못했어요</span></li>'})}
feed('notice','[data-p="notice"]',function(x){return '<li>'+(x.h?'<i class="gs-hb">'+esc(x.h)+'</i>':'')+'<a href="'+esc(x.u)+'" target="_blank" rel="noopener nofollow" title="'+esc(x.t)+'">'+esc(x.t)+'</a><small>'+esc((x.d||'').slice(5).replace('-','.'))+'</small></li>'});
feed('news','[data-p="news"]',function(x){return '<li><a href="'+esc(x.u)+'" target="_blank" rel="noopener nofollow" title="'+esc(x.t)+(x.s?' — '+esc(x.s):'')+'">'+esc(x.t)+'</a><small>'+esc((x.d||'').slice(5).replace('-','.'))+'</small></li>'});
// 방문자 수: 실제 집계만. 워커가 답하지 않으면 칸을 숨긴 채로 둔다
var first=0;try{if(localStorage.getItem('gx_vd')!==TODAY){localStorage.setItem('gx_vd',TODAY);first=1}}catch(e){}
function SHOWV(x,old){var b=q('.gs-vis');if(!b)return;['now','today','yday'].forEach(function(k){var e=b.querySelector('[data-v="'+k+'"]');if(e)e.textContent=(old&&k==='now')||x[k]==='–'?'–':(+x[k]||0).toLocaleString()});b.title=old?('잠시 집계가 멈춰서 '+new Date(old).toTimeString().slice(0,5)+' 기준 숫자예요'):'';b.hidden=false}getJ(API+'/v?n='+first+(function(){try{var v=localStorage.getItem('hl_vid');if(!v){v=Math.random().toString(36).slice(2,12)+Date.now().toString(36);localStorage.setItem('hl_vid',v)}return '&id='+v}catch(e){return ''}})()).then(function(x){if(!x||typeof x.today!=='number')throw 0;try{localStorage.setItem('hl_vlast',JSON.stringify({t:Date.now(),d:TODAY,x:x}))}catch(e){}if(Math.max(+x.today||0,+x.yday||0)<100)return;SHOWV(x)}).catch(function(){function use(L){if(L&&L.x&&Date.now()-L.t<36*3600e3&&Math.max(+L.x.today||0,+L.x.yday||0)>=100){SHOWV(L.d===TODAY?L.x:{now:'–',today:'–',yday:L.x.today},L.t);return true}}var L=null;try{L=JSON.parse(localStorage.getItem('hl_vlast')||'null')}catch(e){}if(!use(L))fetch('/assets/gx/vlast.json',{cache:'no-cache'}).then(function(r){return r.json()}).then(use).catch(function(){})});
})();
