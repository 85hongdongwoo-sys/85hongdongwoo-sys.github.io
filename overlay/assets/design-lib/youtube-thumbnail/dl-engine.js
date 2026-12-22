/* 홍라이프 디자인 도구 공용 엔진 v2 (유튜브 썸네일·포스터)
   - 글꼴 목록·필요할 때만 불러오기 (fontsource, jsdelivr 버전 고정)
   - 배경 설명(bgx) → 그림: 바탕색·그라데이션·빛 번짐·Hero Patterns 무늬(화면 전체에 고르게)·배경 장식·종이 질감
   - fabric 확장: BgRect(배경), 3D 그림·사람 그림·아이콘·선 장식 만들기
   fabric.js 5.3.0 필요. 카드뉴스 v2 엔진(cn-engine.js)에서 갈라져 나옴. */
(function(g){
'use strict';
var DLE={};
var cs=document.currentScript&&document.currentScript.src;
DLE.base=cs?cs.replace(/[^\/]*(\?.*)?$/,''):'/assets/design-lib/youtube-thumbnail/';
DLE.cdn='https://cdn.jsdelivr.net/npm/';
var FS=function(pkg,ver){return '@fontsource/'+pkg+'@'+ver+'/'};
/* 글꼴 — 모두 상업용 무료 (SIL OFL 1.1 / 잘난체·몬소리체는 제작사 무료 배포) */
DLE.FONTS=[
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
 {f:'Gothic A1',n:'고딕 A1',w:[300,400,500,700,900],fs:FS('gothic-a1','5.3.1'),g:'본문'},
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
var FMAP={};DLE.FONTS.forEach(function(x){FMAP[x.f]=x});
DLE.fontInfo=function(f){return FMAP[f]||null};
DLE.nearestW=function(f,w){var x=FMAP[f],ws=x?x.w:[400,700],b=ws[0];w=+w||400;ws.forEach(function(v){if(Math.abs(v-w)<Math.abs(b-w))b=v});return b};
var cssDone={},faceDone={};
function addCss(href){if(cssDone[href])return cssDone[href];cssDone[href]=new Promise(function(res){var l=document.createElement('link');l.rel='stylesheet';l.href=href;l.onload=l.onerror=function(){res()};document.head.appendChild(l)});return cssDone[href]}
function prepFont(f,w){var x=FMAP[f];if(!x)return Promise.resolve();
 if(x.local){if(!faceDone[f]){try{var ff=new FontFace(f,'url('+DLE.base+x.local+') format("woff2")',{display:'swap'});document.fonts.add(ff);faceDone[f]=ff.load().catch(function(){})}catch(e){faceDone[f]=Promise.resolve()}}return faceDone[f]}
 if(x.fs)return addCss(DLE.cdn+x.fs+(w===400?'index':w)+'.css');
 return Promise.resolve()}
var loadedKey={};
/* list: [{f,w,t}] — 글꼴 CSS를 붙이고 필요한 글자 묶음만 받아요 */
DLE.ensureFonts=function(list){var ps=[],changed=false;
 (list||[]).forEach(function(x){if(!x||!x.f)return;var w=DLE.nearestW(x.f,x.w),t=(x.t||'가')+'0123456789';
  ps.push(prepFont(x.f,w).then(function(){var spec=w+' 40px "'+x.f+'"',key=spec+'|'+t;if(loadedKey[key])return;loadedKey[key]=1;var ok=false;try{ok=document.fonts.check(spec,t)}catch(e){}
   if(!ok){changed=true;return Promise.race([document.fonts.load(spec,t).catch(function(){}),new Promise(function(r){setTimeout(r,8000)})])}}))});
 return Promise.all(ps).then(function(){if(changed&&g.fabric&&fabric.util.clearFabricFontCache)fabric.util.clearFabricFontCache()})};

/* ---------- 자료 ---------- */
DLE.patterns=null;var patP=null;
DLE.loadPatterns=function(){if(DLE.patterns)return Promise.resolve(DLE.patterns);if(patP)return patP;patP=fetch(DLE.base+'patterns.json').then(function(r){return r.json()}).then(function(j){DLE.patterns=j;return j}).catch(function(){DLE.patterns={};return {}});return patP};
DLE.icons=null;var icP=null;
DLE.loadIcons=function(){if(DLE.icons)return Promise.resolve(DLE.icons);if(icP)return icP;icP=fetch(DLE.base+'icons.json').then(function(r){return r.json()}).then(function(j){DLE.icons=j;return j}).catch(function(){DLE.icons={};return {}});return icP};
DLE.iconSVG=function(id,color,sw,px){var inner=(DLE.icons&&DLE.icons[id])||'<circle cx="12" cy="12" r="8"/>';px=px||96;
 return '<svg xmlns="http://www.w3.org/2000/svg" width="'+px+'" height="'+px+'" viewBox="0 0 24 24" fill="none" stroke="'+color+'" stroke-width="'+(sw||2)+'" stroke-linecap="round" stroke-linejoin="round">'+inner+'</svg>'};
DLE.iconURL=function(id,color,sw){return 'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(DLE.iconSVG(id,color,sw,96))};
DLE.emojiURL=function(id){return DLE.base+'e3/'+id+'.webp'};
DLE.peepURL=function(id){return DLE.base+'peeps/'+id+'.svg'};

/* ---------- 배경 그리기 ---------- */
var imgCache={};
function loadImg(src){if(imgCache[src])return imgCache[src];imgCache[src]=new Promise(function(res){var im=new Image();im.onload=function(){res(im)};im.onerror=function(){res(null)};im.src=src});return imgCache[src]}
var grainTile=null;
function grain(){if(grainTile)return grainTile;var c=document.createElement('canvas');c.width=c.height=256;var x=c.getContext('2d'),d=x.createImageData(256,256),s=12345;
 for(var i=0;i<d.data.length;i+=4){s=(s*1103515245+12345)&0x7fffffff;var v=(s>>16)&255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);grainTile=c;return c}
function lin(x,spec,X,Y,W,H){var a=(spec.a==null?180:spec.a)*Math.PI/180,dx=Math.sin(a),dy=-Math.cos(a),L=Math.abs(W*dx)+Math.abs(H*dy),gr=x.createLinearGradient(X+W/2-dx*L/2,Y+H/2-dy*L/2,X+W/2+dx*L/2,Y+H/2+dy*L/2);spec.s.forEach(function(s){gr.addColorStop(s[0],s[1])});return gr}
function transp(c){var m=String(c).match(/^#([0-9a-f]{6})/i);return m?'#'+m[1]+'00':'rgba(255,255,255,0)'}
function rrect(x,X,Y,w,h,r){r=Math.max(0,Math.min(r||0,w/2,h/2));x.beginPath();x.moveTo(X+r,Y);x.lineTo(X+w-r,Y);x.quadraticCurveTo(X+w,Y,X+w,Y+r);x.lineTo(X+w,Y+h-r);x.quadraticCurveTo(X+w,Y+h,X+w-r,Y+h);x.lineTo(X+r,Y+h);x.quadraticCurveTo(X,Y+h,X,Y+h-r);x.lineTo(X,Y+r);x.quadraticCurveTo(X,Y,X+r,Y);x.closePath()}
/* 배경 장식 (배경 그림 안에 그려져 눌러도 잡히지 않음): d:[{t:'c'|'ring'|'dring'|'sq'|'blob'|'wave'|'band', ...}] — 좌표는 0~1 비율 */
function drawDeco(x,d,W,H){var M=Math.max(W,H);x.save();x.globalAlpha=d.o==null?1:d.o;
 var cx=d.x*W,cy=d.y*H,r=(d.r||0.1)*M;
 if(d.t==='c'){x.beginPath();x.arc(cx,cy,r,0,Math.PI*2);if(d.lg){x.fillStyle=lin(x,d.lg,cx-r,cy-r,2*r,2*r)}else if(d.rg){var rg=x.createRadialGradient(cx-r*0.3,cy-r*0.3,r*0.05,cx,cy,r);rg.addColorStop(0,d.rg[0]);rg.addColorStop(1,d.rg[1]);x.fillStyle=rg}else x.fillStyle=d.c;x.fill()}
 else if(d.t==='ring'||d.t==='dring'){x.beginPath();x.arc(cx,cy,r,0,Math.PI*2);x.strokeStyle=d.c;x.lineWidth=(d.w||3);if(d.t==='dring'){x.setLineDash([d.w*0.2||1,d.gap||14]);x.lineCap='round';x.lineWidth=d.w||6}x.stroke()}
 else if(d.t==='sq'){x.translate(cx,cy);x.rotate((d.a||0)*Math.PI/180);rrect(x,-r,-r,2*r,2*r,r*(d.rr==null?0.28:d.rr));if(d.st){x.strokeStyle=d.c;x.lineWidth=d.w||3;x.stroke()}else{x.fillStyle=d.c;x.fill()}}
 else if(d.t==='blob'){x.translate(cx,cy);x.rotate((d.a||0)*Math.PI/180);var n=7,pts=[],seed=d.seed||3;for(var i=0;i<n;i++){seed=(seed*9301+49297)%233280;var rr=r*(0.82+0.3*seed/233280),an=i/n*Math.PI*2;pts.push([Math.cos(an)*rr,Math.sin(an)*rr*(d.sy||1)])}
  x.beginPath();for(i=0;i<n;i++){var p0=pts[i],p1=pts[(i+1)%n],mx=(p0[0]+p1[0])/2,my=(p0[1]+p1[1])/2;if(i===0)x.moveTo(mx,my);else x.quadraticCurveTo(p0[0],p0[1],mx,my)}var q0=pts[0],q1=pts[1];x.quadraticCurveTo(q0[0],q0[1],(q0[0]+q1[0])/2,(q0[1]+q1[1])/2);x.closePath();
  if(d.lg)x.fillStyle=lin(x,d.lg,-r,-r,2*r,2*r);else x.fillStyle=d.c;x.fill()}
 else if(d.t==='wave'){var y0=d.y*H,amp=(d.amp||0.012)*M,len=(d.len||0.12)*M;x.beginPath();for(var xx=-len;xx<=W+len;xx+=len/16){var yy=y0+Math.sin(xx/len*Math.PI*2)*amp;if(xx===-len)x.moveTo(xx,yy);else x.lineTo(xx,yy)}x.strokeStyle=d.c;x.lineWidth=d.w||3;x.stroke()}
 else if(d.t==='band'){x.translate(cx,cy);x.rotate((d.a||0)*Math.PI/180);var bw=(d.bw||2)*M,bh=(d.bh||0.1)*M;if(d.lg)x.fillStyle=lin(x,d.lg,-bw/2,-bh/2,bw,bh);else x.fillStyle=d.c;x.fillRect(-bw/2,-bh/2,bw,bh)}
 else if(d.t==='grid'){x.strokeStyle=d.c;x.lineWidth=d.w||1;var st=(d.s||0.05)*M;x.beginPath();for(var gx=st;gx<W;gx+=st){x.moveTo(gx,0);x.lineTo(gx,H)}for(var gy=st;gy<H;gy+=st){x.moveTo(0,gy);x.lineTo(W,gy)}x.stroke()}
 x.restore()}
var bgCache=[];
/* spec: {c, lg:{a,s:[[o,c]..]}, gl:[[x,y,r,color]], pt:{n,c,o,s,a}, d:[deco], pn:[{x,y,w,h,r,c,lg,sh}], gr} */
DLE.renderBg=function(spec,W,H,sc){sc=sc||1;var key=JSON.stringify(spec)+'|'+W+'x'+H+'@'+sc;for(var i=0;i<bgCache.length;i++)if(bgCache[i].k===key)return bgCache[i].p;
 var p=DLE.loadPatterns().then(function(pats){var c=document.createElement('canvas');c.width=Math.round(W*sc);c.height=Math.round(H*sc);var x=c.getContext('2d');x.scale(sc,sc);
  x.fillStyle=spec.c||'#ffffff';x.fillRect(0,0,W,H);
  if(spec.lg){x.fillStyle=lin(x,spec.lg,0,0,W,H);x.fillRect(0,0,W,H)}
  (spec.gl||[]).forEach(function(gl){var cx=gl[0]*W,cy=gl[1]*H,r=gl[2]*Math.max(W,H),rg=x.createRadialGradient(cx,cy,0,cx,cy,r);rg.addColorStop(0,gl[3]);rg.addColorStop(1,transp(gl[3]));x.fillStyle=rg;x.fillRect(0,0,W,H)});
  (spec.d||[]).filter(function(d){return !d.top}).forEach(function(d){drawDeco(x,d,W,H)});
  var pr=Promise.resolve();
  if(spec.pt&&pats[spec.pt.n]){var svg=pats[spec.pt.n].replace(/\{C\}/g,spec.pt.c||'#000').replace(/\{O\}/g,String(spec.pt.o==null?0.06:spec.pt.o));
   pr=loadImg('data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg)).then(function(im){if(!im)return;var s=spec.pt.s||1,tw=Math.max(1,Math.round(im.width*s*sc)),th=Math.max(1,Math.round(im.height*s*sc));var t=document.createElement('canvas');t.width=tw;t.height=th;t.getContext('2d').drawImage(im,0,0,tw,th);
    x.save();x.globalAlpha=spec.pt.a==null?0.85:spec.pt.a;var pat=x.createPattern(t,'repeat');try{pat.setTransform(new DOMMatrix().scale(1/sc))}catch(e){}x.fillStyle=pat;x.fillRect(0,0,W,H);x.restore()})}
  return pr.then(function(){(spec.pn||[]).forEach(function(p){x.save();rrect(x,p.x,p.y,p.w,p.h,p.r||0);
    if(p.sh){x.shadowColor=p.sh[2]||'rgba(0,0,0,0.15)';x.shadowBlur=(p.sh[0]||40)*sc;x.shadowOffsetY=(p.sh[1]||16)*sc}
    x.fillStyle=p.lg?lin(x,p.lg,p.x,p.y,p.w,p.h):(p.c||'#fff');x.fill();x.shadowColor='transparent';
    if(p.st){x.strokeStyle=p.st;x.lineWidth=p.sw||2;if(p.da)x.setLineDash(p.da);x.stroke()}x.restore()});
   (spec.d||[]).filter(function(d){return d.top}).forEach(function(d){drawDeco(x,d,W,H)});
   if(spec.gr){x.save();x.globalAlpha=spec.gr;x.globalCompositeOperation='overlay';x.fillStyle=x.createPattern(grain(),'repeat');x.fillRect(0,0,W,H);x.restore()}return c})});
 bgCache.unshift({k:key,p:p});if(bgCache.length>12)bgCache.pop();return p};

/* ---------- fabric 확장 ---------- */
DLE.patchFabric=function(){if(!g.fabric||fabric.BgRect)return;
 /* 배경 판: 설명(bgx)만 저장하고 그림은 불러올 때 다시 그림 */
 fabric.BgRect=fabric.util.createClass(fabric.Rect,{type:'bgRect',bgx:null,bgScale:1,
  initialize:function(o){this.callSuper('initialize',o);this.objectCaching=false},
  toObject:function(p){return this.callSuper('toObject',['bgx','bgScale'].concat(p||[]))},
  refreshBg:function(){var me=this;if(!me.bgx){me._bgc=null;return Promise.resolve(me)}return DLE.renderBg(me.bgx,Math.round(me.width),Math.round(me.height),me.bgScale||1).then(function(c){me._bgc=c;me.dirty=true;return me})},
  _render:function(ctx){if(this.bgx&&this._bgc){ctx.drawImage(this._bgc,-this.width/2,-this.height/2,this.width,this.height);return}this.callSuper('_render',ctx)}});
 fabric.BgRect.fromObject=function(o,cb){var r=new fabric.BgRect(fabric.util.object.clone(o));if(o.fill&&typeof o.fill==='object'&&o.fill.colorStops)r.set('fill',new fabric.Gradient(o.fill));r.refreshBg().then(function(){cb&&cb(r)})};
};

/* ---------- 선 장식 (viewBox 기준 경로) ---------- */
DLE.LA={
 spark:{d:'M50 5 C54 40 60 46 95 50 C60 54 54 60 50 95 C46 60 40 54 5 50 C40 46 46 40 50 5Z',w:100,h:100,fill:1},
 spark4:{d:'M50 0 L50 100 M0 50 L100 50 M18 18 L30 30 M82 18 L70 30 M18 82 L30 70 M82 82 L70 70',w:100,h:100},
 squig:{d:'M5 25 Q30 5 55 22 T105 22 T155 22 T195 18',w:200,h:40},
 swoosh:{d:'M5 22 C80 6 200 6 295 16',w:300,h:30},
 under2:{d:'M5 12 C90 4 210 4 295 10 M30 26 C110 19 200 19 270 24',w:300,h:32},
 arrow:{d:'M10 100 C40 20 110 10 140 40 M140 40 l-6 -26 M140 40 l-26 4',w:160,h:120},
 arrowR:{d:'M5 40 C60 10 120 10 175 34 M175 34 l-22 -16 M175 34 l-26 8',w:180,h:60},
 heart:{d:'M50 88 C20 66 6 48 10 30 C14 12 38 8 50 28 C62 8 86 12 90 30 C94 48 80 66 50 88Z',w:100,h:100},
 star:{d:'M50 6 L61 38 L95 38 L67 58 L78 92 L50 71 L22 92 L33 58 L5 38 L39 38 Z',w:100,h:100},
 plus:{d:'M50 10 V90 M10 50 H90',w:100,h:100},
 zig:{d:'M0 20 L15 5 L30 20 L45 5 L60 20 L75 5 L90 20',w:90,h:25},
 burst:{d:'M10 40 L30 30 M18 12 L34 24 M40 6 L42 24',w:50,h:50},
 loop:{d:'M5 40 C30 40 40 10 60 15 C80 20 70 45 55 40 C40 35 50 10 90 12 L120 12',w:125,h:50},
 circleScribble:{d:'M60 8 C25 6 6 26 8 50 C10 76 40 92 70 88 C100 84 116 60 110 36 C104 14 80 4 52 10',w:120,h:100},
 wave:{d:'M0 15 Q15 0 30 15 T60 15 T90 15 T120 15',w:120,h:30},
 dotc:{d:'M50 4 A46 46 0 1 1 49.9 4',w:100,h:100,dash:1},
 bracketL:{d:'M30 5 L10 5 L10 95 L30 95',w:40,h:100},
 bracketR:{d:'M10 5 L30 5 L30 95 L10 95',w:40,h:100},
 rays:{d:'M10 60 L30 70 M20 25 L40 45 M60 5 L60 30',w:70,h:80}
};
/* el: {la:'spark', x,y(가운데), w(너비), c, sw, op, r(각도), fill} → fabric.Path */
DLE.makeDeco=function(el){var L=DLE.LA[el.la];if(!L)return null;var sc=el.w/L.w;
 var fillIt=L.fill&&el.fill!==false;
 var p=new fabric.Path(L.d,{fill:fillIt?(el.c||'#fff'):'',stroke:fillIt?null:(el.c||'#fff'),strokeWidth:fillIt?0:(el.sw||3)/sc,strokeLineCap:'round',strokeLineJoin:'round',strokeDashArray:L.dash?[0.5/sc*0+2,(el.gap||12)/sc]:null,objectCaching:false});
 p.set({originX:'center',originY:'center',left:el.x,top:el.y,scaleX:sc,scaleY:sc,angle:el.r||0,opacity:el.op==null?1:el.op});
 return p};

/* ---------- 그림 (3D 그림·사람 그림·아이콘) ---------- */
function imgFrom(url,el,px,extra){return new Promise(function(res){fabric.Image.fromURL(url,function(im,err){if(!im||err||!im.width){res(null);return}var sc=el.w/Math.max(im.width,im.height);
  im.set(Object.assign({originX:'center',originY:'center',left:el.x,top:el.y,scaleX:sc,scaleY:sc,angle:el.r||0,flipX:!!el.flip,opacity:el.op==null?1:el.op},extra||{}));res(im)},{crossOrigin:'anonymous'})})}
DLE.makeEmoji=function(el){return imgFrom(DLE.emojiURL(el.id),el,256,{asset:'e:'+el.id}).then(function(im){if(im&&el.sh!==0)im.set('shadow',new fabric.Shadow({color:'rgba(0,0,0,'+(el.sha||0.22)+')',blur:Math.round(el.w*0.12),offsetX:0,offsetY:Math.round(el.w*0.07)}));return im})};
DLE.makePeep=function(el){return imgFrom(DLE.peepURL(el.id),el,704,{asset:'pe:'+el.id})};
DLE.makeIcon=function(el){return DLE.loadIcons().then(function(){return imgFrom(DLE.iconURL(el.id,el.c||'#333',el.sw||2),el,96,{asset:'i:'+el.id,icC:el.c||'#333',icSw:el.sw||2})})};
DLE.recolorIcon=function(im,c,sw,cb){var id=(im.asset||'').slice(2);im.icC=c||im.icC;im.icSw=sw||im.icSw;im.setSrc(DLE.iconURL(id,im.icC,im.icSw),function(){cb&&cb(im)},{crossOrigin:'anonymous'})};

/* ---------- 검사·생성용: 그림의 실제 범위(투명 여백 제외) ---------- */
var bboxCache={};
DLE.alphaBox=function(src){if(bboxCache[src])return bboxCache[src];bboxCache[src]=new Promise(function(res){var im=new Image();im.crossOrigin='anonymous';im.onload=function(){var w=Math.min(256,im.naturalWidth||256),h=Math.min(256,im.naturalHeight||256),c=document.createElement('canvas');c.width=w;c.height=h;var x=c.getContext('2d');x.drawImage(im,0,0,w,h);var d=x.getImageData(0,0,w,h).data,x0=w,y0=h,x1=0,y1=0;
 for(var yy=0;yy<h;yy++)for(var xx=0;xx<w;xx++){if(d[(yy*w+xx)*4+3]>24){if(xx<x0)x0=xx;if(xx>x1)x1=xx;if(yy<y0)y0=yy;if(yy>y1)y1=yy}}
 res(x1>x0?{x0:x0/w,y0:y0/h,x1:(x1+1)/w,y1:(y1+1)/h}:{x0:0,y0:0,x1:1,y1:1})};im.onerror=function(){res(null)};im.src=src});return bboxCache[src]};

g.DLE=DLE;
})(window);
