#!/usr/bin/env python3
"""사다리 타기(/text/ladder.html) 보강 — 2027-01-03
경쟁 확인(브라우저로 직접 열어 봄): OJJ 사다리타기(2~30명, 인원 선택→이름·당첨 입력→GO 버튼·전체 확인, 가로 스크롤),
 devcomma 사다리타기(순차 공개·전체화면·결과 복사·세로 단계·복잡도·결과 섞기), 앱 사다리타기(당첨 개수·속도·빈도·다크).
기존: 12명까지, 캔버스 900px 고정(휴대폰에서 작음), 갈색 톤.
+10%: 30명까지, 휴대폰 맞춤 SVG(인원 많으면 가로 스크롤), 당첨 개수만 정하면 결과 자동, 상황별 틀(커피·점심·발표 순서·청소·벌칙),
 속도·가로줄 양 조절, 이름 누르면 한 명씩 / 순서대로 자동 / 한꺼번에, 전체화면, 결과 복사, 그림 저장, 최근 설정 기억.
검색어(네이버 2027-01): 사다리타기 274,100 / 사다리게임 138,300 / 사다리타기게임 136,000 / 제비뽑기 88,300 / 네이버사다리타기 26,330 / 내기게임 2,130."""
import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost, _tpkg_file

SRC = _tpkg_file('text/ladder.html')
a = SRC.find('<section class="card tool" id="tool">'); b = SRC.find('</section>', a) + len('</section>')
OLD_TOOL = SRC[a:b]
m = [x for x in re.finditer(r'<script>([\s\S]*?)</script>', SRC) if 'rungs' in x.group(1)][0]
OLD_JS = m.group(0)

