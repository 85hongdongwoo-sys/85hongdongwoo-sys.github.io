/* 홍라이프 개요로 PPT 만들기 v2 — 슬라이드 테마 엔진 (hs-core.js 필요)
   테마 = 디자인 키트 × 색 조합 × 글꼴 조합. 슬라이드 하나를 장면 목록(px, 세로 1080)으로 계산해서
   미리보기·PNG·PDF(캔버스)와 PPTX(배경 그림 + 진짜 글상자·사진)에 똑같이 씁니다. */
(function(g){
'use strict';
var HS=g.HS,OP={};var mix=HS.mix,rgba=HS.rgba;
function clamp(v,a,b){return Math.max(a,Math.min(b,v))}

OP.PALS=[
 {k:'bv',n:'블루바이올렛',s:['#5B5FC7','#9082F0','#57B1E0','#EEA4C4']},{k:'ocean',n:'오션',s:['#2770D0','#44A2E7','#4CC9C0','#F0B26E']},
 {k:'lav',n:'라벤더',s:['#7F63D9','#AA91F4','#ECAACA','#85B3EF']},{k:'mint',n:'민트',s:['#159897','#3BC094','#639DED','#ECB546']},
 {k:'coral',n:'코랄',s:['#E6655F','#F8A175','#EEC151','#58B9A9']},{k:'sunset',n:'선셋',s:['#DB577D','#EE9353','#EDBF4C','#9063D9']},
 {k:'navygold',n:'네이비 골드',s:['#284289','#D19F42','#6685ED','#93A8DC']},{k:'forest',n:'포레스트',s:['#2D7A5A','#52B788','#7DC4D8','#EAA162']},
 {k:'cherry',n:'체리',s:['#CF4C7C','#F1A1C0','#8069F7','#F7B06F']},{k:'monob',n:'모노 블루',s:['#233D85','#4372D8','#84AAF4','#CCDCFA']},
 {k:'monov',n:'모노 바이올렛',s:['#4E3098','#7957D9','#AC98F1','#DED5FA']},{k:'candy',n:'캔디',s:['#EA64A8','#57BAEF','#F6BD56','#9183F8']},
 {k:'city',n:'시티',s:['#174569','#418EC0','#CFA420','#7FB7BE']},{k:'vivid',n:'비비드',s:['#4373EE','#8441E3','#F5478D','#F3B817']},
 {k:'teal',n:'틸 & 코랄',s:['#187784','#35AFB9','#EB8E6D','#EEBF63']},{k:'sky',n:'하늘',s:['#3981E3','#5EC8EA','#9F8FF0','#6FCF97']},
 {k:'plum',n:'플럼',s:['#7A3E9D','#C06BC4','#EEA2A2','#F0C97A']},{k:'neon',n:'네온',s:['#8389F8','#35CCB9','#EE78B6','#F0BA2F']},
 {k:'slate',n:'슬레이트',s:['#3D5A80','#6C8EBF','#E67155','#81B29A']},{k:'berry',n:'베리',s:['#6046CA','#D84D7D','#EBA32E','#33AAA0']}];
/* 글꼴 조합: h=제목, b=본문, hw=제목 굵기 */
OP.FPS=[
 {k:'pre',n:'프리텐다드',h:'Pretendard Variable',hw:700,b:'Pretendard Variable'},
 {k:'noto',n:'본고딕',h:'Noto Sans KR',hw:700,b:'Noto Sans KR'},
 {k:'gothic',n:'고딕 A1 + 프리텐다드',h:'Gothic A1',hw:700,b:'Pretendard Variable'},
 {k:'plex',n:'IBM 플렉스 산스',h:'IBM Plex Sans KR',hw:600,b:'IBM Plex Sans KR'},
 {k:'nanum',n:'나눔고딕',h:'Nanum Gothic',hw:800,b:'Nanum Gothic'},
 {k:'myeong',n:'나눔명조 + 나눔고딕',h:'Nanum Myeongjo',hw:800,b:'Nanum Gothic'},
 {k:'hahm',n:'함렛 + 프리텐다드',h:'Hahmlet',hw:600,b:'Pretendard Variable'},
 {k:'batang',n:'고운바탕 + 고운돋움',h:'Gowun Batang',hw:700,b:'Gowun Dodum'},
 {k:'dodum',n:'고운돋움',h:'Gowun Dodum',hw:400,b:'Gowun Dodum'},
 {k:'jua',n:'주아 + 고운돋움',h:'Jua',hw:400,b:'Gowun Dodum'},
 {k:'dohyeon',n:'도현 + 프리텐다드',h:'Do Hyeon',hw:400,b:'Pretendard Variable'},
 {k:'bhs',n:'검은고딕 + 프리텐다드',h:'Black Han Sans',hw:400,b:'Pretendard Variable'},
 {k:'sun',n:'해바라기 + 본고딕',h:'Sunflower',hw:700,b:'Noto Sans KR'},
 {k:'serif',n:'본명조 + 본고딕',h:'Noto Serif KR',hw:700,b:'Noto Sans KR'}];
/* 디자인 키트 */
OP.KITS=[
 {k:'modern',n:'모던 블루',cover:'left',tt:'bar',pn:'card',art:1,pt:['plus','fourPointStars'],deco:['sparkle','ring'],fp:['pre','gothic'],pals:['bv','ocean','sky','teal','mint','berry','lav','coral','slate','city','navygold','monob','monov','vivid','plum','forest','sunset','cherry','candy','neon']},
 {k:'night',n:'다크 네온',dark:1,cover:'left',tt:'chip',pn:'glass',art:1,pt:['topography','circuitBoard'],deco:['sparkle','dots'],fp:['pre','plex'],pals:['neon','bv','vivid','lav','sky','candy','berry','ocean','mint','sunset','cherry','teal','coral','plum','monov','monob','forest','city','navygold','slate']},
 {k:'editorial',n:'에디토리얼',cover:'arch',tt:'rule',pn:'line',art:0,pt:[null],deco:[],grain:1,fp:['hahm','myeong','serif'],pals:['city','navygold','slate','monob','forest','plum','bv','teal','ocean','berry','monov','sunset','coral','cherry','lav','sky','mint','vivid','candy','neon']},
 {k:'gradient',n:'그라데이션',vivid:1,cover:'center',tt:'strip',pn:'card',art:1,pt:['bubbles','wiggle'],deco:['sparkle','ring'],fp:['pre','sun'],pals:['bv','lav','ocean','sunset','berry','vivid','sky','plum','candy','cherry','teal','mint','coral','neon','monov','monob','navygold','city','forest','slate']},
 {k:'band',n:'밴드 리포트',cover:'block',tt:'band',pn:'soft',art:1,pt:['diagonalLines','tinyCheckers'],deco:['dots'],fp:['noto','plex','nanum'],pals:['ocean','bv','teal','city','forest','plum','navygold','monob','slate','berry','mint','sky','lav','coral','sunset','cherry','vivid','monov','candy','neon']},
 {k:'pastel',n:'파스텔 교실',cover:'center',tt:'pill',pn:'pop',art:1,pt:['polkaDots','happyIntersection'],deco:['sparkle','plus'],fp:['jua','dodum','dohyeon'],pals:['candy','coral','lav','mint','sky','cherry','bv','teal','sunset','berry','plum','ocean','vivid','neon','forest','monov','monob','navygold','city','slate']},
 {k:'frame',n:'미니멀 프레임',cover:'left',tt:'under',pn:'line',art:0,icon:1,pt:[null],deco:['bracket'],fp:['pre','plex','gothic'],pals:['monob','monov','bv','slate','city','teal','ocean','forest','navygold','plum','berry','lav','sky','mint','coral','sunset','cherry','vivid','candy','neon']},
 {k:'people',n:'피플',cover:'people',tt:'bar',pn:'card',art:1,peep:1,pt:['endlessClouds','polkaDots'],deco:['sparkle','dots'],fp:['pre','dodum','sun'],pals:['lav','sky','coral','mint','bv','cherry','teal','ocean','candy','sunset','berry','plum','vivid','forest','neon','monov','monob','navygold','city','slate']},
 {k:'magazine',n:'매거진',cover:'left',tt:'mark',pn:'soft',art:1,pt:['tinyCheckers','diagonalLines'],deco:['plus','ring'],fp:['bhs','dohyeon'],pals:['sunset','coral','berry','vivid','bv','cherry','candy','plum','ocean','lav','teal','mint','sky','neon','monov','monob','navygold','city','forest','slate']},
 {k:'blueprint',n:'블루프린트',dark:1,bp:1,cover:'left',tt:'chip',pn:'outline',art:0,icon:1,pt:['graphPaper','squaresInSquares'],deco:['bracket','plus'],fp:['plex','pre'],pals:['monob','ocean','bv','sky','city','teal','navygold','slate','monov','lav','berry','forest','plum','mint','vivid','coral','sunset','cherry','candy','neon']},
 {k:'arch',n:'소프트 아치',cover:'arch',tt:'under',pn:'card',art:1,pt:['endlessClouds','wiggle'],deco:['blob','sparkle'],fp:['batang','hahm','pre'],pals:['lav','cherry','mint','sky','plum','bv','coral','teal','sunset','berry','ocean','candy','forest','monov','monob','navygold','city','slate','vivid','neon']},
 {k:'photo',n:'포토 스플릿',cover:'split',tt:'bar',pn:'card',art:1,photoBias:1,pt:['plus','graphPaper'],deco:['ring','sparkle'],fp:['pre','noto','serif'],pals:['ocean','bv','teal','forest','city','slate','sky','lav','berry','plum','coral','sunset','mint','navygold','monob','monov','vivid','cherry','candy','neon']}];
OP.kit=function(k){return OP.KITS.find(function(x){return x.k===k})||OP.KITS[0]};
OP.pal=function(k){return OP.PALS.find(function(x){return x.k===k})||OP.PALS[0]};
OP.fp=function(k){return OP.FPS.find(function(x){return x.k===k})||OP.FPS[0]};
/* 테마 목록: 키트 12 × 색 20 × 글꼴 2 = 480 */
OP.THEMES=[];OP.KITS.forEach(function(K){K.pals.forEach(function(p,i){for(var f=0;f<2;f++){OP.THEMES.push({id:K.k+'-'+p+'-'+(f+1),kit:K.k,pal:p,fp:K.fp[(i+f)%K.fp.length],v:(i+f)%2})}})});
OP.theme=function(id){return OP.THEMES.find(function(t){return t.id===id})||OP.THEMES[0]};
OP.themeName=function(t){return OP.kit(t.kit).n+' · '+OP.pal(t.pal).n+' · '+OP.fp(t.fp).n};

/* 낱말 → 3D 그림·아이콘 */
var EMO=[[/창업|사업|스타트업|런칭|출시/,'1f680'],[/도서관|책|독서|읽/,'1f4da'],[/광합성|식물|잎|나무|숲|환경|친환경/,'1f331'],[/빛|태양|햇빛|에너지/,'2600-fe0f'],[/물|바다|강/,'1f4a7'],[/과학|실험|연구/,'1f52d'],
 [/돈|예산|매출|수익|비용|가격|원\b|투자|자금/,'1f4b0'],[/성장|증가|상승|성과|실적|지표/,'1f4c8'],[/일정|계획|로드맵|스케줄|날짜|분기/,'1f4c5'],[/목표|전략|방향|핵심/,'1f3af'],
 [/아이디어|방안|해법|해결|개선|제안/,'1f4a1'],[/문제|불편|위험|주의|이슈/,'26a0-fe0f'],[/고객|사람|주민|직원|팀|모임|회원/,'1f64b'],[/학교|수업|학생|교육|공부|강의|학습/,'1f3eb'],
 [/요리|반찬|음식|식단|밥|급식|맛/,'1f373'],[/시장|쇼핑|판매|구매|매장|가게/,'1f6d2'],[/데이터|숫자|현황|통계|분석|조사|설문/,'1f4ca'],
 [/여행|해외|항공|관광/,'2708-fe0f'],[/건강|운동|체력|다이어트/,'1f4aa'],[/병원|의료|치료/,'1fa7a'],[/집|주거|부동산|이사/,'1f3e0'],[/반려|강아지|개\b|고양이/,'1f436'],
 [/컴퓨터|IT|앱|디지털|AI|인공지능|개발/,'1f4bb'],[/휴대폰|모바일|스마트폰/,'1f4f1'],[/안전|보안|보호/,'1f6e1-fe0f'],[/시간|속도|빠르/,'23f0'],[/소통|대화|의견|질문|피드백/,'1f4ac'],
 [/홍보|마케팅|광고|알림/,'1f4e2'],[/축하|행사|이벤트|축제/,'1f389'],[/감사|마무리|끝/,'2728'],[/우승|1위|최고|수상/,'1f3c6'],[/약속|협력|협업|파트너/,'1f91d'],[/선물|혜택/,'1f381'],[/배송|택배|물류/,'1f4e6'],[/커피|카페/,'2615']];
var ICO=[[/도서관|책|독서/,'book'],[/광합성|식물|잎|환경/,'leaf'],[/빛|태양|햇빛/,'sun'],[/물\b|물이|물:/,'droplet'],[/산소|공기|이산화/,'wind'],[/돈|예산|매출|수익|비용|가격/,'coins'],[/성장|증가|상승/,'trending-up'],
 [/일정|계획|월|주차|분기/,'calendar'],[/목표|핵심/,'target'],[/아이디어|방안|해법|개선/,'bulb'],[/고객|사람|주민|직원|모임|팀/,'users'],[/학교|수업|학생|교육|공부/,'school'],
 [/요리|반찬|음식|식단|저염/,'tools-kitchen-2'],[/구독|정기|배송/,'truck'],[/소량|포장|상품/,'package'],[/운영|연장|시간|저녁|주말/,'clock'],[/반납|무인|24시간/,'lock'],[/독서 모임|모임/,'users-group'],
 [/데이터|분석|조사/,'chart-bar'],[/안전|보안/,'shield-check'],[/앱|디지털|AI/,'device-laptop'],[/소통|의견/,'message-circle'],[/홍보|마케팅/,'speakerphone']];
OP.emojiFor=function(t,def){t=String(t||'');for(var i=0;i<EMO.length;i++)if(EMO[i][0].test(t))return EMO[i][1];return def||'1f4a1'};
OP.iconFor=function(t,def){t=String(t||'');for(var i=0;i<ICO.length;i++)if(ICO[i][0].test(t))return ICO[i][1];return def||'sparkles'};

/* ---------- 색 ---------- */
function theme(K,P,acc){var s=P.s.slice();if(acc)s[0]=acc;var a=s[0],T={s:s,acc:a,acc2:s[1],dark:!!K.dark};var D=function(c,dl){return HS.desat(c,.8,dl||0)};
 if(K.bp){T.bg=D(mix(a,'#0A1A4A',0.35),.02);T.ink='#F4F7FF';T.text='#DCE4FF';T.sub='#AFC0F0';T.soft='rgba(255,255,255,.07)';T.line='rgba(255,255,255,.35)';T.acc=mix(s[1],'#FFFFFF',.35);T.acc2='#FFD66B';T.onAcc='#0E1A44'}
 else if(K.dark){T.bg=D(mix(a,'#090B1F',0.86),.012);T.bg1=D(mix(a,'#141A3F',0.72),.012);T.ink='#F5F6FF';T.text='#D6D9F2';T.sub='#A3A8CC';T.soft='rgba(255,255,255,.06)';T.line='rgba(255,255,255,.14)';T.acc=HS.lum(a)<0.15?mix(a,'#FFFFFF',.4):a}
 else{T.bg=D(mix(a,'#FFFFFF',K.k==='frame'||K.k==='editorial'?0.975:0.95));T.bg1=D(mix(s[1],'#FFFFFF',0.92));T.ink=mix(a,'#141631',0.84);T.text=mix(a,'#34384F',0.85);T.sub=mix(a,'#6A6F8C',0.8);T.soft=mix(a,'#FFFFFF',0.91);T.line=mix(a,'#FFFFFF',0.75)}
 if(K.k==='editorial'){T.bg='#F6F7FB'}
 if(K.k==='pastel'){T.bg=D(mix(a,'#FFFFFF',0.9));T.pop=mix(a,'#141631',.55)}
 T.bgA=D(T.s[0]);T.bgB=D(T.s[1]);T.bgC=D(T.s[2]||T.s[0]);T.onAcc=T.onAcc||HS.onCol(T.acc);T.onAcc2=HS.onCol(T.acc2);return T}
function bgOf(K,T,role,v,W,H){var flip=v%2===1,b={c:T.bg};function gl(x,y,r,c){return [flip?1-x:x,y,r,c]}
 var strong=(role==='cover'||role==='section'||role==='end');
 if(K.bp){b.lg={a:170,s:[[0,mix(T.bg,'#3A6BFF',.2)],[1,T.bg]]};b.gl=[gl(0.08,0.1,0.45,'rgba(120,170,255,.22)'),gl(0.92,0.9,0.45,'rgba(120,170,255,.16)')]}
 else if(K.dark){b.lg={a:160,s:[[0,T.bg1],[1,T.bg]]};b.gl=[gl(0.06,0.08,0.5,rgba(T.bgA,strong?.45:.3)),gl(0.94,0.92,0.5,rgba(T.bgB,strong?.34:.22))]}
 else if(K.vivid&&strong){b.c=T.bgA;b.lg={a:135,s:[[0,mix(T.bgA,'#FFFFFF',.04)],[1,mix(T.bgB,T.bgA,.2)]]};b.gl=[gl(0.06,0.08,0.45,'rgba(255,255,255,.28)'),gl(0.94,0.92,0.5,rgba(T.bgC,.4))]}
 else if(K.k==='editorial'||K.k==='frame'){b.lg={a:180,s:[[0,'#FFFFFF'],[1,T.bg]]};b.gl=[gl(0,0,0.4,rgba(T.bgA,.06)),gl(1,1,0.4,rgba(T.bgB,.06))]}
 else{b.lg={a:165,s:[[0,mix(T.bg,'#FFFFFF',.6)],[1,T.bg]]};b.gl=[gl(0.04,0.06,0.42,rgba(T.bgB,strong?.24:.16)),gl(0.96,0.94,0.42,rgba(T.bgC,strong?.2:.13))]}
 var pn=K.pt[v%K.pt.length];if(pn){var dk=K.dark||(K.vivid&&strong);b.pt={n:pn,c:dk?'#FFFFFF':T.s[0],o:dk?0.06:0.05,s:1.05};if(pn==='graphPaper'||pn==='squaresInSquares')b.pt.o=dk?0.07:0.045}
 if(K.grain)b.gr=0.05;return b}

/* ---------- 글자 도우미 ---------- */
function X(sp){return HS.text(sp)}
/* 글머리 목록: 모두 같은 크기로 맞춰요. items: [{t,lvl,n,b}] */
function list(items,x,y,w,h,o){var size=o.size,min=o.min||22,res;var pg='L'+(Math.random()*1e6|0);
 for(;;){var els=[],cy=0,num=0;items.forEach(function(it,i){var lv=it.lvl?1:0;var fs=lv?Math.round(size*0.86):size;var ind=Math.round(size*1.15)+lv*Math.round(size*1.1);var gap=i?Math.round(size*(lv?0.35:0.62)):0;cy+=gap;
   var e=X({t:it.t,x:x+ind,y:y+cy,w:w-ind,size:fs,min:fs,f:it.b?o.hf:o.f,wt:it.b?o.hw:o.wt,c:lv?o.sub:o.c,lh:1.38,nice:true});e.pg=pg;e.para={lvl:lv,num:!!it.n,gapPx:gap,ind:ind,x0:x,acc:o.acc};
   if(it.n&&!lv){num++;var nb=X({t:num+'.',x:x+lv*Math.round(size*1.1),y:y+cy,w:ind-6,size:fs,f:o.hf,wt:o.hw,c:o.acc,lh:1.38,nice:false,max:1});nb.pgBul=1;nb.grp=pg+'b'+i;e.grp=pg+'b'+i;els.push(nb)}
   else{var r=lv?fs*0.14:fs*0.17;var by=y+cy+fs*1.38/2;els.push({k:'ell',role:'bullet',pgBul:1,cx:x+lv*Math.round(size*1.1)+r+fs*0.12,cy:by,rx:r,fill:lv?'transparent':o.acc,st:lv?o.acc:null,sw:lv?2:0})}
   els.push(e);cy+=e.h});
  res={els:els,h:cy,size:size};if(cy<=h||size<=min)break;size=Math.max(min,size-2)}
 if(res.h>h)res.els.forEach(function(e){if(e.k==='text')e.over=true});
 res.els.forEach(function(e){if(e.k==='text')e.listSize=res.size});return res}
OP.list=list;

/* ---------- 장식 (점대칭 쌍) ---------- */
function decoPairs(K,T,W,H,m,v,role){var out=[],pr=0;var dk=K.dark||(K.vivid&&(role==='cover'||role==='section'||role==='end'));
 var dc=dk?'rgba(255,255,255,.55)':mix(T.s[0],'#FFFFFF',.25),dc2=dk?'rgba(255,255,255,.35)':mix(T.s[1],'#FFFFFF',.2);function pair(a,b){a.pair=b.pair=++pr;out.push(a,b)}
 K.deco.forEach(function(d,di){
  if(d==='sparkle'){var r1=24,r2=15;var p1=[W-m*0.5,m*1.3],p2=[m*0.5,H-m*1.3];pair({k:'path',role:'line',d:HS.deco.sparkle(p1[0],p1[1],r1),fill:dc,box:{x:p1[0]-r1,y:p1[1]-r1,w:2*r1,h:2*r1}},{k:'path',role:'line',d:HS.deco.sparkle(p2[0],p2[1],r1),fill:dc2,box:{x:p2[0]-r1,y:p2[1]-r1,w:2*r1,h:2*r1}});
   var q1=[W-m*1.3,m*0.45],q2=[m*1.3,H-m*0.45];pair({k:'path',role:'line',d:HS.deco.sparkle(q1[0],q1[1],r2*0.7),fill:dc2,box:{x:q1[0]-r2,y:q1[1]-r2,w:2*r2,h:2*r2}},{k:'path',role:'line',d:HS.deco.sparkle(q2[0],q2[1],r2*0.7),fill:dc,box:{x:q2[0]-r2,y:q2[1]-r2,w:2*r2,h:2*r2}})}
  else if(d==='ring'){var rr=Math.round(m*1.15);pair({k:'ell',role:'line',cx:W+rr*0.15,cy:-rr*0.15,rx:rr,st:dc2,sw:2,da:[6,9],box:{x:W-rr*0.85,y:-rr*1.15,w:rr*2,h:rr*2}},{k:'ell',role:'line',cx:-rr*0.15,cy:H+rr*0.15,rx:rr,st:dc2,sw:2,da:[6,9],box:{x:-rr*1.15,y:H-rr*0.85,w:rr*2,h:rr*2}})}
  else if(d==='dots'){var sp=18,rd=3;function grid(x0,y0){var dd='';for(var i=0;i<4;i++)for(var j=0;j<3;j++){var cx=x0+i*sp,cy=y0+j*sp;dd+='M'+(cx+rd)+' '+cy+'A'+rd+' '+rd+' 0 1 1 '+(cx-rd)+' '+cy+'A'+rd+' '+rd+' 0 1 1 '+(cx+rd)+' '+cy+'Z'}return dd}
   var gx1=W-m*0.4-sp*3,gy1=m*0.3,gx2=m*0.4,gy2=H-m*0.3-sp*2;pair({k:'path',role:'line',d:grid(gx1,gy1),fill:dc2,box:{x:gx1-rd,y:gy1-rd,w:sp*3+2*rd,h:sp*2+2*rd}},{k:'path',role:'line',d:grid(gx2,gy2),fill:dc2,box:{x:gx2-rd,y:gy2-rd,w:sp*3+2*rd,h:sp*2+2*rd}})}
  else if(d==='plus'){var a1=[W-m*0.45,H*0.4],a3=[m*0.45,H*0.6];pair({k:'path',role:'line',d:HS.deco.plus(a1[0],a1[1],12),st:dc,sw:3,box:{x:a1[0]-12,y:a1[1]-12,w:24,h:24}},{k:'path',role:'line',d:HS.deco.plus(a3[0],a3[1],12),st:dc,sw:3,box:{x:a3[0]-12,y:a3[1]-12,w:24,h:24}})}
  else if(d==='bracket'){var bs=34,o=Math.round(m*0.4);var bc=K.dark?'rgba(255,255,255,.6)':rgba(T.ink,.4);
   pair({k:'path',role:'line',d:HS.deco.bracket(o,o,bs,'tl'),st:bc,sw:2,cap:'square',box:{x:o,y:o,w:bs,h:bs}},{k:'path',role:'line',d:HS.deco.bracket(W-o,H-o,bs,'br'),st:bc,sw:2,cap:'square',box:{x:W-o-bs,y:H-o-bs,w:bs,h:bs}});
   pair({k:'path',role:'line',d:HS.deco.bracket(W-o,o,bs,'tr'),st:bc,sw:2,cap:'square',box:{x:W-o-bs,y:o,w:bs,h:bs}},{k:'path',role:'line',d:HS.deco.bracket(o,H-o,bs,'bl'),st:bc,sw:2,cap:'square',box:{x:o,y:H-o-bs,w:bs,h:bs}})}
  else if(d==='blob'){var br=Math.round(H*0.26);pair({k:'ell',role:'deco',cx:W-br*0.3,cy:br*0.3,rx:br,fill:rgba(T.s[1],.12),box:{x:W-br*1.3,y:-br*0.7,w:br*2,h:br*2}},{k:'ell',role:'deco',cx:br*0.3,cy:H-br*0.3,rx:br,fill:rgba(T.s[2]||T.s[0],.12),box:{x:-br*0.7,y:H-br*1.3,w:br*2,h:br*2}})}});
 return out}
function pruneDeco(els,deco){var texts=[],blocks=[];els.forEach(function(e){if(e.k==='text')HS.lineBoxes(e).forEach(function(b){texts.push(b)});else if(e.k==='img'||e.k==='slot'||e.role==='panel'||e.role==='art')blocks.push(e.k==='ell'?{x:e.cx-e.rx,y:e.cy-(e.ry||e.rx),w:e.rx*2,h:(e.ry||e.rx)*2}:{x:e.x,y:e.y,w:e.w,h:e.h})});
 var bad={};deco.forEach(function(d){if(d.role!=='line')return;var b=d.box;if(texts.some(function(t){return HS.gapOf(t,b)<16})||blocks.some(function(k){return HS.inter(k,b,6)}))bad[d.pair]=1});
 var keep=deco.filter(function(d){return !bad[d.pair]});return keep.filter(function(d){return d.role==='deco'}).concat(els).concat(keep.filter(function(d){return d.role!=='deco'}))}

/* ---------- 그림·사진 칸 ---------- */
function emo(id,x,y,s,T,dk,glow){var o=[];if(glow!==false)o.push({k:'ell',role:'art',cx:x+s/2,cy:y+s/2,rx:s*0.5,grad:{r:1,cx:.5,cy:.5,s:dk?[[0,'rgba(255,255,255,.2)'],[1,'rgba(255,255,255,0)']]:[[0,rgba(T.s[0],.16)],[0.7,rgba(T.s[0],.06)],[1,rgba(T.s[0],0)]]}});
 o.push(HS.img('e',id,x+s*0.1,y+s*0.1,s*0.8,s*0.8,{sh:[Math.round(s*0.08),Math.round(s*0.05),dk?'rgba(0,0,0,.4)':'rgba(40,30,90,.2)']}));return o}
function slot(x,y,w,h,clip,T,K,img,label,ox,oy,emoId){if(img)return [Object.assign(HS.img('photo',img,x,y,w,h,{fit:'cover',clip:clip,ox:ox,oy:oy}),{role:'photo',slot:1})];
 var dk=K.dark;var o=[{k:'slot',role:'slot',x:x,y:y,w:w,h:h,clip:clip,fill:dk?'rgba(255,255,255,.06)':mix(T.s[0],'#FFFFFF',.88),grad:dk?null:{a:160,s:[[0,mix(T.s[0],'#FFFFFF',.86)],[1,mix(T.s[1],'#FFFFFF',.8)]]},st:dk?'rgba(255,255,255,.3)':mix(T.s[0],'#FFFFFF',.55),sw:2,da:[10,8],hc:dk?'#C9CEF0':mix(T.s[0],'#3A3F66',.4),label:label||'사진 넣기'}];
 if(emoId){var es=Math.min(w,h)*0.62;o[0].hintBottom=1;var ex=x+(w-es)/2,ey=y+(h-es)/2-Math.min(w,h)*0.04;o.push({k:'ell',role:'art',cx:ex+es/2,cy:ey+es/2,rx:es*0.48,grad:{r:1,cx:.5,cy:.5,s:[[0,'rgba(255,255,255,.75)'],[1,'rgba(255,255,255,0)']]}});o.push(Object.assign(HS.img('e',emoId,ex+es*0.1,ey+es*0.1,es*0.8,es*0.8,{sh:[Math.round(es*0.08),Math.round(es*0.05),'rgba(40,30,90,.2)']}),{inSlot:1}))}
 return o}

/* ---------- 슬라이드 한 장 ----------
 it: {lay, s:{title,body:[{t,lvl,n,b,col}],notes}, secN, src, total, idx}
 cfg: {theme(id), ar:'169'|'43', img(사진 dataURL), num(bool), footer, accent, art(true/false)} */
OP.NUMRE=/^\s*([+\-−]?[\d.,]+\s*[%배명원개건점권천만억조위년월일시분초회곳kKmMgGL㎡%+]*(?:\s*[가-힣]{0,2})?)\s*[|｜]\s*(.+)$/;
OP.build=function(it,cfg){var th=OP.theme(cfg.theme),K=OP.kit(th.kit),P=OP.pal(th.pal),F=OP.fp(cfg.fp||th.fp),v=th.v;var T=theme(K,P,cfg.accent);
 var W=cfg.ar==='43'?1440:1920,H=1080,m=cfg.ar==='43'?84:100,lay=it.lay,s=it.s,els=[],img=cfg.img||null;var role=(lay==='cover'||lay==='end')?(lay==='end'?'end':'cover'):lay==='section'?'section':'content';
 var bg=bgOf(K,T,role,v,W,H);var strong=role!=='content';var dkS=K.dark||(K.vivid&&strong);
 var ink=dkS?(K.dark?T.ink:'#FFFFFF'):T.ink,sub=dkS?(K.dark?T.sub:'rgba(255,255,255,.86)'):T.sub,text=dkS?(K.dark?T.text:'#FFFFFF'):T.text;
 var hf=F.h,hw=F.hw,bf=F.b;var artOn=cfg.art!==false;var title=s.title||'';var gapA=48;
 var acTitle=dkS?(K.dark?mix(T.acc,'#FFFFFF',.3):'#FFFFFF'):T.acc;
 function T1(sp){return X(Object.assign({f:hf,wt:hw,c:ink,lh:1.2,nice:true},sp))}
 function B1(sp){return X(Object.assign({f:bf,wt:400,c:text,lh:1.45,nice:true},sp))}
 var subs=(s.body||[]).filter(function(b){return !b.col}).map(function(b){return b.t});
 /* ===== 표지·마무리 ===== */
 if(lay==='cover'||lay==='end'){var isEnd=lay==='end';var ttl=title||(isEnd?'감사합니다':'');var cv=K.cover;var emoId=isEnd?'2728':OP.emojiFor(ttl+' '+subs.join(' '),'1f4a1');
  if(img&&!isEnd&&(cv==='left'||cv==='center'||cv==='people'||cv==='block')){/* 사진 한 장 배경 */els.push(Object.assign(HS.img('photo',img,0,0,W,H,{fit:'cover',bleed:1}),{role:'photo',slot:1,nochk:1}));els.push({k:'rect',role:'panel',x:0,y:0,w:W,h:H,grad:{a:90,s:[[0,'rgba(10,12,30,.82)'],[0.7,'rgba(10,12,30,.45)'],[1,'rgba(10,12,30,.25)']]}});
   ink='#FFFFFF';sub='rgba(255,255,255,.88)';acTitle=mix(T.s[1],'#FFFFFF',.35);cv='photoBg'}
  var tw0=W-2*m,tx=m,align='left',ty,artBox=null;
  if(cv==='left'||cv==='photoBg'){var as=Math.round(H*0.42);if(artOn&&K.art&&cv!=='photoBg'){artBox={x:W-m-as-20,y:(H-as)/2,s:as};tw0=W-2*m-as-gapA-40}else if(K.icon&&cv!=='photoBg'){artBox={x:W-m-as*0.6,y:(H-as*0.6)/2,s:as*0.6,icon:1};tw0=W-2*m-as*0.6-gapA-20}else tw0=W*0.68}
  else if(cv==='center'||cv==='people'){align='center'}
  else if(cv==='block'){var bw=Math.round(W*0.5);els.push({k:'rect',role:'panel',x:0,y:0,w:bw,h:H,grad:{a:150,s:[[0,T.bgA],[1,mix(T.bgB,T.bgA,.35)]]}});els.push({k:'ell',role:'panel',cx:bw*0.1,cy:H*1.02,rx:H*0.32,fill:'rgba(255,255,255,.07)'});els.push({k:'ell',role:'panel',cx:bw*0.92,cy:-H*0.04,rx:H*0.24,fill:'rgba(255,255,255,.07)'});
   ink='#FFFFFF';sub='rgba(255,255,255,.88)';acTitle=mix(T.s[1],'#FFFFFF',.55);tw0=bw-m-72;var as2=Math.round(H*0.44);if(artOn)artBox={x:bw+(W-bw-as2)/2,y:(H-as2)/2,s:as2}}
  else if(cv==='split'||cv==='arch'){var pw=cv==='split'?Math.round(W*0.44):Math.round(H*0.6),ph=cv==='split'?H:Math.round(H*0.78);var px=cv==='split'?W-pw:W-m-pw,py=cv==='split'?0:(H-ph)/2;
   if(!isEnd){if(cv==='arch')els.push({k:'rect',role:'panel',x:px+22,y:py+22,w:pw,h:ph,r:[pw/2,pw/2,28,28],fill:mix(T.s[1],T.bg,.55)});var sl0=els.length;els=els.concat(slot(px,py,pw,ph,cv==='arch'?{t:'arch',r:28}:null,T,K,img,'표지 사진 넣기',null,null,artOn?emoId:null));if(cv==='split')els[sl0].bleed=1;tw0=px-m-gapA-(cv==='split'?40:30)}
   else{var as3=Math.round(H*0.4);if(artOn)artBox={x:W-m-as3-40,y:(H-as3)/2,s:as3};tw0=W-2*m-as3-gapA-60}}
  var stack=[];var ci0=els.length;if(cv==='center'||cv==='people'){var cs=Math.round(H*0.25);
   if(cv==='people'&&K.peep){var pp=['p01','p05','p09','p12','p13','p03'],pa=pp[v%6],pb=pp[(v+2)%6];var ax=W/2-cs*0.95,ay=m+10;els.push({k:'ell',role:'art',cx:ax+cs*0.5,cy:ay+cs*0.5,rx:cs*0.5,fill:mix(T.s[1],'#FFFFFF',.7)});els.push(HS.img('pe',pa,ax,ay,cs,cs,{clip:{t:'circle'},ovOk:1}));
    els.push({k:'ell',role:'art',cx:ax+cs*1.4,cy:ay+cs*0.5,rx:cs*0.5,fill:mix(T.s[2]||T.s[0],'#FFFFFF',.6),st:dkS?T.bg:'#FFFFFF',sw:8});els.push(HS.img('pe',pb,ax+cs*0.9,ay,cs,cs,{clip:{t:'circle'},ovOk:1}));stack.top=ay+cs+56}
   else if(artOn&&K.art){els=els.concat(emo(emoId,W/2-cs/2,m+6,cs,T,dkS));stack.top=m+6+cs+44}else stack.top=H*0.3}
  if(cv==='center'||cv==='people'){var eby=stack.top;var tE=T1({t:ttl,x:m+60,y:eby,w:W-2*m-120,size:isEnd?96:88,min:52,align:'center',max:3,c:ink});
   if(K.k==='pastel'&&!dkS){/* 흰 판 */}
   els.push(tE);var yy=eby+tE.h+28;subs.slice(0,2).forEach(function(t,i){var e=B1({t:t,x:m+60,y:yy,w:W-2*m-120,size:i?28:34,min:20,align:'center',c:sub,max:2});els.push(e);yy+=e.h+10});
   var top0=Math.min.apply(null,els.slice(ci0).map(function(e){return e.k==='text'||e.k==='img'?e.y:e.k==='ell'?e.cy-(e.ry||e.rx):1e9}));var dyc=Math.round((H-(yy-top0))/2-top0);if(dyc>0)els.slice(ci0).forEach(function(e){if(e.k==='text'){e.y+=dyc;e.ty+=dyc;e.lines.forEach(function(L){L.y+=dyc})}else if(e.k==='ell')e.cy+=dyc;else if(e.y!=null)e.y+=dyc})}
  else{var tB=[],bh=0;var ey=null;
   var tE2=T1({t:ttl,x:tx,y:0,w:tw0,size:isEnd?100:cv==='block'?84:92,min:44,max:5,c:ink});var sE=subs.slice(0,2).map(function(t,i){return B1({t:t,x:tx,y:0,w:tw0,size:i?28:34,min:20,c:sub,max:2})});
   var tot=tE2.h+(sE.length?36:0)+sE.reduce(function(a,e){return a+e.h+12},0)+(K.k==='editorial'||K.k==='magazine'||K.k==='frame'?40:0);var y0=Math.max(m,(H-tot)/2);
   if(K.k==='editorial'||K.k==='frame'){els.push({k:'path',role:'line',grp:'ttl',d:'M'+tx+' '+y0+'H'+(tx+110),st:ink===T.ink?T.acc:'#FFFFFF',sw:6,box:{x:tx,y:y0-3,w:110,h:6}});y0+=40}
   if(K.k==='magazine'){els.push({k:'rect',role:'panel',x:tx,y:y0,w:150,h:14,r:7,fill:T.s[1]});y0+=40}
   function mv(e,dy){e.y+=dy;e.ty+=dy;e.lines.forEach(function(L){L.y+=dy})}
   mv(tE2,y0);els.push(tE2);var yy2=y0+tE2.h+36;sE.forEach(function(e){mv(e,yy2);els.push(e);yy2+=e.h+12})}
  if(artBox){if(artBox.icon){var ic=K.bp?'#FFFFFF':T.s[0];els.push({k:'rect',role:'art',x:artBox.x,y:artBox.y,w:artBox.s,h:artBox.s,r:artBox.s*0.24,fill:K.bp?'rgba(255,255,255,.08)':mix(T.s[0],'#FFFFFF',.9),st:K.bp?'rgba(255,255,255,.4)':null,sw:2});els.push(HS.img('i',OP.iconFor(ttl+' '+subs.join(' '),'presentation'),artBox.x+artBox.s*0.24,artBox.y+artBox.s*0.24,artBox.s*0.52,artBox.s*0.52,{c:ic,sw:1.4}))}
   else els=els.concat(emo(emoId,artBox.x,artBox.y,artBox.s,T,dkS||cv==='block'?false:dkS))}
  if(isEnd&&cfg.footer)els.push(B1({t:cfg.footer,x:m,y:H-m-30,w:W*0.6,size:22,min:16,c:sub,max:1,nice:false}))
  return fin(els)}
 /* ===== 섹션 간지 ===== */
 if(lay==='section'){var nn=String(it.secN||1).padStart(2,'0');var cx2=m,tw2=W-2*m;var as4=Math.round(H*0.36);var withArt=artOn&&K.art&&!img;
  if(img){var pw2=Math.round(W*0.42);els=els.concat(slot(W-pw2,0,pw2,H,null,T,K,img));els[els.length-1].bleed=1;tw2=W-pw2-m-gapA-40}
  else if(withArt){tw2=W-2*m-as4-gapA-60;els=els.concat(emo(OP.emojiFor(title,'1f4a1'),W-m-as4-30,(H-as4)/2,as4,T,dkS))}
  if(K.k==='band'||K.k==='photo'){els.unshift({k:'rect',role:'panel',x:0,y:0,w:Math.round(W*0.012),h:H,fill:T.acc})}
  var nE=T1({t:nn,x:cx2,y:0,w:tw2,size:K.k==='magazine'?220:150,min:90,c:dkS?(K.dark?mix(T.acc,'#FFFFFF',.2):'rgba(255,255,255,.9)'):T.acc,max:1,nice:false,lh:1.0});
  var lbl=B1({t:'PART '+nn,x:cx2,y:0,w:tw2,size:24,min:18,c:sub,max:1,nice:false,ls:0.12,wt:500});
  var sE2=T1({t:title,x:cx2,y:0,w:tw2,size:80,min:48,max:3,c:ink});var tot2=lbl.h+16+nE.h+20+sE2.h;var y1=(H-tot2)/2;
  [lbl,nE,sE2].forEach(function(e,i){var dy=y1;e.y+=dy;e.ty+=dy;e.lines.forEach(function(L){L.y+=dy});els.push(e);y1+=e.h+(i===0?16:20)});
  return fin(els)}
 /* ===== 내용 슬라이드 공통 머리 ===== */
 var tx=m,ty=m-12,tw=W-2*m,bodyTop,bodyBot=H-m-(cfg.num||cfg.footer?36:0);var tt=K.tt;var hasT=!!title&&lay!=='quote';var tcol=ink;
 if(hasT){if(tt==='band'){var bandH=200;els.push({k:'rect',role:'panel',x:0,y:0,w:W,h:bandH,grad:{a:90,s:[[0,T.bgA],[1,mix(T.bgB,T.bgA,.4)]]}});tcol='#FFFFFF';ty=56}
  else if(tt==='strip'){els.push({k:'rect',role:'panel',x:0,y:0,w:W,h:14,grad:{a:90,s:[[0,T.s[0]],[1,T.s[1]]]}})}
  else if(tt==='bar'){els.push({k:'rect',role:'panel',grp:'ttl',x:m,y:ty+14,w:10,h:64,r:5,fill:T.acc});tx=m+34;tw=W-tx-m}
  var tsz=K.k==='magazine'?64:58;var tE3=T1({t:title,x:tx,y:ty,w:tw-(it.idxLabel?0:0),size:tsz,min:36,max:2,c:tcol,ac:tt==='band'?'#FFFFFF':acTitle,hl:tt==='mark'?rgba(T.s[1],.4):null});
  if(tt==='chip'){var ct='0'+((it.idx||0)+1);ct=ct.slice(-2);var cw=70,chh=40;els.push({k:'rect',role:'chip',x:tx,y:ty,w:cw,h:chh,r:20,fill:K.bp?'rgba(255,255,255,.12)':rgba(T.acc,.2),st:K.bp?'rgba(255,255,255,.4)':null,sw:1.5});els.push(X({t:ct,x:tx,y:ty+(chh-22*1.3)/2,w:cw,size:22,f:bf,wt:600,c:K.bp?'#FFFFFF':mix(T.acc,'#FFFFFF',.5),align:'center',lh:1.3,max:1,nice:false,grp:'chip'}));tE3.y+=chh+18;tE3.ty+=chh+18;tE3.lines.forEach(function(L){L.y+=chh+18})}
  if(tt==='pill'){/* 제목 뒤 둥근 판 */var pwd=Math.min(tw,tE3.tw+80);els.push({k:'rect',role:'panel',x:tx-6,y:tE3.y-14,w:pwd,h:tE3.h+28,r:(tE3.h+28)/2>60?36:(tE3.h+28)/2,fill:'#FFFFFF',st:T.pop,sw:3});tE3.x+=34;tE3.lines.forEach(function(L){L.x+=34})}
  els.push(tE3);var tb=tE3.y+tE3.h;
  if(tt==='under'){els.push({k:'path',role:'line',grp:'ttl',d:'M'+tx+' '+(tb+18)+'H'+(tx+90),st:T.acc,sw:5,box:{x:tx,y:tb+15,w:90,h:6}});tb+=24}
  if(tt==='rule'){els.push({k:'path',role:'rule',d:'M'+m+' '+(tb+22)+'H'+(W-m),st:rgba(T.ink,.18),sw:1.5});tb+=22}
  bodyTop=Math.max(tb+(tt==='band'?92:56),tt==='band'?bandH+56:0)}
 else bodyTop=m;
 var bx=m,bw=W-2*m,bh=bodyBot-bodyTop;var body=(s.body||[]);var items=body.filter(function(b){return !b.col});
 var lo={size:38,min:22,f:bf,wt:400,hf:hf,hw:Math.min(hw,700),c:text,sub:T.sub,acc:T.acc};if(dkS){lo.sub=T.sub}
 function panel(x,y,w,h,o){o=o||{};var pn=o.pn||K.pn;if(pn==='card')return {k:'rect',role:'panel',x:x,y:y,w:w,h:h,r:24,fill:K.dark?'rgba(255,255,255,.07)':'#FFFFFF',sh:K.dark?null:[36,12,rgba(mix(T.s[0],'#1B1E3A',.5),.12)],st:K.dark?'rgba(255,255,255,.12)':null,sw:1.5};
  if(pn==='glass')return {k:'rect',role:'panel',x:x,y:y,w:w,h:h,r:24,grad:{a:160,s:[[0,'rgba(255,255,255,.10)'],[1,'rgba(255,255,255,.04)']]},st:'rgba(255,255,255,.16)',sw:1.5};
  if(pn==='pop')return [{k:'rect',role:'panel',x:x+8,y:y+8,w:w,h:h,r:28,fill:T.pop},{k:'rect',role:'panel',x:x,y:y,w:w,h:h,r:28,fill:'#FFFFFF',st:T.pop,sw:3}];
  if(pn==='outline')return {k:'rect',role:'panel',x:x,y:y,w:w,h:h,r:12,fill:'rgba(255,255,255,.04)',st:T.line,sw:1.5,da:[10,8]};
  if(pn==='line')return {k:'rect',role:'panel',x:x,y:y,w:w,h:h,r:4,fill:K.dark?'rgba(255,255,255,.03)':'rgba(255,255,255,.7)',st:K.dark?T.line:rgba(T.ink,.16),sw:1.5};
  return {k:'rect',role:'panel',x:x,y:y,w:w,h:h,r:24,fill:K.dark?T.soft:T.soft}}
 function addP(p){if(Array.isArray(p))els=els.concat(p);else els.push(p)}
 function shift(i0,dy){if(!dy)return;for(var i=i0;i<els.length;i++){var e=els[i];if(e.k==='text'){e.y+=dy;e.ty+=dy;e.lines.forEach(function(L){L.y+=dy})}else if(e.k==='ell')e.cy+=dy;else if(e.k==='path'){if(e.box)e.box.y+=dy;e.dy=(e.dy||0)+dy}else if(e.y!=null)e.y+=dy}}
 function bboxFrom(i0){var y0=1e9,y1=-1e9;for(var i=i0;i<els.length;i++){var e=els[i];var a,b;if(e.k==='text'){a=e.y;b=e.y+e.h}else if(e.k==='ell'){a=e.cy-(e.ry||e.rx);b=e.cy+(e.ry||e.rx)}else if(e.k==='path')continue;else{a=e.y;b=e.y+e.h}if(a<y0)y0=a;if(b>y1)y1=b}return {y0:y0,y1:y1}}
 function center(i0){var b=bboxFrom(i0);if(b.y1<b.y0)return;var dy=Math.round((bodyTop+bodyBot)/2-(b.y0+b.y1)/2);if(b.y0+dy<bodyTop)dy=bodyTop-b.y0;if(dy>0)shift(i0,dy)}
 var cardInk=(K.pn==='pop'||K.pn==='card'&&!K.dark)?T.ink:ink,cardText=(K.pn==='pop'||K.pn==='card'&&!K.dark)?T.text:text;
 if(lay==='bullets'||lay==='toc'){
  if(lay==='toc'){var tItems=items;var two=tItems.length>5;var per=two?Math.ceil(tItems.length/2):tItems.length;var gp=48,cw2=two?(bw-gp)/2:Math.min(bw,1100);var rowH=Math.min(150,bh/per);var i4=els.length;
   for(var c=0;c<(two?2:1);c++){tItems.slice(c*per,(c+1)*per).forEach(function(p,j){var xx=bx+c*(cw2+gp),yy=bodyTop+j*rowH;var k=c*per+j+1;
    var nE=T1({t:String(k).padStart(2,'0'),x:xx,y:yy+(rowH-60*1.2)/2,w:110,size:60,min:34,c:T.acc,max:1,nice:false,grp:'toc'+k});els.push(nE);
    els.push(B1({t:p.t,x:xx+140,y:yy+(rowH-44*1.4)/2,w:cw2-140,h:rowH-8,size:44,min:24,valign:'middle',c:text,max:2,grp:'toc'+k,lh:1.4}));
    if(j<per-1&&(c+1)*per>c*per+j+1)els.push({k:'rect',role:'rule',x:xx+140,y:yy+rowH-1,w:cw2-140,h:1.5,fill:K.dark?T.line:rgba(T.ink,.1)});if(0)els.push({k:'path',role:'rule',d:'M'+(xx+120)+' '+(yy+rowH)+'H'+(xx+cw2),st:K.dark?T.line:rgba(T.ink,.1),sw:1.5})})}
   center(i4);if(artOn&&K.art&&!two){var as5=Math.round(Math.min(bh,W-cw2-2*m-gapA-80));if(as5>260){as5=Math.min(as5,420);els=els.concat(emo('1f4d1',W-m-as5,bodyTop+(bh-as5)/2,as5,T,K.dark))}}}
  else{var nItems=items.length;var useArt=artOn&&(K.art||K.icon)&&nItems<=5&&!K.photoBias;var aw=useArt?Math.round(Math.min(bh*0.8,W*0.24)):0;var lw=bw-(useArt?aw+gapA+60:0);
   var useP=K.pn==='card'||K.pn==='pop'||K.pn==='glass';if(useP){lo.c=cardText}
   var pad=useP?60:0;lo.size=nItems<=4?44:40;var L=list(items,bx+pad,bodyTop+pad,lw-pad*(useArt?1:2),bh-pad*2,lo);var ph=Math.max(Math.min(bh,L.h+pad*2),useArt?Math.min(bh,aw+40):0);var i0=els.length;
   if(useP)addP(panel(bx,bodyTop,bw,ph));var dyl=useP?Math.round((ph-pad*2-L.h)/2):0;
   L.els.forEach(function(e){if(e.k==='text'){e.y+=dyl;e.ty+=dyl;e.lines.forEach(function(q){q.y+=dyl})}else if(e.k==='ell')e.cy+=dyl});els=els.concat(L.els);
   var ay=bodyTop+(useP?(ph-aw)/2:Math.max(0,(L.h-aw)/2));if(useArt){if(K.icon){els.push({k:'rect',role:'art',x:W-m-aw-(useP?40:0),y:ay,w:aw,h:aw,r:aw*0.24,fill:K.bp?'rgba(255,255,255,.08)':mix(T.s[0],'#FFFFFF',.9),st:K.bp?'rgba(255,255,255,.4)':null,sw:2});els.push(HS.img('i',OP.iconFor(title+' '+items.map(function(x){return x.t}).join(' '),'list-check'),W-m-aw-(useP?40:0)+aw*0.26,ay+aw*0.26,aw*0.48,aw*0.48,{c:K.bp?'#FFFFFF':T.s[0],sw:1.4}))}
    else els=els.concat(emo(OP.emojiFor(title+' '+items.map(function(x){return x.t}).join(' '),'1f4a1'),W-m-aw-(useP?30:0),ay,aw,T,K.dark,!useP))}center(i0)}}
 else if(lay==='two'||lay==='compare'){var ci=body.findIndex(function(b){return b.col});var L1=ci>=0?body.slice(0,ci):body.slice(0,Math.ceil(body.length/2)),L2=ci>=0?body.slice(ci+1):body.slice(Math.ceil(body.length/2));var gw=lay==='compare'?130:56,cw3=(bw-gw)/2;
  var cols2=[L1,L2].map(function(part,k){var head=part[0]&&!part[0].lvl&&part.length>1&&part.slice(1).every(function(x){return x.lvl})?part[0]:null;var rest=head?part.slice(1).map(function(x){return Object.assign({},x,{lvl:0})}):part;return {head:head,rest:rest,k:k}});
  var pn2=K.pn==='line'||K.pn==='outline'?K.pn:(K.pn==='glass'?'glass':K.pn==='pop'?'pop':'card');var light2=!(pn2==='line'||pn2==='outline'||pn2==='glass');
  var built=cols2.map(function(c){var xx=bx+c.k*(cw3+gw),col=c.k?T.s[1]:T.acc,o=[],top=bodyTop+52;
   if(c.head){if(lay==='compare'){var chW=Math.min(cw3-104,HS.measure(c.head.t,36,hf,hw)+68);o.push({k:'rect',role:'chip',x:xx+52,y:top-4,w:chW,h:64,r:32,fill:col});o.push(T1({t:c.head.t,x:xx+52+34,y:top-4+(64-36*1.2)/2,w:chW-68+2,size:36,min:22,c:HS.onCol(col),max:1,nice:false,grp:'ch'+c.k}));top+=100}
    else{var hh=T1({t:c.head.t,x:xx+82,y:top,w:cw3-134,size:40,min:24,c:light2?T.ink:ink,max:2});o.push({k:'rect',role:'panel',x:xx+52,y:top+6,w:8,h:Math.min(hh.h-12,48),r:4,fill:col});o.push(hh);top+=hh.h+32}}
   var lo2=Object.assign({},lo,{size:38,min:22,acc:col,c:light2&&!K.dark?T.text:text});var L3=list(c.rest,xx+52,top,cw3-104,bodyBot-top-52,lo2);return {o:o,L:L3,xx:xx,h:top-bodyTop+L3.h+52}});
  var ph2=Math.min(bh,Math.max(built[0].h,built[1].h,300));var i1=els.length;
  built.forEach(function(B){addP(panel(B.xx,bodyTop,cw3,ph2,{pn:pn2}));els=els.concat(B.o).concat(B.L.els)});
  if(lay==='compare'){var vr=56;els.push({k:'ell',role:'panel',cx:W/2,cy:bodyTop+ph2/2,rx:vr,fill:T.acc,sh:[20,6,'rgba(0,0,0,.18)'],st:dkS?T.bg:'#FFFFFF',sw:6});els.push(T1({t:'VS',x:W/2-vr,y:bodyTop+ph2/2-32*0.62,w:vr*2,size:32,c:T.onAcc,align:'center',max:1,nice:false,lh:1.24}))}
  center(i1)}
 else if(lay==='cards'){var cs2=items.filter(function(b){return !b.lvl}).slice(0,6);var n=cs2.length||1;var cols=n<=4?n:3,rows=Math.ceil(n/cols);var gp3=36,cw4=(bw-gp3*(cols-1))/cols,chMax=(bh-gp3*(rows-1))/rows;
  var hs=n>=4?36:42,ds0=n>=4?28:32;var isz=Math.min(104,chMax*0.3);var useE=K.art&&artOn&&!K.icon&&chMax>380;
  var pre=cs2.map(function(cd){var mm=cd.t.match(/^([^:：]{1,24})[:：]\s*(.*)$/);var hd=mm?mm[1]:cd.t,ds=mm?mm[2]:'';var hE=T1({t:hd,x:0,y:0,w:cw4-96,size:hs,min:24,max:2,c:cardInk});var dE=ds?B1({t:ds,x:0,y:0,w:cw4-96,size:ds0,min:19,c:cardText}):null;return {hd:hd,ds:ds,need:48+isz+36+hE.h+(dE?18+dE.h:0)+52}});
  var ch4=Math.min(chMax,Math.max(320,Math.max.apply(null,pre.map(function(p){return p.need}))));var i2=els.length;
  cs2.forEach(function(cd,j){var P0=pre[j];var xx=bx+(j%cols)*(cw4+gp3),yy=bodyTop+Math.floor(j/cols)*(ch4+gp3);var col=j%2?T.s[1]:T.acc;
   addP(panel(xx,yy,cw4,ch4,{pn:K.pn==='soft'?'card':K.pn}));var ix=xx+48,iy=yy+48;
   if(useE){els=els.concat(emo(OP.emojiFor(cd.t,['1f4a1','1f3af','1f680','2728'][j%4]),ix-10,iy-10,isz+20,T,K.dark,false))}
   else{els.push({k:'rect',role:'art',x:ix,y:iy,w:isz,h:isz,r:isz*0.3,fill:K.dark?rgba(col,.25):mix(col,'#FFFFFF',.86)});els.push(HS.img('i',OP.iconFor(cd.t,['bulb','target','sparkles','check','star','heart'][j%6]),ix+isz*0.22,iy+isz*0.22,isz*0.56,isz*0.56,{c:K.dark?mix(col,'#FFFFFF',.4):col,sw:1.6}))}
   var hy=iy+isz+36;var hE=T1({t:P0.hd,x:xx+48,y:hy,w:cw4-96,size:hs,min:24,max:2,c:cardInk});els.push(hE);
   if(P0.ds)els.push(B1({t:P0.ds,x:xx+48,y:hy+hE.h+18,w:cw4-96,h:yy+ch4-44-(hy+hE.h+18),size:ds0,min:19,c:cardText}))});center(i2)}
 else if(lay==='steps'){var st=items.filter(function(b){return !b.lvl}).slice(0,6);var n2=st.length||1;var sw=bw/n2;var hs2=n2>4?32:38,ds2=n2>4?25:29;
  var pre2=st.map(function(sp){var mm=sp.t.match(/^([^:：]{1,20})[:：]\s*(.*)$/);var hd=mm?mm[1]:sp.t,ds=mm?mm[2]:'';var hE=T1({t:hd,x:0,y:0,w:sw-84,size:hs2,min:20,align:'center',max:2,c:cardInk});var dE=ds?B1({t:ds,x:0,y:0,w:sw-84,size:ds2,min:17,align:'center',c:cardText}):null;return {hd:hd,ds:ds,need:40+hE.h+(dE?16+dE.h:0)+44}});
  var avail=bh-140;var ph3=Math.min(avail,Math.max(240,Math.max.apply(null,pre2.map(function(p){return p.need}))));var tot3=140+ph3;var oy=Math.max(0,Math.round((bh-tot3)/2));var cy=bodyTop+oy+50;
  els.push({k:'path',role:'chartline',d:'M'+(bx+sw/2)+' '+cy+'H'+(bx+sw*(n2-0.5)),st:K.dark?T.line:mix(T.acc,'#FFFFFF',.5),sw:4,da:[2,12],cap:'round'});
  st.forEach(function(sp,j){var P0=pre2[j];var cx=bx+sw*j+sw/2;var col=j===n2-1?T.s[1]:T.acc;
   els.push({k:'ell',role:'panel',cx:cx,cy:cy,rx:48,fill:col,sh:K.dark?null:[18,6,rgba(col,.35)],st:dkS?T.bg:'#FFFFFF',sw:5});els.push(X({t:String(j+1),x:cx-48,y:cy-38*0.62,w:96,size:38,f:hf,wt:Math.min(hw,700),c:HS.onCol(col),align:'center',lh:1.24,max:1,nice:false,grp:'st'+j}));
   var py=cy+90;addP(panel(bx+sw*j+14,py,sw-28,ph3,{pn:K.pn==='soft'||K.pn==='line'?K.pn:(K.pn==='pop'?'pop':K.pn==='glass'?'glass':'card')}));
   var hE=T1({t:P0.hd,x:bx+sw*j+42,y:py+40,w:sw-84,size:hs2,min:20,align:'center',max:2,c:cardInk});els.push(hE);
   if(P0.ds)els.push(B1({t:P0.ds,x:bx+sw*j+42,y:py+40+hE.h+16,w:sw-84,h:py+ph3-36-(py+40+hE.h+16),size:ds2,min:17,align:'center',c:cardText}))})}
 else if(lay==='number'){var ns=items.filter(function(b){return !b.lvl}).slice(0,4);var n3=ns.length||1;var gp4=36,cw5=(bw-gp4*(n3-1))/n3;var oneArt=n3===1&&artOn&&(K.art||K.icon);if(oneArt)cw5=Math.round(bw*0.56);var th4=Math.min(bh,n3===1?520:560);var i3=els.length;
  ns.forEach(function(nb,j){var mm=nb.t.match(OP.NUMRE);var big=mm?mm[1].trim():nb.t,lab=mm?mm[2].trim():'';var xx=bx+j*(cw5+gp4);var col=j%2?T.s[1]:T.acc;var pnn=K.pn==='line'?'line':K.pn==='soft'?'soft':K.pn;addP(panel(xx,bodyTop,cw5,th4,{pn:pnn}));var lt=pnn==='card'&&!K.dark||pnn==='pop';
   els.push({k:'rect',role:'panel',x:xx+56,y:bodyTop+60,w:72,h:10,r:5,fill:col});
   var bsz=n3===1?200:n3===2?160:n3===3?128:100;var bE=T1({t:big,x:xx+56,y:bodyTop+100,w:cw5-112,size:bsz,min:44,c:K.dark?mix(col,'#FFFFFF',.25):col,max:1,nice:false,lh:1.1});els.push(bE);
   els.push(B1({t:lab,x:xx+56,y:bE.y+bE.h+28,w:cw5-112,h:bodyTop+th4-48-(bE.y+bE.h+28),size:n3<=2?38:32,min:19,c:lt?T.text:text}))});
  if(oneArt){var as6=Math.min(th4-40,bw-cw5-gapA-80);var ax6=bx+cw5+(bw-cw5-as6)/2,ay6=bodyTop+(th4-as6)/2;if(K.icon){els.push({k:'rect',role:'art',x:ax6,y:ay6,w:as6,h:as6,r:as6*0.24,fill:K.bp?'rgba(255,255,255,.08)':mix(T.s[0],'#FFFFFF',.9),st:K.bp?'rgba(255,255,255,.4)':null,sw:2});els.push(HS.img('i',OP.iconFor(title+' '+ns[0].t,'trending-up'),ax6+as6*0.26,ay6+as6*0.26,as6*0.48,as6*0.48,{c:K.bp?'#FFFFFF':T.s[0],sw:1.4}))}else els=els.concat(emo(OP.emojiFor(title+' '+ns[0].t,'1f4c8'),ax6,ay6,as6,T,K.dark))}
  center(i3)}
 else if(lay==='quote'){var qs=items;var q=(qs[0]?qs[0].t:'').replace(/^["“「『]\s*|\s*["”」』]$/g,'');var who=qs.slice(1).map(function(b){return b.t}).join(' · ');
  var qm=X({t:'“',x:m,y:m-10,w:200,size:240,f:'Noto Serif KR',wt:700,c:rgba(T.acc,.9),lh:1,max:1,nice:false,nochk:1});qm.nochk=1;qm.role='deco-text';
  var avS=150;var hasAv=!!who&&(K.peep||K.art);var qy=hasT?bodyTop:m+120;var qh=(hasAv?H-m-avS-60:H-m-80)-qy;
  var qE=T1({t:q,x:m+140,y:qy,w:W-2*m-280,h:qh,size:68,min:34,align:'center',valign:'middle',max:5,lh:1.32});els.push(qm);els.push(qE);
  if(who){if(hasAv){var pp2=['p02','p05','p08','p11','p13','p01'][v%6];var ax2=W/2-avS/2,ay2=H-m-avS-24;els.push({k:'ell',role:'art',cx:W/2,cy:ay2+avS/2,rx:avS/2,fill:mix(T.s[1],'#FFFFFF',.7)});els.push(HS.img('pe',pp2,ax2,ay2,avS,avS,{clip:{t:'circle'},ovOk:1}));
    var wE=B1({t:who,x:m,y:ay2+avS+12,w:W-2*m,size:26,min:18,align:'center',c:sub,max:1,nice:false,grp:'av'});var avImg=els[els.length-1];avImg.grp='av';
    /* 이름은 그림 아래 붙여 두되 8px 이상 */ wE.y=ay2+avS+14;wE.ty=wE.y;wE.lines.forEach(function(L){L.y=wE.y});
    /* 칸 맞추기: 이름이 아래 여백을 넘으면 그림을 올려요 */var over=wE.y+wE.h-(H-m+40);if(over>0){avImg.y-=over;els[els.length-2].cy-=over;wE.y-=over;wE.lines.forEach(function(L){L.y-=over})}
    els.push(wE)}
   else{els.push({k:'path',role:'line',d:'M'+(W/2-50)+' '+(H-m-90)+'H'+(W/2+50),st:T.acc,sw:3,box:{x:W/2-50,y:H-m-92,w:100,h:4}});els.push(B1({t:who,x:m,y:H-m-60,w:W-2*m,size:28,min:18,align:'center',c:sub,max:1,nice:false}))}}}
 else if(lay==='image'){var iw=Math.round(bw*0.46),gx=64;var left=(v%2===1);var ix2=left?bx:bx+bw-iw,lx=left?bx+iw+gx:bx;
  els=els.concat(slot(ix2,bodyTop-8,iw,bh+8,{t:'round',r:24},T,K,img,'사진 넣기 → 고치기 탭'));
  var L4=list(items,lx,bodyTop+10,bw-iw-gx,bh-20,Object.assign({},lo,{size:38}));var dy4=Math.max(0,Math.round((bh-20-L4.h)/2));L4.els.forEach(function(e){if(e.k==='text'){e.y+=dy4;e.ty+=dy4;e.lines.forEach(function(q){q.y+=dy4})}else if(e.k==='ell')e.cy+=dy4});els=els.concat(L4.els)}
 return fin(els);
 function fin(els){/* 쪽 번호·바닥글 */
  if(role==='content'){var fc=K.dark?T.sub:T.sub;if(cfg.footer)els.push(X({t:cfg.footer,x:m,y:H-m+10,w:W*0.6,size:20,f:bf,wt:400,c:fc,lh:1.3,max:1,nice:false,role:'foot',safe:28}));
   if(cfg.num)els.push(X({t:String((it.idx||0)+1),x:W-m-120,y:H-m+10,w:120,size:20,f:bf,wt:500,c:fc,align:'right',lh:1.3,max:1,nice:false,role:'foot',safe:28}))}
  var deco=decoPairs(K,T,W,H,m,v,role);var out=pruneDeco(els,deco);return {W:W,H:H,bg:bg,els:out,meta:{kit:K.k,role:role,T:T,F:F}}}
};
g.OP=OP;
})(window);
