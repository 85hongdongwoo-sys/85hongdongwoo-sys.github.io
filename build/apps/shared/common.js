// 렌더러 공통: 토스트, 오늘의 추천 도구, 새 버전 띠
window.HL = (function () {
  var t;
  function toast(s) { var el = document.getElementById('toast'); if (!el) { el = document.createElement('div'); el.id = 'toast'; document.body.appendChild(el); } el.textContent = s; el.hidden = false; clearTimeout(t); t = setTimeout(function () { el.hidden = true }, 2000); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c] }) }
  function footer(tipEl, updEl, page) {
    window.api.call('hl:info').then(function (I) {
      var T = I.tools || [], d = new Date(), k = (d.getFullYear() * 400 + d.getMonth() * 31 + d.getDate()) % (T.length || 1);
      if (tipEl && T[k]) { tipEl.hidden = false; tipEl.innerHTML = '<b>홍라이프 추천</b><span>' + esc(T[k][0]) + '</span><b>열기 ›</b>'; tipEl.onclick = function () { window.api.call('hl:openSite', T[k][1]) }; }
      if (updEl && I.update) { updEl.hidden = false; updEl.textContent = '⬆ 새 버전이 나왔어요 (' + I.update.version + ') — 눌러서 받기'; updEl.onclick = function () { window.api.call('hl:openSite', page) }; }
      var v = document.getElementById('ver'); if (v) v.textContent = I.name + ' ' + I.version;
    });
  }
  function two(n) { return (n < 10 ? '0' : '') + n }
  // 받침에 따라 '으로/로'
  function ro(w) { w = String(w); var c = w.charCodeAt(w.length - 1) - 0xAC00; if (c < 0 || c > 11171) { return /[013678]$/.test(w) ? w + '으로' : w + '로'; } var j = c % 28; return w + (j && j !== 8 ? '으로' : '로'); }
  return { toast: toast, esc: esc, footer: footer, two: two, ro: ro };
})();
