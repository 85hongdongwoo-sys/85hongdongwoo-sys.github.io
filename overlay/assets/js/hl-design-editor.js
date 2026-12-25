/*! hl-design-editor.js v2 — 홍라이프 디자인 편집기 (SNS 프로필·커버 / 현수막·배너 공용)
 * 편집 엔진: fabric.js 5.3.0 — MIT — https://github.com/fabricjs/fabric.js
 * PDF 저장: jsPDF 2.5.2 (MIT) + svg2pdf.js 2.2.4 (MIT) + opentype.js 1.3.4 (MIT, 글자를 윤곽선으로)
 * 아이콘: Lucide 0.469.0 (ISC), Tabler Icons 3.x (MIT) · 3D 그림: Fluent Emoji (Microsoft, MIT) · 사람 그림: Open Peeps (CC0)
 * 배경 무늬: Hero Patterns (Steve Schoger, CC BY 4.0)
 * 맞춤선(스냅)은 fabric.js 예제 aligning_guidelines.js(MIT)의 방식을 바탕으로 새로 고쳐 씀.
 * 글꼴: @fontsource 한국어 글꼴(SIL OFL 1.1), Pretendard(OFL), 여기어때 잘난체·티몬 몬소리체(제작사 무료 배포)
 * 사진·글·디자인은 서버로 보내지 않고 브라우저 안에서만 처리해요. */
(function(){
'use strict';
var CDN={
  fabric:'https://cdn.jsdelivr.net/npm/fabric@5.3.0/dist/fabric.min.js',
  jspdf:'https://cdn.jsdelivr.net/npm/jspdf@2.5.2/dist/jspdf.umd.min.js',
  svg2pdf:'https://cdn.jsdelivr.net/npm/svg2pdf.js@2.2.4/dist/svg2pdf.umd.min.js',
  opentype:'https://cdn.jsdelivr.net/npm/opentype.js@1.3.4/dist/opentype.min.js',
  icon:'https://cdn.jsdelivr.net/npm/lucide-static@0.469.0/icons/',
  npm:'https://cdn.jsdelivr.net/npm/',
  pretendard:'https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/'
};
var BASE='/assets/design-lib/';
var UI_ICONS={"undo-2":"<path d=\"M9 14 4 9l5-5\" /> <path d=\"M4 9h10.5a5.5 5.5 0 0 1 5.5 5.5a5.5 5.5 0 0 1-5.5 5.5H11\" />","redo-2":"<path d=\"m15 14 5-5-5-5\" /> <path d=\"M20 9H9.5A5.5 5.5 0 0 0 4 14.5A5.5 5.5 0 0 0 9.5 20H13\" />","trash-2":"<path d=\"M3 6h18\" /> <path d=\"M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6\" /> <path d=\"M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2\" /> <line x1=\"10\" x2=\"10\" y1=\"11\" y2=\"17\" /> <line x1=\"14\" x2=\"14\" y1=\"11\" y2=\"17\" />","copy":"<rect width=\"14\" height=\"14\" x=\"8\" y=\"8\" rx=\"2\" ry=\"2\" /> <path d=\"M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2\" />","lock":"<rect width=\"18\" height=\"11\" x=\"3\" y=\"11\" rx=\"2\" ry=\"2\" /> <path d=\"M7 11V7a5 5 0 0 1 10 0v4\" />","lock-open":"<rect width=\"18\" height=\"11\" x=\"3\" y=\"11\" rx=\"2\" ry=\"2\" /> <path d=\"M7 11V7a5 5 0 0 1 9.9-1\" />","eye":"<path d=\"M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0\" /> <circle cx=\"12\" cy=\"12\" r=\"3\" />","eye-off":"<path d=\"M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.747 10.747 0 0 1-1.444 2.49\" /> <path d=\"M14.084 14.158a3 3 0 0 1-4.242-4.242\" /> <path d=\"M17.479 17.499a10.75 10.75 0 0 1-15.417-5.151 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 4.446-5.143\" /> <path d=\"m2 2 20 20\" />","chevron-up":"<path d=\"m18 15-6-6-6 6\" />","chevron-down":"<path d=\"m6 9 6 6 6-6\" />","type":"<polyline points=\"4 7 4 4 20 4 20 7\" /> <line x1=\"9\" x2=\"15\" y1=\"20\" y2=\"20\" /> <line x1=\"12\" x2=\"12\" y1=\"4\" y2=\"20\" />","shapes":"<path d=\"M8.3 10a.7.7 0 0 1-.626-1.079L11.4 3a.7.7 0 0 1 1.198-.043L16.3 8.9a.7.7 0 0 1-.572 1.1Z\" /> <rect x=\"3\" y=\"14\" width=\"7\" height=\"7\" rx=\"1\" /> <circle cx=\"17.5\" cy=\"17.5\" r=\"3.5\" />","image":"<rect width=\"18\" height=\"18\" x=\"3\" y=\"3\" rx=\"2\" ry=\"2\" /> <circle cx=\"9\" cy=\"9\" r=\"2\" /> <path d=\"m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21\" />","layers":"<path d=\"M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83z\" /> <path d=\"M2 12a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 12\" /> <path d=\"M2 17a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 17\" />","layout-template":"<rect width=\"18\" height=\"7\" x=\"3\" y=\"3\" rx=\"1\" /> <rect width=\"9\" height=\"7\" x=\"3\" y=\"14\" rx=\"1\" /> <rect width=\"5\" height=\"7\" x=\"16\" y=\"14\" rx=\"1\" />","palette":"<circle cx=\"13.5\" cy=\"6.5\" r=\".5\" fill=\"currentColor\" /> <circle cx=\"17.5\" cy=\"10.5\" r=\".5\" fill=\"currentColor\" /> <circle cx=\"8.5\" cy=\"7.5\" r=\".5\" fill=\"currentColor\" /> <circle cx=\"6.5\" cy=\"12.5\" r=\".5\" fill=\"currentColor\" /> <path d=\"M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z\" />","download":"<path d=\"M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4\" /> <polyline points=\"7 10 12 15 17 10\" /> <line x1=\"12\" x2=\"12\" y1=\"15\" y2=\"3\" />","zoom-in":"<circle cx=\"11\" cy=\"11\" r=\"8\" /> <line x1=\"21\" x2=\"16.65\" y1=\"21\" y2=\"16.65\" /> <line x1=\"11\" x2=\"11\" y1=\"8\" y2=\"14\" /> <line x1=\"8\" x2=\"14\" y1=\"11\" y2=\"11\" />","zoom-out":"<circle cx=\"11\" cy=\"11\" r=\"8\" /> <line x1=\"21\" x2=\"16.65\" y1=\"21\" y2=\"16.65\" /> <line x1=\"8\" x2=\"14\" y1=\"11\" y2=\"11\" />","maximize":"<path d=\"M8 3H5a2 2 0 0 0-2 2v3\" /> <path d=\"M21 8V5a2 2 0 0 0-2-2h-3\" /> <path d=\"M3 16v3a2 2 0 0 0 2 2h3\" /> <path d=\"M16 21h3a2 2 0 0 0 2-2v-3\" />","align-left":"<path d=\"M15 12H3\" /> <path d=\"M17 18H3\" /> <path d=\"M21 6H3\" />","align-center":"<path d=\"M17 12H7\" /> <path d=\"M19 18H5\" /> <path d=\"M21 6H3\" />","align-right":"<path d=\"M21 12H9\" /> <path d=\"M21 18H7\" /> <path d=\"M21 6H3\" />","crop":"<path d=\"M6 2v14a2 2 0 0 0 2 2h14\" /> <path d=\"M18 22V8a2 2 0 0 0-2-2H2\" />","upload":"<path d=\"M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4\" /> <polyline points=\"17 8 12 3 7 8\" /> <line x1=\"12\" x2=\"12\" y1=\"3\" y2=\"15\" />","save":"<path d=\"M15.2 3a2 2 0 0 1 1.4.6l3.8 3.8a2 2 0 0 1 .6 1.4V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z\" /> <path d=\"M17 21v-7a1 1 0 0 0-1-1H8a1 1 0 0 0-1 1v7\" /> <path d=\"M7 3v4a1 1 0 0 0 1 1h7\" />","folder-open":"<path d=\"m6 14 1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2\" />","plus":"<path d=\"M5 12h14\" /> <path d=\"M12 5v14\" />","wand-sparkles":"<path d=\"m21.64 3.64-1.28-1.28a1.21 1.21 0 0 0-1.72 0L2.36 18.64a1.21 1.21 0 0 0 0 1.72l1.28 1.28a1.2 1.2 0 0 0 1.72 0L21.64 5.36a1.2 1.2 0 0 0 0-1.72\" /> <path d=\"m14 7 3 3\" /> <path d=\"M5 6v4\" /> <path d=\"M19 14v4\" /> <path d=\"M10 2v2\" /> <path d=\"M7 8H3\" /> <path d=\"M21 16h-4\" /> <path d=\"M11 3H9\" />","x":"<path d=\"M18 6 6 18\" /> <path d=\"m6 6 12 12\" />","check":"<path d=\"M20 6 9 17l-5-5\" />","sparkles":"<path d=\"M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z\" /> <path d=\"M20 3v4\" /> <path d=\"M22 5h-4\" /> <path d=\"M4 17v2\" /> <path d=\"M5 18H3\" />"};
function ic(n,s){return '<svg viewBox="0 0 24 24" width="'+(s||16)+'" height="'+(s||16)+'" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+(UI_ICONS[n]||'')+'</svg>'}

/* ---------- 글꼴 (jsdelivr 버전 고정 — @fontsource, Pretendard, 잘난체·몬소리체는 도구 폴더에서) ---------- */
function FSV(p,v){return {fs:'@fontsource/'+p+'@'+v+'/'}}
var FONTS=[
 ['Pretendard Variable','프리텐다드','고딕',[300,400,500,600,700,800,900],{pre:1}],
 ['Noto Sans KR','본고딕','고딕',[300,400,500,700,900],FSV('noto-sans-kr','5.3.2')],
 ['Nanum Gothic','나눔고딕','고딕',[400,700,800],FSV('nanum-gothic','5.3.1')],
 ['Gothic A1','고딕 A1','고딕',[300,400,500,700,900],FSV('gothic-a1','5.3.1')],
 ['IBM Plex Sans KR','IBM 플렉스 산스','고딕',[300,400,500,700],FSV('ibm-plex-sans-kr','5.3.1')],
 ['Gowun Dodum','고운돋움','고딕',[400],FSV('gowun-dodum','5.3.1')],
 ['Jalnan','여기어때 잘난체','제목용',[400],{local:'fonts/JalnanGothic.woff2',woff:'fonts/JalnanGothic.woff'}],
 ['TmonMonsori','티몬 몬소리체','제목용',[400],{local:'fonts/TmonMonsori.woff2',woff:'fonts/TmonMonsori.woff'}],
 ['Black Han Sans','검은고딕','제목용',[400],FSV('black-han-sans','5.3.1')],
 ['Do Hyeon','도현체','제목용',[400],FSV('do-hyeon','5.3.1')],
 ['Jua','주아체','제목용',[400],FSV('jua','5.3.1')],
 ['Gasoek One','가석원','제목용',[400],FSV('gasoek-one','5.3.1')],
 ['Bagel Fat One','베이글 팻원','제목용',[400],FSV('bagel-fat-one','5.3.1')],
 ['Gugi','구기체','제목용',[400],FSV('gugi','5.3.1')],
 ['Sunflower','해바라기체','제목용',[300,500,700],FSV('sunflower','5.3.2')],
 ['Dongle','동글','제목용',[300,400,700],FSV('dongle','5.3.1')],
 ['Orbit','오르빗','제목용',[400],FSV('orbit','5.3.1')],
 ['Noto Serif KR','본명조','명조',[400,700,900],FSV('noto-serif-kr','5.3.2')],
 ['Nanum Myeongjo','나눔명조','명조',[400,700,800],FSV('nanum-myeongjo','5.3.1')],
 ['Song Myung','송명체','명조',[400],FSV('song-myung','5.3.2')],
 ['Gowun Batang','고운바탕','명조',[400,700],FSV('gowun-batang','5.3.1')],
 ['Hahmlet','함렛','명조',[300,400,500,700,900],FSV('hahmlet','5.3.1')],
 ['Diphylleia','디필레이아','명조',[400],FSV('diphylleia','5.3.1')],
 ['Nanum Pen Script','나눔손글씨 펜','손글씨',[400],FSV('nanum-pen-script','5.3.1')],
 ['Gaegu','개구쟁이체','손글씨',[300,400,700],FSV('gaegu','5.3.1')],
 ['Gamja Flower','감자꽃','손글씨',[400],FSV('gamja-flower','5.3.1')],
 ['Yeon Sung','연성체','손글씨',[400],FSV('yeon-sung','5.3.1')],
 ['Hi Melody','하이멜로디','손글씨',[400],FSV('hi-melody','5.3.1')],
 ['Cute Font','귀여운체','손글씨',[400],FSV('cute-font','5.3.1')],
 ['Poor Story','푸어스토리','손글씨',[400],FSV('poor-story','5.3.1')],
 ['Single Day','싱글데이','손글씨',[400],FSV('single-day','5.3.2')],
 ['Stylish','스타일리시','손글씨',[400],FSV('stylish','5.3.2')],
 ['Nanum Brush Script','나눔손글씨 붓','붓글씨',[400],FSV('nanum-brush-script','5.3.1')],
 ['East Sea Dokdo','동해독도체','붓글씨',[400],FSV('east-sea-dokdo','5.3.1')],
 ['Dokdo','독도체','붓글씨',[400],FSV('dokdo','5.3.1')],
 ['Kirang Haerang','기랑해랑체','붓글씨',[400],FSV('kirang-haerang','5.3.1')],
 ['Black And White Picture','흑백사진체','붓글씨',[400],FSV('black-and-white-picture','5.3.1')]
];
var FI={};FONTS.forEach(function(f){FI[f[0]]={f:f[0],n:f[1],g:f[2],w:f[3],src:f[4]}});
var cssP={},faceP={};
function nearW(f,w){var a=(FI[f]||{w:[400]}).w,b=a[0];a.forEach(function(x){if(Math.abs(x-w)<Math.abs(b-w))b=x});return b}
function addCss(href){if(cssP[href])return cssP[href];cssP[href]=new Promise(function(res){var l=document.createElement('link');l.rel='stylesheet';l.href=href;l.onload=res;l.onerror=res;document.head.appendChild(l);setTimeout(res,8000)});return cssP[href]}
function cssUrl(f,w){var x=FI[f];if(!x)return null;var s=x.src||{};if(s.pre)return CDN.pretendard+'variable/pretendardvariable-dynamic-subset.min.css';if(s.fs)return CDN.npm+s.fs+(w===400?'index':w)+'.css';return null}
function fontCss(f,w){var x=FI[f];if(!x)return Promise.resolve();w=nearW(f,w||400);var s=x.src||{};
 if(s.local){if(!faceP[f]){try{var ff=new FontFace(f,'url('+BASE+s.local+') format("woff2")',{display:'swap'});document.fonts.add(ff);faceP[f]=ff.load().catch(function(){})}catch(e){faceP[f]=Promise.resolve()}}return faceP[f]}
 var u=cssUrl(f,w);return u?addCss(u):Promise.resolve()}
function loadFont(f,w,txt){if(!FI[f])return Promise.resolve();w=nearW(f,+w||400);return fontCss(f,w).then(function(){
 return Promise.race([document.fonts.load(w+' 40px "'+f+'"',(txt||'')+'가나다ABC123').catch(function(){}),new Promise(function(r){setTimeout(r,8000)})])})}
var EDITORS=[];
if(document.fonts&&document.fonts.addEventListener){var ft=0;document.fonts.addEventListener('loadingdone',function(){clearTimeout(ft);ft=setTimeout(function(){EDITORS.forEach(function(e){e.reflow()})},60)})}

/* ---------- 도우미 ---------- */
function $(s,r){return (r||document).querySelector(s)}
function $$(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))}
function h(tag,attrs,html){var e=document.createElement(tag);if(attrs)for(var k in attrs){if(k==='class')e.className=attrs[k];else if(k==='style')e.style.cssText=attrs[k];else e.setAttribute(k,attrs[k])}if(html!=null)e.innerHTML=html;return e}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function loadScript(src){return new Promise(function(res,rej){var s=document.createElement('script');s.src=src;s.onload=res;s.onerror=function(){rej(new Error('불러오기 실패: '+src))};document.head.appendChild(s)})}
var fabP=null;function needFabric(){if(window.fabric)return Promise.resolve();return fabP||(fabP=loadScript(CDN.fabric))}
var pdfP=null;function needPdf(){if(window.jspdf)return Promise.resolve();return pdfP||(pdfP=loadScript(CDN.jspdf))}
var iconCache={};
function iconSvg(n){if(iconCache[n])return iconCache[n];iconCache[n]=fetch(CDN.icon+n+'.svg').then(function(r){if(!r.ok)throw new Error('icon');return r.text()});iconCache[n].catch(function(){delete iconCache[n]});return iconCache[n]}
function debounce(fn,ms){var t;return function(){var a=arguments,s=this;clearTimeout(t);t=setTimeout(function(){fn.apply(s,a)},ms)}}
function dl(blob,name){var u=URL.createObjectURL(blob);var a=h('a',{href:u,download:name});document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(u);a.remove()},1500)}
function readFile(file){return new Promise(function(res,rej){var r=new FileReader();r.onload=function(){res(r.result)};r.onerror=rej;r.readAsDataURL(file)})}
function loadImgEl(src){return new Promise(function(res,rej){var i=new Image();i.onload=function(){res(i)};i.onerror=function(){rej(new Error('사진을 읽지 못했어요'))};i.src=src})}
/* 사진을 받아 긴 변 max 픽셀로 줄여 dataURL로 (투명이면 PNG) */
async function prepPhoto(file,max){var src=await readFile(file);var im;try{im=await loadImgEl(src)}catch(e){if(window.HLImg&&HLImg.load){var it=await HLImg.load(file);im=it.img}else throw e}
 var w=im.naturalWidth||im.width,hh=im.naturalHeight||im.height,s=Math.min(1,max/Math.max(w,hh));var c=document.createElement('canvas');c.width=Math.round(w*s);c.height=Math.round(hh*s);var x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(im,0,0,c.width,c.height);
 var png=/png|webp|gif|svg/i.test(file.type||'');if(png){var d=x.getImageData(0,0,Math.min(c.width,200),Math.min(c.height,200)).data,a=false;for(var i=3;i<d.length;i+=40)if(d[i]<250){a=true;break}png=a}
 return png?c.toDataURL('image/png'):c.toDataURL('image/jpeg',0.9)}
function gradOf(d){var g;if(d.r){g=new fabric.Gradient({type:'radial',gradientUnits:'percentage',coords:{x1:.5,y1:.45,r1:0,x2:.5,y2:.45,r2:.8},colorStops:[{offset:0,color:d.r[0]},{offset:1,color:d.r[1]}]})}
 else{var a=(d.a==null?90:d.a)*Math.PI/180,cx=Math.cos(a)/2,cy=Math.sin(a)/2,st=d.g.map(function(c,i){return {offset:i/(d.g.length-1),color:c}});g=new fabric.Gradient({type:'linear',gradientUnits:'percentage',coords:{x1:.5-cx,y1:.5-cy,x2:.5+cx,y2:.5+cy},colorStops:st})}return g}
function fillOf(f){if(!f)return null;if(typeof f==='string')return f;return gradOf(f)}

/* ---------- 도형 ---------- */
var SHAPES={
 heart:'M50 88C20 66 0 48 0 26 0 10 12 0 27 0 38 0 46 6 50 14 54 6 62 0 73 0 88 0 100 10 100 26 100 48 80 66 50 88Z',
 bubble:'M12 0H88Q100 0 100 12V58Q100 70 88 70H42L22 92 26 70H12Q0 70 0 58V12Q0 0 12 0Z',
 sparkle:'M50 0C53 35 65 47 100 50 65 53 53 65 50 100 47 65 35 53 0 50 35 47 47 35 50 0Z',
 blob:'M73 8C90 18 100 38 96 58 92 80 72 98 48 96 24 94 4 78 2 54 0 30 14 10 36 4 50 0 62 2 73 8Z',
 cloud:'M26 80C11 80 0 70 0 56 0 43 10 33 23 32 26 15 40 4 57 4 75 4 89 17 91 34 98 38 100 46 100 54 100 68 89 80 75 80Z'
};
function polyPts(k,w,hh){var p=[],i,n,r1,r2,a;
 if(k==='triangle')return [[w/2,0],[w,hh],[0,hh]];
 if(k==='diamond')return [[w/2,0],[w,hh/2],[w/2,hh],[0,hh/2]];
 if(k==='arrow')return [[0,hh*.3],[w*.62,hh*.3],[w*.62,0],[w,hh/2],[w*.62,hh],[w*.62,hh*.7],[0,hh*.7]];
 if(k==='ribbon')return [[0,0],[w,0],[w-hh*.38,hh/2],[w,hh],[0,hh],[hh*.38,hh/2]];
 if(k==='tag')return [[0,0],[w-hh/2,0],[w,hh/2],[w-hh/2,hh],[0,hh]];
 if(k==='hexagon'){for(i=0;i<6;i++){a=Math.PI/3*i;p.push([w/2+w/2*Math.cos(a),hh/2+hh/2*Math.sin(a)])}return p}
 n=k==='star'?5:k==='burst'?16:k==='seal'?24:5;r2=k==='star'?.42:k==='burst'?.78:.88;
 for(i=0;i<n*2;i++){a=-Math.PI/2+Math.PI*i/n;var r=i%2?r2:1;p.push([w/2+w/2*r*Math.cos(a),hh/2+hh/2*r*Math.sin(a)])}return p}
var SHAPE_LIST=[['rect','네모'],['round','둥근 네모'],['circle','원'],['triangle','세모'],['star','별'],['burst','터지는 별'],['seal','도장 원'],['heart','하트'],['bubble','말풍선'],['sparkle','반짝이'],['diamond','마름모'],['hexagon','육각형'],['arrow','화살표'],['ribbon','리본 띠'],['tag','태그'],['blob','물방울'],['cloud','구름'],['line','선']];
function makeShape(k,x,y,w,hh,fill,o){o=o||{};var base={left:x,top:y,fill:fillOf(fill),opacity:o.op==null?1:o.op,stroke:fillOf(o.stroke)||null,strokeWidth:o.sw||0,strokeDashArray:o.da||null,strokeLineCap:o.da?'round':'butt',hlShape:k,strokeUniform:true,shadow:shadowOf(o.sh)},ob;
 if(k==='rect'||k==='round'||k==='line'){ob=new fabric.Rect(Object.assign(base,{width:w,height:k==='line'?Math.max(1,hh):hh,rx:k==='round'?(o.r!=null?o.r:Math.min(w,hh)*.18):(o.r||0),ry:k==='round'?(o.r!=null?o.r:Math.min(w,hh)*.18):(o.r||0)}))}
 else if(k==='circle'){ob=new fabric.Ellipse(Object.assign(base,{rx:w/2,ry:hh/2}))}
 else if(SHAPES[k]){ob=new fabric.Path(SHAPES[k],base);ob.set({scaleX:w/ob.width,scaleY:hh/ob.height,left:x,top:y})}
 else{ob=new fabric.Polygon(polyPts(k,w,hh).map(function(p){return {x:p[0],y:p[1]}}),base);ob.set({left:x,top:y})}
 if(o.a)ob.rotate(o.a);return ob}
