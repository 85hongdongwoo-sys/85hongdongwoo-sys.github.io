#!/usr/bin/env python3
"""룰렛·돌림판(/text/roulette.html) 보강 — 2027-01-02
경쟁(네이버 돌림판·wheelofnames·돌려돌려 돌림판) 대비 더한 것:
 바로 쓰는 목록(점심·벌칙·숫자·예/아니오·당번·이벤트 경품), 1~N 숫자 만들기, 섞기·중복 빼기,
 돌리는 시간(빠르게·보통·길게), 똑딱 소리·당첨 축하 효과, 전체 화면(발표·행사용), 스페이스바로 돌리기,
 항목별 확률 표, 여러 번 돌린 결과 통계, 목록 저장·불러오기, 공유 링크(받는 사람도 같은 돌림판).
검색어(네이버, 2027-01): 돌림판 240,300 / 룰렛돌리기 237,900 / 돌려돌려돌림판 7,580 / 랜덤룰렛 5,800 /
 룰렛돌림판 1,810 / 점심메뉴룰렛 420 / 이벤트돌림판 15 / 돌림판제작 50."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

SUBS = [
    ("}).filter(Boolean).slice(0,40);", "}).filter(Boolean).slice(0,100);"),
    ("c.font='700 '+(items.length>12?14:20)+'px", "c.font='700 '+(items.length>40?10:items.length>24?12:items.length>12?14:20)+'px"),
    ("c.fillStyle=COL[i%COL.length];", "var CC=RL.col||COL;c.fillStyle=CC[i%CC.length];"),
    ("(function(){var $=HL.$;var cv=$('#cv')", "(function(){var $=HL.$;window.RL=window.RL||{};var cv=$('#cv')"),
    ("$('#it').addEventListener('input',function(){if(!spinning){parse();draw()}});parse();draw();",
     "$('#it').addEventListener('input',function(){if(!spinning){parse();draw()}});parse();draw();RL.redraw=function(){if(!spinning){parse();draw()}};RL.busy=function(){return spinning};"),
    ("dur=4200;", "dur=(RL.dur||4200);RL.start&&RL.start();"),
    ("ang=start+delta*e;draw();", "ang=start+delta*e;draw();RL.tick&&RL.tick(ang,items);"),
    ("hist.unshift(x.t);", "hist.unshift(x.t);RL.end&&RL.end(x.t,items);"),
]

HTML = r'''
<div class="rx">
<style>
.rx{margin-top:14px;border-top:1px dashed #dfe3ee;padding-top:12px}
.rx-h{font-size:15px;font-weight:600;margin:12px 0 6px;color:#2b2f55}
.rx-chips{display:flex;gap:6px;flex-wrap:wrap}
.rx-chips button{border:1px solid #d7dbf0;background:#f7f8ff;border-radius:999px;padding:5px 11px;font-size:13.5px;color:#3a3f7a;cursor:pointer}
.rx-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.rx-row input[type=number]{width:80px}
.rx-row select{width:auto}
.rx-tbl{width:100%;border-collapse:collapse;font-size:13.5px}
.rx-tbl td{border-bottom:1px solid #eef0f6;padding:4px 6px}
.rx-tbl td:nth-child(2),.rx-tbl td:nth-child(3){text-align:right;white-space:nowrap;width:70px}
.rx-bar{height:6px;background:#e6e8f7;border-radius:3px;overflow:hidden;margin-top:3px}.rx-bar i{display:block;height:100%;background:#7f86e0}
.rx-saved{display:flex;gap:6px;flex-wrap:wrap}
.rx-saved span{display:inline-flex;align-items:center;border:1px solid #d7dbf0;border-radius:8px;background:#fff}
.rx-saved span button{border:0;background:none;padding:5px 8px;font-size:13.5px;color:#3a3f7a;cursor:pointer}
.rx-saved span button+button{color:#99a;padding-left:0}
#tool:fullscreen{background:#fff;overflow:auto;padding:24px}
#tool:fullscreen canvas#cv{max-width:min(80vh,90vw)!important}
#tool:fullscreen .rx{display:none}
#tool:fullscreen .grid.g2{grid-template-columns:1fr 2fr}
.rx-pop{position:fixed;left:50%;top:40%;transform:translate(-50%,-50%) scale(.6);background:#fff;border-radius:18px;box-shadow:0 12px 40px rgba(30,40,90,.25);padding:22px 34px;font-size:30px;font-weight:600;color:#2b2f55;z-index:9999;opacity:0;transition:.25s;pointer-events:none;text-align:center;max-width:86vw;word-break:keep-all}
.rx-pop small{display:block;font-size:14px;font-weight:400;color:#667;margin-bottom:4px}
.rx-pop.on{opacity:1;transform:translate(-50%,-50%) scale(1)}
#rxConf{position:fixed;inset:0;pointer-events:none;z-index:9998}
</style>
<div class="rx-h">바로 쓰는 목록</div>
<div class="rx-chips" id="rxPre"></div>
<div class="rx-h">숫자·정리</div>
<div class="rx-row"><input type="number" id="rxN1" value="1" aria-label="시작 숫자"> ~ <input type="number" id="rxN2" value="10" aria-label="끝 숫자"><button class="btn ghost sm" type="button" id="rxNum">숫자로 채우기</button><button class="btn ghost sm" type="button" id="rxShuf">순서 섞기</button><button class="btn ghost sm" type="button" id="rxDedup">같은 항목 빼기</button><button class="btn ghost sm" type="button" id="rxSort">가나다 정렬</button></div>
<div class="rx-h">돌리기 설정</div>
<div class="rx-row"><select id="rxDur" aria-label="돌리는 시간"><option value="2500">빠르게 (2.5초)</option><option value="4200" selected>보통 (4초)</option><option value="7000">길게 (7초)</option><option value="11000">아주 길게 (11초, 긴장감)</option></select>
<label class="chk"><input type="checkbox" id="rxSnd" checked>똑딱 소리</label><label class="chk"><input type="checkbox" id="rxFx" checked>당첨 축하</label>
<button class="btn ghost sm" type="button" id="rxFull">전체 화면</button></div>
<div class="rx-row" style="margin-top:8px"><select id="rxTheme" aria-label="색 테마"><option value="0">기본 색</option><option value="1">파스텔</option><option value="2">블루·바이올렛</option><option value="3">비비드</option><option value="4">흑백 (인쇄용)</option></select><span class="note">돌림판을 손가락(마우스)으로 잡아 휙 돌려도 돌아가요</span></div>
<p class="note">키보드 스페이스바로도 돌릴 수 있어요(글자 칸 밖에서).</p>
<div class="rx-h">항목별 확률 <span class="note" style="font-weight:400">— 비중(*숫자)에 따라 칸 넓이가 정해져요</span></div>
<table class="rx-tbl" id="rxProb"></table>
<div class="rx-h">돌린 결과 통계 <span class="note" style="font-weight:400" id="rxCnt"></span></div>
<table class="rx-tbl" id="rxStat"><tr><td>아직 돌리지 않았어요</td></tr></table>
<div class="btns" style="margin-top:6px"><button class="btn ghost sm" type="button" id="rxStatReset">통계 지우기</button><button class="btn ghost sm" type="button" id="rxCsv">결과 내보내기 (CSV)</button><button class="btn ghost sm" type="button" id="rxSim">1만 번 돌려 보기 (공정성 확인)</button></div>
<table class="rx-tbl" id="rxSimT" hidden></table>
<div class="rx-h">목록 저장·공유</div>
<div class="rx-row"><input id="rxName" placeholder="목록 이름 (예: 우리 반 발표 순서)" style="flex:1;min-width:160px"><button class="btn ghost sm" type="button" id="rxSave">저장</button><button class="btn sm" type="button" id="rxShare">공유 링크 복사</button></div>
<div class="rx-saved" id="rxSaved" style="margin-top:8px"></div>
</div>
'''

JS = r'''<canvas id="rxConf"></canvas><div class="rx-pop" id="rxPop"></div>
<script>
(function(){var $=HL.$,it=$('#it');if(!it||!window.RL)return;
var PRE={'점심 메뉴':'김치찌개\n돈가스\n짜장면\n초밥\n쌀국수\n제육볶음\n비빔밥\n칼국수\n햄버거\n샐러드*0.5','저녁 메뉴':'치킨\n피자\n족발\n삼겹살\n떡볶이\n마라탕\n회\n곱창','벌칙':'노래 한 곡\n애교 3초\n커피 사기\n팔굽혀펴기 10개\n다음 판 면제\n옆 사람 칭찬하기\n꽝','예 / 아니오':'예\n아니오','1~10':'1\n2\n3\n4\n5\n6\n7\n8\n9\n10','청소 당번':'1모둠\n2모둠\n3모둠\n4모둠\n5모둠\n6모둠','이벤트 경품':'1등 상품권*1\n2등 커피 쿠폰*3\n3등 음료*6\n다음 기회에*10','주사위':'1\n2\n3\n4\n5\n6','가위바위보':'가위\n바위\n보','여행지':'제주\n부산\n강릉\n여수\n경주\n전주\n속초\n통영'};
$('#rxPre').innerHTML=Object.keys(PRE).map(function(k){return'<button type="button" data-k="'+k+'">'+k+'</button>'}).join('');
function set(v){it.value=v;RL.redraw();prob();HL.store.set('rl:it',v)}
$('#rxPre').onclick=function(e){var b=e.target.closest('button');if(b&&!RL.busy())set(PRE[b.dataset.k])};
$('#rxNum').onclick=function(){var a=parseInt($('#rxN1').value,10),b=parseInt($('#rxN2').value,10);if(isNaN(a)||isNaN(b))return;if(a>b){var t=a;a=b;b=t}if(b-a>99){HL.toast('돌림판에는 100칸까지 넣을 수 있어요');b=a+99}var L=[];for(var i=a;i<=b;i++)L.push(i);set(L.join('\n'))};
function lines(){return it.value.split('\n').map(function(l){return l.trim()}).filter(Boolean)}
$('#rxShuf').onclick=function(){var L=lines();for(var i=L.length-1;i>0;i--){var u=new Uint32Array(1);crypto.getRandomValues(u);var j=u[0]%(i+1),t=L[i];L[i]=L[j];L[j]=t}set(L.join('\n'))};
$('#rxDedup').onclick=function(){var s={},L=lines().filter(function(l){var k=l.replace(/\s*\*\s*[\d.]+$/,'');if(s[k])return false;s[k]=1;return true});set(L.join('\n'))};
/* 확률 */
function prob(){var L=lines().map(function(l){var m=l.match(/^(.*?)\s*\*\s*(\d+(?:\.\d+)?)$/);return m?[m[1],Math.max(0.05,+m[2])]:[l,1]}).slice(0,40),t=L.reduce(function(a,b){return a+b[1]},0);
 $('#rxProb').innerHTML=L.length?L.map(function(x){var p=x[1]/t*100;return'<tr><td>'+HL.esc(x[0])+'<div class="rx-bar"><i style="width:'+p.toFixed(1)+'%"></i></div></td><td>비중 '+x[1]+'</td><td>'+(p<1?p.toFixed(2):p.toFixed(1))+'%</td></tr>'}).join(''):'<tr><td>항목을 넣어 주세요</td></tr>'}
it.addEventListener('input',function(){prob();HL.store.set('rl:it',it.value)});
/* 설정 */
var O=HL.store.get('rl:opt',{});if(O.dur)$('#rxDur').value=O.dur;if(O.snd===false)$('#rxSnd').checked=false;if(O.fx===false)$('#rxFx').checked=false;
function opt(){RL.dur=+$('#rxDur').value;HL.store.set('rl:opt',{dur:$('#rxDur').value,snd:$('#rxSnd').checked,fx:$('#rxFx').checked})}
['rxDur','rxSnd','rxFx'].forEach(function(i){$('#'+i).addEventListener('change',opt)});opt();
/* 소리 */
var AC=null,last=-1;function beep(f,d,v){try{AC=AC||new (window.AudioContext||window.webkitAudioContext)();var o=AC.createOscillator(),g=AC.createGain();o.frequency.value=f;o.type='triangle';g.gain.value=v||.08;g.gain.exponentialRampToValueAtTime(0.0001,AC.currentTime+d);o.connect(g);g.connect(AC.destination);o.start();o.stop(AC.currentTime+d)}catch(e){}}
RL.start=function(){last=-1;if($('#rxSnd').checked)beep(1,0.01,0.0001)};
RL.tick=function(ang,items){if(!$('#rxSnd').checked||!items.length)return;var P=Math.PI*2,rel=(((-Math.PI/2-ang)%P)+P)%P,k=-1;for(var i=0;i<items.length;i++)if(rel>=items[i].a0&&rel<items[i].a1){k=i;break}if(k!==last){if(last!==-1)beep(880,0.04,0.06);last=k}};
/* 당첨 */
var ST=HL.store.get('rl:stat',{}),N=0;Object.keys(ST).forEach(function(k){N+=ST[k]});
function stat(){var K=Object.keys(ST).sort(function(a,b){return ST[b]-ST[a]});$('#rxCnt').textContent=N?'— 총 '+N+'번':'';
 $('#rxStat').innerHTML=K.length?K.map(function(k){var p=ST[k]/N*100;return'<tr><td>'+HL.esc(k)+'<div class="rx-bar"><i style="width:'+p.toFixed(1)+'%"></i></div></td><td>'+ST[k]+'번</td><td>'+p.toFixed(1)+'%</td></tr>'}).join(''):'<tr><td>아직 돌리지 않았어요</td></tr>'}
$('#rxStatReset').onclick=function(){ST={};N=0;HL.store.set('rl:stat',ST);stat()};
function conf(){var c=$('#rxConf'),x=c.getContext('2d');c.width=innerWidth;c.height=innerHeight;var P=[],C=['#5b6ee1','#8e6bd8','#3fb6c6','#f07c8e','#f2b134','#4cc38a'];for(var i=0;i<140;i++)P.push({x:innerWidth/2,y:innerHeight*0.42,vx:(Math.random()-.5)*14,vy:-Math.random()*13-3,r:Math.random()*6+3,c:C[i%6],a:Math.random()*6});
 var t0=performance.now();(function f(n){var t=(n-t0)/1000;x.clearRect(0,0,c.width,c.height);P.forEach(function(p){p.vy+=0.35;p.x+=p.vx;p.y+=p.vy;p.a+=.2;x.save();x.translate(p.x,p.y);x.rotate(p.a);x.fillStyle=p.c;x.globalAlpha=Math.max(0,1-t/2.2);x.fillRect(-p.r/2,-p.r/4,p.r,p.r/2);x.restore()});if(t<2.2)requestAnimationFrame(f);else x.clearRect(0,0,c.width,c.height)})(t0)}
RL.end=function(t){setTimeout(function(){prob();HL.store.set('rl:it',it.value)},1000);ST[t]=(ST[t]||0)+1;N++;HL.store.set('rl:stat',ST);stat();
 if($('#rxSnd').checked){beep(660,.12,.08);setTimeout(function(){beep(990,.25,.08)},120)}
 if($('#rxFx').checked){conf();var p=$('#rxPop');p.innerHTML='<small>결과</small>'+HL.esc(t);p.classList.add('on');setTimeout(function(){p.classList.remove('on')},1800)}
 if(document.fullscreenElement){var s=document.fullscreenElement.querySelector('.rx-pop');}};
/* 전체화면 */
$('#rxFull').onclick=function(){var el=$('#tool');if(document.fullscreenElement){document.exitFullscreen();return}if(el.requestFullscreen)el.requestFullscreen().then(function(){el.appendChild($('#rxPop'));el.appendChild($('#rxConf'))}).catch(function(){HL.toast('이 브라우저는 전체 화면을 지원하지 않아요')});else HL.toast('이 브라우저는 전체 화면을 지원하지 않아요')};
document.addEventListener('fullscreenchange',function(){if(!document.fullscreenElement){document.body.appendChild($('#rxPop'));document.body.appendChild($('#rxConf'));$('#rxFull').textContent='전체 화면'}else $('#rxFull').textContent='전체 화면 끝내기'});
/* 스페이스바 */
document.addEventListener('keydown',function(e){if(e.code!=='Space'||/INPUT|TEXTAREA|SELECT|BUTTON/.test((e.target.tagName||'')))return;e.preventDefault();$('#spin').click()});
/* 저장·공유 */
var SV=HL.store.get('rl:lists',[]);
function saved(){$('#rxSaved').innerHTML=SV.length?SV.map(function(s,i){return'<span><button type="button" data-i="'+i+'">'+HL.esc(s.n)+'</button><button type="button" data-d="'+i+'" aria-label="'+HL.esc(s.n)+' 지우기">✕</button></span>'}).join(''):'<p class="note" style="margin:0">저장한 목록이 없어요</p>'}
$('#rxSave').onclick=function(){var n=$('#rxName').value.trim()||('목록 '+(SV.length+1));SV=SV.filter(function(s){return s.n!==n});SV.unshift({n:n.slice(0,30),v:it.value});SV=SV.slice(0,20);HL.store.set('rl:lists',SV);saved();HL.toast('저장했어요')};
$('#rxSaved').onclick=function(e){var b=e.target.closest('button');if(!b)return;if(b.dataset.d!=null){SV.splice(+b.dataset.d,1);HL.store.set('rl:lists',SV);saved();return}var s=SV[+b.dataset.i];if(s&&!RL.busy()){set(s.v);$('#rxName').value=s.n}};
function b64(s){return btoa(unescape(encodeURIComponent(s))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')}
function unb64(s){s=s.replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';return decodeURIComponent(escape(atob(s)))}
$('#rxShare').onclick=function(){var u=location.origin+location.pathname+'#l='+b64(lines().join('\n'));HL.copy(u,'공유 링크를 복사했어요. 받은 사람도 같은 돌림판이 열려요')};
try{var h=location.hash.match(/#l=([\w-]+)/);if(h){var v=unb64(h[1]);if(v.trim())set(v.slice(0,3000))}else{var sv=HL.store.get('rl:it',null);if(sv&&sv.trim())set(sv)}}catch(e){}
/* 정렬·테마·드래그·내보내기·시뮬레이션 */
$('#rxSort').onclick=function(){var L=lines().sort(function(a,b){return a.localeCompare(b,'ko',{numeric:true})});set(L.join('\n'))};
var TH=[null,['#F8B4C4','#A7D8F5','#FFE29A','#B9E4C9','#D7C4F2','#FFD0A8','#A8E6E0','#F5C2E7'],['#4C5FD5','#7B61D9','#3E8ED0','#9C7BE0','#2F6FB8','#6C7CE8','#8A5CC7','#5A9BE6'],['#FF4D6D','#FFB703','#06D6A0','#118AB2','#8338EC','#FB5607','#3A86FF','#FF006E'],['#FFFFFF','#DDDDDD','#BBBBBB','#EEEEEE']];
function theme(){var v=+$('#rxTheme').value;RL.col=TH[v];O.th=v;HL.store.set('rl:opt',{dur:$('#rxDur').value,snd:$('#rxSnd').checked,fx:$('#rxFx').checked,th:v});RL.redraw()}
if(O.th)$('#rxTheme').value=O.th;$('#rxTheme').onchange=theme;if(O.th)theme();
(function(){var cv=$('#cv'),st=null;cv.style.touchAction='none';cv.style.cursor='grab';
 cv.addEventListener('pointerdown',function(e){if(RL.busy())return;st={x:e.clientX,y:e.clientY,t:performance.now()}});
 cv.addEventListener('pointerup',function(e){if(!st)return;var d=Math.hypot(e.clientX-st.x,e.clientY-st.y),t=performance.now()-st.t;st=null;if(d>30&&t<900)$('#spin').click()});
 cv.addEventListener('pointercancel',function(){st=null})})();
$('#rxCsv').onclick=function(){var K=Object.keys(ST);if(!K.length){HL.toast('아직 결과가 없어요');return}var rows=[['항목','나온 횟수','비율(%)']].concat(K.map(function(k){return[k,ST[k],(ST[k]/N*100).toFixed(1)]}));var csv='\ufeff'+rows.map(function(r){return r.map(function(x){x=String(x);return /[",\n]/.test(x)?'"'+x.replace(/"/g,'""')+'"':x}).join(',')}).join('\r\n');HL.download(new Blob([csv],{type:'text/csv'}),'돌림판결과_'+HL.stamp()+'.csv')};
$('#rxSim').onclick=function(){var L=lines().map(function(l){var m=l.match(/^(.*?)\s*\*\s*(\d+(?:\.\d+)?)$/);return m?[m[1],Math.max(0.05,+m[2])]:[l,1]}).slice(0,100),t=L.reduce(function(a,b){return a+b[1]},0);if(L.length<2)return;var C=L.map(function(){return 0}),n=10000,u=new Uint32Array(n);crypto.getRandomValues(u);
 for(var k=0;k<n;k++){var r=u[k]/4294967296*t;for(var i=0;i<L.length;i++){r-=L[i][1];if(r<0){C[i]++;break}}}
 var T=$('#rxSimT');T.hidden=false;T.innerHTML='<tr><td><b>1만 번 가상으로 돌린 결과</b></td><td>나온 횟수</td><td>기대 확률</td></tr>'+L.map(function(x,i){return'<tr><td>'+HL.esc(x[0])+'<div class="rx-bar"><i style="width:'+(C[i]/n*100).toFixed(1)+'%"></i></div></td><td>'+C[i].toLocaleString()+'번 ('+(C[i]/n*100).toFixed(1)+'%)</td><td>'+(x[1]/t*100).toFixed(1)+'%</td></tr>'}).join('')};
prob();stat();saved();
})();
</script>'''

BODY = [
('룰렛 돌리기, 30초 만에 시작하는 법',
 '<p>돌림판은 항목만 넣으면 바로 돌아가요. 칸에 한 줄에 하나씩 적으면 그만큼 칸이 생기고, 입력하는 동안 돌림판 모양이 실시간으로 바뀌어요. 적기 귀찮으면 ‘바로 쓰는 목록’에서 점심 메뉴, 벌칙, 숫자, 예/아니오, 청소 당번, 이벤트 경품 같은 목록을 한 번에 채울 수 있어요.</p>'
 '<ol><li>항목을 넣어요. 숫자 추첨이라면 ‘1 ~ 30 → 숫자로 채우기’처럼 범위만 넣으면 돼요.</li>'
 '<li>‘돌리기!’를 누르거나 키보드 스페이스바를 눌러요. 빠르게·보통·길게 중에서 돌아가는 시간을 고를 수 있어요.</li>'
 '<li>바늘이 멈춘 칸이 결과예요. 화면 가운데에 결과가 크게 뜨고, ‘지난 결과’에 최근 10번이 남아요.</li>'
 '<li>발표 순서처럼 한 번 뽑힌 항목을 빼야 하면 ‘당첨 항목은 빼고 다음 판’을 켜요. 뽑힌 칸이 자동으로 사라져요.</li></ol>'),
('돌림판 확률 — 칸 넓이를 다르게 하는 비중(*숫자)',
 '<p>항목 뒤에 <b>*숫자</b>를 붙이면 그 칸의 넓이(비중)가 바뀌어요. 아무것도 안 붙이면 비중 1이에요. 예를 들어 ‘1등 상품권*1’, ‘2등 커피 쿠폰*3’, ‘꽝*10’으로 적으면 전체 비중 14 가운데 1등은 약 7.1%, 꽝은 약 71.4% 확률이 돼요. ‘항목별 확률’ 표에 각 칸의 정확한 확률이 바로 나와서, 이벤트 돌림판을 만들 때 당첨 확률을 미리 확인할 수 있어요.</p>'
 '<p>결과는 칸 넓이에 비례하는 무작위로 정해지고, 브라우저의 암호학적 난수(crypto.getRandomValues)를 써서 흔한 Math.random보다 치우침이 적어요. 바늘이 칸 경계에 걸려 애매하게 멈추지 않도록 칸 안쪽(양 끝 15%를 뺀 곳)에서 멈추게 했어요.</p>'
 '<p>‘돌린 결과 통계’는 지금까지 나온 결과를 항목별로 세어 줘요. 같은 비중으로 100번쯤 돌려 보면 결과가 고르게 나오는 것을 직접 확인할 수 있어요. 통계는 이 기기에만 저장되고 ‘통계 지우기’로 초기화해요.</p>'),
('랜덤 룰렛 쓰임새 — 점심 메뉴부터 행사 추첨까지',
 '<ul><li><b>점심 메뉴 룰렛</b> — “아무거나”가 길어질 때 메뉴 후보를 넣고 한 번에 정해요. 어제 먹은 메뉴는 비중을 0.5로 줄이는 식으로 쓰면 재미있어요.</li>'
 '<li><b>발표·청소 순서</b> — 학생 이름이나 모둠을 넣고 ‘당첨 항목은 빼고’를 켜면 순서가 한 명씩 정해져요.</li>'
 '<li><b>벌칙·게임</b> — 모임에서 벌칙 돌림판, 가위바위보 대신 돌림판으로 정하기.</li>'
 '<li><b>이벤트 돌림판</b> — 매장·행사 경품 추첨. 비중으로 1등·2등·꽝 확률을 맞추고 ‘전체 화면’으로 띄우면 큰 모니터나 빔프로젝터에서 보기 좋아요. 종이 돌림판이나 대형 돌림판을 대여하기 전에 화면으로 먼저 써 보세요.</li>'
 '<li><b>숫자 추첨</b> — 1~100 숫자로 채워 번호 뽑기. 그보다 많으면 랜덤 뽑기 도구가 더 편해요.</li></ul>'),
('전체 화면·소리 — 행사에서 돌림판 띄우기',
 '<p>‘전체 화면’을 누르면 돌림판과 결과만 크게 나와서 교실 TV, 회의실 모니터, 행사장 스크린에 그대로 띄울 수 있어요. 휴대폰을 가로로 눕혀도 잘 보여요. 돌아가는 동안 칸을 지날 때마다 ‘똑딱’ 소리가 나고, 멈추면 축하 효과와 함께 결과가 가운데 크게 떠요. 조용한 곳에서는 ‘똑딱 소리’와 ‘당첨 축하’를 끄면 돼요.</p>'
 '<p>‘아주 길게(11초)’를 고르면 천천히 멈추면서 긴장감이 커져서 경품 추첨처럼 분위기를 띄울 때 좋아요. 스페이스바로 돌릴 수 있어서 진행자가 노트북 앞에 서서 버튼을 찾을 필요가 없어요.</p>'
 '<p>빔프로젝터로 띄울 때는 브라우저 확대(Ctrl + 마우스 휠)로 돌림판을 더 키울 수 있어요. 행사 전에 항목과 비중을 미리 넣어 ‘저장’해 두고, 현장에서는 목록 버튼만 눌러 바로 시작하면 진행이 매끄러워요. 인터넷이 약한 곳이라면 행사 전에 페이지를 한 번 열어 두세요. 한 번 열린 뒤에는 돌리는 데 인터넷이 필요 없어요.</p>'),
('1만 번 돌려 보기 — 정말 공정한지 직접 확인',
 '<p>‘1만 번 돌려 보기’를 누르면 지금 항목과 비중으로 돌림판을 가상으로 1만 번 돌린 결과를 바로 보여 줘요. 비중이 같은 항목은 거의 같은 횟수(예: 5칸이면 각 20% 안팎)가 나오고, 비중을 준 항목은 그 비율대로 나오는 것을 눈으로 확인할 수 있어요. 이벤트 전에 참가자들에게 “조작 없는 돌림판”임을 보여 줄 때 쓰면 좋아요. 실제 돌릴 때와 같은 암호학적 난수를 써서 계산해요.</p>'
 '<p>행사나 수업에서 여러 번 돌린 실제 결과는 ‘결과 내보내기(CSV)’로 엑셀 파일로 받아 기록으로 남길 수 있어요. 항목별 나온 횟수와 비율이 함께 저장돼요.</p>'),
('돌림판 꾸미기 — 색 테마와 손으로 돌리기',
 '<p>색 테마는 기본 색, 파스텔, 블루·바이올렛, 비비드, 흑백(인쇄용) 중에서 고를 수 있어요. 흑백은 돌림판 이미지를 저장해 종이로 뽑아 쓸 때 잉크를 아낄 수 있어요. 휴대폰에서는 돌림판을 손가락으로 잡고 휙 밀면 실제 원판처럼 돌아가고, PC에서는 마우스로 끌어 놓아도 돼요. 항목이 많아지면 글씨 크기가 자동으로 작아져서 100칸까지 넣을 수 있어요.</p>'),
('목록 저장과 공유 링크',
 '<p>자주 쓰는 목록은 이름을 붙여 ‘저장’해 두세요. 반 학생 명단, 회사 점심 후보, 모임 벌칙 같은 목록을 20개까지 저장해 두고 버튼 한 번으로 다시 불러와요. 저장은 이 기기 브라우저에만 돼요.</p>'
 '<p>‘공유 링크 복사’를 누르면 지금 항목이 담긴 주소가 복사돼요. 카카오톡 단톡방에 붙여 넣으면 받은 사람이 같은 돌림판을 열어 직접 돌려 볼 수 있어요. 항목은 주소 안(# 뒤)에만 들어 있어서 서버에 저장되지 않아요.</p>'),
('돌려돌려 돌림판, 다른 돌림판과 무엇이 다른가요',
 '<p>온라인 돌림판은 여러 가지가 있지만 광고가 화면을 가리거나, 항목 수가 적거나, 확률을 조정할 수 없는 경우가 많아요. 이 돌림판은 회원가입 없이 100칸까지, 비중으로 확률 조정, 확률 표와 결과 통계, 당첨 제외, 전체 화면, 소리, 저장·공유, 돌림판 이미지 저장(PNG)을 한 페이지에서 모두 할 수 있어요. 돌림판 그림을 PNG로 저장하면 단톡방 공지나 SNS에 올리기도 편해요.</p>'),
('공정하게 추첨하는 진행 팁',
 '<p>여러 사람 앞에서 돌림판으로 추첨할 때는 “미리 짠 것 아니냐”는 말이 나오지 않게 진행하는 것이 중요해요. 몇 가지만 지키면 훨씬 깔끔해요.</p>'
 '<ol><li><b>항목을 먼저 보여 주기</b> — 돌리기 전에 항목과 ‘항목별 확률’ 표를 화면에 띄워 모두가 확인하게 해요. 비중을 쓴 경우 왜 그렇게 정했는지 한마디 설명해요.</li>'
 '<li><b>돌리는 사람 바꾸기</b> — 진행자 대신 참가자 한 명이 스페이스바나 ‘돌리기!’를 누르게 하면 믿음이 커져요.</li>'
 '<li><b>결과 남기기</b> — ‘지난 결과’와 ‘돌린 결과 통계’를 화면에 그대로 두거나, 끝난 뒤 화면을 캡처해 단톡방에 올려요.</li>'
 '<li><b>재추첨 규칙 미리 정하기</b> — 자리에 없는 사람이 뽑히면 다시 돌릴지, ‘당첨 항목은 빼고’를 켤지 먼저 정해 두면 다툼이 없어요.</li></ol>'
 '<p>경품 추첨처럼 돈이나 상품이 걸린 행사라면, 당첨 확률과 경품 수를 공지에 함께 적어 두는 것이 좋아요. 확률 표를 캡처해 공지에 붙이면 간단해요.</p>'),
('교실·회사에서 돌림판 활용 아이디어',
 '<ul><li><b>발표 순서 정하기</b> — 학생 번호를 1~30 숫자로 채우고 ‘당첨 항목은 빼고’를 켜서 한 명씩 뽑아요. 이름을 넣으면 더 실감 나요.</li>'
 '<li><b>퀴즈 문제 고르기</b> — 단원명이나 문제 번호를 넣고 돌려서 나온 문제를 풀게 해요. 어려운 문제는 비중을 낮춰요.</li>'
 '<li><b>모둠 활동 역할 정하기</b> — 기록, 발표, 시간 관리, 자료 찾기 같은 역할을 돌림판으로 나눠요.</li>'
 '<li><b>회의 진행</b> — 오늘 먼저 말할 사람, 회식 메뉴, 당번 순서를 정할 때 빠르게 써요.</li>'
 '<li><b>칭찬 룰렛</b> — “옆 사람 칭찬하기”, “오늘 고마웠던 일 말하기”처럼 가벼운 활동을 넣으면 분위기가 부드러워져요.</li></ul>'
 '<p>같은 반이나 팀에서 자주 쓰는 목록은 이름을 붙여 저장해 두고, 공유 링크를 담임·팀장 단톡방에 올려 두면 누구나 같은 돌림판을 바로 열 수 있어요. 인터넷 창만 있으면 돼서 프로그램을 설치할 필요가 없어요.</p>'),
]

FAQ = [
('돌림판에 몇 칸까지 넣을 수 있어요?', '100칸까지 넣을 수 있어요. 칸이 많아질수록 글씨가 작아지니 항목 이름은 짧게 쓰는 게 보기 좋아요.'),
('특정 항목이 더 잘 나오게 할 수 있나요?', '항목 뒤에 *숫자를 붙이면 칸이 넓어져 그만큼 잘 나와요. 예: 치킨*2는 다른 항목보다 두 배 잘 나와요. 확률은 ‘항목별 확률’ 표에서 확인해요.'),
('결과가 조작되지 않았다는 걸 어떻게 믿어요?', '결과는 칸 넓이에 비례하는 암호학적 난수로 정해지고, 항목과 비중이 화면과 확률 표에 그대로 보여요. 통계로 여러 번 돌려 고르게 나오는지 직접 확인할 수도 있어요.'),
('한 번 나온 항목을 빼고 돌릴 수 있나요?', '‘당첨 항목은 빼고 다음 판’을 켜면 뽑힌 항목이 목록에서 자동으로 지워져요. 발표 순서나 상품 추첨에 써요.'),
('숫자 룰렛은 어떻게 만들어요?', '‘숫자·정리’에서 시작과 끝 숫자를 넣고 ‘숫자로 채우기’를 누르면 돼요. 한 번에 100개까지 만들어요.'),
('돌림판을 친구에게 보낼 수 있나요?', '‘공유 링크 복사’를 눌러 카톡 등에 붙여 넣으면 받은 사람도 같은 항목의 돌림판이 열려요.'),
('소리가 안 나요', '‘똑딱 소리’가 켜져 있는지 확인하고, 휴대폰이 무음 모드면 소리가 안 날 수 있어요. 아이폰은 옆면 무음 스위치를 확인해 주세요.'),
('전체 화면이 안 돼요', '일부 휴대폰 브라우저(특히 아이폰 사파리)는 페이지 일부를 전체 화면으로 띄우는 기능을 막아요. 그럴 땐 휴대폰을 가로로 눕히고 화면을 확대해 쓰세요.'),
('저장한 목록이 사라졌어요', '목록은 이 기기 브라우저에 저장돼서, 인터넷 기록(쿠키·사이트 데이터)을 지우거나 다른 브라우저로 열면 보이지 않아요. 중요한 목록은 공유 링크를 메모해 두세요.'),
('돌림판 이미지를 저장할 수 있나요?', '‘돌림판 이미지 저장’을 누르면 지금 모양 그대로 PNG 파일로 내려받아요.'),
('돌림판 결과를 기록으로 남길 수 있나요?', '‘돌린 결과 통계’에 항목별 횟수와 비율이 쌓이고, 결과 칸 아래 ‘지난 결과’에 최근 10번이 나와요. 화면을 캡처하거나 통계를 그대로 두고 보여 주면 기록으로 쓸 수 있어요.'),
('휴대폰에서도 잘 돌아가요?', '네, 휴대폰 브라우저에서 그대로 돌아가요. 홈 화면에 추가해 두면 앱처럼 바로 열 수 있고, 저장한 목록도 그대로 남아요.'),
('랜덤 룰렛과 사다리 타기는 뭐가 달라요?', '룰렛은 한 번에 한 개 결과를 뽑고, 사다리 타기는 참가자와 결과를 한꺼번에 짝지어요. 여러 사람에게 역할을 동시에 나누려면 사다리 타기나 팀 나누기 도구가 더 편해요.'),
('돌림판 칸 색은 바꿀 수 있나요?', '칸 색은 순서대로 정해진 12가지 색이 돌아가며 칠해져요. 같은 색이 붙지 않게 항목 순서를 바꾸고 싶으면 ‘순서 섞기’를 눌러 보세요.'),
('회원가입이나 설치가 필요한가요?', '아니요. 인터넷 창에서 바로 쓰는 무료 돌림판이라 가입·로그인·앱 설치 없이 항목만 넣으면 돼요. PC, 태블릿, 휴대폰 어디서나 같아요.'),
]

H2 = '돌림판·룰렛 돌리기 더 알아보기 — 확률·이벤트·전체 화면·공유'

if __name__ == '__main__':
    print(boost('text/roulette.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
