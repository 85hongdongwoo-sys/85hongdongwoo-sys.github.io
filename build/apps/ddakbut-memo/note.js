(function () {
  var id = new URLSearchParams(location.search).get('id'), $ = function (s) { return document.getElementById(s) };
  var M = null, COLORS = [], t = $('t'), saveT = null, toastT = null, wasClosed = false;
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
    var closed = M.locked && !M.open;
    $('lockv').hidden = !closed; t.hidden = closed; $('bRelock').hidden = !(M.locked && M.open);
    $('mLock').textContent = M.locked ? '🔓 잠금 풀기' : '🔒 잠그기'; $('mLock').title = M.locked ? '비밀번호 없이 보이도록 잠금을 영구히 풀어요' : '비밀번호로 잠가요';
    $('mCopy').disabled = closed; $('mCheck').disabled = closed;
  }
  function load(first) {
    window.memo.get(id).then(function (r) {
      if (!r.memo) return;
      M = r.memo; COLORS = r.colors;
      if (first) {
        $('pal').innerHTML = COLORS.map(function (c) { return '<button style="background:' + c + '" data-c="' + c + '" title="' + c + '" aria-label="색 ' + c + '"></button>' }).join('');
        t.value = M.text || ''; if (!M.text && !M.locked) t.focus();
      } else if (M.locked && !M.open) { t.value = ''; }
      else if ((document.activeElement !== t || wasClosed) && saveT == null) t.value = M.text || '';
      var wasOpen = M.locked && M.open; apply(); if (wasClosed && wasOpen) t.focus(); wasClosed = M.locked && !M.open;
      if (wasClosed && first) setTimeout(function () { $('unpw').focus() }, 50);
    });
  }
  function flush() { if (saveT == null) return; if (M && M.locked && !M.open) { clearTimeout(saveT); saveT = null; return; } clearTimeout(saveT); saveT = null; M.text = t.value; window.memo.update(id, { text: t.value }); }
  t.addEventListener('input', function () { clearTimeout(saveT); saveT = setTimeout(flush, 300); });
  t.addEventListener('blur', flush);
  window.addEventListener('beforeunload', flush);
  // 탭 키는 들여쓰기로
  t.addEventListener('keydown', function (e) {
    if (e.key === 'Tab' && !e.ctrlKey && !e.altKey) { e.preventDefault(); var s = t.selectionStart, en = t.selectionEnd; t.setRangeText('    ', s, en, 'end'); t.dispatchEvent(new Event('input')); }
  });
  function closePops(except) { ['pal', 'menu', 'ask', 'lockset'].forEach(function (p) { if (p !== except) $(p).hidden = true }); $('bColor').classList.remove('on'); $('bMenu').classList.remove('on'); }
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
    else if (k === 'l' && !t.hidden) { e.preventDefault(); toggleCheck(); }
  });
  window.addEventListener('focus', function () { document.body.classList.add('focus') });
  window.addEventListener('blur', function () { document.body.classList.remove('focus'); flush(); });

  // ── 체크 줄: 줄 맨 앞을 ☐ → ☑ → ☐ 로 바꿔요 (Ctrl+L), 체크 줄에서 Enter 치면 다음 줄도 ☐
  function lineRange() { var v = t.value, s = t.selectionStart, a = v.lastIndexOf('\n', s - 1) + 1, b = v.indexOf('\n', s); if (b < 0) b = v.length; return [a, b]; }
  function toggleCheck() {
    var r = lineRange(), line = t.value.slice(r[0], r[1]), pos = t.selectionStart, nl;
    if (/^☐ /.test(line)) nl = '☑ ' + line.slice(2); else if (/^☑ /.test(line)) nl = '☐ ' + line.slice(2); else nl = '☐ ' + line;
    t.setRangeText(nl, r[0], r[1], 'preserve'); var d = nl.length - line.length; t.selectionStart = t.selectionEnd = Math.max(r[0], pos + d);
    t.dispatchEvent(new Event('input'));
  }
  t.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey && !e.ctrlKey && !e.isComposing) {
      var r = lineRange(), line = t.value.slice(r[0], r[1]);
      if (/^[☐☑] /.test(line) && t.selectionStart === t.selectionEnd) {
        e.preventDefault();
        if (line.length <= 2) { t.setRangeText('', r[0], r[1], 'end'); }
        else { t.setRangeText('\n☐ ', t.selectionStart, t.selectionEnd, 'end'); }
        t.dispatchEvent(new Event('input'));
      }
    }
  });
  t.addEventListener('dblclick', function () { var r = lineRange(); if (/^[☐☑] /.test(t.value.slice(r[0], r[1])) && t.selectionStart - r[0] <= 2) toggleCheck(); });
  $('mCheck').onclick = function () { closePops(); t.focus(); toggleCheck(); };
  // ── 비밀번호 잠금
  $('mLock').onclick = function () {
    flush();
    if (!M.locked) { closePops('lockset'); $('lockset').hidden = false; $('pw1').value = $('pw2').value = ''; $('lsmsg').textContent = ''; $('pw1').focus(); return; }
    if (!M.open) { closePops(); toast('먼저 비밀번호로 열어 주세요'); return; }
    closePops(); if (confirm('잠금을 영구히 풀까요? 비밀번호 없이 누구나 볼 수 있게 돼요.')) window.memo.unlockForever(id).then(function (r) { if (r && r.error) toast(r.error); else toast('잠금을 풀었어요'); });
  };
  $('lsNo').onclick = function () { $('lockset').hidden = true; };
  $('lsf').onsubmit = function (e) {
    e.preventDefault(); var a = $('pw1').value, b = $('pw2').value;
    if (a.length < 4) { $('lsmsg').textContent = '비밀번호는 4자 이상으로 정해 주세요.'; return; }
    if (a !== b) { $('lsmsg').textContent = '두 비밀번호가 달라요.'; $('pw2').focus(); return; }
    flush(); $('lsYes').disabled = true;
    window.memo.lock(id, a).then(function (r) { $('lsYes').disabled = false; if (r && r.error) { $('lsmsg').textContent = r.error; return; } $('lockset').hidden = true; t.value = ''; toast('잠갔어요. 비밀번호를 잊지 마세요'); });
  };
  $('unf').onsubmit = function (e) {
    e.preventDefault(); var pw = $('unpw').value; if (!pw) { $('unpw').focus(); return; }
    $('unmsg').textContent = '여는 중…';
    window.memo.unlock(id, pw).then(function (r) { $('unpw').value = ''; if (r && r.error) { $('unmsg').textContent = r.error; $('unpw').focus(); } else { $('unmsg').textContent = ''; wasClosed = true; load(false); } });
  };
  $('bRelock').onclick = function () { flush(); window.memo.relock(id); };
  window.memo.onChanged(function () { load(false) });
  load(true);
})();
