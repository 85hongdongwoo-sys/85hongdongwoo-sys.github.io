#!/usr/bin/env python3
"""글자수 세기(/text/char-count.html) 보강 — 2027-01-02
경쟁(네이버 글자수세기·사람인·잡코리아 글자수 세기) 대비 더한 것:
 문항 탭(자소서 여러 문항 + 합계), 사이트·SNS별 기준 한 번에(사람인·잡코리아·NCS·블로그·인스타·X·유튜브·문자 SMS/LMS),
 제한 넘는 부분 표시·제한까지 잘라 복사, 글자 종류(한글·영문·숫자·기호), 자주 쓴 낱말 TOP, 긴 문장 찾기, 맞춤법 검사로 보내기.
검색어(네이버, 2027-01): 글자수세기 634,800 / 글자수 106,700 / 글자수계산기 50,500 / 글자수계산 1,680 / 글자수확인 1,550 /
 자소서글자수 420 / 글자수세기프로그램 395 / 원고지 2,550 / 바이트계산 700 / 자소서예시 3,310 / 자소서양식 2,310."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

HTML = r'''
<div class="cx-wrap">
<style>
.cx-wrap{margin-top:16px;border-top:1px dashed var(--line,#dfe3ee);padding-top:14px}
.cx-tabs{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:0 0 10px}
.cx-tab{border:1px solid var(--line,#dfe3ee);background:#fff;border-radius:999px;padding:5px 12px;font-size:14px;cursor:pointer;color:#334}
.cx-tab.on{background:#eef1ff;border-color:#8b93e8;color:#3b3fa8}
.cx-tab small{color:#778;margin-left:4px}
.cx-h{font-size:15px;font-weight:600;margin:14px 0 6px;color:#2b2f55}
.cx-chips{display:flex;gap:6px;flex-wrap:wrap}
.cx-chip{border:1px solid #d7dbf0;background:#f7f8ff;border-radius:8px;padding:6px 10px;font-size:13.5px;cursor:pointer;color:#3a3f7a;line-height:1.3;text-align:left}
.cx-chip b{font-weight:600;display:block;font-size:13.5px}
.cx-chip span{color:#6a6f93;font-size:12px}
.cx-chip.on{border-color:#7f86e0;background:#eceeff}
.cx-over{background:#fff5f5;border:1px solid #f3c7c7;border-radius:10px;padding:10px 12px;font-size:14px;line-height:1.7;word-break:break-all;max-height:160px;overflow:auto}
.cx-over mark{background:#ffd6d6;color:#8a1f1f;border-radius:3px}
.cx-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.cx-k{background:#f6f7fc;border-radius:10px;padding:8px 10px}
.cx-k div{font-size:12.5px;color:#667}
.cx-k b{font-size:18px;font-weight:600;color:#2b2f55}
.cx-words{display:flex;flex-wrap:wrap;gap:6px}
.cx-words span{background:#f1f3ff;border-radius:6px;padding:3px 8px;font-size:13.5px;color:#3a3f7a}
.cx-words span.hot{background:#ffeede;color:#8a4a12}
.cx-long li{margin:4px 0;font-size:14px;line-height:1.6}
.cx-long em{font-style:normal;color:#8a1f1f;font-size:12.5px;margin-left:4px}
.cx-top .cx-gl{display:grid;grid-template-columns:repeat(2,1fr);gap:6px 14px;font-size:13px}.cx-gl div{min-width:0}.cx-gl span{display:flex;justify-content:space-between;gap:6px}.cx-gl i{display:block;height:5px;border-radius:3px;background:#e6e8f7;margin-top:3px;overflow:hidden}.cx-gl i b{display:block;height:100%;background:#7f86e0}.cx-gl i b.o{background:#e0565b}@media(max-width:560px){.cx-gl{grid-template-columns:1fr}}
.cx-sum{margin:0 0 4px}.cx-sum{font-size:14px;color:#445;margin:6px 0 0}
@media(max-width:560px){.cx-grid{grid-template-columns:repeat(2,1fr)}}
</style>
<div class="cx-h" id="cxTabsH" style="margin-top:14px">문항 나누기 <span class="note" style="font-weight:400">— 자소서 문항마다 따로 세고, 합계도 봐요</span></div>
<div class="cx-tabs" id="cxTabs"></div>
<p class="cx-sum" id="cxSum"></p>
<div class="cx-h">어디에 쓸 글인가요? <span class="note" style="font-weight:400">— 누르면 목표·기준이 맞춰져요</span></div>
<div class="cx-chips" id="cxPre"></div>
<div class="cx-h">한눈에 보기 <span class="note" style="font-weight:400">— 지금 글이 곳곳의 제한 안에 드는지</span></div>
<div id="cxGl" class="cx-gl"></div>
<div id="cxOverBox" hidden>
 <div class="cx-h">제한을 넘은 부분</div>
 <div class="cx-over" id="cxOver"></div>
 <div class="btns" style="margin-top:8px"><button class="btn ghost" type="button" id="cxCut">제한까지만 복사</button></div>
</div>
<div class="cx-h">글자 종류</div>
<div class="cx-grid" id="cxKind"></div>
<div class="cx-h">자주 쓴 낱말 <span class="note" style="font-weight:400">— 3번 넘게 쓴 말은 주황색</span></div>
<div class="cx-words" id="cxWords"><span>글을 넣으면 보여요</span></div>
<div class="cx-h">긴 문장 <span class="note" style="font-weight:400">— 80자가 넘으면 둘로 나누면 읽기 쉬워요</span></div>
<ol class="cx-long" id="cxLong"></ol>
<div class="btns"><button class="btn ghost" type="button" id="cxSpell">이 글 맞춤법 검사하기 →</button></div>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$,t=$('#txt');if(!t)return;
(function(){var f=t.closest('.f'),h=$('#cxTabsH'),a=$('#cxTabs'),b=$('#cxSum');if(f&&h){var w=document.createElement('div');w.className='cx-top';w.appendChild(h);w.appendChild(a);w.appendChild(b);f.parentNode.insertBefore(w,f)}})();
var PRE=[
 ['사람인·잡코리아 자소서','공백 포함 · 보통 500~1,000자',1000,'all'],
 ['공기업 NCS 자소서','공백 포함 · 문항당 500~700자',700,'all'],
 ['공무원 면접 자기기술서','공백 포함 · 보통 1,000자 안팎',1000,'all'],
 ['대입 자기소개서(옛 양식)','공백 포함 · 1,000~1,500자',1500,'all'],
 ['네이버 블로그 글','공백 제외 · 1,500자 이상 권장',1500,'no'],
 ['인스타그램 본문','최대 2,200자',2200,'all'],
 ['X(트위터)','한글 140자 = 280',140,'all'],
 ['유튜브 제목','최대 100자',100,'all'],
 ['유튜브 설명','최대 5,000자',5000,'all'],
 ['문자 SMS','90바이트(한글 45자)',90,'b2'],
 ['문자 LMS','2,000바이트(한글 1,000자)',2000,'b2'],
 ['구글 검색 설명','약 80~90자(한글)',90,'all'],
 ['나이스 학생부 (세특·행특)','1,500바이트 · 한글 3·엔터 2',1500,'b3',2],
 ['나이스 학생부 (창체 특기사항)','1,500바이트 안팎 · 항목별 확인',1500,'b3',2]];
function cnt(s,b){var nl=+($('#nl').value||1);var x=s.replace(/\r\n/g,'\n');
 if(b==='no')return x.replace(/\s/g,'').length;
 var n=x.replace(/\n/g,'').length+(x.split('\n').length-1)*nl;
 if(b==='all')return Array.from(x.replace(/\n/g,'')).length+(x.split('\n').length-1)*nl;
 var by=0;for(var ch of x){if(ch==='\n'){by+=nl;continue}var c=ch.codePointAt(0);if(b==='b2')by+=c<128?1:2;else by+=c<128?1:c<2048?2:c<65536?3:4}return by}
/* 문항 */
var D=HL.store.get('cc:docs',null);if(!D||!D.q||!D.q.length)D={cur:0,q:[{t:'문항 1',x:t.value||''}]};if(D.cur>=D.q.length)D.cur=0;
function save(){D.q[D.cur].x=t.value;HL.store.set('cc:docs',D)}
function tabs(){var h='';D.q.forEach(function(q,i){h+='<button type="button" class="cx-tab'+(i===D.cur?' on':'')+'" data-i="'+i+'">'+q.t+'<small>'+cnt(i===D.cur?t.value:q.x,'all').toLocaleString()+'</small></button>'});
 h+='<button type="button" class="cx-tab" id="cxAdd">＋ 문항</button>';if(D.q.length>1)h+='<button type="button" class="cx-tab" id="cxDel">이 문항 지우기</button>';$('#cxTabs').innerHTML=h;
 var tot=0,tn=0;D.q.forEach(function(q,i){var s=i===D.cur?t.value:q.x;tot+=cnt(s,'all');tn+=cnt(s,'no')});
 $('#cxSum').textContent=D.q.length>1?('전체 '+D.q.length+'문항 합계: 공백 포함 '+tot.toLocaleString()+'자 · 공백 제외 '+tn.toLocaleString()+'자'):''}
$('#cxTabs').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;save();
 if(b.id==='cxAdd'){if(D.q.length>=12)return;D.q.push({t:'문항 '+(D.q.length+1),x:''});D.cur=D.q.length-1}
 else if(b.id==='cxDel'){if(t.value.trim()&&!confirm('이 문항 글을 지울까요?'))return;D.q.splice(D.cur,1);D.q.forEach(function(q,i){q.t='문항 '+(i+1)});D.cur=Math.max(0,D.cur-1)}
 else{var i=+b.dataset.i;if(i===D.cur){var nm=prompt('문항 이름',D.q[i].t);if(nm){D.q[i].t=nm.slice(0,20)}}else D.cur=i}
 t.value=D.q[D.cur].x;HL.store.set('cc:docs',D);t.dispatchEvent(new Event('input',{bubbles:true}));tabs()});
/* 기준 */
var ph='';PRE.forEach(function(p,i){ph+='<button type="button" class="cx-chip" data-i="'+i+'"><b>'+p[0]+'</b><span>'+p[1]+'</span></button>'});$('#cxPre').innerHTML=ph;
$('#cxPre').addEventListener('click',function(e){var b=e.target.closest('.cx-chip');if(!b)return;var p=PRE[+b.dataset.i];
 $('#limit').value=p[2];$('#basis').value=p[3];if(p[4]){$('#nl').value=String(p[4]);$('#nl').dispatchEvent(new Event('change',{bubbles:true}))}['input','change'].forEach(function(ev){$('#limit').dispatchEvent(new Event(ev,{bubbles:true}));$('#basis').dispatchEvent(new Event(ev,{bubbles:true}))});
 [].forEach.call($('#cxPre').children,function(c){c.classList.toggle('on',c===b)});run()});
/* 제한 넘은 부분 */
function cutAt(s,lim,b){var out='',n=0,nl=+($('#nl').value||1);for(var ch of s.replace(/\r\n/g,'\n')){var w;if(ch==='\n')w=b==='no'?0:nl;else if(/\s/.test(ch)&&b==='no')w=0;else{var c=ch.codePointAt(0);w=b==='b2'?(c<128?1:2):b==='b3'?(c<128?1:c<2048?2:c<65536?3:4):1}
 if(n+w>lim)break;n+=w;out+=ch}return out}
function esc(s){return s.replace(/[&<>]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;'}[c]})}
var J=['은','는','이','가','을','를','의','에','에서','에게','으로','로','와','과','도','만','까지','부터','보다','처럼','이라는','라는','이며','하며','하고','하여','해서','했던','했습니다','합니다','입니다','였습니다','이었습니다','있습니다','습니다','했다','한다','하는','한','할','된','되는','적인','적으로','들','께서'];
J.sort(function(a,b){return b.length-a.length});
var STOP={'그리고':1,'하지만':1,'그래서':1,'또한':1,'저는':1,'제가':1,'저의':1,'것':1,'수':1,'등':1,'때':1,'더':1,'잘':1,'및':1,'이':1,'그':1,'저':1,'the':1,'and':1,'to':1,'of':1,'a':1,'in':1};
function stem(w){w=w.replace(/[^\w가-힣]/g,'');if(!/[가-힣]/.test(w))return w.toLowerCase();for(var i=0;i<J.length;i++){var j=J[i];if(w.length>j.length+1&&w.slice(-j.length)===j)return w.slice(0,-j.length)}return w}
function run(){var s=t.value,lim=+$('#limit').value||0,b=$('#basis').value||'all';
 if(lim>0&&cnt(s,b)>lim){var keep=cutAt(s,lim,b);$('#cxOverBox').hidden=false;$('#cxOver').innerHTML='…'+esc(keep.slice(-40))+'<mark>'+esc(s.replace(/\r\n/g,'\n').slice(keep.length))+'</mark>';$('#cxCut').dataset.k=keep}else $('#cxOverBox').hidden=true;
 var k={h:0,e:0,d:0,s:0,w:0};for(var ch of s){if(/[가-힣ㄱ-ㅎㅏ-ㅣ]/.test(ch))k.h++;else if(/[A-Za-z]/.test(ch))k.e++;else if(/[0-9]/.test(ch))k.d++;else if(/\s/.test(ch))k.w++;else k.s++}
 $('#cxKind').innerHTML=[['한글',k.h],['영문',k.e],['숫자',k.d],['기호·문장부호',k.s]].map(function(a){return'<div class="cx-k"><div>'+a[0]+'</div><b>'+a[1].toLocaleString()+'</b></div>'}).join('');
 var f={};s.split(/\s+/).forEach(function(w){var x=stem(w);if(x.length<2||STOP[x])return;f[x]=(f[x]||0)+1});
 var top=Object.keys(f).sort(function(a,b){return f[b]-f[a]}).slice(0,12).filter(function(w){return f[w]>1});
 $('#cxWords').innerHTML=top.length?top.map(function(w){return'<span'+(f[w]>3?' class="hot"':'')+'>'+esc(w)+' '+f[w]+'</span>'}).join(''):'<span>두 번 넘게 쓴 낱말이 아직 없어요</span>';
 var ss=s.replace(/\n+/g,' ').split(/(?<=[.!?。？！])\s+|(?<=다\.)/).map(function(x){return x.trim()}).filter(Boolean);
 var lg=ss.map(function(x){return[x,Array.from(x).length]}).filter(function(a){return a[1]>80}).sort(function(a,b){return b[1]-a[1]}).slice(0,3);
 $('#cxLong').innerHTML=lg.length?lg.map(function(a){return'<li>'+esc(a[0].slice(0,70))+(a[0].length>70?'…':'')+'<em>'+a[1]+'자</em></li>'}).join(''):'<li style="list-style:none;margin-left:-20px;color:#667">80자 넘는 긴 문장이 없어요</li>';
 var GL=[['사람인 자소서 1,000자',1000,'all'],['NCS 자소서 700자',700,'all'],['X(트위터) 280 (한글 2)',280,'xw'],['인스타그램 2,200자',2200,'all'],['유튜브 제목 100자',100,'all'],['문자 SMS 90바이트',90,'b2'],['문자 LMS 2,000바이트',2000,'b2'],['나이스 1,500바이트',1500,'nb']];
 $('#cxGl').innerHTML=GL.map(function(g){var n=g[2]==='nb'?nbyte(s):g[2]==='xw'?xw(s):cnt(s,g[2]),r=n/g[1]*100;return'<div><span><em style="font-style:normal">'+g[0]+'</em><em style="font-style:normal;color:'+(r>100?'#c23a3a':'#556')+'">'+n.toLocaleString()+' / '+g[1].toLocaleString()+'</em></span><i><b class="'+(r>100?'o':'')+'" style="width:'+Math.min(100,r).toFixed(1)+'%"></b></i></div>'}).join('');
 tabs()}
function xw(s){var n=0;for(var ch of s){var c=ch.codePointAt(0);n+=(c>=0x1100&&(c<=0x11FF||(c>=0x2E80&&c<=0xD7FF)||(c>=0xF900&&c<=0xFAFF)||(c>=0xFF00&&c<=0xFFEF)||c>=0x1F000))?2:1}return n}
function nbyte(s){var by=0;for(var ch of s.replace(/\r\n/g,'\n')){if(ch==='\n'){by+=2;continue}var c=ch.codePointAt(0);by+=c<128?1:c<2048?2:c<65536?3:4}return by}
$('#cxCut').onclick=function(){HL.copy(this.dataset.k||'','제한 글자 수까지만 복사했어요')};
$('#cxSpell').onclick=function(){save();var S=HL.store.get('sp2:docs',null);if(!S||!S.q)S={cur:0,q:[]};var q=D.q[D.cur];
 S.q.push({t:q.t+' (글자수 세기)',x:t.value,lim:$('#limit').value||'',lt:$('#basis').value==='no'?'no':'all'});S.cur=S.q.length-1;HL.store.set('sp2:docs',S);location.href='/text/spell-helper.html'};
var tm;t.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(function(){save();run()},150)});
['limit','basis','nl'].forEach(function(id){$('#'+id).addEventListener('input',run);$('#'+id).addEventListener('change',run)});
t.value=D.q[D.cur].x;if(t.value)t.dispatchEvent(new Event('input',{bubbles:true}));run();
})();
</script>'''

BODY = [
('글자수 세기, 이렇게 쓰면 제일 빨라요',
 '<p>홍라이프 글자수 세기는 칸에 글을 붙여 넣는 순간 숫자가 바로 바뀌어요. ‘확인’ 버튼을 따로 누를 필요가 없고, 글을 고칠 때마다 공백 포함·공백 제외·바이트가 함께 움직여요. 가장 빠른 순서는 이래요.</p>'
 '<ol><li>쓰던 글(한글·워드·메모장·카카오톡)에서 전체 선택(Ctrl+A) → 복사(Ctrl+C)</li>'
 '<li>이 페이지의 큰 칸에 붙여 넣기(Ctrl+V). 휴대폰은 칸을 길게 눌러 ‘붙여넣기’</li>'
 '<li>‘어디에 쓸 글인가요?’에서 제출할 곳을 누르면 목표 글자 수와 기준(공백 포함/제외/바이트)이 한 번에 맞춰져요</li>'
 '<li>진행 막대와 ‘제한을 넘은 부분’을 보며 줄이고, 다 되면 ‘글 복사’ 또는 ‘제한까지만 복사’</li></ol>'
 '<p>일부만 세고 싶으면 칸 안에서 그 부분을 드래그하세요. 칸 아래에 <b>선택한 부분의 글자 수</b>가 따로 나와요. 문단 하나, 문장 하나가 몇 자인지 볼 때 편해요. 글은 이 기기 브라우저에만 임시 저장돼서, 창을 닫았다 열어도 이어서 쓸 수 있어요.</p>'),
('글자수 확인이 사이트마다 다르게 나오는 이유',
 '<p>“사람인에서는 1,003자인데 여기서는 998자예요”처럼 숫자가 조금씩 다른 경우가 많아요. 원인은 거의 세 가지예요.</p>'
 '<ul><li><b>줄바꿈을 몇 자로 세는지</b> — 대부분의 글자수 세기는 엔터 한 번을 1자로 세지만, 일부 채용 시스템은 윈도 방식 줄바꿈(\\r\\n)을 2자로 세요. 위쪽 ‘줄바꿈 세기’를 2자로 바꾸면 그 사이트와 같은 숫자가 나와요.</li>'
 '<li><b>공백 기준</b> — ‘공백 포함’은 띄어쓰기와 줄바꿈까지 모두 센 숫자, ‘공백 제외’는 눈에 보이는 글자만 센 숫자예요. 같은 글이라도 보통 20~25% 차이가 나요.</li>'
 '<li><b>이모지·특수문자</b> — 😀 같은 이모지는 화면에는 한 글자지만 프로그램에 따라 2자로 세기도 해요. 이 도구는 화면에 보이는 대로 1자로 세요.</li></ul>'
 '<p>가장 확실한 방법은 <b>제출할 사이트의 입력 칸에 한 번 붙여 넣어 보고</b>, 그 숫자와 여기 숫자가 맞는 기준(줄바꿈 1자·2자)을 찾아 두는 거예요. 한 번 맞춰 두면 그 설정이 저장돼서 다음부터 같은 기준으로 세요.</p>'),
('자소서 글자수 — 문항별로 나눠 세고 합계 보기',
 '<p>자기소개서는 보통 3~5문항이고, 문항마다 제한이 달라요. 한 칸에 모두 넣고 세면 문항별 숫자를 알 수 없어서, 문항을 오갈 때마다 다시 붙여 넣어야 했죠. ‘문항 나누기’에서 <b>＋ 문항</b>을 누르면 문항마다 따로 글을 넣을 수 있고, 탭 옆에 글자 수가 바로 보여요. 문항 이름(지원동기, 성장과정, 입사 후 포부 등)은 탭을 한 번 더 누르면 바꿀 수 있어요.</p>'
 '<p>여러 문항을 만들면 탭 아래에 <b>전체 합계</b>(공백 포함·제외)가 나와요. ‘전체 3,000자 이내’처럼 문항 합계로 제한하는 공고를 준비할 때 유용해요. 자소서 양식이나 예시를 참고해 쓰더라도, 문항마다 글자 수를 80~95% 정도 채우는 것이 일반적인 권장이에요. 너무 짧으면 성의가 없어 보이고, 제한에 딱 맞추려다 마지막 문장이 잘리면 더 손해예요.</p>'
 '<p>성장과정 문항은 에피소드 하나에 집중하고, 지원동기는 회사·직무와 연결된 이유를 먼저 쓰면 같은 글자 수에서도 내용이 선명해져요. ‘자주 쓴 낱말’에서 ‘저는’, ‘노력’, ‘경험’ 같은 말이 주황색으로 보이면 표현을 바꿔 보세요.</p>'),
('사이트·SNS별 글자수 제한 한눈에',
 '<p>버튼 하나로 맞춰지는 기준을 표로 정리했어요. 실제 제한은 공고나 서비스 정책에 따라 바뀔 수 있으니 제출 전 꼭 확인하세요.</p>'
 '<table class="tbl"><thead><tr><th>쓰는 곳</th><th>흔한 제한</th><th>기준</th></tr></thead><tbody>'
 '<tr><td>사람인·잡코리아 자소서</td><td>문항당 500~1,000자</td><td>공백 포함(대부분)</td></tr>'
 '<tr><td>공기업·NCS 자소서</td><td>문항당 300~700자</td><td>공백 포함, 일부 바이트</td></tr>'
 '<tr><td>공무원 면접 자기기술서·경험서</td><td>1,000자 안팎</td><td>공백 포함</td></tr>'
 '<tr><td>네이버 블로그</td><td>제한 없음(1,500자 이상 권장이 흔함)</td><td>공백 제외로 많이 봄</td></tr>'
 '<tr><td>인스타그램 본문</td><td>2,200자</td><td>공백 포함</td></tr>'
 '<tr><td>X(트위터)</td><td>280(한글은 2로 계산 → 약 140자)</td><td>가중치</td></tr>'
 '<tr><td>유튜브 제목 / 설명</td><td>100자 / 5,000자</td><td>공백 포함</td></tr>'
 '<tr><td>문자 SMS / LMS</td><td>90바이트 / 2,000바이트</td><td>한글 2바이트</td></tr>'
 '</tbody></table>'
 '<p>블로그는 글자 수 제한이 없지만, 검색에 잘 걸리는 글은 정보가 충분한 경우가 많아서 공백 제외 1,500~2,500자를 목표로 잡는 사람이 많아요. 글자 수를 채우려고 같은 말을 반복하면 오히려 읽기 불편해지니, ‘자주 쓴 낱말’로 반복어를 점검해 보세요.</p>'),
('바이트 계산 — 문자 90바이트, 한글은 몇 자?',
 '<p>문자 메시지(SMS)는 90바이트까지 한 통으로 보내지고, 넘으면 장문(LMS)으로 바뀌어 요금이 달라질 수 있어요. 일반적인 문자 기준에서 <b>한글 1자 = 2바이트, 영문·숫자·공백 = 1바이트</b>라서 한글만 쓰면 45자, 영문만 쓰면 90자예요. ‘문자 SMS’ 버튼을 누르면 90바이트 기준으로 맞춰지고, 넘는 부분이 빨갛게 표시돼요.</p>'
 '<p>웹 개발이나 데이터베이스 칸 크기를 정할 때는 UTF-8 기준을 써요. UTF-8에서 한글은 3바이트라서, VARCHAR(100) 같은 칸에 한글 33자 정도만 들어가는 경우가 있어요. ‘바이트(UTF-8, 한글 3)’ 숫자를 보면 바로 알 수 있어요. 공공기관 시스템이나 오래된 프로그램은 EUC-KR(한글 2바이트)을 쓰는 곳이 많아서 ‘바이트(한글 2)’가 맞아요.</p>'),
('나이스(NEIS) 학생부 글자수 — 바이트로 세요',
 '<p>선생님들이 학교생활기록부(세부능력 및 특기사항, 행동특성 및 종합의견, 창의적 체험활동 특기사항 등)를 나이스에 입력할 때는 글자 수가 아니라 <b>바이트</b>로 제한돼요. 나이스는 한글 1자를 3바이트, 영문·숫자·공백을 1바이트, 줄바꿈(엔터)을 2바이트로 세기 때문에 1,500바이트 항목에는 한글만 쓰면 약 500자가 들어가요. ‘나이스 학생부’ 버튼을 누르면 이 기준(UTF-8 바이트 + 줄바꿈 2자)으로 바로 맞춰져요.</p>'
 '<p>항목별 제한 바이트는 학년도 기재요령에 따라 바뀔 수 있으니 그해 학교생활기록부 기재요령에서 꼭 확인하세요. 여러 학생 것을 한꺼번에 쓸 때는 ‘문항 나누기’로 학생마다 탭을 만들면 각자의 바이트를 따로 확인할 수 있어요.</p>'),
('원고지 매수 — 200자 원고지로 몇 장?',
 '<p>원고지 매수는 글을 200자 원고지에 옮겨 적었을 때 몇 장인지 어림한 숫자예요. 이 도구는 공백 포함 글자 수를 200으로 나눠 올림해서 보여 줘요. 실제 원고지는 문단 첫 칸을 비우고, 문장부호도 한 칸을 차지하고, 줄 끝 처리 규칙이 있어서 손으로 옮기면 10~20% 정도 더 나오는 경우가 많아요.</p>'
 '<p>독후감·백일장·글짓기 대회에서 “원고지 10매 이내”라고 하면 대략 2,000자 안쪽이에요. 여유 있게 1,700~1,800자로 쓰면 원고지로 옮겼을 때 넘칠 걱정이 줄어요. 원고지 양식이 필요하면 아래 ‘함께 쓰면 좋은 도구’의 인쇄용 양식을 이용하세요.</p>'),
('긴 문장·반복어까지 보는 글자수 세기 프로그램',
 '<p>글자 수만 맞추면 끝이 아니에요. 읽는 사람이 편한 글은 문장이 짧고 같은 말을 되풀이하지 않아요. 이 페이지는 글자 수와 함께 세 가지를 더 보여 줘요.</p>'
 '<ul><li><b>글자 종류</b> — 한글·영문·숫자·기호가 각각 몇 개인지. 영어 비중이 너무 높거나 특수문자가 많은지 한눈에 봐요.</li>'
 '<li><b>자주 쓴 낱말</b> — 조사를 떼고(‘경험을’, ‘경험이’ → ‘경험’) 세기 때문에 실제로 같은 말을 몇 번 썼는지 정확하게 나와요.</li>'
 '<li><b>긴 문장</b> — 80자가 넘는 문장을 길이 순으로 세 개까지 보여 줘요. 자소서 한 문장은 50~60자 안팎일 때 읽기 좋다는 조언이 많아요.</li></ul>'
 '<p>프로그램을 설치할 필요 없이 인터넷 창에서 바로 돌아가고, 글은 서버로 보내지지 않고 이 기기 안에서만 계산돼요. 다 쓴 글은 ‘이 글 맞춤법 검사하기’를 누르면 맞춤법 검사기로 그대로 옮겨져 띄어쓰기·맞춤법까지 한 번에 점검할 수 있어요.</p>'),
('휴대폰에서 글자수 세기',
 '<p>휴대폰 메모장에는 글자 수가 안 나오는 경우가 많아요. 이 페이지를 휴대폰 브라우저로 열고 메모를 붙여 넣으면 PC와 똑같이 세요. 자주 쓰면 브라우저 메뉴의 ‘홈 화면에 추가’로 앱처럼 띄워 두세요. 문항 탭과 글은 기기에 저장돼서, 출퇴근길에 휴대폰으로 쓰던 자소서를 다시 열어 이어 쓸 수 있어요(다른 기기와는 공유되지 않아요).</p>'),
]

FAQ = [
('나이스 학생부 바이트는 어떻게 세요?', '나이스는 한글 3바이트, 영문·숫자·공백 1바이트, 엔터 2바이트로 세요. ‘나이스 학생부’ 버튼을 누르면 그 기준으로 맞춰지고, ‘한눈에 보기’에도 1,500바이트 기준 막대가 나와요.'),
('글자수 계산기와 글자수 세기는 같은 건가요?', '네, 같은 뜻으로 쓰여요. 글을 넣으면 공백 포함·제외 글자 수와 바이트를 세어 주는 도구를 사람마다 글자수 세기, 글자수 확인, 글자수 계산이라고 불러요.'),
('자소서 문항 여러 개를 한 번에 셀 수 있나요?', '‘문항 나누기’에서 ＋ 문항을 누르면 문항마다 따로 글을 넣고 각각의 글자 수와 전체 합계를 볼 수 있어요. 최대 12문항까지 만들 수 있어요.'),
('제한을 넘은 부분만 지울 수 있나요?', '목표 글자 수를 넣으면 넘는 부분이 빨갛게 표시되고, ‘제한까지만 복사’를 누르면 제한 안쪽 글만 복사돼요. 다만 문장 중간이 잘릴 수 있으니 마지막 문장은 직접 다듬는 게 좋아요.'),
('문자 90바이트는 한글 몇 자예요?', '일반 문자 기준으로 한글은 2바이트라서 45자예요. 영문·숫자·공백은 1바이트라 섞어 쓰면 45자보다 조금 더 들어가요.'),
('X(트위터)는 한글 몇 자까지 쓸 수 있어요?', 'X는 280 단위로 세는데 한글·한자·일본어는 한 글자를 2로 계산해서 한글만 쓰면 약 140자예요. 영문은 280자까지 돼요.'),
('인스타그램 글자수 제한은요?', '본문(캡션)은 2,200자까지예요. 해시태그는 30개까지라 글자 수와 별도로 개수도 확인하세요.'),
('선택한 부분만 글자 수를 볼 수 있나요?', '칸 안에서 원하는 부분을 드래그하면 칸 바로 아래에 선택한 부분의 공백 포함·제외 글자 수가 따로 나와요.'),
('한글 파일(HWP)을 바로 열 수 있나요?', '이 페이지는 TXT 파일을 열 수 있어요. 한글·워드 파일은 내용을 복사해 붙여 넣거나, 맞춤법 검사기에서 HWP·DOCX 파일을 열어 글자 수를 함께 볼 수 있어요.'),
('자주 쓴 낱말은 어떻게 세나요?', '띄어쓰기로 낱말을 나눈 뒤 흔한 조사와 어미(은·는·을·를·에서·했습니다 등)를 떼고 같은 말끼리 모아 세요. 두 번 이상 쓴 말만 보여 주고, 네 번 이상이면 주황색이에요.'),
('블로그 글은 몇 자를 써야 하나요?', '정해진 기준은 없지만 정보성 글은 공백 제외 1,500~2,500자를 목표로 잡는 경우가 많아요. 글자 수보다 검색한 사람이 궁금한 내용을 빠짐없이 담았는지가 더 중요해요.'),
('맞춤법 검사도 같이 할 수 있나요?', '도구 맨 아래 ‘이 글 맞춤법 검사하기’를 누르면 지금 문항 글이 맞춤법 검사기에 새 문항으로 옮겨져 바로 검사할 수 있어요.'),
('여러 문항 글은 어디에 저장되나요?', '이 기기 브라우저 저장소에만 저장돼요. 다른 휴대폰이나 PC에서는 보이지 않고, 브라우저 기록을 지우면 함께 지워져요.'),
]

H2 = '글자수 세기 더 알아보기 — 자소서·블로그·문자 바이트·원고지'

if __name__ == '__main__':
    print(boost('text/char-count.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2))
