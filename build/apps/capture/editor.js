(function () {
  var $ = function (s) { return document.getElementById(s) }, cv = $('cv'), ctx = cv.getContext('2d');
  var IMG = null, W = 0, H = 0, objs = [], crop = null, undo = [], redo = [], tool = 'arrow', color = '#EF4444', size = 4, drag = null, SET = null;
  var COLORS = ['#EF4444', '#F59E0B', '#22C55E', '#3182F6', '#4F46E5', '#7C3AED', '#111827', '#FFFFFF'];
  var BGS = [['none', '없음'], ['linear-gradient(135deg,#14286A,#7C3AED)', ['#14286A', '#7C3AED']], ['', ['#3182F6', '#4F46E5']], ['', ['#E0E7FF', '#F5F3FF']], ['', ['#F1F5F9', '#E2E8F0']], ['', ['#FDE68A', '#FCA5A5']], ['', ['#A5F3FC', '#C7D2FE']], ['', ['#111827', '#334155']], ['', ['#FFFFFF', '#FFFFFF']], ['', ['#FBCFE8', '#DDD6FE']]];
  var LOOK = { bg: 0, pad: 0, rad: 0, shadow: true };
  try { var L = JSON.parse(localStorage.getItem('look') || 'null'); if (L) LOOK = Object.assign(LOOK, L); var T = JSON.parse(localStorage.getItem('tool') || 'null'); if (T) { color = T.color || color; size = T.size || size; tool = T.tool || tool; } } catch (e) { }
  if (tool === 'crop') tool = 'arrow';
  function saveLook() { try { localStorage.setItem('look', JSON.stringify(LOOK)); localStorage.setItem('tool', JSON.stringify({ color: color, size: size, tool: tool })) } catch (e) { } }
  // ── 그리기
  function U(R) { return Math.max(1, R.w / 900); }
  function region(editing) { return (editing && tool === 'crop') || !crop ? { x: 0, y: 0, w: W, h: H } : crop; }
  function rr(c, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function draw(o, c, u) {
    c.save(); c.strokeStyle = c.fillStyle = o.color; c.lineWidth = o.size * u; c.lineCap = c.lineJoin = 'round';
    if (o.t === 'arrow') {
      var dx = o.x2 - o.x1, dy = o.y2 - o.y1, a = Math.atan2(dy, dx), hl = Math.max(12 * u, o.size * u * 4.2), len = Math.hypot(dx, dy);
      var ex = o.x2 - Math.cos(a) * hl * .6, ey = o.y2 - Math.sin(a) * hl * .6;
      if (len > 2) { c.beginPath(); c.moveTo(o.x1, o.y1); c.lineTo(ex, ey); c.stroke(); c.beginPath(); c.moveTo(o.x2, o.y2); c.lineTo(o.x2 - hl * Math.cos(a - .45), o.y2 - hl * Math.sin(a - .45)); c.lineTo(o.x2 - hl * Math.cos(a + .45), o.y2 - hl * Math.sin(a + .45)); c.closePath(); c.fill(); }
    } else if (o.t === 'rect') { c.strokeRect(Math.min(o.x1, o.x2), Math.min(o.y1, o.y2), Math.abs(o.x2 - o.x1), Math.abs(o.y2 - o.y1)); }
    else if (o.t === 'ellipse') { c.beginPath(); c.ellipse((o.x1 + o.x2) / 2, (o.y1 + o.y2) / 2, Math.abs(o.x2 - o.x1) / 2, Math.abs(o.y2 - o.y1) / 2, 0, 0, 7); c.stroke(); }
    else if (o.t === 'pen' || o.t === 'hl') {
      if (o.t === 'hl') { c.globalAlpha = .38; c.lineWidth = o.size * u * 5; c.lineCap = 'butt'; }
      c.beginPath(); o.p.forEach(function (p, i) { i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]) }); if (o.p.length === 1) c.lineTo(o.p[0][0] + .1, o.p[0][1]); c.stroke();
    } else if (o.t === 'num') {
      var r = (11 + o.size * 2.2) * u; c.beginPath(); c.arc(o.x1, o.y1, r, 0, 7); c.fill(); c.lineWidth = Math.max(2, r * .14); c.strokeStyle = '#fff'; c.stroke();
      c.fillStyle = o.color === '#FFFFFF' ? '#111827' : '#fff'; c.font = '800 ' + Math.round(r * 1.15) + 'px "Malgun Gothic",sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String(o.n), o.x1, o.y1 + r * .04);
    } else if (o.t === 'text') {
      var fs = Math.round((14 + o.size * 3) * u); c.font = '700 ' + fs + 'px "Malgun Gothic",sans-serif'; c.textBaseline = 'top';
      c.lineWidth = Math.max(3, fs * .18); c.strokeStyle = o.color === '#FFFFFF' ? '#111827' : '#fff';
      o.text.split('\n').forEach(function (ln, i) { c.strokeText(ln, o.x1, o.y1 + i * fs * 1.25); c.fillText(ln, o.x1, o.y1 + i * fs * 1.25); });
    } else if (o.t === 'blur') {
      var x = Math.round(Math.min(o.x1, o.x2)), y = Math.round(Math.min(o.y1, o.y2)), w = Math.round(Math.abs(o.x2 - o.x1)), h = Math.round(Math.abs(o.y2 - o.y1));
      if (w > 1 && h > 1) { var b = Math.max(6, Math.round(8 * u + o.size * u)), t = document.createElement('canvas'); t.width = Math.max(1, Math.ceil(w / b)); t.height = Math.max(1, Math.ceil(h / b)); var tc = t.getContext('2d'); tc.drawImage(IMG, x, y, w, h, 0, 0, t.width, t.height); c.imageSmoothingEnabled = false; c.drawImage(t, 0, 0, t.width, t.height, x, y, w, h); }
    }
    c.restore();
  }
  function bgFill(c, w, h, i) { var b = BGS[i]; if (!b || i === 0) return false; var g = c.createLinearGradient(0, 0, w, h); g.addColorStop(0, b[1][0]); g.addColorStop(1, b[1][1]); c.fillStyle = g; c.fillRect(0, 0, w, h); return true; }
  function compose(c, editing, extra, flat) {
    var R = region(editing), cropMode = editing && tool === 'crop', pad = cropMode ? 0 : Math.round(LOOK.pad * U(R)), rad = cropMode ? 0 : Math.round(LOOK.rad * U(R));
    var cw = R.w + pad * 2, ch = R.h + pad * 2; c.canvas.width = cw; c.canvas.height = ch;
    c.clearRect(0, 0, cw, ch);
    var has = !cropMode && bgFill(c, cw, ch, LOOK.bg);
    if (flat && !has) { c.fillStyle = '#fff'; c.fillRect(0, 0, cw, ch); }
    if (!cropMode && LOOK.shadow && pad > 0) { c.save(); c.shadowColor = 'rgba(15,23,42,.35)'; c.shadowBlur = Math.round(pad * .5); c.shadowOffsetY = Math.round(pad * .12); c.fillStyle = '#fff'; rr(c, pad, pad, R.w, R.h, rad); c.fill(); c.restore(); }
    c.save(); rr(c, pad, pad, R.w, R.h, rad); c.clip(); c.translate(pad - R.x, pad - R.y);
    c.drawImage(IMG, 0, 0);
    var u = U(R); objs.forEach(function (o) { draw(o, c, u) }); if (extra) draw(extra, c, u);
    c.restore();
    if (cropMode) { var k = extra && extra.t === 'cropsel' ? extra : crop; if (k) { c.save(); c.fillStyle = 'rgba(15,23,42,.5)'; c.beginPath(); c.rect(0, 0, W, H); c.rect(k.x, k.y, k.w, k.h); c.fill('evenodd'); c.strokeStyle = '#7C9BFF'; c.lineWidth = 2 * u; c.setLineDash([8 * u, 6 * u]); c.strokeRect(k.x, k.y, k.w, k.h); c.restore(); } }
    return { R: R, pad: pad };
  }
  var view = { R: null, pad: 0 };
  function render(extra) { if (!IMG) return; view = compose(ctx, true, extra); info(); }
  function info() { var R = crop || { w: W, h: H }; $('info').textContent = '그림 크기 ' + R.w + ' × ' + R.h + (crop ? ' (자름)' : '') + (objs.length ? ' · 표시 ' + objs.length + '개' : ''); $('undo').disabled = !undo.length; $('redo').disabled = !redo.length; }
  function pos(e) { var b = cv.getBoundingClientRect(), k = cv.width / b.width; return { x: (e.clientX - b.left) * k - view.pad + view.R.x, y: (e.clientY - b.top) * k - view.pad + view.R.y }; }
  function snap() { undo.push(JSON.stringify({ objs: objs, crop: crop })); if (undo.length > 100) undo.shift(); redo = []; }
  function restore(s) { var d = JSON.parse(s); objs = d.objs; crop = d.crop; render(); }
  // ── 마우스
  cv.addEventListener('mousedown', function (e) {
    if (!IMG || e.button !== 0) return; commitText(); var p = pos(e);
    if (tool === 'num') { snap(); objs.push({ t: 'num', x1: p.x, y1: p.y, n: objs.filter(function (o) { return o.t === 'num' }).length + 1, color: color, size: size }); render(); return; }
    if (tool === 'text') { openText(e, p); return; }
    drag = { t: tool === 'crop' ? 'cropsel' : tool, x1: p.x, y1: p.y, x2: p.x, y2: p.y, p: [[p.x, p.y]], color: color, size: size };
  });
  addEventListener('mousemove', function (e) {
    if (!drag) return; var p = pos(e);
    if (drag.t === 'cropsel') { p.x = Math.max(0, Math.min(W, p.x)); p.y = Math.max(0, Math.min(H, p.y)); }
    drag.x2 = p.x; drag.y2 = p.y; if (drag.t === 'pen' || drag.t === 'hl') drag.p.push([p.x, p.y]);
    if (e.shiftKey && (drag.t === 'rect' || drag.t === 'ellipse')) { var d = Math.max(Math.abs(drag.x2 - drag.x1), Math.abs(drag.y2 - drag.y1)); drag.x2 = drag.x1 + Math.sign(drag.x2 - drag.x1 || 1) * d; drag.y2 = drag.y1 + Math.sign(drag.y2 - drag.y1 || 1) * d; }
    if (drag.t === 'cropsel') { drag.x = Math.round(Math.min(drag.x1, drag.x2)); drag.y = Math.round(Math.min(drag.y1, drag.y2)); drag.w = Math.round(Math.abs(drag.x2 - drag.x1)); drag.h = Math.round(Math.abs(drag.y2 - drag.y1)); }
    render(drag.t === 'cropsel' ? drag : drag);
  });
  addEventListener('mouseup', function () {
    if (!drag) return; var d = drag; drag = null;
    if (d.t === 'cropsel') { if (d.w > 8 && d.h > 8) { snap(); crop = { x: d.x, y: d.y, w: d.w, h: d.h }; HL.toast('잘랐어요. 다른 도구를 고르면 잘린 모습으로 보여요'); } render(); return; }
    var small = Math.hypot(d.x2 - d.x1, d.y2 - d.y1) < 3 && d.p.length < 3;
    if (small && d.t !== 'pen') { render(); return; }
    snap(); if (d.t !== 'pen' && d.t !== 'hl') delete d.p; objs.push(d); render();
  });
  cv.addEventListener('dblclick', function () { if (tool === 'crop' && crop) { snap(); crop = null; render(); HL.toast('자르기를 없앴어요'); } });
  // ── 글자
  var tx = $('tx'), txAt = null;
  function openText(e, p) {
    txAt = p; var st = $('stage').getBoundingClientRect(), b = cv.getBoundingClientRect(), k = b.width / cv.width;
    var fs = Math.round((14 + size * 3) * U(view.R) * k);
    tx.hidden = false; tx.value = ''; tx.style.left = (e.clientX - st.left + $('stage').scrollLeft) + 'px'; tx.style.top = (e.clientY - st.top + $('stage').scrollTop) + 'px';
    tx.style.fontSize = Math.max(12, fs) + 'px'; tx.style.color = color === '#FFFFFF' ? '#111827' : color; tx.rows = 1; setTimeout(function () { tx.focus() }, 0);
  }
  function commitText() { if (tx.hidden) return; var v = tx.value.replace(/\s+$/, ''); tx.hidden = true; if (v && txAt) { snap(); objs.push({ t: 'text', x1: txAt.x, y1: txAt.y, text: v.slice(0, 500), color: color, size: size }); render(); } txAt = null; }
  tx.addEventListener('keydown', function (e) { e.stopPropagation(); if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); commitText(); } else if (e.key === 'Escape') { tx.hidden = true; txAt = null; } });
  tx.addEventListener('input', function () { var n = tx.value.split('\n'); tx.rows = n.length; tx.style.width = Math.max(80, Math.max.apply(null, n.map(function (l) { return l.length })) * parseFloat(tx.style.fontSize) * .95 + 16) + 'px'; });
  tx.addEventListener('blur', commitText);
  // ── 도구 막대
  function setTool(t) { commitText(); tool = t; Array.prototype.forEach.call($('tools').children, function (b) { b.classList.toggle('on', b.dataset.t === t) }); cv.style.cursor = t === 'text' ? 'text' : 'crosshair'; saveLook(); render(); }
  $('tools').onclick = function (e) { var b = e.target.closest('button'); if (b) setTool(b.dataset.t) };
  $('cols').innerHTML = COLORS.map(function (c) { return '<button style="background:' + c + '" data-c="' + c + '" aria-label="색 ' + c + '"></button>' }).join('');
  function syncCol() { Array.prototype.forEach.call($('cols').children, function (b) { b.classList.toggle('on', b.dataset.c === color) }); $('size').value = String(size); }
  $('cols').onclick = function (e) { var b = e.target.closest('button'); if (b) { color = b.dataset.c; syncCol(); saveLook(); } };
  $('size').onchange = function () { size = +this.value; saveLook(); };
  $('undo').onclick = function () { if (!undo.length) return; redo.push(JSON.stringify({ objs: objs, crop: crop })); restore(undo.pop()); };
  $('redo').onclick = function () { if (!redo.length) return; undo.push(JSON.stringify({ objs: objs, crop: crop })); restore(redo.pop()); };
  $('clr').onclick = function () { if (!objs.length && !crop) return; snap(); objs = []; crop = null; render(); HL.toast('표시를 모두 지웠어요 (↶로 되돌릴 수 있어요)'); };
  // ── 꾸미기
  $('bgs').innerHTML = BGS.map(function (b, i) { return '<button data-i="' + i + '" style="background:' + (i === 0 ? '#fff' : 'linear-gradient(135deg,' + b[1][0] + ',' + b[1][1] + ')') + '" title="' + (i === 0 ? '배경 없음' : '배경 ' + i) + '">' + (i === 0 ? '없음' : '') + '</button>' }).join('');
  function syncLook() { Array.prototype.forEach.call($('bgs').children, function (b) { b.classList.toggle('on', +b.dataset.i === LOOK.bg) }); $('pad').value = LOOK.pad; $('rad').value = LOOK.rad; $('shadow').checked = LOOK.shadow; }
  $('bgs').onclick = function (e) { var b = e.target.closest('button'); if (!b) return; LOOK.bg = +b.dataset.i; if (LOOK.bg && !LOOK.pad) LOOK.pad = 40; syncLook(); saveLook(); render(); };
  $('pad').oninput = function () { LOOK.pad = +this.value; saveLook(); render(); };
  $('rad').oninput = function () { LOOK.rad = +this.value; saveLook(); render(); };
  $('shadow').onchange = function () { LOOK.shadow = this.checked; saveLook(); render(); };
  // ── 내보내기
  function out() { commitText(); var c = document.createElement('canvas').getContext('2d'); compose(c, false, null, SET && SET.format === 'jpg'); return c.canvas.toDataURL('image/png'); }
  function copy() { if (!IMG) return; window.api.call('copy', out()).then(function () { HL.toast('복사했어요. Ctrl+V로 붙여 넣으세요') }) }
  function save() { if (!IMG) return; window.api.call('save', out()).then(function (f) { shown(f); HL.toast('저장했어요') }) }
  function shown(f) { if (!f) return; $('saved').textContent = '📄 ' + f.split(/[\\/]/).pop() + ' (눌러서 폴더 보기)'; $('saved').onclick = function () { window.api.call('showFile', f) }; }
  $('copy').onclick = copy; $('save').onclick = save;
  $('saveAs').onclick = function () { if (IMG) window.api.call('saveAs', out()).then(function (f) { if (f) { shown(f); HL.toast('저장했어요') } }) };
  $('openDir').onclick = function () { window.api.call('openDir') };
  $('newCap').onclick = function () { window.api.call('capture', 'region') };
  $('bSet').onclick = function () { window.api.call('settings') };
  $('more').onclick = function () { window.api.call('hl:openSite', '/image/scroll-stitch.html') };
  addEventListener('keydown', function (e) {
    if (e.target === tx) return; var c = e.ctrlKey || e.metaKey, k = e.key.toLowerCase();
    if (c && k === 'z') { e.preventDefault(); $('undo').click(); } else if (c && (k === 'y' || (e.shiftKey && k === 'z'))) { e.preventDefault(); $('redo').click(); }
    else if (c && k === 'c') { e.preventDefault(); copy(); } else if (c && k === 's') { e.preventDefault(); save(); } else if (c && k === 'n') { e.preventDefault(); $('newCap').click(); }
    else if (!c && !e.altKey) { var m = { a: 'arrow', r: 'rect', e: 'ellipse', n: 'num', t: 'text', p: 'pen', h: 'hl', m: 'blur', c: 'crop' }[k]; if (m) setTool(m); else if (k === 'delete' || k === 'backspace') { if (objs.length) { snap(); objs.pop(); render(); } } }
  });
  // ── 그림 받기
  function loadImage(fromEvent) {
    if (fromEvent && IMG && (objs.length || crop) && !confirm('새로 찍은 화면으로 바꿀까요?\n지금 그림에 넣은 표시는 사라져요. (먼저 저장하려면 [취소])')) return;
    window.api.call('editorImage').then(function (r) {
      if (!r) { $('empty').hidden = false; cv.hidden = true; return; }
      var im = new Image(); im.onload = function () { IMG = im; W = im.naturalWidth; H = im.naturalHeight; objs = []; crop = null; undo = []; redo = []; $('saved').textContent = ''; $('empty').hidden = true; cv.hidden = false; if (tool === 'crop') tool = 'arrow'; setTool(tool); }; im.src = r.url;
    });
    window.api.call('get').then(function (r) { SET = r.settings; $('hk').textContent = (SET.hotkey || '없음').replace('CommandOrControl', 'Ctrl').replace('PrintScreen', 'PrtSc'); });
  }
  window.api.on('image', function () { loadImage(true) });
  syncCol(); syncLook(); loadImage(); HL.footer($('tip'), $('upd'), '/image/screen-capture.html');
  window.api.call('hl:info').then(function (I) { $('ver').textContent = I.name + ' ' + I.version + ' · 찍은 화면은 이 PC에만 저장돼요'; });
})();
