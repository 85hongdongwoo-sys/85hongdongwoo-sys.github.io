#!/usr/bin/env node
/* 교원임용 규칙 채점 백테스트 — 점수를 아는(만든) 답안 묶음으로 엔진 정확도 재기 (nonsul_grade_backtest.js 와 같은 방식)
   ※ 답안은 모두 예시 답안을 고쳐 만든 합성 답안이에요(실제 수험생 답안·공식 채점 결과 아님).
   서술형·논술(문항 100점으로 계산):
     model 예시 답안 그대로(기대 95) · syn 다른 말로 바꿔 쓰기(93) · drop1/drop2 요소 문장 1·2개 빼기(95% × 남은 항목 점수)
     neg 요소 문장을 부정으로 뒤집기 · stuff 핵심어만 나열(3) · copy 문제 글 베끼기(5) · off 같은 과목 다른 문항 답(3)
     under(논술) 앞 40%만 · nopara(논술) 문단 없이 한 덩어리
   기입형: clean 정답(100) · alt 다른 인정 표현·대소문자·띄어쓰기(100) · wordy "정답은 ~이다"(100) · math 값이 같은 다른 식(100)
     wrong1 첫 빈칸 틀림 · multi 첫 빈칸에 정답+다른 답 함께(첫 빈칸 0) · allwrong(0)
   before: 지금까지 답안 창이 쓰던 채점(기입 정답 목록 비교, 서술 핵심어 개수 범위)을 같은 답안에 적용한 결과
   사용: node build/exams/imyong_grade_backtest.js [--tag after] [--only id] [--worst] */
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const EG = require(path.join(ROOT, 'overlay/assets/js/essay-grade.js'));
const PUB = path.join(ROOT, 'overlay/ipsi/imyong/data'), GD = path.join(ROOT, 'overlay/ipsi/imyong/grade');
const args = process.argv.slice(2), TAG = args.includes('--tag') ? args[args.indexOf('--tag') + 1] : 'after', ONLY = args.includes('--only') ? args[args.indexOf('--only') + 1] : null;
const DUMP = args.includes('--dump') ? args.slice(args.indexOf('--dump') + 1, args.indexOf('--dump') + 4) : null;
const SUBJ = { kor: '국어', eng: '영어', math: '수학', art: '미술', edu: '교육학' };

