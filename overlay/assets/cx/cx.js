/* 카테고리 개편 (2026-12-20) — 기출 사이드바(/assets/gx/sb.js)와 같은 틀을 다른 카테고리에.
   사이드바·칩 줄·다음 단계 묶음·카테고리 첫 화면 목록·새 창(?w=1) 접기. 데이터: /assets/cx/<카테고리>.json */
(function(){
'use strict';
var API='https://hl-rate.85hongdongwoo.workers.dev';
var A=document.getElementById('cxsb'),C=document.getElementById('cxsb-c'),M=document.querySelector('main.cx-on')||document.querySelector('main.cx-hub');
var KEY=(A&&A.getAttribute('data-cat'))||(M&&M.getAttribute('data-cat'))||'office',V=(A&&A.getAttribute('data-v'))||'';
var HERE=location.pathname,QS=new URLSearchParams(location.search),W=QS.get('w')==='1';
var APP=!!(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true;
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function $(s,r){return (r||document).querySelector(s)}function $$(s,r){return [].slice.call((r||document).querySelectorAll(s))}
function getJ(u){return fetch(u,{credentials:'omit'}).then(function(r){if(!r.ok)throw 0;return r.json()})}
var tt;function toast(m){var t=$('.gx-toast');if(!t){t=document.createElement('div');t.className='gx-toast';t.setAttribute('role','status');document.body.appendChild(t)}t.textContent=m;t.hidden=false;clearTimeout(tt);tt=setTimeout(function(){t.hidden=true},1800)}
function ico(d,s){s=s||18;return '<svg width="'+s+'" height="'+s+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+d+'"/></svg>'}
var IC={doc:'M6 3h9l4 4v14H6zM14 3v5h5M9 13h7M9 17h5',xl:'M4 4h16v16H4zM4 10h16M10 4v16',nt:'M4 10v4h3l6 4V6L7 10zM17 9a4 4 0 0 1 0 6',qa:'M12 21a9 9 0 1 0-9-9c0 1.6.4 3 1.1 4.3L3 21l4.7-1.1A9 9 0 0 0 12 21z',rq:'M6 3h12v18H6zM9 8h6M9 12h6M12 15v4M10 17h4',fx:'M14.7 6.3a4 4 0 0 0-5.4 5.4L4 17l3 3 5.3-5.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.5-2.5z',chk:'M5 4h14v16H5zM9 12l2 2 4-4',star:'M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z',img:'M4 5h16v14H4zM4 16l5-5 4 4 3-3 4 4',txt:'M5 6h14M12 6v13M8 19h8',all:'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z'};
function gi(n){return /공지/.test(n)?IC.nt:/질문/.test(n)?IC.qa:/요청/.test(n)?IC.rq:/개선/.test(n)?IC.fx:/출석/.test(n)?IC.chk:/내가/.test(n)?IC.star:/엑셀/.test(n)?IC.xl:/사진|이미지/.test(n)?IC.img:/글자/.test(n)?IC.txt:IC.doc}
/* 새 창으로 열기: 기출 '바로 풀기'와 같은 방식. 주소(href)는 그대로라 검색엔진은 진짜 링크로 따라간다 */
function openW(href,name,extra){var u=href+(href.indexOf('?')>=0?'&':'?')+'w=1'+(extra||'');var w=window.open(u,name||'cxtool','width='+Math.min(1400,screen.availWidth)+',height='+screen.availHeight);if(w){try{w.focus()}catch(_){}return true}return false}

/* 새 창(?w=1)·앱으로 열었을 때: 도구 아래 설명·자주 묻는 질문·도움말 글을 한 줄씩 접는다 */
if(W||APP){var tool=$('#tool');var nodes=tool?[].slice.call(tool.parentNode.children):[];var after=false;
 nodes.forEach(function(n){if(n===tool){after=true;return}if(!after||n.tagName==='SCRIPT'||n.tagName==='STYLE'||n.classList.contains('cx-next'))return;
  if(n.classList.contains('hl-tg')){$$('section',n).forEach(fold);return}if(n.tagName==='SECTION'||n.tagName==='DIV')fold(n)});}
function fold(n){if(n.classList.contains('cx-fold'))return;var h=n.querySelector('h2');var t=h?h.textContent.trim():'더 보기';
 if(n.classList.contains('rel'))t='함께 쓰면 좋은 도구';var b=document.createElement('button');b.type='button';b.className='cx-fh';b.textContent=t;b.setAttribute('aria-expanded','false');
 b.onclick=function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o?'true':'false')};n.classList.add('cx-fold');n.insertBefore(b,n.firstChild)}

getJ('/assets/cx/'+KEY+'.json?v='+V).then(function(D){
 var CAT=D.cats||{},NM={};Object.keys(D.same||{}).forEach(function(k){D.same[k].forEach(function(x){NM[x[0]]=x[1]})});
 /* 다음 단계 묶음 (도구 안에서만) */
 var bi=QS.get('b'),si=+(QS.get('i')||0),bd=null;
 if(bi!==null&&D.bundles[+bi])bd={k:+bi,o:D.bundles[+bi]};else D.bundles.some(function(b,k){if(b.s.some(function(x){return x[0]===HERE})){bd={k:k,o:b};return true}});
 var tool=$('#tool');
 if(bd&&tool){var st=bd.o.s,cur=0;st.forEach(function(x,i){if(x[0]===HERE)cur=i});var sec=document.createElement('section');sec.className='cx-next';
  var prog='';if(W&&bi!==null&&cur>0){var pv=st[cur-1];prog='<div class="cx-prog"><a href="'+esc(pv[0])+'" data-step="'+(cur-1)+'">← 이전 단계</a><b>'+esc(bd.o.t)+'</b> · '+(cur+1)+'/'+st.length+' 단계<div class="bar"><i style="width:'+((cur+1)/st.length*100)+'%"></i></div></div>'}
  sec.innerHTML='<h2>'+esc(bd.o.t)+' · 다음 단계</h2><ol>'+st.map(function(x,i){var lab=esc(x[1])+(x[1]!==x[2]?' <small style="color:#6E7398">'+esc(x[2])+'</small>':'');
   return i===cur?'<li class="now"><span>'+lab+' (지금)</span></li>':'<li class="'+(i<cur&&W&&bi!==null?'done':'')+'"><a href="'+esc(x[0])+'" data-step="'+i+'">'+lab+(i>cur?'<em>▶ 바로 쓰기</em>':'')+'</a></li>'}).join('')+'</ol>';
  if(prog)tool.insertAdjacentHTML('beforebegin',prog);tool.parentNode.insertBefore(sec,tool.nextSibling);
  document.addEventListener('click',function(e){var a=e.target.closest('[data-step]');if(!a)return;if(openW(a.getAttribute('href'),'cxtool2','&b='+bd.k+'&i='+a.getAttribute('data-step')))e.preventDefault()});}
 /* 칩 줄: 보통은 이 카테고리 대표 도구, 새 창에서는 같은 분류 도구 */
 if(C){var chips;if(W&&CAT[HERE]){chips=(D.same[CAT[HERE]]||[]).slice(0,8).map(function(x){return[x[1],x[0],IC.doc]})}else{chips=[[D.name+' 전체',D.url,IC.all]].concat(D.chips.map(function(x){return[x[0],x[1],gi(x[0])]}))}
  C.innerHTML=chips.map(function(c){return '<a href="'+esc(c[1])+'"'+(c[1]===HERE?' class="on"':'')+'>'+ico(c[2],15)+esc(c[0])+'</a>'}).join('')}
 /* 사이드바: 기출과 같은 순서 — 방문자 · 바로가기 · 12칸 · 인기/새로 · 이번 달/공지 */
 if(A){var mo=(new Date()).getMonth()+1;
  A.innerHTML='<div class="gs-box gs-vis" hidden><div><small>현재</small><b data-v="now"></b></div><div><small>오늘</small><b data-v="today"></b></div><div><small>어제</small><b data-v="yday"></b></div></div>'+
  '<div class="gs-box"><div class="gs-acc">'+D.acc.map(function(a,i){return '<button type="button" data-acc="'+i+'">'+esc(a[0])+' <i>+</i></button>'}).join('')+'</div>'+D.acc.map(function(a,i){return '<div class="gs-list" data-accl="'+i+'" hidden>'+a[1].map(function(x){return '<a href="'+esc(x[2])+'" target="_blank" rel="noopener">'+esc(x[0])+'<small>'+esc(x[1])+'</small></a>'}).join('')+'</div>'}).join('')+'</div>'+
  '<div class="gs-box"><div class="gs-grid">'+D.grid.map(function(g){return g[1]?'<a href="'+esc(g[1])+'" class="gs-f'+(g[2]?' calc':'')+(g[1]===HERE?' on':'')+'">'+ico(gi(g[0]))+'<span>'+esc(g[0])+'</span></a>':'<button type="button" class="gs-f" data-soon="1">'+ico(gi(g[0]))+'<span>'+esc(g[0])+'</span><em>준비 중</em></button>'}).join('')+'</div></div>'+
  (D.hubs?'<div class="gs-box cx-hubs"><b>카테고리</b><div>'+D.hubs.map(function(h){return '<a href="'+esc(h[1])+'"'+(h[1]===D.url?' class="on"':'')+'>'+esc(h[0])+'</a>'}).join('')+'</div></div>':'')+
  '<div class="gs-box"><div class="gs-tabs" data-tabs><button type="button" data-t="pop">인기 도구</button><button type="button" class="on" data-t="new">새로 보강된 도구</button></div>'+
   '<ol class="gs-ol" data-p="pop" hidden><li><span>사용 기록이 모이면 많이 쓴 순서로 보여 줘요</span></li></ol><ol class="gs-ol" data-p="new">'+(D.recent.length?D.recent.map(function(x){return '<li><a href="'+esc(x[0])+'">'+esc(x[1]||NM[x[0]]||x[0])+'</a><small>'+esc(x[2].slice(5).replace('-','.'))+'</small></li>'}).join(''):'<li><span>곧 채워져요</span></li>')+'</ol></div>'+
  '<div class="gs-box"><div class="gs-tabs" data-tabs><button type="button" class="on" data-t="mo">'+mo+'월에 많이 찾는 것</button><button type="button" data-t="nt">공지</button></div>'+
   '<ul class="gs-ul" data-p="mo">'+(D.month[mo]||[]).map(function(n){return '<li><i class="gs-dch">'+mo+'월</i><a href="'+esc(D.url)+'?q='+encodeURIComponent(n)+'">'+esc(n)+'</a></li>'}).join('')+'</ul>'+
   '<ul class="gs-ul" data-p="nt" hidden><li><i class="gs-hb">공지</i><a href="'+esc(D.url)+'">'+esc(D.name)+' 첫 화면이 기출처럼 바뀌었어요</a></li><li><i class="gs-hb">안내</i><span>목록에서 누른 도구는 새 창으로 열려요</span></li><li><i class="gs-hb">요청</i><a href="/ipsi/g/support.html#c=문제 요청">필요한 도구를 남겨 주세요</a></li></ul>'+
   '<a class="gs-more" href="'+esc(D.url)+'">'+esc(D.name)+' 전체 보기 →</a></div>';
  $$('[data-tabs]',A).forEach(function(tb){$$('button',tb).forEach(function(b){b.onclick=function(){var box=tb.parentNode,t=b.getAttribute('data-t');$$('[data-tabs] button',box).forEach(function(x){x.classList.toggle('on',x===b)});$$('[data-p]',box).forEach(function(p){p.hidden=p.getAttribute('data-p')!==t})}})});
  $$('[data-acc]',A).forEach(function(b){b.onclick=function(){var k=b.getAttribute('data-acc'),l=$('[data-accl="'+k+'"]',A),open=l.hidden;$$('[data-accl]',A).forEach(function(x){x.hidden=true});$$('[data-acc]',A).forEach(function(x){x.classList.remove('on');x.querySelector('i').textContent='+'});if(open){l.hidden=false;b.classList.add('on');b.querySelector('i').textContent='−'}}});
  $$('[data-soon]',A).forEach(function(b){b.onclick=function(){toast('이 칸은 준비 중이에요. 곧 열어요.')}});
  // 방문자 수: 기출과 같은 집계. 워커가 답하지 않거나 적으면 숨김
  var TODAY=(function(d){return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)})(new Date()),first=0;try{if(localStorage.getItem('gx_vd')!==TODAY){localStorage.setItem('gx_vd',TODAY);first=1}}catch(e){}
  function SHOWV(x,old){var b=$('.gs-vis',A);if(!b)return;['now','today','yday'].forEach(function(k){var e=b.querySelector('[data-v="'+k+'"]');if(e)e.textContent=(old&&k==='now')||x[k]==='–'?'–':(+x[k]||0).toLocaleString()});b.title=old?('잠시 집계가 멈춰서 '+new Date(old).toTimeString().slice(0,5)+' 기준 숫자예요'):'';b.hidden=false}getJ(API+'/v?n='+first+(function(){try{var v=localStorage.getItem('hl_vid');if(!v){v=Math.random().toString(36).slice(2,12)+Date.now().toString(36);localStorage.setItem('hl_vid',v)}return '&id='+v}catch(e){return ''}})()).then(function(x){if(!x||typeof x.today!=='number')throw 0;try{localStorage.setItem('hl_vlast',JSON.stringify({t:Date.now(),d:TODAY,x:x}))}catch(e){}if(Math.max(+x.today||0,+x.yday||0)<100)return;SHOWV(x)}).catch(function(){function use(L){if(L&&L.x&&Date.now()-L.t<36*3600e3&&Math.max(+L.x.today||0,+L.x.yday||0)>=100){SHOWV(L.d===TODAY?L.x:{now:'–',today:'–',yday:L.x.today},L.t);return true}}var L=null;try{L=JSON.parse(localStorage.getItem('hl_vlast')||'null')}catch(e){}if(!use(L))fetch('/assets/gx/vlast.json',{cache:'no-cache'}).then(function(r){return r.json()}).then(use).catch(function(){})});
 }
 /* 카테고리 첫 화면: 분류 버튼 · 정렬 · 8개씩 · 검색 */
 var L=$('#cxl');if(L){var LD=$('#cxld');if(LD){try{L.insertAdjacentHTML('beforeend',JSON.parse(LD.textContent).join(''))}catch(e){}LD.remove()}var items=$$('.cx-i',L),f=QS.get('f')||'',srt=0,pg=0,PP=12,order0=items.slice(),abc=items.slice().sort(function(a,b){return a.querySelector('b').textContent.localeCompare(b.querySelector('b').textContent,'ko')});
  function pgBtns(np,pg){var B=function(i,t,c){return '<button type="button" data-p="'+i+'"'+(c?' class="'+c+'"':'')+'>'+t+'</button>'},o='',ks=[],i,last=-1;
   if(np<=7){for(i=0;i<np;i++)ks.push(i)}else{ks=[0];for(i=Math.max(1,pg-2);i<=Math.min(np-2,pg+2);i++)ks.push(i);ks.push(np-1)}
   if(pg>0)o+=B(pg-1,'‹ 이전','nav');ks.forEach(function(k){if(k-last>1)o+='<span class="gap">…</span>';o+=B(k,k+1,k===pg?'on':'');last=k});if(pg<np-1)o+=B(pg+1,'다음 ›','nav');return o}
  function draw(){var src=srt?abc:order0;src.forEach(function(x){L.appendChild(x)});var vis=src.filter(function(x){return !f||x.getAttribute('data-c')===f});
   var np=Math.ceil(vis.length/PP);if(pg>=np)pg=0;items.forEach(function(x){x.style.display='none'});vis.slice(pg*PP,pg*PP+PP).forEach(function(x){x.style.display=''});
   $('#cxnone').classList.toggle('on',!vis.length);$('#cxpg').innerHTML=np>1?pgBtns(np,pg):'';
   $$('#cxf>button').forEach(function(b){b.classList.toggle('on',b.getAttribute('data-f')===f)})}
  $('#cxf').addEventListener('click',function(e){var b=e.target.closest('button[data-f]');if(b){f=b.getAttribute('data-f');pg=0;draw();try{history.replaceState(null,'',f?'?f='+encodeURIComponent(f):location.pathname)}catch(_){}}});
  $('#cxs').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;srt=+b.getAttribute('data-s');$$('#cxs button').forEach(function(x){x.classList.toggle('on',x===b)});pg=0;draw()});
  $('#cxpg').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;pg=+b.getAttribute('data-p');draw();$('#cx-list').scrollIntoView({block:'start'})});
  draw();
  var q=$('#cxq'),res=$('#cxres');function search(){var v=q.value.trim().toLowerCase();if(!v){res.classList.remove('on');return}
   var hit=items.filter(function(x){return x.getAttribute('data-k').toLowerCase().indexOf(v)>=0}).slice(0,8);
   res.innerHTML=hit.length?hit.map(function(x){return '<a href="'+x.getAttribute('href')+'">'+esc(x.querySelector('b').textContent)+'<small>'+esc(x.getAttribute('data-c'))+'</small></a>'}).join(''):'<p>찾는 도구가 없어요. 도구 요청으로 남겨 주세요.</p>';res.classList.add('on')}
  q.addEventListener('input',search);if(QS.get('q')){q.value=QS.get('q');search()}
 }else{var q2=$('#cxq'),r2=$('#cxres');if(q2&&r2){var all=[];Object.keys(D.same||{}).forEach(function(k){D.same[k].forEach(function(x){all.push([x[0],x[1],k])})});
  q2.addEventListener('input',function(){var v=q2.value.trim().toLowerCase();if(!v){r2.classList.remove('on');return}var hit=all.filter(function(x){return x[1].toLowerCase().indexOf(v)>=0}).slice(0,8);
   r2.innerHTML=(hit.length?hit.map(function(x){return '<a href="'+esc(x[0])+'">'+esc(x[1])+'<small>'+esc(x[2])+'</small></a>'}).join(''):'<p>이 이름의 도구가 없어요.</p>')+'<a href="'+esc(D.url)+'?q='+encodeURIComponent(q2.value.trim())+'"><b>‘'+esc(q2.value.trim())+'’ 전체 결과 보기 →</b></a>';r2.classList.add('on')});
  q2.addEventListener('keydown',function(e){if(e.key==='Enter'){location.href=D.url+'?q='+encodeURIComponent(q2.value.trim())}})}}
}).catch(function(){});
/* 목록·검색 결과·분류 줄에서 누르면 새 창 (주소는 그대로) */
document.addEventListener('click',function(e){var a=e.target.closest('.cx-hub #cxl a.cx-i,.cx-hub #cxres a,.cx-hub .gxn-s a');if(!a||e.ctrlKey||e.metaKey||e.shiftKey)return;if(openW(a.getAttribute('href')))e.preventDefault()});
/* 새 틀 (2026-12-22): 도구 페이지 위쪽 소개·색 카드, 분류 첫 화면 추천 카드·카드 목록, 앱 모드 — 시험·기출 제외 */
if(!/^\/ipsi\//.test(location.pathname)){var l2=document.createElement('link');l2.rel='stylesheet';l2.href='/assets/cx/v2.css?v='+V;document.head.appendChild(l2);var s2=document.createElement('script');s2.src='/assets/cx/v2.js?v='+V;document.head.appendChild(s2)}
})();

