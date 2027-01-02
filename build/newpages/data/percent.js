<script>
(function(){var $=function(s){return document.querySelector(s)};if(!$('#pc'))return;var TA=window.__TAURI__;
function cl(n){return parseFloat(Number(n).toPrecision(12))}
function f(n,d){if(!isFinite(n))return '—';n=cl(n);var r=Math.round(n*Math.pow(10,d==null?4:d))/Math.pow(10,d==null?4:d),s=String(Math.abs(r)).split('.');return (r<0?'-':'')+Number(s[0]).toLocaleString('en-US')+(s[1]?'.'+s[1]:'')}
function w(n){return f(n,0)+'원'}
function ko(n){n=Math.round(Math.abs(n));if(n<10000)return '';var u=[[1e12,'조'],[1e8,'억'],[1e4,'만']],o=[];u.forEach(function(x){var q=Math.floor(n/x[0]);if(q){o.push(q.toLocaleString('en-US')+x[1]);n-=q*x[0]}});if(n)o.push(n.toLocaleString('en-US'));return ' ('+o.join(' ')+'원)'}
function num(v){v=String(v||'').replace(/[,\s원%]/g,'');return v===''||v==='-'?NaN:parseFloat(v)}
var M=[
 {id:'of',t:'A의 B%는?',tab:'○의 ○%',q:'[a:200000] 의 [b:15:s] % 는?',c:function(a,b){var r=a*b/100;return [f(r),f(a)+' × '+f(b)+' ÷ 100 = '+f(r)+ko(r)]}},
 {id:'is',t:'A는 B의 몇 %?',tab:'몇 %인가',q:'[a:45] 는 [b:60] 의 몇 %?',c:function(a,b){var r=a/b*100;return [f(r,2)+'%',f(a)+' ÷ '+f(b)+' × 100 = '+f(r,4)+'%']}},
 {id:'ch',t:'증감률 (A → B)',tab:'증감률',q:'[a:80] 에서 [b:100] 으로 바뀌면?',c:function(a,b){var r=(b-a)/Math.abs(a)*100;return [(r>0?'+':'')+f(r,2)+'% '+(r>0?'증가':r<0?'감소':'변화 없음'),'('+f(b)+' − '+f(a)+') ÷ '+Math.abs(a)+' × 100 · 차이 '+f(b-a),r>0?'up':r<0?'dn':'']}},
 {id:'ud',t:'A에서 B% 올리기·내리기',tab:'% 더하기·빼기',q:'[a:50000] 에서 [b:20:s] % [o:올리면|내리면]',c:function(a,b,o){var r=o?a*(1-b/100):a*(1+b/100);return [f(r),f(a)+' × '+(o?'(1 − ':'(1 + ')+f(b)+'%) = '+f(r)+ko(r)+' · 차이 '+f(Math.abs(r-a))]}},
 {id:'dc',t:'할인가 (연속 할인)',tab:'할인가',q:'정가 [a:39800] 원, [b:30:s] % 할인 + 추가 [c:10:s] %',c:function(a,b,o,c){var p1=a*(1-b/100),p=p1*(1-(c||0)/100),tot=(1-p/a)*100;return [w(p),'할인 '+w(a-p)+' · 실제 할인율 '+f(tot,2)+'%'+(c?' (단순 합 '+f(b+c,1)+'%가 아니에요)':'')]}},
 {id:'rv',t:'원래 값 구하기 (역산)',tab:'원래 가격',q:'[b:20:s] % [o:할인해서|올려서] [a:32000] 이 됐다면 원래는?',c:function(a,b,o){var r=o?a/(1+b/100):a/(1-b/100);return [f(r,0),f(a)+' ÷ '+(o?'(1 + ':'(1 − ')+f(b)+'%) = '+f(r,2)+ko(r)]}},
 {id:'pt',t:'B%가 A일 때 전체는?',tab:'전체 구하기',q:'전체의 [b:40:s] % 가 [a:18] 이면 전체는?',c:function(a,b){var r=a/b*100;return [f(r),f(a)+' ÷ '+f(b)+' × 100 = '+f(r)]}},
 {id:'pp',t:'%와 %p (퍼센트포인트)',tab:'%p 차이',q:'[a:3.5:s] % 에서 [b:4.2:s] % 로',c:function(a,b){var p=b-a,r=(b-a)/Math.abs(a)*100;return [(p>0?'+':'')+f(p,2)+'%p','비율로는 '+(r>0?'+':'')+f(r,2)+'% '+(r>=0?'증가':'감소')+' (금리·지지율·점유율은 %p로 말해요)',p>0?'up':p<0?'dn':'']}},
 {id:'vt',t:'부가세 10%',tab:'부가세',q:'[a:110000] 원을 [o:합계로 볼 때|공급가로 볼 때]',c:function(a,b,o){if(o){var t=a*1.1;return [w(t),'공급가 '+w(a)+' + 부가세 '+w(a*0.1)+ko(t)]}var s=a/1.1;return [w(s)+' (공급가)','부가세 '+w(a-s)+' · '+f(a)+' ÷ 1.1']}},
 {id:'mg',t:'마진율·원가율',tab:'마진율',q:'원가 [a:7000] 원, 판매가 [b:10000] 원',c:function(a,b){var p=b-a;return [f(p/b*100,2)+'% 마진',
  '이익 '+w(p)+' · 마크업(원가 대비) '+f(p/a*100,2)+'% · 원가율 '+f(a/b*100,2)+'%']}},
 {id:'sc',t:'점수·비율 환산',tab:'점수 환산',q:'[b:50] 개 중 [a:42] 개 맞으면',c:function(a,b){var r=a/b*100;return [f(r,1)+'점 (100점 만점)',f(a)+' ÷ '+f(b)+' × 100 · 한 문제 '+f(100/b,2)+'점']}},
 {id:'gl',t:'목표까지 필요한 증가율',tab:'필요 증가율',q:'지금 [a:70] 에서 목표 [b:100] 까지',c:function(a,b){var r=(b/a-1)*100;return [(r>0?'+':'')+f(r,2)+'% 필요','('+f(b)+' ÷ '+f(a)+' − 1) × 100 · 참고: 20% 떨어진 뒤 되돌리려면 +25%가 필요해요',r>0?'up':'dn']}},
 {id:'rt',t:'비례식 (A : B = C : ?)',tab:'비례식',q:'[a:3] : [b:5] = [c:12] : ?',c:function(a,b,o,c){var r=b*c/a;return [f(r),f(b)+' × '+f(c)+' ÷ '+f(a)+' = '+f(r)+' · 비율 '+f(a/(a+b)*100,2)+'% : '+f(b/(a+b)*100,2)+'%']}},
 {id:'df',t:'퍼센트 차이 (두 값 비교)',tab:'퍼센트 차이',q:'[a:120] 와 [b:150] 의 차이',c:function(a,b){var r=Math.abs(a-b)/((a+b)/2)*100;return [f(r,2)+'%','|'+f(a)+' − '+f(b)+'| ÷ 평균 '+f((a+b)/2)+' × 100 (어느 쪽도 기준이 아닐 때)']}}
];
var T=[];try{T=JSON.parse(localStorage.getItem('pc:tape')||'[]')}catch(e){}
function field(tok){var p=tok.split(':');if(p[0]==='o'){var ops=p[1].split('|');return '<select data-k="o">'+ops.map(function(x,i){return '<option value="'+i+'">'+x+'</option>'}).join('')+'</select>'}
 return '<input data-k="'+p[0]+'" inputmode="decimal" value="'+Number(p[1]).toLocaleString('en-US',{maximumFractionDigits:6})+'"'+(p[2]?' class="s"':'')+' aria-label="숫자">'}
function saved(){try{return JSON.parse(localStorage.getItem('pc:v')||'{}')}catch(e){return {}}}
var SV=saved();
$('#pcGrid').innerHTML=M.map(function(m){return '<div class="pc-c" id="pc-'+m.id+'" data-m="'+m.id+'"><h3>'+m.t+'</h3><div class="pc-q">'+m.q.replace(/\[([^\]]+)\]/g,function(_,t){return field(t)})+'</div><div class="pc-r"><div><b></b><span></span></div><button type="button" data-cp="1">복사</button></div></div>'}).join('');
$('#pcTabs').innerHTML=M.map(function(m){return '<button type="button" data-j="'+m.id+'">'+m.tab+'</button>'}).join('');
function run(card){var m=M.filter(function(x){return x.id===card.dataset.m})[0],g=function(k){var e=card.querySelector('[data-k="'+k+'"]');return e?(k==='o'?+e.value:num(e.value)):NaN};
 var a=g('a'),b=g('b'),c=g('c'),o=g('o'),B=card.querySelector('.pc-r b'),S=card.querySelector('.pc-r span');
 if(isNaN(a)||(card.querySelector('[data-k="b"]')&&isNaN(b))){B.textContent='숫자를 넣어 주세요';B.className='';S.textContent='';return}
 var r=m.c(a,b,o,isNaN(c)?0:c);if(!r||/NaN|Infinity|—/.test(r[0])){B.textContent='계산할 수 없어요';B.className='';S.textContent='0으로 나누는 식이에요';return}
 B.textContent=r[0];B.className=r[2]||'';S.textContent=r[1]}
function fmtIn(e){var v=e.value,neg=/^-/.test(v),p=v.replace(/[^\d.]/g,'').split('.');if(p[0]==='')return;var out=(neg?'-':'')+Number(p[0]).toLocaleString('en-US')+(p.length>1?'.'+p.slice(1).join(''):'');if(out!==v){var end=v.length-e.selectionStart;e.value=out;try{e.setSelectionRange(out.length-end,out.length-end)}catch(x){}}}
function store(){var o={};document.querySelectorAll('.pc-c').forEach(function(c){o[c.dataset.m]=[].map.call(c.querySelectorAll('[data-k]'),function(e){return e.value})});try{localStorage.setItem('pc:v',JSON.stringify(o))}catch(e){}}
document.querySelectorAll('.pc-c').forEach(function(c){var sv=SV[c.dataset.m];if(sv)[].forEach.call(c.querySelectorAll('[data-k]'),function(e,i){if(sv[i]!=null)e.value=sv[i]});run(c)});
$('#pcGrid').addEventListener('input',function(e){if(e.target.tagName==='INPUT')fmtIn(e.target);var c=e.target.closest('.pc-c');if(c){run(c);store()}});
$('#pcGrid').addEventListener('change',function(e){var c=e.target.closest('.pc-c');if(c){run(c);store()}});
$('#pcGrid').addEventListener('focusin',function(e){if(e.target.tagName==='INPUT')setTimeout(function(){try{e.target.select()}catch(x){}},0)});
function tape(){$('#pcTape').innerHTML=T.slice(0,30).map(function(x){return '<div>'+x.replace(/</g,'&lt;')+'</div>'}).join('')||'<div>아직 기록이 없어요. 결과의 ‘복사’를 누르면 남아요.</div>'}
$('#pcGrid').addEventListener('click',function(e){var bt=e.target.closest('[data-cp]');if(!bt)return;var c=bt.closest('.pc-c'),r=c.querySelector('.pc-r b').textContent,q=[].map.call(c.querySelector('.pc-q').childNodes,function(n){return n.nodeType===3?n.textContent:(n.tagName==='SELECT'?n.options[n.selectedIndex].text:n.value)}).join('').replace(/\s+/g,' ').trim();
 var line=q+' → '+r;T.unshift(line);T=T.slice(0,50);try{localStorage.setItem('pc:tape',JSON.stringify(T))}catch(x){}tape();
 var v=r.replace(/\s*\(.*$/,'').replace(/[^\d.\-%p+]/g,'');(navigator.clipboard?navigator.clipboard.writeText(r.replace(/\s.*$/,'')):Promise.reject()).then(function(){bt.textContent='복사됨';setTimeout(function(){bt.textContent='복사'},1200)}).catch(function(){})});
$('#pcTabs').onclick=function(e){var b=e.target.closest('[data-j]');if(!b)return;var c=$('#pc-'+b.dataset.j);document.querySelectorAll('.pc-c').forEach(function(x){x.classList.toggle('hl',x===c)});document.querySelectorAll('#pcTabs button').forEach(function(x){x.classList.toggle('on',x===b)});c.scrollIntoView({behavior:'smooth',block:'nearest'});var i=c.querySelector('input');if(i)i.focus({preventScroll:true})};
$('#pcT').onclick=function(){var t=$('#pcTape');t.classList.toggle('on');this.classList.toggle('on',t.classList.contains('on'))};
function dark(on){$('#pc').classList.toggle('dark',on);try{localStorage.setItem('pc:dark',on?'1':'')}catch(e){}}
$('#pcD').onclick=function(){dark(!$('#pc').classList.contains('dark'))};try{if(localStorage.getItem('pc:dark'))dark(true)}catch(e){}
var pin=false;$('#pcPin').onclick=function(){if(!TA||!TA.window){$('#pcTip').innerHTML='‘항상 위’는 PC 앱에서 돼요 · <a href="#pc-app">PC 앱 받기</a>';return}
 pin=!pin;TA.window.getCurrentWindow().setAlwaysOnTop(pin);this.classList.toggle('on',pin);try{localStorage.setItem('pc:pin',pin?'1':'')}catch(e){}};
try{if(TA&&TA.window&&localStorage.getItem('pc:pin')){pin=true;TA.window.getCurrentWindow().setAlwaysOnTop(true);$('#pcPin').classList.add('on')}}catch(e){}
var h=(location.hash||'').replace('#pc-','');if(h&&$('#pc-'+h))setTimeout(function(){$('#pcTabs [data-j="'+h+'"]')&&$('#pcTabs [data-j="'+h+'"]').click()},300);
$('#pcRs').onclick=function(){try{localStorage.removeItem('pc:v')}catch(e){}location.hash='';location.reload()};
tape();
})();
</script>
