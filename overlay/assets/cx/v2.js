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
 var tool=document.getElementById('tool')||(M&&M.classList.contains('cx-tool')?$('.card.tool',M)||$('section.card',M):null),hd=$('header.top',M);
 var PAL=[['#FF9A7B','#C94C7C'],['#45C1A0','#1E7A57'],['#FFB86B','#E0567A'],['#6A6EE0','#2F3590'],['#4FB3D9','#1F6FA8'],['#B08AF0','#6D3FC0']];
 function pal(s){var h=0;for(var i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))>>>0;return PAL[h%PAL.length]}
 function kwd(n){n=(n||'').replace(/\(.*?\)/g,'').replace(/\s*(양식|만들기|작성|계산기|계산|무료|온라인|도구|변환기?)\s*/g,' ').trim();var w=n.split(/\s+/);var k=w.slice(0,2).join(' ');if(k.length>7)k=w[0];return k.slice(0,9)}
 function th(h){h=(h||'').split('?')[0];var an=h.split('#');h=an[0].replace(/^\//,'');if(!h||/\/$/.test(h))h+='index';return '/assets/art/hl/lt/'+h.replace(/\.html$/,'').replace(/\//g,'__')+(an[1]?'__'+an[1]:'')+'.webp'}
 function dirOf(h){return ((h||'').split('/')[1]||'doc').replace(/\.html$/,'')}

 /* ---------- 두 번째 페이지 (도구 하나) ---------- */
 if(tool&&hd&&!hd.classList.contains('hub')){
  var h1=$('h1',hd),ld=$('.lead',hd),cr=$('.crumb',hd),sf=$('.safe',hd);
  var nm=h1?h1.textContent.replace(/\s+/g,' ').trim():document.title;
  var tx=[].slice.call(tool.querySelectorAll('button,a[download],a.btn')).map(function(b){return b.textContent}).filter(function(t){return /받기|저장|내보내기|다운/.test(t)}).join(' '),ch=['무료','가입 없음'];
  [['PDF','PDF'],['워드','워드'],['엑셀','엑셀'],['HWP','한글'],['PNG','PNG'],['SVG','SVG'],['JPG','JPG'],['.ics','캘린더']].forEach(function(f){if(tx.indexOf(f[0])>=0&&ch.length<5)ch.push(f[1]+' 저장')});
  var shot=$('.xp-shot img',M),shotSrc=shot?(shot.currentSrc||shot.getAttribute('src')):'';
  if(shot&&shot.getAttribute('srcset')){var m=shot.getAttribute('srcset').match(/(\S+)\s+816w/);if(m)shotSrc=m[1]}
  var lead=ld?ld.textContent.trim():'';var m1=lead.match(/^.*?[.요](?=\s|$)/);var short=(m1?m1[0]:lead);if(short.length>90)short=short.slice(0,89)+'…';
  var H=el('<section class="h2hero h2v" data-k="'+E(K)+'"><div>'+(cr?'<p class="cr">'+cr.innerHTML+'</p>':'')+
   '<div class="h2id"><div class="h2ic"><img src="'+ART+'" alt=""></div><div class="h2nm"></div></div>'+
   '<div class="h2chip">'+ch.map(function(c){return '<span>'+E(c)+'</span>'}).join('')+'</div>'+
   '<div class="h2bt"><a class="p" href="#tool">→ 바로 쓰기</a><a class="s" href="#hl-inst">앱으로 설치</a></div>'+
   '<div class="h2sb"><button type="button" data-fav>☆ 즐겨찾기</button><button type="button" data-share>↗ 친구에게 보내기</button></div>'+
   (sf?'<p class="h2sf">🔒 '+E(sf.textContent.trim())+'</p>':'')+'</div>'+
   '<div class="h2f h2fd" style="--a:'+pal(P)[0]+';--b:'+pal(P)[1]+'"><span class="pl">'+E((cr&&$$('a',cr).pop()||{}).textContent||'도구')+'</span><h3>'+E(nm)+'</h3><p>'+E(short)+'</p>'+'<span class="shot"><span class="ph">'+E(kwd(nm)||nm)+'</span><span class="sc"><img class="pt" src="'+th(P)+'" alt="" onerror="this.closest(\'.h2f\').classList.add(\'noth\')"><span class="nf"><img src="'+ART+'" alt=""><em>'+E(short)+'</em></span></span></span>'+('<img class="ar" src="'+ART+'" alt="">')+'<a class="ft" href="#tool"><span class="lg"><img src="'+ART+'" alt=""></span><div><b>바로 쓰기 →</b><span>무료 · 가입 없음</span></div></a></div></section>');
  // h1·소개 글은 그대로 옮겨서 검색에 보이는 글자가 줄지 않게
  var box=$('.h2nm',H);if(h1)box.appendChild(h1);if(ld){ld.className='ld';box.appendChild(ld)}
  hd.parentNode.insertBefore(H,hd);hd.hidden=true;
  art(DIR,function(u){$$('img',H).forEach(function(i){if(/\/ln-/.test(i.getAttribute('src')))i.src=u})});
  try{var F=JSON.parse(localStorage.getItem('hl_fav')||'[]')}catch(e){F=[]}if(!Array.isArray(F))F=[];
  var fb=$('[data-fav]',H);function fv(){fb.textContent=(F.indexOf(P)>=0?'★ 즐겨찾기됨':'☆ 즐겨찾기')}fv();
  fb.onclick=function(){var i=F.indexOf(P);if(i>=0)F.splice(i,1);else F.unshift(P);try{localStorage.setItem('hl_fav',JSON.stringify(F.slice(0,50)))}catch(e){}fv()};
  $('[data-share]',H).onclick=function(){var u=location.origin+P;if(navigator.share){navigator.share({title:nm,url:u}).catch(function(){})}else if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){this.textContent='✓ 링크 복사됨'}.bind(this)).catch(function(){})}};
  // 설치 안내 칸(#hl-inst)이 없는 페이지에서는 '앱으로 설치' 버튼을 숨김 (눌러도 아무 데도 안 가는 것 방지)
  var ck=function(){setTimeout(function(){if(!document.getElementById('hl-inst')){var b=$('.h2bt .dl',H)||$('.h2bt .s',H);if(b)b.hidden=true}},800)};if(document.readyState==='complete')ck();else window.addEventListener('load',ck);
  // 함께 쓰면 좋은 도구 → 아이콘 카드
  var rel=$('.card.rel',M);
  if(rel){var L=$$('li a',rel).slice(0,6);if(L.length){
   var S=el('<section class="h2v" data-k="'+E(K)+'"><h2 class="h2tt">비슷한 도구</h2><div class="h2sim">'+L.map(function(a){var h=a.getAttribute('href')||'',d=(h.split('/')[1]||'doc'),b=a.querySelector('b'),s=a.querySelector('span');var nmx=(b?b.textContent:a.textContent).trim(),pp=pal(h);return '<a href="'+E(h)+'"><span class="cvs"><span class="cv L3" style="--a:'+pp[0]+';--b:'+pp[1]+'"><span class="pp"><span class="ph">'+E(kwd(nmx)||nmx)+'</span><span class="sc"><img alt="" loading="lazy" src="'+E(th(h))+'" onerror="this.closest(\'.cv\').classList.add(\'noimg\');this.remove()"></span><i></i><i style="width:78%"></i><i style="width:60%"></i></span></span><i class="ic"><img src="/assets/art/hl/ln-'+E(d)+'.svg" alt="" onerror="this.src=\'/assets/art/hl/ln-doc.svg\'"></i></span><b>'+E(b?b.textContent:a.textContent)+'</b><span>'+E(s?s.textContent:'')+'</span></a>'}).join('')+'</div></section>');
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
   '<a class="h2f" href="'+E(fe[0].h)+'" style="--a:'+pal(fe[0].h)[0]+';--b:'+pal(fe[0].h)[1]+'"><span class="pl sw">'+E('추천 1 · '+(fe[0].c||'도구'))+'</span><span class="dt">'+fe.map(function(_,i){return '<i class="'+(i?'':'on')+'"></i>'}).join('')+'</span><h3 class="sw">'+E(fe[0].n)+'</h3><p class="sw">'+E(fe[0].d)+'</p><span class="shot sw"><img class="pt" src="'+E(th(fe[0].h))+'" alt="" onerror="this.closest(\'.h2f\').classList.add(\'noth\')"></span><span class="bi sw">'+fe[0].lg+'</span><div class="ft sw">'+fe[0].lg+'<div><b>바로 쓰기 →</b><span>무료 · 가입 없음</span></div></div></a>'+
   '<div class="h2s">'+D.slice(1,3).map(function(x,i){var s=SIDE[i];return '<a class="h2c" href="'+E(x.h)+'" style="--bg:'+s[0]+';--bd:'+s[1]+';--fg:'+s[2]+'"><img class="pt" src="'+E(th(x.h))+'" alt="" loading="lazy" onerror="this.remove()"><div class="r">'+x.lg+'<span>'+E(x.c)+'</span></div><b>'+E(x.n)+'</b><small>'+E(x.d)+'</small></a>'}).join('')+'</div></div>'+
   '<div class="h2rw">'+D.slice(3,9).map(function(x,i){return '<a href="'+E(x.h)+'"><i class="n">'+(i+4)+'</i>'+x.lg+'<div><b>'+E(x.n)+'</b><span>'+E(x.d||x.c)+'</span></div><em>열기</em></a>'}).join('')+'</div></section>';
  var T=el(h);list.parentNode.insertBefore(T,list);
  // 큰 카드: 5개를 4.5초마다 부드럽게 넘김 (마우스를 올리면 멈춤)
  var f=$('.h2f',T),k=0,stop=false;f.onmouseenter=function(){stop=true};f.onmouseleave=function(){stop=false};
  if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches))setInterval(function(){if(stop||document.hidden)return;k=(k+1)%fe.length;var x=fe[k];f.classList.add('fd');setTimeout(function(){f.href=x.h;f.style.setProperty('--a',pal(x.h)[0]);f.style.setProperty('--b',pal(x.h)[1]);$('.pl',f).textContent='추천 '+(k+1)+' · '+(x.c||'도구');$('h3',f).textContent=x.n;$('p',f).textContent=x.d;f.classList.remove('noth');var im=$('img.pt',f);im.src=th(x.h);$('.bi',f).innerHTML=x.lg;var ft=$('.ft',f);ft.innerHTML=x.lg+'<div><b>바로 쓰기 →</b><span>무료 · 가입 없음</span></div>';$$('.dt i',f).forEach(function(d,i){d.classList.toggle('on',i===k)});f.classList.remove('fd')},350)},4500);
  $$('.h2c,.h2rw a',T).forEach(reveal);

  // 전체 도구 카드 위쪽에 도구 화면 그림 (휴대폰 화면 전체가 보이게, 아이콘이 가리지 않게)
  var TINT=['#FFF1EE','#EAF8F2','#FFF6E6','#EEF0FF','#EAF5FC','#F5EEFD'];function hh(s){var h=0;for(var i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))>>>0;return h}
  function kw(n){n=n.replace(/\(.*?\)/g,'').replace(/\s*(양식|만들기|작성|계산기|계산|무료|온라인|도구|변환기?)\s*/g,' ').trim();var w=n.split(/\s+/);var k=w.slice(0,2).join(' ');if(k.length>7)k=w[0];return k.slice(0,9)}
  L.forEach(function(a){if(a.querySelector('.th'))return;var h=a.getAttribute('href')||'',b=a.querySelector('b'),n=b?b.textContent.trim():'',c=hh(h)%6,lay=(function(r){return r<7?3:r-7})(hh(h+'#l')%10),P=PAL[c],lg=a.querySelector('.lg');
   var dk=a.getAttribute('data-k')||'',one=(dk.match(/\(([^()]+)\)\s*$/)||[])[1]||'';var t=document.createElement('span');t.className='th cvw';t.innerHTML='<span class="cv L'+lay+'" style="--a:'+P[0]+';--b:'+P[1]+';--t:'+TINT[c]+'"><span class="pp"><span class="ph">'+E(kw(n)||n)+'</span><span class="sc"><img alt="" loading="lazy" src="'+E(th(h))+'"></span><span class="q">'+E(one)+'</span><i></i><i style="width:78%"></i><i style="width:60%"></i></span></span>';
   var im=t.querySelector('img');im.onerror=function(){t.firstChild.classList.add('noimg');im.remove()};a.insertBefore(t,a.firstChild);if(lg){t.appendChild(lg);lg.classList.add('cvlg')}a.classList.add('hasth')});
  // 전체 도구 카드: 분류 색 표시 + HOT(추천 앞쪽 3개) · NEW(최근 보강) 표시
  var hot={};D.slice(0,3).forEach(function(x){hot[x.h]=1});
  L.forEach(function(a){var f=a.querySelector('.fm');if(f)a.setAttribute('data-c',f.textContent.trim());if(hot[a.getAttribute('href')])a.setAttribute('data-b','HOT')});
  fetch('/assets/cx/'+K+'.json?v='+((A&&A.getAttribute('data-v'))||'')).then(function(r){return r.json()}).then(function(J){var nw={};(J.recent||[]).forEach(function(x){nw[x[0]]=1});L.forEach(function(a){if(nw[a.getAttribute('href')]&&!a.getAttribute('data-b'))a.setAttribute('data-b','NEW')})}).catch(function(){});
  // 모음으로 찾아보기: 목록에 잘 안 보이던 모음 페이지
  var CO={office:[['/driver/','드라이버 다운로드 모음','프린터·그래픽카드 설치 방법','/dev/'],['/gov/','공문서·민원 도우미','위임장·주민센터 준비물','/gov/']],
   living:[['/gov/','공문서·민원 도우미','위임장 인쇄·대리 발급 예시','/gov/'],['/life/subsidy/eitc.html','근로장려금·자녀장려금','자격·금액·신청 기간 정리','/life/subsidy.html'],['/life/invest/pension-tax-credit.html','연금저축·IRP 세액공제','한도와 환급액 계산','/life/invest/pension-tax-credit.html']],
   cartrip:[['/drive/update/','자동차 내비 업데이트 모음','현대·기아·제네시스·테슬라 등','/drive/update/'],['/drive/','자동차·지도 도구','택시비·중간지점·노선 내비','/drive/parking.html'],['/trip/','홍라이프 여행픽','여행 특가·여행 경비','/trip/']],
   learn:[['/study/meal/seoul.html','지역별 학교 급식 랭킹','이번 주 인기 메뉴 TOP 20','/study/meal/seoul.html']],
   aidev:[['/driver/','드라이버 다운로드 모음','프린터·그래픽카드 설치 방법','/dev/']],
   fun:[['/game/','게임 계산기 모음','메이플·로아·가챠 확률','/game/'],['/test/','심리 테스트 모음','번아웃·애착유형·소비성향','/test/']]}[K]||[];
  var CB=['#FFF1EE','#EAF8F2','#FFF8E8','#EEF0FF','#EAF5FC','#F7F0FD'];
  if(CO.length){var cs=el('<section class="h2col h2v" data-k="'+E(K)+'"><h2>모음으로 찾아보기 <small>목록에 다 안 보이던 도구 묶음</small></h2><div>'+CO.map(function(c,i){return '<a href="'+E(c[0])+'" style="--cb:'+CB[i%CB.length]+'"><span class="im"><img src="'+E(th(c[3]))+'" alt="" loading="lazy" onerror="this.src=\'/assets/art/hl/ln-'+E(dirOf(c[0]))+'.svg\';this.className=\'ic\'"></span><b>'+E(c[1])+'</b><small>'+E(c[2])+'</small></a>'}).join('')+'</div></section>');list.parentNode.insertBefore(cs,list.nextSibling);$$('a',cs).forEach(reveal)}
  // 디자인·3D 도구: 문서·파일·디자인 첫 화면에 사진 카드로 따로 모아 보여 주기
  var DS=L.filter(function(a){var f=a.querySelector('.fm');return f&&f.textContent.trim()==='디자인'}).map(it);
  if(DS.length>=6){var dz=el('<section class="h2ds h2v" data-k="'+E(K)+'"><div class="hd"><h2>디자인·3D 도구 <small>'+DS.length+'개 · 3D 방 꾸미기·카드뉴스·포스터</small></h2><a href="/design/">전체 보기 →</a></div><div class="rw">'+DS.map(function(x,i){return '<a href="'+E(x.h)+'" style="--cb:'+CB[i%CB.length]+'"><span class="im"><img src="'+E(th(x.h))+'" alt="" loading="lazy" onerror="this.parentNode.innerHTML=\''+x.lg.replace(/'/g,"\\'").replace(/"/g,'&quot;')+'\'"></span><b>'+E(x.n)+'</b><small>'+E(x.d)+'</small></a>'}).join('')+'</div></section>');list.parentNode.insertBefore(dz,list.nextSibling)}
 }