function wavePath(w,hh,amp,n,ph){var s='M0 '+amp,seg=w/n;for(var i=0;i<n;i++){var x0=i*seg;s+=' Q'+(x0+seg/4)+' '+(amp+(i%2?-1:1)*amp*(ph||1))+' '+(x0+seg/2)+' '+amp+' T'+(x0+seg)+' '+amp}return s+' L'+w+' '+hh+' L0 '+hh+' Z'}

/* ---------- 템플릿 요소 → fabric 객체 ---------- */
var PROPS=['hlAsset','hlTi','hlTiC','hlTiW','hlTiF','hlKind','hlU','hlPad','crossOrigin','hlDef','hlTpl','hlRole','hlName','hlPh','hlMask','hlShape','hlIcon','hlIconFill','hlBg','hlFitW','hlFitH','hlLocked','selectable','evented','hasControls','lockMovementX','lockMovementY','lockRotation','lockScalingX','lockScalingY','editable','paintFirst','splitByGrapheme','strokeUniform'];
function shadowOf(s){return s?new fabric.Shadow({color:s.c||'rgba(0,0,0,.35)',blur:s.b||0,offsetX:s.x||0,offsetY:s.y||0}):null}
function fitText(tb,w,maxH){var lines=String(tb.text).split('\n').length;for(var i=0;i<70;i++){tb.set({width:w});tb.initDimensions();
  var ok=tb._textLines.length<=lines&&tb.width<=w+0.5&&(!maxH||tb.height<=maxH);if(ok)break;tb.set('fontSize',tb.fontSize*0.94)}
 tb.set({width:w});tb.initDimensions()}
function parseMarks(src,ac){var lines=String(src).split('\n'),text=[],styles={},any=false;lines.forEach(function(line,li){var out='',acc=false,ci=0;for(var i=0;i<line.length;i++){var ch=line[i];if(ch==='*'){acc=!acc;any=true;continue}if(acc){styles[li]=styles[li]||{};styles[li][ci]={fill:ac}}out+=ch;ci++}text.push(out)});return {text:text.join('\n'),styles:any?styles:null}}
function makeText(e){if(e.mk){var pm=parseMarks(e.text,e.ac||'#5B5FC7');e=Object.assign({},e,{text:pm.text,_styles:pm.styles})}var tb=new fabric.Textbox(String(e.text),{left:e.x,top:e.y,width:e.w,fontSize:e.s,fontFamily:e.f||'Noto Sans KR',fontWeight:e.wt||400,fill:fillOf(e.c||'#222'),textAlign:e.al||'center',
  stroke:e.st?e.st.c:null,strokeWidth:e.st?e.st.w:0,paintFirst:'stroke',strokeLineJoin:'round',shadow:shadowOf(e.sh),charSpacing:e.ls||0,lineHeight:e.lh||1.12,opacity:e.op==null?1:e.op,fontStyle:e.it?'italic':'normal',
  hlName:e.name||null,hlFitW:e.fit===false?null:e.w,hlFitH:e.fit===false?null:(e.mh||null),splitByGrapheme:false,styles:e._styles||{}});
 if(e.fit!==false)fitText(tb,e.w,e.mh);
 if(e.vc!=null)tb.set({top:e.vc-tb.height/2});if(e.by!=null)tb.set({top:e.by-tb.height});
 if(e.a)tb.rotate(e.a);return tb}
function archPath(w,hh){var r=w/2,rb=Math.min(w,hh)*.08;return 'M 0 '+r+' A '+r+' '+r+' 0 0 1 '+w+' '+r+' L '+w+' '+(hh-rb)+' Q '+w+' '+hh+' '+(w-rb)+' '+hh+' L '+rb+' '+hh+' Q 0 '+hh+' 0 '+(hh-rb)+' Z'}
function phBase(sh,w,hh){var m=Math.min(w,hh);if(sh==='circle')return new fabric.Ellipse({rx:w/2,ry:hh/2,originX:'center',originY:'center',left:0,top:0});
 if(sh==='arch'){var P=new fabric.Path(archPath(w,hh),{originX:'center',originY:'center',left:0,top:0});return P}
 return new fabric.Rect({width:w,height:hh,rx:sh==='round'?m*.12:0,ry:sh==='round'?m*.12:0,originX:'center',originY:'center',left:0,top:0})}
function phGroup(e){var w=e.w,hh=e.h,sh=e.shape||'rect',m=Math.min(w,hh),bg=e.bgc||'#D9DBF5',fg=e.fgc||'#FFFFFF';
 var b=phBase(sh,w,hh);b.set({fill:e.bgg?fillOf(e.bgg):bg});
 var cy=sh==='arch'?m*.06:0;
 var head=new fabric.Circle({radius:m*.16,originX:'center',originY:'center',left:0,top:cy-m*.08,fill:fg,opacity:.92});
 var body=new fabric.Ellipse({rx:m*.3,ry:m*.19,originX:'center',originY:'center',left:0,top:cy+m*.3,fill:fg,opacity:.92});
 var it=[b,head,body];
 if(e.badge!==false&&m>60){var br=m*.075,bx=sh==='circle'?m*.3:w/2-m*.16,by=sh==='circle'?-m*.3:-hh/2+m*.16;if(sh==='arch'){bx=0;by=-hh/2+m*.2}
  it.push(new fabric.Circle({radius:br,originX:'center',originY:'center',left:bx,top:by,fill:e.bc||'#5B5FC7',opacity:.9}));
  it.push(new fabric.Path('M -1 -0.55 L -0.45 -0.55 L -0.3 -0.8 L 0.3 -0.8 L 0.45 -0.55 L 1 -0.55 L 1 0.75 L -1 0.75 Z M 0 -0.32 A 0.4 0.4 0 1 0 0.001 -0.32 Z',{originX:'center',originY:'center',left:bx,top:by,scaleX:br*.52,scaleY:br*.52,fill:'',stroke:'#FFFFFF',strokeWidth:2.2/(br*.52),strokeLineJoin:'round'}))}
 var g=new fabric.Group(it,{left:e.x,top:e.y,hlPh:sh,hlName:e.name||'photo',subTargetCheck:false});g.clipPath=phBase(sh,w,hh);if(e.sh)g.shadow=shadowOf(e.sh);if(e.a)g.rotate(e.a);return g}
function rnd(seed){var s=seed||7;return function(){s=(s*16807)%2147483647;return (s-1)/2147483646}}
function patternGroup(e){var w=e.w,hh=e.h,s=e.s,X=e.x||0,Y=e.y||0,it=[],c=e.c,R=rnd(e.seed||7),x,y,i;
 if(e.kind==='dots'){var row=0;for(y=s/2;y<hh+s/2;y+=s*.866){for(x=(row%2?s/2:0);x<w+s/2;x+=s)it.push(new fabric.Circle({left:X+x,top:Y+y,radius:s*(e.r||.15),originX:'center',originY:'center',fill:c}));row++}}
 else if(e.kind==='stripes'){var t=Math.tan((e.a==null?-35:e.a)*Math.PI/180),sw=s*(e.r||.4),ex=Math.abs(hh*t)+s;for(x=-ex;x<w+ex;x+=s)it.push(new fabric.Polygon([{x:X+x,y:Y},{x:X+x+sw,y:Y},{x:X+x+sw-hh*t,y:Y+hh},{x:X+x-hh*t,y:Y+hh}],{fill:c}))}
 else if(e.kind==='grid'){var lw=Math.max(1,s*.04);for(x=0;x<=w;x+=s)it.push(new fabric.Rect({left:X+x,top:Y,width:lw,height:hh,fill:c}));for(y=0;y<=hh;y+=s)it.push(new fabric.Rect({left:X,top:Y+y,width:w,height:lw,fill:c}))}
 else if(e.kind==='check'){for(x=0;x<w;x+=2*s)it.push(new fabric.Rect({left:X+x,top:Y,width:s,height:hh,fill:c,opacity:.55}));for(y=0;y<hh;y+=2*s)it.push(new fabric.Rect({left:X,top:Y+y,width:w,height:s,fill:c,opacity:.55}))}
 else if(e.kind==='confetti'){var cs=[].concat(c),n=Math.max(12,Math.round(w*hh/(s*s)*.16));for(i=0;i<n;i++){var col=cs[i%cs.length],k=R(),z=s*(.28+R()*.42),px=X+R()*w,py=Y+R()*hh,a=R()*180,o;
   if(k<.34)o=new fabric.Circle({left:px,top:py,radius:z/2,fill:col,originX:'center',originY:'center'});else if(k<.67)o=new fabric.Rect({left:px,top:py,width:z*1.4,height:z*.45,rx:z*.2,ry:z*.2,fill:col,angle:a,originX:'center',originY:'center'});else o=new fabric.Triangle({left:px,top:py,width:z,height:z*.9,fill:col,angle:a,originX:'center',originY:'center'});it.push(o)}}
 var g=new fabric.Group(it,{hlShape:'pattern',opacity:e.op==null?1:e.op});g.clipPath=new fabric.Rect({left:X,top:Y,width:w,height:hh,absolutePositioned:true});return g}
async function makeIcon(e){var nm=e.icon||e.name;var txt=await iconSvg(nm);var col=e.c||'#222';txt=txt.replace(/currentColor/g,col).replace(/stroke-width="2"/,'stroke-width="'+(e.sw||2)+'"');
 return new Promise(function(res){fabric.loadSVGFromString(txt,function(objs,opt){var g=fabric.util.groupSVGElements(objs,opt);
  g.getObjects&&g.getObjects().forEach(function(o){o.set({stroke:col,strokeWidth:e.sw||2,fill:e.fill?col:'rgba(0,0,0,0)',strokeLineCap:'round',strokeLineJoin:'round'})});
  if(!g.getObjects){g.set({stroke:col,fill:e.fill?col:'rgba(0,0,0,0)'})}
  var s=(e.s||100)/24;g.set({left:e.x,top:e.y,scaleX:s,scaleY:s,hlIcon:nm,hlIconFill:!!e.fill,opacity:e.op==null?1:e.op});if(e.a)g.rotate(e.a);res(g)})})}
