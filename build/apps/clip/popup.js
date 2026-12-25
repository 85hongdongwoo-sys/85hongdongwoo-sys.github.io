(function () {
  var $ = function (s) { return document.getElementById(s) }, D = null, F = 'all', sel = 0, view = [], stay = false, editId = null;
  function ago(t) { var s = (Date.now() - t) / 1000; if (s < 60) return '방금'; if (s < 3600) return Math.floor(s / 60) + '분 전'; if (s < 86400) return Math.floor(s / 3600) + '시간 전'; var d = new Date(t); return (d.getMonth() + 1) + '/' + d.getDate(); }
  function hl(s, q) { s = HL.esc(s); if (!q) return s; var i = s.toLowerCase().indexOf(HL.esc(q).toLowerCase()); return i < 0 ? s : s.slice(0, i) + '<mark>' + s.slice(i, i + HL.esc(q).length) + '</mark>' + s.slice(i + HL.esc(q).length) }
  function load(reset) { window.api.call('get').then(function (r) { D = r; if (reset) sel = 0; render(); syncSet(); }) }
  function render() {
    var q = $('q').value.trim().toLowerCase(), L = D.items.slice();
    L.sort(function (a, b) { return (b.pin ? 1 : 0) - (a.pin ? 1 : 0) || b.at - a.at });
    if (F === 'pin') L = L.filter(function (i) { return i.pin });
    if (q) L = L.filter(function (i) { return i.text.toLowerCase().indexOf(q) >= 0 });
    view = L; if (sel >= L.length) sel = Math.max(0, L.length - 1);
    $('cnt').textContent = D.items.length + '개 기록 · ★ ' + D.items.filter(function (i) { return i.pin }).length;
    $('paused').hidden = !D.paused; if (D.paused) $('paused').textContent = '⏸ 기록을 잠깐 멈췄어요 (' + Math.ceil(D.paused / 60000) + '분 남음) — 설정에서 다시 켤 수 있어요';
    if (!L.length) { $('list').innerHTML = '<div class="empty">' + (q ? '"' + HL.esc(q) + '"이(가) 들어간 기록이 없어요' : F === 'pin' ? '★를 누르면 자주 쓰는 글이 여기 고정돼요' : '아직 기록이 없어요.<br>평소처럼 Ctrl+C로 복사하면 여기에 쌓여요.') + '</div>'; return; }
    $('list').innerHTML = L.slice(0, 300).map(function (it, i) { var one = it.text.replace(/\s+/g, ' ').trim().slice(0, 300); return '<li role="option" data-id="' + HL.esc(it.id) + '" class="' + (i === sel ? 'sel ' : '') + (it.pin ? 'pinned' : '') + '" aria-selected="' + (i === sel) + '"><span class="k">' + (i < 9 ? i + 1 : '') + '</span><div class="t"><p>' + hl(one, q) + '</p><small>' + ago(it.at) + ' · ' + it.text.length + '자' + (it.n > 1 ? ' · ' + it.n + '번 씀' : '') + '</small></div><span class="a"><button data-a="pin" class="' + (it.pin ? 'on' : '') + '" title="고정">★</button><button data-a="edit" title="고치기">✎</button><button data-a="del" title="지우기">🗑</button></span></li>' }).join('');
    var s = $('list').querySelector('.sel'); if (s) s.scrollIntoView({ block: 'nearest' });
  }
  function pick(i, paste) { var it = view[i]; if (!it) return; window.api.call('pick', it.id, paste).then(function (r) { if (r.ok && !r.pasted) HL.toast('복사했어요. Ctrl+V로 붙여 넣으세요'); }) }
  $('list').addEventListener('click', function (e) {
    var li = e.target.closest('li'); if (!li) return; var i = view.findIndex(function (x) { return x.id === li.dataset.id }), it = view[i], a = e.target.dataset.a;
    if (a === 'pin') window.api.call('pin', it.id);
    else if (a === 'del') window.api.call('del', it.id);
    else if (a === 'edit') { editId = it.id; $('etext').value = it.text; $('editp').hidden = false; $('etext').focus(); }
    else pick(i, true);
  });
  document.addEventListener('keydown', function (e) {
    if (!$('editp').hidden) { if (e.key === 'Escape') $('editp').hidden = true; return; }
    if (!$('panel').hidden) { if (e.key === 'Escape') $('panel').hidden = true; return; }
    if (e.key === 'ArrowDown') { e.preventDefault(); sel = Math.min(view.length - 1, sel + 1); render(); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(0, sel - 1); render(); }
    else if (e.key === 'Enter') { e.preventDefault(); pick(sel, !e.shiftKey); }
    else if (e.key === 'Escape') { if ($('q').value) { $('q').value = ''; render(); } else window.api.call('hide'); }
    else if (e.key === 'Delete' && document.activeElement !== $('q') && view[sel]) window.api.call('del', view[sel].id);
    else if (e.altKey && /^[1-9]$/.test(e.key)) { e.preventDefault(); pick(+e.key - 1, true); }
    else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'p' && view[sel]) { e.preventDefault(); window.api.call('pin', view[sel].id); }
  });
  $('q').oninput = function () { sel = 0; render(); };
  document.querySelector('.tabs').onclick = function (e) { var b = e.target.closest('button'); if (!b) return; F = b.dataset.f; sel = 0; Array.prototype.forEach.call(this.children, function (x) { x.classList.toggle('on', x === b) }); render(); };
  $('bX').onclick = function () { window.api.call('hide') };
  $('bStay').onclick = function () { stay = !stay; this.style.background = stay ? 'rgba(255,255,255,.4)' : ''; window.api.call('stay', stay); HL.toast(stay ? '창을 고정했어요' : '다른 곳을 누르면 닫혀요'); };
  $('bSet').onclick = function () { $('panel').hidden = false; };
  $('pClose').onclick = function () { $('panel').hidden = true; $('q').focus(); };
  function syncSet() { var S = D.settings; $('hotkey').value = S.hotkey; $('max').value = S.max; ['autoPaste', 'persist', 'privacy', 'startup'].forEach(function (k) { $(k).checked = !!S[k] }); $('pause').textContent = D.paused ? '▶ 다시 기록하기' : '⏸ 10분 멈추기'; }
  function set(p) { return window.api.call('set', p).then(function (r) { if (r && r.hotkeyOk === false) HL.toast('그 단축키는 다른 프로그램이 쓰고 있어요. 다른 걸 골라 주세요'); load(); }) }
  $('hotkey').onchange = function () { set({ hotkey: this.value }).then(function () { HL.toast('이제 ' + $('hotkey').selectedOptions[0].textContent + '로 열어요') }) };
  $('max').onchange = function () { set({ max: +this.value }) };
  ['autoPaste', 'privacy', 'startup'].forEach(function (k) { $(k).onchange = function () { var p = {}; p[k] = this.checked; set(p) } });
  $('persist').onchange = function () { set({ persist: this.checked }); HL.toast(this.checked ? '기록을 이 PC에 저장해요' : '이제 프로그램을 끄면 기록이 사라져요') };
  $('pause').onclick = function () { window.api.call('pause', D.paused ? 0 : 10).then(function () { load() }) };
  var clearT = null;
  $('clear').onclick = function () {
    var b = this; if (!clearT) { b.textContent = '한 번 더 누르면 지워요'; b.classList.add('pri'); clearT = setTimeout(function () { clearT = null; b.textContent = '기록 지우기 (★ 빼고)'; b.classList.remove('pri'); }, 3000); return; }
    clearTimeout(clearT); clearT = null; b.textContent = '기록 지우기 (★ 빼고)'; b.classList.remove('pri');
    window.api.call('clear').then(function (n) { HL.toast('지웠어요 (★ ' + n + '개 남김)') });
  };
  $('eSave').onclick = function () { window.api.call('edit', editId, $('etext').value); $('editp').hidden = true; };
  $('eCancel').onclick = function () { $('editp').hidden = true; };
  $('site').onclick = function () { window.api.call('hl:openSite', '/text/char-count.html') };
  window.api.on('changed', function () { load() });
  window.api.on('opened', function () { $('panel').hidden = true; $('editp').hidden = true; $('q').value = ''; sel = 0; load(true); setTimeout(function () { $('q').focus() }, 30); });
  load(true); HL.footer($('tip'), $('upd'), '/text/clipboard-history.html');
})();
