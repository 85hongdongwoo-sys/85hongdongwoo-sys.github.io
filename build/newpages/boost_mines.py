#!/usr/bin/env python3
"""지뢰찾기(/life/minesweeper.html) 보강 — 2027-01-02
경쟁 직접 확인: minesweeper.online(추측 없이 모드·대결·순위·통계·클래식/어두운 테마·극장 모드·전체 화면·패턴 가이드·효율),
 구글 지뢰찾기(쉬움·보통·어려움, 소리). 우리 기존: 3난이도+직접 정하기, 첫 칸 안전, 코드(숫자 눌러 주변 열기), 모바일 깃발 모드·길게 눌러 깃발, 키보드, 최고 기록.
+10%: 추측 없이(운 없이) 모드 — 논리만으로 풀리는 판만 만들기, 테마(기본·클래식 윈도우·어두운), 전체 화면,
 게임 통계(판 수·승률·연승·최고 기록 5개), 이긴 판 3BV·효율(3BV/초), 패턴 설명.
검색어(네이버, 2027-01): 지뢰찾기 66,000 (+ 지뢰찾기게임·지뢰찾기 하는법·구글 지뢰찾기 등)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

SOLVER = r"""
function place(safe){if(!window.MS_NGON)return place0(safe);var t=performance.now(),k=0;do{place0(safe);k++;if(solvable(safe))return}while(performance.now()-t<900);window.MS_NGFAIL=1}
function solvable(safe){var O=new Uint8Array(W*H),F=new Uint8Array(W*H),n=W*H,st=[safe];function op(i){var q=[i];while(q.length){var k=q.pop();if(O[k])continue;O[k]=1;if(!cnt[k])nb(k).forEach(function(j){if(!O[j])q.push(j)})}}op(safe);
 for(var it=0;it<400;it++){var ch=false,F2=[];for(var i=0;i<n;i++){if(!O[i]||!cnt[i])continue;var u=[],f=0;nb(i).forEach(function(j){if(F[j])f++;else if(!O[j])u.push(j)});if(!u.length)continue;var r=cnt[i]-f;if(r===0){u.forEach(function(j){if(mines[j])return;op(j)});ch=true}else if(r===u.length){u.forEach(function(j){F[j]=1});ch=true}else F2.push([u,r])}
  if(!ch){for(var a=0;a<F2.length&&!ch;a++)for(var b=0;b<F2.length;b++){if(a===b)continue;var A=F2[a],B=F2[b];if(A[0].length>=B[0].length)continue;if(!A[0].every(function(x){return B[0].indexOf(x)>=0}))continue;var rest=B[0].filter(function(x){return A[0].indexOf(x)<0}),dr=B[1]-A[1];if(dr===0){rest.forEach(function(j){if(!O[j])op(j)});ch=true;break}if(dr===rest.length){rest.forEach(function(j){F[j]=1});ch=true;break}}}
  var done=0;for(var z=0;z<n;z++)if(O[z])done++;if(done===n-N)return true;if(!ch)return false}return false}
