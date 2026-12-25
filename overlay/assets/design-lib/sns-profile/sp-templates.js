/* 홍라이프 SNS 프로필·커버 템플릿 (자동 배치 엔진 포함) — 디자인·글은 홍라이프가 새로 만든 것 */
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

/* SNS 프로필·커버 템플릿 정의 — 주제 25 × 디자인 계열 18 (색·글꼴 조합은 겹치지 않게 자동 배정) */
var PAL={
 lavender:{bg:['#F5F3FE','#E5E2FC'],ink:'#2A2670',sub:'#4F4FB8',acc:'#7365ED',acc2:'#DCD8FB',acc3:'#AC95F0',card:'#FFFFFF'},
 sky:{bg:['#F0F8FD','#D8EAFB'],ink:'#0F3460',sub:'#2563A8',acc:'#4484ED',acc2:'#D4E5FA',acc3:'#88CFF1',card:'#FFFFFF'},
 mint:{bg:['#EFFAF6','#D5F0E6'],ink:'#0F4D3F',sub:'#127661',acc:'#1CB0A0',acc2:'#CAECE1',acc3:'#88CFF1',card:'#FFFFFF'},
 peach:{bg:['#FDF4F0','#FBE3D7'],ink:'#5A2238',sub:'#B83D0C',acc:'#F27E59',acc2:'#F9D9CA',acc3:'#F2AFD3',card:'#FFFFFF'},
 rose:{bg:['#FEF2F6','#FCE0EB'],ink:'#7A1D4A',sub:'#BE185D',acc:'#E45099',acc2:'#FAD5E3',acc3:'#C8BBF7',card:'#FFFFFF'},
 lemon:{bg:['#FDFBED','#F8ECBC'],ink:'#2F2A6B',sub:'#5B4FD6',acc:'#E6AC16',acc2:'#F3E196',acc3:'#AC95F0',card:'#FFFFFF'},
 lilac:{bg:['#F9F3FE','#EBE0FC'],ink:'#4C1D95',sub:'#7C3AED',acc:'#A85DEF',acc2:'#E9D9FB',acc3:'#EBB2F5',card:'#FFFFFF'},
 aqua:{bg:['#ECFAFD','#D1EFF5'],ink:'#0B4A5E',sub:'#0E708B',acc:'#10AFCA',acc2:'#C8ECF4',acc3:'#8C95ED',card:'#FFFFFF'},
 creamblue:{bg:['#FEFCF7','#F0F3FD'],ink:'#1E2A5A',sub:'#3D4FB0',acc:'#5660CE',acc2:'#E2E6FC',acc3:'#E09920',card:'#FFFFFF'},
 sage:{bg:['#F3F9F2','#DCEEDB'],ink:'#1F3D2B',sub:'#2F7350',acc:'#3FA06A',acc2:'#D0EAD6',acc3:'#9DC6F3',card:'#FFFFFF'},
 coral:{bg:['#FDF3F1','#FBDDD6'],ink:'#3F1D5A',sub:'#B6361F',acc:'#EA6554',acc2:'#F9D3CB',acc3:'#906AE8',card:'#FFFFFF'},
 periwinkle:{bg:['#F2F3FD','#DEE2FB'],ink:'#232A6B',sub:'#4C55C9',acc:'#5B5FC7',acc2:'#D7DAF6',acc3:'#49B6E7',card:'#FFFFFF'},
 butter:{bg:['#FDF8EA','#E7F0FC'],ink:'#1D3A6E',sub:'#2868CD',acc:'#3771CE',acc2:'#F6E2AA',acc3:'#EEB258',card:'#FFFFFF'},
 berry:{bg:['#FCF2FD','#F0E1FC'],ink:'#581C87',sub:'#AC20BC',acc:'#D34EE7',acc2:'#F2D5F9',acc3:'#8C95ED',card:'#FFFFFF'},
 snow:{bg:['#FFFFFF','#F1F4FD'],ink:'#111A44',sub:'#3A4BB8',acc:'#3A4BB8',acc2:'#E4E9FC',acc3:'#906AE8',card:'#FFFFFF'},
 navy:{dark:1,bg:['#1D2451','#2A2F8F'],ink:'#FFFFFF',sub:'#C9CEFF',acc:'#F6C556',acc2:'#3A43B8',acc3:'#888DF1',card:'#FFFFFF'},
 midnight:{dark:1,bg:['#191539','#442B7A'],ink:'#FFFFFF',sub:'#DACBFF',acc:'#AA91F4',acc2:'#3B2A85',acc3:'#E87EB5',card:'#FFFFFF'},
 ocean:{dark:1,bg:['#0F324E','#1D6899'],ink:'#FFFFFF',sub:'#BFE8FF',acc:'#42B9EE',acc2:'#18547B',acc3:'#ADEDF4',card:'#FFFFFF'},
 forest:{dark:1,bg:['#14342B','#1F5C46'],ink:'#F2FFF8',sub:'#B6EBD2',acc:'#74E1B6',acc2:'#1C4A3B',acc3:'#F3E094',card:'#FFFFFF'},
 plum:{dark:1,bg:['#31173F','#6D2A6F'],ink:'#FFFFFF',sub:'#F5C7F0',acc:'#EE78B6',acc2:'#4F245F',acc3:'#C08FF1',card:'#FFFFFF'},
 cobalt:{dark:1,bg:['#1A358D','#4265D7'],ink:'#FFFFFF',sub:'#ECF1FF',acc:'#F7DB6E',acc2:'#3051B6',acc3:'#9DC6F3',card:'#FFFFFF'},
 wine:{dark:1,bg:['#3F1225','#7A1F40'],ink:'#FFF5F8',sub:'#FFC7D9',acc:'#F995B3',acc2:'#5E1A37',acc3:'#F1BA80',card:'#FFFFFF'},
 teal:{dark:1,bg:['#0B353B','#166167'],ink:'#FFFFFF',sub:'#B7F0F0',acc:'#35CCB9',acc2:'#134E53',acc3:'#AC95F0',card:'#FFFFFF'},
 indigo:{dark:1,bg:['#0E1230','#22285E'],ink:'#FFFFFF',sub:'#C9CEFF',acc:'#2CCBE4',acc2:'#262C6B',acc3:'#906AE8',card:'#FFFFFF'},
 violetpop:{dark:1,vivid:1,bg:['#6E58D4','#8859DC'],ink:'#FFFFFF',sub:'#FEFEFF',acc:'#F7DF64',acc2:'#866CEF',acc3:'#F495D4',card:'#FFFFFF'},
 tangerine:{dark:1,vivid:1,bg:['#DD6834','#EB9B4F'],ink:'#170A33',sub:'#26124A',acc:'#3A2FA0',acc2:'#ED8F5C',acc3:'#F7EBB0',card:'#FFFFFF'},
 hotpink:{dark:1,vivid:1,bg:['#CC3B78','#CE337A'],ink:'#FFFFFF',sub:'#FFFEFE',acc:'#442AC1',acc2:'#EF6FA8',acc3:'#F0DA6B',card:'#FFFFFF'},
 greenpop:{dark:1,vivid:1,bg:['#207D52','#3C7F5C'],ink:'#FFFFFF',sub:'#FEFFFE',acc:'#1F4191',acc2:'#30A46C',acc3:'#F3E886',card:'#FFFFFF'},
 bluepop:{dark:1,vivid:1,bg:['#3B62BD','#4073CF'],ink:'#FFFFFF',sub:'#FEFEFF',acc:'#F6D356',acc2:'#4272DD',acc3:'#C8BBF7',card:'#FFFFFF'},
 redpop:{dark:1,vivid:1,bg:['#BC4950','#D33741'],ink:'#FFFFFF',sub:'#FFFEFE',acc:'#F6D356',acc2:'#D85359',acc3:'#2B2D8F',card:'#FFFFFF'}
};
var PALN={lavender:'라벤더',sky:'하늘',mint:'민트',peach:'피치',rose:'로즈',lemon:'레몬',lilac:'라일락',aqua:'아쿠아',creamblue:'크림 블루',sage:'세이지',coral:'코랄',periwinkle:'페리윙클',butter:'버터 블루',berry:'베리',snow:'스노우',navy:'네이비',midnight:'미드나잇',ocean:'오션',forest:'포레스트',plum:'플럼',cobalt:'코발트',wine:'와인',teal:'딥 틸',indigo:'인디고',violetpop:'바이올렛',tangerine:'탠저린',hotpink:'핫핑크',greenpop:'그린',bluepop:'블루',redpop:'레드'};
var LIGHT=['lavender','sky','mint','peach','rose','lemon','lilac','aqua','creamblue','sage','coral','periwinkle','butter','berry','snow'],DARK=['navy','midnight','ocean','forest','plum','cobalt','wine','teal','indigo'],VIVID=['violetpop','tangerine','hotpink','greenpop','bluepop','redpop'];
var VOICE={
 bold:[['Jalnan',400],['Black Han Sans',400],['Gasoek One',400],['Do Hyeon',400],['TmonMonsori',400]],
 cute:[['Jua',400],['TmonMonsori',400],['Bagel Fat One',400],['Dongle',700],['Sunflower',700]],
 modern:[['Pretendard Variable',800],['Noto Sans KR',900],['Gothic A1',900],['IBM Plex Sans KR',700],['Sunflower',700],['Pretendard Variable',600]],
 serif:[['Gowun Batang',700],['Nanum Myeongjo',800],['Hahmlet',700],['Noto Serif KR',900],['Song Myung',400],['Diphylleia',400]],
 hand:[['Gaegu',700],['Single Day',400],['Yeon Sung',400],['Gamja Flower',400],['Dongle',700]]
};
var BODY={bold:['Pretendard Variable',500],cute:['Gowun Dodum',400],modern:['Pretendard Variable',500],serif:['Gowun Batang',400],hand:['Gowun Dodum',400]};
var THEMES=[
 ['vlog','일상 브이로그','브이로그·일상','DAILY VLOG','오늘의 기록',['1f4f7','1f3a5','1f33b'],'p01','video',['lavender','peach','sky','violetpop','midnight'],'브이로그 일상 vlog 데일리'],
 ['cook','요리 채널','음식·카페','COOKING','집밥 레시피',['1f373','1f957','1f35c'],'p03','tools-kitchen-2',['peach','coral','lemon','tangerine','redpop','butter'],'요리 레시피 집밥 먹방 음식'],
 ['cafe','카페','음식·카페','CAFE','오늘의 커피',['2615','1f370','1f9c1'],'p05','coffee',['creamblue','peach','lavender','navy','wine'],'카페 커피 디저트 가게'],
 ['bake','베이킹','음식·카페','BAKERY','오늘 구운 빵',['1f950','1f36a','1f382'],'p06','cake',['lemon','peach','rose','butter','coral'],'베이킹 빵 디저트 케이크 쿠키'],
 ['travel','여행 채널','여행·취미','TRAVEL','떠나는 기록',['2708-fe0f','1f9f3','1f5fa-fe0f'],'walker','plane',['sky','aqua','ocean','bluepop','butter'],'여행 해외 국내 trip'],
 ['camp','캠핑·등산','여행·취미','OUTDOOR','자연 속으로',['26fa','26f0-fe0f','1f3d5-fe0f'],'p08','tent',['sage','forest','mint','teal','greenpop'],'캠핑 등산 아웃도어 자연'],
 ['photo','사진 기록','여행·취미','PHOTO LOG','순간을 담아요',['1f4f8','1f305','1f308'],'p09','camera',['snow','periwinkle','indigo','midnight','sky'],'사진 포토 카메라 풍경'],
 ['game','게임 채널','게임·음악','GAMING','같이 플레이',['1f3ae','1f47e','1f579-fe0f'],'p10','device-gamepad-2',['indigo','midnight','violetpop','navy','cobalt'],'게임 게이머 방송 스트리머'],
 ['music','음악 채널','게임·음악','MUSIC','오늘의 플레이리스트',['1f3a7','1f3b8','1f3b5'],'p11','music',['plum','midnight','lilac','hotpink','berry'],'음악 노래 커버 플레이리스트'],
 ['study','공부 채널','공부·IT','STUDY WITH ME','함께 공부해요',['1f4da','270f-fe0f','1f4dd'],'p02','book',['periwinkle','snow','sky','navy','creamblue'],'공부 스터디 수험 시험'],
 ['tech','IT·리뷰','공부·IT','TECH REVIEW','솔직한 리뷰',['1f4bb','1f4f1','1f3a7'],'p07','device-laptop',['snow','indigo','cobalt','aqua','bluepop'],'IT 리뷰 전자기기 테크 언박싱'],
 ['money','재테크·경제','생활·정보','MONEY TALK','돈이 되는 정보',['1f4b0','1f4c8','1fa99'],'p14','pig-money',['navy','sage','forest','butter','greenpop'],'재테크 경제 주식 투자 돈'],
 ['tips','생활 꿀팁','생활·정보','LIFE TIPS','알아 두면 좋은',['1f4a1','1f9f9','1f9fa'],'p04','bulb',['lemon','mint','sky','butter','tangerine'],'생활 꿀팁 정보 살림'],
 ['book','독서 기록','공부·IT','BOOK CLUB','한 권의 문장',['1f4d6','1f4da','2615'],'p12','notebook',['creamblue','sage','wine','lavender','forest'],'독서 책 북클럽 리뷰'],
 ['beauty','뷰티 채널','뷰티·패션','BEAUTY','오늘의 메이크업',['1f484','1f485','2728'],'p13','sparkles',['rose','berry','lilac','plum','hotpink'],'뷰티 메이크업 화장품 스킨케어'],
 ['style','패션·스타일','뷰티·패션','STYLE','데일리 룩',['1f457','1f45f','1f45c'],'p15','shirt',['snow','rose','lilac','wine','redpop'],'패션 스타일 코디 옷 룩북'],
 ['pet','반려동물','가족·반려동물','PET LOVE','우리 집 막내',['1f436','1f431','1f43e'],'p16','paw',['peach','lemon','mint','tangerine','sky'],'반려동물 강아지 고양이 펫'],
 ['baby','육아 일기','가족·반려동물','BABY DIARY','자라는 하루',['1f476','1f9f8','1f37c'],'p06','baby-carriage',['sky','rose','lemon','lavender','aqua'],'육아 아기 엄마 아빠 가족'],
 ['fit','운동·헬스','운동·건강','WORKOUT','오늘도 운동',['1f4aa','1f3cb-fe0f','1f3c3'],'p08','barbell',['cobalt','redpop','indigo','greenpop','teal'],'운동 헬스 다이어트 피트니스'],
 ['wellness','건강·요가','운동·건강','WELLNESS','몸과 마음 챙김',['1f9d8','1f34e','1f957'],'p13','leaf',['mint','sage','aqua','teal','lavender'],'건강 요가 명상 웰니스'],
 ['art','그림·미술','여행·취미','ART STUDIO','오늘의 그림',['1f3a8','1f58c-fe0f','1f5bc-fe0f'],'p09','palette',['lilac','butter','berry','violetpop','coral'],'그림 미술 드로잉 일러스트'],
 ['shop','가게·쇼핑몰','가게·브랜드','SHOP','새로 들어온 상품',['1f6cd-fe0f','1f381','1f3f7-fe0f'],'p05','building-store',['coral','periwinkle','hotpink','navy','tangerine'],'가게 쇼핑몰 스토어 상점 브랜드'],
 ['flower','꽃집·플라워','가게·브랜드','FLOWER SHOP','꽃 한 다발',['1f490','1f337','1f338'],'p15','flower',['rose','sage','lilac','peach','plum'],'꽃집 플라워 꽃 선물'],
 ['class','강사·클래스','공부·IT','ONLINE CLASS','쉽게 배우는 수업',['1f393','1f4dd','1f4a1'],'teacher','school',['periwinkle','cobalt','sky','navy','bluepop'],'강사 강의 클래스 수업 학원'],
 ['plant','식물·가드닝','생활·정보','GREEN LIFE','초록 일상',['1fab4','1f331','1f33f'],'p12','plant-2',['sage','mint','forest','creamblue','greenpop'],'식물 가드닝 화분 반려식물']
].map(function(a){return {id:a[0],nm:a[1],cat:a[2],kick:a[3],kk:a[4],em:a[5],pe:a[6],ti:a[7],pals:a[8],kw:a[9]}});
var CATS=['브이로그·일상','음식·카페','여행·취미','게임·음악','공부·IT','생활·정보','뷰티·패션','가족·반려동물','운동·건강','가게·브랜드'];
/* 디자인 계열 */
var FAMS=[
 {id:'glow',nm:'글로우',pals:DARK.concat(['violetpop']),voice:['bold','modern'],hero:{kind:'emoji',back:'glow'},kick:'caps',al:'left',bg:{glow:'diag',pt:'fourPointStars',ptz:0.06,pto:0.06},soft:'none',deco:'spark',name:{sh:'glow'},frame:'none'},
 {id:'glass',nm:'글래스 카드',pals:LIGHT.concat(VIVID),voice:['modern','bold','cute'],hero:{kind:'emoji',back:'none'},kick:'pill',al:'left',bg:{glow:'corners',pt:'polkaDots',ptz:0.035},soft:'circles',card:'glass',deco:'plus',frame:'none'},
 {id:'ring',nm:'링 프로필',pals:LIGHT.concat(DARK),voice:['modern','serif','bold'],hero:{kind:'photo',shape:'circle',ring:1,shadow:1},kick:'capsko',al:'left',bg:{glow:'diag',pt:'plus',ptz:0.04},soft:'rings',deco:'spark',frame:'none'},
 {id:'arch',nm:'아치 사진',pals:LIGHT,voice:['serif'],hero:{kind:'photo',shape:'arch',ring:1},kick:'caps',al:'left',bg:{glow:'diag',pt:'graphPaper',ptz:0.05,pto:0.05},soft:'none',deco:'spark',frame:'double',name:{ul:'swoosh'}},
 {id:'bold',nm:'볼드 타이포',pals:VIVID.concat(['navy','cobalt','indigo']),voice:['bold'],hero:null,kick:'pill',al:'center',bg:{glow:'tb',pt:'diagonalLines',ptz:0.03,pto:0.06},soft:'bands',deco:'burst',name:{st:'dark'},frame:'none'},
 {id:'sticker',nm:'스티커 팝',pals:VIVID.concat(['lemon','peach','sky','rose']),voice:['cute','bold'],hero:{kind:'emoji',back:'sticker'},kick:'pill',al:'left',bg:{glow:'diag',pt:'bubbles',ptz:0.07},soft:'blobs',deco:'star',name:{st:'light'},frame:'none'},
 {id:'edit',nm:'에디토리얼',pals:['creamblue','snow','sage','navy','wine','forest','midnight','periwinkle'],voice:['serif'],hero:null,kick:'line',al:'center',bg:{glow:'center',pt:'graphPaper',ptz:0.06,pto:0.045},soft:'none',deco:'none',frame:'double',name:{ul:'bar'}},
 {id:'peep',nm:'사람 그림',pals:LIGHT,voice:['modern','cute','hand'],hero:{kind:'peep',back:'disc'},kick:'pill',al:'left',bg:{glow:'diag',pt:'wiggle',ptz:0.05},soft:'blobs',deco:'squig',frame:'none'},
 {id:'badge',nm:'앱 아이콘',pals:LIGHT.concat(['indigo','navy']),voice:['modern'],hero:{kind:'icon',back:'square'},kick:'capsko',al:'left',bg:{glow:'corners',pt:'graphPaper',ptz:0.04,pto:0.05},soft:'none',deco:'dots',frame:'none'},
 {id:'halo',nm:'헤일로',pals:LIGHT.concat(DARK),voice:['modern','cute','serif'],hero:{kind:'emoji',back:'dashed'},kick:'caps',al:'center',bg:{glow:'sides',pt:'topography',ptz:0.16,pto:0.05},soft:'rings',deco:'plus',frame:'none'},
 {id:'neon',nm:'네온 라인',pals:['indigo','midnight','plum','teal','navy','ocean'],voice:['bold','modern'],hero:{kind:'emoji',back:'ring'},kick:'caps',al:'left',bg:{glow:'corners',pt:'graphPaper',ptz:0.045,pto:0.06},soft:'none',deco:'spark',frame:'neon',name:{sh:'glow'}},
 {id:'paper',nm:'종이 노트',pals:['lemon','peach','mint','sky','rose','lavender','butter','sage'],voice:['hand','cute'],hero:{kind:'emoji',back:'none'},kick:'pill',al:'left',bg:{glow:'diag',pt:'polkaDots',ptz:0.03,pto:0.06},soft:'none',card:'paper',deco:'squig',frame:'none'},
 {id:'wave',nm:'물결',pals:['sky','aqua','mint','lavender','periwinkle','ocean','teal','bluepop'],voice:['cute','modern','hand'],hero:{kind:'emoji',back:'disc'},kick:'capsko',al:'center',bg:{glow:'center',pt:'wiggle',ptz:0.045,pto:0.05},soft:'waves',deco:'spark',frame:'none'},
 {id:'duo',nm:'투톤 사진',pals:LIGHT.concat(DARK),voice:['bold','modern'],hero:{kind:'photo',shape:'round',ring:1,shadow:1},kick:'pill',al:'left',bg:{glow:'diag',pt:'zigZag',ptz:0.03,pto:0.05},soft:'circles',deco:'zig',frame:'none'},
 {id:'mesh',nm:'그라데이션 메시',pals:VIVID.concat(DARK),voice:['bold','modern','cute'],hero:null,kick:'caps',al:'center',bg:{glow:'corners',pt:'overlappingCircles',ptz:0.06,pto:0.05},soft:'none',deco:'spark',name:{sh:'soft'},frame:'none'},
 {id:'corner',nm:'코너 프레임',pals:['snow','creamblue','periwinkle','sage','navy','midnight','lavender'],voice:['serif','modern'],hero:{kind:'emoji',back:'none'},kick:'caps',al:'left',bg:{glow:'diag',pt:'plus',ptz:0.03,pto:0.045},soft:'none',deco:'none',frame:'corners'},
 {id:'chips',nm:'태그 칩',pals:LIGHT,voice:['modern','cute'],hero:{kind:'emoji',back:'square'},kick:'pillicon',al:'left',bg:{glow:'corners',pt:'hexagons',ptz:0.05,pto:0.05},soft:'none',deco:'dots',frame:'none',tagPill:1},
 {id:'sun',nm:'선버스트',pals:VIVID.concat(['lemon','peach','coral','sky']),voice:['cute','bold'],hero:{kind:'emoji',back:'burst'},kick:'pill',al:'center',bg:{glow:'center',pt:'happyIntersection',ptz:0.05,pto:0.05},soft:'none',deco:'heart',name:{st:'light'},frame:'none'}
];
/* 템플릿 목록: 주제 × 계열, 색·글꼴은 겹치지 않게 */
var LIST=[],TPL={};(function(){var used={};THEMES.forEach(function(T,i){FAMS.forEach(function(Fm,j){var pals=Fm.pals.filter(function(p){return T.pals.indexOf(p)>=0});if(!pals.length)pals=Fm.pals;var fonts=[];Fm.voice.forEach(function(v){VOICE[v].forEach(function(f){fonts.push(f.concat([v]))})});
  var pal,font,ok=false;for(var t=0;t<400&&!ok;t++){pal=(t<pals.length*2?pals:Fm.pals)[(i+j*3+t)%(t<pals.length*2?pals.length:Fm.pals.length)];font=fonts[(i*5+j+Math.floor(t/2))%fonts.length];if(!used[Fm.id+'|'+pal+'|'+font[0]+font[1]])ok=true}
  used[Fm.id+'|'+pal+'|'+font[0]+font[1]]=1;var id=T.id+'-'+Fm.id;var h=Fm.hero;
  var rec={id:id,th:T,fam:Fm,pal:pal,font:font,emi:(i+j)%3};TPL[id]=rec;
  LIST.push({id:id,name:T.nm+' · '+Fm.nm,cat:T.cat,kw:T.kw+' '+Fm.nm+' '+PALN[pal]+' '+(h&&h.kind==='photo'?'사진 사진넣기 얼굴':'')+(h&&h.kind==='peep'?'사람 일러스트':''),ph:h&&h.kind==='photo'?1:0,pe:h&&h.kind==='peep'?1:0,e3:h&&h.kind==='emoji'?1:0})})});
 // 첫 화면부터 주제·디자인이 고루 섞이게 (대각선 순서)
 var nT=THEMES.length,nF=FAMS.length,fi={},ti={};FAMS.forEach(function(f,k){fi[f.id]=k});THEMES.forEach(function(t,k){ti[t.id]=k});
 LIST.sort(function(a,b){var A=TPL[a.id],B=TPL[b.id];var ka=((fi[A.fam.id]-ti[A.th.id])%nF+nF)%nF,kb=((fi[B.fam.id]-ti[B.th.id])%nF+nF)%nF;return ka-kb||ti[A.th.id]-ti[B.th.id]})})();

