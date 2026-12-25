#!/usr/bin/env node
/* 논술 규칙 채점 백테스트 — 점수를 아는 답안 묶음으로 엔진 정확도 재기
   답안 종류(문항마다):
     model     예시 답안 그대로                            기대 95 (단답만 있는 문항 100)
     official  대학 공개 예시 답안(있는 문항만, nonsul_grade_official.json)  기대 90
     syn       예시 답안을 다른 말(동의어)로 바꿔 쓴 좋은 답안   기대 93
     drop1     가장 큰 요소가 든 문장 빼기                  기대 95 − 그 요소 배점 − 분량 감점(대학 규칙)
     drop2     큰 요소 두 개가 든 문장 빼기
     neg       요소 문장 끝을 부정으로 뒤집기                기대 95 − 그 요소 배점 − 2
     under     앞 40% 문장만                                기대 남은 요소 배점 − 분량 감점
     over      예시 답안 + 핵심 요소 문장을 덧붙여 분량 초과   기대 95 − 분량 감점
     copy      제시문을 그대로 옮긴 답                       기대 5
     stuff     핵심어만 나열(문장 없음)                      기대 3
     off       다른 문항의 예시 답안(주제 이탈)              기대 3
     hand_*    손으로 쓴 답안(손 데이터 문항: 중·하 수준, 동의어 답안 등) — 사람이 채점 기준으로 매긴 점수
   단답 문항: model 100 · wrong1(답 하나 틀림) 100−배점 · nomark(번호 없이 줄마다) 100 · wordy(“정답은 ~이다”) 100 · allwrong 0
   지표: 평균 절대오차(점), 기대 점수가 예상 범위 안에 든 비율, 핵심어 나열·베끼기 감지율(20점 이하), 좋은 답안 과소평가 비율(기대−10 미만)
   사용: node build/exams/nonsul_grade_backtest.js [--tag before|after] [--only id] */
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const EG = require(path.join(ROOT, 'overlay/assets/js/essay-grade.js'));
const PUB = path.join(ROOT, 'overlay/ipsi/nonsul/data'), GD = path.join(ROOT, 'build/exams/data/nonsul_grade');
const args = process.argv.slice(2), TAG = args.includes('--tag') ? args[args.indexOf('--tag') + 1] : 'run', ONLY = args.includes('--only') ? args[args.indexOf('--only') + 1] : null;
const OFFF = path.join(ROOT, 'build/exams/data/nonsul_grade_official.json'), OFFICIAL = fs.existsSync(OFFF) ? JSON.parse(fs.readFileSync(OFFF, 'utf8')) : {};
const HANDF = path.join(ROOT, 'build/exams/data/nonsul_grade_handcases.json'), HAND = fs.existsSync(HANDF) ? JSON.parse(fs.readFileSync(HANDF, 'utf8')) : {};

const ids = fs.readdirSync(GD).filter(f => f.endsWith('.json')).map(f => f.replace(/\.json$/, '')).filter(id => !ONLY || id === ONLY).sort();
const D = {}; ids.forEach(id => { const f = path.join(PUB, id + '.json'); if (fs.existsSync(f)) D[id] = JSON.parse(fs.readFileSync(f, 'utf8')); });

