/* 홍라이프 도구 — 도구마다 '앱으로 설치' 3버튼 (안드로이드·아이폰·PC) */
(function(){
  if (window.matchMedia && matchMedia('(display-mode: standalone)').matches) return;
  if (navigator.standalone) return;
  var ua = navigator.userAgent, ev = null;
  var isIOS = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var isAnd = /Android/i.test(ua);
  var inApp = /KAKAOTALK|NAVER|Instagram|FBAN|FBAV|Line\/|DaumApps|everytimeApp|band/i.test(ua);
  var isSam = /SamsungBrowser/i.test(ua);
  var iosSafari = isIOS && !/CriOS|FxiOS|EdgiOS|Whale|NAVER|KAKAOTALK/i.test(ua);
  function tr(n, o){ try { o = o || {}; o.tool = location.pathname; if (window.gtag) gtag('event', n, o); else (window.dataLayer = window.dataLayer || []).push(['event', n, o]); } catch(e){} }
  window.addEventListener('beforeinstallprompt', function(e){ e.preventDefault(); ev = e; });
  window.addEventListener('appinstalled', function(){ tr('app_installed'); var b = document.getElementById('hl-inst'); if (b) b.innerHTML = '<p class="hi-done">설치됐어요! 홈 화면(바탕화면)에서 바로 열 수 있어요.</p>'; });

  var name = (document.querySelector('meta[name="apple-mobile-web-app-title"]') || {}).content || '이 도구';
  var I = {
    and: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17.6 9.48l1.84-3.18a.38.38 0 0 0-.66-.38l-1.87 3.23A11.4 11.4 0 0 0 12 8.1c-1.77 0-3.43.39-4.91 1.05L5.22 5.92a.38.38 0 0 0-.66.38L6.4 9.48A10.8 10.8 0 0 0 1 18h22a10.8 10.8 0 0 0-5.4-8.52zM7 15.25a1.25 1.25 0 1 1 0-2.5 1.25 1.25 0 0 1 0 2.5zm10 0a1.25 1.25 0 1 1 0-2.5 1.25 1.25 0 0 1 0 2.5z"/></svg>',
    ios: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.4 12.6c0-2.5 2-3.6 2.1-3.7-1.2-1.7-3-1.9-3.6-2-1.5-.2-3 .9-3.8.9s-2-.9-3.3-.8c-1.7 0-3.3 1-4.2 2.5-1.8 3.1-.5 7.7 1.3 10.2.9 1.2 1.9 2.6 3.2 2.6 1.3-.1 1.8-.8 3.3-.8s2 .8 3.3.8c1.4 0 2.3-1.3 3.1-2.5 1-1.4 1.4-2.8 1.4-2.9 0 0-2.8-1.1-2.8-4.3zM14 5.3c.7-.9 1.2-2 1-3.2-1 0-2.3.7-3 1.6-.7.8-1.2 2-1.1 3.1 1.2.1 2.3-.6 3.1-1.5z"/></svg>',
    pc: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M3 4h18a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1h-7v2h3v2H7v-2h3v-2H3a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1zm1 2v9h16V6H4z"/></svg>'
  };
  var css = '#hl-inst{margin:14px 0;padding:12px 14px;border-radius:16px;background:linear-gradient(135deg,#EEF0FF,#F5EEFF);border:1px solid #DAD6F7}'
    + '#hl-inst h2{margin:0 0 10px;font-size:16px;color:#1B1E3A}#hl-inst .hi-s{margin:0 0 10px;font-size:13px;color:#4D5480}'
    + '#hl-inst .hi-b{display:flex;flex-wrap:wrap;gap:6px}'
    + '#hl-inst button{display:inline-flex;align-items:center;justify-content:center;gap:5px;min-height:38px;padding:7px 13px;border:0;border-radius:999px;color:#fff;font-family:inherit;font-weight:800;font-size:14px;line-height:1.2;cursor:pointer;box-shadow:0 2px 6px -2px rgba(40,30,120,.35);transition:transform .15s}'
    + '#hl-inst button:active{transform:scale(.97)}#hl-inst button svg{width:17px;height:17px;flex:none}#hl-inst button small{display:none}'
    + '#hl-inst .a{background:#3F8F72}#hl-inst .i{background:#6E62B6}#hl-inst .p{background:#4A72B8}'
    + '#hl-inst button.me{outline:2px solid #1B1E3A;outline-offset:2px}'
    + '.hi-done{margin:0;font-weight:800;color:#15803D}'
    + '#hl-im{position:fixed;inset:0;z-index:99999;background:rgba(20,18,50,.55);display:flex;align-items:flex-end;justify-content:center}'
    + '#hl-im .bx{background:#fff;width:100%;max-width:460px;border-radius:20px 20px 0 0;padding:20px 18px 26px;max-height:85vh;overflow:auto}'
    + '@media(min-width:700px){#hl-im{align-items:center}#hl-im .bx{border-radius:20px}}'
    + '#hl-im h3{margin:0 0 12px;font-size:19px;color:#1B1E3A}#hl-im ol{margin:0;padding:0;list-style:none;counter-reset:s}'
    + '#hl-im li{counter-increment:s;display:flex;gap:10px;align-items:flex-start;margin:0 0 12px;font-size:16px;line-height:1.5;color:#1B1E3A}'
    + '#hl-im li:before{content:counter(s);flex:none;width:26px;height:26px;border-radius:50%;background:#5B4FD6;color:#fff;font-weight:800;display:grid;place-items:center;font-size:14px}'
    + '#hl-im .k{display:inline-flex;align-items:center;gap:4px;padding:1px 8px;border-radius:8px;background:#EEF0FF;color:#3730A3;font-weight:800}'
    + '#hl-im .k svg{width:18px;height:18px}#hl-im .go{display:block;width:100%;margin-top:6px;padding:13px;border:0;border-radius:12px;background:#5B4FD6;color:#fff;font-family:inherit;font-weight:800;font-size:16px;cursor:pointer;text-align:center;text-decoration:none}'
    + '#hl-im .cl{background:#ECEEF9;color:#2B2E5A;margin-top:8px}'
    + '#hl-im .pt{position:fixed;bottom:8px;left:50%;transform:translateX(-50%);font-size:34px;color:#A78BFA;animation:hlb 1s infinite}'
    + '@keyframes hlb{50%{transform:translate(-50%,8px)}}';

  var SH = '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2l4 4-1.4 1.4L13 5.8V15h-2V5.8L9.4 7.4 8 6l4-4zM5 10h3v2H6v8h12v-8h-2v-2h3a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V11a1 1 0 0 1 1-1z"/></svg>';
  var DOTS = '⋮';

  function modal(title, steps, extra, pointer){
    var m = document.createElement('div'); m.id = 'hl-im';
    m.innerHTML = '<div class="bx" role="dialog" aria-modal="true" aria-label="' + title + '"><h3>' + title + '</h3><ol>' + steps.map(function(s){return '<li><span>' + s + '</span></li>'}).join('') + '</ol>' + (extra || '') + '<button class="go cl" type="button">닫기</button></div>' + (pointer ? '<div class="pt" aria-hidden="true">⬇</div>' : '');
    m.addEventListener('click', function(e){ if (e.target === m || e.target.classList.contains('cl')) m.remove(); });
    document.body.appendChild(m);
    var c = m.querySelector('[data-copy]');
    if (c) c.onclick = function(){ try { navigator.clipboard.writeText(location.href.split('#')[0]); c.textContent = '주소를 복사했어요'; } catch(e){} };
  }
  function prompt(){ if (!ev) return false; ev.prompt(); ev.userChoice.then(function(r){ tr('app_install_prompt', {outcome: r && r.outcome}); ev = null; }); return true; }
  var url = location.href.split('#')[0];
  var copyBtn = '<button class="go" type="button" data-copy>이 페이지 주소 복사</button>';

  function doAnd(){
    if (prompt()) return;
    if (isAnd && inApp){
      var it = 'intent://' + location.host + location.pathname + location.search + '#Intent;scheme=https;package=com.android.chrome;end';
      modal('안드로이드에 설치하기', ['지금은 카카오톡·네이버 같은 앱 안이라 설치가 안 돼요.', '아래 버튼으로 <span class="k">크롬</span>에서 열고, 다시 <span class="k">안드로이드</span> 버튼을 누르세요.'], '<a class="go" href="' + it + '">크롬으로 열기</a>' + copyBtn);
      return;
    }
    if (isSam){ modal('삼성 인터넷에서 설치하기', ['아래쪽 <span class="k">≡ 메뉴</span>를 눌러요.', '<span class="k">+ 현재 페이지 추가</span> → <span class="k">홈 화면</span>을 눌러요.', '홈 화면에 <b>' + name + '</b> 아이콘이 생겨요.']); return; }
    modal('안드로이드에 설치하기', ['크롬 오른쪽 위 <span class="k">' + DOTS + '</span> 를 눌러요.', '<span class="k">앱 설치</span> 또는 <span class="k">홈 화면에 추가</span>를 눌러요.', '<span class="k">설치</span>를 누르면 끝! 홈 화면에 <b>' + name + '</b> 아이콘이 생겨요.'], isAnd ? '' : '<p style="margin:4px 0 0;font-size:14px;color:#4D5480">휴대폰에서 이 페이지를 열어 주세요. 주소를 복사해 카톡 ‘나에게 보내기’로 보내면 편해요.</p>' + copyBtn);
  }
  function doIOS(){
    if (isIOS && !iosSafari){
      modal('아이폰에 설치하기', ['아이폰은 <span class="k">사파리</span>에서만 설치돼요.', '아래 버튼으로 주소를 복사해 사파리 주소창에 붙여 넣고, 다시 <span class="k">아이폰</span> 버튼을 누르세요.'], copyBtn + (inApp ? '<p style="margin:8px 0 0;font-size:14px;color:#4D5480">카카오톡이면 오른쪽 아래 <b>⋯</b> → <b>다른 브라우저로 열기</b>를 눌러도 돼요.</p>' : ''));
      return;
    }
    modal('아이폰에 설치하기', ['화면 아래(아이패드는 위)의 <span class="k">' + SH + ' 공유</span> 버튼을 눌러요.', '목록을 조금 내려 <span class="k">홈 화면에 추가</span>를 눌러요.', '오른쪽 위 <span class="k">추가</span>를 누르면 끝! 홈 화면에 <b>' + name + '</b> 아이콘이 생겨요.'], isIOS ? '' : '<p style="margin:4px 0 0;font-size:14px;color:#4D5480">아이폰 사파리에서 이 페이지를 열어 주세요.</p>' + copyBtn, isIOS && /iPhone/.test(ua));
  }
  function doPC(){
    if (!isAnd && !isIOS && prompt()) return;
    modal('PC(컴퓨터)에 설치하기', ['크롬 또는 엣지로 이 페이지를 열어요.', '주소창 오른쪽 끝의 <span class="k">⊕ 설치</span> 아이콘을 눌러요. (안 보이면 오른쪽 위 <span class="k">' + DOTS + '</span> → <span class="k">앱 설치</span> / 엣지는 <span class="k">⋯ → 앱 → 이 사이트를 앱으로 설치</span>)', '<span class="k">설치</span>를 누르면 바탕화면·시작 메뉴에 <b>' + name + '</b> 아이콘이 생겨요.']);
  }

  function mount(){
    if (document.getElementById('hl-inst')) return;
    if (location.pathname === '/' || /^\/en\//.test(location.pathname)) return;
    var at = document.querySelector('.card.tool') || document.querySelector('.card.rn,.card.hl');
    /* 도구 칸 이름이 다른 도구(키보드 ASMR·기분 기록·이름 궁합 등): 설명(.card.guide) 바로 앞에 넣기. 분류 첫 화면·드라이버·업데이트 안내·법령 조문은 도구가 아니라 뺌 */
    if (!at) {
      var g = document.querySelector('.card.guide');
      if (g && g.previousElementSibling && !document.querySelector('.top.hub') && document.querySelector('link[rel="manifest"][href^="/app/m/"]') &&
          !/^\/(driver|drive\/update|ipsi\/g\/law)\//.test(location.pathname)) at = g.previousElementSibling;
    }
    if (!at) return;
    var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    var me = isIOS ? 'i' : isAnd ? 'a' : 'p';
    var s = document.createElement('section'); s.id = 'hl-inst'; s.setAttribute('aria-label', '앱으로 설치');
    s.innerHTML = '<h2>이 도구를 앱으로 설치</h2><div class="hi-b">'
      + '<button type="button" class="a' + (me === 'a' ? ' me' : '') + '">' + I.and + '안드로이드<small>갤럭시 등</small></button>'
      + '<button type="button" class="i' + (me === 'i' ? ' me' : '') + '">' + I.ios + '아이폰<small>아이패드</small></button>'
      + '<button type="button" class="p' + (me === 'p' ? ' me' : '') + '">' + I.pc + 'PC<small>윈도우·맥</small></button></div>';
    var bs = s.querySelectorAll('button'); bs[0].onclick = function(){ tr('app_install_click', {platform: 'android'}); doAnd(); }; bs[1].onclick = function(){ tr('app_install_click', {platform: 'ios'}); doIOS(); }; bs[2].onclick = function(){ tr('app_install_click', {platform: 'pc'}); doPC(); };
    at.parentNode.insertBefore(s, at.nextSibling);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
})();
