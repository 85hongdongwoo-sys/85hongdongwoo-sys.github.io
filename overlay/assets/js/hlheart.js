/* 움직이는 하트 992개 + GIF 저장 (특수문자 모음 페이지) */
(function(){'use strict';
/* 움직이는 하트: 좌표는 가운데 0,0 · 한 변 100 · t는 0~1 반복 */
const TAU=Math.PI*2,sin=Math.sin,cos=Math.cos,clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),wv=(t,k=1,p=0)=>sin((t*k+p)*TAU),fr=x=>x-Math.floor(x),ez=x=>x*x*(3-2*x),rnd=i=>fr(sin(i*127.1+3.7)*43758.5453);
const HP=new Path2D('M0 .44C-.31 .2-.5 .01-.5-.2-.5-.36-.38-.47-.25-.47-.14-.47-.05-.41 0-.31.05-.41.14-.47.25-.47.38-.47.5-.36.5-.2.5.01.31.2 0 .44z');
const PAL=[
['red','빨강','#ff8a8a','#f0323c','#b3121f'],['pink','분홍','#ffd3e2','#ff8fb8','#e0588c'],['hot','진분홍','#ff9ad0','#f5298f','#ad0d63'],['coral','코랄','#ffc4b0','#ff7a5c','#d24a30'],
['orange','주황','#ffd08a','#ff9020','#cf5f00'],['yellow','노랑','#fff3a0','#ffd02b','#dd9a00'],['green','초록','#a6ecaf','#35b85a','#15803a'],['mint','민트','#c8fbec','#4fd8b6','#179a7f'],
['sky','하늘','#d2f2ff','#62c6fa','#2489cf'],['blue','파랑','#9cc3ff','#2f73f0','#1444b4'],['purple','보라','#d2b2ff','#8a48ea','#5420ae'],['lav','라벤더','#ece0ff','#b99cf6','#8464d2'],
['brown','갈색','#dcb494','#97603c','#62381e'],['black','검정','#80808e','#2b2b35','#0c0c12'],['white','하양','#ffffff','#f3f3fb','#b9bcd6'],['rain','무지개','#ffd3e2','#ff6f9f','#8a48ea']
].map(([id,n,a,b,d])=>({id,n,a,b,d}));
const RB=[0,4,5,6,9,10];
const sub=(c,i)=>c.id=='rain'?PAL[RB[((i%6)+6)%6]]:i%3==1?{...c,a:c.a,b:mix(c.b,c.a,.45),d:c.b}:c;
function mix(x,y,k){const p=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),A=p(x),B=p(y);return'#'+A.map((v,i)=>Math.round(v+(B[i]-v)*k).toString(16).padStart(2,'0')).join('')}
const at=(g,x,y,r,sx,sy,f)=>{g.save();g.translate(x,y);if(r)g.rotate(r);g.scale(sx,sy);f();g.restore()};
const body=(g,c)=>{let q;if(c.id=='rain'){q=g.createLinearGradient(-.45,-.3,.45,.3);RB.forEach((k,i)=>q.addColorStop(i/5,PAL[k].b))}else{q=g.createRadialGradient(-.2,-.27,.02,-.02,-.02,.68);q.addColorStop(0,c.a);q.addColorStop(.38,c.b);q.addColorStop(1,c.d)}return q};
function H(g,c,x=0,y=0,s=60,r=0,o={}){at(g,x,y,r,s*(o.sx??1),s*(o.sy??1),()=>{const al=g.globalAlpha;g.globalAlpha=al*(o.al??1);g.fillStyle=o.fill||body(g,c);g.fill(HP);if(c.id=='white'&&!o.fill){g.lineWidth=.025;g.strokeStyle='#b9bcd6';g.stroke(HP)}
 if(!o.flat){g.fillStyle='rgba(255,255,255,.62)';g.beginPath();g.ellipse(-.28,-.27,.105,.06,-.75,0,TAU);g.fill()}g.globalAlpha=al})}
const L=(g,col,w,x=0,y=0,s=60,r=0,al=1,dash,off=0)=>at(g,x,y,r,s,s,()=>{g.globalAlpha*=al;g.lineWidth=w/s;g.lineJoin=g.lineCap='round';g.strokeStyle=col;if(dash){g.setLineDash(dash.map(v=>v/s));g.lineDashOffset=off/s}g.stroke(HP)});
const inH=(g,x,y,s,f)=>{g.save();g.translate(x,y);g.scale(s,s);g.clip(HP);f();g.restore()};
const C=(g,x,y,r,col)=>{g.fillStyle=col;g.beginPath();g.arc(x,y,Math.max(0,r),0,TAU);g.fill()};
const E=(g,x,y,a,b,col,r=0)=>{g.fillStyle=col;g.beginPath();g.ellipse(x,y,Math.max(0,a),Math.max(0,b),r,0,TAU);g.fill()};
const ln=(g,p,col,w)=>{g.strokeStyle=col;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.beginPath();p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.stroke()};
const arc=(g,x,y,r,a,b,col,w)=>{g.strokeStyle=col;g.lineWidth=w;g.lineCap='round';g.beginPath();g.arc(x,y,r,a,b);g.stroke()};
const star=(g,x,y,r,col,al=1)=>{if(r<=.2)return;g.save();g.globalAlpha*=al;g.translate(x,y);g.fillStyle=col;g.beginPath();for(let i=0;i<8;i++){const a=i*TAU/8,q=i%2?r*.3:r;g.lineTo(cos(a)*q,sin(a)*q)}g.fill();g.restore()};
const sh=(g,y,w,al=.16)=>E(g,0,y,w,w*.16,`rgba(40,40,80,${al})`);
const beat=t=>{const b=(x,c,w)=>Math.exp(-(((x-c)/w)**2));return b(t,.14,.07)+.65*b(t,.38,.08)};
const ink=c=>c.id=='black'?'#fff':'#3a2433',lineCol=c=>c.id=='white'?'#a9adcb':c.b;
const face=(g,c,x,y,s,o={})=>{const k=ink(c);g.save();g.translate(x,y);g.scale(s,s);const e=o.eye??1,ex=.17,ey=-.12;
 for(const m of[-1,1]){const q=o.wink&&m>0?0:e;if(q<.25)arc(g,m*ex,ey-(o.sad?.02:-.03),.055,o.sad?.2:Math.PI+.2,o.sad?Math.PI-.2:TAU-.2,k,.035);else{E(g,m*ex,ey,.048,.065*q,k);if(q>.6)C(g,m*ex-.015,ey-.025,.017,c.id=='black'?'#2b2b35':'#fff')}}
 E(g,-.29,.0,.065,.04,o.blush||'rgba(255,110,140,.55)');E(g,.29,.0,.065,.04,o.blush||'rgba(255,110,140,.55)');
 if(o.mouth=='o')E(g,0,.03,.035,.05,k);else if(o.mouth=='big'){g.fillStyle=k;g.beginPath();g.arc(0,-.02,.095,0,Math.PI);g.fill();E(g,0,.045,.045,.025,'#ff8fa3')}else if(o.sad)arc(g,0,.09,.06,Math.PI+.35,TAU-.35,k,.035);else arc(g,0,-.03,.07,.35,Math.PI-.35,k,.035);g.restore()};
