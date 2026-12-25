# -*- coding: utf-8 -*-
"""홍라이프 도구 — 작명 도구 (사주 오행 + 발음오행 + 순우리말·태명)
생년월일시로 일주·년주와 오행 분포를 계산(검증된 율리우스적일 공식, 기준일 2043-09-18=갑자)해
부족한 오행을 보완하는 한자 이름, 순우리말 이름(뜻), 태명을 추천. 참고·재미용."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

NM_CSS = """<style>
.nm{--b:#7C3AED;--bg:#F7F5FC;--line:#E7E3F0;--ink:#241B33;--sub:#6B6478}
.nm,.nm *{box-sizing:border-box}
.nm-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px;margin:12px 0}
.nm-row{display:flex;flex-wrap:wrap;gap:10px}
.nm-f{flex:1;min-width:140px}
.nm-f label{display:block;font-size:12px;color:var(--sub);font-weight:700;margin-bottom:4px}
.nm-in,.nm-sel{width:100%;border:1px solid var(--line);border-radius:11px;padding:11px 12px;font-size:15px;font-family:inherit;background:#fff}
.nm-chips{display:flex;flex-wrap:wrap;gap:7px;margin-top:6px}
.nm-chip{border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:7px 13px;font-size:14px;font-weight:700;cursor:pointer;font-family:inherit}
.nm-chip[aria-pressed=true]{background:var(--b);border-color:var(--b);color:#fff}
.nm-btn{border:0;background:var(--b);color:#fff;border-radius:12px;padding:13px 20px;font-size:16px;font-weight:800;cursor:pointer;font-family:inherit;width:100%}
.nm-btn.gh{background:#fff;color:var(--ink);border:1px solid var(--line);width:auto;padding:9px 14px;font-size:14px}
.nm-h{font-size:17px;margin:0 0 10px;font-weight:800}
.nm-ohx{display:flex;gap:6px;margin:8px 0}
.nm-oh{flex:1;text-align:center;border-radius:10px;padding:9px 4px;font-size:13px;font-weight:800;color:#fff}
.nm-oh small{display:block;font-size:17px;margin-top:2px}
.nm-note{font-size:13px;color:var(--sub);background:var(--bg);border-radius:10px;padding:10px 12px;margin-top:8px}
.nm-name{border:1px solid var(--line);border-radius:14px;padding:13px 15px;margin:9px 0;background:#fff}
.nm-name.best{border-color:var(--b);box-shadow:0 2px 10px rgba(124,58,237,.12)}
.nm-name .ko{font-size:22px;font-weight:800;color:var(--ink)}
.nm-name .ha{font-size:16px;color:var(--b);font-weight:700;margin-left:8px}
.nm-name .mean{font-size:14px;color:var(--sub);margin-top:5px;line-height:1.5}
.nm-tag{display:inline-block;font-size:11px;font-weight:800;color:#fff;border-radius:999px;padding:2px 8px;margin-right:4px}
.nm-wul{display:flex;flex-wrap:wrap;gap:8px}
.nm-wul>div{flex:1;min-width:150px;border:1px solid var(--line);border-radius:12px;padding:11px 13px}
.nm-wul .ko{font-size:18px;font-weight:800;color:var(--ink)}
.nm-wul .mean{font-size:13px;color:var(--sub);margin-top:3px}
.nm-hide{display:none}
.nm-toast{position:fixed;left:50%;bottom:26px;transform:translateX(-50%) translateY(20px);background:#241B33;color:#fff;padding:10px 17px;border-radius:999px;font-size:14px;font-weight:700;opacity:0;pointer-events:none;transition:.25s;z-index:60}
.nm-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
</style>"""

NM_HTML = NM_CSS + """
<div class="nm" id="nm">
 <div class="nm-card">
  <h2 class="nm-h">아이 정보</h2>
  <div class="nm-row">
   <div class="nm-f" style="max-width:120px"><label>성(姓)</label><input class="nm-in" id="nmSung" placeholder="예: 김" maxlength="2"></div>
   <div class="nm-f"><label>성별</label><select class="nm-sel" id="nmSex"><option value="u">무관</option><option value="m">남자</option><option value="f">여자</option></select></div>
  </div>
  <div class="nm-row" style="margin-top:10px">
   <div class="nm-f"><label>생년월일 (양력)</label><input class="nm-in" id="nmBirth" type="date"></div>
   <div class="nm-f" style="max-width:150px"><label>태어난 시 (선택)</label><select class="nm-sel" id="nmHour"></select></div>
  </div>
  <div style="margin-top:12px">
   <label style="font-size:12px;color:#6B6478;font-weight:700">부모의 바람 (여러 개 선택 가능)</label>
   <div class="nm-chips" id="nmWish"></div>
  </div>
  <div style="margin-top:14px"><button class="nm-btn" id="nmGo">이름 추천받기</button></div>
 </div>

 <div id="nmResult" class="nm-hide">
  <div class="nm-card">
   <h2 class="nm-h">사주 오행 분석 <span style="font-size:12px;color:#6B6478;font-weight:600">(간이·참고용)</span></h2>
   <p class="nm-note" id="nmSaju"></p>
   <div class="nm-ohx" id="nmOhx"></div>
   <p class="nm-note" id="nmBalance"></p>
  </div>
  <div class="nm-card">
   <h2 class="nm-h">한자 이름 — 사주·발음 원리 기반</h2>
   <p class="nm-note" id="nmHanNote"></p>
   <div id="nmHanList"></div>
   <div style="margin-top:8px"><button class="nm-btn gh" id="nmMoreHan">다른 이름 더 보기</button></div>
  </div>
  <div class="nm-card">
   <h2 class="nm-h">순우리말 이름 — 뜻으로</h2>
   <div class="nm-wul" id="nmWulList"></div>
   <div style="margin-top:10px"><button class="nm-btn gh" id="nmMoreWul">다른 이름 더 보기</button></div>
  </div>
  <div class="nm-card">
   <h2 class="nm-h">태명 추천</h2>
   <div class="nm-wul" id="nmTaeList"></div>
   <div style="margin-top:10px"><button class="nm-btn gh" id="nmMoreTae">다른 태명 더 보기</button></div>
  </div>
 </div>
</div>"""

NM_JS = r"""
(function(){
function $(s){return document.querySelector(s)}
function toast(m){var t=document.getElementById('nmt');if(!t){t=document.createElement('div');t.id='nmt';t.className='nm-toast';document.body.appendChild(t)}t.textContent=m;t.classList.add('on');clearTimeout(t._);t._=setTimeout(function(){t.classList.remove('on')},1800)}

var GAN=['갑','을','병','정','무','기','경','신','임','계'];
var GAN_OH=['목','목','화','화','토','토','금','금','수','수'];
var JI=['자','축','인','묘','진','사','오','미','신','유','술','해'];
var JI_OH=['수','토','목','목','토','화','화','토','금','금','토','수'];
var GAN_H={'갑':'甲','을':'乙','병':'丙','정':'丁','무':'戊','기':'己','경':'庚','신':'辛','임':'壬','계':'癸'};
var JI_H={'자':'子','축':'丑','인':'寅','묘':'卯','진':'辰','사':'巳','오':'午','미':'未','신':'申','유':'酉','술':'戌','해':'亥'};
var OH_COLOR={'목':'#16A34A','화':'#EF4444','토':'#CA8A04','금':'#6B7280','수':'#2563EB'};
var SAENG={'목':'화','화':'토','토':'금','금':'수','수':'목'};   // 상생
var GEUK={'목':'토','토':'수','수':'화','화':'금','금':'목'};     // 상극
// 초성 → 발음오행
function choOh(ch){var c=ch.charCodeAt(0)-0xAC00;if(c<0||c>11171)return null;var cho=Math.floor(c/588);
 var map=['목','목','화','화','화','화','수','수','수','금','금','토','금','금','금','목','화','수','토'];return map[cho];}
// 천간/지지
function jdn(y,m,d){var a=Math.floor((14-m)/12),yy=y+4800-a,mm=m+12*a-3;return d+Math.floor((153*mm+2)/5)+365*yy+Math.floor(yy/4)-Math.floor(yy/100)+Math.floor(yy/400)-32045;}
function dayIdx(y,m,d){return ((jdn(y,m,d)-2467511)%60+60)%60;} // 0=갑자 (2043-09-18 기준)

// 한자 DB: 읽기|한자|뜻|자원오행
var HAN=("준|俊|준수하고 뛰어남|목,민|旼|화창하고 온화함|화,현|炫|밝게 빛남|화,희|熙|밝고 넓게 번성함|화,찬|燦|눈부시게 빛남|화,혁|爀|붉게 빛나 힘참|화,연|昖|밝은 햇살|화,"
 +"서|瑞|상서롭고 복됨|금,재|宰|가지런히 다스림|금,준|埈|높고 우뚝함|토,은|垠|넓은 땅의 경계|토,규|圭|귀하고 반듯함|토,성|城|크게 이룸|토,기|基|든든한 바탕|토,배|培|북돋아 키움|토,요|堯|높고 어진 임금|토,"
 +"현|鉉|솥귀처럼 중심이 됨|금,석|錫|귀하게 베풂|금,진|鎭|무게 있게 안정됨|금,종|鍾|두루 모아 크게 됨|금,은|銀|맑고 귀한 은빛|금,용|鎔|크게 녹여 담아냄|금,금|錦|비단처럼 아름다움|금,옥|鈺|보배로움|금,"
 +"수|洙|맑은 물가|수,호|浩|넓고 큰 마음|수,윤|潤|윤택하게 불어남|수,태|泰|크고 편안함|수,순|淳|순박하고 꾸밈없음|수,하|河|넓게 흐르는 강|수,해|海|넓은 바다|수,원|源|마르지 않는 근원|수,영|泳|거침없이 나아감|수,"
 +"송|松|한결같은 소나무|목,영|榮|번영하고 영화로움|목,걸|杰|빼어나게 뛰어남|목,빈|彬|빛나고 그윽함|목,근|根|깊은 뿌리|목,림|林|울창한 수풀|목,식|植|바르게 심어 세움|목,건|楗|굳세게 지탱함|목,가|柯|곧게 자란 가지|목").split(",");
var HANDB=HAN.map(function(s){var p=s.split('|');return {r:p[0],h:p[1],m:p[2],o:p[3]};});

// 순우리말 DB: 이름|뜻|성별(u/m/f)|키워드
var WUL=("가온|세상의 중심이 되라|u|리더 지혜,라온|즐거움이 가득한|u|밝음 사랑,다온|좋은 모든 것이 오는|u|풍요 사랑,하온|하늘의 은혜를 받은|u|평화,해온|해처럼 따뜻함이 오는|u|밝음,"
 +"슬기|슬기롭고 지혜로운|u|지혜,보람|값지고 보람된 삶|u|성실,한결|한결같고 변함없는|u|성실,이든|편안하고 따뜻한|u|평화,벼리|무리의 중심·근본|u|리더,"
 +"미르|용처럼 크고 비범한|m|용기,가람|넓게 흐르는 강|m|자유,늘솔|늘 푸른 소나무처럼|m|건강,해솔|해와 소나무처럼 꿋꿋한|m|건강 용기,두리|온 세상을 품는|m|리더,한빛|크고 환한 빛|m|밝음,새론|늘 새롭게 나아가는|m|자유,바다|바다처럼 넓은|m|자유,"
 +"아라|곱고 너른 바다|f|자유 사랑,나래|꿈을 펼치는 날개|f|자유,아름|아름답고 어여쁜|f|사랑,윤슬|햇빛에 반짝이는 잔물결|f|밝음,미리내|은하수처럼 빛나는|f|지혜,소담|탐스럽고 소담한|f|풍요,초롱|초롱초롱 맑은|f|밝음,다슬|크고 탐스럽게 자라는|f|풍요,샛별|새벽을 여는 샛별|f|밝음,단비|꼭 필요할 때 오는 단비|f|사랑,봄빛|봄처럼 따뜻한 빛|f|사랑,여울|맑게 굽이치는 여울|f|자유,하랑|하늘처럼 큰 사랑|f|사랑,가득|복이 가득한|u|풍요,온누리|온 세상처럼 넓은|u|리더,그루|든든한 바탕이 되는|u|성실,빛나|스스로 빛나는|u|밝음").split(",");
var WULDB=WUL.map(function(s){var p=s.split('|');return {ko:p[0],m:p[1],sex:p[2],tag:p[3]};});

var WISHES=['건강','지혜','밝음','용기','사랑','풍요','성실','자유','평화','리더'];
var wish={};

// 태명: 베이스
var TAE=("튼튼이|튼튼하게 자라길,복덩이|복을 가득 안고 오길,사랑이|사랑 속에 자라길,햇살이|밝은 햇살처럼,축복이|축복받은 아이,소중이|무엇보다 소중한,믿음이|믿음직하게 자라길,방실이|방실방실 웃는,열매|사랑의 결실,해밀|비 갠 맑은 하늘처럼,가온이|세상의 중심이 되길,라온이|늘 즐겁게,단비|귀하게 내린 단비,꽃비|꽃비처럼 축복받길,별이|별처럼 빛나길").split(",");
var TAEDB=TAE.map(function(s){var p=s.split('|');return {ko:p[0],m:p[1]};});

// init UI
var hsel=$('#nmHour');var opts='<option value="">모름</option>';
var names=['자(23:30~01:29)','축(01:30~03:29)','인(03:30~05:29)','묘(05:30~07:29)','진(07:30~09:29)','사(09:30~11:29)','오(11:30~13:29)','미(13:30~15:29)','신(15:30~17:29)','유(17:30~19:29)','술(19:30~21:29)','해(21:30~23:29)'];
names.forEach(function(n,i){opts+='<option value="'+i+'">'+n+'시</option>';});hsel.innerHTML=opts;
var wc=$('#nmWish');WISHES.forEach(function(w){var b=document.createElement('button');b.className='nm-chip';b.textContent=w;b.setAttribute('aria-pressed','false');b.onclick=function(){wish[w]=!wish[w];b.setAttribute('aria-pressed',wish[w]?'true':'false')};wc.appendChild(b)});

function calcSaju(y,m,d,hourIdx){
 var yy=y;if(m<2||(m===2&&d<4))yy=y-1; // 입춘 근사
 var yg=((yy-4)%10+10)%10, yj=((yy-4)%12+12)%12;
 var di=dayIdx(y,m,d), dg=di%10, dj=di%12;
 var tally={목:0,화:0,토:0,금:0,수:0};
 function add(oh){tally[oh]++}
 add(GAN_OH[yg]);add(JI_OH[yj]);add(GAN_OH[dg]);add(JI_OH[dj]);
 var hourPart=null;
 if(hourIdx!==''&&hourIdx!=null){var hi=+hourIdx;var hg=((dg%5)*2+hi)%10;add(GAN_OH[hg]);add(JI_OH[hi]);hourPart={g:hg,j:hi};}
 return {yg:yg,yj:yj,dg:dg,dj:dj,ilgan:GAN_OH[dg],tally:tally,hour:hourPart};
}
function lacking(tally){var min=Math.min(tally.목,tally.화,tally.토,tally.금,tally.수);var out=[];['목','화','토','금','수'].forEach(function(o){if(tally[o]===min)out.push(o)});return out;}

function harmony(seq){var s=0;for(var i=1;i<seq.length;i++){if(seq[i]===SAENG[seq[i-1]])s+=2;else if(seq[i]===seq[i-1])s+=1;else if(seq[i]===GEUK[seq[i-1]])s-=2;}return s;}

var lastSaju=null,hanShown=0,wulPool=[],wulShown=0,taeShown=0;

function genHan(sung,need,ilgan){
 var sungOh=choOh(sung)||'토';
 var targets=need.slice(0,2);if(targets.indexOf(ilgan)<0&&targets.length<2)targets.push(ilgan);
 var pool=HANDB.filter(function(x){return targets.indexOf(x.o)>=0});
 if(pool.length<6)pool=HANDB.slice();
 var cand=[];
 for(var i=0;i<pool.length;i++)for(var j=0;j<pool.length;j++){
  var a=pool[i],b=pool[j];if(a.r===b.r)continue;
  var ko=sung+a.r+b.r;
  var hsc=harmony([sungOh,choOh(a.r),choOh(b.r)]);
  var osc=(targets.indexOf(a.o)>=0?1:0)+(targets.indexOf(b.o)>=0?1:0);
  cand.push({ko:ko,ha:GAN_H&&(a.h+b.h),a:a,b:b,score:hsc+osc*1.5});
 }
 var seen={};cand=cand.filter(function(c){if(seen[c.ko])return false;seen[c.ko]=1;return true;});
 cand.sort(function(x,y){return y.score-x.score});
 // 다양성: 같은 첫/끝 글자가 몰리지 않게 (각 음절 최대 2회)
 var out=[],fc={},sc={};
 for(var k=0;k<cand.length;k++){var c=cand[k],f=c.ko[1],s=c.ko[2];
  if((fc[f]||0)>=2||(sc[s]||0)>=2)continue;
  fc[f]=(fc[f]||0)+1;sc[s]=(sc[s]||0)+1;out.push(c);}
 return out;
}
var hanCand=[];
function renderHan(reset){
 if(reset){hanShown=0;$('#nmHanList').innerHTML='';}
 var end=Math.min(hanShown+5,hanCand.length);var html='';
 for(var i=hanShown;i<end;i++){var c=hanCand[i];
  html+='<div class="nm-name'+(i===0?' best':'')+'">'+
   '<span class="ko">'+c.ko+'</span><span class="ha">'+GAN_H_safe(c.a.h)+GAN_H_safe(c.b.h)+' ('+c.ko[0]+')</span>'+
   '<div class="mean"><span class="nm-tag" style="background:'+OH_COLOR[c.a.o]+'">'+c.a.r+' '+c.a.h+'·'+c.a.o+'</span><span class="nm-tag" style="background:'+OH_COLOR[c.b.o]+'">'+c.b.r+' '+c.b.h+'·'+c.b.o+'</span><br>'+c.a.m+', '+c.b.m+(i===0?' — 발음·오행이 가장 조화로운 이름':'')+'</div></div>';
 }
 $('#nmHanList').insertAdjacentHTML('beforeend',html);hanShown=end;
 $('#nmMoreHan').style.display=hanShown>=hanCand.length?'none':'';
}
function GAN_H_safe(h){return h}

function renderWul(reset){
 if(reset){var sex=$('#nmSex').value;var wlist=Object.keys(wish).filter(function(k){return wish[k]});
  wulPool=WULDB.filter(function(x){return sex==='u'||x.sex==='u'||x.sex===sex;});
  wulPool.forEach(function(x){x._s=Math.random();wlist.forEach(function(w){if(x.tag.indexOf(w)>=0)x._s+=2;})});
  wulPool.sort(function(a,b){return b._s-a._s});wulShown=0;$('#nmWulList').innerHTML='';}
 var sung=$('#nmSung').value.trim();var end=Math.min(wulShown+6,wulPool.length);var html='';
 for(var i=wulShown;i<end;i++){var x=wulPool[i];html+='<div><div class="ko">'+(sung?sung:'')+x.ko+'</div><div class="mean">'+x.m+'</div></div>';}
 $('#nmWulList').insertAdjacentHTML('beforeend',html);wulShown=end;
 $('#nmMoreWul').style.display=wulShown>=wulPool.length?'none':'';
}
var taePool=[];
function renderTae(reset){
 if(reset){var wlist=Object.keys(wish).filter(function(k){return wish[k]});
  taePool=TAEDB.map(function(x){return {ko:x.ko,m:x.m,_s:Math.random()}});
  // 부모 바람 키워드로 순우리말 태명 생성
  WULDB.forEach(function(x){wlist.forEach(function(w){if(x.tag.indexOf(w)>=0)taePool.push({ko:x.ko+'이',m:x.m+' 아이',_s:Math.random()+1})})});
  var seen={};taePool=taePool.filter(function(t){if(seen[t.ko])return false;seen[t.ko]=1;return true;});
  taePool.sort(function(a,b){return b._s-a._s});taeShown=0;$('#nmTaeList').innerHTML='';}
 var end=Math.min(taeShown+6,taePool.length);var html='';
 for(var i=taeShown;i<end;i++){var t=taePool[i];html+='<div><div class="ko">'+t.ko+'</div><div class="mean">'+t.m+'</div></div>';}
 $('#nmTaeList').insertAdjacentHTML('beforeend',html);taeShown=end;
 $('#nmMoreTae').style.display=taeShown>=taePool.length?'none':'';
}

$('#nmGo').onclick=function(){
 var sung=$('#nmSung').value.trim();var bd=$('#nmBirth').value;
 if(!sung){toast('성(姓)을 입력해 주세요');return}
 if(!bd){toast('생년월일을 입력해 주세요');return}
 var p=bd.split('-');var y=+p[0],m=+p[1],d=+p[2];
 var sj=calcSaju(y,m,d,$('#nmHour').value);lastSaju=sj;
 // 사주 요약
 var il=GAN[sj.dg]+JI[sj.dj], ilH=GAN_H[GAN[sj.dg]]+JI_H[JI[sj.dj]];
 var yr=GAN[sj.yg]+JI[sj.yj], yrH=GAN_H[GAN[sj.yg]]+JI_H[JI[sj.yj]];
 $('#nmSaju').innerHTML='년주 <b>'+yr+'('+yrH+')</b> · 일주 <b>'+il+'('+ilH+')</b> · 일간(나의 기운) <b style="color:'+OH_COLOR[sj.ilgan]+'">'+sj.ilgan+'</b>'+(sj.hour?' · 시주 포함':' · 시주 미포함');
 var ohx='';['목','화','토','금','수'].forEach(function(o){ohx+='<div class="nm-oh" style="background:'+OH_COLOR[o]+'">'+o+'<small>'+sj.tally[o]+'</small></div>'});
 $('#nmOhx').innerHTML=ohx;
 var need=lacking(sj.tally);
 $('#nmBalance').innerHTML='오행 중 <b>'+need.join('·')+'</b> 기운이 상대적으로 약해요. 이름에 이 기운을 더하면 균형을 보완한다고 봅니다. <span style="color:#6B6478">(전통 명리 참고이며 운세를 보장하지 않아요.)</span>';
 $('#nmHanNote').innerHTML='부족한 <b>'+need.slice(0,2).join('·')+'</b> 기운을 담고, 성 <b>'+sung+'</b>과 발음오행이 상생하도록 고른 이름이에요.';
 hanCand=genHan(sung,need,sj.ilgan);renderHan(true);renderWul(true);renderTae(true);
 $('#nmResult').className='';
 $('#nmResult').scrollIntoView({behavior:'smooth',block:'start'});
};
$('#nmMoreHan').onclick=function(){renderHan(false)};
$('#nmMoreWul').onclick=function(){renderWul(false)};
$('#nmMoreTae').onclick=function(){renderTae(false)};
})();"""

def body_rel():
    items = [
        ('/calendar/age.html', '만나이 계산기', '생일로 나이 바로 계산'),
        ('/calendar/baby-age.html', '아기 개월 수 계산', '태어난 날로 개월·일수'),
        ('/life/birth-checklist.html', '출산 준비물 체크리스트', '출산 전 준비 목록'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>관련 도구</h2><ul>' + li + '</ul></section>'

P = dict(
    slug='baby-name', url='/life/baby-name.html', sec=('생활·행정', '/life/'),
    crumb3=' › 작명', nosafe=True, warn='',
    name='작명 도구 — 사주 오행·발음 이름과 순우리말 이름',
    desc='아이 생년월일시로 사주 오행을 분석해 부족한 기운을 보완하는 한자 이름과, 뜻이 담긴 순우리말 이름·태명을 추천하는 작명 도구. 발음오행 상생까지 반영. 참고·재미용, 무료.',
    h1='작명 도구 <b>사주 오행·순우리말</b>',
    lead='아이 생년월일시를 넣으면 사주 오행을 분석해 부족한 기운을 채우는 한자 이름과, 뜻이 담긴 순우리말 이름·태명을 추천해요.',
    tool=(NM_HTML, '<script>' + NM_JS + '</script>'),
    body=[('어떻게 이름을 추천하나요?',
           '<p>아이의 생년월일(과 태어난 시)로 <b>사주의 년주·일주</b>를 계산하고, 목·화·토·금·수 <b>오행 분포</b>를 살펴 상대적으로 <b>부족한 기운</b>을 찾아요. 그 기운을 담은 한자(자원오행)를 쓰고, 성씨와 이름의 <b>발음오행이 상생</b>하도록 맞춰 후보를 추천합니다. 순우리말 이름은 뜻과 부모의 바람을 기준으로 골라줘요.</p>'),
          ('발음오행이 뭔가요?',
           '<p>이름을 소리 내어 부를 때 각 글자의 첫소리(초성)에 오행을 대응시키는 전통 작명법이에요. ㄱㅋ은 목, ㄴㄷㄹㅌ은 화, ㅇㅎ은 토, ㅅㅈㅊ은 금, ㅁㅂㅍ은 수로 보고, 성→이름으로 이어지는 소리가 <b>상생(목→화→토→금→수)</b>의 흐름이면 좋다고 봅니다. 이 도구는 그 조화를 점수로 반영해요.</p>'),
          ('얼마나 믿어도 되나요?',
           '<p>사주·작명은 오랜 <b>전통과 관습</b>이며, 유파마다 방법과 해석이 달라요. 이 도구는 계산 가능한 부분(오행 분포·발음 상생)을 자동화한 <b>참고·재미용</b>이고, 운세나 길흉을 보장하지 않아요. 전문 작명이 필요하면 작명가와 상담하세요. 좋은 이름의 핵심은 결국 <b>부모가 담고 싶은 뜻과 마음</b>이에요.</p>')],
    faq=[('태어난 시를 모르면 못 쓰나요?', '아니요. 시를 몰라도 년주·일주로 오행을 분석해 추천해요. 시를 넣으면 시주까지 반영해 더 자세해집니다.'),
         ('순우리말 이름만 보고 싶어요.', '결과 화면에 한자 이름과 순우리말 이름이 함께 나와요. 순우리말 이름 칸만 보시면 됩니다. 성을 넣으면 성과 함께 보여줘요.'),
         ('태명도 지어주나요?', '네. 전통 태명과, 부모가 고른 바람(건강·사랑 등)을 담은 순우리말 태명을 함께 추천해요.'),
         ('이 결과로 출생신고를 해도 되나요?', '추천은 참고용이에요. 한자 이름은 대법원 인명용 한자에 포함되는지, 뜻과 발음이 맞는지 꼭 확인하고 결정하세요.')],
    rel=body_rel(),
    src='<li><a href="https://ko.wikipedia.org/wiki/%EC%98%A4%ED%96%89" rel="noopener" target="_blank">오행 — 위키백과</a> — 목·화·토·금·수 상생·상극 개요</li>'
        '<li><a href="https://astro.kasi.re.kr/" rel="noopener" target="_blank">한국천문연구원 — 음양력</a> — 날짜·간지 계산 참고</li>',
)

if __name__ == '__main__':
    print('wrote', G.page(P))
