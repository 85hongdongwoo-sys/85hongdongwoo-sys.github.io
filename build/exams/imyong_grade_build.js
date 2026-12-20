#!/usr/bin/env node
/* 교원임용 문항별 규칙 채점 데이터(grade) 만들기 — 논술(nonsul_grade_build.js)과 같은 엔진(overlay/assets/js/essay-grade.js) 형식
   입력: overlay/ipsi/imyong/data/imyong-*.json (문항: no·kind·pts·q·model(예시 답안)·check(채점 항목 [[글, 점수]])·blanks(기입: lab·ans)·parts(핵심어 묶음))
         build/exams/data/imyong_grade_fix.json (있으면 문항별 손질: {"<id>#<no>": {drop:[요소 id], syn:{e1:[[…],…]}, elements_all:[…]}})
   출력: overlay/ipsi/imyong/grade/<id>.json  {id, v, items:[grade | null]}  — 답안 창이 문항 데이터와 함께 읽음
         (문항 데이터는 build/newpages/gichul_exams_imyong.py 가 통째로 다시 쓰므로 grade 는 따로 둠)
   점수는 문항마다 100점으로 계산하고 답안 창에서 배점(2·4·5·10·20점)으로 줄여 보여 줌
   만드는 법
     기입형: 빈칸마다 정답·인정 표현(blanks.ans) → answers[] (수식은 값 비교, 영어는 어간 비교 — 엔진 blanks())
     서술형: 채점 항목(check) 한 줄 = 요소 하나. 개념은 parts 의 핵심어 묶음(동의어 목록)을 항목에 붙이고,
             묶음이 하나뿐인 설명형 항목은 항목 글·예시 답안에 함께 나오는 말을 하나 더 붙여 '한 문장(또는 이웃 문장) 안에 함께' 나와야 인정.
             '㉠ 영남화파', 'Hedge'처럼 이름만 쓰는 항목은 조각 답도 인정(frag). 예시 답안에서 인정되지 않는 요소는 만들지 않음.
     교육학 논술: 내용 항목 4개(핵심어 묶음마다 작은 요소, 항목 점수는 need 개 묶음이면 만점), '논리적 형식' 항목은 서론·본론·결론·논제 연결 검사(form2),
             '표현' 항목은 분량·긴 문장·반복 검사(form)
   사용: node build/exams/imyong_grade_build.js [--only imyong-eng-2020-a] */
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const EG = require(path.join(ROOT, 'overlay/assets/js/essay-grade.js'));
const PUB = path.join(ROOT, 'overlay/ipsi/imyong/data'), OUT = path.join(ROOT, 'overlay/ipsi/imyong/grade');
const FIXF = path.join(ROOT, 'build/exams/data/imyong_grade_fix.json');
const FIX = fs.existsSync(FIXF) ? JSON.parse(fs.readFileSync(FIXF, 'utf8')) : {};
const args = process.argv.slice(2), ONLY = args.includes('--only') ? args[args.indexOf('--only') + 1] : null;
fs.mkdirSync(OUT, { recursive: true });