/* [분류, 이름, 한 바퀴 초, 그리기] */
const D=[
['두근','두근두근',1.1,(g,t,c)=>H(g,c,0,0,58+16*beat(t))],
['두근','콩닥콩닥',.9,(g,t,c)=>{const k=wv(t)*.12;H(g,c,0,2,64,0,{sx:1+k,sy:1-k})}],
['두근','파동 하트',1.6,(g,t,c)=>{for(let i=0;i<3;i++){const p=fr(t+i/3);L(g,lineCol(sub(c,i)),3.4*(1-p)+.4,0,0,42+50*p,0,1-p)}H(g,c,0,0,44+5*beat(t))}],
['두근','겹겹 하트',1.4,(g,t,c)=>{for(let i=0;i<4;i++)H(g,sub(c,i),0,0,(84-i*20)*(1+.07*wv(t,1,-i*.13)),0,{flat:i<3,fill:c.id=='rain'?0:mix(c.a,c.d,[.05,.35,.6,.9][i])})}],
['두근','심장 박동선',1.8,(g,t,c)=>{H(g,c,0,-2,80);const P=[[-50,0],[-22,0],[-15,-7],[-9,7],[-2,-24],[6,20],[12,0],[22,0],[50,0]];g.save();const x=-50+100*t;g.beginPath();g.rect(-50,-50,x+50,100);g.clip();ln(g,P,c.id=='white'?'#ff5d86':'#fff',3.4);g.restore();let y=0;for(let i=1;i<P.length;i++)if(x>=P[i-1][0]&&x<=P[i][0])y=P[i-1][1]+(P[i][1]-P[i-1][1])*(x-P[i-1][0])/(P[i][0]-P[i-1][0]);C(g,x,y,3.6,c.id=='white'?'#ff5d86':'#fff')}],
['두근','커졌다 쏙',1.3,(g,t,c)=>{const s=t<.6?ez(t/.6):1-ez((t-.6)/.4);H(g,c,0,0,16+66*s,(1-s)*-.5)}],
['둥실','둥둥 하트',2,(g,t,c)=>{const y=wv(t)*7;sh(g,43,19-y*.5);H(g,c,0,-6+y,60)}],
['둥실','통통 하트',.9,(g,t,c)=>{const b=Math.abs(sin(t*Math.PI)),q=clamp(1-b*5)*.2;sh(g,44,24-b*10);H(g,c,0,18-b*36+q*14,52,0,{sx:1+q,sy:1-q})}],
['둥실','살랑살랑',1.6,(g,t,c)=>H(g,c,0,0,66,wv(t)*.3)],
['둥실','빙그르르',1.8,(g,t,c)=>{const k=cos(t*TAU);H(g,k<0?{...c,a:c.b,b:mix(c.b,c.d,.5)}:c,0,-1,68,0,{sx:Math.max(.05,Math.abs(k)),flat:Math.abs(k)<.3})}],
['둥실','한 바퀴 돌기',1.8,(g,t,c)=>H(g,c,0,0,62,ez(ez(t))*TAU)],
['둥실','데굴데굴',2.4,(g,t,c)=>{const x=wv(t)*22;sh(g,38,20);g.save();g.translate(x,8);H(g,c,0,0,48,x*.05);g.restore()}],
['둥실','부르르',.6,(g,t,c)=>{H(g,c,wv(t,3)*3.4,wv(t,2)*1.3,64,wv(t,3,.2)*.07);for(const m of[-1,1])arc(g,m*(34+wv(t,3)*1.5),-3,9,m>0?-.8:Math.PI-.8,m>0?.8:Math.PI+.8,lineCol(c),2.5)}],
['둥실','그네 하트',2,(g,t,c)=>{g.save();g.translate(0,-48);g.rotate(wv(t)*.42);ln(g,[[0,0],[0,38]],mix(c.d,'#888888',.4),1.8);H(g,c,0,56,50);g.restore()}],
['둥실','풍선 하트',2.6,(g,t,c)=>{const x=wv(t)*4,y=wv(t,1,.25)*4;g.strokeStyle='#8a8da5';g.lineWidth=1.5;g.beginPath();g.moveTo(x,12+y);g.bezierCurveTo(x+7,24+y,x-9-wv(t)*4,34,wv(t,1,-.2)*6,49);g.stroke();H(g,c,x,-14+y,60,wv(t)*.09);at(g,x,14+y,0,1,1,()=>{g.fillStyle=c.d;g.beginPath();g.moveTo(0,-3);g.lineTo(3.5,3);g.lineTo(-3.5,3);g.fill()})}],
['둥실','비눗방울',2.8,(g,t,c)=>{const y=wv(t)*4,k=wv(t,2)*.025;H(g,c,0,y,38,wv(t)*.2);at(g,0,y,0,1+k,1-k,()=>{E(g,0,0,41,41,mix(c.a,'#ffffff',.5)+'30');arc(g,0,0,41,0,TAU,mix(c.b,'#ffffff',.4),1.8);arc(g,0,0,34,3.5,4.4,'#ffffff',4);arc(g,0,0,34,.5,.8,'#ffffff',3)})}],
['반짝','빛 스치기',1.8,(g,t,c)=>{H(g,c,0,0,78);inH(g,0,0,78,()=>{g.rotate(.45);g.fillStyle='rgba(255,255,255,.75)';const x=-1+t*2.4;g.fillRect(x,-1,.13,2);g.fillRect(x+.18,-1,.05,2)})}],
['반짝','별 반짝',1.6,(g,t,c)=>{H(g,c,0,2,62);[[-32,-28,9],[33,-24,11],[-34,20,7],[31,25,9],[2,-41,6]].forEach(([x,y,r],i)=>star(g,x,y,r*clamp(wv(t,1,i*.23)),i%2?'#ffc93c':lineCol(sub(c,i))))}],
['반짝','네온 하트',2,(g,t,c)=>{const f=[1,1,1,.35,1,.5,1,1,1,1][Math.floor(t*10)],o=lineCol(c);at(g,0,0,0,1,1,()=>{H(g,c,0,0,96,0,{fill:'#1d1a35',flat:1});L(g,o,12,0,0,64,0,.22*f);L(g,o,7.5,0,0,64,0,.5*f);if(c.id=='rain')at(g,0,0,0,64,64,()=>{g.globalAlpha=f;g.lineWidth=.06;g.strokeStyle=body(g,c);g.stroke(HP)});else L(g,mix(c.b,c.a,.5),3.8,0,0,64,0,.35+.65*f);L(g,'#ffffff',1.4,0,0,64,0,f)})}],
['반짝','보석 하트',2,(g,t,c)=>{H(g,c,0,0,80,0,{flat:1});inH(g,0,0,80,()=>{const P=[[-.5,-.2],[-.25,-.47],[0,-.31],[.25,-.47],[.5,-.2],[.27,.17],[0,.44],[-.27,.17]],Q=[[-.27,-.16],[-.17,-.28],[0,-.18],[.17,-.28],[.27,-.16],[.13,.08],[0,.2],[-.13,.08]];P.forEach((p,i)=>{const j=(i+1)%8,k=.5+.5*wv(t,1,i/8);g.fillStyle=i%2?`rgba(255,255,255,${.08+.5*k})`:`rgba(30,0,60,${.05+.22*(1-k)})`;g.beginPath();g.moveTo(...p);g.lineTo(...P[j]);g.lineTo(...Q[j]);g.lineTo(...Q[i]);g.fill()});g.fillStyle=`rgba(255,255,255,${.18+.14*wv(t)})`;g.beginPath();Q.forEach(q=>g.lineTo(...q));g.fill()});star(g,25,-26,13*clamp(wv(t)),'#fff');star(g,-20,8,8*clamp(wv(t,1,.5)),'#fff')}],
['반짝','색 물결',2,(g,t,c)=>at(g,0,0,0,78,78,()=>{const q=g.createLinearGradient(-.5,-.4,.5,.4),S=c.id=='rain'?RB.map(k=>PAL[k].b):[c.a,c.b,c.d,c.b];for(let i=0;i<=18;i++){const u=fr(i/18+t)*S.length,k=Math.floor(u);q.addColorStop(i/18,mix(S[k%S.length],S[(k+1)%S.length],u-k))}g.fillStyle=q;g.fill(HP);if(c.id=='white'){g.lineWidth=.02;g.strokeStyle='#b9bcd6';g.stroke(HP)}})],
['반짝','전구 하트',1,(g,t,c)=>{H(g,{...c,id:c.id=='white'?'white':'x'},0,0,66,0,{flat:1,fill:mix(c.d,'#17132c',.35)});for(let i=0;i<18;i++){const a=i/18*TAU,x=16*sin(a)**3,y=-(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a)),on=(i+Math.floor(t*3))%3==0,k=sub(c,i);if(on)C(g,x*2.5,y*2.5-2,6.4,k.b+'55');C(g,x*2.5,y*2.5-2,3.5,on?k.a:mix(k.d,'#555566',.4))}}],
['반짝','불꽃놀이',1.8,(g,t,c)=>{const p=ez(clamp(t*1.25));if(t<.18)H(g,c,0,46-260*t,10);for(let r=0;r<2;r++)for(let i=0;i<10+r*4;i++){const n=10+r*4,a=i/n*TAU,q=(r?1:.55)*42*(1-(1-p)**3);if(t>.14)H(g,sub(c,i+r),cos(a)*q,sin(a)*q+p*p*4,11*(1-p*.55),a+Math.PI/2,{al:clamp((1-t)*2.4),flat:1})}}],
['여럿','퐁퐁 하트',2.4,(g,t,c)=>{for(let i=0;i<9;i++){const p=fr(t+rnd(i));H(g,sub(c,i),(rnd(i+20)-.5)*66+wv(p*2,1,i)*4,46-94*p,(12+rnd(i+9)*15)*Math.min(1,p*5),wv(p,1,i*.3)*.3,{al:clamp((1-p)*3.5)})}}],
['여럿','하트 비',2,(g,t,c)=>{for(let i=0;i<12;i++){const p=fr(t+rnd(i+3));H(g,sub(c,i),(i%4-1.5)*24+rnd(i)*10-5,-54+108*p,13+rnd(i+5)*9,(rnd(i+2)-.5)*.8,{al:clamp(Math.min(p,1-p)*7)})}}],
['여럿','팡 터지기',1.5,(g,t,c)=>{if(t<.32){const q=t/.32;H(g,c,wv(q,4)*q*2,0,48+20*q)}else{const p=(t-.32)/.68;for(let i=0;i<14;i++){const a=i*TAU/14,q=(18+rnd(i)*28)*(1-(1-p)**3);H(g,sub(c,i),cos(a)*q,sin(a)*q+10*p*p,(20-rnd(i+7)*9)*(1-p*.7),a+p*2,{al:clamp((1-p)*2.5)})}}}],
['여럿','차례로 콩콩',1.2,(g,t,c)=>{for(let i=0;i<3;i++){const b=clamp(wv(t,1,-i*.18));H(g,sub(c,i),(i-1)*31,4-b*17,28+b*4)}}],
['여럿','짝꿍 돌기',2,(g,t,c)=>{const A=[0,1].map(i=>({i,a:(t+i/2)*TAU})).sort((x,y)=>sin(x.a)-sin(y.a));for(const o of A){const z=sin(o.a);H(g,sub(c,o.i),cos(o.a)*24,z*8,40+z*9)}}],
['여럿','하트 꽃',4,(g,t,c)=>{const r=t*TAU;for(let i=0;i<5;i++){const a=r+i*TAU/5;H(g,sub(c,i),cos(a)*23,sin(a)*23,33+2*wv(t),a-Math.PI/2+Math.PI)}C(g,0,0,9,c.id=='yellow'?'#ff9020':'#ffd447');C(g,-2,-2,3,'#fff6c9')}],
['여럿','하트 고리',2.4,(g,t,c)=>{for(let i=0;i<10;i++){const a=i/10*TAU-Math.PI/2,k=.5+.5*wv(t,1,-i/10);H(g,sub(c,i),cos(a)*35,sin(a)*35,13+8*k,a+Math.PI/2,{al:.45+.55*k})}}],
['여럿','둘이 하나로',2,(g,t,c)=>{const p=t<.5?ez(t/.5):1;if(t<.5){H(g,sub(c,1),-30*(1-p),0,34+8*p,-.25*(1-p));H(g,sub(c,3),30*(1-p),0,34+8*p,.25*(1-p))}else{const q=(t-.5)*2,s=1+.25*Math.exp(-q*4)*cos(q*20);H(g,c,0,0,62*s*(q>.85?1-(q-.85)*3:1));for(let i=0;i<8;i++){const a=i*TAU/8;star(g,cos(a)*(30+16*q),sin(a)*(30+16*q),6*(1-q),lineCol(sub(c,i)))}}}],
['여럿','꼬리 하트',2,(g,t,c)=>{for(let i=9;i>=0;i--){const a=(t-i*.035)*TAU;H(g,sub(c,i),33*sin(a),19*sin(2*a),30-i*2.3,0,{al:1-i*.09,flat:i>0})}}],
['여럿','하트 소용돌이',2.4,(g,t,c)=>{for(let i=0;i<14;i++){const p=fr(i/14+t),a=p*TAU*1.6-t*0;H(g,sub(c,i),cos(a)*42*p,sin(a)*42*p,4+17*p,a,{al:clamp(Math.min(p*4,(1-p)*5)),flat:p<.4})}}],
['그리기','선 그리기',2.2,(g,t,c)=>{const n=230,p=t<.6?ez(t/.6):1;const col=lineCol(c);g.save();g.scale(74,74);if(t>.6)g.globalAlpha=clamp((1-t)*5);g.lineWidth=.075;g.lineCap='round';g.strokeStyle=c.id=='rain'?body(g,c):col;g.setLineDash([3.25*p,9]);g.stroke(HP);if(t>.6){g.globalAlpha*=clamp((t-.6)*5)*.9;g.fillStyle=body(g,c);g.fill(HP)}g.restore()}],
['그리기','찰랑 채우기',2.8,(g,t,c)=>{const h=t<.75?ez(t/.75):1-ez((t-.75)/.25),y=.5-1.02*h;at(g,0,0,0,76,76,()=>{g.fillStyle=c.id=='white'?'#e3e5f2':mix(c.a,'#ffffff',.65);g.fill(HP)});inH(g,0,0,76,()=>{for(const k of[0,1]){g.globalAlpha=k?1:.45;g.fillStyle=k?body(g,c):c.b;g.beginPath();g.moveTo(-.6,.6);for(let x=-.6;x<=.61;x+=.05)g.lineTo(x,y+(k?0:-.04)+.035*wv(x*1.4,1,t*3+k*.4));g.lineTo(.6,.6);g.fill()}});L(g,c.d,2.6,0,0,76)}],
['그리기','픽셀 하트',1,(g,t,c)=>{const M=['.XX...XX.','XXXX.XXXX','XWXXXXXXX','XXXXXXXXX','.XXXXXXX.','..XXXXX..','...XXX...','....X....'],u=t<.5?8:9.2,o=t<.5?0:-1;M.forEach((r,y)=>[...r].forEach((v,x)=>{if(v=='.')return;const e=y>3&&(M[y+1]?.[x]??'.')=='.'||x==8;g.fillStyle=v=='W'?'#fff':c.id=='rain'?PAL[RB[Math.min(5,Math.floor(x*6/9))]].b:c.id=='white'?(e?'#c5c8de':'#eeeffa'):e?c.d:c.b;g.fillRect((x-4.5)*u,(y-4)*u+o,u+.3,u+.3)}))}],
['그리기','손그림 하트',.6,(g,t,c)=>{const f=Math.floor(t*3);g.strokeStyle=lineCol(c);for(let k=0;k<2;k++){g.beginPath();for(let i=0;i<=30;i++){const a=i/30*TAU,j=(rnd(i%30+f*40+k*9)-.5)*2.2,x=16*sin(a)**3,y=-(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a));g.lineTo(x*2.35+j,y*2.35-2+j)}if(!k){g.fillStyle=mix(c.a,'#ffffff',.35);g.fill()}g.strokeStyle=k?c.d:lineCol(c);g.lineWidth=k?1.6:3.2;g.lineJoin='round';g.stroke()}}],
['그리기','점선 행진',1,(g,t,c)=>{H(g,c,0,0,54+3*wv(t));for(let i=0;i<2;i++)L(g,lineCol(sub(c,i)),3.4,0,0,82,0,1,[7,14],-21*t+i*10.5)}],
['그리기','줄무늬',1.2,(g,t,c)=>{H(g,c,0,0,80,0,{flat:1});inH(g,0,0,80,()=>{g.rotate(-.7);g.fillStyle=c.id=='white'?'#ffb8cf':'rgba(255,255,255,.55)';for(let i=-6;i<7;i++)g.fillRect((i+t)*.18,-1,.09,2)})}],
['그리기','물방울무늬',1.6,(g,t,c)=>{H(g,c,0,0,80,0,{flat:1});inH(g,0,0,80,()=>{for(let y=-4;y<5;y++)for(let x=-4;x<5;x++)C(g,(x+(y&1)/2+t)*.2,(y+t*2)*.17-.1,.043,c.id=='white'?'#ff9dbb':'rgba(255,255,255,.85)')})}],
['그리기','색종이 하트',2,(g,t,c)=>{const f=.5+.5*wv(t),k=.45+.55*f;at(g,0,0,0,76,76,()=>{for(const m of[-1,1]){g.save();g.beginPath();g.rect(m<0?-.6:0,-.6,.6,1.2);g.clip();g.scale(m<0?1:k,1);g.fillStyle=m<0?body(g,c):c.id=='rain'?'#8a48ea':mix(c.b,c.d,.65-.55*f);g.fill(HP);if(c.id=='white'){g.strokeStyle='#b9bcd6';g.lineWidth=.02;g.stroke(HP)}g.restore()}})}],
['표정','웃는 하트',2.2,(g,t,c)=>{const y=wv(t)*2.5;H(g,c,0,y,82);face(g,c,0,y,82,{eye:t>.82&&t<.92?0:1,mouth:'big'})}],
['표정','윙크 하트',1.8,(g,t,c)=>{const w=t>.45&&t<.8,r=w?.14:0;g.save();g.rotate(r);H(g,c,0,0,80);face(g,c,0,0,80,{wink:w});g.restore();if(w)H(g,sub(c,1),34,-26-30*(t-.45),15,.3,{al:clamp((.8-t)*8)})}],
['표정','부끄 하트',1.4,(g,t,c)=>{const x=wv(t)*3;H(g,c,x,0,80,wv(t)*.07);g.save();g.translate(x,0);g.rotate(wv(t)*.07);face(g,c,0,0,80,{eye:0,blush:`rgba(255,60,100,${.6+.3*wv(t,2)})`});g.restore()}],
['표정','우는 하트',1.5,(g,t,c)=>{H(g,c,0,0,82,wv(t,2)*.02);face(g,c,0,0,82,{eye:0,sad:1});for(const m of[-1,1])for(let i=0;i<2;i++){const p=fr(t+i/2+(m>0?.2:0));E(g,m*(15+p*13),-6+p*44,3.2,4.8,`rgba(80,170,255,${clamp((1-p)*3)})`)}}],
['표정','졸린 하트',3,(g,t,c)=>{const k=wv(t)*.025;H(g,c,-3,6,72,0,{sx:1-k,sy:1+k});face(g,c,-3,6,72,{eye:0,mouth:'o'});g.font='700 14px Arial,sans-serif';g.textAlign='center';for(let i=0;i<3;i++){const p=fr(t+i/3);g.save();g.globalAlpha=clamp(Math.min(p*4,(1-p)*3));g.translate(20+p*18+wv(p)*3,-22-p*22);g.scale(.5+p*.7,.5+p*.7);g.fillStyle=c.id=='white'?'#8a8fb5':c.d;g.fillText('Z',0,0);g.restore()}}],
['표정','춤추는 하트',1,(g,t,c)=>{const y=-Math.abs(wv(t))*6,r=wv(t)*.14,k=c.id=='white'?'#8a8fb5':c.d,s=wv(t);sh(g,46,20);ln(g,[[-9,20+y],[-12-s*3,32+y/2],[-14,44]],k,3.2);ln(g,[[9,20+y],[12-s*3,32+y/2],[14,44]],k,3.2);ln(g,[[-26,-2+y],[-38,-2+y-s*7],[-43,-10-s*16+y]],k,3.2);ln(g,[[26,-2+y],[38,-2+y+s*7],[43,-10+s*16+y]],k,3.2);g.save();g.translate(0,-5+y);g.rotate(r);H(g,c,0,0,62);face(g,c,0,0,62,{mouth:'big'});g.restore()}],
['표정','뽀뽀 하트',1.6,(g,t,c)=>{const p=clamp(wv(t,.5)*1.2);H(g,c,-7+p*4,2,72,p*.1);face(g,c,-7+p*4,2,72,{eye:0,mouth:'o'});for(let i=0;i<3;i++){const q=fr(t+i/3);H(g,sub(c,i+1),12+q*30,2-q*34+wv(q)*4,6+q*13,.25,{al:clamp(Math.min(q*5,(1-q)*3))})}}],
['표정','화난 하트',.8,(g,t,c)=>{const x=wv(t,2)*1.8;H(g,c,x,3,78);const k=ink(c);for(const m of[-1,1]){ln(g,[[x+m*21,-15],[x+m*8,-9]],k,3);C(g,x+m*13,-4,3.4,k)}arc(g,x,14,6,Math.PI+.3,TAU-.3,k,3);for(const m of[-1,1]){const p=fr(t*2);for(let i=0;i<2;i++)C(g,m*(31+p*9+i*5),-29-p*12-i*2,(4.5-i)*(1-p),'#a7abc4')}}],
['꾸밈','날개 하트',1,(g,t,c)=>{const y=wv(t)*4,f=.35+.35*wv(t,1,.25);for(const m of[-1,1]){g.save();g.translate(m*17,-6+y);g.scale(m,1);g.rotate(-f);for(let i=0;i<3;i++){E(g,15-i*1.5,-6+i*7,16-i*3,5.5,i%2?'#e6eaff':'#f7f8ff',-.35+i*.3);g.strokeStyle='#b7bfe6';g.lineWidth=1.1;g.stroke()}g.restore()}H(g,c,0,y,48)}],
['꾸밈','왕관 하트',2,(g,t,c)=>{const y=wv(t)*2;H(g,c,0,9+y,66);g.save();g.translate(0,-23+y-Math.abs(wv(t))*4);g.rotate(wv(t)*.09);g.fillStyle='#ffc62e';g.beginPath();[[-17,9],[-20,-10],[-9,-1],[0,-15],[9,-1],[20,-10],[17,9]].forEach(p=>g.lineTo(...p));g.fill();g.fillStyle='#e39a00';g.fillRect(-17,6,34,4);[[-20,-11],[0,-16],[20,-11]].forEach((p,i)=>C(g,...p,3,['#ff6f9f','#62c6fa','#ff6f9f'][i]));g.restore();star(g,30,-26,8*clamp(wv(t,1,.2)),'#ffc62e');star(g,-32,-18,6*clamp(wv(t,1,.7)),'#ffc62e')}],
['꾸밈','천사 하트',2.2,(g,t,c)=>{const y=wv(t)*4;for(const m of[-1,1]){at(g,m*25,2+y,m*(.35+.12*wv(t,2)),m,1,()=>{E(g,8,-3,13,7,'#f4f6ff',-.4);g.strokeStyle='#b7bfe6';g.lineWidth=1;g.stroke();E(g,6,5,9,5,'#e6eaff',-.1);g.stroke()})}H(g,c,0,6+y,54);face(g,c,0,6+y,54,{eye:0});g.strokeStyle='#ffc62e';g.lineWidth=3.4;g.beginPath();g.ellipse(0,-34+y*1.3,15,5,0,0,TAU);g.stroke()}],
['꾸밈','화살 콕',1.8,(g,t,c)=>{const p=t<.3?ez(t/.3):1,o=t>.88?(1-t)/.12:1,s=t>.3&&t<.5?wv((t-.3)*5)*3:0;const x=-78*(1-p);const A=()=>{g.globalAlpha=o;ln(g,[[x-42,21],[x+36,-18]],'#8b5a34',3.2);g.fillStyle='#ffc62e';g.beginPath();g.moveTo(x+45,-22.5);g.lineTo(x+31,-21);g.lineTo(x+36,-11);g.fill();for(let i=0;i<3;i++)ln(g,[[x-42+i*5,21-i*2.5],[x-48+i*5,17-i*2.5]],'#ff6f9f',2.4)};g.save();g.save();A();g.restore();H(g,c,s,0,64);g.save();g.beginPath();g.rect(-50,2,38,48);g.rect(16,-50,40,50);g.clip();if(p==1)A();g.restore();g.restore()}],
['꾸밈','깨졌다 붙기',2.4,(g,t,c)=>{const p=t<.25?0:t<.45?ez((t-.25)/.2):t<.7?1:1-ez((t-.7)/.3),Z=[[0,-40],[-6,-20],[7,-8],[-6,8],[5,20],[0,50]];for(const m of[-1,1]){g.save();g.translate(m*p*8,p*3);g.rotate(m*p*.17);g.beginPath();g.moveTo(m*60,-60);g.lineTo(0,-60);Z.forEach(q=>g.lineTo(...q));g.lineTo(m*60,60);g.clip();H(g,c,0,0,76);g.restore()}if(p>.02&&p<.3)ln(g,Z.slice(1,5),'#fff',1.6)}],
['꾸밈','리본 하트',1.6,(g,t,c)=>{const k=1+.05*wv(t),R=c.id=='red'||c.id=='hot'?'#ffd447':'#ff5d86',R2=c.id=='red'||c.id=='hot'?'#e0a400':'#d32f60';H(g,c,0,4,76*k);inH(g,0,4,76*k,()=>{g.fillStyle=R;g.fillRect(-.055,-.6,.11,1.2)});g.save();g.translate(0,-20*k);g.rotate(wv(t)*.06);for(const m of[-1,1]){g.fillStyle=R2;g.beginPath();g.moveTo(0,0);g.lineTo(m*14,17+wv(t)*2);g.lineTo(m*5,17);g.fill();g.fillStyle=R;g.beginPath();g.moveTo(0,0);g.bezierCurveTo(m*8,-19,m*27,-15,m*23,0);g.bezierCurveTo(m*25,11,m*8,9,0,0);g.fill()}C(g,0,0,5,R2);g.restore()}],
['꾸밈','편지 하트',2.4,(g,t,c)=>{const p=t<.35?ez(t/.35):t<.75?1:1-ez((t-.75)/.25);g.fillStyle=mix(c.b,c.d,.6);g.beginPath();g.moveTo(-36,4);g.lineTo(0,4-26*(p*2-1));g.lineTo(36,4);g.fill();H(g,c,0,16-32*p,18+20*p,wv(t,2)*.08*p);g.fillStyle=mix(c.a,'#ffffff',.55);g.beginPath();g.moveTo(-36,4);g.lineTo(0,26);g.lineTo(36,4);g.lineTo(36,42);g.lineTo(-36,42);g.fill();ln(g,[[-36,42],[-36,4],[0,26],[36,4],[36,42],[-36,42]],c.id=='white'?'#b9bcd6':c.b,2);if(p<.5){g.fillStyle=mix(c.a,c.b,.35);g.beginPath();g.moveTo(-36,4);g.lineTo(0,4+26*(1-p*2));g.lineTo(36,4);g.fill()}}],
['꾸밈','불타는 하트',.9,(g,t,c)=>{const F=(s,col,o)=>{g.fillStyle=col;g.beginPath();g.moveTo(-33*s,12);for(let i=0;i<=6;i++){const x=(-30+i*10)*s,h=(i%2?26:40)+6*wv(t,1,i*.27+o)+(i==3?6:0);g.quadraticCurveTo(x-7*s,12-h*.4,x,12-h*s-4)}g.quadraticCurveTo(38*s,0,33*s,12);g.bezierCurveTo(30*s,46,-30*s,46,-33*s,12);g.fill()};F(1.08,'#ff6a1a',0);F(.88,'#ffb01f',.4);H(g,c,0,13,48+2*wv(t))}],
['꾸밈','산타 하트',1.8,(g,t,c)=>{const r=wv(t)*.08;g.save();g.rotate(r);H(g,c,0,10,68);face(g,c,0,12,68,{eye:t>.8&&t<.9?0:1});g.fillStyle=c.id=='red'?'#2f9e52':'#e0313c';g.beginPath();g.moveTo(-23,-17);g.quadraticCurveTo(-8,-48,17+wv(t)*3,-38);g.quadraticCurveTo(14,-28,23,-17);g.fill();g.strokeStyle='#fff';g.lineWidth=9;g.lineCap='round';g.beginPath();g.moveTo(-23,-16);g.lineTo(23,-16);g.stroke();g.strokeStyle='#d5daee';g.lineWidth=1;g.beginPath();g.moveTo(-23,-11.5);g.lineTo(23,-11.5);g.stroke();C(g,19+wv(t)*4,-37+wv(t,1,.2),6,'#e8ebf8');C(g,18+wv(t)*4,-38+wv(t,1,.2),4.8,'#fff');g.restore()}],
['꾸밈','눈 오는 하트',2.6,(g,t,c)=>{H(g,c,0,4,72);inH(g,0,4,72,()=>{g.fillStyle='rgba(255,255,255,.95)';g.beginPath();g.moveTo(-.55,-.55);g.lineTo(-.55,-.22);[-.42,-.3,-.16,-.02,.12,.26,.4,.55].forEach((x,i)=>g.quadraticCurveTo(x-.07,i%2?-.32:-.12,x,-.25));g.lineTo(.55,-.55);g.fill()});L(g,'#c9d3ee',1.2,0,4,72,0,.8);for(let i=0;i<10;i++){const p=fr(t+rnd(i+1)),x=(rnd(i+30)-.5)*92+wv(p,1,i)*4;C(g,x,-50+100*p,2.4,'#aebfe8');C(g,x,-50+100*p,1.7,'#fff')}}],
['꾸밈','막대사탕',1.6,(g,t,c)=>{g.save();g.translate(0,48);g.rotate(wv(t)*.13);ln(g,[[0,0],[0,-46]],'#d8dbea',4.4);ln(g,[[-1,0],[-1,-46]],'#fff',1.6);H(g,c,0,-60,58,0,{flat:1});inH(g,0,-60,58,()=>{g.strokeStyle=c.id=='white'?'#ff9dbb':'rgba(255,255,255,.7)';g.lineWidth=.07;g.beginPath();for(let i=0;i<60;i++){const a=i*.28+t*TAU;g.lineTo(cos(a)*i*.0095,-.07+sin(a)*i*.0095)}g.stroke()});g.restore()}],
['꾸밈','로켓 하트',1.2,(g,t,c)=>{g.save();g.rotate(.5);const y=wv(t,2)*1.5;for(let i=0;i<4;i++){const p=fr(t*2+i/4);C(g,wv(i*.3+p)*3,24+p*26,(8-p*6),`rgba(${255},${Math.round(170-p*90)},40,${1-p})`)}H(g,sub(c,3),-15,16+y,20,.5);H(g,sub(c,3),15,16+y,20,-.5);H(g,c,0,-5+y,60,Math.PI);C(g,0,-7+y,9.5,'#fff');C(g,0,-7+y,7,'#8fd4ff');C(g,-2.4,-9.4+y,2,'#fff');g.restore()}],
['꾸밈','하트 우산',2,(g,t,c)=>{const y=wv(t)*2;ln(g,[[0,-10+y],[0,34+y]],'#8b5a34',3);arc(g,5,34+y,5,0,Math.PI,'#8b5a34',3);H(g,c,0,-8+y,62);for(let i=0;i<9;i++){const p=fr(t*2+rnd(i)),x=-46+i*11.5,m=Math.abs(x)<30?.12:1;if(p<m)ln(g,[[x,-50+100*p],[x-1.5,-43+100*p]],'#6fb8f5',2.2)}}]
];
const CATS=['두근','둥실','반짝','여럿','그리기','표정','꾸밈'];
/* text가 있으면 하트 아래에 글자를 넣음 */
function draw(g,W,di,c,t,o={}){g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,W);if(o.bg){g.fillStyle=o.bg;g.fillRect(0,0,W,W)}const k=W/100,tx=o.text;g.save();g.setTransform(k,0,0,k,W/2,W/2);if(tx){g.translate(0,-10);g.scale(.8,.8)}D[di][3](g,((t%1)+1)%1,c);g.restore();
 if(tx){g.save();g.setTransform(k,0,0,k,W/2,W*.91);g.textAlign='center';let f=16;g.font=`700 ${f}px Pretendard,"Malgun Gothic",sans-serif`;const w=g.measureText(tx).width;if(w>90){f*=90/w;g.font=`700 ${f}px Pretendard,"Malgun Gothic",sans-serif`}g.lineJoin='round';g.lineWidth=4;g.strokeStyle='#fff';g.strokeText(tx,0,0);g.fillStyle=c.id=='white'?'#6b7096':c.d;g.fillText(tx,0,0);g.restore()}}
