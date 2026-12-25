#!/usr/bin/env node
/* essay-grade.js 단위 테스트 — node build/exams/test_essay_grade.js */
'use strict';
const assert = require('assert'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const EG = require(path.join(ROOT, 'overlay/assets/js/essay-grade.js'));
let pass = 0, fail = 0;
function t(name, fn) { try { fn(); pass++; console.log('  ✓ ' + name); } catch (e) { fail++; console.log('  ✕ ' + name + '\n    ' + e.message); } }

// 작은 문항: 두 요소 + 형식 10점
const G = {
  total: 100, rubric: [{ name: '요약', max: 50 }, { name: '평가', max: 40 }, { name: '분량', max: 10, kind: 'form' }],
  form: { pts: 10, rub: 2, limit_min: 100, limit_max: 200 },
  elements: [
    { id: 'a', rub: 0, label: '능력에 따른 배분', pts: 50, concepts: [['능력', '실력'], ['배분', '분배'], ['정의', '공정']], pol: [0, 0, 1], partial: true, hint: '능력에 따라 배분해야 정의롭다' },
    { id: 'b', rub: 1, label: '제도적 조정 필요', pts: 40, concepts: [['제도', '정책'], ['조정', '보완', '바로잡']], pol: [0, 1] }
  ],
  passages: '순수 절차적 정의라는 개념이 분배적인 몫에 적용되기 위해서는 정의로운 제도의 체계를 수립하고 공평하게 운영할 필요가 있다. 공정한 기회 원칙의 역할은 협동의 체계가 순수 절차적 정의의 하나가 되도록 보장하는 것이다.'
};
const FULL = '사회적 지위는 출신이 아니라 개인의 능력에 따라 배분해야 정의롭다고 본다. 그러나 출발선이 다르므로 이를 보완하는 제도적 조정이 함께 이루어져야 한다. 따라서 두 관점을 함께 고려하는 태도가 필요하다.';

console.log('essay-grade 단위 테스트');
t('만점 답안: 두 요소 모두 인정, 90점 이상', () => {
  const r = EG.grade(FULL, G);
  assert.strictEqual(r.els[0].st, 'ok'); assert.strictEqual(r.els[1].st, 'ok');
  assert.ok(r.pt >= 90, 'pt=' + r.pt); assert.ok(r.lo <= r.pt && r.pt <= r.hi);
});
t('요소 누락: 제도 문장을 빼면 b 요소 0점 + 빈 요소 메모', () => {
  const r = EG.grade('사회적 지위는 출신이 아니라 개인의 능력에 따라 배분해야 정의롭다고 본다. 이는 사람들의 성취 동기를 높이고 사회 전체의 부를 늘리는 긍정적 기능을 한다고 볼 수 있다.', G);
  assert.strictEqual(r.els[1].got, 0); assert.ok(r.notes.some(n => n.kind === 'miss' && n.el === 'b'));
  assert.ok(r.pt < 65, 'pt=' + r.pt);
});
t('부정으로 뒤집기: "정의롭지 않다" → a 요소 불인정(flip)', () => {
  const r = EG.grade(FULL.replace('배분해야 정의롭다고 본다', '배분하는 것은 정의롭지 않다고 본다'), G);
  assert.strictEqual(r.els[0].st, 'flip'); assert.strictEqual(r.els[0].got, 0);
});
t('부정 예외: "~뿐 아니라" 는 부정이 아님', () => {
  const s = '그는 능력뿐 아니라 노력도 중시한다.'; assert.strictEqual(EG._.negAfter(s, s.indexOf('능력') + 2), false);
});
t('이중 부정: "~지 않을 수 없다" 는 긍정', () => {
  const s = '제도를 보완하지 않을 수 없다.'; assert.strictEqual(EG._.negAfter(s, s.indexOf('보완') + 2), false);
});
t('부분 인정: 개념 3개 중 2개(첫 개념 포함) → 절반', () => {
  const r = EG.grade('개인의 능력에 따라 배분하는 사회가 바람직한지 생각해 볼 필요가 있다는 주장이 많다. 제도적 조정도 함께 이루어져야 한다고 생각한다.', G);
  assert.strictEqual(r.els[0].st, 'part'); assert.strictEqual(r.els[0].got, 25);
});
t('제시문 베끼기: 베낀 비율 35% 넘으면 감점·표시', () => {
  const r = EG.grade(G.passages + ' ' + G.passages, G);
  assert.ok(r.copy.ratio > 0.9, 'ratio=' + r.copy.ratio); assert.ok(r.deduct.some(d => d.kind === 'copy')); assert.ok(r.pt <= 20, 'pt=' + r.pt);
});
t('분량 초과: 최대 200자 넘으면 형식 감점', () => {
  const long = FULL + ' ' + '이처럼 능력과 제도는 서로 보완하는 관계에 있으며 어느 한쪽만 강조하면 공동체가 흔들릴 수 있으므로 균형을 찾는 일이 중요하다. '.repeat(2);
  const r = EG.grade(long, G);
  assert.ok(r.deduct.some(d => d.kind === 'over'), JSON.stringify(r.parts)); assert.strictEqual(r.parts[0].st, 'over');
});
t('분량 미달: 최소 100자 못 미치면 형식 감점', () => {
  const r = EG.grade('능력에 따라 배분해야 정의롭다. 제도로 조정해야 한다.', G);
  assert.ok(r.deduct.some(d => d.kind === 'under'));
});
t('핵심어만 나열(문장 없음) → 감지, 20점 이하', () => {
  const r = EG.grade('능력, 실력, 배분, 분배, 정의, 공정, 제도, 정책, 조정, 보완\n제도 조정 능력 배분 정의 공정 보완', G);
  assert.ok(r.stuff.flag); assert.ok(r.pt <= 20, 'pt=' + r.pt);
});
t('문항 나누기: [1-1]·[1-2] 번호로 분량을 따로 셈', () => {
  const sp = EG._.splitParts('[1-1]\n가나다라마바사\n[1-2]\n아자차카', [{ id: '1-1' }, { id: '1-2' }]);
  assert.strictEqual(sp.mode, 'all'); assert.ok(sp.segs[1].s > sp.segs[0].s);
});
t('제시문 지칭 범위 (가)~(마) → 가·나·다·라·마', () => {
  const R = EG._.refsIn('제시문 (가)~(마)를 두 관점으로'); assert.ok(R['가'] && R['다'] && R['마']);
});
t('단답: 번호 묶음(set)·수(num)·말(text) 채점', () => {
  const S = { rubric: [{ name: '㉠', max: 40 }, { name: '㉡', max: 30 }, { name: '㉢', max: 30 }], answers: [
    { id: 'k1', rub: 0, label: '㉠', pts: 40, marker: ['㉠'], kind: 'set', keys: ['①, ③, ⑥'] },
    { id: 'k2', rub: 1, label: '㉡', pts: 30, marker: ['㉡'], kind: 'num', keys: ['22'] },
    { id: 'k3', rub: 2, label: '㉢', pts: 30, marker: ['㉢'], kind: 'text', keys: ['합리적 의사 결정'] }] };
  let r = EG.grade('㉠ ⑥, ①, ③\n㉡ f′(1) = 22\n㉢ 합리적인 의사 결정이 아니라 합리적 의사 결정', S);
  assert.strictEqual(r.answers[0].got, 40); assert.strictEqual(r.answers[1].got, 30);
  r = EG.grade('㉠ ①, ③\n㉡ 6\n㉢ 감정적 결정', S);
  assert.strictEqual(r.pt, 0);
});
t('주제 이탈: 겹침이 거의 없으면 낮은 점수', () => {
  const G2 = Object.assign({}, G, { levels: [{ lv: '상', score: 92, text: FULL }, { lv: '하', score: 15, text: '정의는 중요하다.' }] });
  const r = EG.grade('오늘은 날씨가 맑아서 친구와 공원에 갔다. 강아지가 뛰어노는 모습을 보며 즐거운 시간을 보냈다. 저녁에는 맛있는 음식을 먹었다.', G2);
  assert.ok(r.pt <= 10, 'pt=' + r.pt);
});
// 실제 데이터: 아주대 1번 손 데이터
t('실제 문항(아주대 2026 1번): 예시 답안 90점 이상, 중 수준 40~60점', () => {
  const id = 'ajou-2026-inmunsahoe-main-01';
  const g = JSON.parse(fs.readFileSync(path.join(ROOT, 'build/exams/data/nonsul_grade', id + '.json'), 'utf8'));
  const d = JSON.parse(fs.readFileSync(path.join(ROOT, 'overlay/ipsi/nonsul/data', id + '.json'), 'utf8'));
  g.passages = d.passages;
  const r1 = EG.grade(d.model, g); assert.ok(r1.pt >= 90, 'model ' + r1.pt);
  const mid = g.levels.find(l => l.lv === '중').text, r2 = EG.grade(mid, g); assert.ok(r2.pt >= 40 && r2.pt <= 60, 'mid ' + r2.pt);
});
// ---------- 임용(tight): 영어·수학·기입 ----------
const EN = { total: 100, lab_ok: 1, tight: 1, lang: 'en', form: { only_scored: 1 }, rubric: [{ name: 'Cataphoric word', max: 50 }, { name: 'Hedge', max: 50 }], elements: [
  { id: 'e1', rub: 0, label: 'Cataphoric word', pts: 50, concepts: [['cataphor'], ['refer forward', 'later', 'letter p']], pol: [1, 0], window: 2 },
  { id: 'e2', rub: 1, label: 'Hedge', pts: 50, concepts: [['hedg']], pol: [1], frag: true, window: 1 }] };
t('영어: 대소문자·어간(Hedges·hedging)·낱말 경계로 인정', () => {
  const r = EG.grade('The word THIS is a cataphoric reference because it refers forward to “a letter P,” which comes later.\nS2 uses hedging: “It is sort of neat.”', EN);
  assert.strictEqual(r.els[0].got, 50, JSON.stringify(r.els[0])); assert.strictEqual(r.els[1].got, 50); assert.ok(r.pt >= 90, 'pt=' + r.pt);
});
t('영어: not 이 앞에 붙으면 뒤집힘(flip)', () => {
  const r = EG.grade('The word this is not a cataphoric word, and it does not refer forward to anything later.\nThe phrase is not a hedge.', EN);
  assert.strictEqual(r.els[0].got, 0, JSON.stringify(r.els[0])); assert.strictEqual(r.els[1].st, 'flip');
});
t('영어: 핵심어만 나열하면 감지', () => {
  const r = EG.grade('cataphoric, hedge, letter p, later, sort of\nhedge cataphoric later', EN);
  assert.ok(r.stuff.flag, JSON.stringify(r.stuff)); assert.ok(r.pt <= 20, 'pt=' + r.pt);
});
t('영어: "hedgehog" 같은 다른 낱말·한국어 답안을 깨뜨리지 않음', () => {
  assert.strictEqual(EG._.stemEn('hedges'), 'hedg'); assert.strictEqual(EG._.stemEn('referring'), 'refer');
  const r = EG.grade(FULL, G); assert.ok(r.pt >= 90, 'ko pt=' + r.pt);
});
const MA = { total: 100, lab_ok: 1, tight: 1, math: 1, form: { only_scored: 1 }, rubric: [{ name: '|Im φ| = 20', max: 50 }, { name: '|Ker φ| = 26', max: 50 }], elements: [
  { id: 'e1', rub: 0, label: '|Im φ| = 20', pts: 50, concepts: [['|Im φ| = 20']], pol: [1], frag: true, window: 1 },
  { id: 'e2', rub: 1, label: '|Ker φ| = 26', pts: 50, concepts: [['ker'], ['26']], pol: [0, 1], window: 2 }] };
t('수학: 식 토막·수(경계) 비교 — 200·260 은 20 이 아님', () => {
  let r = EG.grade('d|gcd(200,260)=20 이므로 |Im φ|=20.\n제1동형정리에 의해 |Ker φ|=520/20=26.', MA);
  assert.strictEqual(r.els[0].got, 50); assert.strictEqual(r.els[1].got, 50, JSON.stringify(r.els[1]));
  r = EG.grade('|Im φ|=200 이다.\n|Ker φ|=260 이다.', MA); assert.strictEqual(r.els[0].got, 0); assert.strictEqual(r.els[1].got, 0);
});
t('수학: 값이 같은 식 인정(√2/4 = 1/(2√2), 6x²-5x+1 = (2x-1)(3x-1), 2³⁻ⁿ)', () => {
  assert.ok(EG._.mathEq('1/(2√2)', '√2/4')); assert.ok(EG._.mathEq('(2t-1)(3t-1)', '6x²-5x+1')); assert.ok(EG._.mathEq('2³⁻ⁿ−3²⁻ⁿ', '8/2^n-9/3^n'));
  assert.ok(EG._.mathEq('(2/3, −1/3)', '(2/3,-1/3)')); assert.ok(!EG._.mathEq('35', '36')); assert.ok(!EG._.mathEq('x²+1', 'x²-1'));
});
const BL = { total: 100, rubric: [{ name: '㉠', max: 50 }, { name: '㉡', max: 50 }], answers: [
  { id: 'k1', rub: 0, label: '㉠', pts: 50, keys: ['괴물배제법', '괴물 배제법', 'monster-barring'] },
  { id: 'k2', rub: 1, label: '㉡', pts: 50, keys: ['√2/4', 'sqrt2/4'] }] };
t('기입: 띄어쓰기·대소문자·"정답은 ~이다"·값이 같은 식 인정', () => {
  assert.strictEqual(EG.blanks(['괴물 배제법', '1/(2√2)'], BL).pt, 100);
  assert.strictEqual(EG.blanks(['Monster-Barring', '루트2/4'], BL).pt, 100);
  assert.strictEqual(EG.blanks(['정답은 괴물배제법이다', '√2 / 4'], BL).pt, 100);
});
t('기입: 여러 답 함께·부정·빈칸은 0점', () => {
  let r = EG.blanks(['괴물배제법, 보조정리합체법', ''], BL); assert.strictEqual(r.pt, 0); assert.ok(/여러 답/.test(r.answers[0].why)); assert.strictEqual(r.answers[1].st, 'empty');
  r = EG.blanks(['괴물배제법이 아니다', '√3/4'], BL); assert.strictEqual(r.pt, 0);
  r = EG.blanks(['괴물배제법', 'x'], Object.assign({ strict: 1 }, BL)); assert.strictEqual(r.pt, 0);
});
t('교육학 논술: 서론·결론 없음·문단 없음 → 논리 형식(form2) 감점', () => {
  const E = { total: 100, tight: 1, lab_ok: 1, rubric: [{ name: '내용', max: 75 }, { name: '논리적 형식', max: 15, kind: 'form' }, { name: '표현', max: 10, kind: 'form' }],
    form: { only_scored: 1, pts: 10, rub: 2, pts2: 15, rub2: 1, struct: { topic: ['토의식', '수업'], para: 5, intro: 4, concl: 4, topic_pts: 2 }, limit_min: 100, limit_max: 4000 },
    elements: [{ id: 'e1', rub: 0, label: '사회적 구성주의', pts: 75, concepts: [['사회적 구성주의']], pol: [0], frag: true, window: 1 }] };
  const good = '토의식 수업을 활성화하려면 지식관과 학교문화가 함께 바뀌어야 한다.\n\n지식은 사회적 구성주의 관점에서 타인과의 상호작용으로 함께 구성된다. 교사는 비계를 제공하는 촉진자가 되어야 하고 학생은 토의에 능동적으로 참여하는 구성자가 되어야 한다.\n\n영 교육과정은 의도적으로 가르치지 않아 배제된 내용이므로 교육내용을 선정할 때 빠진 관점을 성찰해야 한다. 중핵형 조직은 생활 문제를 중심에 두어 흥미를 높이지만 체계적 지식이 소홀해질 수 있다.\n\n따라서 토의식 수업을 위해 교사가 존중받는 학교문화를 만들어야 한다.';
  const r1 = EG.grade(good, E), r2 = EG.grade(good.replace(/\n+/g, ' '), E);
  assert.ok(!r1.deduct.some(d => d.form2), JSON.stringify(r1.deduct)); assert.ok(r2.deduct.some(d => d.kind === 'struct'));
  assert.ok(r2.items[1].got < r1.items[1].got, r1.items[1].got + ' vs ' + r2.items[1].got);
});
// 임용 실제 데이터
t('실제 문항(임용 영어 2020 A 5번·수학 2026 A 11번·교육학 2020): 예시 답안 90점 이상', () => {
  [['imyong-eng-2020-a', 5], ['imyong-math-2026-a', 11], ['imyong-edu-2020', '논술'], ['imyong-kor-2020-b', 3]].forEach(([id, no]) => {
    const d = JSON.parse(fs.readFileSync(path.join(ROOT, 'overlay/ipsi/imyong/data', id + '.json'), 'utf8')), g = JSON.parse(fs.readFileSync(path.join(ROOT, 'overlay/ipsi/imyong/grade', id + '.json'), 'utf8'));
    const i = d.items.findIndex(x => String(x.no) === String(no)), Gi = g.items[i]; Gi.passages = d.items[i].q; (Gi.levels || []).forEach(l => { if (l.text === '@model') l.text = d.items[i].model; });
    const r = EG.grade(d.items[i].model, Gi); assert.ok(r.pt >= 90, id + ' ' + r.pt);
  });
});
console.log('\n' + pass + '개 통과, ' + fail + '개 실패');
process.exit(fail ? 1 : 0);
