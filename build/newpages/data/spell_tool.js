<script src="/assets/js/korean.js"></script>
<script src="/assets/js/spell-rules.js?v=20270102"></script>
<script>
(function(){var $=HL.$,$$=HL.$$,esc=HL.esc;
var API='https://hl-rate.85hongdongwoo.workers.dev';
var CATN={sp:'맞춤법',ctx:'문맥',ws:'띄어쓰기',ai:'AI 문맥'},CATC={sp:'#E5484D',ctx:'#D9822B',ws:'#3B82F6',ai:'#7B5CE6'};
var SAMPLE='그는 선생님으로써 학생을 가르쳤다. 어제 비가 왔는대 우산을 안가져 왔다. 왠만하면 이번주 안에 끝낼려고 합니다. 회의는 문안하게 지나갔고 결제는 내일 할께요. 몇일 전에 금새 보내드렸는데 되요.';
var D=HL.store.get('sp2:docs',null);if(!D||!D.q||!D.q.length)D={cur:0,q:[{t:'문항 1',x:SAMPLE,lim:''}]};if(D.cur>=D.q.length)D.cur=0;
var IGN=HL.store.get('sp:ign',[]),skip={},undo=[],hits=[],AI=[],aiFor='';
$('#rc').textContent=(window.SPELL?SPELL.count:0).toLocaleString();
function save(){HL.store.set('sp2:docs',D)}
function Q(){return D.q[D.cur]}
function tabs(){$('#tabs').innerHTML=D.q.map(function(q,i){return '<button type="button" role="tab" aria-selected="'+(i===D.cur)+'" class="'+(i===D.cur?'on':'')+'" data-i="'+i+'">'+esc(q.t||('문항 '+(i+1)))+'</button>'}).join('')+'<button type="button" data-add="1">+ 문항 추가</button>';
 $$('#tabs button').forEach(function(b){b.onclick=function(){if(b.dataset.add){D.q.push({t:'문항 '+(D.q.length+1),x:'',lim:Q().lim||''});D.cur=D.q.length-1}else D.cur=+b.dataset.i;undo=[];AI=[];aiFor='';load();save()}});$('#delq').hidden=D.q.length<2}
function load(){tabs();$('#ttl').value=Q().t||'';$('#src').value=Q().x||'';$('#lim').value=Q().lim||'';$('#limt').value=Q().lt||'all';run()}
function bytes(t){var n=0;for(var ch of t){var c=ch.codePointAt(0);n+=c<128?1:2}return n}
function len(t,k){return k==='nos'?[...t.replace(/\s+/g,'')].length:k==='byte'?bytes(t):[...t].length}
function key(x){return x.from+'→'+x.to}
function active(){var ws=$('#o-ws').checked,cx=$('#o-ctx').checked,only=$('#o-only').checked;return function(h){if(only)return h.cat==='ws';if(h.cat==='ws'&&!ws)return false;if((h.cat==='ctx'||h.cat==='ai')&&!cx)return false;return true}}
function fixText(t,list){list.slice().sort(function(a,b){return b.s-a.s}).forEach(function(x){t=t.slice(0,x.s)+x.to.replace(/\(.*\)$/,'')+t.slice(x.e)});return t}
function run(){var t=$('#src').value;Q().x=t;save();
 var all=window.SPELL?SPELL.scan(t):[];
 if(aiFor===t)AI.forEach(function(a){if(!all.some(function(h){return a.s<h.e&&h.s<a.e}))all.push(a)});all.sort(function(a,b){return a.s-b.s});
 var f=active(),ni=0;hits=all.filter(function(x){if(IGN.indexOf(x.from)>=0||skip[key(x)]){ni++;return false}return f(x)});
 var h='',p=0,g='',q=0;hits.forEach(function(x,i){h+=esc(t.slice(p,x.s))+'<mark class="'+x.cat+'" data-i="'+i+'" tabindex="0" title="'+esc(x.to+' — '+(x.msg||CATN[x.cat]))+'">'+esc(x.from)+'</mark>';p=x.e;
  g+=esc(t.slice(q,x.s))+'<ins>'+esc(x.to.replace(/\(.*\)$/,''))+'</ins>';q=x.e});
 h+=esc(t.slice(p));g+=esc(t.slice(q));$('#view').innerHTML=h.replace(/\n/g,'<br>')||'<span class="note">글을 넣으면 여기에 틀린 곳이 표시돼요.</span>';$('#prev').innerHTML=g.replace(/\n/g,'<br>');
 var c={sp:0,ctx:0,ws:0,ai:0};hits.forEach(function(x){c[x.cat]++});
 $('#sum').innerHTML=(hits.length?Object.keys(c).filter(function(k){return c[k]}).map(function(k){return '<span><i style="background:'+CATC[k]+'"></i>'+CATN[k]+' '+c[k]+'</span>'}).join('')+'<span>모두 '+hits.length+'곳</span>':'<span>'+(t.trim()?'찾은 곳이 없어요':'글을 넣어 주세요')+'</span>')+(ni?'<span>무시 '+ni+'</span>':'');
 $('#list').innerHTML=hits.map(function(x,i){var w=x.to.replace(/\(.*\)$/,'').trim().split(' ')[0];return '<div class="sp-it" data-r="'+i+'"><i class="d '+x.cat+'"></i><div><b>'+esc(x.from)+' → '+esc(x.to)+'</b><small>'+esc(x.msg||(x.sure?'자주 틀리는 표기예요.':'문맥에 따라 달라요. 한 번 확인하세요.'))+(x.ref?' 근거: '+esc(x.ref)+'.':'')+' <a href="https://stdict.korean.go.kr/search/searchResult.do?searchKeyword='+encodeURIComponent(w)+'" target="_blank" rel="noopener">사전</a></small></div><div class="bt"><button type="button" class="a" data-f="'+i+'">고치기</button><button type="button" data-k="'+i+'">무시</button></div></div>'}).join('');
 $$('#list [data-f]').forEach(function(b){b.onclick=function(){apply([hits[+b.dataset.f]])}});
 $$('#list [data-k]').forEach(function(b){b.onclick=function(){var x=hits[+b.dataset.k];skip[key(x)]=1;run();HL.toast('‘'+x.from+'’ 표시를 지웠어요')}});
 $$('#view mark').forEach(function(m){function go(){var r=$('#list [data-r="'+m.dataset.i+'"]');if(!r)return;r.scrollIntoView({block:'center',behavior:'smooth'});r.classList.add('hl');setTimeout(function(){r.classList.remove('hl')},1200)}m.onclick=go;m.onkeydown=function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();go()}}});
 $('#ignr').hidden=!IGN.length&&!Object.keys(skip).length;count(t)}