/* ---------- 말 다루기 ---------- */
const JOSA = ['에서는', '으로는', '에게서', '이라는', '이라고', '라는', '라고', '으로써', '로써', '에서', '에게', '까지', '부터', '으로', '처럼', '보다', '만큼', '마다', '조차', '이나', '이며', '과의', '와의', '에는', '에도', '이란', '란', '은', '는', '이', '가', '을', '를', '의', '에', '로', '와', '과', '도', '만', '나', '며'];
const STOPK = new Set('것 수 등 이 그 저 및 또는 근거 설명 이유 방법 내용 의미 제시 서술 기술 쓰기 경우 때 위 해당 관련 대한 통해 위해 따라 각각 모두 두 세 가지 2가지 하나 둘 명칭 개념 특징 차이 예 사례 효과 목적 역할 기능 원리 조건 결과 과정 방식 문제 학생 교사 수업 활동 자료 학습 지도 작품'.split(' '));
const STOPE = new Set('the a an of to in on at for with by from that this these those it its is are was were be been and or as so but not no which who what how why when where there their they them he she his her we our you your can could will would should may might must do does did has have had into about than then also such other each both more most very much many some any one two three first second third use used uses using show shows student students teacher teachers learner learners example examples answer'.split(' '));
function stemK(w) {
  w = w.replace(/^[^가-힣A-Za-z0-9]+|[^가-힣A-Za-z0-9]+$/g, ''); if (!w) return '';
  let s = w;
  for (const j of JOSA) if (s.length > j.length && s.endsWith(j)) { s = s.slice(0, -j.length); break; }
  const m = /^([가-힣]{2,}?)(하|해|했|한|할|함|합|되|돼|됐|된|될|됨|롭|스러|스럽|시키|받|당하|이다|이며|이고|였|이었|적)/.exec(s); if (m) s = m[1];
  if (/^[가-힣]+$/.test(s) && s.length < 2) return '';
  return s.length > 10 ? '' : s;
}
// 항목 글·예시 답안에서 쓸 만한 말: 한국어 어간, 영어 낱말(4자 이상), 수식 토막(숫자·기호)
function termsOf(t) {
  const out = [];
  String(t || '').split(/[\s,;:?!"“”‘’()\[\]「」『』<>〈〉·→⇒~/]+/).forEach(w => {
    if (!w) return;
    if (/^[A-Za-z][A-Za-z\-']*$/.test(w)) { const x = w.toLowerCase().replace(/'s$/, ''); if (x.length >= 4 && !STOPE.has(x)) out.push(x); return; }
    if (/[가-힣]/.test(w)) { const s = stemK(w); if (s && s.length >= 2 && !STOPK.has(s) && !/^\d/.test(s)) out.push(s); return; }
    if (/[0-9]/.test(w) && w.length >= 2 && w.length <= 14) out.push(w);
  });
  return out;
}
const sq = t => EG._.normTerm(String(t || '')).replace(/[.,·]/g, '');
const isEn = t => EG._.isEnText(String(t || ''));
// 영어 동의어(묶음 넓히기)
const EN_SYN = [['student', 'learner'], ['teacher', 'instructor'], ['error', 'mistake'], ['show', 'demonstrate', 'indicate'], ['help', 'assist'], ['improve', 'enhance'], ['explain', 'describe'], ['provide', 'give', 'offer'], ['change', 'modify', 'revise'], ['problem', 'issue'], ['meaning', 'sense'], ['important', 'crucial', 'essential'], ['understand', 'comprehend'], ['increase', 'raise'], ['reduce', 'decrease'], ['correct', 'fix'], ['ask', 'question']];
const ENS = {}; EN_SYN.forEach(g => g.forEach(w => { ENS[EG._.stemEn(w)] = g; }));
const KO_SYN = [['학습자', '학생'], ['교사', '교수자'], ['평가', '측정'], ['강조', '중시'], ['차이', '다르'], ['문제점', '한계'], ['방안', '방법', '대안'], ['비판', '문제 삼'], ['증가', '늘어', '높아'], ['감소', '줄어', '낮아'], ['원인', '이유', '때문'], ['참여', '관여'], ['협력', '협동'], ['존중', '배려'], ['자율', '자율성'], ['정의', '뜻']];
const KOS = {}; KO_SYN.forEach(g => g.forEach(w => { KOS[w] = g; }));
function widen(g) {
  const s = new Set(g);
  g.forEach(w => { if (/^[A-Za-z]+$/.test(w)) { const e = ENS[EG._.stemEn(w)]; if (e) e.forEach(x => s.add(x)); } else if (KOS[w]) KOS[w].forEach(x => s.add(x)); });
  return [...s].slice(0, 12);
}

/* ---------- 예시 답안 문장 ---------- */
function modelSents(model) { return EG._.sentences(model, 0, model.length, '').map((se, i) => Object.assign(se, { i })); }
function hitsIn(se, syns) { se.q = null; se.tk = null; return EG._.findConcept(se, syns); }
function groupInText(g, t) { const n = sq(t); return g.some(w => { const x = sq(w); return x.length >= 1 && (x.length >= 2 || /\d/.test(x)) && n.indexOf(x) >= 0; }); }

