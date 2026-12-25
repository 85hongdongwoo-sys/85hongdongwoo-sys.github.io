(function () {
  var $ = function (s) { return document.getElementById(s) }, S = null;
  function sync(r) {
    S = r.settings; $('hotkey').value = S.hotkey; $('hotkeyFull').value = S.hotkeyFull; $('autoCopy').checked = S.autoCopy; $('format').value = S.format; $('delay').value = String(S.delay); $('startup').checked = !!S.startup;
    Array.prototype.forEach.call($('after').children, function (b) { b.classList.toggle('on', b.dataset.v === S.after) });
    if (r.dir) $('dir').textContent = r.dir;
    if (r.recent) $('recent').innerHTML = r.recent.length ? r.recent.slice(0, 8).map(function (f) { return '<li data-f="' + HL.esc(f) + '">📄 ' + HL.esc(f.split(/[\\/]/).pop()) + '</li>' }).join('') : '<li class="empty">아직 저장한 그림이 없어요</li>';
  }
  function load() { window.api.call('get').then(sync) }
  function set(p) { return window.api.call('set', p).then(function (r) { sync(r); if (r.hotkeyOk === false) HL.toast('그 단축키는 다른 프로그램이 쓰고 있어요. 다른 걸 골라 주세요'); return r; }) }
  $('hotkey').onchange = function () { set({ hotkey: this.value }) }; $('hotkeyFull').onchange = function () { set({ hotkeyFull: this.value }) };
  $('after').onclick = function (e) { var b = e.target.closest('button'); if (b) set({ after: b.dataset.v }) };
  $('autoCopy').onchange = function () { set({ autoCopy: this.checked }) }; $('format').onchange = function () { set({ format: this.value }) };
  $('delay').onchange = function () { set({ delay: +this.value }) }; $('startup').onchange = function () { set({ startup: this.checked }) };
  $('pick').onclick = function () { window.api.call('pickDir').then(function (d) { if (d) { $('dir').textContent = d; HL.toast('저장 폴더를 바꿨어요') } }) };
  $('open').onclick = function () { window.api.call('openDir') };
  $('def').onclick = function () { set({ resetDir: 1 }).then(function () { HL.toast('기본 폴더(사진\\착캡처)로 바꿨어요') }) };
  $('recent').onclick = function (e) { var li = e.target.closest('li[data-f]'); if (li) window.api.call('showFile', li.dataset.f) };
  $('cap').onclick = function () { window.api.call('capture', 'region') }; $('full').onclick = function () { window.api.call('capture', 'full') };
  $('site').onclick = function () { window.api.call('hl:openSite', '/image/screenshot-beautify.html') };
  window.addEventListener('focus', load);
  load(); HL.footer($('tip'), $('upd'), '/image/screen-capture.html');
})();
