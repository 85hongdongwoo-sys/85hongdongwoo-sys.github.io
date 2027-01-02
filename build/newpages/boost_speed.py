#!/usr/bin/env python3
"""인터넷 속도 측정(/net/speed-test.html) 보강 — 2027-01-02
경쟁(통신사 속도 측정, NIA 벤치비, fast.com, 네이버 속도 측정) 대비 더한 것:
 가입 상품 대비 몇 %인지(100M·500M·1G·2.5G·10G, 유선/와이파이), 최저보장속도 미달 의심 안내와 공식 측정·보상 절차,
 용도별 충분한지 체크(넷플릭스·유튜브 4K·화상 회의·온라인 게임·클라우드 백업), 기록 막대그래프·장소별 평균 비교,
 와이파이 느릴 때 점검 순서.
검색어(네이버, 2027-01): 인터넷속도측정 106,000 / 인터넷속도 29,890 / 와이파이속도측정 11,960 / 인터넷속도테스트 5,110 /
 속도측정 3,770 / 인터넷속도측정사이트 3,540 / 인터넷공유기 3,310 / KT인터넷 56,500 / SK인터넷 15,390 / LG인터넷 8,280."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

SUBS = [('<details><summary>업로드 속도는 왜 안 나오나요?</summary><p>이 사이트는 파일을 내려주기만 하는 정적 서버라 업로드를 받을 수 없어요. 다른 회사의 측정 서버로 데이터를 보내는 방식은 그 서버가 외부 사이트의 이런 사용을 공식 허용하는지 확인하지 못해 넣지 않았어요. 업로드까지 재려면 통신사나 NIA의 공식 측정을 이용해 주세요.</p></details>', '<details><summary>업로드 속도는 어떻게 재요?</summary><p>업로드 속도는 아래 ‘업로드 속도 재기’ 버튼으로 따로 재요. 약 7초 동안 시험 데이터를 홍라이프 서버로 보내고, 받은 크기만 센 뒤 저장하지 않고 버려요.</p></details>'), ('{"@type":"Question","name":"업로드 속도는 왜 안 나오나요?","acceptedAnswer":{"@type":"Answer","text":"이 사이트는 파일을 내려주기만 하는 정적 서버라 업로드를 받을 수 없어요. 다른 회사의 측정 서버로 데이터를 보내는 방식은 그 서버가 외부 사이트의 이런 사용을 공식 허용하는지 확인하지 못해 넣지 않았어요. 업로드까지 재려면 통신사나 NIA의 공식 측정을 이용해 주세요."}},', '{"@type":"Question","name":"업로드 속도는 어떻게 재요?","acceptedAnswer":{"@type":"Answer","text":"업로드 속도는 아래 ‘업로드 속도 재기’ 버튼으로 따로 재요. 약 7초 동안 시험 데이터를 홍라이프 서버로 보내고, 받은 크기만 센 뒤 저장하지 않고 버려요."}},'), ('<p class="note">업로드 속도는 재지 않아요. 이 사이트는 파일을 받기만 하는 정적 서버라 업로드를 받을 곳이 없고, 다른 회사의 측정 서버로 데이터를 보내는 방식은 그 서버가 이런 용도를 공식 허용하는지 확인하지 못해 넣지 않았어요.</p>', '<p class="note">업로드 속도는 아래 ‘업로드 속도 재기’로 따로 재요. 홍라이프 서버로 시험 데이터를 보내고 받은 양만 센 뒤 바로 버려요.</p>')]

HTML = r'''
<div class="sx">
<style>
.sx{margin-top:16px;border-top:1px dashed #dfe3ee;padding-top:10px}
.sx-h{font-size:15px;font-weight:600;margin:16px 0 8px;color:#2b2f55}
.sx-row{display:flex;gap:8px;flex-wrap:wrap;align-items:flex-end}
.sx-row .f{margin:0;min-width:130px;flex:1}
.sx-res{background:#f4f5ff;border-radius:12px;padding:10px 14px;font-size:14.5px;line-height:1.7;margin-top:8px;color:#2b2f55}
.sx-res.bad{background:#fff3f0;color:#7a2c1e}
.sx-res b{font-weight:600}
.sx-pbar{height:12px;background:#e6e8f7;border-radius:6px;overflow:hidden;margin:6px 0 2px;position:relative}
.sx-pbar i{display:block;height:100%;background:#6f78de}
.sx-pbar u{position:absolute;top:-2px;bottom:-2px;width:2px;background:#d9534f}
.sx-use{display:grid;grid-template-columns:repeat(2,1fr);gap:6px;font-size:14px}
.sx-use div{background:#f6f7fc;border-radius:10px;padding:8px 10px;display:flex;justify-content:space-between;gap:6px}
.sx-use span.ok{color:#1c7c54;font-weight:600}.sx-use span.no{color:#c23a3a;font-weight:600}.sx-use span.mid{color:#b26a00;font-weight:600}
.sx-chart{display:flex;align-items:flex-end;gap:5px;height:130px;border-bottom:1px solid #e3e6f3;padding-top:14px}
.sx-chart div{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;font-size:11px;color:#556;height:100%;min-width:0}
.sx-chart i{display:block;width:100%;background:#8b93e8;border-radius:5px 5px 0 0;min-height:2px}
.sx-chart em{font-style:normal;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
.sx-avg{font-size:14px;margin-top:8px}
.sx-avg li{margin:2px 0}
@media(max-width:560px){.sx-use{grid-template-columns:1fr}}
</style>
<div class="sx-h">업로드 속도 재기</div>
<div class="sx-row" style="align-items:center"><button class="btn" type="button" id="sxUp">업로드 속도 재기</button><span id="sxUpV" style="font-size:18px;font-weight:600;color:#2b2f55"></span></div>
<p class="note" id="sxUpSt">사진·영상 올리기, 화상 회의 내 화면 송출, 클라우드 백업 속도와 관련 있어요. 한 번에 최대 약 16MB를 보내요.</p>
<div class="sx-h">가입한 인터넷 속도와 비교</div>
<div class="sx-row"><div class="f"><label for="sxPlan">가입 상품</label><select id="sxPlan"><option value="100">100M (광랜)</option><option value="500" selected>500M</option><option value="1000">1G (기가)</option><option value="2500">2.5G</option><option value="5000">5G</option><option value="10000">10G</option><option value="0">모바일 데이터(LTE·5G)</option></select></div>
<div class="f"><label for="sxLink">연결 방식</label><select id="sxLink"><option value="wire">유선 (랜선)</option><option value="wifi" selected>와이파이</option></select></div></div>
<div class="sx-res" id="sxCmp">측정하면 가입 속도와 비교해 보여 줘요.</div>
<div class="sx-h">이 속도로 충분할까?</div>
<div class="sx-use" id="sxUse"></div>
<div class="sx-h">측정 기록 그래프 <span class="note" style="font-weight:400">— 최근 10번, 메모(장소)별 평균</span></div>
<div class="sx-chart" id="sxChart"></div>
<ul class="sx-avg" id="sxAvg"></ul>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$;if(!$('#hist'))return;
var O=HL.store.get('speed:plan',null);if(O){$('#sxPlan').value=O[0];$('#sxLink').value=O[1]}
function H(){var h=HL.store.get('speed-history',[]);return Array.isArray(h)?h:[]}
function fm(v){return v>=100?Math.round(v)+'':v.toFixed(1)}
var USE=[['카카오톡·웹 검색',1,300],['유튜브 HD(1080p)',5,300],['넷플릭스 4K',15,300],['유튜브 4K',20,300],['줌·화상 회의(HD)',4,150],['온라인 게임',3,60],['4K 영상 2대 동시',40,300],['100GB 게임 받기',0,999]];
function cmp(){var h=H(),l=h[0];HL.store.set('speed:plan',[$('#sxPlan').value,$('#sxLink').value]);
 if(!l){$('#sxCmp').className='sx-res';$('#sxCmp').textContent='측정하면 가입 속도와 비교해 보여 줘요.';use(null);return}
 var p=+$('#sxPlan').value,w=$('#sxLink').value==='wire';
 if(!p){$('#sxCmp').className='sx-res';$('#sxCmp').innerHTML='최근 측정 <b>'+fm(l.d)+' Mbps</b> · 핑 '+Math.round(l.p)+' ms. 모바일 데이터는 기지국 거리·사용자 수·건물 안팎에 따라 크게 달라서 같은 자리에서도 시간대별로 두세 번 재 보는 게 좋아요.';use(l);return}
 var r=l.d/p*100,eff=Math.min(p,w?p*0.94:(p>=1000?p*0.6:p*0.75)),m=p*0.5;
 var msg='최근 측정 <b>'+fm(l.d)+' Mbps</b> = 가입 속도 '+(p>=1000?(p/1000)+'G':p+'M')+'의 <b>'+r.toFixed(0)+'%</b><div class="sx-pbar"><i style="width:'+Math.min(100,r).toFixed(1)+'%"></i><u style="left:50%"></u></div><span class="note">빨간 선: 상품 속도의 50%</span><br>';
 if(w){msg+=r>=70?'유선 기준으로 정상 범위예요.':r>=50?'유선인데 조금 낮아요. 랜선(CAT.5e 이상)·공유기 포트(기가 포트)·PC 랜카드를 확인해 보세요.':'유선인데 상품 속도의 절반보다 낮아요. 아래 점검 순서를 먼저 해 보고, 그래도 같으면 통신사 공식 측정으로 <b>최저보장속도</b> 미달인지 확인해 보세요.'}
 else{msg+=l.d>=eff*0.8?'와이파이로는 잘 나오는 편이에요. 와이파이는 공유기 성능·거리·벽 때문에 유선보다 낮게 나오는 게 보통이에요.':'와이파이라 낮게 나올 수 있어요. 공유기 가까이(같은 방)에서 5GHz 와이파이로 다시 재 보거나, 랜선을 꽂아 유선으로 재면 진짜 인터넷 속도를 알 수 있어요.'}
 $('#sxCmp').className='sx-res'+(w&&r<50?' bad':'');$('#sxCmp').innerHTML=msg;use(l)}
function use(l){$('#sxUse').innerHTML=USE.map(function(u){if(!l)return'<div><span>'+u[0]+'</span><span>-</span></div>';var st,c;
 if(u[1]===0){var sec=100*8e3/Math.max(l.d,0.1);st=sec<3600?'약 '+Math.ceil(sec/60)+'분':'약 '+(sec/3600).toFixed(1)+'시간';c=sec<1800?'ok':sec<7200?'mid':'no'}
 else{var okS=l.d>=u[1]*1.3,okP=l.p<=u[2];st=okS&&okP?'충분':l.d>=u[1]&&okP?'빠듯':(!okP?'지연 큼':'부족');c=st==='충분'?'ok':st==='빠듯'?'mid':'no'}
 return'<div><span>'+u[0]+'</span><span class="'+c+'">'+st+'</span></div>'}).join('')}
function chart(){var h=H().slice(0,10).reverse();if(!h.length){$('#sxChart').innerHTML='<div style="justify-content:center">기록이 없어요</div>';$('#sxAvg').innerHTML='';return}
 var mx=Math.max.apply(null,h.map(function(x){return x.d}).concat([1]));
 $('#sxChart').innerHTML=h.map(function(x){return'<div title="'+HL.esc(x.at)+'">'+fm(x.d)+'<i style="height:'+(x.d/mx*95)+'px"></i><em>'+HL.esc((x.m||x.at.slice(5,10)).slice(0,6))+'</em></div>'}).join('');
 var G={};H().forEach(function(x){var k=x.m||'메모 없음';(G[k]=G[k]||[]).push(x)});var K=Object.keys(G);
 $('#sxAvg').innerHTML=K.length>1||K[0]!=='메모 없음'?K.map(function(k){var a=G[k],d=a.reduce(function(s,x){return s+x.d},0)/a.length,p=a.reduce(function(s,x){return s+x.p},0)/a.length;return'<li><b>'+HL.esc(k)+'</b> · '+a.length+'번 평균 '+fm(d)+' Mbps · 핑 '+Math.round(p)+' ms</li>'}).join(''):'<li class="note" style="list-style:none">메모(예: 거실 와이파이, 방 유선)를 붙여 재면 장소별 평균을 비교해 줘요.</li>'}
['sxPlan','sxLink'].forEach(function(i){$('#'+i).addEventListener('change',cmp)});
new MutationObserver(function(){cmp();chart()}).observe($('#hist'),{childList:true,subtree:true});
var API='https://hl-rate.85hongdongwoo.workers.dev';
$('#sxUp').onclick=async function(){var b=this;b.disabled=true;$('#sxUpV').textContent='재는 중…';var chunk=new Uint8Array(2*1048576);try{crypto.getRandomValues(chunk.subarray(0,65536))}catch(e){}var blob=new Blob([chunk]),sent=0,t0=performance.now(),ok=0;
 try{while(performance.now()-t0<7000&&sent<16*1048576){var c=new AbortController(),to=setTimeout(function(){c.abort()},8000);var r=await fetch(API+'/up',{method:'POST',body:blob,signal:c.signal,cache:'no-store'});clearTimeout(to);if(!r.ok)throw 0;var j=await r.json();if(!j||!j.n)throw 0;sent+=j.n;ok++}
  var sec=(performance.now()-t0)/1000,mb=sent*8/sec/1e6;$('#sxUpV').textContent=(mb>=100?Math.round(mb):mb.toFixed(1))+' Mbps';$('#sxUpSt').textContent=sec.toFixed(1)+'초 동안 '+(sent/1048576).toFixed(0)+'MB 보냄. 가정용 인터넷은 보통 업로드가 다운로드와 같거나(광랜·기가) 더 느려요(일부 상품·모바일).';
  var h=H();if(h[0]&&!h[0].u){h[0].u=mb;HL.store.set('speed-history',h)}}
 catch(e){$('#sxUpV').textContent='';$('#sxUpSt').textContent=ok?'중간에 연결이 끊겼어요. 다시 눌러 주세요.':'업로드 측정 서버에 연결하지 못했어요. 잠시 뒤 다시 시도해 주세요.'}
 b.disabled=false};
cmp();chart();
})();
</script>'''

BODY = [
('인터넷 속도 측정 결과 읽는 법',
 '<p>‘측정 시작’을 누르면 먼저 지연 시간(핑)을 10번 재고, 이어서 시험 파일을 여러 갈래로 동시에 받아 다운로드 속도를 재요. 결과는 세 가지 숫자로 나와요.</p>'
 '<ul><li><b>다운로드 속도(Mbps)</b> — 1초에 몇 메가비트를 받는지. 영상·파일 받기·웹 페이지 여는 속도와 직결돼요. 100Mbps면 1GB 파일을 약 80초에 받아요.</li>'
 '<li><b>지연 시간·핑(ms)</b> — 요청을 보내고 첫 답이 오기까지 걸린 시간. 온라인 게임·화상 회의·주식 주문처럼 반응이 중요한 곳에서 중요해요. 국내 유선은 보통 5~20ms, 와이파이는 10~40ms, 모바일은 20~60ms 정도예요.</li>'
 '<li><b>지터(ms)</b> — 핑이 얼마나 들쭉날쭉한지. 지터가 크면 통화가 끊기거나 게임이 순간적으로 튀어요. 10ms 아래면 안정적이에요.</li></ul>'
 '<p>아래 ‘가입한 인터넷 속도와 비교’에서 상품(500M, 1G 등)과 연결 방식을 고르면, 방금 잰 속도가 가입 속도의 몇 %인지와 정상 범위인지 알려 줘요. ‘이 속도로 충분할까?’에서는 넷플릭스 4K, 화상 회의, 온라인 게임 같은 용도별로 충분한지 바로 확인할 수 있어요.</p>'),
('와이파이 속도 측정 — 왜 유선보다 느리게 나올까',
 '<p>와이파이로 재면 기가 인터넷도 300~600Mbps 정도로 나오는 경우가 많아요. 인터넷 선 자체보다 <b>와이파이 구간</b>이 병목이기 때문이에요. 공유기 성능(와이파이 5·6·7), 휴대폰·노트북이 지원하는 규격, 공유기와의 거리, 벽·문·냉장고 같은 장애물, 이웃집 와이파이와의 간섭이 모두 속도를 깎아요.</p>'
 '<ul><li><b>2.4GHz</b> — 멀리·벽 너머까지 닿지만 느리고 간섭이 많아요(보통 50~150Mbps).</li>'
 '<li><b>5GHz</b> — 빠르지만(수백 Mbps) 벽을 지나면 급격히 약해져요. 와이파이 이름 끝에 ‘_5G’가 붙은 쪽이에요(휴대폰 5G 통신과는 다른 말이에요).</li>'
 '<li><b>6GHz(와이파이 6E·7)</b> — 가장 빠르고 간섭이 적지만, 공유기와 기기가 모두 지원해야 해요.</li></ul>'
 '<p>진짜 인터넷 속도를 알고 싶으면 PC를 랜선으로 공유기(또는 모뎀)에 직접 꽂고 재 보세요. 메모 칸에 ‘거실 와이파이’, ‘방 유선’처럼 적어 두면 기록 그래프에서 장소별 평균을 비교할 수 있어요.</p>'),
('인터넷이 느릴 때 점검 순서',
 '<ol><li><b>공유기·모뎀 껐다 켜기</b> — 전원을 뽑고 30초 뒤 모뎀 → 공유기 순서로 켜요. 가장 흔하게 해결돼요.</li>'
 '<li><b>유선으로 다시 재기</b> — 유선도 느리면 인터넷 회선이나 공유기 문제, 유선은 빠른데 와이파이만 느리면 와이파이 환경 문제예요.</li>'
 '<li><b>랜선 확인</b> — 기가 인터넷은 CAT.5e 이상 랜선이 필요해요. 랜선 겉면에 CAT.5라고 적혀 있으면 100Mbps까지만 나와요.</li>'
 '<li><b>공유기 포트·규격 확인</b> — 오래된 공유기는 랜 포트가 100Mbps인 경우가 있어요. 기가 인터넷이면 ‘기가비트’ 공유기인지 확인하세요.</li>'
 '<li><b>동시에 쓰는 기기 확인</b> — 다른 사람이 큰 파일을 받거나 업데이트·클라우드 백업 중이면 느려져요. 측정할 때는 다른 기기 사용을 잠시 멈추세요.</li>'
 '<li><b>시간대 바꿔 재기</b> — 저녁 8~11시처럼 사용자가 많은 시간에는 느려질 수 있어요. 낮과 밤에 한 번씩 재서 비교해 보세요.</li>'
 '<li><b>통신사 고객센터</b> — 위를 다 해도 유선 속도가 상품의 절반도 안 나오면 통신사에 점검을 요청하세요.</li></ol>'),
('최저보장속도와 보상 받는 법',
 '<p>KT·SK브로드밴드·LG유플러스 같은 통신사는 인터넷 상품마다 <b>최저보장속도</b>를 약관에 두고 있어요. 정해진 방법으로 쟀을 때 속도가 최저보장속도보다 낮게 여러 번 나오면 그날 요금을 깎아 주거나, 반복되면 위약금 없이 해지할 수 있게 하는 제도예요. 기준 비율과 보상 방식은 통신사·상품마다 달라서 가입한 통신사 약관이나 고객센터에서 확인해야 해요.</p>'
 '<p>보상을 받으려면 이 페이지 같은 일반 측정 결과가 아니라 <b>통신사가 정한 공식 측정</b>(각 통신사 속도 측정 페이지 또는 한국지능정보사회진흥원(NIA)의 인터넷 속도 측정)으로 기록을 남겨야 해요. 보통 랜선으로 PC를 직접 연결한 상태에서, 정해진 시간 간격으로 여러 번 측정해야 인정돼요. 이 페이지는 평소 속도가 괜찮은지 빠르게 확인하는 용도로 쓰고, 미달이 의심되면 공식 측정으로 확인하세요.</p>'),
('용도별로 필요한 인터넷 속도',
 '<table class="tbl"><thead><tr><th>용도</th><th>권장 속도 (1대 기준)</th></tr></thead><tbody>'
 '<tr><td>웹 검색·메신저</td><td>1~5 Mbps</td></tr><tr><td>유튜브 1080p</td><td>5 Mbps 안팎</td></tr>'
 '<tr><td>넷플릭스 4K</td><td>15 Mbps 이상</td></tr><tr><td>유튜브 4K</td><td>20 Mbps 이상</td></tr>'
 '<tr><td>화상 회의(줌·팀즈) HD</td><td>3~4 Mbps, 핑 150ms 이하</td></tr><tr><td>온라인 게임</td><td>3 Mbps 이상, 핑 50ms 이하가 쾌적</td></tr>'
 '<tr><td>4인 가족 동시 사용</td><td>100 Mbps 이상이면 여유</td></tr></tbody></table>'
 '<p>표는 서비스들이 안내하는 권장치를 어림한 값이에요. 같은 집에서 여러 명이 동시에 영상을 보면 필요한 속도가 더해져요. 게임은 속도보다 핑과 지터가 중요해서, 100Mbps라도 핑이 100ms를 넘으면 답답하게 느껴질 수 있어요.</p>'),
('인터넷 속도 측정 사이트별 차이',
 '<p>측정 사이트마다 결과가 다른 것은 정상이에요. 어느 서버에서 파일을 받는지(국내·해외, 통신사 안·밖), 동시에 몇 갈래로 받는지, 처음 몇 초(속도가 올라가는 구간)를 빼는지가 모두 다르기 때문이에요. 통신사 측정 페이지는 통신사 내부 서버를 써서 높게 나오는 편이고, 해외 서버를 쓰는 사이트는 낮게 나올 수 있어요.</p>'
 '<p>이 페이지는 전 세계 CDN에 올려 둔 시험 파일을 4갈래로 받고, 처음 30%(최대 1초)를 빼고 계산해서 실제로 웹사이트와 영상을 볼 때 체감하는 속도에 가깝게 보여 줘요. 같은 조건(같은 기기·같은 자리·같은 시간대)에서 여러 번 재고 기록 그래프로 비교하는 것이 가장 정확한 방법이에요.</p>'),
]

FAQ = [
('기가 인터넷인데 와이파이로 300Mbps밖에 안 나와요', '와이파이 구간의 한계일 가능성이 높아요. 같은 방 5GHz 와이파이에서 다시 재 보거나, 랜선으로 PC를 연결해 재면 진짜 회선 속도를 알 수 있어요.'),
('가입 속도의 몇 %면 정상이에요?', '유선은 상품 속도의 70~95% 정도 나오면 정상이에요. 와이파이는 공유기·기기 성능에 따라 절반 안팎으로 나와도 흔해요.'),
('최저보장속도 보상은 어떻게 받아요?', '가입한 통신사가 정한 공식 측정 방법(보통 랜선 연결, 여러 번 측정)으로 기록을 남긴 뒤 고객센터에 신청해요. 기준과 보상은 통신사 약관을 확인하세요.'),
('휴대폰 데이터 속도도 잴 수 있나요?', '네, 와이파이를 끄고 재면 LTE·5G 속도가 나와요. 측정 한 번에 최대 25MB(절약 모드 10MB)를 쓰니 데이터 요금제를 확인하세요.'),
('핑이 높게 나와요', '와이파이 간섭, 다른 기기의 큰 다운로드, 공유기 과부하가 원인인 경우가 많아요. 유선으로 연결하고 다른 기기 사용을 멈춘 뒤 다시 재 보세요.'),
('메모별 평균은 어떻게 봐요?', '측정 전에 메모 칸에 장소나 연결 방식을 적으면 기록에 붙고, 그래프 아래에 메모별 평균 속도와 핑이 나와요.'),
]

H2 = '인터넷 속도 측정 더 알아보기 — 와이파이·가입 속도 비교·최저보장속도'

if __name__ == '__main__':
    print(boost('net/speed-test.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