/* ---------- 기입형 ---------- */
function kindOf(k) { const t = String(k).replace(/\s/g, ''); if (/^-?\d+(\.\d+)?(\/\d+)?(개|명|원|점|가지|번|배|°)?$/.test(t)) return 'num'; return 'text'; }
function buildBlank(it) {
  const bs = it.blanks || [], n = Math.max(1, bs.length), ck = it.check || [];
  const useCk = ck.length === bs.length && ck.every(c => +c[1] > 0), sumCk = useCk ? ck.reduce((a, c) => a + +c[1], 0) : n;
  const G = { v: 1, src: 'auto', type: 'blank', total: 100, rubric: [], answers: [] };
  bs.forEach((b, j) => {
    const pts = Math.round((useCk ? +ck[j][1] : 1) / sumCk * 1000) / 10;
    G.rubric.push({ name: (b.lab || '빈칸') + ' ' + (b.ans[0] || ''), max: pts });
    G.answers.push({ id: 'k' + (j + 1), rub: j, label: b.lab || '빈칸', pts, marker: [b.lab || '빈칸'], kind: kindOf(b.ans[0] || ''), keys: b.ans.slice(0, 40) });
  });
  if (it.strict) G.strict = 1;
  return G;
}

/* ---------- 서술형·논술 ---------- */
function rowsOf(it, factor) { return (it.check || []).map((c, i) => ({ i, t: String(c[0]), p: Math.round(+c[1] * factor * 10) / 10, groups: [] })); }
function mapParts(it, rows) {
  // 핵심어 묶음 → 채점 항목: 배점 누적 구간이 겹치는 항목 중 묶음의 말이 항목 글에 나오는 곳, 없으면 아직 묶음이 없는 항목에 차례로
  const parts = (it.parts || []).filter(p => !p.form && (p.kw || []).length);
  const ptot = parts.reduce((a, p) => a + +p.pts, 0) || 1, rtot = rows.reduce((a, r) => a + r.p, 0) || 1;
  let acc = 0; const rr = rows.map(r => { const o = { a: acc / rtot, b: (acc + r.p) / rtot }; acc += r.p; return o; });
  let pa = 0;
  parts.forEach(p => {
    const A = pa / ptot, B = (pa + +p.pts) / ptot; pa += +p.pts;
    let cand = rows.filter((r, i) => rr[i].b > A + 1e-6 && rr[i].a < B - 1e-6);
    if (!cand.length) cand = rows;
    const left = [];
    p.kw.forEach(g0 => {
      const g = g0.filter(Boolean); if (!g.length) return;
      let best = null, bs = 0;
      cand.forEach(r => { let sc = 0; g.forEach(w => { const x = sq(w); if (x.length >= 2 && sq(r.t).indexOf(x) >= 0) sc = Math.max(sc, 2 + x.length / 10); }); sc -= r.groups.length * 0.3; if (sc > bs) { bs = sc; best = r; } });
      if (best && bs > 0.5) best.groups.push({ g, part: p.name, need: p.need, direct: 1 }); else left.push({ g, part: p.name, need: p.need });
    });
    left.forEach(x => { const r = cand.slice().sort((a, b) => a.groups.length - b.groups.length || a.i - b.i)[0]; r.groups.push(x); });
  });
}
const labelLike = r => { const t = r.t.replace(/^\s*(근거|이유|명칭|답)\s*[:：]\s*/, '').replace(/^\s*[㉠-㉭①-⑳ⓐ-ⓩ(（]?\s*[가-하a-zA-Z0-9]?\s*[)）]?\s*/, '').trim(); return t.length <= 22 && r.groups.length === 1 && r.groups[0].direct && !/[,，]|과\s|와\s|및/.test(t); };

function testEl(el, txt) { const r = EG.grade(txt, { total: 100, lab_ok: 1, tight: 1, form: { only_scored: 1 }, elements: [Object.assign({ id: 'x' }, el)] }); return r.els[0].got >= el.pts * 0.99; }

