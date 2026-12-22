/* 홍라이프 카드뉴스 템플릿 엔진 v2 — 템플릿 JSON(배경 설명 + 요소 목록)을 fabric.js 객체로 바꿔 줘요.
   편집 화면(card-news.html)과 템플릿 생성·검사 도구가 같은 파일을 씁니다. (fabric.js 5.3.0 필요) */
(function(g){
'use strict';
var CNE={};
CNE.base='/assets/design-lib/card-news/';
CNE.cdn='https://cdn.jsdelivr.net/npm/';
var FS=function(pkg,ver){return '@fontsource/'+pkg+'@'+ver+'/'};
/* 글꼴 목록 — 모두 상업용 무료 (OFL 1.1, 잘난체·몬소리체는 제작사 무료 배포) */
CNE.FONTS=[
 {f:'Pretendard Variable',n:'프리텐다드',w:[300,400,500,600,700,800,900],g:'본문'},
 {f:'Jalnan',n:'여기어때 잘난체',w:[400],local:'fonts/JalnanGothic.woff2',g:'제목'},
 {f:'TmonMonsori',n:'티몬 몬소리체',w:[400],local:'fonts/TmonMonsori.woff2',g:'제목'},
 {f:'Black Han Sans',n:'검은고딕',w:[400],fs:FS('black-han-sans','5.3.1'),g:'제목'},
 {f:'Do Hyeon',n:'도현',w:[400],fs:FS('do-hyeon','5.3.1'),g:'제목'},
 {f:'Jua',n:'주아',w:[400],fs:FS('jua','5.3.1'),g:'제목'},
 {f:'Gasoek One',n:'가석 원',w:[400],fs:FS('gasoek-one','5.3.1'),g:'제목'},
 {f:'Bagel Fat One',n:'베이글 팻 원',w:[400],fs:FS('bagel-fat-one','5.3.1'),g:'제목'},
 {f:'Dongle',n:'동글',w:[300,400,700],fs:FS('dongle','5.3.1'),g:'제목'},
 {f:'Sunflower',n:'해바라기',w:[300,500,700],fs:FS('sunflower','5.3.2'),g:'제목'},
 {f:'Gugi',n:'구기',w:[400],fs:FS('gugi','5.3.1'),g:'제목'},
 {f:'Orbit',n:'오르빗',w:[400],fs:FS('orbit','5.3.1'),g:'제목'},
 {f:'Gowun Batang',n:'고운바탕',w:[400,700],fs:FS('gowun-batang','5.3.1'),g:'명조'},
 {f:'Nanum Myeongjo',n:'나눔명조',w:[400,700,800],fs:FS('nanum-myeongjo','5.3.1'),g:'명조'},
 {f:'Hahmlet',n:'함렛',w:[300,400,500,600,700,800,900],fs:FS('hahmlet','5.3.1'),g:'명조'},
 {f:'Noto Serif KR',n:'본명조 (Noto Serif)',w:[400,700,900],fs:FS('noto-serif-kr','5.3.2'),g:'명조'},
 {f:'Song Myung',n:'송명',w:[400],fs:FS('song-myung','5.3.2'),g:'명조'},
 {f:'Diphylleia',n:'디필레이아',w:[400],fs:FS('diphylleia','5.3.1'),g:'명조'},
 {f:'Noto Sans KR',n:'본고딕 (Noto Sans)',w:[400,500,700,900],fs:FS('noto-sans-kr','5.3.2'),g:'본문'},
 {f:'Gothic A1',n:'고딕 A1',w:[400,500,700,900],fs:FS('gothic-a1','5.3.1'),g:'본문'},
 {f:'IBM Plex Sans KR',n:'IBM 플렉스 산스',w:[300,400,500,700],fs:FS('ibm-plex-sans-kr','5.3.1'),g:'본문'},
 {f:'Nanum Gothic',n:'나눔고딕',w:[400,700,800],fs:FS('nanum-gothic','5.3.1'),g:'본문'},
 {f:'Gowun Dodum',n:'고운돋움',w:[400],fs:FS('gowun-dodum','5.3.1'),g:'본문'},
 {f:'Nanum Pen Script',n:'나눔손글씨 펜',w:[400],fs:FS('nanum-pen-script','5.3.1'),g:'손글씨'},
 {f:'Nanum Brush Script',n:'나눔손글씨 붓',w:[400],fs:FS('nanum-brush-script','5.3.1'),g:'손글씨'},
 {f:'Gaegu',n:'개구',w:[300,400,700],fs:FS('gaegu','5.3.1'),g:'손글씨'},
 {f:'Gamja Flower',n:'감자꽃',w:[400],fs:FS('gamja-flower','5.3.1'),g:'손글씨'},
 {f:'Hi Melody',n:'하이멜로디',w:[400],fs:FS('hi-melody','5.3.1'),g:'손글씨'},
 {f:'Poor Story',n:'푸어스토리',w:[400],fs:FS('poor-story','5.3.1'),g:'손글씨'},
 {f:'Single Day',n:'싱글데이',w:[400],fs:FS('single-day','5.3.2'),g:'손글씨'},
 {f:'Cute Font',n:'귀여운 글씨',w:[400],fs:FS('cute-font','5.3.1'),g:'손글씨'},
 {f:'Yeon Sung',n:'연성',w:[400],fs:FS('yeon-sung','5.3.1'),g:'손글씨'},
 {f:'East Sea Dokdo',n:'동해 독도',w:[400],fs:FS('east-sea-dokdo','5.3.1'),g:'손글씨'},
 {f:'Dokdo',n:'독도',w:[400],fs:FS('dokdo','5.3.1'),g:'손글씨'},
 {f:'Stylish',n:'스타일리시',w:[400],fs:FS('stylish','5.3.2'),g:'손글씨'},
 {f:'Kirang Haerang',n:'기랑해랑',w:[400],fs:FS('kirang-haerang','5.3.1'),g:'손글씨'},
 {f:'Black And White Picture',n:'흑백사진',w:[400],fs:FS('black-and-white-picture','5.3.1'),g:'손글씨'}
];
var FMAP={};CNE.FONTS.forEach(function(x){FMAP[x.f]=x});
CNE.fontInfo=function(f){return FMAP[f]||null};
CNE.nearestW=function(f,w){var x=FMAP[f],ws=x?x.w:[400,700],b=ws[0];w=+w||400;ws.forEach(function(v){if(Math.abs(v-w)<Math.abs(b-w))b=v});return b};

var cssDone={},faceDone={};
function addCss(href){if(cssDone[href])return cssDone[href];cssDone[href]=new Promise(function(res){var l=document.createElement('link');l.rel='stylesheet';l.href=href;l.onload=l.onerror=function(){res()};document.head.appendChild(l)});return cssDone[href]}
function prepFont(f,w){var x=FMAP[f];if(!x)return Promise.resolve();
 if(x.local){if(!faceDone[f]){try{var ff=new FontFace(f,'url('+CNE.base+x.local+') format("woff2")',{display:'swap'});document.fonts.add(ff);faceDone[f]=ff.load().catch(function(){})}catch(e){faceDone[f]=Promise.resolve()}}return faceDone[f]}
 if(x.fs){return addCss(CNE.cdn+x.fs+(w===400?'index':w)+'.css')}
 return Promise.resolve()}
var loadedKey={};
/* list: [{f,w,t}] — 글꼴 CSS를 붙이고 필요한 글자 묶음만 받아요 */
CNE.ensureFonts=function(list){var ps=[],changed=false;
 (list||[]).forEach(function(x){if(!x||!x.f)return;var w=CNE.nearestW(x.f,x.w),t=(x.t||'가')+'0123456789';
  ps.push(prepFont(x.f,w).then(function(){var spec=w+' 40px "'+x.f+'"',key=spec+'|'+t;if(loadedKey[key])return;loadedKey[key]=1;var ok=false;try{ok=document.fonts.check(spec,t)}catch(e){}
   if(!ok){changed=true;return document.fonts.load(spec,t).catch(function(){})}}))});
 return Promise.all(ps).then(function(){if(changed&&g.fabric&&fabric.util.clearFabricFontCache)fabric.util.clearFabricFontCache()})};
CNE.fontsOfJSON=function(json){var out=[];(function walk(objs){(objs||[]).forEach(function(o){if(o.type==='textbox'||o.type==='i-text'||o.type==='text'){out.push({f:o.fontFamily,w:o.fontWeight,t:o.text});
  var st=o.styles;if(st&&typeof st==='object')for(var l in st)for(var c in st[l]){var s=st[l][c];if(s&&(s.fontFamily||s.fontWeight))out.push({f:s.fontFamily||o.fontFamily,w:s.fontWeight||o.fontWeight,t:o.text})}}
  if(o.objects)walk(o.objects)})})(json&&json.objects);return out};

/* ---------- 글자 표시: *강조색*, [형광펜], `외곽선`, ^작은 글자^ ---------- */
CNE.parseMarks=function(src,o){o=o||{};var lines=String(src).split('\n'),text=[],styles={},hasMk=false;
 lines.forEach(function(line,li){var out='',acc=false,mk=false,ol=false,sm=false,ci=0;
  for(var i=0;i<line.length;i++){var ch=line[i];
   if(ch==='*'){acc=!acc;continue}
   if(ch==='^'){sm=!sm;continue}
   if(ch==='['&&!mk){mk=true;continue}
   if(ch===']'&&mk){mk=false;continue}
   if(ch==='`'){ol=!ol;continue}
   if(acc||mk||ol||sm){var s={};if(acc)s.fill=o.ac;if(sm)s.fontSize=Math.round((o.fs||40)*0.4);if(mk){s.textBackgroundColor=o.mk;hasMk=true}if(ol){s.fill='rgba(0,0,0,0)';s.stroke=o.ol;s.strokeWidth=o.olw||4}
    styles[li]=styles[li]||{};styles[li][ci]=s}
   out+=ch;ci++}
  text.push(out)});
 return {text:text.join('\n'),styles:styles,mk:hasMk}};
CNE.plain=function(s){return String(s).replace(/[*\[\]`^]/g,'')};

/* 형광펜을 글자 아래쪽 절반에만 칠하기 (hlUnder) */
CNE.patchFabric=function(){if(!g.fabric||fabric.Text.prototype.__cnePatched)return;fabric.Text.prototype.__cnePatched=true;
 var orig=fabric.Text.prototype._renderTextLinesBackground;
 fabric.Text.prototype._renderTextLinesBackground=function(ctx){if(!this.hlUnder)return orig.call(this,ctx);var fr=ctx.fillRect;
  ctx.fillRect=function(x,y,w,h){fr.call(ctx,x-4,y+h*0.5,w+8,h*0.42)};try{orig.call(this,ctx)}finally{ctx.fillRect=fr}};
 fabric.Object.prototype.toObject=(function(to){return function(p){return to.call(this,(p||[]).concat(['role','nm','sid','hlUnder','asset','icC','icSw','genLock']))}})(fabric.Object.prototype.toObject);
};

/* ---------- 요소 → fabric JSON ---------- */
function shadowOf(sh){if(!sh)return null;return {color:sh[2]||'rgba(0,0,0,0.18)',blur:sh[0]||20,offsetX:sh[3]||0,offsetY:sh[1]||10,affectStroke:false,nonScaling:false}}
function gradOf(gd,w,h){if(!gd)return null;var a=(gd.a==null?180:gd.a)*Math.PI/180,dx=Math.sin(a),dy=-Math.cos(a),L=Math.abs(w*dx)+Math.abs(h*dy);
 return {type:'linear',gradientUnits:'pixels',coords:{x1:w/2-dx*L/2,y1:h/2-dy*L/2,x2:w/2+dx*L/2,y2:h/2+dy*L/2},colorStops:gd.s.map(function(s){return {offset:s[0],color:s[1]}}),offsetX:0,offsetY:0,gradientTransform:null}}
function lockProps(o,el){if(el.lock){o.selectable=false;o.evented=false;o.genLock=1}return o}
CNE.iconSVG=function(id,color,sw,px){var inner=(CNE.icons&&CNE.icons[id])||'';px=px||96;
 return '<svg xmlns="http://www.w3.org/2000/svg" width="'+px+'" height="'+px+'" viewBox="0 0 24 24" fill="none" stroke="'+color+'" stroke-width="'+(sw||2)+'" stroke-linecap="round" stroke-linejoin="round">'+inner+'</svg>'};
CNE.iconURL=function(id,color,sw){return 'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(CNE.iconSVG(id,color,sw,96))};
CNE.emojiURL=function(id){return CNE.base+'e3/'+id+'.webp'};
CNE.peepURL=function(id){return CNE.base+'peeps/'+id+'.svg'};
var IMG_PX={e:256,pe:704};

CNE.elToObj=function(el,th){th=th||{};var o;
 switch(el.k){
 case 't':{var p=CNE.parseMarks(el.tx,{ac:el.ac||th.acc,mk:el.mk||th.mk||th.acc2,ol:el.ol||'#ffffff',olw:el.olw,fs:el.s});
  o={type:'textbox',version:'5.3.0',left:el.x,top:el.y,width:el.w,fontSize:el.s,fontFamily:el.f||'Pretendard Variable',fontWeight:el.wt||400,fill:el.c||th.ink||'#111',textAlign:el.a||'left',lineHeight:el.lh||1.25,charSpacing:el.ls||0,text:p.text,styles:p.styles,
   originX:'left',originY:'top',angle:el.r||0,opacity:el.op==null?1:el.op,shadow:shadowOf(el.sh),splitByGrapheme:false,minWidth:20,editable:true,
   role:el.role||'text',nm:el.nm||'글자',hlUnder:p.mk?true:false};
  if(el.stroke){o.stroke=el.stroke;o.strokeWidth=el.strokeW||4;o.paintFirst='stroke'}
  if(el.sid)o.sid=el.sid;break}
 case 'r':o={type:'rect',version:'5.3.0',left:el.x,top:el.y,width:el.w,height:el.h,rx:el.rx||0,ry:el.rx||0,fill:el.g?gradOf(el.g,el.w,el.h):(el.fill==null?'#ffffff':el.fill),stroke:el.st||null,strokeWidth:el.sw||0,strokeDashArray:el.da||null,strokeUniform:true,
   originX:'left',originY:'top',angle:el.r||0,opacity:el.op==null?1:el.op,shadow:shadowOf(el.sh),role:el.role||'shape',nm:el.nm||'도형'};
  if(el.r){o.originX='center';o.originY='center';o.left=el.x+el.w/2;o.top=el.y+el.h/2}
  if(el.sid)o.sid=el.sid;lockProps(o,el);break;
 case 'c':o={type:'circle',version:'5.3.0',left:el.x,top:el.y,radius:el.rad,originX:'center',originY:'center',fill:el.fill==null?'':el.fill,stroke:el.st||null,strokeWidth:el.sw||0,strokeDashArray:el.da||null,strokeUniform:true,
   opacity:el.op==null?1:el.op,shadow:shadowOf(el.sh),role:el.role||'shape',nm:el.nm||'원',angle:el.r||0};if(el.sid)o.sid=el.sid;lockProps(o,el);break;
 case 'p':{var P=new fabric.Path(el.d,{fill:el.fill||'',stroke:el.st||null,strokeWidth:el.sw||0,strokeLineCap:'round',strokeLineJoin:'round',strokeDashArray:el.da||null,strokeUniform:true});
  o=P.toObject();o.scaleX=o.scaleY=el.sc||1;o.originX='center';o.originY='center';o.left=el.x;o.top=el.y;o.angle=el.r||0;o.opacity=el.op==null?1:el.op;o.shadow=shadowOf(el.sh);o.role=el.role||'deco';o.nm=el.nm||'선 장식';if(el.nochk)o.nochk=1;if(el.sid)o.sid=el.sid;lockProps(o,el);break}
 case 'e':case 'pe':{var px=el.k==='e'?256:704,sc=el.w/px;
  o={type:'image',version:'5.3.0',src:el.k==='e'?CNE.emojiURL(el.id):CNE.peepURL(el.id),crossOrigin:'anonymous',left:el.x,top:el.y,width:px,height:px,scaleX:sc,scaleY:sc,originX:'center',originY:'center',angle:el.r||0,flipX:!!el.flip,opacity:el.op==null?1:el.op,
   shadow:el.k==='e'&&el.sh!==0?{color:'rgba(0,0,0,'+(el.sha||0.2)+')',blur:Math.round(el.w*0.12),offsetX:0,offsetY:Math.round(el.w*0.07),affectStroke:false,nonScaling:false}:null,filters:[],role:el.k==='e'?'emoji':'peep',nm:el.k==='e'?'3D 그림':'사람 그림',asset:el.k+':'+el.id};break}
 case 'i':{var sc2=el.w/96;o={type:'image',version:'5.3.0',src:CNE.iconURL(el.id,el.c||th.acc||'#333',el.sw||2),left:el.x,top:el.y,width:96,height:96,scaleX:sc2,scaleY:sc2,originX:'center',originY:'center',angle:el.r||0,opacity:el.op==null?1:el.op,filters:[],role:'icon',nm:el.nm||'아이콘',asset:'i:'+el.id,icC:el.c||th.acc||'#333',icSw:el.sw||2};break}
 default:return null}
 return o};

/* 사진 칸: 모양(사각형·둥근·원·아치) + 안내(아이콘·글자) */
var slotN=0;
CNE.slotObjs=function(el,th){var sid='s'+(el.sid||((slotN++).toString(36)+Math.random().toString(36).slice(2,6))),out=[],shape;
 var fill=el.fill||'rgba(255,255,255,0.55)',hc=el.hc||th.sub||'#666';
 if(el.shape==='circle'){shape={type:'circle',version:'5.3.0',left:el.x+el.w/2,top:el.y+el.h/2,radius:Math.min(el.w,el.h)/2,originX:'center',originY:'center'}}
 else if(el.shape==='arch'){var w=el.w,h=el.h,r=w/2,rb=el.rx||28;
  var d='M 0 '+r+' A '+r+' '+r+' 0 0 1 '+w+' '+r+' L '+w+' '+(h-rb)+' Q '+w+' '+h+' '+(w-rb)+' '+h+' L '+rb+' '+h+' Q 0 '+h+' 0 '+(h-rb)+' Z';
  var P=new fabric.Path(d,{});shape=P.toObject();shape.left=el.x;shape.top=el.y;shape.originX='left';shape.originY='top'}
 else shape={type:'rect',version:'5.3.0',left:el.x,top:el.y,width:el.w,height:el.h,rx:el.rx||0,ry:el.rx||0,originX:'left',originY:'top'};
 Object.assign(shape,{fill:fill,stroke:el.st||null,strokeWidth:el.sw||0,strokeDashArray:el.da||null,strokeUniform:true,shadow:shadowOf(el.sh),role:'slot',nm:'사진 칸',sid:sid,opacity:1,angle:0});
 out.push(shape);
 var cx=el.x+el.w/2,cy=el.y+el.h/2,iw=Math.max(44,Math.min(84,el.w*0.13));
 out.push({type:'image',version:'5.3.0',src:CNE.iconURL('photo-plus',hc,1.6),left:cx,top:cy-iw*0.45,width:96,height:96,scaleX:iw/96,scaleY:iw/96,originX:'center',originY:'center',filters:[],role:'slothint',nm:'사진 안내 아이콘',sid:sid,opacity:0.85,selectable:true,icC:hc,icSw:1.6,asset:'i:photo-plus'});
 var fsz=Math.max(22,Math.min(30,el.w*0.05));
 out.push({type:'textbox',version:'5.3.0',left:el.x+12,top:cy+iw*0.2,width:el.w-24,fontSize:fsz,fontFamily:'Pretendard Variable',fontWeight:500,fill:hc,textAlign:'center',lineHeight:1.2,charSpacing:0,text:el.label||'두 번 눌러 사진 넣기',styles:{},originX:'left',originY:'top',opacity:0.9,role:'slothint',nm:'사진 안내',sid:sid,splitByGrapheme:false,minWidth:20});
 return out};

/* 한 장 → fabric JSON (배경 설명은 bgs로 함께 보관) */
CNE.pageToJSON=function(page,th){var objs=[];(page.o||[]).forEach(function(el){if(el.k==='ph'){CNE.slotObjs(el,th).forEach(function(x){objs.push(x)})}else{var o=CNE.elToObj(el,th);if(o)objs.push(o)}});
 return {version:'5.3.0',objects:objs,background:(page.bg&&page.bg.c)||'#ffffff',bgs:page.bg||null}};

/* ---------- 배경 (색·그라데이션·빛 번짐·무늬·종이 질감) ---------- */
CNE.patterns=null;var patP=null;
CNE.loadPatterns=function(){if(CNE.patterns)return Promise.resolve(CNE.patterns);if(patP)return patP;patP=fetch(CNE.base+'patterns.json').then(function(r){return r.json()}).then(function(j){CNE.patterns=j;return j}).catch(function(){CNE.patterns={};return {}});return patP};
CNE.icons=null;var icP=null;
CNE.loadIcons=function(){if(CNE.icons)return Promise.resolve(CNE.icons);if(icP)return icP;icP=fetch(CNE.base+'icons.json').then(function(r){return r.json()}).then(function(j){CNE.icons=j;return j}).catch(function(){CNE.icons={};return {}});return icP};
var imgCache={};
function loadImg(src){if(imgCache[src])return imgCache[src];imgCache[src]=new Promise(function(res){var im=new Image();im.onload=function(){res(im)};im.onerror=function(){res(null)};im.src=src});return imgCache[src]}
var grainTile=null;
function grain(){if(grainTile)return grainTile;var c=document.createElement('canvas');c.width=c.height=256;var x=c.getContext('2d'),d=x.createImageData(256,256),s=12345;
 for(var i=0;i<d.data.length;i+=4){s=(s*1103515245+12345)&0x7fffffff;var v=(s>>16)&255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);grainTile=c;return c}
var bgCache=[];
CNE.renderBg=function(spec,W,H){var key=JSON.stringify(spec)+'|'+W+'x'+H;for(var i=0;i<bgCache.length;i++)if(bgCache[i].k===key)return bgCache[i].p;
 var p=CNE.loadPatterns().then(function(pats){var c=document.createElement('canvas');c.width=W;c.height=H;var x=c.getContext('2d');
  x.fillStyle=spec.c||'#ffffff';x.fillRect(0,0,W,H);
  if(spec.lg){var a=(spec.lg.a==null?180:spec.lg.a)*Math.PI/180,dx=Math.sin(a),dy=-Math.cos(a),L=Math.abs(W*dx)+Math.abs(H*dy),gr=x.createLinearGradient(W/2-dx*L/2,H/2-dy*L/2,W/2+dx*L/2,H/2+dy*L/2);spec.lg.s.forEach(function(s){gr.addColorStop(s[0],s[1])});x.fillStyle=gr;x.fillRect(0,0,W,H)}
  (spec.gl||[]).forEach(function(gl){var cx=gl[0]*W,cy=gl[1]*H,r=gl[2]*Math.max(W,H),rg=x.createRadialGradient(cx,cy,0,cx,cy,r);rg.addColorStop(0,gl[3]);rg.addColorStop(1,'rgba(255,255,255,0)');
   var m=gl[3].match(/^#([0-9a-f]{6})/i);if(m){rg=x.createRadialGradient(cx,cy,0,cx,cy,r);rg.addColorStop(0,gl[3]);rg.addColorStop(1,'#'+m[1]+'00')}x.fillStyle=rg;x.fillRect(0,0,W,H)});
  var pr=Promise.resolve();
  if(spec.pt&&pats[spec.pt.n]){var svg=pats[spec.pt.n].replace(/\{C\}/g,spec.pt.c||'#000').replace(/\{O\}/g,String(spec.pt.o==null?0.05:spec.pt.o));
   pr=loadImg('data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg)).then(function(im){if(!im)return;var s=spec.pt.s||1,tw=Math.max(1,Math.round(im.width*s)),th=Math.max(1,Math.round(im.height*s));var t=document.createElement('canvas');t.width=tw;t.height=th;t.getContext('2d').drawImage(im,0,0,tw,th);
    x.save();x.globalAlpha=spec.pt.a==null?0.85:spec.pt.a;x.fillStyle=x.createPattern(t,'repeat');x.fillRect(0,0,W,H);x.restore()})}
  return pr.then(function(){(spec.pn||[]).forEach(function(p){x.save();x.beginPath();var r=p.r||0;if(x.roundRect)x.roundRect(p.x,p.y,p.w,p.h,r);else x.rect(p.x,p.y,p.w,p.h);
    if(p.sh){x.shadowColor=p.sh[2]||'rgba(0,0,0,0.15)';x.shadowBlur=p.sh[0]||40;x.shadowOffsetY=p.sh[1]||16}
    if(p.lg){var a2=(p.lg.a==null?180:p.lg.a)*Math.PI/180,ddx=Math.sin(a2),ddy=-Math.cos(a2),LL=Math.abs(p.w*ddx)+Math.abs(p.h*ddy),g2=x.createLinearGradient(p.x+p.w/2-ddx*LL/2,p.y+p.h/2-ddy*LL/2,p.x+p.w/2+ddx*LL/2,p.y+p.h/2+ddy*LL/2);p.lg.s.forEach(function(s2){g2.addColorStop(s2[0],s2[1])});x.fillStyle=g2}else x.fillStyle=p.c||'#fff';
    x.fill();x.shadowColor='transparent';
    if(p.dots){x.clip();x.globalAlpha=p.dots.o==null?0.6:p.dots.o;x.fillStyle=p.dots.c;var sp=p.dots.s||100,rr=p.dots.r||8;for(var yy=p.y+sp/2;yy<p.y+p.h;yy+=sp)for(var xx=p.x+sp/2;xx<p.x+p.w;xx+=sp){x.beginPath();x.arc(xx,yy,rr,0,Math.PI*2);x.fill()}}
    x.restore()});
   if(spec.gr){x.save();x.globalAlpha=spec.gr;x.globalCompositeOperation='overlay';x.fillStyle=x.createPattern(grain(),'repeat');x.fillRect(0,0,W,H);x.restore()}return c})});
 bgCache.unshift({k:key,p:p});if(bgCache.length>16)bgCache.pop();return p};
/* fabric 캔버스에 배경 그림 적용 (json.bgs) — 사용자가 넣은 배경 사진이 있으면 그대로 둠 */
CNE.applyBg=function(canvas,json,W,H){if(!json||!json.bgs||json.backgroundImage)return Promise.resolve();
 return CNE.renderBg(json.bgs,W,H).then(function(c){var im=new fabric.Image(c,{left:0,top:0,originX:'left',originY:'top',selectable:false,evented:false});im.genBg=true;canvas.backgroundImage=im;canvas.backgroundColor=json.bgs.c||canvas.backgroundColor})};
/* toJSON 전에 자동 배경 그림은 빼기 (용량 절약 — bgs로 다시 그림) */
CNE.toJSON=function(canvas,props){var bi=canvas.backgroundImage,gen=bi&&bi.genBg;if(gen)canvas.backgroundImage=null;var j=canvas.toJSON(props);if(gen)canvas.backgroundImage=bi;if(canvas.__bgs)j.bgs=canvas.__bgs;return j};

g.CNE=CNE;
})(window);
