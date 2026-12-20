/* essay-grade.js — AI 없이 규칙으로 하는 논술·서술형 답안 채점 엔진 (브라우저 안에서만 계산, 서버 전송 없음)
   쓰는 곳: /ipsi/nonsul.html (대학 논술). 임용 답안 창(/ipsi/imyong-dap.html)도 같은 데이터 형식으로 쓸 수 있게 범용으로 만듦.

   EssayGrade.grade(text, G, opt) → 결과
     text : 답안 글(키보드·필기 입력으로 들어온 글)
     G    : 문항 채점 데이터 (문항 JSON 의 grade 필드)
       total     : 만점(기본 100)
       parts     : [{id:'1-1', min:350, max:450, re?:'정규식'}]   문항이 1-1·1-2처럼 나뉠 때(없으면 한 덩어리)
       rubric    : [{name, max, kind?:'form'}]                   항목표(대학 채점 기준을 100점으로 맞춘 것)
       elements  : [{id, rub:항목 번호, part:'1-1', label, pts,
                     concepts:[[동의어…],[동의어…]],  한 문장(또는 window 개 인접 문장) 안에 모든 개념이 같이 나와야 인정
                     alts?:[[[…],[…]]],              다른 개념 조합으로도 인정
                     pol?:[1,0,-1…],                 개념별 극성: 1=부정이 붙으면 불인정(뜻 뒤집힘), -1=부정이 붙어야 인정, 0=상관없음
                     window?:1|2, partial?:bool, require_ref?:['바'], ref_all?:bool, group?:'방안', hint:'고쳐 쓰기 제안'}]
                   동의어: 보통 글자는 조사·어미를 떼고 비교(어간이 들어 있으면 인정), '~'로 시작하면 정규식
       answers   : [{id, rub, label, pts, marker:['①','(1)'], kind:'text'|'set'|'num', keys:[…], part_keys?:[{keys:[…],f:0.5}]}]  단답
       traps     : [{id, label, concepts, refs?, not_refs?, part?, pts, msg}]   자주 하는 실수(있으면 감점)
       levels    : [{lv:'상'|'중'|'하', score, text}]   수준별 예시 답안(겹침으로 등급 범위)
       form      : {pts, rub, limit_min, limit_max, count:[{part?, n, group?, label, pts}], long_sent:130, under_step:2, over_step:2, need_markers:true}
       passages  : 제시문 원문(베끼기 검사용)
   결과: {total, lo, hi, pt, items[], els[], answers[], deduct[], marks[], notes[], parts[], level, copy, stuff, sents[]}
*/
(function (root) {
  'use strict';

  /* ---------------- 글자 다루기 ---------------- */
  function S(x) { x = x == null ? '' : String(x); return x.normalize ? x.normalize('NFC') : x; }
  var WS = /\s/;
  function squeeze(t, re) { // 지운 글 + 원래 위치 지도
    re = re || WS; var o = '', m = [];
    for (var i = 0; i < t.length; i++) { var c = t[i]; if (re.test(c)) continue; o += c; m.push(i); }
    return { t: o, m: m };
  }
  var PUNC = /[\s.,·・‧'"‘’“”「」『』()\[\]{}<>〈〉《》?!~\-–—…:;\/|`*_=+]/;
  // 동의어 정규화: '배분하다'→'배분', '보장되다'→'보장' (어간 비교)
  function normTerm(w) {
    w = mnorm(S(w)).replace(/[\s'"‘’“”「」『』〈〉《》·・‧,]+/g, '');
    if (w.length > 3) w = w.replace(/(하다|되다|시키다|받다|이다)$/, '');
    else if (w.length > 2) w = w.replace(/다$/, '');
    return w;
  }

  /* ---------------- 문항 나누기 ---------------- */
  function partRe(p) {
    if (p.re) return new RegExp(p.re, 'g');
    var id = String(p.id), a = id.split('-'), core;
    if (a.length === 2) core = '(?:문제\\s*|문항\\s*|논제\\s*)?' + a[0] + '\\s*[-–—.]\\s*' + a[1];
    else if (/^\d+$/.test(id)) core = '(?:(?:문제|문항|논제)\\s*' + id + '(?:\\s*번)?|\\(\\s*' + id + '\\s*\\)|' + id + '\\s*[).번])';
    else core = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    return new RegExp('(^|\\n)[ \\t]*[\\[<【〔]?[ \\t]*' + core + '[ \\t]*[\\]>】〕]?[ \\t]*[.:)]?', 'g');
  }
  function splitParts(text, parts) {
    var n = text.length;
    if (!parts || parts.length < 2) return { segs: [{ id: parts && parts[0] ? parts[0].id : '', s: 0, e: n, cs: 0, found: true }], mode: 'one' };
    var found = parts.map(function (p) { var m = partRe(p).exec(text); return m ? { s: m.index + m[1].length, cs: m.index + m[0].length } : null; });
    var ok = found.filter(Boolean).length;
    if (ok === 0) { // 번호가 없으면 빈 줄로 나뉜 덩어리 수가 문항 수와 같을 때만 차례대로 짝지음
      var blocks = [], re2 = /\n[ \t]*\n/g, last = 0, m2;
      while ((m2 = re2.exec(text))) { if (text.slice(last, m2.index).trim()) blocks.push([last, m2.index]); last = m2.index + m2[0].length; }
      if (text.slice(last).trim()) blocks.push([last, n]);
      if (blocks.length === parts.length) return { segs: parts.map(function (p, i) { return { id: p.id, s: blocks[i][0], e: blocks[i][1], cs: blocks[i][0], guess: true }; }), mode: 'guess' };
      return { segs: parts.map(function (p) { return { id: p.id, s: 0, e: n, cs: 0, all: true }; }), mode: 'none' };
    }
    var order = found.map(function (f, i) { return f ? { i: i, s: f.s, cs: f.cs } : null; }).filter(Boolean).sort(function (a, b) { return a.s - b.s; });
    var segs = parts.map(function (p) { return { id: p.id, s: 0, e: 0, cs: 0, empty: true }; });
    order.forEach(function (o, k) { segs[o.i] = { id: parts[o.i].id, s: o.s, e: k + 1 < order.length ? order[k + 1].s : n, cs: o.cs, found: true }; });
    if (!found[0] && order[0].s > 0 && text.slice(0, order[0].s).trim()) segs[0] = { id: parts[0].id, s: 0, e: order[0].s, cs: 0, guess: true };
    return { segs: segs, mode: ok === parts.length ? 'all' : 'some' };
  }
  function segLen(text, sg) { return text.slice(sg.cs, sg.e).replace(/\n/g, '').trim().length; }

  /* ---------------- 문장 나누기 ---------------- */
  function sentences(t, s0, e0, part) {
    var out = [], st = s0, para = 0;
    function push(a, b) {
      while (a < b && WS.test(t[a])) a++;
      while (b > a && WS.test(t[b - 1])) b--;
      if (b - a < 2) return;
      var tx = t.slice(a, b);
      if (/^[\[(<【]?\s*(문제\s*)?\d+(\s*[-–.]\s*\d+)?\s*[\])>】]?\s*[.:]?$/.test(tx)) return; // 번호만 있는 줄
      out.push({ s: a, e: b, t: tx, para: para, part: part });
    }
    for (var i = s0; i < e0; i++) {
      var c = t[i];
      if (c === '\n') { push(st, i); st = i + 1; if (out.length && out[out.length - 1].para === para) para++; continue; }
      if (/[.?!。]/.test(c)) {
        if (c === '.' && /\d/.test(t[i - 1] || '') && /\d/.test(t[i + 1] || '')) continue; // 3.5
        var j = i + 1;
        while (j < e0 && /[.?!。"'”’)\]」』]/.test(t[j])) j++;
        if (j >= e0 || WS.test(t[j])) { push(st, j); st = j; i = j - 1; }
      }
    }
    push(st, e0);
    return out;
  }

  /* ---------------- 부정 표현 ---------------- */
  var NEG = /(지\s*않|지\s*못|지\s*말|못\s*하|못한|못하|못\s+[가-힣]|^\s*못\s|안\s+[가-힣]|않[는다아고으았]|아니[다라며고야어]|아닌|아님|없[다는고어었으음]|불가능|반대하|반대한|부정하|부정한|거부하|거부한)/;
  var DNEG = /(않을\s*수\s*(는\s*)?없|않으면\s*안|없지\s*않|아닐\s*수\s*없|못지\s*않|지\s*않고서는|아니면\s*안)/;
  var NOTNEG = /(뿐\s*(만\s*)?(이\s*)?아니라|만\s*아니라|에\s*그치지\s*않|에\s*머무르지\s*않|하지\s*않으면\s*안\s*된)/;
  // 개념 끝(b)부터 그 어절의 남은 부분 + 다음 두 어절 안에 부정이 붙었는지 (쉼표·마침표에서 멈춤)
  function negAfter(t, b, lim, strict) {
    var e = b, words = 0, n = Math.min(t.length, lim == null ? t.length : lim);
    while (e < n) { var c = t[e]; if (/[,.;?!\n·]/.test(c)) break; if (WS.test(c)) { words++; if (words > 2) break; } e++; }
    var w = t.slice(b, e);
    if (w && !NOTNEG.test(w) && !DNEG.test(t.slice(b, Math.min(n, e + 8))) && NEG.test(w)) return true;
    if (strict) return false;   // '부정이 붙어야 인정'(-1) 개념은 바로 뒤 부정만 봄 — 절 끝 부정은 다른 말을 부정할 수 있음
    // 그 개념이 든 절의 끝 서술어(마지막 두 어절)가 부정이면 절 전체가 뒤집힌 것
    var c = b, ws = [], cur = '';
    while (c < n) {
      var ch = t[c];
      if (/[,.;?!\n]/.test(ch)) break;
      if (WS.test(ch)) { if (cur) { ws.push(cur); if (/(고|며|지만|는데|으나|니까|므로|어서|아서|여서|면서|도록|듯이)$/.test(cur) && ws.length > 1) break; } cur = ''; }
      else cur += ch;
      c++;
    }
    if (cur) ws.push(cur);
    if (ws.length < 2) return false;
    var tail = ws.slice(-2).join(' ');
    if (NOTNEG.test(tail) || DNEG.test(ws.join(' '))) return false;
    return /(지\s*않|지\s*못|못한다|못했|아니다|아니었|않는다|않았|않다|없다|없었|못\s+\S+다$)/.test(tail);
  }

  /* ---------------- 개념 찾기 ---------------- */
  var MPUNC = /[\s'"‘’“”「」『』〈〉《》·・‧,]/;
  function mnorm(t) { return t.replace(/[−–—]/g, '-').replace(/×/g, '*'); }
  function prepSent(se) { if (!se.q) { var q = squeeze(mnorm(se.t), MPUNC); se.q = q.t; se.qm = q.m; } return se; }
  function findConcept(se, syns) {
    prepSent(se); var hits = [];
    for (var k = 0; k < syns.length; k++) {
      var w = syns[k]; if (!w) continue;
      if (w.charAt(0) === '~') {
        var re; try { re = new RegExp(w.slice(1), 'g'); } catch (e) { continue; }
        var m; while ((m = re.exec(se.t))) { hits.push({ a: se.s + m.index, b: se.s + m.index + m[0].length, w: w }); if (!m[0].length) re.lastIndex++; }
        continue;
      }
      if (w.charAt(0) === '=') { // 한 글자 개념어(성·정·려·위, 선·악): 어절에서 따옴표·조사를 뗀 말이 정확히 같을 때만
        var want = w.slice(1), rw = /[^\s,.;:?!·]+/g, mm;
        while ((mm = rw.exec(se.t))) { var core = mm[0].replace(/^[‘'"“(「『]+|[’'"”)」』]+/g, ''), st0 = core.replace(/[’'"”)」』]+/g, '');
          var stem = st0.replace(/(이라는|이라고|이자|이며|이고|이다|에서|으로|에게|에는|와|과|은|는|이|가|을|를|의|에|로|도|만|다)$/, '');
          if (stem === want || st0 === want) { var off = mm[0].indexOf(want); hits.push({ a: se.s + mm.index + off, b: se.s + mm.index + off + want.length, w: w }); } }
        continue;
      }
      var nw = normTerm(w); if (nw.length < 2) continue;
      var from = 0, x;
      while ((x = se.q.indexOf(nw, from)) >= 0) { hits.push({ a: se.s + se.qm[x], b: se.s + se.qm[x + nw.length - 1] + 1, w: w }); from = x + 1; }
    }
    return hits;
  }
  function polOk(hit, pol, text, lim) { if (!pol) return true; var ng = negAfter(text, hit.b, lim, pol < 0); hit.neg = ng; return pol > 0 ? !ng : ng; }

  /* ---------------- 제시문 지칭 ---------------- */
  var LET = '가나다라마바사아자차카타파하';
  function refsIn(t) {
    var R = {}, m, re = /[(\[〔<]\s*([가-하])\s*[)\]〕>]|제시문\s*([가-하])(?=[\s,와과의는은에를이가도])|(?:^|[\s,])([가-하])\)/g;
    while ((m = re.exec(t))) R[m[1] || m[2] || m[3]] = 1;
    var rg = /[(\[]\s*([가-하])\s*[)\]]\s*[~∼\-–]\s*[(\[]\s*([가-하])\s*[)\]]/g;
    while ((m = rg.exec(t))) { var a = LET.indexOf(m[1]), b = LET.indexOf(m[2]); for (var i = a; i >= 0 && i <= b; i++) R[LET[i]] = 1; }
    return R;
  }

  /* ---------------- 베끼기 (제시문과 8글자 이상 연속 일치) ---------------- */
  function copyCheck(text, passages, N) {
    N = N || 8; var A = squeeze(text, PUNC), P = squeeze(S(passages), PUNC).t, cov = new Uint8Array(A.t.length), set = {};
    if (P.length < N || A.t.length < N) return { ratio: 0, cov: cov, map: A.m, spans: [] };
    for (var i = 0; i + N <= P.length; i++) set[P.substr(i, N)] = 1;
    for (var j = 0; j + N <= A.t.length; j++) if (set[A.t.substr(j, N)] === 1) for (var k = 0; k < N; k++) cov[j + k] = 1;
    var c = 0, spans = [], st = -1;
    for (var q = 0; q < cov.length; q++) { if (cov[q]) { c++; if (st < 0) st = q; } else if (st >= 0) { spans.push([A.m[st], A.m[q - 1] + 1]); st = -1; } }
    if (st >= 0) spans.push([A.m[st], A.m[cov.length - 1] + 1]);
    return { ratio: A.t.length ? c / A.t.length : 0, cov: cov, map: A.m, spans: spans };
  }
  function covOf(cp, a, b) { var n = 0, c = 0; for (var i = 0; i < cp.map.length; i++) { var p = cp.map[i]; if (p < a) continue; if (p >= b) break; n++; if (cp.cov[i]) c++; } return n ? c / n : 0; }

  /* ---------------- 문장 꼴(핵심어 나열 감지) ---------------- */
  var ENDP = /(다|요|까|음|함|됨|임|것|죠|네|라|자|오|됨|봄)["'”’)\]」』]*[.?!。]*$/;
  var MIDP = /(고|며|여|서|면|게|지|는|은|한|된|던|할|될|해야|하여|되어|으로써|므로|니|나|아|어|야|며|는데)$/;
  function eoj(t) { return t.replace(/[,.;:?!"'“”‘’()\[\]「」『』<>]/g, ' ').split(/\s+/).filter(Boolean); }
  function proper(se) {
    var w = eoj(se.t), mid = 0; se.nw = w.length;
    for (var i = 0; i < w.length - 1; i++) if (MIDP.test(w[i])) mid++;
    se.mid = mid;
    if (w.length < 3) return false;
    if (ENDP.test(se.t.replace(/\s+$/, ''))) return true;
    return mid >= 2;
  }

  /* ---------------- 2~3글자 n-gram TF-IDF 코사인 (수준별 예시 답안과의 겹침) ---------------- */
  function grams(t) { var q = squeeze(S(t), PUNC).t, g = {}; for (var n = 2; n <= 3; n++) for (var i = 0; i + n <= q.length; i++) { var k = q.substr(i, n); g[k] = (g[k] || 0) + 1; } return g; }
  function tfidfSims(text, docs, extra) {
    var all = docs.map(grams), u = grams(text), bag = all.concat((extra || []).map(grams)), N = bag.length, df = {};
    bag.forEach(function (g) { for (var k in g) df[k] = (df[k] || 0) + 1; });
    function vec(g) { var v = {}, s = 0; for (var k in g) { var w = (1 + Math.log(g[k])) * Math.log(1 + (N + 1) / ((df[k] || 0) + 1)); v[k] = w; s += w * w; } return { v: v, n: Math.sqrt(s) || 1 }; }
    var U = vec(u);
    return all.map(function (g) { var D = vec(g), d = 0; for (var k in U.v) if (D.v[k]) d += U.v[k] * D.v[k]; return d / (U.n * D.n); });
  }

  /* ---------------- 같은 표현 반복 ---------------- */
  var STOP = '있다 것이다 한다 된다 있는 이러한 그러나 따라서 또한 이는 것은 것을 것이 있어 위해 대한 통해 같은 때문에 그리고 하는 수 등 및 더 할 하고 있고 것 있으며 한다는 것으로 이를 이와 그 이 저 제시문 관점 관점에서 사회 우리'.split(' ').reduce(function (o, k) { o[k] = 1; return o; }, {});
  function repeats(t) {
    var w = eoj(t), c = {}, tri = {}, out = [];
    w.forEach(function (x) { if (/^[(\[]?[가-하][)\]]/.test(x)) return; var k = x.replace(/(은|는|이|가|을|를|의|에|에서|으로|로|와|과|도|만|이다|하다|한다|에게|이라는|라는)$/, ''); if (k.length < 2 || STOP[x] || STOP[k]) return; c[k] = (c[k] || 0) + 1; });
    for (var i = 0; i + 3 <= w.length; i++) { var k3 = w.slice(i, i + 3).join(' '); tri[k3] = (tri[k3] || 0) + 1; }
    var lim = Math.max(6, Math.ceil(w.length / 18));
    for (var k in c) if (c[k] > lim) out.push({ w: k, n: c[k] });
    for (var k2 in tri) if (tri[k2] >= 3) out.push({ w: k2, n: tri[k2], phrase: true });
    return out.sort(function (a, b) { return b.n - a.n; });
  }

  /* ---------------- 열거(첫째·둘째…) 세기 ---------------- */
  function enumCount(t) {
    var ord = {}, m, re = /(첫째|둘째|셋째|넷째|다섯째|첫\s*번째|두\s*번째|세\s*번째|네\s*번째|[①②③④⑤])|(?:^|\n)\s*([1-5])\s*[).]/g;
    while ((m = re.exec(t))) ord[(m[1] || m[2]).replace(/\s+/g, '')] = 1;
    var o = Object.keys(ord).length, add = (t.match(/(먼저|우선|다음으로|또한|아울러|나아가|한편|마지막으로|이와\s*함께|더불어)/g) || []).length;
    return o >= 2 ? o : Math.min(1 + add, 6);
  }

  /* ---------------- 단답 ---------------- */
  function nkey(t) { return squeeze(S(t), PUNC).t.toLowerCase(); }
  function setOf(t) {
    var r = {}, m, re = /([①-⑳])|[(\[]\s*([가-하])\s*[)\]]|(?:^|[^0-9])(\d{1,2})(?![0-9])/g;
    while ((m = re.exec(S(t)))) r[m[1] || m[2] || m[3]] = 1;
    return Object.keys(r).sort().join(',');
  }
  function numOf(t) {
    var m = S(t).replace(/,(?=\d{3})/g, '').replace(/[−–]/g, '-').match(/-?\d+(?:\.\d+)?(?:\s*\/\s*\d+)?/g); if (!m) return [];
    return m.map(function (x) { var p = x.split('/'); return p.length === 2 ? parseFloat(p[0]) / parseFloat(p[1]) : parseFloat(x); });
  }
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function markerRe(mk) {
    var m = /^\((\d+|[가-하])\)$/.exec(mk); if (m) return '[\\[(]\\s*' + m[1] + '\\s*[\\])]';
    m = /^\[(.+)\]$/.exec(mk); if (m) return '\\[?\\s*' + esc(m[1]) + '\\s*\\]?';
    return esc(mk);
  }
  function shortSegs(text, A) {
    var pos = A.map(function (a) {
      var best = null;
      (a.marker || []).forEach(function (mk) {
        var re = new RegExp('(^|[\\s\\],;/:])' + markerRe(mk), 'g'), m = re.exec(text);
        if (m) { var p = m.index + m[1].length; if (!best || p < best.s) best = { s: p, cs: p + m[0].length - m[1].length }; }
      });
      return best;
    });
    var ord = pos.map(function (p, i) { return p ? { i: i, s: p.s, cs: p.cs } : null; }).filter(Boolean).sort(function (a, b) { return a.s - b.s; });
    var seg = A.map(function () { return null; });
    var allScope = A.every(function (a) { return !(a.marker && a.marker.length) && a.scope === 'all'; });
    if (allScope) return A.map(function () { return { s: 0, cs: 0, e: text.length }; });
    ord.forEach(function (o, k) { seg[o.i] = { s: o.s, cs: o.cs, e: k + 1 < ord.length ? ord[k + 1].s : text.length }; });
    if (!ord.length) {
      if (A.length === 1) seg[0] = { s: 0, cs: 0, e: text.length };
      else { // 표지 없이 줄마다 하나씩
        var lines = [], re3 = /[^\n]+/g, m3; while ((m3 = re3.exec(text))) if (m3[0].trim()) lines.push([m3.index, m3.index + m3[0].length]);
        if (lines.length >= A.length) A.forEach(function (a, i) { seg[i] = { s: lines[i][0], cs: lines[i][0], e: lines[i][1], guess: true }; });
      }
    }
    return seg;
  }
  function gradeShort(text, a, sg) {
    var r = { id: a.id, rub: a.rub, label: a.label, pts: +a.pts || 0, got: 0, st: 'miss', s: sg ? sg.s : -1, e: sg ? sg.e : -1, key: (a.keys || [])[0] || '' };
    if (!sg) { r.why = (a.label || '답') + ' 답을 찾지 못했어요' + (a.marker && a.marker.length ? ' — ' + a.marker[0] + ' 표시를 붙여 쓰세요' : ''); return r; }
    var raw = text.slice(sg.cs, sg.e), first = raw.split(/\n\s*\n|\(풀이\)|풀이\s*[:：)]/)[0], kind = a.kind || 'text';
    if (kind !== 'text') first = first.split('\n')[0] || first;
    r.val = raw.replace(/\s+/g, ' ').trim().slice(0, 60);
    function hitText(keys, src) { var u = nkey(src); for (var i = 0; i < keys.length; i++) { var k = nkey(keys[i]); if (k && u.indexOf(k) >= 0) return keys[i]; } return null; }
    var ok = false, f = 1;
    if (kind === 'set') { var us = setOf(first); ok = !!us && (a.keys || []).some(function (k) { return setOf(k) === us; }); }
    else if (kind === 'num') { var eq = first.split(/[=:：]|답은|정답은/), nums = numOf(eq[eq.length - 1]).slice(-1); if (!nums.length) nums = numOf(first).slice(-1); ok = (a.keys || []).some(function (k) { var kv = numOf(k)[0]; return kv != null && nums.some(function (x) { return Math.abs(x - kv) < 1e-6 * Math.max(1, Math.abs(kv)); }); }); }
    else {
      var h = hitText(a.keys || [], a.scope === 'all' ? raw : first);
      if (h) { ok = true; var u = nkey(first), k = nkey(h), at = u.indexOf(k), tail = u.slice(at + k.length, at + k.length + 4); if (/^(이|가|은|는)?(아니|아닌)/.test(tail)) { ok = false; r.why = '정답 뒤에 부정(아니다)이 붙었어요'; } }
      if (ok && a.wrong && hitText(a.wrong, first)) { ok = false; r.why = '틀린 답을 함께 썼어요'; }
    }
    if (!ok && !r.why && a.part_keys) a.part_keys.some(function (pk) { var hh = kind === 'set' ? pk.keys.some(function (k) { return setOf(k) === setOf(first); }) : hitText(pk.keys, first); if (hh) { ok = true; f = pk.f || 0.5; } return hh; });
    if (ok) { r.got = Math.round(r.pts * f * 10) / 10; r.st = f < 1 ? 'part' : 'ok'; if (f < 1) r.why = '비슷한 말이라 부분 인정'; }
    else if (!r.why) r.why = '정답과 달라요';
    return r;
  }

  /* ---------------- 채점 ---------------- */
  function grade(text0, G, opt) {
    opt = opt || {}; G = G || {};
    var text = S(text0).replace(/\r\n?/g, '\n'), total = +G.total || 100, form = G.form || {};
    var out = { total: total, els: [], answers: [], deduct: [], marks: [], notes: [], parts: [], items: [], ver: 1 };
    var P = G.parts || [], sp = splitParts(text, P), segById = {};
    out.partMode = sp.mode; sp.segs.forEach(function (sg) { segById[sg.id] = sg; });
    var sents = [];
    if (sp.mode === 'none' || sp.mode === 'one') sentences(text, 0, text.length, sp.mode === 'one' ? (P[0] ? P[0].id : '') : '').forEach(function (x) { sents.push(x); });
    else sp.segs.forEach(function (sg) { if (!sg.empty) sentences(text, sg.cs, sg.e, sg.id).forEach(function (x) { sents.push(x); }); });
    sents.forEach(function (se, i) { se.i = i; se.ok = proper(se); });
    out.sents = sents;
    // 베끼기
    var pass = G.no_copy ? '' : S(G.passages || opt.passages || ''), cp = copyCheck(text, pass, 8);
    out.copy = { ratio: Math.round(cp.ratio * 1000) / 1000, spans: cp.spans };
    sents.forEach(function (se) { se.copy = pass ? covOf(cp, se.s, se.e) : 0; });
    // 핵심어 밀도(핵심어만 늘어놓은 문장 감지)
    var allTerms = [];
    (G.elements || []).forEach(function (el) { [el.concepts || []].concat(el.alts || []).forEach(function (cs) { cs.forEach(function (c) { c.forEach(function (w) { if (w && w[0] !== '~' && w[0] !== '=') { var q = normTerm(w); if (q.length >= 2) allTerms.push(q); } }); }); }); });
    sents.forEach(function (se) {
      var w = eoj(se.t), h = 0;
      w.forEach(function (x) { for (var i = 0; i < allTerms.length; i++) if (x.indexOf(allTerms[i]) >= 0) { h++; break; } });
      se.dens = w.length ? h / w.length : 0;
      se.dense = (w.length >= 3 && se.dens >= 0.9) || (w.length >= 6 && se.dens >= 0.8 && (se.mid || 0) < Math.max(2, w.length * 0.2));
      se.stuffed = !se.ok || se.dense;
    });
    // 단답 칸(정답·빈칸 채우기)에 쓴 글은 문장이 아니어도 핵심어 나열로 보지 않음
    var SS = (G.answers && G.answers.length) ? shortSegs(text, G.answers) : [];
    sents.forEach(function (se) { if (SS.some(function (g) { return g && se.s >= g.s && se.e <= g.e; })) se.inAns = 1; });
    var tch = text.replace(/\s/g, '').length || 1, okc = 0;
    sents.forEach(function (se) { if (!se.stuffed || se.inAns) okc += se.t.replace(/\s/g, '').length; });
    out.stuff = { ratio: Math.round((1 - okc / tch) * 100) / 100, flag: (1 - okc / tch) > 0.5 && tch > 20 && !(G.answers && G.answers.length && !(G.elements || []).length) };

    /* 제시문 지칭 조건: require_ref(있어야 함) · not_ref(같은 문장에 있으면 안 됨 — 분류 요소) */
    function refF(el, c) {
      if (!(el.require_ref && el.require_ref.length) && !(el.not_ref && el.not_ref.length)) return;
      var a0 = c.win[0], prev = sents[a0.i - 1], wt = c.win.map(function (x) { return x.t; }).join(' ');
      var scope = wt + (prev && prev.part === a0.part && prev.para === a0.para ? ' ' + prev.t : ''), R = refsIn(scope), need = el.require_ref || [];
      if (need.length) {
        var has = el.ref_all ? need.every(function (l) { return R[l]; }) : need.some(function (l) { return R[l]; });
        if (!has && el.ref_words) has = el.ref_words.some(function (w) { return scope.indexOf(w) >= 0; });
        if (!has) { c.rf = 0.5; c.rwhy = '제시문 ' + need.map(function (l) { return '(' + l + ')'; }).join(el.ref_all ? '·' : ' 또는 ') + '을(를) 밝혀 쓰지 않아 절반만 인정'; return; }
      }
      if (el.not_ref && el.not_ref.length) {
        var mix = c.win.concat(prev && prev.part === a0.part && prev.para === a0.para ? [prev] : []).some(function (x) { var Rx = refsIn(x.t); return need.some(function (l) { return Rx[l]; }) && el.not_ref.some(function (l) { return Rx[l]; }); });
        if (mix) { c.rf = 0.3; c.rwhy = '분류가 섞였어요 — ' + el.not_ref.map(function (l) { return '(' + l + ')'; }).join('') + '는 다른 관점이에요'; }
      }
    }

    /* --- 서술 요소 --- */
    (G.elements || []).forEach(function (el) {
      var r = { id: el.id, rub: el.rub, part: el.part || '', label: el.label, pts: +el.pts || 0, got: 0, st: 'miss', hint: el.hint || '', group: el.group || '' };
      var W = el.window || 2, cand = sents.filter(function (se) { return !el.part || !se.part || se.part === el.part; });
      var sets = [el.concepts || []].concat(el.alts || []), best = null;
      for (var i = 0; i < cand.length; i++) for (var w = 1; w <= W; w++) {
        var win = cand.slice(i, i + w); if (win.length < w) break;
        if (win[win.length - 1].i !== win[0].i + w - 1) break;
        var use = win.filter(function (x) { return el.frag ? !x.dense : !x.stuffed; });
        if (!use.length) continue;
        // 빈칸·조각 답도 핵심어만 늘어놓은 것(어절 수 < 개념 수×2)은 인정하지 않음
        if (el.frag && use.reduce(function (a, x) { return a + (x.nw || 0); }, 0) < (el.concepts || []).length * 2) continue;
        var vetoW = false, wc = [];
        sets.forEach(function (cs, si) {
          if (!cs.length) return;
          var pol = si === 0 ? el.pol : (el.alt_pol && el.alt_pol[si - 1]), sat = 0, flip = 0, hits = [], c0 = false;
          cs.forEach(function (syn, ci) {
            var p = pol ? pol[ci] : (el.neg ? 1 : 0), got = null, wrong = null;
            use.forEach(function (se) { if (got) return; findConcept(se, syn).forEach(function (h) { if (got) return; if (polOk(h, p, text, se.e)) got = h; else if (!wrong) wrong = h; }); });
            if (got) { sat++; hits.push(got); if (ci === 0) c0 = true; } else if (wrong) { flip++; hits.push(wrong); }
          });
          var n = cs.length, sc = 0, st;
          if (flip > 0 && pol) vetoW = true;          // 극성을 정해 둔 개념이 반대로 쓰였으면 이 문장(들)에서는 인정하지 않음
          if (sat === n) { sc = 1; st = 'ok'; }
          else if (flip > 0 && sat + flip === n) st = 'flip';
          else if (el.partial !== false && n >= 3 && sat >= n - 1 && c0) { sc = 0.5; st = 'part'; }
          else if (el.partial === true && n === 2 && sat === 1 && c0) { sc = 0.3; st = 'part'; }
          else st = sat ? 'weak' : 'miss';
          var c2 = { sc: sc, st: st, sat: sat, flip: flip, n: n, win: win, hits: hits, w: w, rf: 1, rwhy: '' };
          wc.push(c2);
        });
        wc.forEach(function (c2) {
          if (vetoW && c2.sc > 0) { c2.sc = 0; c2.st = 'flip'; }
          if (c2.sc > 0) refF(el, c2);
          var rank = function (x) { return x.sc * x.rf * 10 + (x.st === 'flip' ? 0.5 : 0) + x.sat / (x.n + 1) - x.w * 0.01; };
          if (!best || rank(c2) > rank(best)) best = c2;
        });
      }
      if (best && best.sc > 0) {
        var f = best.sc * best.rf, why = best.rwhy ? [best.rwhy] : [];
        if (best.rf < 1) r.noref = 1;
        var cw = 0, cl = 0; best.win.forEach(function (x) { cl += x.t.length; cw += x.copy * x.t.length; });
        if (cl && cw / cl >= 0.75) { f *= 0.5; why.push('제시문 문장을 거의 그대로 옮겨 절반만 인정'); r.copied = 1; }
        if (best.st === 'part') why.unshift('핵심 내용 일부만 있어 부분 인정');
        r.got = Math.round(r.pts * f * 10) / 10; r.st = best.st === 'ok' && f < 1 ? 'part' : best.st; r.why = why.join(' · ');
        r.s = best.win[0].s; r.e = best.win[best.win.length - 1].e; r.sent = best.win[0].i; r.hits = best.hits.map(function (h) { return [h.a, h.b]; });
      } else if (best && best.st === 'flip') {
        r.st = 'flip'; r.s = best.win[0].s; r.e = best.win[best.win.length - 1].e; r.sent = best.win[0].i; r.why = '내용이 반대로(부정 표현으로) 쓰였어요'; r.hits = best.hits.map(function (h) { return [h.a, h.b]; });
      } else r.why = '이 요소가 없어요';
      out.els.push(r);
    });

    /* --- 단답 --- */
    if (G.answers && G.answers.length) { var ss = SS; G.answers.forEach(function (a, i) { out.answers.push(gradeShort(text, a, ss[i])); }); }

    /* --- 자주 하는 실수 --- */
    (G.traps || []).forEach(function (tp) {
      for (var i = 0; i < sents.length; i++) {
        var se = sents[i]; if (tp.part && se.part && se.part !== tp.part) continue;
        var ok = (tp.concepts || []).every(function (syn) { return findConcept(se, syn).length > 0; });
        if (ok && (tp.refs || tp.not_refs)) { var R = refsIn(se.t); ok = (tp.refs || []).every(function (l) { return R[l]; }) && !(tp.not_refs || []).some(function (l) { return R[l]; }); }
        if (ok) { out.deduct.push({ kind: 'trap', pts: +tp.pts || 0, why: tp.msg || tp.label, s: se.s, e: se.e }); break; }
      }
    });

    /* --- 형식 --- */
    var fpts = +form.pts || 0, fded = 0, extra = 0;
    function ded(kind, pts, why, inForm, s, e) { pts = Math.round(pts * 10) / 10; if (pts <= 0) return; out.deduct.push({ kind: kind, pts: pts, why: why, form: !!inForm, s: s, e: e }); if (inForm) fded += pts; else extra += pts; }
    function elSumNow() { return out.els.concat(out.answers).reduce(function (a, r) { return a + r.got; }, 0); }
    var lens = [];
    if (P.length > 1 && sp.mode !== 'none') P.forEach(function (p) { var sg = segById[p.id]; lens.push({ id: p.id, len: sg && !sg.empty ? segLen(text, sg) : 0, min: p.min, max: p.max, found: !!(sg && (sg.found || sg.guess)), s: sg ? sg.s : -1, e: sg ? sg.e : -1 }); });
    else {
      var mn = form.limit_min, mx = form.limit_max;
      if (P.length > 1) { mn = P.reduce(function (s, p) { return s + (p.min || 0); }, 0) || mn; mx = P.reduce(function (s, p) { return s + (p.max || 0); }, 0) || mx; }
      lens.push({ id: P.length > 1 ? '전체' : '', len: text.replace(/\n/g, '').trim().length, min: mn, max: mx, found: true, s: 0, e: text.length });
    }
    out.parts = lens;
    var us = form.under_step == null ? 2 : form.under_step, os = form.over_step == null ? 2 : form.over_step;
    lens.forEach(function (l) {
      var nm = l.id && l.id !== '전체' ? '[' + l.id + '] ' : '';
      if (l.min && l.len < l.min) {
        var r = (l.min - l.len) / l.min;
        ded('under', Math.min(Math.ceil(r * 10 - 1e-9) * us, fpts || 99), nm + '분량 미달 (' + l.len + '자 · 최소 ' + l.min + '자)', true, l.s, l.e);
        if (r > 0.5) ded('under2', Math.round(Math.min(total * 0.1 * Math.min(1, r), elSumNow() * 0.3)), nm + '분량이 기준의 절반에 못 미쳐요 — 실제로는 크게 감점될 수 있어요', false, l.s, l.e);
        l.st = 'under';
      } else if (l.max && l.len > l.max) {
        var r2 = (l.len - l.max) / l.max;
        ded('over', Math.min(Math.ceil(r2 * 10 - 1e-9) * os, fpts || 99), nm + '분량 초과 (' + l.len + '자 · 최대 ' + l.max + '자)', true, l.s, l.e);
        if (r2 > 0.3) ded('over2', Math.round(total * 0.05), nm + '분량을 크게 넘었어요 — 넘친 부분은 읽지 않는 대학도 있어요', false, l.s, l.e);
        l.st = 'over';
      } else l.st = (l.min || l.max) ? 'ok' : '';
    });
    if (P.length > 1 && form.need_markers !== false && sp.mode !== 'all') ded('marker', 1, '문항 번호([' + P.map(function (p) { return p.id; }).join('], [') + '])를 붙여 나눠 쓰지 않았어요' + (sp.mode === 'none' ? ' — 문항별 분량을 나눠 볼 수 없었어요' : ''), true);
    var LS = form.long_sent || 130, longs = sents.filter(function (se) { return se.t.length > LS; });
    if (longs.length) ded('long', Math.min(3, longs.length), '너무 긴 문장 ' + longs.length + '개(' + LS + '자 넘음) — 두 문장으로 나누면 논리가 분명해져요', true, longs[0].s, longs[0].e);
    var rp = repeats(text).slice(0, 3);
    if (rp.length) ded('rep', Math.min(2, rp.length), '같은 표현 반복: ' + rp.map(function (x) { return '\'' + x.w + '\' ' + x.n + '번'; }).join(', '), true);
    var paras = {}; sents.forEach(function (se) { paras[se.part + ':' + se.para] = 1; }); out.paras = Object.keys(paras).length;
    var tg = lens.reduce(function (s, l) { return s + (l.max || 0); }, 0);
    if (tg >= 700 && out.paras < 2 && sents.length > 5) ded('para', 1, '문단을 나누지 않았어요 — 생각 단위로 문단을 나누세요', true);
    if (form.need_conclusion && !/(따라서|그러므로|결국|이처럼|요컨대|결론적으로|이상에서|이와\s*같이)/.test(text)) ded('concl', 1, '마무리(결론) 문장이 보이지 않아요', true);
    (form.count || []).forEach(function (c) {
      var have;
      if (c.group) have = out.els.filter(function (r) { return r.group === c.group && r.got > 0; }).length;
      else { var sg = c.part && segById[c.part]; have = enumCount(sg && !sg.empty ? text.slice(sg.cs, sg.e) : text); }
      if (have < c.n) ded('count', c.pts || 2, (c.part ? '[' + c.part + '] ' : '') + (c.label || '조건') + ' ' + c.n + '가지를 요구하는데 ' + have + '가지만 보여요', !!c.form);
    });
    if (pass && cp.ratio > 0.2) {
      if (cp.ratio > 0.35) ded('copy', Math.min(Math.round(total * 0.3), Math.round((cp.ratio - 0.2) * total * 0.6)), '제시문을 그대로 옮긴 부분이 ' + Math.round(cp.ratio * 100) + '%예요 — 자기 말로 요약해야 해요', false);
      else out.notes.push({ kind: 'copy', text: '제시문과 똑같은 표현이 ' + Math.round(cp.ratio * 100) + '% 있어요. 핵심은 자기 말로 바꿔 쓰는 게 좋아요.' });
    }

    /* --- 점수 모으기 --- */
    var rub = G.rubric || [], items = rub.map(function (x, i) { return { i: i, name: x.name, max: +x.max || 0, got: 0, form: x.kind === 'form' || i === form.rub, els: [], est: false }; });
    var elSum = 0, elMax = 0;
    out.els.concat(out.answers).forEach(function (r) { elMax += r.pts; elSum += r.got; if (items[r.rub]) items[r.rub].els.push(r.id); });
    var stuffF = 1;
    if (out.stuff.flag && (G.elements || []).length) { stuffF = 0.25; out.deduct.push({ kind: 'stuff', pts: Math.round(elSum * 0.75 * 10) / 10, why: '문장으로 쓰지 않고 핵심어만 늘어놓았어요 — 내용 점수를 대부분 인정하지 않았어요' }); }
    var content = 0;
    out.els.forEach(function (r) { content += r.got * stuffF; if (items[r.rub]) items[r.rub].got += r.got * stuffF; });
    out.answers.forEach(function (r) { content += r.got; if (items[r.rub]) items[r.rub].got += r.got; });
    var fgot = Math.max(0, fpts - fded), cr = elMax ? content / elMax : 1;
    if (fpts && cr < 0.5) { var nf = Math.round(fgot * (cr / 0.5) * 10) / 10; if (nf < fgot) out.deduct.push({ kind: 'thin', pts: Math.round((fgot - nf) * 10) / 10, why: '내용이 부족해 논리·표현 점수도 함께 낮아졌어요', form: true }); fgot = nf; }
    if (out.stuff.flag) fgot = 0;
    if (items[form.rub]) items[form.rub].got = fgot;
    // 수준별 예시 답안과의 겹침
    var levels = (G.levels || []).filter(function (l) { return l && l.text; }), lv = null;
    if (levels.length) {
      var sims = tfidfSims(text, levels.map(function (l) { return l.text; }), pass ? [pass] : null), bi = 0;
      sims.forEach(function (s, i) { if (s > sims[bi]) bi = i; });
      var ws = sims.map(function (s) { return Math.exp(s * 14); }), sw = ws.reduce(function (a, b) { return a + b; }, 0), Ls = 0;
      levels.forEach(function (l, i) { Ls += l.score * ws[i] / sw; });
      lv = { lv: levels[bi].lv, score: levels[bi].score, sim: Math.round(sims[bi] * 1000) / 1000, sims: sims.map(function (s) { return Math.round(s * 1000) / 1000; }), est: Math.round(Ls), off: sims[bi] < (G.off_sim || 0.1) };
    }
    out.level = lv;
    // 규칙 요소가 없는 항목은 수준 비교로 추정
    items.forEach(function (it) { if (it.form || it.els.length) return; it.est = true; it.got = lv ? it.max * Math.min(1, lv.est / total) * stuffF : 0; });
    // 보정: 규칙 요소를 다 갖춰도 실제 채점은 표현·논리 완성도에서 조금 깎이는 게 보통이라 서술 항목은 0.95배 (단답 정답은 그대로)
    var CAL = G.cal == null ? 0.95 : +G.cal;
    items.forEach(function (it) { var ans = out.answers.some(function (a) { return a.rub === it.i; }); if (!ans) it.got = it.got * CAL; it.got = Math.round(Math.min(it.max, it.got) * 10) / 10; });
    var base = items.length ? items.reduce(function (s, it) { return s + it.got; }, 0) : content + fgot;
    var pen = extra + out.deduct.filter(function (d) { return d.kind === 'trap'; }).reduce(function (s, d) { return s + d.pts; }, 0);
    var C = Math.max(0, Math.min(total, base - pen));
    // 점수 범위: 요소 점수가 기본, 수준 비교와 감점으로 좁히기
    var u = !(G.elements || []).length ? 0 : total * (G.src === 'hand' ? 0.05 : 0.06), lo = C - u, hi = C + u, estShare = items.filter(function (it) { return it.est; }).reduce(function (s, it) { return s + it.max; }, 0) / total;
    if (lv && !out.stuff.flag) {
      var d = (lv.est - pen) - C, k = 0.35 + 0.4 * estShare;
      if (Math.abs(d) > total * 0.04) { if (d > 0) hi = C + u + d * k; else lo = C - u + d * k; }
      var sc = levels.map(function (l) { return l.score; }), mn = Math.min.apply(null, sc), mx = Math.max.apply(null, sc);
      if (lv.score === mn && C < mn) hi = Math.max(hi, mn + u * 0.4);
      if (lv.score === mx && lv.sim > 0.6 && C > mx) lo = Math.min(lo, mx - u * 0.6);
      if (lv.off && cr < 0.3) { lo = 0; out.notes.push({ kind: 'off', text: '문제에서 묻는 내용과 겹치는 말이 아주 적어요. 논제를 다시 읽어 보세요.' }); }
    }
    out.pt = Math.round(C); out.lo = Math.max(0, Math.floor(lo)); out.hi = Math.min(total, Math.ceil(hi));
    out.items = items; out.content = Math.round(content * 10) / 10; out.formGot = fgot;

    /* --- 답안 위 근거 표시 --- */
    out.els.forEach(function (r) { if (r.got > 0 || r.st === 'flip') out.marks.push({ s: r.s, e: r.e, kind: r.got > 0 ? (r.st === 'ok' ? 'ok' : 'part') : 'flip', el: r.id, rub: r.rub, label: r.label, pts: r.got, hits: r.hits }); });
    out.answers.forEach(function (r) { if (r.s >= 0) out.marks.push({ s: r.s, e: r.e, kind: r.got > 0 ? (r.st === 'ok' ? 'ok' : 'part') : 'wrong', el: r.id, rub: r.rub, label: r.label, pts: r.got }); });
    out.els.forEach(function (r) {
      if (r.got > 0 || r.st === 'flip') return;
      var ps = sents.filter(function (se) { return !r.part || !se.part || se.part === r.part; }), at = ps.length ? ps[ps.length - 1].e : text.length;
      out.notes.push({ kind: 'miss', at: at, el: r.id, rub: r.rub, part: r.part, text: r.label + ' 요소가 없어요', hint: r.hint });
    });
    out.marks.sort(function (a, b) { return a.s - b.s; });
    return out;
  }

  function diff(prev, cur) {
    if (!prev || !cur) return null;
    var pe = {}; (prev.els || []).forEach(function (r) { pe[r.id] = r.got; });
    var gained = [], lost = [];
    (cur.els || []).forEach(function (r) { var a = pe[r.id] || 0; if (r.got > a) gained.push(r.label); else if (r.got < a) lost.push(r.label); });
    return { d: cur.pt - prev.pt, gained: gained, lost: lost };
  }

  var API = { grade: grade, diff: diff, _: { splitParts: splitParts, sentences: sentences, negAfter: negAfter, copyCheck: copyCheck, tfidfSims: tfidfSims, refsIn: refsIn, enumCount: enumCount, proper: proper, normTerm: normTerm, repeats: repeats, setOf: setOf, numOf: numOf, findConcept: findConcept, shortSegs: shortSegs } };
  if (typeof module !== 'undefined' && module.exports) module.exports = API; else root.EssayGrade = API;
})(typeof window !== 'undefined' ? window : this);
