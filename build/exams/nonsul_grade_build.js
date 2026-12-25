#!/usr/bin/env node
/* 논술 문항별 규칙 채점 데이터(grade) 만들기
   입력: overlay/ipsi/nonsul/data/<id>.json (문항·제시문·채점 기준·예시 답안·핵심 요소)
         build/exams/data/nonsul_grade/<id>.json 중 "src":"hand" 인 파일은 손으로 쓴 데이터라 그대로 둠
         build/exams/data/nonsul_grade_fix.json (문항별 손질: 요소 빼기·동의어 더하기·정답 바꾸기)
   출력: build/exams/data/nonsul_grade/<id>.json (src:"auto") + --merge 이면 overlay/ipsi/nonsul/data/<id>.json 의 grade 필드
   원칙: 예시 답안·채점 기준·핵심 요소에 함께 나오는 말로만 요소를 만들고, 확신이 없는(예시 답안 문장과 기준이 잘 안 맞는) 항목은
         요소를 만들지 않음 → 그 항목은 결과 화면에서 '규칙으로 못 봐요(스스로 확인)'로 표시되고 수준 비교로만 추정
   사용: node build/exams/nonsul_grade_build.js [--merge] [--only id] */
'use strict';
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const EG = require(path.join(ROOT, 'overlay/assets/js/essay-grade.js'));
const PUB = path.join(ROOT, 'overlay/ipsi/nonsul/data'), OUT = path.join(ROOT, 'build/exams/data/nonsul_grade');
const FIXF = path.join(ROOT, 'build/exams/data/nonsul_grade_fix.json');
const args = process.argv.slice(2), MERGE = args.includes('--merge'), ONLY = args.includes('--only') ? args[args.indexOf('--only') + 1] : null;
const FIX = fs.existsSync(FIXF) ? JSON.parse(fs.readFileSync(FIXF, 'utf8')) : {};

/* ---------- 동의어 묶음 (일반 학술어) ---------- */
const SYN = [
  ['불평등', '격차', '불균형', '차등'], ['차이', '차이점', '다른 점', '다르'], ['공통점', '유사점', '닮은 점', '같은 점', '비슷'],
  ['해결', '극복', '해소', '타개'], ['방안', '대안', '대책', '해결책', '방법'], ['문제점', '한계', '폐해', '부작용', '문제'],
  ['강조', '중시', '중요시', '역설'], ['비판', '문제 삼', '비판적'], ['옹호', '지지', '긍정', '찬성'], ['반대', '반박', '부정'],
  ['개인', '개개인', '각자', '개별'], ['공동체', '사회 구성원', '구성원'], ['제도', '정책', '제도적'], ['평등', '균등', '동등'],
  ['공정', '공평', '공정성'], ['정의', '정의로'], ['자유', '자율'], ['책임', '의무'], ['권리', '권한'], ['이익', '이득', '이윤', '편익'],
  ['손해', '손실', '피해', '불이익'], ['증가', '늘어', '확대', '상승', '높아', '커지'], ['감소', '줄어', '축소', '하락', '낮아', '작아'],
  ['원인', '이유', '요인', '때문'], ['결과', '귀결', '결말'], ['목적', '목표'], ['수단', '도구', '방편'], ['가치', '의미', '의의'],
  ['인간', '사람', '인류'], ['자연', '환경'], ['과학', '과학 기술', '기술'], ['경제', '경제적'], ['정치', '정치적'], ['문화', '문화적'],
  ['교육', '학습', '배움'], ['노동', '일', '근로'], ['소득', '수입', '임금'], ['소비', '구매', '소비자'], ['생산', '생산자'],
  ['시장', '시장 경제'], ['정부', '국가', '공공'], ['규제', '통제', '제한'], ['협력', '협동', '연대'], ['경쟁', '경쟁적'],
  ['갈등', '대립', '충돌'], ['조화', '균형', '공존'], ['존중', '배려', '인정'], ['소통', '대화', '의사소통'], ['공감', '연민', '동정'],
  ['무관심', '외면', '방관'], ['욕망', '욕구', '탐욕'], ['이성', '합리', '합리적', '이성적'], ['감정', '정서', '감성'], ['본성', '천성', '본질'],
  ['도덕', '윤리', '도덕적', '윤리적'], ['행복', '만족', '안녕'], ['고통', '괴로움', '아픔'], ['정체성', '자아'], ['주체', '주체적', '능동'],
  ['수동', '수동적', '종속'], ['변화', '바뀌', '변화하'], ['유지', '지속', '보존'], ['발전', '성장', '진보'], ['위기', '위험', '위협'],
  ['보호', '지키', '보장'], ['참여', '관여'], ['선택', '결정', '판단'], ['인식', '자각', '깨닫', '깨달'], ['비유', '빗대', '은유'],
  ['화자', '시적 화자', '서술자'], ['그리움', '그리워', '사모'], ['슬픔', '비애', '애상'], ['소외', '고립', '배제'], ['차별', '편견', '혐오'],
  ['다양성', '다원', '다양'], ['획일', '표준화', '동일화'], ['전통', '관습', '관행'], ['기준', '척도', '잣대'], ['효율', '효율성', '능률'],
  ['신뢰', '믿음', '신용'], ['정보', '데이터'], ['미디어', '매체', '언론'], ['디지털', '온라인', '인터넷'], ['인공지능', 'AI', '인공 지능'],
  ['세대', '청년', '노인'], ['지역', '지방'], ['도시', '도심'], ['기업', '회사'], ['법', '법률', '법적'], ['처벌', '제재'], ['보상', '대가', '보수'],
  ['능력', '역량', '실력'], ['업적', '성과', '성취'], ['노력', '애쓰', '힘쓰'], ['계층', '계급', '신분'], ['빈곤', '가난', '빈민'], ['부유', '부자', '부유층'],
];
const SYNMAP = {}; SYN.forEach(g => g.forEach(w => { (SYNMAP[w] = SYNMAP[w] || new Set()); g.forEach(x => SYNMAP[w].add(x)); }));

