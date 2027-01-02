<script>
(function(){var $=function(s){return document.querySelector(s)};if(!$('#mc'))return;
var ex='',last=null,T=[];try{T=JSON.parse(localStorage.getItem('mc:tape')||'[]')}catch(e){}
var TA=window.__TAURI__;
function cl(n){return parseFloat(Number(n).toPrecision(14))}
function fmt(n){if(!isFinite(n))return '오류';var r=cl(n),s=String(r);if(Math.abs(r)>=1e15||(/e/.test(s)))return r.toPrecision(12);var p=s.split('.');return Number(p[0]).toLocaleString('en-US')+(p[1]?'.'+p[1]:'')}
function ko(n){n=cl(n);if(!isFinite(n)||Math.abs(n)<10000||n%1)return '';var neg=n<0;n=Math.abs(Math.round(n));var u=[[1e16,'경'],[1e12,'조'],[1e8,'억'],[1e4,'만']],o=[];u.forEach(function(x){var q=Math.floor(n/x[0]);if(q){o.push(q.toLocaleString('en-US')+x[1]);n-=q*x[0]}});if(n)o.push(n.toLocaleString('en-US'));return (neg?'-':'')+o.join(' ')+'원'}
var FN=/^(sin|cos|tan|log|ln|√)$/;
function strip(s){return s.replace(/((sin|cos|tan|log|ln|√)\(|[+\-*/^(])+$/,'')}
function calc(s){var t=s.match(/\d+\.?\d*|\.\d+|sin|cos|tan|log|ln|√|π|[+\-*/^()%]/g)||[],i=0;
 function pk(){return t[i]}function nx(){return t[i++]}function pv(a){return a.pc?a.v/100:a.v}
 function E(){var a=M();while(pk()==='+'||pk()==='-'){var o=nx(),b=M(),bv=b.pc?a.v*b.v/100:b.v;a={v:o==='+'?a.v+bv:a.v-bv}}return a}
 function M(){var a=W();while(pk()==='*'||pk()==='/'||pk()==='('||pk()==='π'||FN.test(pk()||'')||/^[\d.]/.test(pk()||'')){var o=(pk()==='*'||pk()==='/')?nx():'*',b=W(),av=pv(a),bv=pv(b);a={v:o==='*'?av*bv:av/bv}}return a}
 function W(){var a=U();if(pk()==='^'){nx();var b=W();return {v:Math.pow(pv(a),pv(b))}}return a}
 function U(){if(pk()==='-'){nx();var a=U();return {v:-a.v,pc:a.pc}}if(pk()==='+'){nx();return U()}return P()}
 function P(){var x=nx(),r;if(x==null)throw 0;
  if(x==='('){r={v:pv(E())};if(pk()===')')nx()}
  else if(x==='π')r={v:Math.PI};
  else if(FN.test(x)){var a;if(pk()==='('){nx();a=E();if(pk()===')')nx()}else a=U();var v=pv(a),d=v*Math.PI/180;
   r={v:x==='sin'?Math.sin(d):x==='cos'?Math.cos(d):x==='tan'?Math.tan(d):x==='log'?Math.log10(v):x==='ln'?Math.log(v):Math.sqrt(v)}}
  else if(/^[\d.]/.test(x))r={v:parseFloat(x)};else throw 0;
  if(pk()==='%'){nx();r={v:r.v,pc:1}}return r}
 var r=E();if(i<t.length)throw 0;return pv(r)}
function pr(s){return s.replace(/\*/g,'×').replace(/\//g,'÷')}
function show(){var v=null;try{v=ex?calc(strip(ex)):0}catch(e){}
 $('#mcEx').textContent=pr(ex||(last?last.e+' =':''));
 var d=ex?v:(last?last.v:0);$('#mcV').textContent=d==null?'…':fmt(d);$('#mcKo').textContent=d==null?'':ko(d)}
function tape(){$('#mcTape').innerHTML=T.slice(0,30).map(function(x,i){return '<div data-i="'+i+'"><span>'+x.e.replace(/\*/g,'×').replace(/\//g,'÷')+'</span><b>'+fmt(x.v)+'</b></div>'}).join('')||'<div><span>아직 기록이 없어요</span></div>'}
function save(){try{localStorage.setItem('mc:tape',JSON.stringify(T.slice(0,50)))}catch(e){}}
function key(k){var fn=/^(sin|cos|tan|log|ln|√)\($/.test(k);
 if(k==='C'){ex='';last=null}
 else if(k==='B'){ex=ex.replace(/((sin|cos|tan|log|ln|√)\(|.)$/,'')}
 else if(k==='='){if(!ex)return;try{var e0=strip(ex),o=(e0.match(/\(/g)||[]).length-(e0.match(/\)/g)||[]).length;while(o-->0)e0+=')';var v=calc(e0);if(!isFinite(v))throw 0;last={e:e0,v:v};T.unshift(last);save();tape();ex=''}catch(e){$('#mcV').textContent='식이 맞지 않아요';return}}
 else if(k==='%'){if(/[\d.)π]$/.test(ex))ex+='%'}
 else if(/^[+\-*/^]$/.test(k)){if(!ex&&last)ex=String(cl(last.v));if(/[+\-*/^]$/.test(ex))ex=ex.slice(0,-1);if(ex||k==='-')ex+=k}
 else if(k===')'){var o=(ex.match(/\(/g)||[]).length-(ex.match(/\)/g)||[]).length;if(o>0&&/[\d.)π%]$/.test(ex))ex+=')'}
 else if(fn||k==='('||k==='π'){if(!ex&&last)last=null;ex+=k}
 else{if(!ex&&last)last=null;if(k==='.'&&/(\d*\.\d*|%)$/.test(ex.split(/[+\-*/^()]/).pop()))return;if(/[%)π]$/.test(ex))ex+='*';ex+=k}
 show()}
function cur(){try{return ex?calc(strip(ex)):(last?last.v:0)}catch(e){return null}}
function setv(v,lab){var e0=ex||(last?String(last.v):'0');last={e:lab.replace('{x}',e0),v:v};T.unshift(last);save();tape();ex='';show()}
$('#mcK').onclick=$('#mcS').onclick=function(e){var b=e.target.closest('[data-k]');if(b)key(b.dataset.k)};
function sci(on){$('#mcS').classList.toggle('on',on);$('#mcSb').classList.toggle('on',on);try{localStorage.setItem('mc:sci',on?'1':'')}catch(e){}}
$('#mcSb').onclick=function(){sci(!$('#mcS').classList.contains('on'))};try{if(localStorage.getItem('mc:sci'))sci(true)}catch(e){}
$('#mcX').onclick=function(e){var b=e.target.closest('[data-x]');if(!b)return;var v=cur();if(v==null)return;
 if(b.dataset.x==='vat')setv(v*1.1,'({x})+부가세10%');else if(b.dataset.x==='novat')setv(v/1.1,'({x})÷1.1 공급가');else if(b.dataset.x==='neg'){if(ex){ex='-('+ex+')';show()}else if(last){last={e:'-'+last.v,v:-last.v};show()}}else setv(v*v,'({x})²')};
document.addEventListener('keydown',function(e){if(e.target.closest&&e.target.closest('input,textarea,select'))return;var k=e.key;
 if(/^[0-9.+\-*/%^()]$/.test(k)){key(k);e.preventDefault()}else if(k==='Enter'||k==='='){key('=');e.preventDefault()}else if(k==='Backspace'){key('B');e.preventDefault()}else if(k==='Escape'||k==='Delete'){key('C')}
 else if((e.ctrlKey||e.metaKey)&&k==='c'){var v=cur();if(v!=null&&!String(window.getSelection())){navigator.clipboard&&navigator.clipboard.writeText(String(cl(v)));e.preventDefault()}}});
$('#mcDp').onclick=function(){var v=cur();if(v==null)return;var t=String(cl(v));(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){$('#mcTip').textContent=t+' 복사했어요'}).catch(function(){})};
$('#mcTape').onclick=function(e){var r=e.target.closest('[data-i]');if(!r)return;var x=T[+r.dataset.i];if(x){ex=String(cl(x.v));show()}};
$('#mcT').onclick=function(){var t=$('#mcTape');t.classList.toggle('on');this.classList.toggle('on',t.classList.contains('on'))};
function dark(on){$('#mc').classList.toggle('dark',on);try{localStorage.setItem('mc:dark',on?'1':'')}catch(e){}}
$('#mcD').onclick=function(){dark(!$('#mc').classList.contains('dark'))};try{if(localStorage.getItem('mc:dark'))dark(true)}catch(e){}
var pin=false;$('#mcPin').onclick=function(){if(!TA||!TA.window){$('#mcTip').innerHTML='‘항상 위’는 PC 앱에서 돼요 · <a href="#mc-app">PC 앱 받기</a>';return}
 pin=!pin;var w=TA.window.getCurrentWindow();w.setAlwaysOnTop(pin);this.classList.toggle('on',pin);try{localStorage.setItem('mc:pin',pin?'1':'')}catch(e){}};
try{if(TA&&TA.window&&localStorage.getItem('mc:pin')){pin=true;TA.window.getCurrentWindow().setAlwaysOnTop(true);$('#mcPin').classList.add('on')}}catch(e){}
tape();show();
})();
</script>
