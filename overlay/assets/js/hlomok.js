/* 홍라이프 오목 (2026-12-22 개편) — 렌주 금수, 4단계 컴퓨터(VCF 탐색), 미리 보기 두기, 힌트·복기·전적 */
(function(){
'use strict';
var $=function(s){return document.querySelector(s)};
var store={get:function(k,d){try{var v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}},set:function(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
var N=15,DIRS=[[1,0],[0,1],[1,1],[1,-1]];
var cv=$('#cv');if(!cv)return;var c=cv.getContext('2d');
var kbd=false,B,hist,turn,over,winLine,cur={x:7,y:7},ghost=null,hover=null,hint=null,review=-1,token=0,thinking=false,anim=null,result=null;
var LV=['쉬움','보통','어려움','고수'];
var REC=store.get('omokrec2',null);
if(!REC){REC={lv:[[0,0],[0,0],[0,0],[0,0]],streak:0,best:0};var old=store.get('omokrec',null);if(old&&(old.w||old.l)){REC.lv[1][0]=old.w|0;REC.lv[1][1]=old.l|0}}
var OPT=store.get('omokopt',{mode:'ai',lv:1,me:1,rule:'free',num:false,confirm:null,snd:true});
var coarse=window.matchMedia&&matchMedia('(pointer: coarse)').matches;
if(OPT.confirm===null||OPT.confirm===undefined)OPT.confirm=coarse;

/* ---------- 규칙 ---------- */
function rule(){return $('#rule').value}
function exactFor(p){var r=rule();return r==='exact'||(r==='renju'&&p===1)}
function inb(x,y){return x>=0&&y>=0&&x<N&&y<N}

/* 한 줄(11칸, 가운데 5번이 새 돌)을 글자로: x 내 돌, _ 빈칸, o 막힘 */
function lineStr(x,y,d,p){var s='';for(var k=-5;k<=5;k++){var xx=x+d[0]*k,yy=y+d[1]*k;if(k===0){s+='x';continue}if(!inb(xx,yy)){s+='o';continue}var v=B[yy][xx];s+=v===p?'x':v===0?'_':'o'}return s}
function runAt(a,i){var l=i,r=i;while(l>0&&a[l-1]==='x')l--;while(r<a.length-1&&a[r+1]==='x')r++;return r-l+1}
function isFive(a,i,ex){var n=runAt(a,i);return ex?n===5:n>=5}
/* 가운데 돌을 포함해 다섯이 되는 빈칸 수 */
function winPts(a,ex){var n=0;for(var i=1;i<=9;i++){if(a[i]!=='_')continue;a[i]='x';if(runAt(a,5)>=5&&isFive(a,5,ex))n++;a[i]='_'}return n}
var MEMO={};
/* 줄 등급: 5 오목, 45 열린 4, 40 막힌 4, 35 열린 3, 30 막힌 3, 25 열린 2, 20 막힌 2, 10 기타, 0 다섯 못 만듦 */
function grade(s,ex){var key=s+(ex?1:0);var g=MEMO[key];if(g!==undefined)return g;var a=s.split('');
 if(isFive(a,5,ex))g=50;else if(runAt(a,5)>=6&&ex)g=-1;else{var w=winPts(a,ex);if(w>=2)g=45;else if(w===1)g=40;else{g=0;
  for(var i=1;i<=9&&g<35;i++){if(a[i]!=='_')continue;a[i]='x';var w2=winPts(a,ex);if(w2>=2)g=35;else if(w2===1&&g<30)g=30;a[i]='_'}
  if(!g){for(i=2;i<=8&&g<25;i++){if(a[i]!=='_')continue;a[i]='x';var gg=grade(a.join(''),ex);if(gg===35)g=25;else if(gg===30&&g<20)g=20;a[i]='_'}}
  if(!g){var room=1;for(i=4;i>=0&&a[i]!=='o';i--)room++;for(i=6;i<=10&&a[i]!=='o';i++)room++;g=room>=5?10:0}}}
 MEMO[key]=g;return g}
function info(x,y,p){var ex=exactFor(p),r={g:[0,0,0,0],five:false,over:false,f4:0,o4:0,o3:0,c3:0,o2:0,c2:0};
 for(var i=0;i<4;i++){var s=lineStr(x,y,DIRS[i],p),g=grade(s,ex);if(g===50)r.five=true;else if(g===-1)r.over=true;else if(g===45){r.o4++;r.f4++;if(/x_xxx_x|xx_xx_xx|xxx_x_xxx/.test(s))r.f4++}else if(g===40){r.f4++;if(/x_xxx_x|xx_xx_xx|xxx_x_xxx/.test(s))r.f4++}else if(g===35)r.o3++;else if(g===30)r.c3++;else if(g===25)r.o2++;else if(g===20)r.c2++;r.g[i]=g}
 return r}
/* 렌주: 흑 금수 (오목이면 허용) */
function forbidden(x,y,p){if(p!==1||rule()!=='renju'||B[y][x])return '';var r=info(x,y,1);if(r.five)return '';if(r.over)return '장목';if(r.f4>=2)return '4·4';if(r.o3>=2)return '3·3';return ''}
function score(x,y,p){var r=info(x,y,p);if(r.five)return 1e9;if(p===1&&rule()==='renju'&&(r.over||r.f4>=2||r.o3>=2))return -1;
 var s=r.o4*3e5+r.f4*1.2e4+r.o3*9e3+r.c3*700+r.o2*500+r.c2*70;for(var i=0;i<4;i++)if(r.g[i]===10)s+=8;
 if(r.f4>=2)s+=4e5;else if(r.f4&&r.o3)s+=2.5e5;else if(r.o3>=2)s+=6e4;return s}

/* ---------- 컴퓨터 ---------- */
function cands(rad){rad=rad||2;var out=[],any=false;for(var y=0;y<N;y++)for(var x=0;x<N;x++){if(B[y][x]){any=true;continue}var near=false;for(var dy=-rad;dy<=rad&&!near;dy++)for(var dx=-rad;dx<=rad;dx++){var xx=x+dx,yy=y+dy;if(inb(xx,yy)&&B[yy][xx]){near=true;break}}if(near)out.push([x,y])}if(!any)out.push([7,7]);return out}
function fivePts(p){var o=[];cands(1).forEach(function(m){if(info(m[0],m[1],p).five)o.push(m)});return o}
var NODES=0,LIMIT=0;
/* VCF: 4를 계속 만들어 이기는 수순 찾기 */
function vcf(p,depth){if(depth<=0||NODES>LIMIT)return null;var o=3-p;var oppF=fivePts(o);
 var C=cands(1),moves=[];C.forEach(function(m){var r=info(m[0],m[1],p);if(r.five){moves.unshift([m,9]);return}if(!r.f4)return;if(p===1&&rule()==='renju'&&(r.over||r.f4>=2||r.o3>=2))return;moves.push([m,r.o4||r.f4>=2?5:1])});
 moves.sort(function(a,b){return b[1]-a[1]});
 for(var i=0;i<moves.length;i++){NODES++;var m=moves[i][0],x=m[0],y=m[1];if(moves[i][1]===9)return [m];
  if(oppF.length&&!(oppF.length===1&&oppF[0][0]===x&&oppF[0][1]===y))continue;
  B[y][x]=p;var w=fivePts(p);var res=null;
  if(w.length>=2)res=[m];else if(w.length===1){var bx=w[0][0],by=w[0][1];if(forbidden(bx,by,o)){res=[m]}else{B[by][bx]=o;if(!fivePts(o).length||true){var sub=info(bx,by,o).five?null:vcf(p,depth-1);if(sub)res=[m].concat(sub)}B[by][bx]=0}}
  B[y][x]=0;if(res)return res}
 return null}
function bestBy(C,f){var b=null,bs=-1e18;C.forEach(function(m){var s=f(m);if(s>bs){bs=s;b=m}});return b}
function aiMove(p,lv){var o=3-p,C=cands(2).filter(function(m){return !forbidden(m[0],m[1],p)});if(!C.length)C=cands(2);
 var t0=Date.now();
 for(var i=0;i<C.length;i++)if(info(C[i][0],C[i][1],p).five)return C[i];
 var block=fivePts(o).filter(function(m){return !forbidden(m[0],m[1],p)});if(block.length)return block[0];
 var def=[0.55,0.9,1.0,1.05][lv];
 var sc=C.map(function(m){var a=score(m[0],m[1],p),d=Math.max(0,score(m[0],m[1],o));return {m:m,a:a,d:d,s:a+def*d}});
 sc.sort(function(a,b){return b.s-a.s});
 if(lv===0){var top=sc.slice(0,6);var pick=top[Math.floor(Math.random()*Math.min(top.length,Math.random()<0.6?2:6))];if(sc[0].d>=2e5&&Math.random()<0.85)pick=sc[0];return pick.m}
 /* 이기는 모양(열린 4·4-4·4-3) 먼저 */
 var win=sc.filter(function(e){return e.a>=2.4e5}).sort(function(a,b){return b.a-a.a})[0];if(win)return win.m;
 if(lv>=2){NODES=0;LIMIT=lv===3?6000:2500;var v=vcf(p,lv===3?12:7);if(v)return v[0]}
 /* 상대 열린 4·4-3 막기 */
 var danger=sc.filter(function(e){return e.d>=2.4e5});
 if(lv>=3||(lv===2&&Date.now()-t0<400)){NODES=0;LIMIT=lv===3?4000:1500;var ov=vcf(o,lv===3?12:7);if(ov){var pool=sc.slice(0,14);ov.forEach(function(m){if(!pool.some(function(e){return e.m[0]===m[0]&&e.m[1]===m[1]}))pool.push({m:m,s:0})});
   for(i=0;i<pool.length;i++){var mm=pool[i].m;if(forbidden(mm[0],mm[1],p))continue;B[mm[1]][mm[0]]=p;NODES=0;LIMIT=1500;var still=vcf(o,lv===3?10:6);B[mm[1]][mm[0]]=0;if(!still)return mm}}}
 if(danger.length&&lv>=1)return danger.sort(function(a,b){return b.s-a.s})[0].m;
 if(lv===1){var nb=sc.filter(function(e){return e.s>=sc[0].s*0.93});return nb[Math.floor(Math.random()*nb.length)].m}
 /* 알파베타 탐색 */
 var DL=Date.now()+(lv===3?900:450),depth=lv===3?4:2,K=lv===3?9:10,abort=false;
 function gen(side){var os=3-side,L=[];cands(1).forEach(function(m){var a=score(m[0],m[1],side);if(a<0)return;var d=Math.max(0,score(m[0],m[1],os));L.push([m,a+0.9*d,a,d])});L.sort(function(x,y){return y[1]-x[1]});return L}
 function evalPos(side){var os=3-side,a1=0,a2=0,d1=0,d2=0;cands(1).forEach(function(m){var a=score(m[0],m[1],side),d=score(m[0],m[1],os);if(a>a1){a2=a1;a1=a}else if(a>a2)a2=a;if(d>d1){d2=d1;d1=d}else if(d>d2)d2=d});
  if(a1>=1e9)return 1e9;if(d1>=1e9&&d2>=1e9)return -1e9;if(d1>=1e9)return -d2*0.5;if(a1>=2.4e5)return 5e8;return a1*1.2+a2*0.3-d1*0.9-d2*0.3}
 function nega(dep,al,be,side){if(Date.now()>DL){abort=true;return 0}var L=gen(side);if(!L.length)return 0;if(L[0][2]>=1e9)return 1e9-(depth-dep);
  var forced=L.filter(function(e){return e[3]>=1e9});if(forced.length>=2)return -1e9+(depth-dep);if(forced.length===1)L=forced;
  if(dep===0)return evalPos(side);var bv=-2e9;L=L.slice(0,K);for(var i=0;i<L.length;i++){var m=L[i][0];B[m[1]][m[0]]=side;var v=-nega(dep-1,-be,-al,3-side);B[m[1]][m[0]]=0;if(abort)return 0;if(v>bv)bv=v;if(v>al)al=v;if(al>=be)break}return bv}
 var root=gen(p).slice(0,K+2),best=root.length?root[0][0]:sc[0].m;
 for(var dd=2;dd<=depth;dd+=2){var bm=null,bv=-2e9;abort=false;for(var ri=0;ri<root.length;ri++){var m=root[ri][0];B[m[1]][m[0]]=p;var v=-nega(dd-1,-2e9,-bv,o)+Math.random();B[m[1]][m[0]]=0;if(abort)break;if(v>bv){bv=v;bm=m}}if(abort)break;if(bm)best=bm}
 return best}

/* ---------- 그리기 ---------- */
var DPR=1,S=600,M=40,OFF=0,T=18;
function fit(){var G=$('#om-game'),full=G.classList.contains('om-full');var w=Math.min(cv.parentNode.clientWidth||600,640);if(full){var used=0;['#plT','#plB'].forEach(function(q){used+=$(q).offsetHeight+16});used+=$('.om-fbar').offsetHeight+30;w=Math.min(window.innerWidth-20,(window.innerHeight-used)/1.035,760)}w=Math.max(200,Math.floor(w));DPR=Math.min(window.devicePixelRatio||1,3);T=Math.round(w*0.035);cv.style.width=w+'px';cv.style.height=(w+T)+'px';cv.width=Math.round(w*DPR);cv.height=Math.round((w+T)*DPR);S=w;wood=null;M=S/(N+1.2);OFF=M*1.1;draw()}
function P(i){return OFF+i*M}
var wood=null;
function woodSlab(w,h,t,dpr,seed0){var g=document.createElement('canvas');g.width=Math.round(w*dpr);g.height=Math.round((h+t)*dpr);var q=g.getContext('2d');q.scale(dpr,dpr);var R=Math.min(14,w*0.025);
 var seed=seed0||7;function rnd(){seed=(seed*16807)%2147483647;return seed/2147483647}
 function rr(x,y,ww,hh,r){q.beginPath();q.moveTo(x+r,y);q.lineTo(x+ww-r,y);q.quadraticCurveTo(x+ww,y,x+ww,y+r);q.lineTo(x+ww,y+hh-r);q.quadraticCurveTo(x+ww,y+hh,x+ww-r,y+hh);q.lineTo(x+r,y+hh);q.quadraticCurveTo(x,y+hh,x,y+hh-r);q.lineTo(x,y+r);q.quadraticCurveTo(x,y,x+r,y);q.closePath()}
 /* 옆면 (두께) */
 rr(0,t*0.2,w,h+t*0.8,R);var e=q.createLinearGradient(0,h,0,h+t);e.addColorStop(0,'#A86F33');e.addColorStop(1,'#6E4317');q.fillStyle=e;q.fill();
 q.save();q.clip();for(var i=0;i<18;i++){q.strokeStyle='rgba(60,30,8,'+(0.08+rnd()*0.12)+')';q.lineWidth=0.6+rnd();var yy=h+rnd()*t;q.beginPath();q.moveTo(0,yy);q.lineTo(w,yy+rnd()*2-1);q.stroke()}q.restore();
 /* 윗면 */
 q.save();rr(0,0,w,h,R);q.clip();
 var b=q.createLinearGradient(0,0,w,h);b.addColorStop(0,'#EFCB8B');b.addColorStop(.5,'#E4B772');b.addColorStop(1,'#D6A35D');q.fillStyle=b;q.fillRect(0,0,w,h);
 for(i=0;i<7;i++){var y0=rnd()*h,bw=h*(0.03+rnd()*0.06);var gg=q.createLinearGradient(0,y0-bw,0,y0+bw);gg.addColorStop(0,'rgba(170,110,45,0)');gg.addColorStop(.5,'rgba(170,110,45,'+(0.08+rnd()*0.1)+')');gg.addColorStop(1,'rgba(170,110,45,0)');q.fillStyle=gg;q.beginPath();q.moveTo(0,y0-bw);for(var x=0;x<=w;x+=w/30)q.lineTo(x,y0-bw+Math.sin(x/(w/(2+rnd()))+i)*h*0.012);q.lineTo(w,y0+bw);q.lineTo(0,y0+bw);q.fill()}
 for(i=0;i<150;i++){q.strokeStyle='rgba(125,78,30,'+(0.03+rnd()*0.07)+')';q.lineWidth=(0.3+rnd()*1.1)*w/600;q.beginPath();var yz=rnd()*h,ph=rnd()*6,am=(0.6+rnd()*2.4)*w/600;q.moveTo(0,yz);for(x=0;x<=w;x+=w/50)q.lineTo(x,yz+Math.sin(x/(w/7)+ph)*am*2+Math.sin(x/(w/31)+ph*2)*am*0.4);q.stroke()}
 var L=q.createRadialGradient(w*0.25,h*0.18,0,w*0.3,h*0.25,w*0.95);L.addColorStop(0,'rgba(255,248,230,.28)');L.addColorStop(.5,'rgba(255,240,210,.06)');L.addColorStop(1,'rgba(60,30,5,.16)');q.fillStyle=L;q.fillRect(0,0,w,h);
 q.restore();
 /* 테두리 빛 */
 rr(0.5,0.5,w-1,h-1,R);q.strokeStyle='rgba(255,240,210,.55)';q.lineWidth=1.2;q.stroke();
 /* 잡티 */
 try{var im=q.getImageData(0,0,g.width,Math.round(h*dpr)),d=im.data;for(var k=0;k<d.length;k+=4){var n=(rnd()-0.5)*10;d[k]+=n;d[k+1]+=n;d[k+2]+=n}q.putImageData(im,0,0)}catch(err){}
 return g}
function stone(x,y,p,r,alpha){var cx=P(x),cy=P(y);c.save();c.globalAlpha=alpha==null?1:alpha;var solid=alpha==null||alpha>0.9;
 if(solid){c.save();c.shadowColor='rgba(40,20,0,.5)';c.shadowBlur=r*0.35;c.shadowOffsetX=r*0.14;c.shadowOffsetY=r*0.2;c.fillStyle='#000';c.beginPath();c.arc(cx,cy,r*0.97,0,7);c.fill();c.restore()}
 var g=c.createRadialGradient(cx-r*.32,cy-r*.38,r*.05,cx,cy,r*1.02);
 if(p===1){g.addColorStop(0,'#5c5f63');g.addColorStop(.35,'#26282b');g.addColorStop(.85,'#0b0c0d');g.addColorStop(1,'#000')}else{g.addColorStop(0,'#ffffff');g.addColorStop(.55,'#f3f3ef');g.addColorStop(.9,'#d4d6d2');g.addColorStop(1,'#b9bcb8')}
 c.fillStyle=g;c.beginPath();c.arc(cx,cy,r,0,7);c.fill();
 if(p===2){c.save();c.beginPath();c.arc(cx,cy,r,0,7);c.clip();c.strokeStyle='rgba(150,150,140,.10)';c.lineWidth=r*0.05;for(var k=1;k<6;k++){c.beginPath();c.arc(cx+r*1.6,cy-r*0.4,r*(0.9+k*0.28),0,7);c.stroke()}c.restore()}
 var h=c.createRadialGradient(cx-r*.38,cy-r*.45,0,cx-r*.38,cy-r*.45,r*.55);h.addColorStop(0,p===1?'rgba(255,255,255,.45)':'rgba(255,255,255,.95)');h.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=h;c.beginPath();c.arc(cx,cy,r,0,7);c.fill();
 c.strokeStyle=p===1?'rgba(0,0,0,.6)':'rgba(120,120,112,.55)';c.lineWidth=Math.max(0.6,r*0.04);c.beginPath();c.arc(cx,cy,r-c.lineWidth/2,0,7);c.stroke();c.restore()}
function shown(){return review>=0?hist.slice(0,review):hist}
function draw(){if(!B)return;if(!wood)wood=woodSlab(S,S,T,DPR,7);c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,cv.width,cv.height);c.drawImage(wood,0,0);c.setTransform(DPR,0,0,DPR,0,0);
 var lw=Math.max(1,S/560);[['rgba(255,236,200,.55)',lw*0.9],['#4E3517',lw]].forEach(function(st,k){c.strokeStyle=st[0];c.lineWidth=st[1];var o=k?0:lw*0.9;for(var i=0;i<N;i++){c.beginPath();c.moveTo(P(0)+o,P(i)+o);c.lineTo(P(N-1)+o,P(i)+o);c.stroke();c.beginPath();c.moveTo(P(i)+o,P(0)+o);c.lineTo(P(i)+o,P(N-1)+o);c.stroke()}});var i;
 c.lineWidth=Math.max(1.6,S/320);c.strokeRect(P(0),P(0),P(N-1)-P(0),P(N-1)-P(0));
 c.fillStyle='#5A4020';[[3,3],[11,3],[7,7],[3,11],[11,11]].forEach(function(s){c.beginPath();c.arc(P(s[0]),P(s[1]),M*.11,0,7);c.fill()});
 c.font='600 '+Math.round(M*.34)+'px system-ui,sans-serif';c.fillStyle='rgba(70,48,20,.75)';c.textAlign='center';c.textBaseline='middle';
 for(i=0;i<N;i++){c.fillText(String.fromCharCode(65+i),P(i),OFF*.42);c.fillText(String(N-i),OFF*.42,P(i))}
 var H=shown(),Bv=[];for(var y=0;y<N;y++){Bv.push([]);for(var x=0;x<N;x++)Bv[y].push(0)}H.forEach(function(h){Bv[h[1]][h[0]]=h[2]});
 /* 금수 표시 */
 if(review<0&&!over&&rule()==='renju'&&turn===1&&showForb()){for(y=0;y<N;y++)for(x=0;x<N;x++)if(!B[y][x]&&nearAny(x,y)&&forbidden(x,y,1)){c.strokeStyle='#D23B3B';c.lineWidth=Math.max(1.5,M*.07);var k=M*.17;c.beginPath();c.moveTo(P(x)-k,P(y)-k);c.lineTo(P(x)+k,P(y)+k);c.moveTo(P(x)+k,P(y)-k);c.lineTo(P(x)-k,P(y)+k);c.stroke()}}
 var now=performance.now();
 H.forEach(function(h,idx){var r=M*.46;if(anim&&anim.i===idx&&review<0){var t=Math.min(1,(now-anim.t)/160);r*=0.7+0.3*(1-Math.pow(1-t,3))}stone(h[0],h[1],h[2],r)});
 if($('#num').checked){c.font='700 '+Math.round(M*.36)+'px system-ui,sans-serif';H.forEach(function(h,idx){c.fillStyle=h[2]===1?'#fff':'#111';c.fillText(String(idx+1),P(h[0]),P(h[1])+M*.02)})}
 var L=H[H.length-1];if(L&&!$('#num').checked){c.fillStyle='#E5484D';c.beginPath();c.arc(P(L[0]),P(L[1]),M*.13,0,7);c.fill()}else if(L){c.strokeStyle='#E5484D';c.lineWidth=Math.max(2,M*.08);c.beginPath();c.arc(P(L[0]),P(L[1]),M*.48,0,7);c.stroke()}
 if(review<0&&!over){var g=ghost||hover;if(g&&!B[g.y][g.x]){stone(g.x,g.y,turn,M*.46,ghost?.62:.38);if(ghost){c.strokeStyle='#1B64DA';c.lineWidth=Math.max(2,M*.08);c.beginPath();c.arc(P(g.x),P(g.y),M*.5,0,7);c.stroke()}}}
 if(hint&&review<0&&!over){c.strokeStyle='#7C3AED';c.lineWidth=Math.max(2,M*.09);c.setLineDash([M*.14,M*.1]);c.beginPath();c.arc(P(hint[0]),P(hint[1]),M*.42,0,7);c.stroke();c.setLineDash([])}
 if(winLine&&review<0){var pulse=0.65+0.35*Math.sin(now/180);c.strokeStyle='rgba(27,100,218,'+pulse+')';c.lineWidth=M*.2;c.lineCap='round';c.beginPath();c.moveTo(P(winLine[0][0]),P(winLine[0][1]));var e=winLine[winLine.length-1];c.lineTo(P(e[0]),P(e[1]));c.stroke();c.lineCap='butt'}
 if(kbd&&document.activeElement===cv&&!over&&review<0){c.strokeStyle='#1B64DA';c.lineWidth=2.5;c.strokeRect(P(cur.x)-M*.48,P(cur.y)-M*.48,M*.96,M*.96)}
 if((anim&&now-anim.t<170)||(winLine&&review<0))requestAnimationFrame(draw)}
function nearAny(x,y){for(var dy=-2;dy<=2;dy++)for(var dx=-2;dx<=2;dx++){var xx=x+dx,yy=y+dy;if(inb(xx,yy)&&B[yy][xx])return true}return false}
function showForb(){var ai=$('#mode').value==='ai';return !ai||+$('#me').value===1}

/* ---------- 소리 ---------- */
var AC=null;function tick(p){if(!$('#snd').checked)return;try{AC=AC||new (window.AudioContext||window.webkitAudioContext)();var t=AC.currentTime,o=AC.createOscillator(),g=AC.createGain(),f=AC.createBiquadFilter();o.type='triangle';o.frequency.setValueAtTime(p===1?520:640,t);o.frequency.exponentialRampToValueAtTime(180,t+.07);f.type='lowpass';f.frequency.value=1800;g.gain.setValueAtTime(.35,t);g.gain.exponentialRampToValueAtTime(.001,t+.12);o.connect(f);f.connect(g);g.connect(AC.destination);o.start(t);o.stop(t+.13)}catch(e){}}
function fanfare(win){if(!$('#snd').checked)return;try{AC=AC||new (window.AudioContext||window.webkitAudioContext)();var notes=win?[523,659,784,1047]:[392,330,262];notes.forEach(function(f,i){var t=AC.currentTime+i*.12,o=AC.createOscillator(),g=AC.createGain();o.type='sine';o.frequency.value=f;g.gain.setValueAtTime(.18,t);g.gain.exponentialRampToValueAtTime(.001,t+.25);o.connect(g);g.connect(AC.destination);o.start(t);o.stop(t+.26)})}catch(e){}}

var KV=null;function say(t){if(!$('#voice')||!$('#voice').checked||!window.speechSynthesis)return;try{var u=new SpeechSynthesisUtterance(t);u.lang='ko-KR';u.rate=1.05;if(!KV){var vs=speechSynthesis.getVoices()||[];KV=vs.filter(function(v){return /^ko/i.test(v.lang)})[0]||null}if(KV)u.voice=KV;speechSynthesis.cancel();speechSynthesis.speak(u)}catch(e){}}
if(window.speechSynthesis&&speechSynthesis.addEventListener)speechSynthesis.addEventListener('voiceschanged',function(){KV=null});
/* ---------- 진행 ---------- */
function nm(p){return p===1?'흑':'백'}
function dot(p){return '<i class="om-dot om-'+(p===1?'b':'w')+'"></i>'}
function isAI(){return $('#mode').value==='ai'}
function isNet(){return $('#mode').value==='net'}
var NET=null,netMe=1,netHost=false;
function me(){return isNet()?netMe:+$('#me').value}
function locked(){return (isAI()&&turn!==me())||(isNet()&&(!NET||!NET.connected()||turn!==me()))}
function lv(){return +$('#lv').value}
function recText(){if(!isAI())return '';var r=REC.lv[lv()];return LV[lv()]+' 전적 '+r[0]+'승 '+r[1]+'패'+(REC.streak>1?' · '+REC.streak+'연승':'')+(REC.best>1?' · 최고 '+REC.best+'연승':'')}
function msg(t){$('#st').innerHTML=t}
function players(){var ai=isAI(),net=isNet(),m=me(),top=ai||net?3-m:2,bot=ai||net?m:1;
 function pl(el,p,who,sub){var on=!over&&review<0&&turn===p;el.className='om-pl'+(on?' on':'');var tg=over?(winLine&&hist.length&&hist[hist.length-1][2]===p?'승리':''):(on?(ai&&p!==m&&thinking?'<i class="om-sp"></i>생각 중':'차례'):'');
  el.innerHTML='<span class="om-av">'+dot(p)+'</span><span><span class="om-nm">'+who+'</span><br><span class="om-sb">'+sub+'</span></span>'+(tg?'<span class="om-tg">'+tg+'</span>':'')}
 var cnt=function(p){return hist.filter(function(h){return h[2]===p}).length};
 pl($('#plT'),top,ai?'컴퓨터':net?'친구'+(NET&&NET.connected()?'':' (기다리는 중)'):nm(top),(ai?LV[lv()]+' · ':'')+nm(top)+(top===1?' (먼저)':'')+' · '+cnt(top)+'수');
 pl($('#plB'),bot,ai||net?'나':nm(bot),nm(bot)+(bot===1?' (먼저)':'')+' · '+cnt(bot)+'수'+(ai&&REC.streak>1?' · '+REC.streak+'연승':''))}
function status(){$('#rec').textContent=recText();players();if(over)return;if(review>=0)return;
 if(isAI())msg(turn===me()?dot(turn)+'내 차례예요'+($('#confirm').checked?' <small>(한 번 더 누르면 놓여요)</small>':''):dot(turn)+'컴퓨터가 생각 중…');else if(isNet()){if(!NET||!NET.connected())msg('친구와 연결되면 시작해요');else msg(turn===me()?dot(turn)+'내 차례예요'+($('#confirm').checked?' <small>(한 번 더 누르면 놓여요)</small>':''):dot(turn)+'친구 차례예요')}else msg(dot(turn)+nm(turn)+' 차례예요');
 $('#undo').disabled=!hist.length||thinking||(isNet()&&!(NET&&NET.connected()));$('#hint').disabled=over||thinking||locked()||isNet()}
function banner(t,sub){var b=$('#om-ban');b.querySelector('b').textContent=t;b.querySelector('span').textContent=sub||'';b.hidden=false}
function finish(p,line){over=true;winLine=line;var t,s='';
 if(isAI()){if(p===me()){REC.lv[lv()][0]++;REC.streak++;if(REC.streak>REC.best)REC.best=REC.streak;t='이겼어요! 🎉';s=LV[lv()]+' 컴퓨터를 '+hist.length+'수 만에 이겼어요.';result='w';fanfare(true);say('축하해요. 이겼어요!')}else{REC.lv[lv()][1]++;REC.streak=0;t='컴퓨터가 이겼어요';s='‘복기’로 어디서 밀렸는지 되짚어 보세요.';result='l';fanfare(false);say('아쉬워요. 컴퓨터가 이겼어요.')}store.set('omokrec2',REC)}
 else if(isNet()){if(p===me()){t='이겼어요! 🎉';s='친구를 '+hist.length+'수 만에 이겼어요.';fanfare(true);say('축하해요. 이겼어요!')}else{t='친구가 이겼어요';s='‘한 판 더’를 누르면 돌 색을 바꿔 다시 둬요.';fanfare(false);say('친구가 이겼어요')}}
 else{t=nm(p)+'이 이겼어요!';s=hist.length+'수 만에 끝났어요.';fanfare(true);say(nm(p)+'이 이겼어요!')}
 msg(dot(p)+t);banner(t,s);$('#rv').hidden=false;status()}
function place(x,y){if(over||B[y][x])return false;var f=forbidden(x,y,turn);if(f){msg(dot(turn)+'여기는 흑 금수('+f+') 자리예요. 다른 곳에 두세요.');say('금수 자리예요');return false}
 B[y][x]=turn;hist.push([x,y,turn]);anim={i:hist.length-1,t:performance.now()};ghost=null;hint=null;tick(turn);
 var r=info(x,y,turn);if(r.five){var line=lineOf(x,y,turn);finish(turn,line);draw();return true}
 if(hist.length===N*N){over=true;msg('비겼어요');banner('비겼어요','판이 꽉 찼어요.');draw();return true}
 if(r.o4||r.f4>=2)say(r.f4>=2?'사사':'열린 사');else if(r.f4)say('사');else if(r.o3>=2)say('삼삼');else if(r.o3)say('삼');turn=3-turn;status();draw();return true}
function lineOf(x,y,p){for(var i=0;i<4;i++){var d=DIRS[i],a=0,b=0;while(inb(x+d[0]*(a+1),y+d[1]*(a+1))&&B[y+d[1]*(a+1)][x+d[0]*(a+1)]===p)a++;while(inb(x-d[0]*(b+1),y-d[1]*(b+1))&&B[y-d[1]*(b+1)][x-d[0]*(b+1)]===p)b++;var n=a+b+1;if(exactFor(p)?n===5:n>=5){var L=[];for(var k=-b;k<=a;k++)L.push([x+d[0]*k,y+d[1]*k]);return L}}return null}
function aiTurn(){if(over||!isAI()||turn===me())return;thinking=true;status();var my=++token;setTimeout(function(){if(my!==token)return;var m=aiMove(turn,lv());thinking=false;if(my!==token)return;if(m)place(m[0],m[1]);status()},hist.length<2?200:280)}
function reset(){token++;thinking=false;B=[];for(var y=0;y<N;y++){B.push([]);for(var x=0;x<N;x++)B[y].push(0)}hist=[];turn=1;over=false;winLine=null;ghost=null;hint=null;review=-1;anim=null;result=null;cur={x:7,y:7};$('#om-ban').hidden=true;$('#rv').hidden=true;$('#rvbar').hidden=true;save();status();draw();aiTurn()}
function human(x,y){if(review>=0){exitReview()}if(over||thinking)return;if(locked())return;if(B[y][x])return;
 if($('#confirm').checked&&!(ghost&&ghost.x===x&&ghost.y===y)){var f=forbidden(x,y,turn);if(f){msg(dot(turn)+'여기는 흑 금수('+f+') 자리예요.');say('금수 자리예요');return}ghost={x:x,y:y};draw();return}
 if(place(x,y)){netMove(x,y);aiTurn()}}
function xy(e){var r=cv.getBoundingClientRect();var mx=(e.clientX-r.left)*(S/r.width),my=(e.clientY-r.top)*((S+T)/r.height);var x=Math.round((mx-OFF)/M),y=Math.round((my-OFF)/M);return inb(x,y)?{x:x,y:y}:null}
cv.addEventListener('click',function(e){kbd=false;var p=xy(e);if(p){cur=p;human(p.x,p.y)}});
cv.addEventListener('mousemove',function(e){if(coarse)return;var p=xy(e);var k=p&&!B[p.y][p.x]&&!over&&!locked()?p:null;if((k&&hover&&k.x===hover.x&&k.y===hover.y)||(!k&&!hover))return;hover=k;draw()});
cv.addEventListener('mouseleave',function(){hover=null;draw()});
cv.addEventListener('keydown',function(e){var k=e.key;kbd=true;if(k==='ArrowLeft')cur.x=Math.max(0,cur.x-1);else if(k==='ArrowRight')cur.x=Math.min(N-1,cur.x+1);else if(k==='ArrowUp')cur.y=Math.max(0,cur.y-1);else if(k==='ArrowDown')cur.y=Math.min(N-1,cur.y+1);else if(k==='Enter'||k===' '){ghost=null;if(!over&&!thinking&&!locked()&&place(cur.x,cur.y)){netMove(cur.x,cur.y);aiTurn()}}else return;e.preventDefault();draw()});
cv.addEventListener('focus',draw);cv.addEventListener('blur',draw);
function undo(){if(isNet()){netUndoReq();return}undoN();}
function undoN(cnt){if(!hist.length)return;token++;thinking=false;if(review>=0)exitReview();
 if(over&&isAI()&&result){if(result==='w'){REC.lv[lv()][0]--;REC.streak=Math.max(0,REC.streak-1)}else REC.lv[lv()][1]--;store.set('omokrec2',REC);result=null}
 var n=cnt||1;if(isAI()){n=hist[hist.length-1][2]===me()?1:2}
 for(var i=0;i<n&&hist.length;i++){var h=hist.pop();B[h[1]][h[0]]=0;turn=h[2]}
 over=false;winLine=null;ghost=null;hint=null;anim=null;$('#om-ban').hidden=true;$('#rv').hidden=true;
 if(isAI()&&turn!==me()){status();draw();aiTurn();return}status();draw()}
function doHint(){if(over||thinking||locked())return;var m=aiMove(turn,2);if(m){hint=m;ghost=null;msg(dot(turn)+'보라색 점선 자리를 추천해요 ('+String.fromCharCode(65+m[0])+(N-m[1])+')');say('여기를 추천해요');draw()}}
function enterReview(){review=hist.length;players();$('#rvbar').hidden=false;$('#om-ban').hidden=true;var r=$('#rvr');r.max=hist.length;r.value=hist.length;rvText();draw()}
function exitReview(){review=-1;$('#rvbar').hidden=true;draw();status()}
function rvText(){$('#rvn').textContent=review+' / '+hist.length+'수';var h=hist[review-1];msg(h?dot(h[2])+review+'수: '+nm(h[2])+' '+String.fromCharCode(65+h[0])+(N-h[1]):'첫 수 전')}
function step(d){review=Math.max(0,Math.min(hist.length,review+d));$('#rvr').value=review;rvText();draw()}
function save(){OPT={mode:isNet()?'ai':$('#mode').value,lv:lv(),me:me(),rule:rule(),num:$('#num').checked,confirm:$('#confirm').checked,snd:$('#snd').checked,voice:$('#voice').checked};store.set('omokopt',OPT)}
function sync(){$('#lvf').style.display=isAI()?'':'none';$('#mef').style.display=isAI()||(isNet()&&!(NET&&NET.connected()))?'':'none';$('#om-net').hidden=!isNet();if(isNet()&&!NET)netMe=+$('#me').value}
/* ---------- 친구와 온라인 ---------- */
function ns(t){$('#om-ns').innerHTML=t}
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function newGame(){if(isNet()&&NET&&NET.connected()){netMe=3-netMe;NET.send({t:'new',you:3-netMe,rule:rule()});reset();ns('새 판이에요. 이번엔 내가 '+nm(netMe)+'이에요.');say('새 판이에요');return}reset()}
function netMove(x,y){if(isNet()&&NET)NET.send({t:'mv',x:x,y:y})}
function netUndoReq(){if(!NET||!NET.connected()||!hist.length||over)return;NET.send({t:'undo?'});ns('친구에게 무르기를 부탁했어요…')}
function lastOwn(p){for(var i=hist.length-1;i>=0;i--)if(hist[i][2]===p)return hist.length-i;return 0}
function onNet(d){if(!d||!d.t)return;
 if(d.t==='hi'){netMe=d.you;$('#rule').value=d.rule;reset();ns('<b>연결됐어요.</b> 친구 방에 들어왔어요. 나는 '+nm(netMe)+'이에요.');say('연결됐어요');full(true)}
 else if(d.t==='mv'){if(turn===me()||over)return;place(d.x,d.y)}
 else if(d.t==='new'){netMe=d.you;if(d.rule)$('#rule').value=d.rule;reset();ns('친구가 새 판을 시작했어요. 나는 '+nm(netMe)+'이에요.');say('새 판이에요')}
 else if(d.t==='undo?'){var k=lastOwn(3-me());if(!k){NET.send({t:'undo-no'});return}if(window.confirm('친구가 무르기를 부탁했어요. 들어줄까요?')){NET.send({t:'undo!',k:k});undoN(k)}else NET.send({t:'undo-no'})}
 else if(d.t==='undo!'){undoN(d.k);ns('친구가 무르기를 들어줬어요.')}
 else if(d.t==='undo-no'){ns('친구가 무르기를 거절했어요.')}
 else if(d.t==='full'){ns('이미 두 사람이 두고 있는 방이에요.')}
 sync();status()}
var NH={onOpen:function(){if(netHost){NET.send({t:'hi',you:3-netMe,rule:rule()});reset();ns('<b>친구가 들어왔어요!</b> 나는 '+nm(netMe)+'이에요.');say('친구가 들어왔어요');full(true)}sync();status()},onData:onNet,onClose:function(){ns('친구와 연결이 끊겼어요. 방을 다시 만들어 주세요.');NET=null;sync();status()},onError:function(e){ns(esc(e.message))}};
function hostRoom(){if(!window.HLNet){ns('연결 도구를 불러오지 못했어요.');return}if(NET){NET.close();NET=null}netHost=true;netMe=+$('#me').value;ns('방을 만드는 중…');$('#om-host').disabled=true;
 HLNet.host('hlomok',NH).then(function(api){NET=api;var u=HLNet.link(api.code);$('#om-link').value=u;$('#om-lk').hidden=false;ns('<b>방을 만들었어요.</b> 이제 ‘② 친구에게 링크 보내기’를 눌러 링크를 보내세요. 친구가 열면 바로 시작해요.');$('#om-host').disabled=false;$('#om-host').textContent='방 다시 만들기';status()}).catch(function(e){ns(esc(e.message));$('#om-host').disabled=false})}
function joinRoom(code){netHost=false;ns('친구 방에 들어가는 중…');HLNet.join('hlomok',code,NH).then(function(api){NET=api;sync();status()}).catch(function(e){ns(esc(e.message)+' <button type="button" class="om-mini" id="om-retry">다시 연결</button>');var b=$('#om-retry');if(b)b.onclick=function(){joinRoom(code)}})}

/* 처음 값 */
$('#mode').value=OPT.mode==='pvp'?'pvp':'ai';$('#lv').value=String(Math.max(0,Math.min(3,OPT.lv|0)));$('#me').value=OPT.me===2?'2':'1';$('#rule').value=/^(free|exact|renju)$/.test(OPT.rule)?OPT.rule:'free';$('#num').checked=!!OPT.num;$('#confirm').checked=!!OPT.confirm;$('#snd').checked=OPT.snd!==false;$('#voice').checked=OPT.voice!==false;sync();
$('#new').onclick=newGame;$('#undo').onclick=undo;$('#hint').onclick=doHint;$('#rv').onclick=enterReview;$('#rvx').onclick=exitReview;$('#rvp').onclick=function(){step(-1)};$('#rvn2').onclick=function(){step(1)};$('#rvs').onclick=function(){step(-999)};$('#rve').onclick=function(){step(999)};
function full(on){var G=$('#om-game');G.classList.toggle('om-full',on);document.documentElement.classList.toggle('om-lock',on);fit();if(on)cv.focus({preventScroll:true})}
$('#full').onclick=function(){full(true)};$('#fx').onclick=function(){full(false)};$('#fnew').onclick=newGame;$('#fundo').onclick=undo;$('#fhint').onclick=doHint;
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&$('#om-game').classList.contains('om-full'))full(false)});
$('#rvr').oninput=function(){review=+this.value;rvText();draw()};
$('#again').onclick=newGame;$('#banrv').onclick=enterReview;
['#mode','#me','#rule'].forEach(function(s){$(s).addEventListener('change',function(){if(s==='#mode'&&!isNet()&&NET){NET.close();NET=null}if(s==='#me'&&isNet()&&!(NET&&NET.connected()))netMe=+$('#me').value;if(isNet()&&NET&&NET.connected()&&s!=='#mode'){NET.send({t:'new',you:3-netMe,rule:rule()})}sync();reset()})});
$('#lv').addEventListener('change',function(){save();status()});
['#num','#snd','#voice'].forEach(function(s){$(s).addEventListener('change',function(){save();draw()})});
$('#confirm').addEventListener('change',function(){ghost=null;save();status();draw()});
window.addEventListener('resize',fit);
window.HLOmok={place:function(x,y){ghost=null;if(place(x,y))aiTurn()},board:function(){return B},over:function(){return over},hist:function(){return hist},aiMove:function(p,l){return aiMove(p,l==null?lv():l)},forbidden:forbidden,set:function(stones,t){reset();token++;stones.forEach(function(s){B[s[1]][s[0]]=s[2];hist.push(s)});turn=t;draw()}};
$('#om-host').onclick=hostRoom;$('#om-share').onclick=function(){HLNet.share($('#om-link').value,'홍오목 같이 둬요').then(function(r){if(r==='copied')ns('링크를 복사했어요. 카톡에 붙여 넣어 보내 주세요.')})};$('#om-copy').onclick=function(){HLNet.copy($('#om-link').value).then(function(r){ns(r==='fail'?'복사하지 못했어요. 링크를 길게 눌러 복사해 주세요.':'링크를 복사했어요. 카톡에 붙여 넣어 보내 주세요.')})};
MEMO={};B=null;fit();
var RM=window.HLNet&&HLNet.roomParam();if(RM){$('#mode').value='net';sync();reset();joinRoom(RM)}else reset();
})();