function decoSpec(kind,P,n){var c=P.dark?K.hexA(P.acc,0.9):P.acc,sw=Math.max(1.2,n*0.0035);
 switch(kind){case 'spark':return [{e:{t:'line',k:'spark',c:c,fill:c,sw:sw},s:0.05},{e:{t:'line',k:'plus',c:P.dark?K.hexA('#FFFFFF',0.7):P.acc3||P.acc,sw:sw*1.2},s:0.03}];
  case 'plus':return [{e:{t:'line',k:'plus',c:c,sw:sw*1.3},s:0.035},{e:{t:'line',k:'spark',c:P.acc3||c,fill:P.acc3||c,sw:sw},s:0.04}];
  case 'burst':return [{e:{t:'line',k:'burst',c:P.dark?'#FFFFFF':P.acc,sw:sw*1.6},s:0.06},{e:{t:'line',k:'spark',c:P.acc,fill:P.acc,sw:sw},s:0.04}];
  case 'star':return [{e:{t:'line',k:'star',c:P.acc,fill:P.acc,sw:sw},s:0.045},{e:{t:'line',k:'heart',c:P.acc3||P.acc,fill:P.acc3||P.acc,sw:sw},s:0.04}];
  case 'heart':return [{e:{t:'line',k:'heart',c:P.acc,fill:P.acc,sw:sw},s:0.04},{e:{t:'line',k:'spark',c:'#FFFFFF',fill:'#FFFFFF',sw:sw},s:0.04}];
  case 'squig':return [{e:{t:'line',k:'squig',c:P.acc,sw:sw*1.4},s:0.09},{e:{t:'line',k:'spark',c:P.acc3||P.acc,fill:P.acc3||P.acc,sw:sw},s:0.035}];
  case 'zig':return [{e:{t:'line',k:'zig',c:P.acc,sw:sw*1.4},s:0.08},{e:{t:'line',k:'plus',c:P.acc3||P.acc,sw:sw*1.2},s:0.03}];
  case 'dots':return [{e:{t:'line',k:'dots3',c:P.acc,sw:sw*3},s:0.06},{e:{t:'line',k:'plus',c:P.acc3||P.acc,sw:sw*1.2},s:0.03}];
  default:return []}}