function count(t){var k=$('#limt').value,a=len(t,k),fx=fixText(t,hits.filter(function(h){return h.sure})),b=len(fx,k),u=k==='byte'?'바이트':'자',lim=+String($('#lim').value).replace(/[^0-9]/g,'');
 $('#n1').textContent=a.toLocaleString()+u;$('#n2').textContent=len(fixText(t,hits),k).toLocaleString()+u;
 var s='공백 포함 <b>'+len(t,'all').toLocaleString()+'</b>자 · 공백 제외 <b>'+len(t,'nos').toLocaleString()+'</b>자 · <b>'+bytes(t).toLocaleString()+'</b>바이트';
 if(lim){var r=b/lim;$('#gauge').hidden=false;$('#gauge i').style.width=Math.min(100,Math.round(r*100))+'%';$('#gauge').classList.toggle('over',b>lim);s+=' · 제한 '+lim.toLocaleString()+u+' 중 '+(b>lim?'<b style="color:#C4272D">'+(b-lim).toLocaleString()+u+' 넘어요</b>':(lim-b).toLocaleString()+u+' 남아요')}else $('#gauge').hidden=true;
 $('#cc').innerHTML=s}
function apply(list){if(!list.length)return;undo.push($('#src').value);if(undo.length>30)undo.shift();$('#undo').hidden=false;var t=$('#src').value,moved=fixText(t,list);if(aiFor===t){aiFor='';AI=[]}$('#src').value=moved;run()}
var tm;$('#src').addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(run,$('#src').value.length<20000?60:300)});
$('#ttl').addEventListener('input',function(){Q().t=$('#ttl').value;save();tabs()});
['#lim','#limt'].forEach(function(x){$(x).addEventListener('input',function(){Q().lim=$('#lim').value;Q().lt=$('#limt').value;save();run()})});
['#o-ws','#o-ctx','#o-only'].forEach(function(x){var v=HL.store.get('sp2:'+x,null);if(v!==null)$(x).checked=v;$(x).addEventListener('change',function(){HL.store.set('sp2:'+x,$(x).checked);run()})});
$('#delq').onclick=function(){if(D.q.length<2)return;var t=Q().t;D.q.splice(D.cur,1);D.cur=Math.max(0,D.cur-1);save();load();HL.toast('‘'+t+'’ 문항을 지웠어요')};
$('#undo').onclick=function(){if(!undo.length)return;$('#src').value=undo.pop();this.hidden=!undo.length;run();HL.toast('되돌렸어요')};
$('#ignr').onclick=function(){IGN=[];skip={};HL.store.del('sp:ign');run();HL.toast('무시한 표시를 다시 보여 줘요')};
$('#fixall').onclick=function(){var s=hits.filter(function(h){return h.sure});if(!s.length){HL.toast('확실히 고칠 곳이 없어요. 남은 곳은 하나씩 확인해 주세요');return}apply(s);HL.toast(s.length+'곳 고쳤어요 · 되돌리기로 취소할 수 있어요')};
$('#cp').onclick=function(){HL.copy(fixText($('#src').value,hits),'고친 글을 복사했어요')};
// 파일 열기
$('#file').onchange=async function(){var f=this.files&&this.files[0];this.value='';if(!f)return;var n=f.name.toLowerCase(),t='';HL.toast('파일을 읽고 있어요…');
 try{if(/\.(txt|md)$/.test(n)||f.type==='text/plain'){t=await f.text()}
  else if(/\.docx$/.test(n)){await HL.need('jszip');var z=await JSZip.loadAsync(f);var x=await z.file('word/document.xml').async('string');t=x.replace(/<w:tab\/>/g,'\t').replace(/<\/w:p>/g,'\n').replace(/<[^>]+>/g,'');t=new DOMParser().parseFromString('<p>'+t+'</p>','text/html').body.textContent}
  else if(/\.(hwp|hwpx)$/.test(n)){if(!window.HLHWP)throw new Error('한글 엔진을 못 불렀어요');var h=await HLHWP.open(f);t=h.allText()}
  else if(/\.pdf$/.test(n)){var lib=await HL.pdfjs();var pdf=await lib.getDocument({data:await f.arrayBuffer()}).promise;var out=[];for(var i=1;i<=pdf.numPages;i++){var c=await (await pdf.getPage(i)).getTextContent();out.push(c.items.map(function(it){return it.str+(it.hasEOL?'\n':'')}).join(''))}t=out.join('\n\n')}
  else throw new Error('txt·hwp·hwpx·docx·pdf 파일만 열 수 있어요');
  t=t.replace(/\r/g,'').replace(/\n{3,}/g,'\n\n').trim();if(!t)throw new Error('글자를 찾지 못했어요 (스캔한 문서일 수 있어요)');
  if($('#src').value.trim()){D.q.push({t:f.name.replace(/\.[^.]+$/,'').slice(0,20),x:t,lim:''});D.cur=D.q.length-1;save();load()}else{$('#src').value=t;run()}
  HL.toast('‘'+f.name+'’ 글 '+[...t].length.toLocaleString()+'자를 불러왔어요')}catch(e){HL.toast(e.message||'파일을 읽지 못했어요')}};