/* ---------- v2: 꾸미기 자료 (도구 폴더의 library.json·icons.json·patterns.json) ---------- */
var LIBP={};
function getJSON(name){if(LIBP[name])return LIBP[name];LIBP[name]=fetch(BASE+name).then(function(r){if(!r.ok)throw 0;return r.json()}).catch(function(){return {}});return LIBP[name]}
var LIB={icons:null,pat:null,lib:null};
function libReady(){return Promise.all([getJSON('icons.json'),getJSON('patterns.json'),getJSON('library.json')]).then(function(a){LIB.icons=a[0];LIB.pat=a[1];LIB.lib=a[2];return LIB})}
function tiSVG(id,c,sw,fill){var inner=(LIB.icons&&LIB.icons[id])||'';return '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 24 24" fill="'+(fill?c:'none')+'" stroke="'+c+'" stroke-width="'+(sw||1.8)+'" stroke-linecap="round" stroke-linejoin="round">'+inner+'</svg>'}
function svgURL(svg){return 'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg)}
function emURL(cp,flat){return BASE+(flat?'ef/'+cp+'.svg':'e3/'+cp+'.webp')}
function peURL(id){return BASE+'peeps/'+id+'.svg'}
function imgLoad(url,o){return new Promise(function(res,rej){fabric.Image.fromURL(url,function(i){if(!i||!i.width)rej(new Error('그림을 불러오지 못했어요'));else res(i)},Object.assign({crossOrigin:'anonymous'},o||{}))})}
/* 3D 그림·사람 그림: x,y = 네모 칸 왼쪽 위, w = 칸 크기(정사각) */
async function makeImg(e,F){var flat=!!(F&&F.print&&e.em),url=e.em?emURL(e.em,flat):peURL(e.pe);var i=await imgLoad(url);var sc=e.w/Math.max(i.width,i.height);
 i.set({left:e.x+e.w/2,top:e.y+e.w/2,originX:'center',originY:'center',scaleX:sc*(e.flip?-1:1),scaleY:sc,opacity:e.op==null?1:e.op,hlAsset:e.em?'em:'+e.em:'pe:'+e.pe,hlName:e.name||null});
 if(e.flip){i.set({scaleX:sc,flipX:true})}
 if(e.sh&&e.em&&!flat)i.shadow=new fabric.Shadow({color:'rgba(20,24,60,'+(e.sha||.22)+')',blur:e.w*.1,offsetX:0,offsetY:e.w*.06});
 if(e.a)i.rotate(e.a);return i}
async function makeTi(e){await libReady();var i=await imgLoad(svgURL(tiSVG(e.ti,e.c||'#333',e.sw||1.8,e.fill)));var sc=e.s/96;i.set({left:e.x,top:e.y,scaleX:sc,scaleY:sc,opacity:e.op==null?1:e.op,hlTi:e.ti,hlTiC:e.c||'#333',hlTiW:e.sw||1.8,hlTiF:!!e.fill});if(e.a)i.rotate(e.a);return i}
/* 가는 줄 장식 (가운데 기준, 너비 w) */
var LA={
 spark:['M50 5 C54 40 60 46 95 50 C60 54 54 60 50 95 C46 60 40 54 5 50 C40 46 46 40 50 5Z',100,100],
 squig:['M5 25 Q30 5 55 22 T105 22 T155 22 T195 18',200,40],
 swoosh:['M5 20 C80 6 200 6 295 16',300,30],
 wave:['M0 15 Q15 0 30 15 T60 15 T90 15 T120 15',120,30],
 zig:['M0 20 L15 5 L30 20 L45 5 L60 20 L75 5 L90 20',90,25],
 plus:['M50 10 V90 M10 50 H90',100,100],
 dots3:['M10 10 L10.5 10 M30 10 L30.5 10 M50 10 L50.5 10',60,20],
 star:['M50 6 L61 38 L95 38 L67 58 L78 92 L50 71 L22 92 L33 58 L5 38 L39 38 Z',100,100],
 heart:['M50 88 C20 66 6 48 10 30 C14 12 38 8 50 28 C62 8 86 12 90 30 C94 48 80 66 50 88Z',100,100],
 burst:['M10 40 L30 30 M18 12 L34 24 M40 6 L42 24',50,50],
 arc:['M5 45 Q100 -15 195 45',200,50],
 ring:['M50 4 A46 46 0 1 1 49.9 4 Z',100,100]
};
function makeLine(e){var L=LA[e.k];if(!L)return null;var sc=e.w/L[1];var o=new fabric.Path(L[0],{fill:e.fill||'',stroke:e.c||'#333',strokeWidth:(e.sw||2)/sc,strokeLineCap:'round',strokeLineJoin:'round',strokeDashArray:e.da||null,originX:'center',originY:'center',opacity:e.op==null?1:e.op,hlShape:'line:'+e.k,objectCaching:false});
 o.set({left:e.x,top:e.y,scaleX:sc,scaleY:sc});if(e.a)o.rotate(e.a);return o}
async function makeItem(e,F){var o;switch(e.t){
 case 'text':o=makeText(e);break;
 case 'shape':o=makeShape(e.k,e.x,e.y,e.w,e.h,e.fill,e);break;
 case 'path':o=new fabric.Path(e.d,{fill:fillOf(e.fill),opacity:e.op==null?1:e.op,stroke:fillOf(e.stroke)||null,strokeWidth:e.sw||0,hlShape:'path',shadow:shadowOf(e.sh)});o.set({left:e.x,top:e.y});if(e.w)o.set({scaleX:e.w/o.width,scaleY:(e.h||e.w)/o.height});break;
 case 'icon':o=await makeIcon(e);break;
 case 'photo':o=phGroup(e);break;
 case 'pattern':o=patternGroup(e);break;
 case 'img':o=await makeImg(e,F);break;
 case 'ti':o=await makeTi(e);break;
 case 'line':o=makeLine(e);break;}
 if(o&&e.a&&(e.t==='path'||e.t==='pattern'))o.rotate(e.a);
 if(o&&e.lock){o.set({selectable:false,evented:false,hlLocked:true})}
 if(o&&e.role)o.hlKind=e.role;
 if(o&&e.name&&!o.hlName)o.hlName=e.name;return o}
async function preloadFonts(items){var ps=[];items.forEach(function(e){if(e&&e.t==='text')ps.push(loadFont(e.f||'Noto Sans KR',e.wt||400,e.text))});await Promise.all(ps)}
async function buildObjs(spec,F){var items=(spec.items||[]).filter(Boolean);await Promise.all([preloadFonts(items),libReady()]);
 var objs=await Promise.all(items.map(function(it){return makeItem(it,F).catch(function(err){console.warn('템플릿 요소 건너뜀',err);return null})}));return objs.filter(Boolean)}
function isRich(d){return d&&typeof d==='object'&&(d.c!=null||d.lg||d.gl||d.pt)}
function richOf(d){if(isRich(d))return d;if(!d)return {c:'#FFFFFF'};if(typeof d==='string')return {c:d};if(d.g)return {c:d.g[0],lg:{a:d.a==null?90:d.a,s:d.g.map(function(c,i){return [i/(d.g.length-1),c]})},lga:1};if(d.r)return {c:d.r[1],gl:[[.5,.45,.8,d.r[0]]]};return {c:'#FFFFFF'}}
function bgRect(F,pad,desc){if(isRich(desc)){return new fabric.HlBg({left:-pad,top:-pad,width:F.W+2*pad,height:F.H+2*pad,selectable:false,evented:false,hlRole:'bg',hlBg:JSON.stringify(desc),hasControls:false,hlU:Math.min(F.W,F.H),hlPad:pad})}
 return new fabric.Rect({left:-pad,top:-pad,width:F.W+2*pad,height:F.H+2*pad,fill:fillOf(desc)||'#fff',selectable:false,evented:false,hlRole:'bg',hlBg:JSON.stringify(desc||'#fff'),hasControls:false})}

/* ---------- v2: 풍부한 배경 (단색·그라데이션·빛 번짐·Hero Patterns 무늬) ----------
   spec: {c, lg:{a,s:[[0,'#..'],[1,'#..']]}, gl:[[x,y,r,'#rrggbbaa']...], pt:{n,c,o,z}}  (x,y,r는 비율, z = 무늬 한 칸 크기 / 짧은 변) */
function hexA(c){var m=/^#([0-9a-f]{6})([0-9a-f]{2})?$/i.exec(c||'');if(!m)return null;return {h:'#'+m[1],a:m[2]?parseInt(m[2],16)/255:1}}
var patImg={};
function patTile(name,c,o,px){var svg=(LIB.pat||{})[name];if(!svg)return Promise.resolve(null);var key=name+c+o+Math.round(px);if(patImg[key])return patImg[key];
 svg=svg.replace(/\{C\}/g,c||'#000').replace(/\{O\}/g,String(o==null?0.06:o));
 patImg[key]=new Promise(function(res){var im=new Image();im.onload=function(){var w0=im.naturalWidth||im.width||100,h0=im.naturalHeight||im.height||100,k=px/w0,tw=Math.max(2,Math.round(w0*k)),th=Math.max(2,Math.round(h0*k));var t=document.createElement('canvas');t.width=tw;t.height=th;t.getContext('2d').drawImage(im,0,0,tw,th);res(t)};im.onerror=function(){res(null)};im.src=svgURL(svg)});return patImg[key]}
function drawRich(spec,W,H,ppu,U){return libReady().then(function(){var cw=Math.max(1,Math.round(W*ppu)),ch=Math.max(1,Math.round(H*ppu));var c=document.createElement('canvas');c.width=cw;c.height=ch;var x=c.getContext('2d');
 x.fillStyle=spec.c||'#FFFFFF';x.fillRect(0,0,cw,ch);
 if(spec.lg){var a=(spec.lg.a==null?180:spec.lg.a)*Math.PI/180,dx=Math.sin(a),dy=-Math.cos(a);if(spec.lga){dx=Math.cos(a);dy=Math.sin(a)}var L=Math.abs(cw*dx)+Math.abs(ch*dy),gr=x.createLinearGradient(cw/2-dx*L/2,ch/2-dy*L/2,cw/2+dx*L/2,ch/2+dy*L/2);spec.lg.s.forEach(function(s){gr.addColorStop(s[0],s[1])});x.fillStyle=gr;x.fillRect(0,0,cw,ch)}
 (spec.gl||[]).forEach(function(g){var cx=g[0]*cw,cy=g[1]*ch,r=g[2]*Math.max(cw,ch),h=hexA(g[3]);var rg=x.createRadialGradient(cx,cy,0,cx,cy,r);if(h){rg.addColorStop(0,g[3]);rg.addColorStop(.55,h.h+Math.round(h.a*0.35*255).toString(16).padStart(2,'0'));rg.addColorStop(1,h.h+'00')}else{rg.addColorStop(0,g[3]);rg.addColorStop(1,'rgba(255,255,255,0)')}x.fillStyle=rg;x.fillRect(0,0,cw,ch)});
 var pr=Promise.resolve();if(spec.pt&&spec.pt.n){var tpx=Math.max(6,(spec.pt.z||.05)*U*ppu);pr=patTile(spec.pt.n,spec.pt.c,spec.pt.o,tpx).then(function(t){if(!t)return;x.save();x.fillStyle=x.createPattern(t,'repeat');x.fillRect(0,0,cw,ch);x.restore()})}
 return pr.then(function(){return c})})}
var richCache=[];
function richGet(spec,W,H,ppu,U,cb){var key=JSON.stringify(spec)+'|'+W+'x'+H+'@'+ppu;for(var i=0;i<richCache.length;i++)if(richCache[i].k===key)return richCache[i];var e={k:key,ppu:ppu,c:null};e.p=drawRich(spec,W,H,ppu,U).then(function(c){e.c=c;if(cb)cb();return c});richCache.unshift(e);if(richCache.length>40)richCache.pop();return e}
function defineBg(){if(fabric.Text&&fabric.Text.prototype.textBaseline==='alphabetical')fabric.Text.prototype.textBaseline='alphabetic';if(fabric.HlBg)return;
 fabric.HlBg=fabric.util.createClass(fabric.Rect,{type:'hlBg',objectCaching:false,
  initialize:function(o){this.callSuper('initialize',o)},
  ppuFor:function(scale){var W=this.width,H=this.height,want=Math.max(.02,scale||1),m=Math.min(1,Math.sqrt(36e6/(W*H*want*want)));var p=want*m;var b=Math.pow(1.6,Math.ceil(Math.log(p)/Math.log(1.6)));if(W*H*b*b>40e6)b=p;return b},
  prep:function(scale){var spec=JSON.parse(this.hlBg||'{}'),ppu=this.ppuFor(scale);return richGet(spec,this.width,this.height,ppu,this.hlU||Math.min(this.width,this.height)).p},
  _render:function(ctx){var spec;try{spec=JSON.parse(this.hlBg||'{}')}catch(e){spec={c:'#fff'}}var t=ctx.getTransform?ctx.getTransform():null,sc=t?Math.hypot(t.a,t.b):1;var ppu=this.ppuFor(sc),self=this;
   var e=richGet(spec,this.width,this.height,ppu,this.hlU||Math.min(this.width,this.height),function(){var cv=self.canvas;if(cv)cv.requestRenderAll()});
   var c=e.c;if(!c){for(var i=0;i<richCache.length;i++){if(richCache[i].c&&richCache[i].k.indexOf(JSON.stringify(spec)+'|'+this.width+'x'+this.height+'@')===0){c=richCache[i].c;break}}}
   if(c)ctx.drawImage(c,-this.width/2,-this.height/2,this.width,this.height);else{ctx.fillStyle=spec.c||'#fff';ctx.fillRect(-this.width/2,-this.height/2,this.width,this.height)}},
  toObject:function(p){return this.callSuper('toObject',['hlBg','hlRole','hlU','hlPad'].concat(p||[]))}});
 fabric.HlBg.fromObject=function(o,cb){return fabric.Object._fromObject('HlBg',o,cb)}}
/* 내보내기 전에 배경을 그 해상도로 미리 그려 두기 */
function prepBgs(cv,scale){return Promise.all(cv.getObjects().filter(function(o){return o.type==='hlBg'}).map(function(o){return o.prep(scale)}))}

/* ---------- CSS ---------- */
var CSS='\
.hde{--a:#5B5FC7;--a2:#474BA8;--as:#EEEFFC;--al:#D6D8F4;--ink:#262B40;--mut:#585E78;--ln:#E2E4F3;color:var(--ink);font-size:14px;line-height:1.5}\
.hde *{box-sizing:border-box}\
.hde button{font-family:inherit}\
.hde canvas,.hde svg{max-width:none}\
.hde select.hde-sel{width:auto;max-width:100%;min-height:34px;font-size:13.5px;padding:5px 30px 5px 10px;border-color:var(--al);border-radius:8px;background-position:right 10px center}\
.hde input[type=checkbox]{width:16px;height:16px;margin:0 2px 0 0;accent-color:#5B5FC7;vertical-align:-3px}\
.hde input:focus,.hde select:focus,.hde textarea:focus{border-color:#5B5FC7;box-shadow:0 0 0 3px rgba(91,95,199,.16)}\
.hde-top{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 10px}\
.hde-top .sp{flex:1 1 0;min-width:4px}\
.hde-b{display:inline-flex;align-items:center;justify-content:center;gap:5px;font-size:13px;font-weight:500;line-height:1.25;padding:5px 10px;min-height:32px;border-radius:8px;border:1px solid var(--al);background:#fff;color:#3C4091;cursor:pointer;white-space:nowrap;letter-spacing:-.01em}\
.hde-b:hover{background:var(--as)}\
.hde-b.on{background:var(--as);border-color:#B9BCEB;color:#2F3380}\
.hde-b.pri{background:#E7E8FA;border-color:#C7CAF0;color:#2F3380}\
.hde-b.pri:hover{background:#DCDEF7}\
.hde-b.ic{padding:5px 7px}\
.hde-b:disabled{opacity:.4;cursor:default}\
.hde-b svg{flex:none}\
.hde-sel{font:inherit;font-size:13.5px;padding:5px 28px 5px 10px;min-height:34px;border:1px solid var(--al);border-radius:8px;background:#fff;color:var(--ink);max-width:100%}\
.hde-main{display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:16px;align-items:start}\
@media(max-width:920px){.hde-main{grid-template-columns:minmax(0,1fr)}}\
.hde-stage{position:relative;background:#ECEEFA;border-radius:12px;padding:16px;overflow:auto;display:flex;justify-content:center;align-items:flex-start;min-height:120px;max-height:74vh;overscroll-behavior:contain}\
.hde-cw{position:relative;flex:none;margin-top:auto;margin-bottom:auto;box-shadow:0 1px 3px rgba(40,44,100,.12),0 6px 22px -8px rgba(40,44,100,.28);background:#fff}\
.hde-ov{position:absolute;left:0;top:0;pointer-events:none;overflow:visible}\
.hde-info{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center;font-size:12.5px;color:var(--mut);margin:8px 2px 0}\
.hde-info b{font-weight:600;color:var(--ink)}\
.hde-prev{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end;margin:12px 0 0;padding:12px;border:1px solid var(--ln);border-radius:12px;background:#fff}\
.hde-prev h4{width:100%;margin:0;font-size:13px;font-weight:600;color:var(--ink)}\
.hde-prev figure{margin:0;text-align:center;font-size:11.5px;color:var(--mut)}\
.hde-prev figure div{background:#ddd center/cover no-repeat;margin:0 auto 4px;box-shadow:0 0 0 1px rgba(30,30,60,.08)}\
.hde-props{margin-top:12px;border:1px solid var(--ln);border-radius:12px;background:#fff;padding:12px}\
.hde-props .tip{font-size:13px;color:var(--mut);margin:0}\
.hde-row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center;margin:0 0 9px}\
.hde-row:last-child{margin-bottom:0}\
.hde-row>label,.hde-f{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;color:var(--mut);white-space:nowrap}\
.hde-row input[type=number]{width:72px;font:inherit;font-size:13px;padding:4px 6px;min-height:32px;border:1px solid var(--al);border-radius:7px}\
.hde-row input[type=range]{width:96px;accent-color:#5B5FC7}\
.hde input[type=color]{width:34px;height:30px;padding:2px;border:1px solid var(--al);border-radius:7px;background:#fff;cursor:pointer}\
.hde textarea{width:100%;font:inherit;font-size:15px;line-height:1.45;padding:7px 9px;border:1px solid var(--al);border-radius:8px;resize:vertical;min-height:44px;color:var(--ink)}\
.hde input[type=text]{font:inherit;font-size:14px;padding:6px 9px;min-height:34px;border:1px solid var(--al);border-radius:8px;width:100%;color:var(--ink)}\
.hde-sw{display:flex;flex-wrap:wrap;gap:5px}\
.hde-sw button{width:22px;height:22px;border-radius:6px;border:1px solid rgba(30,30,70,.18);cursor:pointer;padding:0}\
.hde-side{border:1px solid var(--ln);border-radius:12px;background:#fff;min-width:0}\
.hde-tabs{display:flex;flex-wrap:wrap;gap:4px;padding:8px;border-bottom:1px solid var(--ln)}\
.hde-tabs button{font-size:13px;font-weight:500;padding:5px 9px;border-radius:7px;border:0;background:none;color:var(--mut);cursor:pointer;display:inline-flex;gap:4px;align-items:center;white-space:nowrap}\
.hde-tabs button.on{background:var(--as);color:#2F3380}\
.hde-pane{padding:12px;max-height:640px;overflow:auto}\
@media(max-width:920px){.hde-pane{max-height:72vh}}\
.hde-pane h4{font-size:13px;font-weight:600;margin:12px 0 6px;color:var(--ink)}\
.hde-pane h4:first-child{margin-top:0}\
.hde-pane p.s{font-size:12.5px;color:var(--mut);margin:4px 0 8px}\
.hde-chips{display:flex;flex-wrap:wrap;gap:4px;margin:0 0 10px}\
.hde-chips button{font-size:12.5px;padding:3px 9px;border-radius:999px;border:1px solid var(--al);background:#fff;color:var(--mut);cursor:pointer}\
.hde-chips button.on{background:var(--as);color:#2F3380;border-color:#B9BCEB}\
.hde-scroll{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin;padding-bottom:4px}\
.hde-scroll button{flex:none}\
.hde input[type=search]{font:inherit;font-size:14px;padding:6px 10px;min-height:34px;border:1px solid var(--al);border-radius:8px;width:100%;color:var(--ink);background:#fff}\
.hde-vars{border:1px solid var(--ln);border-radius:10px;padding:8px 10px;margin:0 0 10px;background:#FAFAFF}\
.hde-vars summary{cursor:pointer;font-size:13px;font-weight:600;color:var(--ink)}\
.hde-vars summary small{font-weight:400;color:var(--mut);margin-left:4px}\
.hde-vars[open] summary{margin-bottom:8px}\
.hde-deco{display:grid;grid-template-columns:repeat(auto-fill,minmax(54px,1fr));gap:6px}\
.hde-deco button{aspect-ratio:1;border:1px solid var(--ln);border-radius:9px;background:#fff;cursor:pointer;padding:4px;display:grid;place-items:center}\
.hde-deco button:hover{background:var(--as)}\
.hde-deco img{width:100%;height:100%;object-fit:contain}\
.hde-pat{display:grid;grid-template-columns:repeat(auto-fill,minmax(46px,1fr));gap:6px}\
.hde-pat button{aspect-ratio:1;border:1px solid var(--ln);border-radius:8px;cursor:pointer;background:#F4F5FC center/40px repeat}\
.hde-pat button.on{outline:2px solid #8C90DD;outline-offset:1px}\
.hde-gal{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}\
@media(max-width:920px){.hde-gal{grid-template-columns:repeat(3,minmax(0,1fr))}}\
@media(max-width:480px){.hde-gal{grid-template-columns:repeat(2,minmax(0,1fr))}}\
.hde-gal button{display:flex;flex-direction:column;gap:4px;padding:5px;border:1px solid var(--ln);border-radius:9px;background:#fff;cursor:pointer;text-align:left;min-width:0}\
.hde-gal button:hover,.hde-gal button.on{border-color:#A9ADE6;background:#F7F7FE}\
.hde-gal .th{width:100%;background:#EEF0FA center/contain no-repeat;border-radius:5px}\
.hde-gal span{font-size:12px;color:var(--ink);line-height:1.3;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\
.hde-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(46px,1fr));gap:6px}\
.hde-grid button{aspect-ratio:1;border:1px solid var(--ln);border-radius:8px;background:#fff;cursor:pointer;display:grid;place-items:center;padding:6px;color:#3C4091}\
.hde-grid button:hover{background:var(--as)}\
.hde-grid img{width:24px;height:24px}\
.hde-tp{display:grid;grid-template-columns:1fr 1fr;gap:6px}\
.hde-tp button{border:1px solid var(--ln);border-radius:9px;background:#F8F8FE;cursor:pointer;padding:10px 6px;color:#262B40;line-height:1.2;min-height:52px}\
.hde-lay{list-style:none;margin:0;padding:0}\
.hde-lay li{display:flex;align-items:center;gap:4px;padding:4px 6px;border:1px solid var(--ln);border-radius:8px;margin:0 0 4px;font-size:13px;cursor:pointer;min-width:0}\
.hde-lay li.on{border-color:#A9ADE6;background:#F5F5FE}\
.hde-lay li span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\
.hde-lay li button{border:0;background:none;color:var(--mut);cursor:pointer;padding:3px;border-radius:5px;display:grid;place-items:center}\
.hde-lay li button:hover{background:var(--as)}\
.hde-msg{font-size:12.5px;color:#3C4091;background:#F3F3FD;border-radius:8px;padding:7px 10px;margin:8px 0 0}\
.hde-msg.warn{color:#8A2E3B;background:#FCF0F2}\
.hde-exp .big{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}\
.hde-exp .big .hde-b{min-height:38px;padding:7px 14px;font-size:14px}\
.hde-kv{font-size:12.5px;color:var(--mut);margin:6px 0 0;line-height:1.6}\
.hde-modal{position:fixed;inset:0;z-index:1000;background:rgba(22,24,48,.55);display:flex;align-items:center;justify-content:center;padding:12px}\
.hde-modal .box{background:#fff;border-radius:14px;max-width:640px;width:100%;max-height:94vh;overflow:auto;padding:14px}\
.hde-modal h3{margin:0 0 8px;font-size:16px;font-weight:600}\
.hde-crop{position:relative;margin:0 auto;touch-action:none;user-select:none;background:#EEF0FA}\
.hde-crop canvas{display:block}\
.hde-crop .r{position:absolute;border:2px solid #fff;box-shadow:0 0 0 9999px rgba(20,20,50,.5),0 0 0 1px #5B5FC7 inset;cursor:move}\
.hde-crop .r.c{border-radius:50%}\
.hde-crop .r i{position:absolute;width:18px;height:18px;background:#fff;border:2px solid #5B5FC7;border-radius:50%}\
.hde-fp{position:absolute;z-index:60;background:#fff;border:1px solid var(--al);border-radius:10px;box-shadow:0 10px 30px -8px rgba(30,30,80,.35);max-height:360px;overflow:auto;width:290px;padding:6px}\
.hde-fp h5{font-size:11.5px;color:var(--mut);margin:6px 6px 2px;font-weight:600}\
.hde-fp button{display:flex;justify-content:space-between;align-items:baseline;gap:8px;width:100%;border:0;background:none;padding:6px 8px;border-radius:7px;cursor:pointer;text-align:left;color:var(--ink)}\
.hde-fp button:hover,.hde-fp button.on{background:var(--as)}\
.hde-fp button em{font-style:normal;font-size:19px;line-height:1.25;white-space:nowrap}\
.hde-fp button small{font-size:11.5px;color:var(--mut);white-space:nowrap}\
.hde-fbtn{min-width:150px;justify-content:space-between}\
.hde-load{position:absolute;inset:0;display:grid;place-items:center;background:rgba(236,238,250,.75);font-size:13px;color:#3C4091;z-index:5}\
';

/* ---------- 편집기 ---------- */
function Editor(root,cfg){this.root=root;this.cfg=cfg;this.unit=cfg.unit||'px';this.pad=cfg.bgPad||0;this.hist=[];this.hi=-1;this.busy=0;this.snapOn=true;this.guidesOn=true;this.vars={};this.thumbs={};this.tplId=null;
 var s=this;(cfg.vars||[]).forEach(function(v){s.vars[v.k]=v.v});EDITORS.push(this)}
var P=Editor.prototype;
P.fmtById=function(id){var f=null;this.cfg.formats.forEach(function(x){if(x.id===id)f=x});return f};
P.F=function(){var f=this.fmt;return {W:f.W,H:f.H,id:f.id,kind:f.kind,zone:f.zone||{x:0,y:0,w:f.W,h:f.H},mask:f.mask,fmt:f,print:this.isPrint(f),safe:f.safe||null}};
P.isPrint=function(f){f=f||this.fmt;if(f.unit)return f.unit==='mm';return this.cfg.exportMode==='print'};
P.u=function(){return this.isPrint()?'mm':'px'};
P.start=async function(){var s=this,c=this.cfg;
 if(!document.getElementById('hde-css')){var st=h('style',{id:'hde-css'});st.textContent=CSS;document.head.appendChild(st)}
 this.root.innerHTML='<div class="hde"><div class="hde-load" style="position:relative;min-height:220px">편집기를 불러오는 중이에요…</div></div>';
 if(c.assetBase)BASE=c.assetBase;try{await needFabric();defineBg()}catch(e){this.root.innerHTML='<div class="hde"><p class="hde-msg warn">편집 프로그램(fabric.js)을 불러오지 못했어요. 인터넷 연결을 확인하고 새로고침해 주세요.</p></div>';return}
 fabric.Object.NUM_FRACTION_DIGITS=4;
 Object.assign(fabric.Object.prototype,{transparentCorners:false,cornerColor:'#FFFFFF',cornerStrokeColor:'#5B5FC7',borderColor:'#5B5FC7',cornerStyle:'circle',cornerSize:11,touchCornerSize:34,borderScaleFactor:1.6,padding:2,snapAngle:15,snapThreshold:4,lockScalingFlip:true});
 fabric.Object.prototype.objectCaching=true;
 if(fabric.Text.prototype.textBaseline==='alphabetical')fabric.Text.prototype.textBaseline='alphabetic';
 if(fabric.Textbox.prototype.controls)fabric.Textbox.prototype.controls=Object.assign({},fabric.Textbox.prototype.controls);
 this.buildUI();
 this.fmt=this.fmtById(c.defaultFormat)||c.formats[0];
 var saved=null;try{saved=JSON.parse(localStorage.getItem('hlde2:'+c.key)||'null')}catch(e){}
 this.initCanvas();
 if(saved&&saved.c){try{await this.loadDoc(saved,true);this.toast('지난번에 만들던 디자인을 불러왔어요. 새로 시작하려면 ‘템플릿’에서 골라 주세요.')}catch(e){saved=null}}
 if(!saved||!saved.c){await this.applyTemplate(c.defaultTemplate||c.templates[0].id,true)}
 this.renderGallery();
 window.addEventListener('resize',debounce(function(){s.fit()},150));
};
P.buildUI=function(){var s=this,c=this.cfg;
 var fopts='',groups={};c.formats.forEach(function(f){(groups[f.group||'크기']=groups[f.group||'크기']||[]).push(f)});
 for(var g in groups){fopts+='<optgroup label="'+esc(g)+'">'+groups[g].map(function(f){return '<option value="'+f.id+'">'+esc(f.label)+'</option>'}).join('')+'</optgroup>'}
 if(c.customSize)fopts+='<optgroup label="직접 입력"><option value="__custom">직접 크기 넣기…</option></optgroup>';
 var html='<div class="hde">'+
 '<div class="hde-top"><label class="hde-f" for="'+c.key+'-fmt">크기</label><select class="hde-sel" id="'+c.key+'-fmt" data-r="fmt">'+fopts+'</select>'+
 (c.customSize?'<span data-r="cust" hidden style="display:inline-flex;gap:4px;align-items:center"><input type="number" data-r="cwi" min="100" max="20000" step="10" style="width:84px" aria-label="가로 mm"> × <input type="number" data-r="chi" min="100" max="20000" step="10" style="width:84px" aria-label="세로 mm"> mm <button type="button" class="hde-b" data-a="custApply">적용</button></span>':'')+
 '<span class="sp"></span>'+
 '<button type="button" class="hde-b ic" data-a="undo" title="되돌리기 (Ctrl+Z)">'+ic('undo-2')+'<span>되돌리기</span></button><button type="button" class="hde-b ic" data-a="redo" title="다시 하기 (Ctrl+Y)">'+ic('redo-2')+'<span>다시</span></button>'+
 '<button type="button" class="hde-b ic" data-a="zout" title="작게 보기" aria-label="작게 보기">'+ic('zoom-out')+'</button><button type="button" class="hde-b" data-a="zfit" title="화면에 맞추기" data-r="zl">100%</button><button type="button" class="hde-b ic" data-a="zin" title="크게 보기" aria-label="크게 보기">'+ic('zoom-in')+'</button>'+
 '<button type="button" class="hde-b on" data-a="guides" title="안내선 보이기/숨기기">안내선</button><button type="button" class="hde-b on" data-a="snap" title="다른 요소·가운데에 맞춰 붙기">자석</button>'+
 '<button type="button" class="hde-b pri" data-a="toExport">'+ic('download')+'내려받기</button></div>'+
 '<div class="hde-main"><div class="hde-col">'+
 '<div class="hde-stage" data-r="stage"><div class="hde-cw" data-r="cw"><canvas data-r="cv"></canvas><svg class="hde-ov" data-r="ov" xmlns="http://www.w3.org/2000/svg"></svg></div></div>'+
 '<div class="hde-info" data-r="info"></div><div class="hde-props" data-r="props"></div>'+
 '<div data-r="prev"></div></div>'+
 '<div class="hde-side"><div class="hde-tabs" role="tablist" data-r="tabs">'+
 [['tpl','템플릿','layout-template'],['text','글자','type'],['deco','꾸미기','sparkles'],['el','도형·아이콘','shapes'],['photo','사진','image'],['bg','배경','palette'],['lay','레이어','layers'],['exp','내려받기','download'],['mine','내 작업','save']].map(function(t){return '<button type="button" role="tab" data-tab="'+t[0]+'">'+ic(t[2],15)+t[1]+'</button>'}).join('')+
 '</div><div class="hde-pane" data-r="pane"></div></div></div>'+
 '<input type="file" accept="image/*" data-r="file" hidden><input type="file" accept="application/json,.json" data-r="jfile" hidden></div>';
 this.root.innerHTML=html;this.el={};$$('[data-r]',this.root).forEach(function(e){s.el[e.getAttribute('data-r')]=e});
 this.root.addEventListener('click',function(ev){var b=ev.target.closest('[data-a]');if(b&&s.root.contains(b)){ev.preventDefault();s.act(b.getAttribute('data-a'),b)}
  var t=ev.target.closest('[data-tab]');if(t)s.tab(t.getAttribute('data-tab'))});
 this.el.fmt.addEventListener('change',function(){if(this.value==='__custom'){s.el.cust.hidden=false;s.el.cwi.value=s.fmt.W;s.el.chi.value=s.fmt.H;s.el.cwi.focus();return}if(s.el.cust)s.el.cust.hidden=true;s.setFormat(this.value)});
 this.el.file.addEventListener('change',function(){var f=this.files&&this.files[0];this.value='';if(f&&s._fileCb)s._fileCb(f)});
 this.el.jfile.addEventListener('change',function(){var f=this.files&&this.files[0];this.value='';if(f)s.importJson(f)});
 document.addEventListener('keydown',function(e){s.key(e)});
 this.tab('tpl');
};
P.toast=function(m,warn){var p=this.el.info;var d=h('div',{class:'hde-msg'+(warn?' warn':'')},esc(m));d.style.width='100%';p.appendChild(d);setTimeout(function(){d.remove()},warn?9000:6000)};
P.pickFile=function(cb){this._fileCb=cb;this.el.file.click()};

/* ----- 캔버스 ----- */
P.initCanvas=function(){var s=this;var cv=new fabric.Canvas(this.el.cv,{preserveObjectStacking:true,backgroundColor:'#FFFFFF',selectionColor:'rgba(91,95,199,.1)',selectionBorderColor:'#5B5FC7',selectionLineWidth:1,stopContextMenu:true,fireRightClick:false,enableRetinaScaling:true,targetFindTolerance:6});
 this.cv=cv;
 var ch=function(){if(!s.busy)s.dirty()};
 cv.on('object:modified',function(e){var o=e.target;if(o&&o.type==='textbox'){if(Math.abs(o.scaleX-1)>.001||Math.abs(o.scaleY-1)>.001)o.hlFitW=null;else if(o.hlFitW&&Math.abs(o.width-o.hlFitW)>.5)o.hlFitW=o.width}ch();s.renderProps()});
 cv.on('object:added',ch);cv.on('object:removed',ch);
 cv.on('text:changed',function(e){var o=e.target;s.autoFit(o);loadFont(o.fontFamily,o.fontWeight,o.text);ch();var ta=$('textarea[data-p=text]',s.el.props);if(ta&&document.activeElement!==ta)ta.value=o.text});
 cv.on('selection:created',function(){s.renderProps();s.markLayer()});cv.on('selection:updated',function(){s.renderProps();s.markLayer()});cv.on('selection:cleared',function(){s.renderProps();s.markLayer()});
 cv.on('mouse:dblclick',function(e){var o=e.target;if(o&&o.hlPh&&o.type!=='image')s.photoInto(o)});
 this.setupSnap();this.fit();
};
P.setupSnap=function(){var s=this,cv=this.cv,lines=[],drawn=false;
 cv.on('object:moving',function(e){lines=[];if(!s.snapOn)return;var o=e.target,z=cv.getZoom(),th=7/z,F=s.F();var b=o.getBoundingRect(true,true);
  var xs=[0,F.W/2,F.W],ys=[0,F.H/2,F.H];if(s.fmt.zone){var Z=s.fmt.zone;xs.push(Z.x,Z.x+Z.w/2,Z.x+Z.w);ys.push(Z.y,Z.y+Z.h/2,Z.y+Z.h)}
  var sel=o.type==='activeSelection'?o.getObjects():[o];
  cv.getObjects().forEach(function(p){if(sel.indexOf(p)>=0||p.hlRole||!p.visible)return;var r=p.getBoundingRect(true,true);xs.push(r.left,r.left+r.width/2,r.left+r.width);ys.push(r.top,r.top+r.height/2,r.top+r.height)});
  function best(vals,targets){var bd=null,bt=null;vals.forEach(function(v){targets.forEach(function(t){var d=t-v;if(Math.abs(d)<th&&(bd===null||Math.abs(d)<Math.abs(bd))){bd=d;bt=t}})});return [bd,bt]}
  var bx=best([b.left,b.left+b.width/2,b.left+b.width],xs),by=best([b.top,b.top+b.height/2,b.top+b.height],ys);
  if(bx[0]!==null){o.left+=bx[0];lines.push({x:bx[1]})}if(by[0]!==null){o.top+=by[0];lines.push({y:by[1]})}if(lines.length)o.setCoords()});
 cv.on('before:render',function(){if(drawn&&cv.contextTop){cv.clearContext(cv.contextTop);drawn=false}});
 cv.on('after:render',function(){if(!lines.length||!cv.contextTop)return;var x=cv.contextTop,z=cv.getZoom(),v=cv.viewportTransform;x.save();x.strokeStyle='#E0457B';x.lineWidth=1;x.setLineDash([4,3]);
  lines.forEach(function(l){x.beginPath();if(l.x!=null){var px=l.x*z+v[4];x.moveTo(px+.5,0);x.lineTo(px+.5,cv.height)}else{var py=l.y*z+v[5];x.moveTo(0,py+.5);x.lineTo(cv.width,py+.5)}x.stroke()});x.restore();drawn=true});
 cv.on('mouse:up',function(){if(lines.length){lines=[];cv.requestRenderAll()}});
};
P.fit=function(){if(!this.cv||!this.fmt)return;var st=this.el.stage,W=this.fmt.W,H=this.fmt.H;var cw=Math.max(160,st.clientWidth-32);var mob=window.innerWidth<700;
 var maxH=mob?Math.min(window.innerHeight*.56,480):Math.min(Math.max(window.innerHeight*.66,380),600);var sc=Math.min(cw/W,maxH/H);this.fitScale=sc;this.setScale(sc)};
P.setScale=function(sc){this.scale=sc;var W=this.fmt.W,H=this.fmt.H;this.cv.setDimensions({width:Math.max(1,Math.round(W*sc)),height:Math.max(1,Math.round(H*sc))});this.cv.setZoom(sc);this.cv.calcOffset();
 this.el.cw.style.width=Math.round(W*sc)+'px';this.el.cw.style.height=Math.round(H*sc)+'px';this.el.stage.style.justifyContent=(W*sc>this.el.stage.clientWidth-32)?'flex-start':'center';
 this.el.zl.textContent=Math.round(sc/(this.fitScale||sc)*100)+'%';this.drawOverlay();this.cv.requestRenderAll()};
P.drawOverlay=function(){var f=this.fmt,ov=this.el.ov,sc=this.scale,W=f.W,H=f.H;ov.setAttribute('viewBox','0 0 '+W+' '+H);ov.setAttribute('width',Math.round(W*sc));ov.setAttribute('height',Math.round(H*sc));
 if(!this.guidesOn){ov.innerHTML='';return}var fs=11.5/sc,sw=1.6,out='';
 if(f.mask){var path='M0 0H'+W+'V'+H+'H0Z ';if(f.mask==='circle'){var r=Math.min(W,H)/2;path+='M'+(W/2-r)+' '+H/2+'a'+r+' '+r+' 0 1 0 '+2*r+' 0a'+r+' '+r+' 0 1 0 '+(-2*r)+' 0Z'}else{var q=W*.3;path+='M'+q+' 0H'+(W-q)+'C'+W+' 0 '+W+' 0 '+W+' '+q+'V'+(H-q)+'C'+W+' '+H+' '+W+' '+H+' '+(W-q)+' '+H+'H'+q+'C0 '+H+' 0 '+H+' 0 '+(H-q)+'V'+q+'C0 0 0 0 '+q+' 0Z'}
  out+='<path d="'+path+'" fill="rgba(30,32,70,.42)" fill-rule="evenodd"/>';var lab=f.mask==='circle'?'원 밖(어두운 곳)은 잘려 보여요':'모서리(어두운 곳)는 잘려 보여요';out+='<text x="'+W/2+'" y="'+(H-fs*.8)+'" font-size="'+fs+'" text-anchor="middle" fill="#fff" font-family="Pretendard Variable,Pretendard,sans-serif" style="paint-order:stroke;stroke:rgba(20,20,50,.6);stroke-width:'+fs*.25+'px">'+lab+'</text>'}
 (f.guides||[]).forEach(function(g,i){var col=g.color||'#E0457B';if(g.fill)out+='<rect x="'+g.x+'" y="'+g.y+'" width="'+g.w+'" height="'+g.h+'" fill="'+g.fill+'"/>';
  out+='<rect x="'+g.x+'" y="'+g.y+'" width="'+g.w+'" height="'+g.h+'" fill="none" stroke="'+col+'" stroke-width="'+sw+'" stroke-dasharray="6 4" vector-effect="non-scaling-stroke"/>';
  var gl=(W*sc<560&&g.sl!=null)?g.sl:g.label;if(gl){var tx=g.lalign==='end'?g.x+g.w-fs*.5:(g.lx!=null?g.lx:g.x+fs*.5);var ly=g.ly!=null?g.ly:g.lpos==='above'?g.y-fs*.45:g.lpos==='below'?g.y+g.h+fs*1.15:g.lpos==='inbottom'?g.y+g.h-fs*.55:(g.y+fs*1.25);out+='<text x="'+tx+'" y="'+(ly)+'"'+(g.lalign==='end'?' text-anchor="end"':'')+' font-size="'+fs+'" fill="'+col+'" font-family="Pretendard Variable,Pretendard,sans-serif" font-weight="600" style="paint-order:stroke;stroke:rgba(255,255,255,.85);stroke-width:'+fs*.28+'px">'+esc(gl)+'</text>'}});
 (f.lines||[]).forEach(function(l){var col=l.color||'#E0457B';out+='<line x1="'+l.x1+'" y1="'+l.y1+'" x2="'+l.x2+'" y2="'+l.y2+'" stroke="'+col+'" stroke-width="'+sw+'" stroke-dasharray="8 5" vector-effect="non-scaling-stroke"/>';if(l.label)out+='<text x="'+(l.lx!=null?l.lx:l.x1+fs*.4)+'" y="'+(l.ly!=null?l.ly:l.y1+fs*1.3)+'" font-size="'+fs+'" fill="'+col+'" font-family="Pretendard Variable,Pretendard,sans-serif" font-weight="600" style="paint-order:stroke;stroke:rgba(255,255,255,.85);stroke-width:'+fs*.28+'px">'+esc(l.label)+'</text>'});
 ov.innerHTML=out};
P.zoom=function(m){if(m===0){this.fit();return}var sc=Math.max(this.fitScale*.25,Math.min(this.fitScale*6,this.scale*m));this.setScale(sc)};

/* ----- 바깥 상태 ----- */
P.info=function(){var f=this.fmt,u=this.u(),t='<span><b>'+esc(f.label)+'</b></span><span>'+f.W+'×'+f.H+(u==='mm'?'mm':'px')+'</span>';if(f.note)t+='<span>'+esc(f.note)+'</span>';
 t+='<span>글자를 두 번 누르면 바로 고쳐요 · 모서리로 크기, 위쪽 동그라미로 회전</span>';this.el.info.innerHTML=t};
P.bgCount=function(){var n=0;this.cv.getObjects().forEach(function(o){if(o.hlRole)n++});return n};
P.userObjs=function(){return this.cv.getObjects().filter(function(o){return !o.hlRole})};

/* ----- 템플릿 ----- */
P.tplById=function(id){var t=null;this.cfg.templates.forEach(function(x){if(x.id===id)t=x});return t};
P.applyTemplate=async function(id,first,carry){var t=this.tplById(id);if(!t)return;var s=this,cv=this.cv,F=this.F();this.busy++;
 var keep=carry;if(!carry&&!first){keep=this.collect();keep.t={};this.memT={}}
 try{var spec=t.build(F,this.vars,this.cfg.ctx||{});var objs=await buildObjs(spec,F);
  cv.discardActiveObject();cv.clear();cv.setBackgroundColor('#FFFFFF');cv.add(bgRect(F,this.pad,spec.bg||'#fff'));objs.forEach(function(o){o.hlTpl=true;if(o.type==='textbox')o.hlDef=o.text;cv.add(o)});
  this.tplId=id;if(keep&&!first)await this.restoreCarry(keep);
 }finally{this.busy--}
 this.setFormatUI();cv.requestRenderAll();this.resetHist();this.renderProps();this.markGallery();this.renderLayers();this.updatePreview()};
/* 크기를 바꿀 때 고친 글·사진을 새 배치로 옮기기 */
P.collect=function(){var r={t:{},p:{},extra:[],bg:null,bgimg:null,dim:null,W:this.fmt.W,H:this.fmt.H};this.cv.getObjects().forEach(function(o){
  if(o.hlRole==='bg')r.bg=o.hlBg;else if(o.hlRole==='bgimg')r.bgimg=o.getSrc();else if(o.hlRole==='bgdim')r.dim=o.opacity;
  else if(o.hlName&&o.type==='textbox'){if(o.text!==o.hlDef)r.t[o.hlName]=o.text}else if(o.hlName&&o.type==='image'&&o.hlPh)r.p[o.hlName]=o.getSrc();
  else if(!o.hlName&&!o.hlRole&&!o.hlTpl)r.extra.push(o.toObject(PROPS))});this.memT=Object.assign(this.memT||{},r.t);this.memP=Object.assign(this.memP||{},r.p);r.t=Object.assign({},this.memT);r.p=Object.assign({},this.memP);return r};
P.restoreCarry=async function(k){var s=this,cv=this.cv,F=this.F();var ps=[];
 cv.getObjects().slice().forEach(function(o){if(o.type==='textbox'&&o.hlName&&k.t[o.hlName]!=null&&k.t[o.hlName]!==o.text){o.set('text',k.t[o.hlName]);s.autoFit(o,true);ps.push(loadFont(o.fontFamily,o.fontWeight,o.text))}
  if(o.hlPh&&k.p[o.hlName])ps.push(s.putPhoto(o,k.p[o.hlName],true))});
 if(k.bgimg)ps.push(this.setBgImage(k.bgimg,k.dim,true));
 if(k.extra.length){var sx=F.W/k.W,sy=F.H/k.H,m=Math.min(sx,sy);await new Promise(function(res){fabric.util.enlivenObjects(k.extra,function(objs){objs.forEach(function(o){var c=o.getCenterPoint();o.set({scaleX:o.scaleX*m,scaleY:o.scaleY*m});o.setPositionByOrigin(new fabric.Point(c.x*sx,c.y*sy),'center','center');o.setCoords();cv.add(o)});res()})})}
 await Promise.all(ps)};
P.autoFit=function(o,keepCenter){if(!o||o.type!=='textbox'||!o.hlFitW)return;var cy=o.top+o.height*o.scaleY/2;fitText(o,o.hlFitW,o.hlFitH);o.set({top:cy-o.height*o.scaleY/2});o.setCoords()};
P.setFormatUI=function(){var f=this.fmt;if(this.fmtById(f.id))this.el.fmt.value=f.id;else this.el.fmt.value='__custom';this.fit();this.info()};
P.setFormat=async function(id,fobj){var f=fobj||this.fmtById(id);if(!f)return;var keep=this.collect();this.fmt=f;this.fit();
 if(this.tplId){await this.applyTemplate(this.tplId,false,keep)}else{this.busy++;this.cv.clear();this.cv.add(bgRect(this.F(),this.pad,keep.bg?JSON.parse(keep.bg):'#fff'));await this.restoreCarry(keep);this.busy--;this.setFormatUI();this.resetHist()}
 this.renderGallery();this.updatePreview();this.dirty()};
P.customFormat=function(){var w=Math.round(+this.el.cwi.value),hh=Math.round(+this.el.chi.value);if(!(w>=100&&w<=20000&&hh>=100&&hh<=20000)){this.toast('가로·세로는 100~20,000mm 사이로 넣어 주세요.',true);return}
 var f=this.cfg.makeCustom?this.cfg.makeCustom(w,hh):{id:'c'+w+'x'+hh,label:'직접 크기 '+w+'×'+hh+'mm',short:w+'x'+hh,W:w,H:hh,kind:w>=hh?'wide':'tall'};this.setFormat(null,f)};

/* ----- 갤러리 ----- */
P.renderGallery=function(){if(this.curTab==='tpl')this.paneTpl()};
P.markGallery=function(){var id=this.tplId;$$('.hde-gal button',this.el.pane).forEach(function(b){b.classList.toggle('on',b.getAttribute('data-t')===id)})};
P.tplList=function(){var s=this,c=this.cfg,q=(this.tplQ||'').trim().toLowerCase(),fl=this.tplFl||'';return c.templates.filter(function(t){if(s.tplCat!=='전체'&&t.cat!==s.tplCat)return false;if(fl==='ph'&&!t.ph)return false;if(fl==='pe'&&!t.pe)return false;if(fl==='e3'&&!t.e3)return false;
  if(q){var hay=(t.name+' '+t.cat+' '+(t.kw||'')).toLowerCase();return q.split(/\s+/).every(function(w){return hay.indexOf(w)>=0})}return true})};
P.paneTpl=function(){var s=this,c=this.cfg,cats=['전체'].concat(c.cats||[]);this.tplCat=this.tplCat||'전체';this.tplN=this.tplN||40;
 var vh='';if(c.vars&&c.vars.length){vh='<details class="hde-vars"'+(this._varsOpen?' open':'')+'><summary>내 정보 넣기 <small>한 번 적으면 모든 템플릿에 들어가요</small></summary>'+c.vars.map(function(v){return '<div class="hde-row"><label style="width:100%;flex-direction:column;align-items:stretch;gap:3px;white-space:normal">'+esc(v.label)+'<input type="text" data-v="'+v.k+'" value="'+esc(s.vars[v.k])+'" maxlength="40"></label></div>'}).join('')+'<button type="button" class="hde-b" data-a="varsApply" style="margin-bottom:6px">지금 디자인에 넣기</button></details>'}
 var list=this.tplList();
 this.el.pane.innerHTML=vh+'<h4>템플릿 '+c.templates.length+'가지</h4><input type="search" data-tq placeholder="찾기: '+esc(c.searchHint||'요리, 여행, 개업…')+'" aria-label="템플릿 찾기" value="'+esc(this.tplQ||'')+'"><div class="hde-chips hde-scroll" style="margin-top:8px">'+cats.map(function(k){return '<button type="button" data-cat="'+esc(k)+'" class="'+(k===s.tplCat?'on':'')+'">'+esc(k)+'</button>'}).join('')+'</div>'+
  '<div class="hde-chips">'+[['','모두'],['ph','사진 넣는 템플릿'],['pe','사람 그림'],['e3','3D 그림']].map(function(f){return '<button type="button" data-fl="'+f[0]+'" class="'+((s.tplFl||'')===f[0]?'on':'')+'">'+f[1]+'</button>'}).join('')+'</div>'+
  '<p class="s" data-tcount>'+list.length+'개</p><div class="hde-gal" data-r2="gal"></div>'+(list.length>this.tplN?'<button type="button" class="hde-b" data-more style="width:100%;margin-top:8px">더 보기 (남은 '+(list.length-this.tplN)+'개)</button>':'');
 var p=this.el.pane;
 $$('[data-cat]',p).forEach(function(b){b.onclick=function(){s.tplCat=b.getAttribute('data-cat');s.tplN=40;s.paneTpl()}});
 $$('[data-fl]',p).forEach(function(b){b.onclick=function(){s.tplFl=b.getAttribute('data-fl');s.tplN=40;s.paneTpl()}});
 var tq=$('[data-tq]',p);tq.oninput=debounce(function(){if(s.curTab!=='tpl')return;s.tplQ=tq.value;s.tplN=40;var pos=tq.selectionStart;s.paneTpl();var n=$('[data-tq]',s.el.pane);n.focus();try{n.setSelectionRange(pos,pos)}catch(e){}},350);
 var mo=$('[data-more]',p);if(mo)mo.onclick=function(){s.tplN+=40;var st=s.el.pane.scrollTop;s.paneTpl();s.el.pane.scrollTop=st};
 var dv=$('.hde-vars',p);if(dv)dv.addEventListener('toggle',function(){s._varsOpen=dv.open});
 $$('[data-v]',p).forEach(function(i){i.onchange=function(){s.vars[i.getAttribute('data-v')]=i.value;s.thumbs={};s.paneTpl()}});
 var gal=$('[data-r2=gal]',p),F=this.F(),ar=F.W/F.H,wide=ar>2.6;gal.style.gridTemplateColumns=wide?'minmax(0,1fr)':ar<0.7?'repeat(3,minmax(0,1fr))':'';
 var shown=list.slice(0,this.tplN);
 shown.forEach(function(t){var b=h('button',{type:'button','data-t':t.id,title:t.name+' 템플릿 쓰기'},'<div class="th" style="aspect-ratio:'+F.W+'/'+Math.max(F.H,F.W*(wide?.16:.28))+'"></div><span>'+esc(t.name)+'</span>');b.onclick=function(){s.applyTemplate(t.id)};gal.appendChild(b)});
 this.markGallery();this.thumbObserve(gal)};
P.thumbObserve=function(gal){var s=this,F=this.F(),key=F.id+'|'+F.W+'x'+F.H;this.thumbs[key]=this.thumbs[key]||{};var cache=this.thumbs[key];var my=(this._tq=(this._tq||0)+1);var queue=[],running=false;
 function run(){if(running)return;running=true;(async function(){while(queue.length){if(my!==s._tq||s.curTab!=='tpl'){running=false;return}var b=queue.shift(),id=b.getAttribute('data-t'),t=s.tplById(id),url=cache[id];
   if(url==null){try{url=await s.thumb(t,F)}catch(e){console.warn(e);url=''}cache[id]=url}var th=$('.th',b);if(th&&url)th.style.backgroundImage='url('+url+')'}running=false})()}
 var bs=$$('button[data-t]',gal);bs.forEach(function(b){var id=b.getAttribute('data-t');if(cache[id]){$('.th',b).style.backgroundImage='url('+cache[id]+')'}});
 if(!('IntersectionObserver' in window)){bs.forEach(function(b){if(!cache[b.getAttribute('data-t')])queue.push(b)});run();return}
 if(this._io)this._io.disconnect();var io=this._io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.unobserve(e.target);if(!cache[e.target.getAttribute('data-t')])queue.push(e.target)}});run()},{root:null,rootMargin:'200px'});
 bs.forEach(function(b){io.observe(b)})};