function build(id,F,V){var R0=TPL[id];if(!R0)return {bg:'#fff',items:[]};var T=R0.th,Fm=R0.fam,P=Object.assign({},PAL[R0.pal]),fH=R0.font,voice=fH[2],fB=BODY[voice];
 var W=F.W,H=F.H,kind=F.kind,n=Math.min(W,H),items=[],occ=[],Z=F.zone||{x:0,y:0,w:W,h:H};
 if(P.dark){P.line=K.hexA('#FFFFFF',0.35)}else{P.line=K.hexA(P.acc,0.45)}
 var bgSpec=K.bg(P,Fm.bg);
 /* 배경 도형 (점대칭 짝) */
 if(Fm.soft&&Fm.soft!=='none')items=items.concat(K.softPair(F,P,Fm.soft,P.dark?0.28:0.3));
 /* 내용 칸 */
 var circle=kind==='circle',side=n,cx=W/2,cy=H/2,R,safeOk;
 if(circle){var q=side*0.66;R=K.rect(cx-q/2,cy-q/2,q,q);safeOk=K.withinCircle(cx,cy,side*0.47)}
 else{R=K.inset(Z,Math.min(Z.w,Z.h)*0.03);safeOk=K.withinRect(K.inset(K.rect(0,0,W,H),n*0.035))}
 /* 테두리 */
 var fr=Fm.frame,lw=Math.max(1.2,n*0.004);
 if(fr==='double'){if(circle){items.push({t:'shape',k:'circle',x:cx-side*0.485,y:cy-side*0.485,w:side*0.97,h:side*0.97,fill:null,stroke:P.line,sw:lw,lock:true,role:'frame'})}else{var fx=kind==='yt'?Z.x-Z.h*0.12:n*0.04,fy=kind==='yt'?Z.y-Z.h*0.12:n*0.04,fw=kind==='yt'?Z.w+Z.h*0.24:W-n*0.08,fh=kind==='yt'?Z.h*1.24:H-n*0.08;
   items.push({t:'shape',k:'rect',x:fx,y:fy,w:fw,h:fh,fill:null,stroke:P.line,sw:lw,lock:true,role:'frame'},{t:'shape',k:'rect',x:fx+n*0.012,y:fy+n*0.012,w:fw-n*0.024,h:fh-n*0.024,fill:null,stroke:P.line,sw:lw*0.6,lock:true,role:'frame'})}}
 else if(fr==='neon'){var nr=circle?null:(kind==='yt'?K.rect(Z.x-Z.h*0.1,Z.y-Z.h*0.1,Z.w+Z.h*0.2,Z.h*1.2):K.inset(K.rect(0,0,W,H),n*0.045));
  if(circle)items.push({t:'shape',k:'circle',x:cx-side*0.48,y:cy-side*0.48,w:side*0.96,h:side*0.96,fill:null,stroke:P.acc,sw:Math.max(2,n*0.008),sh:{c:P.acc,b:n*0.03,x:0,y:0},lock:true,role:'frame'});
  else items.push({t:'shape',k:'round',x:nr.x,y:nr.y,w:nr.w,h:nr.h,r:Math.min(nr.w,nr.h)*0.12,fill:null,stroke:P.acc,sw:Math.max(2,n*0.007),sh:{c:P.acc,b:n*0.03,x:0,y:0},lock:true,role:'frame'})}
 else if(fr==='corners'&&!circle){var m=kind==='yt'?null:n*0.05,cl=n*0.09,cr=kind==='yt'?K.rect(Z.x-Z.h*0.1,Z.y-Z.h*0.1,Z.w+Z.h*0.2,Z.h*1.2):K.rect(m,m,W-2*m,H-2*m);
  [[cr.x,cr.y,1,1],[cr.x+cr.w,cr.y,-1,1],[cr.x,cr.y+cr.h,1,-1],[cr.x+cr.w,cr.y+cr.h,-1,-1]].forEach(function(c){items.push({t:'path',d:'M '+(c[0]+c[2]*cl)+' '+c[1]+' L '+c[0]+' '+c[1]+' L '+c[0]+' '+(c[1]+c[3]*cl),x:Math.min(c[0],c[0]+c[2]*cl),y:Math.min(c[1],c[1]+c[3]*cl),fill:null,stroke:P.acc,sw:Math.max(1.5,n*0.006),lock:true,role:'frame'})})}
 else if(fr==='corners'&&circle){items.push({t:'shape',k:'circle',x:cx-side*0.47,y:cy-side*0.47,w:side*0.94,h:side*0.94,fill:null,stroke:P.acc,sw:lw,da:[side*0.01,side*0.016],lock:true,role:'frame'})}
 /* 글자 줄 */
 var name=V.name||' ',tag=V.tag||' ',sub=V.sub||' ';
 var nameRow={k:'name',tx:name,u:1,f:fH[0],wt:fH[1],c:P.ink};var nm=Fm.name||{};
 if(nm.st==='dark')nameRow.st={c:P.vivid||P.dark?K.mix(P.bg[0],'#000000',0.55):P.ink,w:0.07};
 if(nm.st==='light')nameRow.st={c:P.dark?K.mix(P.bg[0],'#000000',0.5):'#FFFFFF',w:0.08};
 if(nm.sh==='glow')nameRow.sh={c:K.hexA(P.acc,0.55),b:0.18};
 if(nm.sh==='soft'||(P.vivid&&!nm.st))nameRow.sh={c:'rgba(20,16,60,.28)',b:0.12,y:0.03};
 if(nm.ul)nameRow.ul={k:nm.ul,c:P.acc};
 var kickTx=Fm.kick==='capsko'?T.kk:T.kick,kickRow=null;
 if(Fm.kick==='pill'||Fm.kick==='pillicon'){kickRow={k:'kicker',tx:Fm.kick==='pillicon'?T.kk:T.kick,u:0.42,f:'Pretendard Variable',wt:700,ls:Fm.kick==='pillicon'?0:120,pill:{fill:P.dark&&!P.vivid?P.acc:P.vivid?'#FFFFFF':P.acc,icon:Fm.kick==='pillicon'?T.ti:null}};kickRow.pill.tc=K.readable([P.vivid?P.bg[0]:P.dark?P.bg[0]:'#FFFFFF',P.ink,'#FFFFFF','#1A1240'],[kickRow.pill.fill]);}
 else if(Fm.kick==='caps'||Fm.kick==='line')kickRow={k:'kicker',tx:Fm.kick==='line'?'— '+T.kick+' —':T.kick,u:0.3,f:'Pretendard Variable',wt:700,c:K.readable([P.dark?P.acc:P.sub,P.sub,P.ink],P.bg),ls:260};
 else if(Fm.kick==='capsko')kickRow={k:'kicker',tx:T.kk,u:0.32,f:fB[0],wt:Math.max(500,fB[1]),c:K.readable([P.dark?P.acc:P.sub,P.sub,P.ink],P.bg),ls:40};
 var tagRow=Fm.tagPill?{k:'tag',tx:tag,u:0.42,f:fB[0],wt:600,ls:0,pill:{fill:K.hexA(P.acc,0.14),tc:P.ink}}:{k:'tag',tx:tag,u:0.4,f:fB[0],wt:fB[1],c:P.sub};
 var subRow={k:'sub',tx:sub,u:0.3,f:fB[0],wt:fB[1],c:P.sub};
 var rows;
 if(circle)rows=Fm.hero?[nameRow]:[kickRow,nameRow].filter(Boolean);
 else if(kind==='yt'||kind==='tall')rows=[kickRow,nameRow,tagRow,(kind==='yt'&&Fm.card)?null:subRow].filter(Boolean);
 else rows=[kickRow,nameRow,tagRow].filter(Boolean);
 if(!circle&&kind!=='tall'&&Fm.hero&&Fm.hero.kind!=='none'){}
 /* 주인공 그림 */
 var hero=Fm.hero?Object.assign({},Fm.hero):null;
 if(hero&&circle&&hero.kind==='photo')hero.shape='circle';
 if(hero){if(hero.kind==='emoji')hero.id=T.em[R0.emi];if(hero.kind==='peep')hero.id=T.pe;if(hero.kind==='icon')hero.id=T.ti;if(hero.back==='burst')hero.back='none',hero.burst=1}
 var card=circle?null:Fm.card,G=Math.max(26,n*0.05)*(card?1.6:1),tb,hb=null;
 var pad=function(Hn){return card?Hn*0.55:0};
 if(circle){
  if(hero&&hero.kind==='photo'){var ps=side*0.8;hb=K.rect(cx-ps/2,cy-ps/2,ps,ps);rows=[]}
  else if(hero){var hs=R.h*0.6;hb=K.rect(cx-hs/2,R.y,hs,hs);var C=K.rect(R.x+R.w*0.06,R.y+hs+G,R.w*0.88,R.h-hs-G);tb=K.textBlock(C,rows,{al:'center'})}
  else{var C2=K.rect(R.x,R.y+R.h*0.1,R.w,R.h*0.8);tb=K.textBlock(C2,rows,{al:'center',gapU:0.3})}}
 else if(kind==='tall'){var hs2=hero?Math.min(R.w*0.62,R.h*0.42):0;if(hero)hb=K.rect(R.x+(R.w-hs2)/2,R.y,hs2,hs2);
  var Ct=K.rect(R.x,R.y+(hero?hs2+G:0),R.w,R.h-(hero?hs2+G:0));var cp0=card?R.w*0.06:0;tb=K.textBlock(K.inset(Ct,cp0),rows,{al:'center'})}
 else{var asp=R.w/R.h;
  if(hero){var hs3=Math.min(R.h*(hero.kind==='photo'&&hero.shape==='arch'?1:0.96),R.w*0.34);if(hero.shape==='arch')hs3=Math.min(R.h,R.w*0.3);var right=(Fm.id==='duo'||Fm.id==='corner')?1:0;
   var hx=right?R.x+R.w-hs3:R.x;hb=K.rect(hx,R.y+(R.h-hs3)/2,hs3,hs3);if(hero.shape==='arch'){hb=K.rect(hx,R.y,hs3*0.8,R.h);}
   var cx0=right?R.x:hb.x+hb.w+G,cw=R.w-hb.w-G;var Cs=K.rect(cx0,R.y,cw,R.h);var cp=card?Math.min(Cs.h,Cs.w)*0.12:0;tb=K.textBlock(K.inset(Cs,cp,cp),rows,{al:Fm.al==='center'?'center':'left',maxHn:Cs.h*0.42})}
  else{var cp2=card?Math.min(R.h,R.w)*0.1:0;tb=K.textBlock(K.inset(R,cp2+R.w*0.06,cp2),rows,{al:'center',maxHn:R.h*0.44})}}
 /* 카드 */
 if(card&&tb){var cpp=tb.Hn*0.55,cb=K.rect(tb.box.x-cpp,tb.box.y-cpp,tb.box.w+2*cpp,tb.box.h+2*cpp);if(kind!=='yt'&&!circle){cb=K.rect(Math.max(cb.x,n*0.03),Math.max(cb.y,n*0.03),Math.min(cb.w,W-n*0.06),Math.min(cb.h,H-n*0.06))}
  if(card==='glass')items.push({t:'shape',k:'round',x:cb.x,y:cb.y,w:cb.w,h:cb.h,r:Math.min(cb.w,cb.h)*0.16,fill:P.dark?K.hexA('#FFFFFF',0.1):K.hexA('#FFFFFF',0.62),stroke:K.hexA('#FFFFFF',P.dark?0.3:0.9),sw:Math.max(1,n*0.003),sh:{c:'rgba(30,34,90,.12)',b:n*0.05,x:0,y:n*0.02},lock:true,role:'card'});
  else if(card==='paper'){items.push({t:'shape',k:'round',x:cb.x,y:cb.y,w:cb.w,h:cb.h,r:Math.min(cb.w,cb.h)*0.08,fill:'#FFFFFF',sh:{c:'rgba(30,34,90,.10)',b:n*0.04,x:0,y:n*0.015},lock:true,role:'card'});
   var tw0=Math.min(cb.w*0.22,n*0.16),th0=Math.max(4,n*0.03);items.push({t:'shape',k:'rect',x:cb.x+cb.w/2-tw0/2,y:cb.y-th0*0.5,w:tw0,h:th0,fill:K.hexA(P.acc,0.35),lock:true,role:'tape',a:0})}
  occ.push(cb)}
 /* 주인공 그림 그리기 */
 if(hero&&hb){if(hero.burst){var bw2=Math.min(hb.w,hb.h)*1.06;items.push({t:'shape',k:'burst',x:hb.x+hb.w/2-bw2/2,y:hb.y+hb.h/2-bw2/2,w:bw2,h:bw2,fill:P.dark?K.hexA('#FFFFFF',0.18):K.hexA(P.acc,0.22),lock:true,role:'heroback'});items.push({t:'shape',k:'circle',x:hb.x+hb.w*0.13,y:hb.y+hb.h*0.13,w:hb.w*0.74,h:hb.h*0.74,fill:P.dark?K.hexA('#FFFFFF',0.22):'#FFFFFF',lock:true,role:'heroback'})}
  items=items.concat(K.hero(hero,hb,P));occ.push(K.inset(hb,-n*0.01))}
 if(tb){items=items.concat(tb.items);tb.bands.forEach(function(b){occ.push(b)})}
 if(kind==='yt'&&T.em&&Fm.id!=='edit'){var e1=T.em[(R0.emi+1)%3],e2=T.em[(R0.emi+2)%3];var big=[{e:{t:'img',em:e1,sh:true},s:0.2},{e:{t:'img',em:e2,sh:true},s:0.15}];
  var tv=[[0.16,0.18],[0.34,0.13],[0.08,0.28],[0.26,0.22]];items=items.concat(K.decoPairs(F,occ.concat([K.rect(0,Z.y-n*0.02,W,Z.h+n*0.04)]),big,tv,{max:2,ok:K.withinRect(K.inset(K.rect(0,0,W,H),n*0.04))}).map(function(e){e.role='tv';e.lock=false;occ.push(K.rect(e.x,e.y,e.w,e.w));return e}))}
 /* 장식 짝 */
 if(Fm.deco&&Fm.deco!=='none'){var cands=circle?[[0.24,0.22],[0.2,0.72],[0.33,0.12],[0.14,0.46]]:kind==='yt'?[[0.1,0.16],[0.22,0.82],[0.06,0.5],[0.3,0.12],[0.14,0.9]]:kind==='tall'?[[0.12,0.09],[0.2,0.15],[0.1,0.75],[0.24,0.88],[0.08,0.45]]:[[0.05,0.2],[0.04,0.78],[0.12,0.1],[0.1,0.88],[0.02,0.5]];
  items=items.concat(K.decoPairs(F,occ,decoSpec(Fm.deco,P,n),cands,{mode:(K.hash(id)%2)?'mirror':'point',ok:circle?K.withinCircle(cx,cy,side*0.46):safeOk,max:circle?1:2}))}
 return {bg:bgSpec,items:items}}