const STOPW = new Set(('좋은 나쁜 새로운 다양한 중요한 필요한 존재 가능성 하는 있는 없는 되는 같다 이어진다 보인다 드러난다 나타난다 여긴다 여기 본다는 한다는 것이다 것으로 것을 것은 것이 그러므로 반면에 한편 이와 이에 그에 이로 이들 그들 우리는 자신의 스스로를 제시문  관점 내용 경우 것 수 등 이 그 저 이를 이는 이것 그것 다음 따라서 또한 하지만 그러나 반면 설명 주장 생각 사람 우리 자신 때문 위해 통해 대해 대한 같은 모든 각각 서로 가장 매우 오늘날 현대 측면 의미 바탕 근거 정도 부분 하나 두 세 첫째 둘째 셋째 넷째 이러한 그러한 이처럼 결국 비교 분석 요약 평가 제시 논의 글쓴이 필자 작품 글 문장 단락 입장 견해 태도 상황 모습 방식 점 면 역할 중심 관계 대상 과정 형태 이후 이전 앞 뒤 위 아래 지금 당시 시대 결과적 대부분 여러 다른 또 즉 곧 바로 더 덜 많 적 크 작 있 없 하 되 보 주 받 가 오 나 말 알 본다 한다 된다 있다 없다 이다 아니 않 못 위한 의한 인한 관한 따른 통한 대하여 위하여 의하여 경우에 측면에서 관점에서 입장에서 무엇 어떤 누구 언제 왜 어떻게 가지 각 해당 자료 그림 표 문제 사회 제시된 예시 답안 정답 풀이 따라 함께 모두 스스로 처럼 만 도 은 는').split(/\s+/));
const JOSA = ['에서는', '으로는', '에게서', '이라는', '이라고', '라는', '라고', '으로써', '로써', '에서', '에게', '까지', '부터', '으로', '처럼', '보다', '만큼', '마다', '조차', '이나', '이며', '과의', '와의', '에는', '에도', '이란', '란', '은', '는', '이', '가', '을', '를', '의', '에', '로', '와', '과', '도', '만', '나', '며', '께'];
function stemOf(w) {
  w = w.replace(/^[^가-힣A-Za-z0-9]+|[^가-힣A-Za-z0-9]+$/g, '');
  if (!w) return '';
  let s = w;
  for (const j of JOSA) if (s.length > j.length && s.endsWith(j)) { s = s.slice(0, -j.length); break; }
  const m = /^([가-힣]{2,}?)(하|해|했|한|할|함|합|되|돼|됐|된|될|됨|롭|스러|스럽|시키|받|당하|이다|이며|이고|였|이었)/.exec(s);
  if (m) s = m[1];
  if (/^[가-힣]+$/.test(s) && s.length < 2) return '';
  if (s.length >= 3 && /[야어아고며서려펴워져겨게지기면니다요자라쳐켜혀]$/.test(s) && !/(자|기|지|게|라|서|니)$/.test(s.slice(-1)) ) s = s.slice(0, 2);
  return s.length > 8 ? '' : s;
}
function stemsOf(t) { return t.split(/[\s,.;:?!"'“”‘’()\[\]「」『』<>·/~]+/).map(stemOf).filter(s => s && !STOPW.has(s) && !/^\d+$/.test(s)); }

/* ---------- 문항 묶음 ---------- */
const files = fs.readdirSync(PUB).filter(f => /^[a-z].*\.json$/.test(f) && f !== '_index.json');
const ITEMS = files.map(f => JSON.parse(fs.readFileSync(path.join(PUB, f), 'utf8')));
const DF = {}, NDOC = ITEMS.length;
ITEMS.forEach(d => { new Set(stemsOf(d.model || '')).forEach(s => { DF[s] = (DF[s] || 0) + 1; }); });
const idf = s => Math.log((NDOC + 1) / ((DF[s] || 0) + 1));

/* ---------- 분량 ---------- */
const num = x => parseInt(String(x).replace(/,/g, ''), 10);
function rangeOf(t) {
  t = String(t || '').replace(/,(?=\d{3})/g, '');
  let m;
  if ((m = /(\d+)\s*자?\s*이상\s*[~∼-]\s*(\d+)\s*자?\s*이하/.exec(t))) return [num(m[1]), num(m[2])];
  if ((m = /(\d+)\s*자?\s*\(?\s*±\s*(\d+)\s*\)?/.exec(t))) return [num(m[1]) - num(m[2]), num(m[1]) + num(m[2])];
  if ((m = /(\d+)\s*자?\s*[~∼\-–]\s*(\d+)\s*자/.exec(t))) return [num(m[1]), num(m[2])];
  if ((m = /(\d+)\s*자\s*(이내|이하)/.exec(t))) return [Math.round(num(m[1]) * 0.6), num(m[1])];
  if ((m = /(\d+)\s*자\s*이상/.exec(t))) return [num(m[1]), Math.round(num(m[1]) * 1.6)];
  if ((m = /(\d+)\s*자\s*(내외|안팎|정도)?/.exec(t)) && num(m[1]) >= 150) return [Math.round(num(m[1]) * 0.85), Math.round(num(m[1]) * 1.15)];
  return null;
}

/* ---------- 예시 답안 머리표(문항 나눔) ---------- */
const HDR = /^[ \t]*\[([^\]\n]{1,14})\][ \t]*$/gm;
function modelParts(model) {
  const hs = []; let m; HDR.lastIndex = 0;
  while ((m = HDR.exec(model))) hs.push({ h: m[1].trim(), s: m.index, cs: m.index + m[0].length });
  return hs.map((h, i) => ({ h: h.h, text: model.slice(h.cs, i + 1 < hs.length ? hs[i + 1].s : model.length).trim() }));
}
function partId(h) {
  let m;
  if ((m = /^(?:문제\s*)?(\d+)\s*[-–]\s*(\d+)$/.exec(h))) return m[1] + '-' + m[2];
  if ((m = /^\(?\s*(\d+)\s*\)?$/.exec(h)) || (m = /^(?:문제|문항|논제)\s*(\d+)$/.exec(h))) return m[1];
  return h;
}
function partReOf(h) {
  const id = partId(h); let core;
  const e = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  if (/^\d+-\d+$/.test(id)) { const a = id.split('-'); core = '(?:문제\\s*|문항\\s*)?' + a[0] + '\\s*[-–—.]\\s*' + a[1]; return '(^|\\n)[ \\t]*[\\[<(【]?[ \\t]*' + core + '[ \\t]*[\\]>)】]?[ \\t]*[.:]?'; }
  if (/^\d+$/.test(id)) return '(^|\\n)[ \\t]*(?:\\[\\s*\\(?\\s*' + id + '\\s*\\)?\\s*\\]|\\(\\s*' + id + '\\s*\\)|' + id + '\\s*[).]|(?:문제|문항|논제)\\s*' + id + '(?:\\s*번)?)(?![은는이가을를의와과에도])[ \\t]*[.:]?';
  // [가], [답], [A] 같은 머리표: 줄에 혼자 있거나 뒤에 : 가 올 때만
  return '(^|\\n)[ \\t]*[\\[(<【]\\s*' + e(h) + '\\s*[\\])>】][ \\t]*(?=[:：]|\\n|$)[:：]?';
}

/* ---------- 단답처럼 보이는 글 ---------- */
const MK = /([①-⑳]|[㉠-㉭]|[ⓐ-ⓩ]|\(\s*\d+\s*\)|\[\s*\d+\s*\])/;
function isShortText(t) {
  const first = t.split('\n')[0].trim();
  if (!first) return false;
  const sentences = (t.match(/[다요]\s*[.。]/g) || []).length;
  return t.replace(/\s/g, '').length <= 60 || (first.length <= 40 && sentences <= 2 && !/[다요]\.$/.test(first));
}
function quoted(t) { const r = []; let m; const re = /[‘'"“「]([^’'"”」]{1,40})[’'"”」]/g; while ((m = re.exec(t))) r.push(m[1].trim()); return r; }
function variants(k) {
  const v = new Set([k]);
  // '합리적(인) 의사 결정' → '합리적 의사 결정', '합리적인 의사 결정'
  if (/\(([^)]+)\)/.test(k)) { v.add(k.replace(/\(([^)]+)\)/g, '').replace(/\s+/g, ' ').trim()); v.add(k.replace(/\(([^)]+)\)/g, '$1')); }
  return [...v].filter(x => x.replace(/\s/g, '').length >= 1);
}
function kindOf(k) {
  const t = k.replace(/\s/g, '');
  if (/^(\([가-하]\)|[①-⑳]|[1-9])([,와과및]?(\([가-하]\)|[①-⑳]|[1-9]))*$/.test(t) && /[①-⑳(]|,/.test(t)) return 'set';
  if (/^[가-하](,[가-하])+$/.test(t)) return 'set';
  if (/^[-−]?\d+(\.\d+)?(\/\d+)?(개|명|원|점|가지|번|cm|m|%|배)?$/.test(t)) return 'num';
  return 'text';
}

/* ---------- 문항 하나 ---------- */
function buildItem(d) {
  const fix = FIX[d.id] || {};
  const model = String(d.model || ''), rub = d.rubric || [];
  const G = { v: 1, src: 'auto', total: 100, rubric: rub.map(r => ({ name: r.name, max: r.max })), elements: [], answers: [], form: {}, notes: [] };
  // 1) 문항 나눔
  let mp = modelParts(model);
  if (mp.length < 2) mp = [];
  // 단답 표지(①, ㉠ …)로만 나뉜 답은 문항 나눔이 아니라 단답 묶음
  const limTxt = d.limit || '';
  let parts = [];
  if (mp.length) {
    parts = mp.map(p => ({ id: partId(p.h), h: p.h, re: partReOf(p.h), text: p.text }));
    // 분량: "1-1: 400(±50)자, 1-2: …" / "1) 250자 내외, 2) …" / "(1) 350±50자"
    parts.forEach(p => {
      const esc = p.id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      const m = new RegExp('(?:^|[,\\s(])\\(?' + esc + '\\s*[):]?\\s*[:：]?\\s*([^,]+)').exec(limTxt.replace(/⑴/g, '(1)').replace(/⑵/g, '(2)'));
      const r = m && rangeOf(m[1]);
      if (r) { p.min = r[0]; p.max = r[1]; }
    });
  }
  let allR = rangeOf(limTxt);
  // '1) 400자 내외, 2) 400자 내외'처럼 여러 분량이 있는데 문항 머리표를 못 찾았으면 전체 분량은 합으로
  const segsR = limTxt.split(/[,，]/).map(rangeOf).filter(Boolean);
  if (segsR.length > 1 && !parts.some(p => p.min)) allR = [segsR.reduce((a, r) => a + r[0], 0), segsR.reduce((a, r) => a + r[1], 0)];
  G.parts = parts.map(p => { const o = { id: p.id, re: p.re }; if (p.min) { o.min = p.min; o.max = p.max; } return o; });
  if (!parts.some(p => p.min) && allR && !/단답|빈칸|단어|기호|음절|어절/.test(limTxt)) { G.form.limit_min = allR[0]; G.form.limit_max = allR[1]; }
  if (parts.length > 1 && !parts.some(p => p.min) && allR) { /* 전체 분량만 있는 나뉜 문항 */ G.form.limit_min = allR[0]; G.form.limit_max = allR[1]; }
  G.form.need_markers = parts.length > 1;
  // '찾아 쓰시오'처럼 제시문을 옮겨 쓰는 문항은 베끼기 검사를 하지 않음
  if (/찾아\s*(쓰|적|옮)|그대로\s*(쓰|옮)|골라\s*(쓰|적)|인용하여/.test(String(d.prompt || ''))) G.no_copy = true;
  // 2) 형식 항목
  const isForm = r => /(분량|표현|구성|형식|어법|맞춤법|완결성|문장력|어문)/.test(r.name) && !/[①-⑳㉠-㉭]|\(\d\)|요약|설명|분석|비교|평가|제시|해석|논증|추론|풀이|근거|이유/.test(r.name.replace(/구성·|·구성/g, ''));
  let fr = -1; rub.forEach((r, i) => { if (isForm(r) && (fr < 0 || r.max > rub[fr].max)) fr = i; });
  if (fr >= 0) { G.form.pts = rub[fr].max; G.form.rub = fr; G.rubric[fr].kind = 'form'; }
  // 3) 항목 → 문항 파트
  const partOfRub = r => {
    const n = r.name.trim(); let m;
    if (!parts.length) return null;
    for (const p of parts) {
      const id = p.id;
      if (/^\d+-\d+$/.test(id) && new RegExp('^\\[?(문제\\s*)?' + id.replace('-', '\\s*[-–]\\s*') + '(?!\\d)').test(n)) return p;
      if (/^\d+$/.test(id) && (new RegExp('^\\[?\\(\\s*' + id + '\\s*\\)').test(n) || new RegExp('^' + id + '\\)').test(n) || new RegExp('^(문제|문항|논제)\\s*' + id + '(?!\\d)').test(n))) return p;
      if (!/^\d/.test(id) && (n.startsWith('[' + p.h + ']') || n.startsWith('(' + p.h + ')') || n.startsWith(p.h + ' ') || n.startsWith(p.h + ')'))) return p;
    }
    return null;
  };
  // 4) 항목마다
  const sentsOf = (txt, base) => EG._.sentences(txt, 0, txt.length, base || '').map(s => s.t);
  const kp = (d.key_points || []).join(' ');
  let eid = 0, aid = 0;
  rub.forEach((r, ri) => {
    if (ri === fr) return;
    if ((fix.skip_rub || []).includes(ri)) return;
    const p = partOfRub(r), scopeTxt = p ? p.text : model, pid = p ? p.id : '';
    // 단답 항목?
    const shortLimit = /단답|빈칸|단어|기호|음절|어절|정답형|번호|구절|시행/.test(limTxt) || (d.target && d.target < 100);
    const nm = r.name.trim();
    const mk = (MK.exec(nm) || [])[1];
    if ((p && isShortText(p.text)) || (shortLimit && (mk || isShortText(scopeTxt)))) {
      const a = shortAnswer(r, ri, p, mk, model, d);
      if (a) { a.forEach(x => { x.id = 'k' + (++aid); G.answers.push(x); }); return; }
    }
    // 수리 풀이: 채점 기준의 식(=, >, <가 든 토막)을 개념으로, 예시 답안에 실제로 있는 식만
    if (/math/.test(d.id) || /풀이/.test(limTxt)) {
      const me = mathElement(r, ri, pid, scopeTxt, d);
      if (me) { me.id = 'e' + (++eid); G.elements.push(me); }
      return;   // 식을 못 찾은 풀이 항목은 규칙 요소를 만들지 않음(수준 비교로만 추정)
    }
    // 서술 요소
    const els = elementsFor(r, ri, pid, scopeTxt, kp, d);
    els.forEach(e => { e.id = 'e' + (++eid); G.elements.push(e); });
  });
  // 4-1) 동사 꼴로 뽑힌 개념어 다듬기: '돌아오지'→'돌아오', '잃고'→버림, '않았'→버림 (개념이 2개 아래로 줄면 요소를 버림)
  const JUNK = new Set(['않았', '안다', '쉽게', '지나치게', '들어', '좋아', '맞아', '삼아', '삼는', '삼지', '따지', '달려', '심어', '뜨고', '않는', '없는', '있는', '보는', '하는']);
  const VEND = /(고|아|어|서|야|게|던|았|었|며|려|여|하지|되지|오지|서지|겪지|하던|하며)$/;
  G.elements = G.elements.filter(e => {
    if (e.concepts.some(c => /[=<>]/.test(c[0]))) return true;
    const keep = [], pol = [];
    e.concepts.forEach((c, i) => {
      let w = c[0];
      if (JUNK.has(w)) return;
      if (VEND.test(w) && !SYNMAP[w]) { const st = w.replace(/(하지|되지|하던|하며)$/, '').replace(/.$/, ''); if (st.length < 2 || STOPW.has(st)) return; c = [st].concat(c.slice(1).filter(x => x !== w)); }
      keep.push(c); pol.push((e.pol || [])[i] || 0);
    });
    if (keep.length < 2) return false;
    e.concepts = keep; e.pol = pol; if (keep.length < 3) delete e.partial;
    return true;
  });
  // 5) 손질(fix)
  if (fix.answers_all) G.answers = fix.answers_all.map((a, i) => Object.assign({ id: 'k' + (i + 1) }, a));
  if (fix.elements_all) G.elements = fix.elements_all.map((e, i) => Object.assign({ id: 'e' + (i + 1) }, e));
  if (fix.drop) G.elements = G.elements.filter(e => !fix.drop.includes(e.id));
  if (fix.syn) G.elements.forEach(e => { const add = fix.syn[e.id]; if (add) add.forEach((ws, ci) => { if (ws && ws.length) e.concepts[ci] = [...new Set(e.concepts[ci].concat(ws))]; }); });
  if (fix.answers) fix.answers.forEach(fa => { const a = G.answers.find(x => x.id === fa.id); if (a) Object.assign(a, fa); });
  if (fix.extra_answers) fix.extra_answers.forEach(a => G.answers.push(a));
  if (fix.extra_elements) fix.extra_elements.forEach(e => G.elements.push(e));
  if (fix.parts) G.parts = fix.parts;
  if (fix.form) Object.assign(G.form, fix.form);
  // 단답·빈칸형 분량이면 서술 요소도 문장 조각(빈칸 채우기)을 인정
  if (/단답|빈칸|단어|구절|어절|음절|\d+자 내외\)|문장/.test(limTxt) || (d.target && d.target < 200)) G.elements.forEach(e => { e.frag = true; });
  if (!G.answers.length) delete G.answers;
  // 6) 수준별 예시 답안
  G.levels = levelsFor(G, d);
  return G;
}