P.thumb=async function(t,F){var tw=F.W>=F.H?320:Math.max(110,320*F.W/F.H),z=tw/F.W,th=Math.max(1,Math.round(F.H*z));var sc=new fabric.StaticCanvas(null,{width:Math.round(tw),height:th,enableRetinaScaling:false,renderOnAddRemove:false});
 var spec=t.build(F,this.vars,this.cfg.ctx||{});var objs=await buildObjs(spec,F);sc.add(bgRect(F,0,spec.bg||'#fff'));objs.forEach(function(o){sc.add(o)});sc.setZoom(z);await prepBgs(sc,z);sc.renderAll();
 var u=sc.toDataURL({format:'jpeg',quality:.82});sc.dispose();return u};
P.applyVars=function(){var s=this;this.memT={};this.cv.getObjects().forEach(function(o){if(o.type==='textbox'&&o.hlName&&s.vars[o.hlName]!=null&&s.vars[o.hlName]!==''){o.set('text',s.vars[o.hlName]);s.autoFit(o,true);loadFont(o.fontFamily,o.fontWeight,o.text)}});this.cv.requestRenderAll();this.dirty();this.renderProps()};

/* ----- 기록(되돌리기) ----- */
P.snap=function(){return JSON.stringify({c:this.cv.toJSON(PROPS)})};
P.resetHist=function(){this.hist=[this.snap()];this.hi=0;this.histUI();this.autosave()};
P.dirty=function(){var s=this;clearTimeout(this._dt);this._dt=setTimeout(function(){s.push()},260)};
P.push=function(){if(this.busy)return;var j=this.snap();if(this.hist[this.hi]===j)return;this.hist=this.hist.slice(0,this.hi+1);this.hist.push(j);if(this.hist.length>60)this.hist.shift();this.hi=this.hist.length-1;this.histUI();this.autosave();this.renderLayers();this.updatePreview()};
P.histUI=function(){var u=$('[data-a=undo]',this.root),r=$('[data-a=redo]',this.root);if(u)u.disabled=this.hi<=0;if(r)r.disabled=this.hi>=this.hist.length-1};
P.undo=async function(d){var n=this.hi+d;if(n<0||n>=this.hist.length)return;this.hi=n;await this.loadJson(JSON.parse(this.hist[n]).c);this.histUI();this.autosave();this.renderLayers();this.updatePreview();this.renderProps()};
P.loadJson=function(json){var s=this,cv=this.cv;this.busy++;return new Promise(function(res){cv.loadFromJSON(json,function(){s.busy--;cv.requestRenderAll();s.fontsFor();res()})})};
P.fontsFor=function(){var s=this;var ps=[];this.cv.getObjects().forEach(function(o){if(o.type==='textbox')ps.push(loadFont(o.fontFamily,o.fontWeight,o.text))});Promise.all(ps).then(function(){s.reflow()})};
P.reflow=function(){if(!this.cv||!window.fabric)return;fabric.charWidthsCache={};this.cv.getObjects().forEach(function(o){if(o.type==='textbox'){o.initDimensions();o.setCoords();o.dirty=true}});this.cv.requestRenderAll()};
P.autosave=debounce(function(){var d={v:2,fmt:this.fmt,tpl:this.tplId,vars:this.vars,c:JSON.parse(this.hist[this.hi]||'{}').c};try{localStorage.setItem('hlde2:'+this.cfg.key,JSON.stringify(d));this.saveOk=true}catch(e){this.saveOk=false}if(this.curTab==='mine')this.paneMine()},500);
P.loadDoc=async function(d,quiet){if(d.fmt&&d.fmt.W&&d.fmt.H){this.fmt=this.fmtById(d.fmt.id)||d.fmt}if(d.vars)Object.assign(this.vars,d.vars);this.tplId=d.tpl||null;this.fit();await this.loadJson(d.c);this.setFormatUI();this.resetHist();this.renderLayers();this.updatePreview();this.renderProps()};
P.exportJson=function(){var d={app:'honglife-design',page:this.cfg.key,v:1,fmt:this.fmt,tpl:this.tplId,vars:this.vars,c:this.cv.toJSON(PROPS)};dl(new Blob([JSON.stringify(d)],{type:'application/json'}),(this.cfg.fileBase||'디자인')+'_'+(this.fmt.short||this.fmt.id)+'.json')};
P.importJson=async function(f){try{var d=JSON.parse(await f.text());if(d.app!=='honglife-design'||!d.c)throw 0;if(d.page&&d.page!==this.cfg.key)this.toast('다른 도구에서 만든 파일이라 모양이 조금 다를 수 있어요.');await this.loadDoc(d);this.toast('파일을 불러왔어요.')}catch(e){this.toast('이 도구에서 저장한 디자인 파일(.json)만 불러올 수 있어요.',true)}};

