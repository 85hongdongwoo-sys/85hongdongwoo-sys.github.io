/* 홍라이프 도구 — 공통 설정 UI (2026-12-10)
   모든 도구(#tool)에: ⚙ 설정 창 · 설정 기억 · 기본값으로 되돌리기 · 내 설정(빠른 선택) · 설정 링크 · 결과 복사.
   도구 자체 계산은 건드리지 않고, 도구 안의 설정 칸 값만 읽고 씁니다. 파일·긴 글(텍스트 상자)은 저장하지 않아요. */
(function () {
  'use strict';
  var tool = document.getElementById('tool');
  if (!tool || tool.dataset.hlux) return;
  tool.dataset.hlux = '1';
  var KEY = 'hlux:' + location.pathname, PKEY = 'hluxp:' + location.pathname, OKEY = 'hluxon:' + location.pathname;
  function ls(k, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || 'null'); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, JSON.stringify(v)); } catch (e) { return null; } }

  /* 설정 칸 찾기 */
  function ctrls() {
    return [].slice.call(tool.querySelectorAll('input,select')).filter(function (e) {
      var t = (e.type || '').toLowerCase();
      if (/^(file|hidden|password|button|submit|reset|image)$/.test(t)) return false;
      if (e.closest('.hlux, dialog')) return false;
      if (e.readOnly || (e.disabled && !e.closest('[hidden]'))) return false;
      if (!(e.id || e.name)) return false;
      return true;
    });
  }
  function keyOf(e) { return (e.type === 'radio') ? 'r:' + e.name : (e.id ? '#' + e.id : 'n:' + e.name); }
  function snap() {
    var o = {};
    ctrls().forEach(function (e) {
      var k = keyOf(e);
      if (e.type === 'radio') { if (e.checked) o[k] = e.value; }
      else if (e.type === 'checkbox') o[k] = e.checked;
      else if (e.tagName === 'SELECT' && e.multiple) o[k] = [].slice.call(e.selectedOptions).map(function (x) { return x.value; });
      else if (String(e.value).length <= 300) o[k] = e.value;
    });
    return o;
  }
  function apply(o) {
    if (!o) return;
    ctrls().forEach(function (e) {
      var k = keyOf(e); if (!(k in o)) return;
      var v = o[k], ch = false;
      if (e.type === 'radio') { var c = e.value === v; if (e.checked !== c) { e.checked = c; ch = c; } }
      else if (e.type === 'checkbox') { if (e.checked !== !!v) { e.checked = !!v; ch = true; } }
      else if (Array.isArray(v)) { [].forEach.call(e.options, function (x) { x.selected = v.indexOf(x.value) >= 0; }); ch = true; }
      else if (e.value !== v) { e.value = v; ch = true; }
      if (ch) { e.dispatchEvent(new Event('input', { bubbles: true })); e.dispatchEvent(new Event('change', { bubbles: true })); }
    });
  }
  var list = ctrls();
  var outEl = document.getElementById('out');
  if (!list.length && !outEl) return;
  var DEF = snap();

  /* 화면 */
  var css = '.hlux{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0 0 12px}' +
    '.hlux .hb{display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:0 14px;border-radius:999px;border:1px solid #E2E6EE;background:#fff;color:#14286A;font:600 14px/1 inherit;cursor:pointer}' +
    '.hlux .hb:hover{border-color:#3182F6}.hlux .hb svg{width:17px;height:17px}.hlux .sp{flex:1}' +
    '.hlux .pc{min-height:34px;padding:0 12px;border-radius:999px;border:1px solid #D6E4FF;background:#EEF4FF;color:#1E4FD8;font:600 13px/1 inherit;cursor:pointer}' +
    '.hlux .msg{width:100%;font-size:13px;color:#5C6577}.hlux .msg button{background:none;border:0;color:#3182F6;font:600 13px inherit;text-decoration:underline;cursor:pointer;padding:0 4px}' +
    '.hluxd{border:0;padding:0;border-radius:20px;width:min(460px,94vw);max-height:88vh;color:#0F172A;box-shadow:0 30px 80px rgba(15,23,42,.35)}' +
    '.hluxd::backdrop{background:rgba(15,23,42,.45)}' +
    '.hluxd .h{display:flex;justify-content:space-between;align-items:center;padding:16px 18px 6px}.hluxd .h b{font-size:19px}' +
    '.hluxd .x{width:40px;height:40px;border-radius:50%;border:0;background:#F1F4F9;font-size:17px;cursor:pointer}' +
    '.hluxd .b{padding:0 18px 8px;overflow:auto;max-height:calc(88vh - 130px)}' +
    '.hluxd .g{border-top:1px solid #EEF0F4;padding:12px 0}.hluxd .g>b{display:block;font-size:15px;margin-bottom:6px}' +
    '.hluxd label.c{display:flex;align-items:center;gap:10px;min-height:40px;font-size:15px;text-align:left}.hluxd label.c input{width:20px;height:20px;accent-color:#14286A;flex:none;margin:0}' +
    '.hluxd .row{display:flex;gap:8px}.hluxd input.t{flex:1;min-width:0;font:16px inherit;min-height:42px;padding:0 12px;border:1px solid #CBD5E1;border-radius:10px}' +
    '.hluxd .bt{min-height:42px;padding:0 14px;border-radius:10px;border:1px solid #E2E6EE;background:#fff;color:#14286A;font:600 14px inherit;cursor:pointer}' +
    '.hluxd .bt.p{background:#14286A;color:#fff;border-color:#14286A}' +
    '.hluxd ul{list-style:none;margin:8px 0 0;padding:0}.hluxd li{display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid #F1F4F9;font-size:15px}.hluxd li span{flex:1;min-width:0;overflow-wrap:anywhere}' +
    '.hluxd .n{font-size:13px;color:#5C6577;margin:6px 0 0}' +
    '.hluxd .f{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:12px 18px 16px;border-top:1px solid #EEF0F4}' +
    '.hluxd .lk{background:none;border:0;color:#5C6577;font:600 14px inherit;text-decoration:underline;min-height:42px;cursor:pointer}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var gear = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/></svg>';
  var bar = document.createElement('div'); bar.className = 'hlux';
  var hasCopy = !!tool.querySelector('button[id*=copy i],button[class*=copy i],[data-copy]') || /복사/.test([].map.call(tool.querySelectorAll('button'), function (b) { return b.textContent; }).join(' '));
  bar.innerHTML = '<span class="pcs"></span><span class="sp"></span>' +
    (outEl && !hasCopy && !tool.querySelector('input[type=file]') ? '<button type="button" class="hb" data-a="copy">결과 복사</button>' : '') +
    (list.length ? '<button type="button" class="hb" data-a="set" aria-haspopup="dialog">' + gear + '설정</button>' : '') +
    '<div class="msg" hidden></div>';
  var h1 = tool.querySelector('h2,h3'); if (h1 && h1.parentNode === tool) h1.after(bar); else tool.prepend(bar);
  var msg = bar.querySelector('.msg');
  function say(html, ms) { msg.innerHTML = html; msg.hidden = false; clearTimeout(say.t); if (ms) say.t = setTimeout(function () { msg.hidden = true; }, ms); }

  function presets() { return ls(PKEY) || []; }
  function drawChips() {
    var p = presets(), box = bar.querySelector('.pcs');
    box.innerHTML = p.map(function (x, i) { return '<button type="button" class="pc" data-p="' + i + '">' + esc(x.n) + '</button> '; }).join('');
  }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  var on = ls(OKEY); on = on === null ? true : !!on;
  function save() { if (on && list.length) ls(KEY, snap()); }

  /* 처음: 링크 설정 > 저장된 설정 */
  function restore() {
    var m = location.hash.match(/hlux=([^&]+)/), got = null, from = '';
    if (m) { try { got = JSON.parse(decodeURIComponent(escape(atob(decodeURIComponent(m[1]))))); from = 'link'; } catch (e) {} }
    if (!got && on) { got = ls(KEY); from = 'saved'; }
    if (got && JSON.stringify(got) !== JSON.stringify(DEF)) {
      apply(got);
      say(from === 'link' ? '링크에 담긴 설정을 불러왔어요. <button type="button" data-a="def">기본값으로</button>' : '지난번 설정을 불러왔어요. <button type="button" data-a="def">기본값으로</button>', 9000);
    }
    drawChips();
  }
  setTimeout(restore, 250);
  tool.addEventListener('change', function (e) { if (!e.target.closest('.hlux')) save(); });
  tool.addEventListener('input', function (e) { if (!e.target.closest('.hlux')) { clearTimeout(save.t); save.t = setTimeout(save, 400); } });

  /* 설정 창 */
  var d = document.createElement('dialog'); d.className = 'hluxd'; d.setAttribute('aria-label', '도구 설정');
  d.innerHTML = '<div class="h"><b>도구 설정</b><button type="button" class="x" data-a="close" aria-label="닫기">✕</button></div>' +
    '<div class="b">' +
    '<div class="g"><b>설정 기억</b><label class="c"><input type="checkbox" class="on">이 도구에서 고른 설정을 다음에도 그대로 쓰기</label></div>' +
    '<div class="g"><b>내 설정 (빠른 선택)</b><p class="n">지금 고른 설정에 이름을 붙여 두면, 도구 위에 버튼으로 나와서 한 번에 불러올 수 있어요.</p>' +
    '<div class="row"><input class="t pn" maxlength="20" placeholder="예: 블로그용, 제출용"><button type="button" class="bt p" data-a="padd">저장</button></div><ul class="pl"></ul></div>' +
    '<div class="g"><b>설정 공유</b><div class="row"><button type="button" class="bt" data-a="link">지금 설정 그대로 열리는 링크 복사</button></div></div>' +
    '<p class="n">설정은 이 브라우저에만 저장돼요. 올린 파일과 입력한 글은 저장하지 않아요.</p>' +
    '</div><div class="f"><button type="button" class="lk" data-a="def">기본값으로 되돌리기</button><button type="button" class="bt p" data-a="close">닫기</button></div>';
  document.body.appendChild(d);
  function drawList() {
    d.querySelector('.on').checked = on;
    d.querySelector('.pl').innerHTML = presets().map(function (x, i) { return '<li><span>' + esc(x.n) + '</span><button type="button" class="bt" data-a="pload" data-i="' + i + '">불러오기</button><button type="button" class="bt" data-a="pdel" data-i="' + i + '" aria-label="' + esc(x.n) + ' 지우기">지우기</button></li>'; }).join('');
  }
  function copy(t, okMsg) {
    var done = function () { say(okMsg, 3000); };
    if (navigator.clipboard) navigator.clipboard.writeText(t).then(done, function () { say('복사가 막혔어요. 직접 선택해서 복사해 주세요.', 4000); });
  }
  function act(a, el) {
    if (a === 'set') { drawList(); d.showModal(); }
    else if (a === 'close') d.close();
    else if (a === 'def') { apply(DEF); ls(KEY, null); history.replaceState(null, '', location.pathname + location.search); say('기본값으로 되돌렸어요.', 3000); if (d.open) d.close(); }
    else if (a === 'copy') { if (outEl) copy(outEl.innerText.trim(), '결과를 복사했어요.'); }
    else if (a === 'padd') { var n = d.querySelector('.pn').value.trim() || ('내 설정 ' + (presets().length + 1)); var p = presets(); p.unshift({ n: n, v: snap() }); ls(PKEY, p.slice(0, 6)); d.querySelector('.pn').value = ''; drawList(); drawChips(); }
    else if (a === 'pload') { var x = presets()[+el.dataset.i]; if (x) { apply(x.v); save(); say('"' + esc(x.n) + '" 설정을 불러왔어요.', 3000); d.close(); } }
    else if (a === 'pdel') { var q = presets(); q.splice(+el.dataset.i, 1); ls(PKEY, q); drawList(); drawChips(); }
    else if (a === 'link') { var u = location.origin + location.pathname + '#hlux=' + encodeURIComponent(btoa(unescape(encodeURIComponent(JSON.stringify(snap()))))); copy(u, '설정 링크를 복사했어요.'); }
  }
  function click(e) {
    var b = e.target.closest('[data-a],[data-p]'); if (!b) return;
    if (b.dataset.p !== undefined) { var x = presets()[+b.dataset.p]; if (x) { apply(x.v); save(); say('"' + esc(x.n) + '" 설정을 불러왔어요.', 3000); } return; }
    act(b.dataset.a, b);
  }
  bar.addEventListener('click', click); d.addEventListener('click', click);
  d.querySelector('.on').addEventListener('change', function (e) { on = e.target.checked; ls(OKEY, on); if (!on) ls(KEY, null); else save(); });
})();
