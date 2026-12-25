(function () {
  var $ = function (s) { return document.getElementById(s) }, S = null, last = -1, fired = {};
  function load() { window.api.call('get').then(function (r) { S = r.data.settings; render(true); }); }
  function notify(title, body) { try { new Notification(title, { body: body, silent: false }); } catch (e) { } }
  function render(force) {
    if (!S) return; var now = new Date(), sec = Math.floor(now / 1000); if (!force && sec === last) return; last = sec;
    var o = KT.state(S, now), c = $('card');
    c.className = 'card drag ' + (S.theme || 'navy') + (o.k === 'over' ? ' over' : '');
    $('bTop').classList.toggle('on', !!S.top);
    if (o.off && o.k !== 'on') { $('lbl').textContent = '오늘은 쉬는 날 😊'; $('badge').textContent = '주말'; $('big').textContent = KT.clock(now, true); $('bar').style.width = '0'; var nd = new Date(now); do { nd.setDate(nd.getDate() + 1); } while (nd.getDay() === 0 || nd.getDay() === 6); $('at').textContent = '다음 출근 ' + ['일', '월', '화', '수', '목', '금', '토'][nd.getDay()] + '요일 ' + KT.clock(o.sc.st, S.h24); $('pct').textContent = ''; return; }
    $('lbl').textContent = o.k === 'pre' ? '출근까지' : o.k === 'on' ? '퇴근까지' : '퇴근 시간 지남';
    $('badge').textContent = o.k === 'pre' ? '출근 전' : o.k === 'on' ? '근무 중' : '야근 중';
    $('big').textContent = (o.k === 'over' ? '+' : '') + KT.big(o.ms, S.sec);
    $('bar').style.width = (o.pct * 100).toFixed(1) + '%';
    $('at').textContent = (o.k === 'pre' ? '출근 ' + KT.clock(o.sc.st, S.h24) + ' · ' : '') + '퇴근 ' + KT.clock(o.sc.en, S.h24);
    $('pct').textContent = o.k === 'on' ? Math.floor(o.pct * 100) + '%' : '';
    var key = o.sc.st.getTime();
    if (o.k === 'on' && S.noti > 0 && o.ms <= S.noti * 60000 && o.ms > S.noti * 60000 - 90000 && !fired[key + 'p']) { fired[key + 'p'] = 1; notify('퇴근 ' + S.noti + '분 전이에요', '퇴근 ' + KT.clock(o.sc.en, S.h24) + ' · 슬슬 정리해요'); }
    if (o.k === 'over' && o.ms < 90000 && S.notiEnd && !fired[key + 'e']) { fired[key + 'e'] = 1; notify('퇴근 시간이에요! 🎉', '오늘도 수고했어요'); }
  }
  setInterval(render, 250);
  $('bSet').onclick = function () { window.api.call('settings') };
  $('bTop').onclick = function () { window.api.call('set', { top: !S.top }) };
  $('bHide').onclick = function () { window.api.call('hide') };
  window.api.on('changed', load);
  load();
})();
