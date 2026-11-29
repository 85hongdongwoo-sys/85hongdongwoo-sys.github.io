/* Arttrip Studio — "Turn your photo into a paint-by-number" engine (runs in a Web Worker, entirely in the browser).
   Port of the product pipeline (pbn.py): edge-preserving smoothing → k-means in Lab → match to real acrylic tube
   colours / simple mixes → mode filter → merge tiny or too-thin specks → one number at the most interior point of each region.
   Output has the same shape as product PBN data, so public/js/pbn.js can render the printable PDF. */
(function (root) {
  'use strict';
  // same tube table as public/js/pbn.js (Liquitex BASICS no/name, W&N Galeria no/name, dry swatch sRGB)
  var TUBES = [
    [246, 245, 240], [232, 214, 172], [250, 214, 40], [246, 178, 22], [234, 108, 32], [198, 38, 36], [136, 22, 42], [68, 32, 92],
    [168, 162, 214], [36, 46, 140], [16, 40, 96], [32, 112, 182], [142, 190, 224], [0, 128, 140], [92, 178, 72], [32, 86, 48],
    [0, 82, 66], [184, 118, 52], [138, 60, 32], [92, 72, 52], [74, 46, 32], [46, 56, 72], [26, 26, 26]];
  var LIN = new Float32Array(256);
  for (var i0 = 0; i0 < 256; i0++) { var v0 = i0 / 255; LIN[i0] = v0 <= 0.04045 ? v0 / 12.92 : Math.pow((v0 + 0.055) / 1.055, 2.4); }
  function linf(v) { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }
  function srgb(l) { l = Math.min(1, Math.max(0, l)); return Math.round(255 * (l <= 0.0031308 ? l * 12.92 : 1.055 * Math.pow(l, 1 / 2.4) - 0.055)); }
  function f3(t) { return t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116; }
  function labLin(R, G, B, out, o) {
    var X = (R * 0.4124 + G * 0.3576 + B * 0.1805) / 0.95047, Y = R * 0.2126 + G * 0.7152 + B * 0.0722, Z = (R * 0.0193 + G * 0.1192 + B * 0.9505) / 1.08883;
    var fx = f3(X), fy = f3(Y), fz = f3(Z); out[o] = 116 * fy - 16; out[o + 1] = 500 * (fx - fy); out[o + 2] = 200 * (fy - fz);
  }
  function lab(rgb) { var o = [0, 0, 0]; labLin(linf(rgb[0]), linf(rgb[1]), linf(rgb[2]), o, 0); return o; }
  function mix(parts) {
    var tot = 0, lg = [0, 0, 0];
    parts.forEach(function (p) { tot += p[1]; for (var c = 0; c < 3; c++) lg[c] += p[1] * Math.log(Math.max(linf(TUBES[p[0]][c]), 1e-4)); });
    return lg.map(function (x) { return srgb(Math.exp(x / tot)); });
  }
  var CAND = null;
  function candidates() { // pure tube, tube + white (1:1, 1:2, 1:4), two tubes 1:1, two tubes + 2 white — same set as the products
    if (CAND) return CAND; var c = [], n = TUBES.length, i, j;
    for (i = 0; i < n; i++) { c.push([[i, 1]]); if (i) [1, 2, 4].forEach(function (w) { c.push([[i, 1], [0, w]]); }); }
    for (i = 1; i < n; i++) for (j = i + 1; j < n; j++) { c.push([[i, 1], [j, 1]]); c.push([[i, 1], [j, 1], [0, 2]]); }
    CAND = c.map(function (p) { var rgb = mix(p); return { parts: p, rgb: rgb, lab: lab(rgb) }; }); return CAND;
  }

  // ---------- smoothing: iterated separable bilateral filter in Lab (approximates bilateral + mean-shift flattening) ----------
  function bilateralPass(src, dst, W, H, horiz, r, ss, sr) {
    var sw = new Float32Array(2 * r + 1), k, RL = 4096, rw = new Float32Array(RL), rmax = 9 * sr * sr, rq = (RL - 1) / rmax;
    for (k = -r; k <= r; k++) sw[k + r] = Math.exp(-k * k / (2 * ss * ss));
    for (k = 0; k < RL; k++) rw[k] = Math.exp(-(k / rq) / (2 * sr * sr));
    var x, y, p, q, L, A, B, sL, sA, sB, sWt, d, w, lim = horiz ? W : H, step = horiz ? 1 : W, pos;
    for (y = 0; y < H; y++) for (x = 0; x < W; x++) {
      p = (y * W + x) * 3; L = src[p]; A = src[p + 1]; B = src[p + 2]; sL = sA = sB = sWt = 0; pos = horiz ? x : y;
      for (k = -r; k <= r; k++) {
        var t = pos + k; if (t < 0 || t >= lim) continue; q = p + k * step * 3;
        var dl = src[q] - L, da = src[q + 1] - A, db = src[q + 2] - B; d = dl * dl + da * da + db * db;
        if (d >= rmax) continue; w = sw[k + r] * rw[(d * rq) | 0];
        sL += w * src[q]; sA += w * src[q + 1]; sB += w * src[q + 2]; sWt += w;
      }
      dst[p] = sL / sWt; dst[p + 1] = sA / sWt; dst[p + 2] = sB / sWt;
    }
  }
  // colour mean-shift with a fixed (strided) spatial window: every pixel climbs to the local colour mode, which flattens
  // gradients into paintable patches while keeping small high-contrast features (eyes, mouths) — like cv2.pyrMeanShiftFiltering
  function meanShift(src, W, H, sp, st, sr, iters) {
    var out = new Float32Array(src.length), sr2 = sr * sr, x, y, dx, dy, k;
    for (y = 0; y < H; y++) for (x = 0; x < W; x++) {
      var p = (y * W + x) * 3, L = src[p], A = src[p + 1], B = src[p + 2];
      var y0 = Math.max(0, y - sp), y1 = Math.min(H - 1, y + sp), x0 = Math.max(0, x - sp), x1 = Math.min(W - 1, x + sp);
      for (k = 0; k < iters; k++) {
        var sL = 0, sA = 0, sB = 0, n = 0;
        for (dy = y0; dy <= y1; dy += st) { var row = dy * W; for (dx = x0; dx <= x1; dx += st) { var q = (row + dx) * 3, a = src[q] - L, b = src[q + 1] - A, c = src[q + 2] - B; if (a * a + b * b + c * c < sr2) { sL += src[q]; sA += src[q + 1]; sB += src[q + 2]; n++; } } }
        if (!n) break; var nL = sL / n, nA = sA / n, nB = sB / n, mv = Math.abs(nL - L) + Math.abs(nA - A) + Math.abs(nB - B); L = nL; A = nA; B = nB; if (mv < 0.3) break;
      }
      out[p] = L; out[p + 1] = A; out[p + 2] = B;
    }
    return out;
  }
  function smooth(Lab, W, H, rounds, r, ss, sr) {
    var tmp = new Float32Array(Lab.length);
    for (var i = 0; i < rounds; i++) { bilateralPass(Lab, tmp, W, H, true, r, ss, sr); bilateralPass(tmp, Lab, W, H, false, r, ss, sr); }
    return Lab;
  }

  // ---------- k-means (k-means++ init on a sample, deterministic) ----------
  function rng(seed) { return function () { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }; }
  // samples are weighted toward the subject: the centre of the frame and places with fine detail (eyes, edges)
  function kmeans(Lab, N, K, maxSample, W, H) {
    var step = Math.max(1, Math.floor(N / maxSample)), S = [], i, k, c, it, rand = rng(7);
    for (i = 0; i < N; i += step) {
      var x0 = i % W, y0 = (i / W) | 0, dx = (x0 / W - 0.5) / 0.32, dy = (y0 / H - 0.48) / 0.36, cw = dx * dx + dy * dy < 1 ? 2 : 1;
      var g = 0; if (x0 > 1 && x0 < W - 2 && y0 > 1 && y0 < H - 2) { var q0 = i * 3, a1 = Lab[q0 + 6] - Lab[q0 - 6], a2 = Lab[q0 + 6 * W] - Lab[q0 - 6 * W]; g = Math.sqrt(a1 * a1 + a2 * a2); }
      var wgt = cw + (g > 12 ? 1 : 0); for (var r0 = 0; r0 < wgt; r0++) S.push(i * 3);
    }
    var n = S.length, C = new Float32Array(K * 3), D = new Float64Array(n), first = S[Math.floor(n / 2)];
    C[0] = Lab[first]; C[1] = Lab[first + 1]; C[2] = Lab[first + 2];
    for (i = 0; i < n; i++) D[i] = 1e18;
    for (k = 1; k < K; k++) {
      var tot = 0;
      for (i = 0; i < n; i++) { var q = S[i], a = Lab[q] - C[(k - 1) * 3], b = Lab[q + 1] - C[(k - 1) * 3 + 1], e = Lab[q + 2] - C[(k - 1) * 3 + 2], dd = a * a + b * b + e * e; if (dd < D[i]) D[i] = dd; tot += D[i]; }
      var t = rand() * tot, pick = n - 1; for (i = 0; i < n; i++) { t -= D[i]; if (t <= 0) { pick = i; break; } }
      C[k * 3] = Lab[S[pick]]; C[k * 3 + 1] = Lab[S[pick] + 1]; C[k * 3 + 2] = Lab[S[pick] + 2];
    }
    var sum = new Float64Array(K * 4);
    for (it = 0; it < 20; it++) {
      sum.fill(0); var moved = 0;
      for (i = 0; i < n; i++) { var p = S[i], bi = 0, bd = 1e18; for (c = 0; c < K; c++) { var x = Lab[p] - C[c * 3], y = Lab[p + 1] - C[c * 3 + 1], z = Lab[p + 2] - C[c * 3 + 2], d2 = x * x + y * y + z * z; if (d2 < bd) { bd = d2; bi = c; } }
        sum[bi * 4] += Lab[p]; sum[bi * 4 + 1] += Lab[p + 1]; sum[bi * 4 + 2] += Lab[p + 2]; sum[bi * 4 + 3]++; }
      for (c = 0; c < K; c++) if (sum[c * 4 + 3]) { var nl = sum[c * 4] / sum[c * 4 + 3], na = sum[c * 4 + 1] / sum[c * 4 + 3], nb = sum[c * 4 + 2] / sum[c * 4 + 3]; moved += Math.abs(nl - C[c * 3]) + Math.abs(na - C[c * 3 + 1]) + Math.abs(nb - C[c * 3 + 2]); C[c * 3] = nl; C[c * 3 + 1] = na; C[c * 3 + 2] = nb; }
      if (moved < 0.05 * K) break;
    }
    var w = new Float64Array(K); for (c = 0; c < K; c++) w[c] = sum[c * 4 + 3];
    return { C: C, w: w };
  }

  // ---------- label helpers ----------
  function assign(Lab, N, PL) {
    var K = PL.length / 3, lbl = new Uint8Array(N);
    for (var i = 0; i < N; i++) { var p = i * 3, b = 0, bd = 1e18; for (var k = 0; k < K; k++) { var x = Lab[p] - PL[k * 3], y = Lab[p + 1] - PL[k * 3 + 1], z = Lab[p + 2] - PL[k * 3 + 2], d = x * x + y * y + z * z; if (d < bd) { bd = d; b = k; } } lbl[i] = b; }
    return lbl;
  }
  // majority (mode) filter with a sliding box histogram — like a median filter on labels
  function modeFilter(lbl, W, H, K, r) {
    var out = new Uint8Array(lbl.length), colCnt = new Int32Array(W * K), cnt = new Int32Array(K), x, y, k, yy;
    for (y = -r; y <= r; y++) { yy = Math.min(H - 1, Math.max(0, y)); for (x = 0; x < W; x++) colCnt[x * K + lbl[yy * W + x]]++; }
    for (y = 0; y < H; y++) {
      if (y > 0) { var ya = Math.min(H - 1, y + r), yr = Math.max(0, y - r - 1); for (x = 0; x < W; x++) { colCnt[x * K + lbl[yr * W + x]]--; colCnt[x * K + lbl[ya * W + x]]++; } }
      cnt.fill(0);
      for (x = -r; x <= r; x++) { var cx = Math.min(W - 1, Math.max(0, x)); for (k = 0; k < K; k++) cnt[k] += colCnt[cx * K + k]; }
      for (x = 0; x < W; x++) {
        if (x > 0) { var xa = Math.min(W - 1, x + r), xr = Math.max(0, x - r - 1); for (k = 0; k < K; k++) cnt[k] += colCnt[xa * K + k] - colCnt[xr * K + k]; }
        var cur = lbl[y * W + x], b = cur, bc = cnt[cur]; for (k = 0; k < K; k++) if (cnt[k] > bc) { bc = cnt[k]; b = k; } out[y * W + x] = b;
      }
    }
    return out;
  }
  function components(lbl, W, H) {
    var N = lbl.length, comp = new Int32Array(N).fill(-1), st = new Int32Array(N), sizes = [], n = 0;
    for (var s = 0; s < N; s++) { if (comp[s] >= 0) continue; var v = lbl[s], top = 0, sz = 0; st[top++] = s; comp[s] = n;
      while (top) { var p = st[--top], x = p % W; sz++;
        if (x > 0 && comp[p - 1] < 0 && lbl[p - 1] === v) { comp[p - 1] = n; st[top++] = p - 1; }
        if (x < W - 1 && comp[p + 1] < 0 && lbl[p + 1] === v) { comp[p + 1] = n; st[top++] = p + 1; }
        if (p >= W && comp[p - W] < 0 && lbl[p - W] === v) { comp[p - W] = n; st[top++] = p - W; }
        if (p < N - W && comp[p + W] < 0 && lbl[p + W] === v) { comp[p + W] = n; st[top++] = p + W; } }
      sizes.push(sz); n++; }
    return { comp: comp, sizes: sizes, n: n };
  }
  // chamfer distance to the nearest region edge (or image border); 0 on edge pixels
  function edgeDist(lbl, W, H) {
    var N = lbl.length, D = new Float32Array(N), x, y, p;
    for (p = 0; p < N; p++) { x = p % W; y = (p / W) | 0; var e = x === 0 || y === 0 || x === W - 1 || y === H - 1 || lbl[p - 1] !== lbl[p] || lbl[p + 1] !== lbl[p] || lbl[p - W] !== lbl[p] || lbl[p + W] !== lbl[p]; D[p] = e ? 0 : 1e9; }
    for (y = 1; y < H; y++) for (x = 1; x < W - 1; x++) { p = y * W + x; var m = D[p]; if (D[p - 1] + 1 < m) m = D[p - 1] + 1; if (D[p - W] + 1 < m) m = D[p - W] + 1; if (D[p - W - 1] + 1.414 < m) m = D[p - W - 1] + 1.414; if (D[p - W + 1] + 1.414 < m) m = D[p - W + 1] + 1.414; D[p] = m; }
    for (y = H - 2; y >= 0; y--) for (x = W - 2; x >= 1; x--) { p = y * W + x; var m2 = D[p]; if (D[p + 1] + 1 < m2) m2 = D[p + 1] + 1; if (D[p + W] + 1 < m2) m2 = D[p + W] + 1; if (D[p + W + 1] + 1.414 < m2) m2 = D[p + W + 1] + 1.414; if (D[p + W - 1] + 1.414 < m2) m2 = D[p + W - 1] + 1.414; D[p] = m2; }
    return D;
  }
  // merge regions that are too small or too thin to paint/number into the neighbour they share most border with
  function mergeBad(lbl, W, H, minA, minR, Lab, PL, protect) {
    var c = components(lbl, W, H), comp = c.comp, sizes = c.sizes, n = c.n, D = minR > 0 ? edgeDist(lbl, W, H) : null, i, p;
    var maxD = new Float32Array(n); if (D) for (p = 0; p < lbl.length; p++) if (D[p] > maxD[comp[p]]) maxD[comp[p]] = D[p];
    var bad = new Uint8Array(n), nb = 0, K = PL.length / 3;
    // mean colour contrast to the neighbouring region colour (cheap proxy: contrast between own palette colour and the neighbour's)
    var keepish = new Uint8Array(n);
    if (protect) { var minNb = new Float32Array(n).fill(1e9);
      for (p = 0; p < lbl.length; p++) { var cc = comp[p], xx = p % W; if (sizes[cc] >= minA) continue;
        var nbq = [xx > 0 ? p - 1 : -1, xx < W - 1 ? p + 1 : -1, p >= W ? p - W : -1, p < lbl.length - W ? p + W : -1];
        for (var jj = 0; jj < 4; jj++) { var qq = nbq[jj]; if (qq < 0 || lbl[qq] === lbl[p]) continue; var a0 = lbl[p] * 3, b0 = lbl[qq] * 3, e0 = PL[a0] - PL[b0], e1 = PL[a0 + 1] - PL[b0 + 1], e2 = PL[a0 + 2] - PL[b0 + 2], de = e0 * e0 + e1 * e1 + e2 * e2; if (de < minNb[cc]) minNb[cc] = de; } }
      for (i = 0; i < n; i++) if (minNb[i] > 28 * 28 && minNb[i] < 1e9) keepish[i] = 1; }
    for (i = 0; i < n; i++) { var ma = keepish[i] ? minA / 3 : minA, mr = keepish[i] ? Math.min(minR, 3) : minR; if (sizes[i] < ma || (D && maxD[i] < mr)) { bad[i] = 1; nb++; } }
    if (!nb) return false;
    var cnt = new Map();
    for (p = 0; p < lbl.length; p++) { var ci = comp[p]; if (!bad[ci]) continue; var x = p % W;
      var q4 = [x > 0 ? p - 1 : -1, x < W - 1 ? p + 1 : -1, p >= W ? p - W : -1, p < lbl.length - W ? p + W : -1];
      for (var j = 0; j < 4; j++) { var q = q4[j]; if (q < 0 || comp[q] === ci) continue; var key = ci * 64 + lbl[q], w = bad[comp[q]] ? 1 : 4; cnt.set(key, (cnt.get(key) || 0) + w); } }
    var to = new Int16Array(n).fill(-1), best = new Float32Array(n);
    cnt.forEach(function (v, key) { var ci = (key / 64) | 0; if (v > best[ci]) { best[ci] = v; to[ci] = key % 64; } });
    var changed = false;
    for (p = 0; p < lbl.length; p++) { var t = to[comp[p]]; if (t >= 0 && bad[comp[p]]) { lbl[p] = t; changed = true; } }
    return changed;
  }
  function marks(lbl, W, H) {
    var D = edgeDist(lbl, W, H), c = components(lbl, W, H), best = new Int32Array(c.n).fill(-1), out = [];
    for (var p = 0; p < lbl.length; p++) { var ci = c.comp[p]; if (best[ci] < 0 || D[p] > D[best[ci]]) best[ci] = p; }
    for (var k = 0; k < c.n; k++) { p = best[k]; if (p < 0 || D[p] < 2.5) continue; out.push([p % W, (p / W) | 0, Math.round(D[p] * 10) / 10, lbl[p] + 1]); }
    return out;
  }

  // ---------- main ----------
  // opt: ncol (12|18|24), detail ('simple'|'standard'|'fine'); rgba is the cropped photo already scaled to the working size
  var DETAIL = {
    simple: { minFrac: 0.0009, minR: 5, rounds: 2, sr: 12, mode: 4, ms: [10, 2, 10, 5] },
    standard: { minFrac: 0.00045, minR: 4, rounds: 1, sr: 12, mode: 3, ms: [8, 2, 8, 5] },
    fine: { minFrac: 0.00025, minR: 3, rounds: 1, sr: 10, mode: 2, ms: [6, 2, 7, 4] } };
  function run(rgba, W, H, opt, progress) {
    progress = progress || function () {}; var P = opt.P || DETAIL[opt.detail] || DETAIL.standard, ncol = opt.ncol || 18, N = W * H, i;
    var Lab = new Float32Array(N * 3);
    for (i = 0; i < N; i++) labLin(LIN[rgba[i * 4]], LIN[rgba[i * 4 + 1]], LIN[rgba[i * 4 + 2]], Lab, i * 3);
    progress(0.1);
    smooth(Lab, W, H, P.rounds, 4, 2.5, P.sr); progress(0.2);
    if (P.ms) Lab = meanShift(Lab, W, H, P.ms[0], P.ms[1], P.ms[2], P.ms[3]); progress(0.35);
    // palette: over-cluster (2x), then greedily pick the ncol real paint recipes that best cover all clusters
    // (weighted by how many — subject-weighted — pixels each cluster holds). Stable, and small but distinct
    // colours (skin next to a big grey wall) still get their own paint.
    var cand = candidates(), K = Math.min(48, ncol * 2), km = kmeans(Lab, N, K, 40000, W, H), C = km.C, cw = km.w, k, j;
    var pool = {}, nc = cand.length;
    for (k = 0; k < K; k++) { if (!cw[k]) continue; var ds = []; for (j = 0; j < nc; j++) { var x = C[k * 3] - cand[j].lab[0], y = C[k * 3 + 1] - cand[j].lab[1], z = C[k * 3 + 2] - cand[j].lab[2]; ds.push([x * x + y * y + z * z, j]); } ds.sort(function (a, b) { return a[0] - b[0]; }); for (j = 0; j < 4; j++) pool[ds[j][1]] = 1; }
    pool = Object.keys(pool).map(Number);
    var dist = pool.map(function (j) { var r = new Float32Array(K); for (k = 0; k < K; k++) { var x = C[k * 3] - cand[j].lab[0], y = C[k * 3 + 1] - cand[j].lab[1], z = C[k * 3 + 2] - cand[j].lab[2]; r[k] = Math.sqrt(x * x + y * y + z * z); } return r; });
    var cur = new Float32Array(K).fill(1e9), uniq = [], usedP = {};
    for (var s2 = 0; s2 < ncol && s2 < pool.length; s2++) {
      var bi = -1, bg = 0;
      for (var pi = 0; pi < pool.length; pi++) { if (usedP[pi]) continue; var gain = 0, dr = dist[pi]; for (k = 0; k < K; k++) if (dr[k] < cur[k]) gain += cw[k] * (Math.min(cur[k], 60) - dr[k]); if (gain > bg) { bg = gain; bi = pi; } }
      if (bi < 0) break; usedP[bi] = 1; uniq.push(pool[bi]); for (k = 0; k < K; k++) if (dist[bi][k] < cur[k]) cur[k] = dist[bi][k];
    }
    uniq.sort(function (a, b) { return cand[b].lab[0] - cand[a].lab[0]; }); // light → dark, like the products
    var PLsel;
    PLsel = new Float32Array(uniq.length * 3); uniq.forEach(function (u, n) { PLsel.set(cand[u].lab, n * 3); });
    var lbl = assign(Lab, N, PLsel); progress(0.5);
    lbl = modeFilter(lbl, W, H, uniq.length, P.mode); progress(0.6);
    var minA = Math.max(12, Math.round(P.minFrac * N));
    for (var pass = 0; pass < 8; pass++) { if (!mergeBad(lbl, W, H, minA, pass < 6 ? P.minR : 0, Lab, PLsel, pass < 5)) break; progress(0.6 + pass * 0.04); }
    // compact the palette to the colours still in use
    var used = new Uint8Array(uniq.length); for (i = 0; i < N; i++) used[lbl[i]] = 1;
    var map = new Uint8Array(uniq.length), paints = [], m = 0;
    for (k = 0; k < uniq.length; k++) if (used[k]) { map[k] = m++; paints.push({ parts: cand[uniq[k]].parts, rgb: cand[uniq[k]].rgb }); }
    for (i = 0; i < N; i++) lbl[i] = map[lbl[i]];
    var mk = marks(lbl, W, H); progress(1);
    return { w: W, h: H, lbl: lbl, paints: paints, marks: mk };
  }

  root.PPBN_ENGINE = { run: run, candidates: candidates, TUBES: TUBES };
  if (typeof module !== 'undefined' && module.exports) module.exports = root.PPBN_ENGINE;
  if (typeof self !== 'undefined' && typeof window === 'undefined' && typeof importScripts === 'function') {
    self.onmessage = function (e) {
      var d = e.data;
      try {
        var r = run(new Uint8ClampedArray(d.rgba), d.w, d.h, d.opt, function (f) { self.postMessage({ type: 'progress', f: f }); });
        self.postMessage({ type: 'done', r: r }, [r.lbl.buffer]);
      } catch (err) { self.postMessage({ type: 'error', msg: String(err && err.message || err) }); }
    };
  }
})(typeof self !== 'undefined' ? self : this);