/* ----- 요소 추가 ----- */
P.center=function(){var F=this.F(),z=F.zone;return {x:z.x+z.w/2,y:z.y+z.h/2,u:Math.min(z.w,z.h)}};
P.addObj=function(o,noCenter){var c=this.center();if(!noCenter){o.setPositionByOrigin(new fabric.Point(c.x,c.y),'center','center')}o.setCoords();this.cv.add(o);this.cv.setActiveObject(o);this.cv.requestRenderAll();this.renderLayers()};
P.addText=async function(p){var c=this.center(),F=this.F(),u=Math.min(F.zone.w,F.zone.h*2.4);var e=Object.assign({t:'text',x:0,y:0,w:u*.8,fit:false},p);e.s=e.k*u;await loadFont(e.f,e.wt,e.text);var o=makeText(e);this.addObj(o)};
P.addShape=function(k){var c=this.center(),u=c.u*.42;var w=u,hh=u;if(k==='line'){w=u*2;hh=Math.max(2,u*.03)}if(k==='ribbon'||k==='tag'||k==='arrow'){w=u*2;hh=u*.6}if(k==='bubble')hh=u*.9;
 var o=makeShape(k,0,0,w,hh,k==='line'?'#262B40':'#5B5FC7',{});this.addObj(o)};
P.addIcon=async function(n){var c=this.center();try{var o=await makeIcon({name:n,x:0,y:0,s:c.u*.35,c:'#262B40',sw:2});this.addObj(o)}catch(e){this.toast('아이콘을 불러오지 못했어요. 인터넷 연결을 확인해 주세요.',true)}};
P.addPhoto=function(){var s=this;this.pickFile(async function(f){try{var u=await prepPhoto(f,s.cfg.photoMax||3000);var img=await s.imgFrom(u);var c=s.center(),F=s.F();var m=Math.min(F.zone.w*.6/img.width,F.zone.h*.8/img.height);img.set({scaleX:m,scaleY:m,hlMask:'none'});s.addObj(img);s.recent(u)}catch(e){s.toast(e.message||'사진을 넣지 못했어요.',true)}})};
P.imgFrom=function(u){return new Promise(function(res,rej){fabric.Image.fromURL(u,function(i){if(!i||!i.width)rej(new Error('사진을 읽지 못했어요'));else res(i)})})};
P.recent=function(u){this.recents=(this.recents||[]).filter(function(x){return x!==u});this.recents.unshift(u);this.recents=this.recents.slice(0,8);if(this.curTab==='photo')this.panePhoto()};
P.photoInto=function(target){var s=this;this.pickFile(async function(f){try{var u=await prepPhoto(f,s.cfg.photoMax||3000);await s.putPhoto(target,u);s.recent(u)}catch(e){s.toast(e.message||'사진을 넣지 못했어요.',true)}})};
P.putPhoto=async function(t,u,quiet){var img=await this.imgFrom(u),cv=this.cv;var tw=t.getScaledWidth(),th=t.getScaledHeight();if(t.type==='group'&&t.clipPath){tw=t.clipPath.getScaledWidth?t.clipPath.width*(t.scaleX||1):tw;th=t.clipPath.height*(t.scaleY||1)}
 var iw=img.width,ih=img.height,cw=iw,ch=iw*th/tw;if(ch>ih){ch=ih;cw=ih*tw/th}
 var ctr=t.getCenterPoint();img.set({cropX:(iw-cw)/2,cropY:(ih-ch)/2,width:cw,height:ch,scaleX:tw/cw,scaleY:tw/cw,angle:t.angle||0,hlPh:t.hlPh||'rect',hlName:t.hlName,hlMask:t.hlPh==='circle'?'circle':t.hlPh==='round'?'round':t.hlPh==='arch'?'arch':(t.hlMask||'none'),opacity:t.opacity});
 img.setPositionByOrigin(ctr,'center','center');this.mask(img);var idx=cv.getObjects().indexOf(t);this.busy++;cv.remove(t);cv.insertAt(img,idx);this.busy--;img.setCoords();if(!quiet){cv.setActiveObject(img);this.dirty()}cv.requestRenderAll()};
P.mask=function(img){var m=img.hlMask||'none',w=img.width,hh=img.height;if(m==='circle')img.clipPath=new fabric.Ellipse({rx:w/2,ry:hh/2,originX:'center',originY:'center',left:0,top:0});
 else if(m==='arch'){var ap=new fabric.Path(archPath(w,hh),{originX:'center',originY:'center',left:0,top:0});img.clipPath=ap}
 else if(m==='round')img.clipPath=new fabric.Rect({width:w,height:hh,rx:Math.min(w,hh)*.12,ry:Math.min(w,hh)*.12,originX:'center',originY:'center',left:0,top:0});else img.clipPath=null;img.dirty=true};

/* ----- 배경 ----- */
P.bgObj=function(r){var f=null;this.cv.getObjects().forEach(function(o){if(o.hlRole===r)f=o});return f};
P.setBg=function(desc){var old=this.bgObj('bg');var b=bgRect(this.F(),this.pad,desc);this.busy++;if(old)this.cv.remove(old);this.cv.insertAt(b,0);this.busy--;this.cv.requestRenderAll();this.dirty()};
P.bgDesc=function(){var b=this.bgObj('bg');try{return JSON.parse(b.hlBg)}catch(e){return '#FFFFFF'}};
P.setBgImage=async function(u,dim,quiet){var F=this.F(),p=this.pad,cv=this.cv;var old=this.bgObj('bgimg');if(old)cv.remove(old);var od=this.bgObj('bgdim');if(od)cv.remove(od);
 if(!u){cv.requestRenderAll();this.dirty();return}var img=await this.imgFrom(u);var W=F.W+2*p,H=F.H+2*p;var iw=img.width,ih=img.height,cw=iw,ch=iw*H/W;if(ch>ih){ch=ih;cw=ih*W/H}
 img.set({cropX:(iw-cw)/2,cropY:(ih-ch)/2,width:cw,height:ch,scaleX:W/cw,scaleY:W/cw,left:-p,top:-p,selectable:false,evented:false,hlRole:'bgimg'});
 var d=new fabric.Rect({left:-p,top:-p,width:W,height:H,fill:'#000',opacity:dim==null?.25:dim,selectable:false,evented:false,hlRole:'bgdim'});
 this.busy++;cv.insertAt(img,1);cv.insertAt(d,2);this.busy--;cv.requestRenderAll();if(!quiet)this.dirty()};

/* ----- 선택 요소 조작 ----- */
P.sel=function(){return this.cv.getActiveObject()};
P.act=async function(a,b){var s=this,cv=this.cv,o=this.sel();
 switch(a){
 case 'undo':return this.undo(-1);case 'redo':return this.undo(1);
 case 'zin':return this.zoom(1.25);case 'zout':return this.zoom(.8);case 'zfit':return this.zoom(0);
 case 'guides':this.guidesOn=!this.guidesOn;b.classList.toggle('on',this.guidesOn);return this.drawOverlay();
 case 'snap':this.snapOn=!this.snapOn;b.classList.toggle('on',this.snapOn);return;
 case 'toExport':this.tab('exp');if(window.innerWidth<920)this.el.pane.scrollIntoView({behavior:'smooth',block:'start'});return;
 case 'custApply':return this.customFormat();
 case 'varsApply':$$('[data-v]',this.el.pane).forEach(function(i){s.vars[i.getAttribute('data-v')]=i.value});this.thumbs={};this.applyVars();this.paneTpl();return;
 case 'del':if(!o)return;if(o.isEditing)return;cv.getActiveObjects().forEach(function(x){cv.remove(x)});cv.discardActiveObject();cv.requestRenderAll();return;
 case 'dup':if(!o)return;o.clone(function(cl){cv.discardActiveObject();cl.set({left:cl.left+20/s.scale,top:cl.top+20/s.scale,evented:true});if(cl.type==='activeSelection'){cl.canvas=cv;cl.forEachObject(function(x){cv.add(x)});cl.setCoords()}else cv.add(cl);cv.setActiveObject(cl);cv.requestRenderAll()},PROPS);return;
 case 'fwd':case 'bwd':case 'top':case 'bot':if(!o)return;var n=this.bgCount();if(a==='fwd')cv.bringForward(o);else if(a==='bwd')cv.sendBackwards(o);else if(a==='top')cv.bringToFront(o);else cv.sendToBack(o);
  if(cv.getObjects().indexOf(o)<n)cv.moveTo(o,n);cv.requestRenderAll();this.dirty();return;
 case 'lock':if(!o)return;var L=!o.hlLocked;this.lock(o,L);this.renderProps();return;
 case 'hc':case 'vc':if(!o)return;var F=this.F(),r=o.getBoundingRect(true,true);if(a==='hc')o.left+=F.W/2-(r.left+r.width/2);else o.top+=F.H/2-(r.top+r.height/2);o.setCoords();cv.requestRenderAll();this.dirty();return;
 case 'al-l':case 'al-c':case 'al-r':case 'al-t':case 'al-m':case 'al-b':return this.align(a.slice(3));
 case 'photoIn':if(o)this.photoInto(o);return;
 case 'crop':if(o&&o.type==='image')this.crop(o);return;
 case 'rmbg':if(o&&o.type==='image')this.removeBg(o);return;
 case 'addPhoto':return this.addPhoto();
 case 'bgPhoto':this.pickFile(async function(f){try{var u=await prepPhoto(f,s.cfg.photoMax||3000);await s.setBgImage(u)}catch(e){s.toast(e.message,true)}if(s.curTab==='bg')s.paneBg()});return;
 case 'bgPhotoDel':await this.setBgImage(null);if(this.curTab==='bg')this.paneBg();return;
 case 'saveJson':return this.exportJson();case 'loadJson':return this.el.jfile.click();
 case 'blank':this.busy++;cv.clear();cv.add(bgRect(this.F(),this.pad,'#FFFFFF'));this.busy--;this.tplId=null;this.resetHist();this.renderLayers();this.markGallery();this.updatePreview();return;
 case 'exp-png':case 'exp-jpg':case 'exp-circle':case 'exp-pdf':return this.doExport(a.slice(4),b);
 case 'fontPick':return this.fontPicker(b);
 case 'flip':if(o){o.set('flipX',!o.flipX);cv.requestRenderAll();this.dirty()}return;
 }};
P.lock=function(o,L){o.set({hlLocked:L,lockMovementX:L,lockMovementY:L,lockRotation:L,lockScalingX:L,lockScalingY:L,hasControls:!L,editable:o.type==='textbox'?!L:o.editable});this.cv.requestRenderAll();this.dirty();this.renderLayers()};
P.align=function(d){var cv=this.cv,objs=cv.getActiveObjects();if(!objs.length)return;var F=this.F();var box;
 if(objs.length===1){box={l:0,t:0,r:F.W,b:F.H}}else{cv.discardActiveObject();box=null;objs.forEach(function(o){var r=o.getBoundingRect(true,true);if(!box)box={l:r.left,t:r.top,r:r.left+r.width,b:r.top+r.height};else{box.l=Math.min(box.l,r.left);box.t=Math.min(box.t,r.top);box.r=Math.max(box.r,r.left+r.width);box.b=Math.max(box.b,r.top+r.height)}})}
 objs.forEach(function(o){var r=o.getBoundingRect(true,true);if(d==='l')o.left+=box.l-r.left;if(d==='r')o.left+=box.r-(r.left+r.width);if(d==='c')o.left+=(box.l+box.r)/2-(r.left+r.width/2);if(d==='t')o.top+=box.t-r.top;if(d==='b')o.top+=box.b-(r.top+r.height);if(d==='m')o.top+=(box.t+box.b)/2-(r.top+r.height/2);o.setCoords()});
 if(objs.length>1){var a=new fabric.ActiveSelection(objs,{canvas:cv});cv.setActiveObject(a)}cv.requestRenderAll();this.dirty()};
P.key=function(e){var t=e.target,tag=(t&&t.tagName)||'';var o=this.sel();if(o&&o.isEditing)return;if(/INPUT|TEXTAREA|SELECT/.test(tag)&&!(t.getAttribute&&t.getAttribute('data-fabric')))return;
 if(!this.root.isConnected)return;var r=this.el.stage.getBoundingClientRect();if(r.bottom<0||r.top>window.innerHeight)return;
 var k=e.key,mod=e.ctrlKey||e.metaKey;
 if(mod&&(k==='z'||k==='Z')){e.preventDefault();this.undo(e.shiftKey?1:-1);return}if(mod&&(k==='y'||k==='Y')){e.preventDefault();this.undo(1);return}
 if(!o)return;if(k==='Delete'||k==='Backspace'){e.preventDefault();this.act('del');return}if(mod&&(k==='d'||k==='D')){e.preventDefault();this.act('dup');return}
 var st=(e.shiftKey?10:1)/this.scale;if(k==='ArrowLeft'||k==='ArrowRight'||k==='ArrowUp'||k==='ArrowDown'){e.preventDefault();if(k==='ArrowLeft')o.left-=st;if(k==='ArrowRight')o.left+=st;if(k==='ArrowUp')o.top-=st;if(k==='ArrowDown')o.top+=st;o.setCoords();this.cv.requestRenderAll();this.dirty()}};

