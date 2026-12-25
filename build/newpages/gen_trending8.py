# -*- coding: utf-8 -*-
"""홍라이프 도구 — 스토어에서 뜨는 유틸 8종의 '웹으로 더 좋게' 버전.
라이트 테마 + 블루바이올렛. gen_hwp_tools.page 사용. tool_js는 <script>로 감쌈."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

BASE = """<style>
.tk{--b:#2563EB;--v:#7C3AED;--bg:#F5F6FB;--card:#fff;--line:#E6E9F2;--ink:#161A26;--sub:#5B6475;font-family:inherit;color:var(--ink)}
.tk,.tk *{box-sizing:border-box}
.tk-wrap{margin:14px 0}
.tk-hero{background:linear-gradient(135deg,var(--b),var(--v));border-radius:20px;padding:20px;color:#fff;position:relative;overflow:hidden;margin:14px 0}
.tk-hero:after{content:"";position:absolute;right:-34px;top:-34px;width:160px;height:160px;background:radial-gradient(circle,rgba(255,255,255,.17),transparent 70%)}
.tk-hero .ic{font-size:13px;font-weight:800;display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.28);border-radius:999px;padding:5px 12px}
.tk-hero h2{margin:12px 0 5px;font-size:19px;font-weight:800;letter-spacing:-.01em;line-height:1.3}
.tk-hero p{margin:0;font-size:13.5px;opacity:.95;line-height:1.55;max-width:34em}
.tk-card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;margin:12px 0;box-shadow:0 2px 12px rgba(22,26,38,.055),0 1px 2px rgba(22,26,38,.04)}
.tk-btn{border:0;background:linear-gradient(135deg,var(--b),var(--v));color:#fff;border-radius:13px;padding:12px 18px;font-size:15px;font-weight:800;cursor:pointer;font-family:inherit;box-shadow:0 3px 10px color-mix(in srgb,var(--b) 28%,transparent);transition:transform .1s,box-shadow .15s,filter .15s}
.tk-btn:hover{filter:brightness(1.05)}
.tk-btn.gh{background:#fff;color:var(--ink);border:1.5px solid var(--line);box-shadow:none}
.tk-btn:active{transform:scale(.97)}
.tk-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.tk-in,.tk-sel{border:1.5px solid var(--line);border-radius:12px;padding:11px 13px;font-size:15px;font-family:inherit;background:#fff;color:var(--ink)}
.tk-in:focus,.tk-sel:focus{outline:none;border-color:var(--b);box-shadow:0 0 0 3px color-mix(in srgb,var(--b) 15%,transparent)}
.tk input[type=range]{accent-color:var(--v)}
.tk-lab{font-size:13px;color:var(--sub);font-weight:700;display:flex;align-items:center;gap:7px}
.tk-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(16px);background:#161A26;color:#fff;padding:11px 18px;border-radius:12px;font-size:14px;opacity:0;pointer-events:none;transition:.25s;z-index:70}
.tk-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
.tk-mono{font-variant-numeric:tabular-nums;font-feature-settings:"tnum"}
</style>"""

PAGES = []

# ───────────────────────── 1. 서버시간 시계
st_html = BASE + """<div class="tk tk-wrap" style="--b:#2563EB;--v:#06B6D4">
<div class="tk-card" style="text-align:center">
  <div class="tk-lab" id="stStatus" style="justify-content:center;margin-bottom:6px">서버 시간 동기화 중…</div>
  <div id="stClock" class="tk-mono" style="font-size:clamp(40px,13vw,86px);font-weight:800;letter-spacing:-.02em;line-height:1;background:linear-gradient(135deg,#2563EB,#7C3AED);-webkit-background-clip:text;background-clip:text;color:transparent">--:--:--<span style="font-size:.42em;color:#7C3AED;-webkit-text-fill-color:#7C3AED">.000</span></div>
  <div id="stDate" style="color:#5B6475;font-size:14px;margin-top:8px"></div>
  <div id="stDiff" style="display:none;font-size:13px;margin-top:8px;font-weight:700"></div>
  <div class="tk-row" style="justify-content:center;margin-top:14px">
    <button class="tk-btn gh" id="stResync">다시 동기화</button>
    <button class="tk-btn gh" id="stFull">전체화면</button>
  </div>
</div>
<div class="tk-card">
  <div class="tk-lab" style="margin-bottom:10px">🎯 목표 시각까지 카운트다운 (수강신청·티켓팅)</div>
  <div class="tk-row">
    <input class="tk-in" id="stTarget" type="time" step="1" style="flex:1;min-width:150px">
    <button class="tk-btn" id="stSet">맞추기</button>
  </div>
  <div class="tk-row" style="flex-wrap:wrap;gap:6px;margin-top:8px">
    <button class="tk-btn gh stPre" data-t="08:00:00" style="padding:6px 11px">08:00</button>
    <button class="tk-btn gh stPre" data-t="09:00:00" style="padding:6px 11px">09:00</button>
    <button class="tk-btn gh stPre" data-t="10:00:00" style="padding:6px 11px">10:00</button>
    <button class="tk-btn gh stPre" data-t="14:00:00" style="padding:6px 11px">14:00</button>
    <button class="tk-btn gh stPre" data-t="20:00:00" style="padding:6px 11px">20:00</button>
    <button class="tk-btn gh" id="stClear" style="padding:6px 11px">해제</button>
  </div>
  <div id="stCount" class="tk-mono" style="display:none;text-align:center;margin-top:14px">
    <div style="font-size:13px;color:#5B6475">남은 시간</div>
    <div id="stLeft" style="font-size:clamp(34px,10vw,64px);font-weight:800;color:#2563EB;line-height:1.1">00:00.000</div>
  </div>
</div>
<div class="tk-toast" id="stToast">알림</div>
</div>"""

st_js = r"""<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var offset=0, synced=false, targetMs=null, beeped=false, lastSec=-1;
  function pad(n,l){n=String(n);while(n.length<(l||2))n='0'+n;return n}
  async function sync(){
    $('stStatus').textContent='서버 시간 동기화 중…';
    try{
      var t0=performance.now();
      var r=await fetch(location.href,{method:'HEAD',cache:'no-store'});
      var t1=performance.now();
      var d=r.headers.get('Date');
      if(!d) throw 0;
      var server=new Date(d).getTime()+(t1-t0)/2; // 왕복 지연 보정
      offset=server-(Date.now());
      synced=true;
      $('stStatus').innerHTML='✅ 서버 시간 동기화됨 (내 폰 시계와 무관하게 정확)';
      var sec=offset/1000, a=Math.abs(sec);
      var d=$('stDiff'); d.style.display='block';
      if(a<0.3){ d.textContent='⌚ 내 기기 시계 오차: 거의 정확 (±'+a.toFixed(1)+'초)'; d.style.color='#1F9D55'; }
      else { d.textContent='⌚ 내 기기 시계가 서버보다 '+a.toFixed(1)+'초 '+(sec>0?'느림':'빠름'); d.style.color=a>2?'#E03131':'#F76707'; }
    }catch(e){ synced=false; $('stStatus').textContent='⚠️ 동기화 실패 — 내 기기 시계로 표시'; }
  }
  var WD=['일','월','화','수','목','금','토'];
  function now(){ return new Date(Date.now()+offset) }
  function tick(){
    var n=now();
    $('stClock').innerHTML=pad(n.getHours())+':'+pad(n.getMinutes())+':'+pad(n.getSeconds())
      +'<span style="font-size:.42em;color:#7C3AED;-webkit-text-fill-color:#7C3AED">.'+pad(n.getMilliseconds(),3)+'</span>';
    $('stDate').textContent=n.getFullYear()+'. '+pad(n.getMonth()+1)+'. '+pad(n.getDate())+' ('+WD[n.getDay()]+')';
    if(targetMs!=null){
      var left=targetMs-(Date.now()+offset);
      if(left<=0){
        $('stLeft').textContent='00:00.000'; $('stLeft').style.color='#1F9D55';
        if(!beeped){beeped=true;try{beep(1320)}catch(e){}; if(navigator.vibrate)navigator.vibrate([200,80,200,80,400]); toast('⏰ 지금입니다!');}
      }else{
        var m=Math.floor(left/60000), s=Math.floor(left%60000/1000), ms=Math.floor(left%1000);
        $('stLeft').textContent=pad(m)+':'+pad(s)+'.'+pad(ms,3);
        $('stLeft').style.color=left<10000?'#E03131':'#2563EB';
        var secLeft=Math.ceil(left/1000);
        if(secLeft<=3&&secLeft!==lastSec){lastSec=secLeft;try{beep(880)}catch(e){};if(navigator.vibrate)navigator.vibrate(60);}
      }
    }
    requestAnimationFrame(tick);
  }
  function beep(f){var c=new(window.AudioContext||window.webkitAudioContext)();var o=c.createOscillator(),g=c.createGain();o.connect(g);g.connect(c.destination);o.frequency.value=f||880;o.start();g.gain.setValueAtTime(.3,c.currentTime);g.gain.exponentialRampToValueAtTime(.001,c.currentTime+.5);o.stop(c.currentTime+.5)}
  function toast(m){var t=$('stToast');t.textContent=m;t.classList.add('on');setTimeout(function(){t.classList.remove('on')},2500)}
  var wl=null;
  async function wake(on){try{if(on){if('wakeLock' in navigator)wl=await navigator.wakeLock.request('screen');}else{if(wl){wl.release();wl=null;}}}catch(e){}}
  document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible'&&(document.fullscreenElement||targetMs!=null))wake(true)});
  document.addEventListener('fullscreenchange',function(){wake(!!document.fullscreenElement||targetMs!=null)});
  $('stResync').addEventListener('click',sync);
  $('stFull').addEventListener('click',function(){var el=document.querySelector('.tk');if(!document.fullscreenElement){(el.requestFullscreen||el.webkitRequestFullscreen).call(el)}else{document.exitFullscreen()}});
  $('stSet').addEventListener('click',function(){
    var v=$('stTarget').value; if(!v){toast('목표 시각을 입력하세요');return}
    var p=v.split(':'); var n=now(); var t=new Date(n); t.setHours(+p[0],+p[1],+(p[2]||0),0);
    if(t.getTime()<(Date.now()+offset)) t.setDate(t.getDate()+1); // 이미 지났으면 내일
    targetMs=t.getTime(); beeped=false; lastSec=-1; $('stCount').style.display='block'; wake(true);
    toast('⏳ '+v+' 까지 카운트다운 시작 · 화면 꺼짐 방지됨');
  });
  Array.prototype.forEach.call(document.querySelectorAll('.stPre'),function(b){
    b.addEventListener('click',function(){ $('stTarget').value=b.getAttribute('data-t'); $('stSet').click(); });
  });
  $('stClear').addEventListener('click',function(){ targetMs=null; $('stCount').style.display='none'; wake(false); toast('카운트다운 해제'); });
  sync(); requestAnimationFrame(tick);
  setInterval(function(){ if(document.visibilityState==='visible') sync(); }, 60000);
})();
</script>"""

PAGES.append(dict(slug='server-time', url='/life/server-time.html', sec=('생활·행정','/life/'), nosafe=True, crumb3=' › 시간',
  warn='', name='서버 시간 시계 (수강신청·티켓팅 밀리초 시계)',
  h1='정확한 <b>서버 시간 시계</b>',
  lead='내 폰 시계가 몇 초 빨라도, 서버 기준 밀리초까지 정확한 시간을 보여줘요. 수강신청·콘서트 티켓팅 정각 맞추기에 딱.',
  desc='수강신청·티켓팅 정각을 위한 밀리초 단위 서버 시간 시계. 내 기기 시계 오차와 무관하게 서버 기준 시간을 표시하고, 목표 시각까지 카운트다운·알림음을 제공하는 무료 도구.',
  tool=(st_html, st_js),
  body=[('왜 "서버 시간"이 중요한가요','<p>수강신청이나 티켓팅은 <b>서버 시계 기준 정각</b>에 열려요. 그런데 내 폰·PC 시계는 보통 몇 초씩 빠르거나 느립니다. 이 시계는 서버에서 받은 시간으로 맞춰, "내 시계로 10시인데 아직 안 열렸다" 같은 실수를 막아줘요.</p>'),
    ('정확하게 쓰는 법','<ol><li>이 페이지를 열면 자동으로 서버 시간에 동기화돼요(1분마다 재동기화).</li><li>목표 시각(예: 10:00:00)을 넣고 <b>맞추기</b>를 누르면 밀리초 카운트다운이 떠요. 08:00·09:00·10:00 같은 자주 쓰는 시각은 버튼 한 번으로.</li><li><b>전체화면</b>으로 크게 띄워두고, 3·2·1 알림음과 진동에 맞춰 0이 되는 순간 새로고침·클릭하세요.</li></ol><p>네트워크 지연을 왕복 시간으로 보정하지만, 1초 미만 오차는 남을 수 있어요. 중요한 예매는 1~2초 여유를 두세요.</p>'),
    ('네이비즘·시계 사이트와 뭐가 다른가요','<p>흔히 쓰는 서버시간 사이트처럼 기준 시간을 밀리초로 보여주는 건 같지만, 이 도구는 <b>내 기기 시계와의 오차(±몇 초, 빠름/느림)</b>를 함께 알려줘요. 그래서 "내 폰이 2초 빠르구나"를 눈으로 확인하고 대비할 수 있어요. 또 목표 시각 카운트다운에 <b>알림음·진동·화면 꺼짐 방지</b>가 들어가 있어, 폰을 들고 대기할 때 편합니다.</p>'),
    ('수강신청·티켓팅 실전 팁','<ul><li>시작 <b>1~2분 전</b>에 페이지를 열어 동기화를 끝내 두세요.</li><li>예매 사이트와 이 시계를 <b>두 화면</b>에 띄워 두고, 카운트다운 0에 맞춰 바로 진입.</li><li>와이파이보다 안정적인 회선을 쓰고, 새로고침은 0이 되는 순간 딱 한 번.</li><li>서버 혼잡으로 1~2초 늦게 열리는 경우도 있으니, 0이어도 안 열리면 짧게 재시도하세요.</li></ul>')],
  faq=[('내 컴퓨터·폰 시계와 왜 달라요?','이 시계는 서버에서 받은 시간으로 맞추기 때문이에요. 내 기기 시계에 오차가 있어도 정확한 기준 시간을 보여주고, 그 오차가 몇 초인지도 함께 표시합니다.'),
    ('밀리초까지 정확한가요?','서버와의 왕복 네트워크 지연을 보정해 최대한 맞추지만, 수백 밀리초 오차는 생길 수 있어요. 아주 치열한 예매는 1초 여유를 권해요.'),
    ('수강신청에 쓰기 좋나요?','네. 목표 시각을 넣으면 밀리초 카운트다운과 3·2·1 알림이 떠서 정각 클릭에 딱이에요. 대학 수강신청·콘서트 티켓팅·한정판 구매에 많이 씁니다.'),
    ('설치해야 하나요?','아니요. 웹페이지라 열기만 하면 돼요. 즐겨찾기 해두면 수강신청·예매 때 바로 쓸 수 있어요.'),
    ('화면이 꺼져도 되나요?','카운트다운 중에는 화면 꺼짐 방지가 켜지지만(지원 기기), 확실하게 하려면 화면을 켜 두세요.')],
  src='<li><a href="https://developer.mozilla.org/ko/docs/Web/API/Performance/now" rel="noopener" target="_blank">MDN — performance.now()</a> · 지연 보정에 사용</li>'))

# ───────────────────────── 2. LED 전광판
led_html = BASE + """<div class="tk tk-wrap" style="--b:#EF4444;--v:#F59E0B">
<div class="tk-card">
  <div class="tk-row"><input class="tk-in" id="ledText" style="flex:1;min-width:180px" placeholder="전광판에 띄울 문구 (예: 생일 축하해!)" value="홍라이프 ♥ 응원합니다"></div>
  <div class="tk-row" style="margin-top:10px">
    <label class="tk-lab">색 <input id="ledColor" type="color" value="#FF2D55" style="width:40px;height:30px;border:0;background:none"></label>
    <label class="tk-lab">배경 <input id="ledBg" type="color" value="#000000" style="width:40px;height:30px;border:0;background:none"></label>
    <label class="tk-lab">속도 <input id="ledSpeed" type="range" min="2" max="30" value="12"></label>
    <label class="tk-lab">크기 <input id="ledSize" type="range" min="40" max="140" value="84"></label>
    <label class="tk-lab"><input type="checkbox" id="ledDotsOn" checked> LED 질감</label>
    <label class="tk-lab"><input type="checkbox" id="ledBlink"> 깜빡임</label>
  </div>
  <div class="tk-row" style="margin-top:10px">
    <button class="tk-btn" id="ledPlay">▶ 전체화면 전광판</button>
  </div>
</div>
<div class="tk-card" style="padding:0;overflow:hidden">
  <div id="ledStage" style="background:#000;height:120px;display:flex;align-items:center;overflow:hidden;border-radius:18px;position:relative">
    <div id="ledMarq" style="white-space:nowrap;font-weight:900;font-size:84px;color:#FF2D55;padding-left:100%;text-shadow:0 0 18px currentColor">홍라이프 ♥ 응원합니다</div>
    <div id="ledDots" style="position:absolute;inset:0;pointer-events:none;background-image:radial-gradient(circle,transparent 48%,rgba(0,0,0,.6) 52%);background-size:7px 7px;mix-blend-mode:multiply"></div>
  </div>
</div>
</div>"""

led_js = r"""<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var marq=$('ledMarq'),stage=$('ledStage');
  var wl=null;
  async function wake(on){try{if(on){if('wakeLock' in navigator)wl=await navigator.wakeLock.request('screen');}else{if(wl){wl.release();wl=null;}}}catch(e){}}
  document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible'&&document.fullscreenElement)wake(true)});
  function apply(){
    marq.textContent=$('ledText').value||' ';
    marq.style.color=$('ledColor').value;
    marq.style.fontSize=(document.fullscreenElement?Math.round($('ledSize').value*1.5):(+$('ledSize').value))+'px';
    stage.style.background=$('ledBg').value;
    var dur=(32-($('ledSpeed').value))/1.2;
    marq.style.animation='none'; void marq.offsetWidth;
    marq.style.animation='ledmove '+dur+'s linear infinite'+($('ledBlink').checked?', ledblink .6s steps(1) infinite':'');
    marq.style.opacity=1;
  }
  if(!document.getElementById('ledkeyframes')){var s=document.createElement('style');s.id='ledkeyframes';s.textContent='@keyframes ledmove{from{transform:translateX(0)}to{transform:translateX(-100%)}}@keyframes ledblink{50%{opacity:.15}}';document.head.appendChild(s)}
  ['ledText','ledColor','ledBg','ledSpeed','ledSize'].forEach(function(id){$(id).addEventListener('input',apply)});
  $('ledBlink').addEventListener('change',apply);
  $('ledDotsOn').addEventListener('change',function(){ $('ledDots').style.display=this.checked?'block':'none'; });
  $('ledPlay').addEventListener('click',function(){
    var el=stage; el.style.height='100vh';
    if(!document.fullscreenElement){(el.requestFullscreen||el.webkitRequestFullscreen).call(el)}else{document.exitFullscreen()}
  });
  document.addEventListener('fullscreenchange',function(){ var fs=!!document.fullscreenElement; if(!fs)stage.style.height='120px'; wake(fs); apply(); });
  apply();
})();
</script>"""

PAGES.append(dict(slug='led-board', url='/life/led-board.html', sec=('생활·행정','/life/'), nosafe=True, crumb3=' › 재미',
  warn='', name='LED 전광판 만들기 (흐르는 글자, 응원·행사용)',
  h1='<b>LED 전광판</b> 만들기',
  lead='문구만 넣으면 흐르는 LED 전광판이 바로 떠요. 콘서트 응원, 행사 안내, 가게 홍보에 전체화면으로.',
  desc='문구·색·속도·깜빡임을 정해 전체화면 흐르는 LED 전광판을 만드는 무료 웹 도구. 콘서트 응원봉 대신, 행사 안내, 가게 홍보 문구에 설치 없이 바로.',
  tool=(led_html, led_js),
  body=[('전광판 문구·색·속도 설정하기','<ol><li>띄울 문구를 입력해요(예: 생일 축하해, 오픈 세일 50%).</li><li>글자색·배경색·흐르는 속도·글자 크기를 고르고, 원하면 깜빡임이나 LED 도트 질감을 켜요.</li><li><b>전체화면 전광판</b>을 누르면 폰·태블릿 화면 가득 글자가 가로로 흐릅니다. 화면 밝기를 최대로 올리면 더 선명해요.</li></ol>'),
    ('행사·매장·부스 안내 전광판으로','<p>흐르는 전광판은 멀리서도 눈에 잘 띄어 짧은 안내에 강해요. <b>부스·행사장</b>에서는 "이쪽으로 오세요", "잠시 후 시작", 매장 앞에서는 "오픈 세일", "신상 입고" 같은 문구를 띄워 두면 작은 입간판이 됩니다. 시끄러운 곳에서 말 대신 "잠깐만요", "여기요"를 띄워 신호로 쓰기도 좋아요. 배경을 검정으로 두고 글자색만 바꾸면 가장 또렷합니다.</p>'),
    ('콘서트·팬미팅 — 가로로 흐르는 응원 메시지','<p>폰을 가로로 눕히고 전체화면을 켠 뒤 들어 올리면, 응원 문구가 길게 흐르며 지나가요. 멤버 이름이나 "앵콜", "사랑해" 같은 짧은 메시지를 큰 글자로 흘려 보내면 멀리 무대에서도 읽혀요. 전체화면이면 화면이 저절로 꺼지지 않게 잡아둬서, 공연 내내 들고 있어도 어두워지지 않습니다. 고정된 네온 글자로 들고 싶다면 <b>네온사인 간판 만들기</b>가 더 맞아요.</p>'),
    ('흐르는 LED 전광판, 왜 멀리서도 잘 보일까','<p>글자가 한 방향으로 흐르면 사람 눈이 움직임을 먼저 잡아내서, 가만히 있는 간판보다 주목도가 높아요. 여기에 <b>LED 도트 질감</b>을 켜면 작은 점으로 쪼갠 진짜 전광판 느낌이 나고, 글자에 번지는 빛이 더해져 어두운 곳에서 특히 또렷합니다. 속도를 낮추면 천천히, 높이면 빠르게 흐르니 읽는 거리와 문구 길이에 맞춰 조절하세요.</p>')],
  faq=[('설치하거나 가입해야 하나요?','아니요. 웹페이지라 열면 바로 써요. 화면 밝기를 최대로 올리면 더 잘 보입니다.'),
    ('콘서트에서 응원 전광판으로 쓸 수 있나요?','네. 전체화면으로 띄우고 폰을 가로로 들면 응원 문구가 흐르는 전광판이 돼요. 글자 크기를 키우면 멀리서도 읽히고, 화면이 저절로 꺼지지 않아 오래 들고 있어도 됩니다.'),
    ('글자를 멈춰서 고정할 수 있나요?','속도를 가장 낮추면 거의 멈춘 듯 아주 천천히 흘러요. 아예 멈춘 글자가 필요하면 네온사인 간판 도구가 더 맞습니다.'),
    ('글자 크기·속도·색을 바꿀 수 있나요?','네. 슬라이더로 크기와 흐르는 속도를, 색상 선택으로 글자색과 배경색을 바꾸고, 깜빡임과 LED 도트 질감도 켤 수 있어요.'),
    ('폰을 가로로 눕혀 써도 되나요?','네. 가로로 돌리고 전체화면을 켜면 문구가 더 길고 시원하게 흐릅니다.'),
    ('여러 줄이나 이모지도 되나요?','한 줄로 흐르는 방식이라 긴 문장도 끊김 없이 이어서 지나가요. 하트·별 같은 이모지도 그대로 띄울 수 있어요.')],
  src='<li><a href="https://developer.mozilla.org/ko/docs/Web/CSS/animation" rel="noopener" target="_blank">MDN — CSS 애니메이션</a></li>'))

# ───────────────────────── 3. 키보드 타건음 ASMR
kb_html = BASE + """<div class="tk tk-wrap" style="--b:#4F46E5;--v:#0EA5E9">
<div class="tk-card">
  <div class="tk-row">
    <label class="tk-lab">축 선택
      <select class="tk-sel" id="kbType">
        <option value="blue">청축 (딸깍, 경쾌)</option>
        <option value="brown">갈축 (도독, 중간)</option>
        <option value="red">적축 (툭툭, 부드러움)</option>
        <option value="silent">저소음 적축 (조용조용)</option>
        <option value="black">흑축 (묵직, 선형)</option>
        <option value="cream">크림 (몽글, 저음)</option>
      </select>
    </label>
    <label class="tk-lab">볼륨 <input id="kbVol" type="range" min="0" max="100" value="70"></label>
  </div>
  <p style="color:#5B6475;font-size:14px;margin:12px 0 0">아래 칸에 타이핑하면 타건음이 나요. 키보드 없이 버튼만 눌러도 돼요.</p>
  <textarea id="kbArea" rows="3" style="width:100%;margin-top:10px;border:1px solid #E4E7EE;border-radius:12px;padding:12px;font-size:15px;font-family:inherit" placeholder="여기에 타이핑…"></textarea>
  <div class="tk-row" style="margin-top:10px;align-items:center">
    <button class="tk-btn" id="kbTap">🔊 한 번 쳐보기</button>
    <button class="tk-btn gh" id="kbSpace">스페이스바 소리</button>
    <span class="tk-mono" style="margin-left:auto;font-size:14px;color:#5B6475">타수 <b id="kbCount" style="color:#2563EB;font-size:18px">0</b> · <b id="kbCpm" style="color:#7C3AED">0</b> 타/분</span>
  </div>
