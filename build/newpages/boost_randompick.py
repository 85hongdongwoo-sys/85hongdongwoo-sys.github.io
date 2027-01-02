#!/usr/bin/env python3
"""랜덤 뽑기(/text/random-pick.html) 보강 — 2027-01-02
경쟁(네이버 추첨기, 각종 제비뽑기·당첨자 추첨 프로그램) 대비 더한 것:
 제비뽑기 카드(뒤집어서 한 장씩 — 당첨·꽝 개수 지정), 등수별 경품 추첨(1등 1명·2등 3명…),
 랜덤 자리 뽑기(줄·칸 좌석표, 인쇄), 뽑힌 사람 빼고 이어 뽑기, 전체 화면 발표.
검색어(네이버, 2027-01): 제비뽑기 88,300 / 당첨자추첨 54,430 / 랜덤숫자뽑기 15,830 / 랜덤뽑기 14,640 / 랜덤번호뽑기 4,520 /
 추첨프로그램 2,620 / 추첨 1,950 / 추첨기 1,560 / 랜덤추첨기 1,410 / 경품추첨프로그램 580 / 번호추첨 580 / 랜덤자리뽑기 510 /
 당첨자추첨프로그램 380 / 자리배치 370 / 행운권추첨프로그램 170 / 무작위추첨 170."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

HTML = r'''
<div class="px">
<style>
.px{margin-top:16px;border-top:1px dashed #dfe3ee;padding-top:10px}
.px-tabs{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}
.px-tabs button{border:1px solid #d7dbf0;background:#fff;border-radius:999px;padding:6px 13px;font-size:14px;color:#3a3f7a;cursor:pointer}
.px-tabs button.on{background:#eceeff;border-color:#8b93e8;color:#3b3fa8}
.px-row{display:flex;gap:8px;flex-wrap:wrap;align-items:flex-end}
.px-row .f{margin:0;min-width:110px;flex:1}
.px-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(74px,1fr));gap:8px;margin-top:10px}
.px-c{aspect-ratio:3/4;perspective:600px;cursor:pointer;border:0;background:none;padding:0}
.px-c>div{position:relative;width:100%;height:100%;transition:transform .5s;transform-style:preserve-3d}
.px-c.open>div{transform:rotateY(180deg)}
.px-c span{position:absolute;inset:0;border-radius:10px;display:flex;align-items:center;justify-content:center;backface-visibility:hidden;font-size:15px;font-weight:600;padding:4px;text-align:center;word-break:keep-all}
.px-c .pb{background:linear-gradient(135deg,#6f78de,#8e6bd8);color:#fff;font-size:20px}
.px-c .pf{background:#fff;border:2px solid #d7dbf0;transform:rotateY(180deg);color:#2b2f55}
.px-c .pf.win{background:#fff4d6;border-color:#f2b134;color:#8a5a00}
.px-prize{font-size:15px;line-height:1.8;margin-top:10px}
.px-prize b{font-weight:600}
.px-seat{display:grid;gap:6px;margin-top:10px}
.px-seat div{background:#f4f5ff;border:1px solid #dde0f5;border-radius:8px;padding:8px 4px;text-align:center;font-size:14px;min-height:38px;word-break:keep-all}
.px-seat div.e{background:#fafafa;color:#bbb;border-style:dashed}
.px-board{text-align:center;font-size:13px;color:#667;background:#eef0f6;border-radius:6px;padding:4px;margin-top:10px}
#pxFullBox:fullscreen{background:#fff;padding:30px;overflow:auto}
#pxFullBox:fullscreen .px-cards{grid-template-columns:repeat(auto-fill,minmax(120px,1fr))}
#pxFullBox:fullscreen .px-c span{font-size:22px}
</style>
<div class="px-tabs" id="pxTabs"><button type="button" data-m="card" class="on">제비뽑기 카드</button><button type="button" data-m="prize">등수별 경품 추첨</button><button type="button" data-m="seat">랜덤 자리 뽑기</button><button type="button" data-m="ord">순서·짝 정하기</button></div>
<div id="pxFullBox">
<div data-pm="card">
<div class="px-row"><div class="f"><label for="pcN">제비 수</label><input id="pcN" type="number" min="2" max="60" value="12"></div><div class="f"><label for="pcW">당첨 수</label><input id="pcW" type="number" min="0" value="2"></div><div class="f"><label for="pcWt">당첨 글자</label><input id="pcWt" value="당첨"></div><div class="f"><label for="pcLt">꽝 글자</label><input id="pcLt" value="꽝"></div></div>
<label class="chk" style="margin-top:6px"><input type="checkbox" id="pcUse">위 명단 이름을 제비에 쓰기 (한 장씩 이름이 나와요)</label>
<div class="btns"><button class="btn dl" type="button" id="pcGo">제비 섞기</button><button class="btn ghost" type="button" id="pcAll">모두 뒤집기</button><button class="btn ghost" type="button" id="pcFull">전체 화면</button></div>
<p class="note" id="pcSt">카드를 한 장씩 눌러 뒤집어요.</p>
<div class="px-cards" id="pcCards"></div></div>
<div data-pm="prize" hidden>
<div class="f"><label for="ppT">등수와 인원 (한 줄에 하나 — “이름 인원”)</label><textarea id="ppT" rows="4">1등 상품권 1
2등 커피 쿠폰 3
3등 음료 5</textarea></div>
<p class="note">추첨 대상은 위 ‘명단에서 뽑기’ 칸의 명단이에요. 낮은 등수부터 뽑을지, 1등부터 뽑을지 고를 수 있어요.</p>
<p class="note">응모권이 여러 장인 사람은 명단에 “김민준*3”처럼 적으면 그만큼 당첨 확률이 높아져요(한 사람은 한 번만 당첨).</p>
<div class="btns"><button class="btn dl" type="button" id="ppGo">경품 추첨</button><label class="chk"><input type="checkbox" id="ppRev" checked>낮은 등수부터 발표 (긴장감)</label><label class="chk"><input type="checkbox" id="ppCd" checked>3·2·1 카운트다운</label><button class="btn ghost" type="button" id="ppCp">결과 복사</button><button class="btn ghost" type="button" id="ppCsv">CSV 저장</button></div>
<div id="ppCdV" style="font-size:64px;font-weight:600;text-align:center;color:#6f78de;min-height:0"></div>
<div class="px-prize" id="ppOut"></div></div>
<div data-pm="seat" hidden>
<div class="px-row"><div class="f"><label for="psR">줄(가로 줄 수)</label><input id="psR" type="number" min="1" max="15" value="4"></div><div class="f"><label for="psC">칸(한 줄 자리 수)</label><input id="psC" type="number" min="1" max="12" value="6"></div><div class="f"><label for="psX">비울 자리 번호 (쉼표)</label><input id="psX" placeholder="예: 6, 12"></div></div>
<p class="note">위 ‘명단에서 뽑기’ 칸의 명단을 자리에 무작위로 앉혀요. 앞쪽이 칠판(교탁)이에요.</p>
<div class="btns"><button class="btn dl" type="button" id="psGo">자리 뽑기</button><button class="btn ghost" type="button" id="psPr">자리표 인쇄</button><button class="btn ghost" type="button" id="psCp">자리표 복사</button></div>
<div class="px-board">칠판 · 교탁</div><div class="px-seat" id="psOut"></div></div>
<div data-pm="ord" hidden>
<div class="px-row"><div class="f"><label for="poM">방식</label><select id="poM"><option value="all">모두 순서 정하기 (1번~끝번)</option><option value="pair">2명씩 짝 짓기</option><option value="vs">대진표 (토너먼트 1라운드)</option></select></div></div>
<p class="note">위 ‘명단에서 뽑기’ 칸의 명단으로 정해요. 발표 순서, 청소 순번, 탁구·배드민턴 대진표에 써요.</p>
<div class="btns"><button class="btn dl" type="button" id="poGo">정하기</button><button class="btn ghost" type="button" id="poCp">결과 복사</button></div>
<div class="px-prize" id="poOut"></div></div>
</div>
<label class="chk" style="margin-top:10px"><input type="checkbox" id="pxRm">‘명단에서 뽑기’에서 뽑힌 사람은 명단에서 빼고 다음에 이어 뽑기</label>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$;if(!$('#names'))return;
function rnd(n){var a=new Uint32Array(1);var lim=Math.floor(4294967296/n)*n;do{crypto.getRandomValues(a)}while(a[0]>=lim);return a[0]%n}
function shuffle(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=rnd(i+1),t=a[i];a[i]=a[j];a[j]=t}return a}
function names(){var L=$('#names').value.split(/[\n,，、\t]+/).map(function(x){return x.trim().replace(/\s*\*\s*\d+$/,'')}).filter(Boolean);return L.filter(function(x,i){return L.indexOf(x)===i})}
function wnames(){var M={},O=[];$('#names').value.split(/[\n,，、\t]+/).forEach(function(x){x=x.trim();if(!x)return;var m=x.match(/^(.*?)\s*\*\s*(\d+)$/),n=m?m[1].trim():x,w=m?Math.max(1,+m[2]):1;if(!(n in M)){M[n]=0;O.push(n)}M[n]+=w});return O.map(function(n){return[n,M[n]]})}
function wdraw(W,k){W=W.slice();var out=[];while(out.length<k&&W.length){var t=W.reduce(function(a,b){return a+b[1]},0),r=rnd(t),i=0;while(r>=W[i][1]){r-=W[i][1];i++}out.push(W[i][0]);W.splice(i,1)}return out}
function esc(s){return HL.esc(String(s))}
$('#pxTabs').onclick=function(e){var b=e.target.closest('button');if(!b)return;[].forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});HL.$$('[data-pm]').forEach(function(p){p.hidden=p.dataset.pm!==b.dataset.m})};
/* 제비 */
var DECK=[],OPEN=0;
function deal(){var use=$('#pcUse').checked,L;if(use){L=shuffle(names());if(L.length<2){HL.toast('명단을 2명 이상 넣어 주세요');return}DECK=L.map(function(n){return{t:n,w:false}})}
 else{var n=Math.min(60,Math.max(2,+$('#pcN').value||2)),w=Math.min(n,Math.max(0,+$('#pcW').value||0)),wt=$('#pcWt').value.trim()||'당첨',lt=$('#pcLt').value.trim()||'꽝';DECK=[];for(var i=0;i<n;i++)DECK.push({t:i<w?wt:lt,w:i<w});DECK=shuffle(DECK)}
 OPEN=0;$('#pcCards').innerHTML=DECK.map(function(c,i){return'<button type="button" class="px-c" data-i="'+i+'" aria-label="'+(i+1)+'번 제비"><div><span class="pb">'+(i+1)+'</span><span class="pf'+(c.w?' win':'')+'">'+esc(c.t)+'</span></div></button>'}).join('');st()}
function st(){var use=$('#pcUse').checked,w=DECK.filter(function(c){return c.w}).length,ow=0;HL.$$('#pcCards .px-c.open').forEach(function(b){if(DECK[+b.dataset.i].w)ow++});
 $('#pcSt').textContent=DECK.length?(OPEN+'장 뒤집음 / '+DECK.length+'장'+(use?'':' · 당첨 '+ow+'/'+w+' 나옴')):'카드를 한 장씩 눌러 뒤집어요.'}
$('#pcCards').onclick=function(e){var b=e.target.closest('.px-c');if(!b||b.classList.contains('open'))return;b.classList.add('open');OPEN++;var c=DECK[+b.dataset.i];if(c.w){try{navigator.vibrate&&navigator.vibrate(120)}catch(x){}}st()};
$('#pcGo').onclick=deal;$('#pcAll').onclick=function(){HL.$$('#pcCards .px-c').forEach(function(b){b.classList.add('open')});OPEN=DECK.length;st()};
$('#pcFull').onclick=function(){var el=$('#pxFullBox');if(document.fullscreenElement){document.exitFullscreen();return}if(el.requestFullscreen)el.requestFullscreen().catch(function(){HL.toast('이 브라우저는 전체 화면을 지원하지 않아요')});else HL.toast('이 브라우저는 전체 화면을 지원하지 않아요')};
deal();
/* 등수별 */
var PTXT='';
$('#ppGo').onclick=async function(){var T=$('#ppT').value.split('\n').map(function(l){l=l.trim();if(!l)return null;var m=l.match(/^(.*?)\s+(\d+)\s*명?$/);return m?[m[1],+m[2]]:[l,1]}).filter(Boolean);var W=wnames(),L=wdraw(W,W.length);
 var need=T.reduce(function(a,b){return a+b[1]},0);if(!L.length){HL.toast('명단을 넣어 주세요');return}
 var res=[],k=0;T.forEach(function(t){res.push([t[0],L.slice(k,k+t[1])]);k+=t[1]});
 var order=$('#ppRev').checked?res.slice().reverse():res;$('#ppOut').innerHTML='';this.disabled=true;if($('#ppCd').checked){for(var c=3;c>0;c--){$('#ppCdV').textContent=c;await new Promise(function(z){setTimeout(z,700)})}$('#ppCdV').textContent=''}
 for(var i=0;i<order.length;i++){var r=order[i];var d=document.createElement('div');d.innerHTML='<b>'+esc(r[0])+'</b> — '+(r[1].length?esc(r[1].join(', ')):'<span class="note">남은 사람이 없어요</span>');d.style.opacity=0;d.style.transition='opacity .4s';$('#ppOut').appendChild(d);await new Promise(function(z){setTimeout(z,60)});d.style.opacity=1;if(i<order.length-1)await new Promise(function(z){setTimeout(z,900)})}
 this.disabled=false;if(need>L.length)$('#ppOut').insertAdjacentHTML('beforeend','<p class="note">명단('+L.length+'명)보다 경품('+need+'개)이 많아서 일부 등수가 비었어요.</p>');
 PTXT='[등수별 경품 추첨] '+new Date().toLocaleString('ko-KR')+'\n'+res.map(function(r){return r[0]+': '+r[1].join(', ')}).join('\n')};
$('#ppCp').onclick=function(){if(PTXT)HL.copy(PTXT,'추첨 결과를 복사했어요')};
$('#ppCsv').onclick=function(){if(!PTXT)return;var rows=[['등수·경품','당첨자','추첨 시각']],at=new Date().toLocaleString('ko-KR');PTXT.split('\n').slice(1).forEach(function(l){var i=l.indexOf(': ');l.slice(i+2).split(', ').filter(Boolean).forEach(function(n){rows.push([l.slice(0,i),n,at])})});HL.download(new Blob(['\ufeff'+rows.map(function(r){return r.map(function(x){return /[",]/.test(x)?'"'+x.replace(/"/g,'""')+'"':x}).join(',')}).join('\r\n')],{type:'text/csv'}),'경품추첨_'+HL.stamp()+'.csv')};
var OTXT='';$('#poGo').onclick=function(){var L=shuffle(names()),m=$('#poM').value,h='',t=[];if(L.length<2){HL.toast('명단을 2명 이상 넣어 주세요');return}
 if(m==='all'){h=L.map(function(n,i){return'<div><b>'+(i+1)+'번</b> '+esc(n)+'</div>'}).join('');t=L.map(function(n,i){return(i+1)+'. '+n})}
 else{for(var i=0;i<L.length;i+=2){var a=L[i],b=L[i+1];h+='<div><b>'+(m==='vs'?(i/2+1)+'경기':(i/2+1)+'조')+'</b> '+esc(a)+(b?(m==='vs'?' <span style="color:#c23a3a">vs</span> ':' · ')+esc(b):' <span class="note">(부전승·혼자)</span>')+'</div>';t.push((i/2+1)+(m==='vs'?'경기: ':'조: ')+a+(b?(m==='vs'?' vs ':', ')+b:' (부전승)'))}}
 $('#poOut').innerHTML=h;OTXT=t.join('\n')};$('#poCp').onclick=function(){if(OTXT)HL.copy(OTXT,'결과를 복사했어요')};
/* 자리 */
var SEAT=[];
function seat(){var R=Math.min(15,Math.max(1,+$('#psR').value||1)),C=Math.min(12,Math.max(1,+$('#psC').value||1)),X={};$('#psX').value.split(/[,\s]+/).forEach(function(v){v=parseInt(v,10);if(v>0)X[v]=1});
 var slots=[];for(var i=1;i<=R*C;i++)if(!X[i])slots.push(i);var L=shuffle(names());if(!L.length){HL.toast('명단을 넣어 주세요');return}
 SEAT=[];for(var j=1;j<=R*C;j++)SEAT.push(X[j]?null:'');var p=0;slots.forEach(function(s){SEAT[s-1]=p<L.length?L[p++]:''});
 $('#psOut').style.gridTemplateColumns='repeat('+C+',1fr)';$('#psOut').innerHTML=SEAT.map(function(n,i){return n===null?'<div class="e">'+(i+1)+'<br>빈자리</div>':'<div><small style="color:#99a">'+(i+1)+'</small><br>'+esc(n||'-')+'</div>'}).join('');
if(L.length>slots.length)HL.toast('자리('+slots.length+')보다 사람('+L.length+')이 많아요. 줄이나 칸을 늘려 주세요')}
$('#psGo').onclick=seat;
$('#psCp').onclick=function(){if(!SEAT.length)return;var C=+$('#psC').value||1,rows=[];for(var i=0;i<SEAT.length;i+=C)rows.push(SEAT.slice(i,i+C).map(function(x){return x===null?'(빈자리)':x||'-'}).join('\t'));HL.copy('[칠판]\n'+rows.join('\n'),'자리표를 복사했어요 (엑셀에 붙여 넣기 가능)')};
$('#psPr').onclick=function(){if(!SEAT.length){seat()}var w=window.open('','_blank');if(!w)return;var C=+$('#psC').value||1;w.document.write('<!doctype html><meta charset="utf-8"><title>자리표</title><style>body{font-family:sans-serif;padding:20px}.b{text-align:center;background:#eee;padding:8px;margin-bottom:14px}.g{display:grid;grid-template-columns:repeat('+C+',1fr);gap:8px}.g div{border:1px solid #999;border-radius:6px;padding:14px 4px;text-align:center;font-size:18px}.g div.e{border-style:dashed;color:#aaa}small{color:#888;font-size:11px}</style><h2>자리표</h2><div class="b">칠판 · 교탁</div><div class="g">'+SEAT.map(function(n,i){return n===null?'<div class="e"><small>'+(i+1)+'</small><br>빈자리</div>':'<div><small>'+(i+1)+'</small><br>'+esc(n||'-')+'</div>'}).join('')+'</div><p style="color:#888;font-size:12px">'+new Date().toLocaleString('ko-KR')+' · honglife.co.kr 랜덤 뽑기</p><script>print()<\/script>');w.document.close()};
/* 뽑힌 사람 빼기 */
var O=HL.store.get('rp:rm',false);$('#pxRm').checked=!!O;$('#pxRm').onchange=function(){HL.store.set('rp:rm',this.checked)};
$('#go').addEventListener('click',function(){if(!$('#pxRm').checked||$('[data-p="name"]').hidden)return;setTimeout(function w(){if($('#go').disabled)return setTimeout(w,100);var won=[].map.call(HL.$$('#rbig b'),function(b){return b.textContent});if(!won.length)return;var L=names().filter(function(n){return won.indexOf(n)<0});$('#names').value=L.join(', ');$('#rsub').textContent+=' · 뽑힌 '+won.length+'명을 명단에서 뺐어요 (남은 '+L.length+'명)'},50)});
})();
</script>'''

BODY = [
('제비뽑기, 화면에서 바로 하기',
 '<p>종이를 접어 통에 넣는 제비뽑기를 화면에서 그대로 할 수 있어요. ‘제비뽑기 카드’에서 제비 수와 당첨 수를 정하고 ‘제비 섞기’를 누르면 번호가 적힌 카드가 깔려요. 한 사람씩 나와서 카드를 눌러 뒤집으면 ‘당첨’ 또는 ‘꽝’이 나와요. 당첨 글자와 꽝 글자는 ‘벌칙’, ‘통과’, ‘청소 당번’처럼 바꿀 수 있어요.</p>'
 '<p>‘위 명단 이름을 제비에 쓰기’를 켜면 카드마다 명단의 이름이 한 명씩 숨어 있어서, 발표 순서나 짝 정하기처럼 사람을 한 명씩 뽑을 때 좋아요. 교실 TV나 회의실 화면에 띄울 때는 ‘전체 화면’을 누르면 카드가 크게 보여요. 뒤집은 카드 수와 나온 당첨 수가 아래에 표시되고, ‘모두 뒤집기’로 한 번에 확인할 수도 있어요.</p>'),
('당첨자 추첨 — 이벤트·경품 추첨 공정하게 하는 법',
 '<p>SNS 댓글 이벤트나 모임 경품 추첨에서는 “정말 무작위였나?”가 가장 중요해요. 이 도구는 브라우저의 암호학적 난수(crypto.getRandomValues)로 섞고, 나머지 연산의 치우침까지 없앤 방식이라 모든 사람이 같은 확률로 뽑혀요. 공정하게 보이도록 하려면 다음처럼 진행하세요.</p>'
 '<ol><li>참여자 명단(댓글 아이디 등)을 공개된 곳에서 복사해 붙여 넣기 — 줄바꿈·쉼표·엑셀 한 열 모두 돼요.</li>'
 '<li>‘중복 이름 하나로’를 켜서 같은 사람이 여러 번 들어간 것을 정리하기(한 사람 한 번 원칙일 때).</li>'
 '<li>추첨 화면을 녹화하거나 라이브로 보여 주면서 ‘뽑기!’ 누르기.</li>'
 '<li>‘결과 복사’ 또는 ‘추첨 기록 저장(.txt)’으로 추첨 시각과 당첨자 목록을 남기고 공지에 붙이기.</li></ol>'
 '<p>1등·2등·3등처럼 경품이 여러 가지면 ‘등수별 경품 추첨’을 쓰세요. “1등 상품권 1”, “2등 커피 쿠폰 3”처럼 한 줄에 경품과 인원을 적으면 한 사람이 두 번 뽑히지 않게 한 번에 나눠 줘요. ‘낮은 등수부터 발표’를 켜면 3등부터 1등까지 차례로 하나씩 공개돼서 행운권 추첨처럼 긴장감 있게 진행할 수 있어요.</p>'),
('랜덤 숫자 뽑기·번호 추첨',
 '<p>‘번호 뽑기’ 탭에서 시작 번호와 끝 번호, 뽑을 개수를 넣으면 그 범위에서 겹치지 않는 숫자를 뽑아요. 1~45에서 6개를 뽑으면 로또 번호처럼 쓸 수 있고, 1~30에서 1개를 뽑으면 출석 번호로 발표자를 정할 수 있어요. ‘같은 번호 중복 허용’을 켜면 주사위를 여러 번 굴리듯 같은 숫자가 다시 나올 수 있어요. 번호는 작은 순으로 정렬하거나, 뽑힌 순서 그대로 볼 수 있어요.</p>'
 '<p>행사장 입장 번호표 추첨, 경품 응모권 번호 추첨, 시험 문항 번호 고르기처럼 사람 이름 대신 번호로 뽑아야 할 때 편해요. 1만 개까지 뽑을 수 있어서 큰 행사에도 쓸 수 있어요.</p>'),
('랜덤 자리 뽑기 — 교실·회식 자리 배치',
 '<p>‘랜덤 자리 뽑기’는 줄 수와 한 줄 자리 수를 정하면 명단의 사람을 자리에 무작위로 앉혀 자리표를 만들어 줘요. 교실이라면 맨 위가 칠판(교탁) 쪽이고, 비워 둘 자리 번호(예: 기둥 자리, 문 옆 자리)를 쉼표로 적으면 그 자리는 빼고 배치해요. 만든 자리표는 ‘자리표 인쇄’로 A4에 뽑아 게시하거나, ‘자리표 복사’로 엑셀에 그대로 붙여 넣을 수 있어요.</p>'
 '<p>회식·워크숍 테이블 배치, 시험장 좌석 배치, 동아리 모임 자리 정하기에도 똑같이 쓰면 돼요. 마음에 안 들면 ‘자리 뽑기’를 다시 누르면 새로 섞여요. 특정 학생을 앞자리에 고정해야 한다면 자리표를 만든 뒤 인쇄 전에 손으로 바꿔 적는 것이 가장 간단해요.</p>'),
('조 나누기 — 팀을 고르게 섞는 방법',
 '<p>‘조 나누기’는 명단을 섞은 뒤 한 명씩 돌아가며 조에 넣어서, 조마다 인원이 최대 1명 차이로 고르게 나뉘어요. 12명을 3조로 나누면 4명씩, 13명이면 5·4·4명이 돼요. 성별이나 실력을 고르게 맞추고 싶다면 그룹별로 따로 명단을 만들어 같은 조 개수로 두 번 나눈 뒤, 1조끼리·2조끼리 합치면 균형 잡힌 조가 돼요.</p>'
 '<p>조를 나눈 결과는 ‘결과 복사’로 단톡방에 바로 공유할 수 있어요. 발표 순서까지 정해야 하면 조 번호로 ‘번호 뽑기’를 한 번 더 하거나 돌림판 도구를 함께 써 보세요.</p>'),
('행운권·경품 추첨 진행 순서 (행사용)',
 '<ol><li><b>명단 준비</b> — 참가 신청서나 입장 명부를 엑셀로 정리한 뒤 이름(또는 번호) 열을 통째로 복사해 명단 칸에 붙여 넣어요. 동명이인이 있으면 “김민준(영업팀)”처럼 구분해 적어 두세요.</li>'
 '<li><b>경품 목록 입력</b> — ‘등수별 경품 추첨’에 경품과 인원을 적어요. 경품 수가 명단보다 많으면 알려 주니 미리 맞춰 보세요.</li>'
 '<li><b>리허설</b> — 행사 전에 한 번 눌러 보고 화면 크기와 글씨를 확인해요. 실제 추첨 전에는 새로고침해서 깨끗한 상태로 시작해요.</li>'
 '<li><b>발표</b> — ‘낮은 등수부터 발표’를 켜고 추첨하면 3등 → 2등 → 1등 순서로 한 줄씩 나타나요. 빔프로젝터에 띄우고 진행자가 이름을 불러 주면 돼요.</li>'
 '<li><b>기록 남기기</b> — ‘결과 복사’로 결과를 단톡방·공지에 올리고, 자리에 없는 당첨자가 있으면 미리 정한 규칙(예: 다시 뽑기)대로 진행해요.</li></ol>'
 '<p>행운권 번호로 추첨한다면 ‘번호 뽑기’에서 1~발급한 번호까지 범위를 넣고, 경품 수만큼 뽑아 번호를 부르는 방식이 가장 빨라요.</p>'),
('추첨 프로그램, 설치 없이 바로 쓰기',
 '<p>예전에는 경품 추첨이나 랜덤 뽑기를 하려면 추첨 프로그램을 내려받아 설치해야 했어요. 이 페이지는 인터넷 창에서 바로 돌아가서 회사·학교 컴퓨터처럼 설치가 막힌 곳에서도 쓸 수 있고, 휴대폰·태블릿에서도 똑같이 돼요. 명단과 결과는 이 기기 브라우저에서만 처리되고 서버로 보내지지 않아서, 직원 명단·학생 명단 같은 개인정보를 다룰 때도 부담이 적어요.</p>'
 '<p>자주 쓰는 명단은 메모장이나 엑셀에 보관해 두고 필요할 때 붙여 넣으면 돼요. 한 화면에서 제비뽑기, 당첨자 추첨, 번호 추첨, 조 나누기, 자리 뽑기를 모두 할 수 있어서 수업·회의·행사 준비를 한 번에 끝낼 수 있어요.</p>'),
('응모권 수만큼 확률 올리기 (가중치 추첨)',
 '<p>이벤트에서 댓글을 여러 번 달았거나 구매 금액에 따라 응모권을 여러 장 준 경우, 명단에 “김민준*3”처럼 이름 뒤에 *숫자를 붙이면 그 사람의 당첨 확률이 응모권 수만큼 높아져요. 같은 이름을 여러 줄 적어도 자동으로 합쳐 세요. 등수별 경품 추첨에서는 확률만 높아지고 한 사람이 두 번 당첨되지는 않아요. 추첨이 끝나면 ‘CSV 저장’으로 등수·당첨자·추첨 시각이 담긴 엑셀 파일을 받아 증빙으로 남길 수 있어요.</p>'),
('순서 정하기·짝 짓기·대진표',
 '<p>‘순서·짝 정하기’는 명단 전체를 한 번에 섞어 1번부터 끝번까지 순서를 정하거나, 2명씩 짝을 짓거나, 토너먼트 1라운드 대진표(1경기 A vs B…)를 만들어 줘요. 인원이 홀수면 마지막 사람은 부전승으로 표시돼요. 발표 순서, 청소 순번, 짝 활동, 탁구·배드민턴·보드게임 대회 대진에 바로 쓸 수 있어요.</p>'),
('뽑힌 사람 빼고 이어 뽑기',
 '<p>한 명씩 발표자를 뽑거나, 오늘 뽑힌 사람은 다음 판에서 빼야 할 때는 아래 ‘뽑힌 사람은 명단에서 빼고 다음에 이어 뽑기’를 켜세요. ‘명단에서 뽑기’로 뽑을 때마다 당첨된 사람이 명단 칸에서 자동으로 지워지고, 결과 아래에 남은 인원이 표시돼요. 모두 한 번씩 뽑힐 때까지 반복하면 자연스럽게 순서 정하기가 돼요. 처음 명단이 필요하면 미리 메모장에 복사해 두세요.</p>'),
]

FAQ = [
('제비뽑기 카드는 몇 장까지 돼요?', '숫자 제비는 60장까지, 이름 제비는 명단 인원만큼 만들어요. 카드를 누르면 한 장씩 뒤집히고 ‘모두 뒤집기’로 한 번에 볼 수도 있어요.'),
('당첨자 추첨 결과를 증빙할 수 있나요?', '‘추첨 기록 저장(.txt)’을 누르면 추첨 시각과 결과가 파일로 남아요. 추첨 화면을 녹화해 함께 공지하면 더 믿을 수 있어요.'),
('한 사람이 여러 경품에 당첨될 수 있나요?', '등수별 경품 추첨에서는 한 사람이 한 번만 뽑혀요. 같은 사람이 여러 번 응모한 만큼 확률을 높이고 싶다면 ‘중복 이름 하나로’를 끄고 명단에 여러 번 넣으세요.'),
('랜덤 자리 뽑기에서 빈자리를 만들 수 있나요?', '‘비울 자리 번호’에 자리 번호를 쉼표로 적으면 그 자리는 빈자리로 두고 나머지에 앉혀요. 자리 번호는 왼쪽 위부터 1번이에요.'),
('자리표를 인쇄할 수 있나요?', '‘자리표 인쇄’를 누르면 칠판 위치와 이름이 적힌 자리표가 새 창에 열리고 인쇄 창이 떠요. PDF로 저장하려면 인쇄 대상을 ‘PDF로 저장’으로 고르세요.'),
('뽑힌 사람을 빼고 다시 뽑으려면요?', '‘뽑힌 사람은 명단에서 빼고 다음에 이어 뽑기’를 켜면 당첨된 사람이 명단에서 자동으로 지워져요.'),
('휴대폰에서도 제비뽑기가 되나요?', '네, 카드를 손가락으로 눌러 뒤집으면 돼요. 당첨 카드가 나오면 휴대폰이 짧게 진동해요(지원하는 기기만).'),
('엑셀 명단을 그대로 붙여 넣어도 되나요?', '엑셀에서 이름 한 열을 복사해 붙여 넣으면 줄마다 한 사람으로 읽어요. 쉼표·탭으로 구분된 명단도 돼요. 이름 앞뒤 빈칸은 자동으로 정리해요.'),
('랜덤 숫자 뽑기는 몇 개까지 돼요?', '중복 없이 뽑을 때는 범위 안의 숫자 개수까지, 중복을 허용하면 한 번에 1만 개까지 뽑을 수 있어요. 결과는 복사하거나 txt 파일로 저장할 수 있어요.'),
('댓글 이벤트 당첨자도 뽑을 수 있나요?', '댓글 작성자 아이디를 복사해 명단 칸에 붙여 넣으면 돼요. 한 사람이 댓글을 여러 번 달았다면 ‘중복 이름 하나로’를 켜서 한 번씩만 들어가게 하세요.'),
]

H2 = '제비뽑기·당첨자 추첨 더 알아보기 — 경품 추첨·자리 뽑기·조 나누기'

if __name__ == '__main__':
    print(boost('text/random-pick.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2))
