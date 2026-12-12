(function () {
  var id = new URLSearchParams(location.search).get('id'), $ = function (s) { return document.getElementById(s) }, info = null, s = null, cur = null, k = 1;
  window.api.call('overlayImage', id).then(function (r) { if (!r) { window.api.call('cancel'); return; } info = r; k = r.w / innerWidth; var im = new Image(); im.onload = function () { $('bg').style.backgroundImage = 'url(' + r.url + ')'; dim(null); requestAnimationFrame(function () { window.api.call('ovReady') }); }; im.src = r.url; });
  function dim(r) {
    var W = innerWidth, H = innerHeight;
    if (!r) { set('d1', 0, 0, W, H); set('d2', 0, 0, 0, 0); set('d3', 0, 0, 0, 0); set('d4', 0, 0, 0, 0); $('box').style.display = 'none'; $('sz').style.display = 'none'; return; }
    set('d1', 0, 0, W, r.y); set('d2', 0, r.y + r.h, W, H - r.y - r.h); set('d3', 0, r.y, r.x, r.h); set('d4', r.x + r.w, r.y, W - r.x - r.w, r.h);
    var b = $('box'); b.style.display = 'block'; b.style.left = r.x - 2 + 'px'; b.style.top = r.y - 2 + 'px'; b.style.width = r.w + 'px'; b.style.height = r.h + 'px';
    var z = $('sz'); z.style.display = 'block'; z.textContent = Math.round(r.w * k) + ' × ' + Math.round(r.h * k);
    z.style.left = Math.min(r.x, W - 110) + 'px'; z.style.top = (r.y > 28 ? r.y - 26 : r.y + r.h + 6) + 'px';
  }
  function set(i, x, y, w, h) { var e = $(i).style; e.left = x + 'px'; e.top = y + 'px'; e.width = Math.max(0, w) + 'px'; e.height = Math.max(0, h) + 'px'; }
  function rect(a, b) { return { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), w: Math.abs(a.x - b.x), h: Math.abs(a.y - b.y) }; }
  addEventListener('mousemove', function (e) { $('vl').style.left = e.clientX + 'px'; $('hl').style.top = e.clientY + 'px'; if (s) { cur = rect(s, { x: e.clientX, y: e.clientY }); dim(cur); } });
  addEventListener('mousedown', function (e) { if (e.button === 2) { window.api.call('cancel'); return; } s = { x: e.clientX, y: e.clientY }; $('help').style.display = 'none'; });
  addEventListener('mouseup', function (e) { if (!s) return; var r = rect(s, { x: e.clientX, y: e.clientY }); s = null; if (r.w < 4 || r.h < 4) { dim(null); $('help').style.display = ''; return; } window.api.call('region', id, r); });
  addEventListener('contextmenu', function (e) { e.preventDefault(); });
  addEventListener('keydown', function (e) {
    if (e.key === 'Escape') window.api.call('cancel');
    else if (e.key === 'Enter') window.api.call('region', id, { x: 0, y: 0, w: innerWidth, h: innerHeight });
  });
})();