</div>
</div>"""

kb_js = r"""<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var AC=window.AudioContext||window.webkitAudioContext, ctx=null;
  function ac(){ if(!ctx) ctx=new AC(); if(ctx.state==='suspended') ctx.resume(); return ctx }
  // 합성 타건음: 축별로 클릭(노이즈 버스트)+바디(저음 임펄스)
  var PROF={blue:{click:1,freq:2600,body:190,dur:.055},brown:{click:.5,freq:1700,body:150,dur:.06},red:{click:.18,freq:1200,body:130,dur:.07},silent:{click:.08,freq:1000,body:110,dur:.06},black:{click:.12,freq:800,body:115,dur:.08},cream:{click:.25,freq:900,body:95,dur:.085}};
  function vol(){return (+$('kbVol').value)/100}
  function noise(c,dur){var n=Math.floor(c.sampleRate*dur),b=c.createBuffer(1,n,c.sampleRate),d=b.getChannelData(0);for(var i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,2.2);var s=c.createBufferSource();s.buffer=b;return s}
  function hit(space){
    var c=ac(),p=PROF[$('kbType').value],v=vol()*(space?1.15:1);
    // click
    var ns=noise(c,p.dur),hp=c.createBiquadFilter();hp.type='highpass';hp.frequency.value=p.freq*.6;
    var ng=c.createGain();ng.gain.value=.5*p.click*v;
    ns.connect(hp);hp.connect(ng);ng.connect(c.destination);ns.start();
    // body thock
    var o=c.createOscillator(),og=c.createGain();o.type='sine';o.frequency.value=p.body*(space?.8:1);
    og.gain.setValueAtTime(.0001,c.currentTime);og.gain.exponentialRampToValueAtTime(.5*v,c.currentTime+.004);og.gain.exponentialRampToValueAtTime(.0001,c.currentTime+p.dur*1.4);
    o.connect(og);og.connect(c.destination);o.start();o.stop(c.currentTime+p.dur*1.5);
  }
  var cnt=0, times=[];
  function bump(){ cnt++; $('kbCount').textContent=cnt; var now=Date.now(); times.push(now); }
  setInterval(function(){ var cut=Date.now()-60000; while(times.length&&times[0]<cut)times.shift(); $('kbCpm').textContent=times.length; },500);
  $('kbArea').addEventListener('keydown',function(e){ if(e.key==='Backspace'||e.key.length===1||e.key===' '){ hit(e.key===' '); bump(); } });
  // 전역: 다른 입력칸이 아니면 어디서 타이핑해도 소리
  document.addEventListener('keydown',function(e){
    if(e.target===$('kbArea'))return;
    var t=e.target.tagName; if(t==='INPUT'||t==='TEXTAREA'||t==='SELECT')return;
    if(e.metaKey||e.ctrlKey||e.altKey)return;
    if(e.key==='Backspace'||e.key.length===1||e.key===' '){ hit(e.key===' '); bump(); }
  });
  $('kbTap').addEventListener('click',function(){hit(false);bump()});
  $('kbSpace').addEventListener('click',function(){hit(true);bump()});
})();
</script>"""

PAGES.append(dict(slug='keyboard-asmr', url='/life/keyboard-asmr.html', sec=('생활·행정','/life/'), nosafe=True, crumb3=' › 재미',
  warn='', name='기계식 키보드 타건음 ASMR (축별 소리)',
  h1='기계식 <b>키보드 타건음</b> ASMR',
  lead='청축·갈축·적축·크림축 타건음을 브라우저에서 바로. 타이핑하면 소리가 나요. 공부·집중·ASMR용.',
  desc='기계식 키보드 청축·갈축·적축·크림축 타건음을 브라우저에서 합성해 들려주는 무료 ASMR 도구. 타이핑에 맞춰 소리가 나고, 볼륨 조절·스페이스바 소리까지. 설치 없이.',
  tool=(kb_html, kb_js),
  body=[('축별 타건음 고르기 (청축·갈축·적축·흑축·크림축)','<ul><li><b>청축</b> — 딸깍하는 경쾌한 클릭음, 타건감이 가장 확실</li><li><b>갈축</b> — 도독거리는 중간 느낌, 사무실에서도 무난</li><li><b>적축</b> — 툭툭 부드럽고 조용, 저소음 적축은 더 잔잔</li><li><b>흑축</b> — 묵직한 선형, 깊은 저음</li><li><b>크림축</b> — 몽글몽글한 저음, 요즘 가장 인기 있는 소리</li></ul><p>위쪽 선택에서 축을 바꾸면 클릭감과 저음 울림이 달라져요. 취향에 맞는 소리를 찾아 비교해 보세요.</p>'),
    ('키보드 없이도, 어디서 입력해도 소리가 나요','<p>화면의 입력칸에 글을 치면 글자마다 타건음이 울려요. 실제 키보드가 없으면 화면 버튼만 눌러도 되고, 입력칸 밖 어디를 쳐도 소리가 납니다. 소리는 브라우저가 그 자리에서 합성해 내보내므로 음원 다운로드가 없고, 저작권 걱정도 없어요.</p>'),
    ('공부·작업 집중용 백색소음으로','<p>기계식 타건음은 규칙적이고 잔잔해서 <b>집중용 백색소음</b>으로 인기예요. 조용한 정적보다 적당한 소리가 오히려 몰입을 돕는다고 느끼는 사람이 많습니다. 카페 소리나 빗소리 대신 틀어두고, 공부 타이머와 같이 켜 두면 리듬 있게 집중하기 좋아요.</p>'),
    ('타건음 ASMR 영상·방송 배경으로','<p>합성음이라 ASMR 영상, 스트리밍, 공부 라이브의 배경으로 그대로 쓸 수 있어요. <b>분당 타수(CPM)</b>가 실시간으로 표시돼 타자 리듬을 눈으로 확인하며 칠 수 있고, 소리 크기도 조절돼 마이크로 섞어 쓰기 편합니다.</p>')],
  faq=[('진짜 키보드를 녹음한 소리인가요?','아니요. 브라우저가 실시간으로 합성한 소리예요. 그래서 음원 다운로드 없이 바로 나고, 저작권 걱정도 없습니다.'),
    ('어떤 축 소리를 들을 수 있나요?','청축·갈축·적축·저소음 적축·흑축·크림축을 고를 수 있어요. 축마다 클릭감과 저음 울림이 다릅니다.'),
    ('가장 조용한 축은 뭔가요?','저소음 적축과 적축이 가장 잔잔해요. 또렷한 클릭을 원하면 청축, 묵직한 저음을 원하면 흑축·크림축을 골라 보세요.'),
    ('실제 키보드 없이도 되나요?','네. 화면 버튼만 눌러도 소리가 나고, 실제 키보드로 치면 키 입력에 맞춰 소리와 분당 타수가 집계돼요.'),
    ('타건음이 안 들려요.','휴대폰 무음 모드를 끄고, 화면을 한 번 터치(또는 버튼 클릭)한 뒤 다시 입력해 보세요. 브라우저는 사용자가 한 번 누른 뒤에야 소리를 낼 수 있어요.'),
    ('내 영상·방송에 넣어도 되나요?','네. 합성음이라 영상·스트리밍 배경으로 자유롭게 쓸 수 있어요.')],
  src='<li><a href="https://developer.mozilla.org/ko/docs/Web/API/Web_Audio_API" rel="noopener" target="_blank">MDN — Web Audio API</a> · 소리 합성</li>'))

# ───────────────────────── 4. 소음·데시벨 측정기
nm_html = BASE + """<div class="tk tk-wrap" style="--b:#0D9488;--v:#F59E0B">
<div class="tk-card" style="text-align:center">
  <div id="nmVal" class="tk-mono" style="font-size:clamp(46px,15vw,96px);font-weight:800;line-height:1;background:linear-gradient(135deg,#2563EB,#7C3AED);-webkit-background-clip:text;background-clip:text;color:transparent">--<span style="font-size:.35em;color:#5B6475;-webkit-text-fill-color:#5B6475"> dB</span></div>
  <div id="nmLabel" style="font-weight:800;margin-top:4px;color:#5B6475">마이크를 켜면 측정이 시작돼요</div>
  <div style="height:12px;background:#EEF0F6;border-radius:8px;overflow:hidden;margin:16px 0 6px"><div id="nmBar" style="height:100%;width:0;background:linear-gradient(90deg,#1F9D55,#FBBF24,#E03131);transition:width .08s"></div></div>
  <div class="tk-row" style="justify-content:space-between;font-size:12px;color:#8A90A0"><span>조용함 30</span><span>대화 60</span><span>시끄러움 80</span><span>위험 100+</span></div>
  <canvas id="nmSpark" height="56" style="width:100%;height:56px;margin-top:12px;background:#FAFBFF;border-radius:10px;display:block"></canvas>
  <div class="tk-row" style="justify-content:center;gap:18px;margin-top:14px">
    <div><div style="font-size:12px;color:#5B6475">최대</div><b id="nmMax" class="tk-mono" style="font-size:22px">--</b></div>
    <div><div style="font-size:12px;color:#5B6475">평균</div><b id="nmAvg" class="tk-mono" style="font-size:22px">--</b></div>
    <div><div style="font-size:12px;color:#5B6475">측정 시간</div><b id="nmTime" class="tk-mono" style="font-size:22px">0:00</b></div>
  </div>
  <div class="tk-row" style="justify-content:center;margin-top:14px">
    <button class="tk-btn" id="nmStart">🎙️ 측정 시작</button>
    <button class="tk-btn gh" id="nmReset">초기화</button>
  </div>
