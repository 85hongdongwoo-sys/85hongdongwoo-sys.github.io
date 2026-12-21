/* 도구 페이지 새 틀 (2026-12-22) — 도구 화면(#tool)은 건드리지 않고 바깥만 바꿈. 시험·기출(/ipsi/)은 제외 */
(function(){
 var P=location.pathname;if(/^\/ipsi\//.test(P))return;
 var M=document.querySelector('main.cx-on');if(!M)return;
 var A=document.getElementById('cxsb'),K=(A&&A.getAttribute('data-cat'))||'office',R=document.documentElement;
 function $(s,r){return (r||document).querySelector(s)}function $$(s,r){return [].slice.call((r||document).querySelectorAll(s))}
 function E(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
 function el(h){var d=document.createElement('div');d.innerHTML=h;return d.firstChild}
 var DIR=(P.split('/')[1]||'').replace(/\.html$/,''),ART='/assets/art/hl/ln-'+(DIR||'doc')+'.svg';
 function art(d,cb){var i=new Image();i.onload=function(){cb('/assets/art/hl/ln-'+d+'.svg')};i.onerror=function(){cb('/assets/art/hl/ln-doc.svg')};i.src='/assets/art/hl/ln-'+d+'.svg'}
 var app=(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true;
 function reveal(n){if(!('IntersectionObserver' in window)){return}n.classList.add('h2up');var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');o.unobserve(e.target)}})},{rootMargin:'0px 0px -40px 0px'});o.observe(n)}
 var tool=document.getElementById('tool'),hd=$('header.top',M);
 var PAL=[['#FF9A7B','#C94C7C'],['#45C1A0','#1E7A57'],['#FFB86B','#E0567A'],['#6A6EE0','#2F3590'],['#4FB3D9','#1F6FA8'],['#B08AF0','#6D3FC0']];
 function pal(s){var h=0;for(var i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))>>>0;return PAL[h%PAL.length]}
 function dirOf(h){return ((h||'').split('/')[1]||'doc').replace(/\.html$/,'')}

 /* ---------- 두 번째 페이지 (도구 하나) ---------- */
 if(tool&&hd&&!hd.classList.contains('hub')){
  var h1=$('h1',hd),ld=$('.lead',hd),cr=$('.crumb',hd),sf=$('.safe',hd);
  var nm=h1?h1.textContent.replace(/\s+/g,' ').trim():document.title;
  var tx=tool.textContent,ch=['무료','가입 없음'];
  [['PDF','PDF'],['워드','워드'],['엑셀','엑셀'],['HWP','한글'],['PNG','PNG'],['SVG','SVG'],['JPG','JPG'],['.ics','캘린더']].forEach(function(f){if(tx.indexOf(f[0])>=0&&ch.length<5)ch.push(f[1]+' 저장')});
  if(ch.length<4)ch.push('휴대폰·PC');
  var shot=$('.xp-shot img',M),shotSrc=shot?(shot.currentSrc||shot.getAttribute('src')):'';
  if(shot&&shot.getAttribute('srcset')){var m=shot.getAttribute('srcset').match(/(\S+)\s+816w/);if(m)shotSrc=m[1]}
  var lead=ld?ld.textContent.trim():'';var m1=lead.match(/^.*?[.요](?=\s|$)/);var short=(m1?m1[0]:lead);if(short.length>90)short=short.slice(0,89)+'…';
  var H=el('<section class="h2hero h2v" data-k="'+E(K)+'"><div>'+(cr?'<p class="cr">'+cr.innerHTML+'</p>':'')+
   '<div class="h2id"><div class="h2ic"><img src="'+ART+'" alt=""></div><div class="h2nm"></div></div>'+
   '<div class="h2chip">'+ch.map(function(c){return '<span>'+E(c)+'</span>'}).join('')+'</div>'+
   '<div class="h2bt"><a class="p" href="#tool">→ 바로 쓰기</a><a class="s" href="#hl-inst">앱으로 설치</a></div>'+
   '<div class="h2sb"><button type="button" data-fav>☆ 즐겨찾기</button><button type="button" data-share>↗ 친구에게 보내기</button></div>'+
   (sf?'<p class="h2sf">🔒 '+E(sf.textContent.trim())+'</p>':'')+'</div>'+
   '<div class="h2f h2fd" style="--a:'+pal(P)[0]+';--b:'+pal(P)[1]+'"><span class="pl">'+E((cr&&$$('a',cr).pop()||{}).textContent||'도구')+'</span><h3>'+E(nm)+'</h3><p>'+E(short)+'</p>'+('<img class="ar" src="'+ART+'" alt="">')+'<a class="ft" href="#tool"><span class="lg"><img src="'+ART+'" alt=""></span><div><b>바로 쓰기 →</b><span>무료 · 가입 없음</span></div></a></div></section>');
  // h1·소개 글은 그대로 옮겨서 검색에 보이는 글자가 줄지 않게
  var box=$('.h2nm',H);if(h1)box.appendChild(h1);if(ld){ld.className='ld';box.appendChild(ld)}
  hd.parentNode.insertBefore(H,hd);hd.hidden=true;
  art(DIR,function(u){$$('img',H).forEach(function(i){if(/\/ln-/.test(i.getAttribute('src')))i.src=u})});
  try{var F=JSON.parse(localStorage.getItem('hl_fav')||'[]')}catch(e){F=[]}if(!Array.isArray(F))F=[];
  var fb=$('[data-fav]',H);function fv(){fb.textContent=(F.indexOf(P)>=0?'★ 즐겨찾기됨':'☆ 즐겨찾기')}fv();
  fb.onclick=function(){var i=F.indexOf(P);if(i>=0)F.splice(i,1);else F.unshift(P);try{localStorage.setItem('hl_fav',JSON.stringify(F.slice(0,50)))}catch(e){}fv()};
  $('[data-share]',H).onclick=function(){var u=location.origin+P;if(navigator.share){navigator.share({title:nm,url:u}).catch(function(){})}else if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){this.textContent='✓ 링크 복사됨'}.bind(this)).catch(function(){})}};
  // 설치 안내 칸(#hl-inst)이 없는 페이지에서는 '앱으로 설치' 버튼을 숨김 (눌러도 아무 데도 안 가는 것 방지)
  var ck=function(){setTimeout(function(){if(!document.getElementById('hl-inst')){var b=$('.h2bt .s',H);if(b)b.hidden=true}},800)};if(document.readyState==='complete')ck();else window.addEventListener('load',ck);
  // 함께 쓰면 좋은 도구 → 아이콘 카드
  var rel=$('.card.rel',M);
  if(rel){var L=$$('li a',rel).slice(0,6);if(L.length){
   var S=el('<section class="h2v" data-k="'+E(K)+'"><h2 class="h2tt">비슷한 도구</h2><div class="h2sim">'+L.map(function(a){var h=a.getAttribute('href')||'',d=(h.split('/')[1]||'doc'),b=a.querySelector('b'),s=a.querySelector('span');return '<a href="'+E(h)+'"><i><img src="/assets/art/hl/ln-'+E(d)+'.svg" alt="" onerror="this.src=\'/assets/art/hl/ln-doc.svg\'"></i><b>'+E(b?b.textContent:a.textContent)+'</b><span>'+E(s?s.textContent:'')+'</span></a>'}).join('')+'</div></section>');
   rel.parentNode.insertBefore(S,rel);rel.hidden=true;$$('.h2sim a',S).forEach(reveal)}}
  // 앱으로 열었을 때: 도구만
  if(app){R.classList.add('h2app');document.body.insertBefore(el('<div class="h2bar"><img src="'+ART+'" alt=""><b>'+E(nm)+'</b><a href="/" target="_blank" rel="noopener">홍라이프 도구 더 보기 ↗</a></div>'),document.body.firstChild);
   var xp=$('.xp-steps',M),xs=xp&&xp.closest('.gxsb-m > *');if(xs){xs.classList.add('h2keep','h2cl');var tg=el('<button type="button" class="h2tg">사용 방법 보기 ▾</button>');xs.insertBefore(tg,xs.firstChild);tg.onclick=function(){var c=xs.classList.toggle('h2cl');tg.textContent=c?'사용 방법 보기 ▾':'사용 방법 접기 ▴'};tool.parentNode.insertBefore(xs,tool.nextSibling)}
   var lk=$$('.h2sim a').slice(0,3);if(lk.length){var mo=el('<section class="h2more"><b>다른 도구도 쓰기</b><div>'+lk.map(function(a){return '<a href="'+E(a.getAttribute('href'))+'" target="_blank" rel="noopener">'+E($('b',a).textContent)+' ↗</a>'}).join('')+'</div></section>');var af=$('.h2keep')||tool;af.parentNode.insertBefore(mo,af.nextSibling)}}
 }

 /* ---------- 첫 번째 페이지 (분류 목록) ---------- */
 var list=document.getElementById('cx-list');
 if(list&&hd&&hd.classList.contains('hub')){
  R.classList.add('h2hub');
  var tries=0;(function wait(){var L=$$('#cxl > a.cx-i');if(!L.length){if(++tries<40)setTimeout(wait,150);return}build(L)})();
 }
 function build(L){
  function it(a){var b=a.querySelector('b'),fm=a.querySelector('.fm');var full=a.textContent.replace(/▶ 바로 쓰기/,'').replace(/\s+/g,' ').trim();var n=b?b.textContent.trim():full;
   var d=full.replace(n,'').replace(fm?fm.textContent:'','').trim().replace(/^[^가-힣A-Za-z0-9]+/,'').replace(/^[A-Z]{1,3}\s*→\s*/,'').replace(/^[^(]*\)\s*[·,]?\s*/,'');return {h:a.getAttribute('href'),lg:(a.querySelector('.lg')||{}).outerHTML||'',n:n,d:d,c:fm?fm.textContent.trim():''}}
  var D=L.slice(0,9).map(it);if(D.length<3)return;
  var SIDE=[['#EFFAF5','#C3E7D7','#1E7A57'],['#FFF8E8','#F6DFA6','#A0661A']];
  var fe=D.slice(0,5);
  var h='<section class="h2top h2v" data-k="'+E(K)+'"><div class="hd"><h2>추천 도구<small>많이 찾는 도구부터</small></h2></div><div class="h2g">'+
   '<a class="h2f" href="'+E(fe[0].h)+'" style="--a:'+pal(fe[0].h)[0]+';--b:'+pal(fe[0].h)[1]+'"><span class="pl sw">'+E(fe[0].c||'추천')+'</span><span class="dt">'+fe.map(function(_,i){return '<i class="'+(i?'':'on')+'"></i>'}).join('')+'</span><h3 class="sw">'+E(fe[0].n)+'</h3><p class="sw">'+E(fe[0].d)+'</p><img class="ar sw" src="/assets/art/hl/ln-'+E((fe[0].h.split('/')[1]||'doc'))+'.svg" alt="" onerror="this.src=\'/assets/art/hl/ln-doc.svg\'"><div class="ft sw">'+fe[0].lg+'<div><b>바로 쓰기 →</b><span>무료 · 가입 없음</span></div></div></a>'+
   '<div class="h2s">'+D.slice(1,3).map(function(x,i){var s=SIDE[i];return '<a class="h2c" href="'+E(x.h)+'" style="--bg:'+s[0]+';--bd:'+s[1]+';--fg:'+s[2]+'"><span class="ar">→</span><div class="r">'+x.lg+'<span>'+E(x.c)+'</span></div><b>'+E(x.n)+'</b><small>'+E(x.d)+'</small></a>'}).join('')+'</div></div>'+
   '<div class="h2rw">'+D.slice(3,9).map(function(x){return '<a href="'+E(x.h)+'">'+x.lg+'<div><b>'+E(x.n)+'</b><span>'+E(x.d||x.c)+'</span></div><em>열기</em></a>'}).join('')+'</div></section>';
  var T=el(h);list.parentNode.insertBefore(T,list);
  // 큰 카드: 5개를 4.5초마다 부드럽게 넘김 (마우스를 올리면 멈춤)
  var f=$('.h2f',T),k=0,stop=false;f.onmouseenter=function(){stop=true};f.onmouseleave=function(){stop=false};
  if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches))setInterval(function(){if(stop||document.hidden)return;k=(k+1)%fe.length;var x=fe[k];f.classList.add('fd');setTimeout(function(){f.href=x.h;f.style.setProperty('--a',pal(x.h)[0]);f.style.setProperty('--b',pal(x.h)[1]);$('.pl',f).textContent=x.c||'추천';$('h3',f).textContent=x.n;$('p',f).textContent=x.d;var im=$('img.ar',f);im.src='/assets/art/hl/ln-'+(x.h.split('/')[1]||'doc')+'.svg';var ft=$('.ft',f);ft.innerHTML=x.lg+'<div><b>바로 쓰기 →</b><span>무료 · 가입 없음</span></div>';$$('.dt i',f).forEach(function(d,i){d.classList.toggle('on',i===k)});f.classList.remove('fd')},350)},4500);
  $$('.h2c,.h2rw a',T).forEach(reveal);
 }
})();
