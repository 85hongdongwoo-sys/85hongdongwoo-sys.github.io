#!/usr/bin/env python3
"""연봉 실수령액 (/life/salary-net.html) — 2027-01-03.
경쟁 확인(브라우저로 직접 열어 봄): 사람인 연봉계산기(왼쪽 입력·오른쪽 남색 결과 카드, 연봉/월급·퇴직금 별도/포함, +1000만 버튼,
 부양가족·자녀·비과세, 4대보험·소득세 표) — 2027-01-02 확인 시 국민연금 4.75%·장기요양 13.14%로 2026년 요율 그대로였음.
+10%: 2027년 요율(국민연금 5%, 건강 3.595%, 장기요양 건보료의 13.90%, 고용 0.9%/인상안 1.0% 선택), 2026년보다 얼마 덜 받는지,
 도넛 그래프, 연 실수령·한글 금액, 원천징수 80·100·120%, 연봉 인상 시 실수령 변화, 연봉별 실수령표(현재 조건으로 바로 계산).
검색어(네이버 2027-01): 연봉계산기 324,600 / 실수령액계산기 86,500 / 연봉실수령액 70,000 / 월급실수령액 19,350 / 2027연봉실수령액 13,260 /
 연봉5000실수령액 8,880 / 연봉4000실수령액 8,080 / 연봉3000실수령액 5,460 / 연봉실수령액계산기 2,160 / 월급실수령액계산기 1,930."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'hwp'))
import gen_hwp_tools as G
G.DATE = '2027-01-03'

HTML = r'''<section class="card tool sn" id="tool">
<div class="sn-wrap">
<div class="sn-in">
 <div class="sn-seg" id="snBase"><button type="button" data-v="y" class="on">연봉</button><button type="button" data-v="m">월급</button></div>
 <label class="sn-amt"><span id="snAL">연봉</span><input id="snA" inputmode="numeric" value="40,000,000" aria-label="금액"><em>원</em></label>
 <p class="sn-ko" id="snKo"></p>
 <div class="sn-chips" id="snChips"><button type="button" data-d="10000000">+1000만</button><button type="button" data-d="1000000">+100만</button><button type="button" data-d="100000">+10만</button><button type="button" data-d="-1000000">−100만</button><button type="button" data-d="0">지우기</button></div>
 <div class="sn-row"><span>퇴직금</span><div class="sn-seg sm" id="snSev"><button type="button" data-v="0" class="on">별도</button><button type="button" data-v="1">연봉에 포함</button></div></div>
 <div class="sn-row"><span>비과세 (월)</span><label class="sn-mini"><input id="snNt" inputmode="numeric" value="200,000"><em>원</em></label></div>
 <div class="sn-row"><span>부양가족 (본인 포함)</span><div class="sn-step" data-k="fam"><button type="button" data-s="-1">−</button><b id="snFam">1</b><button type="button" data-s="1">+</button></div></div>
 <div class="sn-row"><span>8~20세 자녀</span><div class="sn-step" data-k="kid"><button type="button" data-s="-1">−</button><b id="snKid">0</b><button type="button" data-s="1">+</button></div></div>
 <details class="sn-more"><summary>더 자세히 (원천징수 비율·고용보험)</summary>
  <div class="sn-row"><span>소득세 떼는 비율</span><div class="sn-seg sm" id="snPct"><button type="button" data-v="0.8">80%</button><button type="button" data-v="1" class="on">100%</button><button type="button" data-v="1.2">120%</button></div></div>
  <div class="sn-row"><span>고용보험 (근로자)</span><div class="sn-seg sm" id="snEmp"><button type="button" data-v="0.009" class="on">0.9%</button><button type="button" data-v="0.01">1.0% (인상안)</button></div></div>
 </details>
</div>
<div class="sn-out">
 <small>2027년 월 예상 실수령액</small>
 <b id="snNet">0원</b>
 <p id="snNetK"></p>
 <div class="sn-donut"><svg viewBox="0 0 42 42" width="92" height="92" aria-hidden="true"><circle cx="21" cy="21" r="15.9" fill="none" stroke="rgba(255,255,255,.15)" stroke-width="6"/><circle id="snArc" cx="21" cy="21" r="15.9" fill="none" stroke="#A9AEFF" stroke-width="6" stroke-dasharray="0 100" stroke-dashoffset="25" transform="rotate(-90 21 21)" stroke-linecap="butt"/></svg><div><span>실수령 비율</span><b id="snRate">0%</b><span id="snYear"></span></div></div>
 <ul class="sn-list" id="snList"></ul>
 <p class="sn-diff" id="snDiff"></p>
 <div class="sn-act"><button type="button" id="snCopy">결과 복사</button><button type="button" id="snReset">초기화</button></div>
</div>
</div>
<div class="sn-box">
 <h3>연봉이 오르면 실수령은?</h3>
 <div class="sn-chips" id="snRaise"><button type="button" data-r="3">3% 인상</button><button type="button" data-r="5" class="on">5% 인상</button><button type="button" data-r="10">10% 인상</button><button type="button" data-r="20">20% 인상</button></div>
 <p class="sn-rz" id="snRz"></p>
</div>
<div class="sn-box">
 <h3>연봉별 실수령액 표 <span class="note" id="snTN"></span></h3>
 <div class="scroll"><table class="t sn-t"><thead><tr><th>연봉</th><th>월 실수령</th><th>공제 합계</th><th>국민연금</th><th>건강·장기요양</th><th>소득세(지방세 포함)</th></tr></thead><tbody id="snTab"></tbody></table></div>
</div>
<p class="note">2027년 1월 기준 요율로 계산한 모의 금액이에요. 소득세는 근로소득 간이세액표 산식(소득세법 시행령 별표 2)으로 계산해 실제 표와 몇천 원 차이가 날 수 있고, 회사의 비과세 항목·보험료 정산에 따라 명세서와 다를 수 있어요.</p>
<style>
.sn-wrap{display:grid;grid-template-columns:1.1fr 1fr;gap:12px}
.sn-in{border:1px solid #E3E6F5;border-radius:16px;padding:14px;background:#fff}
.sn-seg{display:inline-flex;border:1px solid #DCDFF3;border-radius:10px;overflow:hidden}
.sn-seg button{font:inherit;font-size:14px;padding:7px 16px;border:0;background:#fff;color:#4E5968;cursor:pointer}
.sn-seg button.on{background:#2B3160;color:#fff}
.sn-seg.sm button{font-size:13px;padding:6px 11px}
.sn-amt{display:flex;align-items:center;gap:8px;margin-top:12px;border:1.5px solid #CDD2EE;border-radius:12px;padding:6px 12px;background:#F8F9FE}
.sn-amt span{font-size:13px;color:#6B7192;flex:none}
.sn-amt input{flex:1;min-width:0;border:0;background:transparent;font:inherit;font-size:24px;font-weight:500;text-align:right;color:#11142B;outline:0;padding:6px 0}
.sn-amt em{font-style:normal;color:#6B7192}
.sn-ko{margin:4px 2px 0;text-align:right;font-size:13px;color:#5157D6;min-height:18px}
.sn-chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.sn-chips button{font:inherit;font-size:12.5px;padding:5px 11px;border-radius:999px;border:1px solid #DCDFF3;background:#fff;cursor:pointer;color:#333}
.sn-chips button.on{border-color:#5157D6;background:#EEF0FF;color:#2F33A6}
.sn-row{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:10px 0;border-top:1px solid #EEF0F6;font-size:14px;color:#333;flex-wrap:wrap}
.sn-row:first-of-type{margin-top:10px}
.sn-mini{display:flex;align-items:center;gap:4px}.sn-mini input{width:110px;border:1px solid #DCDFF3;border-radius:8px;padding:6px 8px;font:inherit;font-size:14.5px;text-align:right}.sn-mini em{font-style:normal;color:#6B7192;font-size:13px}
.sn-step{display:flex;align-items:center;border:1px solid #DCDFF3;border-radius:10px;overflow:hidden}
.sn-step button{width:34px;height:32px;border:0;background:#F4F5FC;font-size:17px;cursor:pointer;color:#2B3160}
.sn-step b{min-width:34px;text-align:center;font-weight:500}
.sn-more summary{cursor:pointer;font-size:13px;color:#5157D6;padding:8px 0;border-top:1px solid #EEF0F6}
.sn-out{border-radius:16px;padding:16px;background:linear-gradient(160deg,#2B3160,#1D2147);color:#fff;display:flex;flex-direction:column}
.sn-out>small{font-size:13px;color:#C9CCF5}
.sn-out>b{font-size:32px;font-weight:500;letter-spacing:-.5px;margin-top:2px}
.sn-out>p{margin:0;font-size:13px;color:#C9CCF5;min-height:18px}
.sn-donut{display:flex;align-items:center;gap:12px;margin:12px 0 6px}
.sn-donut div{display:flex;flex-direction:column;font-size:12.5px;color:#C9CCF5}.sn-donut div b{font-size:22px;font-weight:500;color:#fff}
.sn-list{list-style:none;margin:6px 0 0;padding:0;font-size:13.5px}
.sn-list li{display:flex;justify-content:space-between;padding:6px 0;border-top:1px solid rgba(255,255,255,.12);color:#E6E8FF}
.sn-list li i{font-style:normal;color:#9EA3D6;font-size:12px;margin-left:4px}
.sn-list li.sum{font-weight:500;color:#fff}
.sn-diff{margin:8px 0 0!important;padding:8px 10px;border-radius:10px;background:rgba(255,255,255,.08);font-size:12.5px!important;color:#E6E8FF!important;line-height:1.55}
.sn-act{display:flex;gap:6px;margin-top:10px}
.sn-act button{flex:1;font:inherit;font-size:13.5px;padding:9px;border-radius:10px;border:1px solid rgba(255,255,255,.25);background:rgba(255,255,255,.08);color:#fff;cursor:pointer}
.sn-box{margin-top:14px;border:1px solid #E3E6F5;border-radius:16px;padding:12px 14px;background:#FAFBFF}
.sn-box h3{margin:0 0 6px;font-size:15px;font-weight:500}
.sn-rz{margin:10px 0 0;font-size:14px;line-height:1.65}
.sn-rz b{font-weight:500;color:#2F33A6}
.sn-t td,.sn-t th{white-space:nowrap;text-align:right}.sn-t td:first-child,.sn-t th:first-child{text-align:left}
.sn-t tr.me td{background:#EEF0FF;font-weight:500}
@media(max-width:720px){.sn-wrap{grid-template-columns:1fr}.sn-out>b{font-size:30px}}
</style>
</section>'''

JS = r'''<script>
(function(){var $=HL.$,$$=HL.$$;
var R27={np:0.05,hi:0.03595,lt:0.139,em:0.009},R26={np:0.0475,hi:0.03595,lt:0.1314,em:0.009};
var S={base:'y',sev:0,fam:1,kid:0,pct:1,em:0.009,raise:5};
function num(v){return parseInt(String(v).replace(/[^\d]/g,''),10)||0}
function w(n){return Math.round(n).toLocaleString()+'원'}
function f10(n){return Math.floor(n/10)*10}
function ko(n){n=Math.round(n);if(n<10000)return '';var e=Math.floor(n/1e8),m=Math.floor(n%1e8/1e4),r=n%1e4;return (e?e+'억 ':'')+(m?m.toLocaleString()+'만':'')+(r?' '+r.toLocaleString():'')+'원'}
function ded(T){return T<=5e6?T*.7:T<=15e6?3.5e6+(T-5e6)*.4:T<=45e6?7.5e6+(T-15e6)*.15:T<=1e8?12e6+(T-45e6)*.05:Math.min(14.75e6+(T-1e8)*.02,2e7)}
function prog(x){var B=[[14e6,.06,0],[5e7,.15,1.26e6],[8.8e7,.24,5.76e6],[1.5e8,.35,1.544e7],[3e8,.38,1.994e7],[5e8,.4,2.594e7],[1e9,.42,3.594e7],[1e99,.45,6.594e7]];for(var i=0;i<B.length;i++)if(x<=B[i][0])return Math.max(0,x*B[i][1]-B[i][2])}
function spc(T,n){var a=n===1?[3.1e6,.04,.015,.005]:n===2?[3.6e6,.04,.02,.01]:[5e6,.07,.05,.03];if(T>1.2e8)return 0;
 var v=T<=3e7?a[0]+T*a[1]:T<=4.5e7?a[0]+T*a[1]-(T-3e7)*.05:T<=7e7?a[0]+T*a[2]:a[0]+T*a[3];if(n>=3&&T>4e7)v+=(T-4e7)*.04;return v}
function credit(c,T){var v=c<=1.3e6?c*.55:715000+(c-1.3e6)*.3,l=T<=3.3e7?74e4:T<=7e7?Math.max(66e4,74e4-(T-3.3e7)*.008):T<=1.2e8?Math.max(5e5,66e4-(T-7e7)*.5):Math.max(2e5,5e5-(T-1.2e8)*.5);return Math.min(v,l)}
function itax(M,n,kid){if(M<1060000)return 0;var T=M*12,E=T-ded(T),pen=Math.min(Math.max(M,4e5),6.59e6)*.045*12,b=E-1.5e6*n-pen-spc(T,n);if(b<=0)return 0;var c=prog(b);c-=credit(c,T);var m=c/12;
 var kd=kid<=0?0:kid===1?20830:kid===2?45830:45830+(kid-2)*33330;return Math.max(0,m-kd)}
function calc(amount,R,o){o=o||S;var M=o.base==='y'?amount/(o.sev?13:12):amount,nt=Math.min(num($('#snNt').value),M),tx=M-nt;
 var npb=Math.floor(Math.min(Math.max(tx,4e5),6.59e6)/1000)*1000,np=f10(npb*R.np),hi=f10(tx*R.hi),lt=f10(hi*R.lt/ R.hi*R.hi/0.0719*0.0719),em=f10(tx*(R===R27?o.em:R.em));
 lt=f10(hi*R.lt);var it=f10(itax(tx,Math.max(1,o.fam),o.kid)*o.pct),lo=f10(it*0.1),sum=np+hi+lt+em+it+lo;return {M:M,np:np,hi:hi,lt:lt,em:em,it:it,lo:lo,sum:sum,net:M-sum}}
function amt(){return num($('#snA').value)}
function draw(){var a=amt(),r=calc(a,R27),r6=calc(a,R26);$('#snKo').textContent=ko(a);
 $('#snNet').textContent=w(r.net);$('#snNetK').textContent=ko(r.net)+(S.base==='y'?' · 세전 월 '+w(r.M):'');
 var p=r.M?r.net/r.M*100:0;$('#snArc').setAttribute('stroke-dasharray',p.toFixed(1)+' '+(100-p).toFixed(1));$('#snRate').textContent=p.toFixed(1)+'%';$('#snYear').textContent='연 실수령 약 '+w(r.net*12);
 $('#snList').innerHTML=[['국민연금','5%',r.np],['건강보험','3.595%',r.hi],['장기요양','건보료의 13.90%',r.lt],['고용보험',(S.em*100).toFixed(1)+'%',r.em],['소득세',S.pct===1?'간이세액':Math.round(S.pct*100)+'%',r.it],['지방소득세','소득세의 10%',r.lo]].map(function(x){return '<li><span>'+x[0]+'<i>'+x[1]+'</i></span><span>'+w(x[2])+'</span></li>'}).join('')+'<li class="sum"><span>공제 합계</span><span>'+w(r.sum)+'</span></li>';
 var d=r6.net-r.net;$('#snDiff').textContent=a?(d>0?'2026년 요율이었다면 월 '+w(d)+' 더 받았어요 (국민연금 4.75%→5%, 장기요양 13.14%→13.90%). 1년이면 '+w(d*12)+'이에요.':'2026년과 실수령이 같아요.'):'';
 var rz=S.raise,ra=calc(S.base==='y'?a*(1+rz/100):a*(1+rz/100),R27);$('#snRz').innerHTML=a?(S.base==='y'?'연봉 '+w(a)+' → <b>'+w(a*(1+rz/100))+'</b>':'월급 '+w(a)+' → <b>'+w(a*(1+rz/100))+'</b>')+'이 되면 월 실수령은 '+w(r.net)+' → <b>'+w(ra.net)+'</b>, 한 달에 <b>'+w(ra.net-r.net)+'</b> 늘어요. 늘어난 세전 금액 중 '+((ra.net-r.net)/Math.max(1,ra.M-r.M)*100).toFixed(1)+'%가 손에 들어와요.':'';
 var rows=[],cur=S.base==='y'?a:a*12;for(var y=2e7;y<=1.5e8;y+=y<1e8?5e6:1e7)rows.push(y);
 $('#snTN').textContent='(비과세 월 '+w(num($('#snNt').value))+', 부양가족 '+S.fam+'명'+(S.kid?', 자녀 '+S.kid+'명':'')+(S.sev?', 퇴직금 포함':'')+')';
 $('#snTab').innerHTML=rows.map(function(y){var o={};for(var k in S)o[k]=S[k];o.base='y';var x=calc(y,R27,o);var me=cur>=y&&cur<y+(y<1e8?5e6:1e7);return '<tr class="'+(me?'me':'')+'"><td>'+(y/1e4).toLocaleString()+'만</td><td>'+w(x.net)+'</td><td>'+w(x.sum)+'</td><td>'+w(x.np)+'</td><td>'+w(x.hi+x.lt)+'</td><td>'+w(x.it+x.lo)+'</td></tr>'}).join('');
 try{HL.store.set('sn:v',{a:$('#snA').value,nt:$('#snNt').value,S:S})}catch(e){}}
function fmt(el){var v=num(el.value);el.value=v?v.toLocaleString():''}
function seg(id,key,conv){$$('#'+id+' button').forEach(function(b){b.onclick=function(){S[key]=conv(b.dataset.v);$$('#'+id+' button').forEach(function(x){x.classList.toggle('on',x===b)});if(key==='base'){$('#snAL').textContent=S.base==='y'?'연봉':'월급';var a=amt();$('#snA').value=(S.base==='m'?Math.round(a/12/1000)*1000:a*12).toLocaleString()}draw()}})}
seg('snBase','base',String);seg('snSev','sev',Number);seg('snPct','pct',Number);seg('snEmp','em',Number);
$$('.sn-step').forEach(function(st){st.onclick=function(e){var b=e.target.closest('[data-s]');if(!b)return;var k=st.dataset.k,v=S[k]+(+b.dataset.s);S[k]=k==='fam'?Math.max(1,Math.min(11,v)):Math.max(0,Math.min(7,v));$(k==='fam'?'#snFam':'#snKid').textContent=S[k];draw()}});
$('#snA').addEventListener('input',function(){fmt(this);draw()});$('#snNt').addEventListener('input',function(){fmt(this);draw()});
$('#snChips').onclick=function(e){var b=e.target.closest('[data-d]');if(!b)return;var d=+b.dataset.d;$('#snA').value=d?Math.max(0,amt()+(S.base==='m'?d/10:d)).toLocaleString():'';draw()};
$('#snRaise').onclick=function(e){var b=e.target.closest('[data-r]');if(!b)return;S.raise=+b.dataset.r;$$('#snRaise button').forEach(function(x){x.classList.toggle('on',x===b)});draw()};
$('#snCopy').onclick=function(){var r=calc(amt(),R27),t=(S.base==='y'?'연봉 ':'월급 ')+w(amt())+' 2027년 월 실수령 '+w(r.net)+'\n국민연금 '+w(r.np)+' / 건강 '+w(r.hi)+' / 장기요양 '+w(r.lt)+' / 고용 '+w(r.em)+' / 소득세 '+w(r.it)+' / 지방세 '+w(r.lo)+'\nhonglife.co.kr/life/salary-net.html';(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){HL.toast('복사했어요')}).catch(function(){})};
$('#snReset').onclick=function(){try{HL.store.set('sn:v',null)}catch(e){}location.href=location.pathname};
var sv=null;try{sv=HL.store.get('sn:v',null)}catch(e){}
var q=new URLSearchParams(location.search),qa=num(q.get('a'));
if(qa){$('#snA').value=(qa<100000?qa*10000:qa).toLocaleString()}else if(sv&&sv.S){for(var k in sv.S)S[k]=sv.S[k];$('#snA').value=sv.a;$('#snNt').value=sv.nt;
 [['snBase','base'],['snSev','sev'],['snPct','pct'],['snEmp','em']].forEach(function(p){$$('#'+p[0]+' button').forEach(function(b){b.classList.toggle('on',String(b.dataset.v)===String(S[p[1]]))})});$('#snAL').textContent=S.base==='y'?'연봉':'월급';$('#snFam').textContent=S.fam;$('#snKid').textContent=S.kid;
 $$('#snRaise button').forEach(function(b){b.classList.toggle('on',+b.dataset.r===S.raise)})}
draw();
})();
</script>'''


def T(*rows):
    return ('<div class="scroll"><table class="t"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in rows[0]) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows[1:]) + '</tbody></table></div>')


def _f10(n): return int(n // 10 * 10)
def _ded(T): return T*.7 if T<=5e6 else 3.5e6+(T-5e6)*.4 if T<=15e6 else 7.5e6+(T-15e6)*.15 if T<=45e6 else 12e6+(T-45e6)*.05 if T<=1e8 else min(14.75e6+(T-1e8)*.02,2e7)
def _prog(x):
    for up,r,d in [(14e6,.06,0),(5e7,.15,1.26e6),(8.8e7,.24,5.76e6),(1.5e8,.35,1.544e7),(3e8,.38,1.994e7),(5e8,.4,2.594e7),(1e9,.42,3.594e7),(1e99,.45,6.594e7)]:
        if x<=up: return max(0,x*r-d)
def _spc(T,n):
    a=[3.1e6,.04,.015,.005] if n==1 else [3.6e6,.04,.02,.01] if n==2 else [5e6,.07,.05,.03]
    if T>1.2e8: return 0
    v=a[0]+T*a[1] if T<=3e7 else a[0]+T*a[1]-(T-3e7)*.05 if T<=4.5e7 else a[0]+T*a[2] if T<=7e7 else a[0]+T*a[3]
    if n>=3 and T>4e7: v+=(T-4e7)*.04
    return v
def _cr(c,T):
    v=c*.55 if c<=1.3e6 else 715000+(c-1.3e6)*.3
    l=74e4 if T<=3.3e7 else max(66e4,74e4-(T-3.3e7)*.008) if T<=7e7 else max(5e5,66e4-(T-7e7)*.5) if T<=1.2e8 else max(2e5,5e5-(T-1.2e8)*.5)
    return min(v,l)
def _itax(M,n=1):
    if M<1060000: return 0
    T=M*12;b=T-_ded(T)-1.5e6*n-min(max(M,4e5),6.59e6)*.045*12-_spc(T,n)
    if b<=0: return 0
    c=_prog(b);c-=_cr(c,T);return max(0,c/12)
def net(y,nt=200000,n=1):
    M=y/12;tx=M-min(nt,M);npb=int(min(max(tx,4e5),6.59e6)//1000*1000)
    np=_f10(npb*.05);hi=_f10(tx*.03595);lt=_f10(hi*.139);em=_f10(tx*.009);it=_f10(_itax(tx,n));lo=_f10(it*.1)
    return dict(M=M,np=np,hi=hi,lt=lt,em=em,it=it,lo=lo,sum=np+hi+lt+em+it+lo,net=M-(np+hi+lt+em+it+lo))
def _w(n): return f'{round(n):,}원'
YS=[2500,3000,3500,4000,4500,5000,5500,6000,7000,8000,9000,10000]
NTAB=T(('연봉','월 실수령','연 실수령(×12)','공제 합계','국민연금','소득세+지방세'),*[(f'{y:,}만 원',_w(net(y*1e4)['net']),_w(net(y*1e4)['net']*12),_w(net(y*1e4)['sum']),_w(net(y*1e4)['np']),_w(net(y*1e4)['it']+net(y*1e4)['lo'])) for y in YS])
def _para(y):
    r=net(y*1e4);r2=net(y*1e4,n=2)
    return f'<p><b>연봉 {y:,}만 원 실수령액</b> — 월 세전 {_w(r["M"])}에서 국민연금 {_w(r["np"])}, 건강보험 {_w(r["hi"])}, 장기요양 {_w(r["lt"])}, 고용보험 {_w(r["em"])}, 소득세·지방소득세 {_w(r["it"]+r["lo"])}을 빼면 <b>월 {_w(r["net"])}</b>이 들어와요(비과세 20만 원, 본인 1명). 배우자를 부양가족으로 올려 2명이 되면 월 {_w(r2["net"])}이에요.</p>'


RATES = T(('항목', '2026년', '2027년 (근로자)', '계산 기준'),
          ('국민연금', '4.75%', '<b>5%</b> (전체 10%)', '기준소득월액(41만~659만 원, 천 원 미만 버림)'),
          ('건강보험', '3.595%', '3.595% (전체 7.19%, 동결)', '보수월액(비과세 뺀 월급)'),
          ('장기요양보험', '건보료의 13.14%', '<b>건보료의 13.90%</b>', '건강보험료 × 13.90%'),
          ('고용보험', '0.9%', '0.9% (인상안 1.0%는 공포 전)', '보수월액'),
          ('소득세', '간이세액표', '간이세액표', '월급·부양가족·자녀 수'),
          ('지방소득세', '소득세의 10%', '소득세의 10%', '소득세'))

BODY = [
    ('연봉 실수령액 계산하는 법', '<p>연봉(또는 월급)을 넣으면 <b>2027년 요율</b>로 국민연금·건강보험·장기요양보험·고용보험과 소득세·지방소득세를 빼고 한 달에 실제로 통장에 들어오는 돈을 보여 줘요. +1000만·+100만·+10만 버튼으로 금액을 빠르게 바꾸고, 월급으로 바꿔 넣을 수도 있어요. 점심값 같은 비과세(식대 월 20만 원까지)는 기본으로 20만 원이 들어가 있고, 회사에 식대가 따로 없다면 0으로 바꾸세요.</p>'
     '<p>부양가족은 본인을 포함해 세요. 배우자·부모님을 기본공제 대상으로 올렸다면 그만큼 늘리면 소득세가 줄어요. 8세 이상 20세 이하 자녀가 있으면 자녀 수를 넣으세요. 결과는 남색 카드에 월 실수령액과 연 실수령액, 항목별 공제액, 실수령 비율(도넛 그래프)로 나와요.</p>'),
    ('2027년 4대보험 요율 — 무엇이 바뀌었나', '<p>2027년 1월부터 국민연금 보험료율이 9.5%에서 10%로 올라 근로자 몫이 4.75%에서 5%가 됐고, 장기요양보험료율도 건강보험료의 13.14%에서 13.90%로 올랐어요. 건강보험료율은 7.19%로 동결됐고, 고용보험 실업급여 보험료 인상안(1.8%→2.0%)은 발표됐지만 시행 시점이 확정되지 않아 기본은 0.9%로 두고 ‘더 자세히’에서 1.0%를 고를 수 있게 했어요.</p>' + RATES +
     '<p>그래서 같은 연봉이라도 2027년에는 실수령액이 조금 줄어요. 결과 카드 아래에 “2026년 요율이었다면 월 ○원 더 받았어요”로 차이를 바로 보여 줘요. 연봉 4,000만 원이면 한 달에 8천 원 안팎이 더 빠져요.</p>'),
    ('국민연금 상한·하한', '<p>국민연금은 월급 전체가 아니라 <b>기준소득월액</b>에 요율을 곱해요. 2026년 7월~2027년 6월에는 하한이 41만 원, 상한이 659만 원이라 월급이 659만 원을 넘어도 국민연금은 659만 원 × 5% = 329,500원에서 더 늘지 않아요. 그래서 연봉이 높아질수록 실수령 비율이 생각보다 덜 떨어지는 구간이 생겨요. 2027년 7월부터 적용할 상·하한은 2027년 3월 무렵 새로 고시돼요.</p>'),
    ('소득세는 어떻게 계산하나요', '<p>회사는 매달 <b>근로소득 간이세액표</b>에 따라 소득세를 떼요. 간이세액표는 월급을 1년치로 바꿔 근로소득공제, 본인·가족 기본공제(1명당 150만 원), 국민연금 공제, 건강보험 등을 대신하는 특별공제 산식, 근로소득세액공제를 반영해 만든 표예요. 이 계산기는 같은 산식으로 세액을 계산해서, 국세청 표와 몇천 원 차이가 날 수 있어요.</p>'
     '<p>자녀가 있으면 8세 이상 20세 이하 자녀 1명은 월 20,830원, 2명은 45,830원을 간이세액에서 빼고(2026년 3월 개정), 3명부터는 1명당 33,330원씩 더 빼요. 지방소득세는 소득세의 10%예요.</p>'),
    ('원천징수 80%·100%·120% 선택', '<p>근로자는 회사에 신청해 간이세액표 금액의 80%, 100%, 120% 중 하나로 소득세를 떼게 할 수 있어요. 80%를 고르면 매달 실수령이 늘지만 연말정산 때 덜 돌려받거나 더 낼 수 있고, 120%를 고르면 매달 조금 덜 받고 연말정산 환급이 커져요. ‘더 자세히’에서 비율을 바꾸면 월 실수령이 얼마나 달라지는지 바로 볼 수 있어요. 한 번 고르면 그해 안에는 바꿀 수 없으니 신중하게 고르세요.</p>'),
    ('퇴직금 포함 연봉이란', '<p>연봉 계약서에 “퇴직금 포함”이라고 적혀 있으면 연봉을 13으로 나눠 12개월은 월급으로 주고, 1개월분은 퇴직금으로 쌓는다는 뜻이에요. 그래서 같은 연봉 4,000만 원이라도 퇴직금 별도라면 월 세전 333만 원, 포함이라면 월 307만 원이 돼요. 퇴직금을 연봉에 나눠 주는 방식은 법으로 인정되지 않는 경우가 많아 계약 내용을 꼭 확인하세요.</p>'),
    ('2027년 연봉별 실수령액 표 (비과세 20만 원·본인 1명)', '<p>2027년 요율로 계산한 연봉별 월 실수령액이에요. 부양가족·자녀·비과세가 다르면 위 계산기 아래의 연봉별 표가 내 조건으로 다시 계산해 줘요.</p>' + NTAB),
    ('연봉 3,000만·4,000만·5,000만·6,000만 원 실수령 자세히', ''.join(_para(y) for y in (3000, 4000, 5000, 6000, 8000, 10000))),
    ('연봉 3,000·4,000·5,000만 원 실수령액', '<p>많이 찾는 연봉의 2027년 월 실수령액은 아래 ‘연봉별 실수령액 표’에서 지금 넣은 조건(비과세·부양가족·자녀·퇴직금)으로 바로 계산돼요. 비과세 월 20만 원·본인 1명 기준 금액은 바로 위 표에 정리해 뒀어요.</p>'
     '<p>표에서 지금 연봉이 들어가는 줄은 파랗게 표시돼요. 연봉 협상이나 이직 제안을 받았다면 두 금액을 차례로 넣어 보거나, ‘연봉이 오르면 실수령은?’에서 3·5·10·20% 인상 시 한 달에 실제로 얼마가 늘어나는지 확인하세요. 세금과 보험료가 함께 늘어서 인상분의 70~80% 정도만 손에 들어오는 게 보통이에요.</p>'),
    ('연봉 협상·이직 때 실수령으로 비교하기', '<p>연봉 제안을 비교할 때는 세전 연봉보다 <b>월 실수령액</b>과 조건을 함께 보세요. 퇴직금 포함 여부, 식대·교통비 같은 비과세 수당, 상여금이 연봉에 들어 있는지(성과급은 못 받을 수도 있음), 포괄임금제로 야근수당이 연봉에 포함됐는지에 따라 실제 손에 남는 돈이 크게 달라져요. 예를 들어 퇴직금 포함 연봉 4,400만 원은 퇴직금 별도 연봉 4,000만 원과 월 세전이 비슷해요.</p>'
     '<p>이직으로 연봉이 10% 오르면 세금과 보험료도 함께 늘어 월 실수령은 보통 7~8% 정도 늘어나요. ‘연봉이 오르면 실수령은?’에서 인상률을 눌러 보면 늘어난 세전 금액 가운데 몇 %가 실제로 손에 들어오는지 바로 나와요.</p>'),
    ('월급 실수령액과 연봉 실수령액', '<p>월급으로 계산하려면 위쪽에서 ‘월급’을 누르세요. 세전 월급을 넣으면 같은 방식으로 실수령액이 나와요. 연 실수령액은 월 실수령액 × 12로 어림한 값이에요. 상여금·성과급이 따로 나오는 회사라면 상여가 나오는 달에는 그 금액만큼 소득세와 보험료가 더 빠지고, 건강보험료는 다음 해 4월 정산 때 더 내거나 돌려받을 수 있어요.</p>'),
    ('급여명세서와 금액이 다를 때', '<ul><li><b>비과세 항목</b>: 식대 외에 자가운전보조금(월 20만 원), 출산·보육수당(월 20만 원), 연구보조비 등이 있으면 과세 대상이 줄어요.</li><li><b>국민연금 기준소득월액</b>: 입사 때 신고한 금액이나 전년도 소득 기준이라 이번 달 월급과 다를 수 있어요.</li><li><b>건강보험 정산</b>: 매년 4월 전년도 보수로 정산해 추가로 빠지거나 돌려받아요.</li><li><b>만 60세 이상</b>: 국민연금을 내지 않아요.</li><li><b>회사 규모·업종</b>: 산재보험과 고용안정 보험료는 회사만 내서 월급에서 빠지지 않아요.</li></ul>'),
    ('연말정산으로 돌려받는 돈', '<p>매달 떼는 소득세는 어디까지나 미리 걷는 돈이에요. 다음 해 2월 연말정산에서 신용카드 사용액, 의료비, 교육비, 월세, 연금저축·IRP 납입액, 보험료 등을 반영해 실제 세금을 다시 계산하고, 많이 냈으면 돌려받아요. 그래서 1년 전체로 보면 실제 손에 남는 돈은 이 계산기 결과보다 조금 많을 수 있어요. 연말정산 예상 환급은 연말정산 계산기에서 따로 볼 수 있어요.</p>'),
    ('연봉 실수령액 계산 순서 정리', '<ol><li>월 세전 = 연봉 ÷ 12 (퇴직금 포함이면 ÷ 13)</li><li>과세 대상 = 월 세전 − 비과세</li><li>국민연금 = 과세 대상(천 원 미만 버림, 41만~659만 원) × 5%</li><li>건강보험 = 과세 대상 × 3.595%, 장기요양 = 건강보험료 × 13.90%</li><li>고용보험 = 과세 대상 × 0.9%</li><li>소득세 = 간이세액표(부양가족·자녀 반영) × 선택 비율, 지방소득세 = 소득세 × 10%</li><li>월 실수령 = 월 세전 − 공제 합계 (각 금액 10원 미만 버림)</li></ol>'),
]

FAQ = [
    ('2027년 연봉 실수령액은 얼마나 줄었어요?', '국민연금이 4.75%→5%, 장기요양이 건강보험료의 13.14%→13.90%로 올라 같은 연봉이면 월 몇천~1만 원대가 더 빠져요. 결과 카드에 2026년과의 차이가 나와요.'),
    ('연봉 4,000만 원 실수령액은 얼마예요?', '비과세 월 20만 원, 본인 1명 기준으로 2027년 월 '+_w(net(4e7)['net'])+'이에요.'),
    ('연봉 5,000만 원 실수령액은요?', '같은 조건으로 월 '+_w(net(5e7)['net'])+'이에요. 부양가족·자녀 수에 따라 소득세가 달라져요.'),
    ('비과세 20만 원은 꼭 넣어야 해요?', '회사에서 식대를 비과세로 주면 넣고, 없으면 0으로 바꾸세요. 비과세가 클수록 실수령이 늘어요.'),
    ('부양가족 수에 본인도 넣어요?', '네. 본인을 포함해서 세요. 배우자·부모님을 기본공제로 올렸다면 그만큼 더하세요.'),
    ('퇴직금 포함이면 실수령이 얼마나 줄어요?', '연봉을 13으로 나눠 월급을 주기 때문에 월 세전이 약 8% 줄어요. ‘연봉에 포함’을 누르면 바로 보여요.'),
    ('간이세액표와 금액이 조금 달라요.', '같은 산식으로 계산하지만 표는 급여 구간의 가운데 값으로 만들어 몇천 원 차이가 날 수 있어요.'),
    ('원천징수 80%를 고르면 좋아요?', '매달 실수령은 늘지만 연말정산 환급이 줄거나 추가 납부가 생길 수 있어요.'),
    ('국민연금은 월급이 많아도 더 안 늘어요?', '기준소득월액 상한 659만 원까지만 계산해서 월 329,500원에서 멈춰요.'),
    ('고용보험은 2027년에 오르나요?', '실업급여 보험료율을 1.8%에서 2.0%로 올리는 안이 발표됐지만 시행이 확정되지 않았어요. ‘더 자세히’에서 1.0%를 골라 미리 볼 수 있어요.'),
    ('월급으로도 계산돼요?', '위쪽 ‘월급’을 누르고 세전 월급을 넣으면 돼요.'),
    ('계산 결과를 저장할 수 있어요?', '‘결과 복사’로 글을 복사하고, 넣은 값은 이 기기에 남아서 다음에 들어와도 그대로예요.'),
]

P = dict(slug='salary-net', url='/life/salary-net.html', sec=('생활·행정', '/life/'), crumb3=' › 연봉 실수령액', nosafe=True, warn='',
         name='연봉 실수령액 — 2027 월급 실수령, 4대보험·소득세 얼마',
         h1='2027 <b>연봉 실수령액</b> — 월급에서 얼마나 빠질까',
         lead='연봉이나 월급을 넣으면 2027년 요율(국민연금 5%, 장기요양 13.90%)로 4대보험·소득세를 빼고 한 달에 실제로 받는 돈을 보여 줘요. 2026년보다 얼마 줄었는지, 연봉이 오르면 얼마 늘어나는지, 연봉별 실수령표까지 한 번에.',
         desc='2027년 연봉 실수령액·월급 실수령액. 국민연금 5%·건강보험 3.595%·장기요양 13.90%·고용보험으로 공제액과 월 실수령 계산, 부양가족·자녀·비과세·퇴직금 포함, 원천징수 80·100·120%, 2026년 대비 차이, 연봉별 실수령표.',
         tool=(HTML, JS),
         rel=('<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>'
              '<li><a href="/sheet/insurance-table.html"><b>4대보험 계산표</b><span>근로자·사업주 부담 엑셀</span></a></li>'
              '<li><a href="/doc/payslip.html"><b>임금명세서</b><span>급여명세서 PDF 만들기</span></a></li>'
              '<li><a href="/sheet/payroll.html"><b>급여 대장</b><span>직원별 급여·공제 엑셀</span></a></li>'
              '<li><a href="/life/percent.html"><b>퍼센트 계산</b><span>연봉 인상률·증감률</span></a></li></ul></section>'),
         body=BODY, faq=FAQ,
         src='<li>국민연금 10%(근로자 5%): 국민연금법 개정(2025), 2027년 1월 시행 — 국민연금공단 안내</li><li>건강보험 7.19% 동결: 건강보험정책심의위원회(2026.9.8)</li><li>장기요양 건강보험료의 13.90%: 2027년 장기요양보험료율</li><li>근로소득 간이세액표: 소득세법 시행령 별표 2(2026.2.27 개정)</li>')

if __name__ == '__main__':
    print('wrote', G.page(P))