</div>
</div>"""

nm_js = r"""<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var running=false, stream=null, raf=null, maxV=0, sum=0, cnt=0, wl=null, hist=[], t0=0;
  function spark(){ var cv=$('nmSpark'),x=cv.getContext('2d'),W=cv.width=cv.offsetWidth,H=cv.height; x.clearRect(0,0,W,H);
    if(hist.length<2)return; var n=hist.length, step=W/Math.max(1,n-1);
    x.beginPath(); for(var i=0;i<n;i++){ var y=H-((hist[i]-25)/95)*H; i?x.lineTo(i*step,y):x.moveTo(0,y); }
    x.strokeStyle='#7C3AED'; x.lineWidth=2; x.stroke();
    x.lineTo(W,H); x.lineTo(0,H); x.closePath(); x.fillStyle='rgba(124,58,237,.10)'; x.fill();
  }
  async function wake(on){try{if(on){if('wakeLock' in navigator)wl=await navigator.wakeLock.request('screen');}else{if(wl){wl.release();wl=null;}}}catch(e){}}
  document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible'&&running)wake(true)});
  function lab(db){ if(db<35)return['매우 조용','#1F9D55']; if(db<50)return['조용함','#1F9D55']; if(db<65)return['보통 대화','#2563EB']; if(db<80)return['다소 시끄러움','#FBBF24']; if(db<95)return['시끄러움','#F76707']; return['매우 큼·위험','#E03131'] }
  async function start(){
    if(running){ stop(); return }
    try{ stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false}}); }
    catch(e){ $('nmLabel').textContent='마이크 권한이 필요해요. 브라우저에서 허용해 주세요.'; return }
    var c=new(window.AudioContext||window.webkitAudioContext)();
    var src=c.createMediaStreamSource(stream), an=c.createAnalyser(); an.fftSize=2048; src.connect(an);
    var buf=new Float32Array(an.fftSize);
    running=true; wake(true); t0=Date.now(); $('nmStart').textContent='⏹ 멈추기';
    (function loop(){
      an.getFloatTimeDomainData(buf);
      var s=0; for(var i=0;i<buf.length;i++) s+=buf[i]*buf[i];
      var rms=Math.sqrt(s/buf.length);
      var db=20*Math.log10(rms||1e-7)+94; // 대략적 보정(상대값)
      db=Math.max(25,Math.min(120,db));
      var l=lab(db); $('nmVal').innerHTML=Math.round(db)+'<span style="font-size:.35em;color:#5B6475;-webkit-text-fill-color:#5B6475"> dB</span>';
      $('nmLabel').textContent=l[0]; $('nmLabel').style.color=l[1];
      $('nmBar').style.width=Math.min(100,(db-25)/95*100)+'%';
      if(db>maxV)maxV=db; sum+=db; cnt++;
      $('nmMax').textContent=Math.round(maxV); $('nmAvg').textContent=Math.round(sum/cnt);
      if(cnt%4===0){ hist.push(db); if(hist.length>120)hist.shift(); spark();
        var el=Math.floor((Date.now()-t0)/1000); $('nmTime').textContent=Math.floor(el/60)+':'+('0'+(el%60)).slice(-2); }
      raf=requestAnimationFrame(loop);
    })();
  }
  function stop(){ running=false; wake(false); if(raf)cancelAnimationFrame(raf); if(stream)stream.getTracks().forEach(function(t){t.stop()}); $('nmStart').textContent='🎙️ 측정 시작'; }
  $('nmStart').addEventListener('click',start);
  $('nmReset').addEventListener('click',function(){maxV=0;sum=0;cnt=0;hist=[];t0=Date.now();$('nmMax').textContent='--';$('nmAvg').textContent='--';$('nmTime').textContent='0:00';spark()});
})();
</script>"""

PAGES.append(dict(slug='noise-meter', url='/life/noise-meter.html', sec=('생활·행정','/life/'), nosafe=True, crumb3=' › 측정',
  warn='측정값은 기기 마이크 기준의 참고용 상대값이에요. 법적 소음 측정(층간소음 분쟁 등)에는 공인 측정기를 쓰세요.',
  name='소음 측정기 (데시벨 dB 측정, 층간소음)',
  h1='<b>소음·데시벨 측정기</b>',
  lead='마이크로 주변 소음을 데시벨(dB)로 바로 측정해요. 층간소음·작업환경·수면환경 확인용.',
  desc='휴대폰·PC 마이크로 주변 소음을 데시벨(dB)로 실시간 측정하는 무료 도구. 최대·평균, 소음 수준 안내(조용함·대화·시끄러움), 층간소음·작업환경 참고용.',
  tool=(nm_html, nm_js),
  body=[('데시벨(dB) 기준 잡기','<ul><li><b>30~40</b> 도서관·조용한 방</li><li><b>50~60</b> 일상 대화</li><li><b>70~80</b> 번화가·청소기</li><li><b>85+</b> 오래 들으면 청력에 해로움</li><li><b>100+</b> 공사장·콘서트, 위험</li></ul>'),
    ('정확도와 한계','<p>웹 마이크는 기기마다 감도가 달라, 이 값은 <b>절대 수치가 아니라 상대적 참고값</b>이에요. 같은 기기에서 "조용할 때 vs 시끄러울 때"를 비교하는 용도로 좋아요. 층간소음 분쟁 증거 같은 공식 측정에는 공인 소음계가 필요합니다.</p>'),
    ('이럴 때 써요','<ul><li><b>층간소음·생활소음</b> 체감 확인 — 조용한 시간대와 비교</li><li><b>수면·공부 환경</b>이 충분히 조용한지 점검</li><li><b>카페·사무실</b> 소음이 대화에 방해되는 수준인지</li><li>아기 방·회의실 등 <b>정숙이 필요한 공간</b> 모니터링</li></ul><p>측정 중에는 실시간 <b>추이 그래프</b>와 <b>최대·평균·측정 시간</b>이 함께 표시돼, 소리가 언제 튀었는지 눈으로 볼 수 있어요. 화면 꺼짐 방지가 켜져 장시간 측정도 편합니다.</p>')],
  faq=[('마이크 권한이 꼭 필요한가요?','네. 소음을 들어야 측정할 수 있어서 마이크 허용이 필요해요. 소리는 기기 밖으로 전송되지 않고 측정에만 쓰여요.'),
    ('데시벨(dB)은 어느 정도가 시끄러운 건가요?','30~40은 도서관, 50~60은 일상 대화, 70~80은 번화가·청소기, 85 이상은 오래 들으면 청력에 해롭고, 100 이상은 공사장·콘서트 수준이에요.'),
    ('왜 다른 소음계와 값이 달라요?','기기 마이크 감도 차이 때문이에요. 공인 측정이 아닌 참고용으로 봐주세요.'),
    ('층간소음 신고에 쓸 수 있나요?','참고는 되지만 법적 증거로는 부족해요. 정식 측정은 한국환경공단·전문 업체의 공인 측정을 이용하세요.')],
  src='<li><a href="https://developer.mozilla.org/ko/docs/Web/API/AnalyserNode" rel="noopener" target="_blank">MDN — AnalyserNode</a> · 음량 분석</li>'))

# ───────────────────────── 5. 사진 글자 추출·번역 (OCR)
ocr_html = BASE + """<div class="tk tk-wrap" style="--b:#4F46E5;--v:#7C3AED">
<div class="tk-card">
  <label id="ocrDrop" style="display:block;border:2px dashed #C6CDE6;border-radius:14px;padding:26px;text-align:center;cursor:pointer;color:#5B6475">
    📷 <b>사진을 올리거나·끌어다 놓거나·여기를 누르세요</b><br><span style="font-size:13px">사진 속 글자를 뽑아내고, 원하면 번역까지 · 캡처는 <b>Ctrl+V</b>, 파일은 <b>드래그&드롭</b></span>
    <input id="ocrFile" type="file" accept="image/*" hidden>
  </label>
  <img id="ocrPrev" style="display:none;max-width:100%;border-radius:12px;margin-top:12px">
  <div class="tk-row" style="margin-top:12px">
    <label class="tk-lab">글자 언어
      <select class="tk-sel" id="ocrLang"><option value="kor+eng">한국어+영어</option><option value="eng">영어</option><option value="jpn">일본어</option><option value="chi_sim">중국어</option></select>
    </label>
    <button class="tk-btn" id="ocrRun" disabled>글자 추출</button>
  </div>
  <div id="ocrProg" style="display:none;font-size:13px;color:#5B6475;margin-top:10px">인식 준비 중…</div>
  <textarea id="ocrText" rows="4" style="width:100%;margin-top:12px;border:1px solid #E4E7EE;border-radius:12px;padding:12px;font-size:15px;font-family:inherit;display:none" placeholder="추출된 글자가 여기에…"></textarea>
  <div class="tk-row" id="ocrActions" style="margin-top:10px;display:none;align-items:center">
    <button class="tk-btn gh" id="ocrCopy">글자 복사</button>
    <span id="ocrCount" style="font-size:13px;color:#8A90A0"></span>
    <label class="tk-lab">번역
      <select class="tk-sel" id="ocrTo"><option value="ko">한국어로</option><option value="en">영어로</option><option value="ja">일본어로</option><option value="zh-CN">중국어로</option></select>
    </label>
    <button class="tk-btn" id="ocrTrans">번역하기</button>
  </div>
  <textarea id="ocrTr" rows="4" style="width:100%;margin-top:10px;border:1px solid #E4E7EE;border-radius:12px;padding:12px;font-size:15px;font-family:inherit;display:none;background:#F5F3FE" readonly></textarea>
