<script>
(function(){var $=function(s){return document.querySelector(s)};if(!$('#mc'))return;
var ex='',last=null,T=[];try{T=JSON.parse(localStorage.getItem('mc:tape')||'[]')}catch(e){}
var TA=window.__TAURI__;
function cl(n){return parseFloat(Number(n).toPrecision(14))}
function fmt(n){if(!isFinite(n))return '오류';var r=cl(n),s=String(r);if(Math.abs(r)>=1e15||(/e/.test(s)))return r.toPrecision(12);var p=s.split('.');return Number(p[0]).toLocaleString('en-US')+(p[1]?'.'+p[1]:'')}
function ko(n){n=cl(n);if(!isFinite(n)||Math.abs(n)<10000||n%1)return '';var neg=n<0;n=Math.abs(Math.round(n));var u=[[1e16,'경'],[1e12,'조'],[1e8,'억'],[1e4,'만']],o=[];u.forEach(function(x){var q=Math.floor(n/x[0]);if(q){o.push(q.toLocaleString('en-US')+x[1]);n-=q*x[0]}});if(n)o.push(n.toLocaleString('en-US'));return (neg?'-':'')+o.join(' ')+'원'}
function tok(s){var t=[],m,re=/(\d+\.?\d*%?|\.\d+%?|[+\-*/()])/g;while((m=re.exec(s)))t.push(m[1]);return t}
function calc(s){var t=tok(s),out=[],op=[],P={'+':1,'-':1,'*':2,'/':2},prev=null;
 t.forEach(function(x,i){if(/^[\d.]/.test(x)){var pc=/%$/.test(x),v=parseFloat(x);if(pc){var o=op.length?op[op.length-1]:null;out.push({v:v,pc:1,ctx:o})}else out.push({v:v});prev='n'}
  else if(x==='-'&&(prev===null||prev==='o')){out.push({v:0});op.push('-');prev='o'}
  else{while(op.length&&P[op[op.length-1]]>=P[x])out.push(op.pop());op.push(x);prev='o'}});
 while(op.length)out.push(op.pop());var st=[];
 out.forEach(function(x){if(typeof x==='object'){st.push(x);return}var b=st.pop(),a=st.pop();if(!a||!b)throw 0;var av=a.v,bv=b.v;
  if(b.pc){bv=(x==='+'||x==='-')?av*bv/100:bv/100}if(a.pc)av=av/100;
  st.push({v:x==='+'?av+bv:x==='-'?av-bv:x==='*'?av*bv:av/bv})});
 if(st.length!==1)throw 0;var r=st[0];return r.pc?r.v/100:r.v}
function show(){var v=null;try{v=ex?calc(ex.replace(/[+\-*/]$/,'')):0}catch(e){}
 $('#mcEx').textContent=(ex||(last?last.e+' =':'')).replace(/\*/g,'×').replace(/\//g,'÷');
 var d=ex?v:(last?last.v:0);$('#mcV').textContent=d==null?'…':fmt(d);$('#mcKo').textContent=d==null?'':ko(d)}
function tape(){$('#mcTape').innerHTML=T.slice(0,30).map(function(x,i){return '<div data-i="'+i+'"><span>'+x.e.replace(/\*/g,'×').replace(/\//g,'÷')+'</span><b>'+fmt(x.v)+'</b></div>'}).join('')||'<div><span>아직 기록이 없어요</span></div>'}
function save(){try{localStorage.setItem('mc:tape',JSON.stringify(T.slice(0,50)))}catch(e){}}
function key(k){if(k==='C'){ex='';last=null}
 else if(k==='B'){ex=ex.slice(0,-1)}
 else if(k==='='){if(!ex)return;try{var v=calc(ex.replace(/[+\-*/]$/,''));last={e:ex,v:v};T.unshift(last);save();tape();ex=''}catch(e){$('#mcV').textContent='식이 맞지 않아요';return}}
 else if(k==='%'){if(/[\d.]$/.test(ex))ex+='%'}
 else if(/[+\-*/]/.test(k)){if(!ex&&last)ex=String(last.v);if(/[+\-*/]$/.test(ex))ex=ex.slice(0,-1);if(ex||k==='-')ex+=k}
 else{if(!ex&&last&&!/[+\-*/]/.test(k))last=null;if(k==='.'&&/(\d*\.\d*|%)$/.test(ex.split(/[+\-*/]/).pop()))return;if(/%$/.test(ex))ex+='*';ex+=k}
 show()}
function cur(){try{return ex?calc(ex.replace(/[+\-*/]$/,'')):(last?last.v:0)}catch(e){return null}}
function setv(v,lab){var e0=ex||(last?String(last.v):'0');last={e:lab.replace('{x}',e0),v:v};T.unshift(last);save();tape();ex='';show()}
$('#mcK').onclick=function(e){var b=e.target.closest('[data-k]');if(b)key(b.dataset.k)};
$('#mcX').onclick=function(e){var b=e.target.closest('[data-x]');if(!b)return;var v=cur();if(v==null)return;
 if(b.dataset.x==='vat')setv(v*1.1,'({x})+부가세10%');else if(b.dataset.x==='novat')setv(v/1.1,'({x})÷1.1 공급가');else if(b.dataset.x==='neg'){if(ex){ex='-('+ex+')';show()}else if(last){last={e:'-'+last.v,v:-last.v};show()}}else setv(v*v,'({x})²')};
document.addEventListener('keydown',function(e){if(e.target.closest&&e.target.closest('input,textarea,select'))return;var k=e.key;
 if(/^[0-9.+\-*/%]$/.test(k)){key(k);e.preventDefault()}else if(k==='Enter'||k==='='){key('=');e.preventDefault()}else if(k==='Backspace'){key('B');e.preventDefault()}else if(k==='Escape'||k==='Delete'){key('C')}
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
