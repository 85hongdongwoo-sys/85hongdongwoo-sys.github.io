#!/usr/bin/env python3
"""환율 조회·환율 계산 (/life/exchange-rate.html) — 2027-01-02.
경쟁 확인: 하나은행 현재환율 조회(통화 57종, 매매기준율·현찰 사실 때/파실 때·송금 보낼 때/받을 때, 스프레드율 공개), 토스·은행 앱 환율 계산(우대율).
+10%: 원화↔외화 양방향 계산, 매매기준율과 현찰·송금 예상 환율(하나은행 고시 스프레드율 참고), 환율 우대 0~90% 적용 비용과 절약액,
 1년 그래프(1주·1달·3달·1년 변동, 최저·최고·평균), 주요 통화 표(전날 대비), 여행 예산 환전 계산, 100엔·100동 단위 안내.
검색어(네이버 2027-01): 환율 11,815,500 / 엔화환율 5,044,300 / 달러환율 2,542,000 / 미국환율 1,352,800 / 환율계산기 1,287,500 / 일본환율 1,265,600 /
 베트남환율 622,800 / 유로환율 562,000 / 중국환율 498,700 / 원달러환율 374,400 / 환율조회 368,200 / 호주환율 349,800 / 대만환율 292,200 / 위안화환율 241,700 / 태국환율 232,100.
자료: /data/pub/fx.json (fetch.py fx — open.er-api.com 최신값, frankfurter.app 유럽중앙은행 일별 1년). 은행 고시 환율과 조금 다를 수 있음."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'hwp'))
import gen_hwp_tools as G
G.DATE = '2027-01-02'

# code, 이름, 단위, 현찰 살 때 %, 현찰 팔 때 %, 나라
CUR = [
    ('USD', '미국 달러', 1, 1.75, 1.75, '미국'), ('JPY', '일본 엔', 100, 1.75, 1.75, '일본'), ('EUR', '유로', 1, 1.99, 1.99, '유럽'),
    ('CNY', '중국 위안', 1, 5.0, 5.0, '중국'), ('VND', '베트남 동', 100, 11.8, 11.8, '베트남'), ('TWD', '대만 달러', 1, 13.1, 10.0, '대만'),
    ('THB', '태국 바트', 1, 5.0, 6.0, '태국'), ('AUD', '호주 달러', 1, 1.97, 1.97, '호주'), ('PHP', '필리핀 페소', 1, 10.0, 8.2, '필리핀'),
    ('HKD', '홍콩 달러', 1, 1.97, 1.97, '홍콩'), ('SGD', '싱가포르 달러', 1, 1.99, 1.99, '싱가포르'), ('GBP', '영국 파운드', 1, 1.97, 1.97, '영국'),
    ('CAD', '캐나다 달러', 1, 1.97, 1.97, '캐나다'), ('NZD', '뉴질랜드 달러', 1, 1.97, 1.97, '뉴질랜드'), ('CHF', '스위스 프랑', 1, 1.97, 1.97, '스위스'),
    ('MYR', '말레이시아 링깃', 1, 7.4, 7.4, '말레이시아'), ('IDR', '인도네시아 루피아', 100, 10.0, 10.0, '인도네시아'), ('MOP', '마카오 파타카', 1, 0, 0, '마카오'),
    ('MNT', '몽골 투그릭', 1, 0, 0, '몽골'), ('INR', '인도 루피', 1, 0, 0, '인도'), ('TRY', '튀르키예 리라', 1, 0, 0, '튀르키예'),
    ('AED', '아랍에미리트 디르함', 1, 5.5, 6.9, 'UAE'), ('MXN', '멕시코 페소', 1, 10.5, 10.5, '멕시코'), ('CZK', '체코 코루나', 1, 8.5, 9.0, '체코'),
    ('HUF', '헝가리 포린트', 1, 9.3, 8.0, '헝가리'), ('PLN', '폴란드 즈워티', 1, 8.0, 8.0, '폴란드'), ('KHR', '캄보디아 리엘', 1, 0, 0, '캄보디아'),
    ('LAK', '라오스 킵', 1, 0, 0, '라오스'), ('KZT', '카자흐스탄 텡게', 1, 0, 0, '카자흐스탄'), ('BRL', '브라질 헤알', 1, 10.2, 10.0, '브라질'),
    ('RUB', '러시아 루블', 1, 9.5, 17.5, '러시아'), ('ZAR', '남아공 랜드', 1, 8.0, 8.0, '남아공'), ('SEK', '스웨덴 크로나', 1, 0, 0, '스웨덴'),
    ('NOK', '노르웨이 크로네', 1, 0, 0, '노르웨이'), ('DKK', '덴마크 크로네', 1, 0, 0, '덴마크'), ('SAR', '사우디 리얄', 1, 6.3, 6.9, '사우디'), ('EGP', '이집트 파운드', 1, 0, 0, '이집트')]
import json as _j
CURJS = _j.dumps([list(c) for c in CUR], ensure_ascii=False)

HTML = r'''<section class="card tool fxw" id="tool">
<div class="fx-chips" id="fxChips"></div>
<div class="fx-calc">
 <div class="fx-row"><label for="fxA" id="fxAL">미국 달러</label><input id="fxA" inputmode="decimal" value="100"><select id="fxC" aria-label="통화 고르기"></select></div>
 <button type="button" class="fx-sw" id="fxSw" aria-label="방향 바꾸기">⇅</button>
 <div class="fx-row"><label for="fxK">대한민국 원</label><input id="fxK" inputmode="numeric"><span class="fx-u">원</span></div>
 <p class="fx-rate" id="fxRate">환율을 불러오는 중…</p>
</div>
<div class="fx-box">
 <h3>은행에서 바꾸면 얼마? <small>(현찰·송금 예상)</small></h3>
 <div class="fx-pref"><span>환율 우대</span><input type="range" id="fxP" min="0" max="90" step="10" value="50" aria-label="환율 우대율"><b id="fxPV">50%</b></div>
 <div class="scroll"><table class="fx-t"><thead><tr><th>구분</th><th>적용 환율</th><th id="fxTh">필요 원화</th></tr></thead><tbody id="fxBank"></tbody></table></div>
 <p class="note" id="fxBankN"></p>
</div>
<div class="fx-box">
 <h3>최근 환율 흐름 <small id="fxHN"></small></h3>
 <div class="fx-per" id="fxPer"><button type="button" data-p="7">1주</button><button type="button" data-p="31">1달</button><button type="button" data-p="92" class="on">3달</button><button type="button" data-p="366">1년</button></div>
 <svg id="fxG" viewBox="0 0 340 150" preserveAspectRatio="none" aria-label="환율 그래프"></svg>
 <div class="fx-st" id="fxSt"></div>
</div>
<div class="fx-box">
 <h3>여행 환전 계산</h3>
 <div class="fx-trip"><label>여행 예산(원)<input id="fxBud" inputmode="numeric" value="1000000"></label><label>현지 카드 사용 비율<select id="fxCard"><option value="0">카드 안 씀</option><option value="30">30%</option><option value="50" selected>50%</option><option value="70">70%</option></select></label></div>
 <div id="fxTrip" class="fx-tr"></div>
</div>
<div class="fx-box">
 <h3>주요 통화 환율표</h3>
 <div class="scroll"><table class="fx-t fx-all"><thead><tr><th>통화</th><th>원화 기준</th><th>전날 대비</th><th>현찰 살 때(예상)</th></tr></thead><tbody id="fxAll"></tbody></table></div>
</div>
<p class="note fx-src" id="fxSrc"></p>
<style>
.fx-chips{display:flex;gap:6px;overflow-x:auto;padding-bottom:6px;scrollbar-width:none}
.fx-chips::-webkit-scrollbar{display:none}
.fx-chips button{flex:0 0 auto;border:1px solid #DCDFF3;background:#fff;border-radius:999px;padding:6px 12px;font:inherit;font-size:13.5px;cursor:pointer;color:#333}
.fx-chips button.on{background:#EEF0FF;border-color:#C2C7F5;color:#3C45C8}
.fx-calc{margin-top:6px;border-radius:16px;padding:12px;background:linear-gradient(135deg,#F3F1FF,#EAF3FF);position:relative}
.fx-row{display:grid;grid-template-columns:1fr;gap:4px;background:#fff;border-radius:12px;padding:8px 10px;border:1px solid #E3E6F6}
.fx-row label{font-size:12.5px;color:#596081}
.fx-row input{border:0;font:inherit;font-size:26px;font-weight:500;color:#1E2340;width:100%;min-width:0;padding:2px 0;outline:none;background:transparent}
.fx-row select{border:1px solid #E3E6F6;border-radius:10px;padding:4px 8px;font:inherit;font-size:14px;background:#fff;width:auto}
.fx-u{font-size:14px;color:#596081}
.fx-sw{display:block;margin:6px auto;border:1px solid #D6DAF5;background:#fff;border-radius:50%;width:34px;height:34px;font-size:17px;cursor:pointer;color:#4B4FB8}
.fx-rate{margin:8px 2px 0;font-size:13.5px;color:#3B4065;line-height:1.55}
.fx-rate b{font-weight:500;color:#3C45C8}
.fx-box{margin-top:12px;border:1px solid #E5E8F3;border-radius:16px;padding:12px 14px;background:#fff}
.fx-box h3{margin:0 0 8px;font-size:15px;font-weight:500}.fx-box h3 small{font-weight:400;color:#7C83E6;font-size:12px}
.fx-pref{display:flex;align-items:center;gap:8px;font-size:13.5px;margin-bottom:6px}.fx-pref input{flex:1;accent-color:#8C92EC}.fx-pref b{font-weight:500;color:#3C45C8;min-width:40px;text-align:right}
.fx-t{width:100%;border-collapse:collapse;font-size:13.5px}
.fx-t th,.fx-t td{padding:7px 6px;border-bottom:1px solid #EEF0F7;text-align:right;white-space:nowrap}
.fx-t th{background:#F5F6FD;font-weight:500;text-align:center;font-size:12.5px;color:#4E5968}
.fx-t td:first-child{text-align:left}
.fx-t .up{color:#D9485F}.fx-t .dn{color:#3C6FD6}
.fx-all td:first-child{cursor:pointer}
.fx-per{display:flex;gap:6px;margin-bottom:6px}.fx-per button{border:1px solid #DCDFF3;background:#fff;border-radius:999px;padding:4px 11px;font:inherit;font-size:12.5px;cursor:pointer}
.fx-per button.on{background:#EEF0FF;color:#3C45C8;border-color:#C2C7F5}
#fxG{width:100%;height:150px;display:block;background:#FAFBFF;border-radius:10px}
.fx-st{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:8px;font-size:12px;color:#596081;text-align:center}
.fx-st b{display:block;font-size:13.5px;font-weight:500;color:#1E2340}
.fx-trip{display:flex;gap:10px;flex-wrap:wrap}.fx-trip label{display:flex;flex-direction:column;gap:3px;font-size:12.5px;color:#596081;flex:1 1 140px}
.fx-trip input,.fx-trip select{min-height:38px;border:1px solid #DCDFF3;border-radius:10px;padding:4px 10px;font:inherit;font-size:15px;background:#fff}
.fx-tr{margin-top:10px;font-size:14px;line-height:1.7}.fx-tr b{font-weight:500;color:#3C45C8}
@media(max-width:480px){.fx-row input{font-size:22px}.fx-st{grid-template-columns:repeat(2,1fr)}}
</style>
</section>'''

JS = r'''<script>
(function(){var $=HL.$,$$=HL.$$,esc=HL.esc;var C=@CUR@,M={},R=null,H=null,cur='USD',dir=1,per=92;
C.forEach(function(c){M[c[0]]=c});
var TOP=['USD','JPY','EUR','CNY','VND','TWD','THB','AUD','PHP','HKD','SGD','GBP','CAD'];
function nm(c){return M[c][1]+(M[c][2]>1?' ('+M[c][2]+')':'')}
function fmt(n,d){return (Math.round(n*Math.pow(10,d))/Math.pow(10,d)).toLocaleString('ko-KR',{maximumFractionDigits:d})}
function unitKRW(c){return R[c]*M[c][2]}
function num(s){return parseFloat(String(s).replace(/[^0-9.]/g,''))||0}
function calc(src){if(!R)return;var u=M[cur][2],r=R[cur];
 if(src!=='k'){var a=num($('#fxA').value);$('#fxK').value=Math.round(a*r).toLocaleString('ko-KR')}else{var k=num($('#fxK').value);$('#fxA').value=fmt(k/r,2)}
 $('#fxRate').innerHTML=(u>1?u+' ':'1 ')+M[cur][1]+' = <b>'+fmt(unitKRW(cur),2)+'원</b> (기준 환율) · 1만 원 = '+fmt(10000/r,2)+' '+M[cur][1];
 bank();trip();HL.store.set('fx:c',cur)}
function bank(){var a=num($('#fxA').value),r=R[cur],m=M[cur],p=+$('#fxP').value/100;$('#fxPV').textContent=Math.round(p*100)+'%';
 var rows=[],base=a*r;function row(t,sp,sign){if(!sp){rows.push([t,'-','은행 고시 없음']);return}var full=r*(1+sign*sp/100),pref=r*(1+sign*sp/100*(1-p));rows.push([t,fmt(pref*m[2],2)+'원',Math.round(a*pref).toLocaleString('ko-KR')+'원'+(p&&sign>0?' <small style="color:#1F9E95">(-'+Math.round(a*(full-pref)).toLocaleString('ko-KR')+'원)</small>':'')])}
 rows.push(['기준 환율',fmt(r*m[2],2)+'원',Math.round(base).toLocaleString('ko-KR')+'원']);
 row('현찰 살 때',m[3],1);row('송금 보낼 때',m[3]?1:0,1);row('현찰 팔 때',m[4],-1);
 $('#fxTh').textContent=a.toLocaleString('ko-KR')+' '+m[1];
 $('#fxBank').innerHTML=rows.map(function(x){return '<tr><td>'+x[0]+'</td><td>'+x[1]+'</td><td>'+x[2]+'</td></tr>'}).join('');
 $('#fxBankN').innerHTML='현찰 살 때는 기준 환율에 스프레드('+(m[3]||'-')+'%)를 더하고, 우대율만큼 그 스프레드를 깎아 계산해요. 괄호는 우대 전보다 아끼는 돈이에요. 스프레드는 하나은행 고시(2026.12.31) 기준 참고값이라 은행·날짜마다 달라요.'}
function trip(){var b=num($('#fxBud').value),card=+$('#fxCard').value/100,m=M[cur],r=R[cur],sp=m[3]||2,p=+$('#fxP').value/100,cash=b*(1-card),fr=r*(1+sp/100*(1-p));
 $('#fxTrip').innerHTML='현금으로 바꿀 돈 <b>'+Math.round(cash).toLocaleString('ko-KR')+'원</b> → 약 <b>'+fmt(cash/fr,m[2]>1?0:2)+' '+m[1]+'</b> (우대 '+Math.round(p*100)+'% 기준)<br>카드로 쓸 돈 '+Math.round(b*card).toLocaleString('ko-KR')+'원은 해외 결제 수수료(보통 1~1.5%)를 생각해 두세요. 남은 현찰은 귀국해서 팔면 현찰 팔 때 환율이라 손해가 커요.'}
function hist(){if(!H||!H.s[cur]){$('#fxG').innerHTML='';$('#fxSt').innerHTML='';$('#fxHN').textContent=H?'(이 통화는 그래프 자료가 없어요)':'';return}
 var d=H.d,s=H.s[cur],n=Math.min(per,d.length),D=d.slice(-n),S=s.slice(-n).map(function(v){return v==null?null:v*M[cur][2]}),v=S.filter(function(x){return x!=null});if(!v.length)return;
 var mn=Math.min.apply(null,v),mx=Math.max.apply(null,v),W=340,Hh=150,pad=10,pts=[];S.forEach(function(x,i){if(x==null)return;pts.push([pad+i*(W-2*pad)/Math.max(1,n-1),Hh-pad-(x-mn)/Math.max(1e-9,mx-mn)*(Hh-2*pad)])});
 $('#fxG').innerHTML='<polyline fill="none" stroke="#7C83E6" stroke-width="2" points="'+pts.map(function(p){return p[0].toFixed(1)+','+p[1].toFixed(1)}).join(' ')+'"/><text x="4" y="12" font-size="10" fill="#8B95A1">'+fmt(mx,2)+'</text><text x="4" y="146" font-size="10" fill="#8B95A1">'+fmt(mn,2)+'</text>';
 var avg=v.reduce(function(a,b){return a+b},0)/v.length,ch=(v[v.length-1]-v[0])/v[0]*100;
 $('#fxHN').textContent='('+D[0]+' ~ '+D[D.length-1]+', '+(M[cur][2]>1?M[cur][2]+' ':'1 ')+M[cur][1]+' 기준)';
 $('#fxSt').innerHTML='<div><b>'+fmt(mn,2)+'</b>최저</div><div><b>'+fmt(mx,2)+'</b>최고</div><div><b>'+fmt(avg,2)+'</b>평균</div><div><b class="'+(ch>=0?'up':'dn')+'">'+(ch>=0?'+':'')+ch.toFixed(2)+'%</b>기간 변동</div>'}
function all(){var y=H&&H.d.length>1;$('#fxAll').innerHTML=TOP.concat(C.map(function(c){return c[0]}).filter(function(c){return TOP.indexOf(c)<0})).filter(function(c){return R[c]}).map(function(c){var m=M[c],v=unitKRW(c),ch='';
 if(y&&H.s[c]){var s=H.s[c],a=s[s.length-1],b=s[s.length-2];if(a&&b){var p=(a-b)/b*100;ch='<span class="'+(p>=0?'up':'dn')+'">'+(p>=0?'▲':'▼')+Math.abs(p).toFixed(2)+'%</span>'}}
 return '<tr data-c="'+c+'"><td>'+esc(m[5])+' '+c+(m[2]>1?' ('+m[2]+')':'')+'</td><td>'+fmt(v,2)+'원</td><td>'+(ch||'-')+'</td><td>'+(m[3]?fmt(v*(1+m[3]/100),2)+'원':'-')+'</td></tr>'}).join('')}
function pick(c){if(!M[c]||!R||!R[c])return;cur=c;$$('#fxChips button').forEach(function(b){b.classList.toggle('on',b.dataset.c===c)});$('#fxC').value=c;$('#fxAL').textContent=M[c][1];
 if(!$('#fxA').value)$('#fxA').value=c==='JPY'?'10000':c==='VND'?'1000000':'100';calc('a');hist()}
function start(){$('#fxChips').innerHTML=TOP.filter(function(c){return R[c]}).map(function(c){return '<button type="button" data-c="'+c+'">'+M[c][5]+' '+(c==='JPY'?'엔화':c==='USD'?'달러':c==='CNY'?'위안':c==='EUR'?'유로':M[c][1].split(' ').pop())+'</button>'}).join('');
 $('#fxC').innerHTML=C.filter(function(c){return R[c[0]]}).map(function(c){return '<option value="'+c[0]+'">'+c[0]+' '+esc(c[1])+'</option>'}).join('');
 var q=(new URLSearchParams(location.search).get('c')||'').toUpperCase();pick(M[q]?q:(HL.store.get('fx:c')||'USD'));all()}
$('#fxChips').onclick=function(e){var b=e.target.closest('[data-c]');if(b){$('#fxA').value='';pick(b.dataset.c)}};
$('#fxC').onchange=function(){$('#fxA').value='';pick(this.value)};
$('#fxA').addEventListener('input',function(){calc('a')});$('#fxK').addEventListener('input',function(){calc('k')});
$('#fxSw').onclick=function(){var k=$('#fxK');k.focus();k.select&&k.select()};
$('#fxP').addEventListener('input',function(){bank();trip()});$('#fxBud').addEventListener('input',trip);$('#fxCard').onchange=trip;
$('#fxPer').onclick=function(e){var b=e.target.closest('[data-p]');if(!b)return;per=+b.dataset.p;$$('#fxPer button').forEach(function(x){x.classList.toggle('on',x===b)});hist()};
$('#fxAll').onclick=function(e){var t=e.target.closest('[data-c]');if(t){$('#fxA').value='';pick(t.dataset.c);$('#tool').scrollIntoView({behavior:'smooth'})}};
function useFallback(){fetch('https://api.frankfurter.app/latest?from=KRW').then(function(r){return r.json()}).then(function(j){R={};Object.keys(j.rates).forEach(function(c){R[c]=1/j.rates[c]});$('#fxSrc').textContent='유럽중앙은행 기준 '+j.date+' 환율(빠른 자료를 받지 못해 대신 보여 줘요).';start()}).catch(function(){$('#fxRate').textContent='환율 자료를 받지 못했어요. 잠시 뒤 다시 열어 주세요.'})}
fetch('/data/pub/fx.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){R=j.krw;H=j.hist||null;
 $('#fxSrc').innerHTML='기준: 국제 외환시장 중간값(open.er-api.com, '+esc(j.src_time||j.updated)+'), 그래프는 유럽중앙은행 일별 기준. 은행 고시 매매기준율과 조금 다를 수 있으니 실제 환전 전에 은행 환율을 확인하세요. 갱신 '+esc(j.updated);start()}).catch(useFallback);
})();
</script>'''.replace('@CUR@', CURJS)

SPREAD = ('<div class="scroll"><table class="t"><thead><tr><th>통화</th><th>현찰 살 때 스프레드</th><th>현찰 팔 때 스프레드</th></tr></thead><tbody>'
          + ''.join(f'<tr><td>{c[5]} {c[0]}{" (" + str(c[2]) + ")" if c[2] > 1 else ""}</td><td>{c[3]}%</td><td>{c[4]}%</td></tr>' for c in CUR if c[3]) + '</tbody></table></div>')

BODY = [
    ('환율 조회와 환율 계산, 이렇게 써요',
     '<p>맨 위 통화 버튼(달러·엔화·유로·위안·베트남 동·대만 달러·태국 바트·호주 달러…)을 누르거나 목록에서 통화를 고른 뒤, 외화 금액을 넣으면 원화가, 원화를 넣으면 외화가 바로 계산돼요. 계산 바로 아래에는 그 통화 1단위(엔화·베트남 동·인도네시아 루피아는 100단위)가 몇 원인지와 1만 원이 외화로 얼마인지가 함께 나와요.</p>'
     '<p>그 아래 ‘은행에서 바꾸면 얼마?’는 같은 금액을 은행에서 <b>현찰로 살 때, 송금으로 보낼 때, 남은 현찰을 팔 때</b> 각각 얼마가 드는지 예상해 보여 줘요. 환율 우대 막대를 0%~90%로 움직이면 우대를 받았을 때 아끼는 돈이 괄호로 표시돼요. 주요 통화 환율표에서 줄을 누르면 그 통화로 바로 바뀌어요.</p>'),
    ('매매기준율·현찰 살 때·송금 보낼 때 차이',
     '<p>은행 환율표에는 여러 숫자가 있어요. <b>매매기준율</b>은 은행이 기준으로 삼는 가운데 값이고, 실제로 돈을 바꿀 때는 여기에 은행 몫(스프레드)이 붙어요. 외화 현찰을 살 때는 매매기준율보다 비싸게(현찰 사실 때), 남은 외화 현찰을 팔 때는 싸게(현찰 파실 때) 쳐 줘요. 해외 계좌로 돈을 보낼 때는 현찰보다 스프레드가 작은 <b>송금 보낼 때</b> 환율을 써요.</p>'
     '<p>하나은행 고시 방식으로는 현찰 사실 때 환율 = 매매기준율 × (1 + 스프레드율), 현찰 파실 때 환율 = 매매기준율 × (1 − 스프레드율)이에요. 달러·엔화는 스프레드가 1.75%로 작은 편이지만, 베트남 동(11.8%)·대만 달러(13.1%)·필리핀 페소(10%)처럼 거래가 적은 통화는 훨씬 커요. 그래서 동남아 여행 때는 달러로 바꿔 가서 현지에서 다시 바꾸는 방법(이중 환전)이 유리한 경우도 있어요.</p>'),
    ('통화별 현찰 스프레드 (참고)',
     '<p>이 계산기가 ‘현찰 살 때·팔 때’ 예상에 쓰는 스프레드율이에요. 하나은행이 2026년 12월 31일 고시한 값을 참고했고, 은행과 날짜에 따라 달라질 수 있어요.</p>' + SPREAD),
    ('환율 우대란 — 50%, 90%는 얼마나 아낄까',
     '<p>환율 우대는 스프레드(은행 몫)를 깎아 주는 비율이에요. 예를 들어 달러 매매기준율이 1,336원이고 현찰 스프레드가 1.75%면 현찰 살 때 환율은 약 1,359원이에요. 우대 50%를 받으면 스프레드가 절반인 0.875%만 붙어 약 1,348원, 우대 90%면 0.175%만 붙어 약 1,338원이 돼요. 100달러를 바꾸면 우대 없이 135,900원, 90% 우대면 133,800원 정도라 2천 원쯤 차이가 나요.</p>'
     '<p>은행 앱·인터넷 환전, 주거래 은행, 환전 쿠폰을 쓰면 우대를 받기 쉬워요. 공항 환전소는 우대가 적은 편이라, 미리 앱으로 신청해 두고 공항 지점에서 찾는 방법이 많이 쓰여요. 이 계산기의 우대 막대를 움직여 보면 얼마나 아낄 수 있는지 바로 보여요.</p>'),
    ('엔화 환율 — 100엔 단위로 봐요',
     '<p>엔화는 1엔 단위 숫자가 작아서 은행과 뉴스에서 <b>100엔 기준</b>으로 말해요. “엔화 환율 900원”은 100엔에 900원이라는 뜻이에요. 이 계산기도 엔화를 고르면 100엔 기준 환율을 보여 주고, 금액 칸에는 기본으로 1만 엔이 들어가요. 일본 여행 예산을 세울 때는 ‘여행 환전 계산’에 원화 예산을 넣으면 현금으로 바꿀 엔화가 얼마인지 나와요.</p>'
     '<p>엔화는 스프레드가 1.75%로 작고 우대를 잘 해 주는 통화라 은행 앱 환전이 유리한 편이에요. 일본은 아직 현금을 쓰는 가게가 있어서, 카드와 현금을 반반 정도로 준비하는 분이 많아요.</p>'),
    ('달러 환율(원달러 환율) 보는 법',
     '<p>원달러 환율은 1달러를 사는 데 드는 원화예요. 숫자가 오르면 원화 가치가 떨어진 것(달러가 비싸진 것)이고, 내리면 원화 가치가 오른 거예요. ‘최근 환율 흐름’에서 1주·1달·3달·1년을 눌러 보면 그 기간의 최저·최고·평균과 변동률이 나와서, 지금 환율이 최근보다 높은 편인지 낮은 편인지 가늠할 수 있어요.</p>'
     '<p>환율이 언제 오를지 내릴지는 아무도 정확히 맞히지 못해요. 여행이나 유학처럼 정해진 날에 큰돈이 필요하다면, 한 번에 다 바꾸기보다 몇 번에 나눠 바꾸는 ‘분할 환전’으로 평균을 맞추는 방법이 많이 쓰여요.</p>'),
    ('베트남·대만·태국·필리핀 환율과 환전 팁',
     '<p>베트남 동은 100동 기준으로 보는데, 100동이 5원 안팎이라 100만 동이 5만 원쯤이에요. 숫자가 커서 헷갈리기 쉬우니 계산기 금액 칸에 베트남 동을 그대로 넣어 원화로 확인하세요. 대만 달러는 1달러가 40원 안팎, 태국 바트는 1바트가 40원 안팎, 필리핀 페소는 1페소가 20원 남짓이에요.</p>'
     '<p>이 통화들은 국내 은행의 현찰 스프레드가 5~13%로 커서, 국내에서 바로 바꾸면 손해가 커요. 그래서 국내에서 달러로 바꾼 뒤 현지 환전소에서 바꾸거나, 해외 결제 수수료가 없는 카드·트래블 카드를 쓰는 분이 많아요. 계산기에서 같은 금액을 달러와 현지 통화로 각각 바꿔 보면 차이를 직접 비교할 수 있어요.</p>'),
    ('유로·위안·호주 달러·캐나다 달러 환율',
     '<p><b>유로</b>는 유럽연합 여러 나라가 함께 쓰는 통화라 독일·프랑스·이탈리아·스페인 여행에 모두 쓰여요. 1유로가 1,400원 안팎이고 현찰 스프레드는 약 2%예요. <b>중국 위안(위안화)</b>은 1위안이 200원 안팎인데, 국내 현찰 스프레드가 5%로 큰 편이고 중국 현지에서는 모바일 결제가 많이 쓰여요. <b>호주 달러</b>와 <b>캐나다 달러</b>는 각각 800~900원대로, 유학·워킹홀리데이 송금이 많아 ‘송금 보낼 때’ 환율을 함께 보는 분이 많아요.</p>'
     '<p>통화 버튼에 없는 통화는 목록에서 골라요. 스위스 프랑, 뉴질랜드 달러, 말레이시아 링깃, 인도네시아 루피아, 튀르키예 리라, 멕시코 페소 등 37개 통화를 원화와 바로 바꿀 수 있어요.</p>'),
    ('해외 카드 결제·직구 때 환율',
     '<p>해외에서 카드로 결제하거나 해외 직구를 하면, 카드사가 국제 브랜드(비자·마스터 등)의 환율로 바꾼 금액에 <b>해외 이용 수수료</b>(보통 1% 안팎)와 국제 브랜드 수수료가 붙어 청구돼요. 청구되는 날의 환율을 쓰기 때문에 결제한 날 본 환율과 며칠 차이로 금액이 달라질 수 있어요. 현지 통화로 결제하지 않고 원화로 결제(DCC)하면 수수료가 3~8% 더 붙을 수 있으니, 해외 가맹점에서는 꼭 현지 통화 결제를 고르세요.</p>'
     '<p>해외 직구 가격을 원화로 가늠할 때는 이 계산기에 달러 금액을 넣고 기준 환율 금액에 1~2%를 더해 보면 실제 청구액과 비슷해요. 미국 직구는 물품 가격이 150달러(일부 품목 200달러)를 넘으면 관세·부가세가 붙을 수 있어요.</p>'),
    ('어디서 환전하면 유리할까',
     '<p><b>은행 앱·인터넷 환전</b>은 우대율이 높은 편이고, 신청한 외화를 가까운 지점이나 공항 지점에서 찾을 수 있어요. <b>공항 환전소</b>는 급할 때 편하지만 우대가 적어요. 서울 명동 같은 <b>사설 환전소</b>는 달러·엔화·위안화를 은행보다 좋은 환율로 바꿔 주는 경우가 있지만, 영업시간과 취급 통화를 미리 확인해야 해요. 요즘은 외화를 미리 충전해 현지 ATM·가게에서 쓰는 <b>트래블 카드</b>도 많이 써요.</p>'
     '<p>어디서 바꾸든 핵심은 스프레드와 우대율이에요. 이 계산기의 ‘은행에서 바꾸면 얼마?’에 같은 금액을 넣고 우대율을 바꿔 보면, 장소마다 얼마나 차이 나는지 바로 비교할 수 있어요.</p>'),
    ('환율이 오르면·내리면 무엇이 달라질까',
     '<p>원달러 환율이 오르면(원화 약세) 해외여행·유학·해외 직구 비용이 늘고, 수입품 가격이 오르기 쉬워요. 대신 수출 기업과 해외에서 달러로 돈을 받는 사람에게는 유리해요. 환율이 내리면(원화 강세) 반대로 해외 소비가 싸지고 수출 기업에는 부담이 돼요.</p>'
     '<p>엔화 환율도 마찬가지로, 100엔이 800원대로 내려가면 일본 여행이 싸게 느껴지고 900원을 넘으면 비싸게 느껴져요. 환율 전망은 전문가마다 다르고 자주 빗나가니, 그래프로 지금이 최근 범위의 어디쯤인지 확인하고 필요한 만큼 나눠 바꾸는 방법이 가장 무난해요.</p>'),
    ('여행 환전 계산 — 현금은 얼마나',
     '<p>‘여행 환전 계산’에 여행 예산(원)과 현지에서 카드로 쓸 비율을 넣으면, 현금으로 바꿀 돈과 그 돈이 외화로 얼마인지 계산해 줘요. 환율 우대 막대 값이 그대로 반영돼요. 남은 외화 현찰은 귀국해서 팔면 ‘현찰 팔 때’ 환율이라 산 값보다 꽤 손해를 보니, 현금은 조금 모자란 듯 바꾸고 나머지는 카드로 쓰는 게 좋아요.</p>'),
    ('환율 용어 한 번에 정리',
     '<ul><li><b>매매기준율</b> — 은행이 그날 환율 계산의 기준으로 삼는 값. 이 계산기의 ‘기준 환율’과 비슷해요.</li>'
     '<li><b>현찰 사실 때 / 파실 때</b> — 외화 현금을 은행에서 살 때와 팔 때의 환율. 스프레드가 가장 커요.</li>'
     '<li><b>송금 보내실 때 / 받으실 때</b> — 해외 계좌로 돈을 보내거나 받을 때의 환율(전신환율). 현찰보다 스프레드가 작아요.</li>'
     '<li><b>스프레드</b> — 매매기준율과 실제 거래 환율의 차이를 백분율로 나타낸 것. 은행의 수수료 몫이에요.</li>'
     '<li><b>환율 우대</b> — 스프레드를 깎아 주는 비율. 90% 우대면 스프레드의 10%만 내요.</li>'
     '<li><b>고시 회차</b> — 은행은 하루에도 여러 번 환율을 새로 발표(고시)해요. 같은 날이라도 회차마다 환율이 달라요.</li>'
     '<li><b>원화 강세·약세</b> — 원화 가치가 오르면(환율 하락) 강세, 떨어지면(환율 상승) 약세라고 해요.</li></ul>'
     '<p>뉴스에서 “환율이 1,400원을 넘었다”고 하면 보통 원달러 매매기준율이나 서울 외환시장의 종가를 말해요. 엔화는 100엔, 베트남 동과 인도네시아 루피아는 100단위로 말하는 게 관례라, 숫자를 비교할 때 단위를 먼저 확인하세요.</p>'),
    ('이 환율은 어디서 오나요',
     '<p>현재 환율은 국제 외환시장의 중간값을 모아 공개하는 자료를 한 시간마다 받아 와 원화 기준으로 바꿔 보여 줘요. 그래프는 유럽중앙은행이 영업일마다 발표하는 기준 환율로 그렸어요. 그래서 은행이 하루에도 여러 번 바꿔 고시하는 매매기준율과 몇 원 정도 차이가 날 수 있어요. 실제로 환전하거나 송금하기 직전에는 거래할 은행의 고시 환율을 꼭 확인하세요.</p>'),
]

FAQ = [
    ('오늘 환율은 어디서 봐요?', '이 화면 맨 위에 고른 통화의 현재 환율이 나와요. 아래 주요 통화 환율표에서 여러 통화를 한 번에 볼 수 있어요.'),
    ('엔화 환율은 왜 100엔 기준이에요?', '1엔이 10원 안팎이라 숫자가 작아서 은행·뉴스가 100엔 기준으로 말해요. 이 계산기도 100엔 기준으로 보여 줘요.'),
    ('달러 100달러는 한국 돈으로 얼마예요?', '달러를 고르고 금액에 100을 넣으면 기준 환율 원화와 현찰 살 때 예상 금액이 나와요.'),
    ('현찰 살 때와 기준 환율은 왜 달라요?', '은행이 현찰을 바꿔 줄 때 스프레드(수수료 몫)를 붙이기 때문이에요. 달러·엔화는 1.75% 정도예요.'),
    ('환율 우대 90%는 얼마나 싸요?', '스프레드의 90%를 깎아 줘서, 달러 100달러 기준 우대 없을 때보다 2천 원쯤 싸요. 우대 막대로 바로 비교할 수 있어요.'),
    ('송금 환율은 현찰과 달라요?', '네. 해외로 송금할 때는 현찰보다 스프레드가 작은 ‘송금 보낼 때’ 환율을 써요. 보통 1% 안팎이에요.'),
    ('베트남 돈 100만 동은 얼마예요?', '베트남 동을 고르고 1000000을 넣으면 원화로 바로 나와요. 100동이 5원 안팎이라 5만 원 정도예요.'),
    ('환율 그래프는 얼마나 길게 볼 수 있어요?', '1주·1달·3달·1년을 고를 수 있어요. 기간마다 최저·최고·평균과 변동률이 나와요.'),
    ('환율은 얼마나 자주 바뀌어요?', '외환시장은 평일 내내 움직여요. 이 화면은 한 시간마다 새 값을 받아 와요.'),
    ('은행 환율과 숫자가 조금 달라요.', '국제 시장 중간값을 쓰기 때문이에요. 실제 환전 전에는 거래할 은행의 고시 환율을 확인하세요.'),
    ('동남아 여행은 어떻게 환전하는 게 좋아요?', '국내 스프레드가 큰 통화는 달러로 바꿔 가서 현지에서 바꾸거나, 해외 결제 수수료 없는 카드를 쓰는 방법이 많이 쓰여요.'),
    ('카드 결제 때 원화 결제를 골라도 되나요?', '원화로 결제하면(DCC) 수수료가 3~8% 더 붙을 수 있어요. 해외에서는 현지 통화로 결제하세요.'),
    ('위안화 환율은 얼마예요?', '중국 위안을 고르면 1위안 기준 환율이 나와요. 200원 안팎이고 현찰 스프레드가 5%로 큰 편이에요.'),
    ('남은 외화는 어떻게 해요?', '다시 팔면 현찰 팔 때 환율이라 손해가 커요. 다음 여행용으로 두거나 외화 예금에 넣는 분도 많아요.'),
]

P = dict(slug='exchange-rate', url='/life/exchange-rate.html', sec=('생활·행정', '/life/'), crumb3=' › 환율', nosafe=True, warn='',
         name='환율 — 오늘 환율 조회·환율 계산 (엔화·달러·유로·위안)',
         h1='오늘 <b>환율</b> 조회·계산',
         lead='달러·엔화(100엔)·유로·위안·베트남 동까지 37개 통화를 원화로, 원화를 외화로 바로 바꿔 봐요. 은행 현찰 살 때·송금 보낼 때 예상 금액과 환율 우대로 아끼는 돈, 1년 환율 그래프도 함께 보여 줘요.',
         desc='오늘 환율을 조회하고 원화↔외화를 바로 계산해요. 엔화 100엔·달러·유로·위안·베트남 동 등 37개 통화, 현찰 살 때·팔 때·송금 예상 환율, 환율 우대 적용 금액, 1년 환율 그래프와 주요 통화 환율표까지 무료로.',
         tool=(HTML, JS),
         rel=('<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>'
              '<li><a href="/text/address-en.html"><b>영문주소 변환</b><span>해외 직구·송금 때 영문 주소</span></a></li>'
              '<li><a href="/text/passport-name.html"><b>영어이름 변환</b><span>여권 영문 이름 표기</span></a></li>'
              '<li><a href="/calendar/worldtime/"><b>세계 시간</b><span>여행지 현재 시각</span></a></li>'
              '<li><a href="/life/split-bill.html"><b>더치페이</b><span>여행 경비 나누기</span></a></li>'
              '<li><a href="/life/calculator.html"><b>계산기</b><span>%·부가세·공학용, PC 미니 계산기</span></a></li></ul></section>'),
         body=BODY, faq=FAQ,
         src='<li>현재 환율: open.er-api.com (국제 외환시장 중간값, 한 시간마다 확인)</li><li>일별 환율 그래프: frankfurter.app (유럽중앙은행 기준 환율)</li><li>현찰 스프레드율 참고: 하나은행 현재환율 조회(2026.12.31 고시)</li>')

if __name__ == '__main__':
    print('wrote', G.page(P))