/* GIF 만들기: 전체 장면 공통 255색 + 투명 1색 */
function gif(frames,W,cs,opaque){const cnt=new Map(),N=W*W;for(const f of frames)for(let i=0;i<N*4;i+=8){if(f[i+3]<110&&!opaque)continue;const k=f[i]>>3<<10|f[i+1]>>3<<5|f[i+2]>>3;cnt.set(k,(cnt.get(k)||0)+1)}
 let box=[[...cnt].map(([k,n])=>[(k>>10)*8+4,(k>>5&31)*8+4,(k&31)*8+4,n])];const info=b=>{let m=0,ax=0,s=0;for(let a=0;a<3;a++){let lo=255,hi=0;for(const p of b){if(p[a]<lo)lo=p[a];if(p[a]>hi)hi=p[a]}if(hi-lo>m){m=hi-lo;ax=a}}for(const p of b)s+=p[3];return{b,ax,v:b.length>1?m*Math.sqrt(s):0}};box=box.map(info);
 while(box.length<255){let j=0;box.forEach((b,i)=>{if(b.v>box[j].v)j=i});const x=box[j];if(!x||!x.v)break;x.b.sort((p,q)=>p[x.ax]-q[x.ax]);const s=x.b.reduce((a,p)=>a+p[3],0)/2;let a=0,i=0;while(i<x.b.length-1&&(a+=x.b[i][3])<s)i++;i=clamp(i,1,x.b.length-1);box.splice(j,1,info(x.b.slice(0,i)),info(x.b.slice(i)))}
 const pal=box.filter(x=>x.b.length).map(({b})=>{let n=0,r=[0,0,0];for(const p of b){n+=p[3];for(let a=0;a<3;a++)r[a]+=p[a]*p[3]}r=r.map(v=>Math.round(v/n));return r.every(v=>v>=250)?[255,255,255]:r});const lut=new Int16Array(32768).fill(-1);
 const near=k=>{if(lut[k]>=0)return lut[k];const r=(k>>10)*8+4,g=(k>>5&31)*8+4,b=(k&31)*8+4;let m=1e9,j=0;pal.forEach((p,i)=>{const e=(p[0]-r)**2*2+(p[1]-g)**2*4+(p[2]-b)**2*3;if(e<m){m=e;j=i}});return lut[k]=j+1};
 let buf=new Uint8Array(1<<18),n=0;const put=v=>{if(n==buf.length){const q=new Uint8Array(n*2);q.set(buf);buf=q}buf[n++]=v},w2=v=>{put(v&255);put(v>>8)},str=s=>{for(const ch of s)put(ch.charCodeAt(0))};
 str('GIF89a');w2(W);w2(W);put(0xF7);put(0);put(0);for(let i=0;i<256;i++){const p=i?pal[i-1]||[0,0,0]:[255,255,255];p.forEach(v=>put(clamp(v,0,255)))}put(0x21);put(0xFF);put(11);str('NETSCAPE2.0');put(3);put(1);w2(0);put(0);
 for(const f of frames){put(0x21);put(0xF9);put(4);put(opaque?4:9);w2(cs);put(0);put(0);put(0x2C);w2(0);w2(0);w2(W);w2(W);put(0);put(8);
  let blk=n;put(0);let bits=0,nb=0,size=9,next=258;const by=v=>{put(v);if(++buf[blk]==255){blk=n;put(0)}},code=c=>{bits|=c<<nb;nb+=size;while(nb>=8){by(bits&255);bits>>>=8;nb-=8}};let tab=new Map();code(256);let pre=-1;
  for(let i=0;i<N;i++){const a=f[i*4+3],q=!opaque&&a<110?0:near(f[i*4]>>3<<10|f[i*4+1]>>3<<5|f[i*4+2]>>3);if(pre<0){pre=q;continue}const k=pre<<8|q,h=tab.get(k);if(h!==undefined){pre=h;continue}code(pre);if(next<4096){tab.set(k,next++);if(next>(1<<size)&&size<12)size++}else{code(256);tab=new Map();next=258;size=9}pre=q}
  code(pre);code(257);if(nb)by(bits&255);if(buf[blk])put(0);}
 put(0x3B);return buf.slice(0,n)}