function finalClause(se, h) { // 그 말이 문장 마지막 절(쉼표·연결 어미 뒤)에 있는지
  const t = se.t.replace(/\([^)]*\)/g, m => ' '.repeat(m.length)); let lc = Math.max(t.lastIndexOf(','), t.lastIndexOf('，'));
  const re = /\S+(고|며|면서|지만|는데|으나|어서|아서|여서|으며|므로)\s/g; let m; while ((m = re.exec(t))) lc = Math.max(lc, m.index + m[0].length - 1);
  return h.a - se.s > lc;
}
const NEGW = /(^|\s)(never|not|no|without|cannot)(\s|$)|n't|않|없|못|아니|말고|give up|포기/i;
function polOf(model, sents, concepts) {
  return concepts.map((c, ci) => {
    if (c.some(w => NEGW.test(w))) return 0;   // 묶음에 부정 말(never·않·없…)이 들어 있으면 극성을 보지 않음
    if (ci !== concepts.length - 1) { // 앞 개념도 문장 마지막 절에 있으면 극성을 봄(서술어 부정이 그 말을 뒤집음)
      for (const se of sents) { const hs = hitsIn(se, c); if (!hs.length) continue; const h = hs[0]; if (h.en) return 0; if (EG._.negAfter(model, h.b, se.e)) return 0; return finalClause(se, h) && !/[가-힣]\s*(와|과|처럼|보다|달리)\s/.test(model.slice(h.b, h.b + 4)) ? 1 : 0; }
      return 0;
    }
    for (const se of sents) { const h = hitsIn(se, c)[0]; if (!h) continue;
      const before = h.en && EG._.negBeforeEn(model, h.a, se.s);
      if (EG._.negAfter(model, h.b, se.e, true) || before) return -1;
      return EG._.negAfter(model, h.b, se.e) ? 0 : 1; }
    return 0;
  });
}