</div>
<div class="tk-toast" id="ocrToast">복사됐어요</div>
</div>"""

ocr_js = r"""<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var imgData=null, T=null;
  function toast(m){var t=$('ocrToast');t.textContent=m;t.classList.add('on');setTimeout(function(){t.classList.remove('on')},1500)}
  function loadTess(cb){ if(window.Tesseract)return cb(); var s=document.createElement('script'); s.src='https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js'; s.onload=cb; s.onerror=function(){$('ocrProg').textContent='인식 엔진을 불러오지 못했어요. 잠시 후 다시 시도하세요.'}; document.head.appendChild(s) }
  function loadFile(f){ if(!f)return; var r=new FileReader();
    r.onload=function(){ imgData=r.result; $('ocrPrev').src=imgData; $('ocrPrev').style.display='block'; $('ocrRun').disabled=false; toast('사진을 불러왔어요'); };
    r.readAsDataURL(f);
  }
  $('ocrFile').addEventListener('change',function(e){ loadFile(e.target.files[0]); });
  window.addEventListener('paste',function(e){
    var items=(e.clipboardData||{}).items||[];
    for(var i=0;i<items.length;i++){ if(items[i].type&&items[i].type.indexOf('image')===0){ loadFile(items[i].getAsFile()); e.preventDefault(); return; } }
  });
  var dz=$('ocrDrop');
  ['dragenter','dragover'].forEach(function(ev){dz.addEventListener(ev,function(e){e.preventDefault();dz.style.borderColor='#2563EB';dz.style.background='#F0F4FF';})});
  ['dragleave','drop'].forEach(function(ev){dz.addEventListener(ev,function(e){e.preventDefault();dz.style.borderColor='#C6CDE6';dz.style.background='';})});
  dz.addEventListener('drop',function(e){ var f=(e.dataTransfer&&e.dataTransfer.files||[])[0]; if(f&&/^image\//.test(f.type))loadFile(f); });
  $('ocrRun').addEventListener('click',function(){
    if(!imgData)return;
    $('ocrProg').style.display='block'; $('ocrProg').textContent='인식 엔진 불러오는 중…'; $('ocrRun').disabled=true;
    loadTess(function(){
      $('ocrProg').textContent='글자 인식 중… (처음엔 언어 데이터 받느라 조금 걸려요)';
      Tesseract.recognize(imgData,$('ocrLang').value,{logger:function(m){ if(m.status==='recognizing text') $('ocrProg').textContent='글자 인식 중… '+Math.round(m.progress*100)+'%'; }})
      .then(function(res){
        $('ocrProg').style.display='none'; $('ocrRun').disabled=false;
        var t=(res.data.text||'').trim();
        $('ocrText').value=t||'(글자를 찾지 못했어요. 더 또렷한 사진으로 시도해 보세요.)';
        $('ocrText').style.display='block'; $('ocrActions').style.display='flex';
        function cc(){var v=$('ocrText').value;$('ocrCount').textContent=v.replace(/\s/g,'').length+'자 · 공백포함 '+v.length+'자';}
        cc(); $('ocrText').oninput=cc;
      }).catch(function(){ $('ocrProg').textContent='인식에 실패했어요. 다른 사진으로 시도해 보세요.'; $('ocrRun').disabled=false; });
    });
  });
  $('ocrCopy').addEventListener('click',function(){var v=$('ocrText').value;navigator.clipboard&&navigator.clipboard.writeText(v).then(function(){toast('복사됐어요')},function(){});});
  $('ocrTrans').addEventListener('click',function(){
    var q=$('ocrText').value.trim(); if(!q)return;
    $('ocrTr').style.display='block'; $('ocrTr').value='번역 중…';
    fetch('https://api.mymemory.translated.net/get?q='+encodeURIComponent(q.slice(0,480))+'&langpair=autodetect|'+$('ocrTo').value)
      .then(function(r){return r.json()})
      .then(function(d){ $('ocrTr').value=(d.responseData&&d.responseData.translatedText)||'번역 결과를 받지 못했어요.'; })
      .catch(function(){ $('ocrTr').value='번역 서비스에 연결하지 못했어요. 잠시 후 다시 시도하세요.'; });
  });
})();
</script>"""

PAGES.append(dict(slug='photo-ocr', url='/image/photo-ocr.html', sec=('이미지·디자인','/image/'), nosafe=True, crumb3=' › 사진 글자',
  warn='사진은 기기에서만 처리되고 서버로 올라가지 않아요. 번역은 외부 무료 번역 서비스를 거칩니다.',
  name='사진 글자 추출·번역 (이미지 OCR)',
  h1='사진 속 <b>글자 추출·번역</b>',
  lead='사진이나 캡처를 올리면 그 안의 글자를 뽑아내고, 원하면 번역까지 해줘요. 메뉴판·간판·문서 사진에.',
  desc='사진·캡처 이미지 속 글자를 인식해 텍스트로 추출(OCR)하고 번역까지 해주는 무료 웹 도구. 한국어·영어·일본어·중국어 지원, 메뉴판·간판·외국어 문서 사진에. 설치 없이 브라우저에서.',
  tool=(ocr_html, ocr_js),
  body=[('이렇게 쓰세요','<ol><li>글자가 있는 사진을 올려요(메뉴판·간판·문서 캡처 등).</li><li>글자 언어를 고르고 <b>글자 추출</b>을 누르면 텍스트가 나와요.</li><li>필요하면 번역할 언어를 골라 <b>번역하기</b>.</li></ol><p>처음 한 번은 인식용 언어 데이터를 받느라 조금 걸릴 수 있어요. 이후엔 빨라집니다.</p>'),
    ('잘 되는 팁','<ul><li>글자가 <b>또렷하고 수평</b>인 사진일수록 정확해요.</li><li>그림자·반사가 적게, 글자가 크게 나오게 찍으세요.</li><li>손글씨·디자인 글씨체는 인식률이 떨어질 수 있어요.</li><li>화면 캡처는 파일을 올리지 않고 <b>Ctrl+V로 바로 붙여넣기</b>, 파일은 <b>드래그&드롭</b>도 돼요.</li></ul>'),
    ('이럴 때 편해요','<ul><li><b>메뉴판·간판</b> 사진에서 글자만 뽑아 메모·번역</li><li>종이 <b>문서·영수증</b>을 찍어 텍스트로 옮겨 적기(타이핑 대신)</li><li><b>외국어</b> 안내문·포스터를 찍어 바로 번역</li><li>이미지 속 <b>전화번호·주소</b> 복사</li></ul><p>인식한 글자는 복사하거나 한국어·영어·일본어·중국어로 번역할 수 있고, 글자 수도 함께 보여줘요. 사진은 서버로 올라가지 않고 내 기기에서 인식됩니다.</p>')],
  faq=[('사진이 서버로 올라가나요?','아니요. 글자 인식은 내 기기(브라우저) 안에서 처리돼요. 번역을 누를 때만 추출된 글자 텍스트가 무료 번역 서비스로 전송됩니다.'),
    ('어떤 언어를 인식하나요?','한국어·영어·일본어·중국어를 지원해요. 인식한 글자는 원하는 언어로 번역할 수도 있어요.'),
    ('캡처 이미지도 되나요?','네. 화면 캡처는 Ctrl+V로 바로 붙여넣고, 파일은 끌어다 놓거나 눌러서 올리면 됩니다.'),
    ('번역 품질은 어떤가요?','무료 번역 서비스를 쓰기 때문에 간단한 문장은 괜찮지만, 긴 문장·전문 용어는 완벽하지 않을 수 있어요.'),
    ('손글씨도 되나요?','인쇄된 또렷한 글자에 최적화돼 있어요. 손글씨·흘림체는 인식률이 낮습니다.')],
  src='<li><a href="https://github.com/naptha/tesseract.js" rel="noopener" target="_blank">Tesseract.js (Apache-2.0)</a> · 브라우저 글자 인식</li><li><a href="https://mymemory.translated.net/" rel="noopener" target="_blank">MyMemory</a> · 무료 번역 API</li>'))

# ───────────────────────── 6. 카메라 거울
mir_html = BASE + """<div class="tk tk-wrap" style="--b:#06B6D4;--v:#3B82F6">
<div class="tk-card" style="padding:0;overflow:hidden;background:#000">
  <div style="position:relative">
    <video id="mirVid" playsinline autoplay muted style="width:100%;display:block;transform:scaleX(-1)"></video>
    <div id="mirGrid" style="position:absolute;inset:0;pointer-events:none;display:none;background-image:linear-gradient(rgba(255,255,255,.4) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.4) 1px,transparent 1px);background-size:33.33% 33.33%"></div>
    <div id="mirHint" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:#fff;font-size:15px;text-align:center;padding:30px">카메라를 켜면 거울로 쓸 수 있어요</div>
  </div>
</div>
<div class="tk-card">
  <div class="tk-row">
    <button class="tk-btn" id="mirStart">🪞 거울 켜기</button>
    <button class="tk-btn gh" id="mirShot">📸 사진 저장</button>
    <button class="tk-btn gh" id="mirGridBtn">⊞ 격자</button>
    <button class="tk-btn gh" id="mirFlip">좌우 반전</button>
    <button class="tk-btn gh" id="mirSwitch">전/후면 전환</button>
    <button class="tk-btn gh" id="mirFull">전체화면</button>
  </div>
  <div class="tk-row" style="margin-top:12px">
    <label class="tk-lab" style="flex:1">🔍 확대 <input id="mirZoom" type="range" min="100" max="300" value="100" style="flex:1"></label>
  </div>
  <div class="tk-row" style="margin-top:8px">
    <label class="tk-lab" style="flex:1">☀️ 밝기 <input id="mirBri" type="range" min="50" max="180" value="100" style="flex:1"></label>
  </div>
</div>
</div>"""

mir_js = r"""<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var v=$('mirVid'), stream=null, facing='user', flip=true, wl=null;
  async function wake(on){try{if(on){if('wakeLock' in navigator)wl=await navigator.wakeLock.request('screen');}else{if(wl){wl.release();wl=null;}}}catch(e){}}
  document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible'&&stream)wake(true)});
  async function start(){
    try{ if(stream)stream.getTracks().forEach(function(t){t.stop()});
      stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:facing},audio:false});
      v.srcObject=stream; $('mirHint').style.display='none'; wake(true);
    }catch(e){ $('mirHint').textContent='카메라 권한이 필요해요. 브라우저에서 허용해 주세요.'; }
  }
  function shot(){
    if(!stream){return}
    var cv=document.createElement('canvas'); cv.width=v.videoWidth||720; cv.height=v.videoHeight||1280;
    var x=cv.getContext('2d');
    if(flip){x.translate(cv.width,0);x.scale(-1,1);}
    x.drawImage(v,0,0,cv.width,cv.height);
    var a=document.createElement('a'); a.download='mirror-'+Date.now()+'.png'; a.href=cv.toDataURL('image/png'); a.click();
  }
  function css(){ v.style.transform='scaleX('+(flip?-1:1)+') scale('+((+$('mirZoom').value)/100)+')'; v.style.filter='brightness('+((+$('mirBri').value)/100)+')'; }
  $('mirStart').addEventListener('click',start);
  $('mirShot').addEventListener('click',shot);
  $('mirGridBtn').addEventListener('click',function(){var g=$('mirGrid');g.style.display=g.style.display==='none'?'block':'none';this.classList.toggle('gh')});
  $('mirFlip').addEventListener('click',function(){flip=!flip;css()});
  $('mirSwitch').addEventListener('click',function(){facing=facing==='user'?'environment':'user';flip=(facing==='user');start();css()});
  $('mirZoom').addEventListener('input',css); $('mirBri').addEventListener('input',css);
  $('mirFull').addEventListener('click',function(){var el=v.parentElement;if(!document.fullscreenElement){(el.requestFullscreen||el.webkitRequestFullscreen).call(el)}else{document.exitFullscreen()}});
  css();
})();
</script>"""

PAGES.append(dict(slug='mirror', url='/life/mirror.html', sec=('생활·행정','/life/'), nosafe=True, crumb3=' › 생활',
  warn='영상은 기기에서만 보여지고 어디에도 저장·전송되지 않아요.',
  name='카메라 거울 (셀카 거울, 확대·밝기)',
  h1='<b>카메라 거울</b>',
  lead='앞 카메라를 거울처럼. 확대·밝기 조절로 메이크업·렌즈·앞니 확인에 편해요. 설치 없이 바로.',
  desc='휴대폰·노트북 앞 카메라를 거울로 쓰는 무료 웹 도구. 확대·밝기·좌우반전·전후면 전환으로 메이크업·콘택트렌즈·치아·머리 확인에. 영상은 저장·전송되지 않아요.',
  tool=(mir_html, mir_js),
  body=[('이럴 때 좋아요','<ul><li>메이크업 고치기, 앞머리·눈썹 정리</li><li>콘택트렌즈 착용·확인</li><li>이에 뭐 꼈나 확대해서 보기</li><li>밝기를 올려 어두운 곳에서도 또렷하게</li></ul>'),
    ('확대·밝기 활용','<p>확대 슬라이더로 얼굴 일부를 크게 보고, 밝기를 올리면 어두운 실내에서도 잘 보여요. 전체화면으로 띄우면 더 큰 거울이 됩니다. 앞·뒤 카메라도 전환할 수 있고, <b>격자 가이드</b>를 켜면 수평·구도 맞추기에 좋아요. 마음에 드는 순간은 <b>📸 사진 저장</b>으로 캡처할 수 있어요.</p>'),
    ('손거울 대신 쓰는 순간들','<ul><li>밖에서 급히 <b>메이크업·앞머리</b> 확인할 때</li><li><b>콘택트렌즈</b> 끼거나 눈에 뭐 들어갔나 확대해서 볼 때</li><li>식사 후 <b>이에 뭐 꼈나</b> 크게 확인</li><li>어두운 곳에서 밝기를 올려 <b>조명 거울</b>처럼</li><li>옷·헤어 <b>뒷모습</b>을 후면 카메라로 확인</li></ul><p>휴대폰·노트북 카메라만 있으면 설치 없이 바로 큰 거울이 돼요. 영상은 저장·전송되지 않고 화면에만 보입니다.</p>')],
  faq=[('카메라 영상이 저장되나요?','아니요. 화면에만 보이고 저장·전송되지 않아요. 카메라 권한은 거울로 보여주기 위해서만 쓰입니다. 단, 직접 누른 "사진 저장"은 내 기기에만 내려받아져요.'),
    ('확대나 밝기 조절이 되나요?','네. 확대·밝기 슬라이더가 있어 메이크업·렌즈 확인에 좋고, 격자 가이드와 좌우 반전도 됩니다.'),
    ('노트북에서도 되나요?','네. 웹캠이 있으면 노트북·PC에서도 거울로 쓸 수 있어요.'),
    ('화면이 안 떠요.','카메라 권한을 허용했는지 확인하고, 다른 앱이 카메라를 쓰고 있으면 종료한 뒤 다시 켜보세요.')],
  src='<li><a href="https://developer.mozilla.org/ko/docs/Web/API/MediaDevices/getUserMedia" rel="noopener" target="_blank">MDN — getUserMedia</a> · 카메라 접근</li>'))

# ───────────────────────── 7. 전체화면 큰 타이머·스톱워치
tm_html = BASE + """<div class="tk tk-wrap">
<div class="tk-card">
  <div class="tk-row" style="gap:6px">
    <button class="tk-btn" id="tmTabT" style="flex:1">⏲️ 타이머</button>
    <button class="tk-btn gh" id="tmTabS" style="flex:1">⏱️ 스톱워치</button>
  </div>