function makeGif(di,c,o={}){const W=o.size||240,sec=D[di][2]/(o.speed||1),n=clamp(Math.round(sec*(W>300?12:15)),8,36),cs=Math.max(4,Math.round(sec*100/n)),cv=document.createElement('canvas');cv.width=cv.height=W;const g=cv.getContext('2d',{willReadFrequently:true}),F=[];for(let i=0;i<n;i++){draw(g,W,di,c,i/n,o);F.push(g.getImageData(0,0,W,W).data)}return gif(F,W,cs,!!o.bg)}


const $=i=>document.getElementById('hz-'+i)||document.querySelector('.hz-in-'+i),T0=performance.now(),dlg=$('dlg');let cat='전체',col='',stop=matchMedia('(prefers-reduced-motion:reduce)').matches,list=[],lim=48,cur=null,tm;
const set={size:240,speed:1,bg:''};
const say=t=>{const m=$('msg');(dlg.open?dlg:document.body).append(m);m.textContent=t;m.hidden=false;clearTimeout(tm);tm=setTimeout(()=>m.hidden=true,2600)};
const mk=(t,cl,txt,f)=>{const b=document.createElement(t);b.className=cl;if(t=='button')b.type='button';b.textContent=txt;if(f)b.onclick=f;return b};
const swbg=c=>c.id=='rain'?'conic-gradient(#f0323c,#ff9020,#ffd02b,#35b85a,#2f73f0,#8a48ea,#f0323c)':`linear-gradient(135deg,${c.a},${c.b} 55%,${c.d})`;
const keep=(box,f)=>{const i=[...box.children].indexOf(document.activeElement);f();if(i>=0)box.children[i]?.focus()};
function sw(box,get,on){keep(box,()=>sw0(box,get,on))}
function sw0(box,get,on){box.replaceChildren(...PAL.map(c=>{const b=mk('button','hz-sw','',()=>on(c));b.style.background=swbg(c);b.title=c.n;b.setAttribute('aria-label',c.n);b.setAttribute('aria-pressed',get()==c.id);return b}))}
function chips(box,a,get,on){keep(box,()=>chips0(box,a,get,on))}
function chips0(box,a,get,on){box.replaceChildren(...a.map(([v,t])=>{const b=mk('button','hz-ch',t,()=>{on(v);chips(box,a,get,on)});b.setAttribute('aria-pressed',get()===v);return b}))}
const vis=new Set(),io=new IntersectionObserver(es=>es.forEach(e=>{const c=e.target;if(e.isIntersecting){c.width=c.height=Math.min(184,Math.round(92*(devicePixelRatio||1)));vis.add(c);paint(c,stop?.62:now(c.h))}else{vis.delete(c);c.width=c.height=1}}),{rootMargin:'80px'});
const now=h=>(performance.now()-T0)/1000/D[h.i][2]+h.i*.13;
const paint=(c,t)=>draw(c.x??=c.getContext('2d'),c.width,c.h.i,c.h.c,t);
const ALIAS={'빨간':'red','빨강색':'red','붉은':'red','핑크':'pink','분홍색':'pink','핫핑크':'hot','주황색':'orange','노란':'yellow','노랑색':'yellow','초록색':'green','녹색':'green','하늘색':'sky','파란':'blue','파랑색':'blue','보라색':'purple','연보라':'lav','갈색':'brown','검은':'black','검정색':'black','까만':'black','흰':'white','하얀':'white','흰색':'white','무지개색':'rain'};
const colOf=w=>ALIAS[w]||PAL.find(c=>c.n==w)?.id;
function render(){let c1=col;const ws=$('q').value.trim().split(/\s+/).filter(w=>w&&w!='하트').filter(w=>{const c=colOf(w);if(c)c1=c;return!c}).map(w=>w.replace(/하트$/,'')||w);
 const sel=c1||'';[...$('col').children].forEach((b,i)=>b.setAttribute('aria-pressed',i?PAL[i-1].id==sel:!sel));
 list=[];const ids=D.map((d,i)=>i).filter(i=>(cat=='전체'||D[i][0]==cat)&&ws.every(w=>(D[i][1]+' '+D[i][0]).replace(/\s/g,'').includes(w)));
 if(c1){const c=PAL.find(c=>c.id==c1);ids.forEach(i=>list.push({i,c}))}else for(let k=0;k<16;k++)for(const i of ids)list.push({i,c:PAL[(i*5+k)%16]});
 io.disconnect();vis.clear();const f=document.createDocumentFragment();list.slice(0,lim).forEach((h,j)=>{const b=mk('button','hz-h',''),c=document.createElement('canvas');c.width=c.height=1;c.h=h;b.append(c,D[h.i][1]);b.setAttribute('aria-label',D[h.i][1]+' '+h.c.n);b.onclick=()=>open(j);f.append(b);io.observe(c)});$('grid').replaceChildren(f);$('more').hidden=list.length<=lim;$('more').textContent=`하트 더 보기 (${Math.min(lim,list.length)} / ${list.length.toLocaleString()})`;
 $('n').textContent=list.length?`움직이는 하트 ${list.length.toLocaleString()}개`:'찾는 하트가 없어요. 다른 이름으로 찾아보세요.'}
