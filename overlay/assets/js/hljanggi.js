/* 홍장기 — 컴퓨터(4단계)·둘이 두기, 상차림 선택, 장군 표시, 무르기·힌트·복기, 음성 안내 (2026-12-22) */
(function(){
'use strict';
var $=function(s){return document.querySelector(s)};
var store={get:function(k,d){try{var v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}},set:function(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
var cv=$('#jg-cv');if(!cv)return;var c=cv.getContext('2d');
var W=9,H=10,CHO=1,HAN=2;
/* 기물: K 궁 A 사 E 상 H 마 R 차 C 포 P 졸·병 */
var VAL={K:0,A:3,E:3,H:5,R:13,C:7,P:2};
var HANJA={K:['楚','漢'],A:['士','士'],E:['象','象'],H:['馬','馬'],R:['車','車'],C:['包','包'],P:['卒','兵']};
var HANGUL={K:['초','한'],A:['사','사'],E:['상','상'],H:['마','마'],R:['차','차'],C:['포','포'],P:['졸','병']};
var NAME={K:'궁',A:'사',E:'상',H:'마',R:'차',C:'포',P:'졸'};
var SETUP={'마상마상':'HEHE','상마상마':'EHEH','마상상마':'HEEH','상마마상':'EHHE'};
var LV=['쉬움','보통','어려움','고수'];
var B,turn,hist,over,sel=null,moves=[],last=null,review=-1,token=0,thinking=false,result=null,winner=0,hint=null,anim=null;
var REC=store.get('jgrec',{lv:[[0,0],[0,0],[0,0],[0,0]],streak:0,best:0});
var OPT=store.get('jgopt',{mode:'ai',lv:1,me:1,mySet:'마상마상',aiSet:'random',hanja:true,snd:true,voice:true});

function inb(x,y){return x>=0&&y>=0&&x<W&&y<H}
function side(p){return p?p.s:0}
function at(x,y){return B[y*W+x]}
function put(x,y,p){B[y*W+x]=p}
function inPal(x,y){return x>=3&&x<=5&&((y>=0&&y<=2)||(y>=7&&y<=9))}
function palCenter(y){return y<=2?1:8}
/* 궁성 대각선: 꼭짓점↔가운데 */
function palDiag(x,y){if(!inPal(x,y))return [];var cy=palCenter(y),out=[];if(x===4&&y===cy){[[1,1],[1,-1],[-1,1],[-1,-1]].forEach(function(d){out.push(d)})}else if(Math.abs(x-4)===1&&Math.abs(y-cy)===1){out.push([4-x,cy-y])}return out}
function fwd(s){return s===CHO?-1:1}

function setup(choSet,hanSet){B=new Array(W*H).fill(null);
 function row(s,y,set){var a=SETUP[set]||'HEHE';var xs=s===CHO?[1,2,6,7]:[7,6,2,1];put(0,y,{t:'R',s:s});put(8,y,{t:'R',s:s});put(3,y,{t:'A',s:s});put(5,y,{t:'A',s:s});for(var i=0;i<4;i++)put(xs[i],y,{t:a[i],s:s})}
 row(HAN,0,hanSet);put(4,1,{t:'K',s:HAN});put(1,2,{t:'C',s:HAN});put(7,2,{t:'C',s:HAN});[0,2,4,6,8].forEach(function(x){put(x,3,{t:'P',s:HAN})});
 row(CHO,9,choSet);put(4,8,{t:'K',s:CHO});put(1,7,{t:'C',s:CHO});put(7,7,{t:'C',s:CHO});[0,2,4,6,8].forEach(function(x){put(x,6,{t:'P',s:CHO})})}

/* 의사 합법수 (자기 궁이 잡히는지는 따로 거름) */
function gen(s,capOnly){var out=[];for(var i=0;i<W*H;i++){var p=B[i];if(!p||p.s!==s)continue;pieceMoves(i%W,(i/W)|0,p,out,capOnly)}return out}
function add(out,fx,fy,tx,ty,s,capOnly){if(!inb(tx,ty))return;var q=at(tx,ty);if(q&&q.s===s)return;if(capOnly&&!q)return;out.push([fx,fy,tx,ty])}
function pieceMoves(x,y,p,out,capOnly){var s=p.s,t=p.t,d,i,k;
 if(t==='K'||t==='A'){[[1,0],[-1,0],[0,1],[0,-1]].concat(palDiag(x,y)).forEach(function(d){var tx=x+d[0],ty=y+d[1];if(inPal(tx,ty)&&palCenter(ty)===palCenter(y))add(out,x,y,tx,ty,s,capOnly)});return}
 if(t==='P'){var f=fwd(s);[[0,f],[1,0],[-1,0]].forEach(function(d){add(out,x,y,x+d[0],y+d[1],s,capOnly)});palDiag(x,y).forEach(function(d){if(d[1]===f)add(out,x,y,x+d[0],y+d[1],s,capOnly)});return}
 if(t==='H'){[[0,1],[0,-1],[1,0],[-1,0]].forEach(function(o){var mx=x+o[0],my=y+o[1];if(!inb(mx,my)||at(mx,my))return;var a=o[0]?[[o[0],1],[o[0],-1]]:[[1,o[1]],[-1,o[1]]];a.forEach(function(e){add(out,x,y,mx+e[0],my+e[1],s,capOnly)})});return}
 if(t==='E'){[[0,1],[0,-1],[1,0],[-1,0]].forEach(function(o){var mx=x+o[0],my=y+o[1];if(!inb(mx,my)||at(mx,my))return;var a=o[0]?[[o[0],1],[o[0],-1]]:[[1,o[1]],[-1,o[1]]];a.forEach(function(e){var m2x=mx+e[0],m2y=my+e[1];if(!inb(m2x,m2y)||at(m2x,m2y))return;add(out,x,y,m2x+e[0],m2y+e[1],s,capOnly)})});return}
 var dirs=[[1,0],[-1,0],[0,1],[0,-1]];
 if(t==='R'){dirs.forEach(function(d){var tx=x+d[0],ty=y+d[1];while(inb(tx,ty)){var q=at(tx,ty);if(q){if(q.s!==s)out.push([x,y,tx,ty]);break}if(!capOnly)out.push([x,y,tx,ty]);tx+=d[0];ty+=d[1]}});
  palDiag(x,y).forEach(function(d){var tx=x+d[0],ty=y+d[1];while(inPal(tx,ty)&&palCenter(ty)===palCenter(y)){var q=at(tx,ty);if(q){if(q.s!==s)out.push([x,y,tx,ty]);break}if(!capOnly)out.push([x,y,tx,ty]);if(!(tx===4&&ty===palCenter(ty)))break;tx+=d[0];ty+=d[1]}});return}
 if(t==='C'){var slide=function(d){var tx=x+d[0],ty=y+d[1],jumped=false;while(inb(tx,ty)){var q=at(tx,ty);if(!jumped){if(q){if(q.t==='C')return;jumped=true}}else{if(q){if(q.s!==s&&q.t!=='C')out.push([x,y,tx,ty]);return}if(!capOnly)out.push([x,y,tx,ty])}tx+=d[0];ty+=d[1]}};
  dirs.forEach(slide);
  /* 궁성 대각선: 꼭짓점에서 가운데 기물을 넘어 반대 꼭짓점으로만 */
  if(inPal(x,y)){var cy=palCenter(y);if(Math.abs(x-4)===1&&Math.abs(y-cy)===1){var mid=at(4,cy);if(mid&&mid.t!=='C'){var tx=8-x,ty=2*cy-y,q=at(tx,ty);if(!q){if(!capOnly)out.push([x,y,tx,ty])}else if(q.s!==s&&q.t!=='C')out.push([x,y,tx,ty])}}}
  return}}
function kingPos(s){for(var i=0;i<W*H;i++){var p=B[i];if(p&&p.t==='K'&&p.s===s)return [i%W,(i/W)|0]}return null}
function attacked(x,y,by){var ms=gen(by,true);for(var i=0;i<ms.length;i++)if(ms[i][2]===x&&ms[i][3]===y)return true;return false}
function inCheck(s){var k=kingPos(s);return k?attacked(k[0],k[1],3-s):true}
function doMove(m){var cap=at(m[2],m[3]);put(m[2],m[3],at(m[0],m[1]));put(m[0],m[1],null);return cap}
function undoMove(m,cap){put(m[0],m[1],at(m[2],m[3]));put(m[2],m[3],cap)}
function legal(s){var ms=gen(s,false),out=[];for(var i=0;i<ms.length;i++){var cap=doMove(ms[i]);if(!inCheck(s))out.push(ms[i]);undoMove(ms[i],cap)}return out}
/* 빅장: 두 궁이 같은 줄에서 사이에 아무것도 없으면 마주 봄 */
function bikjang(){var a=kingPos(CHO),b=kingPos(HAN);if(!a||!b||a[0]!==b[0])return false;for(var y=Math.min(a[1],b[1])+1;y<Math.max(a[1],b[1]);y++)if(at(a[0],y))return false;return true}
function score(s){var t=s===HAN?1.5:0;for(var i=0;i<W*H;i++){var p=B[i];if(p&&p.s===s)t+=VAL[p.t]}return t}

/* ---------- 컴퓨터 ---------- */
var PST_P=function(p,y){var adv=p.s===CHO?6-y:y-3;return adv>0?adv*0.15:0};
function evalB(s){var mat=[0,0,0],prox=[0,0,0],v=0;for(var i=0;i<W*H;i++){var p=B[i];if(!p)continue;var x=i%W,y=(i/W)|0,e=VAL[p.t];mat[p.s]+=VAL[p.t];if(p.t==='P')e+=PST_P(p,y);else if(p.t==='H'||p.t==='C'||p.t==='R'){e+=(4-Math.abs(4-x))*0.03;var deep=p.s===CHO?(y<=4):(y>=5);if(deep)e+=p.t==='R'?0.35:0.25;var ecy=p.s===CHO?1:8;var dist=Math.abs(x-4)+Math.abs(y-ecy);if(dist<=4)prox[p.s]+=(5-dist)*0.12}v+=p.s===s?e:-e}
 var o=3-s,lead=mat[s]-mat[o],kf=lead>12?3:lead<-12?0.5:1,ko=lead<-12?3:lead>12?0.5:1;v+=prox[s]*kf-prox[o]*ko;
 if(Math.abs(lead)>12){var w=lead>0?o:s,kk=kingPos(w);if(kk){var km=[];pieceMoves(kk[0],kk[1],B[kk[1]*W+kk[0]],km,false);v+=(lead>0?-1:1)*km.length*0.25}}
 var mob=gen(s,false).length-gen(o,false).length;var ck=inCheck(o)?0.3:0;return v+mob*0.04+ck+(s===HAN?1.5:-1.5)}
var DL=0,stop=false,nodes=0;
function order(ms){return ms.map(function(m){var q=at(m[2],m[3]),a=at(m[0],m[1]);return [m,q?(q.t==='K'?1000:VAL[q.t]*10-VAL[a.t]):0]}).sort(function(a,b){return b[1]-a[1]}).map(function(e){return e[0]})}
function qs(s,al,be,d){nodes++;var st=evalB(s),best=st;if(st>=be)return st;if(st>al)al=st;if(d<=0)return st;var ms=order(gen(s,true));for(var i=0;i<ms.length;i++){var q=at(ms[i][2],ms[i][3]);if(q.t==='K')return 900;var cap=doMove(ms[i]);var v=-qs(3-s,-be,-al,d-1);undoMove(ms[i],cap);if(v>best)best=v;if(v>=be)return v;if(v>al)al=v}return best}
function search(s,dep,al,be,ply){if((++nodes&511)===0&&Date.now()>DL)stop=true;if(stop)return 0;if(dep<=0)return qs(s,al,be,4);
 var ms=order(gen(s,false));if(!ms.length)return -900+ply;var best=-1e9,any=false;
 for(var i=0;i<ms.length;i++){var q=at(ms[i][2],ms[i][3]);if(q&&q.t==='K')return 900-ply;var cap=doMove(ms[i]);var v;
  if(inCheck(s)){undoMove(ms[i],cap);continue}any=true;v=-search(3-s,dep-1,-be,-al,ply+1);undoMove(ms[i],cap);if(stop)return 0;if(v>best)best=v;if(v>al)al=v;if(al>=be)break}
 if(!any)return -900+ply;return best}
function rep(m,s){var n=0;for(var i=hist.length-1,k=0;i>=0&&k<8;i--,k++){var h=hist[i];if(h.s!==s)continue;if(h.m[0]===m[2]&&h.m[1]===m[3]&&h.m[2]===m[0]&&h.m[3]===m[1])n+=0.6;if(h.m[2]===m[2]&&h.m[3]===m[3])n+=0.15}return n}
function aiMove(s,lv){var ms=legal(s);if(!ms.length)return null;
 if(lv===0){var caps=ms.filter(function(m){return at(m[2],m[3])});if(caps.length&&Math.random()<0.6)return order(caps)[0];var sc=ms.map(function(m){var cap=doMove(m);var v=-qs(3-s,-1e9,1e9,1)+Math.random()*3;undoMove(m,cap);return [m,v]}).sort(function(a,b){return b[1]-a[1]});return sc[Math.floor(Math.random()*Math.min(4,sc.length))][0]}
 var maxD=[1,2,3,5][lv],budget=[0,450,1000,1700][lv];DL=Date.now()+budget;stop=false;nodes=0;
 var root=order(ms),best=root[0],bestV=-1e9;
 for(var d=1;d<=maxD;d++){var al=-1e9,bm=null,bv=-1e9;for(var i=0;i<root.length;i++){var cap=doMove(root[i]);var adj=(lv===1?Math.random()*0.6:Math.random()*0.05)-rep(root[i],s);var v=-search(3-s,d-1,-1e9,-(al-0.7),1)+adj;undoMove(root[i],cap);if(stop)break;if(v>bv){bv=v;bm=root[i]}if(v>al)al=v}
  if(stop&&d>1)break;if(bm){best=bm;bestV=bv;root.splice(root.indexOf(bm),1);root.unshift(bm)}if(bestV>800)break}
 return best}

/* ---------- 그리기 ---------- */
var DPR=1,S=600,SH=660,cell=60,ox=30,oy=30,wood=null,T=18;
function flip(){return (isAI()||isNet())&&me()===HAN}
function vx(x){return flip()?8-x:x}function vy(y){return flip()?9-y:y}
function px(x){return ox+vx(x)*cell}function py(y){return oy+vy(y)*cell}
function fit(){var G=$('#jg-game'),full=G.classList.contains('jg-full');var w=Math.min(cv.parentNode.clientWidth||560,600);if(full){var used=0;['#jgT','#jgB'].forEach(function(q){used+=$(q).offsetHeight+16});used+=$('.jg-fbar').offsetHeight+30;w=Math.min(window.innerWidth-20,(window.innerHeight-used)*0.9,720)}w=Math.max(220,Math.floor(w));
 DPR=Math.min(window.devicePixelRatio||1,3);S=w;cell=w/9.4;ox=cell*0.7;oy=cell*0.7;SH=oy*2+cell*9;T=Math.round(w*0.035);cv.style.width=w+'px';cv.style.height=Math.round(SH+T)+'px';cv.width=Math.round(w*DPR);cv.height=Math.round((SH+T)*DPR);wood=null;draw()}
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
function shownBoard(){if(review<0)return null;var bb=B.slice();for(var i=hist.length-1;i>=review;i--){var h=hist[i];bb[h.m[0]+h.m[1]*W]=bb[h.m[2]+h.m[3]*W];bb[h.m[2]+h.m[3]*W]=h.cap}return bb}
function octagon(x,y,r){c.beginPath();for(var i=0;i<8;i++){var a=Math.PI/8+i*Math.PI/4;c.lineTo(x+r*Math.cos(a),y+r*Math.sin(a))}c.closePath()}
function drawPiece(x,y,p,scale,alpha){var big=p.t==='K'?0.46:(p.t==='A'||p.t==='P')?0.34:0.41;var r=cell*big*(scale||1);var cx=px(x),cy=py(y),th=r*0.22;c.save();c.globalAlpha=alpha==null?1:alpha;
 c.save();c.shadowColor='rgba(40,20,0,.5)';c.shadowBlur=r*0.3;c.shadowOffsetX=r*0.1;c.shadowOffsetY=r*0.14;octagon(cx,cy+th,r);c.fillStyle='#8A6232';c.fill();c.restore();
 octagon(cx,cy+th,r);var sd=c.createLinearGradient(cx,cy,cx,cy+th+r);sd.addColorStop(0,'#C9A46A');sd.addColorStop(1,'#8A6232');c.fillStyle=sd;c.fill();
 octagon(cx,cy,r);var g=c.createLinearGradient(cx-r,cy-r,cx+r,cy+r);g.addColorStop(0,'#FFF6E2');g.addColorStop(.6,'#F1DDB3');g.addColorStop(1,'#E2C58F');c.fillStyle=g;c.fill();
 c.save();octagon(cx,cy,r);c.clip();c.strokeStyle='rgba(150,105,50,.12)';c.lineWidth=r*0.05;for(var k=-3;k<=3;k++){c.beginPath();c.moveTo(cx-r,cy+k*r*0.3);c.quadraticCurveTo(cx,cy+k*r*0.3+r*0.12,cx+r,cy+k*r*0.3);c.stroke()}
 var hl=c.createRadialGradient(cx-r*.4,cy-r*.5,0,cx-r*.4,cy-r*.5,r*1.1);hl.addColorStop(0,'rgba(255,255,255,.55)');hl.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=hl;c.fillRect(cx-r,cy-r,2*r,2*r);c.restore();
 var col=p.s===CHO?'#1D4ED8':'#C81E1E';octagon(cx,cy,r);c.lineWidth=Math.max(1,cell*.022);c.strokeStyle='rgba(120,80,30,.55)';c.stroke();octagon(cx,cy,r*.82);c.lineWidth=Math.max(1,cell*.03);c.strokeStyle=col;c.stroke();
 var hj=$('#jg-hanja').checked,txt=(hj?HANJA:HANGUL)[p.t][p.s===CHO?0:1];c.textAlign='center';c.textBaseline='middle';c.font=(hj?'700 ':'800 ')+Math.round(r*(hj?1.1:0.96))+'px "Noto Serif CJK KR","Noto Serif KR","Batang","Apple SD Gothic Neo",serif';
 c.fillStyle='rgba(255,255,255,.7)';c.fillText(txt,cx+r*0.03,cy+r*0.08);c.fillStyle=col;c.fillText(txt,cx,cy+r*0.04);c.restore()}
function draw(){if(!B)return;if(!wood)wood=woodSlab(S,SH,T,DPR,11);c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,cv.width,cv.height);c.drawImage(wood,0,0);c.setTransform(DPR,0,0,DPR,0,0);
 var lw=Math.max(1,S/520);[['rgba(255,236,200,.55)',lw*0.9,lw*0.9],['#4A3418',lw,0]].forEach(function(st){c.strokeStyle=st[0];c.lineWidth=st[1];var o=st[2];for(var x=0;x<W;x++){c.beginPath();c.moveTo(ox+x*cell+o,oy+o);c.lineTo(ox+x*cell+o,oy+9*cell+o);c.stroke()}for(var y=0;y<H;y++){c.beginPath();c.moveTo(ox+o,oy+y*cell+o);c.lineTo(ox+8*cell+o,oy+y*cell+o);c.stroke()}});
 [0,7].forEach(function(t){c.beginPath();c.moveTo(ox+3*cell,oy+t*cell);c.lineTo(ox+5*cell,oy+(t+2)*cell);c.moveTo(ox+5*cell,oy+t*cell);c.lineTo(ox+3*cell,oy+(t+2)*cell);c.stroke()});
 c.lineWidth=Math.max(1.6,S/300);c.strokeRect(ox,oy,8*cell,9*cell);
 var bb=shownBoard()||B,save=B;B=bb;
 if(review<0&&last){[[last[0],last[1]],[last[2],last[3]]].forEach(function(q,i){c.fillStyle=i?'rgba(229,72,77,.22)':'rgba(229,72,77,.12)';c.beginPath();c.arc(px(q[0]),py(q[1]),cell*.47,0,7);c.fill()})}
 if(review>=0&&review>0){var h=hist[review-1];c.fillStyle='rgba(229,72,77,.22)';c.beginPath();c.arc(px(h.m[2]),py(h.m[3]),cell*.47,0,7);c.fill()}
 var k=review<0&&!over&&inCheck(turn)?kingPos(turn):null;if(k){c.fillStyle='rgba(220,38,38,.35)';c.beginPath();c.arc(px(k[0]),py(k[1]),cell*.56,0,7);c.fill()}
 var now=performance.now();
 for(var i=0;i<W*H;i++){var p=B[i];if(!p)continue;var X=i%W,Y=(i/W)|0;if(anim&&review<0&&anim.x===X&&anim.y===Y){var t=Math.min(1,(now-anim.t)/180),e=1-Math.pow(1-t,3);var fx=px(anim.fx)+(px(X)-px(anim.fx))*e,fy=py(anim.fy)+(py(Y)-py(anim.fy))*e;c.save();c.translate(fx-px(X),fy-py(Y));drawPiece(X,Y,p,1+0.08*(1-e));c.restore()}else drawPiece(X,Y,p,sel&&sel[0]===X&&sel[1]===Y?1.08:1)}
 if(sel&&review<0){c.strokeStyle='#F59E0B';c.lineWidth=Math.max(2,cell*.06);c.beginPath();c.arc(px(sel[0]),py(sel[1]),cell*.48,0,7);c.stroke();moves.forEach(function(m){var q=at(m[2],m[3]);if(q){c.strokeStyle='rgba(220,38,38,.85)';c.lineWidth=Math.max(2,cell*.07);c.beginPath();c.arc(px(m[2]),py(m[3]),cell*.46,0,7);c.stroke()}else{c.fillStyle='rgba(245,158,11,.85)';c.beginPath();c.arc(px(m[2]),py(m[3]),cell*.14,0,7);c.fill()}})}
 if(hint&&review<0){c.strokeStyle='#7C3AED';c.lineWidth=Math.max(2,cell*.06);c.setLineDash([cell*.12,cell*.08]);[[hint[0],hint[1]],[hint[2],hint[3]]].forEach(function(q){c.beginPath();c.arc(px(q[0]),py(q[1]),cell*.48,0,7);c.stroke()});c.setLineDash([]);c.beginPath();c.moveTo(px(hint[0]),py(hint[1]));c.lineTo(px(hint[2]),py(hint[3]));c.stroke()}
 B=save;if(anim&&now-anim.t<190)requestAnimationFrame(draw)}

/* ---------- 소리·음성 ---------- */
var AC=null;function tock(cap){if(!$('#jg-snd').checked)return;try{AC=AC||new (window.AudioContext||window.webkitAudioContext)();var t=AC.currentTime,o=AC.createOscillator(),g=AC.createGain(),f=AC.createBiquadFilter();o.type='triangle';o.frequency.setValueAtTime(cap?300:420,t);o.frequency.exponentialRampToValueAtTime(120,t+.09);f.type='lowpass';f.frequency.value=1500;g.gain.setValueAtTime(cap?.5:.35,t);g.gain.exponentialRampToValueAtTime(.001,t+.16);o.connect(f);f.connect(g);g.connect(AC.destination);o.start(t);o.stop(t+.17)}catch(e){}}
var KV=null;function say(t){if(!$('#jg-voice').checked||!window.speechSynthesis)return;try{var u=new SpeechSynthesisUtterance(t);u.lang='ko-KR';u.rate=1.05;if(!KV){var vs=speechSynthesis.getVoices()||[];KV=vs.filter(function(v){return /^ko/i.test(v.lang)})[0]||null}if(KV)u.voice=KV;speechSynthesis.cancel();speechSynthesis.speak(u)}catch(e){}}

/* ---------- 진행 ---------- */
function isAI(){return $('#jg-mode').value==='ai'}function isNet(){return $('#jg-mode').value==='net'}var NET=null,netMe=1,netHost=false,SETS=null;function me(){return isNet()?netMe:+$('#jg-me').value}function locked(){return (isAI()&&turn!==me())||(isNet()&&(!NET||!NET.connected()||turn!==me()))}function lv(){return +$('#jg-lv').value}
function sn(s){return s===CHO?'초':'한'}
function chip(s){return '<i class="jg-chip jg-'+(s===CHO?'c':'h')+'">'+sn(s)+'</i>'}
function msg(t){$('#jg-st').innerHTML=t}
function capturedBy(s){var o=[];hist.forEach(function(h){if(h.cap&&h.cap.s!==s&&h.s===s)o.push(h.cap)});return o}
function panels(){var ai=isAI(),net=isNet(),m=me(),bot=ai||net?m:CHO,top=3-bot;
 function pl(el,s,who){var on=!over&&review<0&&turn===s;el.className='jg-pl'+(on?' on':'');var cap=capturedBy(s).map(function(p){return '<i class="jg-mini jg-'+(p.s===CHO?'c':'h')+'">'+HANGUL[p.t][p.s===CHO?0:1]+'</i>'}).join('');
  var tg=over?(winner===s?'승리':''):(on?(ai&&s!==m&&thinking?'<i class="jg-sp"></i>생각 중':(inCheck(s)?'장군!':'차례')):'');
  el.innerHTML='<span class="jg-av jg-'+(s===CHO?'c':'h')+'">'+sn(s)+'</span><span class="jg-pi"><span class="jg-nm">'+who+'</span><span class="jg-sb">'+sn(s)+' · '+score(s).toFixed(1).replace('.0','')+'점'+(cap?' · '+cap:'')+'</span></span>'+(tg?'<span class="jg-tg'+(tg==='장군!'?' red':'')+'">'+tg+'</span>':'')}
 pl($('#jgT'),top,ai?'컴퓨터 ('+LV[lv()]+')':net?'친구'+(NET&&NET.connected()?'':' (기다리는 중)'):sn(top));pl($('#jgB'),bot,ai||net?'나':sn(bot))}
function status(){$('#jg-rec').textContent=isAI()?LV[lv()]+' 전적 '+REC.lv[lv()][0]+'승 '+REC.lv[lv()][1]+'패'+(REC.streak>1?' · '+REC.streak+'연승':''):'';panels();if(over||review>=0)return;
 var ch=inCheck(turn);if(isNet()){if(!NET||!NET.connected())msg('친구와 연결되면 시작해요');else msg(turn===me()?chip(turn)+(ch?'<b class="red">장군이에요! 궁을 지키세요</b>':'내 차례예요. 움직일 기물을 누르세요'):chip(turn)+'친구 차례예요'+(ch?' — <b class="red">장군!</b>':''))}else if(isAI())msg(turn===me()?chip(turn)+(ch?'<b class="red">장군이에요! 궁을 지키세요</b>':'내 차례예요. 움직일 기물을 누르세요'):chip(turn)+'컴퓨터가 생각 중…');else msg(chip(turn)+sn(turn)+' 차례예요'+(ch?' — <b class="red">장군!</b>':''));
 $('#jg-undo').disabled=!hist.length||(isNet()&&!(NET&&NET.connected()));$('#jg-hint').disabled=thinking||locked()||isNet()}
function banner(t,s){var b=$('#jg-ban');b.querySelector('b').textContent=t;b.querySelector('span').textContent=s;b.hidden=false}
function finish(w,why){over=true;winner=w;var t,s=why;
 if(isAI()){if(w===me()){REC.lv[lv()][0]++;REC.streak++;REC.best=Math.max(REC.best,REC.streak);t='이겼어요! 🎉';result='w';say('외통! 이겼어요')}else if(w){REC.lv[lv()][1]++;REC.streak=0;t='컴퓨터가 이겼어요';result='l';say('컴퓨터가 이겼어요')}else{t='비겼어요';result=null}store.set('jgrec',REC)}
 else if(isNet()){t=w===me()?'이겼어요! 🎉':'친구가 이겼어요';s=why+' ‘한 판 더’를 누르면 진영을 바꿔 다시 둬요.';say(w===me()?'외통! 이겼어요':'친구가 이겼어요')}
 else{t=w?sn(w)+'이 이겼어요!':'비겼어요';say(t)}
 msg((w?chip(w):'')+t);banner(t,s);$('#jg-rv').hidden=false;status()}
function play(m){var p=at(m[0],m[1]);var wasCheck=inCheck(turn);var cap=doMove(m);hist.push({m:m,cap:cap,s:turn,p:p});last=m;anim={x:m[2],y:m[3],fx:m[0],fy:m[1],t:performance.now()};sel=null;moves=[];hint=null;tock(!!cap);
 var o=3-turn;turn=o;var lm=legal(o);
 if(!lm.length){finish(3-o,inCheck(o)?'외통수예요. '+hist.length+'수 만에 끝났어요.':'둘 수 있는 수가 없어요.');draw();return}
 if(inCheck(o))say('장군');else if(wasCheck)say('멍군');else if(cap)say(NAME[cap.t]+' 잡았어요');
 if(hist.length>=200){var a2=score(CHO),b2=score(HAN);finish(a2>b2?CHO:HAN,'200수가 지나 점수로 판정했어요 ('+a2+' 대 '+b2+').');draw();return}
 status();draw()}
function aiTurn(){if(over||!isAI()||turn===me())return;thinking=true;status();var my=++token;setTimeout(function(){if(my!==token)return;var m=aiMove(turn,lv());thinking=false;if(my!==token)return;if(m)play(m);status()},260)}
function reset(forced){token++;thinking=false;var ai=isAI()||isNet(),m=me();var mySet=$('#jg-myset').value,aiS=$('#jg-aiset').value;var keys=Object.keys(SETUP);if(aiS==='random')aiS=keys[Math.floor(Math.random()*4)];
 var cs=ai?(m===CHO?mySet:aiS):mySet,hs=ai?(m===HAN?mySet:aiS):$('#jg-aiset').value==='random'?mySet:$('#jg-aiset').value;
 if(forced&&forced.cs){cs=forced.cs;hs=forced.hs}SETS={cs:cs,hs:hs};setup(cs,hs);turn=CHO;hist=[];over=false;sel=null;moves=[];last=null;review=-1;hint=null;anim=null;result=null;winner=0;$('#jg-ban').hidden=true;$('#jg-rv').hidden=true;$('#jg-rvbar').hidden=true;save();sync();fit();status();draw();aiTurn()}
function cellAt(e){var r=cv.getBoundingClientRect();var mx=(e.clientX-r.left)*(S/r.width),my=(e.clientY-r.top)*((SH+T)/r.height);var X=Math.round((mx-ox)/cell),Y=Math.round((my-oy)/cell);if(X<0||Y<0||X>8||Y>9)return null;return [flip()?8-X:X,flip()?9-Y:Y]}
cv.addEventListener('click',function(e){if(review>=0)exitReview();if(over||thinking)return;if(locked())return;var q=cellAt(e);if(!q)return;var p=at(q[0],q[1]);
 if(sel){var mv=moves.filter(function(m){return m[2]===q[0]&&m[3]===q[1]})[0];if(mv){play(mv);netMove(mv);aiTurn();return}}
 if(p&&p.s===turn){sel=q;moves=legal(turn).filter(function(m){return m[0]===q[0]&&m[1]===q[1]});if(!moves.length)msg(chip(turn)+'이 기물은 지금 움직일 수 없어요'+(inCheck(turn)?' (장군을 먼저 막아야 해요)':''));else status()}else{sel=null;moves=[]}draw()});
function undo(){if(isNet()){netUndoReq();return}undoN()}
function undoN(cnt){if(!hist.length)return;token++;thinking=false;if(review>=0)exitReview();if(over&&isAI()&&result){if(result==='w'){REC.lv[lv()][0]--;REC.streak=Math.max(0,REC.streak-1)}else REC.lv[lv()][1]--;store.set('jgrec',REC)}result=null;
 var n=cnt||1;if(isAI())n=hist[hist.length-1].s===me()?1:2;for(var i=0;i<n&&hist.length;i++){var h=hist.pop();undoMove(h.m,h.cap);turn=h.s}
 last=hist.length?hist[hist.length-1].m:null;over=false;winner=0;sel=null;moves=[];hint=null;anim=null;$('#jg-ban').hidden=true;$('#jg-rv').hidden=true;if(isAI()&&turn!==me()){status();draw();aiTurn();return}status();draw()}
function doHint(){if(over||thinking||locked()||isNet())return;var m=aiMove(turn,2);if(m){hint=m;sel=null;moves=[];var p=at(m[0],m[1]);msg(chip(turn)+'보라색 점선: '+NAME[p.t]+'을(를) 옮겨 보세요');say(NAME[p.t]+'을 움직여 보세요');draw()}}
function enterReview(){review=hist.length;$('#jg-rvbar').hidden=false;$('#jg-ban').hidden=true;var r=$('#jg-rvr');r.max=hist.length;r.value=hist.length;rvText();panels();draw()}
function exitReview(){review=-1;$('#jg-rvbar').hidden=true;draw();status()}
function rvText(){$('#jg-rvn').textContent=review+' / '+hist.length+'수';var h=hist[review-1];msg(h?chip(h.s)+review+'수: '+NAME[h.p.t]+(h.cap?' — '+NAME[h.cap.t]+' 잡음':''):'첫 수 전')}
function step(d){review=Math.max(0,Math.min(hist.length,review+d));$('#jg-rvr').value=review;rvText();draw()}
function save(){OPT={mode:isNet()?'ai':$('#jg-mode').value,lv:lv(),me:me(),mySet:$('#jg-myset').value,aiSet:$('#jg-aiset').value,hanja:$('#jg-hanja').checked,snd:$('#jg-snd').checked,voice:$('#jg-voice').checked};store.set('jgopt',OPT)}
function sync(){var ai=isAI(),net=isNet();$('#jg-lvf').style.display=ai?'':'none';$('#jg-mef').style.display=ai||(net&&!(NET&&NET.connected()))?'':'none';$('#jg-myl').textContent=ai||net?'내 상차림':'초 상차림';$('#jg-ail').textContent=ai?'컴퓨터 상차림':net?'친구 상차림':'한 상차림';$('#jg-net').hidden=!net;if(net&&!NET)netMe=+$('#jg-me').value}
/* ---------- 친구와 온라인 ---------- */
function ns(t){$('#jg-ns').innerHTML=t}
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function newGame(){if(isNet()&&NET&&NET.connected()){netMe=3-netMe;reset();NET.send({t:'new',you:3-netMe,cs:SETS.cs,hs:SETS.hs});ns('새 판이에요. 이번엔 내가 '+sn(netMe)+'이에요.');say('새 판이에요');return}reset()}
function netMove(m){if(isNet()&&NET)NET.send({t:'mv',m:m})}
function netUndoReq(){if(!NET||!NET.connected()||!hist.length||over)return;NET.send({t:'undo?'});ns('친구에게 무르기를 부탁했어요…')}
function lastOwn(s){for(var i=hist.length-1;i>=0;i--)if(hist[i].s===s)return hist.length-i;return 0}
function onNet(d){if(!d||!d.t)return;
 if(d.t==='hi'||d.t==='new'){netMe=d.you;reset({cs:d.cs,hs:d.hs});ns(d.t==='hi'?'<b>연결됐어요.</b> 친구 방에 들어왔어요. 나는 '+sn(netMe)+'이에요.':'친구가 새 판을 시작했어요. 나는 '+sn(netMe)+'이에요.');say(d.t==='hi'?'연결됐어요':'새 판이에요');if(d.t==='hi')full(true)}
 else if(d.t==='mv'){if(turn===me()||over||!d.m)return;var ok=legal(turn).some(function(x){return x[0]===d.m[0]&&x[1]===d.m[1]&&x[2]===d.m[2]&&x[3]===d.m[3]});if(ok)play(d.m)}
 else if(d.t==='undo?'){var k=lastOwn(3-me());if(!k){NET.send({t:'undo-no'});return}if(window.confirm('친구가 무르기를 부탁했어요. 들어줄까요?')){NET.send({t:'undo!',k:k});undoN(k)}else NET.send({t:'undo-no'})}
 else if(d.t==='undo!'){undoN(d.k);ns('친구가 무르기를 들어줬어요.')}
 else if(d.t==='undo-no'){ns('친구가 무르기를 거절했어요.')}
 else if(d.t==='full'){ns('이미 두 사람이 두고 있는 방이에요.')}
 sync();status()}
var NH={onOpen:function(){if(netHost){reset();NET.send({t:'hi',you:3-netMe,cs:SETS.cs,hs:SETS.hs});ns('<b>친구가 들어왔어요!</b> 나는 '+sn(netMe)+'이에요.');say('친구가 들어왔어요');full(true)}sync();status()},onData:onNet,onClose:function(){ns('친구와 연결이 끊겼어요. 방을 다시 만들어 주세요.');NET=null;sync();status()},onError:function(e){ns(esc(e.message))}};
function hostRoom(){if(!window.HLNet){ns('연결 도구를 불러오지 못했어요.');return}if(NET){NET.close();NET=null}netHost=true;netMe=+$('#jg-me').value;ns('방을 만드는 중…');$('#jg-host').disabled=true;
 HLNet.host('hljanggi',NH).then(function(api){NET=api;$('#jg-link').value=HLNet.link(api.code);$('#jg-lk').hidden=false;ns('<b>방을 만들었어요.</b> 이제 ‘② 친구에게 링크 보내기’를 눌러 링크를 보내세요. 친구가 열면 바로 시작해요.');$('#jg-host').disabled=false;$('#jg-host').textContent='방 다시 만들기';status()}).catch(function(e){ns(esc(e.message));$('#jg-host').disabled=false})}
function joinRoom(code){netHost=false;ns('친구 방에 들어가는 중…');HLNet.join('hljanggi',code,NH).then(function(api){NET=api;sync();status()}).catch(function(e){ns(esc(e.message)+' <button type="button" class="jg-minib" id="jg-retry">다시 연결</button>');var b=$('#jg-retry');if(b)b.onclick=function(){joinRoom(code)}})}

function full(on){$('#jg-game').classList.toggle('jg-full',on);document.documentElement.classList.toggle('jg-lock',on);fit()}
/* 처음 값 */
$('#jg-mode').value=OPT.mode==='pvp'?'pvp':'ai';$('#jg-lv').value=String(Math.max(0,Math.min(3,OPT.lv|0)));$('#jg-me').value=OPT.me===2?'2':'1';if(SETUP[OPT.mySet])$('#jg-myset').value=OPT.mySet;if(OPT.aiSet==='random'||SETUP[OPT.aiSet])$('#jg-aiset').value=OPT.aiSet;$('#jg-hanja').checked=OPT.hanja!==false;$('#jg-snd').checked=OPT.snd!==false;$('#jg-voice').checked=OPT.voice!==false;
$('#jg-new').onclick=newGame;$('#jg-again').onclick=newGame;$('#jg-undo').onclick=undo;$('#jg-hint').onclick=doHint;$('#jg-rv').onclick=enterReview;$('#jg-banrv').onclick=enterReview;$('#jg-rvx').onclick=exitReview;
$('#jg-rvp').onclick=function(){step(-1)};$('#jg-rvn2').onclick=function(){step(1)};$('#jg-rvs').onclick=function(){step(-999)};$('#jg-rve').onclick=function(){step(999)};$('#jg-rvr').oninput=function(){review=+this.value;rvText();draw()};
$('#jg-full').onclick=function(){full(true)};$('#jg-fx').onclick=function(){full(false)};$('#jg-fnew').onclick=newGame;$('#jg-fundo').onclick=undo;$('#jg-fhint').onclick=doHint;
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&$('#jg-game').classList.contains('jg-full'))full(false)});
['#jg-mode','#jg-me','#jg-myset','#jg-aiset'].forEach(function(s){$(s).addEventListener('change',function(){if(s==='#jg-mode'&&!isNet()&&NET){NET.close();NET=null}if(s==='#jg-me'&&isNet()&&!(NET&&NET.connected()))netMe=+$('#jg-me').value;sync();if(isNet()&&NET&&NET.connected()&&s!=='#jg-mode'){reset();NET.send({t:'new',you:3-netMe,cs:SETS.cs,hs:SETS.hs});return}reset()})});$('#jg-lv').addEventListener('change',function(){save();status()});
['#jg-hanja','#jg-snd','#jg-voice'].forEach(function(s){$(s).addEventListener('change',function(){save();draw()})});
window.addEventListener('resize',fit);
$('#jg-host').onclick=hostRoom;$('#jg-share').onclick=function(){HLNet.share($('#jg-link').value,'홍장기 같이 둬요').then(function(r){if(r==='copied')ns('링크를 복사했어요. 카톡에 붙여 넣어 보내 주세요.')})};$('#jg-copy').onclick=function(){HLNet.copy($('#jg-link').value).then(function(r){ns(r==='fail'?'복사하지 못했어요. 링크를 길게 눌러 복사해 주세요.':'링크를 복사했어요. 카톡에 붙여 넣어 보내 주세요.')})};
window.HLJanggi={board:function(){return B},legal:legal,aiMove:aiMove,play:function(m){play(m);aiTurn()},turn:function(){return turn},over:function(){return over},hist:function(){return hist},inCheck:inCheck,setTurn:function(t){turn=t},clear:function(){B=new Array(W*H).fill(null)},put:function(x,y,t,s){put(x,y,t?{t:t,s:s}:null)},draw:draw,status:status};
var RM=window.HLNet&&HLNet.roomParam();if(RM){$('#jg-mode').value='net';sync();reset();joinRoom(RM)}else reset();
})();