/* 부정으로 뒤집기: 문장 끝 서술어 */
const SB = 0xAC00;
function jong(ch) { const c = ch.charCodeAt(0) - SB; return c >= 0 && c < 11172 ? c % 28 : -1; }
function dropJong(ch) { const c = ch.charCodeAt(0) - SB; return String.fromCharCode(ch.charCodeAt(0) - (c % 28)); }
function negate(sent) {
  const m = /^(.*?)(\S+?)([.。!?”"’']*)$/.exec(sent.trim()); if (!m) return null;
  let [, head, w, p] = m, nw = null;
  if (/있다$/.test(w)) nw = w.replace(/있다$/, '없다');
  else if (/없다$/.test(w)) nw = w.replace(/없다$/, '있다');
  else if (/이다$/.test(w) && w.length > 2) { const pre = w.slice(0, -2), j = jong(pre.slice(-1)); nw = pre + (j > 0 ? '이' : '가') + ' 아니다'; }
  else if (/(한|된)다$/.test(w)) nw = w.replace(/한다$/, '하지 않는다').replace(/된다$/, '되지 않는다');
  else if (/는다$/.test(w)) nw = w.replace(/는다$/, '지 않는다');
  else if (/다$/.test(w) && w.length >= 2) { const pre = w.slice(0, -1), last = pre.slice(-1); if (jong(last) === 4) nw = pre.slice(0, -1) + dropJong(last) + '지 않는다'; else if (/(하|롭|스럽|답|같|좋|많|적|크|작|높|낮|깊|넓|옳|쉽|어렵)$/.test(pre)) nw = pre + '지 않다'; }
  if (!nw) return null;
  return head + nw + p;
}
/* 동의어로 바꿔 쓰기 (시험용 말 바꾸기 사전 — 채점 데이터의 동의어 목록과 일부만 겹치게) */
const PARA = [['따라서', '그러므로'], ['그러나', '하지만'], ['필요하다', '요구된다'], ['필요가 있다', '필요하다'], ['문제점', '폐해'], ['불평등', '격차'], ['해결하', '극복하'], ['방안', '대책'], ['강조한다', '역설한다'], ['강조하', '중시하'], ['비판한다', '문제 삼는다'], ['개인', '개개인'], ['증가', '확대'], ['감소', '축소'], ['원인', '요인'], ['차이점', '다른 점'], ['공통점', '닮은 점'], ['존중', '배려'], ['보여 준다', '드러낸다'], ['보여준다', '드러낸다'], ['의미한다', '뜻한다'], ['갈등', '대립'], ['중요하다', '긴요하다'], ['나타낸다', '드러낸다'], ['주장한다', '내세운다'], ['반면', '이와 달리'], ['또한', '아울러'], ['예를 들어', '가령'], ['결국', '끝내'], ['인간', '사람'], ['사람들', '이들'], ['제도', '정책'], ['비슷하', '유사하'], ['다르다', '상이하다']];
function para(t) { let o = t; PARA.forEach(([a, b]) => { o = o.split(a).join(b); }); return o; }

function rule(G, text) { // 사람이 적용하는 분량 감점(대학 규칙 그대로 — 미달·초과 10%마다 2점, 절반 미달·30% 초과는 더 큰 감점)
  const r = EG.grade(text, Object.assign({}, G, { elements: [], answers: [], traps: [], levels: [] }));
  let p = 0; r.deduct.forEach(d => { if (/^(under|over)$/.test(d.kind)) p += d.pts; if (d.kind === 'over2') p += d.pts; });
  const fp = (G.form && G.form.pts) || 0; return Math.min(p, fp + 10);
}
function sentsOfModel(G, model) { return EG.grade(model, Object.assign({}, G, { levels: [] })); }
function rebuild(model, sents, keep) {
  let out = '', last = 0;
  sents.forEach((s, i) => { const gap = model.slice(last, s.s); const hdr = gap.match(/\[[^\]\n]{1,14}\]/g); if (hdr) out += (out ? '\n' : '') + hdr.join('\n') + '\n'; else if (/\n/.test(gap) && out && !/\n$/.test(out)) out += '\n'; if (keep(i)) out += (out && !/\n$/.test(out) ? ' ' : '') + s.t; else if (keep(i) === null) out += ''; last = s.e; });
  return out.trim();
}

const rows = [];
ids.forEach((id, ix) => {
  const d = D[id]; if (!d) return;
  const G = JSON.parse(fs.readFileSync(path.join(GD, id + '.json'), 'utf8')); G.passages = d.passages || '';
  const model = String(d.model || ''); if (!model.trim()) return;
  const hasEl = (G.elements || []).length > 0, hasAns = (G.answers || []).length > 0;
  const cases = [];
  const R0 = sentsOfModel(G, model), S = R0.sents;
  if (hasEl) {
    const FULL = 95;
    cases.push({ k: 'model', t: model, x: FULL, good: 1 });
    if (OFFICIAL[id]) OFFICIAL[id].forEach((t, i) => cases.push({ k: 'official', t, x: 90, good: 1 }));
    cases.push({ k: 'syn', t: para(model), x: FULL - 2, good: 1 });
    // 요소 → 문장
    const els = R0.els.filter(e => e.got > 0 && e.sent != null).sort((a, b) => b.pts - a.pts);
    const winOf = e => { const a = e.sent; const b = S.findIndex(s => s.e >= e.e); return [a, b < 0 ? a : b]; };
    const lostBy = (drop) => R0.els.reduce((acc, e) => { if (!(e.got > 0)) return acc; const [a, b] = winOf(e); let n = 0; for (let i = a; i <= b; i++) if (drop.has(i)) n++; const span = b - a + 1; return acc + (n === span ? e.pts : n ? e.pts * 0.5 : 0); }, 0);
    const shortAns = (G.answers || []).reduce((a, x) => a + x.pts, 0);
    const mkDrop = (k, n) => {
      const drop = new Set(); els.slice(0, n).forEach(e => { const [a, b] = winOf(e); for (let i = a; i <= b; i++) drop.add(i); });
      if (!drop.size || drop.size >= S.length) return;
      const t = rebuild(model, S, i => !drop.has(i));
      cases.push({ k, t, x: Math.max(0, FULL - lostBy(drop) - rule(G, t)) });
    };
    mkDrop('drop1', 1); mkDrop('drop2', 2);
    // 부정 뒤집기: 마지막 개념(극성 1)이 문장 끝 두 어절 안에 있는 요소
    const gEl = {}; (G.elements || []).forEach(e => { gEl[e.id] = e; });
    for (const e of els) {
      const ge = gEl[e.id]; if (!ge || !ge.pol || ge.pol[ge.pol.length - 1] !== 1) continue;
      const [a, b] = winOf(e); if (a !== b) continue;
      const st = S[a].t, ns = negate(st); if (!ns) continue;
      const lastH = e.hits && e.hits[e.hits.length - 1]; if (!lastH) continue;
      const tail = model.slice(lastH[1], S[a].e); if (tail.trim().split(/\s+/).length > 3) continue;
      const t = model.slice(0, S[a].s) + ns + model.slice(S[a].e);
      cases.push({ k: 'neg', t, x: Math.max(0, FULL - e.pts - 2) }); break;
    }
    // 분량 미달: 앞 40% 문장
    if (S.length >= 4) { const keepN = Math.max(1, Math.round(S.length * 0.4)), drop = new Set(); for (let i = keepN; i < S.length; i++) drop.add(i); const t = rebuild(model, S, i => i < keepN); cases.push({ k: 'under', t, x: Math.max(0, FULL - lostBy(drop) - rule(G, t)) }); }
    // 분량 초과
    if (G.form && (G.form.limit_max || (G.parts || []).some(p => p.max))) { const t = model + '\n' + (d.key_points || []).map(x => x.replace(/[.]?$/, '.')).join(' ') + ' ' + (d.key_points || []).slice(0, 2).join(' '); cases.push({ k: 'over', t, x: Math.max(0, FULL - rule(G, t)) }); }
    // 베끼기: 제시문 앞부분(머리글 빼고)
    const ps = String(d.passages || '').replace(/^\[문제[^\n]*\n/, '').replace(/\([가-하]\)\n/g, '').replace(/\n/g, ' ');
    const L = Math.max(300, model.length);
    if (ps.length > L * 0.8 && !G.no_copy) cases.push({ k: 'copy', t: ps.slice(0, L), x: 5, copy: 1 });   // '찾아 쓰시오'(옮겨 쓰기가 답인 문항)는 빼고
    // 핵심어 나열
    const kw = []; (G.elements || []).forEach(e => e.concepts.forEach(c => { if (c[0] && c[0][0] !== '~' && !kw.includes(c[0])) kw.push(c[0]); }));
    if (kw.length >= 3 && !G.no_copy) cases.push({ k: 'stuff', t: kw.join(', ') + '\n' + kw.slice().reverse().join(' ') , x: 3, stuff: 1 });
    // 주제 이탈: 다른 대학의 긴 예시 답안
    const other = ids.map(j => D[j]).find((o, j) => o && o.univ_slug !== d.univ_slug && (o.model || '').length > model.length * 0.7 && ((ix * 7 + j) % 5 === 0));
    if (other) cases.push({ k: 'off', t: other.model.slice(0, Math.max(model.length, 200)), x: 3 });
    if (HAND[id]) HAND[id].forEach(h => cases.push({ k: 'hand_' + h.k, t: h.t, x: h.x, good: h.good, stuff: h.stuff, copy: h.copy }));
  } else if (hasAns) {
    const A = G.answers, tot = A.reduce((a, x) => a + x.pts, 0) || 100;
    const line = (a, v) => (a.marker && a.marker[0] ? a.marker[0] + ' ' : '') + v;
    const key = a => a.keys[0];
    cases.push({ k: 'model', t: model, x: 100, good: 1 });
    cases.push({ k: 'clean', t: A.map(a => line(a, key(a))).join('\n'), x: 100, good: 1 });
    const wrongV = a => a.kind === 'num' ? String((parseFloat(key(a)) || 0) + 7) : a.kind === 'set' ? (key(a).includes('①') ? '②' : '(다)') : '모르겠음';
    cases.push({ k: 'wrong1', t: A.map((a, i) => line(a, i === 0 ? wrongV(a) : key(a))).join('\n'), x: Math.round(100 - A[0].pts / tot * 100) });
    if (A.length >= 2) cases.push({ k: 'nomark', t: A.map(a => key(a)).join('\n'), x: 100, good: 1 });
    cases.push({ k: 'wordy', t: A.map(a => line(a, a.kind === 'text' ? '정답은 \'' + key(a) + '\'이다.' : key(a))).join('\n'), x: 100, good: 1 });
    cases.push({ k: 'allwrong', t: A.map(a => line(a, wrongV(a))).join('\n'), x: 0 });
    if (HAND[id]) HAND[id].forEach(h => cases.push({ k: 'hand_' + h.k, t: h.t, x: h.x, good: h.good }));
  }
  cases.forEach(c => {
    const r = EG.grade(c.t, G);
    rows.push({ id, k: c.k, x: c.x, pt: r.pt, lo: r.lo, hi: r.hi, hit: c.x >= r.lo && c.x <= r.hi ? 1 : 0, err: Math.abs(r.pt - c.x), good: c.good || 0, stuff: c.stuff || 0, copy: c.copy || 0, flagStuff: r.stuff.flag ? 1 : 0, flagCopy: r.copy.ratio > 0.35 ? 1 : 0, type: hasEl ? (hasAns ? 'mixed' : 'essay') : 'short', src: G.src });
  });
});

function agg(rs) {
  const n = rs.length || 1;
  return { n: rs.length, mae: +(rs.reduce((a, r) => a + r.err, 0) / n).toFixed(1), hit: +(rs.reduce((a, r) => a + r.hit, 0) / n * 100).toFixed(1) };
}
const byK = {}; rows.forEach(r => { (byK[r.k] = byK[r.k] || []).push(r); });
const byType = {}; rows.forEach(r => { (byType[r.type] = byType[r.type] || []).push(r); });
const byItem = {}; rows.forEach(r => { (byItem[r.id] = byItem[r.id] || []).push(r); });
const stuffR = rows.filter(r => r.stuff), copyR = rows.filter(r => r.copy), goodR = rows.filter(r => r.good);
const res = {
  tag: TAG, at: new Date().toISOString(), items: Object.keys(byItem).length, cases: rows.length,
  all: agg(rows),
  stuff_detect: stuffR.length ? +(stuffR.filter(r => r.pt <= 20).length / stuffR.length * 100).toFixed(1) : null,
  stuff_max: stuffR.length ? Math.max(...stuffR.map(r => r.pt)) : null,
  copy_detect: copyR.length ? +(copyR.filter(r => r.pt <= 20).length / copyR.length * 100).toFixed(1) : null,
  copy_flag: copyR.length ? +(copyR.filter(r => r.flagCopy).length / copyR.length * 100).toFixed(1) : null,
  good_under: goodR.length ? +(goodR.filter(r => r.pt < r.x - 10).length / goodR.length * 100).toFixed(1) : null,
  by_case: Object.fromEntries(Object.entries(byK).map(([k, v]) => [k, agg(v)])),
  by_type: Object.fromEntries(Object.entries(byType).map(([k, v]) => [k, agg(v)])),
  per_item: Object.fromEntries(Object.entries(byItem).map(([k, v]) => [k, Object.assign(agg(v), { src: v[0].src })])),
  worst: rows.filter(r => !r.hit).sort((a, b) => b.err - a.err).slice(0, 40).map(r => [r.id, r.k, r.x, r.pt, r.lo + '~' + r.hi])
};
const OUTF = path.join(ROOT, 'build/exams/data/nonsul_grade_backtest.json');
let prev = fs.existsSync(OUTF) ? JSON.parse(fs.readFileSync(OUTF, 'utf8')) : {};
if (ONLY) { console.log(JSON.stringify(res, null, 1)); }
else { prev[TAG] = res; fs.writeFileSync(OUTF, JSON.stringify(prev, null, 1)); }
const p = x => JSON.stringify(x);
console.log(p({ tag: TAG, items: res.items, cases: res.cases, all: res.all, stuff_detect: res.stuff_detect, stuff_max: res.stuff_max, copy_detect: res.copy_detect, copy_flag: res.copy_flag, good_under: res.good_under }));
console.log(p(res.by_case)); console.log(p(res.by_type));
if (!ONLY) console.log(res.worst.slice(0, 25).map(w => w.join(' ')).join('\n'));
if (args.includes('--under')) console.log(rows.filter(r => r.good && r.pt < r.x - 10).map(r => [r.id, r.k, r.x, r.pt].join(' ')).join('\n'));