</div>
<div class="tk-card" id="tmStage" style="text-align:center;padding:30px 16px">
  <div id="tmProgWrap" style="height:8px;background:#EEF0F6;border-radius:6px;overflow:hidden;margin:0 0 20px;display:none"><div id="tmProg" style="height:100%;width:100%;background:linear-gradient(90deg,#2563EB,#7C3AED);transition:width .25s linear"></div></div>
  <div id="tmDisp" class="tk-mono" style="font-size:clamp(52px,20vw,140px);font-weight:800;line-height:1;letter-spacing:-.03em;background:linear-gradient(135deg,#2563EB,#7C3AED);-webkit-background-clip:text;background-clip:text;color:transparent">00:00</div>
  <div id="tmSet" class="tk-row" style="justify-content:center;margin-top:16px">
    <input class="tk-in tk-mono" id="tmMin" type="number" min="0" max="999" value="5" style="width:80px;text-align:center"> 분
    <input class="tk-in tk-mono" id="tmSec" type="number" min="0" max="59" value="0" style="width:80px;text-align:center"> 초
  </div>
  <div id="tmChips" class="tk-row" style="justify-content:center;flex-wrap:wrap;gap:6px;margin-top:10px">
    <button class="tk-btn gh tmPre" data-m="1" style="padding:7px 12px">1분</button>
    <button class="tk-btn gh tmPre" data-m="3" style="padding:7px 12px">3분(라면)</button>
    <button class="tk-btn gh tmPre" data-m="5" style="padding:7px 12px">5분</button>
    <button class="tk-btn gh tmPre" data-m="10" style="padding:7px 12px">10분</button>
    <button class="tk-btn gh tmPre" data-m="25" style="padding:7px 12px">25분(집중)</button>
    <button class="tk-btn gh tmPre" data-m="30" style="padding:7px 12px">30분</button>
  </div>
  <div class="tk-row" style="justify-content:center;margin-top:18px">
    <button class="tk-btn" id="tmStart">시작</button>
    <button class="tk-btn gh" id="tmReset">초기화</button>
    <button class="tk-btn gh" id="tmFull">전체화면</button>
  </div>
  <div id="tmLaps" style="margin-top:14px;font-size:14px;color:#5B6475"></div>
