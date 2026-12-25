/* 홍라이프 디자인 장면 엔진 (hs-core) — 배경(그라데이션·빛 번짐·무늬)·글자 맞춤·도형·그림을
   한 장면 목록으로 계산해서 ① 캔버스(미리보기·PNG) ② SVG ③ 자동 검사에 똑같이 씁니다.
   그래프 만들기·개요로 PPT 만들기가 같은 파일을 씁니다. */
(function(g){
'use strict';
var HS={};
HS.base=g.HS_BASE||'/assets/design-lib/chart-maker/';
HS.cdn='https://cdn.jsdelivr.net/npm/';
var FS=function(pkg,ver){return '@fontsource/'+pkg+'@'+ver+'/'};
/* 글꼴 — 모두 상업용 무료(SIL OFL 1.1). ppt: PPT 파일에 넣는 글꼴 이름 */
HS.FONTS=[
 {f:'Pretendard Variable',n:'프리텐다드',w:[300,400,500,600,700,800],g:'고딕',ppt:'Pretendard'},
 {f:'Noto Sans KR',n:'본고딕',w:[300,400,500,700,900],fs:FS('noto-sans-kr','5.3.2'),g:'고딕',ppt:'Noto Sans KR'},
 {f:'Gothic A1',n:'고딕 A1',w:[300,400,500,700,900],fs:FS('gothic-a1','5.3.1'),g:'고딕',ppt:'Gothic A1'},
 {f:'IBM Plex Sans KR',n:'IBM 플렉스 산스',w:[300,400,500,700],fs:FS('ibm-plex-sans-kr','5.3.1'),g:'고딕',ppt:'IBM Plex Sans KR'},
 {f:'Nanum Gothic',n:'나눔고딕',w:[400,700,800],fs:FS('nanum-gothic','5.3.1'),g:'고딕',ppt:'NanumGothic'},
 {f:'Gowun Dodum',n:'고운돋움',w:[400],fs:FS('gowun-dodum','5.3.1'),g:'고딕',ppt:'Gowun Dodum'},
 {f:'Sunflower',n:'해바라기',w:[300,500,700],fs:FS('sunflower','5.3.2'),g:'제목',ppt:'Sunflower'},
 {f:'Do Hyeon',n:'도현',w:[400],fs:FS('do-hyeon','5.3.1'),g:'제목',ppt:'Do Hyeon'},
 {f:'Jua',n:'주아',w:[400],fs:FS('jua','5.3.1'),g:'제목',ppt:'Jua'},
 {f:'Black Han Sans',n:'검은고딕',w:[400],fs:FS('black-han-sans','5.3.1'),g:'제목',ppt:'Black Han Sans'},
 {f:'Gasoek One',n:'가석 원',w:[400],fs:FS('gasoek-one','5.3.1'),g:'제목',ppt:'Gasoek One'},
 {f:'Dongle',n:'동글',w:[300,400,700],fs:FS('dongle','5.3.1'),g:'제목',ppt:'Dongle'},
 {f:'Orbit',n:'오르빗',w:[400],fs:FS('orbit','5.3.1'),g:'제목',ppt:'Orbit'},
 {f:'Gugi',n:'구기',w:[400],fs:FS('gugi','5.3.1'),g:'제목',ppt:'Gugi'},
 {f:'Hahmlet',n:'함렛',w:[300,400,500,600,700],fs:FS('hahmlet','5.3.1'),g:'명조',ppt:'Hahmlet'},
 {f:'Nanum Myeongjo',n:'나눔명조',w:[400,700,800],fs:FS('nanum-myeongjo','5.3.1'),g:'명조',ppt:'NanumMyeongjo'},
 {f:'Noto Serif KR',n:'본명조',w:[400,500,700,900],fs:FS('noto-serif-kr','5.3.2'),g:'명조',ppt:'Noto Serif KR'},
 {f:'Gowun Batang',n:'고운바탕',w:[400,700],fs:FS('gowun-batang','5.3.1'),g:'명조',ppt:'Gowun Batang'},
 {f:'Song Myung',n:'송명',w:[400],fs:FS('song-myung','5.3.2'),g:'명조',ppt:'Song Myung'},
 {f:'Gaegu',n:'개구',w:[300,400,700],fs:FS('gaegu','5.3.1'),g:'손글씨',ppt:'Gaegu'},
 {f:'Nanum Pen Script',n:'나눔손글씨 펜',w:[400],fs:FS('nanum-pen-script','5.3.1'),g:'손글씨',ppt:'Nanum Pen'},
 {f:'Yeon Sung',n:'연성',w:[400],fs:FS('yeon-sung','5.3.1'),g:'손글씨',ppt:'Yeon Sung'}
];
var FMAP={};HS.FONTS.forEach(function(x){FMAP[x.f]=x});
HS.fontInfo=function(f){return FMAP[f]||null};
HS.nearestW=function(f,w){var x=FMAP[f],ws=x?x.w:[400,700],b=ws[0];w=+w||400;ws.forEach(function(v){if(Math.abs(v-w)<Math.abs(b-w))b=v});return b};
var FB=",'Pretendard Variable',Pretendard,'Apple SD Gothic Neo','Malgun Gothic',sans-serif";
HS.css=function(f){return '"'+f+'"'+FB};
var cssDone={};
function addCss(href){if(cssDone[href])return cssDone[href];cssDone[href]=new Promise(function(res){var l=document.createElement('link');l.rel='stylesheet';l.href=href;l.onload=l.onerror=function(){res()};document.head.appendChild(l);setTimeout(res,6000)});return cssDone[href]}
var loaded={};
HS.ensureFonts=function(list){var ps=[];
 (list||[]).forEach(function(x){if(!x||!x.f)return;var fi=FMAP[x.f];var w=HS.nearestW(x.f,x.w),t=(x.t||'가')+'0123456789%';
  var p=(fi&&fi.fs)?addCss(HS.cdn+fi.fs+(w===400?'index':w)+'.css'):Promise.resolve();
  ps.push(p.then(function(){var spec=w+' 40px "'+x.f+'"',key=spec+'|'+t;if(loaded[key])return loaded[key];
   loaded[key]=Promise.race([document.fonts.load(spec,t).catch(function(){}),new Promise(function(r){setTimeout(r,5000)})]);return loaded[key]}))});
 return Promise.all(ps)};
HS.fontsOf=function(scene){var o=[];scene.els.forEach(function(e){if(e.k==='text')e.lines.forEach(function(L){o.push({f:e.f,w:e.wt,t:L.t})});else if(e.k==='ext'&&e.fontList)o=o.concat(e.fontList)});return o};
/* 바깥 그래프(ECharts 등) 요소 준비: 글꼴이 준비된 뒤 그려 둬요 */
HS.prepareExt=function(scene,scale){return Promise.all(scene.els.filter(function(e){return e.k==='ext'&&e.prepare}).map(function(e){return e.prepare(scale)}))};

/* ---------- 색 ---------- */
HS.rgb=function(h){h=String(h).replace('#','');if(h.length===3)h=h.split('').map(function(c){return c+c}).join('');return [0,2,4].map(function(i){return parseInt(h.substr(i,2),16)})};
HS.mix=function(a,b,t){var x=HS.rgb(a),y=HS.rgb(b);return '#'+x.map(function(v,i){return Math.round(v+(y[i]-v)*t).toString(16).padStart(2,'0')}).join('').toUpperCase()};
HS.lum=function(h){var c=HS.rgb(h).map(function(v){v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*c[0]+.7152*c[1]+.0722*c[2]};
HS.rgba=function(h,a){var c=HS.rgb(h);return 'rgba('+c[0]+','+c[1]+','+c[2]+','+a+')'};
/* 채도 낮추기: k(0~1)만큼 채도를 곱하고 dl만큼 밝기를 더해요 (배경·빛 번짐용) */
HS.desat=function(h,k,dl){var c=HS.rgb(h).map(function(v){return v/255});var mx=Math.max.apply(null,c),mn=Math.min.apply(null,c),l=(mx+mn)/2,s=0,hu=0,d=mx-mn;
 if(d){s=l>.5?d/(2-mx-mn):d/(mx+mn);hu=mx===c[0]?((c[1]-c[2])/d+(c[1]<c[2]?6:0)):mx===c[1]?((c[2]-c[0])/d+2):((c[0]-c[1])/d+4);hu/=6}
 s=Math.max(0,Math.min(1,s*(k==null?.8:k)));l=Math.max(0,Math.min(1,l+(dl||0)));function f(p,q,t){if(t<0)t+=1;if(t>1)t-=1;if(t<1/6)return p+(q-p)*6*t;if(t<1/2)return q;if(t<2/3)return p+(q-p)*(2/3-t)*6;return p}
 var q=l<.5?l*(1+s):l+s-l*s,p2=2*l-q;var o=s?[f(p2,q,hu+1/3),f(p2,q,hu),f(p2,q,hu-1/3)]:[l,l,l];return '#'+o.map(function(v){return Math.round(v*255).toString(16).padStart(2,'0')}).join('').toUpperCase()};
HS.contrast=function(a,b){var x=HS.lum(a),y=HS.lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
HS.onCol=function(h,dark,light){dark=dark||'#1B1E3A';light=light||'#FFFFFF';return HS.contrast(h,light)>=HS.contrast(h,dark)*0.78?light:dark};

/* ---------- 글자 재기·줄바꿈·맞추기 ---------- */
var mc=null;function mctx(){if(!mc){mc=document.createElement('canvas').getContext('2d')}return mc}
function fontStr(size,f,w){return HS.nearestW(f,w)+' '+size+'px '+HS.css(f)}
HS.fontStr=fontStr;
HS.measure=function(t,size,f,w,ls){var c=mctx();c.font=fontStr(size,f,w);var m=c.measureText(t).width;return m+(ls?ls*size*Math.max(0,[...t].length-1):0)};
/* 표시: *강조색*  [형광펜] */
function parseMarks(src){var plain='',st=[],acc=false,hl=false;for(var i=0;i<src.length;i++){var ch=src[i];if(ch==='*'){acc=!acc;continue}if(ch==='['){hl=true;continue}if(ch===']'&&hl){hl=false;continue}plain+=ch;st.push((acc?1:0)|(hl?2:0))}return {t:plain,st:st}}
HS.plain=function(s){return parseMarks(String(s)).t};
function wrapPlain(t,maxW,size,f,w,ls){var out=[];String(t).split('\n').forEach(function(par){
  var toks=par.split(/( )/).filter(function(x){return x!==''});var line='';
  toks.forEach(function(tok){var cand=line+tok;if(!line||HS.measure(cand.replace(/ +$/,''),size,f,w,ls)<=maxW){line=cand;return}
   out.push(line.replace(/ +$/,''));line=tok===' '?'':tok;
   while(line&&HS.measure(line,size,f,w,ls)>maxW){var k=line.length-1;while(k>1&&HS.measure(line.slice(0,k),size,f,w,ls)>maxW)k--;out.push(line.slice(0,k));line=line.slice(k)}});
  if(line.replace(/ +$/,'')!==''||!out.length||par==='')out.push(line.replace(/ +$/,''))});return out}
/* 한 줄에 1~2글자만 남는 줄(외톨이)을 피하려고 폭을 조금씩 줄여 다시 나눠 봐요 */
function wrapNice(t,maxW,size,f,w,ls){var L=wrapPlain(t,maxW,size,f,w,ls);if(L.length<2)return L;var last=L[L.length-1];if(last.replace(/\s/g,'').length>3)return L;
 for(var k=0.96;k>0.7;k-=0.04){var L2=wrapPlain(t,maxW*k,size,f,w,ls);if(L2.length>L.length)break;if(L2[L2.length-1].replace(/\s/g,'').length>3)return L2}return L}
/* spec: {t,x,y,w,h,size,min,f,wt,c,ac(강조색),hl(형광펜색),align,valign,lh,ls,max(최대 줄),role,nice} */
HS.text=function(sp){var m=parseMarks(String(sp.t==null?'':sp.t));var size=sp.size,min=sp.min||Math.min(size,Math.max(10,Math.round(size*0.55))),lh=sp.lh||1.3,ls=sp.ls||0,res;
 for(;;){var lines=(sp.nice===false?wrapPlain:wrapNice)(m.t,sp.w,size,sp.f,sp.wt,ls);var H=lines.length*size*lh;var ok=(sp.h==null||H<=sp.h+0.5)&&(!sp.max||lines.length<=sp.max);
  var wmax=0;lines.forEach(function(l){wmax=Math.max(wmax,HS.measure(l,size,sp.f,sp.wt,ls))});if(wmax>sp.w+0.5)ok=false;
  res={lines:lines,size:size,H:H,ok:ok,wmax:wmax};if(ok||size<=min)break;size=Math.max(min,size-Math.max(1,Math.round(size*0.04)))}
 var e={k:'text',role:sp.role||'text',x:sp.x,y:sp.y,w:sp.w,h:sp.h==null?res.H:sp.h,size:res.size,f:sp.f,wt:HS.nearestW(sp.f,sp.wt||400),c:sp.c||'#1B1E3A',align:sp.align||'left',ls:ls,lh:lh,op:sp.op,over:!res.ok,sh:sp.sh,nm:sp.nm,src:sp.t,stroke:sp.stroke,grp:sp.grp,inPlot:sp.inPlot};
 var vy=sp.valign==='middle'?(e.h-res.H)/2:sp.valign==='bottom'?(e.h-res.H):0;if(sp.h==null)vy=0;
 var ci=0;var plain=m.t;e.lines=res.lines.map(function(t,i){
  /* 줄 글자의 원문 위치를 찾아 강조 표시를 잘라 붙여요 */
  var start=plain.indexOf(t,ci);if(start<0)start=ci;ci=start+t.length;var runs=[],cur=null;
  for(var j=0;j<t.length;j++){var s=m.st[start+j]||0;if(!cur||cur.s!==s){cur={t:'',s:s};runs.push(cur)}cur.t+=t[j]}
  var lw=HS.measure(t,res.size,sp.f,e.wt,ls);var lx=e.align==='center'?(e.w-lw)/2:e.align==='right'?e.w-lw:0;
  return {t:t,x:e.x+lx,y:e.y+vy+i*res.size*lh,w:lw,h:res.size*lh,runs:runs.map(function(r){return {t:r.t,c:(r.s&1)?(sp.ac||e.c):null,hl:(r.s&2)?(sp.hl||'rgba(255,214,90,.55)'):null}})}});
 e.tw=res.wmax;e.th=res.H;e.ty=e.y+vy;return e};
/* 글자 줄의 실제 사각형 (검사용: 글꼴 크기 높이) */
HS.lineBoxes=function(e){return e.lines.filter(function(L){return L.t.trim()}).map(function(L){var top=L.y+(L.h-e.size)/2;return {x:L.x,y:top,w:L.w,h:e.size}})};

/* ---------- 그림 자료 ---------- */
HS.lib=null;var libP=null;
HS.loadLib=function(){if(HS.lib)return Promise.resolve(HS.lib);if(libP)return libP;libP=Promise.all(['patterns.json','icons.json','library.json'].map(function(f){return fetch(HS.base+f).then(function(r){return r.json()}).catch(function(){return {}})})).then(function(a){HS.lib={pat:a[0],ic:a[1],e:a[2]};return HS.lib});return libP};
HS.emojiURL=function(id){return HS.base+'e3/'+id+'.webp'};
HS.peepURL=function(id){return HS.base+'peeps/'+id+'.svg'};
HS.iconSVG=function(id,color,sw,px){var inner=(HS.lib&&HS.lib.ic&&HS.lib.ic[id])||'';px=px||96;return '<svg xmlns="http://www.w3.org/2000/svg" width="'+px+'" height="'+px+'" viewBox="0 0 24 24" color="'+color+'" fill="none" stroke="'+color+'" stroke-width="'+(sw||1.8)+'" stroke-linecap="round" stroke-linejoin="round">'+inner+'</svg>'};
HS.iconURL=function(id,color,sw){return 'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(HS.iconSVG(id,color,sw,192))};
/* 3D 그림의 실제 그림 범위(투명 여백 제외, 0~1) */
HS.bb=function(kind,id){var L=HS.lib&&HS.lib.e;if(kind==='e'&&L&&L.bb&&L.bb[id])return L.bb[id];if(kind==='pe'&&L&&L.pbb&&L.pbb[id])return L.pbb[id];if(kind==='i')return [0.08,0.08,0.92,0.92];return [0.04,0.04,0.96,0.96]};
HS.img=function(kind,id,x,y,w,h,o){o=o||{};var src=kind==='e'?HS.emojiURL(id):kind==='pe'?HS.peepURL(id):kind==='i'?HS.iconURL(id,o.c||'#333',o.sw):id;
 return Object.assign({k:'img',kind:kind,id:id,src:src,x:x,y:y,w:w,h:h==null?w:h,bb:HS.bb(kind,id),role:kind==='photo'?'photo':'art'},o)};

/* ---------- 배경 ---------- */
var imgCache={};
HS.loadImg=function(src){if(imgCache[src])return imgCache[src];imgCache[src]=new Promise(function(res){var im=new Image();im.crossOrigin='anonymous';im.onload=function(){res(im)};im.onerror=function(){res(null)};im.src=src});return imgCache[src]};
var grainTile=null;
function grain(){if(grainTile)return grainTile;var c=document.createElement('canvas');c.width=c.height=256;var x=c.getContext('2d'),d=x.createImageData(256,256),s=12345;
 for(var i=0;i<d.data.length;i+=4){s=(s*1103515245+12345)&0x7fffffff;var v=(s>>16)&255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);grainTile=c;return c}
function linGrad(x,spec,X,Y,W,H){var a=(spec.a==null?180:spec.a)*Math.PI/180,dx=Math.sin(a),dy=-Math.cos(a),L=Math.abs(W*dx)+Math.abs(H*dy),gr=x.createLinearGradient(X+W/2-dx*L/2,Y+H/2-dy*L/2,X+W/2+dx*L/2,Y+H/2+dy*L/2);spec.s.forEach(function(s){gr.addColorStop(s[0],s[1])});return gr}
function glowColorEnd(c){var m=String(c).match(/^#([0-9a-f]{6})/i);if(m)return '#'+m[1]+'00';var r=String(c).match(/^rgba?\(([^)]+)\)/);if(r){var p=r[1].split(',');return 'rgba('+p[0]+','+p[1]+','+p[2]+',0)'}return 'rgba(255,255,255,0)'}
/* spec: {c, lg:{a,s}, gl:[[fx,fy,fr,color]], pt:{n,c,o,s}, gr:0~1} */
HS.drawBg=function(x,spec,W,H){x.fillStyle=spec.c||'#ffffff';x.fillRect(0,0,W,H);
 if(spec.lg){x.fillStyle=linGrad(x,spec.lg,0,0,W,H);x.fillRect(0,0,W,H)}
 (spec.gl||[]).forEach(function(gl){var cx=gl[0]*W,cy=gl[1]*H,r=gl[2]*Math.max(W,H),rg=x.createRadialGradient(cx,cy,0,cx,cy,r);rg.addColorStop(0,gl[3]);rg.addColorStop(1,glowColorEnd(gl[3]));x.fillStyle=rg;x.fillRect(0,0,W,H)});
 var pr=Promise.resolve();
 if(spec.pt&&HS.lib&&HS.lib.pat&&HS.lib.pat[spec.pt.n]){var svg=HS.lib.pat[spec.pt.n].replace(/\{C\}/g,spec.pt.c||'#000').replace(/\{O\}/g,'1');
  pr=HS.loadImg('data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg)).then(function(im){if(!im)return;var s=spec.pt.s||1,tw=Math.max(1,Math.round(im.width*s)),th=Math.max(1,Math.round(im.height*s));var t=document.createElement('canvas');t.width=tw;t.height=th;t.getContext('2d').drawImage(im,0,0,tw,th);
   x.save();x.globalAlpha=spec.pt.o==null?0.06:spec.pt.o;x.fillStyle=x.createPattern(t,'repeat');x.fillRect(0,0,W,H);x.restore()})}
 return pr.then(function(){if(spec.gr){x.save();x.globalAlpha=spec.gr;x.globalCompositeOperation='overlay';x.fillStyle=x.createPattern(grain(),'repeat');x.fillRect(0,0,W,H);x.restore()}})};

/* ---------- 장면 그리기 (캔버스) ---------- */
function rrPath(x,X,Y,W,H,r){var rs=Array.isArray(r)?r:[r,r,r,r];rs=rs.map(function(v){return Math.max(0,Math.min(v||0,W/2,H/2))});x.beginPath();x.moveTo(X+rs[0],Y);x.lineTo(X+W-rs[1],Y);x.arcTo(X+W,Y,X+W,Y+rs[1],rs[1]);x.lineTo(X+W,Y+H-rs[2]);x.arcTo(X+W,Y+H,X+W-rs[2],Y+H,rs[2]);x.lineTo(X+rs[3],Y+H);x.arcTo(X,Y+H,X,Y+H-rs[3],rs[3]);x.lineTo(X,Y+rs[0]);x.arcTo(X,Y,X+rs[0],Y,rs[0]);x.closePath()}
HS.rrPath=rrPath;
function archPath(x,X,Y,W,H,rb){var r=W/2;x.beginPath();x.moveTo(X,Y+r);x.arc(X+r,Y+r,r,Math.PI,0);x.lineTo(X+W,Y+H-rb);x.quadraticCurveTo(X+W,Y+H,X+W-rb,Y+H);x.lineTo(X+rb,Y+H);x.quadraticCurveTo(X,Y+H,X,Y+H-rb);x.closePath()}
function clipShape(x,e){var c=e.clip;if(!c)return;if(c.t==='circle'){x.beginPath();x.ellipse(e.x+e.w/2,e.y+e.h/2,e.w/2,e.h/2,0,0,Math.PI*2)}else if(c.t==='arch')archPath(x,e.x,e.y,e.w,e.h,c.r||24);else rrPath(x,e.x,e.y,e.w,e.h,c.r||0);x.clip()}
function shadowOn(x,sh){if(!sh)return;x.shadowColor=sh[2]||'rgba(30,34,90,.16)';x.shadowBlur=sh[0]||20;x.shadowOffsetY=sh[1]||8;x.shadowOffsetX=sh[3]||0}
HS.preload=function(scene){var ps=[];scene.els.forEach(function(e){if(e.k==='img'&&e.src)ps.push(HS.loadImg(e.src))});return Promise.all(ps)};
HS.draw=function(cv,scene,opt){opt=opt||{};var W=scene.W,H=scene.H;var x=cv.getContext('2d');var k=cv.width/W;x.setTransform(k,0,0,k,0,0);x.clearRect(0,0,W,H);
 var p=Promise.all([HS.loadLib(),HS.preload(scene),HS.ensureFonts(HS.fontsOf(scene))]).then(function(){
  return HS.prepareExt(scene,k)}).then(function(){if(opt.transparent)x.clearRect(0,0,W,H);else return HS.drawBg(x,scene.bg||{c:'#fff'},W,H)}).then(function(){
  var imgs=scene.els.map(function(e){return e.k==='img'?HS.loadImg(e.src):null});return Promise.all(imgs)}).then(function(imgs){
  scene.els.forEach(function(e,i){if(e.hide)return;x.save();x.globalAlpha=e.op==null?1:e.op;drawEl(x,e,imgs[i],opt);x.restore()});return cv});
 return p};
function fillOf(x,e){if(e.grad){var gr=e.grad;if(gr.r){var rg=x.createRadialGradient(e.x+e.w*gr.cx,e.y+e.h*gr.cy,0,e.x+e.w*gr.cx,e.y+e.h*gr.cy,Math.max(e.w,e.h)*gr.r);gr.s.forEach(function(s){rg.addColorStop(s[0],s[1])});return rg}return linGrad(x,gr,e.x,e.y,e.w,e.h)}return e.fill}
function drawEl(x,e,im,opt){
 if(e.k==='rect'){shadowOn(x,e.sh);if(e.fill||e.grad){x.fillStyle=fillOf(x,e);rrPath(x,e.x,e.y,e.w,e.h,e.r||0);x.fill()}x.shadowColor='transparent';
  if(e.st){x.strokeStyle=e.st;x.lineWidth=e.sw||1;if(e.da)x.setLineDash(e.da);rrPath(x,e.x+(e.sw||1)/2*(e.ins?1:0),e.y+(e.sw||1)/2*(e.ins?1:0),e.w-(e.ins?(e.sw||1):0),e.h-(e.ins?(e.sw||1):0),e.r||0);x.stroke()}}
 else if(e.k==='ell'){shadowOn(x,e.sh);x.beginPath();x.ellipse(e.cx,e.cy,e.rx,e.ry==null?e.rx:e.ry,0,0,Math.PI*2);if(e.fill||e.grad){x.fillStyle=e.grad?fillOf(x,{x:e.cx-e.rx,y:e.cy-(e.ry||e.rx),w:e.rx*2,h:(e.ry||e.rx)*2,grad:e.grad}):e.fill;x.fill()}x.shadowColor='transparent';if(e.st){x.strokeStyle=e.st;x.lineWidth=e.sw||1;if(e.da)x.setLineDash(e.da);x.stroke()}}
 else if(e.k==='path'){var P=new Path2D(e.d);if(e.dy||e.dx)x.translate(e.dx||0,e.dy||0);shadowOn(x,e.sh);if(e.fill||e.grad){x.fillStyle=e.grad?fillOf(x,{x:e.bx||0,y:e.by||0,w:e.bw||100,h:e.bh||100,grad:e.grad}):e.fill;x.fill(P)}x.shadowColor='transparent';if(e.st){x.strokeStyle=e.st;x.lineWidth=e.sw||1;x.lineCap=e.cap||'round';x.lineJoin='round';if(e.da)x.setLineDash(e.da);x.stroke(P)}}
 else if(e.k==='img'){if(!im){if(e.kind==='photo')return;return}
  var iw=im.naturalWidth||im.width,ih=im.naturalHeight||im.height;
  if(e.clip){x.save();clipShape(x,e)}
  if(e.fit==='cover'){var sc=Math.max(e.w/iw,e.h/ih),sw=e.w/sc,shh=e.h/sc,ox=(e.ox==null?.5:e.ox),oy=(e.oy==null?.5:e.oy);x.drawImage(im,(iw-sw)*ox,(ih-shh)*oy,sw,shh,e.x,e.y,e.w,e.h)}
  else{shadowOn(x,e.sh);if(e.flip){x.translate(e.x+e.w,e.y);x.scale(-1,1);x.drawImage(im,0,0,e.w,e.h)}else x.drawImage(im,e.x,e.y,e.w,e.h)}
  if(e.clip)x.restore()}
 else if(e.k==='ext'){if(e._cv)x.drawImage(e._cv,e.x,e.y,e.w,e.h)}
 else if(e.k==='slot'){x.save();x.fillStyle=e.grad?fillOf(x,e):(e.fill||'rgba(255,255,255,.6)');if(e.clip&&e.clip.t==='circle'){x.beginPath();x.ellipse(e.x+e.w/2,e.y+e.h/2,e.w/2,e.h/2,0,0,Math.PI*2)}else if(e.clip&&e.clip.t==='arch')archPath(x,e.x,e.y,e.w,e.h,e.clip.r||24);else rrPath(x,e.x,e.y,e.w,e.h,(e.clip&&e.clip.r)||0);x.fill();
  if(e.st){x.strokeStyle=e.st;x.lineWidth=e.sw||2;x.setLineDash(e.da||[10,8]);x.stroke()}x.restore();
  if(!opt.noHint){var s=Math.min(e.w,e.h);var ic=Math.max(28,Math.min(72,s*0.2));var hc=e.hc||'#7A7FB0';
   var cyh=e.hintBottom?e.y+e.h-ic*1.9:e.y+e.h/2;if(e.hintBottom)ic*=0.7;var cimg=imgCacheSync['ph|'+hc];if(!cimg){HS.loadImg(HS.iconURL('photo-plus',hc,1.5)).then(function(i){imgCacheSync['ph|'+hc]=i})}else if(!e.hintBottom)x.drawImage(cimg,e.x+e.w/2-ic/2,cyh-ic*0.85,ic,ic);
   var fs=Math.max(14,Math.min(26,s*0.075));x.fillStyle=hc;x.font=fontStr(fs,'Pretendard Variable',500);x.textAlign='center';x.textBaseline='top';var lab=e.label||'사진 넣기';if(x.measureText(lab).width<e.w-24)x.fillText(lab,e.x+e.w/2,cyh+ic*0.35)}}
 else if(e.k==='text'){x.font=fontStr(e.size,e.f,e.wt);x.textBaseline='alphabetic';if('letterSpacing' in x)x.letterSpacing=(e.ls*e.size)+'px';shadowOn(x,e.sh);
  var mt=x.measureText('가Hg');var asc=mt.fontBoundingBoxAscent||e.size*0.88,des=mt.fontBoundingBoxDescent||e.size*0.24;
  e.lines.forEach(function(L){var base=L.y+(L.h-(asc+des))/2+asc;var cx=L.x;
   L.runs.forEach(function(r){var rw=HS.measure(r.t,e.size,e.f,e.wt,e.ls);if(r.hl){x.save();x.shadowColor='transparent';x.fillStyle=r.hl;x.fillRect(cx-3,base-e.size*0.32,rw+6,e.size*0.4);x.restore()}
    if(e.stroke){x.save();x.shadowColor='transparent';x.strokeStyle=e.stroke[0];x.lineWidth=e.stroke[1];x.lineJoin='round';x.strokeText(r.t,cx,base);x.restore()}
    x.fillStyle=r.c||e.c;x.fillText(r.t,cx,base);cx+=rw+(e.ls?e.ls*e.size:0)})})}}
var imgCacheSync={};
HS.warm=function(){return HS.loadLib().then(function(){return HS.loadImg(HS.iconURL('photo-plus','#7A7FB0',1.5)).then(function(i){imgCacheSync['ph|#7A7FB0']=i})})};
HS.warmHint=function(hc){if(imgCacheSync['ph|'+hc])return Promise.resolve();return HS.loadImg(HS.iconURL('photo-plus',hc,1.5)).then(function(i){imgCacheSync['ph|'+hc]=i})};

/* ---------- SVG로 바꾸기 ---------- */
function xe(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')}
function n2(v){return Math.round(v*100)/100}
function rrD(X,Y,W,H,r){var rs=Array.isArray(r)?r:[r,r,r,r];rs=rs.map(function(v){return Math.max(0,Math.min(v||0,W/2,H/2))});
 return 'M'+n2(X+rs[0])+' '+n2(Y)+'H'+n2(X+W-rs[1])+(rs[1]?'A'+n2(rs[1])+' '+n2(rs[1])+' 0 0 1 '+n2(X+W)+' '+n2(Y+rs[1]):'')+'V'+n2(Y+H-rs[2])+(rs[2]?'A'+n2(rs[2])+' '+n2(rs[2])+' 0 0 1 '+n2(X+W-rs[2])+' '+n2(Y+H):'')+'H'+n2(X+rs[3])+(rs[3]?'A'+n2(rs[3])+' '+n2(rs[3])+' 0 0 1 '+n2(X)+' '+n2(Y+H-rs[3]):'')+'V'+n2(Y+rs[0])+(rs[0]?'A'+n2(rs[0])+' '+n2(rs[0])+' 0 0 1 '+n2(X+rs[0])+' '+n2(Y):'')+'Z'}
function archD(X,Y,W,H,rb){var r=W/2;return 'M'+n2(X)+' '+n2(Y+r)+'A'+n2(r)+' '+n2(r)+' 0 0 1 '+n2(X+W)+' '+n2(Y+r)+'V'+n2(Y+H-rb)+'Q'+n2(X+W)+' '+n2(Y+H)+' '+n2(X+W-rb)+' '+n2(Y+H)+'H'+n2(X+rb)+'Q'+n2(X)+' '+n2(Y+H)+' '+n2(X)+' '+n2(Y+H-rb)+'Z'}
function toDataURL(src){if(/^data:/.test(src))return Promise.resolve(src);return fetch(src).then(function(r){return r.blob()}).then(function(b){return new Promise(function(res){
  /* WebP는 일부 프로그램에서 안 열려 PNG로 바꿔 넣어요 */
  var u=URL.createObjectURL(b);var im=new Image();im.onload=function(){var c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;c.getContext('2d').drawImage(im,0,0);URL.revokeObjectURL(u);res(c.toDataURL('image/png'))};im.onerror=function(){res(src)};im.src=u})}).catch(function(){return src})}
HS.toDataURL=toDataURL;
HS.toSVG=function(scene,opt){opt=opt||{};var W=scene.W,H=scene.H,defs=[],body=[],gid=0,fonts={};
 function gradDef(spec,box){var id='g'+(gid++);if(spec.r){defs.push('<radialGradient id="'+id+'" gradientUnits="userSpaceOnUse" cx="'+n2(box.x+box.w*spec.cx)+'" cy="'+n2(box.y+box.h*spec.cy)+'" r="'+n2(Math.max(box.w,box.h)*spec.r)+'">'+spec.s.map(function(s){return '<stop offset="'+s[0]+'" stop-color="'+s[1]+'"/>'}).join('')+'</radialGradient>');return 'url(#'+id+')'}
  var a=(spec.a==null?180:spec.a)*Math.PI/180,dx=Math.sin(a),dy=-Math.cos(a),L=Math.abs(box.w*dx)+Math.abs(box.h*dy);
  defs.push('<linearGradient id="'+id+'" gradientUnits="userSpaceOnUse" x1="'+n2(box.x+box.w/2-dx*L/2)+'" y1="'+n2(box.y+box.h/2-dy*L/2)+'" x2="'+n2(box.x+box.w/2+dx*L/2)+'" y2="'+n2(box.y+box.h/2+dy*L/2)+'">'+spec.s.map(function(s){return '<stop offset="'+s[0]+'" stop-color="'+s[1]+'"/>'}).join('')+'</linearGradient>');return 'url(#'+id+')'}
 function shadowDef(sh){if(!sh)return '';var id='s'+(gid++);defs.push('<filter id="'+id+'" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="'+(sh[3]||0)+'" dy="'+(sh[1]||8)+'" stdDeviation="'+n2((sh[0]||20)/2)+'" flood-color="'+(sh[2]||'rgba(30,34,90,.16)')+'"/></filter>');return ' filter="url(#'+id+')"'}
 function op(e){return e.op!=null&&e.op<1?' opacity="'+e.op+'"':''}
 return HS.loadLib().then(function(){var bg=scene.bg||{c:'#fff'};
  if(!opt.transparent){body.push('<rect width="'+W+'" height="'+H+'" fill="'+(bg.c||'#fff')+'"/>');
   if(bg.lg)body.push('<rect width="'+W+'" height="'+H+'" fill="'+gradDef(bg.lg,{x:0,y:0,w:W,h:H})+'"/>');
   (bg.gl||[]).forEach(function(gl){var id='g'+(gid++);defs.push('<radialGradient id="'+id+'" gradientUnits="userSpaceOnUse" cx="'+n2(gl[0]*W)+'" cy="'+n2(gl[1]*H)+'" r="'+n2(gl[2]*Math.max(W,H))+'"><stop offset="0" stop-color="'+gl[3]+'"/><stop offset="1" stop-color="'+glowColorEnd(gl[3])+'"/></radialGradient>');body.push('<rect width="'+W+'" height="'+H+'" fill="url(#'+id+')"/>')});
   if(bg.pt&&HS.lib.pat[bg.pt.n]){var svg=HS.lib.pat[bg.pt.n].replace(/\{C\}/g,bg.pt.c||'#000').replace(/\{O\}/g,'1');var mw=svg.match(/width="([\d.]+)"/),mh=svg.match(/height="([\d.]+)"/);var pw=(mw?+mw[1]:100)*(bg.pt.s||1),ph=(mh?+mh[1]:100)*(bg.pt.s||1);var id='p'+(gid++);
    defs.push('<pattern id="'+id+'" patternUnits="userSpaceOnUse" width="'+n2(pw)+'" height="'+n2(ph)+'"><image width="'+n2(pw)+'" height="'+n2(ph)+'" href="data:image/svg+xml;base64,'+btoa(unescape(encodeURIComponent(svg)))+'"/></pattern>');body.push('<rect width="'+W+'" height="'+H+'" fill="url(#'+id+')" opacity="'+(bg.pt.o==null?0.06:bg.pt.o)+'"/>')}}
  var jobs=scene.els.map(function(e){return e.k==='img'&&e.src?toDataURL(e.src):(e.k==='ext'&&e.svg?e.svg().catch(function(){return null}):Promise.resolve(null))});
  return Promise.all(jobs)}).then(function(datas){
  scene.els.forEach(function(e,i){if(e.hide)return;
   if(e.k==='rect'){var f=e.grad?gradDef(e.grad,e):(e.fill||'none');body.push('<path d="'+rrD(e.x,e.y,e.w,e.h,e.r||0)+'" fill="'+f+'"'+(e.st?' stroke="'+e.st+'" stroke-width="'+(e.sw||1)+'"'+(e.da?' stroke-dasharray="'+e.da.join(' ')+'"':''):'')+op(e)+shadowDef(e.sh)+'/>')}
   else if(e.k==='ell'){var ry=e.ry==null?e.rx:e.ry;var f2=e.grad?gradDef(e.grad,{x:e.cx-e.rx,y:e.cy-ry,w:e.rx*2,h:ry*2}):(e.fill||'none');body.push('<ellipse cx="'+n2(e.cx)+'" cy="'+n2(e.cy)+'" rx="'+n2(e.rx)+'" ry="'+n2(ry)+'" fill="'+f2+'"'+(e.st?' stroke="'+e.st+'" stroke-width="'+(e.sw||1)+'"'+(e.da?' stroke-dasharray="'+e.da.join(' ')+'"':''):'')+op(e)+shadowDef(e.sh)+'/>')}
   else if(e.k==='path'){var f3=e.grad?gradDef(e.grad,{x:e.bx||0,y:e.by||0,w:e.bw||100,h:e.bh||100}):(e.fill||'none');body.push('<path'+(e.dy||e.dx?' transform="translate('+(e.dx||0)+' '+(e.dy||0)+')"':'')+' d="'+e.d+'" fill="'+f3+'"'+(e.st?' stroke="'+e.st+'" stroke-width="'+(e.sw||1)+'" stroke-linecap="'+(e.cap||'round')+'" stroke-linejoin="round"'+(e.da?' stroke-dasharray="'+e.da.join(' ')+'"':''):'')+op(e)+shadowDef(e.sh)+'/>')}
   else if(e.k==='img'&&datas[i]){var cp='';if(e.clip){var id='c'+(gid++);var d=e.clip.t==='circle'?'<ellipse cx="'+n2(e.x+e.w/2)+'" cy="'+n2(e.y+e.h/2)+'" rx="'+n2(e.w/2)+'" ry="'+n2(e.h/2)+'"/>':'<path d="'+(e.clip.t==='arch'?archD(e.x,e.y,e.w,e.h,e.clip.r||24):rrD(e.x,e.y,e.w,e.h,e.clip.r||0))+'"/>';defs.push('<clipPath id="'+id+'">'+d+'</clipPath>');cp=' clip-path="url(#'+id+')"'}
    var tr=e.flip?' transform="translate('+n2(2*e.x+e.w)+' 0) scale(-1 1)"':'';
    body.push('<g'+cp+op(e)+'><image x="'+n2(e.x)+'" y="'+n2(e.y)+'" width="'+n2(e.w)+'" height="'+n2(e.h)+'" preserveAspectRatio="'+(e.fit==='cover'?'xMidYMid slice':'xMidYMid meet')+'" href="'+datas[i]+'"'+tr+shadowDef(e.sh)+'/></g>')}
   else if(e.k==='ext'&&datas[i]){var sv=String(datas[i]).replace(/^<\?xml[^>]*>\s*/,'');sv=sv.replace(/<svg\b/,'<svg x="'+n2(e.x)+'" y="'+n2(e.y)+'"');body.push(sv);(e.fontList||[]).forEach(function(f){fonts[f.f]=fonts[f.f]||{};fonts[f.f][HS.nearestW(f.f,f.w)]=1})}
   else if(e.k==='text'){fonts[e.f]=fonts[e.f]||{};fonts[e.f][e.wt]=1;var asc=e.size*0.88,des=e.size*0.24;
    var out='<g'+op(e)+shadowDef(e.sh)+'>';e.lines.forEach(function(L){var base=L.y+(L.h-(asc+des))/2+asc;var cx=L.x;var spans='';
     L.runs.forEach(function(r){var rw=HS.measure(r.t,e.size,e.f,e.wt,e.ls);if(r.hl)out+='<rect x="'+n2(cx-3)+'" y="'+n2(base-e.size*0.32)+'" width="'+n2(rw+6)+'" height="'+n2(e.size*0.4)+'" fill="'+r.hl+'"/>';spans+='<tspan'+(r.c?' fill="'+r.c+'"':'')+'>'+xe(r.t)+'</tspan>';cx+=rw+(e.ls?e.ls*e.size:0)});
     out+='<text x="'+n2(L.x)+'" y="'+n2(base)+'" font-family="'+xe(HS.css(e.f).replace(/"/g,"'"))+'" font-size="'+n2(e.size)+'" font-weight="'+e.wt+'" fill="'+e.c+'"'+(e.ls?' letter-spacing="'+n2(e.ls*e.size)+'"':'')+(e.stroke?' stroke="'+e.stroke[0]+'" stroke-width="'+e.stroke[1]+'" paint-order="stroke" stroke-linejoin="round"':'')+' xml:space="preserve">'+spans+'</text>'});
    body.push(out+'</g>')}});
  var imp=Object.keys(fonts).map(function(f){var fi=FMAP[f];if(!fi||!fi.fs)return '';return Object.keys(fonts[f]).map(function(w){return "@import url('"+HS.cdn+fi.fs+(+w===400?'index':w)+".css');"}).join('')}).join('');
  if(Object.keys(fonts).some(function(f){return f==='Pretendard Variable'}))imp+="@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css');";
  return '<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+'">'+(imp?'<style>'+imp+'</style>':'')+'<defs>'+defs.join('')+'</defs>'+body.join('')+'</svg>'})};

/* ---------- 장식 모양 (가는 선 그래픽) ---------- */
HS.deco={
 sparkle:function(cx,cy,r){return 'M'+n2(cx)+' '+n2(cy-r)+'Q'+n2(cx+r*0.16)+' '+n2(cy-r*0.16)+' '+n2(cx+r)+' '+n2(cy)+'Q'+n2(cx+r*0.16)+' '+n2(cy+r*0.16)+' '+n2(cx)+' '+n2(cy+r)+'Q'+n2(cx-r*0.16)+' '+n2(cy+r*0.16)+' '+n2(cx-r)+' '+n2(cy)+'Q'+n2(cx-r*0.16)+' '+n2(cy-r*0.16)+' '+n2(cx)+' '+n2(cy-r)+'Z'},
 wave:function(x,y,w,amp,n){var d='M'+n2(x)+' '+n2(y),seg=w/n;for(var i=0;i<n;i++){d+='Q'+n2(x+seg*i+seg/4)+' '+n2(y-(i%2?-amp:amp))+' '+n2(x+seg*i+seg/2)+' '+n2(y)+'T'+n2(x+seg*(i+1))+' '+n2(y)}return d},
 bracket:function(x,y,s,dir){/* dir: tl,tr,bl,br */var sx=dir[1]==='l'?1:-1,sy=dir[0]==='t'?1:-1;return 'M'+n2(x)+' '+n2(y+sy*s)+'V'+n2(y)+'H'+n2(x+sx*s)},
 plus:function(cx,cy,r){return 'M'+n2(cx-r)+' '+n2(cy)+'H'+n2(cx+r)+'M'+n2(cx)+' '+n2(cy-r)+'V'+n2(cy+r)},
 arc:function(cx,cy,r,a0,a1){var p0=[cx+r*Math.cos(a0),cy+r*Math.sin(a0)],p1=[cx+r*Math.cos(a1),cy+r*Math.sin(a1)];return 'M'+n2(p0[0])+' '+n2(p0[1])+'A'+n2(r)+' '+n2(r)+' 0 '+((a1-a0)%(Math.PI*2)>Math.PI?1:0)+' 1 '+n2(p1[0])+' '+n2(p1[1])},
 rr:rrD,arch:archD};

/* ---------- 자동 검사 (겹침·잘림·간격·균형) ---------- */
function inter(a,b,pad){pad=pad||0;return a.x<b.x+b.w+pad&&b.x<a.x+a.w+pad&&a.y<b.y+b.h+pad&&b.y<a.y+a.h+pad}
function gapOf(a,b){var dx=Math.max(0,Math.max(a.x,b.x)-Math.min(a.x+a.w,b.x+b.w)),dy=Math.max(0,Math.max(a.y,b.y)-Math.min(a.y+a.h,b.y+b.h));return Math.sqrt(dx*dx+dy*dy)}
HS.gapOf=gapOf;HS.inter=inter;
function artBox(e){var b=e.bb||[0,0,1,1];return {x:e.x+e.w*b[0],y:e.y+e.h*b[1],w:e.w*(b[2]-b[0]),h:e.h*(b[3]-b[1])}}
function pathBox(e){if(e.box)return e.box;return null}
/* opt: {safe:40, gapArt:24, gapLine:10, balance:true} → 문제 목록 */
HS.check=function(scene,opt){opt=opt||{};var W=scene.W,H=scene.H,safe=opt.safe==null?40:opt.safe,ga=opt.gapArt==null?24:opt.gapArt,gl=opt.gapLine==null?10:opt.gapLine,P=[];
 var texts=[],arts=[],lines=[],plots=[];
 scene.els.forEach(function(e,i){if(e.hide||e.nochk)return;
  if(e.k==='text'){if(e.over)P.push('글 넘침: '+HS.plain(e.src||'').slice(0,20));
   if(e.tw>e.w+1)P.push('글 상자보다 넓음: '+HS.plain(e.src||'').slice(0,20));
   HS.lineBoxes(e).forEach(function(b){b.i=i;b.e=e;b.grp=e.grp;texts.push(b);var sf=e.safe==null?safe:e.safe;
    if(b.x<sf-0.5||b.y<sf-0.5||b.x+b.w>W-sf+0.5||b.y+b.h>H-sf+0.5)P.push('안전 여백 밖 글자: '+L(e))});
   if(e.box){texts.forEach(function(){});}}
  else if(e.k==='img'||e.k==='slot'){var b=e.k==='slot'?{x:e.x,y:e.y,w:e.w,h:e.h}:artBox(e);b.i=i;b.e=e;b.grp=e.grp;arts.push(b);var sf2=e.safe==null?safe:e.safe;if(!e.bleed&&(b.x<sf2-0.5||b.y<sf2-0.5||b.x+b.w>W-sf2+0.5||b.y+b.h>H-sf2+0.5))P.push('안전 여백 밖 그림: '+(e.id||e.k))}
  else if(e.k==='ext'){if(e.err)P.push('그래프를 그리지 못함: '+e.err);(e._texts||[]).forEach(function(b,n){var tb={x:b.x,y:b.y,w:b.w,h:b.h,i:i+'_'+n,e:{src:b.t,inPlot:true}};texts.push(tb);if(b.x<e.x-1||b.y<e.y-1||b.x+b.w>e.x+e.w+1||b.y+b.h>e.y+e.h+1)P.push('그래프 글자가 칸 밖으로 나감: '+String(b.t).slice(0,14))})}
  else if(e.role==='line'&&e.box){var lb=Object.assign({i:i,e:e},e.box);lines.push(lb)}
  else if(e.role==='plot'){plots.push(Object.assign({i:i,e:e},e.box||{x:e.x,y:e.y,w:e.w,h:e.h}))}});
 function L(e){return HS.plain(e.src||'').slice(0,18)}
 for(var a=0;a<texts.length;a++)for(var b=a+1;b<texts.length;b++){var A=texts[a],B=texts[b];if(A.i===B.i)continue;if(inter(A,B,-0.5))P.push('글자 겹침: '+L(A.e)+' ↔ '+L(B.e))}
 texts.forEach(function(t){arts.forEach(function(r){if(t.grp&&t.grp===r.grp){if(inter(t,r,-0.5))P.push('글자-그림 겹침(같은 묶음): '+L(t.e));else if(gapOf(t,r)<8)P.push('글자-작은 그림 간격 8px 미만: '+L(t.e));return}
   if(r.e.k==='slot'&&r.e.txtOk)return;
   var gg=gapOf(t,r);if(gg<ga)P.push('글자-그림 간격 '+Math.round(gg)+'px: '+L(t.e)+' ↔ '+(r.e.id||r.e.k))});
  lines.forEach(function(l){if(t.grp&&t.grp===l.e.grp)return;var gg=gapOf(t,l);if(gg<gl)P.push('줄 장식-글자 간격 '+Math.round(gg)+'px: '+L(t.e))});
  plots.forEach(function(p){if(t.e.inPlot)return;if(inter(t,p,-0.5))P.push('글자가 그래프 영역을 침범: '+L(t.e))})});
 for(var c=0;c<arts.length;c++)for(var d=c+1;d<arts.length;d++){var X1=arts[c],X2=arts[d];if(X1.e.k==='slot'||X2.e.k==='slot'){if(!X1.e.inSlot&&!X2.e.inSlot&&inter(X1,X2,-1))P.push('사진 칸 위에 그림이 겹침')}else if(!X1.e.ovOk&&!X2.e.ovOk&&inter(X1,X2,-1))P.push('그림끼리 겹침: '+X1.e.id+'↔'+X2.e.id)}
 arts.forEach(function(r){plots.forEach(function(p){if(r.e.inPlot)return;if(inter(r,p,-1))P.push('그림이 그래프 영역을 침범: '+(r.e.id||r.e.k))})});
 /* 배경 무늬: 투명도 4~8%, 화면 전체 반복(한쪽 몰림 없음) */
 if(scene.bg&&scene.bg.pt){var o=scene.bg.pt.o==null?0.06:scene.bg.pt.o;if(o<0.035||o>0.081)P.push('무늬 투명도 범위 밖: '+o)}
 /* 장식 균형: 장식(빛 번짐 포함) 무게중심이 가운데 30~70% 안 */
 if(opt.balance!==false){var sx=0,sy=0,sw=0;scene.els.forEach(function(e){if(e.role!=='deco'&&e.role!=='line')return;var bx=e.box||(e.k==='ell'?{x:e.cx-e.rx,y:e.cy-(e.ry||e.rx),w:e.rx*2,h:(e.ry||e.rx)*2}:(e.k==='rect'?e:null));if(!bx)return;var m=Math.max(1,bx.w*bx.h)*(e.op==null?1:e.op);m=Math.sqrt(m);sx+=(bx.x+bx.w/2)*m;sy+=(bx.y+bx.h/2)*m;sw+=m});
  (scene.bg&&scene.bg.gl||[]).forEach(function(gl){var m=gl[2]*Math.max(W,H);sx+=gl[0]*W*m;sy+=gl[1]*H*m;sw+=m});
  if(sw>0){var fx=sx/sw/W,fy=sy/sw/H;if(fx<0.3||fx>0.7||fy<0.28||fy>0.72)P.push('장식이 한쪽으로 쏠림 ('+fx.toFixed(2)+','+fy.toFixed(2)+')')}}
 return P};

g.HS=HS;
})(window);
