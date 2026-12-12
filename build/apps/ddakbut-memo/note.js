(function () {
  var id = new URLSearchParams(location.search).get('id'), $ = function (s) { return document.getElementById(s) };
  var M = null, COLORS = [], t = $('t'), saveT = null, toastT = null;
  function dark(hex) { var n = parseInt(hex.slice(1), 16), r = n >> 16, g = n >> 8 & 255, b = n & 255; return (r * 299 + g * 587 + b * 114) / 1000 < 140; }
  function toast(s) { var el = $('toast'); el.textContent = s; el.hidden = false; clearTimeout(toastT); toastT = setTimeout(function () { el.hidden = true }, 1600); }
  function apply() {
    document.body.style.setProperty('--bg', M.color);
    document.body.classList.toggle('dark', dark(M.color));
    t.style.fontSize = (M.font || 15) + 'px';
    $('bTop').classList.toggle('on', !!M.top); $('bTop').title = M.top ? '항상 위 끄기' : '항상 위에 두기';
    $('op').value = Math.round((M.opacity || 1) * 100); $('opv').textContent = Math.round((M.opacity || 1) * 100) + '%';
    $('fv').textContent = M.font || 15;
    Array.prototype.forEach.call($('pal').children, function (b) { b.classList.toggle('sel', b.dataset.c === M.color) });
  }
  function load(first) {
    window.memo.get(id).then(function (r) {
      if (!r.memo) return;
      M = r.memo; COLORS = r.colors;
      if (first) {
        $('pal').innerHTML = COLORS.map(function (c) { return '<button style="background:' + c + '" data-c="' + c + '" title="' + c + '" aria-label="색 ' + c + '"></button>' }).join('');
        t.value = M.text || ''; if (!M.text) t.focus();
      } else if (document.activeElement !== t && saveT == null) t.value = M.text || '';
      apply();
    });
  }
  function flush() { if (saveT == null) return; clearTimeout(saveT); saveT = null; M.text = t.value; window.memo.update(id, { text: t.value }); }
  t.addEventListener('input', function () { clearTimeout(saveT); saveT = setTimeout(flush, 300); });
  t.addEventListener('blur', flush);
  window.addEventListener('beforeunload', flush);
  // 탭 키는 들여쓰기로
  t.addEventListener('keydown', function (e) {
    if (e.key === 'Tab' && !e.ctrlKey && !e.altKey) { e.preventDefault(); var s = t.selectionStart, en = t.selectionEnd; t.setRangeText('    ', s, en, 'end'); t.dispatchEvent(new Event('input')); }
  });
  function closePops(except) { ['pal', 'menu', 'ask'].forEach(function (p) { if (p !== except) $(p).hidden = true }); $('bColor').classList.remove('on'); $('bMenu').classList.remove('on'); }
  function toggle(p, btn) { var open = $(p).hidden; closePops(p); $(p).hidden = !open; if (btn) btn.classList.toggle('on', open); }
  $('bNew').onclick = function () { flush(); window.memo.create(); };
  $('bColor').onclick = function () { toggle('pal', this); };
  $('bMenu').onclick = function () { toggle('menu', this); };
  $('bTop').onclick = function () { M.top = !M.top; apply(); window.memo.update(id, { top: M.top }); toast(M.top ? '항상 위에 둘게요' : '항상 위 끔'); };
  $('bHide').onclick = function () { flush(); window.memo.hide(id); };
  $('pal').onclick = function (e) { var b = e.target.closest('button'); if (!b) return; M.color = b.dataset.c; apply(); window.memo.update(id, { color: M.color }); };
  $('op').oninput = function () { M.opacity = this.value / 100; $('opv').textContent = this.value + '%'; window.memo.update(id, { opacity: M.opacity }); };
  function font(d) { M.font = Math.max(10, Math.min(36, (M.font || 15) + d)); apply(); window.memo.update(id, { font: M.font }); }
  $('fMinus').onclick = function () { font(-1) }; $('fPlus').onclick = function () { font(1) };
  $('mCopy').onclick = function () { flush(); navigator.clipboard.writeText(t.value).then(function () { toast('복사했어요') }, function () { t.select(); document.execCommand('copy'); toast('복사했어요') }); closePops(); };
  $('mList').onclick = function () { closePops(); window.memo.openList(); };
  $('mHide').onclick = function () { flush(); window.memo.hide(id); };
  $('mDel').onclick = function () { closePops('ask'); $('ask').hidden = false; $('askNo').focus(); };
  $('askNo').onclick = function () { $('ask').hidden = true; };
  $('askYes').onclick = function () { flush(); window.memo.trash(id); };
  document.addEventListener('mousedown', function (e) { if (!e.target.closest('.pop') && !e.target.closest('#bar')) closePops(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closePops();
    var c = e.ctrlKey || e.metaKey; if (!c) return;
    var k = e.key.toLowerCase();
    if (k === 'n' && !e.altKey) { e.preventDefault(); flush(); window.memo.create(); }
    else if (k === 'w') { e.preventDefault(); flush(); window.memo.hide(id); }
    else if (k === '=' || k === '+') { e.preventDefault(); font(1); }
    else if (k === '-') { e.preventDefault(); font(-1); }
    else if (k === 's') { e.preventDefault(); flush(); toast('저장했어요'); }
  });
  window.addEventListener('focus', function () { document.body.classList.add('focus') });
  window.addEventListener('blur', function () { document.body.classList.remove('focus'); flush(); });
  window.memo.onChanged(function () { load(false) });
  load(true);
})();
