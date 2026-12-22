/* 홍라이프 도구 사용 측정 (GA4 이벤트) — 개인정보·파일 내용은 보내지 않아요.
   tool_use(도구 처음 사용) · (결과 저장은 hl.js가 보내는 file_download) · official_link(공식 기관 링크) · search(사이트 검색어)
   related_click(관련 도구 이동) · app_install(앱 설치 완료) */
(function () {
  try { if (localStorage.getItem('hl-notrack') === '1') return; } catch (e) {}
  var P = location.pathname, used = false;
  /* 방문자 수(사이드바 '현재·오늘·어제'): 사이드바 없는 페이지까지 사이트 전체 방문을 센다 (같은 사람은 하루 1명, 로봇 제외는 서버에서) */
  try {
    var _t = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10), _f = 0;
    /* 사이드바가 있는 페이지는 사이드바가 직접 센다 — 여기서 '오늘 첫 방문' 표시(gx_vd)를 먼저 써 버리면 사이드바가 새 방문을 못 세므로 건드리지 않는다 (2026-12-21 고침) */
    if (!document.querySelector('#cxsb, #gxsb, .gxsb')) {
      try { if (localStorage.getItem('gx_vd') !== _t) { localStorage.setItem('gx_vd', _t); _f = 1; } } catch (e) {}
      fetch('https://hl-rate.85hongdongwoo.workers.dev/v?n=' + _f + (function(){try{var v=localStorage.getItem('hl_vid');if(!v){v=Math.random().toString(36).slice(2,12)+Date.now().toString(36);localStorage.setItem('hl_vid',v)}return '&id='+v}catch(e){return ''}})(), { credentials: 'omit', keepalive: true }).catch(function () {});
    }
  } catch (e) {}
  function ev(n, o) { try { if (window.gtag) gtag('event', n, Object.assign({ page_path: P }, o || {})); } catch (e) {} }
  function inTool(el) { return el && el.closest && el.closest('#tool, .tool, .hk-tool, [data-tool]'); }

  /* 도구 처음 사용: 도구 칸 안의 버튼·파일 선택·입력 */
  function use(how) { if (used) return; used = true; ev('tool_use', { how: how }); }
  document.addEventListener('click', function (e) {
    var t = e.target;
    var b = t.closest && t.closest('button, [role=button], input[type=submit], input[type=button], label');
    if (b && inTool(b)) use('click');
    var a = t.closest && t.closest('a[href]');
    if (!a) return;
    var h = a.getAttribute('href') || '';
    if (a.hasAttribute('download') || /^blob:|^data:/.test(h)) return;
    if (/^https?:\/\//i.test(h) && a.hostname && a.hostname.indexOf('honglife') < 0) {
      ev('official_link', { link_domain: a.hostname.replace(/^www\./, '') });
      return;
    }
    if (a.closest('.rel, .tlist, .hl-grid, #exam-list, .lk')) ev('related_click', { to: a.pathname || h });
  }, true);
  document.addEventListener('change', function (e) {
    var t = e.target;
    if (inTool(t)) use(t.type === 'file' ? 'file' : 'input');
  }, true);
  document.addEventListener('drop', function (e) { if (inTool(e.target)) use('drop'); }, true);

  /* 사이트 검색어 (첫 화면 검색칸) */
  var q = document.getElementById('q'), last = '';
  if (q) {
    var send = function () { var v = (q.value || '').trim(); if (v.length >= 2 && v !== last) { last = v; ev('search', { search_term: v.slice(0, 40) }); } };
    q.addEventListener('keydown', function (e) { if (e.key === 'Enter') send(); });
    q.addEventListener('blur', send);
  }

  /* 앱 설치 완료 */
  window.addEventListener('appinstalled', function () { ev('app_install'); });
})();