/* ----- 속성 패널 ----- */
var SW=['#FFFFFF','#111827','#5B5FC7','#3D41A0','#7C83FD','#2B6CB0','#0EA5A4','#16A34A','#F5C542','#F59E0B','#EF4444','#D61F69','#F472B6','#8B5CF6','#9CA3AF','#1F2A44'];
function sw(p){return '<div class="hde-sw" data-sw="'+p+'">'+SW.map(function(c){return '<button type="button" style="background:'+c+'" data-c="'+c+'" aria-label="'+c+' 색"></button>'}).join('')+'</div>'}
function hex(c){if(!c||typeof c!=='string')return '#000000';if(/^#[0-9a-f]{6}$/i.test(c))return c;if(/^#[0-9a-f]{3}$/i.test(c))return '#'+c[1]+c[1]+c[2]+c[2]+c[3]+c[3];var m=c.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);if(m)return '#'+[m[1],m[2],m[3]].map(function(x){return (+x).toString(16).padStart(2,'0')}).join('');return '#000000'}
var ACTS='<div class="hde-row"><button type="button" class="hde-b" data-a="dup">'+ic('copy')+'복제</button><button type="button" class="hde-b" data-a="del">'+ic('trash-2')+'지우기</button><button type="button" class="hde-b" data-a="fwd">'+ic('chevron-up')+'앞으로</button><button type="button" class="hde-b" data-a="bwd">'+ic('chevron-down')+'뒤로</button><button type="button" class="hde-b" data-a="hc">가로 가운데</button><button type="button" class="hde-b" data-a="vc">세로 가운데</button><button type="button" class="hde-b" data-a="lock" data-r3="lock">'+ic('lock')+'잠그기</button></div>';
P.renderProps=function(){var s=this,o=this.sel(),p=this.el.props;if(!p)return;if(!o){p.innerHTML='<p class="tip">화면의 글자·도형·사진을 눌러서 고쳐요. 글자는 <b style="font-weight:600">두 번 누르면</b> 바로 고칠 수 있어요. 여러 개는 빈 곳을 끌어 한꺼번에 골라요.</p>';return}
 var html='',t=o.type;
 if(t==='activeSelection'){html='<div class="hde-row"><b style="font-weight:600">'+o.getObjects().length+'개 선택</b></div><div class="hde-row"><span class="hde-f">줄 맞추기</span><button type="button" class="hde-b" data-a="al-l">왼쪽</button><button type="button" class="hde-b" data-a="al-c">가운데</button><button type="button" class="hde-b" data-a="al-r">오른쪽</button><button type="button" class="hde-b" data-a="al-t">위</button><button type="button" class="hde-b" data-a="al-m">중간</button><button type="button" class="hde-b" data-a="al-b">아래</button></div><div class="hde-row"><button type="button" class="hde-b" data-a="dup">'+ic('copy')+'복제</button><button type="button" class="hde-b" data-a="del">'+ic('trash-2')+'지우기</button></div>';p.innerHTML=html;return}
 if(t==='textbox'){var fi=FI[o.fontFamily]||{n:o.fontFamily,w:[400]};var sh=o.shadow;
  html='<div class="hde-row"><textarea data-p="text" rows="2" aria-label="글자 내용">'+esc(o.text)+'</textarea></div>'+
  '<div class="hde-row"><button type="button" class="hde-b hde-fbtn" data-a="fontPick" style="font-family:\''+esc(o.fontFamily)+'\'">'+esc(fi.n)+' <span aria-hidden="true">▾</span></button>'+(fi.w.length>1?'<label>굵기<select class="hde-sel" data-p="fontWeight">'+fi.w.map(function(w){return '<option value="'+w+'"'+(nearW(o.fontFamily,+o.fontWeight)===w?' selected':'')+'>'+({100:'아주 얇게',200:'얇게',300:'얇게',400:'보통',500:'중간',600:'조금 굵게',700:'굵게',800:'아주 굵게',900:'가장 굵게'}[w])+'</option>'}).join('')+'</select></label>':'')+
  '<label>크기('+this.u()+')<input type="number" data-p="fontSize" min="1" step="1" value="'+Math.round(o.fontSize*o.scaleY)+'"></label></div>'+
  '<div class="hde-row"><label>글자 색<input type="color" data-p="fill" value="'+hex(o.fill)+'"></label>'+sw('fill')+'</div>'+
  '<div class="hde-row"><span class="hde-f">정렬</span><button type="button" class="hde-b ic'+(o.textAlign==='left'?' on':'')+'" data-al="left" aria-label="왼쪽 정렬">'+ic('align-left')+'</button><button type="button" class="hde-b ic'+(o.textAlign==='center'?' on':'')+'" data-al="center" aria-label="가운데 정렬">'+ic('align-center')+'</button><button type="button" class="hde-b ic'+(o.textAlign==='right'?' on':'')+'" data-al="right" aria-label="오른쪽 정렬">'+ic('align-right')+'</button>'+
  '<label>자간<input type="range" data-p="charSpacing" min="-150" max="600" step="10" value="'+(o.charSpacing||0)+'"></label><label>줄 간격<input type="range" data-p="lineHeight" min="0.7" max="2.2" step="0.02" value="'+o.lineHeight+'"></label></div>'+
  '<div class="hde-row"><label>외곽선<input type="color" data-p="stroke" value="'+hex(o.stroke||'#000000')+'"></label><label>두께<input type="range" data-p="strokeWidth" min="0" max="'+Math.round(o.fontSize*.18)+'" step="'+Math.max(.1,o.fontSize/400)+'" value="'+(o.strokeWidth||0)+'"></label></div>'+
  '<div class="hde-row"><label><input type="checkbox" data-p="shOn"'+(sh?' checked':'')+'> 그림자</label><label>색<input type="color" data-p="shC" value="'+hex(sh?sh.color:'#000000')+'"></label><label>흐림<input type="range" data-p="shB" min="0" max="'+Math.round(o.fontSize*.4)+'" step="1" value="'+(sh?sh.blur:Math.round(o.fontSize*.08))+'"></label><label>거리<input type="range" data-p="shD" min="0" max="'+Math.round(o.fontSize*.2)+'" step="1" value="'+(sh?Math.round(Math.hypot(sh.offsetX,sh.offsetY)):Math.round(o.fontSize*.04))+'"></label></div>'+
  '<div class="hde-row"><label>투명도<input type="range" data-p="opacity" min="0.1" max="1" step="0.05" value="'+o.opacity+'"></label><label><input type="checkbox" data-p="it"'+(o.fontStyle==='italic'?' checked':'')+'> 기울임</label></div>'+ACTS}
 else if(o.hlTi){html='<div class="hde-row"><label>색<input type="color" data-p="tiC" value="'+hex(o.hlTiC)+'"></label>'+sw('tiC')+'</div><div class="hde-row"><label>선 두께<input type="range" data-p="tiW" min="0.8" max="3" step="0.1" value="'+(o.hlTiW||1.8)+'"></label><label>투명도<input type="range" data-p="opacity" min="0.1" max="1" step="0.05" value="'+o.opacity+'"></label></div>'+ACTS}
 else if(o.hlAsset){html='<div class="hde-row"><button type="button" class="hde-b" data-a="flip">좌우 뒤집기</button><label>투명도<input type="range" data-p="opacity" min="0.1" max="1" step="0.05" value="'+o.opacity+'"></label><span class="hde-f" style="white-space:normal">‘꾸미기’에서 다른 그림을 더 넣을 수 있어요.</span></div>'+ACTS}
 else if(t==='image'){html='<div class="hde-row"><button type="button" class="hde-b pri" data-a="photoIn">'+ic('upload')+'사진 바꾸기</button><button type="button" class="hde-b" data-a="crop">'+ic('crop')+'자르기·위치</button><button type="button" class="hde-b" data-a="rmbg">'+ic('wand-sparkles')+'배경 지우기 (AI)</button></div>'+
  '<div class="hde-row"><span class="hde-f">모양</span>'+[['none','네모'],['round','둥근 네모'],['circle','원']].map(function(m){return '<button type="button" class="hde-b'+((o.hlMask||'none')===m[0]?' on':'')+'" data-mask="'+m[0]+'">'+m[1]+'</button>'}).join('')+'<label>투명도<input type="range" data-p="opacity" min="0.1" max="1" step="0.05" value="'+o.opacity+'"></label></div>'+ACTS}
 else if(o.hlPh){html='<div class="hde-row"><button type="button" class="hde-b pri" data-a="photoIn">'+ic('upload')+'이 자리에 사진 넣기</button><span class="hde-f" style="white-space:normal">사진은 이 모양에 맞춰 잘려 들어가요.</span></div>'+ACTS}
 else if(o.hlIcon){html='<div class="hde-row"><label>색<input type="color" data-p="iconC" value="'+hex(o.getObjects?o.getObjects()[0].stroke:o.stroke)+'"></label>'+sw('iconC')+'</div><div class="hde-row"><label>선 두께<input type="range" data-p="iconW" min="0.5" max="4" step="0.25" value="'+((o.getObjects?o.getObjects()[0].strokeWidth:o.strokeWidth)||2)+'"></label><label><input type="checkbox" data-p="iconF"'+(o.hlIconFill?' checked':'')+'> 속 채우기</label><label>투명도<input type="range" data-p="opacity" min="0.1" max="1" step="0.05" value="'+o.opacity+'"></label></div>'+ACTS}
 else{var isG=o.fill&&typeof o.fill==='object';html='<div class="hde-row"><label>채우기<input type="color" data-p="fill" value="'+hex(isG?o.fill.colorStops[0].color:o.fill)+'"></label>'+sw('fill')+'</div>'+
  '<div class="hde-row"><label>테두리<input type="color" data-p="stroke" value="'+hex(o.stroke||'#000000')+'"></label><label>두께<input type="range" data-p="strokeWidth" min="0" max="'+Math.round(Math.max(4,Math.min(o.width*o.scaleX,o.height*o.scaleY)*.15))+'" step="0.5" value="'+(o.strokeWidth||0)+'"></label>'+(o.type==='rect'?'<label>둥글게<input type="range" data-p="rx" min="0" max="'+Math.round(Math.min(o.width,o.height)/2)+'" step="1" value="'+(o.rx||0)+'"></label>':'')+'<label>투명도<input type="range" data-p="opacity" min="0.05" max="1" step="0.05" value="'+o.opacity+'"></label></div>'+ACTS}
 p.innerHTML=html;
 var lb=$('[data-r3=lock]',p);if(lb&&o.hlLocked)lb.innerHTML=ic('lock-open')+'잠금 풀기';
 $$('[data-p]',p).forEach(function(inp){var ev=(inp.type==='checkbox'||inp.tagName==='SELECT')?'change':'input';inp.addEventListener(ev,function(){s.setProp(inp.getAttribute('data-p'),inp.type==='checkbox'?inp.checked:inp.value)})});
 $$('[data-sw] button',p).forEach(function(b){b.onclick=function(){var k=b.parentNode.getAttribute('data-sw');s.setProp(k,b.getAttribute('data-c'));var i=$('input[data-p='+k+']',p);if(i)i.value=b.getAttribute('data-c')}});
 $$('[data-al]',p).forEach(function(b){b.onclick=function(){s.setProp('textAlign',b.getAttribute('data-al'));$$('[data-al]',p).forEach(function(x){x.classList.toggle('on',x===b)})}});
 $$('[data-mask]',p).forEach(function(b){b.onclick=function(){var m=b.getAttribute('data-mask');if(m==='circle'&&Math.abs(o.width-o.height)>1){var d=Math.min(o.width,o.height),c=o.getCenterPoint();o.set({cropX:o.cropX+(o.width-d)/2,cropY:o.cropY+(o.height-d)/2,width:d,height:d});o.setPositionByOrigin(c,'center','center')}o.hlMask=m;s.mask(o);o.setCoords();s.cv.requestRenderAll();s.dirty();s.renderProps()}})};
P.setProp=function(k,v){var o=this.sel(),cv=this.cv;if(!o)return;var tx=o.type==='textbox';
 if(k==='text'){o.set('text',v);this.autoFit(o);loadFont(o.fontFamily,o.fontWeight,v)}
 else if(k==='fontSize'){var n=+v;if(n>0){o.set({fontSize:n/o.scaleY});o.hlFitW=null}}
 else if(k==='fontWeight'){o.set('fontWeight',+v);loadFont(o.fontFamily,+v,o.text)}
 else if(k==='fill'){if(o.hlIcon)return this.setProp('iconC',v);o.set('fill',v)}
 else if(k==='stroke'){o.set('stroke',v);if(!o.strokeWidth){o.set('strokeWidth',tx?o.fontSize*.05:Math.max(2,Math.min(o.width,o.height)*.03));var r=$('input[data-p=strokeWidth]',this.el.props);if(r)r.value=o.strokeWidth}}
 else if(k==='strokeWidth'||k==='charSpacing'||k==='lineHeight'||k==='opacity'){o.set(k,+v);if(k==='rx')o.set('ry',+v)}
 else if(k==='rx'){o.set({rx:+v,ry:+v})}
 else if(k==='it'){o.set('fontStyle',v?'italic':'normal')}
 else if(k==='shOn'||k==='shC'||k==='shB'||k==='shD'){var p=this.el.props;var on=$('[data-p=shOn]',p).checked;if(k!=='shOn'&&!on){on=true;$('[data-p=shOn]',p).checked=true}
  if(on){var d=+$('[data-p=shD]',p).value;o.set('shadow',new fabric.Shadow({color:$('[data-p=shC]',p).value,blur:+$('[data-p=shB]',p).value,offsetX:d*.6,offsetY:d*.8}))}else o.set('shadow',null)}
 else if(k==='tiC'||k==='tiW'){if(k==='tiC')o.hlTiC=v;else o.hlTiW=+v;var so=this;libReady().then(function(){o.setSrc(svgURL(tiSVG(o.hlTi,o.hlTiC,o.hlTiW,o.hlTiF)),function(){so.cv.requestRenderAll();so.dirty()},{crossOrigin:'anonymous'})});return}
 else if(k==='iconC'||k==='iconW'||k==='iconF'){var objs=o.getObjects?o.getObjects():[o];if(k==='iconF')o.hlIconFill=!!v;var col=k==='iconC'?v:objs[0].stroke;objs.forEach(function(x){if(k==='iconW')x.set('strokeWidth',+v);else x.set({stroke:col,fill:o.hlIconFill?col:'rgba(0,0,0,0)'})});o.dirty=true}
 if(tx&&(k==='charSpacing'||k==='fontWeight'||k==='lineHeight'||k==='strokeWidth')){o.initDimensions();if(o.hlFitW)this.autoFit(o)}
 o.dirty=true;o.setCoords();cv.requestRenderAll();this.dirty();if(k==='text')this.renderLayers()};
P.fontPicker=function(btn){var s=this,o=this.sel();if(!o||o.type!=='textbox')return;var old=$('.hde-fp');if(old){old.remove();return}
 var box=h('div',{class:'hde-fp',role:'listbox'});var g='';FONTS.forEach(function(f){if(f[2]!==g){g=f[2];box.appendChild(h('h5',null,esc(g)))}var b=h('button',{type:'button','data-f':f[0],class:f[0]===o.fontFamily?'on':''},'<em style="font-family:\''+f[0]+'\'">'+esc(f[1])+'</em><small>'+esc(f[0])+'</small>');
  b.onclick=async function(){var w=nearW(f[0],+o.fontWeight||400);await loadFont(f[0],w,o.text);o.set({fontFamily:f[0],fontWeight:w});fabric.charWidthsCache[f[0]]={};o.initDimensions();s.autoFit(o);o.setCoords();s.cv.requestRenderAll();s.dirty();box.remove();s.renderProps()};box.appendChild(b);fontCss(f[0]).then(function(){document.fonts.load('400 19px "'+f[0]+'"',f[1])})});
 document.body.appendChild(box);var r=btn.getBoundingClientRect();var left=Math.max(8,Math.min(r.left+window.scrollX,window.scrollX+document.documentElement.clientWidth-300));box.style.left=left+'px';box.style.top=(r.bottom+window.scrollY+4)+'px';
 setTimeout(function(){document.addEventListener('pointerdown',function cl(e){if(!box.contains(e.target)&&e.target!==btn){box.remove();document.removeEventListener('pointerdown',cl)}})},0)};

/* ----- 자르기 ----- */
P.crop=async function(img){var s=this,el=img._originalElement||img.getElement();var NW=el.naturalWidth||el.width,NH=el.naturalHeight||el.height;
 var md=h('div',{class:'hde-modal hde'});md.innerHTML='<div class="box" role="dialog" aria-label="사진 자르기"><h3>사진 자르기·위치 맞추기</h3><p class="s" style="font-size:12.5px;color:#585E78;margin:0 0 8px">밝은 네모를 끌어 옮기고, 모서리 동그라미로 크기를 바꿔요.</p><div class="hde-chips" data-r4="ar">'+[['free','자유롭게'],['keep','지금 비율'],['1','1:1'],['1.7778','16:9'],['1.3333','4:3'],['0.75','3:4']].map(function(a,i){return '<button type="button" data-ar="'+a[0]+'" class="'+(i===1?'on':'')+'">'+a[1]+'</button>'}).join('')+'</div><div class="hde-crop" data-r4="wrap"><canvas></canvas><div class="r'+(img.hlMask==='circle'?' c':'')+'"><i style="left:-10px;top:-10px;cursor:nwse-resize" data-h="nw"></i><i style="right:-10px;top:-10px;cursor:nesw-resize" data-h="ne"></i><i style="left:-10px;bottom:-10px;cursor:nesw-resize" data-h="sw"></i><i style="right:-10px;bottom:-10px;cursor:nwse-resize" data-h="se"></i></div></div><div class="hde-row" style="justify-content:flex-end;margin-top:12px"><button type="button" class="hde-b" data-x="reset">원래대로</button><button type="button" class="hde-b" data-x="no">닫기</button><button type="button" class="hde-b pri" data-x="ok">'+ic('check')+'적용</button></div></div>';
 document.body.appendChild(md);var wrap=$('[data-r4=wrap]',md),cvs=$('canvas',wrap),R=$('.r',wrap);var maxW=Math.min(600,window.innerWidth-48),maxH=Math.min(440,window.innerHeight*.55);var k=Math.min(maxW/NW,maxH/NH);var DW=Math.round(NW*k),DH=Math.round(NH*k);
 cvs.width=DW;cvs.height=DH;wrap.style.width=DW+'px';wrap.style.height=DH+'px';cvs.getContext('2d').drawImage(el,0,0,DW,DH);
 var r={x:img.cropX,y:img.cropY,w:img.width,h:img.height},ar=img.width/img.height,lockAr=ar;
 function draw(){R.style.left=r.x*k+'px';R.style.top=r.y*k+'px';R.style.width=r.w*k+'px';R.style.height=r.h*k+'px'}draw();
 function clamp(){r.w=Math.max(20,Math.min(r.w,NW));r.h=Math.max(20,Math.min(r.h,NH));r.x=Math.max(0,Math.min(r.x,NW-r.w));r.y=Math.max(0,Math.min(r.y,NH-r.h))}
 $$('[data-ar]',md).forEach(function(b){b.onclick=function(){$$('[data-ar]',md).forEach(function(x){x.classList.toggle('on',x===b)});var v=b.getAttribute('data-ar');lockAr=v==='free'?null:v==='keep'?ar:+v;if(lockAr){var cx=r.x+r.w/2,cy=r.y+r.h/2;if(r.w/r.h>lockAr)r.w=r.h*lockAr;else r.h=r.w/lockAr;if(r.w>NW){r.w=NW;r.h=r.w/lockAr}if(r.h>NH){r.h=NH;r.w=r.h*lockAr}r.x=cx-r.w/2;r.y=cy-r.h/2;clamp();draw()}}});
 if(img.hlMask==='circle'){lockAr=1;$$('[data-ar]',md).forEach(function(x){x.classList.toggle('on',x.getAttribute('data-ar')==='1')})}
 var drag=null;R.addEventListener('pointerdown',function(e){e.preventDefault();R.setPointerCapture(e.pointerId);drag={h:e.target.getAttribute('data-h'),sx:e.clientX,sy:e.clientY,r:Object.assign({},r)}});
 R.addEventListener('pointermove',function(e){if(!drag)return;var dx=(e.clientX-drag.sx)/k,dy=(e.clientY-drag.sy)/k,o=drag.r;
  if(!drag.h){r.x=o.x+dx;r.y=o.y+dy;clamp()}else{var hh=drag.h,x1=o.x,y1=o.y,x2=o.x+o.w,y2=o.y+o.h;if(hh.indexOf('w')>=0)x1=Math.min(x2-20,Math.max(0,o.x+dx));if(hh.indexOf('e')>=0)x2=Math.max(x1+20,Math.min(NW,x2+dx));if(hh.indexOf('n')>=0)y1=Math.min(y2-20,Math.max(0,o.y+dy));if(hh.indexOf('s')>=0)y2=Math.max(y1+20,Math.min(NH,y2+dy));
   var w=x2-x1,hgt=y2-y1;if(lockAr){if(w/hgt>lockAr)w=hgt*lockAr;else hgt=w/lockAr;if(hh.indexOf('w')>=0)x1=x2-w;if(hh.indexOf('n')>=0)y1=y2-hgt}r={x:x1,y:y1,w:w,h:hgt};clamp()}draw()});
 R.addEventListener('pointerup',function(){drag=null});
 md.addEventListener('click',function(e){var x=e.target.closest('[data-x]');if(!x)return;var a=x.getAttribute('data-x');if(a==='no'){md.remove();return}if(a==='reset'){r={x:0,y:0,w:NW,h:NH};lockAr=null;draw();return}
  var dw=img.getScaledWidth(),c=img.getCenterPoint();img.set({cropX:r.x,cropY:r.y,width:r.w,height:r.h,scaleX:dw/r.w,scaleY:dw/r.w});img.setPositionByOrigin(c,'center','center');s.mask(img);img.setCoords();s.cv.requestRenderAll();s.dirty();md.remove()})};
/* ----- 배경 지우기: 사이트 공용 엔진(hldesign.js의 U²-Net, 내 기기 처리)을 필요할 때만 불러 씀 ----- */
P.removeBg=async function(img){var s=this;var m=h('div',{class:'hde-msg'},'배경 분리 프로그램을 준비하는 중이에요… (처음 한 번 약 16MB)');this.el.props.appendChild(m);
 try{if(!(window.HLDesign&&HLDesign.removeBg))await loadScript(window.HL&&HL.url?HL.url('/assets/js/hldesign.js'):'/assets/js/hldesign.js');if(!(window.HLDesign&&HLDesign.removeBg))throw new Error('no');
  var el=img._originalElement||img.getElement();var out=await HLDesign.removeBg(el,function(t){if(t)m.textContent=t});var u=out.toDataURL('image/png');var w=img.width,hh=img.height,cx=img.cropX,cy=img.cropY;
  await new Promise(function(res){img.setSrc(u,function(){img.set({width:w,height:hh,cropX:cx,cropY:cy});s.mask(img);res()})});s.cv.requestRenderAll();s.dirty();m.textContent='배경을 지웠어요. 마음에 들지 않으면 ‘되돌리기’를 눌러요.';setTimeout(function(){m.remove()},5000)}
 catch(e){m.className='hde-msg warn';m.textContent='배경 지우기를 쓸 수 없어요. 인터넷 연결을 확인하거나 ‘배경 제거’ 도구를 써 주세요.';setTimeout(function(){m.remove()},8000)}};

/* ----- 탭 ----- */
P.tab=function(t){this.curTab=t;if(this.el.pane)this.el.pane.onclick=null;$$('[data-tab]',this.el.tabs).forEach(function(b){var on=b.getAttribute('data-tab')===t;b.classList.toggle('on',on);b.setAttribute('aria-selected',on)});
 var m={tpl:'paneTpl',text:'paneText',deco:'paneDeco',el:'paneEl',photo:'panePhoto',bg:'paneBg',lay:'renderLayers',exp:'paneExp',mine:'paneMine'};if(this.cv||t!=='tpl')this[m[t]]()};
P.paneText=function(){var s=this;var P2=[
 {l:'큰 제목',st:'font-family:\'Black Han Sans\';font-size:20px',e:{text:'큰 제목',f:'Black Han Sans',k:.22,c:'#262B40'}},
 {l:'부제목',st:'font-family:\'Noto Sans KR\';font-weight:700;font-size:16px',e:{text:'부제목을 적어요',f:'Noto Sans KR',wt:700,k:.1,c:'#262B40'}},
 {l:'본문',st:'font-family:\'Noto Sans KR\';font-size:14px',e:{text:'본문 글자를 적어요',f:'Noto Sans KR',wt:400,k:.065,c:'#3A3F55'}},
 {l:'외곽선 제목',st:'font-family:\'Do Hyeon\';font-size:19px;color:#fff;-webkit-text-stroke:1px #262B40;paint-order:stroke',e:{text:'외곽선 제목',f:'Do Hyeon',k:.2,c:'#FFFFFF',st:{c:'#262B40',w:0}}},
 {l:'그림자 제목',st:'font-family:\'Jua\';font-size:19px;color:#5B5FC7;text-shadow:2px 2px 0 #C9CCF0',e:{text:'그림자 제목',f:'Jua',k:.2,c:'#5B5FC7',sh:{c:'rgba(40,44,120,.35)',b:0,x:0,y:0}}},
 {l:'명조 제목',st:'font-family:\'Nanum Myeongjo\';font-weight:800;font-size:18px',e:{text:'명조 제목',f:'Nanum Myeongjo',wt:800,k:.18,c:'#262B40'}},
 {l:'손글씨',st:'font-family:\'Nanum Pen Script\';font-size:22px',e:{text:'손글씨로 한 줄',f:'Nanum Pen Script',k:.16,c:'#262B40'}},
 {l:'붓글씨',st:'font-family:\'Nanum Brush Script\';font-size:22px',e:{text:'붓글씨 제목',f:'Nanum Brush Script',k:.2,c:'#262B40'}}];
 ['Black Han Sans','Noto Sans KR','Do Hyeon','Jua','Nanum Myeongjo','Nanum Pen Script','Nanum Brush Script'].forEach(function(f){fontCss(f)});
 this.el.pane.innerHTML='<h4>글자 넣기</h4><p class="s">누르면 화면 가운데에 들어가요. 넣은 뒤 두 번 눌러 바로 고쳐요.</p><div class="hde-tp">'+P2.map(function(p,i){return '<button type="button" data-tx="'+i+'"><span style="'+p.st+'">'+esc(p.l)+'</span></button>'}).join('')+'</div><p class="s" style="margin-top:12px">글꼴은 모두 상업적으로 쓸 수 있는 무료 글꼴(SIL OFL)이에요. 글자를 고른 뒤 아래 ‘선택한 요소’ 칸에서 글꼴·색·외곽선·그림자를 바꿔요.</p>';
 $$('[data-tx]',this.el.pane).forEach(function(b){b.onclick=function(){var e=JSON.parse(JSON.stringify(P2[+b.getAttribute('data-tx')].e));var u=Math.min(s.F().zone.w,s.F().zone.h*2.4);if(e.st)e.st.w=e.k*u*.06;if(e.sh){e.sh.x=e.k*u*.05;e.sh.y=e.k*u*.06}s.addText(e)}})};
var ICONS=[['heart','하트 사랑'],['star','별'],['sparkles','반짝 빛'],['gift','선물'],['cake','케이크 생일'],['party-popper','축하 파티'],['crown','왕관'],['trophy','트로피 우승'],['medal','메달'],['award','상 수상'],['graduation-cap','졸업 학사모'],['school','학교'],['book-open','책 독서'],['pencil','연필 공부'],['music','음악'],['camera','카메라 사진'],['coffee','커피 카페'],['utensils','식당 요리'],['store','가게 상점'],['shopping-bag','쇼핑'],['shopping-cart','장바구니'],['tag','가격표'],['percent','할인 퍼센트'],['badge-percent','할인 배지'],['megaphone','확성기 안내'],['bell','알림'],['phone','전화'],['map-pin','위치 장소'],['calendar','날짜 달력'],['clock','시간'],['mail','메일'],['users','사람들 모임'],['user-plus','모집'],['briefcase','회사 채용'],['clipboard-list','목록'],['heart-handshake','봉사 감사'],['thumbs-up','좋아요'],['smile','웃음'],['sun','해'],['moon','달'],['cloud','구름'],['leaf','잎 자연'],['flower','꽃'],['tree-pine','나무'],['snowflake','눈 겨울'],['flame','불꽃'],['zap','번개'],['rocket','로켓'],['target','목표'],['lightbulb','아이디어'],['plane','여행 비행기'],['car','자동차'],['bike','자전거'],['tent','캠핑'],['fish','낚시 물고기'],['paw-print','반려동물'],['baby','아기 육아'],['dumbbell','운동'],['gamepad-2','게임'],['cpu','기술 리뷰'],['palette','그림 미술'],['scissors','미용 가위'],['trending-up','성장 재테크'],['flag','깃발'],['youtube','유튜브'],['instagram','인스타그램'],['facebook','페이스북'],['twitter','X 트위터']];
P.paneDeco=function(){var s=this;this.el.pane.innerHTML='<p class="s">불러오는 중…</p>';libReady().then(function(L){if(s.curTab!=='deco')return;var lib=L.lib||{},F=s.F(),flat=F.print;
 var E3=lib.e||[],PE=lib.pe||[],TI=lib.i||[];
 s.el.pane.innerHTML='<input type="search" data-dq placeholder="찾기: 하트, 커피, 선물, 별…" aria-label="꾸미기 그림 찾기"><h4 style="margin-top:12px">'+(flat?'그림 (인쇄해도 선명한 평면 그림)':'3D 그림')+' <small data-dn></small></h4><div class="hde-deco" data-dg="e"></div><button type="button" class="hde-b" data-dmore style="width:100%;margin-top:6px">그림 더 보기</button>'+
  '<h4>사람 그림</h4><div class="hde-deco" data-dg="pe"></div><h4>아이콘 (선 그림)</h4><div class="hde-grid" data-dg="i"></div>'+
  '<p class="s">3D 그림: Fluent Emoji (Microsoft, MIT) · 사람 그림: Open Peeps (CC0) · 아이콘: Tabler Icons (MIT) — 모두 상업적으로 쓸 수 있어요.'+(flat?' 인쇄 크기에서는 크게 뽑아도 흐려지지 않도록 평면 그림으로 넣어요.':'')+'</p>';
 var p=s.el.pane,n=60,q='';
 function fe(){var lst=E3.filter(function(x){return !q||(x[1]||'').indexOf(q)>=0||x[0].indexOf(q)>=0});var g=$('[data-dg=e]',p);g.innerHTML=lst.slice(0,n).map(function(x){return '<button type="button" data-de="'+x[0]+'" title="'+esc(x[1]||'')+'" aria-label="'+esc((x[1]||'그림').split(' ')[0])+' 넣기"><img src="'+emURL(x[0],flat)+'" alt="" loading="lazy"></button>'}).join('')||'<p class="s">찾는 그림이 없어요.</p>';$('[data-dmore]',p).hidden=lst.length<=n;$('[data-dn]',p).textContent=lst.length+'개'}
 function fi(){var lst=TI.filter(function(x){return !q||(x[1]||'').indexOf(q)>=0||x[0].indexOf(q)>=0});$('[data-dg=i]',p).innerHTML=lst.slice(0,120).map(function(x){return '<button type="button" data-di="'+x[0]+'" title="'+esc(x[1]||x[0])+'" aria-label="'+esc((x[1]||x[0]).split(' ')[0])+' 아이콘 넣기"><img src="'+svgURL(tiSVG(x[0],'#3C4091',1.8))+'" alt=""></button>'}).join('')||'<p class="s">찾는 아이콘이 없어요.</p>'}
 $('[data-dg=pe]',p).innerHTML=PE.map(function(x){return '<button type="button" data-dp="'+x+'" aria-label="사람 그림 넣기"><img src="'+peURL(x)+'" alt="" loading="lazy"></button>'}).join('');
 fe();fi();$('[data-dmore]',p).onclick=function(){n+=60;fe()};$('[data-dq]',p).oninput=debounce(function(){q=this.value.trim();n=60;fe();fi()},250);
 p.onclick=async function(ev){var b=ev.target.closest('[data-de],[data-dp],[data-di]');if(!b)return;var c=s.center(),u=c.u*.42;
  try{var o;if(b.hasAttribute('data-di')){o=await makeTi({ti:b.getAttribute('data-di'),x:0,y:0,s:u*.8,c:'#3D41A0',sw:1.8})}else{var e={t:'img',x:0,y:0,w:u,sh:true};if(b.hasAttribute('data-de'))e.em=b.getAttribute('data-de');else{e.pe=b.getAttribute('data-dp');e.w=u*1.4}o=await makeImg(e,s.F())}s.addObj(o)}catch(err){s.toast('그림을 불러오지 못했어요. 인터넷 연결을 확인해 주세요.',true)}}})};
P.paneEl=function(){var s=this;var sh=SHAPE_LIST.map(function(k){var svg;if(k[0]==='rect')svg='<rect x="3" y="5" width="18" height="14"/>';else if(k[0]==='round')svg='<rect x="3" y="5" width="18" height="14" rx="4"/>';else if(k[0]==='circle')svg='<circle cx="12" cy="12" r="9"/>';else if(k[0]==='line')svg='<path d="M3 12h18"/>';else if(SHAPES[k[0]])svg='<path transform="translate(3 3) scale(.18)" d="'+SHAPES[k[0]]+'"/>';else svg='<polygon points="'+polyPts(k[0],18,k[0]==='ribbon'||k[0]==='tag'||k[0]==='arrow'?10:18).map(function(p){return (p[0]+3)+','+(p[1]+(k[0]==='ribbon'||k[0]==='tag'||k[0]==='arrow'?7:3))}).join(' ')+'"/>';
  return '<button type="button" data-sh="'+k[0]+'" title="'+k[1]+'" aria-label="'+k[1]+' 넣기"><svg viewBox="0 0 24 24" width="24" height="24" fill="#C9CCF0" stroke="#4B4FB0" stroke-width="1.4">'+svg+'</svg></button>'}).join('');
 this.el.pane.innerHTML='<h4>도형</h4><div class="hde-grid">'+sh+'</div><h4>아이콘</h4><input type="text" data-r5="q" placeholder="찾기: 하트, 축하, 할인, 전화…" aria-label="아이콘 찾기"><div class="hde-grid" data-r5="ig" style="margin-top:8px"></div><p class="s">아이콘: Lucide (ISC 라이선스, 상업적 사용 가능)</p>';
 $$('[data-sh]',this.el.pane).forEach(function(b){b.onclick=function(){s.addShape(b.getAttribute('data-sh'))}});
 var ig=$('[data-r5=ig]',this.el.pane),q=$('[data-r5=q]',this.el.pane);function list(){var v=q.value.trim();ig.innerHTML=ICONS.filter(function(i){return !v||i[1].indexOf(v)>=0||i[0].indexOf(v)>=0}).map(function(i){return '<button type="button" data-ic="'+i[0]+'" title="'+i[1]+'" aria-label="'+i[1]+' 아이콘 넣기"><img src="'+CDN.icon+i[0]+'.svg" alt="" loading="lazy"></button>'}).join('')||'<p class="s">찾는 아이콘이 없어요.</p>';$$('[data-ic]',ig).forEach(function(b){b.onclick=function(){s.addIcon(b.getAttribute('data-ic'))}})}q.oninput=list;list()};
P.panePhoto=function(){var s=this;var r=(this.recents||[]).map(function(u,i){return '<button type="button" data-rc="'+i+'" style="background:url('+u+') center/cover;aspect-ratio:1;border-radius:8px;border:1px solid #E2E4F3;cursor:pointer" aria-label="최근 사진 넣기"></button>'}).join('');
 this.el.pane.innerHTML='<h4>사진 넣기</h4><button type="button" class="hde-b pri" data-a="addPhoto">'+ic('upload')+'내 사진 올리기</button><p class="s">사진은 내 기기 안에서만 처리돼요. 넣은 뒤 ‘자르기·위치’로 원하는 부분만 남기고, ‘모양’에서 원·둥근 네모로 바꿀 수 있어요. 템플릿의 사람 모양 자리는 두 번 누르거나 ‘이 자리에 사진 넣기’를 누르면 그 모양대로 들어가요.</p>'+(r?'<h4>방금 넣은 사진</h4><div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px">'+r+'</div>':'');
 $$('[data-rc]',this.el.pane).forEach(function(b){b.onclick=async function(){var u=s.recents[+b.getAttribute('data-rc')];var o=s.sel();if(o&&o.hlPh){await s.putPhoto(o,u)}else{var img=await s.imgFrom(u);var F=s.F(),m=Math.min(F.zone.w*.6/img.width,F.zone.h*.8/img.height);img.set({scaleX:m,scaleY:m,hlMask:'none'});s.addObj(img)}}})};
var BGS=['#FFFFFF','#F4F4FB','#EEF0FF','#E9F2FF','#FFF7E6','#FDEEF2','#EAF7EF','#1F2A44','#111827','#262B6B','#3D41A0','#5B5FC7','#2B6CB0','#0F766E','#B91C1C','#D61F69','#F5C542','#F59E0B','#16A34A','#7C3AED'];
var GRADS=[['#5B5FC7','#9F7AEA',135],['#2B6CB0','#5B5FC7',90],['#1F2A44','#5B5FC7',135],['#F472B6','#8B5CF6',135],['#22D3EE','#6366F1',135],['#FDE68A','#F59E0B',90],['#FCA5A5','#EF4444',135],['#A7F3D0','#0EA5A4',135],['#111827','#374151',90],['#FBCFE8','#E9D5FF',135],['#BAE6FD','#E0E7FF',90],['#FEF3C7','#FDE2E4',135]];
var PATS=['polkaDots','fourPointStars','plus','graphPaper','diagonalLines','zigZag','hexagons','overlappingCircles','topography','wiggle','bubbles','circuitBoard','jigsaw','floorTile','squaresInSquares','slantedStars','tinyCheckers','endlessClouds','happyIntersection','morphingDiamonds','leaf','rain','signal','moroccan'];
function lumOf(c){var h=hex(c).slice(1);var r=parseInt(h.slice(0,2),16),g=parseInt(h.slice(2,4),16),b=parseInt(h.slice(4,6),16);return (0.299*r+0.587*g+0.114*b)/255}
P.paneBg=function(){if(!LIB.pat){var me=this;libReady().then(function(){if(me.curTab==='bg')me.paneBg()});return}var s=this,cur=richOf(this.bgDesc()),keep=this._bgKeep!==false;var g=cur.lg?[cur.lg.s[0][1],cur.lg.s[cur.lg.s.length-1][1]]:['#5B5FC7','#9F7AEA'];var dim=this.bgObj('bgdim');
 function mix(n){var d=Object.assign({},n);if(keep){if(cur.pt&&!('pt' in n))d.pt=cur.pt;if(cur.gl&&!('gl' in n))d.gl=cur.gl}return d}
 var pt=cur.pt||null;
 this.el.pane.innerHTML='<h4>단색</h4><div class="hde-sw" style="gap:6px">'+BGS.map(function(c){return '<button type="button" data-bgc="'+c+'" style="background:'+c+';width:28px;height:28px" aria-label="배경 '+c+'"></button>'}).join('')+'</div><div class="hde-row" style="margin-top:8px"><label>직접 고르기<input type="color" data-bgi value="'+hex(cur.c||'#ffffff')+'"></label><label><input type="checkbox" data-keep'+(keep?' checked':'')+'> 무늬·빛 번짐 그대로 두기</label></div>'+
 '<h4>그라데이션</h4><div class="hde-sw" style="gap:6px">'+GRADS.map(function(x,i){return '<button type="button" data-bgg="'+i+'" style="background:linear-gradient('+(x[2]+90)+'deg,'+x[0]+','+x[1]+');width:40px;height:28px" aria-label="그라데이션 '+(i+1)+'"></button>'}).join('')+'</div>'+
 '<div class="hde-row" style="margin-top:8px"><label>색 1<input type="color" data-g1 value="'+hex(g[0])+'"></label><label>색 2<input type="color" data-g2 value="'+hex(g[1])+'"></label><label>방향<select class="hde-sel" data-gd><option value="180">위→아래</option><option value="90">왼쪽→오른쪽</option><option value="135">대각선</option><option value="45">반대 대각선</option><option value="r">가운데에서 퍼지게</option></select></label></div>'+
 '<h4>배경 무늬 <small style="font-weight:400;color:#585E78">(아주 옅게 전체에 고르게)</small></h4><div class="hde-pat"><button type="button" data-pt="" class="'+(pt?'':'on')+'" style="background:#fff;font-size:11px;color:#585E78">없음</button>'+PATS.filter(function(n){return LIB.pat&&LIB.pat[n]}).map(function(n){var sv=LIB.pat[n].replace(/\{C\}/g,'#3D41A0').replace(/\{O\}/g,'0.5');return '<button type="button" data-pt="'+n+'" class="'+(pt&&pt.n===n?'on':'')+'" style="background-image:url(&quot;'+svgURL(sv)+'&quot;)" aria-label="무늬 '+n+'"></button>'}).join('')+'</div>'+
 (pt?'<div class="hde-row" style="margin-top:8px"><label>진하기<input type="range" data-pto min="0.02" max="0.14" step="0.01" value="'+(pt.o||.06)+'"></label><label>크기<input type="range" data-ptz min="0.02" max="0.16" step="0.005" value="'+(pt.z||.05)+'"></label><label>무늬 색<input type="color" data-ptc value="'+hex(pt.c||'#000000')+'"></label></div>':'')+
 '<div class="hde-row" style="margin-top:6px"><label><input type="checkbox" data-glow'+(cur.gl&&cur.gl.length?' checked':'')+'> 빛 번짐(은은한 빛)</label></div>'+
 '<h4>배경 사진</h4><div class="hde-row"><button type="button" class="hde-b" data-a="bgPhoto">'+ic('upload')+'배경 사진 올리기</button>'+(dim?'<button type="button" class="hde-b" data-a="bgPhotoDel">'+ic('x')+'배경 사진 빼기</button>':'')+'</div>'+(dim?'<div class="hde-row"><label>사진 어둡게<input type="range" data-dim min="0" max="0.8" step="0.05" value="'+dim.opacity+'"></label></div>':'')+'<p class="s">배경 사진은 화면 전체를 채우도록 자동으로 맞춰져요.</p>';
 var p=this.el.pane;function set(d,re){s.setBg(d);if(re)s.paneBg()}
 $('[data-keep]',p).onchange=function(){s._bgKeep=this.checked;keep=this.checked};
 $$('[data-bgc]',p).forEach(function(b){b.onclick=function(){var c=b.getAttribute('data-bgc');var d=mix({c:c});if(d.pt)d.pt=Object.assign({},d.pt,{c:lumOf(c)<.5?'#FFFFFF':'#1F2440'});set(d,true)}});
 $('[data-bgi]',p).oninput=debounce(function(){set(mix({c:this.value}))},120);
 $$('[data-bgg]',p).forEach(function(b){b.onclick=function(){var x=GRADS[+b.getAttribute('data-bgg')];set(mix({c:x[0],lg:{a:x[2],s:[[0,x[0]],[1,x[1]]]}}),true)}});
 function cg(){var d=$('[data-gd]',p).value,c1=$('[data-g1]',p).value,c2=$('[data-g2]',p).value;if(d==='r')set(mix({c:c2,gl:[[.5,.45,.75,c1+'ff']]}));else set(mix({c:c1,lg:{a:+d,s:[[0,c1],[1,c2]]}}))}
 $('[data-g1]',p).oninput=debounce(cg,120);$('[data-g2]',p).oninput=debounce(cg,120);$('[data-gd]',p).onchange=cg;
 $$('[data-pt]',p).forEach(function(b){b.onclick=function(){var n=b.getAttribute('data-pt'),d=Object.assign({},cur);if(!n)delete d.pt;else{var base=cur.lg?cur.lg.s[0][1]:cur.c;d.pt=Object.assign({o:.06,z:.05,c:lumOf(base||'#fff')<.5?'#FFFFFF':'#1F2440'},cur.pt||{},{n:n})}set(d,true)}});
 ['pto','ptz','ptc'].forEach(function(k){var i=$('[data-'+k+']',p);if(!i)return;i.oninput=debounce(function(){var d=Object.assign({},cur);d.pt=Object.assign({},cur.pt);if(k==='pto')d.pt.o=+i.value;if(k==='ptz')d.pt.z=+i.value;if(k==='ptc')d.pt.c=i.value;cur=d;set(d)},150)});
 $('[data-glow]',p).onchange=function(){var d=Object.assign({},cur);if(this.checked){var a=lumOf(cur.c||'#fff')<.5;d.gl=[[.12,.15,.55,a?'#8B8FF066':'#FFFFFFb3'],[.88,.85,.55,a?'#C084FC55':'#C7D2FE99']]}else delete d.gl;set(d,true)};
 var dr=$('[data-dim]',p);if(dr)dr.oninput=function(){var d=s.bgObj('bgdim');if(d){d.set('opacity',+dr.value);s.cv.requestRenderAll();s.dirty()}}};
P.renderLayers=function(){if(this.curTab!=='lay'||!this.cv)return;var s=this,cv=this.cv,objs=cv.getObjects();var html='<h4>레이어</h4><p class="s">위에 있을수록 앞에 보여요. 눌러서 고르고, 눈·자물쇠로 숨기거나 잠가요.</p><ul class="hde-lay">';
 for(var i=objs.length-1;i>=0;i--){var o=objs[i];if(o.hlRole)continue;var n=o.type==='textbox'?'글자 · '+o.text.replace(/\n/g,' ').slice(0,18):o.hlTi?'아이콘 · '+o.hlTi:o.hlAsset?(o.hlAsset.indexOf('pe:')===0?'사람 그림':'3D 그림'):o.type==='image'?'사진':String(o.hlShape||'').indexOf('line:')===0?'선 장식':o.hlPh?'사진 자리':o.hlIcon?'아이콘 · '+o.hlIcon:o.hlShape==='pattern'?'무늬 (잠김)':'도형 · '+((SHAPE_LIST.filter(function(k){return k[0]===o.hlShape})[0]||[0,'모양'])[1]);
  html+='<li data-li="'+i+'"><span>'+esc(n)+'</span><button type="button" data-lv="'+i+'" title="'+(o.visible?'숨기기':'보이기')+'" aria-label="'+(o.visible?'숨기기':'보이기')+'">'+ic(o.visible?'eye':'eye-off',15)+'</button><button type="button" data-ll="'+i+'" title="'+(o.hlLocked?'잠금 풀기':'잠그기')+'" aria-label="'+(o.hlLocked?'잠금 풀기':'잠그기')+'">'+ic(o.hlLocked?'lock':'lock-open',15)+'</button><button type="button" data-lu="'+i+'" aria-label="앞으로">'+ic('chevron-up',15)+'</button><button type="button" data-ld="'+i+'" aria-label="뒤로">'+ic('chevron-down',15)+'</button></li>'}
 html+='<li style="cursor:default;background:#F7F7FC"><span>배경'+(this.bgObj('bgimg')?' (사진)':'')+'</span></li></ul>';this.el.pane.innerHTML=html;var p=this.el.pane;
 $$('[data-li]',p).forEach(function(li){li.onclick=function(e){if(e.target.closest('button'))return;var o=objs[+li.getAttribute('data-li')];if(!o.selectable){o.set({selectable:true,evented:true})}cv.setActiveObject(o);cv.requestRenderAll()}});
 $$('[data-lv]',p).forEach(function(b){b.onclick=function(){var o=objs[+b.getAttribute('data-lv')];o.visible=!o.visible;if(!o.visible)cv.discardActiveObject();cv.requestRenderAll();s.dirty();s.renderLayers()}});
 $$('[data-ll]',p).forEach(function(b){b.onclick=function(){var o=objs[+b.getAttribute('data-ll')];if(!o.selectable)o.set({selectable:true,evented:true});s.lock(o,!o.hlLocked)}});
 $$('[data-lu]',p).forEach(function(b){b.onclick=function(){cv.bringForward(objs[+b.getAttribute('data-lu')]);cv.requestRenderAll();s.dirty();s.renderLayers()}});
 $$('[data-ld]',p).forEach(function(b){b.onclick=function(){var o=objs[+b.getAttribute('data-ld')];cv.sendBackwards(o);if(cv.getObjects().indexOf(o)<s.bgCount())cv.moveTo(o,s.bgCount());cv.requestRenderAll();s.dirty();s.renderLayers()}});this.markLayer()};
P.markLayer=function(){if(this.curTab!=='lay')return;var cv=this.cv,act=cv.getActiveObjects(),objs=cv.getObjects();$$('[data-li]',this.el.pane).forEach(function(li){li.classList.toggle('on',act.indexOf(objs[+li.getAttribute('data-li')])>=0)})};
P.paneMine=function(){this.el.pane.innerHTML='<h4>자동 저장</h4><p class="s">'+(this.saveOk===false?'<span style="color:#8A2E3B">사진이 커서 이 기기에 자동 저장을 못 했어요. 아래 ‘파일로 저장’을 써 주세요.</span>':'고칠 때마다 이 기기(브라우저)에 자동으로 저장돼요. 다음에 이 페이지를 열면 이어서 만들 수 있어요.')+'</p>'+
 '<h4>디자인 파일</h4><div class="hde-row"><button type="button" class="hde-b" data-a="saveJson">'+ic('save')+'파일로 저장 (.json)</button><button type="button" class="hde-b" data-a="loadJson">'+ic('folder-open')+'파일 불러오기</button></div><p class="s">파일로 저장해 두면 다른 기기에서도 이어서 고칠 수 있어요. 사진도 파일 안에 함께 들어가요.</p>'+
 '<h4>새로 시작</h4><div class="hde-row"><button type="button" class="hde-b" data-a="blank">'+ic('plus')+'빈 화면에서 시작</button></div>'};

/* ----- 미리보기(원형 등) ----- */
P.updatePreview=debounce(function(){var f=this.fmt,box=this.el.prev;if(!f.previews||!f.previews.length){box.innerHTML='';return}if(!this.cv)return;
 var big=Math.max(f.W,f.H),mul=Math.min(1,900/big)/this.scale;var url;try{url=this.cv.toDataURL({format:'jpeg',quality:.85,multiplier:mul})}catch(e){return}
 box.innerHTML='<div class="hde-prev"><h4>'+esc(f.prevTitle||'실제로 보이는 모양')+'</h4>'+f.previews.map(function(p){var cr=p.crop||[0,0,f.W,f.H];var dw=p.w,dh=p.w*cr[3]/cr[2];var sx=dw/cr[2];
  var st='width:'+dw+'px;height:'+dh+'px;background-image:url('+url+');background-size:'+(f.W*sx)+'px '+(f.H*sx)+'px;background-position:'+(-cr[0]*sx)+'px '+(-cr[1]*sx)+'px;border-radius:'+(p.shape==='circle'?'50%':p.shape==='squircle'?'32%':'4px');
  return '<figure><div style="'+st+'"></div>'+esc(p.label)+'</figure>'}).join('')+'</div>'},350);

/* ----- 내보내기 ----- */
P.paneExp=function(){var c=this.cfg,f=this.fmt,html;
 if(this.isPrint()){var o=this.expOpt||(this.expOpt={dpi:100,bleed:c.defaultBleed||0,marks:false,vec:true});
  html='<h4>인쇄소에 보낼 파일</h4><div class="hde-row"><label>해상도<select class="hde-sel" data-eo="dpi">'+[72,100,150].map(function(d){return '<option value="'+d+'"'+(o.dpi===d?' selected':'')+'>'+d+'dpi'+(d===100?' (추천)':'')+'</option>'}).join('')+'</select></label><label>여유분<select class="hde-sel" data-eo="bleed">'+[0,5,10,20,30,50].map(function(d){return '<option value="'+d+'"'+(o.bleed===d?' selected':'')+'>'+(d?'사방 '+d+'mm':'없음')+'</option>'}).join('')+'</select></label></div>'+
  '<div class="hde-row"><label><input type="checkbox" data-eo="marks"'+(o.marks?' checked':'')+'> 재단선(크롭 마크) 넣기 — PDF만</label></div>'+
  '<div class="hde-row"><label><input type="checkbox" data-eo="vec"'+(o.vec!==false?' checked':'')+'> 벡터 PDF — 글자·도형을 선으로 넣어 크게 뽑아도 선명해요 (추천)</label></div>'+
  '<div class="big"><button type="button" class="hde-b pri" data-a="exp-pdf">'+ic('download')+'인쇄용 PDF</button><button type="button" class="hde-b" data-a="exp-jpg">JPG</button><button type="button" class="hde-b" data-a="exp-png">PNG</button></div><div class="hde-kv" data-r6="kv"></div>'}
 else{html='<h4>그림 파일로 저장</h4><p class="s">'+esc(f.label)+' — 정확히 '+f.W+'×'+f.H+'픽셀로 저장돼요.</p><div class="big"><button type="button" class="hde-b pri" data-a="exp-png">'+ic('download')+'PNG 저장</button><button type="button" class="hde-b" data-a="exp-jpg">JPG 저장</button>'+(f.mask?'<button type="button" class="hde-b" data-a="exp-circle">'+(f.mask==='circle'?'원형':'모서리 둥근')+' PNG (투명 배경)</button>':'')+'</div><div class="hde-kv" data-r6="kv">'+(f.note?esc(f.note)+'<br>':'')+'안내선·점선은 저장한 그림에 들어가지 않아요.</div>'}
 this.el.pane.innerHTML=html;var s=this;$$('[data-eo]',this.el.pane).forEach(function(i){i.onchange=function(){var k=i.getAttribute('data-eo');s.expOpt[k]=i.type==='checkbox'?i.checked:+i.value;s.expInfo()}});if(this.isPrint())this.expInfo()};
P.printPlan=function(){var f=this.fmt,o=this.expOpt,b=o.bleed,W=f.W+2*b,H=f.H+2*b;var ppm=o.dpi/25.4;var px=W*ppm,py=H*ppm;var lim=1;if(px>16000)lim=Math.min(lim,16000/px);if(py>16000)lim=Math.min(lim,16000/py);if(px*py*lim*lim>120e6)lim=Math.min(lim,Math.sqrt(120e6/(px*py)));ppm*=lim;
 var slug=o.marks?10:0,pw=W+2*slug,ph=H+2*slug,scale=1;if(Math.max(pw,ph)>5080)scale=.1;return {W:W,H:H,b:b,ppm:ppm,dpi:Math.round(ppm*25.4),px:Math.round(W*ppm),py:Math.round(H*ppm),slug:slug,pw:pw,ph:ph,scale:scale}};
P.expInfo=function(){var k=$('[data-r6=kv]',this.el.pane);if(!k)return;var p=this.printPlan(),f=this.fmt;k.innerHTML='완성 크기 <b>'+f.W+'×'+f.H+'mm</b>'+(p.b?' · 여유분 포함 '+p.W+'×'+p.H+'mm':'')+'<br>그림 '+p.px.toLocaleString()+'×'+p.py.toLocaleString()+'픽셀 ('+p.dpi+'dpi'+(p.dpi<this.expOpt.dpi?', 브라우저 한도 때문에 낮춰짐':'')+')<br>PDF '+(p.scale<1?'<b>10분의 1 축소</b> ('+Math.round(p.pw/10)+'×'+Math.round(p.ph/10)+'mm, PDF 한 쪽 최대 5,080mm라서)':'실제 크기 1:1 ('+p.pw+'×'+p.ph+'mm)')+'<br>안내선·점선은 파일에 들어가지 않아요.'};
P.render=async function(ppu,pad){var json=this.cv.toJSON(PROPS);var F=this.fmt,W=Math.round((F.W+2*pad)*ppu),H=Math.round((F.H+2*pad)*ppu);
 var sc=new fabric.StaticCanvas(null,{width:W,height:H,enableRetinaScaling:false,renderOnAddRemove:false});await new Promise(function(r){sc.loadFromJSON(json,r)});
 sc.getObjects().forEach(function(o){o.objectCaching=false;if(o.type==='group')o.getObjects().forEach(function(x){x.objectCaching=false})});sc.backgroundColor='#FFFFFF';sc.setViewportTransform([ppu,0,0,ppu,pad*ppu,pad*ppu]);await prepBgs(sc,ppu);sc.renderAll();var el=sc.lowerCanvasEl;return {el:el,sc:sc}};
P.doExport=async function(kind,btn){var s=this,f=this.fmt,base=(this.cfg.fileBase||'디자인')+'_'+(f.short||f.id)+'_'+f.W+'x'+f.H+(this.u()==='mm'?'mm':'');var old=btn.innerHTML;btn.disabled=true;btn.textContent='만드는 중…';
 await new Promise(function(r){setTimeout(r,30)});
 try{await this.fontsReady();
  if(!this.isPrint()){var r=await this.render(1,0),el=r.el;
   if(kind==='circle'){var c=document.createElement('canvas');c.width=el.width;c.height=el.height;var x=c.getContext('2d');x.beginPath();if(f.mask==='circle')x.arc(c.width/2,c.height/2,Math.min(c.width,c.height)/2,0,Math.PI*2);else{var q=c.width*.3;x.moveTo(q,0);x.lineTo(c.width-q,0);x.bezierCurveTo(c.width,0,c.width,0,c.width,q);x.lineTo(c.width,c.height-q);x.bezierCurveTo(c.width,c.height,c.width,c.height,c.width-q,c.height);x.lineTo(q,c.height);x.bezierCurveTo(0,c.height,0,c.height,0,c.height-q);x.lineTo(0,q);x.bezierCurveTo(0,0,0,0,q,0)}x.clip();x.drawImage(el,0,0);el=c}
   var blob=await new Promise(function(res){el.toBlob(res,kind==='jpg'?'image/jpeg':'image/png',.93)});r.sc.dispose();dl(blob,base+(kind==='circle'?'_원형':'')+(kind==='jpg'?'.jpg':'.png'));
   var kv=$('[data-r6=kv]',this.el.pane);if(kv){var mb=blob.size/1048576;kv.innerHTML='저장했어요: '+f.W+'×'+f.H+'px · '+(mb<1?Math.round(blob.size/1024)+'KB':mb.toFixed(1)+'MB')+(f.maxMB&&mb>f.maxMB?'<br><span style="color:#8A2E3B">'+f.maxMB+'MB가 넘어요. JPG로 저장하면 크기가 줄어요.</span>':'')}}
  else{var p=this.printPlan();var rr=await this.render(p.ppm,p.b),e2=rr.el;
   if(kind==='pdf'&&this.expOpt.vec!==false){rr.sc.dispose();await this.vectorPdf(p,base)}
   else if(kind==='pdf'){await needPdf();var J=window.jspdf.jsPDF,k=p.scale;var pdf=new J({orientation:p.pw>=p.ph?'l':'p',unit:'mm',format:[p.pw*k,p.ph*k],compress:true});var data=e2.toDataURL('image/jpeg',.92);rr.sc.dispose();
    pdf.addImage(data,'JPEG',p.slug*k,p.slug*k,p.W*k,p.H*k,undefined,'NONE');
    if(p.slug){var m=p.slug*k,t=(p.slug+p.b)*k,L=7*k;pdf.setLineWidth(.25*k);pdf.setDrawColor(0);var xs=[t,t+f.W*k],ys=[t,t+f.H*k];xs.forEach(function(xx){pdf.line(xx,0,xx,m-1*k);pdf.line(xx,p.ph*k-m+1*k,xx,p.ph*k)});ys.forEach(function(yy){pdf.line(0,yy,m-1*k,yy);pdf.line(p.pw*k-m+1*k,yy,p.pw*k,yy)});
     pdf.setFontSize(Math.max(4,6*k*3));pdf.text(f.W+' x '+f.H+' mm'+(p.b?' / bleed '+p.b+' mm':'')+(k<1?' / scale 1:10':''),t,Math.max(2*k,m-3*k))}
    pdf.setProperties({title:base,creator:'honglife.co.kr'});dl(pdf.output('blob'),base+(k<1?'_10분의1축소':'')+'.pdf')}
   else{var bl=await new Promise(function(res){e2.toBlob(res,kind==='jpg'?'image/jpeg':'image/png',.92)});rr.sc.dispose();dl(bl,base+'_'+p.dpi+'dpi'+(kind==='jpg'?'.jpg':'.png'))}
   this.expInfo()}}
 catch(e){console.error(e);this.toast('저장하지 못했어요: '+(e.message||e),true)}
 btn.disabled=false;btn.innerHTML=old};
/* ----- v2: 벡터 PDF (글자 → 윤곽선, 도형·사람 그림·평면 그림 → 벡터, 사진·3D 그림 → 그림) ----- */
var otP=null;function needOt(){if(window.opentype)return Promise.resolve();return otP||(otP=loadScript(CDN.opentype))}
var s2P=null;function needS2p(){return needPdf().then(function(){if(window.jspdf&&window.jspdf.jsPDF.API.svg)return;return s2P||(s2P=loadScript(CDN.svg2pdf))})}
function parseRanges(str){return String(str||'U+0-10FFFF').split(',').map(function(t){t=t.trim().replace(/^U\+/i,'');var a,b;if(t.indexOf('-')>0){var q=t.split('-');a=parseInt(q[0],16);b=parseInt(q[1],16)}else if(t.indexOf('?')>=0){a=parseInt(t.replace(/\?/g,'0'),16);b=parseInt(t.replace(/\?/g,'F'),16)}else a=b=parseInt(t,16);return [a,b]})}
var faceL={};
function facesOf(f,w){var x=FI[f];if(!x)return Promise.resolve([]);var src=x.src||{};w=nearW(f,w);var key=f+'|'+w;if(faceL[key])return faceL[key];
 if(src.local){faceL[key]=Promise.resolve([{r:[[0,0x10FFFF]],u:new URL(BASE+src.woff,location.href).href}]);return faceL[key]}
 var cu=src.pre?CDN.pretendard+'static/pretendard-dynamic-subset.css':cssUrl(f,w);
 faceL[key]=fetch(cu).then(function(r){return r.text()}).then(function(css){var out=[];css.split('@font-face').slice(1).forEach(function(blk){var wm=/font-weight:\s*(\d+)/.exec(blk);if(src.pre&&wm&&+wm[1]!==w)return;var um=/url\(([^)]+?\.woff)\)\s*format\(['"]?woff['"]?\)/.exec(blk);if(!um)return;var rm=/unicode-range:\s*([^;]+);/.exec(blk);out.push({r:parseRanges(rm?rm[1]:''),u:new URL(um[1].replace(/['"]/g,''),cu).href})});return out}).catch(function(){return []});return faceL[key]}
