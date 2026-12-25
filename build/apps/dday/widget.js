(function () {
  var $ = function (s) { return document.getElementById(s) }, D = null, fired = {};
  function load() { window.api.call('get').then(function (r) { D = r.data; render(); notifyCheck(); }) }
  function render() {
    var S = D.settings, now = new Date(), c = $('card');
    c.className = 'card drag ' + (S.theme || 'navy'); $('bTop').classList.toggle('on', !!S.top);
    $('today').textContent = (now.getMonth() + 1) + '/' + now.getDate() + ' (' + '일월화수목금토'[now.getDay()] + ')';
    var L = D.items.filter(function (i) { return i.show !== false }).map(function (i) { return { it: i, f: DD.info(i, now) } }).sort(function (a, b) { return a.f.sort - b.f.sort }).slice(0, S.max);
    if (!L.length) { $('list').innerHTML = '<div class="empty nodrag">＋를 눌러 첫 디데이를 넣어 보세요</div>'; return; }
    $('list').innerHTML = L.map(function (x) { return '<li class="' + (x.f.n === 0 && x.it.kind !== 'since' ? 'today' : '') + (x.f.past && x.it.kind === 'count' ? ' past' : '') + '"><i style="background:' + HL.esc(x.it.color) + '"></i><div class="t"><b>' + HL.esc(x.it.title) + '</b><small>' + DD.fmt(x.f.when) + (x.it.kind === 'yearly' ? ' · 매년' : '') + '</small></div><span class="n">' + x.f.label + '</span></li>' }).join('');
  }
  function notifyCheck() {
    var S = D.settings, now = new Date(), y = now.getFullYear() + '-' + (now.getMonth() + 1) + '-' + now.getDate();
    D.items.forEach(function (it) {
      if (it.kind === 'since') { var f0 = DD.info(it, now); if (S.notiDay && f0.n > 0 && f0.n % 100 === 0) fire(it.id + y + 'c', it.title + ' ' + f0.n + '일째예요 🎉', '오늘이 ' + f0.n + '일째 되는 날이에요'); return; }
      var f = DD.info(it, now);
      if (S.notiDay && f.n === 0) fire(it.id + y + 'd', '오늘은 ' + it.title + ' D-DAY예요', DD.fmt(f.when));
      if (S.notiBefore > 0 && f.n === S.notiBefore) fire(it.id + y + 'b', it.title + ' D-' + f.n, f.n + '일 남았어요 · ' + DD.fmt(f.when));
    });
  }
  function fire(key, title, body) { if (fired[key] || (D.notified && D.notified[key])) return; fired[key] = 1; window.api.call('notified', key); try { new Notification(title, { body: body }) } catch (e) { } }
  $('bAdd').onclick = function () { window.api.call('manage') };
  $('bTop').onclick = function () { window.api.call('set', { top: !D.settings.top }) };
  $('bHide').onclick = function () { window.api.call('hide') };
  $('list').addEventListener('click', function (e) { if (e.target.closest('.empty')) window.api.call('manage') });
  window.api.on('changed', load);
  setInterval(function () { if (D) { render(); notifyCheck(); } }, 60000);
  load();
})();