function cols(){keep($('col'),()=>{sw0($('col'),()=>col,c=>{col=col==c.id?'':c.id;lim=48;cols();render()});const a=mk('button','hz-ch','모든 색',()=>{col='';lim=48;cols();render()});a.setAttribute('aria-pressed',!col);$('col').prepend(a)})}
chips($('cat'),['전체',...CATS].map(x=>[x,x]),()=>cat,v=>{cat=v;lim=48;render()});cols();$('q').oninput=()=>{lim=48;render()};$('more').onclick=()=>{lim+=96;render()};
const lab=()=>$('stop').textContent=stop?'모두 움직이기':'모두 멈추기';lab();$('stop').onclick=()=>{stop=!stop;lab()};
const opt=()=>({text:$('dt').value.trim(),bg:set.bg,size:set.size,speed:set.speed});
function show(){$('dn').textContent=D[cur.i][1]+' · '+cur.c.n;sw($('dc'),()=>cur.c.id,c=>{cur.c=c;show()});reset()}
const reset=()=>{$('out').hidden=true;$('st').textContent='';$('pv').className='hz-pv'+(set.bg?' hz-w':'')};
function open(j){cur={...list[j],j};show();if(!dlg.open)dlg.showModal();dlg.scrollTop=0}
const step=d=>{const j=(cur.j+d+list.length)%list.length;cur={...list[j],j};show()};
$('pr').onclick=()=>step(-1);$('nx').onclick=()=>step(1);$('cl').onclick=()=>dlg.close();dlg.onclick=e=>{if(e.target==dlg)dlg.close()};$('dt').oninput=reset;
dlg.onkeydown=e=>{if(e.target==$('dt'))return;if(e.key=='ArrowLeft')step(-1);if(e.key=='ArrowRight')step(1)};
chips($('ds'),[[120,'작게'],[240,'보통'],[480,'크게']],()=>set.size,v=>{set.size=v;reset()});chips($('dv'),[[.6,'느리게'],[1,'보통'],[1.6,'빠르게']],()=>set.speed,v=>{set.speed=v;reset()});chips($('db'),[['','투명'],['#ffffff','흰색']],()=>set.bg,v=>{set.bg=v;reset()});
let last=0;(function loop(ts){requestAnimationFrame(loop);if(ts-last<30)return;last=ts;if(dlg.open){const s=(performance.now()-T0)/1000;draw($('pv').getContext('2d'),480,cur.i,cur.c,s/D[cur.i][2]*set.speed,opt())}else if(!stop)for(const c of vis)paint(c,now(c.h))})(0);
const name=x=>`${D[cur.i][1]}_${cur.c.n}.${x}`.replace(/ /g,'_'),kb=n=>n>1e6?(n/1e6).toFixed(1)+'MB':Math.round(n/1000)+'KB',b64=u=>{let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));return btoa(s)};
async function save(blob,fn){const url=()=>new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(blob)});
 const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=fn;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),9e3);
 $('out').src=await url();$('out').hidden=false;$('st').textContent=`${fn} · ${kb(blob.size)} · 파일이 안 받아졌으면 완성된 그림을 길게 누르거나 오른쪽 클릭해서 저장하세요.`;say('그림을 만들었어요')}
