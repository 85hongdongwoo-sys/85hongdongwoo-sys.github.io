(function () {
  var $ = function (s) { return document.getElementById(s) }, D = null, COLORS = [], F = { id: null, kind: 'count', color: null };
  var y = new Date().getFullYear();
  var PRE = [['내 생일 🎂', 'yearly', ''], ['사귄 날 💕', 'since', ''], ['전역일 🎖', 'count', ''], ['시험 📝', 'count', ''], ['여행 출발 ✈', 'count', ''], ['크리스마스 🎄', 'yearly', y + '-12-25'], ['새해 🎉', 'yearly', (y + 1) + '-01-01'], ['월급날 💰', 'count', '']];
  $('pre').innerHTML = PRE.map(function (p, i) { return '<button data-i="' + i + '">' + p[0] + '</button>' }).join('');
  function form(it) {
    F = { id: it ? it.id : null, kind: it ? it.kind : 'count', color: it ? it.color : COLORS[(D.items.length) % COLORS.length] };
    $('title').value = it ? it.title : ''; $('date').value = it ? it.date : ''; $('err').textContent = '';
    $('ftitle').textContent = it ? '디데이 고치기' : '디데이 추가'; $('saveBtn').textContent = it ? '저장하기' : '＋ 추가하기'; $('cancel').hidden = !it;
    sync();
  }
  function sync() {
    Array.prototype.forEach.call($('kind').children, function (b) { b.classList.toggle('on', b.dataset.v === F.kind) });
    $('cols').innerHTML = COLORS.map(function (c) { return '<button style="background:' + c + '" data-c="' + c + '" class="' + (c === F.color ? 'on' : '') + '" aria-label="색 ' + c + '"></button>' }).join('');
    var v = $('date').value; $('prev').textContent = v ? DD.info({ date: v, kind: F.kind }, new Date()).label : '';
  }
  function list() {
    var now = new Date(), L = D.items.slice().sort(function (a, b) { return DD.info(a, now).sort - DD.info(b, now).sort });
    $('cnt').textContent = '디데이 ' + D.items.length + '개';
    $('list').innerHTML = L.length ? L.map(function (it) { var f = DD.info(it, now); return '<li data-id="' + HL.esc(it.id) + '"><input type="checkbox" ' + (it.show !== false ? 'checked' : '') + ' title="바탕화면에 보이기" aria-label="바탕화면에 보이기"><i style="background:' + HL.esc(it.color) + '"></i><div class="t"><b>' + HL.esc(it.title) + '</b><small>' + DD.fmt(DD.parse(it.date)) + ' · ' + { count: '남은 날', since: '그날부터', yearly: '매년' }[it.kind] + '</small></div><span class="n">' + f.label + '</span><button data-a="edit">고치기</button><button data-a="del">지우기</button></li>' }).join('') : '<div class="empty">아직 디데이가 없어요. 위에서 추가해 보세요.</div>';
  }
  function setSync() {
    var S = D.settings; $('max').value = S.max; $('opacity').value = Math.round((S.opacity || 1) * 100); $('notiBefore').value = S.notiBefore;
    ['top', 'notiDay', 'startup'].forEach(function (k) { $(k).checked = !!S[k] });
    Array.prototype.forEach.call($('theme').children, function (b) { b.classList.toggle('on', b.dataset.v === S.theme) });
  }
  function load(first) { window.api.call('get').then(function (r) { D = r.data; COLORS = r.colors; if (first) form(null); list(); setSync(); }) }
  $('pre').onclick = function (e) { var b = e.target.closest('button'); if (!b) return; var p = PRE[+b.dataset.i]; $('title').value = p[0].replace(/\s\S+$/, '') ; F.kind = p[1]; if (p[2]) $('date').value = p[2]; sync(); if (!p[2]) $('date').focus(); };
  $('kind').onclick = function (e) { var b = e.target.closest('button'); if (b) { F.kind = b.dataset.v; sync(); } };
  $('cols').onclick = function (e) { var b = e.target.closest('button'); if (b) { F.color = b.dataset.c; sync(); } };
  $('date').oninput = sync;
  $('saveBtn').onclick = function () {
    if (!$('date').value) { $('err').textContent = '날짜를 골라 주세요.'; $('date').focus(); return; }
    window.api.call('save', { id: F.id, title: $('title').value, date: $('date').value, kind: F.kind, color: F.color, show: true }).then(function (r) { if (r.error) { $('err').textContent = r.error; return; } HL.toast(F.id ? '고쳤어요' : '추가했어요. 바탕화면에 보여요'); form(null); });
  };
  $('title').addEventListener('keydown', function (e) { if (e.key === 'Enter') $('saveBtn').click() });
  $('cancel').onclick = function () { form(null) };
  $('list').addEventListener('click', function (e) {
    var li = e.target.closest('li'); if (!li) return; var it = D.items.find(function (x) { return x.id === li.dataset.id }); if (!it) return;
    if (e.target.matches('input[type=checkbox]')) { var c = Object.assign({}, it, { show: e.target.checked }); window.api.call('save', c); return; }
    var a = e.target.dataset.a;
    if (a === 'edit') { form(it); $('title').focus(); window.scrollTo(0, 0); document.querySelector('main').scrollTop = 0; }
    else if (a === 'del' && confirm('"' + it.title + '" 디데이를 지울까요?')) window.api.call('del', it.id);
  });
  function set(p) { window.api.call('set', p) }
  $('theme').onclick = function (e) { var b = e.target.closest('button'); if (b) set({ theme: b.dataset.v }) };
  $('max').onchange = function () { set({ max: +this.value }) }; $('notiBefore').onchange = function () { set({ notiBefore: +this.value }) };
  $('opacity').oninput = function () { set({ opacity: this.value / 100 }) };
  ['top', 'notiDay', 'startup'].forEach(function (k) { $(k).onchange = function () { var p = {}; p[k] = this.checked; set(p) } });
  $('pos').onclick = function () { window.api.call('resetPos'); HL.toast('화면 오른쪽 위로 옮겼어요') };
  $('reset').onclick = function () { window.api.call('reset'); HL.toast('설정을 기본값으로 되돌렸어요') };
  $('site').onclick = function () { window.api.call('hl:openSite', '/calendar/dday.html') };
  window.api.on('changed', function () { load(false) });
  load(true); HL.footer($('tip'), $('upd'), '/calendar/dday-widget.html');
})();
