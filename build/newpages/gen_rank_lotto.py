# -*- coding: utf-8 -*-
"""홍라이프 도구 — 로또 번호 순위 (많이 나온 번호 · 오래 안 나온 번호 · 짝꿍 번호 · 내 번호 과거 성적)
/data/pub/rank/lotto.json 을 읽는다. 수집(시안 단계에서는 문서로만): 매주 토요일 추첨 뒤 회차별 당첨번호를 받아
번호별 출현 횟수(보너스 제외)·마지막 출현 회차·함께 나온 횟수를 브라우저에서 계산한다.
형식: {"updated":"YYYY-MM-DD","latest":1256,"freq":[45개],"freqFrom":1,"draws":[[회차,"날짜",[6개],보너스,"1등 1인 금액","1등 인원"],...],"drawsFrom":1230}
draws 가 1회부터 다 있으면 freq 는 draws 로 다시 센다. 시안은 draws 가 일부(1230~1256회)라 '최근' 표시만 그 범위로 한다."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G
G.DATE = '2026-12-27'

CSS = """<style>
.lt{--v:#6E56D8;--vd:#4B36A8;--vs:#F1EDFD;--vl:#DDD5FA;--tl:#1F9E95;--tls:#E4F6F3;--cr:#E0607E;--crs:#FDEBEF;--sk:#3D8FE0;--sks:#E8F2FD;--ib:#4F6FE0;--ink:#1E2340;--sub:#596081;--line:#E2E5F3;--bg:#F6F7FD;
 margin:0 0 18px;color:var(--ink);font-weight:400}