// 2번째 페이지 블랙망고식: 앱 받기·정보 줄·미리보기(STEP)·이런 분께 (2026-12-22)
function bmDetail(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var E=function(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var H=$('.h2hero');if(!H){if((bmDetail.n=(bmDetail.n||0)+1)<25)setTimeout(bmDetail,150);return}if(H.dataset.bm)return;H.dataset.bm=1;
var M=$('main');
// 1) 앱 받기 버튼 (기기에 맞는 설치를 바로)
var bt=$('.h2bt',H);var go=$('.h2bt .p',H),ins=$('.h2bt .s',H);
if(ins){ins.className='dl';ins.innerHTML='<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11"/><path d="M7 10l5 5 5-5"/><path d="M5 20h14"/></svg>앱 받기';
 ins.onclick=function(e){var ua=navigator.userAgent,ios=/iPhone|iPad|iPod/.test(ua)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1),and=/Android/i.test(ua);var b=$('#hl-inst button.'+(ios?'i':and?'a':'p'))||$('#hl-inst button.me');if(!b)return;e.preventDefault();e.stopPropagation();b.click()};
 bt.insertBefore(ins,go);go.className='p2';go.textContent='바로 쓰기'}
// 2) 정보 줄: 분류 · 쓰는 곳 · 가격
var cr=$('.cr',H),cat=cr?($$('a',cr).pop()||{}).textContent:'';
var meta=document.createElement('div');meta.className='bmmeta';
meta.innerHTML=(cat?'<span><b>분류</b>'+E(cat)+'</span>':'')+'<span><b>쓰는 곳</b>웹 · 안드로이드 · 아이폰 · PC</span><span><b>가격</b>무료 · 가입 없음</span>';
var nm=$('.h2id',H);nm.parentNode.insertBefore(meta,nm.nextSibling);
// 3) 이런 분께 필요해요 ('~할 때 써요' 글에서)
var wp=$$('p',M).filter(function(p){return /때 써요/.test(p.textContent)})[0];
var who=[];if(wp){var s=wp.textContent.split(/때 써요/)[0];s=s.split(/[.?!]\s+/).pop();who=s.split(/때[,\s]+|\s+또는\s+/).map(function(x){return x.replace(/^\s*(이럴|이런|주로)\s*/,'').replace(/[,\s]+$/,'').trim()}).filter(function(x){var o=(x.match(/[(\[「‘“]/g)||[]).length,c=(x.match(/[)\]」’”]/g)||[]).length;return x.length>4&&x.length<=45&&o===c&&!/때$/.test(x)&&!/때문에$/.test(x)}).slice(0,3).map(function(x){return x+' 때'})}
// 4) 미리보기·이용 방법 (사용 방법 단계 그림)
var st=$$('.xp-step',M);
var html='';
if(st.length){html+='<section class="bmprev"><div class="hd"><h2>미리보기 · 이렇게 써요</h2><span>'+st.length+'단계</span></div><div class="rw">'+st.map(function(s,i){var im=$('img',s),t=$('.xp-stt',s);var tt=t?t.textContent.replace(/^\d+단계/,'').trim():'';return '<a href="#xp-2" class="it"><span class="im"><img src="'+E(im?im.getAttribute('src'):'')+'" alt="" loading="lazy"></span><b>STEP '+(i<9?'0':'')+(i+1)+'</b><span class="tt">'+E(tt)+'</span></a>'}).join('')+'</div></section>'}
if(who.length){html+='<section class="bmwho"><h2>이런 분께 필요해요</h2><ul>'+who.map(function(w){return '<li>'+E(w)+'</li>'}).join('')+'</ul></section>'}
if(html){var d=document.createElement('div');d.className='bmx';d.innerHTML=html;H.parentNode.insertBefore(d,H.nextSibling)}

}
if(!/^\/ipsi\//.test(location.pathname)&&!(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)){if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(bmDetail,0)});else setTimeout(bmDetail,0)}

function hlTidy(n){var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var M=$('main.cx-tool');if(!M)return;var H=$('.h2hero'),N=$('#cxn',M);if((!H||!N)&&(n||0)<25){setTimeout(function(){hlTidy((n||0)+1)},150);return}
if(N&&!N.dataset.fold){var q=$('.gxn-q',N);if(q){N.dataset.fold=1;N.classList.add('fold');var t=document.createElement('button');t.type='button';t.className='cxn-tg';t.textContent='분류 전체 보기 ▾';t.onclick=function(){var o=N.classList.toggle('fold');t.textContent=o?'분류 전체 보기 ▾':'분류 접기 ▴'};q.appendChild(t)}}
if(!H)return;var bt=$('.h2bt',H),sb=$('.h2sb',H);if(bt&&sb){$$('button',sb).forEach(function(b){b.classList.add('ic');if(!b.hasAttribute('data-fav'))b.textContent='↗ 공유';else b.textContent=(/★|됨|담김/.test(b.textContent)?'★ 담김':'☆ 담기');bt.appendChild(b)});sb.remove()}
$$('.h2chip span',H).forEach(function(s){if(/^(무료|가입 없음)$/.test(s.textContent.trim()))s.remove()})}
if(!/^\/ipsi\//.test(location.pathname)){if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(hlTidy,0)});else setTimeout(hlTidy,0)}
})();
