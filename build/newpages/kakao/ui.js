(function(){
'use strict';
var $=function(i){return document.getElementById(i)};
var K=HLKK(), W=null, meta=null, R=null, busy=0, reqId=0, tab='sum', range='all', pick=null, cardRatio='story', maskOn=true, sortBy='c', showAll=false;
var COL=['#6E56D8','#1F9E95','#E0607E','#3D8FE0','#9B7BE8','#2FA89C','#E9846C','#5B7FD6','#B36BC9','#4BA3C7','#D46A8F','#7C88B8'];
var WD=['일','월','화','수','목','금','토'];
function esc(s){return String(s==null?'':s).replace(/[<>&"]/g,function(c){return{'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]})}
function num(v){return(Math.round(v)||0).toLocaleString('ko-KR')}
function pct(v){return v==null?'-':Math.round(v*100)+'%'}
function gap(ms){if(ms==null)return'-';var s=Math.round(ms/1000);if(s<60)return s+'초';var m=Math.round(s/60);if(m<60)return m+'분';var h=m/60;if(h<48)return(h<10?h.toFixed(1):Math.round(h))+'시간';return Math.round(h/24)+'일'}
function ymd(t){var d=new Date(t);return d.getFullYear()+'.'+(d.getMonth()+1)+'.'+d.getDate()}
function dk(k){return Math.floor(k/10000)+'.'+(Math.floor(k/100)%100)+'.'+(k%100)}
function dkW(k){var d=new Date(Math.floor(k/10000),Math.floor(k/100)%100-1,k%100);return dk(k)+' ('+WD[d.getDay()]+')'}
function mask(n){var a=Array.from(String(n));if(a.length<2)return'*';if(a.length===2)return a[0]+'*';return a[0]+new Array(a.length-1).join('*')+a[a.length-1]}
function swm(w){var a=Array.from(w);return a[0]+new Array(a.length).join('*')}
function colorOf(i){var r=meta.rank[i];return r<COL.length?COL[r]:'#8E96C0'}
function nm(p,m){return esc(m?mask(p.n):p.n)}
function msg(t,info){var e=$('kkMsg');e.className='kk-msg on'+(info?' info':'');e.innerHTML=t}
function hideMsg(){$('kkMsg').className='kk-msg'}
function toast(b,t){var o=b.textContent;b.textContent=t;setTimeout(function(){b.textContent=o},1400)}

/* ── Web Worker (큰 파일도 화면이 멈추지 않게) ── */
function worker(){
 if(W!==null)return W;
 try{var src='var K=('+HLKK.toString()+')();var D=null;onmessage=function(e){var m=e.data;try{if(m.cmd==="parse"){var n=m.texts.length;D=K.parseAll(m.texts,function(i,c,f){postMessage({p:(f+i/c)/n})});postMessage({meta:mt(D),cb:m.cb})}else if(m.cmd==="an"){postMessage({R:K.analyze(D,m.o),id:m.id,cb:m.cb})}else if(m.cmd==="wrap"){postMessage({W:K.wrap(D,m.y),cb:m.cb})}}catch(err){postMessage({err:String(err&&err.message||err),cb:m.cb})}};function mt(D){return{names:D.names,cnt:D.cnt,info:D.info,first:D.t[0],last:D.t[D.t.length-1],n:D.t.length}}';
  W=new Worker(URL.createObjectURL(new Blob([src],{type:'text/javascript'})));
  W.onerror=function(){W=false};
 }catch(e){W=false}
 return W;
}
var DB=null;
var CBS={},cbN=0;
function run(cmd,data,cb){
 var w=worker();
 if(w){var n=++cbN;CBS[n]=cb;w.onmessage=function(e){var d=e.data;if(d.p!=null){prog(d.p);return}var f=CBS[d.cb];delete CBS[d.cb];if(d.err){fail(d.err);return}if(f)f(d)};w.postMessage(Object.assign({cmd:cmd,cb:n},data));return}
 setTimeout(function(){try{if(cmd==='parse'){DB=K.parseAll(data.texts);cb({meta:{names:DB.names,cnt:DB.cnt,info:DB.info,first:DB.t[0],last:DB.t[DB.t.length-1],n:DB.t.length}})}else if(cmd==='wrap')cb({W:K.wrap(DB,data.y)});else cb({R:K.analyze(DB,data.o),id:data.id})}catch(e){fail(e.message)}},20);
}
function fail(e){busy=0;$('kkProg').className='kk-prog';msg('분석하다 문제가 생겼어요. 다른 브라우저로 다시 해 보세요. ('+esc(e)+')')}
function prog(p){$('kkBar').style.width=Math.round(p*100)+'%';$('kkPT').textContent='줄 읽는 중… '+Math.round(p*100)+'%'}

/* ── 파일 읽기: 인코딩 자동(UTF-8·UTF-16·EUC-KR), ZIP 안의 txt·csv ── */
function decode(buf){
 var b=new Uint8Array(buf);
 if(b[0]===0xFF&&b[1]===0xFE)return new TextDecoder('utf-16le').decode(b);
 if(b[0]===0xFE&&b[1]===0xFF)return new TextDecoder('utf-16be').decode(b);
 var z=0,L=Math.min(b.length,2000);for(var i=1;i<L;i+=2)if(b[i]===0)z++;
 if(L>20&&z>L/6)return new TextDecoder('utf-16le').decode(b);
 try{return new TextDecoder('utf-8',{fatal:true}).decode(b)}catch(e){try{return new TextDecoder('euc-kr').decode(b)}catch(e2){return new TextDecoder('utf-8').decode(b)}}
}
var zipP=null;
function loadZip(){if(window.JSZip)return Promise.resolve(window.JSZip);if(zipP)return zipP;
 var v=(window.HL_V&&HL_V['/assets/vendor/jszip.min.js'])||'1';
 zipP=new Promise(function(ok,no){function tag(src,next){var s=document.createElement('script');s.src=src;s.onload=function(){window.JSZip?ok(window.JSZip):next()};s.onerror=next;document.head.appendChild(s)}
  tag('/assets/vendor/jszip.min.js?v='+v,function(){tag('https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js',function(){zipP=null;no(new Error('zip'))})})});return zipP}
function readAll(files){
 var jobs=[];
 Array.prototype.forEach.call(files,function(f){
  if(/\.zip$/i.test(f.name)||f.type==='application/zip'){
   jobs.push(loadZip().then(function(JSZip){return JSZip.loadAsync(f)}).then(function(z){var ps=[];z.forEach(function(path,e){if(!e.dir&&/\.(txt|csv)$/i.test(path)&&!/__MACOSX/.test(path))ps.push(e.async('uint8array').then(function(u){return decode(u.buffer)}))});return Promise.all(ps)}));
  }else jobs.push(f.arrayBuffer().then(function(b){return[decode(b)]}));
 });
 return Promise.all(jobs).then(function(a){return[].concat.apply([],a)});
}
function start(texts,label){
 if(!texts.length){msg('ZIP 안에서 대화 파일(.txt·.csv)을 찾지 못했어요.');return}
 busy=1;hideMsg();$('kkProg').className='kk-prog on';prog(0);$('kkPT').textContent=(label||'파일')+' 읽는 중…';
 run('parse',{texts:texts},function(d){
  busy=0;$('kkProg').className='kk-prog';
  var m=d.meta;
  if(!m.n){msg('카톡 대화를 찾지 못했어요. 카카오톡 <b>대화 내보내기</b>로 만든 .txt(맥은 .csv) 파일인지 확인해 주세요.'+(m.info.bad?' (인식 못 한 줄 '+num(m.info.bad)+'줄)':''));return}
  meta=m;var ord=m.cnt.map(function(c,i){return[c,i]}).sort(function(a,b){return b[0]-a[0]});meta.rank=[];ord.forEach(function(o,r){meta.rank[o[1]]=r});meta.order=ord.map(function(o){return o[1]});
  range='all';pick=null;showAll=false;tab='sum';
  $('kkStart').hidden=true;$('kkRes').hidden=false;steps(3);
  buildControls();analyze();loadWrap();
  try{$('kkRes').scrollIntoView({block:'start'})}catch(e){}
 });
}
function onFiles(fs){if(!fs||!fs.length||busy)return;busy=1;$('kkProg').className='kk-prog on';$('kkPT').textContent='파일 여는 중…';$('kkBar').style.width='3%';
 readAll(fs).then(function(t){busy=0;start(t,fs.length>1?fs.length+'개 파일':'파일')},function(){busy=0;$('kkProg').className='kk-prog';msg('파일을 열지 못했어요. ZIP이면 압축을 풀고 안의 .txt를 올려 보세요.')})}
function steps(n){[1,2,3].forEach(function(i){var e=$('kkS'+i);e.className=i<n?'ok':i===n?'on':''})}

/* ── 기간·사람 고르기 ── */
function buildControls(){
 var I=meta.info, H='';
 H+='<span>'+esc(I.format)+'</span><span>메시지 '+num(meta.n)+'개</span>';
 if(I.cont)H+='<span>여러 줄 이어 붙임 '+num(I.cont)+'줄</span>';
 if(I.sys)H+='<span>입장·퇴장 등 '+num(I.sys)+'줄</span>';
 if(I.dup)H+='<span>겹친 메시지 '+num(I.dup)+'개 뺌</span>';
 H+='<span class="'+(I.bad?'w':'')+'">인식 못 한 줄 '+num(I.bad)+'줄</span>';
 $('kkInfo').innerHTML=H;
 $('kkFrom').min=$('kkTo').min=iso(meta.first);$('kkFrom').max=$('kkTo').max=iso(meta.last);$('kkFrom').value=iso(meta.first);$('kkTo').value=iso(meta.last);
 var C='', list=meta.order;
 if(list.length>1){C+='<button type="button" data-p="all" aria-pressed="true">모두 ('+list.length+')</button>';
  list.slice(0,40).forEach(function(i){C+='<button type="button" data-p="'+i+'" aria-pressed="false"><i style="background:'+colorOf(i)+'"></i>'+esc(meta.names[i])+'</button>'});
  if(list.length>40)C+='<em>메시지 많은 40명만 보여요</em>'}
 $('kkPeople').innerHTML=C;$('kkPeopleWrap').hidden=list.length<3;
 segSet('kkRange',range);$('kkCustom').hidden=true;
}
function iso(t){var d=new Date(t);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}
function segSet(id,v){Array.prototype.forEach.call($(id).querySelectorAll('button'),function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-v')===v))})}
function opts(){
 var o={}, L=meta.last, D=86400000;
 if(range==='1y')o.from=L-365*D;else if(range==='6m')o.from=L-182*D;else if(range==='1m')o.from=L-30*D;
 else if(range==='cu'){var f=$('kkFrom').value,t=$('kkTo').value;if(f)o.from=new Date(f+'T00:00').getTime();if(t)o.to=new Date(t+'T23:59:59').getTime()}
 if(pick&&pick.length)o.people=pick;
 return o;
}
var anT=0;
function analyze(){clearTimeout(anT);anT=setTimeout(function(){var id=++reqId;$('kkRes').classList.add('ld');run('an',{o:opts(),id:id},function(d){if(d.id!==reqId)return;$('kkRes').classList.remove('ld');R=d.R;render()})},60)}

/* ── 결과 그리기 ── */
function render(){
 if(!R.total){$('kkPanes').innerHTML='<p class="kk-empty">고른 기간·사람에는 메시지가 없어요. 기간을 넓혀 보세요.</p>';$('kkTabs').innerHTML='';drawCard();return}
 var one=!!R.ssum;
 var tabs=[['sum','요약'],['ppl','사람별'],['flow','흐름'],['word','말'],['fun',one?'썸 지수':'단톡 순위']];
 if(one&&R.people.length===2&&meta.names.length>2&&tab==='fun'){}
 $('kkTabs').innerHTML=tabs.map(function(t){return'<button type="button" role="tab" data-t="'+t[0]+'" aria-selected="'+(t[0]===tab)+'">'+t[1]+'</button>'}).join('');
 $('kkHead').innerHTML='<b>'+(one?esc(R.people[0].n)+' · '+esc(R.people[1].n):'참여자 '+R.people.length+'명')+'</b><small>'+ymd(R.first)+' ~ '+ymd(R.last)+' · '+num(R.spanD)+'일</small>';
 var P={sum:pSum,ppl:pPpl,flow:pFlow,word:pWord,fun:one?pSsum:pRank}[tab]||pSum;
 $('kkPanes').innerHTML='<div class="kk-pane" role="tabpanel">'+P()+'</div>';
 bindPane();drawCard();
}
function kpi(label,v,sub,c){return'<div class="kk-k'+(c?' '+c:'')+'"><small>'+label+'</small><b>'+v+'</b>'+(sub?'<em>'+sub+'</em>':'')+'</div>'}
function share(){var H='<div class="kk-stack">', rest=0, T=R.total;R.people.forEach(function(p,j){if(j<8)H+='<i style="width:'+(p.c/T*100)+'%;background:'+colorOf(p.i)+'" title="'+esc(p.n)+'"></i>';else rest+=p.c});if(rest)H+='<i style="width:'+(rest/T*100)+'%;background:#C9CEE6"></i>';H+='</div><ul class="kk-leg">';
 R.people.slice(0,8).forEach(function(p){H+='<li><i style="background:'+colorOf(p.i)+'"></i><span>'+esc(p.n)+'</span><b>'+pct(p.c/T)+'</b></li>'});if(rest)H+='<li><i style="background:#C9CEE6"></i><span>그 밖 '+(R.people.length-8)+'명</span><b>'+pct(rest/T)+'</b></li>';return H+'</ul>'}
function maxIdx(a){var m=0;for(var i=1;i<a.length;i++)if(a[i]>a[m])m=i;return m}
function pSum(){
 var H='<div class="kk-kpis">'+kpi('총 메시지',num(R.total),'','p')+kpi('대화한 날',num(R.activeDays)+'일','전체 '+num(R.spanD)+'일 중','t')+kpi('하루 평균',num(R.total/R.spanD)+'개','','s')+kpi('참여자',R.people.length+'명','','c')
  +kpi('사진',num(R.ph))+kpi('이모티콘',num(R.em))+kpi('링크',num(R.lk))+kpi('삭제된 메시지',num(R.dl))+'</div>';
 H+='<h4>누가 얼마나 말했나</h4>'+share();
 var hh=maxIdx(R.h24), dw=maxIdx(R.dow), bm=R.months.slice().sort(function(a,b){return b.all-a.all})[0];
 H+='<h4>한눈에 보기</h4><ul class="kk-ins">';
 H+='<li><i class="p"></i>가장 활발한 시간 <b>'+hh+'시~'+(hh+1)+'시</b> · '+num(R.h24[hh])+'개</li>';
 H+='<li><i class="t"></i>가장 활발한 요일 <b>'+WD[dw]+'요일</b> · '+pct(R.dow[dw]/R.total)+'</li>';
 if(bm)H+='<li><i class="s"></i>가장 뜨거웠던 달 <b>'+Math.floor(bm.m/100)+'년 '+(bm.m%100)+'월</b> · '+num(bm.all)+'개</li>';
 if(R.topDays[0])H+='<li><i class="c"></i>하루 최다 <b>'+dkW(R.topDays[0].d)+'</b> · '+num(R.topDays[0].c)+'개</li>';
 if(R.silence)H+='<li><i class="g"></i>가장 긴 침묵 <b>'+gap(R.silence.g)+'</b> · '+ymd(R.silence.a)+' → '+ymd(R.silence.b)+'</li>';
 H+='<li><i class="p"></i>대화 묶음 <b>'+num(R.sessions)+'번</b> <small>(6시간 넘게 조용하면 새 대화로 셈)</small></li>';
 if(R.trend)H+='<li><i class="t"></i>최근 3개월은 이전보다 <b>'+R.trend.label+'</b> · 하루 '+R.trend.a.perDay.toFixed(1)+'개 ↔ '+R.trend.b.perDay.toFixed(1)+'개</li>';
 return H+'</ul>';
}
var MET=[['c','메시지',function(p){return num(p.c)+' <small>'+pct(p.c/R.total)+'</small>'}],['ch','글자 수',function(p){return num(p.ch)}],['avgLen','평균 길이',function(p){return p.avgLen.toFixed(1)+'자'}],
 ['repMed','답장 중앙값',function(p){return gap(p.repMed)}],['repAvg','답장 평균',function(p){return gap(p.repAvg)}],['fastR','30분 안 답장',function(p){return pct(p.fastR)}],
 ['st','먼저 말 건',function(p){return num(p.st)+'번'}],['en','마지막 말',function(p){return num(p.en)+'번'}],['nightR','밤 0~6시',function(p){return pct(p.nightR)}],
 ['ph','사진',function(p){return num(p.ph)}],['em','이모티콘',function(p){return num(p.em)}],['emo','이모지',function(p){return num(p.emo)}],
 ['lk','링크',function(p){return num(p.lk)}],['q','질문(?)',function(p){return num(p.q)}],['maxB','최대 연속',function(p){return num(p.maxB)+'개'}],
 ['kk','ㅋㅋ',function(p){return num(p.kk)}],['hh','ㅎㅎ',function(p){return num(p.hh)}],['tt','ㅠㅠ',function(p){return num(p.tt)}]];
function pPpl(){
 var L=R.people.slice();
 if(sortBy==='repMed')L.sort(function(a,b){return(a.repMed==null?1e15:a.repMed)-(b.repMed==null?1e15:b.repMed)});else if(sortBy!=='c')L.sort(function(a,b){return(b[sortBy]||0)-(a[sortBy]||0)});
 var H='<div class="kk-bar2"><label>정렬 <select id="kkSort" class="kk-sel"><option value="c">메시지 많은 순</option><option value="repMed">답장 빠른 순</option><option value="st">먼저 말 건 순</option><option value="nightR">밤 비율 순</option><option value="ch">글자 많은 순</option></select></label><button type="button" class="kk-sb" id="kkCsv">표로 받기(CSV)</button></div>';
 var lim=showAll?L.length:Math.min(L.length,12);
 for(var j=0;j<lim;j++){var p=L[j];
  H+='<article class="kk-pc"><header><i style="background:'+colorOf(p.i)+'"></i><b>'+esc(p.n)+'</b><span>'+num(p.c)+'개 · '+pct(p.c/R.total)+'</span></header><div class="kk-pg">';
  MET.forEach(function(m){if(m[0]==='c')return;H+='<div><small>'+m[1]+'</small><b>'+m[2](p)+'</b></div>'});
  H+='</div><p class="kk-pm">가장 활발한 날 <b>'+(p.bestDay?dkW(p.bestDay.d)+' · '+p.bestDay.c+'개':'-')+'</b> · 말한 날 '+num(p.activeDays)+'일 · 마지막 '+ymd(p.last)+'</p></article>';
 }
 if(L.length>lim)H+='<button type="button" class="kk-sb kk-more" id="kkMore">'+(L.length-lim)+'명 더 보기</button>';
 H+='<p class="kk-note">답장 = 다른 사람 말 바로 다음에 보낸 첫 메시지(같은 날이거나 30분 안, 6시간 넘으면 새 대화). 먼저 말 건 = 6시간 넘게 조용하다 처음 말한 횟수, 마지막 말 = 그 직전 마지막으로 말한 횟수.</p>';
 return H;
}
function pFlow(){
 var H='<h4>달마다 메시지</h4>'+lineChart();
 // 히트맵
 var mx=0;R.heat.forEach(function(r){r.forEach(function(v){if(v>mx)mx=v})});
 H+='<h4>요일 × 시간대</h4><div class="kk-heat"><div class="kk-hr"><span></span>';for(var h=0;h<24;h++)H+='<u>'+(h%6===0?h:'')+'</u>';H+='</div>';
 [1,2,3,4,5,6,0].forEach(function(w){H+='<div class="kk-hr"><span>'+WD[w]+'</span>';for(var h=0;h<24;h++){var v=R.heat[w][h], a=mx?v/mx:0;H+='<i title="'+WD[w]+' '+h+'시 '+v+'개" style="background:rgba(110,86,216,'+(v?(0.08+a*0.92).toFixed(2):0.03)+')"></i>'}H+='</div>'});
 H+='<p class="kk-note">진할수록 메시지가 많아요. 가장 많은 칸 '+num(mx)+'개.</p></div>';
 H+='<h4>메시지 가장 많았던 날 TOP 5</h4><ol class="kk-top5">';R.topDays.forEach(function(d,j){H+='<li><span>'+(j+1)+'</span><b>'+dkW(d.d)+'</b><em>'+num(d.c)+'개</em><i style="width:'+(d.c/R.topDays[0].c*100)+'%"></i></li>'});H+='</ol>';
 if(R.silence)H+='<div class="kk-callout s"><b>가장 긴 침묵 '+gap(R.silence.g)+'</b><span>'+ymd(R.silence.a)+' 마지막 말 → '+ymd(R.silence.b)+' 다시 시작</span></div>';
 if(R.trend){var T=R.trend;H+='<h4>최근 3개월 vs 그 전</h4><div class="kk-vs"><div><small>하루 메시지</small><b>'+T.a.perDay.toFixed(1)+'</b><em>그 전 '+T.b.perDay.toFixed(1)+'</em></div><div><small>대화한 날 비율</small><b>'+pct(T.a.actR)+'</b><em>그 전 '+pct(T.b.actR)+'</em></div><div><small>답장 중앙값</small><b>'+gap(T.a.rep)+'</b><em>그 전 '+gap(T.b.rep)+'</em></div></div><p class="kk-trend '+(T.ratio>=1.25?'up':T.ratio<=0.75?'dn':'')+'">'+(T.ratio>=1.25?'▲ ':T.ratio<=0.75?'▼ ':'＝ ')+T.label+' <small>(하루 메시지 '+Math.round((T.ratio-1)*100)+'%)</small></p>'}
 return H;
}
function lineChart(){
 var M=R.months, n=M.length;if(n<2)return'<p class="kk-note">한 달 안의 대화라 달별 그래프는 생략해요.</p>';
 var W=Math.max(320,Math.min(1100,(($('kkPanes')&&$('kkPanes').clientWidth)||640)-14)),Hh=W<500?220:260,l=40,r=10,t=12,b=26, ser=R.people.slice(0,Math.min(5,R.people.length)), mx=1, i, j;
 var useAll=R.people.length>2;
 M.forEach(function(m){if(useAll&&m.all>mx)mx=m.all;ser.forEach(function(p,k){var v=m.by[k];if(v>mx)mx=v})});
 function X(i){return l+(W-l-r)*(n===1?0.5:i/(n-1))}function Y(v){return t+(Hh-t-b)*(1-v/mx)}
 var S='<svg viewBox="0 0 '+W+' '+Hh+'" role="img" aria-label="달별 메시지 그래프">';
 for(i=0;i<=4;i++){var yv=mx*i/4, y=Y(yv);S+='<line x1="'+l+'" x2="'+(W-r)+'" y1="'+y+'" y2="'+y+'" stroke="#E6E8F4"/><text x="'+(l-6)+'" y="'+(y+4)+'" text-anchor="end" font-size="12" fill="#6A7090">'+num(yv)+'</text>'}
 var step=Math.ceil(n/(W<500?5:10));for(i=0;i<n;i+=step){S+='<text x="'+X(i)+'" y="'+(Hh-8)+'" text-anchor="middle" font-size="12" fill="#6A7090">'+(String(Math.floor(M[i].m/100)).slice(2))+'.'+(M[i].m%100)+'</text>'}
 if(useAll){var pa='';M.forEach(function(m,i){pa+=(i?'L':'M')+X(i).toFixed(1)+' '+Y(m.all).toFixed(1)});S+='<path d="'+pa+' L'+X(n-1)+' '+Y(0)+' L'+X(0)+' '+Y(0)+'Z" fill="rgba(110,86,216,.08)"/><path d="'+pa+'" fill="none" stroke="#B9AEEE" stroke-width="2" stroke-dasharray="5 4"/>'}
 ser.forEach(function(p,k){var pa='';M.forEach(function(m,i){pa+=(i?'L':'M')+X(i).toFixed(1)+' '+Y(m.by[k]).toFixed(1)});S+='<path d="'+pa+'" fill="none" stroke="'+colorOf(p.i)+'" stroke-width="2.4" stroke-linejoin="round"/>'});
 S+='</svg>';
 var lg='<ul class="kk-leg">'+(useAll?'<li><i style="background:#B9AEEE"></i><span>전체</span></li>':'')+ser.map(function(p){return'<li><i style="background:'+colorOf(p.i)+'"></i><span>'+esc(p.n)+'</span></li>'}).join('')+'</ul>';
 return'<div class="kk-chart">'+S+'</div>'+lg;
}
function pWord(){
 var H='<h4>자주 쓴 말</h4><p class="kk-note">조사(은·는·이·가…)와 흔한 말(그래·근데·진짜…)은 뺐어요.</p><div class="kk-chips">';
 var w0=R.words[0]?R.words[0][1]:1;R.words.slice(0,30).forEach(function(w,j){H+='<span class="'+(j<3?'t':'')+'" style="font-size:'+(13+Math.round(w[1]/w0*5))+'px">'+esc(w[0])+' <b>'+num(w[1])+'</b></span>'});H+='</div>';
 H+='<h4>사람별 말버릇</h4><p class="kk-note">그 사람이 다른 사람보다 유독 많이 쓰는 말이에요.</p><div class="kk-habit">';
 R.people.slice(0,12).forEach(function(p){H+='<div><b><i style="background:'+colorOf(p.i)+'"></i>'+esc(p.n)+'</b><span>'+(p.habit.length?p.habit.map(function(h){return esc(h[0])+'<em>'+h[1]+'</em>'}).join(''):'<small>아직 데이터가 적어요</small>')+'</span></div>'});H+='</div>';
 if(R.emoji.length){H+='<h4>이모지·미니 이모티콘 TOP</h4><div class="kk-emo">';R.emoji.slice(0,10).forEach(function(e){H+='<span><i>'+esc(e[0])+'</i><b>'+num(e[1])+'</b></span>'});H+='</div>'}
 H+='<h4>ㅋㅋ · ㅎㅎ · ㅠㅠ</h4><div class="kk-lol">';var mk=1;R.people.slice(0,8).forEach(function(p){mk=Math.max(mk,p.kk,p.hh,p.tt)});
 R.people.slice(0,8).forEach(function(p){H+='<div><b>'+esc(p.n)+'</b><span><i class="k" style="width:'+(p.kk/mk*100)+'%"></i><em>ㅋ '+num(p.kk)+'</em></span><span><i class="h" style="width:'+(p.hh/mk*100)+'%"></i><em>ㅎ '+num(p.hh)+'</em></span><span><i class="u" style="width:'+(p.tt/mk*100)+'%"></i><em>ㅠ '+num(p.tt)+'</em></span></div>'});H+='</div>';
 var sw=R.people.filter(function(p){return p.sw>0});
 H+='<h4>욕설 <small>(가려서 보여요)</small></h4>';
 H+=sw.length?'<ul class="kk-sw">'+sw.slice(0,10).map(function(p){return'<li><span>'+esc(p.n)+'</span><b>'+num(p.sw)+'번</b><em>메시지 100개당 '+(p.sw/p.c*100).toFixed(1)+'</em></li>'}).join('')+'</ul>':'<p class="kk-note">욕설이 거의 없는 착한 대화방이에요.</p>';
 return H;
}
function ring(v,c,size){var r=42,C=2*Math.PI*r;return'<svg viewBox="0 0 100 100" width="'+size+'" height="'+size+'"><circle cx="50" cy="50" r="'+r+'" fill="none" stroke="#ECE8FB" stroke-width="10"/><circle cx="50" cy="50" r="'+r+'" fill="none" stroke="'+c+'" stroke-width="10" stroke-linecap="round" stroke-dasharray="'+(C*v/100).toFixed(1)+' '+C.toFixed(1)+'" transform="rotate(-90 50 50)"/><text x="50" y="56" text-anchor="middle" font-size="24" fill="#1E2340" font-weight="600">'+v+'</text></svg>'}
function pSsum(){
 var S=R.ssum, a=R.people[0], b=R.people[1];
 var H='<div class="kk-ss"><div class="kk-ssr">'+ring(S.score,'#6E56D8',120)+'<small>썸·친밀도 지수</small></div><div class="kk-ssl"><span class="kk-fun">재미용</span><b>'+S.label+'</b><p>답장 속도·먼저 연락·대화량 균형, 꾸준함, 밤 대화, 다정한 표현을 섞어 100점으로 매겼어요. 마음을 진짜로 재는 건 아니에요.</p></div></div>';
 var L=Math.round(S.lean*100), who=L>=55?a.n:L<=45?b.n:null;
 H+='<h4>누가 더 좋아할까</h4><div class="kk-gauge"><div class="kk-gl"><span style="color:'+colorOf(a.i)+'">'+esc(a.n)+'</span><span style="color:'+colorOf(b.i)+'">'+esc(b.n)+'</span></div><div class="kk-gt"><i style="left:'+(100-L)+'%"></i><u style="width:'+L+'%;background:'+colorOf(a.i)+'"></u><u style="width:'+(100-L)+'%;background:'+colorOf(b.i)+'"></u></div><p>'+(who?'<b>'+esc(who)+'</b> 쪽이 조금 더 적극적이에요 ('+Math.max(L,100-L)+' : '+Math.min(L,100-L)+')':'두 사람이 거의 <b>반반</b>이에요 ('+L+' : '+(100-L)+')')+'</p><small>먼저 연락 30% · 메시지 비중 25% · 답장 속도 20% · 다정한 표현 15% · 글 길이 10%</small></div>';
 H+='<h4>점수는 이렇게 매겼어요</h4><ul class="kk-parts">';S.parts.forEach(function(p){H+='<li><div><b>'+p.l+'</b><em>'+p.v+'점 · 비중 '+p.w+'%</em></div><span><i style="width:'+p.v+'%"></i></span><small>'+p.how+'</small></li>'});H+='</ul>';
 H+='<h4>둘이 비교</h4><div class="kk-duo">'+duo('메시지',a.c,b.c,num)+duo('먼저 말 건',a.st,b.st,num)+duo('답장 빠르기',a.repMed?1/a.repMed:0,b.repMed?1/b.repMed:0,null,gap(a.repMed),gap(b.repMed))+duo('평균 글 길이',a.avgLen,b.avgLen,function(v){return v.toFixed(1)+'자'})+duo('다정한 표현',a.love+a.hh,b.love+b.hh,num)+duo('밤 메시지',a.night,b.night,num)+'</div>';
 if(R.trend){var T=R.trend;H+='<div class="kk-callout '+(T.ratio>=1.25?'t':T.ratio<=0.75?'c':'s')+'"><b>최근 3개월: '+T.label+'</b><span>하루 '+T.a.perDay.toFixed(1)+'개 (그 전 '+T.b.perDay.toFixed(1)+'개) · 답장 '+gap(T.a.rep)+' (그 전 '+gap(T.b.rep)+')</span></div>'}
 else H+='<p class="kk-note">대화 기간이 4개월보다 짧아 ‘식었나·뜨거워졌나’ 비교는 생략했어요.</p>';
 return H;
}
function duo(l,x,y,f,fx,fy){var s=x+y||1;return'<div><small>'+l+'</small><div class="kk-db"><i style="width:'+(x/s*100)+'%;background:'+colorOf(R.people[0].i)+'"></i><i style="width:'+(y/s*100)+'%;background:'+colorOf(R.people[1].i)+'"></i></div><em><span>'+(fx||f(x))+'</span><span>'+(fy||f(y))+'</span></em></div>'}
function ranks(PP){
 var P=PP||R.people, o=[];
 function best(key,lab,ic,fmt,cond,asc){var c=P.filter(cond||function(p){return p[key]>0});if(!c.length)return;c.sort(function(a,b){return asc?a[key]-b[key]:b[key]-a[key]});o.push({l:lab,ic:ic,p:c[0],v:fmt(c[0]),k:key})}
 best('c','수다왕','💬',function(p){return num(p.c)+'개'});
 if(P.length>2)best('c','잠수왕','🤿',function(p){return num(p.c)+'개'},function(p){return true},true);
 best('night','새벽왕','🌙',function(p){return'0~6시 '+num(p.night)+'개'});
 best('repMed','답장왕','⚡',function(p){return'보통 '+gap(p.repMed)},function(p){return p.repN>=10&&p.repMed!=null},true);
 best('ph','사진왕','📷',function(p){return num(p.ph)+'장'});
 o.push.apply(o,[]);best('emx','이모티콘왕','🥰',function(p){return num(p.emx)+'개'},function(p){p.emx=p.em+p.emo;return p.emx>0});
 best('q','질문왕','❓',function(p){return num(p.q)+'번'});
 best('st','대화 시작왕','🌅',function(p){return num(p.st)+'번'});
 best('avgLen','장문왕','📜',function(p){return'평균 '+p.avgLen.toFixed(1)+'자'},function(p){return p.c>=20});
 best('kk','ㅋㅋ왕','😆',function(p){return num(p.kk)+'번'});
 best('lk','링크왕','🔗',function(p){return num(p.lk)+'개'});
 best('en','마무리왕','👋',function(p){return num(p.en)+'번'});
 return o;
}
function pRank(){
 var H='<div class="kk-ranks">';ranks().forEach(function(r,j){H+='<div class="kk-rk r'+(j%4)+'"><span class="ic">'+r.ic+'</span><small>'+r.l+'</small><b>'+esc(r.p.n)+'</b><em>'+r.v+'</em></div>'});H+='</div>';
 H+='<h4>잠수 멤버 <small>(마지막 30일 동안 0개)</small></h4>';
 H+=R.ghosts.length?'<ul class="kk-gh">'+R.ghosts.slice(0,30).map(function(g){return'<li><span>'+esc(g.n)+'</span><em>'+(g.last?ymd(g.last)+' 마지막 · '+num(g.days)+'일째':'들어온 뒤 한마디도 안 함')+'</em><b>'+num(g.c)+'개</b></li>'}).join('')+'</ul>':'<p class="kk-note">최근 30일 동안 모두 한 번 이상 말했어요.</p>';
 var E=R.events, C=R.evCount;
 H+='<h4>들어오고 나간 기록</h4><div class="kk-evk"><span class="t">들어옴 '+num(C.join+C.invite)+'</span><span class="c">나감 '+num(C.leave)+'</span><span class="s">내보냄 '+num(C.kick)+'</span></div>';
 if(E.length){H+='<ul class="kk-ev">';E.slice(-15).reverse().forEach(function(e){var lab={join:'들어옴',invite:'초대됨',leave:'나감',kick:'내보내짐'}[e.e];H+='<li><em>'+ymd(e.t)+'</em><span class="'+e.e+'">'+lab+'</span><b>'+e.names.map(esc).join(', ')+'</b>'+(e.by?'<small> · '+esc(e.by)+' 초대</small>':'')+'</li>'});H+='</ul>'}
 else H+='<p class="kk-note">이 기간에는 들어오고 나간 기록이 없어요. (PC·휴대폰 내보내기 파일에 있는 것만 보여요)</p>';
 H+='<h4>누가 누구에게 답했나</h4><p class="kk-note">바로 앞에 말한 사람에게 답한 것으로 셌어요 (6시간 안).</p>'+graph();
 return H;
}
function graph(){
 var P=R.people.slice(0,8), n=P.length;if(n<2)return'';
 var pos={}, cx=170, cy=156, rad=100, E=[], mx=1;
 P.forEach(function(p,j){var a=-Math.PI/2+j*2*Math.PI/n;pos[p.i]=[cx+rad*Math.cos(a),cy+rad*Math.sin(a)]});
 for(var k in R.pair){var ab=k.split('>'), a=+ab[0], b=+ab[1];if(!pos[a]||!pos[b])continue;var v=R.pair[k];E.push([a,b,v]);if(v>mx)mx=v}
 var und={};E.forEach(function(e){var key=Math.min(e[0],e[1])+'-'+Math.max(e[0],e[1]);und[key]=(und[key]||0)+e[2]});var umx=1;for(k in und)if(und[k]>umx)umx=und[k];
 var S='<svg viewBox="0 0 340 300" role="img" aria-label="답장 관계 그래프">';
 Object.keys(und).sort(function(x,y){return und[x]-und[y]}).forEach(function(key){var ab=key.split('-'),A=pos[ab[0]],B=pos[ab[1]],v=und[key]/umx;if(v<0.06)return;S+='<line x1="'+A[0].toFixed(1)+'" y1="'+A[1].toFixed(1)+'" x2="'+B[0].toFixed(1)+'" y2="'+B[1].toFixed(1)+'" stroke="rgba(110,86,216,'+(0.15+v*0.55).toFixed(2)+')" stroke-width="'+(1+v*9).toFixed(1)+'" stroke-linecap="round"/>'});
 var cm=P[0].c;P.forEach(function(p){var q=pos[p.i], r=10+14*Math.sqrt(p.c/cm), nmS=Array.from(p.n).slice(0,5).join('');S+='<circle cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="'+r.toFixed(1)+'" fill="'+colorOf(p.i)+'" stroke="#fff" stroke-width="3"/><text x="'+q[0].toFixed(1)+'" y="'+(q[1]<cy-60?q[1]-r-6:q[1]+r+14).toFixed(1)+'" text-anchor="middle" font-size="13" fill="#1E2340">'+esc(nmS)+'</text>'});
 S+='</svg>';
 E.sort(function(x,y){return y[2]-x[2]});
 var L='<ol class="kk-pairs">'+E.slice(0,5).map(function(e){return'<li><b>'+esc(meta.names[e[0]])+'</b><span>→</span><b>'+esc(meta.names[e[1]])+'</b><em>'+num(e[2])+'번</em></li>'}).join('')+'</ol>';
 return'<div class="kk-graph">'+S+'</div>'+L;
}
function bindPane(){
 var s=$('kkSort');if(s){s.value=sortBy;s.onchange=function(){sortBy=s.value;render()}}
 var m=$('kkMore');if(m)m.onclick=function(){showAll=true;render()};
 var c=$('kkCsv');if(c)c.onclick=csv;
}
function csv(){var rows=[['이름'].concat(MET.map(function(m){return m[1]}))];R.people.forEach(function(p){rows.push([p.n,p.c,p.ch,p.avgLen.toFixed(1),p.repMed==null?'':Math.round(p.repMed/1000),p.repAvg==null?'':Math.round(p.repAvg/1000),p.fastR==null?'':Math.round(p.fastR*100),p.st,p.en,Math.round(p.nightR*100),p.ph,p.em,p.emo,p.lk,p.q,p.maxB,p.kk,p.hh,p.tt])});
 rows[0][4]+='(초)';rows[0][5]+='(초)';rows[0][6]+='(%)';rows[0][9]+='(%)';
 var t='\ufeff'+rows.map(function(r){return r.map(function(c){return'"'+String(c).replace(/"/g,'""')+'"'}).join(',')}).join('\n');dl(new Blob([t],{type:'text/csv'}),'카톡분석_사람별.csv')}
function dl(blob,name){var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500)}

/* ── 공유 카드 (canvas, 통계만, 이름 가리기 기본) ── */
var cardBlob=null;
function rr(x,X,Y,w,h,r){x.beginPath();x.moveTo(X+r,Y);x.arcTo(X+w,Y,X+w,Y+h,r);x.arcTo(X+w,Y+h,X,Y+h,r);x.arcTo(X,Y+h,X,Y,r);x.arcTo(X,Y,X+w,Y,r);x.closePath()}
function fit(x,t,w){var s=t;while(x.measureText(s).width>w&&s.length>1)s=s.slice(0,-1);return s===t?t:s+'…'}
function drawCard(){
 var cv=$('kkCv');if(!cv||!R||!R.total)return;
 var W=1080,Hh=cardRatio==='story'?1920:1080, x=cv.getContext('2d'), F='"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif', st=cardRatio==='story';
 cv.width=W;cv.height=Hh;
 var g=x.createLinearGradient(0,0,W,Hh);g.addColorStop(0,'#5B45C9');g.addColorStop(0.55,'#6E70E0');g.addColorStop(1,'#3E9BD8');x.fillStyle=g;x.fillRect(0,0,W,Hh);
 x.fillStyle='rgba(255,255,255,.08)';x.beginPath();x.arc(W-120,160,260,0,7);x.fill();x.beginPath();x.arc(120,Hh-140,220,0,7);x.fill();
 var M=maskOn, P=R.people, y=st?190:96;
 x.fillStyle='#fff';x.textAlign='left';x.font='400 34px '+F;x.globalAlpha=.85;x.fillText('카톡 대화 분석',80,y);x.globalAlpha=1;
 y+=st?92:74;x.font='500 '+(st?78:62)+'px '+F;
 x.fillText(R.ssum?fit(x,(M?mask(P[0].n):P[0].n)+' · '+(M?mask(P[1].n):P[1].n),W-160):'우리 단톡방 결산',80,y);
 y+=st?60:50;x.font='400 32px '+F;x.globalAlpha=.85;x.fillText(ymd(R.first)+' ~ '+ymd(R.last)+' · '+num(R.spanD)+'일',80,y);x.globalAlpha=1;
 // 큰 카드
 var cy=y+(st?60:40), ch=st?1300:690;rr(x,60,cy,W-120,ch,48);x.fillStyle='#fff';x.fill();
 x.fillStyle='#1E2340';
 if(R.ssum){
  var S=R.ssum, cx=W/2, ry=cy+(st?260:200), rad=st?170:130;
  x.lineWidth=st?34:28;x.strokeStyle='#ECE8FB';x.beginPath();x.arc(cx,ry,rad,0,7);x.stroke();
  x.strokeStyle='#6E56D8';x.lineCap='round';x.beginPath();x.arc(cx,ry,rad,-Math.PI/2,-Math.PI/2+2*Math.PI*S.score/100);x.stroke();
  x.textAlign='center';x.fillStyle='#1E2340';x.font='500 '+(st?120:96)+'px '+F;x.fillText(S.score,cx,ry+(st?40:32));
  x.font='400 30px '+F;x.fillStyle='#596081';x.fillText('썸·친밀도 지수 (재미용)',cx,ry+rad+(st?80:64));
  x.font='600 '+(st?54:44)+'px '+F;x.fillStyle='#4B36A8';x.fillText(S.label,cx,ry+rad+(st?150:120));
  if(st){var gy=ry+rad+230, L=S.lean;x.font='400 30px '+F;x.fillStyle='#596081';x.fillText('누가 더 적극적일까',cx,gy);
   rr(x,120,gy+30,W-240,36,18);x.fillStyle='#F08FA6';x.fill();x.save();rr(x,120,gy+30,(W-240)*L,36,18);x.clip();x.fillStyle='#6E56D8';x.fillRect(120,gy+30,W-240,36);x.restore();
   x.font='400 30px '+F;x.textAlign='left';x.fillStyle='#4B36A8';x.fillText((M?mask(P[0].n):P[0].n)+' '+Math.round(L*100),120,gy+110);x.textAlign='right';x.fillStyle='#B83A5A';x.fillText(Math.round(100-L*100)+' '+(M?mask(P[1].n):P[1].n),W-120,gy+110)}
  var rows=[['메시지',num(R.total)+'개'],['답장 중앙값',gap(P[0].repMed)+' · '+gap(P[1].repMed)],['먼저 연락',num(P[0].st)+' : '+num(P[1].st)]];
  var by=cy+ch-(st?330:170);statRow(x,rows,by,F,st);
 }else{
  var rk=ranks().slice(0,st?6:3), yy=cy+(st?90:70);x.textAlign='left';
  rk.forEach(function(r,j){var top=yy+j*(st?150:130);rr(x,100,top-62,W-200,st?120:104,28);x.fillStyle=['#F1EDFD','#E4F6F3','#FDEBEF','#E8F2FD'][j%4];x.fill();
   x.fillStyle='#596081';x.font='400 30px '+F;x.fillText(r.ic+'  '+r.l,140,top);x.fillStyle='#1E2340';x.font='600 42px '+F;x.textAlign='right';x.fillText(fit(x,M?mask(r.p.n):r.p.n,420),W-140,top+(st?6:0));x.textAlign='left';
   x.font='400 26px '+F;x.fillStyle='#596081';x.fillText(r.v,140,top+40)});
  statRow(x,[['총 메시지',num(R.total)],['참여자',R.people.length+'명'],['대화한 날',num(R.activeDays)+'일']],cy+ch-(st?200:150),F,st);
 }
 var dare=R.ssum?'우리 썸 지수 '+R.ssum.score+'점 — 너희는 몇 점?':'우리 방 수다왕은 '+(M?mask(P[0].n):P[0].n)+' — 너희 방은 몇 등?';
 x.textAlign='center';x.fillStyle='#fff';x.font='600 '+(st?44:34)+'px '+F;x.fillText(fit(x,dare,W-120),W/2,Hh-(st?118:64));
 x.fillStyle='rgba(255,255,255,.88)';x.font='400 '+(st?30:26)+'px '+F;x.fillText('honglife.co.kr/life/kakao-chat-analysis.html',W/2,Hh-(st?62:24));
 cv.toBlob(function(b){cardBlob=b;var im=$('kkPrev');if(im.src)URL.revokeObjectURL(im.src);im.src=URL.createObjectURL(b)},'image/png');
}
function statRow(x,rows,y,F,st){var w=(1080-200)/rows.length;rows.forEach(function(r,j){var cx=100+w*j+w/2;x.textAlign='center';x.fillStyle='#596081';x.font='400 28px '+F;x.fillText(r[0],cx,y);x.fillStyle='#1E2340';x.font='600 '+(st?46:40)+'px '+F;x.fillText(fit(x,r[1],w-20),cx,y+(st?62:54))})}

/* ── 이벤트 ── */
$('kkUp').onclick=function(){$('kkFile').click()};
$('kkPasteGo').onclick=function(){var t=$('kkPasteT').value;if(busy)return;if(t.replace(/\s/g,'').length<20){msg('붙여 넣은 대화가 너무 짧아요. 날짜·시각이 찍힌 줄까지 함께 붙여 주세요.',true);return}start([t],'붙여 넣은 대화')};
$('kkFile').onchange=function(e){onFiles(e.target.files)};
var dz=$('kkDrop');
['dragenter','dragover'].forEach(function(v){dz.addEventListener(v,function(e){e.preventDefault();dz.classList.add('over')})});
['dragleave','drop'].forEach(function(v){dz.addEventListener(v,function(e){e.preventDefault();dz.classList.remove('over')})});
dz.addEventListener('drop',function(e){var f=e.dataTransfer&&e.dataTransfer.files;if(f&&f.length)onFiles(f)});
Array.prototype.forEach.call(document.querySelectorAll('[data-demo]'),function(b){b.onclick=function(){var g=b.getAttribute('data-demo')==='group';var Y=new Date().getFullYear();start([K.demo(g?'group':'1on1',g?6500:4500,'ios',g?11:5,g?new Date(Y-1,9,1,9).getTime():new Date(Y,0,1,9).getTime())],'예시')}});
Array.prototype.forEach.call(document.querySelectorAll('#kkHowTabs button'),function(b){b.onclick=function(){var v=b.getAttribute('data-v');segSet('kkHowTabs',v);Array.prototype.forEach.call(document.querySelectorAll('.kk-hl'),function(o){o.hidden=o.getAttribute('data-v')!==v})}});
$('kkRange').onclick=function(e){var b=e.target.closest('button');if(!b)return;range=b.getAttribute('data-v');segSet('kkRange',range);$('kkCustom').hidden=range!=='cu';analyze()};
$('kkFrom').onchange=$('kkTo').onchange=function(){range='cu';analyze()};
$('kkPeople').onclick=function(e){var b=e.target.closest('button');if(!b)return;var v=b.getAttribute('data-p'), bs=$('kkPeople').querySelectorAll('button');
 if(v==='all'){pick=null}else{pick=pick||[];var i=+v, k=pick.indexOf(i);if(k>=0)pick.splice(k,1);else pick.push(i);if(!pick.length)pick=null}
 Array.prototype.forEach.call(bs,function(x){var p=x.getAttribute('data-p');x.setAttribute('aria-pressed',String(p==='all'?!pick:!!(pick&&pick.indexOf(+p)>=0)))});showAll=false;analyze()};
$('kkTabs').onclick=function(e){var b=e.target.closest('button');if(!b)return;tab=b.getAttribute('data-t');render()};
$('kkRatio').onclick=function(e){var b=e.target.closest('button');if(!b)return;cardRatio=b.getAttribute('data-v');segSet('kkRatio',cardRatio);drawCard()};
$('kkMask').onchange=function(){maskOn=this.checked;drawCard()};
$('kkSave').onclick=function(){if(cardBlob)dl(cardBlob,'카톡분석_'+(cardRatio==='story'?'스토리':'정사각')+'.png')};
$('kkShare').onclick=function(){var b=this;if(!cardBlob)return;var f=new File([cardBlob],'카톡분석.png',{type:'image/png'});
 if(navigator.canShare&&navigator.canShare({files:[f]}))navigator.share({files:[f],title:'카톡 대화 분석'}).catch(function(){});else{dl(cardBlob,'카톡분석.png');toast(b,'이미지로 저장했어요')}};
$('kkPrint').onclick=function(){var keep=tab;document.body.classList.add('kk-printing');var all=[pSum(),pPpl(),pFlow(),pWord(),R.ssum?pSsum():pRank()];$('kkPanes').innerHTML=all.map(function(h){return'<div class="kk-pane">'+h+'</div>'}).join('');setTimeout(function(){window.print();document.body.classList.remove('kk-printing');tab=keep;render()},80)};
$('kkLink').onclick=function(){var b=this,t=location.origin+location.pathname;var f=function(){var ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');toast(b,'복사했어요')}catch(e){}ta.remove()};if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(function(){toast(b,'복사했어요')},f);else f()};
$('kkAgain').onclick=function(){$('kkRes').hidden=true;$('kkStart').hidden=false;$('kkFile').value='';steps(2);meta=null;R=null;try{$('kk').scrollIntoView({block:'start'})}catch(e){}};
steps(1);

/* ── 올해 결산 (데이터 마지막 해 기준, 단톡방은 '우리 단톡방', 1:1은 '우리 둘') ── */
var WR=null, wRatio='story', wMask=true, wBlob=null, WURL='honglife.co.kr/life/kakao-chat-analysis.html';
function loadWrap(){WR=null;$('kkWrapBtn').hidden=true;$('kkWrap').hidden=true;run('wrap',{},function(d){WR=d.W;if(!WR||!WR.R||WR.R.total<20)return;
 var one=!!WR.R.ssum;$('kkWrapT').textContent=(one?'우리 둘 ':'우리 단톡방 ')+WR.year+' 결산';
 $('kkWrapS').textContent=one?'주고받은 메시지·가장 많이 대화한 달·썸 지수 변화':'올해 메시지·뜨거웠던 달·수다왕·새벽왕·잠수왕';$('kkWrapBtn').hidden=false})}
function wn(n){return wMask?mask(n):n}
function wBadges(){var P=WR.R.people, all=ranks(P), want=WR.R.ssum?['대화 시작왕','답장왕','새벽왕','사진왕']:['수다왕','새벽왕','잠수왕','답장왕','사진왕','대화 시작왕','ㅋㅋ왕','이모티콘왕'], o=[];
 want.forEach(function(l){all.forEach(function(r){if(r.l===l&&o.length<6)o.push(r)})});return o}
function wDay(k){return(Math.floor(k/100)%100)+'.'+(k%100)+' ('+WD[new Date(Math.floor(k/10000),Math.floor(k/100)%100-1,k%100).getDay()]+')'}
function wGrow(){if(!WR.prevFull||!WR.prev)return'';var r=Math.round((WR.R.total/WR.prev-1)*100);return(r>=0?'작년보다 +':'작년보다 ')+r+'%'}
function renderWrap(){
 var R2=WR.R, one=!!R2.ssum, P=R2.people, H='';
 $('kkWrapH').innerHTML=esc((one?'우리 둘 ':'우리 단톡방 ')+WR.year+' 결산')+'<small>'+ymd(R2.first)+' ~ '+ymd(R2.last)+'</small>';
 H+='<div class="kk-wk">'+kpi(one?'주고받은 메시지':'올해 메시지',num(R2.total)+'개',wGrow()||('대화한 날 '+num(R2.activeDays)+'일'))+
  kpi(one?'가장 많이 대화한 달':'가장 뜨거웠던 달',WR.hotMonth?WR.hotMonth.m+'월':'-',WR.hotMonth?num(WR.hotMonth.c)+'개':'')+
  kpi('가장 뜨거웠던 날',WR.hotDay?wDay(WR.hotDay.d):'-',WR.hotDay?num(WR.hotDay.c)+'개':'')+
  kpi(one?'밤(0~6시) 대화':'참여자',one?num(WR.night)+'개':P.length+'명',one?pct(WR.night/Math.max(1,R2.total)):'올해 말한 사람')+'</div>';
 if(one){var a=P[0],b=P[1];H+='<h4>누가 더 많이 보냈나</h4>'+'<div class="kk-wduo">'+duo('메시지',a.c,b.c,num)+'</div>';
  H+='<h4>썸 지수 변화 <small>(분기마다, 재미용)</small></h4><div class="kk-wq">'+WR.q.map(function(v,i){return'<div><i style="height:'+(v==null?4:Math.max(8,v))+'%" class="'+(v==null?'n':'')+'"></i><b>'+(v==null?'-':v)+'</b><small>'+(i+1)+'분기</small></div>'}).join('')+'</div>';
  var qs=WR.q.filter(function(v){return v!=null});if(qs.length>1){var d=qs[qs.length-1]-qs[0];H+='<p class="kk-note">'+(d>=5?'처음보다 '+d+'점 올랐어요. 점점 가까워졌어요.':d<=-5?'처음보다 '+(-d)+'점 내려갔어요. 대화가 조금 뜸해졌어요.':'한 해 내내 비슷한 온도였어요.')+'</p>'}}
 else{var T=R2.total;H+='<h4>올해 수다 순위</h4><ol class="kk-wr">'+P.slice(0,5).map(function(p,j){return'<li><em>'+(j+1)+'</em><span>'+esc(wn(p.n))+'</span><i><s style="width:'+(p.c/P[0].c*100).toFixed(1)+'%;background:'+colorOf(p.i)+'"></s></i><b>'+num(p.c)+'</b></li>'}).join('')+'</ol>'}
 H+='<h4>올해의 배지</h4><div class="kk-ranks">'+wBadges().map(function(r,j){return'<div class="kk-rk r'+(j%4)+'"><span class="ic">'+r.ic+'</span><small>'+r.l+'</small><b>'+esc(wn(r.p.n))+'</b><em>'+r.v+'</em></div>'}).join('')+'</div>';
 $('kkWrapBody').innerHTML=H;drawWrap();
}
function drawWrap(){
 var cv=$('kkWCv');if(!WR)return;var st=wRatio==='story',W=1080,Hh=st?1920:1080,x=cv.getContext('2d'),F='"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif',R2=WR.R,one=!!R2.ssum,P=R2.people;
 cv.width=W;cv.height=Hh;
 var g=x.createLinearGradient(0,0,W,Hh);g.addColorStop(0,'#4F3FBF');g.addColorStop(0.5,'#6668DC');g.addColorStop(1,'#3B93D2');x.fillStyle=g;x.fillRect(0,0,W,Hh);
 x.fillStyle='rgba(255,255,255,.07)';[[W-110,150,250],[130,Hh-150,210],[W*.55,Hh*.42,120]].forEach(function(c){x.beginPath();x.arc(c[0],c[1],c[2],0,7);x.fill()});
 x.fillStyle='rgba(255,255,255,.5)';for(var i=0;i<26;i++){var sx=(i*197)%W,sy=(i*331)%(st?300:150)+30;x.beginPath();x.arc(sx,sy,i%3?2.5:4,0,7);x.fill()}
 var y=st?190:92;x.textAlign='left';x.fillStyle='rgba(255,255,255,.85)';x.font='400 '+(st?34:28)+'px '+F;x.fillText('홍라이프 · 카톡 대화 분석',80,y);
 y+=st?96:66;x.fillStyle='#fff';x.font='500 '+(st?84:60)+'px '+F;x.fillText(fit(x,(one?'우리 둘 ':'우리 단톡방 ')+WR.year+' 결산',W-160),80,y);
 y+=st?58:44;x.font='400 '+(st?32:26)+'px '+F;x.fillStyle='rgba(255,255,255,.85)';x.fillText(ymd(R2.first)+' ~ '+ymd(R2.last)+(one?'':' · '+P.length+'명'),80,y);
 var cy=y+(st?50:30), ch=st?1300:740;rr(x,60,cy,W-120,ch,48);x.fillStyle='#fff';x.fill();
 // 큰 숫자
 var yy=cy+(st?86:62);x.textAlign='center';x.fillStyle='#596081';x.font='400 '+(st?32:26)+'px '+F;x.fillText(one?'올해 주고받은 메시지':'올해 우리 방 메시지',W/2,yy);
 yy+=st?118:82;x.fillStyle='#1E2340';x.font='500 '+(st?118:84)+'px '+F;x.fillText(num(R2.total)+'개',W/2,yy);
 var gr=wGrow();if(gr&&st){x.font='400 30px '+F;var tw=x.measureText(gr).width;rr(x,W/2-tw/2-26,yy+28,tw+52,54,27);x.fillStyle='#E4F6F3';x.fill();x.fillStyle='#137A72';x.fillText(gr,W/2,yy+66)}
 // 달·날
 yy+=st?(gr?120:70):36;var bw=(W-200-24)/2,bh=st?150:118;
 [[one?'가장 많이 대화한 달':'가장 뜨거웠던 달',WR.hotMonth?WR.hotMonth.m+'월':'-',WR.hotMonth?num(WR.hotMonth.c)+'개':''],['가장 뜨거웠던 날',WR.hotDay?wDay(WR.hotDay.d):'-',WR.hotDay?num(WR.hotDay.c)+'개':'']].forEach(function(b,j){var bx=100+j*(bw+24);rr(x,bx,yy,bw,bh,28);x.fillStyle=j?'#E8F2FD':'#F1EDFD';x.fill();
  x.fillStyle='#596081';x.font='400 '+(st?28:24)+'px '+F;x.fillText(b[0],bx+bw/2,yy+(st?44:36));x.fillStyle='#1E2340';x.font='600 '+(st?46:38)+'px '+F;x.fillText(fit(x,b[1]+'  '+b[2],bw-30),bx+bw/2,yy+(st?106:86))});
 yy+=bh+(st?40:24);
 if(one&&st){// 썸 지수 분기 막대
  x.fillStyle='#596081';x.font='400 28px '+F;x.fillText('썸 지수 변화 (분기마다)',W/2,yy+20);var qx=150,qw=(W-300)/4,qh=200,base=yy+60+qh;
  WR.q.forEach(function(v,i){var h=v==null?6:qh*v/100,cx=qx+qw*i+qw/2;rr(x,cx-44,base-h,88,h,16);x.fillStyle=v==null?'#E2E5F3':['#B9AEF0','#9C8DEA','#7F6CE2','#6E56D8'][i];x.fill();
   x.fillStyle='#1E2340';x.font='600 38px '+F;x.fillText(v==null?'-':v,cx,base-h-16);x.fillStyle='#596081';x.font='400 26px '+F;x.fillText((i+1)+'분기',cx,base+38)});
  yy=base+80;
 }
 var bd=wBadges().slice(0,one?4:6),cw=(W-200-24)/2,rh=st?150:112;
 bd.forEach(function(r,j){var bx=100+(j%2)*(cw+24),by=yy+Math.floor(j/2)*(rh+(st?18:14));rr(x,bx,by,cw,rh,26);x.fillStyle=['#F1EDFD','#E4F6F3','#FDEBEF','#E8F2FD'][j%4];x.fill();
  x.textAlign='left';x.fillStyle='#596081';x.font='400 '+(st?28:23)+'px '+F;x.fillText(r.ic+' '+r.l,bx+26,by+(st?44:36));
  x.fillStyle='#1E2340';x.font='600 '+(st?42:34)+'px '+F;x.fillText(fit(x,wn(r.p.n),cw-52),bx+26,by+(st?96:76));
  x.fillStyle='#596081';x.font='400 '+(st?24:20)+'px '+F;x.fillText(fit(x,r.v,cw-52),bx+26,by+(st?132:104))});
 var by2=yy+Math.ceil(bd.length/2)*(rh+18)+(st?30:0), cend=cy+ch-40;
 if(st&&cend-by2>140){// 달마다 메시지 막대 (1~12월)
  var mc=new Array(12).fill(0);R2.months.forEach(function(m){if(Math.floor(m.m/100)===WR.year)mc[m.m%100-1]=m.all});var mx=Math.max.apply(null,mc)||1;
  x.textAlign='center';x.fillStyle='#596081';x.font='400 28px '+F;x.fillText('달마다 메시지',W/2,by2+24);
  var bx0=110,bwd=(W-220)/12,bh2=Math.min(170,cend-by2-90),base2=by2+50+bh2;
  mc.forEach(function(v,i){var h=v?Math.max(6,bh2*v/mx):4,cx=bx0+bwd*i+bwd/2;rr(x,cx-bwd*0.32,base2-h,bwd*0.64,h,8);x.fillStyle=WR.hotMonth&&i+1===WR.hotMonth.m?'#6E56D8':v?'#C9C0F3':'#E7E9F5';x.fill();
   x.fillStyle=WR.hotMonth&&i+1===WR.hotMonth.m?'#4B36A8':'#8A90AE';x.font='400 22px '+F;x.fillText((i+1)+'',cx,base2+30)});
 }
 x.textAlign='center';
 var dare=one?'너희 둘 썸 지수는 몇 점?':'너희 방 수다왕은 누구야?';
 x.fillStyle='#fff';x.font='600 '+(st?46:34)+'px '+F;x.fillText(dare,W/2,Hh-(st?150:66));
 x.fillStyle='rgba(255,255,255,.9)';x.font='400 '+(st?30:24)+'px '+F;x.fillText((one?'우리 둘 결산 만들기 → ':'우리 방 순위 확인하기 → ')+(st?'':WURL),W/2,Hh-(st?96:28));
 if(st){x.fillText(WURL,W/2,Hh-52)}
 cv.toBlob(function(b){wBlob=b;var im=$('kkWPrev');if(im._u)URL.revokeObjectURL(im._u);im._u=URL.createObjectURL(b);im.src=im._u},'image/png');
}
function wText(){var R2=WR.R,one=!!R2.ssum,L=[];L.push('🎉 '+(one?'우리 둘 ':'우리 단톡방 ')+WR.year+' 결산');
 L.push((one?'주고받은 메시지 ':'올해 메시지 ')+num(R2.total)+'개'+(WR.hotMonth?' · 가장 뜨거웠던 달 '+WR.hotMonth.m+'월':''));
 wBadges().forEach(function(r){L.push(r.ic+' '+r.l+' '+wn(r.p.n)+' ('+r.v+')')});
 L.push('');L.push(one?'너희 둘도 해 봐 → https://'+WURL:'내 순위도 확인해 봐 → https://'+WURL);return L.join('\n')}
$('kkWrapBtn').onclick=function(){var w=$('kkWrap');w.hidden=!w.hidden;if(!w.hidden){renderWrap();try{w.scrollIntoView({behavior:'smooth',block:'start'})}catch(e){}}};
$('kkWrapX').onclick=function(){$('kkWrap').hidden=true};
$('kkWRatio').onclick=function(e){var b=e.target.closest('button');if(!b)return;wRatio=b.getAttribute('data-v');segSet('kkWRatio',wRatio);drawWrap()};
$('kkWName').onclick=function(e){var b=e.target.closest('button');if(!b)return;wMask=b.getAttribute('data-v')==='mask';segSet('kkWName',b.getAttribute('data-v'));renderWrap()};
$('kkWSave').onclick=function(){if(wBlob)dl(wBlob,'카톡결산_'+WR.year+'_'+(wRatio==='story'?'스토리':'정사각')+'.png')};
$('kkWShare').onclick=function(){var b=this;if(!wBlob)return;var f=new File([wBlob],'카톡결산_'+WR.year+'.png',{type:'image/png'}),t=wText();
 if(navigator.canShare&&navigator.canShare({files:[f]}))navigator.share({files:[f],text:t,title:WR.year+' 결산'}).catch(function(){});else{dl(wBlob,'카톡결산_'+WR.year+'.png');toast(b,'이미지로 저장했어요')}};
$('kkWCopy').onclick=function(){var b=this,t=wText();var f=function(){var ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');toast(b,'복사했어요')}catch(e){}ta.remove()};if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(function(){toast(b,'복사했어요')},f);else f()};
})();
