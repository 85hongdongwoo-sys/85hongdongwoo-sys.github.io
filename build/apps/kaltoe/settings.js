(function () {
  var $ = function (s) { return document.getElementById(s) }, S = null;
  var PRE = [['09:00', 480, 60, '9시 → 6시', '기본'], ['08:00', 480, 60, '8시 → 5시', '이른 출근'], ['10:00', 480, 60, '10시 → 7시', '늦은 출근'], ['08:30', 480, 60, '8시 반 → 5시 반', ''], ['09:00', 240, 0, '오후 반차', '13시 퇴근'], ['14:00', 240, 0, '오전 반차', '14시 출근']];
  $('pre').innerHTML = PRE.map(function (p, i) { return '<button data-i="' + i + '"><b>' + p[3] + '</b><span>' + p[4] + '</span></button>' }).join('');
  function set(p) { return window.api.call('set', p).then(function (d) { S = d.settings; sync(); }) }
  function sync() {
    $('start').value = S.start; $('wh').value = Math.floor(S.workMin / 60); $('wm').value = S.workMin % 60; $('brk').value = S.brk; $('noti').value = S.noti;
    ['notiEnd', 'autoStart', 'startup', 'weekend', 'top', 'sec', 'h24'].forEach(function (k) { $(k).checked = !!S[k] });
    $('opacity').value = Math.round((S.opacity || 1) * 100);
    Array.prototype.forEach.call($('theme').children, function (b) { b.classList.toggle('on', b.dataset.v === S.theme) });
    Array.prototype.forEach.call($('pre').children, function (b) { var p = PRE[+b.dataset.i]; b.classList.toggle('on', p[0] === S.start && p[1] === S.workMin && p[2] === S.brk) });
    var sm = KT.pHM(S.start); if (sm != null) { var e = sm + S.workMin + S.brk; $('end').textContent = '→ 퇴근 ' + HL.two(Math.floor(e / 60) % 24) + ':' + HL.two(e % 60) + (e >= 1440 ? ' (다음 날)' : ''); }
  }
  function tick() { if (!S) return; var o = KT.state(S, new Date()); $('now').textContent = (o.k === 'pre' ? '출근까지 ' : o.k === 'on' ? '퇴근까지 ' : '퇴근 지남 +') + KT.big(o.ms, true); }
  setInterval(tick, 500);
  $('pre').onclick = function (e) { var b = e.target.closest('button'); if (!b) return; var p = PRE[+b.dataset.i]; set({ start: p[0], workMin: p[1], brk: p[2] }); HL.toast(HL.ro(p[3]) + ' 바꿨어요'); };
  $('start').onchange = function () { if (this.value) set({ start: this.value }) };
  $('punch').onclick = function () { window.api.call('punch').then(function (d) { S = d.settings; sync(); HL.toast('출근 ' + S.start + ' 으로 적었어요'); }) };
  function work() { var h = Math.max(0, Math.min(23, +$('wh').value || 0)), m = Math.max(0, Math.min(59, +$('wm').value || 0)); if (h * 60 + m < 1) { HL.toast('일하는 시간을 1분 이상으로 넣어 주세요'); sync(); return; } set({ workMin: h * 60 + m }) }
  $('wh').onchange = work; $('wm').onchange = work;
  $('brk').onchange = function () { set({ brk: Math.max(0, Math.min(600, +this.value || 0)) }) };
  $('noti').onchange = function () { set({ noti: +this.value }); if (+this.value) try { new Notification('알림을 이렇게 보내요', { body: '퇴근 ' + this.value + '분 전에 알려 드릴게요' }) } catch (e) { } };
  ['notiEnd', 'autoStart', 'startup', 'weekend', 'top', 'sec', 'h24'].forEach(function (k) { $(k).onchange = function () { var p = {}; p[k] = this.checked; set(p) } });
  $('opacity').oninput = function () { set({ opacity: this.value / 100 }) };
  $('theme').onclick = function (e) { var b = e.target.closest('button'); if (b) set({ theme: b.dataset.v }) };
  $('pos').onclick = function () { window.api.call('resetPos'); HL.toast('위젯을 화면 오른쪽 아래로 옮겼어요') };
  $('reset').onclick = function () { window.api.call('reset').then(function (d) { S = d.settings; sync(); HL.toast('기본값으로 되돌렸어요') }) };
  $('pay').onclick = function () { window.api.call('hl:openSite', '/life/leave-timer.html') };
  window.api.on('changed', function () { window.api.call('get').then(function (r) { S = r.data.settings; sync(); }) });
  window.api.call('get').then(function (r) { S = r.data.settings; sync(); tick(); });
  HL.footer($('tip'), $('upd'), '/life/leave-widget.html');
})();