</div>
</div>"""

tm_js = r"""<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var mode='timer', running=false, t0=0, acc=0, raf=null, targetMs=0, laps=[], done=false, wl=null;
  async function wake(on){try{if(on){if('wakeLock' in navigator)wl=await navigator.wakeLock.request('screen');}else{if(wl){wl.release();wl=null;}}}catch(e){}}
  document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible'&&running)wake(true)});
  function pad(n){n=String(n);return n.length<2?'0'+n:n}
  function fmt(ms,showMs){ms=Math.max(0,ms);var m=Math.floor(ms/60000),s=Math.floor(ms%60000/1000),c=Math.floor(ms%1000/10);return pad(m)+':'+pad(s)+(showMs?'<span style="font-size:.4em">.'+pad(c)+'</span>':'')}
  function beep(){try{var c=new(window.AudioContext||window.webkitAudioContext)();[0,.25,.5].forEach(function(d){var o=c.createOscillator(),g=c.createGain();o.connect(g);g.connect(c.destination);o.frequency.value=880;o.start(c.currentTime+d);g.gain.setValueAtTime(.3,c.currentTime+d);g.gain.exponentialRampToValueAtTime(.001,c.currentTime+d+.2);o.stop(c.currentTime+d+.2)})}catch(e){}}
  function render(){
    if(mode==='timer'){ var left=targetMs-(performance.now()-t0+acc); $('tmDisp').innerHTML=fmt(left,false);
      if(targetMs>0){ $('tmProgWrap').style.display='block'; var r=Math.max(0,Math.min(1,left/targetMs)); $('tmProg').style.width=(r*100)+'%'; $('tmProg').style.background=left<10000?'#E03131':'linear-gradient(90deg,#2563EB,#7C3AED)'; }
      if(left<=0&&running&&!done){done=true;running=false;wake(false);$('tmStart').textContent='시작';$('tmDisp').style.filter='none';beep();flash();if(navigator.vibrate)navigator.vibrate([200,100,200,100,400]);}
    } else { $('tmDisp').innerHTML=fmt(performance.now()-t0+acc,true); }
    if(running)raf=requestAnimationFrame(render);
  }
  function flash(){var s=$('tmStage');var n=0;var iv=setInterval(function(){s.style.background=(n%2?'#FFE3E3':'#fff');if(++n>6){clearInterval(iv);s.style.background='#fff'}},250)}
  function setMode(m){ mode=m; running=false; acc=0; done=false; if(raf)cancelAnimationFrame(raf);
    $('tmTabT').className='tk-btn'+(m==='timer'?'':' gh'); $('tmTabS').className='tk-btn'+(m==='stopwatch'?'':' gh');
    $('tmSet').style.display=m==='timer'?'flex':'none'; $('tmChips').style.display=m==='timer'?'flex':'none'; $('tmProgWrap').style.display='none'; $('tmStart').textContent='시작'; $('tmLaps').innerHTML=''; laps=[];
    $('tmDisp').innerHTML=m==='timer'?'00:00':'00:00<span style="font-size:.4em">.00</span>';
  }
  $('tmTabT').addEventListener('click',function(){setMode('timer')});
  $('tmTabS').addEventListener('click',function(){setMode('stopwatch')});
  Array.prototype.forEach.call(document.querySelectorAll('.tmPre'),function(b){
    b.addEventListener('click',function(){ if(mode!=='timer')setMode('timer'); $('tmMin').value=b.getAttribute('data-m'); $('tmSec').value=0; running=false;done=false;acc=0; if(raf)cancelAnimationFrame(raf); $('tmStart').textContent='시작'; $('tmDisp').innerHTML=pad(b.getAttribute('data-m'))+':00'; });
  });
  $('tmStart').addEventListener('click',function(){
    if(mode==='timer'){
      if(!running){ if(done||acc===0){targetMs=((+$('tmMin').value)*60+(+$('tmSec').value))*1000; acc=0; done=false;} t0=performance.now(); running=true; wake(true); $('tmStart').textContent='일시정지'; render(); }
      else { running=false; wake(false); acc+=performance.now()-t0; $('tmStart').textContent='계속'; if(raf)cancelAnimationFrame(raf); }
    } else {
      if(!running){ t0=performance.now(); running=true; wake(true); $('tmStart').textContent='랩/정지'; render(); }
      else { laps.push(performance.now()-t0+acc); $('tmLaps').innerHTML=laps.map(function(l,i){return '랩 '+(i+1)+' · '+fmt(l,true)}).reverse().join('<br>'); }
    }
  });
  $('tmReset').addEventListener('click',function(){running=false;wake(false);acc=0;done=false;laps=[];if(raf)cancelAnimationFrame(raf);setMode(mode)});
  $('tmFull').addEventListener('click',function(){var el=$('tmStage');if(!document.fullscreenElement){(el.requestFullscreen||el.webkitRequestFullscreen).call(el)}else{document.exitFullscreen()}});
})();
</script>"""

PAGES.append(dict(slug='big-timer', url='/life/big-timer.html', sec=('생활·행정','/life/'), nosafe=True, crumb3=' › 시간',
  warn='', name='전체화면 큰 타이머·스톱워치 (알림음)',
  h1='크게 보이는 <b>타이머·스톱워치</b>',
  lead='멀리서도 보이는 큰 숫자 타이머와 스톱워치. 요리·운동·시험·발표에. 끝나면 소리로 알려줘요.',
  desc='화면 가득 크게 보이는 전체화면 타이머와 스톱워치 무료 도구. 분·초 설정 카운트다운, 끝나면 알림음·깜빡임, 스톱워치 랩 기록까지. 요리·운동·공부·발표에.',
  tool=(tm_html, tm_js),
  body=[('타이머·스톱워치 쓰는 법','<ul><li><b>타이머</b> — 분·초를 넣고 시작하면, 0이 될 때 알림음과 깜빡임으로 알려줘요. 진행 막대로 남은 비율도 보입니다.</li><li><b>스톱워치</b> — 시작한 뒤 "랩"을 누르면 구간 기록이 쌓여요.</li><li><b>전체화면</b> — 숫자를 화면 가득 키워 주방·헬스장·교실 멀리서도 읽혀요.</li></ul>'),
    ('요리·라면·베이킹 타이머로','<p>라면 3분, 계란 반숙, 면 삶기, 반죽 발효처럼 정확한 시간이 필요한 요리에 딱이에요. 1·3·5·10분 <b>프리셋 버튼</b>으로 자주 쓰는 시간을 한 번에 맞추고, 손이 젖어 폰을 못 만질 때도 큰 숫자가 멀리서 보입니다. 끝나면 진동과 알림음으로 확실히 신호를 줘요.</p>'),
    ('운동 인터벌·플랭크 타이머로','<p>플랭크 버티기, 타바타·인터벌 운동, 휴식 시간 재기에 좋아요. 큰 숫자라 바닥에 폰을 두고도 보이고, <b>스톱워치 모드</b>는 세트별 랩 기록에 쓸 수 있어요. 운동 중에는 화면이 저절로 꺼지지 않게 잡아둬서 중간에 다시 켜는 번거로움이 없습니다.</p>'),
    ('25분 포모도로 집중 타이머로','<p>공부·작업 집중에는 25분 집중 + 5분 휴식의 포모도로가 많이 쓰여요. <b>25분 프리셋</b>과 줄어드는 진행 막대가 있어 남은 시간이 한눈에 보이고, 끝나면 알림음·깜빡임으로 쉬는 시간을 알려줍니다. 책상에 전체화면으로 띄워 두고 한 사이클씩 돌려 보세요.</p>')],
  faq=[('화면을 꺼도 울리나요?','실행 중에는 화면이 저절로 꺼지지 않게 잡아두지만(지원 기기), 확실히 하려면 화면을 켜 두세요. 끝나면 알림음·깜빡임·진동으로 알려줘요.'),
    ('자주 쓰는 시간을 빠르게 맞출 수 있나요?','네. 1·3·5·10·25·30분 프리셋 버튼으로 한 번에 설정돼요. 분·초 직접 입력도 됩니다.'),
    ('포모도로(25분 집중)에 쓸 수 있나요?','네. 25분 프리셋과 진행 막대, 종료 알림이 있어 집중 타이머로 쓰기 좋아요.'),
    ('타이머가 끝났는데 알림 소리가 안 나요.','기기가 무음·진동으로 돼 있지 않은지 보고 볼륨을 올려 주세요. 알림음은 시작 버튼을 누른 뒤부터 울리도록 돼 있어, 시작하지 않고 두면 소리가 나지 않아요.'),
    ('스톱워치 랩 기록이 저장되나요?','현재 화면에만 보여요. 새로고침하면 지워지니 필요하면 따로 적어 두세요.')],
  src='<li><a href="https://developer.mozilla.org/ko/docs/Web/API/Performance/now" rel="noopener" target="_blank">MDN — performance.now()</a> · 정확한 시간 측정</li>'))

# ───────────────────────── 8. 네온사인 간판
ne_html = BASE + """<div class="tk tk-wrap" style="--b:#DB2777;--v:#7C3AED">
<div class="tk-card" style="padding:0">
  <div id="neStage" style="background:#07070d;border-radius:18px;padding:44px 20px;text-align:center;min-height:180px;display:flex;align-items:center;justify-content:center;position:relative">
    <span id="neText" style="font-size:64px;font-weight:800;color:#FF4DA6;font-family:'Noto Sans KR',sans-serif;line-height:1.15;word-break:keep-all">OPEN</span>
    <button id="neExit" style="display:none;position:absolute;top:14px;right:14px;background:rgba(255,255,255,.12);color:#fff;border:0;border-radius:10px;padding:8px 12px;font-size:13px;cursor:pointer">✕ 닫기</button>
  </div>