TOOL = r'''<section class="card tool ld" id="tool">
<div class="ld-set">
 <div class="ld-row"><span>인원</span><div class="ld-step"><button type="button" data-n="-1" aria-label="한 명 빼기">−</button><b id="ldN">5</b><button type="button" data-n="1" aria-label="한 명 더하기">+</button></div><span class="note">2~30명</span></div>
 <div class="ld-tpl" id="ldTpl"><button type="button" data-t="win" class="on">당첨·꽝</button><button type="button" data-t="coffee">커피 내기</button><button type="button" data-t="lunch">점심 메뉴</button><button type="button" data-t="order">발표 순서</button><button type="button" data-t="clean">청소 구역</button><button type="button" data-t="pen">벌칙</button></div>
 <div class="ld-row" id="ldWinRow"><span>당첨 개수</span><div class="ld-step"><button type="button" data-w="-1" aria-label="당첨 하나 빼기">−</button><b id="ldW">1</b><button type="button" data-w="1" aria-label="당첨 하나 더하기">+</button></div><span class="note">나머지는 꽝</span></div>
 <div class="grid g2"><div class="f"><label for="pl">참가자 (쉼표·줄바꿈)</label><textarea id="pl" rows="2">민준, 서연, 도윤, 하은, 시우</textarea></div><div class="f"><label for="rs">결과 (모자라면 ‘꽝’, 섞어서 놓여요)</label><textarea id="rs" rows="2">당첨, 꽝, 꽝, 꽝, 꽝</textarea></div></div>
 <details class="ld-opt"><summary>옵션 (속도·가로줄·가리기)</summary>
  <div class="ld-row"><span>속도</span><div class="ld-seg" id="ldSp"><button type="button" data-v="2400">느리게</button><button type="button" data-v="1500" class="on">보통</button><button type="button" data-v="700">빠르게</button></div></div>
  <div class="ld-row"><span>가로줄</span><div class="ld-seg" id="ldDen"><button type="button" data-v="0.6">적게</button><button type="button" data-v="1" class="on">보통</button><button type="button" data-v="1.6">많이</button></div></div>
  <label class="chk"><input type="checkbox" id="hide" checked> 결과 가리고 시작</label>
 </details>
 <div class="btns"><button class="btn dl" id="mk" type="button">사다리 새로 만들기</button><button class="btn" id="auto" type="button">한 명씩 자동</button><button class="btn" id="all" type="button">한꺼번에 결과</button></div>
</div>
<div class="ld-stage" id="ldStage"><div class="ld-fs"><button type="button" id="ldFs">⛶ 크게 보기</button></div><div class="ld-scroll" id="ldScroll"><svg id="ldSvg" role="img" aria-label="사다리"></svg></div><p class="ld-tip">위쪽 이름을 누르면 그 사람 길이 내려가요</p></div>
<div id="out" class="ld-out" hidden></div>
<div class="btns"><button class="btn ghost" id="cp" type="button">결과 복사</button><button class="btn ghost" id="png" type="button">그림 저장(PNG)</button></div>
<style>
.ld-set{display:flex;flex-direction:column;gap:8px}
.ld-row{display:flex;align-items:center;gap:10px;flex-wrap:wrap;font-size:14px}
.ld-row>span:first-child{min-width:64px;color:#4E5968}
.ld-step{display:flex;align-items:center;border:1px solid #DCDFF3;border-radius:10px;overflow:hidden}
.ld-step button{width:36px;height:34px;border:0;background:#F4F5FC;font-size:18px;cursor:pointer;color:#2B3160}
.ld-step b{min-width:38px;text-align:center;font-weight:500;font-size:16px}
.ld-tpl,.ld-seg{display:flex;gap:6px;flex-wrap:wrap}
.ld-tpl button,.ld-seg button{font:inherit;font-size:13px;padding:6px 12px;border-radius:999px;border:1px solid #DCDFF3;background:#fff;cursor:pointer;color:#333}
.ld-tpl button.on,.ld-seg button.on{border-color:#5157D6;background:#EEF0FF;color:#2F33A6}
.ld-opt summary{cursor:pointer;font-size:13px;color:#5157D6;padding:4px 0}
.ld-opt .ld-row{margin-top:6px}
.ld-stage{position:relative;margin-top:12px;border-radius:16px;background:linear-gradient(180deg,#F5F6FF,#EEF1FD);border:1px solid #DDE1F6;padding:36px 6px 8px}
.ld-stage:fullscreen{background:#F5F6FF;display:flex;flex-direction:column;justify-content:center;padding:20px}
.ld-fs{position:absolute;right:8px;top:6px;z-index:2}.ld-fs button{font:inherit;font-size:12px;padding:4px 9px;border-radius:8px;border:1px solid #DCDFF3;background:#fff;cursor:pointer;color:#4E5968}
.ld-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
.ld-scroll svg{display:block;margin:0 auto}
.ld-scroll .nm{cursor:pointer}
.ld-tip{margin:4px 0 0;text-align:center;font-size:12px;color:#6B7192}
.ld-out{margin-top:12px;display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:6px}
.ld-out div{border:1px solid #E5E8F3;border-radius:12px;padding:8px 10px;background:#fff;font-size:14px;display:flex;align-items:center;gap:8px}
.ld-out i{width:12px;height:12px;border-radius:50%;flex:none}
.ld-out b{font-weight:500;margin-left:auto;color:#2F33A6}
.ld-out div.win{border-color:#F2B8B5;background:#FFF5F4}.ld-out div.win b{color:#C8463D}
</style>
</section>'''