function buildEssay(it, d, DF, ND) {
  const factor = 100 / it.pts, model = String(it.model || ''), sents = modelSents(model), EN = isEn(model), ESSAY = it.kind === '논술';
  const rows = rowsOf(it, factor);
  const G = { v: 1, src: 'auto', type: ESSAY ? 'essay' : 'short', total: 100, lab_ok: 1, tight: 1, rubric: rows.map(r => ({ name: r.t, max: r.p })), elements: [], form: { only_scored: 1 } };
  if (EN) G.lang = 'en';
  if (d.slug === 'imyong-math') G.math = 1;
  // 형식 항목(교육학 논술): '표현' → form, '논리적 형식·구성·연계' → form2
  const formRow = ESSAY ? rows.find(r => /표현/.test(r.t) && !/개념|명칭/.test(r.t)) : null, form2 = ESSAY ? rows.find(r => r !== formRow && /(논리|형식|구성|연계)/.test(r.t) && !/명칭|개념/.test(r.t)) : null;
  if (ESSAY) {
    if (formRow) { G.form.pts = formRow.p; G.form.rub = formRow.i; G.rubric[formRow.i].kind = 'form'; }
    if (form2) {
      G.form.pts2 = form2.p; G.form.rub2 = form2.i; G.rubric[form2.i].kind = 'form';
      const qq = (/[‘'"“]([^’'"”]{2,30})[’'"”]/.exec(it.q || '') || [])[1] || '';
      const topic = termsOf(qq).filter(x => x.length >= 2).slice(0, 3);
      G.form.struct = { topic, para: Math.round(form2.p * 0.3), intro: Math.round(form2.p * 0.27), concl: Math.round(form2.p * 0.27), topic_pts: Math.round(form2.p * 0.16) };
    }
    const fp = (it.parts || []).find(p => p.form), mlen = model.replace(/\n/g, '').length;
    G.form.limit_min = Math.round(Math.min(fp && fp.len || 1300, mlen) * 0.65); G.form.limit_max = 4000; G.form.long_sent = 160;
  }
  const crow = rows.filter(r => r !== formRow && r !== form2);
  mapParts(it, crow);
  let eid = 0;
  const idfOf = s => Math.log((ND + 1) / ((DF[s] || 0) + 1));
  crow.forEach(r => {
    if (ESSAY) {
      // 논술: 묶음마다 작은 요소(need 개면 항목 만점)
      const gs = r.groups.filter(x => sents.some(se => hitsIn(se, x.g).length));
      if (!gs.length) return;
      const need = Math.max(1, Math.min(gs.length, (gs[0].need || gs.length) - (r.groups.length - gs.length)));
      let anchor = null;
      gs.forEach(x => {
        const el = { id: 'e' + (++eid), rub: r.i, label: shortLab(r.t) + ' — ' + x.g[0], pts: Math.round(r.p / need * 10) / 10, concepts: [widen(x.g)], pol: [0], window: 1, hint: hintOf(model, sents, x.g) };
        el.pol = polOf(model, sents, el.concepts);
        if (!testEl(el, model)) { eid--; return; }
        // 항목 글에 이름이 나오는 첫 묶음(사회적 구성주의·영 교육과정·기계문화 …)이 핵심 개념 — 나머지 설명 요소는 그 개념을 밝혀야 인정
        if (!anchor && x.direct && x.g.some(w => sq(w).length >= 2 && sq(r.t).indexOf(sq(w)) >= 0)) { anchor = el; el.frag = true; } else if (anchor) el.req = anchor.id;   // 이름은 소제목(2. 행동중심 상담 기법)에 써도 인정
        G.elements.push(el);
      });
      return;
    }
    let concepts = r.groups.map(x => widen(x.g));
    // 수식 항목('|Im φ| = 20', 'AM=BM'): 항목 글의 식 토막이 예시 답안에 그대로 있으면 그 식을 개념으로
    const fm = formulaOf(r.t, model);
    if (fm.length) { concepts = concepts.filter(c => !c.every(w => fm.some(f => sq(f).indexOf(sq(w)) >= 0))); concepts.unshift(fm); }
    // 예시 답안에 없는 묶음은 뺌
    concepts = concepts.filter(c => sents.some(se => hitsIn(se, c).length));
    const lab = labelLike(r) && concepts.length === 1;
    if (!concepts.length || (concepts.length === 1 && !lab)) {
      // 항목 글의 말 가운데 예시 답안에 있는 것(드문 말 먼저)을 개념으로 더함
      const have = concepts.map(c => c.map(sq)).flat();
      const ev = sents.filter(se => concepts.length ? hitsIn(se, concepts[0]).length : true);
      const evTxt = sq(ev.map(s => s.t).join(' ')), qn = sq(it.q || '');
      const cand = [...new Set(termsOf(r.t))].filter(x => { const n = sq(x); return n.length >= 2 && evTxt.indexOf(n) >= 0 && !have.some(h => h.indexOf(n) >= 0 || n.indexOf(h) >= 0); })
        .map(x => ({ x, w: idfOf(x) + (qn.indexOf(sq(x)) >= 0 ? -1 : 0) + Math.min(1, x.length / 6) })).sort((a, b) => b.w - a.w);
      const add = cand.slice(0, concepts.length ? 1 : 2).map(c => widen([c.x]));
      concepts = concepts.concat(add);
    }
    if (!concepts.length) return;
    if (concepts.length > 4) concepts = concepts.slice(0, 4);
    const el = { id: 'e' + (++eid), rub: r.i, label: shortLab(r.t), pts: r.p, concepts, window: 2, hint: hintOf(model, sents, concepts[0]) };
    if (lab) { el.frag = true; el.window = 1; }
    if (concepts.length >= 3) el.partial = true;
    el.pol = polOf(model, sents, concepts);
    // 예시 답안에서 인정되는지 — 안 되면 이웃 문장 넓히기 → 개념 줄이기 → 버림
    if (!testEl(el, model)) { el.window = 3; }
    while (!testEl(el, model) && el.concepts.length > 1) { el.concepts.pop(); el.pol = polOf(model, sents, el.concepts); if (el.concepts.length < 3) delete el.partial; }
    if (!testEl(el, model)) { el.frag = true; if (!testEl(el, model)) { eid--; return; } }
    if (el.concepts.length === 1 && !lab) el.frag = true;
    G.elements.push(el);
  });
  // 손질
  const fx = FIX[d.id + '#' + it.no] || {};
  if (fx.elements_all) G.elements = fx.elements_all.map((e, i) => Object.assign({ id: 'e' + (i + 1) }, e));
  if (fx.drop) G.elements = G.elements.filter(e => !fx.drop.includes(e.id));
  if (fx.syn) G.elements.forEach(e => { const a = fx.syn[e.id]; if (a) a.forEach((ws, ci) => { if (ws && ws.length && e.concepts[ci]) e.concepts[ci] = [...new Set(e.concepts[ci].concat(ws))]; }); });
  G.levels = levelsFor(G, it, EN);
  return G;
}
function formulaOf(t, model) {
  const M = sq(model), out = [];
  String(t).replace(/^\s*[^:：]{1,8}[:：]/, '').split(/\s*(?:→|⇒|,|;|\(|\)|이고|이며|이므로|및)\s*/).forEach(seg => {
    seg = seg.trim(); if (!/[=<>≤≥≠|∈⊂]/.test(seg) || !/[0-9A-Za-zα-ωπ]/.test(seg)) return;
    const n = sq(seg); if (n.length >= 3 && n.length <= 30 && M.indexOf(n) >= 0 && !/[가-힣]{3,}/.test(seg)) out.push(seg);
  });
  return out;
}
function shortLab(t) { t = String(t).replace(/\s+/g, ' ').trim(); return t.length > 30 ? t.slice(0, 29) + '…' : t; }
function hintOf(model, sents, g) {
  const se = sents.find(s => hitsIn(s, g).length) || sents[0]; if (!se) return '';
  const t = se.t.length > 100 ? se.t.slice(0, 98) + '…' : se.t; return '예시 답안처럼: “' + t + '”';
}
/* 수준별 예시 답안: 상=예시 답안, 중=요소 문장 절반을 뺀 글, 하=첫 문장 + 일반론 */
function levelsFor(G, it, EN) {
  const model = String(it.model || ''); if (!model.trim()) return [];
  const lv = [{ lv: '상', score: 92, text: '@model' }];
  const r = EG.grade(model, Object.assign({}, G, { levels: [] })), S = r.sents;
  const carry = {}; r.els.forEach(e => { if (e.got > 0) (carry[e.sent] = carry[e.sent] || []).push(e); });
  const idx = Object.keys(carry).map(Number).sort((a, b) => a - b);
  if (idx.length >= 2) {
    const drop = new Set(idx.filter((x, i) => i % 2 === 1)); let lost = 0; drop.forEach(i => carry[i].forEach(e => { lost += e.pts; }));
    lv.push({ lv: '중', score: Math.max(25, Math.round(92 - lost * 1.05 - 4)), text: S.filter((s, i) => !drop.has(i)).map(s => s.t).join('\n') });
  }
  const filler = EN ? 'This can be seen from various perspectives. Teachers should consider what students need and respect different opinions in class.' : '이 문제는 여러 측면에서 생각해 볼 수 있다. 교사는 학생의 입장을 고려하여 다양한 방법으로 지도해야 한다.';
  lv.push({ lv: '하', score: 12, text: filler });
  return lv;
}

