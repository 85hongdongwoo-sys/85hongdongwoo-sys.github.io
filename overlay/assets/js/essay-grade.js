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
    w = mnorm(S(w)).replace(/[\s'"‘’“”「」『』〈〉《》·・‧,]+/g, '');   // mnorm 이 영문을 소문자로 바꿈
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
        if (j < e0 && WS.test(t[j])) { var k = j; while (k < e0 && t[k] === ' ') k++; if (/[a-z]/.test(t[k] || '') && /[?!"”’']/.test(t.slice(i, j))) continue; }   // 영어: “Excuse me?” and … 처럼 소문자로 이어지면 같은 문장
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
    while (b < t.length && /[.?!]/.test(t[b]) && /["'”’」』]/.test(t[b + 1] || '')) b += 2;   // 따옴표 안 마침표(“보아라.”가 아니다)
    while (b < t.length && /["'”’」』]/.test(t[b])) b++;
    var e = b, words = 0, n = Math.min(t.length, lim == null ? t.length : lim);
    while (e < n) { var c = t[e]; if (/[,.;?!\n·]/.test(c)) break; if (WS.test(c)) { words++; if (words > 2) break; } e++; }
    var w = t.slice(b, e);
    if (w && !NOTNEG.test(w) && !DNEG.test(t.slice(b, Math.min(n, e + 8))) && NEG.test(w)) return true;
    if (strict) return false;   // '부정이 붙어야 인정'(-1) 개념은 바로 뒤 부정만 봄 — 절 끝 부정은 다른 말을 부정할 수 있음
    // 그 개념이 든 절의 끝 서술어(마지막 두 어절)가 부정이면 절 전체가 뒤집힌 것
    var c = b, ws = [], cur = '';
    // 괄호 속 낱말(…점(조각도의 안전한 사용, …)을 설명하지 않는다)은 괄호 밖 절의 서술어로 판단
    var op = t.lastIndexOf('(', b), cp0 = t.lastIndexOf(')', b - 1), cq = t.indexOf(')', b);
    if (op >= 0 && op > cp0 && b - op < 60 && cq > 0 && cq < n && cq - b < 60) c = cq + 1;
    while (c < n) {
      var ch = t[c];
      if (ch === '(' || ch === '（') { var cl = t.indexOf(ch === '(' ? ')' : '）', c); if (cl > c && cl < n && cl - c < 60 && t.slice(c, cl).indexOf('\n') < 0) { c = cl + 1; continue; } }   // 괄호 속 쉼표는 절을 끊지 않음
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
  // 수식·영문 정규화(원래 위치 지도 포함): 영문 소문자, −–—→-, ×→*, ≦≧→≤≥, 위첨자 묶음 ²·⁻¹·ⁿ → ^2·^-1·^n
  var SUP = { '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9', '⁻': '-', '⁺': '+', 'ⁿ': 'n' };
  function mnormMap(t) {
    var o = '', m = [];
    for (var i = 0; i < t.length; i++) {
      var c = t[i];
      if (SUP[c]) { o += '^'; m.push(i); while (i < t.length && SUP[t[i]]) { o += SUP[t[i]]; m.push(i); i++; } i--; continue; }
      if (c === '−' || c === '–' || c === '—') c = '-'; else if (c === '×') c = '*'; else if (c === '≦') c = '≤'; else if (c === '≧') c = '≥';
      else if (c >= 'A' && c <= 'Z') c = c.toLowerCase();
      o += c; m.push(i);
    }
    return { t: o, m: m };
  }
  function mnorm(t) { return mnormMap(t).t; }
  function prepSent(se) {
    if (!se.q) { var a = mnormMap(se.t), o = '', m = []; for (var i = 0; i < a.t.length; i++) { if (MPUNC.test(a.t[i])) continue; o += a.t[i]; m.push(a.m[i]); } se.q = o; se.qm = m; }
    return se;
  }
  /* ---------------- 영어 답안 (영어 임용 등): 소문자·간단한 어간(-s·-es·-ed·-ing·-ies·끝 e)·낱말 경계 ---------------- */
  var LATIN = /[A-Za-z]/g, HANG = /[가-힣]/g;
  function isEnText(t) { var a = (t.match(LATIN) || []).length, h = (t.match(HANG) || []).length; return a >= 6 && a > h * 2; }
  function undouble(w) { return /([b-df-hj-np-tv-z])\1$/.test(w) && !/(ll|ss|zz|ff)$/.test(w) ? w.slice(0, -1) : w; }
  function stemEn(w) {
    w = w.toLowerCase().replace(/[’']s?$/, '');
    if (w.length > 4 && /ies$/.test(w)) return w.slice(0, -3) + 'y';
    if (w.length > 4 && /sses$/.test(w)) w = w.slice(0, -2);
    else if (w.length > 5 && /ing$/.test(w)) w = undouble(w.slice(0, -3));
    else if (w.length > 4 && /ed$/.test(w)) w = undouble(w.slice(0, -2));
    else if (w.length > 4 && /es$/.test(w) && /(ch|sh|x|ss|zz)es$/.test(w)) w = w.slice(0, -2);
    else if (w.length > 3 && /s$/.test(w) && !/(ss|us|is)$/.test(w)) w = w.slice(0, -1);
    if (w.length > 3 && /e$/.test(w)) w = w.slice(0, -1);
    return w;
  }
  var ENW = /^[a-z][a-z’' \-]*$/i;
  function enTerm(w) { return w.length >= 2 && ENW.test(w) && /[a-z]/i.test(w); }
  function enToks(se) { if (!se.tk) { se.tk = []; var re = /[A-Za-z][A-Za-z’']*/g, m; while ((m = re.exec(se.t))) se.tk.push({ a: m.index, b: m.index + m[0].length, st: stemEn(m[0]) }); } return se.tk; }
  function tokEq(x, y) { return x === y || (y.length >= 4 && x.length <= y.length + 5 && x.indexOf(y) === 0); }
  var ENNEG = /(^|[^a-z])(not|never|no|cannot|neither|nor|without|hardly|n[’']t)([^a-z]|$)|n[’']t([^a-z]|$)/i, ENNOTNEG = /not\s+only|no\s+longer|not\s+just|no\s+matter|not\s+merely/i;
  // 영어 부정은 앞에 붙음: 같은 절(쉼표·but 앞까지)의 앞 다섯 낱말 안에 not·never·n't 가 있으면 뒤집힌 것
  function negBeforeEn(t, a, s0) {
    var w = t.slice(Math.max(s0 || 0, a - 70), a), k = Math.max(w.lastIndexOf(','), w.lastIndexOf(';'), w.lastIndexOf(':'));
    if (k >= 0) w = w.slice(k + 1);
    var mb = /.*\b(but|while|whereas|although|though|because|since|and)\b/i.exec(w); if (mb) w = w.slice(mb[0].length);
    w = w.split(/\s+/).filter(Boolean).slice(-5).join(' ');
    return ENNEG.test(w) && !ENNOTNEG.test(w);
  }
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
      if (enTerm(w)) { // 영어 낱말·구: 낱말 경계 + 어간 비교
        var tt = w.split(/[\s\-]+/).filter(Boolean).map(stemEn), tk = enToks(se);
        for (var ti = 0; ti + tt.length <= tk.length; ti++) {
          var okk = true; for (var tj = 0; tj < tt.length; tj++) if (!tokEq(tk[ti + tj].st, tt[tj])) { okk = false; break; }
          if (okk) hits.push({ a: se.s + tk[ti].a, b: se.s + tk[ti + tt.length - 1].b, w: w, en: 1 });
        }
        continue;
      }
      var nw = normTerm(w); if (nw.length < 2 && !/^\d$/.test(nw)) continue;
      var from = 0, x, pn = /^\d+([.\/]\d+)?$/.test(nw);
      while ((x = se.q.indexOf(nw, from)) >= 0) {
        from = x + 1;
        // 수만 있는 말(20, 26, 0.5)은 원래 글에서 앞뒤에 다른 숫자가 붙으면 다른 수(200, 260, 20,000)
        if (pn) { var oa = se.qm[x], ob = se.qm[x + nw.length - 1] + 1, pc = se.t[oa - 1] || '', nc = se.t[ob] || '';
          if (/[\d.]/.test(pc) || /\d/.test(nc) || (/[.,]/.test(nc) && /\d/.test(se.t[ob + 1] || ''))) continue; }
        else if (/\d$/.test(nw) && /\d/.test(se.t[se.qm[x + nw.length - 1] + 1] || '')) continue;   // '|Im φ|=20' 은 '|Im φ|=200' 이 아님
        hits.push({ a: se.s + se.qm[x], b: se.s + se.qm[x + nw.length - 1] + 1, w: w });
      }
    }
    return hits;
  }
  function polOk(hit, pol, text, lim, s0) { if (!pol) return true; var ng = negAfter(text, hit.b, lim, pol < 0) || (hit.en ? negBeforeEn(text, hit.a, s0) : false); hit.neg = ng; return pol > 0 ? !ng : ng; }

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
  var ENFN = /^(the|a|an|of|to|in|on|at|for|with|by|from|that|this|these|those|it|its|he|she|they|we|you|his|her|their|our|as|and|or|which|who|whom|whose|so|because|than|into|about)$/i;
  var ENV = /^(is|are|was|were|be|been|being|am|has|have|had|do|does|did|can|could|will|would|shall|should|may|might|must|[a-z]{3,}ed|uses?|shows?|refers?|makes?|helps?|gives?|provides?|asks?|tells?|lets?|needs?|means?|indicates?|focus(es)?|allows?|wants?|says?|leads?|gets?|takes?|goes|comes?|adds?|plays?|reflects?|represents?|describes?|explains?|keeps?|requires?|involves?|suggests?|becomes?|seems?|appears?|includes?|contains?|occurs?|happens?|changes?|presents?|serves?)$/i;
  function properEn(se) {
    var w = se.t.split(/\s+/).map(function (x) { return x.replace(/^[^A-Za-z0-9]+|[^A-Za-z0-9]+$/g, ''); }).filter(Boolean), fn = 0, vb = 0;
    w.forEach(function (x) { if (ENFN.test(x)) fn++; if (ENV.test(x)) vb++; });
    se.nw = w.length; se.mid = fn; se.en = 1;
    var commas = (se.t.match(/,/g) || []).length;
    if (commas >= w.length / 2) return false;
    return (w.length >= 4 && vb >= 1 && fn >= 1) || (w.length >= 8 && fn >= 3 && /[.!?]["'”’)\]]*\s*$/.test(se.t));
  }
  // 쉼표로 짧은 말만 늘어놓았거나(허 생원, 한 인물, 여자, …) 서술어 없이 명사만 이어 쓴 줄 — 임용 채점(tight)에서만 씀
  var KCONN = /(고|며|면서|지만|는데|으나|므로|어서|아서|여서|도록|으로써|려고|니까|듯이|다가)$/;
  function listy(t) {
    var segs = t.split(/[,，、]/).map(function (x) { return x.trim(); }).filter(Boolean);
    if (segs.length >= 3 && segs.filter(function (x) { return x.split(/\s+/).length <= 2; }).length >= segs.length * 0.75 && (segs.length >= 4 || !ENDP.test(t.replace(/\s+$/, '')))) return true;
    if (ENDP.test(t.replace(/\s+$/, '')) || ENDP.test(t.replace(/\s*\([^()]*\)\s*([.?!]?)\s*$/, '$1'))) return false;
    var w = eoj(t), c = 0; for (var i = 0; i < w.length - 1; i++) if (KCONN.test(w[i])) c++;
    return w.length >= 4 && c === 0;
  }
  // 수식 줄(풀이): =·⇒·부등호가 있고 한글이 적은 줄은 문장 꼴을 따지지 않음
  function mathyLoose(t) { // 수학 문항: 한글 풀이가 섞인 식 줄도 인정, 수·말만 늘어놓은 줄은 빼고
    if (!/[=⇒⇔→<>≤≥≠∈⊂∫Σ]/.test(t)) return false;
    var h = (t.match(HANG) || []).length, all = t.replace(/\s/g, '').length || 1; if (h / all >= 0.6 || all < 5) return false;
    var d = 0, sg = [''], i; for (i = 0; i < t.length; i++) { var c = t[i]; if ('([{'.indexOf(c) >= 0) d++; else if (')]}'.indexOf(c) >= 0) d--; if (c === ',' && d <= 0) sg.push(''); else sg[sg.length - 1] += c; }
    var OP = /[=<>≤≥→⇒⇔≠∈]/, bs = sg.filter(function (x) { return !OP.test(x); }).length, os = sg.length - bs;
    if (sg.length >= 4 && bs >= 3 && bs >= os) return false;
    var tk = t.split(/\s+/), nb = tk.filter(function (x) { return /^-?\d+(\.\d+)?[,.]?$/.test(x); }).length, no = tk.filter(function (x) { return OP.test(x); }).length;
    return !(nb >= 3 && nb >= no);
  }
  function mathy(t) {
    var t2 = t.replace(/^[^:：=]{1,24}[:：]\s*/, ''), h = (t2.match(HANG) || []).length, all = t2.replace(/\s/g, '').length || 1;   // '유수: 6w⁸/(6w⁵)=w³' — 이름표 뒤만 봄
    if (!(/[=⇒→<>≤≥≠∈⊂∫Σ]/.test(t) && h / all < 0.35 && all >= 6)) return false;
    var d = 0, sg = [''], i; for (i = 0; i < t.length; i++) { var c = t[i]; if ('([{'.indexOf(c) >= 0) d++; else if (')]}'.indexOf(c) >= 0) d--; if (c === ',' && d <= 0) sg.push(''); else sg[sg.length - 1] += c; }
    if (sg.length >= 4 && sg.filter(function (x) { return !/[=<>≤≥→⇒≠∈]/.test(x); }).length >= 3) return false;   // 수·말을 쉼표로 늘어놓은 줄
    var bare = t.split(/\s+/).filter(function (x) { return /^(-?\d+([.,]\d+)?|[가-힣]+|[A-Za-z]+)[.,]?$/.test(x); }).length;
    return bare <= 3;                                                                          // 수·낱말만 띄어 늘어놓은 줄
  }
  var EN_ON = false;   // 영어 문장 꼴 검사는 임용(tight)·영어 문항에서만 (대학 논술의 수식 줄이 영어로 보이는 것을 막음)
  function proper(se) {
    if (EN_ON && isEnText(se.t)) return properEn(se);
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
  var ENSTOP = 'which there their these those would could should about because student students learner learners teacher teachers using other where while being'.split(' ').reduce(function (o, k) { o[k] = 1; return o; }, {});
  function repeats(t) {
    var w = eoj(t), c = {}, tri = {}, out = [];
    w.forEach(function (x) { if (/^[(\[]?[가-하][)\]]/.test(x)) return; if (/^[A-Za-z’']+$/.test(x)) { x = x.toLowerCase(); if (x.length <= 4 || ENSTOP[x]) return; } var k = x.replace(/(은|는|이|가|을|를|의|에|에서|으로|로|와|과|도|만|이다|하다|한다|에게|이라는|라는)$/, ''); if (k.length < 2 || STOP[x] || STOP[k]) return; c[k] = (c[k] || 0) + 1; });
    if (!isEnText(t)) for (var i = 0; i + 3 <= w.length; i++) { var k3 = w.slice(i, i + 3).join(' '); tri[k3] = (tri[k3] || 0) + 1; }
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

  var LABL = /^\s*(?:[㉠-㉭①-⑳ⓐ-ⓩ⑴-⑽]|[(\[]\s*[가-하a-zA-Z0-9]{1,2}\s*[)\]]|[가-하a-zA-Z0-9]{1,2}\s*[).]|[^\s:：]{1,14}\s*[:：])/;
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
    EN_ON = !!(G.tight || G.lang === 'en');
    sents.forEach(function (se, i) { se.i = i; se.ok = proper(se);
      if (G.tight && !se.ok && /\)\s*[.?!]?\s*$/.test(se.t)) { var t3 = se.t.replace(/\s*\([^()]*\)\s*([.?!]?)\s*$/, '$1'); if (t3 !== se.t && ENDP.test(t3.replace(/\s+$/, ''))) se.ok = true; }   /* 끝 괄호 풀이: …결합한 것이다(므슥+에). */ if (G.tight && se.ok && !se.en && listy(se.t)) se.ok = false; if (G.tight && !se.ok && (G.math ? mathyLoose(se.t) : mathy(se.t))) { se.ok = true; se.fm = 1; } });
    out.sents = sents;
    // 베끼기
    var pass = G.no_copy ? '' : S(G.passages || opt.passages || ''), cp = copyCheck(text, pass, 8);
    out.copy = { ratio: Math.round(cp.ratio * 1000) / 1000, spans: cp.spans };
    sents.forEach(function (se) { se.copy = pass ? covOf(cp, se.s, se.e) : 0; });
    // 핵심어 밀도(핵심어만 늘어놓은 문장 감지)
    var allTerms = [], enTerms = [];
    (G.elements || []).forEach(function (el) { [el.concepts || []].concat(el.alts || []).forEach(function (cs) { cs.forEach(function (c) { c.forEach(function (w) { if (w && w[0] !== '~' && w[0] !== '=') { if (enTerm(w)) { w.split(/[\s\-]+/).forEach(function (x) { if (x.length >= 3) enTerms.push(stemEn(x)); }); return; } var q = normTerm(w); if (q.length >= 2) allTerms.push(q); } }); }); }); });
    sents.forEach(function (se) {
      var w = eoj(se.t), h = 0;
      w.forEach(function (x) {
        if (/^[A-Za-z][A-Za-z’']*$/.test(x)) { var st = stemEn(x); for (var j = 0; j < enTerms.length; j++) if (tokEq(st, enTerms[j])) { h++; return; } return; }
        x = x.toLowerCase(); for (var i = 0; i < allTerms.length; i++) if (x.indexOf(allTerms[i]) >= 0) { h++; break; } });
      se.dens = w.length ? h / w.length : 0;
      if (G.tight && w.length >= 3) { // 개념어가 차지한 글자 비율(여러 낱말로 된 개념어도 셈)
        var cov = new Uint8Array(se.t.length), nc = 0, all = 0;
        (G.elements || []).forEach(function (el) { [el.concepts || []].concat(el.alts || []).forEach(function (cs) { cs.forEach(function (syn) { findConcept(se, syn).forEach(function (hh) { for (var k = hh.a - se.s; k < hh.b - se.s; k++) if (k >= 0 && k < cov.length) cov[k] = 1; }); }); }); });
        for (var k2 = 0; k2 < se.t.length; k2++) { if (/[\s,.;:·]/.test(se.t[k2])) continue; all++; if (cov[k2]) nc++; }
        se.dens = Math.max(se.dens, all ? nc / all : 0);
      }
      se.dense = (w.length >= 3 && se.dens >= 0.9) || (w.length >= 6 && se.dens >= 0.8 && (se.mid || 0) < Math.max(2, w.length * 0.2));
      se.stuffed = !se.ok || se.dense;
    });
    // 단답 칸(정답·빈칸 채우기)에 쓴 글은 문장이 아니어도 핵심어 나열로 보지 않음
    var SS = (G.answers && G.answers.length) ? shortSegs(text, G.answers) : [];
    sents.forEach(function (se) { if (SS.some(function (g) { return g && se.s >= g.s && se.e <= g.e; })) se.inAns = 1; });
    // 임용 서술형: '㉠ 영남화파', 'Hedge: …' 처럼 기호·이름표가 붙은 짧은 답 줄은 문장이 아니어도 핵심어 나열로 보지 않음
    if (G.lab_ok) sents.forEach(function (se) { if (!se.dense && se.t.length <= 48 && LABL.test(se.t)) se.inAns = 1; });
    var tch = text.replace(/\s/g, '').length || 1, okc = 0;
    sents.forEach(function (se) { if (!se.stuffed || se.inAns) okc += se.t.replace(/\s/g, '').length; });
    out.stuff = { ratio: Math.round((1 - okc / tch) * 100) / 100, flag: (1 - okc / tch) > 0.5 && tch > (G.tight ? 8 : 20) && !(G.answers && G.answers.length && !(G.elements || []).length) };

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
    // 빈 줄로 나뉜 덩어리 번호(교육학 논술: 핵심 개념을 밝힌 덩어리 안에서 설명 요소를 찾음)
    if (G.tight) { var bl = 0, bre = /\n[ \t]*\n/g, bm, bnds = []; while ((bm = bre.exec(text))) bnds.push(bm.index); sents.forEach(function (se) { while (bl < bnds.length && bnds[bl] < se.s) bl++; se.blk = bl; }); }
    var elById = {};
    (G.elements || []).forEach(function (el) {
      var r = { id: el.id, rub: el.rub, part: el.part || '', label: el.label, pts: +el.pts || 0, got: 0, st: 'miss', hint: el.hint || '', group: el.group || '' };
      var W = el.window || 2, cand = sents.filter(function (se) { return !el.part || !se.part || se.part === el.part; });
      if (G.tight && el.req && elById[el.req] && elById[el.req].blks) { var AB = elById[el.req].blks; cand = cand.filter(function (se) { return AB[se.blk] || AB[se.blk - 1]; }); }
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
            use.forEach(function (se) { if (got && !G.tight) return; findConcept(se, syn).forEach(function (h) { if (got && (!G.tight || wrong)) return; if (polOk(h, p, text, se.e, se.s)) { if (!got) got = h; } else if (!wrong) wrong = h; }); });
            if (G.tight && got && wrong && p) { got = null; }   // 임용: 같은 묶음 안에서 뜻이 뒤집힌 말이 함께 있으면 그 묶음은 인정하지 않음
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
      if (G.tight && r.got > 0) { var B = {}; sents.forEach(function (se) { if (findConcept(se, (el.concepts || [])[0] || []).some(function (h) { return polOk(h, (el.pol || [])[0], text, se.e, se.s); })) B[se.blk] = 1; }); r.blks = B; }
      elById[el.id] = r;
      out.els.push(r);
    });

    // 핵심 개념을 먼저 밝혀야 인정하는 요소(req): 교육학 논술의 '명칭 → 설명' 같은 항목
    out.els.forEach(function (r, i) { var el = G.elements[i], q = el && el.req; if (!q || !(r.got > 0)) return; var a = out.els.filter(function (x) { return x.id === q; })[0];
      if (a && !(a.got > 0)) { r.got = 0; r.st = 'miss'; r.gated = 1; r.why = '핵심 개념(' + (a.label.split(' — ').pop()) + ')을 밝히지 않아 인정하지 않았어요'; } });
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
    var fpts2 = +form.pts2 || 0, fded2 = 0;
    function ded(kind, pts, why, inForm, s, e) {
      pts = Math.round(pts * 10) / 10; if (pts <= 0) return;
      if (inForm === 2) { if (!fpts2) return; pts = Math.min(pts, fpts2 - fded2); if (pts <= 0) return; out.deduct.push({ kind: kind, pts: pts, why: why, form: true, form2: true, s: s, e: e }); fded2 += pts; return; }
      if (inForm && form.only_scored && !fpts) return;   // 형식 배점이 없는 문항은 형식 감점을 보이지 않음
      out.deduct.push({ kind: kind, pts: pts, why: why, form: !!inForm, s: s, e: e }); if (inForm) fded += pts; else extra += pts;
    }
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
    var LS = form.long_sent || (isEnText(text) ? 300 : 130), longs = sents.filter(function (se) { return se.t.length > LS; });
    if (longs.length) ded('long', Math.min(3, longs.length), '너무 긴 문장 ' + longs.length + '개(' + LS + '자 넘음) — 두 문장으로 나누면 논리가 분명해져요', true, longs[0].s, longs[0].e);
    var rp = repeats(text).slice(0, 3);
    if (rp.length) ded('rep', Math.min(2, rp.length), '같은 표현 반복: ' + rp.map(function (x) { return '\'' + x.w + '\' ' + x.n + '번'; }).join(', '), true);
    var paras = {}; sents.forEach(function (se) { paras[se.part + ':' + se.para] = 1; }); out.paras = Object.keys(paras).length;
    var tg = lens.reduce(function (s, l) { return s + (l.max || 0); }, 0);
    if (tg >= 700 && out.paras < 2 && sents.length > 5) ded('para', 1, '문단을 나누지 않았어요 — 생각 단위로 문단을 나누세요', true);
    if (form.struct) {
      var FS = form.struct, PR = [], cur = '';
      text.split(/\n/).forEach(function (ln) { if (ln.trim()) cur += ln + '\n'; else if (cur) { PR.push(cur); cur = ''; } }); if (cur) PR.push(cur);
      if (PR.length < 3) { var L2 = text.split(/\n/).filter(function (x) { return x.trim(); }); if (L2.length >= 3) PR = L2; }
      var pl = function (x) { return x.replace(/\s/g, '').length; }, body = PR.filter(function (x) { return pl(x) > 25; });
      var topic = (FS.topic || []).filter(Boolean), hasT = function (x) { var q = squeeze(mnorm(x), MPUNC).t; return !topic.length || topic.some(function (w) { return q.indexOf(normTerm(w)) >= 0; }); };
      var intro = PR[0] || '', last = PR[PR.length - 1] || '';
      if (body.length < 3) ded('struct', FS.para || 5, '서론·본론·결론으로 문단을 나누지 않았어요 — 문단을 나눠 논리 흐름을 보여 주세요', 2);
      if (!/서론|^\s*\[?\s*(Ⅰ|I|1)[.\]\s]/.test(intro) && (!hasT(intro) || pl(intro) < 25 || pl(intro) > pl(text) * 0.4)) ded('struct', FS.intro || 4, '서론이 보이지 않아요 — 첫 문단에서 논제(' + (topic[0] || '주제') + ')를 꺼내 쓰세요', 2);
      if (PR.length < 2 || !(/결론|따라서|그러므로|결국|이처럼|요컨대|종합하면|정리하면|이상에서|이와\s*같이/.test(last))) ded('struct', FS.concl || 4, '결론(마무리) 문단이 보이지 않아요 — 논의를 정리하며 끝내세요', 2);
      if (topic.length && !hasT(text)) ded('struct', FS.topic_pts || 3, '논제와 연결하는 말(' + topic.slice(0, 2).join('·') + ')이 보이지 않아요', 2);
    }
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
    var rub = G.rubric || [], items = rub.map(function (x, i) { return { i: i, name: x.name, max: +x.max || 0, got: 0, form: x.kind === 'form' || i === form.rub || (fpts2 > 0 && i === form.rub2), els: [], est: false }; });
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
    if (fpts2 && items[form.rub2]) { var f2 = Math.max(0, fpts2 - fded2); if (cr < 0.5) f2 = Math.round(f2 * (cr / 0.5) * 10) / 10; if (out.stuff.flag) f2 = 0; items[form.rub2].got = f2; items[form.rub2].form = true; }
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
    items.forEach(function (it) { if (it.form || it.els.length) return; it.est = true; it.got = lv ? it.max * Math.min(1, lv.est / total) * stuffF : 0; if (G.tight) it.got = it.max * (0.5 * cr + 0.5 * (lv ? Math.min(1, lv.est / total) : cr)) * stuffF; });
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

  /* ---------------- 기입형(빈칸) 채점: 정답·인정 표현, 영어 어간, 수식 값 비교 ---------------- */
  var SUPP = { '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9', '⁻': '-', '⁺': '+', 'ⁿ': 'n' };
  function mathPrep(t) {
    t = S(t).toLowerCase().replace(/\s+/g, '').replace(/루트|sqrt/g, '√').replace(/파이|pi/g, 'π').replace(/[÷]/g, '/').replace(/[·×∙⋅]/g, '*').replace(/[−–—]/g, '-').replace(/[{]/g, '(').replace(/[}]/g, ')').replace(/¼/g, '(1/4)').replace(/½/g, '(1/2)').replace(/¾/g, '(3/4)');
    var o = ''; for (var i = 0; i < t.length; i++) { if (SUPP[t[i]]) { var r = ''; while (i < t.length && SUPP[t[i]]) { r += SUPP[t[i]]; i++; } i--; o += '^(' + r + ')'; } else o += t[i]; }
    return o;
  }
  function mathParse(src, env) { // 작은 수식 계산기(eval 없음): + - * / ^ √ π 괄호, 곱셈 기호 생략, 한 글자 변수
    var i = 0, t = src;
    function peek() { return t[i]; }
    function num() { var m = /^\d+(\.\d+)?|^\.\d+/.exec(t.slice(i)); if (!m) return null; i += m[0].length; return parseFloat(m[0]); }
    function prim() {
      var c = peek(); if (c == null) throw 0;
      if (c === '(') { i++; var v = expr(); if (peek() !== ')') throw 0; i++; return v; }
      if (c === '√') { i++; return Math.sqrt(pow()); }
      if (c === 'π') { i++; return Math.PI; }
      if (/[0-9.]/.test(c)) { var n = num(); if (n == null) throw 0; return n; }
      if (/[a-zα-ωλθ]/.test(c)) { i++; if (!(c in env)) env[c] = env.__v[Object.keys(env).length - 1] || 1.3; return env[c]; }
      throw 0;
    }
    function pow() { var b = prim(); if (peek() === '^') { i++; var e = unary(); return Math.pow(b, e); } return b; }
    function unary() { if (peek() === '-') { i++; return -unary(); } if (peek() === '+') { i++; return unary(); } return pow(); }
    function term() { var v = unary(); for (;;) { var c = peek(); if (c === '*') { i++; v *= unary(); } else if (c === '/') { i++; v /= unary(); } else if (c != null && /[0-9.(√πa-zα-ωλθ]/.test(c)) v *= pow(); else return v; } }
    function expr() { var v = term(); for (;;) { var c = peek(); if (c === '+') { i++; v += term(); } else if (c === '-') { i++; v -= term(); } else return v; } }
    var v = expr(); if (i !== t.length) throw 0; return v;
  }
  function splitTop(t) { var d = 0, o = [], cur = ''; for (var i = 0; i < t.length; i++) { var c = t[i]; if (c === '(') d++; else if (c === ')') d--; if (c === ',' && d === 0) { o.push(cur); cur = ''; } else cur += c; } o.push(cur); return o; }
  function mathVals(t, vals) {
    t = mathPrep(t).replace(/^[가-힣a-z]*[:=]/, '').replace(/[가-힣]+$/, '');
    if (!t || !/[0-9π√]/.test(t)) return null;
    var tup = /^\(.*\)$/.test(t) && splitTop(t.slice(1, -1)).length > 1 ? splitTop(t.slice(1, -1)) : splitTop(t);
    try { return tup.map(function (x) { var env = { __v: vals }; var v = mathParse(x, env); return isFinite(v) ? v : NaN; }); } catch (e) { return null; }
  }
  function mathEq(a, b) {
    var V = [[0.37, 1.91, 2.3], [1.13, -0.71, 0.53], [2.71, 0.29, -1.4]];
    for (var k = 0; k < V.length; k++) {
      var x = mathVals(a, V[k]), y = mathVals(b, V[k]);
      if (!x || !y || x.length !== y.length) return false;
      for (var j = 0; j < x.length; j++) if (!(Math.abs(x[j] - y[j]) <= 1e-9 * Math.max(1, Math.abs(y[j])))) return false;
    }
    return true;
  }
  function stripPar(t) { return nkey(S(t).replace(/\([^)]*\)/g, '')); }
  function enStems(t) { return (S(t).match(/[A-Za-z][A-Za-z’']*/g) || []).map(stemEn).join(' '); }
  function blankMatch(v0, keys) {
    var v = S(v0).trim(), n = nkey(v), n2 = stripPar(v);
    if (!n) return { st: 'em' };
    var KS = (keys || []).map(function (k) { return { k: k, t: nkey(k), t2: stripPar(k) }; }).filter(function (x) { return x.t; });
    for (var i = 0; i < KS.length; i++) { var K = KS[i]; if (n === K.t || n2 === K.t2 || n2 === K.t || n === K.t2) return { st: 'ok', key: K.k }; }
    // 뒤에 부정이 붙은 답
    for (i = 0; i < KS.length; i++) { var at = n.indexOf(KS[i].t); if (at >= 0 && /^(이|가|은|는)?(아니|아닌|틀|x$)/.test(n.slice(at + KS[i].t.length))) return { st: 'no', why: '정답 뒤에 부정(아니다)이 붙었어요' }; }
    // 여러 답을 함께 쓴 경우(쉼표·또는·/): 정답과 다른 말이 섞이면 인정하지 않음
    var keySep = KS.some(function (K) { return /[,/·]|또는/.test(K.k); });
    if (!keySep) { var pc = v.split(/\s*(?:,|\/|·|또는|\bor\b|및)\s*/i).filter(function (x) { return x.replace(/\s/g, '').length; }); if (pc.length >= 2 && !pc.every(function (x) { return blankMatch(x, keys).st === 'ok'; })) return { st: 'no', why: '여러 답을 함께 쓰면 인정하지 않아요' }; }
    for (i = 0; i < KS.length; i++) { var t = KS[i].t2 || KS[i].t; if (t.length >= 2 && (n2.indexOf(t) === 0 || n2.slice(-t.length) === t) && n2.length <= t.length + 3) return { st: 'ok', key: KS[i].k }; }
    // '정답은 ~이다'처럼 짧게 둘러 쓴 답(정답 밖 글자 6자 이하)
    for (i = 0; i < KS.length; i++) { t = KS[i].t; var ix = n.indexOf(t); if (ix < 0) continue; var pre = n.slice(0, ix), post = n.slice(ix + t.length);
      if (/^(정답은|정답|답은|답|빈칸은|빈칸에는|은|는)?$/.test(pre) && /^(이다|입니다|이에요|예요|임|다|이고|이며|이라고|라고|이|가|은|는|을|를|의|적|법|기법)?$/.test(post)) return { st: 'ok', key: KS[i].k }; }
    // 영어 어간(heuristics = heuristic, Depths = depth)
    var ve = /[A-Za-z]/.test(v) && !/[가-힣]/.test(v) ? enStems(v) : '';
    if (ve) for (i = 0; i < KS.length; i++) if (/[A-Za-z]/.test(KS[i].k) && enStems(KS[i].k) === ve) return { st: 'ok', key: KS[i].k };
    // 수식·수: 값이 같으면 인정 (√2/4 = 1/(2√2), 6x²-5x+1 = (2x-1)(3x-1))
    if (/[0-9π√]/.test(v)) for (i = 0; i < KS.length; i++) if (/[0-9π√]/.test(KS[i].k) && mathEq(v, KS[i].k)) return { st: 'ok', key: KS[i].k, math: 1 };
    return { st: 'no', why: '정답과 달라요' };
  }
  function gradeBlanks(vals, G) {
    G = G || {}; var total = +G.total || 100, A = G.answers || [], out = { total: total, els: [], answers: [], deduct: [], marks: [], notes: [], parts: [], items: [], blank: 1, ver: 1 };
    A.forEach(function (a, j) {
      var v = (vals || [])[j] || '', m = blankMatch(v, a.keys), r = { id: a.id, rub: a.rub, label: a.label, pts: +a.pts || 0, got: 0, st: m.st === 'ok' ? 'ok' : m.st === 'em' ? 'empty' : 'miss', key: (a.keys || [])[0] || '', val: S(v).trim().slice(0, 60) };
      if (m.st === 'ok') r.got = r.pts; else r.why = m.st === 'em' ? '답을 쓰지 않았어요' : m.why;
      if (m.math && nkey(v) !== nkey(m.key)) r.note = '값이 같은 식이라 인정';
      out.answers.push(r);
    });
    if (G.strict && out.answers.some(function (r) { return r.st !== 'ok'; }) && out.answers.some(function (r) { return r.got > 0; })) { out.answers.forEach(function (r) { r.got = 0; }); out.deduct.push({ kind: 'strict', pts: 0, why: '빈칸을 모두 맞혀야 점수를 주는 문항이에요' }); }
    var items = (G.rubric || []).map(function (x, i) { return { i: i, name: x.name, max: +x.max || 0, got: 0, form: false, els: [], est: false }; });
    out.answers.forEach(function (r) { if (items[r.rub]) { items[r.rub].got += r.got; items[r.rub].els.push(r.id); } });
    items.forEach(function (it) { it.got = Math.round(Math.min(it.max, it.got) * 10) / 10; });
    var C = out.answers.reduce(function (s, r) { return s + r.got; }, 0);
    out.items = items; out.pt = Math.round(Math.min(total, C)); out.lo = out.pt; out.hi = out.pt; out.content = C; out.sents = []; out.copy = { ratio: 0, spans: [] }; out.stuff = { ratio: 0, flag: false }; out.level = null;
    return out;
  }

  function diff(prev, cur) {
    if (!prev || !cur) return null;
    var pe = {}; (prev.els || []).forEach(function (r) { pe[r.id] = r.got; });
    var gained = [], lost = [];
    (cur.els || []).forEach(function (r) { var a = pe[r.id] || 0; if (r.got > a) gained.push(r.label); else if (r.got < a) lost.push(r.label); });
    return { d: cur.pt - prev.pt, gained: gained, lost: lost };
  }

  var API = { grade: grade, blanks: gradeBlanks, diff: diff, _: { blankMatch: blankMatch, mathEq: mathEq, stemEn: stemEn, isEnText: isEnText, negBeforeEn: negBeforeEn, splitParts: splitParts, sentences: sentences, negAfter: negAfter, copyCheck: copyCheck, tfidfSims: tfidfSims, refsIn: refsIn, enumCount: enumCount, proper: proper, normTerm: normTerm, repeats: repeats, setOf: setOf, numOf: numOf, findConcept: findConcept, shortSegs: shortSegs } };
  if (typeof module !== 'undefined' && module.exports) module.exports = API; else root.EssayGrade = API;
})(typeof window !== 'undefined' ? window : this);
