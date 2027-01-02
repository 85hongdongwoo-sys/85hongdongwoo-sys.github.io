#!/usr/bin/env python3
"""로또 번호 생성기(/text/lotto.html) 보강 — 2027-01-02
경쟁 확인: 동행복권(자동 번호만), 로또 번호 추천 앱(통계 필터·고정수·제외수), 블로그 ‘이번 주 예상 번호’.
+10%: 통계로 뽑기(많이 나온 번호 위주·오래 안 나온 번호 위주·최근 27회 자주 나온 번호·생일 번호 피하기), 홀짝·합계 조건,
 뽑은 번호의 과거 성적 바로 보기, 이번 주 당첨번호·당첨 확인 페이지로 연결.
검색어(네이버 2027-01): 로또번호 105,300 / 이번주로또번호 11,720 / 이번주로또예상번호 5,640 / 로또번호추천 4,690 / 로또번호개수 4,600 / 로또번호생성기 740."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

HTML = r'''
<div class="lg2">
<style>
.lg2{margin-top:16px;border-top:1px dashed #dfe3ee;padding-top:10px}
.lg2-top{display:flex;align-items:center;gap:10px;flex-wrap:wrap;background:linear-gradient(135deg,#F1EDFD,#E8F2FD);border-radius:14px;padding:10px 12px;margin-bottom:12px;font-size:14px}
.lg2-top a{margin-left:auto;font-size:13.5px;color:#4B36A8}
.lg2-h{font-size:15px;font-weight:600;color:#2b2f55;margin:10px 0 8px}
.lg2-m{display:grid;grid-template-columns:repeat(2,1fr);gap:6px}
.lg2-m button{border:1px solid #dcdff3;background:#fff;border-radius:12px;padding:9px 10px;text-align:left;font:inherit;font-size:13.5px;cursor:pointer;line-height:1.4}
.lg2-m button b{display:block;font-weight:600;font-size:14px;color:#2b2f55}
.lg2-m button.on{background:#F1EDFD;border-color:#B8ACF0}
.lg2-o{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0;font-size:13.5px}
.lg2-o label{display:flex;gap:4px;align-items:center}
.lg2-g{border:1px solid #e6e8f4;border-radius:12px;padding:8px 10px;margin-top:6px;display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.lg2-g small{margin-left:auto;color:#667;font-size:12px}
.lg2 .b{width:30px;height:30px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;color:#fff;font-size:13px;font-weight:600}
.lg2 .c1{background:#6E56D8}.lg2 .c2{background:#3D8FE0}.lg2 .c3{background:#E0607E}.lg2 .c4{background:#1F9E95}.lg2 .c5{background:#4F6FE0}
@media(max-width:480px){.lg2-m{grid-template-columns:1fr 1fr}.lg2 .b{width:27px;height:27px;font-size:12px}}
</style>
<div class="lg2-top" id="lgTop">이번 주 당첨번호를 불러오는 중…</div>
<div class="lg2-h">통계로 뽑기 <span class="note" style="font-weight:400">— 1회부터 지금까지의 당첨 기록을 반영해 5게임</span></div>
<div class="lg2-m" id="lgMode">
 <button type="button" data-m="hot" class="on"><b>많이 나온 번호 위주</b>출현 횟수가 많은 번호에 가중치</button>
 <button type="button" data-m="cold"><b>오래 안 나온 번호 위주</b>쉬고 있는 기간이 긴 번호에 가중치</button>
 <button type="button" data-m="recent"><b>최근 27회 자주 나온 번호</b>요즘 흐름을 따라가기</button>
 <button type="button" data-m="nobd"><b>생일 번호 피하기</b>32~45번을 꼭 2개 이상 섞기</button>
</div>
<div class="lg2-o"><label><input type="checkbox" id="lgOdd" checked> 홀짝 2:4~4:2</label><label><input type="checkbox" id="lgSum" checked> 합계 100~175</label><label><input type="checkbox" id="lgCon"> 연속번호 빼기</label></div>
<div class="btns"><button class="btn" id="lgGo" type="button">통계로 5게임 뽑기</button><button class="btn ghost" id="lgCp" type="button">복사</button></div>
<div id="lgOut"></div>
<p class="note">통계로 뽑아도 당첨 확률은 똑같이 8,145,060분의 1이에요. 지난 기록을 보며 고르는 재미를 위한 기능이에요. 오른쪽 작은 글씨는 그 번호로 1회부터 샀다면 몇 등을 몇 번 했는지예요.</p>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$,D=null,M='hot';
function cls(n){return n<=10?'c1':n<=20?'c2':n<=30?'c3':n<=40?'c4':'c5'}
function b(n){return '<span class="b '+cls(n)+'">'+n+'</span>'}
function W(){var w=[0],last={},c=[];for(var i=0;i<46;i++)c[i]=0;var L=D.draws,R=L.slice(-27);
 if(M==='recent')R.forEach(function(d){d[2].forEach(function(n){c[n]++})});L.forEach(function(d){d[2].forEach(function(n){last[n]=d[0]})});
 for(var n=1;n<=45;n++){var v=1;if(M==='hot')v=Math.pow(D.freq[n-1]/167.5,6);else if(M==='cold')v=1+(D.latest-(last[n]||0))/4;else if(M==='recent')v=1+c[n]*1.5;w.push(v)}return w}
function one(w){var t=0,a=[];for(;a.length<6;){var s=0;for(var n=1;n<=45;n++)if(a.indexOf(n)<0)s+=w[n];var r=Math.random()*s;for(n=1;n<=45;n++){if(a.indexOf(n)>=0)continue;r-=w[n];if(r<=0){a.push(n);break}}if(n>45)a.push(45)}return a.sort(function(x,y){return x-y})}
function ok(a){var o=a.filter(function(n){return n%2}).length,s=a.reduce(function(x,y){return x+y},0);if($('#lgOdd').checked&&(o<2||o>4))return false;if($('#lgSum').checked&&(s<100||s>175))return false;
 if($('#lgCon').checked)for(var i=1;i<6;i++)if(a[i]-a[i-1]===1)return false;if(M==='nobd'&&a.filter(function(n){return n>=32}).length<2)return false;return true}
function past(a){var t=[0,0,0,0,0,0];D.draws.forEach(function(d){var m=0;a.forEach(function(n){if(d[2].indexOf(n)>=0)m++});var bb=a.indexOf(d[3])>=0,r=m===6?1:m===5&&bb?2:m===5?3:m===4?4:m===3?5:0;if(r)t[r]++});
 return (t[1]||t[2]||t[3]?(t[1]?'1등 '+t[1]+' · ':'')+(t[2]?'2등 '+t[2]+' · ':'')+(t[3]?'3등 '+t[3]+' · ':''):'')+'4등 '+t[4]+' · 5등 '+t[5]}
var G=[];function go(){if(!D)return;var w=W();G=[];for(var k=0;k<5;k++){var a,tries=0;do{a=one(w);tries++}while(!ok(a)&&tries<400);G.push(a)}
 $('#lgOut').innerHTML=G.map(function(a,i){return '<div class="lg2-g"><b>'+'ABCDE'[i]+'</b>'+a.map(b).join('')+'<small>'+past(a)+'</small></div>'}).join('')}
$('#lgMode').onclick=function(e){var x=e.target.closest('[data-m]');if(!x)return;M=x.dataset.m;[].forEach.call(this.children,function(c){c.classList.toggle('on',c===x)});go()};
$('#lgGo').onclick=go;$('#lgCp').onclick=function(){if(G.length)HL.copy(G.map(function(a){return a.join(' ')}).join('\n'),'번호 5게임을 복사했어요')};
fetch('/data/pub/rank/lotto.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){D=j;var d=j.draws[j.draws.length-1];
 $('#lgTop').innerHTML='<span>제'+d[0]+'회 당첨번호</span>'+d[2].map(b).join('')+' + '+b(d[3])+'<a href="/life/lotto-stats.html">당첨 확인·1등 판매점 →</a>';go()}).catch(function(){$('#lgTop').innerHTML='<a href="/life/lotto-stats.html" style="margin:0">이번 주 로또 당첨번호 조회 →</a>';$('#lgGo').disabled=true});
})();
</script>'''

BODY = [
('로또 번호 생성기, 두 가지 방법',
 '<p>위쪽 <b>번호 뽑기</b>는 45개 번호에서 6개를 완전히 무작위로 고르는 방식이에요. 동행복권의 ‘자동’과 같은 원리라, 꼭 넣을 번호(고정수)와 뺄 번호(제외수)만 정하고 나머지는 운에 맡겨요. 아래쪽 <b>통계로 뽑기</b>는 1회부터 최신 회차까지의 당첨 기록을 불러와, 고른 기준에 따라 번호마다 뽑힐 가중치를 다르게 주고 5게임을 만들어요.</p>'
 '<p>통계로 뽑기의 네 가지 기준은 이렇게 달라요. ‘많이 나온 번호 위주’는 지금까지 출현 횟수가 평균(약 167회)보다 많은 번호가 더 자주 뽑히고, ‘오래 안 나온 번호 위주’는 마지막으로 나온 뒤 쉬고 있는 기간이 긴 번호가 잘 뽑혀요. ‘최근 27회 자주 나온 번호’는 요즘 흐름을 따라가고, ‘생일 번호 피하기’는 1~31번에 몰리지 않도록 32~45번을 꼭 두 개 이상 섞어요.</p>'),
('이번 주 로또 예상 번호? — 확률부터 알고 고르기',
 '<p>‘이번 주 예상 번호’나 ‘로또 번호 추천’을 찾는 분이 많지만, 로또 추첨기는 지난 결과를 기억하지 않아요. 어떤 조합이든 1등 확률은 8,145,060분의 1로 똑같고, 많이 나온 번호든 오래 쉰 번호든 다음 회차에 나올 확률은 6/45(13.3%)예요. 그래서 이 도구는 “이 번호가 된다”고 말하지 않고, 어떤 기준으로 골랐는지와 그 번호가 과거에 어땠는지를 보여 주기만 해요.</p>'
 '<p>그래도 고르는 방법이 의미 있는 부분이 하나 있어요. 1등이 되었을 때 <b>같은 번호를 산 사람이 적을수록 1인당 당첨금이 커져요.</b> 생일(1~31번)만으로 만든 조합, 용지에서 한 줄로 칠한 조합, 지난주 당첨번호 그대로인 조합은 많이 팔려서 당첨자가 여럿 나오기 쉬워요. ‘생일 번호 피하기’를 고르면 이런 조합을 자연스럽게 피할 수 있어요.</p>'),
('홀짝·합계·연속번호 조건',
 '<p>조건 칸의 ‘홀짝 2:4~4:2’를 켜면 홀수가 전부이거나 거의 없는 조합을 빼고, ‘합계 100~175’를 켜면 6개 번호의 합이 너무 작거나 큰 조합을 빼요. 실제 당첨번호의 약 70%가 이 두 범위 안에 들어요. 다만 범위 안의 조합이 더 잘 나오는 게 아니라 그 안에 속하는 조합 수 자체가 많은 것이라, 조건을 켜도 확률은 그대로예요.</p>'
 '<p>‘연속번호 빼기’는 22·23처럼 붙은 번호가 없는 조합만 남겨요. 사실 연속번호는 두 번에 한 번꼴로 당첨번호에 섞이는 흔한 모양이라, 일부러 빼면 오히려 실제 당첨번호와 다른 모양이 돼요. 기본값은 꺼 두었어요.</p>'),
('뽑은 번호의 과거 성적 보기',
 '<p>통계로 뽑은 게임 오른쪽 작은 글씨는 <b>그 6개 번호로 1회부터 매주 샀다면</b> 몇 등을 몇 번 했을지예요. 대부분 4등(4개)이 몇 번, 5등(3개)이 수십 번 나오는데, 이 숫자로 번호가 좋다 나쁘다를 가릴 수는 없지만 “이 조합이라면 지금까지 어땠을까”를 재미로 볼 수 있어요. 더 자세한 회차별 결과는 로또 당첨번호 조회 페이지의 ‘내 번호 확인’에서 볼 수 있어요.</p>'),
('로또 번호 개수와 경우의 수',
 '<p>로또6/45는 1번부터 45번까지 45개 번호 중 6개를 고르고, 추첨 때 보너스 번호 1개를 더 뽑아요. 6개를 고르는 방법은 모두 8,145,060가지라, 한 게임 1,000원으로 모든 조합을 사려면 약 81억 원이 들어요. 꼭 넣을 번호를 1개 정하면 남은 44개 중 5개를 고르는 1,086,008가지, 2개를 정하면 135,751가지로 줄어들지만, 고정한 번호가 실제로 나오지 않으면 그 게임은 그만큼 불리해져요.</p>'),
('번호 고른 뒤 할 일 — 당첨 확인까지',
 '<p>마음에 드는 번호가 나왔으면 ‘복사’를 눌러 메모장이나 카카오톡 나에게 보내기에 붙여 두세요. 판매점에서는 용지에 직접 표시하거나 ‘수동’으로 불러 주면 되고, 동행복권 홈페이지에서 온라인으로 살 때도 같은 번호를 넣으면 돼요. 토요일 추첨이 끝나면 위쪽 카드의 ‘당첨 확인·1등 판매점’을 눌러 산 번호를 붙여 넣고 몇 등인지 바로 확인할 수 있어요.</p>'),
]

FAQ = [
('로또 번호 추천은 믿을 만한가요?', '어떤 추천 번호도 당첨 확률을 높일 수 없어요. 통계로 뽑기는 지난 기록을 반영해 고르는 재미를 주는 기능이에요.'),
('이번 주 로또 예상 번호도 나오나요?', '예상 번호는 만들지 않아요. 대신 많이 나온 번호·오래 안 나온 번호·최근 흐름 중 기준을 골라 5게임을 뽑을 수 있어요.'),
('통계로 뽑기는 어떤 자료를 써요?', '동행복권이 공개한 1회부터 최신 회차까지의 당첨번호를 매주 토요일 추첨 뒤 받아 와 계산해요.'),
('로또 번호는 몇 개예요?', '1번부터 45번까지 45개 중 6개를 골라요. 추첨 때는 보너스 번호 1개를 더 뽑아요.'),
('뽑은 번호는 저장되나요?', '아니요. 화면 안에서만 뽑고 어디에도 보내지 않아요. 필요하면 복사해서 보관하세요.'),
]

H2 = '로또 번호 더 알아보기 — 번호 추천·통계로 뽑기·이번 주 예상 번호'

if __name__ == '__main__':
    print(boost('text/lotto.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2))