/* ---------- 부정으로 뒤집기 ---------- */
const SB = 0xAC00;
const jong = ch => { const c = ch.charCodeAt(0) - SB; return c >= 0 && c < 11172 ? c % 28 : -1; };
const dropJong = ch => { const c = ch.charCodeAt(0) - SB; return String.fromCharCode(ch.charCodeAt(0) - (c % 28)); };
function negateKo(sent) {
  const m = /^(.*?)(\S+?)([.。!?”"’')]*)$/.exec(sent.trim()); if (!m) return null;
  let [, head, w, p] = m, nw = null;
  if (/있다$/.test(w)) nw = w.replace(/있다$/, '없다');
  else if (/이다$/.test(w) && w.length > 2) { const pre = w.slice(0, -2), j = jong(pre.slice(-1)); nw = pre + (j > 0 ? '이' : '가') + ' 아니다'; }
  else if (/(한|된)다$/.test(w)) nw = w.replace(/한다$/, '하지 않는다').replace(/된다$/, '되지 않는다');
  else if (/는다$/.test(w)) nw = w.replace(/는다$/, '지 않는다');
  else if (/었다$|았다$|였다$/.test(w)) nw = w.replace(/(하였|했)다$/, '하지 않았다').replace(/(되었|됐)다$/, '되지 않았다');
  else if (/다$/.test(w) && w.length >= 2) { const pre = w.slice(0, -1), last = pre.slice(-1); if (jong(last) === 4) nw = pre.slice(0, -1) + dropJong(last) + '지 않는다'; else if (/(하|롭|스럽|같|좋|많|적|크|작|높|낮|깊|넓|옳|쉽|어렵)$/.test(pre)) nw = pre + '지 않다'; }
  if (!nw || nw === w) return null;
  return head + nw + p;
}
function negateEn(sent) {
  const m = /\b(is|are|was|were|can|will|should|must|does|do|did|has|have|would|could)\b(?!\s+not)/i.exec(sent);
  if (!m) return null;
  return sent.slice(0, m.index + m[0].length) + ' not' + sent.slice(m.index + m[0].length);
}
/* ---------- 다른 말로 바꿔 쓰기 (채점 데이터의 동의어와 일부만 겹치게) ---------- */
const PARA_KO = [['따라서', '그러므로'], ['그러나', '하지만'], ['필요하다', '요구된다'], ['문제점', '한계'], ['해결하', '극복하'], ['방안', '대책'], ['강조한다', '역설한다'], ['원인', '요인'], ['차이점', '다른 점'], ['보여 준다', '드러낸다'], ['보여준다', '드러낸다'], ['의미한다', '뜻한다'], ['나타낸다', '드러낸다'], ['또한', '아울러'], ['예를 들어', '가령'], ['학생들', '학습자들'], ['사용하', '활용하'], ['이용하', '활용하'], ['방법이다', '방식이다'], ['때문이다', '까닭이다']];
const PARA_EN = [['because', 'since'], ['However', 'Nevertheless'], ['therefore', 'thus'], ['Therefore', 'Thus'], ['students', 'learners'], ['uses', 'employs'], ['shows', 'demonstrates'], ['helps', 'assists'], ['also ', 'additionally '], ['For example', 'For instance'], ['important', 'crucial'], ['mistakes', 'errors'], ['the teacher', 'the instructor'], ['In addition', 'Moreover'], ['so that', 'in order that']];
const para = (t, en) => { let o = t; (en ? PARA_EN : PARA_KO).forEach(([a, b]) => { o = o.split(a).join(b); }); return o; };

/* ---------- 예전 채점(답안 창 v1) ---------- */
function oldNorm(s) { return String(s || '').toLowerCase().normalize('NFC').replace(/[−–—]/g, '-').replace(/＋/g, '+').replace(/(^|[^a-z0-9])[-](?=[a-z])/g, '$1−').replace(/[\s·ㆍ,.\-_'"‘’“”「」『』<>〈〉《》\[\]{}():;!?~/]/g, ''); }
function oldStrip(s) { return oldNorm(String(s || '').replace(/\([^)]*\)/g, '')); }
function oldBlank(v, acc) { const n = oldNorm(v), n2 = oldStrip(v); if (!n) return 'em'; for (const a of acc) { const t = oldNorm(a), t2 = oldStrip(a); if (!t) continue; if (n === t || n2 === t2 || n2 === t || n === t2) return 'ok'; } for (const a of acc) { const t = oldStrip(a); if (t.length >= 2 && (n2.indexOf(t) === 0 || n2.slice(-t.length) === t) && n2.length <= t.length + 3) return 'ok'; } return 'no'; }
const r5 = x => Math.round(x * 2) / 2;
function oldEssay(it, txt) { let lo = 0, hi = 0; const len = txt.replace(/\s/g, '').length; (it.parts || []).forEach(p => { const g = p.kw || []; let hit = 0; g.forEach(x => { if (x.some(w => { const t = oldNorm(w); return t && oldNorm(txt).indexOf(t) >= 0; })) hit++; }); const need = p.need || g.length, ratio = Math.min(1, hit / Math.max(1, need)); let h = r5(p.pts * ratio), l = r5(p.pts * Math.max(0, ratio - 0.34)); if (p.form) { const tgt = p.len || 1200; h = len >= tgt * 0.8 ? p.pts : len >= tgt * 0.5 ? r5(p.pts * 0.7) : len >= tgt * 0.25 ? r5(p.pts * 0.4) : 0; l = r5(h * 0.6); } if (!len) { h = 0; l = 0; } lo += l; hi += h; }); lo = Math.min(lo, it.pts); hi = Math.min(hi, it.pts); return { lo: lo / it.pts * 100, hi: hi / it.pts * 100, pt: (lo + hi) / 2 / it.pts * 100 }; }

/* ---------- 항목 점수(항목 상한) ---------- */
function rowScore(G, earned) { // earned: {elId: 비율}
  const rows = G.rubric.map(() => 0); (G.elements || []).forEach(e => { rows[e.rub] += e.pts * (earned[e.id] || 0); });
  // 규칙 요소가 없는 항목(수준 비교로 추정)은 요소가 있는 항목들이 받은 비율만큼으로 기대
  let s = 0, em = 0, eg = 0, est = 0;
  G.rubric.forEach((r, i) => { if (r.kind === 'form') s += r.max; else if ((G.elements || []).some(e => e.rub === i)) { const g = Math.min(r.max, rows[i]); s += g; em += r.max; eg += g; } else est += r.max; });
  return s + (em ? est * eg / em : est);
}
function formRule(G, t) { const r = EG.grade(t, Object.assign({}, G, { elements: [], answers: [], levels: [] })); let p = 0; r.deduct.forEach(d => { if (/^(under|over|struct)$/.test(d.kind)) p += d.pts; }); return p; }

const files = fs.readdirSync(GD).filter(f => f.endsWith('.json')).map(f => f.replace(/\.json$/, '')).filter(id => !ONLY || id === ONLY).sort();
const DATA = {}, GR = {};
files.forEach(id => { DATA[id] = JSON.parse(fs.readFileSync(path.join(PUB, id + '.json'), 'utf8')); GR[id] = JSON.parse(fs.readFileSync(path.join(GD, id + '.json'), 'utf8')); });
const POOL = {}; files.forEach(id => { const s = id.split('-')[1]; DATA[id].items.forEach((it, i) => { if (it.kind !== '기입') (POOL[s] = POOL[s] || []).push([id, i, it.model]); }); });

const rows = [];
let seed = 7; const rnd = () => { seed = (seed * 9301 + 49297) % 233280; return seed / 233280; };
files.forEach(id => {
  const d = DATA[id], subj = id.split('-')[1];
  d.items.forEach((it, ii) => {
    const G0 = GR[id].items[ii]; if (!G0) return;
    const G = JSON.parse(JSON.stringify(G0)); G.passages = it.q || ''; (G.levels || []).forEach(l => { if (l.text === '@model') l.text = it.model; });
    const cases = [];
    if (it.kind === '기입') {
      const A = G.answers, key = a => a.keys[0];
      const alt = a => { const k = a.keys.find((x, j) => j > 0 && x.replace(/\s/g, '').length > 0) || a.keys[0]; return /[a-z]/.test(k) ? k.toUpperCase() : /^[가-힣]{2,}$/.test(k) ? k.replace(/^(.)/, '$1 ') : k; };
      const wrongV = a => a.kind === 'num' ? String((parseFloat(key(a)) || 0) + 7) : (a.keys.some(k => /[a-z]/i.test(k)) && !/[가-힣]/.test(key(a)) ? 'unknown' : '모르겠음');
      const eqv = a => { const k = key(a); if (/^\d+$/.test(k)) return k + '.0'; if (/^(\d+)\/(\d+)$/.test(k)) { const [p, q] = k.split('/'); return (2 * p) + '/' + (2 * q); } if (/[√π]/.test(k)) return '(' + k + ')*1'; return null; };
      const p0 = Math.round(A[0].pts);
      cases.push({ k: 'clean', v: A.map(key), x: 100, good: 1 });
      cases.push({ k: 'alt', v: A.map(alt), x: 100, good: 1 });
      cases.push({ k: 'wordy', v: A.map(a => a.kind === 'text' && /[가-힣]/.test(key(a)) && !/[0-9]/.test(key(a)) ? '정답은 ' + key(a) + '이다' : key(a)), x: 100, good: 1 });
      if (A.some(a => eqv(a))) cases.push({ k: 'math', v: A.map(a => eqv(a) || key(a)), x: 100, good: 1 });
      if (A.length >= 1) cases.push({ k: 'wrong1', v: A.map((a, j) => j === 0 ? wrongV(a) : key(a)), x: G.strict && A.length > 1 ? 0 : 100 - p0 });
      if (!/[,/]/.test(key(A[0]))) cases.push({ k: 'multi', v: A.map((a, j) => j === 0 ? key(a) + ', ' + wrongV(a) : key(a)), x: G.strict && A.length > 1 ? 0 : 100 - p0 });
      cases.push({ k: 'allwrong', v: A.map(wrongV), x: 0 });
      cases.forEach(c => {
        const r = EG.blanks(c.v, G);
        let ok = 0; it.blanks.forEach((b, j) => { if (oldBlank(c.v[j], b.ans) === 'ok') ok++; });
        const ob = it.strict ? (ok === it.blanks.length ? 100 : 0) : (() => { let s = 0; it.blanks.forEach((b, j) => { if (oldBlank(c.v[j], b.ans) === 'ok') s += G.answers[j].pts; }); return s; })();
        rows.push({ id, no: it.no, subj, kind: '기입', k: c.k, x: c.x, pt: r.pt, lo: r.lo, hi: r.hi, hit: Math.abs(r.pt - c.x) <= 5 ? 1 : 0, err: Math.abs(r.pt - c.x), good: c.good || 0, ob, obHit: Math.abs(ob - c.x) <= 5 ? 1 : 0, obErr: Math.abs(ob - c.x) });
      });
      return;
    }
    const model = String(it.model || ''), EN = G.lang === 'en', ESSAY = it.kind === '논술';
    const R0 = EG.grade(model, Object.assign({}, G, { levels: [] })), S = R0.sents;
    const gEl = {}; (G.elements || []).forEach(e => { gEl[e.id] = e; });
    const FULL = rowScore(G, Object.fromEntries((G.elements || []).map(e => [e.id, 1])));
    const exp = (earned, t) => Math.max(0, Math.round(0.95 * (rowScore(G, earned) - (t != null && ESSAY ? formRule(G, t) : 0)) * 10) / 10);
    const all1 = Object.fromEntries(R0.els.map(e => [e.id, e.got > 0 ? 1 : 0]));
    cases.push({ k: 'model', t: model, x: exp(all1), good: 1 });
    cases.push({ k: 'syn', t: para(model, EN), x: exp(all1) - 2, good: 1 });
    const els = R0.els.filter(e => e.got > 0 && e.sent != null).sort((a, b) => b.pts - a.pts);
    const winOf = e => { const a = e.sent; const b = S.findIndex(s => s.e >= e.e); return [a, b < 0 ? a : b]; };
    // 남은 글에 그 요소의 개념들이 (극성·문장 꼴 따지지 않고) 함께 남아 있는지 = 내용이 남아 있는지
    const present = (e, t) => { const ge = gEl[e.id]; const r = EG.grade(t, { total: 100, lab_ok: 1, elements: [Object.assign({}, ge, { pol: ge.concepts.map(() => 0), frag: true })] }); return ge.pts ? r.els[0].got / ge.pts : 0; };
    const earnedAfter = (drop, t) => { const o = {}; R0.els.forEach(e => { o[e.id] = e.got > 0 ? Math.round(present(e, t) * 2) / 2 : 0; }); return gate(o); };
    const gate = o => { (G.elements || []).forEach(e => { if (e.req && !o[e.req]) o[e.id] = 0; }); return o; };
    const keepGaps = drop => { let o = '', last = 0; S.forEach((s, i) => { o += model.slice(last, s.s); if (!drop.has(i)) o += s.t; last = s.e; }); return (o + model.slice(last)).replace(/[ \t]{2,}/g, ' '); };
    const rebuild = keep => S.filter((s, i) => keep(i)).map(s => s.t).join(ESSAY ? '\n\n' : '\n');
    const mkDrop = (k, n) => {
      const drop = new Set(); els.slice(0, n).forEach(e => { const [a, b] = winOf(e); for (let i = a; i <= b; i++) drop.add(i); });
      if (!drop.size || drop.size >= S.length) return;
      const tt = ESSAY ? keepGaps(drop) : rebuild(i => !drop.has(i));
      cases.push({ k, t: tt, x: exp(earnedAfter(drop, tt), tt) });
    };
    mkDrop('drop1', 1); mkDrop('drop2', 2);
    for (const e of els) {
      const ge = gEl[e.id]; if (!ge || !ge.pol || ge.pol[ge.pol.length - 1] !== 1) continue;
      const [a, b] = winOf(e); if (a !== b) continue;
      const st = S[a].t, ns = EN ? negateEn(st) : negateKo(st); if (!ns) continue;
      if (!EN) { const lastH = e.hits && e.hits[e.hits.length - 1]; if (!lastH) continue; const tail = model.slice(lastH[1], S[a].e); if (tail.trim().split(/\s+/).length > 3) continue; }

      // 뒤집는 서술어가 그 개념을 실제로 부정하는 경우만: 마지막 개념의 모든 등장이 마지막 절(마지막 쉼표 뒤) 안에 있어야 함
      { const se = { s: S[a].s, e: S[a].e, t: S[a].t }, hs = EG._.findConcept(se, ge.concepts[ge.concepts.length - 1]);
        if (!hs.length) continue;
        if (!EN) { const st0 = S[a].t.replace(/\([^)]*\)/g, m => ' '.repeat(m.length)); let lc = Math.max(st0.lastIndexOf(','), st0.lastIndexOf('，')); const re = /\S+(고|며|면서|지만|는데|으나|어서|아서|여서|으며)\s/g; let mm; while ((mm = re.exec(st0))) lc = Math.max(lc, mm.index + mm[0].length - 1); if (hs.some(h => h.a - S[a].s < lc)) continue; }
        else { const at = ns.indexOf(' not') + 4, tl = ns.slice(at); if (hs.some(h => { const off = h.a - S[a].s; if (off < at - 4) return true; const mid = ns.slice(at, off + 4); return /[,;]/.test(mid) || mid.split(/\s+/).length > 6; })) continue; } }
      const t = model.slice(0, S[a].s) + ns + model.slice(S[a].e);
      if (present(e, model.slice(0, S[a].s) + model.slice(S[a].e)) > 0) continue;   // 다른 문장에도 같은 내용이 있으면 뒤집어도 그대로라 시험하지 않음
      const ea = Object.assign({}, all1); ea[e.id] = 0;
      cases.push({ k: 'neg', t, x: exp(gate(ea)) }); break;
    }
    const nonFrag = (G.elements || []).filter(e => !e.frag).reduce((a, e) => a + e.pts, 0), allPts = (G.elements || []).reduce((a, e) => a + e.pts, 0) || 1;
    const kw = []; (G.elements || []).forEach(e => e.concepts.forEach(c => { if (c[0] && c[0][0] !== '~' && !kw.includes(c[0])) kw.push(c[0]); }));
    if (kw.length >= 3 && nonFrag / allPts >= 0.6) cases.push({ k: 'stuff', t: kw.join(', ') + '\n' + kw.slice().reverse().join(' '), x: 3, stuff: 1 });
    if ((it.q || '').length >= 12) cases.push({ k: 'copy', t: (it.q + ' ' + it.q).slice(0, Math.max(60, Math.min(model.length, 400))), x: 5, copy: 1 });
    const pool = POOL[subj].filter(p => !(p[0] === id && p[1] === ii) && p[2].length > model.length * 0.5);
    if (pool.length) { const o = pool[Math.floor(rnd() * pool.length)]; cases.push({ k: 'off', t: o[2].slice(0, Math.max(model.length, 120)), x: 3 }); }
    if (ESSAY) {
      if (S.length >= 4) { const keepN = Math.max(1, Math.round(S.length * 0.4)), drop = new Set(); for (let i = keepN; i < S.length; i++) drop.add(i); const t = rebuild(i => i < keepN); cases.push({ k: 'under', t, x: exp(earnedAfter(drop, t), t) }); }
      const flat = model.replace(/\[(서론|본론|결론)\]\s*/g, '').replace(/\n+/g, ' ');
      cases.push({ k: 'nopara', t: flat, x: exp(all1, flat) });
    }
    cases.forEach(c => {
      const r = EG.grade(c.t, G), o = oldEssay(it, c.t);
      if (DUMP && DUMP[0] === id && String(it.no) === DUMP[1] && c.k === DUMP[2]) { console.log(c.t); console.log('x', c.x, 'pt', r.pt, r.lo, r.hi); r.els.forEach(e => console.log(e.id, e.got, e.st, e.why || '', e.s >= 0 ? c.t.slice(e.s, e.e).slice(0, 120) : '')); console.log(JSON.stringify(r.deduct), JSON.stringify(r.level), JSON.stringify(r.stuff)); }
      rows.push({ id, no: it.no, subj, kind: it.kind, k: c.k, x: c.x, pt: r.pt, lo: r.lo, hi: r.hi, hit: c.x >= r.lo && c.x <= r.hi ? 1 : 0, err: Math.abs(r.pt - c.x), good: c.good || 0, stuff: c.stuff || 0, copy: c.copy || 0,
        ob: Math.round(o.pt), obHit: c.x >= o.lo - 0.01 && c.x <= o.hi + 0.01 ? 1 : 0, obErr: Math.abs(o.pt - c.x) });
    });
  });
});

function agg(rs) { const n = rs.length || 1; return { n: rs.length, hit: +(rs.reduce((a, r) => a + r.hit, 0) / n * 100).toFixed(1), mae: +(rs.reduce((a, r) => a + r.err, 0) / n).toFixed(1), before_hit: +(rs.reduce((a, r) => a + r.obHit, 0) / n * 100).toFixed(1), before_mae: +(rs.reduce((a, r) => a + r.obErr, 0) / n).toFixed(1) }; }
const by = f => { const o = {}; rows.forEach(r => { const k = f(r); (o[k] = o[k] || []).push(r); }); return Object.fromEntries(Object.entries(o).map(([k, v]) => [k, agg(v)])); };
const stuffR = rows.filter(r => r.stuff), copyR = rows.filter(r => r.copy), goodR = rows.filter(r => r.good);
const det = (rs, f) => rs.length ? +(rs.filter(f).length / rs.length * 100).toFixed(1) : null;
const res = {
  tag: TAG, at: new Date().toISOString(), note: '합성 답안(예시 답안을 빼고·바꾸고·뒤집어 만든 답안)으로 잰 결과 — 실제 수험생 답안·공식 채점 아님',
  items: new Set(rows.map(r => r.id + '#' + r.no)).size, cases: rows.length, all: agg(rows),
  stuff_detect: det(stuffR, r => r.pt <= 20), copy_detect: det(copyR, r => r.pt <= 20), good_under: det(goodR, r => r.pt < r.x - 10),
  before_stuff_detect: det(stuffR, r => r.ob <= 20), before_copy_detect: det(copyR, r => r.ob <= 20),
  by_subject: by(r => SUBJ[r.subj] || r.subj), by_kind: by(r => r.kind), by_case: by(r => r.k), by_subject_kind: by(r => (SUBJ[r.subj] || r.subj) + '·' + r.kind),
  worst: rows.filter(r => !r.hit).sort((a, b) => b.err - a.err).slice(0, 40).map(r => [r.id, r.no, r.k, r.x, r.pt, r.lo + '~' + r.hi])
};
const OUTF = path.join(ROOT, 'build/exams/data/imyong_grade_backtest.json');
if (!ONLY) { const prev = fs.existsSync(OUTF) ? JSON.parse(fs.readFileSync(OUTF, 'utf8')) : {}; prev[TAG] = res; fs.writeFileSync(OUTF, JSON.stringify(prev, null, 1)); }
const p = x => JSON.stringify(x);
console.log(p({ tag: TAG, items: res.items, cases: res.cases, all: res.all, stuff: res.stuff_detect, copy: res.copy_detect, good_under: res.good_under, b_stuff: res.before_stuff_detect, b_copy: res.before_copy_detect }));
Object.entries(res.by_subject).forEach(([k, v]) => console.log(k, p(v)));
console.log(p(res.by_case));
if (args.includes('--case')) { const k = args[args.indexOf('--case') + 1]; console.log(rows.filter(r => r.k === k && !r.hit).slice(0, 30).map(r => [r.id, r.no, r.x, r.pt, r.lo + '~' + r.hi].join(' ')).join('\n')); }
if (args.includes('--worst')) console.log(res.worst.map(w => w.join(' ')).join('\n'));
