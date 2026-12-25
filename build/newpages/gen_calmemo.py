# -*- coding: utf-8 -*-
"""2027 달력 메모 — 날짜마다 메모, 공휴일 표시, PC·휴대폰 앱 설치, 단독 HTML 파일 다운로드.
메모는 브라우저(localStorage)에만 저장. 생성물:
  overlay/calendar/memo.html           (사이트 도구 페이지, 자체 앱 매니페스트)
  overlay/calendar/memo-app.html       (단독 실행 파일, 다운로드용)
  overlay/calendar/memo.webmanifest, memo-sw.js, memo-icon-192.png, memo-icon-512.png
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

HOL = json.load(open(os.path.join(HERE, 'data', 'kr_holidays_2025_2030.json'), encoding='utf-8'))
HOLJ = json.dumps({d: n for y in HOL.values() for d, n, k in y}, ensure_ascii=False, separators=(',', ':'))

CSS = """<style>
.cm{--ink:#1E232E;--sub:#64697A;--line:#E3E6EF;--acc:#4F46E5;--acc2:#3182F6;--sun:#D93025;--sat:#1A73E8;--today:#EEF0FF;font-family:'Pretendard',-apple-system,'Malgun Gothic',sans-serif;color:var(--ink)}
.cm,.cm *{box-sizing:border-box}
.cm-app{background:#fff;border:1px solid var(--line);border-radius:16px;box-shadow:0 2px 14px rgba(20,24,40,.06);overflow:hidden;margin:14px 0}
.cm-bar{display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding:10px;background:#F6F7FB;border-bottom:1px solid var(--line)}
.cm-btn{border:1px solid var(--line);background:#fff;border-radius:10px;min-height:40px;padding:7px 12px;font-size:14px;font-weight:700;cursor:pointer;color:var(--ink);font-family:inherit;display:inline-flex;align-items:center;gap:5px}
.cm-btn:hover{border-color:var(--acc);color:var(--acc)}
.cm-btn.pri{background:linear-gradient(135deg,var(--acc),var(--acc2));color:#fff;border:0}
.cm-ttl{font-size:20px;font-weight:800;margin:0 6px;min-width:120px;text-align:center;font-variant-numeric:tabular-nums}
.cm-sp{flex:1}
.cm-grid{display:grid;grid-template-columns:repeat(7,minmax(0,1fr))}
.cm-wd{padding:8px 0;text-align:center;font-size:13px;font-weight:700;color:var(--sub);border-bottom:1px solid var(--line)}
.cm-wd:first-child{color:var(--sun)}.cm-wd:last-child{color:var(--sat)}
.cm .cm-d{-webkit-appearance:none;appearance:none;margin:0!important;border:0!important;border-right:1px solid var(--line)!important;border-bottom:1px solid var(--line)!important;border-radius:0!important;box-shadow:none!important;min-height:104px;height:auto;padding:6px 6px 4px!important;cursor:pointer;position:relative;min-width:0;background:#fff;text-align:left;font:inherit;color:inherit;display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;transform:none!important;width:auto}
.cm .cm-d:nth-child(7n){border-right:0!important}
.cm-d:hover{background:#FAFAFF}
.cm-d.out{background:#FBFBFD;color:#B5B9C6}
.cm-d.today{background:var(--today)}
.cm .cm-d.sel{outline:2px solid var(--acc);outline-offset:-2px}
.cm-n{font-size:14px;font-weight:800}
.cm-d.sun .cm-n,.cm-d.hol .cm-n{color:var(--sun)}.cm-d.sat .cm-n{color:var(--sat)}
.cm-d.out .cm-n{opacity:.55}
.cm-h{display:block;font-size:11px;color:var(--sun);font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:1px}
.cm-m{display:block;font-size:12px;line-height:1.35;margin-top:3px;padding:2px 5px;border-radius:6px;background:#EEF0FF;color:#2E2A7A;overflow:hidden;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;word-break:break-all;white-space:pre-line}
.cm-m.c1{background:#FDECEC;color:#8A1C1C}.cm-m.c2{background:#E7F5EC;color:#14532D}.cm-m.c3{background:#FFF4DB;color:#7A4B00}.cm-m.c4{background:#E6F2FF;color:#0B3D91}
.cm-ed{border-top:1px solid var(--line);padding:12px;background:#FCFCFE}
.cm-ed h3{margin:0 0 8px;font-size:16px}
.cm-ed textarea{width:100%;min-height:120px;border:1px solid var(--line);border-radius:12px;padding:12px;font-size:16px;line-height:1.6;font-family:inherit;resize:vertical;outline:0}
.cm-ed textarea:focus{border-color:var(--acc)}
.cm-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:8px}
.cm-col{width:30px;height:30px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1px var(--line);cursor:pointer}
.cm-col[aria-pressed=true]{box-shadow:0 0 0 2px var(--acc)}
.cm-saved{font-size:13px;color:#1D4ED8;font-weight:700}
.cm-find{display:none;padding:10px;border-bottom:1px solid var(--line);background:#F2F3FF}
.cm-find.on{display:block}
.cm-find input{width:100%;border:1px solid var(--line);border-radius:10px;padding:9px 12px;font-size:15px;font-family:inherit}
.cm-res{margin-top:8px;max-height:220px;overflow:auto}
.cm-res button{display:block;width:100%;text-align:left;border:0;background:#fff;border-radius:9px;padding:8px 10px;margin-bottom:4px;cursor:pointer;font:inherit;font-size:14px}
.cm-res b{color:var(--acc);margin-right:6px}
.cm-note{font-size:13px;color:var(--sub);padding:8px 12px;border-top:1px solid var(--line);background:#F6F7FB}
@media(max-width:640px){.cm .cm-d{min-height:64px;padding:4px 3px!important}.cm-n{font-size:13px}.cm-h{font-size:10px}.cm-m{font-size:10px;-webkit-line-clamp:2;padding:1px 3px}.cm-ttl{font-size:17px;min-width:96px}.cm-btn{padding:6px 9px;font-size:13px}}
@media print{.cm .cm-d{min-height:118px}body *{visibility:hidden}.cm-app,.cm-app *{visibility:visible}.cm-app{position:absolute;left:0;top:0;width:100%;border:0;box-shadow:none}.cm-bar,.cm-ed,.cm-find,.cm-note{display:none!important}.cm-d{min-height:118px}.cm-m{-webkit-line-clamp:6}}
</style>"""

HTML = """<div class="cm" id="cm"><div class="cm-app" id="cmApp">
 <div class="cm-bar">
  <button class="cm-btn" id="cmPrev" aria-label="이전 달">◀</button>
  <span class="cm-ttl" id="cmTtl">2027년 1월</span>
  <button class="cm-btn" id="cmNext" aria-label="다음 달">▶</button>
  <button class="cm-btn" id="cmToday">오늘</button>
  <span class="cm-sp"></span>
  <button class="cm-btn" id="cmFindBtn">🔍 메모 찾기</button>
  <button class="cm-btn" id="cmPrint">🖨 인쇄</button>
  <button class="cm-btn" id="cmBak">⬇ 백업</button>
  <button class="cm-btn" id="cmLoad">⬆ 불러오기</button>
  <input type="file" id="cmFile" accept=".json,application/json" hidden>
 </div>
 <div class="cm-find" id="cmFind"><input id="cmQ" placeholder="찾을 단어 (예: 병원, 생일)"><div class="cm-res" id="cmRes"></div></div>
 <div class="cm-grid" id="cmGrid"></div>
 <div class="cm-ed" id="cmEd">
  <h3 id="cmEdT">날짜를 누르면 메모를 쓸 수 있어요</h3>
  <textarea id="cmTa" placeholder="이 날의 일정·할 일·메모를 적어 보세요. 쓰는 대로 자동 저장돼요."></textarea>
  <div class="cm-row"><span style="font-size:13px;color:#64697A">색</span>
   <button class="cm-col" data-c="0" style="background:#C7C9F7" aria-label="보라"></button>
   <button class="cm-col" data-c="1" style="background:#F6B4B4" aria-label="빨강"></button>
   <button class="cm-col" data-c="2" style="background:#A8D8B9" aria-label="초록"></button>
   <button class="cm-col" data-c="3" style="background:#F7D58B" aria-label="노랑"></button>
   <button class="cm-col" data-c="4" style="background:#A9CDF5" aria-label="파랑"></button>
   <span class="cm-sp"></span><span class="cm-saved" id="cmSaved"></span>
   <button class="cm-btn" id="cmDel">지우기</button></div>
 </div>
 <div class="cm-note" id="cmInfo">메모는 이 기기 브라우저에만 저장돼요. 가끔 ⬇ 백업으로 파일을 받아 두세요.</div>
</div></div>"""

JS = r"""<script>
(function(){
var HOL=__HOL__;
var $=function(i){return document.getElementById(i)},K='hl_calmemo_v1',M={},cur,sel=null,colr=0,tm=null;
try{M=JSON.parse(localStorage.getItem(K)||'{}')||{}}catch(e){M={}}
function p2(n){return(n<10?'0':'')+n}
function ymd(d){return d.getFullYear()+'-'+p2(d.getMonth()+1)+'-'+p2(d.getDate())}
function save(){try{localStorage.setItem(K,JSON.stringify(M))}catch(e){}}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
var now=new Date();cur=new Date(now.getFullYear(),now.getMonth(),1);
if(now.getFullYear()===2026&&now.getMonth()===11&&location.hash!=='#today'){}
var hm=location.hash.match(/^#(\d{4})-(\d{2})/);if(hm)cur=new Date(+hm[1],+hm[2]-1,1);
function draw(){
 var y=cur.getFullYear(),m=cur.getMonth();$('cmTtl').textContent=y+'년 '+(m+1)+'월';
 var h='';['일','월','화','수','목','금','토'].forEach(function(w){h+='<div class="cm-wd">'+w+'</div>'});
 var st=new Date(y,m,1-new Date(y,m,1).getDay()),td=ymd(new Date());
 for(var i=0;i<42;i++){var d=new Date(st.getFullYear(),st.getMonth(),st.getDate()+i),k=ymd(d),o=d.getMonth()!==m;
  if(i===35&&o)break;
  var c='cm-d'+(o?' out':'')+(d.getDay()===0?' sun':'')+(d.getDay()===6?' sat':'')+(HOL[k]?' hol':'')+(k===td?' today':'')+(k===sel?' sel':'');
  var mm=M[k];h+='<button type="button" class="'+c+'" data-k="'+k+'" aria-label="'+(d.getMonth()+1)+'월 '+d.getDate()+'일'+(HOL[k]?' '+HOL[k]:'')+(mm?' 메모 있음':'')+'"><span class="cm-n">'+d.getDate()+'</span>'+(HOL[k]?'<span class="cm-h">'+esc(HOL[k])+'</span>':'')+(mm&&mm.t?'<span class="cm-m c'+(mm.c||0)+'">'+esc(mm.t)+'</span>':'')+'</button>'}
 $('cmGrid').innerHTML=h;
}
function pick(k){sel=k;var d=k.split('-');var wd=['일','월','화','수','목','금','토'][new Date(+d[0],+d[1]-1,+d[2]).getDay()];
 $('cmEdT').textContent=(+d[0])+'년 '+(+d[1])+'월 '+(+d[2])+'일 ('+wd+')'+(HOL[k]?' · '+HOL[k]:'');
 $('cmTa').value=(M[k]&&M[k].t)||'';colr=(M[k]&&M[k].c)||0;cols();draw();}
function cols(){[].forEach.call(document.querySelectorAll('.cm-col'),function(b){b.setAttribute('aria-pressed',+b.dataset.c===colr?'true':'false')})}
function commit(){if(!sel)return;var t=$('cmTa').value;if(t.trim())M[sel]={t:t,c:colr,u:Date.now()};else delete M[sel];save();draw();
 $('cmSaved').textContent='저장됨 ✓';clearTimeout(tm);tm=setTimeout(function(){$('cmSaved').textContent=''},1200)}
$('cmGrid').addEventListener('click',function(e){var b=e.target.closest('.cm-d');if(!b)return;var k=b.dataset.k,d=k.split('-');
 if(+d[1]-1!==cur.getMonth()){cur=new Date(+d[0],+d[1]-1,1)}pick(k);if(window.innerWidth<700)$('cmEd').scrollIntoView({behavior:'smooth',block:'nearest'});$('cmTa').focus({preventScroll:true})});
$('cmTa').addEventListener('input',function(){if(!sel){var t=new Date();pick(ymd(t))}clearTimeout(window._cmT);window._cmT=setTimeout(commit,350)});
[].forEach.call(document.querySelectorAll('.cm-col'),function(b){b.addEventListener('click',function(){colr=+b.dataset.c;cols();if(sel&&M[sel])commit()})});
$('cmDel').addEventListener('click',function(){if(!sel||!M[sel])return;if(!confirm('이 날 메모를 지울까요?'))return;delete M[sel];$('cmTa').value='';save();draw()});
$('cmPrev').addEventListener('click',function(){cur=new Date(cur.getFullYear(),cur.getMonth()-1,1);draw()});
$('cmNext').addEventListener('click',function(){cur=new Date(cur.getFullYear(),cur.getMonth()+1,1);draw()});
$('cmToday').addEventListener('click',function(){var t=new Date();cur=new Date(t.getFullYear(),t.getMonth(),1);pick(ymd(t))});
$('cmPrint').addEventListener('click',function(){window.print()});
$('cmFindBtn').addEventListener('click',function(){$('cmFind').classList.toggle('on');if($('cmFind').classList.contains('on'))$('cmQ').focus()});
$('cmQ').addEventListener('input',function(){var q=this.value.trim(),h='';if(q){Object.keys(M).sort().forEach(function(k){if(M[k].t.indexOf(q)>=0)h+='<button type="button" data-k="'+k+'"><b>'+k.replace(/-/g,'.')+'</b>'+esc(M[k].t.split('\n')[0].slice(0,60))+'</button>'})}
 $('cmRes').innerHTML=q?(h||'<p style="font-size:14px;color:#64697A;margin:6px 4px">찾는 메모가 없어요.</p>'):''});
$('cmRes').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var d=b.dataset.k.split('-');cur=new Date(+d[0],+d[1]-1,1);pick(b.dataset.k)});
$('cmBak').addEventListener('click',function(){var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({app:'hl-calmemo',v:1,saved:new Date().toISOString(),memos:M},null,1)],{type:'application/json'}));a.download='달력메모-백업-'+ymd(new Date())+'.json';document.body.appendChild(a);a.click();a.remove()});
$('cmLoad').addEventListener('click',function(){$('cmFile').click()});
$('cmFile').addEventListener('change',function(){var f=this.files[0];if(!f)return;var r=new FileReader();r.onload=function(){try{var j=JSON.parse(r.result),m=j.memos||j,n=0;Object.keys(m).forEach(function(k){if(/^\d{4}-\d{2}-\d{2}$/.test(k)&&m[k]&&typeof m[k].t==='string'){if(!M[k]||(m[k].u||0)>=(M[k].u||0)){M[k]=m[k];n++}}});save();draw();alert('메모 '+n+'개를 불러왔어요.')}catch(e){alert('백업 파일을 읽지 못했어요.')}};r.readAsText(f);this.value=''});
window.addEventListener('storage',function(e){if(e.key===K){try{M=JSON.parse(e.newValue||'{}')}catch(x){}draw()}});
draw();cols();
})();
</script>"""

INSTALL = """<section class="card" id="cmGet" style="margin-top:14px"><h2>PC 프로그램·앱으로 받기</h2>
<div class="cm-pc" style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;padding:12px;border-radius:14px;background:linear-gradient(135deg,#EEF0FF,#F5F3FF);margin-bottom:12px">
<img src="/assets/app/kok-calendar/icon.png" width="56" height="56" alt="콕달력 아이콘" style="border-radius:14px">
<div style="flex:1;min-width:200px"><b style="font-size:17px">콕달력 — 윈도우용 달력 메모 프로그램</b><p style="margin:4px 0 0;font-size:14px;color:#475569">창 크기 자유 조절 · 처음엔 화면 1/3 크기로 세로로 길게 · 메모 색 8가지 · 글자 크기 · 테마 5가지 · 항상 위 · 투명도 · 시작할 때 실행 · 백업</p></div>
<a class="cm-btn pri" href="/download/kok-calendar-setup-1.0.0.exe" download style="text-decoration:none;font-size:15px;padding:11px 18px;background:#4F5590 !important;color:#fff !important;border:0 !important">⬇ 윈도우 프로그램 받기 (74MB)</a></div>
<div class="cm-row" style="gap:10px">
<button class="cm-btn pri" id="cmInstall" style="font-size:15px;padding:10px 16px;background:#4F5590 !important;color:#fff !important;border:0 !important">💻 달력 메모 앱 설치</button>
<a class="cm-btn" id="cmDlApp" href="/calendar/memo-app.txt" download="2027-달력메모.html" style="text-decoration:none;font-size:15px;padding:10px 16px">⬇ HTML 파일로 받기</a>
</div>
<p class="note" style="margin:10px 0 0">윈도우 프로그램은 설치 파일을 받아 실행하면 돼요. "Windows의 PC 보호" 창이 뜨면 <b>추가 정보 → 실행</b>을 누르세요(새 프로그램이라 처음 몇 달은 이 창이 떠요). 관리자 권한 없이 설치되고, 메모는 이 PC 사용자 폴더에만 저장돼요.</p><p class="note" id="cmInstNote" style="margin:6px 0 0">설치하면 바탕화면·시작 메뉴에 <b>달력 메모</b> 아이콘이 생기고, 인터넷이 없어도 열려요. 메모는 이 페이지와 같은 곳에 저장돼 그대로 이어져요.</p>
</section>
<script>(function(){var ev=null,b=document.getElementById('cmInstall'),n=document.getElementById('cmInstNote');
if('serviceWorker' in navigator){navigator.serviceWorker.register('/calendar/memo-sw.js',{scope:'/calendar/memo'}).catch(function(){})}
window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();ev=e});
var sa=window.matchMedia&&window.matchMedia('(display-mode: standalone)').matches;if(sa){b.textContent='✅ 앱으로 실행 중';b.disabled=true}
b.addEventListener('click',function(){if(ev){ev.prompt();ev.userChoice.then(function(r){if(r.outcome==='accepted'){b.textContent='✅ 설치됐어요';n.innerHTML='바탕화면이나 시작 메뉴의 <b>달력 메모</b>를 눌러 여세요.'}ev=null});return}
var ua=navigator.userAgent;n.innerHTML=/iPhone|iPad/.test(ua)?'아이폰·아이패드: 사파리 아래쪽 <b>공유(□↑)</b> → <b>홈 화면에 추가</b>를 누르세요.':/Android/.test(ua)?'안드로이드: 크롬 오른쪽 위 <b>⋮</b> → <b>앱 설치</b>(또는 홈 화면에 추가)를 누르세요.':'PC: 크롬·엣지 주소창 오른쪽 끝의 <b>설치 아이콘(⊕ 또는 모니터 모양)</b>을 누르거나, 메뉴 <b>⋮ → 앱 → 이 사이트를 앱으로 설치</b>를 누르세요. 안 보이면 <b>HTML 파일로 받기</b>를 써도 돼요.'})})();</script>"""

MANIFEST = {"name": "달력 메모 · 홍라이프 도구", "short_name": "달력 메모", "start_url": "/calendar/memo.html?app=1", "scope": "/calendar/memo",
            "display": "standalone", "background_color": "#ffffff", "theme_color": "#4F46E5", "lang": "ko",
            "description": "날짜마다 메모하는 2027 달력. 공휴일 표시, 메모 찾기, 인쇄, 백업.",
            "icons": [{"src": "/calendar/memo-icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
                      {"src": "/calendar/memo-icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}

SW = """// 달력 메모 앱: 이 페이지만 기기에 담아 인터넷 없이도 열리게 해요.
var C='hl-calmemo-v1',U=['/calendar/memo.html','/calendar/memo.html?app=1','/calendar/memo-icon-192.png'];
self.addEventListener('install',function(e){self.skipWaiting();e.waitUntil(caches.open(C).then(function(c){return c.addAll(U)}).catch(function(){}))});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.filter(function(x){return x.indexOf('hl-calmemo')===0&&x!==C}).map(function(x){return caches.delete(x)}))}).then(function(){return self.clients.claim()}))});
self.addEventListener('fetch',function(e){var r=e.request;if(r.method!=='GET')return;var u=new URL(r.url);if(u.origin!==location.origin||u.pathname.indexOf('/calendar/memo')!==0)return;
e.respondWith(fetch(r).then(function(res){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp)});return res}).catch(function(){return caches.match(r,{ignoreSearch:true}).then(function(m){return m||caches.match('/calendar/memo.html')})}))});
"""

def standalone():
    return ('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">'
            '<title>2027 달력 메모 (홍라이프 도구)</title><style>body{margin:0;background:#F4F6FA;padding:12px}.wrap{max-width:1000px;margin:0 auto}'
            '.foot{font-size:12px;color:#64697A;text-align:center;margin:10px 0}.foot a{color:#4F46E5}</style>' + CSS + '</head><body><div class="wrap">'
            + HTML + '<p class="foot">이 파일 하나로 인터넷 없이 쓰는 달력 메모예요. 메모는 이 파일을 연 브라우저에 저장돼요. '
            '최신 공휴일·새 버전은 <a href="https://honglife.co.kr/calendar/memo.html">honglife.co.kr/calendar/memo.html</a></p></div>'
            + JS.replace('__HOL__', HOLJ) + '</body></html>')

def icons():
    from PIL import Image, ImageDraw, ImageFont
    for s in (192, 512):
        im = Image.new('RGB', (s, s), '#4F46E5'); d = ImageDraw.Draw(im)
        for y in range(s):
            t = y / s; d.line([(0, y), (s, y)], fill=(int(79 + (49 - 79) * t), int(70 + (130 - 70) * t), int(229 + (246 - 229) * t)))
        m = s * .18; d.rounded_rectangle([m, m * 1.15, s - m, s - m], radius=s * .08, fill='white')
        d.rectangle([m, m * 1.15, s - m, m * 1.15 + s * .16], fill='#E9ECFF')
        for x in (0.36, 0.64):
            d.rounded_rectangle([s * x - s * .03, m * .8, s * x + s * .03, m * 1.6], radius=s * .02, fill='#1E232E')
        f = None
        for fp in ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
            if os.path.exists(fp): f = ImageFont.truetype(fp, int(s * .34)); break
        d.text((s / 2, s * .62), '27', font=f, fill='#4F46E5', anchor='mm')
        im.save(os.path.join(ROOT, 'overlay/calendar/memo-icon-%d.png' % s))

P = dict(slug='calmemo', url='/calendar/memo.html', sec=('날짜·달력', '/calendar/'), nosafe=True, crumb3=' › 달력 메모',
  warn='',
  name='2027 달력 메모 · PC 설치 무료 (날짜별 메모)',
  h1='<b>2027 달력 메모</b>',
  lead='날짜를 누르면 바로 메모를 쓰는 달력이에요. 공휴일·대체공휴일이 표시되고, 쓰는 대로 자동 저장돼요. PC·휴대폰에 앱으로 설치하거나 HTML 파일 하나로 받아 인터넷 없이 쓸 수 있어요.',
  desc='날짜마다 메모를 적는 2027 달력. 공휴일 표시, 자동 저장, 메모 찾기, 월별 인쇄, 백업 파일까지. PC 바탕화면·휴대폰 홈 화면에 앱으로 설치하거나 HTML 파일로 받아 인터넷 없이 무료로 써요. 가입·설치 프로그램 없음.',
  body=[
   ('2027 달력 메모 쓰는 법', '<ol><li><b>날짜를 눌러요.</b> 아래 메모 칸에 그 날짜가 열려요.</li><li><b>메모를 적어요.</b> 줄을 바꿔 여러 일정을 적어도 되고, 쓰는 대로 자동 저장돼요.</li><li><b>색을 골라요.</b> 병원은 빨강, 생일은 노랑처럼 정해 두면 달력에서 한눈에 보여요.</li><li><b>◀ ▶로 달을 넘겨요.</b> 2025년부터 2030년까지 공휴일이 들어 있어요.</li></ol>'),
   ('PC 달력 메모 프로그램 설치 (콕달력)', '<p><b>윈도우 프로그램 받기</b>를 누르면 콕달력 설치 파일이 받아져요. 설치하면 바탕화면·시작 메뉴에 아이콘이 생기고, 처음엔 화면 오른쪽에 모니터 가로의 1/3 크기로 세로로 길게 열려요. 창 모서리를 끌어 크기를 바꾸면 다음에도 그 크기로 열려요.</p><figure style="margin:12px 0"><img src="/assets/app/kok-calendar/shot.webp" width="480" height="728" loading="lazy" alt="콕달력 프로그램 화면 — 월간 달력에 날짜별 메모와 공휴일이 보이고 아래에 메모 칸이 있어요" style="display:block;width:100%;max-width:360px;height:auto;margin:0 auto;border:1px solid #e5e7eb;border-radius:12px"><figcaption class="note" style="text-align:center">콕달력 실행 화면 (세로로 긴 기본 크기)</figcaption></figure><p> ⚙ 설정에서 달력·메모 글자 크기, 테마 색, 투명도, 항상 위, 윈도우 시작할 때 실행을 고를 수 있어요.</p><p>설치 없이 쓰고 싶다면 크롬이나 엣지에서 위의 <b>달력 메모 앱 설치</b> 버튼을 누르면 작은 창으로 열리는 앱이 생겨요. 바탕화면과 시작 메뉴에 아이콘이 생기고, 한 번 연 뒤에는 인터넷이 없어도 열려요. 지울 때는 앱 창 오른쪽 위 <b>⋯ → 제거</b>를 누르면 돼요.</p><p>설치 버튼이 안 보이는 회사 PC라면 <b>HTML 파일로 받기</b>를 누르세요. 파일 하나를 바탕화면에 두고 더블클릭하면 같은 달력이 열려요.</p>'),
   ('휴대폰 홈 화면에 달력 메모 넣기', '<ul><li><b>안드로이드:</b> 크롬 ⋮ → <b>앱 설치</b> 또는 <b>홈 화면에 추가</b></li><li><b>아이폰:</b> 사파리 아래쪽 공유(□↑) → <b>홈 화면에 추가</b></li></ul><p>휴대폰과 PC의 메모는 자동으로 합쳐지지 않아요. 한쪽에서 <b>⬇ 백업</b>으로 받은 파일을 다른 쪽에서 <b>⬆ 불러오기</b>로 넣으면 옮겨져요. 같은 날짜는 더 최근에 고친 메모가 남아요.</p>'),
   ('2027년 공휴일·연휴 한눈에', '<div class="scroll"><table><thead><tr><th>날짜</th><th>공휴일</th></tr></thead><tbody>' + ''.join(f'<tr><td>{d[5:7].lstrip("0")}월 {d[8:].lstrip("0")}일</td><td>{n}</td></tr>' for d, n, k in HOL['2027']) + '</tbody></table></div><p class="note">행정안전부 관공서의 공휴일에 관한 규정과 2027년 월력요항 기준이에요. 임시공휴일은 정부 발표가 나면 업데이트해요.</p>'),
   ('달력 메모를 인쇄하거나 백업하려면', '<p><b>🖨 인쇄</b>를 누르면 지금 보는 달이 메모와 함께 A4 한 장에 나와요(가로로 인쇄하면 더 커요). <b>⬇ 백업</b>은 모든 메모를 작은 파일(.json) 하나로 받아요. 브라우저 기록을 지우면 메모도 지워지니 한 달에 한 번쯤 백업해 두면 안전해요.</p>'),
   ('이 달력 메모가 다른 점', '<ul><li>가입·로그인 없이 바로 쓰고, 메모는 서버로 가지 않고 이 기기에만 남아요.</li><li>프로그램 설치 파일(.exe)이 아니라 브라우저 앱이라 보안 경고 없이 설치·삭제돼요.</li><li>대체공휴일·선거일까지 들어간 한국 달력이라 쉬는 날을 따로 찾을 필요가 없어요.</li><li>메모 찾기로 "병원", "생일"처럼 단어를 넣으면 그 날짜로 바로 가요.</li></ul>')],
  faq=[('2027 달력 메모는 무료인가요?', '네. 가입 없이 무료로 쓰고, 윈도우 프로그램·앱 설치·HTML 파일 받기도 모두 무료예요.'),
    ('PC 프로그램은 창 크기를 바꿀 수 있나요?', '네. 처음엔 모니터 가로의 1/3쯤 크기로 세로로 길게 열리고, 창 모서리를 끌어 마음대로 바꿀 수 있어요. 바꾼 크기와 위치는 다음에 그대로 열려요.'),
    ('웹에서 쓴 메모를 PC 프로그램으로 옮길 수 있나요?', '네. 웹 달력에서 ⬇ 백업으로 받은 파일을 콕달력 ⚙ 설정의 백업 불러오기로 넣으면 같은 메모가 들어가요.'),
    ('메모는 어디에 저장되나요?', '쓰고 있는 기기의 브라우저 저장소에만 저장돼요. 서버로 보내지 않아서 다른 사람이 볼 수 없어요.'),
    ('인터넷이 없어도 쓸 수 있나요?', '앱으로 설치했거나 HTML 파일로 받았다면 인터넷 없이 열리고 메모도 저장돼요.'),
    ('PC에서 쓴 메모를 휴대폰에서도 볼 수 있나요?', '자동으로 합쳐지지는 않아요. PC에서 백업 파일을 받아 휴대폰에서 불러오기로 넣으면 같은 메모가 보여요.'),
    ('달력을 출력할 수 있나요?', '네. 인쇄 버튼을 누르면 보고 있는 달이 메모와 함께 출력돼요. 빈 달력만 필요하면 달력 인쇄 도구를 쓰세요.'),
    ('2028년 달력도 되나요?', '네. ◀ ▶ 버튼으로 다른 달로 넘어갈 수 있고, 2025~2030년 공휴일이 표시돼요.'),
    ('브라우저 기록을 지우면 어떻게 되나요?', '메모가 함께 지워져요. 기록을 지우기 전에 백업 버튼으로 파일을 받아 두세요.')],
  rel='<nav class="card rel" aria-label="다른 도구 바로가기"><h2>함께 쓰면 좋은 도구</h2><ul>'
      '<li><a href="/calendar/holidays.html"><b>공휴일 달력</b><span>2025~2030 공휴일·대체공휴일</span></a></li>'
      '<li><a href="/calendar/print.html"><b>달력 인쇄</b><span>빈 달력 A4로 출력</span></a></li>'
      '<li><a href="/calendar/weekly-planner.html"><b>주간 계획표</b><span>한 주 일정 정리</span></a></li>'
      '<li><a href="/life/online-notepad.html"><b>온라인 메모장</b><span>자동 저장 메모</span></a></li>'
      '<li><a href="/calendar/dday.html"><b>디데이</b><span>남은 날짜 세기</span></a></li></ul></nav>',
  src='<li><a href="https://www.law.go.kr/법령/관공서의공휴일에관한규정" rel="noopener" target="_blank">관공서의 공휴일에 관한 규정</a> — 공휴일·대체공휴일 기준</li><li>메모는 브라우저 저장소(localStorage)에만 보관되며 어디에도 전송되지 않습니다.</li>')
P['tool'] = (CSS + HTML + INSTALL, JS.replace('__HOL__', HOLJ))

KOKBAR = '<div id="kokGet" style="display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;margin:12px 0 4px;padding:12px 14px;border-radius:16px;background:linear-gradient(135deg,#EEF0FF,#F5EEFF);border:1px solid #DAD6F7"><img src="/assets/app/kok-calendar/icon.png" width="44" height="44" alt="" style="border-radius:10px;flex:none"><div style="flex:1;min-width:170px"><b style="display:block;font-size:16px;color:#1B1E3A">콕달력 PC 프로그램</b><span style="font-size:13px;color:#4D5480">윈도우 10·11 · 74MB · 무료 · 인터넷 없이 실행</span></div><a href="/download/kok-calendar-setup-1.0.0.exe" download onclick="try{gtag(\'event\',\'exe_download\',{app:\'kok-calendar\'})}catch(e){}" style="display:inline-flex;align-items:center;gap:6px;min-height:42px;padding:0 18px;border-radius:999px;background:#5B54B0;color:#fff;font-weight:800;font-size:15px;text-decoration:none;white-space:nowrap"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M11 3h2v9.6l3.3-3.3 1.4 1.4L12 16.4 6.3 10.7l1.4-1.4 3.3 3.3V3zM4 18h16v2H4z"/></svg>설치파일 받기</a><p style="flex-basis:100%;margin:0;font-size:12.5px;color:#4D5480">받은 파일을 더블클릭하면 설치돼요. ‘Windows의 PC 보호’ 창이 뜨면 <b>추가 정보 → 실행</b>을 누르세요.</p></div>'

if __name__ == '__main__':
    url = G.page(P)
    dst = os.path.join(ROOT, 'overlay', url.lstrip('/'))
    s = open(dst, encoding='utf-8').read()
    s = s.replace('</head>', '<link rel="manifest" href="/calendar/memo.webmanifest"><meta name="theme-color" content="#4F46E5">'
                  '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="달력 메모">'
                  '<link rel="apple-touch-icon" href="/calendar/memo-icon-192.png"></head>', 1)
    if 'id="kokGet"' not in s:
        _i = s.find('<p class="lead">'); _j = s.find('</p>', _i) + 4
        s = s[:_j] + KOKBAR + s[_j:]
    open(dst, 'w', encoding='utf-8').write(s)
    d = os.path.join(ROOT, 'overlay/calendar')
    open(os.path.join(d, 'memo-app.txt'), 'w', encoding='utf-8').write(standalone())
    json.dump(MANIFEST, open(os.path.join(d, 'memo.webmanifest'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(d, 'memo-sw.js'), 'w', encoding='utf-8').write(SW)
    icons()
    print('wrote', url)