JS = r'''<script>
(function(){var $=HL.$,$$=HL.$$;var svg=$('#ldSvg');var NS='http://www.w3.org/2000/svg';
var COL=['#5157D6','#E0684F','#2A9D8F','#C2185B','#E0A100','#3A7BD5','#8E5BA8','#2E7D32','#D2691E','#00838F','#6D4C41','#5C6BC0','#AD1457','#558B2F','#EF6C00','#0277BD','#7B1FA2','#C62828','#00695C','#4527A0','#9E9D24','#283593','#D84315','#37474F','#1565C0','#6A1B9A','#2E7D32','#BF360C','#00897B','#4E342E'];
var P=[],R=[],rungs=[],shown={},hideRes=true,busy=false,SP=1500,DEN=1,W=0,H=0,top=58,bot=0,GAP=0,TPL='win';
var TP={win:null,coffee:['커피 쏘기'],lunch:['김치찌개','돈가스','비빔밥','짜장면','쌀국수','햄버거','초밥','떡볶이'],order:null,clean:['교실 바닥','칠판','창문','복도','분리수거','화장실','책상 정리','신발장'],pen:['노래 한 곡','애교 3초','커피 심부름','엉덩이로 이름 쓰기','꽝(통과)','설거지','팔굽혀펴기 10개','칭찬 3개 하기']};
function rnd(n){var a=new Uint32Array(1);crypto.getRandomValues(a);return a[0]%n}
function parse(s){return s.split(/[\n,，]+/).map(function(x){return x.trim()}).filter(Boolean)}
function shuffle(a){for(var i=a.length-1;i>0;i--){var j=rnd(i+1),t=a[i];a[i]=a[j];a[j]=t}return a}
function n(){return Math.max(2,Math.min(30,+$('#ldN').textContent))}
function setN(k){k=Math.max(2,Math.min(30,k));$('#ldN').textContent=k;var p=parse($('#pl').value);while(p.length<k)p.push('참가자'+(p.length+1));$('#pl').value=p.slice(0,k).join(', ');fill()}
function fill(){var k=n(),r;if(TPL==='win'){var w=Math.max(1,Math.min(k-1,+$('#ldW').textContent));$('#ldW').textContent=w;r=[];for(var i=0;i<k;i++)r.push(i<w?'당첨':'꽝')}
 else if(TPL==='coffee'){r=['커피 쏘기'];while(r.length<k)r.push('꽝')}else if(TPL==='order'){r=[];for(i=1;i<=k;i++)r.push(i+'번')}
 else{r=TP[TPL].slice(0,k);while(r.length<k)r.push('꽝')}$('#rs').value=r.join(', ');$('#ldWinRow').style.display=TPL==='win'?'':'none';make()}
function xs(i){return GAP/2+GAP*i}
function el(t,a,p){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);(p||svg).appendChild(e);return e}
function make(){if(busy)return;P=parse($('#pl').value).slice(0,30);if(P.length<2){HL.toast('참가자를 2명 이상 넣어 주세요');return}$('#ldN').textContent=P.length;
 R=parse($('#rs').value);while(R.length<P.length)R.push('꽝');R=shuffle(R.slice(0,P.length));
 var wrap=$('#ldScroll').clientWidth||340;GAP=Math.max(58,Math.min(110,wrap/P.length));W=GAP*P.length;H=Math.max(380,Math.min(560,300+P.length*10));bot=H-64;
 rungs=[];var rows=Math.round((12+P.length*1.5)*DEN);for(var r=0;r<rows;r++){var y=top+26+(bot-top-52)*r/(rows-1);var used={};var cnt=1+rnd(Math.max(1,Math.ceil(P.length/2.5)));for(var k=0;k<cnt;k++){var i=rnd(P.length-1);if(used[i]||used[i-1]||used[i+1])continue;if(rungs.some(function(q){return Math.abs(q.i-i)<=1&&Math.abs(q.y-y)<16}))continue;used[i]=1;rungs.push({i:i,y:y})}}
 for(var g=0;g<P.length-1;g++)if(!rungs.some(function(x){return x.i===g}))rungs.push({i:g,y:top+34+rnd(bot-top-68)});
 rungs.sort(function(a,b){return a.y-b.y});shown={};hideRes=$('#hide').checked;$('#out').hidden=true;draw();
 try{HL.store.set('ld:v',{p:$('#pl').value,r:$('#rs').value,t:TPL,w:$('#ldW').textContent})}catch(e){}}
function path(i){var pts=[[xs(i),top]],cur=i;rungs.forEach(function(r){if(r.i===cur){pts.push([xs(cur),r.y]);cur++;pts.push([xs(cur),r.y])}else if(r.i===cur-1){pts.push([xs(cur),r.y]);cur--;pts.push([xs(cur),r.y])}});pts.push([xs(cur),bot]);return {pts:pts,end:cur}}
function draw(){svg.innerHTML='';svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.setAttribute('width',W);svg.setAttribute('height',H);
 var g=el('g',{stroke:'#B9BEE6','stroke-width':4,'stroke-linecap':'round'});P.forEach(function(_,i){el('line',{x1:xs(i),y1:top,x2:xs(i),y2:bot},g)});rungs.forEach(function(r){el('line',{x1:xs(r.i),y1:r.y,x2:xs(r.i+1),y2:r.y},g)});
 var ends={};Object.keys(shown).forEach(function(k){var pp=path(+k);el('polyline',{points:pp.pts.map(function(p){return p.join(',')}).join(' '),fill:'none',stroke:COL[k%30],'stroke-width':6,'stroke-linejoin':'round','stroke-linecap':'round'});ends[pp.end]=+k});
 P.forEach(function(p,i){var gg=el('g',{class:'nm','data-i':i});el('circle',{cx:xs(i),cy:top-26,r:Math.min(24,GAP/2-4),fill:COL[i%30],opacity:shown[i]?1:.92},gg);var t=el('text',{x:xs(i),y:top-21,'text-anchor':'middle',fill:'#fff','font-size':p.length>3?11.5:14,'font-weight':600},gg);t.textContent=p.slice(0,5)});
 R.forEach(function(r,i){var vis=!hideRes||ends[i]!=null,k=ends[i],win=/당첨|쏘기|벌칙/.test(r)&&r!=='꽝';var bw=Math.min(GAP-8,96);
  el('rect',{x:xs(i)-bw/2,y:bot+10,width:bw,height:34,rx:9,fill:vis?(k!=null?COL[k%30]:(win?'#FFE9E6':'#fff')):'#DDE1F6',stroke:vis&&k==null?(win?'#F2B8B5':'#DCDFF3'):'none'});
  var t=el('text',{x:xs(i),y:bot+32,'text-anchor':'middle','font-size':r.length>4?11.5:13.5,'font-weight':500,fill:vis?(k!=null?'#fff':(win?'#C8463D':'#2B3160')):'#8C92B8'});t.textContent=vis?r.slice(0,7):'?'});}
function run(i){return new Promise(function(res){if(shown[i])return res(path(i).end);busy=true;var pp=path(i),L=0,seg=[];for(var j=1;j<pp.pts.length;j++){var d=Math.abs(pp.pts[j][0]-pp.pts[j-1][0])+Math.abs(pp.pts[j][1]-pp.pts[j-1][1]);seg.push(d);L+=d}
 var line=el('polyline',{points:'',fill:'none',stroke:COL[i%30],'stroke-width':6,'stroke-linejoin':'round','stroke-linecap':'round'});var st=performance.now();
 (function f(now){var t=Math.min(1,(now-st)/SP),lim=L*t,acc=0,out=[pp.pts[0]];for(var j=1;j<pp.pts.length;j++){if(acc+seg[j-1]>=lim){var q=(lim-acc)/seg[j-1];out.push([pp.pts[j-1][0]+(pp.pts[j][0]-pp.pts[j-1][0])*q,pp.pts[j-1][1]+(pp.pts[j][1]-pp.pts[j-1][1])*q]);break}out.push(pp.pts[j]);acc+=seg[j-1]}
  line.setAttribute('points',out.map(function(p){return p.join(',')}).join(' '));var sc=$('#ldScroll'),lx=out[out.length-1][0];if(sc.scrollWidth>sc.clientWidth)sc.scrollLeft=lx-sc.clientWidth/2;
  if(t<1)requestAnimationFrame(f);else{shown[i]=1;busy=false;draw();res(pp.end)}})(st)})}
function result(){var o=P.map(function(p,i){var e=path(i).end;return [p,R[e],i]});$('#out').hidden=false;$('#out').innerHTML=o.map(function(x){var win=x[1]!=='꽝'&&TPL!=='order'&&TPL!=='lunch'&&TPL!=='clean';return '<div class="'+(win?'win':'')+'"><i style="background:'+COL[x[2]%30]+'"></i>'+HL.esc(x[0])+'<b>'+HL.esc(x[1])+'</b></div>'}).join('');return o}
svg.addEventListener('click',function(e){var g=e.target.closest('.nm');if(!g||busy)return;var i=+g.getAttribute('data-i');run(i).then(function(end){HL.toast(P[i]+' → '+R[end]);if(Object.keys(shown).length===P.length)result()})});
$('#mk').onclick=make;
$('#auto').onclick=async function(){if(busy)return;for(var i=0;i<P.length;i++)if(!shown[i]){var e=await run(i);HL.toast(P[i]+' → '+R[e]);await new Promise(function(r){setTimeout(r,350)})}result()};
$('#all').onclick=function(){if(busy)return;P.forEach(function(_,i){shown[i]=1});draw();result()};
$('#cp').onclick=function(){var t=P.map(function(p,i){return p+' → '+R[path(i).end]}).join('\n');(navigator.clipboard?navigator.clipboard.writeText('사다리 타기 결과\n'+t):Promise.reject()).then(function(){HL.toast('결과를 복사했어요')}).catch(function(){})};
$('#png').onclick=function(){var s=new XMLSerializer().serializeToString(svg),img=new Image(),cv=document.createElement('canvas');cv.width=W*2;cv.height=H*2;img.onload=function(){var c=cv.getContext('2d');c.fillStyle='#F5F6FF';c.fillRect(0,0,cv.width,cv.height);c.drawImage(img,0,0,cv.width,cv.height);cv.toBlob(function(b){HL.download(b,'사다리_'+HL.stamp()+'.png')})};img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(s.replace('<svg','<svg xmlns="http://www.w3.org/2000/svg" font-family="Pretendard,sans-serif"'))};
$('#ldFs').onclick=function(){var s=$('#ldStage');if(document.fullscreenElement)document.exitFullscreen();else if(s.requestFullscreen)s.requestFullscreen().then(function(){setTimeout(make,200)}).catch(function(){})};
$$('.ld-step [data-n]').forEach(function(b){b.onclick=function(){setN(n()+(+b.dataset.n))}});
$$('.ld-step [data-w]').forEach(function(b){b.onclick=function(){$('#ldW').textContent=Math.max(1,Math.min(n()-1,+$('#ldW').textContent+(+b.dataset.w)));fill()}});
$$('#ldTpl button').forEach(function(b){b.onclick=function(){TPL=b.dataset.t;$$('#ldTpl button').forEach(function(x){x.classList.toggle('on',x===b)});fill()}});
$$('#ldSp button').forEach(function(b){b.onclick=function(){SP=+b.dataset.v;$$('#ldSp button').forEach(function(x){x.classList.toggle('on',x===b)})}});
$$('#ldDen button').forEach(function(b){b.onclick=function(){DEN=+b.dataset.v;$$('#ldDen button').forEach(function(x){x.classList.toggle('on',x===b)});make()}});
$('#pl').addEventListener('change',function(){$('#ldN').textContent=Math.max(2,parse(this.value).length);if(TPL!=='win'||parse($('#rs').value).length!==parse(this.value).length)fill();else make()});
$('#rs').addEventListener('change',make);$('#hide').addEventListener('change',make);
try{var sv=HL.store.get('ld:v',null);if(sv){$('#pl').value=sv.p;$('#rs').value=sv.r;TPL=sv.t||'win';$('#ldW').textContent=sv.w||1;$$('#ldTpl button').forEach(function(x){x.classList.toggle('on',x.dataset.t===TPL)});$('#ldWinRow').style.display=TPL==='win'?'':'none'}}catch(e){}
$('#ldN').textContent=Math.max(2,parse($('#pl').value).length);make();
window.addEventListener('resize',function(){if(!busy&&!Object.keys(shown).length)make()});
})();
</script>'''