var otF={};function otLoad(u){if(!otF[u])otF[u]=fetch(u).then(function(r){if(!r.ok)throw 0;return r.arrayBuffer()}).then(function(b){return opentype.parse(b)}).catch(function(){return null});return otF[u]}
async function glyphOf(f,w,ch){var cp=ch.codePointAt(0),tries=[[f,w],['Pretendard Variable',w]];for(var t=0;t<tries.length;t++){var fs=await facesOf(tries[t][0],tries[t][1]);for(var i=0;i<fs.length;i++){if(!fs[i].r.some(function(r){return cp>=r[0]&&cp<=r[1]}))continue;var font=await otLoad(fs[i].u);if(!font)continue;var g=font.charToGlyph(ch);if(g&&g.index>0)return {font:font,g:g}}}return null}
function mtx(m){return 'matrix('+m.map(function(v){return +v.toFixed(5)}).join(' ')+')'}
function xesc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function colorAttr(name,c){if(!c||typeof c!=='string'||c==='transparent')return name+'="none"';var m=/rgba?\(([^)]+)\)/.exec(c);if(m){var p=m[1].split(',').map(function(x){return x.trim()});var hx='#'+p.slice(0,3).map(function(v){return (+v).toString(16).padStart(2,'0')}).join('');return name+'="'+hx+'"'+(p[3]!=null?' '+name+'-opacity="'+(+p[3])+'"':'')}
 var h8=/^#([0-9a-f]{6})([0-9a-f]{2})$/i.exec(c);if(h8)return name+'="#'+h8[1]+'" '+name+'-opacity="'+(parseInt(h8[2],16)/255).toFixed(3)+'"';return name+'="'+xesc(c)+'"'}
