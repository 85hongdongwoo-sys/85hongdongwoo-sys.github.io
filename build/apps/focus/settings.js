(function () {
  var $ = function (s) { return document.getElementById(s) }, D = null, today = '';
  var PRE = [[25, 5, 15, '25 · 5분', '기본 뽀모도로'], [50, 10, 20, '50 · 10분', '긴 집중'], [15, 3, 10, '15 · 3분', '짧게 자주']];
  $('pre').innerHTML = PRE.map(function (p, i) { return '<button data-i="' + i + '"><b>' + p[3] + '</b><span>' + p[4] + '</span></button>' }).join('');
  function key(d) { return d.getFullYear() + '-' + HL.two(d.getMonth() + 1) + '-' + HL.two(d.getDate()) }
  function load() { window.api.call('get').then(function (r) { D = r.data; today = r.today; sync(); }) }
  function sync() {
    var S = D.settings, L = D.log[today] || { n: 0, min: 0, tasks: {} };
    $('sN').textContent = L.n + '회'; $('sM').textContent = L.min >= 60 ? Math.floor(L.min / 60) + '시간 ' + (L.min % 60) + '분' : L.min + '분';
    var g = Math.min(100, Math.round(L.n / S.goal * 100)); $('sG').textContent = g + '%'; $('gBar').style.width = g + '%';
    var days = [], mx = 1, tot = 0; for (var i = 6; i >= 0; i--) { var d = new Date(); d.setDate(d.getDate() - i); var v = (D.log[key(d)] || {}).min || 0; tot += v; mx = Math.max(mx, v); days.push([d, v]); }
    $('wk').textContent = '합계 ' + (tot >= 60 ? Math.floor(tot / 60) + '시간 ' + tot % 60 + '분' : tot + '분');
    $('chart').innerHTML = days.map(function (x, i) { var h = Math.round(x[1] / mx * 76), X = 14 + i * 46; return '<rect x="' + X + '" y="' + (92 - h) + '" width="30" height="' + Math.max(h, 1) + '" rx="5" fill="' + (i === 6 ? '#4F46E5' : '#A5B4FC') + '"/><text x="' + (X + 15) + '" y="108" font-size="10" text-anchor="middle" fill="#64748B">' + '일월화수목금토'[x[0].getDay()] + '</text>' + (x[1] ? '<text x="' + (X + 15) + '" y="' + (88 - h) + '" font-size="10" text-anchor="middle" fill="#312E81" font-weight="700">' + x[1] + '</text>' : '') }).join('');
    var tk = Object.entries(L.tasks || {}).sort(function (a, b) { return b[1] - a[1] }).slice(0, 5);
    $('tasks').innerHTML = tk.length ? '오늘 한 일: ' + tk.map(function (t) { return '<b>' + HL.esc(t[0]) + '</b> ' + t[1] + '분' }).join(' · ') : '';
    if (document.activeElement !== $('task')) $('task').value = D.task || '';
    ['focus', 'short', 'long', 'every', 'goal'].forEach(function (k) { if (document.activeElement !== $(k)) $(k).value = S[k] });
    ['autoNext', 'sound', 'top', 'hotkeys', 'startup'].forEach(function (k) { $(k).checked = !!S[k] });
    $('volume').value = S.volume; $('opacity').value = Math.round((S.opacity || 1) * 100);
    Array.prototype.forEach.call($('theme').children, function (b) { b.classList.toggle('on', b.dataset.v === S.theme) });
    Array.prototype.forEach.call($('pre').children, function (b) { var p = PRE[+b.dataset.i]; b.classList.toggle('on', p[0] === S.focus && p[1] === S.short && p[2] === S.long) });
    var t = D.timer; $('now').textContent = t ? ({ focus: '집중', short: '짧은 휴식', long: '긴 휴식' }[t.mode] + (t.running ? ' 중' : ' · 멈춤')) : '';
  }
  function set(p) { return window.api.call('set', p).then(function (r) { if (r.hotkeyOk === false) HL.toast('Ctrl+Alt+P를 다른 프로그램이 쓰고 있어요'); }) }
  $('pre').onclick = function (e) { var b = e.target.closest('button'); if (!b) return; var p = PRE[+b.dataset.i]; set({ focus: p[0], short: p[1], long: p[2] }); HL.toast(HL.ro(p[3]) + ' 바꿨어요'); };
  ['focus', 'short', 'long', 'every', 'goal'].forEach(function (k) { $(k).onchange = function () { var p = {}; p[k] = this.value; set(p) } });
  ['autoNext', 'sound', 'top', 'hotkeys', 'startup'].forEach(function (k) { $(k).onchange = function () { var p = {}; p[k] = this.checked; set(p) } });
  $('volume').onchange = function () { set({ volume: +this.value }) }; $('test').onclick = function () { SND(+$('volume').value, 'rest') };
  $('opacity').oninput = function () { set({ opacity: this.value / 100 }) };
  $('theme').onclick = function (e) { var b = e.target.closest('button'); if (b) set({ theme: b.dataset.v }) };
  var tT; $('task').oninput = function () { var v = this.value; clearTimeout(tT); tT = setTimeout(function () { window.api.call('task', v) }, 400) };
  $('pos').onclick = function () { window.api.call('resetPos'); HL.toast('시계를 오른쪽 아래로 옮겼어요') };
  $('resetAll').onclick = function () { window.api.call('resetAll'); HL.toast('설정을 기본값으로 되돌렸어요') };
  $('clearLog').onclick = function () { if (confirm('집중 기록을 모두 지울까요? 되돌릴 수 없어요.')) { window.api.call('clearLog'); HL.toast('기록을 지웠어요') } };
  $('site').onclick = function () { window.api.call('hl:openSite', '/calendar/pomodoro.html') };
  window.api.on('changed', load);
  load(); HL.footer($('tip'), $('upd'), '/calendar/focus-timer.html');
})();