// 퀴즈
var BANK=[['며칠','몇일'],['금세','금새'],['돼요','되요'],['할게요','할께요'],['웬만하면','왠만하면'],['왠지','웬지'],['설렘','설레임'],['어떡해','어떻해'],['오랜만','오랫만'],['일일이','일일히'],['결재(서류)','결제(서류)'],['교사로서','교사로써'],['대화로써','대화로서'],['안 돼','않 돼'],['깨끗이','깨끗히']];
$('#qz').onclick=function(){var seen={},L=[];hits.forEach(function(h){var a=h.to.replace(/\(.*\)$/,''),b=h.from;if(a!==b&&!seen[b]){seen[b]=1;L.push([a,b,h.msg])}});BANK.forEach(function(p){if(L.length<5&&!seen[p[1]]){seen[p[1]]=1;L.push(p)}});L=L.slice(0,8);var i=0,sc=0,box=$('#quiz');box.hidden=false;
 function show(){if(i>=L.length){box.innerHTML='<div class="q">'+L.length+'문제 중 <b>'+sc+'</b>개 맞혔어요.</div><div class="sp-act"><button class="btn ghost" type="button" id="qz2">다시 풀기</button><a class="btn ghost" href="/text/spelling/">헷갈리는 맞춤법 170가지 보기</a></div>';$('#qz2').onclick=$('#qz').onclick;return}
  var p=L[i],sw=Math.random()<.5,o=sw?[p[1],p[0]]:[p[0],p[1]];box.innerHTML='<div class="note">맞춤법 퀴즈 '+(i+1)+' / '+L.length+'</div><div class="q">어느 쪽이 맞을까요?</div><div class="c"><button type="button">'+esc(o[0])+'</button><button type="button">'+esc(o[1])+'</button></div><div class="m" id="qm"></div>';
  $$('#quiz .c button').forEach(function(b){b.onclick=function(){var ok=b.textContent===p[0];if(ok)sc++;$$('#quiz .c button').forEach(function(x){x.disabled=true;x.classList.add(x.textContent===p[0]?'y':'n')});$('#qm').innerHTML=(ok?'맞았어요! ':'정답은 ‘'+esc(p[0])+'’예요. ')+esc(p[2]||'')+' <button class="btn xs" type="button" id="qn">다음</button>';$('#qn').onclick=function(){i++;show()}}})}
 show();box.scrollIntoView({block:'nearest',behavior:'smooth'})};