.lt,.lt *{box-sizing:border-box}
.lt b,.lt strong{font-weight:600}
.lt button,.lt input,.lt select{font-family:inherit;color:var(--ink)}
.lt-hero{border-radius:20px;padding:16px 14px 14px;background:linear-gradient(140deg,#5B45C9 0%,#6E56D8 45%,#3D8FE0 100%);color:#fff;position:relative;overflow:hidden}
.lt-hero:after{content:"";position:absolute;right:-40px;top:-40px;width:160px;height:160px;border-radius:50%;background:rgba(255,255,255,.08)}
.lt-hero small{display:block;font-size:12.5px;opacity:.9}
.lt-hero h3{margin:2px 0 10px;font-size:18px;font-weight:600;color:#fff;line-height:1.35}
.lt-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.lt-ball{width:36px;height:36px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:15px;font-weight:600;color:#fff;flex:none;box-shadow:inset 0 -3px 0 rgba(0,0,0,.12)}
.lt-ball.s{width:28px;height:28px;font-size:12.5px}
.lt-ball.c1{background:#6E56D8}.lt-ball.c2{background:#3D8FE0}.lt-ball.c3{background:#E0607E}.lt-ball.c4{background:#1F9E95}.lt-ball.c5{background:#4F6FE0}
.lt-hero .lt-ball{background:#fff;box-shadow:0 2px 6px rgba(20,20,80,.25)}.lt-hero .lt-ball.c1{color:#5B45C9}.lt-hero .lt-ball.c2{color:#2A7BD0}.lt-hero .lt-ball.c3{color:#D24A6B}.lt-hero .lt-ball.c4{color:#178A82}.lt-hero .lt-ball.c5{color:#3F5FD0}
.lt-plus{color:#fff;opacity:.85;font-size:16px;margin:0 2px}
.lt-meta{margin-top:10px;font-size:13px;opacity:.95;line-height:1.5}
.lt-nav{display:flex;gap:6px;align-items:center;margin-top:10px;flex-wrap:wrap}
.lt-nav button,.lt-nav input{border:0;border-radius:10px;background:rgba(255,255,255,.18);color:#fff;font-size:13px;padding:6px 10px;font-family:inherit}
.lt-nav input{width:84px;min-height:0!important;height:30px;padding:4px 8px!important;background:rgba(255,255,255,.92);color:#1E2340;margin:0}
.lt-nav .lt-cd{margin-left:auto;font-size:12.5px;opacity:.95;color:#fff}
.lt-prize{margin-top:12px;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden}
.lt-prize table{width:100%;border-collapse:collapse;font-size:13.5px}
.lt-prize th,.lt-prize td{padding:7px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
.lt-prize th{background:var(--vs);font-weight:600;text-align:center}
.lt-prize td:first-child{text-align:center;font-weight:600}
.lt-prize p{margin:0;padding:8px 10px;font-size:12.5px;color:var(--sub);line-height:1.6}
.lt-win textarea{width:100%;box-sizing:border-box;min-height:96px;border:1px solid var(--line);border-radius:12px;padding:10px;font-size:15px;font-family:inherit;line-height:1.6}
.lt-win .row2{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:8px 0}
.lt-win select{width:auto!important;flex:1 1 160px;max-width:230px;border:1px solid var(--line);border-radius:10px;padding:6px 8px;font-family:inherit;font-size:14px;margin:0}
.lt-wr{border:1px solid var(--line);border-radius:12px;padding:10px;margin-top:8px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.lt-wr .lt-rank{margin-left:auto}
.lt-shop{border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin-top:8px;font-size:13.5px;line-height:1.55}
.lt-shop b{font-weight:600}.lt-shop small{color:var(--sub)}
.lt-shop a{color:var(--vd);font-size:12.5px}
.lt-tag{display:inline-block;font-size:11.5px;padding:1px 7px;border-radius:999px;background:var(--tls);color:#178A82;margin-left:4px}
.lt-regs{display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:6px;margin:8px 0}
.lt-regs button{border:1px solid var(--line);background:#fff;border-radius:10px;padding:6px;font-size:13px;font-family:inherit;cursor:pointer}
.lt-regs button.on{background:var(--vs);border-color:var(--vl)}
.lt-find{width:100%;box-sizing:border-box;border:1px solid var(--line);border-radius:10px;padding:8px 10px;font-size:15px;margin:6px 0}
.lt-tabs{display:flex;flex-wrap:wrap;gap:4px;background:var(--vs);border-radius:14px;padding:4px;margin:12px 0 10px}
.lt-tabs::-webkit-scrollbar{display:none}
.lt-tabs button{flex:1 1 auto;border:0;background:none;border-radius:10px;padding:8px 10px;font-size:14px;color:var(--sub);cursor:pointer;white-space:nowrap}
.lt-tabs button[aria-selected=true]{background:#fff;color:var(--vd);box-shadow:0 1px 4px rgba(60,70,160,.15)}
.lt-pane{display:none;background:#fff;border:1px solid var(--line);border-radius:18px;padding:12px;box-shadow:0 2px 12px rgba(60,70,160,.05)}
.lt-pane.on{display:block}
.lt-opt{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:10px;font-size:13.5px;color:var(--sub)}
.lt-chip{border:1px solid var(--line);background:#fff;border-radius:999px;padding:5px 11px;font-size:13px;cursor:pointer;color:var(--sub)}
.lt-chip[aria-pressed=true]{border-color:var(--v);background:var(--vs);color:var(--vd)}
.lt-bars{display:grid;gap:5px}
.lt-bar{display:grid;grid-template-columns:30px 1fr 64px;gap:8px;align-items:center;font-size:13px}
.lt-bar i{display:block;height:12px;border-radius:6px;background:var(--vl);position:relative;overflow:hidden}
.lt-bar i u{position:absolute;left:0;top:0;bottom:0;border-radius:6px;background:linear-gradient(90deg,var(--v),var(--sk))}
.lt-bar.lo i u{background:linear-gradient(90deg,var(--tl),#7CC9C1)}
.lt-bar>span:last-child{text-align:right;color:var(--sub);white-space:nowrap}
.lt-note{font-size:12.5px;color:var(--sub);line-height:1.55;margin:10px 0 0;background:var(--bg);border-radius:10px;padding:8px 10px}
.lt-gaps{display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:6px}
.lt-gap{border:1px solid var(--line);border-radius:12px;padding:8px 6px;text-align:center;font-size:12.5px;color:var(--sub)}
.lt-gap .lt-ball{margin:0 auto 4px}
.lt-gap b{display:block;color:var(--ink);font-size:13.5px}
.lt-gap.hot{border-color:#F4C3CF;background:var(--crs)}
.lt-grid{display:grid;grid-template-columns:repeat(9,1fr);gap:5px}
.lt-grid button{aspect-ratio:1/1;border:1px solid var(--line);background:#fff;border-radius:50%;font-size:13px;cursor:pointer;padding:0;min-width:0;color:var(--ink)}
.lt-grid button.on{color:#fff;border-color:transparent}
.lt-grid button.on.c1{background:#6E56D8}.lt-grid button.on.c2{background:#3D8FE0}.lt-grid button.on.c3{background:#E0607E}.lt-grid button.on.c4{background:#1F9E95}.lt-grid button.on.c5{background:#4F6FE0}
.lt-pairs{display:grid;gap:6px;margin-top:10px}
.lt-pair{display:flex;align-items:center;gap:8px;border:1px solid var(--line);border-radius:12px;padding:7px 10px;font-size:13.5px}
.lt-pair em{font-style:normal;margin-left:auto;color:var(--vd);white-space:nowrap}
.lt-sel{display:flex;gap:6px;flex-wrap:wrap;min-height:38px;align-items:center;margin:8px 0}
.lt-sel .empty{color:var(--sub);font-size:13px}
.lt-btns{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.lt-btn{border:1px solid var(--vl);background:var(--vs);color:var(--vd);border-radius:10px;padding:7px 12px;font-size:13.5px;cursor:pointer}
.lt-btn.g{background:#fff;border-color:var(--line);color:var(--sub)}
.lt-res{margin-top:10px;display:grid;gap:6px}
.lt-hit{border:1px solid var(--line);border-radius:12px;padding:8px 10px;font-size:13px}
.lt-hit .top{display:flex;justify-content:space-between;gap:6px;margin-bottom:6px;color:var(--sub)}
.lt-hit .top b{color:var(--ink)}
.lt-rank{display:inline-block;border-radius:999px;padding:1px 8px;font-size:12px;background:var(--tls);color:#137a72}
.lt-rank.r1,.lt-rank.r2,.lt-rank.r3{background:var(--crs);color:#B23A58}
.lt-sum{display:grid;grid-template-columns:repeat(5,1fr);gap:4px;margin-top:8px}
.lt-sum div{background:var(--bg);border-radius:10px;padding:7px 2px;text-align:center;font-size:12px;color:var(--sub)}
.lt-sum b{display:block;font-size:16px;color:var(--ink)}
.lt-share{margin-top:12px;border-top:1px dashed var(--line);padding-top:10px}
.lt-share canvas{display:block;max-width:100%;height:auto;border-radius:14px;margin:8px auto 0;box-shadow:0 4px 18px rgba(60,70,160,.18)}
.lt-upd{font-size:12.5px;color:var(--sub);margin:8px 2px 0;text-align:right}
.lt-hist{max-height:420px;overflow:auto;border:1px solid var(--line);border-radius:12px}
.lt-hist table{width:100%;border-collapse:collapse;font-size:13px}
.lt-hist th,.lt-hist td{padding:7px 6px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
.lt-hist th{position:sticky;top:0;background:var(--vs);font-weight:600;color:var(--vd);font-size:12.5px}
.lt-hist .lt-row{flex-wrap:nowrap;gap:3px}
@media(min-width:700px){.lt-hero{padding:20px}.lt-hero h3{font-size:20px}.lt-ball{width:40px;height:40px;font-size:16px}.lt-pane{padding:16px}.lt-grid{grid-template-columns:repeat(15,1fr)}}
</style>"""

HTML = CSS + """
<section class="lt" id="tool" aria-label="로또 번호 순위">
 <div class="lt-hero"><div id="ltHero"><small>최근 추첨</small><h3>당첨번호를 불러오는 중…</h3></div>
  <div class="lt-nav"><button type="button" id="ltPrev">◀ 이전 회차</button><button type="button" id="ltNextB">다음 회차 ▶</button><input id="ltGo" inputmode="numeric" placeholder="회차 입력" aria-label="회차 입력"><span class="lt-cd" id="ltCd"></span></div></div>
 <div class="lt-prize" id="ltPrize"></div>
 <div class="lt-tabs" role="tablist">
  <button role="tab" aria-selected="true" data-t="win">당첨 확인</button>
  <button role="tab" aria-selected="false" data-t="shop">1등 당첨 판매점</button>
  <button role="tab" aria-selected="false" data-t="hot">많이 나온 번호</button>
  <button role="tab" aria-selected="false" data-t="gap">오래 안 나온 번호</button>
  <button role="tab" aria-selected="false" data-t="pair">짝꿍 번호</button>
  <button role="tab" aria-selected="false" data-t="mine">내 번호 확인</button>
  <button role="tab" aria-selected="false" data-t="hist">회차별 번호</button>
 </div>
 <div class="lt-pane on lt-win" data-p="win">
  <div class="lt-opt">산 번호를 한 줄에 한 게임씩 적어 주세요 (최대 10게임). 숫자 사이는 띄어쓰기나 쉼표로 나눠요.</div>
  <textarea id="ltWinIn" placeholder="예)&#10;3 11 19 24 32 45&#10;7, 14, 21, 28, 35, 42"></textarea>
  <div class="row2"><span>회차</span><select id="ltWinR" aria-label="확인할 회차"></select><button class="lt-btn" id="ltWinGo" type="button">당첨 확인</button><button class="lt-btn g" id="ltWinAuto" type="button">자동 5게임 예시</button></div>
  <div id="ltWinOut"></div>
  <p class="lt-note">용지의 A~E 게임을 그대로 옮겨 적으면 돼요. 확인은 이 화면 안에서만 하고 번호는 어디에도 보내지 않아요. 당첨금 지급 전에는 꼭 동행복권 공식 결과로 한 번 더 확인하세요.</p>
 </div>
 <div class="lt-pane" data-p="shop">
  <div class="lt-opt" id="ltShopHd">1등 당첨 판매점을 불러오는 중…</div>
  <div class="lt-chip-row"><button class="lt-chip" aria-pressed="true" data-sv="draw">회차별 1등 판매점</button> <button class="lt-chip" aria-pressed="false" data-sv="top">1등 많이 나온 곳 (명당)</button></div>
  <div class="lt-regs" id="ltRegs"></div>
  <input class="lt-find" id="ltShopQ" type="search" placeholder="동네·가게 이름으로 찾기 (예: 노원, 스파)">
  <div id="ltShops"></div>
  <p class="lt-note" id="ltShopNote"></p>
 </div>
 <div class="lt-pane" data-p="hot">
  <div class="lt-opt"><span>범위</span><button class="lt-chip" aria-pressed="true" data-r="all">전체 회차</button><button class="lt-chip" aria-pressed="false" data-r="recent">최근 회차</button>
   <span style="margin-left:auto">정렬</span><button class="lt-chip" aria-pressed="true" data-s="cnt">횟수순</button><button class="lt-chip" aria-pressed="false" data-s="num">번호순</button></div>
  <div class="lt-bars" id="ltBars"></div>
  <p class="lt-note" id="ltHotNote"></p>
 </div>
 <div class="lt-pane" data-p="gap">
  <div class="lt-gaps" id="ltGaps"></div>
  <p class="lt-note" id="ltGapNote"></p>
 </div>
 <div class="lt-pane" data-p="pair">
  <div class="lt-opt">번호 하나를 누르면 그 번호와 같은 회차에 함께 나온 번호를 많은 순서로 보여 줘요.</div>
  <div class="lt-grid" id="ltPairGrid"></div>
  <div class="lt-pairs" id="ltPairs"></div>
  <p class="lt-note" id="ltPairNote"></p>
 </div>
 <div class="lt-pane" data-p="mine">
  <div class="lt-opt">내가 자주 사는 번호 6개를 눌러 주세요. 지난 회차에 넣었다면 몇 등이었는지 바로 맞춰 봐요.</div>
  <div class="lt-grid" id="ltMyGrid"></div>
  <div class="lt-sel" id="ltSel"><span class="empty">아직 고른 번호가 없어요 (0/6)</span></div>
  <div class="lt-btns"><button class="lt-btn" id="ltCheck">과거 회차에 맞춰 보기</button><button class="lt-btn g" id="ltAuto">자동으로 6개</button><button class="lt-btn g" id="ltClear">지우기</button></div>
  <div class="lt-sum" id="ltSum" hidden></div>
  <div class="lt-res" id="ltRes"></div>
  <div class="lt-share" id="ltShare" hidden>
   <div class="lt-btns"><button class="lt-btn" data-ratio="story">9:16 카드 만들기</button><button class="lt-btn" data-ratio="sq">1:1 카드 만들기</button><a class="lt-btn g" id="ltDl" download="lotto-card.png" href="#" hidden>그림 저장</a></div>
   <canvas id="ltCard" width="1080" height="1920" hidden></canvas>
  </div>
 </div>
 <div class="lt-pane" data-p="hist">
  <input class="lt-find" id="ltHistQ" inputmode="numeric" placeholder="회차나 번호로 찾기 (예: 1200 또는 7)"><div class="lt-hist"><table><thead><tr><th>회차</th><th>추첨일</th><th>당첨번호 + 보너스</th><th>1등</th></tr></thead><tbody id="ltHist"></tbody></table></div>
 </div>
 <p class="lt-upd" id="ltUpd"></p>
</section>"""

JS = r"""
(function(){
var D=null,cur={r:'all',s:'cnt'},pick=[];
function $(s,r){return (r||document).querySelector(s)}
function $$(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))}
function cls(n){return n<=10?'c1':n<=20?'c2':n<=30?'c3':n<=40?'c4':'c5'}
function ball(n,s){return '<span class="lt-ball '+cls(n)+(s?' s':'')+'">'+n+'</span>'}
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function full(){return D.draws.length&&D.draws[0][0]===1}
function counts(list){var c=[];for(var i=0;i<46;i++)c[i]=0;list.forEach(function(d){d[2].forEach(function(n){c[n]++})});return c}
var SEL=null;function hero(){var d=SEL||D.draws[D.draws.length-1];
 $('#ltHero').innerHTML='<small>제'+d[0]+'회 · '+d[1]+' 추첨</small><h3>'+(d[0]===D.latest?'이번 주 당첨번호':'제'+d[0]+'회 당첨번호')+'</h3><div class="lt-row">'+d[2].map(function(n){return ball(n)}).join('')+'<span class="lt-plus">+</span>'+ball(d[3])+'</div>'+
 '<div class="lt-meta">1등 '+esc(d[5])+'명 · 1인당 '+esc(d[4])+(d[7]?' · 자동 '+d[7][0]+' · 수동 '+d[7][1]+' · 반자동 '+d[7][2]:'')+'</div>';prize(d)}
function hot(){var c,base,label;
 if(cur.r==='all'&&!full()){c=[0].concat(D.freq);base=D.latest;label='1회~'+D.latest+'회 전체'}
 else{var list=cur.r==='all'?D.draws:D.draws.slice(-27);c=counts(list);base=list.length;label=list[0][0]+'회~'+list[list.length-1][0]+'회 ('+base+'회)'}
 var arr=[];for(var n=1;n<=45;n++)arr.push([n,c[n]]);
 if(cur.s==='cnt')arr.sort(function(a,b){return b[1]-a[1]||a[0]-b[0]});
 var mx=Math.max.apply(null,arr.map(function(a){return a[1]}))||1,exp=base*6/45;
 $('#ltBars').innerHTML=arr.map(function(a,i){var lo=a[1]<exp;return '<div class="lt-bar'+(lo?' lo':'')+'">'+ball(a[0],1)+'<i><u style="width:'+(a[1]/mx*100).toFixed(1)+'%"></u></i><span>'+a[1]+'회</span></div>'}).join('');
 $('#ltHotNote').innerHTML='기준: '+label+', 보너스 번호 제외. 번호 하나가 한 회에 뽑힐 확률은 6/45(13.3%)라, '+base+'회면 번호마다 평균 <b>'+exp.toFixed(1)+'회</b> 나오는 게 정상이에요. 초록 막대는 평균보다 적게 나온 번호예요.'+(cur.r==='recent'||full()?'':'');
}
function gaps(){var last={};D.draws.forEach(function(d){d[2].forEach(function(n){last[n]=d[0]})});
 var L=D.latest,from=D.draws[0][0],arr=[];
 for(var n=1;n<=45;n++){var g=last[n]?L-last[n]:null;arr.push([n,g])}
 arr.sort(function(a,b){var x=a[1]===null?1e9:a[1],y=b[1]===null?1e9:b[1];return y-x||a[0]-b[0]});
 $('#ltGaps').innerHTML=arr.map(function(a){var t=a[1]===null?(L-from+1)+'회 넘게':a[1]===0?'이번 주 나옴':a[1]+'회째 안 나옴';
  return '<div class="lt-gap'+(a[1]===null||a[1]>=10?' hot':'')+'">'+ball(a[0])+'<b>'+t+'</b>'+(last[a[0]]?'마지막 '+last[a[0]]+'회':'기록 범위 밖')+'</div>'}).join('');
 $('#ltGapNote').innerHTML=full()?'1회부터 모든 회차로 계산했어요.':'지금 받아 둔 회차는 <b>'+from+'회~'+L+'회</b>예요. 이 범위에서 한 번도 안 나온 번호는 “'+(L-from+1)+'회 넘게”로 표시해요. 매주 자동 갱신이 켜지면 1회부터 계산해요.';
}
function pairGrid(){var h='';for(var n=1;n<=45;n++)h+='<button type="button" class="'+cls(n)+'" data-n="'+n+'">'+n+'</button>';$('#ltPairGrid').innerHTML=h;$('#ltMyGrid').innerHTML=h}
function pairs(n){var c=[];for(var i=0;i<46;i++)c[i]=0;var k=0;
 D.draws.forEach(function(d){if(d[2].indexOf(n)>=0){k++;d[2].forEach(function(m){if(m!==n)c[m]++})}});
 var arr=[];for(var m=1;m<=45;m++)if(c[m])arr.push([m,c[m]]);arr.sort(function(a,b){return b[1]-a[1]||a[0]-b[0]});
 $$('#ltPairGrid button').forEach(function(b){b.classList.toggle('on',+b.dataset.n===n)});
 $('#ltPairs').innerHTML=k?arr.slice(0,8).map(function(a){return '<div class="lt-pair">'+ball(n,1)+'+'+ball(a[0],1)+'<span>함께 나옴</span><em>'+a[1]+'번 / '+n+'번이 나온 '+k+'회 중</em></div>'}).join(''):'<div class="lt-pair">'+ball(n,1)+'<span>받아 둔 회차에서 아직 안 나왔어요.</span></div>';
 $('#ltPairNote').innerHTML='계산 범위: '+D.draws[0][0]+'회~'+D.latest+'회. 짝꿍 번호는 지난 결과를 센 것일 뿐, 다음 회차에 같이 나올 확률을 높여 주지는 않아요.';
}
function rankOf(m,b){return m===6?1:m===5&&b?2:m===5?3:m===4?4:m===3?5:0}
function drawSel(){$('#ltSel').innerHTML=pick.length?pick.slice().sort(function(a,b){return a-b}).map(function(n){return ball(n)}).join('')+'<span class="empty">('+pick.length+'/6)</span>':'<span class="empty">아직 고른 번호가 없어요 (0/6)</span>';
 $$('#ltMyGrid button').forEach(function(b){b.classList.toggle('on',pick.indexOf(+b.dataset.n)>=0)})}
var last=null;
function check(){if(pick.length!==6){$('#ltRes').innerHTML='<div class="lt-hit">번호 6개를 골라 주세요.</div>';return}
 var tally=[0,0,0,0,0,0],hits=[],best=0;
 D.draws.forEach(function(d){var m=0;pick.forEach(function(n){if(d[2].indexOf(n)>=0)m++});var b=pick.indexOf(d[3])>=0,r=rankOf(m,b);if(r){tally[r]++;hits.push([d,m,b,r]);if(!best||r<best)best=r}});
 hits.sort(function(a,b){return a[3]-b[3]||b[0][0]-a[0][0]});
 $('#ltSum').hidden=false;$('#ltSum').innerHTML=[1,2,3,4,5].map(function(r){return '<div><b>'+tally[r]+'</b>'+r+'등</div>'}).join('');
 $('#ltRes').innerHTML=(hits.length?hits.slice(0,12).map(function(h){var d=h[0];return '<div class="lt-hit"><div class="top"><b>제'+d[0]+'회</b><span>'+d[1]+'</span><span class="lt-rank r'+h[3]+'">'+h[3]+'등 · '+h[1]+'개 맞음'+(h[2]&&h[3]===2?' + 보너스':'')+'</span></div><div class="lt-row">'+d[2].map(function(n){return '<span style="opacity:'+(pick.indexOf(n)>=0?1:.28)+'">'+ball(n,1)+'</span>'}).join('')+'</div></div>'}).join(''):'<div class="lt-hit">받아 둔 '+D.draws.length+'개 회차에서는 5등(3개) 이상 맞은 적이 없어요.</div>')+
 '<p class="lt-note">맞춰 본 범위: '+D.draws[0][0]+'회~'+D.latest+'회('+D.draws.length+'회). 5등 이상 비율은 이론상 약 2.4%(42회에 1번꼴)예요.</p>';
 last={tally:tally,best:best,n:D.draws.length,from:D.draws[0][0]};$('#ltShare').hidden=false;
}
function card(ratio){var cv=$('#ltCard'),W=1080,H=ratio==='sq'?1080:1920;cv.width=W;cv.height=H;cv.hidden=false;var x=cv.getContext('2d');
 var g=x.createLinearGradient(0,0,W,H);g.addColorStop(0,'#4B36A8');g.addColorStop(.55,'#6E56D8');g.addColorStop(1,'#3D8FE0');x.fillStyle=g;x.fillRect(0,0,W,H);
 x.fillStyle='rgba(255,255,255,.07)';x.beginPath();x.arc(W-120,160,260,0,7);x.fill();
 var F='Pretendard Variable, Pretendard, Apple SD Gothic Neo, Malgun Gothic, sans-serif',top=ratio==='sq'?120:520;
 x.textAlign='center';x.fillStyle='#BFF3EC';x.font='500 44px '+F;x.fillText('내 로또 번호, 과거였다면?',W/2,top);
 x.fillStyle='#fff';x.font='600 92px '+F;x.fillText(last.best?('최고 '+last.best+'등'):'꽝 행진',W/2,top+130);
 var ns=pick.slice().sort(function(a,b){return a-b}),cols={c1:'#8B76F0',c2:'#5AA5F0',c3:'#EF7F98',c4:'#33B3A9',c5:'#7088F0'},r=62,gap=24,w=6*r*2+5*gap,sx=(W-w)/2+r,yy=top+290;
 ns.forEach(function(n,i){var cx=sx+i*(r*2+gap);x.fillStyle=cols[cls(n)];x.beginPath();x.arc(cx,yy,r,0,7);x.fill();x.strokeStyle='rgba(255,255,255,.7)';x.lineWidth=5;x.stroke();x.fillStyle='#fff';x.font='600 54px '+F;x.textBaseline='middle';x.fillText(n,cx,yy+2);x.textBaseline='alphabetic'});
 var by=yy+170,bw=W-160;x.fillStyle='rgba(255,255,255,.12)';if(x.roundRect){x.beginPath();x.roundRect(80,by,bw,ratio==='sq'?250:420,36);x.fill()}else x.fillRect(80,by,bw,ratio==='sq'?250:420);
 x.fillStyle='#fff';x.font='500 40px '+F;x.fillText(last.from+'회~'+D.latest+'회 · '+last.n+'번 추첨에 넣었다면',W/2,by+80);
 [1,2,3,4,5].forEach(function(k,i){var cx=80+bw/10+i*bw/5;x.fillStyle=k<=3?'#FFC2CF':'#BFF3EC';x.font='600 70px '+F;x.fillText(last.tally[k],cx,by+180);x.fillStyle='#fff';x.font='400 34px '+F;x.fillText(k+'등',cx,by+225)});
 if(ratio!=='sq'){x.font='400 36px '+F;x.fillStyle='rgba(255,255,255,.9)';x.fillText('1등 확률은 8,145,060분의 1 — 재미로만 보세요',W/2,by+340)}
 x.font='500 36px '+F;x.fillStyle='#fff';x.fillText('honglife.co.kr · 로또 번호 순위',W/2,H-(ratio==='sq'?60:120));
 var a=$('#ltDl');a.href=cv.toDataURL('image/png');a.hidden=false;a.download='lotto-'+(ratio==='sq'?'1x1':'9x16')+'.png';
}
function hist(){$('#ltHist').innerHTML=D.draws.slice().reverse().map(function(d){return '<tr data-e="'+d[0]+'" data-n="'+d[2].join(' ')+' '+d[3]+'"><td>'+d[0]+'회</td><td>'+d[1]+'</td><td><div class="lt-row">'+d[2].map(function(n){return ball(n,1)}).join('')+'<span style="color:#596081">+</span>'+ball(d[3],1)+'</div></td><td>'+esc(d[5])+'명 · '+esc(d[4])+'</td></tr>'}).join('')}
function won(n){n=+n||0;if(!n)return '-';var e=Math.floor(n/1e8),m=Math.floor(n%1e8/1e4);return (e?e+'억 ':'')+(m?m.toLocaleString()+'만 ':'')+(e||m?'원':n.toLocaleString()+'원')}
function prize(d){var x=d[6],tot=d[9]?d[9]*d[5]:0;if(!x){$('#ltPrize').innerHTML='';return}
 var rows=[[1,'6개 일치',d[9]?won(d[9]):d[4],d[5]],[2,'5개+보너스',won(x[0]),x[1]],[3,'5개 일치',won(x[2]),x[3]],[4,'4개 일치','5만 원',x[4]],[5,'3개 일치','5천 원',x[5]]];
 $('#ltPrize').innerHTML='<table><thead><tr><th>등수</th><th>조건</th><th>1게임 당첨금</th><th>당첨 게임</th></tr></thead><tbody>'+rows.map(function(r){return '<tr><td>'+r[0]+'등</td><td style="text-align:left">'+r[1]+'</td><td>'+r[2]+'</td><td>'+(+r[3]).toLocaleString()+'</td></tr>'}).join('')+'</tbody></table><p>제'+d[0]+'회 총판매액 '+(d[8]?won(d[8]):'-')+'. 1등 당첨금은 세금(3억 원까지 22%, 넘는 부분 33%)을 떼기 전 금액이에요.</p>'}
function cd(){var now=new Date(),k=new Date(now.getTime()+now.getTimezoneOffset()*6e4+9*36e5),t=new Date(k);t.setHours(20,35,0,0);var add=(6-k.getDay()+7)%7;if(add===0&&k>t)add=7;t.setDate(t.getDate()+add);var ms=t-k,h=Math.floor(ms/36e5),m=Math.floor(ms%36e5/6e4);
 $('#ltCd').textContent='제'+(D.latest+1)+'회 추첨까지 '+(h>=24?Math.floor(h/24)+'일 '+(h%24)+'시간':h+'시간 '+m+'분')}
function pickD(n){var d=null;D.draws.forEach(function(x){if(x[0]===n)d=x});if(d){SEL=d;hero();$('#ltWinR').value=String(n)}}
function parseG(t){return t.split(/\n/).map(function(l){var a=(l.match(/\d+/g)||[]).map(Number).filter(function(n){return n>=1&&n<=45});var u=[];a.forEach(function(n){if(u.indexOf(n)<0)u.push(n)});return u.slice(0,6)}).filter(function(a){return a.length===6}).slice(0,10)}
function win(){var G=parseG($('#ltWinIn').value),n=+$('#ltWinR').value,d=null;D.draws.forEach(function(x){if(x[0]===n)d=x});
 if(!G.length){$('#ltWinOut').innerHTML='<div class="lt-hit">번호 6개씩 한 줄에 적어 주세요.</div>';return}
 var P={1:d[9]?won(d[9]):d[4],2:d[6]?won(d[6][0]):'',3:d[6]?won(d[6][2]):'',4:'5만 원',5:'5천 원'},best=0;
 $('#ltWinOut').innerHTML=G.map(function(g,i){var m=0;g.forEach(function(v){if(d[2].indexOf(v)>=0)m++});var b=g.indexOf(d[3])>=0,r=rankOf(m,b);if(r&&(!best||r<best))best=r;
  return '<div class="lt-wr"><b>'+'ABCDEFGHIJ'[i]+'</b>'+g.slice().sort(function(a,b){return a-b}).map(function(v){return '<span style="opacity:'+(d[2].indexOf(v)>=0||(v===d[3]&&m===5)?1:.3)+'">'+ball(v,1)+'</span>'}).join('')+'<span class="lt-rank'+(r?' r'+r:'')+'">'+(r?r+'등 · '+P[r]:m+'개 맞음 · 낙첨')+'</span></div>'}).join('')+
  '<p class="lt-note">제'+d[0]+'회('+d[1]+') 당첨번호 '+d[2].join(', ')+' + 보너스 '+d[3]+' 기준. '+(best?'축하해요! 가장 높은 등수는 '+best+'등이에요.':'이번 회차는 당첨된 게임이 없어요.')+'</p>'}
var SH=null,SV='draw',RG='';
function shops(){if(!SH){$('#ltShopHd').textContent='1등 당첨 판매점 자료를 아직 받지 못했어요. 잠시 뒤 다시 열어 주세요.';return}
 var q=($('#ltShopQ').value||'').trim(),T={Q:'자동',M:'수동',B:'반자동'},L=[];
 var regs={};if(SV==='draw'){SH.recent.forEach(function(r){r[1].forEach(function(x){regs[x[2]]=1})})}else SH.top.forEach(function(x){regs[x[2]]=1});
 $('#ltRegs').innerHTML='<button type="button" data-rg=""'+(RG?'':' class="on"')+'>전국</button>'+Object.keys(regs).sort().map(function(k){return '<button type="button" data-rg="'+esc(k)+'"'+(RG===k?' class="on"':'')+'>'+esc(k||'기타')+'</button>'}).join('');
 function ok(x){return (!RG||x[2]===RG)&&(!q||(x[0]+' '+x[1]).indexOf(q)>=0)}
 function map(x){return x[4]?'<a href="https://map.naver.com/p/search/'+encodeURIComponent(x[1])+'" target="_blank" rel="noopener">지도</a>':''}
 if(SV==='draw'){$('#ltShopHd').innerHTML='최근 '+SH.recent.length+'개 회차의 1등 당첨 판매점이에요. 괄호 안은 그 가게에서 나온 1등 누적 횟수예요.';
  L=SH.recent.map(function(r){var xs=r[1].filter(ok);if(!xs.length)return '';return '<h4 style="margin:14px 0 4px;font-size:14.5px">제'+r[0]+'회 1등 '+r[1].length+'곳</h4>'+xs.map(function(x){return '<div class="lt-shop"><b>'+esc(x[0])+'</b><span class="lt-tag">'+(T[x[3]]||x[3]||'')+'</span> <small>('+x[6]+'회)</small><br><small>'+esc(x[1])+'</small> '+map(x)+'</div>'}).join('')})}
 else{$('#ltShopHd').innerHTML='1등이 많이 나온 판매점 순위예요 (기록 범위 '+SH.from+'회~'+SH.latest+'회, 인터넷 판매 포함).';
  L=SH.top.filter(ok).slice(0,60).map(function(x,i){return '<div class="lt-shop"><b>'+(i+1)+'. '+esc(x[0])+'</b> <small>1등 '+x[5]+'회 · 최근 '+x[6].slice(-3).reverse().join('·')+'회</small><br><small>'+esc(x[1])+'</small> '+map(x)+'</div>'})}
 $('#ltShops').innerHTML=L.join('')||'<div class="lt-shop">찾는 조건에 맞는 판매점이 없어요.</div>';
 $('#ltShopNote').innerHTML='동행복권이 공개한 1등 당첨 판매점 기준이에요. 판매점이 “명당”이라 1등이 잘 나오는 게 아니라, 많이 팔리는 곳일수록 당첨 게임도 많이 나와요.'}
function init(){SEL=null;hero();cd();setInterval(cd,6e4);
 $('#ltWinR').innerHTML=D.draws.slice().reverse().slice(0,200).map(function(d){return '<option value="'+d[0]+'">제'+d[0]+'회 ('+d[1]+')</option>'}).join('');hot();gaps();pairGrid();pairs(D.draws[D.draws.length-1][2][0]);hist();
 $('#ltUpd').textContent='갱신 '+D.updated+' · 동행복권 공개 당첨번호 기준 · 다음 갱신: 매주 토요일 추첨 뒤';
 fetch('/data/pub/rank/lotto-shops.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){SH=j;shops()}).catch(function(){shops()});}
$$('.lt-tabs button').forEach(function(b){b.onclick=function(){$$('.lt-tabs button').forEach(function(x){x.setAttribute('aria-selected',x===b)});$$('.lt-pane').forEach(function(p){p.classList.toggle('on',p.dataset.p===b.dataset.t)})}});
$$('[data-r]').forEach(function(b){b.onclick=function(){cur.r=b.dataset.r;$$('[data-r]').forEach(function(x){x.setAttribute('aria-pressed',x===b)});hot()}});
$$('[data-s]').forEach(function(b){b.onclick=function(){cur.s=b.dataset.s;$$('[data-s]').forEach(function(x){x.setAttribute('aria-pressed',x===b)});hot()}});
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('#ltPairGrid button');if(b)pairs(+b.dataset.n);
 var m=e.target.closest&&e.target.closest('#ltMyGrid button');if(m){var n=+m.dataset.n,i=pick.indexOf(n);if(i>=0)pick.splice(i,1);else if(pick.length<6)pick.push(n);drawSel()}
 var c=e.target.closest&&e.target.closest('[data-ratio]');if(c&&last)card(c.dataset.ratio)});
$('#ltClear').onclick=function(){pick=[];drawSel();$('#ltRes').innerHTML='';$('#ltSum').hidden=true;$('#ltShare').hidden=true};
$('#ltAuto').onclick=function(){pick=[];while(pick.length<6){var n=1+Math.floor(Math.random()*45);if(pick.indexOf(n)<0)pick.push(n)}drawSel()};
$('#ltCheck').onclick=check;
$('#ltPrev').onclick=function(){var c=(SEL||D.draws[D.draws.length-1])[0];if(c>1)pickD(c-1)};
$('#ltNextB').onclick=function(){var c=(SEL||D.draws[D.draws.length-1])[0];if(c<D.latest)pickD(c+1)};
$('#ltGo').addEventListener('change',function(){var n=parseInt(this.value,10);if(n)pickD(Math.max(1,Math.min(D.latest,n)))});
$('#ltWinGo').onclick=win;$('#ltWinR').onchange=function(){if($('#ltWinIn').value.trim())win()};
$('#ltWinAuto').onclick=function(){var t=[];for(var k=0;k<5;k++){var a=[];while(a.length<6){var n=1+Math.floor(Math.random()*45);if(a.indexOf(n)<0)a.push(n)}t.push(a.sort(function(x,y){return x-y}).join(' '))}$('#ltWinIn').value=t.join('\n');win()};
$('#ltShopQ').addEventListener('input',shops);
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-sv]');if(b){SV=b.dataset.sv;RG='';document.querySelectorAll('[data-sv]').forEach(function(x){x.setAttribute('aria-pressed',x===b)});shops()}
 var g=e.target.closest&&e.target.closest('[data-rg]');if(g){RG=g.dataset.rg;shops()}});
$('#ltHistQ').addEventListener('input',function(){var q=this.value.trim();$$('#ltHist tr').forEach(function(tr){var d=tr.dataset;tr.style.display=!q||d.e===q||(' '+d.n+' ').indexOf(' '+q+' ')>=0?'':'none'})});
fetch('/data/pub/rank/lotto.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){D=j;init()}).catch(function(){$('#ltHero').innerHTML='<small>자료</small><h3>당첨번호 자료를 아직 받지 못했어요. 잠시 뒤 다시 열어 주세요.</h3>'});
window.__lt={pick:function(a){pick=a.slice();drawSel()},check:check,card:card};
})();"""


def body_rel():
    items = [
        ('/life/baby-name-rank.html', '아기 이름 순위', '출생신고 이름 TOP 20 · 내 이름 몇 위'),
        ('/text/lotto.html', '로또 번호 생성기', '꼭 넣을 번호·뺄 번호로 자동 번호 뽑기'),
        ('/life/apt-price.html', '아파트 실거래가 지도', '1등 되면 살 집 미리 보기'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>다른 순위 도구</h2><ul>' + li + '</ul></section>'


P = dict(
    slug='lotto-stats', url='/life/lotto-stats.html', sec=('생활·행정', '/life/'),
    crumb3=' › 로또 번호 순위', nosafe=True, warn='',
    name='로또 당첨번호 조회 — 이번 주 당첨번호·1등 당첨지역·번호 통계',
    desc='로또 당첨번호를 회차별로 조회하고 내 번호 당첨 확인까지. 이번 주 1등 당첨금·당첨자 수, 1등 당첨 판매점(당첨지역)과 명당 순위, 1회부터 많이 나온 번호·안 나온 번호·짝꿍 번호를 매주 토요일 추첨 뒤 자동 갱신해요.',
    h1='로또 <b>당첨번호 조회</b>',
    lead='이번 주 당첨번호와 등수별 당첨금, 1등 당첨 판매점을 바로 보고, 산 번호를 붙여 넣으면 몇 등인지 확인해 드려요. 1회부터 최신 회차까지 번호별 통계와 회차별 당첨번호도 한 화면에 있어요.',
    tool=(HTML, '<script>' + JS + '</script>'),
    body=[
        ('로또 많이 나온 번호 순위 (1회~1256회)',
         '<p>2026년 12월 26일 추첨한 <b>제1256회</b>까지, 보너스 번호를 빼고 본번호 6개만 세면 가장 자주 나온 번호는 <b>34번(188회)</b>이에요. 그다음은 13번과 27번(각 184회), 18번(183회), 12번(181회), 45번(178회) 순이에요. 반대로 가장 적게 나온 번호는 <b>9번(139회)</b>이고, 22번·32번(각 148회), 41번(153회), 23번(154회), 5번(155회)이 뒤를 이어요. 이 숫자는 동행복권 통계 화면의 “당첨번호 통계”에서 전체 회차를 조회한 값과 같고, 45개 번호의 출현 횟수를 모두 더하면 7,536회로 1,256회 × 6개와 정확히 맞아요.</p>'
         '<p>화면 위쪽 “많이 나온 번호” 탭에서 <b>횟수순</b>으로 바꾸면 이 순위를 막대그래프로, <b>번호순</b>으로 바꾸면 1번부터 45번까지 차례로 볼 수 있어요. 막대가 초록색이면 기대 평균(약 167.5회)보다 적게 나온 번호예요.</p>'),
        ('34번이 제일 많이 나왔다고 다음에도 잘 나올까?',
         '<p>번호 하나가 한 회에 뽑힐 확률은 6/45, 약 13.3%예요. 1,256회를 추첨하면 번호마다 평균 167.5회쯤 나오고, 우연만으로 생기는 흔들림(표준편차)은 약 12회예요. 그래서 평균에서 ±24회, 곧 <b>143회~192회</b> 사이에 들어오는 건 아주 흔한 일이에요. 34번의 188회는 이 범위 안쪽이고, 9번의 139회는 살짝 바깥이지만 45개 번호 가운데 한두 개가 이 정도로 벗어나는 것도 확률상 자연스러운 일이에요.</p>'
         '<p>추첨기는 지난 결과를 기억하지 않으니, 34번이 많이 나왔다고 다음 회에 더 잘 나오지도, 9번이 적게 나왔다고 “이제 나올 때가 됐다”고 할 수도 없어요. 이 도구의 순위는 <b>지나간 결과를 정리한 기록</b>으로 봐 주세요. 번호를 고를 때 재미 삼아 참고하는 정도가 알맞아요.</p>'),
        ('오래 안 나온 번호(미출현 번호) 보는 법',
         '<p>“오래 안 나온 번호” 탭은 번호마다 <b>마지막으로 나온 회차</b>와 그 뒤로 몇 회째 안 나왔는지를 길게 안 나온 순서로 보여 줘요. 예를 들어 최근 27회(1230회~1256회)만 보면 17번과 30번이 한 번도 나오지 않았고, 3번은 1230회 이후 26회째 소식이 없어요. 10회 넘게 안 나온 번호는 분홍색 칸으로 표시해요.</p>'
         '<p>로또 번호 하나가 10주 연속 안 나올 확률은 (39/45)의 10제곱, 약 24%예요. 네 번 중 한 번은 생기는 일이라 45개 번호 중 열 개 남짓은 늘 “10주 넘게 안 나온 번호”에 들어가 있어요. 20주 연속은 약 5.7%, 30주 연속은 약 1.4%로 드물어지지만, 이것도 “곧 나온다”는 신호는 아니에요.</p>'),
        ('짝꿍 번호 — 같이 잘 나오는 번호 조합',
         '<p>“짝꿍 번호” 탭에서 번호 하나를 누르면, 그 번호가 나온 회차에서 <b>함께 뽑힌 번호</b>를 많이 나온 순서로 정리해 줘요. 최근 27회(1230회~1256회)에서는 18번과 38번이 여섯 번이나 같은 회차에 나와 가장 끈끈한 짝이에요. 1236회·1238회·1244회·1248회 등에서 둘이 나란히 나왔어요. 4번과 31번, 13번과 18번, 16번과 23번은 세 번씩 함께 나왔어요.</p>'
         '<p>두 번호가 한 회차에 같이 나올 확률은 (6×5)/(45×44), 약 1.5%라, 27회면 평균 0.4번 함께 나오는 게 보통이에요. 여섯 번은 눈에 띄는 기록이지만 번호 쌍이 990가지나 되니 그중 몇 쌍은 이렇게 튀는 게 정상이에요. 1회부터 전체 회차가 들어오면 짝꿍 순위도 그 기준으로 다시 계산돼요.</p>'),
        ('내 번호 과거 당첨 확인 — 그 번호였다면 몇 등?',
         '<p>“내 번호 확인” 탭에서 1~45 가운데 6개를 누르고 <b>과거 회차에 맞춰 보기</b>를 누르면, 1회부터 모든 회차에 그 번호를 넣었다고 가정해 1등~5등을 몇 번 했는지 세어 줘요. 6개가 다 맞으면 1등, 5개와 보너스가 맞으면 2등, 5개면 3등, 4개면 4등, 3개면 5등이에요. 맞은 회차는 등수가 높은 순서로 위에 나오고, 맞은 번호만 진하게 보여요.</p>'
         '<p>번호를 매번 바꾸는 분은 “자동으로 6개”를 눌러 무작위 조합을 몇 번 돌려 보세요. 자주 쓰는 생일 조합(1~31)이 31번 이후 번호를 섞은 조합보다 과거 성적이 좋았는지 비교해 보는 것도 재미있어요. 고른 번호는 화면 안에서만 계산하고 어디에도 저장하거나 보내지 않아요.</p>'),
        ('결과 카드로 저장하기 (9:16 · 1:1)',
         '<p>맞춰 보기가 끝나면 아래에 <b>9:16 카드</b>와 <b>1:1 카드</b> 버튼이 생겨요. 9:16은 인스타그램 스토리·카카오톡 프로필 배경에, 1:1은 단톡방이나 게시물에 올리기 좋은 크기예요. 카드에는 고른 번호 6개, 최고 등수, 1등~5등 횟수가 들어가고 “그림 저장”으로 휴대폰에 내려받을 수 있어요.</p>'),
        ('로또 등수별 확률과 당첨금',
         '<p>로또6/45의 경우의 수는 45개 중 6개를 고르는 8,145,060가지예요. 1등은 8,145,060분의 1, 2등은 1,357,510분의 1, 3등(5개)은 35,724분의 1, 4등(4개)은 약 733분의 1, 5등(3개)은 약 45분의 1이에요. 4등은 5만 원, 5등은 5천 원으로 고정이고, 1~3등은 그 회차 판매액과 당첨자 수에 따라 달라져요.</p>'
         '<p>실제 기록을 보면 차이가 커요. 1247회는 1등이 8명이라 1인당 약 36.4억 원, 1235회는 9명으로 약 30.9억 원이었지만, 1233회는 1등이 31명이나 나와 1인당 약 8.4억 원에 그쳤어요. 많이 사는 번호(예: 생일 조합, 대각선·세로줄 모양)가 당첨되면 나눠 갖는 사람이 많아져 1인당 금액이 줄어드는 셈이에요.</p>'),
        ('연속번호·홀짝·구간 — 당첨번호 모양 읽기',
         '<p>당첨번호에는 연속번호가 생각보다 자주 섞여요. 1246회 16·22·23·24·27·28번은 22·23·24가 세 개 연속이고 27·28도 붙어 있었어요. 1254회 24·33·36·39·41·43번처럼 20번대 초반 아래가 하나도 없는 회차도 있어요. 공 색깔은 이 도구에서 1~10 보라, 11~20 하늘, 21~30 분홍, 31~40 청록, 41~45 남색으로 구간을 나눠 보여 줘요.</p>'
         '<p>“홀수 3개·짝수 3개가 가장 많다”는 말은 맞는 편인데, 그 이유는 조합 수 자체가 가장 많기 때문이에요. 특정 모양이 더 잘 나온다기보다 그 모양에 속하는 번호 조합이 많을 뿐이라, 모양을 맞춘다고 확률이 오르지는 않아요.</p>'),
        ('회차별 당첨번호와 자료 갱신',
         '<p>“회차별 번호” 탭에는 1회부터 최신 회차까지의 당첨번호·보너스·1등 인원과 1인당 금액을 최신 순으로 정리했어요. 로또는 매주 <b>토요일 오후 8시 35분 무렵</b> 추첨하고, 이 도구는 추첨이 끝난 뒤 새 회차를 받아 순위·미출현·짝꿍을 모두 다시 계산해요. 화면 아래 갱신 날짜로 언제 자료인지 확인할 수 있어요.</p>'
         '<p>번호별 전체 출현 횟수는 동행복권 통계 화면 값과 같게 맞추고, 회차별 번호는 동행복권이 공개한 당첨결과를 기준으로 해요. 혹시 숫자가 다르게 보이면 공식 사이트의 당첨결과가 기준이에요.</p>'),
        ('로또를 건강하게 즐기는 법',
         '<p>로또는 1인 1회 구매 한도가 10만 원이고, 19세 미만은 살 수 없어요. 당첨금은 지급 개시일부터 1년 안에 받아야 하고, 200만 원을 넘으면 세금(3억 원까지 22%, 넘는 부분 33%)을 떼고 받아요. 매주 쓰는 금액을 미리 정해 두고, 잃어도 괜찮은 만큼만 즐기세요. 혼자 조절이 어렵다면 한국도박문제예방치유원 상담전화 1336에서 도움을 받을 수 있어요.</p>'),
    ],
    faq=[('로또에서 제일 많이 나온 번호는 몇 번이에요?', '1회~1256회(2026년 12월 26일 추첨분)까지 보너스를 빼고 세면 34번이 188회로 가장 많아요. 13번·27번(184회), 18번(183회), 12번(181회)이 뒤를 이어요.'),
         ('가장 적게 나온 번호는요?', '9번이 139회로 가장 적어요. 22번과 32번이 148회, 41번이 153회, 23번이 154회예요.'),
         ('보너스 번호도 횟수에 넣나요?', '아니요. 순위는 본번호 6개만 세요. 동행복권 통계 화면의 기본값과 같은 기준이에요.'),
         ('많이 나온 번호를 사면 당첨 확률이 올라가나요?', '아니요. 매 회 추첨은 지난 결과와 무관해서 어떤 번호든 한 회에 나올 확률은 6/45로 같아요. 순위는 재미로 참고하세요.'),
         ('오래 안 나온 번호는 곧 나오나요?', '그렇지 않아요. 번호 하나가 10주 연속 안 나올 확률이 약 24%라 늘 열 개 남짓은 10주 넘게 쉬고 있어요. 안 나온 기간이 길다고 다음 확률이 커지지 않아요.'),
         ('짝꿍 번호는 어떻게 계산해요?', '고른 번호가 나온 회차마다 함께 뽑힌 나머지 5개 번호를 하나씩 세서 많은 순서로 보여 줘요. 보너스 번호는 넣지 않아요.'),
         ('내 번호로 과거에 몇 등 했는지 볼 수 있나요?', '네. 내 번호 확인 탭에서 6개를 고르고 맞춰 보기를 누르면, 1회부터 모든 회차에서 1등~5등을 몇 번 했는지와 맞은 회차를 보여 줘요.'),
         ('2등과 3등은 어떻게 달라요?', '둘 다 본번호 5개가 맞는데, 남은 1개가 보너스 번호와 같으면 2등, 아니면 3등이에요.'),
         ('1등 확률은 얼마예요?', '8,145,060분의 1이에요. 1장에 1천 원이니, 모든 조합을 사려면 약 81억 원이 필요해요.'),
         ('통계는 언제 바뀌어요?', '매주 토요일 추첨이 끝난 뒤 새 회차를 받아 다시 계산해요. 화면 아래에 갱신 날짜가 나와요.'),
         ('번호 공 색깔은 무슨 뜻이에요?', '구간을 쉽게 보려고 나눈 색이에요. 1~10 보라, 11~20 하늘, 21~30 분홍, 31~40 청록, 41~45 남색이에요. 실제 추첨 공 색과는 달라요.'),
         ('고른 번호가 저장되거나 전송되나요?', '아니요. 모든 계산은 이 화면 안에서만 하고, 고른 번호는 어디에도 보내지 않아요.'),
         ('결과 카드는 어디에 쓰면 좋아요?', '9:16은 인스타그램 스토리나 카카오톡 프로필, 1:1은 단톡방·게시물에 올리기 좋아요. 그림 저장 버튼으로 내려받을 수 있어요.'),
         ('1등 당첨금은 왜 회차마다 달라요?', '1등 몫은 그 회 판매액에서 정해진 비율로 나오고 당첨자 수로 나눠요. 1247회는 8명이라 1인당 약 36.4억 원, 1233회는 31명이라 약 8.4억 원이었어요.'),
         ('당첨금 세금은 얼마나 떼요?', '200만 원 이하는 세금이 없고, 넘으면 3억 원까지 22%, 3억 원을 넘는 부분은 33%를 떼고 받아요.')],
    rel=body_rel(),
    src='<li><a href="https://www.dhlottery.co.kr/lt645/stats" rel="noopener" target="_blank">동행복권 로또6/45 통계</a> — 번호별 출현 횟수(당첨번호 통계)</li>'
        '<li><a href="https://www.dhlottery.co.kr/lt645/result" rel="noopener" target="_blank">동행복권 로또6/45 당첨결과</a> — 회차별 당첨번호·당첨금</li>'
        '<li><a href="https://www.law.go.kr/법령/복권및복권기금법" rel="noopener" target="_blank">복권 및 복권기금법</a></li>',
)


def build():
    url = G.page(P)
    dst = os.path.join(G.ROOT, 'overlay', url.lstrip('/'))
    s = open(dst, encoding='utf-8').read()
    s = re.sub(r'<script src="/assets/js/(hlpdf|hlocr|hlhwp|hlhwpkit)\.js[^"]*"></script>\n?', '', s)
    open(dst, 'w', encoding='utf-8').write(s)
    return url



# ── 추가 설명글 (2026-12-27, 8,000자 이상) ──
FREQ = [172, 158, 172, 165, 155, 167, 171, 159, 139, 164, 169, 181, 184, 175, 171, 175, 171, 183, 173, 173, 169, 148, 154, 170, 155, 166, 184, 161, 157, 158, 172, 148, 177, 188, 164, 167, 174, 175, 169, 176, 153, 161, 168, 167, 178]


def freq_table():
    rows = []
    for a in range(0, 45, 9):
        cells = ''.join('<td><b>%d번</b> %d회</td>' % (n + 1, FREQ[n]) for n in range(a, min(a + 9, 45)))
        rows.append('<tr>%s</tr>' % cells)
    return ('<div style="overflow-x:auto"><table class="src" style="border-collapse:collapse;font-size:14px;min-width:560px">'
            + ''.join(rows) + '</table></div>')


EXTRA = [
    ('번호별 출현 횟수 전체표 (1번~45번)',
     '<p>1회부터 1256회까지 본번호로 나온 횟수를 번호 순서대로 모두 적었어요. 같은 표를 도구 화면에서 “번호순”으로 바꾸면 막대그래프로도 볼 수 있어요.</p>' + freq_table() +
     '<p>평균은 167.5회이고, 160회 아래인 번호는 2번(158회)·5번(155회)·8번(159회)·9번(139회)·22번(148회)·23번(154회)·25번(155회)·29번(157회)·30번(158회)·32번(148회)·41번(153회) 열한 개예요. 180회를 넘긴 번호는 12번·13번·18번·27번·34번 다섯 개예요.</p>'),
    ('10번 단위 구간별 출현 횟수',
     '<p>번호를 10개씩 묶어 보면 1~10번 1,622회, 11~20번 1,755회, 21~30번 1,622회, 31~40번 1,710회, 41~45번 827회예요. 구간마다 번호 개수가 다르니 번호 하나 평균으로 바꾸면 162.2회, 175.5회, 162.2회, 171.0회, 165.4회로, 10번대가 가장 많고 한 자릿수와 20번대가 가장 적어요.</p>'
     '<p>10번대가 평균보다 번호당 8회쯤 많이 나왔지만, 10개 번호를 합친 구간 합계로 보면 기대값(1,675회)보다 80회 많아요. 통계적으로 조금 눈에 띄는 수준이지만, 지난 기록이 앞으로 10번대가 더 잘 나온다는 뜻은 아니에요. 구간을 고르게 섞으라는 조언은 “당첨 확률을 높이기 위해서”가 아니라 “다른 사람과 겹치지 않기 위해서”라고 보는 편이 맞아요.</p>'),
    ('홀수·짝수, 끝자리 숫자 통계',
     '<p>1부터 45까지 홀수는 23개, 짝수는 22개예요. 전체 출현 횟수는 홀수 번호 3,851회, 짝수 번호 3,685회라 홀수가 많아 보이지만, 번호 하나 평균으로는 홀수 167.4회, 짝수 167.5회로 사실상 같아요. 번호 개수 차이가 합계 차이를 만든 거예요.</p>'
     '<p>일의 자리(끝수)로 묶으면 끝수 4(4·14·24·34·44번)가 번호당 173.0회, 끝수 7(7·17·27·37번)이 175.0회로 높고, 끝수 2(159.2회)와 끝수 9(159.5회)가 낮아요. 끝수 9는 9번 하나가 139회로 크게 낮은 영향이 커요. 최근 27회(1230~1256회) 중에는 1234회(1·15·19·31·35·43번)처럼 여섯 개가 모두 홀수인 회차도 있었고, 1238회·1248회·1253회처럼 홀수가 하나뿐인 회차도 세 번 있었어요.</p>'),
    ('번호 합계와 연속번호가 나올 확률',
     '<p>당첨번호 6개를 더한 합은 이론상 21(1~6번)부터 255(40~45번)까지 가능하지만 대부분 100~180 사이에 몰려요. 평균은 138이에요. 최근 27회(1230회~1256회)에서는 1250회(1·5·18·23·27·28번)가 합계 102로 가장 작았고, 1254회(24·33·36·39·41·43번)가 216으로 가장 컸어요. 27회 평균은 약 140으로 이론값과 거의 같아요.</p>'
     '<p>연속번호(예: 22·23)가 한 쌍이라도 들어갈 확률은 약 52.9%로, 두 번에 한 번꼴이에요. 실제로 27회 중 14회에 연속번호가 있었어요. “연속번호는 잘 안 나온다”는 느낌과 달리 오히려 흔하니, 연속번호를 일부러 빼고 고를 이유는 없어요.</p>'),
    ('최근 27회만 보면 — 18번이 가장 뜨거웠어요',
     '<p>“최근 회차” 범위(1230회~1256회, 27회)로 바꾸면 순위가 꽤 달라져요. 이 기간에는 <b>18번이 8회</b>로 가장 많이 나왔고, 16번과 23번이 7회, 13번과 38번이 6회예요. 반대로 17번과 30번은 한 번도 나오지 않았어요. 전체 1위인 34번은 이 기간 4회로 평균 수준이었어요.</p>'
     '<p>27회 동안 번호마다 기대 출현은 3.6회라, 8회는 꽤 눈에 띄지만 짧은 기간일수록 이런 쏠림은 자주 생겨요. 최근 흐름을 보고 번호를 고르는 것도, 반대로 피해 가는 것도 확률은 같으니 마음에 드는 쪽을 고르면 돼요.</p>'),
    ('1등 당첨자 수와 1인당 당첨금 기록',
     '<p>최근 27회(1230~1256회) 동안 1등은 회차마다 평균 15명쯤 나왔고, 가장 적은 회차는 1247회 8명, 가장 많은 회차는 1233회 31명이었어요. 1인당 당첨금은 1247회 약 36.4억 원이 가장 컸고, 1233회 약 8.4억 원이 가장 작았어요. 한 회 판매액은 1236회 약 1,141억 원부터 1243회 약 1,289억 원까지였어요.</p>'
     '<p>1등이 많이 나온 회차의 번호를 보면 사람들이 자주 고르는 모양이 숨어 있는 경우가 많아요. 1233회(2·7·20·25·37·40번)처럼 끝수가 2·7·0·5로 반복되는 번호는 용지에서 줄을 맞춰 칠하기 쉬운 모양이라 같은 조합을 산 사람이 많았을 수 있어요. 당첨 확률은 같아도 <b>남과 덜 겹치는 번호</b>가 당첨됐을 때 받는 돈이 커져요.</p>'),
    ('당첨금 받는 곳과 기한',
     '<p>5등(5천 원)과 4등(5만 원)은 복권 판매점에서 바로 받을 수 있고, 3등 이상은 농협은행에서 받아요. 1등은 농협은행 본점에서 신분증을 지참하고 받아요. 지급 기한은 지급 개시일부터 1년이고, 지나면 당첨금은 복권기금으로 들어가요. 인터넷으로 산 복권은 당첨금이 예치금으로 들어오는 방식이 바뀌고 있으니 동행복권 공지를 확인하세요.</p>'),
    ('사람들이 번호를 고르는 흔한 습관',
     '<p>가족 생일이나 기념일로 번호를 고르면 1~31번에 몰리고, 32~45번은 덜 쓰게 돼요. 용지에서 한 줄을 세로로 칠하거나 대각선·지그재그 모양을 만드는 사람도 많아요. 이런 번호가 당첨되면 같은 조합을 산 사람이 여럿이라 1등 금액이 작아져요. 반대로 32번 이후 번호를 두세 개 섞으면 확률은 같아도 겹칠 가능성이 줄어들어요.</p>'
     '<p>“지난주 번호를 그대로 사면 안 된다”는 말도 있는데, 지난주 당첨번호가 다시 나올 확률 역시 8,145,060분의 1로 다른 조합과 똑같아요. 다만 지난주 번호를 그대로 사는 사람이 꽤 있어서, 혹시 당첨되면 나눠 가질 가능성이 큰 편이에요.</p>'),
    ('매주 5천 원씩 사면 얼마나 돌아올까',
     '<p>로또 판매액 가운데 당첨금으로 돌아가는 몫은 대략 절반이에요. 매주 5천 원씩 30년을 사면 들어가는 돈은 5,000원 × 52주 × 30년 = 780만 원이고, 평균적으로 돌아오는 당첨금은 그 절반쯤인 390만 원 안팎이에요. 4등·5등은 자주 맞아도 금액이 작고, 1등은 평생 사도 만나기 어려운 확률이에요.</p>'
     '<p>나머지 몫은 복권기금으로 쓰여 저소득층 주거 지원, 장학 사업 같은 공익 사업에 들어가요. 로또를 “기부 겸 주말 재미”로 즐기는 분이 많은 이유예요. 이 도구의 “내 번호 확인”으로 과거 성적을 맞춰 보면, 몇 년을 사도 5등이 몇 번 나오는 정도라는 걸 직접 확인할 수 있어요.</p>'),
    ('1등은 자동이 많을까, 수동이 많을까',
     '<p>회차별 1등 당첨자는 자동·반자동·수동으로 나뉘어 공개돼요. 1230회~1251회와 1255회, 모두 23회의 1등 345명을 세어 보면 <b>자동 243명(약 70%)</b>, 수동 91명, 반자동 11명이었어요. 1250회(9명)와 1251회(14명)는 1등이 모두 자동이었고, 1245회 10명도 전원 자동이었어요.</p>'
     '<p>반대로 1233회는 1등 31명 가운데 수동이 13명이나 됐어요. 사람들이 직접 고르기 좋아하는 모양의 번호가 나오면 수동 당첨자가 한꺼번에 늘어나요. 자동이 많은 건 자동으로 사는 사람이 더 많기 때문이고, 자동이 수동보다 잘 맞는다는 뜻은 아니에요.</p>'),
    ('로또6/45 기본 규칙 한눈에',
     '<p>1부터 45까지 숫자 중 6개를 고르는 게임이고, 1게임은 1,000원, 용지 한 장에 다섯 게임까지 적을 수 있어요. 번호를 모두 기계에 맡기면 자동, 일부만 고르고 나머지를 맡기면 반자동, 6개를 다 고르면 수동이에요. 판매는 매주 토요일 오후 8시에 마감되고, 추첨 뒤 본번호 6개와 보너스 번호 1개가 발표돼요. 보너스 번호는 2등을 가를 때만 쓰여요.</p>'),
    ('토요일 저녁, 휴대폰으로 이렇게 써 보세요',
     '<p>추첨이 끝난 토요일 밤에 이 페이지를 열면 맨 위 보라색 칸에 그 주 당첨번호와 보너스, 1등 인원과 1인당 금액이 먼저 떠요. 산 번호가 있다면 “내 번호 확인” 탭에서 6개를 눌러 이번 회차뿐 아니라 지난 회차 성적까지 한 번에 맞춰 보세요. 다음 주 번호를 고를 때는 “많이 나온 번호”를 횟수순으로, “오래 안 나온 번호”를 함께 열어 두고 마음에 드는 쪽을 섞어 보는 식으로 쓰면 편해요.</p>'
     '<p>단톡방에 결과를 올리고 싶다면 카드 버튼으로 그림을 만들어 저장한 뒤 사진으로 보내면 돼요. 화면은 휴대폰 세로 폭에 맞춰 공 크기와 글자 크기를 조절했고, 가로로 길게 넘치는 표는 손가락으로 옆으로 밀어 볼 수 있어요.</p>'),
    ('보너스 번호를 순위에서 빼는 이유',
     '<p>보너스 번호는 본번호 6개를 뽑은 뒤 남은 39개 공 중에서 하나를 더 뽑는 번호예요. 1등·3등·4등·5등에는 아무 영향이 없고, 본번호 5개를 맞힌 사람 가운데 2등과 3등을 가를 때만 쓰여요. 그래서 “어떤 번호가 당첨번호로 많이 나왔나”를 볼 때는 본번호만 세는 게 공식 통계와 같은 기준이에요. 회차별 번호 탭과 맨 위 칸에는 보너스를 “+” 뒤에 따로 적어 두었어요.</p>'),
    ('1회부터 1256회까지, 24년의 기록',
     '<p>로또6/45 제1회 추첨은 2002년 12월 7일이었어요. 그 뒤로 매주 토요일 한 번씩 추첨해 2026년 12월 26일 제1256회까지 왔고, 2027년 1월 2일이 제1257회예요. 1,256회 동안 뽑힌 본번호는 모두 7,536개, 보너스까지 더하면 8,792개의 공이 나왔어요.</p>'
     '<p>이렇게 기록이 길어도 번호별 차이는 최다 34번 188회와 최소 9번 139회, 49회 차이에 그쳐요. 회차가 쌓일수록 번호마다 비율은 13.3%로 점점 모여 가는데, 횟수 차이 자체는 오히려 조금씩 벌어질 수 있다는 점도 통계의 재미있는 성질이에요.</p>'),
    ('이 도구가 다른 로또 통계와 다른 점',
     '<p>동행복권 공식 통계 화면은 기간을 골라 번호별 횟수와 많이·적게 나온 번호 6개를 보여 주지만, 번호마다 몇 회째 안 나왔는지, 어떤 번호와 함께 나왔는지, 내 번호가 과거 몇 등이었는지는 따로 찾아봐야 해요. 이 도구는 네 가지를 한 화면 탭으로 묶고, 로그인·앱 설치 없이 휴대폰에서 바로 쓸 수 있게 만들었어요. 결과는 카드 그림으로 저장해 친구와 나눌 수 있어요.</p>'
     '<p>“당첨 확률을 높여 주는 추천 번호”는 만들지 않아요. 지난 통계로 다음 번호를 맞힐 수 없다는 게 확률의 기본이기 때문이에요. 대신 숫자를 정직하게 보여 주고, 각 통계가 우연 범위 안인지 밖인지 함께 설명해요.</p>'),
]
P['body'][-1:-1] = EXTRA

NEWB = [
    ('로또 당첨번호 조회 — 이번 주 번호와 지난 회차',
     '<p>화면 맨 위 보라색 카드가 <b>가장 최근 회차의 당첨번호</b>예요. 본번호 6개와 보너스 번호, 1등 당첨자 수와 1인당 당첨금이 함께 나오고, 바로 아래 표에 1등부터 5등까지 한 게임당 당첨금과 당첨 게임 수가 정리돼요. 지난 회차가 궁금하면 ‘이전 회차’를 누르거나 회차 칸에 숫자(예: 1200)를 넣으면 그 회차의 번호와 당첨금으로 바로 바뀌어요.</p>'
     '<p>로또6/45는 매주 <b>토요일 오후 8시 35분</b> 무렵 MBC에서 생방송으로 추첨하고, 동행복권 홈페이지에 결과가 올라온 뒤 이 화면도 자동으로 새 회차로 바뀌어요. 카드 오른쪽 아래에는 다음 추첨까지 남은 시간이 표시돼요. 회차별 당첨번호 전체는 ‘회차별 번호’ 탭에서 1회(2002년 12월 7일)부터 모두 볼 수 있고, 회차 번호나 특정 번호(예: 7)로 찾을 수 있어요.</p>'),
    ('내 로또 번호 당첨 확인 — 게임별로 몇 등인지',
     '<p>‘당첨 확인’ 탭에 산 번호를 한 줄에 한 게임씩 적고 회차를 고른 뒤 <b>당첨 확인</b>을 누르면, 게임마다 맞은 번호가 진하게 표시되고 1등~5등 중 몇 등인지와 그 등수의 당첨금이 나와요. 로또 용지의 A~E 다섯 게임을 그대로 옮겨 적으면 한 번에 확인할 수 있고, 숫자 사이는 띄어쓰기나 쉼표 어느 쪽이든 괜찮아요.</p>'
     '<p>2등과 3등은 둘 다 본번호 5개가 맞는데, 남은 한 개가 보너스 번호와 같으면 2등이에요. 확인 결과는 이 화면 안에서만 계산하고 번호를 어디에도 보내지 않아요. 당첨금을 받으러 가기 전에는 종이 용지의 QR코드를 동행복권 앱이나 판매점에서 한 번 더 확인하세요.</p>'),
    ('로또 1등 당첨지역·당첨 판매점',
     '<p>‘1등 당첨 판매점’ 탭은 회차별로 <b>1등이 나온 판매점의 이름과 주소</b>, 자동·수동·반자동 구분을 보여 줘요. 서울·경기·부산처럼 지역 버튼을 누르면 그 지역 판매점만 남고, 동네 이름이나 가게 이름으로도 찾을 수 있어요. 주소 옆 ‘지도’를 누르면 네이버 지도에서 위치를 열어요. 괄호 안 숫자는 그 가게에서 지금까지 나온 1등 횟수예요.</p>'
     '<p>1등 판매점 기록은 동행복권이 공개하는 262회부터 모아요. 인터넷 판매(동행복권 홈페이지)도 한 곳으로 함께 세기 때문에, 요즘 회차에는 인터넷 구매 1등이 거의 매번 들어 있어요.</p>'),
    ('로또 명당 — 1등 많이 나온 판매점 순위',
     '<p>‘1등 많이 나온 곳(명당)’을 누르면 기록 범위 안에서 1등이 가장 많이 나온 판매점을 순위로 보여 줘요. 가게마다 1등 횟수와 최근 1등이 나온 회차가 함께 나오고, 지역 버튼으로 우리 동네 명당만 볼 수도 있어요.</p>'
     '<p>다만 “명당”은 운이 모이는 곳이라기보다 <b>많이 팔리는 곳</b>이에요. 판매량이 많은 가게일수록 당첨 게임도 그만큼 많이 나오는 것이라, 같은 번호를 명당에서 사든 동네 가게에서 사든 그 번호가 1등이 될 확률은 8,145,060분의 1로 똑같아요. 줄 서서 사는 재미로 즐기면 돼요.</p>'),
    ('로또 판매시간·추첨시간·온라인 구매',
     '<p>로또6/45는 판매점에서 <b>매일 오전 6시부터 밤 12시까지</b> 살 수 있고, 추첨일인 토요일은 <b>오후 8시에 판매가 마감</b>돼요. 일요일 오전 6시부터 다음 회차 판매가 다시 시작돼요. 추첨은 토요일 오후 8시 35분 무렵이고, 결과는 추첨 직후 동행복권에 올라와요.</p>'
     '<p>온라인 로또 구매는 동행복권 홈페이지(PC·모바일 웹)에서 할 수 있어요. 회원 가입과 예치금 충전이 필요하고, 1회 구매 한도는 판매점과 똑같이 10만 원이에요. 안내문에 따르면 주말에는 모바일로 살 수 없는 기간이 있으니, 사기 전에 동행복권 공지를 확인하세요. 예전 운영사 이름인 ‘나눔로또’로 찾는 분도 많은데, 지금은 동행복권이 운영하고 당첨번호는 같은 로또6/45 번호예요.</p>'),
    ('역대 로또 당첨번호 — 1회부터 전부',
     '<p>‘회차별 번호’ 탭에는 제1회(2002년 12월 7일)부터 최신 회차까지 역대 당첨번호가 모두 들어 있어요. 찾기 칸에 회차를 넣으면 그 회차만, 번호(예: 34)를 넣으면 그 번호가 나온 회차만 남아요. 1등 인원과 1인당 당첨금도 회차마다 함께 보여서, 역대 가장 큰 당첨금이나 1등이 많이 나온 회차를 찾아볼 수 있어요.</p>'),
    ('로또 당첨번호 발표 시간과 당첨금 받는 법',
     '<p>판매는 토요일 오후 8시에 마감되고, 추첨은 8시 35분 무렵이에요. 결과는 방송 직후 동행복권 홈페이지와 앱에 올라오고, 이 화면에는 보통 그날 밤 안에 반영돼요. 당첨금은 추첨 다음 날부터 1년 안에 받아야 해요. 5등과 4등은 가까운 판매점, 3등 이상은 농협은행, 1등은 농협은행 본점에서 받아요.</p>'),
]
P['body'][0:0] = NEWB
P['faq'][0:0] = [
    ('이번 주 로또 당첨번호는 어디서 봐요?', '이 화면 맨 위 카드가 가장 최근 회차 당첨번호예요. 토요일 추첨이 끝나면 자동으로 새 회차로 바뀌어요.'),
    ('지난 회차 당첨번호도 조회할 수 있나요?', '네. ‘이전 회차’ 버튼이나 회차 칸에 숫자를 넣으면 그 회차 번호와 당첨금이 나오고, ‘회차별 번호’ 탭에서 1회부터 모두 볼 수 있어요.'),
    ('내 번호가 당첨됐는지 어떻게 확인해요?', '‘당첨 확인’ 탭에 한 줄에 한 게임씩 번호를 적고 회차를 고른 뒤 당첨 확인을 누르면 게임별 등수와 당첨금이 나와요.'),
    ('로또 1등 당첨지역은 어디서 봐요?', '‘1등 당첨 판매점’ 탭에서 회차별 1등 판매점과 주소를 볼 수 있어요. 지역 버튼으로 시·도별로 좁힐 수 있어요.'),
    ('로또 명당은 정말 1등이 잘 나오나요?', '많이 팔리는 곳이라 당첨 게임도 많이 나오는 것이에요. 같은 번호의 당첨 확률은 어디서 사든 같아요.'),
    ('로또 추첨은 몇 시에 해요?', '매주 토요일 오후 8시 35분 무렵이에요. 판매는 오후 8시에 마감돼요.'),
    ('로또 판매시간은 언제예요?', '판매점 기준 매일 오전 6시부터 밤 12시까지이고, 토요일은 오후 8시에 마감돼요. 일요일 오전 6시부터 다음 회차를 팔아요.'),
    ('온라인으로 로또를 살 수 있나요?', '동행복권 홈페이지에서 회원 가입·예치금 충전 후 살 수 있어요. 1회 한도는 10만 원이에요.'),
    ('나눔로또 당첨번호와 같은 건가요?', '네. 나눔로또는 예전 운영사 이름이고, 지금은 동행복권이 같은 로또6/45를 운영해요.'),
]


if __name__ == '__main__':
    print('wrote', build())
