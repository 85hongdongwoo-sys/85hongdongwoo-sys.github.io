(function () {
  var $ = function (s) { return document.getElementById(s) }, D = null, base = 0, baseAt = 0, NAME = { focus: '집중', short: '짧은 휴식', long: '긴 휴식' };
  function load() { window.api.call('get').then(function (r) { D = r.data; base = r.left; baseAt = Date.now(); D.today = r.today; draw(); }) }
  function left() { var t = D.timer; return t && t.running ? Math.max(0, base - (Date.now() - baseAt)) : base; }
  function len(m) { var s = D.settings; return (m === 'focus' ? s.focus : m === 'short' ? s.short : s.long) * 60000; }
  function draw() {
    if (!D) return; var t = D.timer || { mode: 'focus', running: false }, S = D.settings, l = left(), s = Math.ceil(l / 1000);
    $('card').className = 'card drag ' + (S.theme || 'navy') + (t.mode !== 'focus' ? ' rest' : '') + ($('card').classList.contains('flash') ? ' flash' : '');
    $('mode').textContent = NAME[t.mode] + (t.running ? '' : ' · 멈춤');
    $('task').textContent = t.mode === 'focus' ? (D.task || '') : '잠깐 쉬어요 ☕';
    $('big').textContent = HL.two(Math.floor(s / 60)) + ':' + HL.two(s % 60);
    $('bar').style.width = (100 - l / len(t.mode) * 100).toFixed(1) + '%';
    $('bRun').textContent = t.running ? '⏸' : '▶'; $('bRun').setAttribute('aria-label', t.running ? '멈추기' : '시작');
    var L = D.log[D.today] || { n: 0, min: 0 }; $('today').textContent = '오늘 ' + L.n + '회 · ' + L.min + '분';
    var r = (t.round || 0) % S.every; $('dots').textContent = '●'.repeat(r) + '○'.repeat(S.every - r);
  }
  setInterval(draw, 250);
  $('bRun').onclick = function () { window.api.call('toggle') };
  $('bSkip').onclick = function () { window.api.call('skip') };
  $('bReset').onclick = function () { window.api.call('reset') };
  $('bSet').onclick = function () { window.api.call('settings') };
  $('bHide').onclick = function () { window.api.call('hide') };
  window.api.on('changed', load);
  window.api.on('done', function (x) {
    if (x.away) { try { new Notification('자리를 비운 동안 시간이 끝났어요', { body: '이번 집중은 기록에 넣지 않았어요', silent: true }) } catch (e) { } return; }
    if (x.skipped) return;
    var c = $('card'); c.classList.remove('flash'); void c.offsetWidth; c.classList.add('flash'); setTimeout(function () { c.classList.remove('flash') }, 2200);
    if (D && D.settings.sound) SND(D.settings.volume, x.to === 'focus' ? 'focus' : 'rest');
    try { new Notification(x.from === 'focus' ? '집중 끝! 잠깐 쉬어요 ☕' : '휴식 끝! 다시 집중해요 💪', { body: x.from === 'focus' ? (x.to === 'long' ? '긴 휴식 시간이에요' : '짧게 쉬고 와요') : (D && D.settings.autoNext ? '바로 시작했어요' : '시계의 ▶를 누르면 시작해요'), silent: true }) } catch (e) { }
  });
  load();
})();
