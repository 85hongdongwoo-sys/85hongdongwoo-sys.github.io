(function () {
  var $ = function (i) { return document.getElementById(i) };
  var D = null, cur, sel = null, col = 0, T = null;
  var COL = [['#EEF0FF', '#2E2A7A', '#C7C9F7'], ['#FDECEC', '#8A1C1C', '#F6B4B4'], ['#E7F5EC', '#14532D', '#A8D8B9'], ['#FFF4DB', '#7A4B00', '#F7D58B'], ['#E6F2FF', '#0B3D91', '#A9CDF5'], ['#F3E8FF', '#5B21B6', '#D8B4FE'], ['#FCE7F3', '#9D174D', '#F9A8D4'], ['#F1F5F9', '#334155', '#CBD5E1']];
  var TH = { navy: '#14286A', violet: '#7C3AED', blue: '#3182F6', white: '#FFFFFF', dark: '#0B0D14' };
  var WD = ['일', '월', '화', '수', '목', '금', '토'];
  function p2(n) { return (n < 10 ? '0' : '') + n }
  function ymd(d) { return d.getFullYear() + '-' + p2(d.getMonth() + 1) + '-' + p2(d.getDate()) }
  var t0 = new Date(); cur = new Date(t0.getFullYear(), t0.getMonth(), 1);
  function S() { return D.settings }
  function applySet() {
    var s = S(), r = document.documentElement.style; r.setProperty('--fs', s.font + 'px'); r.setProperty('--mfs', s.memoFont + 'px');
    document.body.className = 'th-' + s.theme; $('pin').classList.toggle('on', !!s.top);
    $('font').value = s.font; $('fontV').textContent = s.font + 'px'; $('memoFont').value = s.memoFont; $('memoFontV').textContent = s.memoFont + 'px';
    $('opacity').value = Math.round(s.opacity * 100); $('opV').textContent = Math.round(s.opacity * 100) + '%'; $('weekStart').value = s.weekStart;
    $('showHol').checked = !!s.showHol; $('top').checked = !!s.top; $('startup').checked = !!s.startup;
    $('themes').innerHTML = Object.keys(TH).map(function (k) { return '<button class="th' + (k === s.theme ? ' on' : '') + '" data-t="' + k + '" style="background:' + TH[k] + '" title="' + k + '"></button>' }).join('');
  }
  function draw() {
    var s = S(), y = cur.getFullYear(), m = cur.getMonth(), ws = s.weekStart, td = ymd(new Date());
    $('ttl').textContent = y + '년 ' + (m + 1) + '월';
    var h = '';
    for (var i = 0; i < 7; i++) { var w = (i + ws) % 7; h += '<div class="wd' + (w === 0 ? ' sun' : w === 6 ? ' sat' : '') + '">' + WD[w] + '</div>' }
    var off = (new Date(y, m, 1).getDay() - ws + 7) % 7, st = new Date(y, m, 1 - off), rows = Math.ceil((off + new Date(y, m + 1, 0).getDate()) / 7);
    for (var j = 0; j < rows * 7; j++) {
      var d = new Date(st.getFullYear(), st.getMonth(), st.getDate() + j), k = ymd(d), o = d.getMonth() !== m, hol = s.showHol && window.HOL[k], mm = D.memos[k], c = mm ? COL[mm.c || 0] : null;
      h += '<button class="d' + (o ? ' out' : '') + (d.getDay() === 0 ? ' sun' : '') + (d.getDay() === 6 ? ' sat' : '') + (window.HOL[k] ? ' hol' : '') + (k === td ? ' today' : '') + (k === sel ? ' sel' : '') + '" data-k="' + k + '"><span class="n">' + d.getDate() + '</span>' + (hol ? '<span class="h">' + HL.esc(hol) + '</span>' : '') + (mm ? '<span class="m" style="background:' + c[0] + ';color:' + c[1] + '">' + HL.esc(mm.t) + '</span>' : '') + '</button>';
    }
    var g = $('grid'); g.style.gridTemplateRows = '28px repeat(' + rows + ',minmax(0,1fr))'; g.innerHTML = h;
  }
  function cols() { $('cols').innerHTML = '<span style="font-size:12px;color:#64748B">색</span>' + COL.map(function (c, i) { return '<button class="cb' + (i === col ? ' on' : '') + '" data-c="' + i + '" style="background:' + c[2] + '"></button>' }).join('') + '<button class="btn del" id="del">지우기</button>' }
  function pick(k) {
    sel = k; var a = k.split('-'), d = new Date(+a[0], +a[1] - 1, +a[2]);
    $('edT').textContent = (+a[1]) + '월 ' + (+a[2]) + '일 (' + WD[d.getDay()] + ')' + (window.HOL[k] ? ' · ' + window.HOL[k] : '');
    $('ta').value = (D.memos[k] && D.memos[k].t) || ''; col = (D.memos[k] && D.memos[k].c) || 0; cols(); draw();
  }
  function commit() {
    if (!sel) return; var t = $('ta').value, m = t.trim() ? { t: t, c: col, u: Date.now() } : null;
    if (m) D.memos[sel] = m; else delete D.memos[sel];
    window.api.call('memo', sel, m); draw(); $('saved').textContent = '저장됨 ✓'; clearTimeout(window._sv); window._sv = setTimeout(function () { $('saved').textContent = '' }, 1200);
  }
  function go(n) { cur = new Date(cur.getFullYear(), cur.getMonth() + n, 1); draw() }
  function today() { var t = new Date(); cur = new Date(t.getFullYear(), t.getMonth(), 1); pick(ymd(t)); $('ta').focus() }
  function set(p) { window.api.call('set', p).then(function (s) { D.settings = s; applySet(); draw() }) }
  $('grid').addEventListener('click', function (e) { var b = e.target.closest('.d'); if (!b) return; var a = b.dataset.k.split('-'); if (+a[1] - 1 !== cur.getMonth()) cur = new Date(+a[0], +a[1] - 1, 1); pick(b.dataset.k); $('ta').focus() });
  $('ta').addEventListener('input', function () { if (!sel) pick(ymd(new Date())); clearTimeout(T); T = setTimeout(commit, 300) });
  $('ta').addEventListener('blur', function () { clearTimeout(T); if (sel) commit() });
  $('cols').addEventListener('click', function (e) { var b = e.target.closest('.cb'); if (b) { col = +b.dataset.c; cols(); if (sel && D.memos[sel]) commit(); return } if (e.target.id === 'del' && sel && D.memos[sel] && confirm('이 날 메모를 지울까요?')) { $('ta').value = ''; commit() } });
  $('prev').onclick = function () { go(-1) }; $('next').onclick = function () { go(1) }; $('today').onclick = today;
  $('findBtn').onclick = function () { $('find').hidden = !$('find').hidden; if (!$('find').hidden) $('q').focus() };
  $('q').addEventListener('input', function () { var q = this.value.trim(), h = ''; if (q) Object.keys(D.memos).sort().forEach(function (k) { if (D.memos[k].t.indexOf(q) >= 0) h += '<button data-k="' + k + '"><b>' + k.replace(/-/g, '.') + '</b>' + HL.esc(D.memos[k].t.split('\n')[0].slice(0, 60)) + '</button>' }); $('res').innerHTML = q ? (h || '<p style="font-size:13px;color:#64748B;margin:4px">찾는 메모가 없어요.</p>') : '' });
  $('res').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; var a = b.dataset.k.split('-'); cur = new Date(+a[0], +a[1] - 1, 1); pick(b.dataset.k) });
  $('pin').onclick = function () { window.api.call('top', !S().top).then(function (on) { D.settings.top = on; applySet() }) };
  $('setBtn').onclick = function () { $('set').hidden = false }; $('setX').onclick = function () { $('set').hidden = true };
  $('set').addEventListener('click', function (e) { if (e.target.id === 'set') $('set').hidden = true; var b = e.target.closest('.th'); if (b) set({ theme: b.dataset.t }) });
  $('font').oninput = function () { set({ font: +this.value }) }; $('memoFont').oninput = function () { set({ memoFont: +this.value }) };
  $('opacity').oninput = function () { set({ opacity: this.value / 100 }) }; $('weekStart').onchange = function () { set({ weekStart: +this.value }) };
  $('showHol').onchange = function () { set({ showHol: this.checked }) }; $('top').onchange = function () { set({ top: this.checked }) }; $('startup').onchange = function () { set({ startup: this.checked }) };
  $('bak').onclick = function () { window.api.call('backup').then(function (p) { if (p) HL.toast('백업했어요') }) };
  $('rst').onclick = function () { window.api.call('restore').then(function (r) { if (!r) return; if (r.error) return alert(r.error); load(function () { HL.toast('메모 ' + r.n + '개를 불러왔어요') }) }) };
  $('prn').onclick = function () { $('set').hidden = true; setTimeout(function () { window.api.call('print') }, 200) };
  $('def').onclick = function () { window.api.call('reset').then(function (s) { D.settings = s; applySet(); draw() }) };
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { $('set').hidden = true; $('find').hidden = true }
    if ((e.ctrlKey || e.metaKey) && e.key === 'f') { e.preventDefault(); $('find').hidden = false; $('q').focus() }
    if (e.target.tagName === 'TEXTAREA' || e.target.tagName === 'INPUT') return;
    if (e.key === 'PageUp' || e.key === 'ArrowLeft') go(-1); if (e.key === 'PageDown' || e.key === 'ArrowRight') go(1); if (e.key === 't' || e.key === 'T') today();
  });
  function load(cb) { window.api.call('get').then(function (d) { D = d; applySet(); draw(); cols(); if (sel) pick(sel); if (cb) cb() }) }
  window.api.on('changed', function () { load() }); window.api.on('today', today);
  load(function () { pick(ymd(new Date())) }); HL.footer($('tip'), $('upd'), '/calendar/memo.html');
})();