function bv(){var seen=new Uint8Array(W*H),c=0;for(var i=0;i<W*H;i++){if(mines[i]||cnt[i]||seen[i])continue;c++;var q=[i];while(q.length){var k=q.pop();if(seen[k])continue;seen[k]=1;if(!cnt[k])nb(k).forEach(function(j){if(!seen[j]&&!mines[j])q.push(j)})}}for(var m=0;m<W*H;m++)if(!mines[m]&&!seen[m])c++;return c}
function place0(safe){"""

SUBS = [
    ("function place(safe){", SOLVER),
    ("function win(){over=true;clearInterval(T);", "function win(){over=true;clearInterval(T);try{window.MSX&&MSX.end(1,(Date.now()-t0)/1000,bv(),$('#lvl').value)}catch(_){}"),
    ("function lose(i){over=true;clearInterval(T);", "function lose(i){over=true;clearInterval(T);try{window.MSX&&MSX.end(0,(Date.now()-t0)/1000,0,$('#lvl').value)}catch(_){}"),
]

HTML = r'''
<div class="mx">
<style>
.mx{margin-top:14px;border-top:1px dashed #dfe3ee;padding-top:10px}
.mx-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.mx-row select{width:auto}
.mx-st{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:8px}
.mx-st div{background:#f6f7fc;border-radius:10px;padding:8px 10px;font-size:12.5px;color:#667}
.mx-st b{display:block;font-size:18px;font-weight:600;color:#2b2f55}
.mx-top{font-size:13.5px;color:#445;margin:6px 0 0}
#tool.ms-classic .ms-board{background:#808080;border:3px solid;border-color:#7b7b7b #fff #fff #7b7b7b;border-radius:0;gap:0;padding:0}
#tool.ms-classic .ms-board button{background:#c0c0c0;border-radius:0;border:3px solid;border-color:#fff #7b7b7b #7b7b7b #fff;font-family:"Courier New",monospace}
#tool.ms-classic .ms-board button.o{background:#c0c0c0;border:1px solid #7b7b7b}
#tool.ms-classic .ms-board button:hover{background:#c8c8c8}
#tool.ms-classic .n1{color:#0000ff!important}#tool.ms-classic .n2{color:#008000!important}#tool.ms-classic .n3{color:#ff0000!important}#tool.ms-classic .n4{color:#000080!important}#tool.ms-classic .n5{color:#800000!important}#tool.ms-classic .n6{color:#008080!important}
#tool.ms-dark .ms-board{background:#22263a}#tool.ms-dark .ms-board button{background:#4a5275;color:#e8eaf6}#tool.ms-dark .ms-board button:hover{background:#56608a}#tool.ms-dark .ms-board button.o{background:#2d3250}
#tool.ms-dark .n1{color:#7fb0ff!important}#tool.ms-dark .n2{color:#7ee0a8!important}#tool.ms-dark .n3{color:#ff8a8a!important}#tool.ms-dark .n4{color:#c6a8ff!important}#tool.ms-dark .n5{color:#ffb36b!important}#tool.ms-dark .n6{color:#6fe3e3!important}#tool.ms-dark .n8,#tool.ms-dark .n7{color:#ccc!important}
#tool:fullscreen{background:#fff;overflow:auto;padding:20px}#tool.ms-dark:fullscreen{background:#1a1d2e}
@media(max-width:560px){.mx-st{grid-template-columns:repeat(2,1fr)}}
</style>
<div class="mx-row"><label class="chk"><input type="checkbox" id="mxNg">추측 없이 모드 <span class="note">(논리로만 풀리는 판)</span></label>
<select id="mxTh" aria-label="테마"><option value="">기본 테마</option><option value="ms-classic">클래식 (윈도우)</option><option value="ms-dark">어두운 테마</option></select>
<button class="btn ghost sm" type="button" id="mxFull">전체 화면</button></div>
<p class="note" id="mxNgSt"></p>
<div class="mx-st" id="mxSt"></div>
<p class="mx-top" id="mxTop"></p>
<div class="btns" style="margin-top:6px"><button class="btn ghost sm" type="button" id="mxReset">통계 지우기</button></div>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$;if(!window.HLMines)return;var LN={b:'초급',i:'중급',e:'고급',c:'직접'};
var O=HL.store.get('mines:opt',{});$('#mxNg').checked=!!O.ng;window.MS_NGON=!!O.ng;$('#mxTh').value=O.th||'';
function th(){['ms-classic','ms-dark'].forEach(function(c){$('#tool').classList.toggle(c,$('#mxTh').value===c)})}th();
function save(){O.ng=$('#mxNg').checked;O.th=$('#mxTh').value;HL.store.set('mines:opt',O)}
$('#mxNg').onchange=function(){window.MS_NGON=this.checked;save();$('#mxNgSt').textContent=this.checked?'다음 판부터 찍지 않고 논리만으로 끝까지 풀 수 있는 판이 나와요. 고급은 판을 찾는 데 잠깐 걸릴 수 있어요.':'';$('#new').click()};
$('#mxTh').onchange=function(){th();save()};
$('#mxFull').onclick=function(){var el=$('#tool');if(document.fullscreenElement){document.exitFullscreen();return}if(el.requestFullscreen)el.requestFullscreen().catch(function(){});else HL.toast('이 브라우저는 전체 화면을 지원하지 않아요')};
document.addEventListener('fullscreenchange',function(){$('#mxFull').textContent=document.fullscreenElement?'전체 화면 끝내기':'전체 화면';setTimeout(function(){window.dispatchEvent(new Event('resize'))},100)});
var ST=HL.store.get('mines:stat',{});
function lv(){return $('#lvl').value}
function show(){var s=ST[lv()]||{p:0,w:0,cur:0,max:0,top:[]};var wr=s.p?Math.round(s.w/s.p*100):0;
 $('#mxSt').innerHTML='<div>'+LN[lv()]+' 판 수<b>'+s.p+'</b></div><div>이긴 판 (승률)<b>'+s.w+' ('+wr+'%)</b></div><div>지금 연승<b>'+s.cur+'</b></div><div>최다 연승<b>'+s.max+'</b></div>';
 $('#mxTop').innerHTML=s.top&&s.top.length?'최고 기록: '+s.top.map(function(t,i){return(i+1)+'위 <b>'+t.s+'초</b>'+(t.bv?' (3BV '+t.bv+')':'')+(t.ng?' 🧠':'')}).join(' · '):'이긴 판의 기록이 여기에 쌓여요. 🧠는 추측 없이 모드에서 깬 기록이에요.'}
window.MSX={end:function(won,sec,bv,l){var s=ST[l]||{p:0,w:0,cur:0,max:0,top:[]};s.p++;if(won){s.w++;s.cur++;s.max=Math.max(s.max,s.cur);var sc=Math.max(1,Math.round(sec));s.top=(s.top||[]).concat([{s:sc,bv:bv,ng:window.MS_NGON?1:0}]).sort(function(a,b){return a.s-b.s}).slice(0,5);
 setTimeout(function(){var m=$('#msg');if(m&&bv)m.textContent+=' · 3BV '+bv+' · 효율 '+(bv/Math.max(1,sec)).toFixed(2)+'/초'},30)}else s.cur=0;ST[l]=s;HL.store.set('mines:stat',ST);show()}};
$('#lvl').addEventListener('change',show);$('#mxReset').onclick=function(){if(!confirm('이 기기의 지뢰찾기 통계를 모두 지울까요?'))return;ST={};HL.store.set('mines:stat',ST);show()};
show();
})();
</script>'''

BODY = [
('지뢰찾기 하는 법 — 처음이라면 이것만',
 '<p>지뢰찾기는 판 어딘가에 숨은 지뢰를 밟지 않고, 지뢰가 없는 칸을 모두 여는 게임이에요. 칸을 열면 나오는 숫자는 <b>그 칸을 둘러싼 8칸 안에 있는 지뢰 수</b>예요. 숫자를 보고 지뢰 자리를 추리해 깃발(⚑)을 꽂고, 나머지 안전한 칸을 열어 나가면 돼요.</p>'
 '<ol><li>아무 칸이나 눌러 시작해요. 첫 칸과 그 주변은 항상 안전해서 넓게 열려요.</li>'
 '<li>‘1’ 옆에 닫힌 칸이 하나뿐이면 그 칸이 지뢰예요. 오른쪽 클릭(휴대폰은 길게 누르기 또는 ⚑ 깃발 모드)으로 깃발을 꽂아요.</li>'
 '<li>숫자만큼 깃발이 꽂힌 숫자 칸을 누르면 주변의 나머지 칸이 한꺼번에 열려요(코드·chording). 빠르게 푸는 핵심 기술이에요.</li>'
 '<li>지뢰가 아닌 칸을 모두 열면 이겨요. 걸린 시간이 기록되고, 이 난이도 최고 기록이면 따로 표시돼요.</li></ol>'),
('자주 나오는 패턴 — 1-2-1, 1-2-2-1, 모서리 1',
 '<ul><li><b>1-2-1</b> — 벽을 따라 1·2·1이 나란히 있으면 양쪽 1의 맞은편 칸이 지뢰이고, 가운데 2의 맞은편은 안전해요.</li>'
 '<li><b>1-2-2-1</b> — 가운데 두 2의 맞은편 칸이 지뢰이고, 양 끝 1의 맞은편은 안전해요.</li>'
 '<li><b>모서리 1</b> — 모서리에 있는 1 옆에 닫힌 칸이 하나만 남으면 그 칸이 지뢰예요.</li>'
 '<li><b>숫자 빼기</b> — 붙어 있는 두 숫자의 닫힌 칸이 겹치면, 큰 숫자에서 작은 숫자를 뺀 만큼의 지뢰가 겹치지 않는 칸에 있어요. 예를 들어 2와 1이 닫힌 칸 두 개를 같이 쓰면, 2 쪽의 남은 한 칸은 지뢰예요.</li></ul>'
 '<p>이 패턴들만 익혀도 초급·중급은 대부분 찍지 않고 풀 수 있어요. 더 어려운 판은 남은 지뢰 수(왼쪽 위 ⚑ 숫자)까지 따져 가며 풀어야 해요.</p>'),
('추측 없이 모드 — 운 없이 실력으로만',
 '<p>보통 지뢰찾기는 판에 따라 어느 순간 정보가 부족해서 ‘찍어야’ 하는 상황이 나와요. 잘하는 사람도 50:50에서 지면 억울하죠. ‘추측 없이 모드’를 켜면 판을 만들 때 컴퓨터가 먼저 논리만으로 풀어 보고, <b>끝까지 찍지 않고 풀리는 판만</b> 내 줘요. 숫자 규칙과 숫자 빼기만으로 반드시 답이 나오니, 패턴을 연습하거나 기록을 재기에 좋아요.</p>'
 '<p>고급(16×30, 지뢰 99)은 그런 판을 찾는 데 잠깐(1초 안팎) 걸릴 수 있고, 아주 드물게 시간 안에 못 찾으면 일반 판으로 시작해요. 추측 없이 모드에서 깬 기록은 최고 기록 옆에 🧠로 표시돼요.</p>'),
('기록·통계와 3BV 효율',
 '<p>이 기기에서 한 판이 끝날 때마다 난이도별 판 수, 이긴 판과 승률, 지금 연승, 최다 연승이 쌓이고, 빠른 기록 5개가 남아요. 이긴 판에는 <b>3BV</b>와 <b>효율(3BV/초)</b>도 함께 보여 줘요. 3BV는 그 판을 풀기 위해 최소한 눌러야 하는 클릭 수로, 빈칸 덩어리 하나와 빈칸에 붙지 않은 숫자 칸 하나를 각각 1로 세요. 같은 고급이라도 판마다 3BV가 달라서, 시간만 보는 것보다 효율을 보면 실력을 더 정확하게 비교할 수 있어요.</p>'),
('난이도별 공략 — 초급·중급·고급',
 '<p><b>초급(9×9, 지뢰 10개)</b>은 지뢰 비율이 약 12%로 낮아서 첫 클릭에 넓게 열리는 경우가 많아요. 숫자 1과 2 위주로 나오니 ‘닫힌 칸이 숫자만큼 남으면 모두 지뢰’, ‘숫자만큼 깃발이 있으면 나머지는 안전’ 두 규칙만으로 대부분 풀려요. 익숙해지면 깃발을 꽂지 않고 안전한 칸만 여는 ‘노플래그’ 방식으로 시간을 줄여 보세요.</p>'
 '<p><b>중급(16×16, 지뢰 40개)</b>은 지뢰 비율이 약 16%예요. 1-2-1, 1-2-2-1 같은 패턴이 자주 나오고, 벽과 모서리 쪽에서 막히는 경우가 많아요. 막히면 다른 쪽 빈칸 덩어리부터 풀어 정보를 늘리세요.</p>'
 '<p><b>고급(16×30, 지뢰 99개)</b>은 지뢰 비율이 약 21%라 숫자 3·4도 자주 나와요. 숫자 빼기(겹치는 칸 비교)를 적극적으로 써야 하고, 끝에 남은 지뢰 수를 세서 마지막 몇 칸을 확정하는 일이 많아요. 일반 모드에서는 어쩔 수 없이 찍어야 하는 순간이 생기는데, 그럴 때는 숫자 정보가 적은 칸(판 가운데 닫힌 칸)보다 확률이 낮은 칸을 고르는 게 유리해요. 찍기가 싫다면 ‘추측 없이 모드’를 켜세요.</p>'),
('찍어야 할 때 확률 높이는 요령',
 '<ul><li><b>남은 지뢰 비율 계산</b> — 왼쪽 위 ⚑ 숫자(남은 지뢰)를 남은 닫힌 칸 수로 나누면, 아무 정보 없는 칸의 지뢰 확률이 나와요. 숫자 옆 칸의 확률보다 낮으면 차라리 정보 없는 칸을 여는 게 나아요.</li>'
 '<li><b>50:50은 먼저</b> — 어차피 찍어야 하는 50:50 자리는 판 초반에 해결하는 게 시간 낭비가 적어요.</li>'
 '<li><b>정보가 많이 나오는 칸</b> — 같은 확률이면 열었을 때 주변이 많이 열릴 가능성이 큰 칸(벽에서 먼 칸)을 고르세요.</li>'
 '<li><b>모서리 칸</b> — 모서리는 이웃이 3칸뿐이라 0(빈칸)이 나올 확률이 상대적으로 높아, 판 초반에 막혔을 때 시도해 볼 만해요.</li></ul>'),
('자주 하는 실수',
 '<ol><li><b>깃발을 잘못 꽂고 코드(숫자 누르기)</b> — 깃발이 틀리면 주변이 한꺼번에 열리면서 지뢰를 밟아요. 확실할 때만 깃발을 꽂으세요.</li>'
 '<li><b>숫자를 잘못 세기</b> — 숫자는 대각선을 포함한 8칸 기준이에요. 벽 쪽 숫자는 이웃이 5칸, 모서리는 3칸뿐이라는 걸 잊기 쉬워요.</li>'
 '<li><b>휴대폰에서 실수로 열기</b> — 깃발을 꽂으려다 칸을 여는 일이 많아요. 휴대폰에서는 ⚑ 깃발 모드를 켜고 꽂은 뒤 다시 끄는 방식이 안전해요.</li>'
 '<li><b>서두르기</b> — 기록보다 정확도가 먼저예요. 효율(3BV/초)을 보면서 불필요한 클릭을 줄이는 연습을 하면 자연스럽게 빨라져요.</li></ol>'),
('기록 단축 연습법',
 '<p>기록을 줄이고 싶다면 무작정 빨리 누르기보다 순서를 바꾸는 게 효과적이에요. 첫째, <b>빈칸 덩어리부터</b> 여세요. 0인 칸을 누르면 한 번에 넓게 열려서 클릭 수가 크게 줄어요. 둘째, 깃발을 모두 꽂지 말고 <b>코드(숫자 누르기)가 필요한 자리에만</b> 꽂으세요. 필요 없는 깃발은 클릭 낭비예요. 셋째, 한 구역을 끝까지 풀고 옆으로 옮겨 가세요. 판 여기저기를 오가면 다시 숫자를 읽느라 시간이 들어요.</p>'
 '<p>연습은 ‘추측 없이 모드’의 중급으로 시작하는 걸 추천해요. 운 때문에 끊기지 않아서 같은 패턴을 반복해서 익힐 수 있어요. 한 판이 끝날 때마다 3BV와 효율을 확인하고, 효율이 1.0/초를 넘으면 고급에 도전해 보세요. 통계의 최다 연승은 정확도, 최고 기록은 속도를 보여 주니 두 숫자를 같이 올리는 게 목표예요.</p>'),
('지뢰찾기와 수학 — 왜 어렵게 느껴질까',
 '<p>지뢰찾기는 간단해 보여도 수학적으로는 꽤 어려운 문제로 알려져 있어요. 판이 커질수록 “이 칸이 안전한지 확실히 알 수 있는가”를 따지는 경우의 수가 폭발적으로 늘어나기 때문이에요. 실제로 사람이 푸는 방법은 숫자 하나하나의 조건을 맞춰 보고, 겹치는 조건끼리 비교하고, 끝에 남은 지뢰 수를 따지는 순서예요. 이 페이지의 ‘추측 없이 모드’도 같은 방식(숫자 규칙 + 겹치는 칸 비교)으로 판을 먼저 풀어 본 뒤, 끝까지 풀리는 판만 내 줘요.</p>'
 '<p>그래서 지뢰찾기는 논리적으로 생각하는 연습에 좋아요. 조건을 정리하고, 확실한 것부터 처리하고, 모르는 것은 확률로 판단하는 과정이 일상의 문제 해결과도 닮았어요.</p>'),
('수업·쉬는 시간에 지뢰찾기 활용',
 '<p>초등 고학년 이상이라면 지뢰찾기로 ‘조건에 맞는 경우 찾기’를 재미있게 연습할 수 있어요. 초급 판을 전체 화면으로 띄우고 “이 1 옆에 닫힌 칸이 하나뿐이면 어떻게 될까?”처럼 함께 추리해 보세요. 키보드만으로도 할 수 있어서(방향키·엔터·F) 마우스가 없는 환경이나 접근성이 필요한 경우에도 쓸 수 있어요. 게임 시간이 길어지지 않도록 타이머 도구와 함께 쓰는 것도 방법이에요.</p>'),
('지뢰찾기의 유래',
 '<p>지뢰찾기는 1980년대 컴퓨터 게임에서 시작해, 1990년대 초 윈도우에 기본 게임으로 들어가면서 전 세계에 널리 알려졌어요. 초급·중급·고급 세 난이도와 9×9·16×16·16×30 판 크기도 그때 자리 잡은 기준이에요. 마우스 왼쪽·오른쪽 클릭을 익히는 연습용으로도 쓰였고, 지금도 짧은 시간에 집중력과 논리력을 쓰는 퍼즐 게임으로 사랑받고 있어요. 이 페이지의 ‘클래식’ 테마는 그 시절 회색 입체 칸 모양을 따라 만들었어요.</p>'),
('테마·전체 화면·휴대폰에서 하기',
 '<p>테마는 기본, 옛날 윈도우 느낌의 <b>클래식</b>, 눈이 편한 <b>어두운 테마</b> 중에서 고를 수 있고 선택은 저장돼요. ‘전체 화면’을 누르면 판이 화면 가득 커져서 고급도 시원하게 할 수 있어요. 휴대폰에서는 칸을 길게 누르면 깃발이 꽂히고, 아래 ⚑ 버튼으로 ‘깃발 모드’를 켜면 한 번 누르기로 깃발을 꽂아요. 가로로 긴 고급 판은 휴대폰 화면에 맞게 자동으로 세로로 돌려서 보여 줘요.</p>'
 '<p>키보드로도 할 수 있어요. 방향키로 칸을 옮기고, 엔터나 스페이스로 열고, F 키로 깃발을 꽂아요.</p>'),
]

FAQ = [
('추측 없이 모드가 뭐예요?', '찍지 않고 논리만으로 끝까지 풀 수 있는 판만 만들어 주는 모드예요. 운 때문에 지는 일이 없어서 연습과 기록 재기에 좋아요.'),
('3BV는 뭐예요?', '그 판을 풀기 위해 최소한 필요한 클릭 수예요. 빈칸 덩어리 하나, 빈칸에 붙지 않은 숫자 칸 하나를 각각 1로 세요. 효율은 3BV를 걸린 초로 나눈 값이에요.'),
('첫 칸에서 지뢰를 밟을 수 있나요?', '아니요. 첫 칸과 그 주변 8칸에는 지뢰를 두지 않아서 첫 클릭은 항상 안전해요.'),
('숫자를 눌렀더니 주변이 한꺼번에 열렸어요', '숫자만큼 깃발이 꽂힌 숫자 칸을 누르면 나머지 주변 칸을 한 번에 여는 ‘코드’ 기능이에요. 깃발을 잘못 꽂았다면 지뢰를 밟을 수 있으니 조심하세요.'),
('구글 지뢰찾기와 뭐가 달라요?', '구글 검색의 지뢰찾기는 난이도 세 가지만 있지만, 여기서는 칸 수와 지뢰 수를 직접 정할 수 있고 추측 없이 모드, 테마, 통계, 3BV 효율까지 볼 수 있어요.'),
('통계는 어디에 저장돼요?', '이 기기 브라우저에만 저장돼요. 다른 기기나 브라우저에서는 따로 쌓이고, ‘통계 지우기’로 초기화할 수 있어요.'),
('지뢰찾기 게임 무료인가요?', '네, 설치나 가입 없이 인터넷 창에서 바로 무료로 할 수 있어요. 광고를 봐야 시작하는 단계도 없어요.'),
('판 크기를 마음대로 바꿀 수 있나요?', '난이도에서 ‘직접 정하기’를 고르면 가로 5~30칸, 세로 5~24칸, 지뢰 수를 정할 수 있어요.'),
('깃발은 어떻게 꽂아요?', 'PC는 오른쪽 클릭, 휴대폰은 칸을 길게 누르거나 ⚑ 깃발 모드를 켜고 누르면 돼요. 키보드는 F 키예요.'),
]

H2 = '지뢰찾기 더 알아보기 — 하는 법·패턴·추측 없이 모드·3BV'

if __name__ == '__main__':
    print(boost('life/minesweeper.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