$('sv').onclick=()=>{$('sv').disabled=true;$('st').textContent='그림을 만들고 있어요…';setTimeout(async()=>{try{await save(new Blob([makeGif(cur.i,cur.c,opt())],{type:'image/gif'}),name('gif'))}catch{$('st').textContent='만들지 못했어요. 크기를 줄여 다시 해 보세요.'}$('sv').disabled=false},30)};
$('pn').onclick=()=>{const c=document.createElement('canvas');c.width=c.height=set.size;draw(c.getContext('2d'),set.size,cur.i,cur.c,.62,opt());c.toBlob(b=>save(b,name('png')))};
function put(t,h){let ok=false;const f=e=>{e.preventDefault();e.stopPropagation();e.clipboardData.setData('text/plain',t);if(h)e.clipboardData.setData('text/html',h);ok=true},a=document.createElement('textarea');a.value='x';a.style.cssText='position:fixed;top:0;opacity:0';(dlg.open?dlg:document.body).append(a);a.select();document.addEventListener('copy',f,true);try{ok=document.execCommand('copy')&&ok}catch{ok=false}document.removeEventListener('copy',f,true);a.remove();return ok}
$('cp').onclick=()=>{const u=makeGif(cur.i,cur.c,opt()),ok=put(' ',`<img src="data:image/gif;base64,${b64(u)}" width="${set.size}" height="${set.size}" alt="하트">`);say(ok?'복사했어요. 글 쓰는 칸에 붙여넣어 보세요':'복사가 막혔어요');$('st').textContent='붙여넣기가 안 되는 곳에서는 저장한 뒤 사진으로 넣어 주세요.'};
$('tx').addEventListener('click',async e=>{const b=e.target.closest('button');if(!b)return;const t=b.textContent;let ok=put(t);if(!ok)try{await navigator.clipboard.writeText(t);ok=true}catch{}say(ok?t+'  복사했어요':'복사가 막혔어요. 길게 눌러 복사해 주세요')});
render();

/* 탭: 움직이는 하트 · 글자 하트 · 전체 특수문자 */
const tabs=[...document.querySelectorAll('[data-hz]')];function tab(k){tabs.forEach(b=>b.setAttribute('aria-pressed',b.dataset.hz==k));for(const x of['move','text','all'])document.getElementById('hz-p-'+x).hidden=x!=k}
tabs.forEach(b=>b.onclick=()=>{tab(b.dataset.hz);try{history.replaceState(null,'','#'+b.dataset.hz)}catch{}});
const byHash=()=>{const h=location.hash.slice(1);if(['move','text','all'].includes(h))tab(h)};byHash();addEventListener('hashchange',byHash);

})();
