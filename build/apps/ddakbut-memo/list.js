(function () {
  var $ = function (s) { return document.getElementById(s) }, F = 'all', D = null, toastT;
  try { F = localStorage.getItem('f') || 'all'; $('sort').value = localStorage.getItem('s') || 'upd'; } catch (e) { }
  function toast(s) { var el = $('toast'); el.textContent = s; el.hidden = false; clearTimeout(toastT); toastT = setTimeout(function () { el.hidden = true }, 2200); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c] }) }
  function hl(s, q) { s = esc(s); if (!q) return s; var i = s.toLowerCase().indexOf(esc(q).toLowerCase()); return i < 0 ? s : s.slice(0, i) + '<mark>' + s.slice(i, i + esc(q).length) + '</mark>' + s.slice(i + esc(q).length) }
  function when(t) {
    var d = new Date(t), n = new Date(), p = function (x) { return (x < 10 ? '0' : '') + x };
    if (d.toDateString() === n.toDateString()) return '오늘 ' + p(d.getHours()) + ':' + p(d.getMinutes());
    var y = new Date(n.getFullYear(), n.getMonth(), n.getDate() - 1); if (d.toDateString() === y.toDateString()) return '어제 ' + p(d.getHours()) + ':' + p(d.getMinutes());
    return (d.getFullYear() !== n.getFullYear() ? d.getFullYear() + '. ' : '') + (d.getMonth() + 1) + '. ' + d.getDate() + '.';
  }
  function render() {
    if (!D) return;
    var q = $('q').value.trim(), s = $('sort').value, live = D.memos.filter(function (m) { return !m.deleted }), tr = D.memos.filter(function (m) { return m.deleted });
    $('cnt').textContent = '메모 ' + live.length + '개 · 보이는 메모 ' + live.filter(function (m) { return m.visible }).length + '개' + (tr.length ? ' · 휴지통 ' + tr.length + '개' : '');
    var L = F === 'trash' ? tr : live.filter(function (m) { return F === 'all' || (F === 'on' ? m.visible : !m.visible) });
    if (q) L = L.filter(function (m) { return !m.locked && (m.text || '').toLowerCase().indexOf(q.toLowerCase()) >= 0 });
    L = L.slice().sort(function (a, b) {
      if (s === 'new') return b.created - a.created; if (s === 'old') return a.created - b.created;
      if (s === 'abc') return (a.text || '').trim().localeCompare((b.text || '').trim(), 'ko'); return b.updated - a.updated;
    });
    document.querySelectorAll('.tabs button').forEach(function (b) { b.setAttribute('aria-selected', String(b.dataset.f === F)) });
    $('bulk').hidden = F === 'trash'; $('trashBar').hidden = F !== 'trash';
    if (!L.length) {
      $('list').innerHTML = '<div class="empty">' + (q ? '"' + esc(q) + '"이(가) 들어간 메모가 없어요.' : F === 'trash' ? '휴지통이 비어 있어요.' : F === 'off' ? '숨긴 메모가 없어요.' : '아직 메모가 없어요.<br>＋ 새 메모를 눌러 시작해 보세요.') + '</div>'; return;
    }
    $('list').innerHTML = L.map(function (m) {
      var txt = (m.text || '').trim(), first = m.locked ? '🔒 잠긴 메모' : (txt.split('\n')[0] || '(빈 메모)'), rest = m.locked ? '비밀번호로 열 수 있어요' : txt.split('\n').slice(1).join(' ').trim();
      var act = F === 'trash' ? '<button data-a="restore">되살리기</button><button data-a="purge" class="danger">완전히 삭제</button>'
        : (m.visible ? '<button data-a="hide">숨기기</button>' : '<button data-a="show">보이기</button>') + '<button data-a="trash" class="danger">휴지통</button>';
      return '<div class="card' + (m.visible || F === 'trash' ? '' : ' off') + '" data-id="' + esc(m.id) + '" tabindex="0" role="button" aria-label="' + esc(first) + ' 열기"><span class="sw2" style="background:' + esc(m.color) + ';box-shadow:inset 0 0 0 1px rgba(0,0,0,.08)"></span>' +
        '<div class="tx"><b>' + hl(first.slice(0, 80), q) + '</b>' + (rest ? '<p>' + hl(rest.slice(0, 200), q) + '</p>' : '') + '<small>' + (F === 'trash' ? '지운 날 ' + when(m.deletedAt) : '고친 날 ' + when(m.updated)) + (m.top ? ' · 📌 항상 위' : '') + (m.visible ? '' : ' · 숨김') + '</small></div>' +
        '<div class="act">' + act + '</div></div>';
    }).join('');
  }
  function reload() { window.memo.all().then(function (d) { D = d; syncSet(); render(); }); }
  function syncSet() {
    var S = D.settings; $('sTheme').value = S.theme || 'system';
    var th = S.theme || 'system'; document.body.classList.toggle('dark', th === 'dark' || (th === 'system' && matchMedia('(prefers-color-scheme: dark)').matches)); $('sStart').checked = !!S.startup; $('sHot').checked = !!S.hotkeys; $('sSnap').checked = !!S.snap;
    if (!$('sFont').options.length) $('sFont').innerHTML = [12, 13, 14, 15, 16, 18, 20, 24].map(function (n) { return '<option value="' + n + '">' + n + 'px</option>' }).join('');
    $('sFont').value = S.font; $('ver').textContent = '딱붙메모 ' + D.version;
    var T = D.tools || [], d = new Date(), k = (d.getFullYear() * 400 + d.getMonth() * 31 + d.getDate()) % (T.length || 1), t = T[k];
    if (t) { $('tip').hidden = false; $('tip').dataset.u = t[1]; $('tip').innerHTML = '<b>오늘의 추천 도구</b><span>' + esc(t[0]) + ' · ' + esc(t[2]) + '</span><em>열기 ›</em>'; }
    if (D.update) { $('upd').hidden = false; $('upd').textContent = '⬆ 새 버전 ' + D.update.version + '이 나왔어요 — 눌러서 받기 (메모는 그대로 남아요)'; }
  }
  $('list').addEventListener('click', function (e) {
    var c = e.target.closest('.card'); if (!c) return; var id = c.dataset.id, b = e.target.closest('button[data-a]');
    if (!b) { if (F !== 'trash') window.memo.show(id); return; }
    var a = b.dataset.a;
    if (a === 'show') window.memo.show(id);
    else if (a === 'hide') window.memo.hide(id);
    else if (a === 'trash') { window.memo.trash(id); toast('휴지통으로 보냈어요. 휴지통 탭에서 되살릴 수 있어요'); }
    else if (a === 'restore') { window.memo.restore(id); toast('메모를 되살렸어요'); }
    else if (a === 'purge') { if (confirm('이 메모를 완전히 지울까요? 되돌릴 수 없어요.')) window.memo.purge(id); }
  });
  $('list').addEventListener('keydown', function (e) { if (e.key === 'Enter' && e.target.classList.contains('card') && F !== 'trash') window.memo.show(e.target.dataset.id); });
  document.querySelectorAll('.tabs button').forEach(function (b) { b.onclick = function () { F = b.dataset.f; try { localStorage.setItem('f', F) } catch (e) { } render(); } });
  $('q').oninput = render; $('sort').onchange = function () { try { localStorage.setItem('s', this.value) } catch (e) { } render(); };
  $('new').onclick = function () { window.memo.create(); };
  $('allOn').onclick = function () { window.memo.showAll(true); };
  $('allOff').onclick = function () { window.memo.showAll(false); };
  $('arr').onclick = function () { window.memo.arrange(); toast('보이는 메모를 화면 오른쪽 위부터 줄 세웠어요'); };
  $('sTheme').onchange = function () { window.memo.setting('theme', this.value); };
  $('empty').onclick = function () { var n = D.memos.filter(function (m) { return m.deleted }).length; if (!n) { toast('휴지통이 비어 있어요'); return; } if (confirm('휴지통 메모 ' + n + '개를 완전히 지울까요? 되돌릴 수 없어요.')) window.memo.emptyTrash(); };
  $('sStart').onchange = function () { window.memo.setting('startup', this.checked); toast(this.checked ? '윈도우를 켜면 메모가 자동으로 떠요' : '자동 실행을 껐어요'); };
  $('sHot').onchange = function () { window.memo.setting('hotkeys', this.checked); };
  $('sSnap').onchange = function () { window.memo.setting('snap', this.checked); };
  $('sFont').onchange = function () { window.memo.setting('font', +this.value); };
  $('bk').onclick = function () { window.memo.backup().then(function (p) { if (p) toast('백업했어요: ' + p.split(/[\\/]/).pop()) }); };
  $('rs').onclick = function () { window.memo.restoreBackup().then(function (r) { if (!r) return; if (r.error) toast(r.error); else { F = 'off'; render(); toast('메모 ' + r.added + '개를 불러왔어요 (숨긴 메모에 있어요)'); } }); };
  $('site').onclick = function (e) { e.preventDefault(); window.memo.openSite('/'); };
  $('tip').onclick = function (e) { e.preventDefault(); window.memo.openSite(this.dataset.u); };
  $('upd').onclick = function () { window.memo.openSite('/life/sticky-memo.html'); };
  document.addEventListener('keydown', function (e) { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'n') { e.preventDefault(); window.memo.create(); } if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'f') { e.preventDefault(); $('q').focus(); } });
  window.memo.onChanged(reload);
  try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function () { if (D) syncSet(); }); } catch (e) { }
  reload();
})();