/* 2026-12-23 카드 속 작은 그림: 그림 부분만 찾아서 칸에 꽉 차게 확대 */
(function(){
function fit(im){try{
 if(!im.naturalWidth)return;var W=im.naturalWidth,H=im.naturalHeight,c=document.createElement('canvas');c.width=W;c.height=H;
 var g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);var d=g.getImageData(0,0,W,H).data;
 var x0=Math.round(W*.1),x1=Math.round(W*.9),y0=Math.round(H*.22),y1=Math.round(H*.9);
 var bi=(Math.round(H*.24)*W+Math.round(W*.5))*4,br=d[bi],bg=d[bi+1],bb=d[bi+2],segs=[],cur=null,gap=0;
 for(var y=y0;y<y1;y++){var mn=1e9,mx=-1;for(var x=x0;x<x1;x++){var i=(y*W+x)*4;if(Math.abs(d[i]-br)+Math.abs(d[i+1]-bg)+Math.abs(d[i+2]-bb)>40){if(x<mn)mn=x;mx=x}}
  if(mx>=0){if(cur&&gap<10){cur.y1=y;cur.x0=Math.min(cur.x0,mn);cur.x1=Math.max(cur.x1,mx)}else{cur={y0:y,y1:y,x0:mn,x1:mx};segs.push(cur)}gap=0}else gap++}
 if(!segs.length)return;segs.sort(function(a,b){return (b.y1-b.y0)*(b.x1-b.x0)-(a.y1-a.y0)*(a.x1-a.x0)});var q=segs[0];
 if(q.x1-q.x0<W*.2)return;var s=im.style;
 s.setProperty('--bw',q.x1-q.x0+10);s.setProperty('--bh',q.y1-q.y0+10);s.setProperty('--ih',H);
 s.setProperty('--cx',((q.x0+q.x1)/2/W*100).toFixed(1)+'%');s.setProperty('--cy',((q.y0+q.y1)/2/H*100).toFixed(1)+'%');
 im.parentNode.style.background='rgb('+br+','+bg+','+bb+')';im.classList.add('zf');
}catch(e){}}
function run(){document.querySelectorAll('#cxl .th.cvw .sc img,.h2sim .cvs .sc img').forEach(function(im){if(im.classList.contains('zf'))return;if(im.complete)fit(im);else im.addEventListener('load',function(){fit(im)},{once:true})})}
if(document.readyState!='loading')run();else document.addEventListener('DOMContentLoaded',run);
setTimeout(run,1500);setTimeout(run,4000);
})();
/* 2026-12-24 그림 카드 표시(imgc·imgh): 카드 그림(-card.webp)이 깔린 카드만 골라 손질 */
(function(){
 function isImg(e){try{return /-card\.webp/.test(getComputedStyle(e).backgroundImage)}catch(x){return false}}
 function mark(){document.querySelectorAll('#cxl>a.cx-i').forEach(function(a){var t=a.querySelector('.th');if(t)a.classList.toggle('imgc',isImg(t))});
  document.querySelectorAll('.h2top .h2f').forEach(function(f){f.classList.toggle('imgh',isImg(f))})}
 function start(){mark();var f=document.querySelector('.h2top .h2f');if(f&&window.MutationObserver)new MutationObserver(mark).observe(f,{attributes:true,attributeFilter:['href','style']});}
 [300,1200,3000].forEach(function(t){setTimeout(start,t)});
})();
