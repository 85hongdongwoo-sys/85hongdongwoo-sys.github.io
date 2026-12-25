#!/usr/bin/env python3
"""워드 ↔ 한글 변환 (한 페이지에서 DOCX→HWP/HWPX, HWP/HWPX→DOCX) — 2026-12-15.
gen_hwp_tools.py 의 page() 틀을 그대로 쓰고, 변환 핵심은 build/hwp/word_hwp_core.js (rhwp 엔진 위에서 글·글자 모양·정렬·표·그림).
사용: python3 build/hwp/gen_word_hwp.py → overlay/pdf/word-hwp.html"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_hwp_tools as G
G.DATE = '2026-12-15'
CORE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'word_hwp_core.js'), encoding='utf-8').read()

TOOL_HTML = '''<style>.ex{background:#f5f8ff;border:1px solid #dbe4ff;border-radius:14px;padding:12px 14px;margin:10px 0}.ex b{color:#14286A}.ex ul{margin:6px 0 0;padding-left:1.2em}#tool .row{display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}#tool .f{margin:10px 0}#tool .f label{display:flex;gap:8px;align-items:flex-start;word-break:keep-all}</style>
<section class="card tool" id="tool">
<div class="drop" id="drop"><b>워드(.docx) 또는 한글(.hwp·.hwpx) 파일을 놓거나 눌러서 고르세요</b><span>워드는 한글로, 한글은 워드로 알아서 바꿔요 · 여러 개 한 번에</span></div>
<ul class="files" id="list"></ul>
<div id="opt" hidden>
<div class="f" id="fmtRow"><b>워드 → 한글 저장 형식</b>
 <div class="row" role="group" aria-label="한글 저장 형식"><button type="button" class="hk-chip" data-fmt="hwp" aria-pressed="true">HWP (모든 버전)</button> <button type="button" class="hk-chip" data-fmt="hwpx" aria-pressed="false">HWPX (한글 2014 이후)</button></div></div>
<div class="f"><label><input type="checkbox" id="keepStyle" checked> 글자 모양 살리기 (굵게·기울임·밑줄·크기·색·정렬)</label></div>
<div class="btns"><button class="btn dl hk-big" id="go" type="button" disabled>바꾸기</button></div>
<div class="prog" id="pb" hidden><i></i></div><p class="note" id="st" aria-live="polite"></p>
<h3 id="pvh" hidden>미리보기</h3><div class="preview" id="pv" hidden></div>
</div>
</section>'''

TOOL_JS = '<script>\n' + CORE + r'''
(function(){var $=HL.$;var items=[],running=false,FMT='hwp';
function kind(n){n=n.toLowerCase();return /\.docx$/.test(n)?'docx':/\.(hwp|hwpx)$/.test(n)?'hwp':/\.doc$/.test(n)?'doc':''}
function target(it){return it.kind==='docx'?FMT:'docx'}
function draw(){var ul=$('#list');ul.innerHTML='';items.forEach(function(it,i){var li=HL.el('li');li.appendChild(HL.el('span',{'class':'nm',text:(i+1)+'. '+it.name}));
  li.appendChild(HL.el('span',{'class':'sz',text:(it.kind==='docx'?'워드 → 한글 · ':it.kind==='hwp'?'한글 → 워드 · ':'')+HL.bytes(it.size)}));
  li.appendChild(HL.el('span',{'class':'stt'+(it.out?' ok':it.err?' bad':''),text:it.err||it.state||''}));
  if(it.out){var b=HL.el('button',{type:'button',text:'받기'});b.onclick=function(){HL.download(new Blob([it.out],{type:HLK.mime[it.to]}),HL.baseName(it.name)+'.'+it.to)};li.appendChild(b)}
  if(!running){var x=HL.el('button',{type:'button',text:'빼기'});x.onclick=function(){items.splice(i,1);draw()};li.appendChild(x)}ul.appendChild(li)});
  $('#opt').hidden=!items.length;$('#fmtRow').hidden=!items.some(function(it){return it.kind==='docx'});$('#go').disabled=running||!items.some(function(it){return it.kind==='docx'||it.kind==='hwp'})}
function add(fs){for(var f of fs){var it={name:f.name,size:f.size,file:f,kind:kind(f.name)};if(it.kind==='doc')it.err='예전 워드(.doc)는 워드에서 .docx로 저장한 뒤 넣어 주세요';else if(!it.kind)it.err='.docx · .hwp · .hwpx 파일만 돼요';else it.state='준비됨';items.push(it)}draw()}
HL.dropzone($('#drop'),{multiple:true,accept:'.docx,.hwp,.hwpx',onFiles:add});
document.querySelectorAll('[data-fmt]').forEach(function(b){b.onclick=function(){FMT=b.dataset.fmt;document.querySelectorAll('[data-fmt]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')})}});
function prog(a,b,msg){$('#pb').hidden=false;$('#pb i').style.width=(b?Math.round(a/b*100):30)+'%';if(msg)$('#st').textContent=msg}
function summary(st){var a=[];if(st.p)a.push('문단 '+st.p);if(st.t)a.push('표 '+st.t);if(st.i)a.push('그림 '+st.i);return a.join(' · ')}
$('#go').onclick=HL.run($('#go'),async function(){running=true;draw();var ok=[],style=$('#keepStyle').checked,pvDone=false;
 try{for(var it of items){if(it.kind!=='docx'&&it.kind!=='hwp')continue;it.out=null;it.err='';it.state='바꾸는 중…';draw();await new Promise(function(r){setTimeout(r,0)});
   try{if(it.kind==='docx'){var bl=await WH.readDocx(it.file);var r=await WH.toHwp(bl,{fmt:FMT,style:style,onProgress:function(a,b){prog(a,b,'문서 엔진 받는 중… (처음 한 번만, 약 4MB)')}});it.out=r.bytes;it.to=FMT;it.state='완료 · '+r.pages+'쪽 · '+summary(r.stat)+(r.stat.skip?' · 못 옮긴 것 '+r.stat.skip:'');
       if(!pvDone){try{var h=await HLHWP.open(new File([r.bytes],'p.'+FMT));$('#pv').innerHTML=h.svg(0);if(h.free)h.free();$('#pv').hidden=$('#pvh').hidden=false;$('#pvh').textContent='미리보기 — '+HL.baseName(it.name)+'.'+FMT+' 첫 쪽';pvDone=true}catch(e){}}}
     else{var rd=await WH.readHwp(it.file,{style:style,onProgress:function(a,b){prog(a,b,'문서 엔진 받는 중… (처음 한 번만, 약 4MB)')}});
       if(!pvDone&&rd.h&&rd.h.svg){try{$('#pv').innerHTML=rd.h.svg(0);$('#pv').hidden=$('#pvh').hidden=false;$('#pvh').textContent='원본 미리보기 — '+it.name+' 첫 쪽';pvDone=true}catch(e){}}
       var d=await WH.toDocx(rd.blocks,{style:style,title:HL.baseName(it.name)});if(rd.h&&rd.h.free)rd.h.free();it.out=d.bytes;it.to='docx';it.state='완료 · '+summary(d.stat)}
     ok.push(it)}catch(e){it.err=String(e&&e.message||e).slice(0,120);it.state=''}$('#pb').hidden=true;draw()}}
 finally{running=false;$('#pb').hidden=true;draw()}
 $('#st').textContent=ok.length?ok.length+'개 파일을 바꿨어요. 받은 파일을 한 번 열어 확인해 주세요.':'바꾼 파일이 없어요.';if(!ok.length)return;
 if(ok.length===1){var o=ok[0];HL.download(new Blob([o.out],{type:HLK.mime[o.to]}),HL.baseName(o.name)+'.'+o.to);return}
 await HL.need('jszip');var z=new JSZip(),used={};ok.forEach(function(it){var n=HL.baseName(it.name)+'.'+it.to;while(used[n])n=n.replace(/(\.\w+)$/,'_1$1');used[n]=1;z.file(n,it.out)});
 HL.download(await z.generateAsync({type:'blob'}),'워드한글변환_'+HL.stamp()+'.zip')},'바꾸는 중…');
})();
</script>'''

P = dict(slug='word-hwp', name='워드 한글 변환 (DOCX HWP 서로 바꾸기, 표·그림까지)',
  h1='워드 ↔ <b>한글 변환</b>', lead='워드(.docx)를 넣으면 한글(.hwp·.hwpx)로, 한글을 넣으면 워드로 바꿔요. 글자 모양·표·그림까지 옮기고, 한컴오피스나 MS 워드가 없어도 돼요.',
  desc='워드(.docx)를 한글(.hwp·.hwpx)로, 한글 파일을 워드(.docx)로 한 페이지에서 바꿔요. 굵게·기울임·글자 크기·색·정렬, 표, 그림까지 옮기고 여러 파일은 ZIP으로 받아요. 설치·회원가입 없이 이 기기 안에서만 변환해요.',
  tool=(TOOL_HTML, TOOL_JS),
  warn='<b>바꾼 파일은 꼭 한 번 열어 확인하세요.</b> 글·글자 모양·표·그림은 옮기지만, 글꼴 이름·줄 간격·머리말·꼬리말·각주·도형·차트 같은 꾸밈은 옮기지 않아서 쪽 나눔이 원본과 달라질 수 있어요.',
  body=[
    ('한 페이지에서 양쪽으로 바꿔요', '<p>파일 이름 끝(확장자)을 보고 방향을 알아서 정해요. <b>.docx</b>를 넣으면 한글 파일로, <b>.hwp·.hwpx</b>를 넣으면 워드 파일로 바꿔요. 워드와 한글 파일을 섞어서 한꺼번에 넣어도 파일마다 맞는 쪽으로 바꾸고, 두 개 이상이면 ZIP 하나로 묶어 줘요.</p>'
      '<p>워드를 한글로 바꿀 때는 저장 형식을 고를 수 있어요. <b>HWP</b>는 한글 97 이후 거의 모든 버전에서 열리고, <b>HWPX</b>는 한글 2014 이후 버전에서 열리는 새 형식이에요. 받는 곳에서 따로 정하지 않았다면 HWP가 가장 무난해요.</p>'),
    ('무엇이 옮겨지나요', '<table class="tbl"><thead><tr><th>원본에 있는 것</th><th>바꾼 파일에서</th></tr></thead><tbody>'
      '<tr><td>글, 문단</td><td>그대로</td></tr>'
      '<tr><td>굵게·기울임·밑줄</td><td>그대로 (‘글자 모양 살리기’를 켰을 때)</td></tr>'
      '<tr><td>글자 크기·글자 색</td><td>그대로</td></tr>'
      '<tr><td>가운데·오른쪽 정렬</td><td>그대로</td></tr>'
      '<tr><td>표</td><td>표로 옮기고 칸 글자를 넣어요. 첫 줄은 굵게. 합친 칸은 첫 칸에 글이 들어가고 나머지 칸은 비어요</td></tr>'
      '<tr><td>그림 (PNG·JPG·GIF·BMP)</td><td>원래 크기에 가깝게 문단 사이에 넣어요. 쪽 너비보다 크면 줄여요</td></tr>'
      '<tr><td>글꼴 이름</td><td>한글은 함초롬바탕, 워드는 맑은 고딕 같은 기본 글꼴로</td></tr>'
      '<tr><td>머리말·꼬리말·각주·쪽 번호</td><td>빠져요</td></tr>'
      '<tr><td>도형·글상자·차트·수식</td><td>빠져요</td></tr>'
      '</tbody></table>'
      '<p>그래서 계약서·보고서·가정통신문처럼 <b>글과 표, 사진 위주의 문서</b>는 잘 옮겨지고, 디자인이 화려한 홍보물이나 양식이 촘촘한 서식은 받은 뒤 손볼 곳이 생겨요.</p>'),
    ('이럴 때 써요', '<ul><li><b>공공기관·학교에 HWP로 내야 할 때</b> — 워드로 쓴 지원서·보고서를 한글 파일로 바꿔 제출해요.</li>'
      '<li><b>해외 거래처·외국 학교에 보낼 때</b> — 한글 파일을 못 여는 곳에 워드(.docx)로 바꿔 보내요.</li>'
      '<li><b>맥·크롬북·태블릿에서 일할 때</b> — 한컴오피스가 없어도 받은 HWP를 워드로 바꿔 페이지스·구글 문서에서 고쳐요.</li>'
      '<li><b>AI 도구·번역기에 넣을 때</b> — 대부분 DOCX는 읽지만 HWP는 못 읽어요. 워드로 바꿔서 넣으면 돼요.</li></ul>'),
    ('사용 방법', '<ol><li>워드(.docx)나 한글(.hwp·.hwpx) 파일을 위 상자에 끌어다 놓거나 눌러서 골라요. 여러 개를 한 번에 넣어도 돼요.</li>'
      '<li>워드 파일이 있으면 한글 저장 형식(HWP·HWPX)을 골라요. 글자 모양까지 옮길지도 정해요. 끄면 글과 표, 그림만 옮겨요.</li>'
      '<li>‘바꾸기’를 누르면 파일마다 바꾸고, 하나면 바로, 여러 개면 ZIP으로 받아져요. 처음 한 번은 한글 문서 엔진(약 4MB)을 받느라 몇 초 걸려요.</li>'
      '<li>미리보기로 첫 쪽을 확인하고, 받은 파일을 열어 표 너비와 쪽 나눔을 한 번 살펴봐요.</li></ol>'),
    ('예시로 보는 결과', '<div class="ex"><p><b>워드로 쓴 사업 계획서 → 한글(HWP)</b></p><ul><li>제목(26pt, 남색) → 같은 크기·색의 굵은 제목</li><li>본문 중 굵게·빨간 기울임 → 그대로</li><li>3×3 표(가운데 줄 두 칸 합침) → 3×3 표, 합친 칸의 글은 왼쪽 칸에</li><li>사진 1장(가로 6cm) → 가로 6cm 그림으로 문단 사이에</li></ul></div>'
      '<div class="ex"><p><b>한글로 받은 공문 → 워드(DOCX)</b></p><ul><li>문단·가운데 정렬 제목 → 그대로</li><li>붙임 표 → 워드 표(테두리 있음)</li><li>머리말의 기관 로고·쪽 번호 → 빠짐 (워드에서 다시 넣기)</li></ul></div>'),
    ('워드(DOCX)와 한글(HWP), 무엇이 다른가요', '<table class="tbl"><thead><tr><th></th><th>워드 .docx</th><th>한글 .hwp / .hwpx</th></tr></thead><tbody>'
      '<tr><td>만든 곳</td><td>마이크로소프트 (MS 오피스)</td><td>한글과컴퓨터 (한컴오피스)</td></tr>'
      '<tr><td>많이 쓰는 곳</td><td>해외, 민간 기업, 대학 논문</td><td>국내 공공기관, 학교, 군</td></tr>'
      '<tr><td>파일 속 구조</td><td>ZIP + XML (국제 표준 ECMA-376)</td><td>HWP는 바이너리, HWPX는 ZIP + XML (KS X 6101)</td></tr>'
      '<tr><td>기본 글꼴</td><td>맑은 고딕 등</td><td>함초롬바탕·함초롬돋움</td></tr>'
      '<tr><td>무료로 여는 법</td><td>워드 온라인, 구글 문서, 페이지스</td><td>한컴오피스 뷰어, 한컴독스, 이 사이트의 HWP 뷰어</td></tr>'
      '</tbody></table>'
      '<p>두 형식은 문단과 글자 모양을 저장하는 방식이 달라서, 어느 프로그램으로 바꾸든 100% 똑같이 옮겨지지는 않아요. 특히 한글의 <b>줄 간격(160%)</b>과 워드의 <b>줄 간격(1.08줄)</b> 기준이 달라서 한 쪽에 들어가는 줄 수가 조금씩 차이 나요. 쪽 수가 정해진 서류라면 바꾼 뒤 마지막 쪽을 꼭 확인하세요.</p>'),
    ('제출용 문서로 바꿀 때 확인할 것', '<ol><li><b>쪽 수</b> — "2쪽 이내" 같은 조건이 있으면 바꾼 파일의 쪽 수를 먼저 봐요. 넘치면 줄 간격이나 글자 크기를 조금 줄여요.</li>'
      '<li><b>표 너비</b> — 칸 너비가 똑같이 나뉘어 들어가요. 이름·날짜처럼 짧은 칸은 좁히고 내용 칸은 넓혀 주세요.</li>'
      '<li><b>사진 위치</b> — 그림은 문단 사이에 글자처럼 들어가요. 글 옆에 나란히 두려면 받은 뒤 그림 배치를 바꿔요.</li>'
      '<li><b>머리말·쪽 번호</b> — 옮겨지지 않으니 기관명·쪽 번호가 필요하면 다시 넣어요.</li>'
      '<li><b>파일 이름</b> — "지원서_홍길동.hwp"처럼 받는 곳이 알아보기 쉽게 바꿔 보내요.</li></ol>'
      '<p>모양을 바꿀 필요 없이 <b>보여 주기만</b> 하면 되는 서류라면 PDF가 가장 안전해요. 워드는 <a href="/convert/docx-to-pdf.html">워드를 PDF로</a>, 한글은 <a href="/pdf/hwp-to-pdf.html">HWP를 PDF로</a> 바꾸면 어느 기기에서나 똑같이 보여요.</p>'),
    ('한글·워드 프로그램이 있다면', '<ul><li><b>한글이 있을 때</b>: 한글에서 [파일] → [다른 이름으로 저장하기] → 파일 형식에서 ‘MS Word 문서(*.docx)’를 고르면 모양을 더 많이 살려 저장할 수 있어요. 워드 파일도 한글에서 [불러오기]로 바로 열려요.</li>'
      '<li><b>워드만 있을 때</b>: MS 워드는 HWP를 열거나 저장하지 못해요. 이 페이지에서 바꾸면 돼요.</li>'
      '<li><b>둘 다 없을 때</b>: 받은 한글 파일을 보기만 하려면 <a href="/pdf/hwp-viewer.html">HWP 뷰어</a>, 인쇄·제출용이면 <a href="/pdf/hwp-to-pdf.html">HWP를 PDF로</a>가 더 깔끔해요.</li></ul>'),
    ('변환이 안 되거나 이상할 때', '<ul><li><b>예전 워드(.doc)</b>는 읽지 못해요. 워드에서 [다른 이름으로 저장] → ‘Word 문서(*.docx)’로 저장한 뒤 넣어 주세요.</li>'
      '<li><b>암호가 걸린 문서·배포용 한글 문서</b>는 열 수 없어요. 원래 프로그램에서 암호를 풀고 저장한 뒤 넣어 주세요.</li>'
      '<li><b>표가 한쪽으로 밀리거나 너무 넓을 때</b>는 받은 파일에서 표 전체를 골라 너비를 맞춰 주세요. 칸 너비는 쪽 너비에 맞춰 똑같이 나눠요.</li>'
      '<li><b>그림이 빠졌을 때</b>는 원본 그림이 WMF·EMF·SVG 같은 형식일 수 있어요. PNG·JPG·GIF·BMP만 옮겨요. 한글 그림은 <a href="/pdf/hwp-image-extract.html">HWP 그림 꺼내기</a>로 따로 받을 수 있어요.</li>'
      '<li><b>글자 크기가 들쭉날쭉할 때</b>는 ‘글자 모양 살리기’를 끄고 다시 바꾸면 기본 크기로 고르게 나와요.</li></ul>'),
  ],
  src='<li><a href="https://www.hancom.com/support/downloadCenter/hwpOwpml" rel="noopener" target="_blank">한글과컴퓨터 — 한글 문서 파일 형식 공개</a> — HWP 5.0·HWPX(OWPML) 형식</li>'
      '<li><a href="https://ecma-international.org/publications-and-standards/standards/ecma-376/" rel="noopener" target="_blank">ECMA-376 Office Open XML</a> — 워드(.docx) 파일 형식 표준</li>'
      '<li><a href="https://github.com/edwardkim/rhwp" rel="noopener" target="_blank">rhwp (MIT)</a> — 브라우저용 한글 문서 엔진, 0.8.7 사용 · 확인 2026-12-15</li>',
  faq=[('워드를 한글 파일로 무료로 바꿀 수 있나요?', '네. 위 상자에 .docx 파일을 넣고 ‘바꾸기’를 누르면 .hwp(또는 .hwpx) 파일이 받아져요. 회원가입·설치가 없고 파일은 서버로 가지 않아요.'),
       ('한글(HWP) 파일을 워드로 바꾸면 표도 남나요?', '네. 한글 문서의 표는 워드 표로 옮기고 칸 글자를 넣어요. 칸 너비는 똑같이 나눠서, 받은 뒤 너비만 다듬으면 돼요.'),
       ('글꼴도 그대로 옮겨지나요?', '굵게·기울임·밑줄·글자 크기·색·정렬은 옮기지만 글꼴 이름은 옮기지 않아요. 한글은 기본 글꼴(함초롬바탕), 워드는 맑은 고딕으로 열려요.'),
       ('HWP와 HWPX 중 무엇으로 저장해야 하나요?', '받는 곳에서 정하지 않았다면 HWP가 가장 많은 버전에서 열려요. ‘HWPX로 내라’는 안내가 있거나 한글 2014 이후만 쓰는 곳이면 HWPX를 고르세요.'),
       ('맥이나 휴대폰에서도 되나요?', '네. 브라우저에서 돌아가서 맥·아이폰·안드로이드·크롬북에서도 돼요. 다만 문서 엔진을 처음 받을 때 데이터가 약 4MB 쓰여요.'),
       ('여러 파일을 한꺼번에 바꿀 수 있나요?', '네. 워드와 한글 파일을 섞어서 여러 개 넣어도 파일마다 맞는 방향으로 바꾸고, ZIP 하나로 받아요.'),
       ('바꾼 한글 파일이 한글에서 안 열려요.', '한글 2010 이하에서 HWPX가 안 열리는 경우가 많아요. 저장 형식을 HWP로 골라 다시 바꿔 보세요. HWP도 안 열리면 한글 프로그램을 최신으로 업데이트한 뒤 열어 보세요.'),
       ('구글 문서에서 한글 파일을 열고 싶어요.', '구글 문서는 HWP를 열지 못해요. 이 페이지에서 워드(.docx)로 바꾼 뒤 구글 드라이브에 올리고 [연결 앱] → [Google 문서]로 열면 고칠 수 있어요.'),
       ('워드에서 쓴 번호 매기기(1. 2. 3.)도 옮겨지나요?', '워드의 자동 번호는 번호 글자 없이 문단만 옮겨져요. 번호가 중요하면 워드에서 번호를 일반 글자로 바꾼 뒤(번호 목록을 복사해 [텍스트만 유지]로 붙여 넣기) 변환하세요.'),
       ('파일이 서버로 올라가나요?', '아니요. 변환은 모두 이 브라우저 안에서 일어나고 파일은 어디에도 올라가지 않아요.'),
       ('예전 워드(.doc) 파일도 되나요?', '아니요. .doc는 구조가 달라 읽지 못해요. 워드에서 .docx로 저장한 뒤 넣어 주세요.')])

if __name__ == '__main__':
    u = G.page(P)
    f = os.path.join(G.ROOT, 'overlay', u.lstrip('/'))
    t = open(f, encoding='utf-8').read().replace('/assets/og/pdf-hwp-to-pdf.png', '/assets/og/pdf-word-hwp.png')
    open(f, 'w', encoding='utf-8').write(t)
    print('wrote', u)