/* 단답 항목 → answers[] */
function shortAnswer(r, ri, p, mk, model, d) {
  const nm = r.name.trim(), look = r.look || '';
  let seg = null, markers = [];
  if (p) { seg = p.text; markers = ['[' + p.h + ']', '(' + p.h + ')', p.h + ')', p.h + '.', p.h + ':']; if (/^[①-⑳㉠-㉭ⓐ-ⓩ]$/.test(p.h)) markers.push(p.h); if (/^\(?\d+\)?$/.test(p.h)) { const n = p.id; markers = ['[(' + n + ')]', '(' + n + ')', n + ')', n + '.', '⑴⑵⑶⑷⑸'[+n - 1] || '(' + n + ')']; } }
  if (mk) {
    // 예시 답안에서 그 표지가 붙은 줄
    const re = new RegExp('(?:^|\\n|[\\s,;])' + mk.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*[:：]?\\s*([^\\n]*)');
    const m = re.exec(p ? p.text : model);
    if (m) { seg = m[1]; markers = [mk]; const mm = /^\((\d+)\)$/.exec(mk); if (mm) markers = ['[(' + mm[1] + ')]', '(' + mm[1] + ')', mm[1] + ')', '⑴⑵⑶⑷⑸'[+mm[1] - 1] || mk]; }
    else if (!seg) return null;
  }
  if (seg == null) return null;
  let first = seg.split('\n')[0].replace(/^\s*(정답|답)\s*[:：]\s*/, '').trim();
  // 예시 답안 첫 줄이 다른 표지까지 품고 있으면 잘라냄 (ⓐ 이상, ⓑ 현실 → 하위 답 둘)
  const subs = first.match(/([ⓐ-ⓩ㉠-㉭])\s*[:：]?\s*([^ⓐ-ⓩ㉠-㉭,;/]+)/g);
  const out = [];
  if (subs && subs.length >= 2 && !(mk && /[ⓐ-ⓩ㉠-㉭]/.test(mk))) {
    const each = Math.round(r.max / subs.length * 10) / 10;
    subs.forEach(s => { const m = /([ⓐ-ⓩ㉠-㉭])\s*[:：]?\s*(.+)/.exec(s); const key = m[2].replace(/[,.;]\s*$/, '').trim(); out.push(mkAns(r, ri, nm + ' ' + m[1], each, [m[1]], key, look)); });
    return out;
  }
  if (!first) return null;
  if (first.length > 60 && !/[①-⑳]/.test(first)) return null;   // 단답이 아니라 서술
  return [mkAns(r, ri, nm, r.max, markers, first.replace(/[.。]$/, ''), look)];
}
function mkAns(r, ri, label, pts, markers, key, look) {
  const kind = kindOf(key);
  const keys = new Set(kind === 'set' ? [key] : variants(key));
  if (kind === 'text') {
    quoted(look).forEach(q => { if (q.length <= key.length + 12) variants(q).forEach(v => keys.add(v)); });
    // '또는' 으로 이어진 인정 답
    String(look).split(/\s+또는\s+|\s*\/\s*/).forEach(x => { const q = quoted(x)[0]; if (q) variants(q).forEach(v => keys.add(v)); });
    // 따옴표 안의 원문 시구를 그대로 답으로: 앞뒤 따옴표 제거
    [...keys].forEach(k => { const z = k.replace(/^[‘'"“「]|[’'"”」]$/g, ''); if (z !== k) keys.add(z); });
  }
  const a = { rub: ri, label: label.slice(0, 40), pts: pts, marker: markers, kind: kind, keys: [...keys].filter(k => k.replace(/\s/g, '').length > 0).slice(0, 8) };
  if (/부분\s*점수/.test(look) && !/부분\s*점수\s*없/.test(look)) a.note = '부분 점수 있음(채점 기준 참고)';
  return a;
}

/* 수리 풀이 요소 */
function mnorm(t) { return String(t).replace(/[−–—]/g, '-').replace(/×/g, '*').replace(/\s+/g, ''); }
function mathElement(r, ri, pid, scopeTxt, d) {
  const look = String(r.look || '').replace(/\s*([=<>≥≤+\-−→⇒])\s*/g, '$1'), M = mnorm(scopeTxt);
  const toks = (look.split(/[→⇒]/).join(' ').match(/[A-Za-z0-9√²³′'()+\-−\/=<>≥≤.,_^∫₀¹²³ₙ|]+/g) || []).map(t => t.replace(/[,.]$/, '')).filter(t => /[=<>≥≤]/.test(t) && !/^[=<>≥≤]|[=<>≥≤]$/.test(t) && mnorm(t).length >= 3);
  const ok = [...new Set(toks.map(mnorm))].filter(t => M.indexOf(t) >= 0);
  // 한국어 핵심어(진수 조건, 대칭축 …)
  const kw = stemsOf(r.name + ' ' + look).filter(x => /^[가-힣]{2,6}$/.test(x) && scopeTxt.replace(/\s/g, '').indexOf(x) >= 0 && !/(정답|구하|계산|결정|설정|조건|변형|성질|검토|확인|만족)$/.test(x));
  let concepts = [];
  if (ok.length) { concepts = ok.slice(-2).map(t => [t]); }
  else if (kw.length >= 2) concepts = kw.slice(0, 2).map(x => [x]);
  else return null;
  if (concepts.length === 1 && kw.length) concepts.unshift([kw[0]]);
  return { rub: ri, part: pid, label: (r.name.length > 26 ? r.name.slice(0, 26) + '…' : r.name), pts: r.max, concepts, pol: concepts.map(() => 0), window: 3, partial: concepts.length >= 2, hint: '채점 기준: ' + look.slice(0, 90) };
}

/* 서술 요소 → elements[] */
function elementsFor(r, ri, pid, scopeTxt, kp, d) {
  const q = (r.name + ' ' + (r.look || '')), qs = new Set(stemsOf(q)), ks = new Set(stemsOf(kp));
  const prompt = String(d.prompt || '');
  const sents = EG._.sentences(scopeTxt, 0, scopeTxt.length, '').map(s => s.t).filter(t => t.replace(/\s/g, '').length >= 8);
  if (!sents.length) return [];
  const scored = sents.map((t, i) => {
    const st = stemsOf(t); let sc = 0; const used = new Set();
    st.forEach(s => { if (used.has(s)) return; used.add(s); let w = 0; if (qs.has(s)) w += 2.2; else if ([...qs].some(x => x.length >= 2 && (x.includes(s) || s.includes(x)) && Math.min(x.length, s.length) >= 2)) w += 1.2; if (ks.has(s)) w += 0.6; sc += w * Math.min(3, idf(s)); });
    return { t, i, sc: sc / Math.sqrt(Math.max(4, used.size)), st: [...used] };
  }).sort((a, b) => b.sc - a.sc);
  // 같은 답안 안에서 여러 문장에 두루 나오는 말(인물 이름·주제어)은 요소를 가르는 힘이 약함
  const SF = {}; sents.forEach(t => { new Set(stemsOf(t)).forEach(x => { SF[x] = (SF[x] || 0) + 1; }); });
  const best = scored[0]; if (!best || best.sc < 1.4) return [];      // 기준과 맞는 예시 답안 문장이 뚜렷하지 않으면 만들지 않음
  const pick = [best]; const nmax = r.max >= 25 ? 3 : r.max >= 12 ? 2 : 1;
  for (const s of scored.slice(1)) { if (pick.length >= nmax) break; if (s.sc >= best.sc * 0.62 && s.sc >= 1.4) pick.push(s); }
  pick.sort((a, b) => a.i - b.i);
  const ws = pick.map(s => s.sc), wsum = ws.reduce((a, b) => a + b, 0);
  const out = []; let left = r.max;
  pick.forEach((s, k) => {
    let pts = k === pick.length - 1 ? left : Math.round(r.max * ws[k] / wsum * 2) / 2; left -= pts;
    const el = makeElement(s, qs, ks, d, ri, pid, pts, r, SF, sents.length, sents);
    if (el) out.push(el); else if (k === pick.length - 1 && out.length) out[out.length - 1].pts += pts;
  });
  // 못 만든 요소 몫은 만든 요소에 나눠 붙임
  const got = out.reduce((a, e) => a + e.pts, 0);
  if (out.length && got < r.max) { const add = (r.max - got) / out.length; out.forEach(e => { e.pts = Math.round((e.pts + add) * 10) / 10; }); }
  return out;
}
function makeElement(s, qs, ks, d, ri, pid, pts, r, SF, NS, ALL) {
  const prompt = String(d.prompt || '');
  const ps = new Set(stemsOf(prompt));
  // 개념 후보: 문장 속 어간 중 기준·핵심 요소와 겹치는 것, 드물게 쓰이는 것
  const VERBY = /(게|고|기|지|서|며|면|다|요|니|든|던|려|도록|싶|겠|었|았|였|어|아|러|여|해|므|으므|지만)$/, c_inq = {};
  const cand = s.st.filter(x => x.length >= 2 && !STOPW.has(x)).map(x => {
    const inQ = qs.has(x) || [...qs].some(y => y.length >= 2 && (y.includes(x) || x.includes(y)) && Math.min(x.length, y.length) >= 2);
    const inK = ks.has(x) || [...ks].some(y => y.length >= 3 && y.includes(x));
    // 채점 기준·핵심 요소에 나오는 말만 무게를 줌 (예시 답안에만 있는 말투·어휘는 다른 답안에 안 나올 수 있음)
    let w = Math.min(3, idf(x)) * (inQ || inK ? 1 : 0.3);
    if (qs.has(x)) w += 3; else if (inQ) w += 1.5;
    if (inK) w += 1.2;
    if (VERBY.test(x) && !qs.has(x)) w -= 2.5;
    c_inq[x] = inQ || inK;
    if (ps.has(x)) w -= 0.8;   // 논제에 이미 있는 말은 덜 중요
    if (x.length >= 3) w += 0.3;
    const sf = (SF && SF[x]) || 1; if (NS >= 4) w -= 1.1 * Math.max(0, sf - 1) * (4 / NS);
    return { x, w };
  }).sort((a, b) => b.w - a.w);
  const chosen = [];
  for (const c of cand) {
    if (chosen.length >= 3) break;
    if (c.w < 2.2) break;
    if (chosen.some(y => y.includes(c.x) || c.x.includes(y))) continue;
    chosen.push(c.x);
  }
  if (chosen.length < 2) return null;
  // 문장 안 순서대로
  chosen.sort((a, b) => s.t.indexOf(a) - s.t.indexOf(b));
  const concepts = chosen.map(x => { const g = new Set([x]); if (SYNMAP[x]) SYNMAP[x].forEach(y => g.add(y)); Object.keys(SYNMAP).forEach(k => { if (k.length >= 2 && x.length > k.length && x.startsWith(k) && !/^(사회|문제|인간|사람)$/.test(k)) SYNMAP[k].forEach(y => { if (y.length >= 2 && !/\s/.test(y)) g.add(y + x.slice(k.length)); }); }); return [...g].slice(0, 8); });
  // 극성: 예시 답안에서 부정이 붙어 있으면 -1, 마지막 개념은 부정되면 불인정(1)
  const pol = chosen.map((x, i) => {
    const at = s.t.indexOf(x); if (at < 0) return 0;
    if (i !== chosen.length - 1) return 0;
    if (EG._.negAfter(s.t, at + x.length, undefined, true)) return -1;   // 바로 뒤에 부정 → 부정이 붙어야 인정
    return EG._.negAfter(s.t, at + x.length) ? 0 : 1;                   // 절 끝 부정은 무엇을 부정하는지 불분명 → 극성 안 봄
  });
  const el = { rub: ri, part: pid, label: labelOf(r, chosen), pts: Math.round(pts * 10) / 10, concepts, pol, hint: hintOf(r, s.t) };
  if (chosen.length >= 3) el.partial = true;
  // 기준이 제시문을 가리키면 그 제시문 지칭을 요구
  const qr = EG._.refsIn(r.name + ' ' + (r.look || '')), sr = EG._.refsIn(s.t), need = Object.keys(qr).filter(l => sr[l]);
  if (need.length && need.length <= 3) el.require_ref = need;
  // 논제 문장만으로 인정되면(베끼기 위험) 개념을 하나 더 붙이거나 버림
  const test = (txt) => EG.grade(txt, { elements: [Object.assign({ id: 'x' }, el, { part: '' })] }).els[0].got >= el.pts * 0.99;
  if (test(prompt)) {
    const more = cand.find(c => !chosen.includes(c.x) && !chosen.some(y => y.includes(c.x) || c.x.includes(y)) && !ps.has(c.x) && c.w >= 1.5);
    if (!more) return null;
    el.concepts.push([more.x]); el.pol.push(0); el.partial = true;
    if (test(prompt)) return null;
  }
  // 같은 답안의 다른 문장만으로도 인정되면(요소끼리 겹침) 이 문장에만 있는 말로 바꿔 요소를 가름
  if (ALL && ALL.length > 1) {
    const other = ALL.filter(t => t !== s.t).join('\n');
    if (test(other)) {
      const uniq = cand.filter(c => !chosen.includes(c.x) && !chosen.some(y => y.includes(c.x) || c.x.includes(y)) && other.replace(/\s/g, '').indexOf(c.x) < 0 && c.w >= 1.2 && !VERBY.test(c.x)).slice(0, 4);
      let done = false;
      for (const u of uniq) {
        for (let j = el.concepts.length - 1; j >= 0 && !done; j--) {
          const keep = el.concepts[j], kp = el.pol[j];
          el.concepts[j] = [u.x]; el.pol[j] = 0;
          if (!test(other) && test(s.t) && !test(prompt)) { done = true; break; }
          el.concepts[j] = keep; el.pol[j] = kp;
        }
        if (done) break;
      }
      if (!done && uniq.length) { el.concepts.push([uniq[0].x]); el.pol.push(0); el.partial = true; if (test(other)) { el.concepts.pop(); el.pol.pop(); } }
      el.label = labelOf(r, el.concepts.map(c => c[0]));
    }
  }
  return el;
}
function labelOf(r, chosen) { const n = r.name.replace(/^\s*(\[[^\]]+\]|\(\d+\)|\d+\s*[-–]\s*\d+|[①-⑳㉠-㉭])\s*/, '').trim(); return (n.length > 26 ? n.slice(0, 26) + '…' : n) + ' — ' + chosen.slice(0, 3).join('·'); }
function hintOf(r, sent) { const t = sent.length > 90 ? sent.slice(0, 88) + '…' : sent; return '예시 답안처럼: “' + t + '”'; }

/* 수준별 예시 답안: 상=예시 답안, 중=요소 문장 절반을 뺀 글, 하=첫 문장들 + 일반론 */
function levelsFor(G, d) {
  const model = String(d.model || '');
  if (!model.trim()) return [];
  const lv = [{ lv: '상', score: 92, text: model }];   // 공개 데이터에는 '@model'(문항의 model 필드)로 줄여 담음
  const r = EG.grade(model, Object.assign({}, G, { levels: [] }));
  const sents = r.sents;
  const carry = {}; r.els.forEach(e => { if (e.got > 0) { (carry[e.sent] = carry[e.sent] || []).push(e); } });
  const elIdx = Object.keys(carry).map(Number).sort((a, b) => a - b);
  if (elIdx.length >= 2) {
    const drop = new Set(elIdx.filter((x, i) => i % 2 === 1));
    let lost = 0; drop.forEach(i => carry[i].forEach(e => { lost += e.pts; }));
    const mid = rebuild(model, sents, i => !drop.has(i));
    lv.push({ lv: '중', score: Math.max(30, Math.round(92 - lost * 1.05 - 4)), text: mid });
  }
  const firsts = new Set(); let lastPart = null;
  sents.forEach((s, i) => { if (s.part !== lastPart) { firsts.add(i); lastPart = s.part; } });
  const low = rebuild(model, sents, i => firsts.has(i) && !carry[i]) || '';
  const lowTxt = (low.trim() ? low + '\n' : '') + '이 문제는 여러 측면에서 생각해 볼 수 있다. 각자의 입장에 따라 다르게 볼 수 있으므로 서로의 의견을 존중하는 태도가 필요하다.';
  if (!(G.answers && G.answers.length && !G.elements.length)) lv.push({ lv: '하', score: 15, text: lowTxt });
  return lv;
}
function rebuild(model, sents, keep) {
  // 원래 줄바꿈·머리표를 살려서 남길 문장만 이어 붙임
  let out = '', last = 0;
  sents.forEach((s, i) => { const gap = model.slice(last, s.s); const hdr = gap.match(/\[[^\]\n]{1,14}\]/g); if (hdr) out += (out ? '\n' : '') + hdr.join('\n') + '\n'; else if (/\n/.test(gap) && out && !/\n$/.test(out)) out += '\n'; if (keep(i)) out += (out && !/\n$/.test(out) ? ' ' : '') + s.t; last = s.e; });
  return out.trim();
}

/* ---------- 실행 ---------- */
let nAuto = 0, nHand = 0, nEl = 0, nAns = 0, noData = [];
const summary = [];
ITEMS.forEach(d => {
  if (ONLY && d.id !== ONLY) return;
  const of = path.join(OUT, d.id + '.json');
  let G = null;
  if (fs.existsSync(of)) { const o = JSON.parse(fs.readFileSync(of, 'utf8')); if (o.src === 'hand') { G = o; nHand++; } }
  if (!G) { G = buildItem(d); fs.writeFileSync(of, JSON.stringify(G, null, 1)); nAuto++; }
  nEl += (G.elements || []).length; nAns += (G.answers || []).length;
  const cov = (G.rubric || []).map((r, i) => ({ i, has: (G.elements || []).some(e => e.rub === i) || (G.answers || []).some(a => a.rub === i) || (G.form && G.form.rub === i) }));
  const covPts = cov.filter(c => c.has).reduce((a, c) => a + (G.rubric[c.i].max || 0), 0);
  summary.push({ id: d.id, src: G.src, el: (G.elements || []).length, ans: (G.answers || []).length, cov: covPts });
  if (!covPts) noData.push(d.id);
  if (MERGE) {
    const pf = path.join(PUB, d.id + '.json'), P = JSON.parse(fs.readFileSync(pf, 'utf8'));
    const g = JSON.parse(JSON.stringify(G)); delete g.notes; (g.levels || []).forEach(l => { if (l.text === P.model) l.text = '@model'; });
    P.grade = g; fs.writeFileSync(pf, JSON.stringify(P));
  }
});
fs.writeFileSync(path.join(ROOT, 'build/exams/data/nonsul_grade_summary.json'), JSON.stringify(summary, null, 0));
console.log(JSON.stringify({ auto: nAuto, hand: nHand, elements: nEl, answers: nAns, noData: noData.length, avgCov: Math.round(summary.reduce((a, s) => a + s.cov, 0) / summary.length) }));