// AI 문맥 검사 (원할 때만, 글을 서버로 보내요)
$('#ai').onclick=function(){var t=$('#src').value.trim();if(!t){HL.toast('먼저 글을 넣어 주세요');return}if(t.length>4000){HL.toast('AI 검사는 한 번에 4,000자까지예요. 문항을 나눠 주세요');return}
 var b=this;HL.busy(b,true,'AI가 보는 중…');fetch(API+'/spell',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t})}).then(function(r){return r.json()}).then(function(d){if(!d||!d.ok)throw new Error(d&&d.msg||'');var src=$('#src').value;AI=[];var used=[];(d.items||[]).forEach(function(it){if(!it.from||!it.to||it.from===it.to)return;var s=-1,from=0;do{s=src.indexOf(it.from,from);from=s+1}while(s>=0&&used.indexOf(s)>=0);if(s<0)return;used.push(s);AI.push({s:s,e:s+it.from.length,from:it.from,to:it.to,msg:it.why||'AI가 문맥을 보고 제안했어요.',sure:false,cat:'ai',ref:''})});aiFor=src;$('#o-ctx').checked=true;run();HL.toast(AI.length?'AI가 '+AI.length+'곳을 더 봤어요 (보라색)':'AI도 더 고칠 곳을 찾지 못했어요')}).catch(function(e){HL.toast(e.message||'AI 검사는 지금 쓸 수 없어요. 규칙 검사는 그대로 돼요')}).finally(function(){HL.busy(b,false)})};
load();
})();
</script>