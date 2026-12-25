/* 홍라이프 현수막·배너 템플릿 (자동 배치 엔진 포함) — 디자인·글은 홍라이프가 새로 만든 것 */
(function(){
"use strict";
/* 홍라이프 디자인 템플릿 키트 — 크기마다 자동 배치 (글자 띠·그림 칸·장식 짝 배치) */
var K={};
K.hexA=function(hex,a){var h=String(hex).replace('#','');if(h.length===3)h=h.split('').map(function(c){return c+c}).join('');return '#'+h.slice(0,6)+Math.round(Math.max(0,Math.min(1,a))*255).toString(16).padStart(2,'0')};
K.lum=function(hex){var h=String(hex).replace('#','');var r=parseInt(h.slice(0,2),16)/255,g=parseInt(h.slice(2,4),16)/255,b=parseInt(h.slice(4,6),16)/255;var f=function(c){return c<=0.03928?c/12.92:Math.pow((c+0.055)/1.055,2.4)};return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)};
K.mix=function(a,b,t){var A=a.replace('#',''),B=b.replace('#','');var o='#';for(var i=0;i<3;i++){var x=parseInt(A.substr(i*2,2),16),y=parseInt(B.substr(i*2,2),16);o+=Math.round(x+(y-x)*t).toString(16).padStart(2,'0')}return o};
K.rect=function(x,y,w,h){return {x:x,y:y,w:w,h:h}};
K.hit=function(a,b,g){g=g||0;return a.x<b.x+b.w+g&&b.x<a.x+a.w+g&&a.y<b.y+b.h+g&&b.y<a.y+a.h+g};
K.inset=function(r,dx,dy){if(dy==null)dy=dx;return {x:r.x+dx,y:r.y+dy,w:r.w-2*dx,h:r.h-2*dy}};
K.rnd=function(seed){var s=(seed%2147483646)+1;return function(){s=(s*16807)%2147483647;return (s-1)/2147483646}};
K.hash=function(str){var h=2166136261;for(var i=0;i<str.length;i++){h^=str.charCodeAt(i);h=Math.imul(h,16777619)}return Math.abs(h)};
/* 대략 글자 너비 (한글 1, 영문 대문자 0.68, 숫자 0.6, 공백 0.3) */
K.estW=function(tx,s,ls){var w=0;String(tx).split('').forEach(function(c){w+=/[가-힣ㄱ-ㅎ]/.test(c)?1:/[A-Z]/.test(c)?0.82:/[0-9]/.test(c)?0.62:/\s/.test(c)?0.3:/[a-z]/.test(c)?0.56:0.6});return w*s*(1+(ls||0)/1000*1.15)};

/* 글자 덩어리: rows=[{k,tx,u,n,f,wt,c,lh,ls,st,sh,mk,ac,pill:{fill,tc,st},ul:{c}}], C=칸 */
K.textBlock=function(C,rows,o){o=o||{};var al=o.al||'center',gapU=o.gapU==null?0.26:o.gapU,units=0;rows.forEach(function(r,i){units+=r.u*(r.n||1)+(i?gapU:0)+(r.ul?0.22+gapU*0.5:0)});
 var Hn=Math.min(C.h/units,o.maxHn||1e9);if(o.minHn&&Hn<o.minHn)Hn=o.minHn;var tot=units*Hn,y=C.y+(o.va==='top'?0:o.va==='bottom'?C.h-tot:(C.h-tot)/2),items=[],bands=[],boxes=[];
 rows.forEach(function(r,i){if(i)y+=gapU*Hn;var n=r.n||1,bh=r.u*n*Hn,lh=r.lh||1.12;
  if(r.pill){var s=bh*0.5,padx=s*0.95,est=K.estW(r.tx,s,r.ls)+2*padx+(r.pill.icon?s*1.4:0),pw=Math.min(C.w,est);var px=al==='left'?C.x:al==='right'?C.x+C.w-pw:C.x+(C.w-pw)/2;
   items.push({t:'shape',k:'round',x:px,y:y,w:pw,h:bh,fill:r.pill.fill,r:bh/2,lock:true,stroke:r.pill.st||null,sw:r.pill.st?Math.max(1,bh*0.05):0,role:'pill'});
   var tx0=px+padx,tw=pw-2*padx;if(r.pill.icon){var isz=s*1.05;items.push({t:'ti',ti:r.pill.icon,x:px+padx*0.85,y:y+(bh-isz)/2,s:isz,c:r.pill.tc,sw:2,role:'lab'});tx0+=s*1.4;tw-=s*1.4}
   items.push({t:'text',name:r.k,text:r.tx,x:tx0,w:tw,s:s,mh:bh*0.66,vc:y+bh/2,f:r.f,wt:r.wt||600,c:r.pill.tc,al:'center',ls:r.ls||0,lh:1.1});
   bands.push({x:px,y:y,w:pw,h:bh,k:r.k,pill:1});y+=bh;return}
  var s2=bh/(1.13*(lh*(n-1)+1))*0.97;if(r.st)s2*=0.94;
  var it={t:'text',name:r.k,text:r.tx,x:C.x,w:C.w,s:s2,mh:bh,vc:y+bh/2,f:r.f,wt:r.wt||400,c:r.c,al:al,lh:lh,ls:r.ls||0,op:r.op};
  if(r.st){it.st={c:r.st.c,w:s2*(r.st.w||0.06)};it.x+=it.st.w;it.w-=2*it.st.w}if(r.sh)it.sh={c:r.sh.c,b:s2*(r.sh.b||0),x:s2*(r.sh.x||0),y:s2*(r.sh.y||0)};if(r.mk){it.mk=1;it.ac=r.ac}
  items.push(it);bands.push({x:C.x,y:y,w:C.w,h:bh,k:r.k});y+=bh;
  if(r.ul){var uh=Hn*0.22;y+=gapU*Hn*0.5;var uw=Math.min(C.w*0.34,Hn*1.6),ux=al==='left'?C.x+uw/2:al==='right'?C.x+C.w-uw/2:C.x+C.w/2;
   if(r.ul.k==='bar')items.push({t:'shape',k:'round',x:ux-uw/2,y:y+uh*0.3,w:uw,h:Math.max(2,uh*0.32),fill:r.ul.c,r:uh,lock:true,role:'ul'});
   else items.push({t:'line',k:r.ul.k||'swoosh',x:ux,y:y+uh/2,w:uw,c:r.ul.c,sw:Math.max(1.5,uh*0.28),lock:true,role:'ul'});
   bands.push({x:ux-uw/2,y:y,w:uw,h:uh,k:'ul',deco:1});y+=uh}});
 var bb=null;bands.forEach(function(b){if(b.deco)return;if(!bb)bb={x:b.x,y:b.y,w:b.w,h:b.h};else{var x2=Math.max(bb.x+bb.w,b.x+b.w),y2=Math.max(bb.y+bb.h,b.y+b.h);bb.x=Math.min(bb.x,b.x);bb.y=Math.min(bb.y,b.y);bb.w=x2-bb.x;bb.h=y2-bb.y}});
 return {items:items,bands:bands,box:bb,Hn:Hn}};

/* 주인공 그림: kind=emoji|peep|photo|badge|icon|none, box={x,y,w,h} */
K.hero=function(H,B,P,o){o=o||{};var it=[],cx=B.x+B.w/2,cy=B.y+B.h/2,d=Math.min(B.w,B.h),u=d;
 var back=H.back||'none';
 function disc(r,fill,op,extra){it.push(Object.assign({t:'shape',k:'circle',x:cx-r,y:cy-r,w:2*r,h:2*r,fill:fill,op:op==null?1:op,lock:true,role:'heroback'},extra||{}))}
 if(back==='disc')disc(d*0.46,{g:[P.acc2,K.hexA(P.acc2,0.35)],a:135},0.95);
 else if(back==='glow'){disc(d*0.5,P.glowFill||K.hexA(P.acc,0.14),1);disc(d*0.4,P.glowFill2||K.hexA(P.acc,0.16),1)}
 else if(back==='ring'){disc(d*0.47,null,1,{stroke:P.acc,sw:Math.max(1.5,d*0.012)});disc(d*0.41,K.hexA(P.acc2,0.85),1)}
 else if(back==='dashed'){disc(d*0.49,null,0.9,{stroke:P.line||P.acc,sw:Math.max(1.2,d*0.008),da:[d*0.02,d*0.025]});disc(d*0.38,K.hexA(P.card||'#ffffff',0.9),1,{sh:{c:'rgba(30,34,90,.16)',b:d*0.08,x:0,y:d*0.03}})}
 else if(back==='sticker')disc(d*0.45,'#FFFFFF',1,{stroke:P.acc,sw:Math.max(2,d*0.02),sh:{c:'rgba(20,24,60,.18)',b:d*0.06,x:0,y:d*0.03}});
 else if(back==='blob')it.push({t:'shape',k:'blob',x:cx-d*0.47,y:cy-d*0.44,w:d*0.94,h:d*0.9,fill:{g:[P.acc2,K.hexA(P.acc,0.35)],a:135},lock:true,role:'heroback'});
 else if(back==='square')it.push({t:'shape',k:'round',x:cx-d*0.44,y:cy-d*0.44,w:d*0.88,h:d*0.88,fill:{g:[P.acc,P.acc3||P.acc2],a:135},r:d*0.22,lock:true,role:'heroback',sh:{c:K.hexA(P.acc,0.3),b:d*0.08,x:0,y:d*0.04}});
 if(H.kind==='emoji'){var ew=d*(back==='none'?0.98:back==='square'?0.62:0.7);it.push({t:'img',em:H.id,x:cx-ew/2,y:cy-ew/2,w:ew,sh:true,role:'hero',name:'그림'})}
 else if(H.kind==='peep'){var pw=d*(back==='none'?1:0.9);it.push({t:'img',pe:H.id,x:cx-pw/2,y:cy-pw/2+d*0.02,w:pw,flip:!!H.flip,role:'hero'})}
 else if(H.kind==='photo'){var sh=H.shape||'circle',ww=sh==='arch'?d*0.78:d*0.86,hh=sh==='arch'?d*0.96:d*0.86;if(sh==='arch'&&B.h>B.w*1.15){hh=Math.min(B.h*0.98,ww*1.35)}
  if(H.ring){var rr=ww/2+d*0.035;if(sh==='circle'){it.push({t:'shape',k:'circle',x:cx-rr,y:cy-rr,w:2*rr,h:2*rr,fill:null,stroke:P.acc,sw:Math.max(2,d*0.02),lock:true,role:'heroback'});it.push({t:'shape',k:'circle',x:cx-rr-d*0.03,y:cy-rr-d*0.03,w:2*rr+d*0.06,h:2*rr+d*0.06,fill:null,stroke:P.acc3||P.acc2,sw:Math.max(1,d*0.006),lock:true,role:'heroback'})}
   else it.push({t:'shape',k:'round',x:cx-ww/2-d*0.03,y:cy-hh/2-d*0.03,w:ww+d*0.06,h:hh+d*0.06,fill:null,stroke:P.acc,sw:Math.max(1.5,d*0.01),r:d*0.1,lock:true,role:'heroback'})}
  it.push({t:'photo',name:'photo',shape:sh==='arch'?'arch':sh,x:cx-ww/2,y:cy-hh/2,w:ww,h:hh,bgc:P.slot||K.mix(P.acc2,'#ffffff',0.3),bgg:{g:[P.slot||K.mix(P.acc2,'#ffffff',0.35),K.mix(P.acc2,P.acc,0.25)],a:160},fgc:'#FFFFFF',bc:P.acc,sh:H.shadow?{c:'rgba(20,24,60,.16)',b:d*0.06,x:0,y:d*0.03}:null,role:'slot'})}
 else if(H.kind==='icon'){var iw=d*0.5;it.push({t:'ti',ti:H.id,x:cx-iw/2,y:cy-iw/2,s:iw,c:H.c||'#FFFFFF',sw:1.6,role:'hero'})}
 else if(H.kind==='badge'){var bw=d*0.94;it.push({t:'shape',k:H.shape||'burst',x:cx-bw/2,y:cy-bw/2,w:bw,h:bw,fill:H.fill||P.acc,lock:true,role:'badge',sh:{c:'rgba(20,20,50,.18)',b:d*0.05,x:0,y:d*0.025},stroke:H.stroke||null,sw:H.stroke?d*0.015:0});
  var bs=bw*(H.small?0.16:0.12),inner=bw*(H.shape==='circle'||H.shape==='seal'?0.66:0.56);var lines=String(H.tx).split('\n');if(d<90)lines=[lines[0]];var bh=inner*0.8,t0=cy-bh/2;
  if(lines.length===1)it.push({t:'text',name:'badge',text:lines[0],x:cx-inner/2,w:inner,s:inner*0.42,mh:inner*0.5,vc:cy,f:H.f,wt:H.wt||400,c:H.tc||'#fff',al:'center',lh:1});
  else{it.push({t:'text',name:'badge',text:lines[0],x:cx-inner/2,w:inner,s:inner*0.34,mh:inner*0.42,vc:cy-inner*0.14,f:H.f,wt:H.wt||400,c:H.tc||'#fff',al:'center',lh:1});
   it.push({t:'text',name:'badge2',text:lines.slice(1).join(' '),x:cx-inner*0.42,w:inner*0.84,s:inner*0.15,mh:inner*0.2,vc:cy+inner*0.24,f:H.f2||H.f,wt:H.wt2||H.wt||400,c:H.tc||'#fff',al:'center',lh:1})}}
 return it};

/* 장식 짝: 가운데 기준 대칭(mode: mirror=좌우, point=점대칭)으로, 비어 있는 자리에만 */
K.decoPairs=function(F,occ,specs,cands,o){o=o||{};o.mode='point';var W=F.W,H=F.H,out=[],gap=o.gap||Math.max(14,Math.min(W,H)*0.02),ok=o.ok||function(){return true},n=0,max=o.max||3;
 for(var i=0;i<cands.length&&n<max;i++){var c=cands[i],sp=specs[n%specs.length];var sz=sp.s*Math.min(W,H)*(c[2]||1);var x1=c[0]*W,y1=c[1]*H,x2=W-x1,y2=o.mode==='point'?H-y1:y1;
  var r1={x:x1-sz/2,y:y1-sz/2,w:sz,h:sz},r2={x:x2-sz/2,y:y2-sz/2,w:sz,h:sz};
  if(Math.abs(x1-x2)<sz*1.2)continue;
  if(occ.some(function(b){return K.hit(r1,b,gap)||K.hit(r2,b,gap)}))continue;if(out.some(function(q){return K.hit(r1,q.r,gap)||K.hit(r2,q.r,gap)}))continue;if(!ok(r1)||!ok(r2))continue;
  [[x1,y1,r1,1],[x2,y2,r2,-1]].forEach(function(p){var e=Object.assign({},sp.e);e.x=p[0];e.y=p[1];e.w=sz;if(e.t==='img'){e.x=p[0]-sz/2;e.y=p[1]-sz/2;e.w=sz}if(e.t==='shape'){e.x=p[0]-sz/2;e.y=p[1]-sz/2;e.h=sz}if(sp.rot)e.a=(sp.rot*p[3]);if(o.mode!=='point'&&e.t==='line'&&p[3]<0&&e.k!=='spark'&&e.k!=='plus'&&e.k!=='star')e.a=(e.a||0)+180;e.lock=true;e.role='deco';out.push({e:e,r:p[2]})});n++}
 return out.map(function(q){return q.e})};
K.withinCircle=function(cx,cy,R){return function(r){var pts=[[r.x,r.y],[r.x+r.w,r.y],[r.x,r.y+r.h],[r.x+r.w,r.y+r.h]];return pts.every(function(p){return Math.hypot(p[0]-cx,p[1]-cy)<=R})}};
K.withinRect=function(S){return function(r){return r.x>=S.x&&r.y>=S.y&&r.x+r.w<=S.x+S.w&&r.y+r.h<=S.y+S.h}};
/* 배경 설명 만들기 */
K.bg=function(P,b,o){o=o||{};var spec={c:P.bg[0]};if(P.bg[1]&&b.grad!==false)spec.lg={a:b.ga==null?160:b.ga,s:[[0,P.bg[0]],[1,P.bg[1]]].concat(P.bg[2]?[]:[])};if(P.bg[2]&&spec.lg)spec.lg.s=[[0,P.bg[0]],[0.55,P.bg[1]],[1,P.bg[2]]];
 var gA=P.glowA||(P.dark?K.hexA(P.acc,0.42):'#FFFFFFcc'),gB=P.glowB||(P.dark?K.hexA(P.acc3||P.acc2,0.36):K.hexA(P.acc2,0.7));
 var G={diag:[[0.08,0.1,0.55,gA],[0.92,0.9,0.55,gB]],corners:[[0.05,0.08,0.42,gA],[0.95,0.08,0.42,gB],[0.05,0.92,0.42,gB],[0.95,0.92,0.42,gA]],center:[[0.5,0.5,0.62,gA]],tb:[[0.5,-0.05,0.6,gA],[0.5,1.05,0.6,gB]],sides:[[-0.02,0.5,0.5,gA],[1.02,0.5,0.5,gB]],none:null};
 var gl=G[b.glow||'diag'];if(gl)spec.gl=gl;
 if(b.pt)spec.pt={n:b.pt,c:b.ptc||(P.dark?'#FFFFFF':(P.ptc||P.ink)),o:b.pto||(P.dark?0.06:0.05),z:b.ptz||0.05};
 return spec};
/* 큰 은은한 도형 (점대칭 짝) */
K.softPair=function(F,P,kind,op){var W=F.W,H=F.H,m=Math.max(W,H),n=Math.min(W,H),it=[];op=op==null?0.22:op;
 if(kind==='circles'){var r=n*0.62;it.push({t:'shape',k:'circle',x:-r*0.55,y:-r*0.6,w:r*1.2,h:r*1.2,fill:{g:[P.acc,P.acc3||P.acc2],a:135},op:op,lock:true,role:'soft'},{t:'shape',k:'circle',x:W-r*0.65,y:H-r*0.6,w:r*1.2,h:r*1.2,fill:{g:[P.acc3||P.acc2,P.acc],a:135},op:op,lock:true,role:'soft'})}
 else if(kind==='blobs'){var b=n*0.8;it.push({t:'shape',k:'blob',x:-b*0.42,y:-b*0.4,w:b,h:b*0.92,fill:P.acc2,op:op+0.1,lock:true,role:'soft'},{t:'shape',k:'blob',x:W-b*0.58,y:H-b*0.52,w:b,h:b*0.92,fill:P.acc2,op:op+0.1,lock:true,role:'soft',a:180})}
 else if(kind==='rings'){var rr=n*0.5;[[-rr*0.5,-rr*0.5],[W-rr*0.5,H-rr*0.5]].forEach(function(p){it.push({t:'shape',k:'circle',x:p[0],y:p[1],w:rr,h:rr,fill:null,stroke:P.line||P.acc,sw:Math.max(1,n*0.004),op:0.5,lock:true,role:'soft'});it.push({t:'shape',k:'circle',x:p[0]+rr*0.15,y:p[1]+rr*0.15,w:rr*0.7,h:rr*0.7,fill:null,stroke:P.line||P.acc,sw:Math.max(1,n*0.003),da:[n*0.012,n*0.012],op:0.45,lock:true,role:'soft'})})}
 else if(kind==='waves'){var wh=H*0.16;it.push({t:'path',d:K.wave(W,wh,wh*0.25,4,false),x:0,y:H-wh,fill:K.hexA(P.acc2,0.7),lock:true,role:'soft'},{t:'path',d:K.wave(W,wh,wh*0.25,4,true),x:0,y:0,fill:K.hexA(P.acc2,0.7),lock:true,role:'soft'})}
 else if(kind==='bands'){var bh=Math.max(2,n*0.035);it.push({t:'shape',k:'rect',x:0,y:n*0.03,w:W,h:bh,fill:P.acc,lock:true,role:'soft'},{t:'shape',k:'rect',x:0,y:H-n*0.03-bh,w:W,h:bh,fill:P.acc,lock:true,role:'soft'},{t:'shape',k:'rect',x:0,y:n*0.03+bh*1.8,w:W,h:Math.max(1,bh*0.3),fill:P.acc,lock:true,role:'soft'},{t:'shape',k:'rect',x:0,y:H-n*0.03-bh*2.1,w:W,h:Math.max(1,bh*0.3),fill:P.acc,lock:true,role:'soft'})}
 return it};
K.wave=function(w,hh,amp,n,top){var seg=w/n,s,i;if(!top){s='M0 '+amp;for(i=0;i<n;i++){var x0=i*seg;s+=' Q'+(x0+seg/4)+' '+(i%2?2*amp:0)+' '+(x0+seg/2)+' '+amp+' Q'+(x0+seg*3/4)+' '+(i%2?0:2*amp)+' '+(x0+seg)+' '+amp}return s+' L'+w+' '+hh+' L0 '+hh+' Z'}
 s='M0 0 L'+w+' 0 L'+w+' '+(hh-amp);for(i=n-1;i>=0;i--){var x1=(i+1)*seg;s+=' Q'+(x1-seg/4)+' '+(i%2?hh-2*amp:hh)+' '+(x1-seg/2)+' '+(hh-amp)+' Q'+(x1-seg*3/4)+' '+(i%2?hh:hh-2*amp)+' '+(x1-seg)+' '+(hh-amp)}return s+' Z'};
K.cr=function(a,b){var A=K.lum(a),B=K.lum(b);return (Math.max(A,B)+0.05)/(Math.min(A,B)+0.05)};
/* 글자색 고르기: 배경색들 모두와 4.5:1 이상인 첫 색 (없으면 가장 대비 큰 색) */
K.readable=function(cands,bgs,min){min=min||4.5;var best=null,bv=0;for(var i=0;i<cands.length;i++){var c=cands[i];if(!c||!/^#[0-9a-f]{6}$/i.test(c))continue;var v=Math.min.apply(null,bgs.map(function(b){return K.cr(c,b)}));if(v>=min)return c;if(v>bv){bv=v;best=c}}return best||cands[0]};

/* 현수막·배너 템플릿 정의 — 문구 78개 × 디자인 계열(분류별로 6가지씩) */
var PAL={
 red:{bg:['#AC2C41','#C84B4E'],ink:'#FFFFFF',sub:'#FFFEFC',acc:'#F6D053',acc2:'#D34B53',acc3:'#FFFFFF',dark:1},
 navy:{bg:['#14213D','#243B7A'],ink:'#FFFFFF',sub:'#DCE3FF',acc:'#ECC14B',acc2:'#2C4290',acc3:'#888DF1',dark:1},
 gold:{bg:['#111827','#1F2A44'],ink:'#F3E5AB',sub:'#FFFFFF',acc:'#CCAB3F',acc2:'#2A3554',acc3:'#EDE1B1',dark:1},
 violet:{bg:['#5D46BE','#835DD7'],ink:'#FFFFFF',sub:'#FEFEFF',acc:'#F7DF64',acc2:'#775BDF',acc3:'#F6A3D3',dark:1,vivid:1},
 blue:{bg:['#3A5CBB','#3E74D0'],ink:'#FFFFFF',sub:'#FEFEFF',acc:'#F4DA50',acc2:'#3F6BD2',acc3:'#ADEDF4',dark:1,vivid:1},
 green:{bg:['#21673B','#208546'],ink:'#FFFFFF',sub:'#FEFEFE',acc:'#F4DA50',acc2:'#297A49',acc3:'#C0F2D2',dark:1},
 orange:{dark:1,vivid:1,bg:['#DC6325','#E8944F'],ink:'#170A33',sub:'#26124A',acc:'#3A2FA0',acc2:'#ED8F5C',acc3:'#F7EBB0',card:'#FFFFFF'},
 pink:{bg:['#BF437A','#C83A8B'],ink:'#FFFFFF',sub:'#FFFEFE',acc:'#F7DF64',acc2:'#D55591',acc3:'#C8BBF7',dark:1,vivid:1},
 night:{bg:['#111530','#26205E'],ink:'#FFFFFF',sub:'#C9CEFF',acc:'#2CCBE4',acc2:'#1A1F4F',acc3:'#E87EB5',dark:1},
 plum:{bg:['#31173F','#5E2568'],ink:'#FFFFFF',sub:'#F5C7F0',acc:'#F5ACD4',acc2:'#4A215D',acc3:'#C08FF1',dark:1},
 teal:{bg:['#105257','#1C7C7F'],ink:'#FFFFFF',sub:'#E0FAF8',acc:'#F7E390',acc2:'#166469',acc3:'#6BDDCB',dark:1},
 cream:{bg:['#FDFAF2','#FBF0DA'],ink:'#1E2A5A',sub:'#B4232C',acc:'#AD2A32',acc2:'#F4E0B8',acc3:'#3D4FB0'},
 sky:{bg:['#F0F8FD','#D8EAFB'],ink:'#0F3460',sub:'#2563A8',acc:'#3771CE',acc2:'#D4E5FA',acc3:'#E09920'},
 mint:{bg:['#EFFAF6','#D5F0E6'],ink:'#0F4D3F',sub:'#127661',acc:'#169889',acc2:'#CAECE1',acc3:'#E87EB5'},
 peach:{bg:['#FDF4F0','#FBE3D7'],ink:'#5A2238',sub:'#B83D0C',acc:'#DF5B17',acc2:'#F9D9CA',acc3:'#906AE8'},
 lilac:{bg:['#F9F3FE','#EBE0FC'],ink:'#3B1585',sub:'#7C3AED',acc:'#7E43E4',acc2:'#E9D9FB',acc3:'#E87EB5'},
 lemon:{bg:['#FDFBED','#F8ECBC'],ink:'#2F2A6B',sub:'#B4232C',acc:'#D7274E',acc2:'#F3E196',acc3:'#655BCA'},
 rose:{bg:['#FEF2F6','#FCE0EB'],ink:'#7A1D4A',sub:'#BE185D',acc:'#D23078',acc2:'#FAD5E3',acc3:'#804ADD'},
 snow:{bg:['#FFFFFF','#F1F4FD'],ink:'#111A44',sub:'#3A4BB8',acc:'#3A4BB8',acc2:'#E4E9FC',acc3:'#CF2F52'},
 caution:{bg:['#EBD459','#E3BE2C'],ink:'#111827',sub:'#9D1515',acc:'#111827',acc2:'#F2E087',acc3:'#AB2A2A'},
 lavender:{bg:['#F5F3FE','#E5E2FC'],ink:'#2A2670',sub:'#4F4FB8',acc:'#5B5FC7',acc2:'#DCD8FB',acc3:'#E09920'},
 sage:{bg:['#F3F9F2','#DCEEDB'],ink:'#1F3D2B',sub:'#2F7350',acc:'#2F855A',acc2:'#D0EAD6',acc3:'#CF2F52'}
};
var PALN={red:'빨강',navy:'네이비',gold:'블랙 골드',violet:'바이올렛',blue:'블루',green:'그린',orange:'오렌지',pink:'핑크',night:'나이트',plum:'플럼',teal:'틸',cream:'크림',sky:'하늘',mint:'민트',peach:'피치',lilac:'라일락',lemon:'레몬',rose:'로즈',snow:'화이트',caution:'주의 노랑',lavender:'라벤더',sage:'세이지'};
var VOICE={
 bold:[['Black Han Sans',400],['Jalnan',400],['Gasoek One',400],['Do Hyeon',400],['TmonMonsori',400]],
 cute:[['Jua',400],['Bagel Fat One',400],['TmonMonsori',400],['Dongle',700],['Sunflower',700]],
 modern:[['Pretendard Variable',800],['Noto Sans KR',900],['Gothic A1',900],['Pretendard Variable',700],['Do Hyeon',400]],
 serif:[['Nanum Myeongjo',800],['Song Myung',400],['Gowun Batang',700],['Noto Serif KR',900],['Hahmlet',700]],
 brush:[['Nanum Brush Script',400],['East Sea Dokdo',400],['Song Myung',400]],
 hand:[['Gaegu',700],['Single Day',400],['Yeon Sung',400],['Jua',400]]
};
var BODY={bold:['Pretendard Variable',600],cute:['Pretendard Variable',600],modern:['Pretendard Variable',500],serif:['Gowun Batang',700],brush:['Pretendard Variable',600],hand:['Gowun Dodum',400]};
/* [분류, 작은 제목, 제목(한 줄), 제목(세로용), 설명, 정보, 그림1, 그림2, 도장(숫자), 사람, 아이콘] */
var MSG=[
 ['개업·오픈','GRAND OPEN','그랜드 오픈','그랜드\n오픈','{org}이 새롭게 문을 엽니다','{date} 오전 10시 · {tel}','1f389','1f381','OPEN',null,'confetti'],
 ['개업·오픈','축 개업','축 개업','축\n개업','{org} 개업을 진심으로 축하합니다','{date} · {tel}','1f490','1f38a',null,null,'confetti'],
 ['개업·오픈','새 단장','신장개업','신장\n개업','새 단장을 마치고 다시 찾아뵙습니다','{org} · {tel}','1f3ea','2728','NEW',null,'building-store'],
 ['개업·오픈','오픈 기념','오픈 이벤트 1+1','오픈\n이벤트\n1+1','첫 주 방문 고객 음료 1+1','{org} · {date}부터','2615','1f381','1+1',null,'gift'],
 ['개업·오픈','NEW OPEN','카페 오픈','카페\n오픈','따뜻한 커피 한 잔 하고 가세요','{org} · {tel}','2615','1f370','OPEN',null,'coffee'],
 ['개업·오픈','오픈 할인','전 메뉴 10% 할인','전 메뉴\n10%\n할인','오픈 기념 한 달 동안만','{org} · {date}까지','1f37d-fe0f','1f389','10%\n할인',null,'discount'],
 ['개업·오픈','이전 오픈','새로운 곳으로 이전했습니다','새로운 곳으로\n이전했습니다','더 넓고 쾌적한 공간에서 만나요','{org} · {tel}','1f3e2','1f69a',null,null,'map-pin'],
 ['축하','HAPPY BIRTHDAY','생일 축하해!','생일\n축하해!','너의 모든 날을 응원해','사랑하는 가족이','1f382','1f388',null,null,'cake'],
 ['축하','祝 昇進','승진을 축하드립니다','승진을\n축하\n드립니다','새로운 출발을 응원합니다','영업팀 일동','1f3c6','1f490',null,null,'trophy'],
 ['축하','축 합격','합격을 축하합니다','합격을\n축하\n합니다','자랑스럽습니다! 3학년 2반 일동','{org}','1f393','1f389','합격',null,'school'],
 ['축하','WEDDING DAY','결혼을 진심으로 축하합니다','결혼을\n진심으로\n축하합니다','신랑 이준호 ♥ 신부 김서연','{date}','1f48d','1f490',null,null,'heart'],
 ['축하','칠순 잔치','어머님 칠순을 축하드립니다','어머님\n칠순을\n축하드립니다','건강하고 행복하게 오래오래 함께해요','사랑하는 자녀 일동','1f338','1f382','壽',null,'flower'],
 ['축하','첫 번째 생일','우리 하늘이 돌잔치','우리\n하늘이\n돌잔치','귀한 걸음 해 주셔서 감사합니다','{date}','1f476','1f388',null,null,'baby-carriage'],
 ['축하','경 축','우수기업 대상 수상','우수기업\n대상\n수상','함께해 주신 모든 분께 감사드립니다','{org}','1f947','1f3c6','대상',null,'award'],
 ['축하','축 우승','전국대회 우승','전국대회\n우승','선수단 여러분 정말 수고했습니다','{org}','1f3c6','1f3c5','1위',null,'trophy'],
 ['축하','축 전역','전역을 축하합니다','전역을\n축하\n합니다','그동안 정말 수고 많았어','가족 일동','1f396-fe0f','1f389',null,null,'medal'],
 ['환영','WELCOME','신입생 여러분 환영합니다','신입생\n여러분\n환영합니다','새내기의 첫걸음을 응원합니다','{org} 학생회','1f392','1f337',null,'p04','school'],
 ['환영','WELCOME','신입사원 여러분을 환영합니다','신입사원\n여러분\n환영합니다','함께 성장할 날들을 기대합니다','{org} 임직원 일동','1f4bc','1f490',null,'p07','briefcase'],
 ['환영','어서 오세요','방문을 진심으로 환영합니다','방문을\n진심으로\n환영합니다','{org} 임직원 일동','{date}','1f91d','1f490',null,'p02','users'],
 ['환영','어서 오세요','푸른마을에 오신 것을 환영합니다','푸른마을에\n오신 것을\n환영합니다','즐겁고 안전한 여행 되세요','{org}','1f33f','1f3e1',null,'walker','map-pin'],
 ['환영','WELCOME BACK','개학을 환영합니다','개학을\n환영\n합니다','새 학기도 즐겁게 시작해요','{org}','1f4da','1f31f',null,'teacher','school'],
 ['환영','환영합니다','새 가족이 되신 것을 환영합니다','새 가족이\n되신 것을\n환영합니다','입주를 진심으로 축하드립니다','{org} 관리사무소','1f3e0','1f490',null,'p05','home'],
 ['졸업·입학','축 졸업','졸업을 축하합니다','졸업을\n축하\n합니다','새로운 시작을 응원합니다','{org}','1f393','1f490',null,null,'school'],
 ['졸업·입학','제45회','졸업식','졸업식','그동안 정말 수고 많았습니다','{org} · {date}','1f393','1f4dc',null,null,'certificate'],
 ['졸업·입학','CONGRATULATIONS','졸업 축하해!','졸업\n축하해!','너의 새로운 시작을 응원해','사랑하는 가족이','1f389','1f393',null,null,'confetti'],
 ['졸업·입학','축 입학','입학을 축하합니다','입학을\n축하\n합니다','반짝반짝 빛날 학교생활을 응원해요','{org}','1f392','1f337',null,'p04','backpack'],
 ['졸업·입학','2026 입학식','새내기 입학식','새내기\n입학식','설레는 첫 만남을 환영합니다','{date} 오전 10시 · 강당','1f3eb','1f338',null,null,'school'],
 ['행사·축제','2026 가을','한마음 체육대회','한마음\n체육대회','{date} · 시민운동장','{org}','26bd','1f3c5',null,'p08','run'],
 ['행사·축제','FESTIVAL','가을 음악 축제','가을\n음악 축제','{date} 저녁 6시 · 중앙공원 야외무대','누구나 무료 관람','1f3b8','1f3b5',null,null,'music'],
 ['행사·축제','함께 나눠요','사랑 나눔 바자회','사랑 나눔\n바자회','수익금은 지역 아동센터에 기부됩니다','{date} · {org}','1f6cd-fe0f','1f496',null,'p13','heart-handshake'],
 ['행사·축제','SEMINAR 2026','디지털 마케팅 세미나','디지털\n마케팅\n세미나','현업 전문가와 함께하는 실전 사례','{date} · {org}','1f4bb','1f4c8',null,'p07','presentation'],
 ['행사·축제','THANK YOU 2026','송년의 밤','송년의 밤','한 해 동안 수고 많으셨습니다','{org}','1f942','2728',null,null,'confetti'],
 ['행사·축제','1996 — 2026','창립 30주년','창립\n30주년','고객 여러분의 사랑 덕분입니다','{org}','1f389','1f3c6','30',null,'award'],
 ['행사·축제','건강하고 행복하세요','어르신 경로잔치','어르신\n경로잔치','{date} 오전 11시 · 마을회관','{org}','1f375','1f338',null,null,'heart'],
 ['행사·축제','5월 5일','어린이날 큰잔치','어린이날\n큰잔치','풍선·페이스페인팅·마술 공연','{org}','1f388','1f9f8',null,'p04','balloon'],
 ['행사·축제','주말 장터','플리마켓','플리\n마켓','직접 만든 물건을 사고팔아요','{date} · 광장','1f9fa','1f45c',null,'p09','shopping-bag'],
 ['행사·축제','맛있는 축제','먹거리 장터','먹거리\n장터','지역 맛집이 한자리에 모였어요','{date} · {org}','1f35c','1f357',null,null,'tools-kitchen-2'],
 ['행사·축제','함께 걸어요','가족 걷기 대회','가족\n걷기 대회','완주하면 기념품을 드려요','{date} 오전 9시 · 호수공원','1f45f','1f3c1',null,'walker','run'],
 ['세일·할인','SEASON OFF','시즌 오프 세일','시즌\n오프\n세일','{date}까지 전 품목 최대 50%','{org}','1f6cd-fe0f','1f3f7-fe0f','50%\nSALE',null,'discount'],
 ['세일·할인','마지막 기회','점포 정리 대방출','점포정리\n대방출','전 품목 원가 이하 · 재고 소진 시 마감','{org}','1f4e6','1f4b8','70%\n할인',null,'tag'],
 ['세일·할인','매주 금·토','하나 사면 하나 더!','하나 사면\n하나 더!','행사 상품 한정 · 1+1','{org}','1f381','1f6d2','1+1',null,'shopping-cart'],
 ['세일·할인','BLACK FRIDAY','블랙 프라이데이','블랙\n프라이데이','1년에 단 한 번, 최대 70% 할인','{date} 단 3일','1f6cd-fe0f','1f525','70%\nOFF',null,'flame'],
 ['세일·할인','타임 세일','오늘만 특가','오늘만\n특가','오후 5시부터 7시까지 반짝 할인','{org}','23f0','1f525','30%\n할인',null,'clock'],
 ['세일·할인','폐업 정리','폐업 정리 전 품목 할인','폐업정리\n전 품목\n할인','그동안 사랑해 주셔서 감사합니다','{org} · {tel}','1f4e6','1f3f7-fe0f','최대\n80%',null,'tag'],
 ['세일·할인','신학기','신학기 특가전','신학기\n특가전','가방·학용품 최대 40% 할인','{date}까지 · {org}','1f392','270f-fe0f','40%\n할인',null,'backpack'],
 ['세일·할인','EVENT','첫 구매 할인 쿠폰','첫 구매\n할인 쿠폰','회원가입하고 바로 쓰는 3,000원 쿠폰','{org}','1f39f-fe0f','1f381','3,000\n원',null,'ticket'],
 ['모집·채용','선착순 50명','신규 회원 모집','신규\n회원 모집','가입비 무료 · 첫 달 50% 할인','문의 {tel}','1f4aa','1f3c3','50%',null,'user-plus'],
 ['모집·채용','2026 봄학기','수강생 모집','수강생\n모집','초급·중급반 개설 · 주중·주말 선택','{org} · {tel}','1f4da','270f-fe0f',null,'teacher','school'],
 ['모집·채용','함께할 분을 찾습니다','직원 채용','직원\n채용','정규직 · 경력 무관 · 주 5일','{org} · {tel}','1f4bc','1f91d','채용',null,'briefcase'],
 ['모집·채용','함께 달려요','러닝 동호회 회원 모집','러닝\n동호회\n회원 모집','매주 토요일 아침 7시 · 초보 환영','문의 {tel}','1f3c3','1f45f',null,'p08','run'],
 ['모집·채용','아르바이트','주말 아르바이트 구합니다','주말\n아르바이트\n구합니다','시급 협의 · 학생 환영','{org} · {tel}','1f4cb','2615','급구',null,'clipboard-list'],
 ['모집·채용','봉사자 모집','함께할 자원봉사자를 찾아요','자원봉사자\n모집','봉사 시간 인정 · 누구나 가능','{org} · {tel}','1f91d','1f496',null,'p13','heart-handshake'],
 ['모집·채용','원아 모집','2026 신입 원아 모집','신입 원아\n모집','숲 체험 · 소규모 반 운영','{org} · {tel}','1f9f8','1f308',null,null,'baby-carriage'],
 ['안내·공지','공사 안내','통행에 불편을 드려 죄송합니다','통행에\n불편을 드려\n죄송합니다','공사 기간: {date}','{org} · {tel}','1f6a7','26a0-fe0f',null,null,'alert-triangle'],
 ['안내·공지','휴무 안내','설 연휴 휴무 안내','설 연휴\n휴무\n안내','{date} 휴무 · 이후 정상 영업합니다','{org}','1f4c5','1f9e7',null,null,'calendar'],
 ['안내·공지','주차 안내','이곳은 주차 금지 구역입니다','주차 금지\n구역입니다','소방차 통행로입니다','{org}','1f697','26a0-fe0f','P',null,'parking'],
 ['안내·공지','영업시간 변경','영업시간이 바뀌었어요','영업시간이\n바뀌었어요','평일 오전 9시 ~ 오후 9시','{org} · {tel}','23f0','1f4cc',null,null,'clock'],
 ['안내·공지','안전 수칙','안전모를 꼭 써 주세요','안전모를\n꼭 써 주세요','모두의 안전을 위해 지켜 주세요','{org}','26d1-fe0f','26a0-fe0f',null,null,'shield-check'],
 ['안내·공지','이용 안내','반려동물 동반 가능','반려동물\n동반 가능','목줄을 꼭 해 주세요','{org}','1f436','1f43e',null,null,'paw'],
 ['안내·공지','선거 투표','투표하고 출근하세요','투표하고\n출근하세요','투표 시간 오전 6시 ~ 오후 6시','{date}','1f5f3-fe0f','2705',null,null,'checkbox'],
 ['감사·인사','THANK YOU','성원에 감사드립니다','성원에\n감사\n드립니다','앞으로도 더 좋은 모습으로 보답하겠습니다','{org}','1f490','1f496',null,null,'heart'],
 ['감사·인사','새해 인사','새해 복 많이 받으세요','새해\n복 많이\n받으세요','2026 병오년 · 늘 건강하고 행복하세요','{org}','1f9e7','1f38d',null,null,'sparkles'],
 ['감사·인사','감사합니다','선생님 감사합니다','선생님\n감사합니다','가르쳐 주신 모든 것 잊지 않을게요','3학년 2반 일동','1f490','1f34e',null,'teacher','heart'],
 ['감사·인사','고맙습니다','어버이 은혜 감사합니다','어버이\n은혜\n감사합니다','늘 건강하세요, 사랑합니다','자녀 일동','1f490','2764-fe0f',null,null,'heart'],
 ['감사·인사','RESPECT','소방관님 감사합니다','소방관님\n감사합니다','우리 마을을 지켜 주셔서 고맙습니다','{org} 주민 일동','1f692','1f496',null,null,'flame'],
 ['명절·시즌','풍성한 한가위','행복한 추석 보내세요','행복한\n추석\n보내세요','가족과 함께 넉넉한 명절 되세요','{org}','1f315','1f341',null,null,'moon'],
 ['명절·시즌','MERRY CHRISTMAS','메리 크리스마스','메리\n크리스마스','따뜻하고 행복한 연말 보내세요','{org}','1f384','1f385',null,null,'christmas-tree'],
 ['명절·시즌','HAPPY NEW YEAR','2026 새해 맞이','2026\n새해 맞이','새해에도 늘 함께해요','{org}','1f386','1f9e7',null,null,'sparkles'],
 ['명절·시즌','SUMMER','여름 방학 특강','여름방학\n특강','7월 21일 개강 · 선착순 마감','{org} · {tel}','1f334','1f4da','특강',null,'school'],
 ['명절·시즌','HALLOWEEN','할로윈 파티','할로윈\n파티','분장하고 오면 사탕 선물','{date} · {org}','1f383','1f36d',null,null,'confetti'],
 ['명절·시즌','봄맞이','봄맞이 대청소','봄맞이\n대청소','함께하면 금방 끝나요','{date} 오전 10시 · {org}','1f9f9','1f337',null,'p09','sparkles'],
 ['가게 홍보','오늘의 메뉴','점심 특선 8,900원','점심 특선\n8,900원','오전 11시 ~ 오후 2시','{org} · {tel}','1f35c','1f35a','8,900\n원',null,'tools-kitchen-2'],
 ['가게 홍보','배달 가능','전화 한 통이면 배달 OK','전화 한 통이면\n배달 OK','최소 주문 15,000원 · 배달비 무료','{org} · {tel}','1f6f5','1f357',null,null,'truck-delivery'],
 ['가게 홍보','NEW MENU','신메뉴 출시','신메뉴\n출시','딸기 라떼 · 딸기 케이크 시즌 한정','{org}','1f353','1f370','NEW',null,'coffee'],
 ['가게 홍보','예약 받습니다','단체 예약 환영','단체 예약\n환영','최대 40명 · 룸 완비','{org} · {tel}','1f37d-fe0f','1f942',null,null,'users'],
 ['가게 홍보','상담 무료','방문 상담 환영합니다','방문 상담\n환영합니다','부담 없이 들러 주세요','{org} · {tel}','1f4ac','2615',null,'p02','message-circle'],
 ['가게 홍보','오픈 특가','회원권 반값 이벤트','회원권\n반값\n이벤트','3개월 등록 시 1개월 추가','{org} · {tel}','1f3cb-fe0f','1f4aa','50%',null,'barbell'],
 ['가게 홍보','택배 가능','산지 직송 햇과일','산지 직송\n햇과일','당도 보장 · 전국 택배','{org} · {tel}','1f34e','1f4e6',null,null,'truck-delivery']
].map(function(a,i){return {i:i,cat:a[0],k:a[1],t:a[2],tt:a[3],s:a[4],inf:a[5],em:[a[6],a[7]],badge:a[8],pe:a[9],ti:a[10]}});
var CATS=['개업·오픈','축하','환영','졸업·입학','행사·축제','세일·할인','모집·채용','안내·공지','감사·인사','명절·시즌','가게 홍보'];
var FAMS=[
 {id:'classic',nm:'클래식 띠',pals:['red','navy','blue','green','violet','teal','orange','pink','plum','gold'],voice:['bold','modern'],hero:'pair',soft:'bands',bg:{glow:'sides',pt:'diagonalLines',ptz:0.03,pto:0.05},kick:'caps',name:{st:'dark'}},
 {id:'glow',nm:'글로우',pals:['night','violet','plum','navy','teal','blue'],voice:['bold','modern'],hero:'emoji-badge',heroBack:'glow',soft:'none',bg:{glow:'corners',pt:'fourPointStars',ptz:0.06,pto:0.06},kick:'pill',deco:'spark',name:{sh:'glow'}},
 {id:'glass',nm:'글래스 카드',pals:['lavender','sky','mint','peach','lilac','rose','violet','blue'],voice:['modern','bold','cute'],hero:'pair',heroBack:'none',card:'glass',soft:'circles',bg:{glow:'corners',pt:'polkaDots',ptz:0.035},kick:'pill',deco:'plus'},
 {id:'sale',nm:'세일 버스트',pals:['red','orange','pink','violet','blue','caution'],voice:['bold'],hero:'emoji-badge',heroBack:'sticker',soft:'blobs',bg:{glow:'diag',pt:'diagonalLines',ptz:0.025,pto:0.06},kick:'pill',deco:'burst',name:{st:'dark'}},
 {id:'photo',nm:'사진 넣기',pals:['snow','sky','cream','lavender','navy','mint','peach'],voice:['bold','modern'],hero:'photo',soft:'none',bg:{glow:'diag',pt:'plus',ptz:0.04},kick:'pill',deco:'spark'},
 {id:'elegant',nm:'명조 액자',pals:['gold','navy','cream','plum','sage','snow'],voice:['serif','brush'],hero:'none',frame:'double',soft:'none',bg:{glow:'center',pt:'graphPaper',ptz:0.05,pto:0.045},kick:'line',deco:'spark',name:{ul:'bar'}},
 {id:'confetti',nm:'축하 색종이',pals:['lemon','rose','sky','lilac','mint','peach','pink'],voice:['cute','bold'],hero:'pair',heroBack:'sticker',soft:'blobs',bg:{glow:'diag',pt:'bubbles',ptz:0.07},kick:'pill',deco:'star',name:{st:'light'}},
 {id:'stripe',nm:'안내 줄무늬',pals:['caution','snow','navy','red','sky'],voice:['bold','modern'],hero:'icon',soft:'caps',bg:{glow:'none',pt:'tinyCheckers',ptz:0.02,pto:0.05},kick:'caps'},
 {id:'people',nm:'사람 그림',pals:['sky','mint','lavender','peach','lemon','sage','lilac'],voice:['cute','modern','hand'],hero:'peeps',soft:'circles',bg:{glow:'diag',pt:'wiggle',ptz:0.05},kick:'pill',deco:'squig'},
 {id:'ribbon',nm:'리본 제목',pals:['cream','sky','rose','lemon','navy','red','mint'],voice:['bold','cute'],hero:'pair',heroBack:'disc',ribbon:1,soft:'none',bg:{glow:'diag',pt:'happyIntersection',ptz:0.05,pto:0.05},kick:'caps',deco:'spark'},
 {id:'neon',nm:'네온 밤',pals:['night','plum','teal','navy'],voice:['bold','modern'],hero:'pair',heroBack:'ring',frame:'neon',soft:'none',bg:{glow:'corners',pt:'graphPaper',ptz:0.045,pto:0.06},kick:'caps',name:{sh:'glow'},deco:'plus'},
 {id:'paper',nm:'종이 손글씨',pals:['lemon','peach','mint','sky','rose','lavender','sage'],voice:['hand','cute'],hero:'pair',heroBack:'none',card:'paper',soft:'none',bg:{glow:'diag',pt:'polkaDots',ptz:0.03,pto:0.06},kick:'pill',deco:'squig'},
 {id:'soft',nm:'소프트 무늬',pals:['lavender','lilac','sky','mint','rose','peach','sage'],voice:['modern','cute','serif'],hero:'pair',heroBack:'disc',soft:'circles',bg:{glow:'corners',pt:'overlappingCircles',ptz:0.06,pto:0.05},kick:'capsko',deco:'spark'},
 {id:'block',nm:'컬러 블록',pals:['snow','cream','sky','lemon','lavender','mint'],voice:['bold','modern'],hero:'pair',heroBack:'none',blocks:1,soft:'none',bg:{glow:'center',pt:'plus',ptz:0.035,pto:0.05},kick:'pill',deco:'none'},
 {id:'minimal',nm:'미니멀 라인',pals:['snow','cream','navy','sky','lavender','sage'],voice:['modern','serif'],hero:'icon',soft:'lines',bg:{glow:'diag',pt:'graphPaper',ptz:0.04,pto:0.045},kick:'caps',deco:'none'}
];
var AFF={'개업·오픈':['classic','glow','glass','sale','confetti','ribbon','block','photo'],'축하':['classic','elegant','confetti','glass','ribbon','soft','photo','neon'],'환영':['people','glass','classic','soft','ribbon','minimal','paper'],
 '졸업·입학':['classic','elegant','confetti','photo','soft','people'],'행사·축제':['glow','neon','confetti','people','photo','classic','block','glass'],'세일·할인':['sale','glow','block','classic','neon','ribbon'],
 '모집·채용':['people','photo','glass','minimal','block','stripe'],'안내·공지':['stripe','minimal','classic','paper','glass','block'],'감사·인사':['elegant','soft','paper','glass','ribbon','classic'],
 '명절·시즌':['elegant','glow','confetti','soft','neon','paper'],'가게 홍보':['photo','block','sale','paper','glass','neon']};
var LIST=[],TPL={};(function(){var used={},cnt={};MSG.forEach(function(M,i){var fl=AFF[M.cat],take=[];for(var j=0;j<fl.length&&take.length<6;j++){var f=fl[(i+j)%fl.length];if(take.indexOf(f)<0)take.push(f)}
  take.forEach(function(fid,j){var Fm=FAMS.filter(function(x){return x.id===fid})[0];var fonts=[];Fm.voice.forEach(function(v){VOICE[v].forEach(function(f){fonts.push(f.concat([v]))})});
   var pal,font,ok=false;for(var t=0;t<300&&!ok;t++){pal=Fm.pals[(i+j*2+t)%Fm.pals.length];font=fonts[(i*3+j+Math.floor(t/Fm.pals.length))%fonts.length];if(!used[fid+'|'+pal+'|'+font[0]+font[1]])ok=true}
   used[fid+'|'+pal+'|'+font[0]+font[1]]=1;var id='m'+String(i+1).padStart(2,'0')+'-'+fid;TPL[id]={id:id,M:M,fam:Fm,pal:pal,font:font};
   LIST.push({id:id,name:M.t.replace(/\n/g,' ')+' · '+Fm.nm,cat:M.cat,kw:M.k+' '+M.s+' '+Fm.nm+' '+PALN[pal],ph:Fm.hero==='photo'?1:0,pe:Fm.hero==='peeps'||(M.pe&&Fm.hero==='photo')?1:0,e3:/pair|emoji|photo/.test(Fm.hero)?1:0})})});
 var by={};LIST.forEach(function(x){(by[x.cat]=by[x.cat]||[]).push(x)});var mixed=[],any=true;while(any){any=false;CATS.forEach(function(c){if(by[c]&&by[c].length){mixed.push(by[c].shift());any=true}})}LIST=mixed})();
function sub(s,V){return String(s||'').replace(/\{org\}/g,V.org||'').replace(/\{tel\}/g,V.tel||'').replace(/\{date\}/g,V.date||'')}
function decoSpec(kind,P,n){var c=P.dark?K.hexA(P.acc,0.9):P.acc,sw=Math.max(1.2,n*0.004);
 switch(kind){case 'spark':return [{e:{t:'line',k:'spark',c:c,fill:c,sw:sw},s:0.09},{e:{t:'line',k:'plus',c:P.dark?K.hexA('#FFFFFF',0.7):P.acc3||P.acc,sw:sw*1.2},s:0.06}];
  case 'plus':return [{e:{t:'line',k:'plus',c:c,sw:sw*1.3},s:0.06},{e:{t:'line',k:'spark',c:P.acc3||c,fill:P.acc3||c,sw:sw},s:0.08}];
  case 'burst':return [{e:{t:'line',k:'burst',c:P.dark?'#FFFFFF':P.acc,sw:sw*1.6},s:0.1},{e:{t:'line',k:'spark',c:P.acc,fill:P.acc,sw:sw},s:0.07}];
  case 'star':return [{e:{t:'line',k:'star',c:P.acc,fill:P.acc,sw:sw},s:0.08},{e:{t:'line',k:'heart',c:P.acc3||P.acc,fill:P.acc3||P.acc,sw:sw},s:0.07}];
  case 'squig':return [{e:{t:'line',k:'squig',c:P.acc,sw:sw*1.4},s:0.14},{e:{t:'line',k:'spark',c:P.acc3||P.acc,fill:P.acc3||P.acc,sw:sw},s:0.06}];
  default:return []}}
function build(id,F,V){var R0=TPL[id];if(!R0)return {bg:'#fff',items:[]};var M=R0.M,Fm=R0.fam,P=Object.assign({},PAL[R0.pal]),fH=R0.font,voice=fH[2],fB=BODY[voice];
 var W=F.W,H=F.H,n=Math.min(W,H),Z=F.zone||{x:0,y:0,w:W,h:H},items=[],occ=[];P.line=P.dark?K.hexA('#FFFFFF',0.35):K.hexA(P.acc,0.45);
 var a=Z.w/Z.h,L=a>=6.5?'x':a>=2.1?'w':a>=0.8?'b':'t';
 var bgSpec=K.bg(P,Fm.bg);
 /* 배경 장식 */
 if(Fm.soft==='bands'){var bh=Math.max(2,n*0.03);if(L==='t'){var by=[Z.y,Z.y+Z.h-bh*2.4];}items.push({t:'shape',k:'rect',x:-60,y:L==='t'?Z.y-bh*2:n*0.025,w:W+120,h:bh,fill:P.acc,lock:true,role:'soft'},{t:'shape',k:'rect',x:-60,y:L==='t'?Z.y+Z.h+bh:H-n*0.025-bh,w:W+120,h:bh,fill:P.acc,lock:true,role:'soft'})}
 else if(Fm.soft==='caps'){var cw=L==='t'?W:Math.min(W*0.08,H*0.5),chh=L==='t'?Math.min(H*0.05,W*0.25):H;var sp=Math.max(6,(L==='t'?chh:cw)*0.5);
  [[0,0],[L==='t'?0:W-cw,L==='t'?H-chh:0]].forEach(function(p){var g='';var w2=L==='t'?W:cw,h2=L==='t'?chh:H;for(var x=-h2;x<w2+h2;x+=sp*2)g+='M'+(p[0]+x)+' '+(p[1]+h2)+' L'+(p[0]+x+sp)+' '+(p[1]+h2)+' L'+(p[0]+x+sp+h2)+' '+p[1]+' L'+(p[0]+x+h2)+' '+p[1]+' Z ';items.push({t:'shape',k:'rect',x:p[0],y:p[1],w:w2,h:h2,fill:P.acc,lock:true,role:'soft'});
   items.push({t:'pattern',kind:'stripes',x:p[0],y:p[1],w:w2,h:h2,s:sp*2,r:0.5,a:-35,c:P.bg[0],lock:true,role:'soft'})});
  if(L!=='t'){Z=K.rect(Math.max(Z.x,cw+n*0.06),Z.y,Math.min(Z.w,W-2*cw-n*0.12),Z.h)}else{Z=K.rect(Z.x,Math.max(Z.y,chh+n*0.05),Z.w,Math.min(Z.h,H-2*chh-n*0.1))}}
 else if(Fm.soft==='lines'){var lw2=Math.max(1,n*0.006);var lx=Math.min(Z.x,W-Z.x-Z.w);items.push({t:'shape',k:'rect',x:lx,y:Z.y-n*0.02,w:W-2*lx,h:lw2,fill:P.acc,lock:true,role:'soft'},{t:'shape',k:'rect',x:lx,y:Z.y+Z.h+n*0.02-lw2,w:W-2*lx,h:lw2,fill:P.acc,lock:true,role:'soft'})}
 else if(Fm.soft&&Fm.soft!=='none')items=items.concat(K.softPair(F,P,Fm.soft,P.dark?0.28:0.3));
 if(Fm.frame==='double'){var lw=Math.max(1,n*0.006),m1=Math.min(Z.x,Z.y)*0.45;items.push({t:'shape',k:'rect',x:m1,y:m1,w:W-2*m1,h:H-2*m1,fill:null,stroke:P.acc,sw:lw,lock:true,role:'frame'},{t:'shape',k:'rect',x:m1+lw*3,y:m1+lw*3,w:W-2*m1-lw*6,h:H-2*m1-lw*6,fill:null,stroke:P.acc,sw:lw*0.5,lock:true,role:'frame'})}
 if(Fm.frame==='neon'){var m2=Math.min(Z.x,Z.y)*0.5;items.push({t:'shape',k:'round',x:m2,y:m2,w:W-2*m2,h:H-2*m2,r:n*0.08,fill:null,stroke:P.acc,sw:Math.max(2,n*0.012),sh:{c:P.acc,b:n*0.04,x:0,y:0},lock:true,role:'frame'})}
 /* 글자 줄 */
 var title=L==='t'?M.tt:(L==='b'&&M.tt.split('\n').length<=2?M.tt:M.t);var nl=title.split('\n').length;
 var titleRow={k:'title',tx:title,u:1,n:nl,f:fH[0],wt:fH[1],c:P.ink,lh:1.08};var nm=Fm.name||{};
 if(nm.st==='dark')titleRow.st={c:P.dark?K.mix(P.bg[0],'#000000',0.5):P.ink,w:0.06};if(nm.st==='light')titleRow.st={c:P.dark?K.mix(P.bg[0],'#000000',0.5):'#FFFFFF',w:0.08};
 if(nm.sh==='glow')titleRow.sh={c:K.hexA(P.acc,0.55),b:0.16};if(P.vivid&&!nm.st&&!nm.sh)titleRow.sh={c:'rgba(20,16,60,.25)',b:0.1,y:0.03};if(nm.ul)titleRow.ul={k:nm.ul,c:P.acc};
 var kickRow=null;if(Fm.kick==='pill'){kickRow={k:'kicker',tx:M.k,u:0.42,f:'Pretendard Variable',wt:700,ls:/[A-Z]/.test(M.k)?100:0,pill:{fill:P.vivid?'#FFFFFF':P.acc}};kickRow.pill.tc=K.readable([P.vivid?P.bg[0]:(P.dark?P.bg[0]:'#FFFFFF'),P.ink,'#FFFFFF','#1A1240'],[kickRow.pill.fill]);}
 else if(Fm.kick==='caps'||Fm.kick==='line')kickRow={k:'kicker',tx:Fm.kick==='line'?'— '+M.k+' —':M.k,u:0.34,f:fB[0],wt:700,c:K.readable([P.dark?P.acc:P.sub,P.sub,P.ink],P.bg),ls:/[A-Z]/.test(M.k)?220:60};
 else if(Fm.kick==='capsko')kickRow={k:'kicker',tx:M.k,u:0.34,f:fB[0],wt:700,c:P.sub,ls:60};
 var subRow={k:'sub',tx:sub(M.s,V),u:L==='w'?0.3:0.36,f:fB[0],wt:fB[1],c:P.dark?P.sub:P.sub};var infRow={k:'info',tx:sub(M.inf,V),u:L==='w'?0.27:0.3,f:fB[0],wt:Math.max(500,fB[1]-100),c:P.dark?P.sub:P.ink};
 var rows=L==='x'?[titleRow,infRow]:[kickRow,titleRow,subRow,infRow].filter(Boolean);
 if(L==='x'&&Z.h<120)rows=[titleRow];
 if(L!=='x'&&n<120)rows=[titleRow];else if(L!=='x'&&n<340){infRow.u=0.44;rows=[titleRow,infRow]}else if(L!=='x'&&n<480)rows=[kickRow,titleRow,infRow].filter(Boolean);
 /* 그림 */
 var heroes=[],hk=Fm.hero,badge=M.badge;
 function emo(e,back){return {kind:'emoji',id:e,back:back||Fm.heroBack||'none'}}
 if(hk==='pair'){heroes=[emo(M.em[0]),emo(M.em[1])]}
 else if(hk==='emoji-badge'){heroes=[emo(M.em[0]),badge?{kind:'badge',tx:badge,f:'Black Han Sans',fill:P.acc,tc:K.readable([P.dark?P.bg[0]:'#FFFFFF',P.ink,'#FFFFFF','#1A1240'],[P.acc]),shape:'burst'}:emo(M.em[1])]}
 else if(hk==='photo'){heroes=[{kind:'photo',shape:'circle',ring:1,shadow:1},badge?{kind:'badge',tx:badge,f:'Black Han Sans',fill:P.acc,tc:K.readable([P.dark?P.bg[0]:'#FFFFFF',P.ink,'#FFFFFF','#1A1240'],[P.acc]),shape:'seal'}:emo(M.em[0],'disc')]}
 else if(hk==='peeps'){var pp=M.pe||['p01','p02','p03','p04','p05','p06'][M.i%6];var pp2=['p09','p11','p13','p15','p16','p12'][M.i%6];heroes=[{kind:'peep',id:pp,back:'disc'},{kind:'peep',id:pp2,back:'disc',flip:1}]}
 else if(hk==='icon'){heroes=[{kind:'icon',id:M.ti,back:'square',c:'#FFFFFF'}]}
 if(n<120&&L!=='x'&&heroes.length>1&&M.t.length>9)heroes=heroes.slice(0,1);
 var G=Math.max(Math.max(24,n*0.03)*1.4,n*0.05),card=n<340?null:Fm.card,tb,hbs=[];if(card)G*=1.5;
 var al='center';
 if(L==='t'){var hs=Math.min(Z.w*0.6,Z.h*0.2);var top=heroes[0],bot=heroes[1];var y0=Z.y,y1=Z.y+Z.h;
  if(hk==='icon'){hs=Math.min(Z.w*0.36,Z.h*0.12)}
  if(top){hbs.push([top,K.rect(Z.x+(Z.w-hs)/2,y0,hs,hs)]);y0+=hs+G}if(bot&&(Z.h/Z.w>2.2)){var hs2=hs*0.85;hbs.push([bot,K.rect(Z.x+(Z.w-hs2)/2,y1-hs2,hs2,hs2)]);y1-=hs2+G}
  var cp=card?Z.w*0.08:0;tb=K.textBlock(K.inset(K.rect(Z.x,y0,Z.w,y1-y0),cp,cp),rows,{al:'center',maxHn:Z.w*(heroes.length?0.3:0.42)})}
 else if(L==='b'){var hs3=Math.min(Z.h*0.36,Z.w*0.4);if(hk==='icon')hs3=Z.h*0.22;var row=heroes.slice(0,hk==='peeps'||hk==='pair'?2:1);
  if(row.length===2){var gx=hs3*0.25;hbs.push([row[0],K.rect(Z.x+Z.w/2-hs3-gx/2,Z.y,hs3,hs3)]);hbs.push([row[1],K.rect(Z.x+Z.w/2+gx/2,Z.y,hs3,hs3)])}else if(row.length)hbs.push([row[0],K.rect(Z.x+(Z.w-hs3)/2,Z.y,hs3,hs3)]);
  var yy=Z.y+(row.length?hs3+G:0),cp2=card?Z.h*0.05:0;tb=K.textBlock(K.inset(K.rect(Z.x,yy,Z.w,Z.y+Z.h-yy),cp2,cp2),rows,{al:'center'})}
 else{var hs4=Math.min(Z.h*(L==='x'?1:0.92),Z.w*0.2);if(hk==='icon')hs4=Math.min(Z.h*0.7,Z.w*0.16);var lft=heroes[0],rgt=heroes[1]||null;var x0=Z.x,x1=Z.x+Z.w;
  if(Fm.blocks&&Z.x+Z.w>W*0.8){var bw=Math.min(W*0.22,hs4*1.5);items.push({t:'shape',k:'rect',x:-60,y:-60,w:bw+60,h:H+120,fill:{g:[P.acc2,K.mix(P.acc2,P.acc,0.25)],a:90},lock:true,role:'soft'},{t:'shape',k:'rect',x:W-bw,y:-60,w:bw+60,h:H+120,fill:{g:[K.mix(P.acc2,P.acc,0.25),P.acc2],a:90},lock:true,role:'soft'});hs4=Math.min(hs4,bw*0.8,(bw-Z.x)*0.9);var lc=Math.max(Z.x+hs4/2,bw/2),rc=Math.min(Z.x+Z.w-hs4/2,W-bw/2);
   if(lft)hbs.push([lft,K.rect(lc-hs4/2,Z.y+(Z.h-hs4)/2,hs4,hs4)]);if(rgt)hbs.push([rgt,K.rect(rc-hs4/2,Z.y+(Z.h-hs4)/2,hs4,hs4)]);x0=Math.max(x0,bw+G);x1=Math.min(x1,W-bw-G)}
  else{if(lft){hbs.push([lft,K.rect(Z.x,Z.y+(Z.h-hs4)/2,hs4,hs4)]);x0+=hs4+G}if(rgt){hbs.push([rgt,K.rect(Z.x+Z.w-hs4,Z.y+(Z.h-hs4)/2,hs4,hs4)]);x1-=hs4+G}else if(lft&&hk!=='icon'){x1-=0}}
  var cp3=card?Math.min(Z.h*0.1,(x1-x0)*0.05):0;if(hk==='icon'){x1-=hs4+G}tb=K.textBlock(K.inset(K.rect(x0,Z.y,x1-x0,Z.h),cp3,cp3),rows,{al:'center',gapU:0.2,maxHn:Z.h*(L==='x'?0.7:0.5)})}
 /* 리본·카드 */
 if(Fm.ribbon&&tb){var tbd=tb.bands.filter(function(b){return b.k==='title'})[0];if(tbd){var rp=tb.Hn*0.5,rw=Math.min(tbd.w+rp*2,(L==='t'?W:Z.w+rp*2));var rx=tbd.x+tbd.w/2-rw/2;items.push({t:'shape',k:'ribbon',x:rx,y:tbd.y-rp*0.5,w:rw,h:tbd.h+rp,fill:P.acc2,lock:true,role:'card'});
   tb.items.forEach(function(it){if(it.name==='title'){it.x+=rp*0.9;it.w-=rp*1.8;it.c=P.dark?P.ink:P.ink}})}}
 if(card&&tb){var cpp=tb.Hn*0.45,cb=K.rect(tb.box.x-cpp,tb.box.y-cpp,tb.box.w+2*cpp,tb.box.h+2*cpp);
  if(card==='glass')items.push({t:'shape',k:'round',x:cb.x,y:cb.y,w:cb.w,h:cb.h,r:Math.min(cb.w,cb.h)*0.14,fill:P.dark?K.hexA('#FFFFFF',0.12):K.hexA('#FFFFFF',0.66),stroke:K.hexA('#FFFFFF',P.dark?0.3:0.9),sw:Math.max(1,n*0.004),sh:{c:'rgba(30,34,90,.12)',b:n*0.06,x:0,y:n*0.02},lock:true,role:'card'});
  else items.push({t:'shape',k:'round',x:cb.x,y:cb.y,w:cb.w,h:cb.h,r:Math.min(cb.w,cb.h)*0.08,fill:'#FFFFFF',sh:{c:'rgba(30,34,90,.10)',b:n*0.05,x:0,y:n*0.02},lock:true,role:'card'});
  occ.push(cb)}
 hbs.forEach(function(h){items=items.concat(K.hero(h[0],h[1],P));occ.push(K.inset(h[1],-n*0.01))});
 if(tb){items=items.concat(tb.items);tb.bands.forEach(function(b){occ.push(b)})}
 if(Fm.deco&&Fm.deco!=='none'){var cands=L==='t'?[[0.15,0.05],[0.12,0.3],[0.1,0.6],[0.2,0.85]]:L==='b'?[[0.08,0.1],[0.1,0.8],[0.06,0.45],[0.2,0.06]]:[[0.03,0.2],[0.02,0.75],[0.1,0.12],[0.12,0.86],[0.25,0.1],[0.3,0.88]];
  items=items.concat(K.decoPairs(F,occ,decoSpec(Fm.deco,P,n),cands,{max:2,ok:K.withinRect(K.inset(K.rect(0,0,W,H),Math.min(Z.x,Z.y)*0.8))}))}
 return {bg:bgSpec,items:items}}

/* 현수막 크기 (mm) + 웹 배너 (px) */
function wideF(id,w,h,label,grp){return {id:id,group:grp||'가로 현수막',label:label||('가로 현수막 '+w+'×'+h+'mm'),short:'가로현수막',W:w,H:h,kind:'wide',zone:{x:70,y:Math.round(h*.07),w:w-140,h:Math.round(h*.86)},
 note:'분홍 점선 밖은 고리(아일렛)·각목 자리라 중요한 글자는 안쪽에 둬요',guides:[{x:50,y:50,w:w-100,h:h-100,color:'#E0457B'}]}}
function tallF(id,w,h,label,grp,top,bot,lab1,lab2,short){var sl=/봉/.test(lab1)?'봉 자리':'가려짐';var g=[{x:0,y:0,w:w,h:top,label:lab1,sl:lab1?sl:'',color:'#D9822B',fill:'rgba(217,130,43,.14)',lpos:'inbottom'},{x:0,y:h-bot,w:w,h:bot,label:lab2,sl:sl,color:'#D9822B',fill:'rgba(217,130,43,.14)'}];
 return {id:id,group:grp,label:label,short:short,W:w,H:h,kind:'tall',zone:{x:Math.round(w*.07),y:top+Math.round(w*.05),w:Math.round(w*.86),h:h-top-bot-Math.round(w*.1)},guides:g}}
var FORMATS=[
 wideF('w5009',5000,900,'가로 현수막 5000×900mm (가장 흔함)'),wideF('w5007',5000,700),wideF('w4009',4000,900),wideF('w4007',4000,700),wideF('w3009',3000,900),wideF('w3007',3000,700),wideF('w2006',2000,600,'실내 현수막 2000×600mm'),wideF('w1505',1500,500,'실내 현수막 1500×500mm'),
 tallF('xb',600,1800,'X배너 600×1800mm','배너·족자',90,140,'위 거치대 걸이에 가려져요','아래 거치대 걸이에 가려져요','X배너'),
 tallF('ru',850,2000,'롤업 배너 850×2000mm','배너·족자',30,130,'','받침대 안으로 들어가요','롤업배너'),
 tallF('jj6',600,1600,'족자 600×1600mm','배너·족자',60,60,'위 봉(막대) 자리','아래 봉(막대) 자리','족자'),
 tallF('jj9',900,1800,'족자 900×1800mm','배너·족자',60,60,'위 봉(막대) 자리','아래 봉(막대) 자리','족자'),
 {id:'v905',group:'배너·족자',label:'세로 현수막 900×5000mm',short:'세로현수막',W:900,H:5000,kind:'tall',zone:{x:70,y:200,w:760,h:4600},guides:[{x:50,y:50,w:800,h:4900,label:'고리 자리 — 글자는 안쪽에',sl:'',color:'#E0457B'}]},
 {id:'sash',group:'어깨띠',label:'어깨띠 1800×160mm',short:'어깨띠',W:1800,H:160,kind:'sash',zone:{x:60,y:15,w:780,h:130},lines:[{x1:900,y1:0,x2:900,y2:160,label:'접히는 선',color:'#D9822B'}],guides:[{x:60,y:15,w:780,h:130,label:'앞면',color:'#E0457B',lpos:'below'},{x:960,y:15,w:780,h:130,label:'뒷면',color:'#8B5CF6',lpos:'below'}]}
];
function makeCustom(w,h){var r=w/h,id='c'+w+'x'+h,lab='직접 크기 '+w+'×'+h+'mm';if(r>=8)return {id:id,label:lab,short:'직접크기',W:w,H:h,kind:'sash',zone:{x:h*.4,y:h*.1,w:w/2-h*.8,h:h*.8}};
 if(r>=1.6){var f=wideF(id,w,h,lab);f.short='직접크기';return f}var m=Math.round(Math.min(w,h)*.07);return {id:id,label:lab,short:'직접크기',W:w,H:h,kind:'tall',zone:{x:m,y:m,w:w-2*m,h:h-2*m},guides:[{x:50,y:50,w:w-100,h:h-100,label:'중요한 글자는 점선 안쪽에',color:'#E0457B'}]}}
 
var WEBF=[['wb-hero','홈페이지 메인 배너 1920×600',1920,600],['wb-og','링크 공유·SNS 광고 1200×628',1200,628],['wb-sq','인스타그램 광고 1080×1080',1080,1080],['wb-st','스토리 광고 1080×1920',1080,1920],['wb-bb','빌보드 970×250',970,250],['wb-lb','리더보드 728×90',728,90],['wb-lr','큰 직사각형 336×280',336,280],['wb-mr','중간 직사각형 300×250',300,250],['wb-hp','하프 페이지 300×600',300,600],['wb-sky','스카이스크래퍼 160×600',160,600],['wb-mb','모바일 배너 320×100',320,100]];
WEBF.forEach(function(x){var m=Math.max(6,Math.round(Math.min(x[2],x[3])*0.06));FORMATS.push({id:x[0],group:'웹 배너 (px)',label:x[1]+'px',short:x[0].replace('wb-','웹배너_'),W:x[2],H:x[3],unit:'px',kind:'web',zone:{x:m,y:m,w:x[2]-2*m,h:x[3]-2*m},note:'웹용 그림이라 픽셀 크기 그대로 PNG·JPG로 저장해요'})});

window.HLBN={formats:FORMATS,cats:CATS,list:LIST,build:build,K:K,count:LIST.length,makeCustom:makeCustom};
})();