async function textSVG(o){o.initDimensions();var out=[],lh=0,L=-o.width/2,T=-o.height/2,miss=0;
 for(var i=0;i<o._textLines.length;i++){var hol=o.getHeightOfLine(i),maxH=hol/o.lineHeight,lo=o._getLineLeftOffset(i),base=T+lh+maxH-hol*o._fontSizeFraction/o.lineHeight;
  for(var j=0;j<o._textLines[i].length;j++){var ch=o._textLines[i][j];if(/^\s$/.test(ch))continue;var st=o.getCompleteStyleDeclaration(i,j),cb=o.__charBounds[i][j];var fs=st.fontSize||o.fontSize;
   var gg=await glyphOf(st.fontFamily||o.fontFamily,+(st.fontWeight||o.fontWeight)||400,ch);if(!gg){miss++;continue}
   var x=L+lo+cb.left,y=base+(st.deltaY||0);var path=gg.g.getPath(x,y,fs);var d=path.toPathData(2);if(!d)continue;
   out.push({d:d,fill:st.fill||o.fill,stroke:st.stroke||o.stroke,sw:st.strokeWidth!=null?st.strokeWidth:o.strokeWidth})}
  lh+=hol}
 if(miss)return null;
 var m=mtx(o.calcTransformMatrix()),sh=o.shadow,svg='<g transform="'+m+'" opacity="'+o.opacity+'">';
 if(sh&&sh.blur<=o.fontSize*.06&&(sh.offsetX||sh.offsetY)){svg+='<g transform="translate('+sh.offsetX/(o.scaleX||1)+' '+sh.offsetY/(o.scaleY||1)+')">'+out.map(function(p){return '<path d="'+p.d+'" '+colorAttr('fill',sh.color)+(p.stroke&&p.sw?' '+colorAttr('stroke',sh.color)+' stroke-width="'+p.sw+'" stroke-linejoin="round"':'')+'/>'}).join('')+'</g>'}
 out.forEach(function(p){if(p.stroke&&p.sw>0&&o.paintFirst==='stroke')svg+='<path d="'+p.d+'" fill="none" '+colorAttr('stroke',p.stroke)+' stroke-width="'+p.sw+'" stroke-linejoin="round"/>'});
 out.forEach(function(p){svg+='<path d="'+p.d+'" '+colorAttr('fill',typeof p.fill==='string'?p.fill:'#000')+(p.stroke&&p.sw>0&&o.paintFirst!=='stroke'?' '+colorAttr('stroke',p.stroke)+' stroke-width="'+p.sw+'"':'')+'/>'});
 return svg+'</g>'}
var svgTxt={};function fetchTxt(u){if(!svgTxt[u])svgTxt[u]=(u.indexOf('data:image/svg+xml')===0?Promise.resolve(decodeURIComponent(u.split(',').slice(1).join(','))):fetch(u).then(function(r){return r.text()})).catch(function(){return null});return svgTxt[u]}
var uid=0;
async function inlineSvgImg(o){var src=o.getSrc();var t=await fetchTxt(src);if(!t)return null;var doc=new DOMParser().parseFromString(t,'image/svg+xml'),sv=doc.documentElement;if(!sv||sv.nodeName.toLowerCase()!=='svg')return null;
 var pre='u'+(uid++)+'_';$$('[id]',sv).forEach(function(e){e.setAttribute('id',pre+e.getAttribute('id'))});$$('title,metadata',sv).forEach(function(e){e.remove()});
 var inner=new XMLSerializer().serializeToString(sv).replace(/^<svg[^>]*>/,'').replace(/<\/svg>\s*$/,'').replace(/url\(#/g,'url(#'+pre).replace(/href="#/g,'href="#'+pre);
 var vb=(sv.getAttribute('viewBox')||('0 0 '+(parseFloat(sv.getAttribute('width'))||o.width)+' '+(parseFloat(sv.getAttribute('height'))||o.height))).split(/[\s,]+/).map(Number);
 var keep=['fill','stroke','stroke-width','stroke-linecap','stroke-linejoin','fill-opacity','fill-rule'].map(function(a){var v=sv.getAttribute(a);return v?a+'="'+xesc(v)+'"':''}).join(' ');
 var w=o.width,hh=o.height;return '<g transform="'+mtx(o.calcTransformMatrix())+'" opacity="'+o.opacity+'"><g transform="translate('+(-w/2)+' '+(-hh/2)+') scale('+(w/vb[2])+' '+(hh/vb[3])+') translate('+(-vb[0])+' '+(-vb[1])+')" '+keep+'>'+inner+'</g></g>'}
function rasterImg(o,maxPx){var el=o._originalElement||o.getElement();var cw=o.width,ch=o.height,k=Math.min(1,(maxPx||3000)/Math.max(cw,ch));var c=document.createElement('canvas');c.width=Math.max(1,Math.round(cw*k));c.height=Math.max(1,Math.round(ch*k));var x=c.getContext('2d');x.drawImage(el,o.cropX||0,o.cropY||0,cw,ch,0,0,c.width,c.height);
 var png=/\.webp|\.png|data:image\/png|svg/i.test(o.getSrc()||'');var url=png?c.toDataURL('image/png'):c.toDataURL('image/jpeg',.92);
 var cp='',id='c'+(uid++);var m=o.hlMask;if(m==='circle')cp='<clipPath id="'+id+'"><ellipse cx="0" cy="0" rx="'+cw/2+'" ry="'+ch/2+'"/></clipPath>';else if(m==='round'){var r=Math.min(cw,ch)*.12;cp='<clipPath id="'+id+'"><rect x="'+(-cw/2)+'" y="'+(-ch/2)+'" width="'+cw+'" height="'+ch+'" rx="'+r+'" ry="'+r+'"/></clipPath>'}else if(m==='arch')cp='<clipPath id="'+id+'"><path transform="translate('+(-cw/2)+' '+(-ch/2)+')" d="'+archPath(cw,ch)+'"/></clipPath>';
 return '<g transform="'+mtx(o.calcTransformMatrix())+'" opacity="'+o.opacity+'">'+(cp?'<defs>'+cp+'</defs><g clip-path="url(#'+id+')">':'<g>')+'<image x="'+(-cw/2)+'" y="'+(-ch/2)+'" width="'+cw+'" height="'+ch+'" preserveAspectRatio="none" xlink:href="'+url+'"/></g></g>'}
async function bgSVG(o){var spec=JSON.parse(o.hlBg||'{}'),W=o.width,H=o.height,X=o.left,Y=o.top,U=o.hlU||Math.min(W,H),out='';
 var flat=Object.assign({},spec);delete flat.pt;var ppu=Math.min(4,Math.sqrt(4e6/(W*H)));var c=await drawRich(flat,W,H,ppu,U);
 out+='<image x="'+X+'" y="'+Y+'" width="'+W+'" height="'+H+'" preserveAspectRatio="none" xlink:href="'+c.toDataURL('image/jpeg',.9)+'"/>';
 if(spec.pt&&LIB.pat&&LIB.pat[spec.pt.n]){var t=LIB.pat[spec.pt.n].replace(/\{C\}/g,spec.pt.c||'#000').replace(/\{O\}/g,String(spec.pt.o==null?.06:spec.pt.o));var sv=new DOMParser().parseFromString(t,'image/svg+xml').documentElement;
  var w0=parseFloat(sv.getAttribute('width'))||100,h0=parseFloat(sv.getAttribute('height'))||100,tw=(spec.pt.z||.05)*U,k=tw/w0,th=h0*k,id='pt'+(uid++);
  $$('title',sv).forEach(function(e){e.remove()});var inner=new XMLSerializer().serializeToString(sv).replace(/^<svg[^>]*>/,'').replace(/<\/svg>\s*$/,'');
  var keep=['fill','fill-opacity','fill-rule'].map(function(a){var v=sv.getAttribute(a);return v?a+'="'+xesc(v)+'"':''}).join(' ');
  out+='<defs><pattern id="'+id+'" patternUnits="userSpaceOnUse" x="'+X+'" y="'+Y+'" width="'+tw+'" height="'+th+'"><g transform="scale('+k+')" '+keep+'>'+inner+'</g></pattern></defs><rect x="'+X+'" y="'+Y+'" width="'+W+'" height="'+H+'" fill="url(#'+id+')"/>'}
 return out}
function rasterObj(o){var r=o.getBoundingRect(true,true),k=Math.min(4,3000/Math.max(r.width,r.height));var el=o.toCanvasElement({multiplier:k});return '<image x="'+r.left+'" y="'+r.top+'" width="'+r.width+'" height="'+r.height+'" preserveAspectRatio="none" xlink:href="'+el.toDataURL('image/png')+'"/>'}
async function objSVG(o){if(!o.visible)return '';
 if(o.type==='hlBg')return bgSVG(o);
 if(o.type==='textbox'){var t=await textSVG(o);if(t)return t;return rasterObj(o)}
 if(o.type==='image'){var src=o.getSrc()||'';if(/\.svg(\?|$)|data:image\/svg\+xml/.test(src)&&!o.cropX&&!o.cropY&&!o.clipPath){var v=await inlineSvgImg(o);if(v)return v}return rasterImg(o)}
 try{return o.toSVG()}catch(e){return rasterObj(o)}}
P.vectorPdf=async function(p,base){await Promise.all([needS2p(),needOt(),libReady()]);var f=this.fmt,b=p.b,k=p.scale,W=f.W+2*b,H=f.H+2*b;var parts=[];var objs=this.cv.getObjects();
 for(var i=0;i<objs.length;i++)parts.push(await objSVG(objs[i]));
 var svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="'+W+'" height="'+H+'" viewBox="'+(-b)+' '+(-b)+' '+W+' '+H+'"><defs><clipPath id="hlpage"><rect x="'+(-b)+'" y="'+(-b)+'" width="'+W+'" height="'+H+'"/></clipPath></defs><rect x="'+(-b)+'" y="'+(-b)+'" width="'+W+'" height="'+H+'" fill="#FFFFFF"/><g clip-path="url(#hlpage)">'+parts.join('')+'</g></svg>';
 var el=new DOMParser().parseFromString(svg,'image/svg+xml').documentElement;var hold=h('div',{style:'position:fixed;left:-99999px;top:0;width:10px;height:10px;overflow:hidden'});hold.appendChild(document.importNode(el,true));document.body.appendChild(hold);
 try{var J=window.jspdf.jsPDF;var pdf=new J({orientation:p.pw>=p.ph?'l':'p',unit:'mm',format:[p.pw*k,p.ph*k],compress:true});
  await pdf.svg(hold.firstChild,{x:p.slug*k,y:p.slug*k,width:W*k,height:H*k});
  if(p.slug){var m=p.slug*k,t=(p.slug+p.b)*k;pdf.setLineWidth(.25*k);pdf.setDrawColor(0);var xs=[t,t+f.W*k],ys=[t,t+f.H*k];xs.forEach(function(xx){pdf.line(xx,0,xx,m-1*k);pdf.line(xx,p.ph*k-m+1*k,xx,p.ph*k)});ys.forEach(function(yy){pdf.line(0,yy,m-1*k,yy);pdf.line(p.pw*k-m+1*k,yy,p.pw*k,yy)});
   pdf.setFontSize(Math.max(4,6*k*3));pdf.text(f.W+' x '+f.H+' mm'+(p.b?' / bleed '+p.b+' mm':'')+(k<1?' / scale 1:10':'')+' / vector',t,Math.max(2*k,m-3*k))}
  pdf.setProperties({title:base,creator:'honglife.co.kr'});this._lastPdf=pdf.output('blob');this._lastSvg=svg.length;dl(this._lastPdf,base+(k<1?'_10분의1축소':'')+'_벡터.pdf')}finally{hold.remove()}};
P.fontsReady=async function(){var ps=[];this.cv.getObjects().forEach(function(o){if(o.type==='textbox')ps.push(loadFont(o.fontFamily,o.fontWeight,o.text))});await Promise.all(ps);if(document.fonts&&document.fonts.ready)await document.fonts.ready};

window.HLDesignEditor={create:function(el,cfg){var e=new Editor(el,cfg);e.start();return e},makeShape:makeShape,wavePath:wavePath,polyPts:polyPts,fonts:FONTS,version:'2.0.0',
 _i:{buildObjs:buildObjs,bgRect:bgRect,prepBgs:prepBgs,defineBg:defineBg,libReady:libReady,loadFont:loadFont,setBase:function(b){BASE=b},CDN:CDN,LA:LA,needFabric:needFabric}};
})();