/* ---------- 실행 ---------- */
const files = fs.readdirSync(PUB).filter(f => /^imyong-.*\.json$/.test(f)).sort();
const DOCS = files.map(f => JSON.parse(fs.readFileSync(path.join(PUB, f), 'utf8')));
const DFs = {}, NDs = {};
DOCS.forEach(d => { const s = d.slug; DFs[s] = DFs[s] || {}; NDs[s] = NDs[s] || 0; d.items.forEach(it => { NDs[s]++; new Set(termsOf(it.model)).forEach(x => { DFs[s][x] = (DFs[s][x] || 0) + 1; }); }); });
let nItem = 0, nEl = 0, nAns = 0, cov = 0, covMax = 0;
const summary = [];
DOCS.forEach(d => {
  if (ONLY && d.id !== ONLY) return;
  const items = d.items.map(it => {
    nItem++;
    if (/준비\s*중/.test(it.model || '') && String(it.model).length < 20) return null;
    if (it.kind === '기입' && !(it.blanks || []).length) return null;
    if (it.kind !== '기입' && !(it.check || []).length) return null;
    if (it.kind === '기입') { const G = buildBlank(it); nAns += G.answers.length; cov += 100; covMax += 100; return G; }
    const G = buildEssay(it, d, DFs[d.slug], NDs[d.slug]);
    nEl += G.elements.length;
    const has = new Set(G.elements.map(e => e.rub)); if (G.form.rub != null) has.add(G.form.rub); if (G.form.rub2 != null) has.add(G.form.rub2);
    const c = G.rubric.reduce((a, r, i) => a + (has.has(i) ? r.max : 0), 0); cov += c; covMax += 100;
    summary.push([d.id, it.no, it.kind, G.elements.length, Math.round(c)]);
    return G;
  });
  fs.writeFileSync(path.join(OUT, d.id + '.json'), JSON.stringify({ id: d.id, v: 1, items }));
});
fs.writeFileSync(path.join(ROOT, 'build/exams/data/imyong_grade_summary.json'), JSON.stringify(summary));
console.log(JSON.stringify({ files: ONLY ? 1 : files.length, items: nItem, elements: nEl, answers: nAns, coverage: Math.round(cov / covMax * 1000) / 10 + '%', lowCov: summary.filter(s => s[4] < 50).length }));