</div>
<button class="tk-btn" id="neFull" style="width:100%;margin:12px 0;font-size:16px;padding:15px">📱 전체화면 네온 켜기 (폰을 들어 간판처럼)</button>
<div class="tk-card">
  <div class="tk-row"><input class="tk-in" id="neIn" style="flex:1;min-width:160px" value="OPEN" placeholder="네온 글자 (예: 홍라이프)"></div>
  <div class="tk-row" style="flex-wrap:wrap;gap:6px;margin-top:8px">
    <button class="tk-btn gh nePre" style="padding:6px 11px">OPEN</button>
    <button class="tk-btn gh nePre" style="padding:6px 11px">♥</button>
    <button class="tk-btn gh nePre" style="padding:6px 11px">★</button>
    <button class="tk-btn gh nePre" style="padding:6px 11px">앵콜</button>
    <button class="tk-btn gh nePre" style="padding:6px 11px">사랑해</button>
    <button class="tk-btn gh nePre" style="padding:6px 11px">생일 축하해</button>
    <button class="tk-btn gh nePre" style="padding:6px 11px">SALE</button>
  </div>
  <div class="tk-row" style="margin-top:10px">
    <label class="tk-lab">색 <input id="neColor" type="color" value="#FF4DA6" style="width:38px;height:30px;border:0;background:none"></label>
    <label class="tk-lab">바탕 <input id="neBg" type="color" value="#07070d" style="width:38px;height:30px;border:0;background:none"></label>
    <label class="tk-lab">글꼴
      <select class="tk-sel" id="neFont"><option value="'Noto Sans KR',sans-serif">기본</option><option value="cursive">필기체</option><option value="'Pretendard',sans-serif">프리텐다드</option><option value="monospace">고정폭</option></select>
    </label>
  </div>
  <div class="tk-row" style="margin-top:10px">
    <label class="tk-lab" style="flex:1;min-width:130px">크기 <input id="neSize" type="range" min="28" max="140" value="64" style="flex:1"></label>
    <label class="tk-lab" style="flex:1;min-width:130px">광량 <input id="neGlow" type="range" min="1" max="5" value="3" step="1" style="flex:1"></label>
  </div>
  <div class="tk-row" style="margin-top:10px">
    <label class="tk-lab">움직임
      <select class="tk-sel" id="neMove"><option value="flow">흐르기 →</option><option value="sway" selected>흔들기 ↔</option><option value="beat">두근두근</option><option value="none">없음</option></select>
    </label>
    <label class="tk-lab">속도 <input id="neSpeed" type="range" min="1" max="5" value="3" step="1" style="width:90px"></label>
  </div>
  <div class="tk-row" style="margin-top:10px">
    <label class="tk-lab"><input type="checkbox" id="neRainbow"> 🌈 무지개 순환</label>
    <label class="tk-lab"><input type="checkbox" id="neFlick"> 깜빡임</label>
    <label class="tk-lab"><input type="checkbox" id="neVert"> 세로쓰기</label>
    <span id="neWake" style="font-size:12px;color:#1F9D55"></span>
  </div>
  <div class="tk-row" style="margin-top:12px">
    <button class="tk-btn gh" id="neSave">🖼️ 정사각 이미지로 저장</button>
  </div>
  <p style="font-size:12.5px;color:#8A90A0;margin:10px 0 0">💡 전체화면에서 화면이 안 꺼지게 유지돼요(지원 기기). 응원·가게·파티 때 폰을 들어 간판처럼 쓰세요.</p>