BODY = [
    ('사다리타기 게임 하는 법', '<p>인원을 정하고(2~30명) 참가자 이름을 적은 다음, <b>당첨 개수</b>만 정하면 결과 칸이 ‘당첨’과 ‘꽝’으로 자동으로 채워져요. 커피 내기, 점심 메뉴, 발표 순서, 청소 구역, 벌칙 버튼을 누르면 상황에 맞는 결과가 한 번에 들어가요. 결과는 사다리를 만들 때마다 무작위로 섞여서 놓이기 때문에 적은 순서와 상관없어요.</p>'
     '<p>사다리가 그려지면 위쪽 동그라미(이름)를 누르세요. 그 사람 색깔로 길이 한 칸씩 내려가고, 도착한 칸의 결과가 열려요. ‘한 명씩 자동’은 첫 사람부터 차례로 내려가고, ‘한꺼번에 결과’는 모든 길을 바로 보여 준 뒤 아래에 이름과 결과를 정리해 줘요. 모임에서는 ‘⛶ 크게 보기’로 화면을 꽉 채워 띄우면 모두가 같이 보기 좋아요.</p>'),
    ('인원이 많을 때 — 30명까지', '<p>한 반이나 동아리처럼 인원이 많아도 30명까지 한 번에 사다리를 만들 수 있어요. 휴대폰에서는 사람 사이 간격을 일정하게 유지하고, 화면보다 넓어지면 옆으로 밀어서 볼 수 있어요. 길이 내려가는 동안에는 화면이 길을 따라 자동으로 움직여요. 30명이 넘으면 두 번에 나눠 하거나, 룰렛·제비뽑기 도구로 뽑는 방법이 편해요.</p>'),
    ('당첨 개수·상황별 틀', '<ul><li><b>당첨·꽝</b>: 당첨 개수만큼 ‘당첨’, 나머지는 ‘꽝’. 10명 중 2명이 커피를 사는 식으로 써요.</li><li><b>커피 내기</b>: 한 명만 ‘커피 쏘기’, 나머지는 꽝.</li><li><b>점심 메뉴</b>: 김치찌개·돈가스·비빔밥 같은 메뉴가 들어가요. 메뉴는 결과 칸에서 바로 고칠 수 있어요.</li><li><b>발표 순서</b>: 1번부터 인원수까지 순서가 들어가 누가 몇 번째인지 정해요.</li><li><b>청소 구역</b>: 교실 바닥·칠판·창문 같은 구역을 나눠요.</li><li><b>벌칙</b>: 노래 한 곡, 애교 3초처럼 가벼운 벌칙이 들어가요.</li></ul>'),
    ('속도·가로줄 양 옵션', '<p>‘옵션’에서 길이 내려가는 속도를 느리게·보통·빠르게로 바꿀 수 있어요. 긴장감을 주고 싶으면 느리게, 인원이 많으면 빠르게가 좋아요. 가로줄을 ‘많이’로 바꾸면 길이 더 복잡하게 꺾여서 결과를 눈으로 따라가며 맞히기 어려워져요. ‘결과 가리고 시작’을 끄면 처음부터 결과 칸이 보이는 사다리가 돼요.</p>'),
    ('공정한가요? 결과가 겹치지 않는 이유', '<p>가로줄 위치와 결과를 놓는 순서는 모두 브라우저의 암호용 난수(crypto.getRandomValues)로 정해요. 누가 사다리를 그려도 손을 쓸 수 없고, ‘사다리 새로 만들기’를 누를 때마다 완전히 새로 정해져요. 가로줄은 이웃한 두 세로줄의 자리를 맞바꾸는 것과 같아서, 가로줄이 몇 개든 모든 사람이 서로 다른 결과 칸에 한 명씩 도착해요. 같은 높이에서 바로 옆 칸에 가로줄이 붙지 않게 해서 길이 두 갈래로 갈리는 일도 없어요.</p>'),
    ('결과 복사·그림 저장', '<p>‘결과 복사’를 누르면 “민준 → 당첨”처럼 이름과 결과가 줄마다 정리된 글이 복사돼 단톡방에 바로 붙여 넣을 수 있어요. ‘그림 저장’은 지금 사다리 그림을 PNG로 내려받아요. 모든 길을 연 뒤 저장하면 누가 어디로 갔는지 증거로 남길 수 있어요. 마지막에 쓴 이름과 결과는 이 기기에 저장돼서 다음에 열면 그대로 나와요.</p>'),
    ('사다리타기로 정하면 좋은 일', '<ul><li>회사·모임에서 커피나 간식을 누가 살지</li><li>점심 메뉴를 못 정할 때</li><li>수업 발표 순서, 자리 배치, 청소 당번</li><li>여행에서 방 배정, 운전 순서</li><li>가족 모임 설거지·심부름 당번</li><li>유튜브·방송 이벤트 당첨자 뽑기</li></ul>'
     '<p>결과가 사람 수만큼 있는 일은 사다리가, 여러 명 중 한 명만 뽑는 일은 룰렛이나 랜덤 뽑기가 더 빨라요.</p>'),
    ('사다리타기·제비뽑기·룰렛 차이', '<p><b>사다리타기</b>는 참가자 모두에게 결과를 하나씩 나눠 줄 때 좋아요. 모두가 길을 따라가는 과정을 같이 보기 때문에 결과에 수긍하기 쉬워요. <b>제비뽑기</b>는 종이 대신 화면에서 한 장씩 뽑는 방식이라 순서대로 한 명씩 뽑을 때 편하고, <b>룰렛</b>은 한 번 돌려 하나를 고를 때 가장 빨라요. 뽑은 사람을 빼고 계속 뽑는 제비뽑기가 필요하면 랜덤 뽑기 도구를 쓰세요.</p>'),
    ('인원별 사다리 만드는 요령', '<p><b>2~5명</b>은 가로줄 ‘보통’이면 충분하고, 속도를 ‘느리게’로 두면 한 명씩 내려갈 때 긴장감이 살아나요. <b>6~12명</b>은 회식·수업에서 가장 많이 쓰는 인원이라 ‘크게 보기’로 띄운 뒤 한 명씩 자동으로 진행하면 좋아요. <b>13~30명</b>은 휴대폰에서는 옆으로 밀어서 보고, 큰 화면이 있으면 크게 보기로 전체를 보여 주세요. 인원이 많을수록 가로줄을 ‘많이’로 바꾸면 결과를 눈으로 미리 따라가기 어려워져요.</p>'
     '<p>이름은 다섯 글자까지 동그라미에 보이고, 결과는 일곱 글자까지 보여요. 긴 이름은 줄여 쓰거나 별명으로 적으면 잘 보여요. 같은 이름이 둘이면 ‘민준A, 민준B’처럼 구분해 주세요.</p>'),
    ('회식·수업에서 쓰는 순서', '<ol><li>인원을 맞추고 이름을 적어요. 단톡방 이름 목록을 복사해 붙여 넣으면 빨라요.</li><li>상황에 맞는 틀(커피 내기·발표 순서 등)을 누르거나 결과를 직접 적어요.</li><li>‘사다리 새로 만들기’를 모두가 보는 앞에서 눌러요.</li><li>한 명씩 이름을 눌러 직접 내려가게 하거나 ‘한 명씩 자동’으로 진행해요.</li><li>끝나면 ‘결과 복사’로 단톡방에 올리고, 필요하면 그림을 저장해 둬요.</li></ol>'
     '<p>결과를 정하기 전에 참가자 모두가 규칙(당첨이 무엇을 하는지)에 동의하고 시작하면 뒤탈이 없어요. 돈이 걸린 내기나 도박에는 쓰지 마세요.</p>'),
    ('종이 사다리와 무엇이 다를까', '<p>종이에 사다리를 그리면 그린 사람이 결과를 미리 알고 줄을 놓는다는 의심을 받기 쉽고, 인원이 많으면 그리는 데만 한참 걸려요. 온라인 사다리타기는 몇 초 만에 30명짜리 사다리가 만들어지고, 가로줄도 컴퓨터가 무작위로 놓아서 그런 시비가 없어요. 길이 내려가는 모습을 애니메이션으로 보여 주니 회식·수업·방송에서 분위기를 띄우기도 좋아요. 네이버 검색창의 사다리타기처럼 바로 쓸 수 있으면서, 당첨 개수·상황별 틀·속도·크게 보기·결과 복사 같은 기능을 더했어요.</p>'),
]

