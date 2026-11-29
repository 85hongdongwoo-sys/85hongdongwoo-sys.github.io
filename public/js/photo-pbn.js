/* Photo → paint-by-number tool (page script). The photo stays in the browser: it is cropped on a canvas,
   processed by /js/photo-pbn-worker.js and printed with the product PDF maker in /js/pbn.js. */
(function () {
  'use strict';
  var C = window.PP_CFG || {}, $ = function (id) { return document.getElementById(id); };
  var LONG = 1500; // working size: same as the product patterns
  var st = { img: null, iw: 0, ih: 0, aspect: 0, zoom: 1, cx: 0.5, cy: 0.5, r: null, work: null, view: 'outline', member: false, busy: false };
  var cropCv = $('pp-crop'), outCv = $('pp-out');

  // ---------- step 1: choose a photo ----------
  function loadSrc(src, revoke) {
    var im = new Image(); im.decoding = 'async';
    im.onload = function () { if (revoke) URL.revokeObjectURL(src); st.img = im; st.iw = im.naturalWidth; st.ih = im.naturalHeight; st.zoom = 1; st.cx = st.cy = 0.5; $('pp-zoomr').value = 100; show('s2'); drawCrop(); $('pp-s2').scrollIntoView({ behavior: 'smooth', block: 'start' }); };
    im.onerror = function () { alert(C.badFile); };
    im.src = src;
  }
  function loadFile(f) { if (!f) return; if (f.type && !/^image\//.test(f.type)) { alert(C.badFile); return; } loadSrc(URL.createObjectURL(f), true); }
  $('pp-file').addEventListener('change', function (e) { loadFile(e.target.files[0]); e.target.value = ''; });
  var drop = $('pp-drop');
  ['dragenter', 'dragover'].forEach(function (t) { drop.addEventListener(t, function (e) { e.preventDefault(); drop.classList.add('over'); }); });
  ['dragleave', 'drop'].forEach(function (t) { drop.addEventListener(t, function (e) { e.preventDefault(); drop.classList.remove('over'); }); });
  drop.addEventListener('drop', function (e) { loadFile(e.dataTransfer.files[0]); });
  document.querySelectorAll('[data-sample]').forEach(function (b) { b.addEventListener('click', function () { loadSrc(b.getAttribute('data-sample'), false); }); });
  $('pp-change').addEventListener('click', function () { show('s1'); $('pp-file').click(); });
  function show(which) { $('pp-s1').hidden = which !== 's1'; $('pp-s2').hidden = which === 's1'; $('pp-res').hidden = which !== 'res'; }

  // ---------- step 2: crop ----------
  function rect() { // crop rectangle in image pixels
    var a = st.aspect || st.iw / st.ih, w, h;
    if (st.iw / st.ih > a) { h = st.ih; w = h * a; } else { w = st.iw; h = w / a; }
    w *= st.zoom; h *= st.zoom;
    var x = Math.min(Math.max(st.cx * st.iw - w / 2, 0), st.iw - w), y = Math.min(Math.max(st.cy * st.ih - h / 2, 0), st.ih - h);
    st.cx = (x + w / 2) / st.iw; st.cy = (y + h / 2) / st.ih;
    return { x: x, y: y, w: w, h: h };
  }
  function drawCrop() {
    if (!st.img) return; var maxW = 1000, s = Math.min(1, maxW / Math.max(st.iw, st.ih)), W = Math.round(st.iw * s), H = Math.round(st.ih * s);
    if (cropCv.width !== W || cropCv.height !== H) { cropCv.width = W; cropCv.height = H; }
    var x = cropCv.getContext('2d'), R = rect(), rx = R.x * s, ry = R.y * s, rw = R.w * s, rh = R.h * s;
    x.drawImage(st.img, 0, 0, W, H); x.fillStyle = 'rgba(20,18,16,.62)';
    x.fillRect(0, 0, W, ry); x.fillRect(0, ry + rh, W, H - ry - rh); x.fillRect(0, ry, rx, rh); x.fillRect(rx + rw, ry, W - rx - rw, rh);
    var lw = Math.max(2, W / 400); x.strokeStyle = '#fff'; x.lineWidth = lw; x.strokeRect(rx + lw / 2, ry + lw / 2, rw - lw, rh - lw);
    x.strokeStyle = 'rgba(255,255,255,.45)'; x.lineWidth = lw / 2; x.beginPath();
    for (var i = 1; i < 3; i++) { x.moveTo(rx + rw * i / 3, ry); x.lineTo(rx + rw * i / 3, ry + rh); x.moveTo(rx, ry + rh * i / 3); x.lineTo(rx + rw, ry + rh * i / 3); } x.stroke();
  }
  var drag = null;
  cropCv.addEventListener('pointerdown', function (e) { drag = { x: e.clientX, y: e.clientY, cx: st.cx, cy: st.cy }; cropCv.setPointerCapture(e.pointerId); });
  cropCv.addEventListener('pointermove', function (e) {
    if (!drag) return; var b = cropCv.getBoundingClientRect();
    st.cx = drag.cx + (e.clientX - drag.x) / b.width; st.cy = drag.cy + (e.clientY - drag.y) / b.height; drawCrop();
  });
  ['pointerup', 'pointercancel'].forEach(function (t) { cropCv.addEventListener(t, function () { drag = null; }); });
  $('pp-zoomr').addEventListener('input', function (e) { st.zoom = e.target.value / 100; drawCrop(); });
  document.querySelectorAll('[data-aspect]').forEach(function (b) {
    b.addEventListener('click', function () { document.querySelectorAll('[data-aspect]').forEach(function (o) { o.classList.toggle('on', o === b); }); var v = b.getAttribute('data-aspect'); st.aspect = v === 'orig' ? 0 : +v; drawCrop(); });
  });

  // ---------- make the pattern (Web Worker) ----------
  function val(name) { var el = document.querySelector('input[name="' + name + '"]:checked'); return el ? el.value : ''; }
  var worker = null;
  $('pp-go').addEventListener('click', make); $('pp-again').addEventListener('click', function () { show('s2'); $('pp-s2').scrollIntoView({ behavior: 'smooth', block: 'start' }); });
  function make() {
    if (!st.img || st.busy) return; st.busy = true;
    var R = rect(), s = LONG / Math.max(R.w, R.h), W = Math.round(R.w * s), H = Math.round(R.h * s);
    var wc = document.createElement('canvas'); wc.width = W; wc.height = H; var wx = wc.getContext('2d');
    wx.imageSmoothingQuality = 'high'; wx.drawImage(st.img, R.x, R.y, R.w, R.h, 0, 0, W, H); st.work = wc;
    var data = wx.getImageData(0, 0, W, H).data;
    $('pp-go').disabled = true; $('pp-prog').hidden = false; prog(0.02);
    if (worker) worker.terminate();
    worker = new Worker('/js/photo-pbn-worker.js?v=1');
    worker.onmessage = function (e) {
      var m = e.data;
      if (m.type === 'progress') prog(m.f);
      else if (m.type === 'done') { st.busy = false; $('pp-go').disabled = false; $('pp-prog').hidden = true; done(m.r); worker.terminate(); worker = null; }
      else { fail(m.msg); }
    };
    worker.onerror = function (e) { fail(e.message); };
    worker.postMessage({ rgba: data.buffer, w: W, h: H, opt: { ncol: +val('ncol') || 18, detail: val('detail') || 'standard' } }, [data.buffer]);
  }
  function fail(msg) { st.busy = false; $('pp-go').disabled = false; $('pp-prog').hidden = true; if (worker) { worker.terminate(); worker = null; } console.error(msg); alert(C.err); }
  function prog(f) { $('pp-bar').style.width = Math.round(f * 100) + '%'; $('pp-msg').textContent = f < 0.35 ? C.s1 : f < 0.55 ? C.s2 : f < 0.95 ? C.s3 : C.s4; }

  // ---------- results ----------
  function done(r) {
    r.lbl = new Uint8Array(r.lbl.buffer || r.lbl); st.r = r; st.views = {};
    $('pp-stats').textContent = C.stats.replace('{c}', r.paints.length).replace('{n}', r.marks.length);
    show('res'); setView('outline'); key(r);
    $('pp-res').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function outlineCanvas(r) {
    var W = r.w, H = r.h, cv = document.createElement('canvas'); cv.width = W; cv.height = H; var x = cv.getContext('2d'), id = x.createImageData(W, H), d = id.data, L = r.lbl;
    for (var p = 0, n = W * H; p < n; p++) {
      var px = p % W, e = (px < W - 1 && L[p + 1] !== L[p]) || (px > 0 && L[p - 1] !== L[p]) || (p + W < n && L[p + W] !== L[p]) || (p >= W && L[p - W] !== L[p]);
      var o = p * 4, v = e ? 120 : 255; d[o] = d[o + 1] = d[o + 2] = v; d[o + 3] = 255;
    }
    x.putImageData(id, 0, 0); x.fillStyle = '#4a4a4a'; x.textAlign = 'center'; x.textBaseline = 'middle';
    r.marks.forEach(function (m) { var fs = Math.max(10, Math.min(30, m[2] * 1.05)); x.font = '500 ' + fs.toFixed(1) + 'px Inter, Arial, sans-serif'; x.fillText(String(m[3]), m[0], m[1] + fs * 0.04); });
    return cv;
  }
  function watermark(src) {
    var cv = document.createElement('canvas'); cv.width = src.width; cv.height = src.height; var x = cv.getContext('2d'); x.drawImage(src, 0, 0);
    var fs = Math.max(18, Math.round(Math.max(cv.width, cv.height) / 34)); x.save(); x.translate(cv.width / 2, cv.height / 2); x.rotate(-Math.PI / 7);
    x.font = '600 ' + fs + 'px Inter, Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = 'rgba(167,87,63,.12)';
    var span = Math.hypot(cv.width, cv.height), stepY = fs * 4.2, stepX = fs * 14;
    for (var y = -span / 2, row = 0; y < span / 2; y += stepY, row++) for (var xx = -span / 2 + (row % 2) * stepX / 2; xx < span / 2; xx += stepX) x.fillText(C.wmText || 'Arttrip Studio', xx, y);
    x.restore(); return cv;
  }
  function setView(v) {
    st.view = v; document.querySelectorAll('[data-view]').forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-view') === v); });
    var r = st.r; if (!st.views[v]) st.views[v] = v === 'outline' ? watermark(outlineCanvas(r)) : v === 'preview' ? watermark(PBN.preview(r)) : st.work;
    var s = st.views[v]; outCv.width = s.width; outCv.height = s.height; outCv.getContext('2d').drawImage(s, 0, 0);
  }
  document.querySelectorAll('[data-view]').forEach(function (b) { b.addEventListener('click', function () { setView(b.getAttribute('data-view')); }); });
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  st.brand = 0;
  function key(r) {
    var b = st.brand;
    $('pp-key').innerHTML = r.paints.map(function (p, i) {
      var c = 'rgb(' + p.rgb.join(',') + ')';
      return '<div class="pp-k"><span class="n">' + (i + 1) + '</span><span class="sw" style="background:' + c + '"></span><span class="t">' +
        '<b>' + esc(PBN.nearest(p.rgb, b)) + '</b><span>' + esc(C.mix) + ': ' + esc(PBN.recipe(p.parts, b)) + '</span></span></div>';
    }).join('');
  }
  document.querySelectorAll('[data-brand]').forEach(function (btn) { btn.addEventListener('click', function () { st.brand = +btn.getAttribute('data-brand'); document.querySelectorAll('[data-brand]').forEach(function (o) { o.classList.toggle('on', o === btn); }); if (st.r) key(st.r); }); });

  // ---------- PDF download (A4 free; A3/A2 for subscribers) ----------
  function title() { var t = ($('pp-name').value || '').trim(); return t && /^[\x20-\x7E -ÿ]+$/.test(t) ? t : C.defTitle; }
  function pdf(size) {
    if (!st.r || !window.jspdf || !window.PBN) return; var msg = $('pp-dlmsg'); msg.textContent = C.pdf;
    setTimeout(function () {
      try { var p = PBN.pdf(st.r, size, title(), C.from); p.save('arttrip-paint-by-number-' + size + '.pdf'); msg.textContent = C.pdfDone; }
      catch (e) { console.error(e); msg.textContent = C.err; }
    }, 30);
  }
  $('pp-a4').addEventListener('click', function () { pdf('A4'); });
  ['A3', 'A2'].forEach(function (sz) { $('pp-' + sz.toLowerCase()).addEventListener('click', function () { if (st.member) pdf(sz); }); });
  fetch('/api/me', { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    if (j && j.user && j.user.plan === 'member') { st.member = true; $('pp-a3').disabled = $('pp-a2').disabled = false; $('pp-lock').textContent = C.member; }
  }).catch(function () {});
  window.PPBN = { loadSrc: loadSrc, state: st };
})();