/* SNS 크기 (px) */
var YZ={x:507,y:508.5,w:1546,h:423};
var FORMATS=[
 {id:'ytb',group:'유튜브',label:'유튜브 채널 배너 2560×1440',short:'유튜브배너',W:2560,H:1440,kind:'yt',zone:YZ,note:'유튜브 배너는 6MB 이하로 올려요',maxMB:6,
  guides:[{x:0,y:0,w:2560,h:1440,label:'TV에서는 전체가 보여요 (2560×1440)',sl:'TV 전체',color:'#5B5FC7'},{x:0,y:508.5,w:2560,h:423,label:'PC에서 보이는 띠 (2560×423)',sl:'PC',color:'#D9822B',lpos:'above',lalign:'end'},{x:352.5,y:508.5,w:1855,h:423,label:'태블릿 (1855×423)',sl:'태블릿',color:'#8B5CF6',lpos:'below'},{x:507,y:508.5,w:1546,h:423,label:'모든 기기 안전 영역 1546×423 — 글자·로고는 여기에',sl:'모든 기기 안전 영역',color:'#E0457B',lpos:'above'}],
  previews:[{label:'TV',w:150},{label:'PC',w:250,crop:[0,508.5,2560,423]},{label:'태블릿',w:190,crop:[352.5,508.5,1855,423]},{label:'휴대전화',w:160,crop:[507,508.5,1546,423]}],prevTitle:'기기별로 보이는 모양'},
 {id:'ytp',group:'유튜브',label:'유튜브 프로필 800×800 (원형)',short:'유튜브프로필',W:800,H:800,kind:'circle',mask:'circle',previews:[{label:'채널 화면',w:110,shape:'circle'},{label:'영상 아래',w:44,shape:'circle'},{label:'댓글',w:28,shape:'circle'}]},
 {id:'igp',group:'인스타그램·스레드',label:'인스타그램 프로필 1080×1080 (원형)',short:'인스타프로필',W:1080,H:1080,kind:'circle',mask:'circle',previews:[{label:'프로필 화면',w:110,shape:'circle'},{label:'피드',w:40,shape:'circle'},{label:'스토리 링',w:62,shape:'circle'}]},
 {id:'thp',group:'인스타그램·스레드',label:'스레드 프로필 1080×1080 (원형)',short:'스레드프로필',W:1080,H:1080,kind:'circle',mask:'circle',note:'스레드는 인스타그램 프로필 사진을 그대로 가져올 수도 있어요',previews:[{label:'프로필 화면',w:96,shape:'circle'},{label:'글 목록',w:40,shape:'circle'}]},
 {id:'igh',group:'인스타그램·스레드',label:'인스타그램 하이라이트 커버 1080×1920 (가운데 원)',short:'하이라이트커버',W:1080,H:1920,kind:'circle',mask:'circle',note:'스토리에 올린 뒤 가운데 원 부분이 하이라이트 표지가 돼요',previews:[{label:'하이라이트',w:64,shape:'circle',crop:[0,420,1080,1080]},{label:'스토리 화면',w:90}]},
 {id:'kkp',group:'카카오톡',label:'카카오톡 프로필 사진 640×640',short:'카톡프로필',W:640,H:640,kind:'circle',mask:'squircle',previews:[{label:'프로필 화면',w:100,shape:'squircle'},{label:'친구 목록',w:46,shape:'squircle'},{label:'채팅방',w:36,shape:'squircle'}]},
 {id:'kkb',group:'카카오톡',label:'카카오톡 프로필 배경 1080×1920',short:'카톡배경',W:1080,H:1920,kind:'tall',zone:{x:90,y:380,w:900,h:860},
  guides:[{x:90,y:380,w:900,h:860,label:'가운데 위주로 보여요 (기기마다 위아래가 달라요)',sl:'가운데 위주로 보여요',color:'#E0457B'},{x:0,y:1380,w:1080,h:540,label:'프로필 사진·이름이 겹치는 자리',color:'#D9822B',fill:'rgba(217,130,43,.10)'}],previews:[{label:'휴대전화',w:110}]},
 {id:'nbt',group:'네이버 블로그',label:'네이버 블로그 타이틀 966×300',short:'블로그타이틀',W:966,H:300,kind:'wide',zone:{x:60,y:34,w:846,h:232},guides:[{x:60,y:34,w:846,h:232,label:'글자는 이 안에',color:'#E0457B'}]},
 {id:'nbp',group:'네이버 블로그',label:'네이버 블로그 프로필 400×400',short:'블로그프로필',W:400,H:400,kind:'circle',previews:[{label:'PC (네모)',w:90},{label:'모바일 (원형)',w:70,shape:'circle'}],guides:[{x:58.6,y:58.6,w:282.8,h:282.8,label:'모바일 원 안',color:'#E0457B'}]},
 {id:'fbc',group:'페이스북·X',label:'페이스북 커버 1640×624',short:'페북커버',W:1640,H:624,kind:'wide',zone:{x:330,y:70,w:980,h:420},guides:[{x:265,y:0,w:1110,h:624,label:'휴대전화에서 보이는 곳 (양옆이 잘려요)',sl:'휴대전화 영역',color:'#E0457B'},{x:330,y:70,w:980,h:420,label:'',color:'#8B5CF6'}],previews:[{label:'PC',w:240},{label:'휴대전화',w:150,crop:[265,0,1110,624]}]},
 {id:'fbp',group:'페이스북·X',label:'페이스북 프로필 720×720 (원형)',short:'페북프로필',W:720,H:720,kind:'circle',mask:'circle',previews:[{label:'프로필',w:96,shape:'circle'},{label:'댓글',w:32,shape:'circle'}]},
 {id:'xh',group:'페이스북·X',label:'X(트위터) 헤더 1500×500',short:'X헤더',W:1500,H:500,kind:'wide',zone:{x:420,y:60,w:1000,h:300},guides:[{x:0,y:330,w:420,h:170,label:'프로필 사진이 겹치는 자리',color:'#D9822B',fill:'rgba(217,130,43,.12)',lpos:'in'},{x:420,y:60,w:1000,h:300,label:'글자는 이 안에',color:'#E0457B'}]},
 {id:'xp',group:'페이스북·X',label:'X(트위터) 프로필 400×400 (원형)',short:'X프로필',W:400,H:400,kind:'circle',mask:'circle',previews:[{label:'프로필',w:90,shape:'circle'},{label:'글 목록',w:40,shape:'circle'}]}
];

window.HLSP={formats:FORMATS,cats:CATS,list:LIST,build:build,K:K,count:LIST.length};
})();