</div>
</div>"""

ne_js = r"""<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var el=$('neText'),stage=$('neStage'),wl=null,lit=false;
  function tint(c){ // 유리관 코어: 선택색을 흰색쪽으로 섞어 밝게
    var r=parseInt(c.substr(1,2),16),g=parseInt(c.substr(3,2),16),b=parseInt(c.substr(5,2),16);
    var m=function(v){return Math.round(v+(255-v)*0.72)};
    return 'rgb('+m(r)+','+m(g)+','+m(b)+')';
  }
  function glow(c){var n=+$('neGlow').value; // 튜브 네온: 흰 코어 2겹 + 컬러 글로우 다겹
    return '0 0 1px #fff,0 0 2px #fff,0 0 '+(4+2*n)+'px '+c+',0 0 '+(9+4*n)+'px '+c+',0 0 '+(16+8*n)+'px '+c+',0 0 '+(26+13*n)+'px '+c;
  }
  function apply(){
    el.textContent=$('neIn').value||' ';
    el.style.color=tint($('neColor').value); el.style.textShadow=glow($('neColor').value);
    el.style.fontFamily=$('neFont').value;
    el.style.fontSize=(document.fullscreenElement?Math.round($('neSize').value*1.9):(+$('neSize').value))+'px';
    el.style.writingMode=$('neVert').checked?'vertical-rl':'horizontal-tb';
    stage.style.background=$('neBg').value;
    var sp=(7-(+$('neSpeed').value)); // 속도 1~5 → 6~2초
    var mv=$('neMove').value, anims=[];
    if(mv==='flow') anims.push('neflow '+(sp+1)+'s linear infinite');
    else if(mv==='sway') anims.push('nesway '+sp+'s ease-in-out infinite');
    else if(mv==='beat') anims.push('nebeat '+(sp*0.5+0.4).toFixed(2)+'s ease-in-out infinite');
    if($('neFlick').checked) anims.push('neflick 1.6s infinite');
    if($('neRainbow').checked) anims.push('nehue '+(sp*1.1).toFixed(1)+'s linear infinite');
    el.style.animation=anims.length?anims.join(','):'none';
    $('neColor').style.opacity=$('neRainbow').checked?.4:1;
  }
  if(!document.getElementById('nekf')){var s=document.createElement('style');s.id='nekf';s.textContent='@keyframes neflick{0%,19%,21%,23%,80%,100%{opacity:1}20%,22%,82%{opacity:.35}}@keyframes nesway{0%,100%{transform:translateX(-7%) rotate(-2deg)}50%{transform:translateX(7%) rotate(2deg)}}@keyframes nebeat{0%,100%{transform:scale(1)}50%{transform:scale(1.14)}}@keyframes neflow{0%{transform:translateX(70%)}100%{transform:translateX(-70%)}}@keyframes nehue{from{filter:hue-rotate(0deg)}to{filter:hue-rotate(360deg)}}@keyframes neon-on{0%{opacity:.15}8%{opacity:1}11%{opacity:.25}16%{opacity:1}22%{opacity:.4}27%{opacity:1}42%{opacity:.5}47%{opacity:1}100%{opacity:1}}#neStage{overflow:hidden}#neStage:fullscreen{min-height:100vh;border-radius:0}';document.head.appendChild(s)}
  ['neIn','neColor','neBg','neFont','neSize','neGlow','neSpeed'].forEach(function(id){$(id).addEventListener('input',apply)});
  ['neFlick','neVert','neMove','neRainbow'].forEach(function(id){$(id).addEventListener('change',apply)});
  Array.prototype.forEach.call(document.querySelectorAll('.nePre'),function(b){
    b.addEventListener('click',function(){ $('neIn').value=b.textContent; apply(); });
  });
  function flickerOn(){ el.style.animation='neon-on 1.2s ease-out'; setTimeout(apply,1250); }
  async function keepAwake(on){ try{ if(on){ if('wakeLock' in navigator){wl=await navigator.wakeLock.request('screen'); $('neWake').textContent='🔆 화면 유지 켜짐';} } else { if(wl){wl.release();wl=null;} $('neWake').textContent=''; } }catch(e){} }
  document.addEventListener('visibilitychange',function(){ if(document.visibilityState==='visible'&&document.fullscreenElement) keepAwake(true); });
  document.addEventListener('fullscreenchange',function(){
    var fs=!!document.fullscreenElement;
    $('neExit').style.display=fs?'block':'none';
    keepAwake(fs);
    if(fs){ apply(); flickerOn(); } else { apply(); }
  });
  $('neFull').addEventListener('click',function(){ if(!document.fullscreenElement){(stage.requestFullscreen||stage.webkitRequestFullscreen).call(stage)} else {document.exitFullscreen()} });
  $('neExit').addEventListener('click',function(e){e.stopPropagation();document.exitFullscreen()});
  $('neSave').addEventListener('click',function(){
    var txt=$('neIn').value||' ', col=$('neColor').value, bg=$('neBg').value, n=+$('neGlow').value;
    var W=1200,H=1200,cv=document.createElement('canvas');cv.width=W;cv.height=H;var x=cv.getContext('2d');
    x.fillStyle=bg;x.fillRect(0,0,W,H);
    var fs=Math.min(300, W*1.5/Math.max(txt.length,1)); x.font='800 '+fs+"px 'Noto Sans KR',sans-serif";
    x.textAlign='center';x.textBaseline='middle';
    for(var i=n+2;i>=1;i--){x.shadowColor=col;x.shadowBlur=i*18;x.fillStyle=col;x.fillText(txt,W/2,H/2);}
    x.shadowBlur=6;x.fillStyle='#fff';x.fillText(txt,W/2,H/2);
    var a=document.createElement('a');a.download='neon-'+Date.now()+'.png';a.href=cv.toDataURL('image/png');a.click();
  });
  apply();
})();
</script>"""

PAGES.append(dict(slug='neon-sign', url='/image/neon-sign.html', sec=('이미지·디자인','/image/'), nosafe=True, crumb3=' › 디자인',
  warn='', name='네온사인 간판 만들기 (네온 글자 이미지)',
  h1='<b>네온사인</b> 간판 만들기',
  lead='글자만 넣으면 감성 네온사인이 바로. 색·글꼴·깜빡임을 고르고 정사각 이미지로 저장해요. 가게·카페·인테리어·SNS에.',
  desc='원하는 글자로 네온사인 간판을 만들어 정사각 이미지로 저장하는 무료 웹 도구. 색·글꼴·깜빡임 효과, 가게·카페 홍보, 인테리어 목업, SNS 프로필·배경에. 설치 없이.',
  tool=(ne_html, ne_js),
  body=[('네온 글자 만들고 이미지로 저장하기','<ol><li>네온으로 띄울 글자를 입력해요(가게 이름·좋아하는 문구).</li><li>네온 색·배경·글꼴을 고르고, 원하면 깜빡임이나 무지개 순환을 켜요.</li><li><b>이미지로 저장</b>을 누르면 정사각 PNG로 내려받아져, SNS·상세페이지에 바로 올릴 수 있어요.</li></ol>'),
    ('카페·가게 간판과 인테리어 목업으로','<p>가게 이름을 네온으로 만들어 두면 메뉴판 포인트, 상세페이지 헤더, 포스터 장식에 쓰기 좋아요. 실제 네온사인을 주문하기 전, 어떤 문구가 어울릴지 미리 보는 <b>인테리어 목업</b>으로도 활용합니다. 배경을 어둡게 두면 네온관의 번지는 빛이 가장 살아나요.</p>'),
    ('SNS 프로필·감성 사진 네온으로','<p>짧은 문구나 이름을 네온으로 만들어 프로필 이미지, 스토리 배경, 감성 사진으로 쓸 수 있어요. 글꼴과 색을 바꾸면 분위기가 확 달라지고, 생일·파티·프로포즈용 "Happy Birthday", "사랑해" 같은 문구도 몇 초면 완성돼요. 정사각으로 저장되니 어디에 올려도 잘리지 않습니다.</p>'),
    ('폰을 네온 응원봉처럼 (전체화면 네온)','<p>글자를 입력하고 <b>전체화면 네온 켜기</b>를 누르면, 검은 화면 가득 진짜 네온관처럼 빛나는 글자가 떠요. 콘서트장에서 폰을 들면 응원봉처럼 쓸 수 있습니다. <b>무지개 순환</b>으로 색이 돌아가고, <b>흔들기·흐르기·두근</b> 모션을 주면 폰을 흔들 때 글자도 함께 움직여요. 글자 크기·광량 조절, 세로쓰기, 화면 꺼짐 방지까지 들어가 있어, 공연 내내 들고 있어도 편해요.</p>')],
  faq=[('저장한 이미지를 자유롭게 써도 되나요?','네, 직접 입력한 글자로 만든 이미지라 자유롭게 쓸 수 있어요.'),
    ('콘서트 응원봉 대신 되나요?','네. 전체화면 네온을 켜고 폰을 들면 응원봉처럼 쓸 수 있어요. 무지개 순환·흔들기 모션에 화면 꺼짐 방지까지 됩니다.'),
    ('색이나 글꼴을 바꿀 수 있나요?','네. 색·배경·글꼴·크기·광량을 조절하고, 무지개 순환·깜빡임·세로쓰기도 켤 수 있어요.'),
    ('정사각으로 저장되나요?','네. SNS·상품 이미지에 쓰기 좋게 정사각(1200×1200) PNG로 저장돼요.'),
    ('한글도 되나요?','네, 한글·영어·이모지 모두 네온으로 만들 수 있어요.')],
  src='<li><a href="https://developer.mozilla.org/ko/docs/Web/API/Canvas_API" rel="noopener" target="_blank">MDN — Canvas</a> · 이미지 저장</li>'))

if __name__ == '__main__':
    for p in PAGES:
        print('wrote', G.page(p))