FAQ = [
    ('사다리타기는 몇 명까지 돼요?', '2명부터 30명까지 한 번에 할 수 있어요. 휴대폰에서 인원이 많으면 옆으로 밀어서 봐요.'),
    ('당첨 개수를 정할 수 있어요?', '‘당첨·꽝’에서 당첨 개수를 정하면 나머지는 자동으로 꽝이 돼요.'),
    ('결과는 적은 순서대로 놓이나요?', '아니요. 사다리를 만들 때마다 결과 칸이 무작위로 섞여요.'),
    ('조작할 수 있나요?', '가로줄과 결과 위치는 모두 무작위 난수로 정해서 누구도 미리 알 수 없어요.'),
    ('한 번에 결과를 다 볼 수 있어요?', '‘한꺼번에 결과’를 누르면 모든 길과 결과 목록이 바로 나와요.'),
    ('큰 화면에 띄울 수 있어요?', '‘⛶ 크게 보기’를 누르면 사다리가 화면 전체로 커져요.'),
    ('결과를 카톡으로 보낼 수 있어요?', '‘결과 복사’로 이름 → 결과 목록을 복사해 붙여 넣으면 돼요.'),
    ('네이버 사다리타기와 같은 방식이에요?', '네, 이름을 누르면 길이 내려가는 같은 방식이에요. 30명까지, 당첨 개수·속도·상황별 틀을 더했어요.'),
]

if __name__ == '__main__':
    boost('text/ladder.html', subs=[(OLD_TOOL, TOOL), (OLD_JS, JS)], body=BODY, faq=FAQ, h2='사다리타기 게임 더 알아보기')
