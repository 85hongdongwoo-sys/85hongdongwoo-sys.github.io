/* Arttrip wall calendar, design 2 (2027-): museum-calendar layout modelled on best-selling fine-art wall calendars.
   White page, painting on top with caption, elegant serif month name in a colour taken from the painting,
   Sunday-first grid with US holidays and mini previous/next months. Runs in the buyer's browser with jsPDF. */
var CAL2 = (function () {
  var MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var DOW = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'];
  var FONTS = [['CormorantG-SemiBold.ttf', 'cg', 'bold'], ['CormorantG-Medium.ttf', 'cg', 'normal'], ['CormorantG-Italic.ttf', 'cg', 'italic'], ['Montserrat-Medium.ttf', 'ms', 'normal'], ['Montserrat-SemiBold.ttf', 'ms', 'bold']];
  var fontData = null;
  function loadFonts() {
    if (fontData) return Promise.resolve(fontData);
    return Promise.all(FONTS.map(function (f) {
      return fetch('/fonts/pdf/' + f[0]).then(function (r) { if (!r.ok) throw new Error('font'); return r.arrayBuffer(); }).then(function (b) {
        var u = new Uint8Array(b), s = '', i; for (i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
        return btoa(s);
      });
    })).then(function (list) { fontData = list; return list; });
  }
  function useFonts(p) { FONTS.forEach(function (f, i) { p.addFileToVFS(f[0], fontData[i]); p.addFont(f[0], f[1], f[2]); }); }

  // ---------- colour taken from the painting: a deep, readable accent and a pale tint ----------
  function rgb2hsl(r, g, b) { r /= 255; g /= 255; b /= 255; var mx = Math.max(r, g, b), mn = Math.min(r, g, b), h = 0, s = 0, l = (mx + mn) / 2, d = mx - mn;
    if (d) { s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn); h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h /= 6; } return [h, s, l]; }
  function hsl2rgb(h, s, l) { function f(p, q, t) { if (t < 0) t += 1; if (t > 1) t -= 1; return t < 1 / 6 ? p + (q - p) * 6 * t : t < 1 / 2 ? q : t < 2 / 3 ? p + (q - p) * (2 / 3 - t) * 6 : p; }
    if (!s) return [l * 255, l * 255, l * 255].map(Math.round); var q = l < 0.5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q; return [f(p, q, h + 1 / 3), f(p, q, h), f(p, q, h - 1 / 3)].map(function (v) { return Math.round(v * 255); }); }
  function palette(im) {
    var c = document.createElement('canvas'), n = 48; c.width = n; c.height = n; var x = c.getContext('2d'), img = new Image();
    return new Promise(function (res) {
      img.onload = function () { try {
        x.drawImage(img, 0, 0, n, n); var d = x.getImageData(0, 0, n, n).data, bins = {}, i;
        for (i = 0; i < d.length; i += 4) { var hsl = rgb2hsl(d[i], d[i + 1], d[i + 2]); if (hsl[1] < 0.18 || hsl[2] < 0.12 || hsl[2] > 0.9) continue; var k = Math.round(hsl[0] * 18) % 18; (bins[k] = bins[k] || []).push(hsl); }
        var best = null, bw = 0; for (var k2 in bins) { var b = bins[k2], w = b.reduce(function (a, h) { return a + h[1]; }, 0); if (w > bw) { bw = w; best = b; } }
        var h = best ? best.reduce(function (a, v) { return a + v[0]; }, 0) / best.length : 0.68, s = best ? Math.min(0.55, best.reduce(function (a, v) { return a + v[1]; }, 0) / best.length) : 0.35;
        res({ acc: hsl2rgb(h, Math.max(0.28, s), 0.3), tint: hsl2rgb(h, Math.min(0.45, s), 0.95), mid: hsl2rgb(h, Math.max(0.2, s * 0.7), 0.62) });
      } catch (e) { res({ acc: [52, 58, 120], tint: [240, 241, 250], mid: [140, 146, 196] }); } };
      img.onerror = function () { res({ acc: [52, 58, 120], tint: [240, 241, 250], mid: [140, 146, 196] }); };
      img.src = im.d;
    });
  }

  // ---------- US holidays (observed names as printed on US wall calendars) ----------
  function nth(Y, m, dow, n) { var d = new Date(Y, m, 1), c = 0; while (true) { if (d.getDay() === dow && ++c === n) return d.getDate(); d.setDate(d.getDate() + 1); } }
  function last(Y, m, dow) { var d = new Date(Y, m + 1, 0); while (d.getDay() !== dow) d.setDate(d.getDate() - 1); return d.getDate(); }
  function easter(Y) { var a = Y % 19, b = Math.floor(Y / 100), c = Y % 100, d = Math.floor(b / 4), e = b % 4, f = Math.floor((b + 8) / 25), g = Math.floor((b - f + 1) / 3), h = (19 * a + b - d - g + 15) % 30, i = Math.floor(c / 4), k = c % 4, l = (32 + 2 * e + 2 * i - h - k) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451), mo = Math.floor((h + l - 7 * m + 114) / 31), da = ((h + l - 7 * m + 114) % 31) + 1; return [mo - 1, da]; }
  function holidays(Y) {
    var H = {}, add = function (m, d, t) { (H[m + '-' + d] = H[m + '-' + d] || []).push(t); }, e = easter(Y);
    add(0, 1, "New Year's Day"); add(0, nth(Y, 0, 1, 3), 'Martin Luther King Jr. Day'); add(1, 14, "Valentine's Day"); add(1, nth(Y, 1, 1, 3), "Presidents' Day");
    add(2, 17, "St. Patrick's Day"); add(e[0], e[1], 'Easter'); add(4, nth(Y, 4, 0, 2), "Mother's Day"); add(4, last(Y, 4, 1), 'Memorial Day');
    add(5, 19, 'Juneteenth'); add(5, nth(Y, 5, 0, 3), "Father's Day"); add(6, 4, 'Independence Day'); add(8, nth(Y, 8, 1, 1), 'Labor Day');
    add(9, nth(Y, 9, 1, 2), 'Columbus Day'); add(9, 31, 'Halloween'); add(10, 11, 'Veterans Day'); add(10, nth(Y, 10, 4, 4), 'Thanksgiving');
    add(11, 24, 'Christmas Eve'); add(11, 25, 'Christmas Day'); add(11, 31, "New Year's Eve");
    return H;
  }

  function fit(iw, ih, bw, bh) { var s = Math.min(bw / iw, bh / ih); return [iw * s, ih * s]; }
  function spaced(p, t, x, y, sp, align) { // letter-spaced small caps line
    var w = 0, i, ch = t.split(''); for (i = 0; i < ch.length; i++) w += p.getTextWidth(ch[i]) + (i < ch.length - 1 ? sp : 0);
    var x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x; for (i = 0; i < ch.length; i++) { p.text(ch[i], x0, y); x0 += p.getTextWidth(ch[i]) + sp; }
  }
  function mini(p, Y, m, x, y, w, col, hmax) { // small month for empty grid cells
    if (m < 0) { m = 11; Y--; } if (m > 11) { m = 0; Y++; }
    var f = new Date(Y, m, 1).getDay(), n = new Date(Y, m + 1, 0).getDate(), cw = w / 7, nr = Math.ceil((f + n) / 7), st = Math.min(2.5, ((hmax || 20) - 7) / Math.max(1, nr - 1));
    p.setFont('ms', 'bold'); p.setFontSize(5.2); p.setTextColor(col[0], col[1], col[2]); p.text(MON[m].toUpperCase() + ' ' + Y, x + w / 2, y + 2.4, { align: 'center' });
    p.setFont('ms', 'normal'); p.setFontSize(4.4); p.setTextColor(120, 120, 128);
    for (var i = 0; i < 7; i++) p.text('SMTWTFS'[i], x + cw * i + cw / 2, y + 4.3, { align: 'center' });
    for (var d = 1; d <= n; d++) { var k = f + d - 1; p.text(String(d), x + cw * (k % 7) + cw / 2, y + 6 + st * Math.floor(k / 7), { align: 'center' }); }
  }

  function build(works, imgs, size, title, Y, SIZES, meta) {
    Y = Y || 2027; meta = meta || {};
    var S = SIZES[size], W = S[0], H = S[1], jp = window.jspdf.jsPDF, p = new jp({ unit: 'mm', format: [W, H] }), M = 13, HOL = holidays(Y);
    useFonts(p);
    return Promise.all(imgs.map(palette)).then(function (pals) {
      // ----- cover -----
      var c0 = pals[0], a = imgs[0], f = fit(a.w, a.h, W - 2 * M - 10, H * 0.6);
      var ix = (W - f[0]) / 2, iy = Math.max(M + 12, (H - (f[1] + 8 + 52)) / 2 - 6);
      p.setDrawColor(c0.mid[0], c0.mid[1], c0.mid[2]); p.setLineWidth(0.25); p.rect(ix - 4, iy - 4, f[0] + 8, f[1] + 8);
      p.addImage(a.d, a.f, ix, iy, f[0], f[1]);
      var ty = iy + f[1] + 26;
      p.setTextColor(c0.acc[0], c0.acc[1], c0.acc[2]); p.setFont('cg', 'bold'); p.setFontSize(58); p.text(String(Y), W / 2, ty, { align: 'center' });
      p.setFont('cg', 'italic'); p.setFontSize(24); p.setTextColor(40, 40, 48); p.text(meta.who || '', W / 2, ty + 16, { align: 'center' });
      p.setFont('ms', 'normal'); p.setFontSize(7.5); p.setTextColor(110, 110, 120); spaced(p, (meta.sub || 'A YEAR OF MASTERPIECES').toUpperCase(), W / 2, ty + 25, 0.9, 'center');
      p.setFontSize(6); p.setTextColor(150, 150, 158); p.text('arttripstudio.com', W / 2, H - 8, { align: 'center' });
      // ----- months -----
      for (var m = 0; m < 12; m++) {
        p.addPage([W, H]);
        var j = (m + 1) % imgs.length, im = imgs[j], w0 = works[j], pc = pals[j], ih = H * 0.5, ff = fit(im.w, im.h, W - 2 * M, ih - 4), x0 = (W - ff[0]) / 2, y0 = M + (ih - 4 - ff[1]) / 2;
        p.addImage(im.d, im.f, x0, y0, ff[0], ff[1]);
        // caption
        p.setFont('cg', 'italic'); p.setFontSize(9.5); p.setTextColor(50, 50, 58);
        var cap = p.splitTextToSize(w0.t || '', W - 2 * M); p.text(cap.length > 1 ? cap[0].replace(/[\s,;:]*$/, '') + '…' : cap[0] || '', W / 2, M + ih + 2.5, { align: 'center' });
        p.setFont('ms', 'normal'); p.setFontSize(6.2); p.setTextColor(125, 125, 135); p.text([w0.a, w0.d].filter(Boolean).join(' · '), W / 2, M + ih + 6.5, { align: 'center' });
        // month header
        var hy = M + ih + 19;
        p.setFont('cg', 'bold'); p.setFontSize(32); p.setTextColor(pc.acc[0], pc.acc[1], pc.acc[2]); p.text(MON[m], M, hy);
        p.setFont('ms', 'bold'); p.setFontSize(10); p.setTextColor(pc.acc[0], pc.acc[1], pc.acc[2]); spaced(p, String(Y), W - M, hy, 1.2, 'right');
        // grid
        var gx = M, gy = hy + 5, gw = W - 2 * M, gh = H - gy - 11, first = new Date(Y, m, 1).getDay(), days = new Date(Y, m + 1, 0).getDate(), rows = Math.ceil((first + days) / 7), cw = gw / 7, hh = 6, rh = (gh - hh) / rows;
        p.setFillColor(pc.tint[0], pc.tint[1], pc.tint[2]); p.rect(gx, gy, gw, hh, 'F');
        p.setFont('ms', 'bold'); p.setFontSize(6.3);
        for (var i = 0; i < 7; i++) { p.setTextColor(i === 0 ? pc.acc[0] : 70, i === 0 ? pc.acc[1] : 70, i === 0 ? pc.acc[2] : 80); spaced(p, DOW[i], gx + cw * i + cw / 2, gy + 4.1, 0.5, 'center'); }
        p.setDrawColor(205, 206, 214); p.setLineWidth(0.18);
        for (var r = 0; r <= rows; r++) p.line(gx, gy + hh + rh * r, gx + gw, gy + hh + rh * r);
        for (var v = 0; v <= 7; v++) p.line(gx + cw * v, gy + hh, gx + cw * v, gy + hh + rh * rows);
        for (var d = 1; d <= days; d++) {
          var k = first + d - 1, cx = gx + cw * (k % 7), cy = gy + hh + rh * Math.floor(k / 7), hol = HOL[m + '-' + d], red = k % 7 === 0 || hol;
          p.setFont('ms', 'bold'); p.setFontSize(rh > 14 ? 9.5 : 8.5); p.setTextColor(red ? pc.acc[0] : 45, red ? pc.acc[1] : 45, red ? pc.acc[2] : 55); p.text(String(d), cx + 1.8, cy + (rh > 14 ? 4.6 : 4.1));
          if (hol) { p.setFont('ms', 'normal'); p.setFontSize(4.6); p.setTextColor(pc.acc[0], pc.acc[1], pc.acc[2]); p.text(p.splitTextToSize(hol.join(' / '), cw - 2.4).slice(0, 2), cx + 1.3, cy + rh - (p.splitTextToSize(hol.join(' / '), cw - 2.4).length > 1 ? 3.6 : 1.6)); }
        }
        // previous / next month in empty cells
        if (first >= 2) { mini(p, Y, m - 1, gx + 1.5, gy + hh, cw - 3, pc.acc, rh); mini(p, Y, m + 1, gx + cw + 1.5, gy + hh, cw - 3, pc.acc, rh); }
        else if (rows * 7 - (first + days) >= 2) { var lk = rows * 7 - 2; mini(p, Y, m - 1, gx + cw * (lk % 7) + 1.5, gy + hh + rh * Math.floor(lk / 7), cw - 3, pc.acc, rh); mini(p, Y, m + 1, gx + cw * ((lk + 1) % 7) + 1.5, gy + hh + rh * Math.floor(lk / 7), cw - 3, pc.acc, rh); }
        p.setFont('ms', 'normal'); p.setFontSize(5.5); p.setTextColor(160, 160, 168); p.text('arttripstudio.com', W / 2, H - 5.5, { align: 'center' });
      }
      return p;
    });
  }
  return { build: build, loadFonts: loadFonts, holidays: holidays };
})();
