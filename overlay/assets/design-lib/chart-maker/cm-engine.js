/* 홍라이프 그래프 만들기 v2 — 인포그래픽 그래프 카드 엔진 (hs-core.js 필요)
   템플릿 = 디자인 키트 × 그래프 종류 × 색 조합 × 글꼴 × 변형. 카드 한 장을 장면 목록으로 계산합니다. */
(function(g){
'use strict';
var HS=g.HS,CM={};
var mix=HS.mix,rgba=HS.rgba;
function clamp(v,a,b){return Math.max(a,Math.min(b,v))}
function R(v){return Math.round(v*10)/10}

/* ---------- 그래프 종류 ---------- */
CM.KINDS=[
 {k:'bar',n:'세로 막대',ic:'chart-bar'},{k:'hbar',n:'가로 막대 순위',ic:'chart-histogram'},{k:'stack',n:'누적 막대',ic:'chart-arrows'},
 {k:'line',n:'꺾은선',ic:'chart-line'},{k:'area',n:'영역',ic:'chart-area'},{k:'pie',n:'원형',ic:'chart-pie'},{k:'donut',n:'도넛',ic:'chart-donut'},
 {k:'radar',n:'방사형',ic:'chart-radar'},{k:'progress',n:'진행 막대',ic:'list-check'},{k:'rings',n:'원형 진행률',ic:'target'},
 {k:'kpi',n:'숫자 KPI',ic:'trending-up'},{k:'compare',n:'비교 (A vs B)',ic:'scale'},{k:'waffle',n:'사람 그림 비율',ic:'users'}];
CM.kindName=function(k){var x=CM.KINDS.find(function(o){return o.k===k});if(x)return x.n;if(g.CA&&CA.MAP[k])return CA.MAP[k].n;return k};

/* ---------- 색 조합 (첫 색 = 강조색) ---------- */
CM.PALS=[
 {k:'bv',n:'블루바이올렛',s:['#5B5FC7','#9082F0','#57B1E0','#EEA4C4','#6CCFB6','#F8C475']},
 {k:'ocean',n:'오션',s:['#2770D0','#44A2E7','#4CC9C0','#F0B26E','#EA6664','#9282EA']},
 {k:'lav',n:'라벤더',s:['#7F63D9','#AA91F4','#ECAACA','#85B3EF','#EFC672','#64CDAE']},
 {k:'mint',n:'민트',s:['#169D9D','#3BC094','#639DED','#ECB546','#EC81AB','#9E8AEC']},
 {k:'coral',n:'코랄',s:['#EB6D65','#F8A175','#EEC151','#58B9A9','#628FE8','#AB90F0']},
 {k:'sunset',n:'선셋',s:['#E15A7E','#EE9353','#EDBF4C','#9063D9','#47B4E0','#3FA98B']},
 {k:'navygold',n:'네이비 골드',s:['#284289','#DAA643','#6685ED','#93A8DC','#E8776D','#32AEA2']},
 {k:'forest',n:'포레스트',s:['#2D7A5A','#52B788','#7DC4D8','#EAA162','#DD7461','#5464B8']},
 {k:'cherry',n:'체리',s:['#CF4C7C','#F1A1C0','#8069F7','#F7B06F','#3FBAC4','#6481F2']},
 {k:'monob',n:'모노 블루',s:['#233D85','#3763D0','#5789EF','#84AAF4','#ADC6F8','#CCDCFA']},
 {k:'monov',n:'모노 바이올렛',s:['#4E3098','#6E4BCF','#8F73E9','#AC98F1','#C8B9F7','#DED5FA']},
 {k:'candy',n:'캔디',s:['#F876B5','#57BAEF','#F6BD56','#9183F8','#56D2A6','#F89372']},
 {k:'city',n:'시티 리포트',s:['#174569','#418EC0','#CFA420','#7FB7BE','#BD3043','#6C5BC4']},
 {k:'vivid',n:'비비드',s:['#4373EE','#8441E3','#F5478D','#F57D39','#F3B817','#1DC088']},
 {k:'teal',n:'틸 & 코랄',s:['#187784','#35AFB9','#EB8E6D','#EEBF63','#8075DA','#E1677E']},
 {k:'sky',n:'하늘',s:['#3981E3','#5EC8EA','#9F8FF0','#6FCF97','#EAC554','#E45E5E']},
 {k:'plum',n:'플럼',s:['#7A3E9D','#C06BC4','#EEA2A2','#F0C97A','#65B4CE','#557DD2']},
 {k:'neon',n:'네온',s:['#8389F8','#35CCB9','#EE78B6','#F0BA2F','#68A6F2','#A1DD3E']},
 {k:'slate',n:'슬레이트 블루',s:['#3D5A80','#6C8EBF','#E67155','#81B29A','#EDCB94','#8D7BC2']},
 {k:'berry',n:'베리',s:['#6046CA','#D84D7D','#EBA32E','#33AAA0','#6BA8EE','#B182EA']}];
CM.pal=function(k){return CM.PALS.find(function(p){return p.k===k})||CM.PALS[0]};

/* ---------- 디자인 키트 ----------
 dark: 어두운 배경 / hd: plain|center|band / pn: card|glass|none|outline|soft|pop / art: e|i|pe|none
 tf: 제목 글꼴 후보 / bf: 본문 / nf: 숫자 글꼴 / pt: 무늬 후보 / deco: 장식 묶음 */
CM.KITS=[
 {k:'clean',n:'클린 카드',hd:'plain',pn:'card',art:'e',tf:[['Pretendard Variable',700],['Noto Sans KR',700],['Gothic A1',700]],bf:'Pretendard Variable',nf:['Pretendard Variable',700],pt:['plus','fourPointStars','graphPaper'],deco:['sparkle','ring']},
 {k:'night',n:'다크 글로우',dark:1,hd:'plain',pn:'glass',art:'e',tf:[['Pretendard Variable',700],['Gothic A1',700],['IBM Plex Sans KR',700]],bf:'Pretendard Variable',nf:['Pretendard Variable',700],pt:['topography','circuitBoard','signal'],deco:['sparkle','dots']},
 {k:'editorial',n:'에디토리얼',hd:'plain',pn:'none',art:'i',tf:[['Hahmlet',600],['Noto Serif KR',700],['Nanum Myeongjo',700]],bf:'Pretendard Variable',nf:['Hahmlet',600],pt:[null],deco:[],grain:1},
 {k:'glass',n:'그라데이션 글래스',vivid:1,hd:'plain',pn:'card',art:'e',tf:[['Pretendard Variable',700],['Sunflower',700],['Gothic A1',700]],bf:'Pretendard Variable',nf:['Pretendard Variable',700],pt:['bubbles','overlappingCircles','wiggle'],deco:['sparkle','ring']},
 {k:'band',n:'밴드 리포트',hd:'band',pn:'none',art:'e',tf:[['Pretendard Variable',700],['Noto Sans KR',700],['IBM Plex Sans KR',700]],bf:'Pretendard Variable',nf:['Pretendard Variable',700],pt:['diagonalLines','tinyCheckers','plus'],deco:['dots']},
 {k:'callout',n:'핵심 숫자 강조',hd:'plain',pn:'card',art:'e',callout:1,tf:[['Pretendard Variable',700],['Do Hyeon',400],['Gothic A1',700]],bf:'Pretendard Variable',nf:['Pretendard Variable',700],pt:['polkaDots','plus','hexagons'],deco:['sparkle','ring']},
 {k:'pop',n:'파스텔 팝',hd:'center',pn:'pop',art:'e',tf:[['Jua',400],['Do Hyeon',400],['Dongle',700]],bf:'Gowun Dodum',nf:['Jua',400],pt:['polkaDots','happyIntersection','fourPointStars'],deco:['sparkle','plus']},
 {k:'frame',n:'미니멀 프레임',hd:'plain',pn:'none',art:'i',tf:[['Pretendard Variable',600],['IBM Plex Sans KR',500],['Gothic A1',600]],bf:'Pretendard Variable',nf:['Pretendard Variable',600],pt:[null],deco:['bracket']},
 {k:'people',n:'피플 서베이',hd:'plain',pn:'card',art:'pe',tf:[['Pretendard Variable',700],['Gowun Dodum',400],['Sunflower',700]],bf:'Pretendard Variable',nf:['Pretendard Variable',700],pt:['endlessClouds','polkaDots','plus'],deco:['sparkle','dots']},
 {k:'magazine',n:'매거진 넘버',hd:'plain',pn:'soft',art:'e',mark:1,tf:[['Black Han Sans',400],['Gasoek One',400],['Do Hyeon',400]],bf:'Pretendard Variable',nf:['Black Han Sans',400],pt:['tinyCheckers','diagonalLines','plus'],deco:['plus','ring']},
 {k:'blueprint',n:'블루프린트',dark:1,bp:1,hd:'plain',pn:'outline',art:'i',tf:[['IBM Plex Sans KR',600],['Orbit',400],['Pretendard Variable',600]],bf:'IBM Plex Sans KR',nf:['IBM Plex Sans KR',600],pt:['graphPaper','squaresInSquares','plus'],deco:['bracket','plus']},
 {k:'arch',n:'소프트 아치',hd:'center',pn:'card',art:'e',archArt:1,tf:[['Gowun Batang',700],['Pretendard Variable',700],['Hahmlet',600]],bf:'Pretendard Variable',nf:['Pretendard Variable',700],pt:['endlessClouds','wiggle','bubbles'],deco:['blob','sparkle']}];
CM.kit=function(k){return CM.KITS.find(function(x){return x.k===k})||CM.KITS[0]};

/* ---------- 숫자 모양 ---------- */
CM.fmt=function(v,doc,short){if(v==null||v===''||isNaN(v))return '';var um=doc.um||'raw',u=doc.u||'',dec=doc.dec==null?-1:+doc.dec,n=+v,suf='';
 if(um==='auto'){var a=Math.abs(n);if(a>=1e8){n=n/1e8;suf='억'}else if(a>=1e4){n=n/1e4;suf='만'}}
 else if(um==='man'){n=n/1e4;suf='만'}else if(um==='eok'){n=n/1e8;suf='억'}else if(um==='k'){n=n/1e3;suf='천'}else if(um==='pct'){n=n*100}
 var d=dec>=0?dec:(Math.abs(n)>=100||Number.isInteger(n)?0:(Math.abs(n)>=10?1:Math.min(2,(String(n).split('.')[1]||'').length)));
 var s=n.toLocaleString('ko-KR',{minimumFractionDigits:d,maximumFractionDigits:d});return s+suf+(um==='pct'&&!u?'%':u)};
function niceMax(v){if(v<=0)return 1;var e=Math.pow(10,Math.floor(Math.log10(v))),f=v/e;var n=f<=1?1:f<=1.2?1.2:f<=1.5?1.5:f<=2?2:f<=2.5?2.5:f<=3?3:f<=4?4:f<=5?5:f<=6?6:f<=8?8:10;return n*e}

/* ---------- 데이터 ---------- */
CM.series=function(doc){var cols=doc.cols||[],rows=(doc.rows||[]).filter(function(r){return r&&String(r[0]==null?'':r[0]).trim()!==''});
 var S=[];for(var j=1;j<cols.length;j++)S.push({n:cols[j],v:rows.map(function(r){var x=r[j];if(x===''||x==null)return null;x=+String(x).replace(/[,\s원%명]/g,'');return isNaN(x)?null:x})});
 return {labels:rows.map(function(r){return String(r[0])}),S:S}};

/* ---------- 색 계산 ---------- */
function theme(K,P,ov){var s=P.s.slice(),a=s[0],dark=!!K.dark,T={dark:dark,acc:a,s:s};var D=function(c,dl){return HS.desat(c,.8,dl||0)};
 if(K.k==='blueprint'){var base=D(mix(a,'#0A1A4A',0.35),.02);T.bg0=base;T.ink='#F4F7FF';T.sub='#C9D6FF';T.grid='rgba(255,255,255,.16)';T.panel='rgba(255,255,255,0)';T.pst='rgba(255,255,255,.42)';T.s=[ '#FFFFFF',mix(s[1],'#FFFFFF',.35),mix(s[2],'#FFFFFF',.3),'#FFD66B','#7BE0C3','#FF9AA9'];T.track='rgba(255,255,255,.14)';T.chip='rgba(255,255,255,.14)';T.chipInk='#FFFFFF'}
 else if(dark){T.bg0=D(mix(a,'#090B1F',0.86),.012);T.bg1=D(mix(a,'#141A3F',0.72),.012);T.ink='#F5F6FF';T.sub='#B9BEE0';T.grid='rgba(255,255,255,.10)';T.panel='rgba(255,255,255,.06)';T.pst='rgba(255,255,255,.14)';T.s=s.map(function(c){return HS.lum(c)<0.12?mix(c,'#FFFFFF',.35):c});T.track='rgba(255,255,255,.10)';T.chip=rgba(T.s[0],.22);T.chipInk=mix(T.s[0],'#FFFFFF',.7)}
 else if(K.vivid){T.bg0=D(a);T.bg1=D(s[1]);T.ink='#1B1E3A';T.hink='#FFFFFF';T.hsub='rgba(255,255,255,.86)';T.sub='#5E6385';T.grid=rgba('#1B1E3A',.07);T.panel='#FFFFFF';T.track=mix(a,'#FFFFFF',.88);T.chip='rgba(255,255,255,.22)';T.chipInk='#FFFFFF'}
 else{T.bg0=D(mix(a,'#FFFFFF',K.k==='frame'||K.k==='editorial'?0.975:0.93));T.bg1=D(mix(s[1],'#FFFFFF',0.9));T.ink=mix(a,'#141631',0.82);T.sub=mix(a,'#5A5F7E',0.8);T.grid=rgba(T.ink,.08);T.panel='#FFFFFF';T.track=mix(a,'#FFFFFF',.88);T.chip=mix(a,'#FFFFFF',.86);T.chipInk=mix(a,'#141631',.35)}
 if(K.k==='editorial'){T.bg0='#F6F7FB';T.ink='#15172B';T.sub='#585D78'}
 if(K.k==='band'){T.band=D(a);T.band2=D(mix(s[1],a,.35));T.hink='#FFFFFF';T.hsub='rgba(255,255,255,.88)';T.chipB='rgba(255,255,255,.2)'}
 if(K.k==='pop'){T.bg0=D(mix(a,'#FFFFFF',0.88));T.pst=mix(a,'#141631',.55)}
 if(K.k==='magazine'){T.bg0=D(mix(a,'#FFFFFF',0.95));T.panel=D(mix(a,'#FFFFFF',0.9))}
 T.hink=T.hink||T.ink;T.hsub=T.hsub||T.sub;T.vlab=T.dark?'#FFFFFF':T.ink;
 return T}

/* ---------- 배경 ---------- */
function bgSpec(K,T,v,W,H,ov){var b={c:T.bg0},flip=v%2===1;var G=function(c){return HS.desat(c,.8)};var gl=function(x,y,r,c){return [flip?1-x:x,y,r,c]};
 if(K.k==='night'){b.lg={a:160,s:[[0,T.bg1],[1,T.bg0]]};b.gl=[gl(0.08,0.06,0.55,rgba(G(T.s[0]),.42)),gl(0.92,0.94,0.55,rgba(G(T.s[1]),.32))]}
 else if(K.k==='blueprint'){b.lg={a:170,s:[[0,mix(T.bg0,'#3A6BFF',.2)],[1,T.bg0]]};b.gl=[gl(0.1,0.1,0.5,'rgba(120,170,255,.22)'),gl(0.9,0.9,0.5,'rgba(120,170,255,.18)')]}
 else if(K.vivid){b.lg={a:150,s:[[0,G(mix(T.s[0],'#FFFFFF',.06))],[1,G(mix(T.s[1],T.s[0],.25))]]};b.gl=[gl(0.06,0.05,0.5,'rgba(255,255,255,.30)'),gl(0.94,0.95,0.55,rgba(G(T.s[2]),.38))]}
 else if(K.k==='editorial'||K.k==='frame'){b.lg={a:180,s:[[0,'#FFFFFF'],[1,T.bg0]]};b.gl=[gl(0.0,0.0,0.45,rgba(G(T.s[0]),.07)),gl(1,1,0.45,rgba(G(T.s[1]),.07))]}
 else{b.lg={a:165,s:[[0,mix(T.bg0,'#FFFFFF',.55)],[1,T.bg0]]};b.gl=[gl(0.04,0.04,0.5,rgba(G(T.s[1]),.2)),gl(0.96,0.96,0.5,rgba(G(T.s[2]),.18))]}
 var pn=K.pt[v%K.pt.length];if(pn&&!(ov&&ov.noPat)){var dk=T.dark||K.vivid;b.pt={n:pn,c:dk?'#FFFFFF':T.s[0],o:dk?0.06:0.05,s:Math.max(0.8,Math.min(W,H)/1080*1.1)};if(pn==='graphPaper'||pn==='squaresInSquares')b.pt.o=dk?0.07:0.05}
 if(K.grain)b.gr=0.05;return b}

/* ---------- 차트 그리기 (P: 그래프 칸) ---------- */
function txt(sp){var e=HS.text(sp);return e}
function legend(out,items,x,y,w,T,fs,bf,center){/* items: [{n,c}] → 높이 */var sw=fs*0.8,gap=fs*1.3,rowH=fs*1.6,cx=x,cy=y,rows=[[]];var widths=items.map(function(it){return sw+fs*0.45+HS.measure(it.n,fs,bf,500)});
 items.forEach(function(it,i){var need=widths[i];if(cx>x&&cx+need>x+w){rows.push([]);cx=x;cy+=rowH}rows[rows.length-1].push({it:it,x:cx,y:cy,w:need});cx+=need+gap});
 rows.forEach(function(r){var tw=r.reduce(function(a,o){return a+o.w},0)+gap*(r.length-1);var off=center?(w-tw)/2:0;r.forEach(function(o){
  out.push({k:'rect',role:'chart',x:o.x+off,y:o.y+(rowH-sw)/2,w:sw,h:sw,r:sw*0.3,fill:o.it.c});
  out.push(Object.assign(txt({t:o.it.n,x:o.x+off+sw+fs*0.45,y:o.y+(rowH-fs*1.3)/2,w:o.w-sw-fs*0.45+2,size:fs,f:bf,wt:500,c:T.sub,lh:1.3,max:1,nice:false}),{inPlot:true}))})});
 return rows.length*rowH}
function catLabels(out,labels,xs,slot,y,T,fs,bf,maxH){labels.forEach(function(l,i){var e=txt({t:l,x:xs[i]-slot/2+2,y:y,w:slot-4,h:maxH,size:fs,min:Math.max(11,fs*0.7),f:bf,wt:500,c:T.sub,align:'center',lh:1.2,max:2});e.inPlot=true;out.push(e)})}
function smooth(pts){if(pts.length<2)return '';var d='M'+R(pts[0][0])+' '+R(pts[0][1]);for(var i=0;i<pts.length-1;i++){var p0=pts[i-1]||pts[i],p1=pts[i],p2=pts[i+1],p3=pts[i+2]||p2;var t=0.18;
  var c1=[p1[0]+(p2[0]-p0[0])*t,p1[1]+(p2[1]-p0[1])*t],c2=[p2[0]-(p3[0]-p1[0])*t,p2[1]-(p3[1]-p1[1])*t];d+='C'+R(c1[0])+' '+R(c1[1])+' '+R(c2[0])+' '+R(c2[1])+' '+R(p2[0])+' '+R(p2[1])}return d}
function arcD(cx,cy,r0,r1,a0,a1){var lg=(a1-a0)>Math.PI?1:0;function p(r,a){return R(cx+r*Math.cos(a))+' '+R(cy+r*Math.sin(a))}
 if(a1-a0>=Math.PI*2-1e-4){a1=a0+Math.PI*2-1e-3}
 if(r0<=0)return 'M'+R(cx)+' '+R(cy)+'L'+p(r1,a0)+'A'+R(r1)+' '+R(r1)+' 0 '+lg+' 1 '+p(r1,a1)+'Z';
 return 'M'+p(r1,a0)+'A'+R(r1)+' '+R(r1)+' 0 '+lg+' 1 '+p(r1,a1)+'L'+p(r0,a1)+'A'+R(r0)+' '+R(r0)+' 0 '+lg+' 0 '+p(r0,a0)+'Z'}
function personD(cx,top,w){/* 사람 그림(머리+어깨) */var h=w*1.25,r=w*0.24,hy=top+r;var by=top+r*2+w*0.08,bh=h-(by-top);var bw=w*0.86,bx=cx-bw/2,rr=bw*0.42;
 return 'M'+R(cx+r)+' '+R(hy)+'A'+R(r)+' '+R(r)+' 0 1 1 '+R(cx-r)+' '+R(hy)+'A'+R(r)+' '+R(r)+' 0 1 1 '+R(cx+r)+' '+R(hy)+'Z'+
  'M'+R(bx)+' '+R(by+bh)+'V'+R(by+rr)+'A'+R(rr)+' '+R(rr)+' 0 0 1 '+R(bx+rr)+' '+R(by)+'H'+R(bx+bw-rr)+'A'+R(rr)+' '+R(rr)+' 0 0 1 '+R(bx+bw)+' '+R(by+rr)+'V'+R(by+bh)+'Z'}

CM.draw=function(kind,P,doc,T,F,out,ctx){var D=CM.series(doc),L=D.labels,S=D.S,fs=F.fs,bf=F.bf,nf=F.nf;var n=L.length;if(!n||!S.length)return;
 out.push({k:'rect',role:'plot',x:P.x,y:P.y,w:P.w,h:P.h,hide:true,nochk:false});
 var plotBox=out[out.length-1];
 var multi=S.length>1&&['bar','stack','line','area','radar'].indexOf(kind)>=0;
 var top=P.y;if(multi||kind==='stack'){var lh=legend(out,S.map(function(s,i){return {n:s.n,c:T.s[i%T.s.length]}}),P.x,P.y,P.w,T,fs*0.95,bf,false);top+=lh+fs*0.9}
 var ih=P.y+P.h-top;var vals=[];S.forEach(function(s){s.v.forEach(function(v){if(v!=null)vals.push(v)})});
 var hl=ctx.hl;/* 최고값 강조 */
 if(kind==='bar'||kind==='stack'){var tot=L.map(function(_,i){return S.reduce(function(a,s){return a+(s.v[i]||0)},0)});var mx=niceMax(Math.max.apply(null,kind==='stack'?tot:vals.concat([0])));
  var labH=fs*1.25*2+fs*0.5,ax=fs*3.2,vx=P.x+ax,vw=P.w-ax,by=top+fs*1.8,bh=ih-labH-fs*1.8;
  for(var gi=0;gi<=4;gi++){var gy=by+bh-bh*gi/4;out.push({k:'path',role:'chart',d:'M'+R(vx)+' '+R(gy)+'H'+R(vx+vw),st:T.grid,sw:gi?1.5:2,da:gi?[6,8]:null});var tl=txt({t:CM.fmt(mx*gi/4,doc),x:P.x,y:gy-fs*0.62,w:ax-fs*0.5,size:fs*0.78,f:bf,wt:400,c:T.sub,align:'right',lh:1.3,max:1,nice:false});tl.inPlot=true;if(gi>0||true)out.push(tl)}
  var slot=vw/n,ns=kind==='stack'?1:S.length,bw=Math.min(slot*0.62/ns,fs*4.2),xs=[];var imax=vals.indexOf(Math.max.apply(null,vals));var maxI=S[0].v.indexOf(Math.max.apply(null,S[0].v.filter(function(v){return v!=null})));
  L.forEach(function(l,i){var cx=vx+slot*i+slot/2;xs.push(cx);var acc=by+bh;
   S.forEach(function(s,j){var v=s.v[i];if(v==null)return;var h=bh*v/mx;var x0=kind==='stack'?cx-bw/2:cx-bw*ns/2+bw*j+(ns>1?2:0),w0=kind==='stack'?bw:bw-(ns>1?4:0);var y0=kind==='stack'?acc-h:by+bh-h;
    var c=T.s[j%T.s.length];if(ns===1&&hl&&kind==='bar')c=i===maxI?T.s[0]:mix(T.s[0],T.dark?'#2A2F5A':'#FFFFFF',.55);
    var topR=kind==='stack'?(j===S.length-1?Math.min(w0/2,12):0):Math.min(w0/2,14);
    out.push({k:'rect',role:'chart',x:x0,y:y0,w:w0,h:Math.max(h,0.5),r:[topR,topR,0,0],grad:{a:180,s:[[0,c],[1,mix(c,T.dark?'#000000':'#FFFFFF',.18)]]}});
    if(kind==='stack')acc-=h;
    if(kind==='bar'&&(ns===1||ns===2&&slot>fs*5.2)){var vl=txt({t:CM.fmt(v,doc),x:x0+w0/2-slot/ns/2,y:y0-fs*1.55,w:slot/ns,size:ns===1?fs*1.02:fs*0.82,min:fs*0.6,f:nf[0],wt:nf[1],c:(ns===1&&hl&&i===maxI)?T.s[0]:T.vlab,align:'center',lh:1.3,max:1,nice:false});vl.inPlot=true;out.push(vl)}});
   if(kind==='stack'){var tl2=txt({t:CM.fmt(tot[i],doc),x:cx-slot/2,y:acc-fs*1.55,w:slot,size:fs*0.92,min:fs*0.6,f:nf[0],wt:nf[1],c:T.vlab,align:'center',lh:1.3,max:1,nice:false});tl2.inPlot=true;out.push(tl2)}});
  catLabels(out,L,xs,slot,by+bh+fs*0.55,T,fs*0.92,bf,labH-fs*0.5);return}
 if(kind==='hbar'){var s0=S[0],idx=L.map(function(_,i){return i});if(ctx.sort!==false)idx.sort(function(a,b){return (s0.v[b]||0)-(s0.v[a]||0)});var mx2=Math.max.apply(null,s0.v.filter(function(v){return v!=null}).concat([1e-9]));
  var rowH=Math.min(ih/n,fs*3.6),gap=rowH*0.36,bh2=rowH-gap,ytop=top+(ih-rowH*n)/2;var badge=ctx.rank?bh2:0;
  var lw=Math.min(P.w*0.32,Math.max.apply(null,L.map(function(l){return HS.measure(l,fs,bf,500)}))+fs*0.4);var valW=Math.max.apply(null,s0.v.map(function(v){return HS.measure(CM.fmt(v,doc),fs*1.02,nf[0],nf[1])}))+fs*0.8;
  var bx=P.x+badge+(badge?fs*0.7:0)+lw+fs*0.4,bwMax=P.x+P.w-bx-valW;
  idx.forEach(function(i,r){var y=ytop+r*rowH+gap/2,v=s0.v[i]||0,w=Math.max(bh2,bwMax*v/mx2);var c=r===0?T.s[0]:(ctx.hl?mix(T.s[0],T.dark?'#2A2F5A':'#FFFFFF',.45):T.s[r%T.s.length]);
   if(badge){out.push({k:'ell',role:'chart',cx:P.x+bh2/2,cy:y+bh2/2,rx:bh2/2,fill:r<3?T.s[0]:T.track});var bt=txt({t:String(r+1),x:P.x,y:y+(bh2-fs*0.9*1.2)/2,w:bh2,size:fs*0.9,f:nf[0],wt:nf[1],c:r<3?'#FFFFFF':T.sub,align:'center',lh:1.2,max:1,nice:false});bt.inPlot=true;bt.grp='b'+r;out.push(bt)}
   var lt=txt({t:L[i],x:P.x+badge+(badge?fs*0.7:0),y:y+(bh2-fs*1.25)/2,w:lw,size:fs,min:fs*0.65,f:bf,wt:500,c:T.ink,lh:1.25,max:1,nice:false});lt.inPlot=true;out.push(lt);
   out.push({k:'rect',role:'chart',x:bx,y:y,w:bwMax,h:bh2,r:bh2/2,fill:T.track});
   out.push({k:'rect',role:'chart',x:bx,y:y,w:w,h:bh2,r:bh2/2,grad:{a:90,s:[[0,mix(c,T.dark?'#000':'#FFF',.25)],[1,c]]}});
   var vt=txt({t:CM.fmt(s0.v[i],doc),x:bx+w+fs*0.45,y:y+(bh2-fs*1.02*1.25)/2,w:valW,size:fs*1.02,f:nf[0],wt:nf[1],c:r===0?T.s[0]:T.vlab,lh:1.25,max:1,nice:false});vt.inPlot=true;out.push(vt)});return}
 if(kind==='line'||kind==='area'){var mx3=niceMax(Math.max.apply(null,vals.concat([0])));var ax3=fs*3.2,vx3=P.x+ax3,vw3=P.w-ax3-fs*1.2,labH3=fs*1.25*2+fs*0.4,by3=top+fs*1.9,bh3=ih-labH3-fs*1.9;
  for(var gj=0;gj<=4;gj++){var gy3=by3+bh3-bh3*gj/4;out.push({k:'path',role:'chart',d:'M'+R(vx3)+' '+R(gy3)+'H'+R(vx3+vw3),st:T.grid,sw:gj?1.5:2,da:gj?[6,8]:null});var tl3=txt({t:CM.fmt(mx3*gj/4,doc),x:P.x,y:gy3-fs*0.62,w:ax3-fs*0.5,size:fs*0.78,f:bf,wt:400,c:T.sub,align:'right',lh:1.3,max:1,nice:false});tl3.inPlot=true;out.push(tl3)}
  var badges=[];var step=n>1?vw3/(n-1):0,xs3=L.map(function(_,i){return n>1?vx3+step*i:vx3+vw3/2});
  S.forEach(function(s,j){var c=T.s[j%T.s.length];var pts=[];s.v.forEach(function(v,i){if(v!=null)pts.push([xs3[i],by3+bh3-bh3*v/mx3,i])});if(!pts.length)return;
   if(kind==='area'||j===0){var d=smooth(pts)+'L'+R(pts[pts.length-1][0])+' '+R(by3+bh3)+'L'+R(pts[0][0])+' '+R(by3+bh3)+'Z';out.push({k:'path',role:'chart',d:d,grad:{a:180,s:[[0,rgba(c,kind==='area'?.42:.26)],[1,rgba(c,0.02)]]},bx:vx3,by:by3,bw:vw3,bh:bh3})}
   out.push({k:'path',role:'chart',d:smooth(pts),st:c,sw:Math.max(3,fs*0.2)});
   pts.forEach(function(p,k){var last=k===pts.length-1;if(kind==='line'||last)out.push({k:'ell',role:'chart',cx:p[0],cy:p[1],rx:last?fs*0.42:fs*0.28,fill:T.dark?T.bg0:'#FFFFFF',st:c,sw:Math.max(3,fs*0.16)})});
   if(S.length<=2){var lp=pts[pts.length-1];var vt3=CM.fmt(s.v[lp[2]],doc),tw3=HS.measure(vt3,fs*0.95,nf[0],nf[1])+fs*1.1,th3=fs*1.75;badges.push({j:j,c:c,lp:lp,t:vt3,w:tw3,h:th3})}});
  badges.sort(function(a,b){return a.lp[1]-b.lp[1]});badges.forEach(function(B,k){B.y=k===0?B.lp[1]-B.h-fs*0.8:B.lp[1]+fs*0.8;if(B.y<top)B.y=B.lp[1]+fs*0.8});
  for(var bk=1;bk<badges.length;bk++){if(badges[bk].y<badges[bk-1].y+badges[bk-1].h+6)badges[bk].y=badges[bk-1].y+badges[bk-1].h+6}
  for(var bk2=badges.length-1;bk2>=0;bk2--){var lim=bk2===badges.length-1?by3+bh3-badges[bk2].h-6:badges[bk2+1].y-badges[bk2].h-6;if(badges[bk2].y>lim)badges[bk2].y=lim}
  badges.forEach(function(B){var bxx=clamp(B.lp[0]-B.w/2,P.x,P.x+P.w-B.w);out.push({k:'rect',role:'chart',x:bxx,y:B.y,w:B.w,h:B.h,r:B.h/2,fill:B.c});var bt3=txt({t:B.t,x:bxx,y:B.y+(B.h-fs*0.95*1.25)/2,w:B.w,size:fs*0.95,f:nf[0],wt:nf[1],c:HS.onCol(B.c),align:'center',lh:1.25,max:1,nice:false});bt3.inPlot=true;bt3.grp='vb'+B.j;out.push(bt3)});
  /* 가로축 글자: 많으면 건너뛰기 */
  var every=Math.max(1,Math.ceil(n/Math.max(2,Math.floor(vw3/(fs*4.2)))));var slot3=Math.min(step||vw3,vw3/Math.ceil(n/every))*every;
  L.forEach(function(l,i){if(i%every&&i!==n-1)return;if(i===n-1&&i%every&&(n-1)%every<every/2&&n>2)return;var sw3=Math.min(slot3,fs*6);var lx=clamp(xs3[i]-sw3/2,P.x,P.x+P.w-sw3);var e=txt({t:l,x:lx,y:by3+bh3+fs*0.55,w:sw3,h:labH3-fs*0.4,size:fs*0.88,min:fs*0.6,f:bf,wt:500,c:T.sub,align:'center',lh:1.2,max:2});e.inPlot=true;out.push(e)});return}
 if(kind==='pie'||kind==='donut'){var s1=S[0];var items=L.map(function(l,i){return {l:l,v:Math.max(0,s1.v[i]||0),c:T.s[i%T.s.length]}}).filter(function(o){return o.v>0});var sum=items.reduce(function(a,o){return a+o.v},0)||1;
  var side=P.w/ih>1.15;var lgW=side?Math.min(P.w*0.46,fs*14):P.w;var rowH4=fs*2.05;var lgH=items.length*rowH4;
  var ca=side?{x:P.x,y:top,w:P.w-lgW-fs*1.5,h:ih}:{x:P.x,y:top,w:P.w,h:ih-lgH-fs*1.2};var r=Math.min(ca.w,ca.h)/2*0.96;var cx=ca.x+ca.w/2,cy=ca.y+ca.h/2;var r0=kind==='donut'?r*0.6:0;var a=-Math.PI/2;
  out.push({k:'ell',role:'chart',cx:cx,cy:cy+fs*0.3,rx:r,fill:T.dark?'rgba(0,0,0,.18)':rgba(T.s[0],.10)});
  items.forEach(function(o,i){var a1=a+Math.PI*2*o.v/sum;out.push({k:'path',role:'chart',d:arcD(cx,cy,r0,r,a,a1),fill:o.c,st:T.dark?T.bg0:'#FFFFFF',sw:Math.max(2,r*0.02)});
   var mid=(a+a1)/2,frac=o.v/sum;if(frac>=0.07){var rr2=kind==='donut'?(r0+r)/2:r*0.64;var pt=CM.pct(frac);var pfs=clamp(r*(kind==='donut'?0.11:0.13),12,fs*1.25);if(kind==='donut'&&(r-r0)<pfs*2.6)pfs=(r-r0)/2.6;var pw=HS.measure(pt,pfs,nf[0],nf[1]);
    var lab=txt({t:pt,x:cx+rr2*Math.cos(mid)-pw/2-2,y:cy+rr2*Math.sin(mid)-pfs*0.62,w:pw+4,size:pfs,f:nf[0],wt:nf[1],c:HS.onCol(o.c),align:'center',lh:1.25,max:1,nice:false});lab.inPlot=true;out.push(lab)}a=a1});
  if(kind==='donut'){var big0=items.reduce(function(a,o){return o.v>a.v?o:a},items[0]);var ct=ctx.center||(doc.um==='pct'||doc.u==='%'||!doc.u?{v:CM.pct(big0.v/sum),l:big0.l}:{v:CM.fmt(sum,doc),l:'합계'});var cw=r0*1.5;var cv=txt({t:ct.v,x:cx-cw/2,y:cy-r0*0.42,w:cw,h:r0*0.5,size:r0*0.36,min:12,f:nf[0],wt:nf[1],c:T.ink,align:'center',valign:'bottom',lh:1.2,max:1,nice:false});cv.inPlot=true;out.push(cv);
   var cl=txt({t:ct.l,x:cx-cw/2,y:cy+r0*0.14,w:cw,size:clamp(r0*0.16,11,fs),f:bf,wt:500,c:T.sub,align:'center',lh:1.3,max:1,nice:false});cl.inPlot=true;out.push(cl)}
  var lx=side?P.x+P.w-lgW:P.x+(P.w-Math.min(P.w,fs*22))/2,lwid=side?lgW:Math.min(P.w,fs*22),ly=side?top+(ih-lgH)/2:top+ih-lgH;
  items.forEach(function(o,i){var y=ly+i*rowH4;out.push({k:'rect',role:'chart',x:lx,y:y+(rowH4-fs*0.9)/2,w:fs*0.9,h:fs*0.9,r:fs*0.25,fill:o.c});
   var vt4=CM.pct(o.v/sum);var vw4=HS.measure(vt4,fs*1.02,nf[0],nf[1])+4;var a4=txt({t:o.l,x:lx+fs*1.5,y:y+(rowH4-fs*1.25)/2,w:lwid-fs*1.5-vw4-fs*0.6,size:fs,min:fs*0.65,f:bf,wt:500,c:T.ink,lh:1.25,max:1,nice:false});a4.inPlot=true;out.push(a4);
   var b4=txt({t:vt4,x:lx+lwid-vw4,y:y+(rowH4-fs*1.02*1.25)/2,w:vw4,size:fs*1.02,f:nf[0],wt:nf[1],c:T.dark?'#FFFFFF':o.c===T.s[0]?T.s[0]:T.ink,align:'right',lh:1.25,max:1,nice:false});b4.inPlot=true;out.push(b4);
   if(i<items.length-1)out.push({k:'path',role:'chart',d:'M'+R(lx)+' '+R(y+rowH4)+'H'+R(lx+lwid),st:T.grid,sw:1.2})});return}
 if(kind==='radar'){var m5=Math.max(3,n);var mx5=niceMax(Math.max.apply(null,vals.concat([0])));var labPad=fs*1.4*2+fs*0.5;var r5=Math.min(P.w/2-fs*6.2,ih/2-labPad);var cx5=P.x+P.w/2,cy5=top+ih/2;
  function pt5(i,f){var a=-Math.PI/2+Math.PI*2*i/n;return [cx5+r5*f*Math.cos(a),cy5+r5*f*Math.sin(a)]}
  for(var lv=1;lv<=4;lv++){var d5='';for(var i5=0;i5<n;i5++){var p5=pt5(i5,lv/4);d5+=(i5?'L':'M')+R(p5[0])+' '+R(p5[1])}out.push({k:'path',role:'chart',d:d5+'Z',st:T.grid,sw:1.5,fill:lv===4?rgba(T.s[0],T.dark?.05:.035):null})}
  for(var i6=0;i6<n;i6++){var e6=pt5(i6,1);out.push({k:'path',role:'chart',d:'M'+R(cx5)+' '+R(cy5)+'L'+R(e6[0])+' '+R(e6[1]),st:T.grid,sw:1.5})}
  S.forEach(function(s,j){var c=T.s[j%T.s.length];var d='';s.v.forEach(function(v,i){var p=pt5(i,(v||0)/mx5);d+=(i?'L':'M')+R(p[0])+' '+R(p[1])});out.push({k:'path',role:'chart',d:d+'Z',fill:rgba(c,.22),st:c,sw:Math.max(3,fs*0.16)});
   s.v.forEach(function(v,i){var p=pt5(i,(v||0)/mx5);out.push({k:'ell',role:'chart',cx:p[0],cy:p[1],rx:fs*0.26,fill:c})})});
  L.forEach(function(l,i){var a=-Math.PI/2+Math.PI*2*i/n;var p=pt5(i,1);var ca2=Math.cos(a),sa=Math.sin(a);var lw6=fs*6;var lab=l+(S.length===1?' '+CM.fmt(S[0].v[i],doc):'');var lh6=fs*1.25*2;
   var lx6=Math.abs(ca2)<0.25?p[0]-lw6/2:ca2>0?p[0]+fs*0.6:p[0]-fs*0.6-lw6;var ly6=Math.abs(sa)<0.3?p[1]-lh6/2:sa>0?p[1]+fs*0.5:p[1]-fs*0.5-lh6;
   var e=txt({t:lab,x:lx6,y:ly6,w:lw6,h:lh6,size:fs*0.88,min:fs*0.6,f:bf,wt:500,c:T.ink,align:Math.abs(ca2)<0.25?'center':ca2>0?'left':'right',valign:sa<-0.3?'bottom':sa>0.3?'top':'middle',lh:1.25,max:2});e.inPlot=true;out.push(e)});return}
 if(kind==='progress'){var s7=S[0];var mx7=doc.u==='%'||doc.um==='pct'?(doc.um==='pct'?1:100):Math.max.apply(null,s7.v.filter(function(v){return v!=null}).concat([1e-9]));var rowH7=Math.min(ih/n,fs*4.4),bh7=Math.max(fs*0.8,rowH7*0.3),y7=top+(ih-rowH7*n)/2;
  L.forEach(function(l,i){var y=y7+i*rowH7;var v=s7.v[i]||0;var c=T.s[i%T.s.length];var vt=CM.fmt(v,doc);var vw=HS.measure(vt,fs*1.1,nf[0],nf[1])+4;
   var a7=txt({t:l,x:P.x,y:y,w:P.w-vw-fs,size:fs,min:fs*0.65,f:bf,wt:500,c:T.ink,lh:1.3,max:1,nice:false});a7.inPlot=true;out.push(a7);
   var b7=txt({t:vt,x:P.x+P.w-vw,y:y-fs*0.05,w:vw,size:fs*1.1,f:nf[0],wt:nf[1],c:ctx.hl?T.s[0]:c,align:'right',lh:1.2,max:1,nice:false});b7.inPlot=true;out.push(b7);
   var ty=y+fs*1.3+fs*0.5;out.push({k:'rect',role:'chart',x:P.x,y:ty,w:P.w,h:bh7,r:bh7/2,fill:T.track});var fw=Math.max(bh7,P.w*clamp(v/mx7,0,1));out.push({k:'rect',role:'chart',x:P.x,y:ty,w:fw,h:bh7,r:bh7/2,grad:{a:90,s:[[0,mix(ctx.hl?T.s[0]:c,'#FFFFFF',.3)],[1,ctx.hl?T.s[0]:c]]}});
   out.push({k:'ell',role:'chart',cx:P.x+fw-bh7/2,cy:ty+bh7/2,rx:bh7*0.28,fill:'#FFFFFF',op:.9})});return}
 if(kind==='rings'){var s8=S[0],m8=Math.min(n,4);var mx8=doc.u==='%'?100:(doc.um==='pct'?1:Math.max.apply(null,s8.v.slice(0,m8).filter(function(v){return v!=null}).concat([1e-9])));var cols8=m8<=3||P.w/ih>1.6?m8:2,rows8=Math.ceil(m8/cols8);var cw8=P.w/cols8,ch8=ih/rows8;var labH8=fs*1.3*2;
  for(var i8=0;i8<m8;i8++){var cxx=P.x+cw8*(i8%cols8)+cw8/2,cyy0=top+ch8*Math.floor(i8/cols8);var rr8=Math.min(cw8*0.4,(ch8-labH8-fs*1.2)/2);var cyy=cyy0+(ch8-labH8-fs*0.8)/2;var c8=T.s[i8%T.s.length];var v8=s8.v[i8]||0;var th8=Math.max(10,rr8*0.17);
   out.push({k:'path',role:'chart',d:HS.deco.arc(cxx,cyy,rr8,-Math.PI/2,-Math.PI/2+Math.PI*2-0.001),st:T.track,sw:th8});
   var f8=clamp(v8/mx8,0,1);if(f8>0)out.push({k:'path',role:'chart',d:HS.deco.arc(cxx,cyy,rr8,-Math.PI/2,-Math.PI/2+Math.PI*2*Math.min(f8,0.9999)),st:c8,sw:th8});
   var vt8=CM.fmt(v8,doc);var v8e=txt({t:vt8,x:cxx-rr8*0.75,y:cyy-rr8*0.3,w:rr8*1.5,h:rr8*0.6,size:rr8*0.42,min:11,f:nf[0],wt:nf[1],c:T.ink,align:'center',valign:'middle',lh:1.2,max:1,nice:false});v8e.inPlot=true;out.push(v8e);
   var l8=txt({t:L[i8],x:cxx-cw8/2+fs*0.4,y:cyy+rr8+th8/2+fs*0.7,w:cw8-fs*0.8,h:labH8,size:fs*0.95,min:fs*0.6,f:bf,wt:500,c:T.sub,align:'center',lh:1.3,max:2});l8.inPlot=true;out.push(l8)}return}
 if(kind==='kpi'){var s9=S[0],vs=s9.v.filter(function(v){return v!=null});var last=vs[vs.length-1],prev=vs[vs.length-2];var dlt=prev?(last-prev)/Math.abs(prev):null;
  var big=clamp(Math.min(P.w*0.15,ih*0.2),fs*1.6,fs*6);var bigT=CM.fmt(last,doc);var be=txt({t:bigT,x:P.x,y:top,w:P.w*0.72,size:big,min:fs*1.4,f:nf[0],wt:nf[1],c:T.dark?'#FFFFFF':T.s[0],lh:1.15,max:1,nice:false});be.inPlot=true;out.push(be);
  var y9=top+be.size*1.15+fs*0.3;
  if(dlt!=null){var up=dlt>=0;var dt=(up?'▲ ':'▼ ')+Math.abs(dlt*100).toFixed(1)+'%';var dw=HS.measure(dt,fs*0.95,nf[0],nf[1])+fs*1.4,dh=fs*1.8;var dc=up?'#1FA37A':'#E2475B';out.push({k:'rect',role:'chart',x:P.x+P.w-dw,y:top+(be.size*1.15-dh)/2,w:dw,h:dh,r:dh/2,fill:rgba(dc,T.dark?.25:.12)});var de=txt({t:dt,x:P.x+P.w-dw,y:top+(be.size*1.15-dh)/2+(dh-fs*0.95*1.25)/2,w:dw,size:fs*0.95,f:nf[0],wt:nf[1],c:T.dark?mix(dc,'#FFFFFF',.4):dc,align:'center',lh:1.25,max:1,nice:false});de.inPlot=true;out.push(de)}
  var kl=txt({t:(s9.n||'')+' · '+L[L.length-1]+(prev!=null?' (직전 '+CM.fmt(prev,doc)+')':''),x:P.x,y:y9,w:P.w,size:fs*0.95,min:fs*0.65,f:bf,wt:500,c:T.sub,lh:1.3,max:1,nice:false});kl.inPlot=true;out.push(kl);
  var stH=fs*3.6;var spTop=y9+fs*1.3+fs*1.4,spBot=top+ih-stH-fs*1.6-fs*1.3;var mn=Math.min.apply(null,vs),mxx=Math.max.apply(null,vs);var rng=(mxx-mn)||1;var xs9=s9.v.map(function(_,i){return P.x+P.w*(n>1?i/(n-1):0.5)});
  var pts9=[];s9.v.forEach(function(v,i){if(v!=null)pts9.push([xs9[i],spBot-(spBot-spTop)*(0.12+0.88*(v-mn)/rng)])});
  out.push({k:'path',role:'chart',d:smooth(pts9)+'L'+R(pts9[pts9.length-1][0])+' '+R(spBot)+'L'+R(pts9[0][0])+' '+R(spBot)+'Z',grad:{a:180,s:[[0,rgba(T.s[0],.32)],[1,rgba(T.s[0],.02)]]},bx:P.x,by:spTop,bw:P.w,bh:spBot-spTop});
  out.push({k:'path',role:'chart',d:smooth(pts9),st:T.s[0],sw:Math.max(3,fs*0.2)});var lp9=pts9[pts9.length-1];out.push({k:'ell',role:'chart',cx:lp9[0]-fs*0.45,cy:lp9[1],rx:fs*0.42,fill:T.dark?T.bg0:'#FFFFFF',st:T.s[0],sw:Math.max(3,fs*0.18)});
  var ftL=txt({t:L[0],x:P.x,y:spBot+fs*0.4,w:P.w/2,size:fs*0.8,f:bf,wt:400,c:T.sub,lh:1.3,max:1,nice:false});ftL.inPlot=true;out.push(ftL);var ftR=txt({t:L[n-1],x:P.x+P.w/2,y:spBot+fs*0.4,w:P.w/2,size:fs*0.8,f:bf,wt:400,c:T.sub,align:'right',lh:1.3,max:1,nice:false});ftR.inPlot=true;out.push(ftR);
  var avg=vs.reduce(function(a,b){return a+b},0)/vs.length;var stats=[['최고',mxx],['평균',avg],['최저',mn]];var sw9=P.w/3;var sy=top+ih-stH;
  stats.forEach(function(st,i){var x=P.x+sw9*i;out.push({k:'rect',role:'chart',x:x+(i?fs*0.4:0),y:sy,w:sw9-(i===1?fs*0.8:fs*0.4),h:stH,r:fs*0.7,fill:T.dark?'rgba(255,255,255,.06)':mix(T.s[0],'#FFFFFF',.93)});
   var a9=txt({t:st[0],x:x+fs*1.1,y:sy+fs*0.45,w:sw9-fs*2,size:fs*0.78,f:bf,wt:500,c:T.sub,lh:1.3,max:1,nice:false});a9.inPlot=true;a9.grp='st'+i;out.push(a9);
   var b9=txt({t:CM.fmt(st[1],doc),x:x+fs*1.1,y:sy+fs*1.6,w:sw9-fs*2,size:fs*1.08,min:fs*0.6,f:nf[0],wt:nf[1],c:T.ink,lh:1.2,max:1,nice:false});b9.inPlot=true;b9.grp='st'+i;out.push(b9)});return}
 if(kind==='compare'){var A=S[0],B=S[1]||S[0];var ca=T.s[0],cb=T.s[1];var hdH=Math.min(ih*0.3,fs*7.2);var av=Math.min(hdH*0.62,fs*4.6);var cxL=P.x+P.w*0.22,cxR=P.x+P.w*0.78;
  [[A,ca,cxL,ctx.ava&&ctx.ava[0]],[B,cb,cxR,ctx.ava&&ctx.ava[1]]].forEach(function(o,i){if(o[3]){out.push({k:'ell',role:'chart',cx:o[2],cy:top+av/2,rx:av/2,fill:mix(o[1],T.dark?'#000':'#FFF',.75)});var im=HS.img(o[3].k,o[3].id,o[2]-av*0.42,top+av*0.08,av*0.84,av*0.84,{inPlot:true,grp:'ava'+i,clip:o[3].k==='pe'?{t:'circle'}:null});if(o[3].k==='pe'){im.x=o[2]-av/2;im.y=top;im.w=im.h=av;im.clip={t:'circle'}}out.push(im)}
   var nt=txt({grp:'ava'+i,t:o[0].n,x:o[2]-P.w*0.2,y:top+(o[3]?av+fs*0.5:hdH*0.3),w:P.w*0.4,size:fs*1.12,min:fs*0.7,f:F.tf,wt:F.tw,c:o[1],align:'center',lh:1.25,max:1,nice:false});nt.inPlot=true;out.push(nt)});
  var vsR=Math.min(fs*1.6,av*0.4);out.push({k:'ell',role:'chart',cx:P.x+P.w/2,cy:top+av/2,rx:vsR,fill:T.ink});var vst=txt({t:'VS',x:P.x+P.w/2-vsR,y:top+av/2-fs*0.9*0.62,w:vsR*2,size:fs*0.9,f:nf[0],wt:nf[1],c:T.dark?T.bg0:'#FFFFFF',align:'center',lh:1.25,max:1,nice:false});vst.inPlot=true;vst.grp='vs';out.push(vst);
  var rTop=top+(ctx.ava?av+fs*0.5:hdH*0.3)+fs*1.4+fs*1.4,rh=(top+ih-rTop)/n;var bh10=Math.min(rh*0.38,fs*1.5);var mid=P.x+P.w/2,lab=Math.min(P.w*0.26,fs*8),half=P.w/2-lab/2-fs*0.4;var mxc=Math.max.apply(null,A.v.concat(B.v).filter(function(v){return v!=null}).concat([1e-9]));var vwid=fs*4.6;
  L.forEach(function(l,i){var y=rTop+rh*i;var cyr=y+rh/2;var lt=txt({t:l,x:mid-lab/2,y:cyr-fs*0.95*1.25,w:lab,h:fs*0.95*1.25*2,size:fs*0.95,min:fs*0.6,f:bf,wt:600,c:T.ink,align:'center',valign:'middle',lh:1.25,max:2});lt.inPlot=true;out.push(lt);
   var wa=(half-vwid)*(A.v[i]||0)/mxc,wb=(half-vwid)*(B.v[i]||0)/mxc;var aw=A.v[i]>=B.v[i];
   out.push({k:'rect',role:'chart',x:mid-lab/2-fs*0.4-wa,y:cyr-bh10/2,w:Math.max(wa,bh10),h:bh10,r:bh10/2,fill:aw?ca:mix(ca,T.dark?'#2A2F5A':'#FFFFFF',.45)});
   out.push({k:'rect',role:'chart',x:mid+lab/2+fs*0.4,y:cyr-bh10/2,w:Math.max(wb,bh10),h:bh10,r:bh10/2,fill:!aw?cb:mix(cb,T.dark?'#2A2F5A':'#FFFFFF',.45)});
   var va=txt({t:CM.fmt(A.v[i],doc),x:mid-lab/2-fs*0.4-Math.max(wa,bh10)-vwid,y:cyr-fs*0.62,w:vwid-fs*0.4,size:fs,min:fs*0.6,f:nf[0],wt:nf[1],c:T.ink,align:'right',lh:1.25,max:1,nice:false});va.inPlot=true;out.push(va);
   var vb=txt({t:CM.fmt(B.v[i],doc),x:mid+lab/2+fs*0.4+Math.max(wb,bh10)+fs*0.4,y:cyr-fs*0.62,w:vwid-fs*0.4,size:fs,min:fs*0.6,f:nf[0],wt:nf[1],c:T.ink,lh:1.25,max:1,nice:false});vb.inPlot=true;out.push(vb);
   if(i<n-1)out.push({k:'path',role:'chart',d:'M'+R(P.x)+' '+R(y+rh)+'H'+R(P.x+P.w),st:T.grid,sw:1.2,da:[4,6]})});return}
 if(kind==='waffle'){var s11=S[0];var items11=L.slice(0,3).map(function(l,i){return {l:l,v:clamp(+s11.v[i]||0,0,100),c:T.s[i]}});var side11=P.w/ih>1.2;var lgW11=side11?P.w*0.36:P.w;var lgH11=side11?ih:fs*4.4;
  var gw=side11?P.w-lgW11-fs*2:P.w,gh=side11?ih:ih-lgH11-fs*1.2;var cols=10,rows=10;var cell=Math.min(gw/cols,gh/(rows*1.25));var pw=cell*0.78;var gx=P.x+(gw-cell*cols)/2,gy=top+(gh-cell*1.25*rows)/2;
  var acc=[];var cum=0;items11.forEach(function(o){var k=Math.round(o.v);for(var i=0;i<k&&cum<100;i++){acc.push(o.c);cum++}});
  var byC={};for(var q=0;q<100;q++){var c11=acc[q]||(T.dark?'rgba(255,255,255,.14)':mix(T.s[0],'#FFFFFF',.84));var col=q%cols,row=Math.floor(q/cols);byC[c11]=(byC[c11]||'')+personD(gx+cell*col+cell/2,gy+row*cell*1.25+cell*0.06,pw)}
  Object.keys(byC).forEach(function(c){out.push({k:'path',role:'chart',d:byC[c],fill:c})});
  var lx11=side11?P.x+P.w-lgW11:P.x,ly11=side11?top+(ih-items11.length*fs*4.2)/2:top+ih-lgH11;var iw11=side11?lgW11:P.w/items11.length;
  items11.forEach(function(o,i){var x=side11?lx11:lx11+iw11*i,y=side11?ly11+i*fs*4.2:ly11;var nv=txt({t:CM.fmt(o.v,doc),x:x,y:y,w:iw11-fs*0.6,size:fs*1.7,min:fs,f:nf[0],wt:nf[1],c:o.c,lh:1.15,max:1,nice:false});nv.inPlot=true;out.push(nv);
   var nl=txt({t:o.l,x:x,y:y+fs*1.7*1.15+fs*0.15,w:iw11-fs*0.6,size:fs*0.9,min:fs*0.6,f:bf,wt:500,c:T.sub,lh:1.3,max:1,nice:false});nl.inPlot=true;out.push(nl)});return}
};
CM.pct=function(f){var p=f*100;return (p>=10||Number.isInteger(Math.round(p*10)/10)?Math.round(p):p.toFixed(1))+'%'};

/* ---------- 카드 한 장 배치 ---------- */
/* tpl: {k(종류),kit,pal,v,tf?} doc: {e,t,s,src,brand,u,um,dec,cols,rows,art:{k,id}|null,hl,rank} ov: {pal,tf,noPat,noDeco} */
CM.build=function(tpl,doc,W,H,ov){ov=ov||{};var K=CM.kit(tpl.kit),P=CM.pal(ov.pal||tpl.pal),v=tpl.v||0;var T=theme(K,P,ov);
 var tfo=ov.tf?[ov.tf,K.tf.find(function(x){return x[0]===ov.tf})?K.tf.find(function(x){return x[0]===ov.tf})[1]:(HS.fontInfo(ov.tf)&&HS.fontInfo(ov.tf).w.indexOf(700)>=0?700:400)]:K.tf[(tpl.tfi!=null?tpl.tfi:v)%K.tf.length];
 var tf=tfo[0],tw=tfo[1],bf=ov.bf||K.bf,nf=K.nf;if(K.nf[0]===K.tf[0][0]&&tfo[0]!==K.tf[0][0]&&HS.fontInfo(tfo[0])&&HS.fontInfo(tfo[0]).g==='제목')nf=tfo;
 var mn=Math.min(W,H),land=W/H>1.3;var m=Math.round(Math.max(56,mn*0.07));var els=[],bg=bgSpec(K,T,v,W,H,ov);
 var base=mn/1080;var fs=clamp(Math.round(mn*(land?0.027:0.0235)),15,36);var F={fs:fs,bf:bf,nf:nf,tf:tf,tw:tw};
 var art=doc.art===undefined?null:doc.art;var hasArt=!!art&&K.art!=='none';
 var isDarkHead=T.dark||K.vivid||K.k==='band';var hink=T.hink,hsub=T.hsub;
 /* 바닥 줄: 출처 + 이름 */
 var srcFs=clamp(Math.round(mn*0.019),13,24);var footY=H-m-srcFs*1.35;var brandW=doc.brand?Math.min(W*0.35,HS.measure(doc.brand,srcFs,bf,600)+6):0;
 var footC=(T.dark||K.vivid)?(K.vivid?'rgba(255,255,255,.9)':T.sub):T.sub;
 if(doc.src)els.push(HS.text({t:doc.src,x:m,y:footY,w:W-2*m-brandW-(brandW?24:0),size:srcFs,min:11,f:bf,wt:400,c:footC,lh:1.35,max:1,nice:false,role:'src'}));
 if(doc.brand)els.push(HS.text({t:doc.brand,x:W-m-brandW,y:footY,w:brandW,size:srcFs,f:bf,wt:600,c:K.vivid?'#FFFFFF':T.dark?T.ink:T.s[0],align:'right',lh:1.35,max:1,nice:false,role:'brand'}));
 var ruleY=footY-Math.round(18*base);var ruleOn=(K.k==='editorial'||K.k==='frame'||K.k==='band'||K.k==='blueprint'||K.k==='magazine');
 if(ruleOn&&(doc.src||doc.brand))els.push({k:'path',role:'rule',d:'M'+m+' '+ruleY+'H'+(W-m),st:T.dark||K.vivid?'rgba(255,255,255,.28)':rgba(T.ink,.16),sw:1.5});
 var bodyBot=(doc.src||doc.brand)?(ruleOn?ruleY-Math.round(28*base):footY-Math.round(30*base)):H-m;
 /* 머리: 작은 제목(칩) · 제목 · 설명 */
 var eFs=clamp(Math.round(mn*(land?0.026:0.022)),14,30),tFs=Math.round(mn*(land?0.066:0.058)),sFs=clamp(Math.round(mn*(land?0.03:0.026)),15,36);
 if(K.k==='magazine'||K.k==='pop')tFs=Math.round(tFs*1.08);
 var hx=m,hy=m,hw=land?Math.round((W-2*m)*0.36):W-2*m,center=K.hd==='center'&&!land;var artS=0;var gapA=Math.round(40*base)+8;
 if(hasArt){artS=land?0:Math.round(clamp(W*0.2,120,300));if(center)artS=Math.round(clamp(mn*0.16,100,220))}
 var hdrEls=[],y=hy;
 if(K.hd==='band')y=hy+Math.round(6*base);
 if(center&&hasArt){var ax=W/2-artS/2;hdrEls.push({art:1,x:ax,y:y,s:artS});y+=artS+Math.round(28*base)}
 var textW=hw-(hasArt&&!land&&!center?artS+gapA:0);
 if(doc.e){var ew=Math.min(textW,HS.measure(doc.e,eFs,bf,600)+eFs*1.6);var eh=Math.round(eFs*2);var ex=center?W/2-ew/2:hx;
  var chipFill=K.k==='band'?T.chipB:T.chip,chipInk=K.k==='band'?'#FFFFFF':T.chipInk;var chipSt=null;if(K.k==='editorial'||K.k==='frame'){chipFill=null;chipSt=rgba(T.ink,.35)}if(K.k==='blueprint'){chipFill=null;chipSt='rgba(255,255,255,.5)'}
  hdrEls.push({k:'rect',role:'chip',x:ex,y:y,w:ew,h:eh,r:eh/2,fill:chipFill,st:chipSt,sw:1.5});
  hdrEls.push(Object.assign(HS.text({t:doc.e,x:ex+eFs*0.8,y:y+(eh-eFs*1.3)/2,w:ew-eFs*1.6+2,size:eFs,min:11,f:bf,wt:600,c:chipInk,lh:1.3,max:1,nice:false}),{grp:'chip'}));y+=eh+Math.round(22*base)}
 var tSp={t:doc.t||'',x:center?hx:hx,y:y,w:center?hw:textW,size:tFs,min:Math.round(tFs*0.62),f:tf,wt:tw,c:hink,ac:K.mark?hink:(T.dark?mix(T.s[0],'#FFFFFF',.35):K.vivid||K.k==='band'?'#FFFFFF':T.s[0]),hl:K.mark?rgba(T.s[1],.45):(K.vivid||K.k==='band'?'rgba(255,255,255,.22)':null),align:center?'center':'left',lh:1.22,max:land?4:3,ls:-0.01};
 if(!K.mark&&!(K.vivid||K.k==='band'))tSp.hl=null;
 var tE=HS.text(tSp);hdrEls.push(tE);y+=tE.h+Math.round(16*base);
 if(K.k==='editorial'){hdrEls.push({k:'path',role:'line',grp:'ttl',d:'M'+hx+' '+(hy-Math.round(14*base))+'H'+(hx+Math.round(90*base)),st:T.s[0],sw:Math.round(5*base)});}
 if(doc.s){var sE=HS.text({t:doc.s,x:hx,y:y,w:center?hw:textW,size:sFs,min:Math.round(sFs*0.7),f:bf,wt:400,c:hsub,align:center?'center':'left',lh:1.45,max:land?5:3});hdrEls.push(sE);y+=sE.h}
 var hTextBot=y;
 if(hasArt&&!land&&!center){var tTop=hdrEls.find(function(o){return o.k==='text'})?hy:hy;var hh=hTextBot-hy;var ay=hy+Math.max(0,(hh-artS)/2);if(K.hd==='band')ay=hy;hdrEls.push({art:1,x:W-m-artS,y:ay,s:artS});y=Math.max(y,ay+artS)}
 if(hasArt&&land){var room=bodyBot-y-Math.round(40*base);var as=Math.min(hw*0.62,room,Math.round(mn*0.3));if(as>=Math.round(110*base)){hdrEls.push({art:1,x:hx+(center?(hw-as)/2:0),y:y+Math.round(40*base)+(room-as)*0.5,s:as});}}
 var headBot=y;
 /* 밴드 */
 if(K.hd==='band'){var bandH=land?H:headBot+Math.round(48*base);var bandW=land?m+hw+Math.round(40*base):W;els.push({k:'rect',role:'panel',x:0,y:0,w:bandW,h:bandH,grad:{a:135,s:[[0,T.band],[1,T.band2]]}});
  els.push({k:'ell',role:'shape',cx:bandW*0.92,cy:-bandH*0.1,rx:bandH*0.5,fill:'rgba(255,255,255,.07)'});els.push({k:'ell',role:'shape',cx:bandW*0.08,cy:bandH*1.05,rx:bandH*0.35,fill:'rgba(255,255,255,.06)'});}
 /* 그래프 칸 */
 var pnX,pnY,pnW,pnH;if(land){pnX=m+hw+Math.round(56*base);pnY=m;pnW=W-m-pnX;pnH=bodyBot-m}else{pnX=m;pnY=headBot+Math.round((K.hd==='band'?48+40:44)*base);pnW=W-2*m;pnH=bodyBot-pnY}
 if(K.hd==='band'&&land){pnX=m+hw+Math.round(80*base);pnW=W-m-pnX}
 /* 내용이 적은 그래프는 칸을 내용에 맞게 줄이고 가운데로 */
 (function(){var D0=CM.series(doc),n0=D0.labels.length;var pad0=K.pn==='none'?0:(K.pn==='outline'||K.pn==='soft')?Math.round(clamp(mn*0.04,24,52)):Math.round(clamp(mn*0.045,26,60));var iw=pnW-2*pad0,need=null;
  if(tpl.k==='progress')need=n0*Math.min(fs*4.4,9999);else if(tpl.k==='hbar')need=n0*fs*3.6;
  else if(tpl.k==='rings'){var m8=Math.min(n0,4),c8=m8<=3||iw/(pnH-2*pad0)>1.6?m8:2,r8=Math.ceil(m8/c8);var rr=Math.min(iw/c8*0.4,170*base+fs*2);need=r8*(2*rr+fs*1.3*2+fs*2.2)}
  if(need==null)return;if(K.callout)need+=fs*5.2+fs*1.4;var nh=Math.round(need+2*pad0+fs);if(nh<pnH*0.86){pnY+=Math.round((pnH-nh)/2);pnH=nh}})();
 var pad=0;var pn=K.pn;
 if(pn==='card'){pad=Math.round(clamp(mn*0.045,26,60));els.push({k:'rect',role:'panel',x:pnX,y:pnY,w:pnW,h:pnH,r:Math.round(28*base),fill:'#FFFFFF',sh:[Math.round(40*base),Math.round(14*base),T.dark?'rgba(0,0,0,.35)':rgba(mix(T.s[0],'#1B1E3A',.5),.14)]});if(K.vivid){els[els.length-1].fill='rgba(255,255,255,.95)'}}
 else if(pn==='glass'){pad=Math.round(clamp(mn*0.045,26,60));els.push({k:'rect',role:'panel',x:pnX,y:pnY,w:pnW,h:pnH,r:Math.round(28*base),grad:{a:160,s:[[0,'rgba(255,255,255,.10)'],[1,'rgba(255,255,255,.04)']]},st:'rgba(255,255,255,.16)',sw:1.5});
  els.push({k:'path',role:'shape',d:'M'+(pnX+Math.round(28*base))+' '+(pnY+0.75)+'H'+(pnX+pnW*0.55),st:'rgba(255,255,255,.35)',sw:1.5})}
 else if(pn==='outline'){pad=Math.round(clamp(mn*0.04,24,52));els.push({k:'rect',role:'panel',x:pnX,y:pnY,w:pnW,h:pnH,r:Math.round(10*base),fill:'rgba(255,255,255,.04)',st:T.pst,sw:1.5,da:[10,8]})}
 else if(pn==='soft'){pad=Math.round(clamp(mn*0.04,24,52));els.push({k:'rect',role:'panel',x:pnX,y:pnY,w:pnW,h:pnH,r:Math.round(32*base),fill:T.panel})}
 else if(pn==='pop'){pad=Math.round(clamp(mn*0.045,26,60));var off=Math.round(10*base);els.push({k:'rect',role:'panel',x:pnX+off,y:pnY+off,w:pnW-off,h:pnH-off,r:Math.round(34*base),fill:T.pst});els.push({k:'rect',role:'panel',x:pnX,y:pnY,w:pnW-off,h:pnH-off,r:Math.round(34*base),fill:'#FFFFFF',st:T.pst,sw:Math.max(2,Math.round(3*base))});pnW-=off;pnH-=off}
 var PT={x:pnX+pad,y:pnY+pad,w:pnW-2*pad,h:pnH-2*pad};
 var Tc=Object.assign({},T);if(pn==='card'||pn==='pop'){if(T.dark){Tc.dark=false;Tc.ink='#1B1E3A';Tc.sub='#5E6385';Tc.grid=rgba('#1B1E3A',.08);Tc.track=mix(T.s[0],'#FFFFFF',.88);Tc.vlab='#1B1E3A'}}
 if(K.vivid){Tc.ink='#1B1E3A';Tc.sub='#5E6385';Tc.vlab='#1B1E3A'}
 /* 핵심 숫자 */
 if(K.callout&&['kpi','compare','waffle'].indexOf(tpl.k)<0&&!(g.CA&&CA.isA(tpl.k))){var D=CM.series(doc);var s0=D.S[0];if(s0){var vv=s0.v.filter(function(x){return x!=null});var mx=Math.max.apply(null,vv);var mi=s0.v.indexOf(mx);var sum=vv.reduce(function(a,b){return a+b},0);
   var isShare=tpl.k==='pie'||tpl.k==='donut';var bigT=isShare?CM.pct(mx/(sum||1)):CM.fmt(mx,doc);var labT=(isShare?'가장 큰 비중':'가장 높은 값')+' · '+D.labels[mi];
   var cH=Math.round(clamp(PT.h*0.2,fs*3.8,fs*5.2));var cfill=T.dark?'rgba(255,255,255,.08)':mix(T.s[0],'#FFFFFF',.9);els.push({k:'rect',role:'panel',x:PT.x,y:PT.y,w:PT.w,h:cH,r:Math.round(20*base),fill:cfill});
   var bFs=Math.round(cH*0.5);var bw=Math.min(PT.w*0.5,HS.measure(bigT,bFs,nf[0],nf[1])+8);var be=HS.text({t:bigT,x:PT.x+fs*1.2,y:PT.y+(cH-bFs*1.15)/2,w:bw,size:bFs,min:fs,f:nf[0],wt:nf[1],c:T.dark&&!(pn==='card')?'#FFFFFF':T.s[0],lh:1.15,max:1,nice:false});be.inPlot=false;els.push(be);
   els.push(HS.text({t:labT,x:PT.x+fs*1.2+be.tw+fs*1.2,y:PT.y+(cH-fs*1.3*2)/2,w:PT.w-(fs*2.4+be.tw+fs*1.2),h:fs*1.3*2,size:fs,min:fs*0.65,f:bf,wt:500,c:Tc.sub,valign:'middle',lh:1.3,max:2}));
   PT={x:PT.x,y:PT.y+cH+Math.round(fs*1.4),w:PT.w,h:PT.h-cH-Math.round(fs*1.4)}}}
 var cels=[];var ava=null;if(tpl.k==='compare'){ava=doc.ava||null}
 if(g.CA&&CA.isA(tpl.k)){cels.push({k:'rect',role:'plot',x:PT.x,y:PT.y,w:PT.w,h:PT.h,hide:true});cels.push(CA.ext(tpl.k,doc,Tc,F,PT))}else CM.draw(tpl.k,PT,doc,Tc,F,cels,{hl:doc.hl!==false&&(tpl.v%3!==2||tpl.k==='hbar'),rank:doc.rank!==false,ava:ava,center:null,sort:doc.sort});
 els=els.concat(cels);
 /* 그림 */
 hdrEls.forEach(function(o){if(!o.art){els.push(o);return}
  var s=o.s,x=o.x,yy=o.y;
  if(K.archArt){els.push({k:'rect',role:'shape',x:x-s*0.06,y:yy-s*0.02,w:s*1.12,h:s*1.04,r:[s*0.56,s*0.56,s*0.14,s*0.14],fill:mix(T.s[0],'#FFFFFF',.8)})}
  else if(art.k==='e'&&!T.dark&&!K.vivid&&K.k!=='band'){els.push({k:'ell',role:'shape',cx:x+s/2,cy:yy+s/2,rx:s*0.46,fill:mix(T.s[0],'#FFFFFF',.84)})}
  else if(art.k==='e'&&(T.dark||K.vivid)){els.push({k:'ell',role:'shape',cx:x+s/2,cy:yy+s/2,rx:s*0.5,grad:{r:1,cx:.5,cy:.5,s:[[0,'rgba(255,255,255,.22)'],[1,'rgba(255,255,255,0)']]}})}
  if(art.k==='e')els.push(HS.img('e',art.id,x+s*0.08,yy+s*0.08,s*0.84,s*0.84,{sh:[Math.round(s*0.1),Math.round(s*0.06),T.dark?'rgba(0,0,0,.45)':'rgba(40,30,90,.22)']}));
  else if(art.k==='pe'){var a2=art.id2;els.push({k:'ell',role:'shape',cx:x+s*(a2?0.36:0.5),cy:yy+s/2,rx:s*(a2?0.34:0.48),fill:mix(T.s[1],'#FFFFFF',.7)});els.push(HS.img('pe',art.id,x+s*(a2?0.02:0.02),yy+s*(a2?0.16:0.02),s*(a2?0.68:0.96),s*(a2?0.68:0.96),{clip:{t:'circle'},ovOk:1}));
   if(a2){els.push({k:'ell',role:'shape',cx:x+s*0.68,cy:yy+s*0.58,rx:s*0.3,fill:mix(T.s[2],'#FFFFFF',.6),st:'#FFFFFF',sw:Math.round(6*base)});els.push(HS.img('pe',a2,x+s*0.38,yy+s*0.28,s*0.6,s*0.6,{clip:{t:'circle'},ovOk:1}))}}
  else if(art.k==='i'){var ic=K.k==='blueprint'?'#FFFFFF':T.s[0];els.push({k:'rect',role:'shape',x:x+s*0.18,y:yy+s*0.18,w:s*0.64,h:s*0.64,r:s*0.18,fill:K.k==='blueprint'?'rgba(255,255,255,.1)':mix(T.s[0],'#FFFFFF',.88),st:K.k==='blueprint'?'rgba(255,255,255,.4)':null,sw:1.5});els.push(HS.img('i',art.id,x+s*0.3,yy+s*0.3,s*0.4,s*0.4,{c:ic,sw:1.6}))}});
 /* 장식 (쌍으로, 점대칭) */
 if(!ov.noDeco){var deco=[];var pr=0;function pair(a,b){a.pair=b.pair=++pr;deco.push(a,b)}
  var dc=T.dark||K.vivid?'rgba(255,255,255,.55)':mix(T.s[0],'#FFFFFF',.25);var dc2=T.dark||K.vivid?'rgba(255,255,255,.35)':mix(T.s[1],'#FFFFFF',.2);
  K.deco.forEach(function(d,di){var sgn=(v+di)%2?1:-1;
   if(d==='sparkle'){var r1=Math.round(22*base),r2=Math.round(14*base);var p1=[W-m*0.55,m*1.9],p2=[m*0.55,H-m*1.9];if(sgn<0){p1=[W-m*0.55,H*0.5-m];p2=[m*0.55,H*0.5+m]}
    pair({k:'path',role:'line',d:HS.deco.sparkle(p1[0],p1[1],r1),fill:dc,box:{x:p1[0]-r1,y:p1[1]-r1,w:2*r1,h:2*r1}},{k:'path',role:'line',d:HS.deco.sparkle(p2[0],p2[1],r1),fill:dc2,box:{x:p2[0]-r1,y:p2[1]-r1,w:2*r1,h:2*r1}});
    var q1=[W-m*0.5,m*0.5+r2],q2=[m*0.5,H-m*0.5-r2];pair({k:'path',role:'line',d:HS.deco.sparkle(q1[0],q1[1],r2*0.7),fill:dc2,box:{x:q1[0]-r2,y:q1[1]-r2,w:2*r2,h:2*r2}},{k:'path',role:'line',d:HS.deco.sparkle(q2[0],q2[1],r2*0.7),fill:dc,box:{x:q2[0]-r2,y:q2[1]-r2,w:2*r2,h:2*r2}})}
   else if(d==='ring'){var rr=Math.round(m*1.1);pair({k:'ell',role:'line',cx:W+rr*0.1,cy:-rr*0.1,rx:rr,st:dc2,sw:2,da:[6,9],box:{x:W-rr*1.1,y:-rr*1.1,w:rr*2,h:rr*2}},{k:'ell',role:'line',cx:-rr*0.1,cy:H+rr*0.1,rx:rr,st:dc2,sw:2,da:[6,9],box:{x:-rr*1.1,y:H-rr*0.9,w:rr*2,h:rr*2}})}
   else if(d==='dots'){var sp=Math.round(18*base),rd=Math.max(2,Math.round(3*base));function grid(x0,y0){var dd='';for(var i=0;i<4;i++)for(var j=0;j<3;j++){var cx=x0+i*sp,cy=y0+j*sp;dd+='M'+(cx+rd)+' '+cy+'A'+rd+' '+rd+' 0 1 1 '+(cx-rd)+' '+cy+'A'+rd+' '+rd+' 0 1 1 '+(cx+rd)+' '+cy+'Z'}return dd}
    var gx1=W-m*0.4-sp*3,gy1=m*0.32,gx2=m*0.4,gy2=H-m*0.32-sp*2;pair({k:'path',role:'line',d:grid(gx1,gy1),fill:dc2,box:{x:gx1-rd,y:gy1-rd,w:sp*3+2*rd,h:sp*2+2*rd}},{k:'path',role:'line',d:grid(gx2,gy2),fill:dc2,box:{x:gx2-rd,y:gy2-rd,w:sp*3+2*rd,h:sp*2+2*rd}})}
   else if(d==='plus'){var pr2=Math.round(12*base);var a1=[W-m*0.5,H*0.32],a3=[m*0.5,H*0.68];pair({k:'path',role:'line',d:HS.deco.plus(a1[0],a1[1],pr2),st:dc,sw:Math.max(2,Math.round(3*base)),box:{x:a1[0]-pr2,y:a1[1]-pr2,w:2*pr2,h:2*pr2}},{k:'path',role:'line',d:HS.deco.plus(a3[0],a3[1],pr2),st:dc,sw:Math.max(2,Math.round(3*base)),box:{x:a3[0]-pr2,y:a3[1]-pr2,w:2*pr2,h:2*pr2}})}
   else if(d==='bracket'){var bs=Math.round(34*base),o=Math.round(m*0.42);var bc=T.dark?'rgba(255,255,255,.6)':rgba(T.ink,.45);[['tl',o,o],['br',W-o,H-o]].forEach(function(){});
    pair({k:'path',role:'line',d:HS.deco.bracket(o,o,bs,'tl'),st:bc,sw:2,cap:'square',box:{x:o,y:o,w:bs,h:bs}},{k:'path',role:'line',d:HS.deco.bracket(W-o,H-o,bs,'br'),st:bc,sw:2,cap:'square',box:{x:W-o-bs,y:H-o-bs,w:bs,h:bs}});
    pair({k:'path',role:'line',d:HS.deco.bracket(W-o,o,bs,'tr'),st:bc,sw:2,cap:'square',box:{x:W-o-bs,y:o,w:bs,h:bs}},{k:'path',role:'line',d:HS.deco.bracket(o,H-o,bs,'bl'),st:bc,sw:2,cap:'square',box:{x:o,y:H-o-bs,w:bs,h:bs}})}
   else if(d==='blob'){var br=Math.round(mn*0.22);pair({k:'ell',role:'deco',cx:W-br*0.25,cy:br*0.35,rx:br,fill:rgba(T.s[1],.12),box:{x:W-br*1.25,y:-br*0.65,w:br*2,h:br*2}},{k:'ell',role:'deco',cx:br*0.25,cy:H-br*0.35,rx:br,fill:rgba(T.s[2],.12),box:{x:-br*0.75,y:H-br*1.35,w:br*2,h:br*2}})}});
  /* 글자·그림·그래프 칸과 가까운 장식은 쌍으로 빼기 */
  var texts=[],blocks=[];els.forEach(function(e){if(e.k==='text')HS.lineBoxes(e).forEach(function(b){texts.push(b)});else if(e.k==='img'||e.role==='panel'||e.role==='chip'||(e.role==='shape'&&e.k!=='path'))blocks.push(e.k==='ell'?{x:e.cx-e.rx,y:e.cy-(e.ry||e.rx),w:e.rx*2,h:(e.ry||e.rx)*2}:{x:e.x,y:e.y,w:e.w,h:e.h})});
  hdrEls.forEach(function(o){if(o.art)blocks.push({x:o.x,y:o.y,w:o.s,h:o.s})});
  var bad={};deco.forEach(function(d){if(d.role!=='line')return;var b=d.box;if(texts.some(function(t){return HS.gapOf(t,b)<16})||blocks.some(function(k){return HS.inter(k,b,6)}))bad[d.pair]=1});
  /* 뒤쪽에 깔아요(배경 바로 위) */
  var keep=deco.filter(function(d){return !bad[d.pair]});els=keep.filter(function(d){return d.role==='deco'}).concat(els).concat(keep.filter(function(d){return d.role!=='deco'}))}
 /* 매거진: 큰 숫자 워터마크 */
 return {W:W,H:H,bg:bg,els:els,meta:{kit:K.k,kind:tpl.k,pal:P.k,tf:tf}}};

/* 템플릿 목록 → 실제 문서 */
CM.tplDoc=function(T,topics){var tp=topics[T.d];var doc=JSON.parse(JSON.stringify(tp));delete doc.arts;delete doc.icon;delete doc.peeps;var K=CM.kit(T.kit);
 if(K.art==='e')doc.art={k:'e',id:tp.arts[T.v%tp.arts.length]};else if(K.art==='i')doc.art={k:'i',id:tp.icon||'chart-bar'};else if(K.art==='pe'){var ps=tp.peeps||['p01','p05'];doc.art={k:'pe',id:ps[T.v%ps.length],id2:ps[(T.v+1)%ps.length]}}
 if(T.ao||tp.ao)doc.ao=Object.assign({},tp.ao||{},T.ao||{});
 if(T.k==='compare'){var pp=tp.peeps||['p01','p05'];doc.ava=K.art==='pe'||T.v%2?[{k:'pe',id:pp[0]},{k:'pe',id:pp[1]}]:(tp.ava?tp.ava.map(function(id){return {k:'e',id:id}}):null)}
 return doc};

g.CM=CM;
})(window);
