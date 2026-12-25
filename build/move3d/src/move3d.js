// 이사 짐 3D 쌓기 — 짐 개수를 고르면 1톤·2.5톤·5톤 트럭 짐칸에 쌓아 보여 주고 몇 톤이 필요한지 추천.
// move3d-btn.js 가 「3D로 쌓아 보기」를 누를 때만 이 묶음을 불러와 window.HLMOVE3D.mount(el) 을 부른다.
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

// [이름, 설명, 길이, 폭, 높이(m), 색, 묶음]  — 흔한 크기 대략값
const KINDS = [
  ['소박스', '책·그릇 (40×30×30cm)', 0.40, 0.30, 0.30, 0xc8a273, '박스'],
  ['중박스', '옷·주방용품 (50×40×40cm)', 0.50, 0.40, 0.40, 0xc39a66, '박스'],
  ['대박스', '이불·가벼운 짐 (60×45×45cm)', 0.60, 0.45, 0.45, 0xbd935e, '박스'],
  ['냉장고', '양문형 (90×75×180cm)', 0.90, 0.75, 1.80, 0xe8eaf2, '가전'],
  ['김치냉장고', '스탠드형 (70×70×160cm)', 0.70, 0.70, 1.60, 0xdfe3ee, '가전'],
  ['세탁기', '드럼 (65×70×100cm)', 0.65, 0.70, 1.00, 0xf2f3f7, '가전'],
  ['TV', '포장 55인치 (130×15×80cm)', 1.30, 0.15, 0.80, 0x3a3f5c, '가전'],
  ['에어컨', '스탠드 (40×40×180cm)', 0.40, 0.40, 1.80, 0xf4f5f9, '가전'],
  ['침대 매트리스', '퀸 (200×150×30cm)', 2.00, 1.50, 0.30, 0xf1ece2, '가구'],
  ['소파', '3인 (200×90×85cm)', 2.00, 0.90, 0.85, 0x8a90c8, '가구'],
  ['옷장', '분해 1칸 (100×60×200cm)', 1.00, 0.60, 2.00, 0xd9c3a0, '가구'],
  ['책상', '(120×60×75cm)', 1.20, 0.60, 0.75, 0xc9ab7e, '가구'],
  ['식탁', '4인 (140×80×75cm)', 1.40, 0.80, 0.75, 0xb8946a, '가구'],
  ['책장', '(80×30×180cm)', 0.80, 0.30, 1.80, 0xcfb48b, '가구'],
];
const KINDS0 = KINDS;
const UPRIGHT = ['냉장고', '김치냉장고', '세탁기', '에어컨', 'TV']; // 가전은 세워서만
const TRUCKS = [['1톤', 2.8, 1.6, 1.7], ['2.5톤', 4.3, 2.1, 2.1], ['5톤', 6.2, 2.3, 2.4]]; // 짐칸 길이·폭·높이(m) 대략
const PRESETS = [['원룸', [10, 8, 4, 0, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1]], ['투룸', [15, 15, 8, 1, 0, 1, 1, 1, 1, 1, 2, 1, 1, 1]], ['30평대 가족', [25, 30, 15, 1, 1, 1, 2, 1, 2, 1, 4, 2, 1, 3]]];
const fmt = (n, d = 1) => Number(n).toLocaleString('ko-KR', { maximumFractionDigits: d });
const vol = (k) => k[2] * k[3] * k[4];

function pack(T, cnt, KINDS) {
  const [, L, W, H] = T, items = [];
  cnt.forEach((c, i) => { for (let k = 0; k < c; k++) items.push(i); });
  items.sort((a, b) => vol(KINDS[b]) - vol(KINDS[a]));
  const placed = [], left = []; let pts = [[0, 0, 0]];
  const hit = (x, y, z, l, w, h) => placed.some((p) => x < p.x + p.l - 1e-6 && x + l > p.x + 1e-6 && y < p.y + p.w - 1e-6 && y + w > p.y + 1e-6 && z < p.z + p.h - 1e-6 && z + h > p.z + 1e-6);
  const supported = (x, y, z, l, w) => { if (z < 1e-6) return true; let a = 0; for (const p of placed) { if (Math.abs(p.z + p.h - z) > 1e-6) continue; const ox = Math.max(0, Math.min(x + l, p.x + p.l) - Math.max(x, p.x)), oy = Math.max(0, Math.min(y + w, p.y + p.w) - Math.max(y, p.y)); a += ox * oy; } return a >= l * w * 0.7; };
  for (const i of items) {
    const k = KINDS[i], a = k[2], b = k[3], c = k[4];
    const ori = (k[7] || UPRIGHT.includes(k[0])) ? [[a, b, c], [b, a, c]] : [[a, b, c], [b, a, c], [a, c, b], [c, a, b], [b, c, a], [c, b, a]];
    let best = null;
    for (const [x, y, z] of pts) for (const [l, w, h] of ori) {
      if (x + l > L + 1e-6 || y + w > W + 1e-6 || z + h > H + 1e-6) continue;
      if (hit(x, y, z, l, w, h) || !supported(x, y, z, l, w)) continue;
      const sc = x * 100 + z * 10 + y;
      if (!best || sc < best.sc) best = { x, y, z, l, w, h, sc, i };
    }
    if (!best) { left.push(i); continue; }
    placed.push(best);
    pts = pts.filter((p) => !(p[0] === best.x && p[1] === best.y && p[2] === best.z));
    pts.push([best.x + best.l, best.y, best.z], [best.x, best.y + best.w, best.z], [best.x, best.y, best.z + best.h]);
  }
  return { placed, left };
}

function mount(el) {
  const BASE = KINDS0; const KK = BASE.map((k) => k.slice()); const cnt = KK.map(() => 0); PRESETS[1][1].forEach((v, i) => { cnt[i] = v; });
  let truck = -1; // -1 = 자동 추천
  el.innerHTML =
    '<div class="mv3-grid"><div><div class="mv3-stage"><div class="mv3-trk">' +
    '<button type="button" data-t="-1" aria-pressed="true">자동 추천</button>' + TRUCKS.map((t, i) => '<button type="button" data-t="' + i + '" aria-pressed="false">' + t[0] + '</button>').join('') +
    '</div><span class="mv3-hint">' + (matchMedia('(pointer: coarse)').matches ? '끌어서 돌리기 · 두 손가락으로 확대' : '끌어서 돌리기 · 휠로 확대') + '</span></div><div class="mv3-sum" role="status"></div></div>' +
    '<div class="mv3-side"><p class="mv3-sub">집 크기를 먼저 누르면 짐 개수가 채워져요. 그다음 +/−로 고치세요.</p><div class="mv3-pre">' +
    PRESETS.map((p, i) => '<button type="button" data-p="' + i + '">' + p[0] + '</button>').join('') + '</div>' +
    '<div class="mv3-list"></div>' +
    '<details class="mv3-add"><summary>내 짐 크기 직접 넣기</summary><div class="mv3-addf"><label>이름<input data-a="n" maxlength="20" placeholder="예: 안마의자"></label><div class="mv3-3"><label>가로(cm)<input data-a="l" type="number" min="1" inputmode="decimal"></label><label>세로(cm)<input data-a="w" type="number" min="1" inputmode="decimal"></label><label>높이(cm)<input data-a="h" type="number" min="1" inputmode="decimal"></label></div><div class="mv3-3"><label>개수<input data-a="c" type="number" min="1" value="1"></label><label class="mv3-chk"><input data-a="u" type="checkbox"> 세워서만 싣기</label></div><button type="button" data-add>짐 추가</button><p class="mv3-err" hidden></p></div></details>' +
    '<p class="mv3-nt">짐 크기와 짐칸 크기(1톤 2.8×1.6×1.7m, 2.5톤 4.3×2.1×2.1m, 5톤 6.2×2.3×2.4m)는 흔한 대략값이에요. 실제 견적은 이삿짐센터에 확인하세요.</p></div></div>';
  const KINDS = KK, list = el.querySelector('.mv3-list'), cm = (m) => fmt(m * 100, 0);
  const label = (k) => String(k[1]).replace(/\s*\([^)]*\)\s*$/, '');
  const escH = (t) => String(t).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  function renderList() {
    const groups = [...new Set(KINDS.map((k) => k[6]))];
    list.innerHTML = groups.map((g) => '<div class="mv3-grp">' + escH(g) + '</div>' + KINDS.map((k, i) => (k[6] !== g ? '' :
      '<div class="mv3-it"><span>' + escH(k[0]) + '<small>' + (label(k) ? escH(label(k)) + ' · ' : '') + cm(k[2]) + '×' + cm(k[3]) + '×' + cm(k[4]) + 'cm <button type="button" class="mv3-ed" data-e="' + i + '" aria-expanded="false">크기 바꾸기</button></small></span>' +
      '<div class="mv3-n"><button type="button" data-i="' + i + '" data-d="-1" aria-label="' + escH(k[0]) + ' 빼기">−</button><output data-c="' + i + '">' + cnt[i] + '</output><button type="button" data-i="' + i + '" data-d="1" aria-label="' + escH(k[0]) + ' 더하기">+</button></div></div>' +
      '<div class="mv3-edf" data-f="' + i + '" hidden><label>가로<input type="number" min="1" data-k="' + i + '" data-j="2" value="' + Math.round(k[2] * 100) + '"></label><label>세로<input type="number" min="1" data-k="' + i + '" data-j="3" value="' + Math.round(k[3] * 100) + '"></label><label>높이<input type="number" min="1" data-k="' + i + '" data-j="4" value="' + Math.round(k[4] * 100) + '"></label><span>cm</span></div>')).join('')).join('');
  }
  renderList();
  const stage = el.querySelector('.mv3-stage'), sum = el.querySelector('.mv3-sum');
  const r = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2)); r.shadowMap.enabled = true; stage.prepend(r.domElement);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, 1, 0.05, 200);
  const ctl = new OrbitControls(cam, r.domElement); ctl.enableDamping = true;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x9aa0c8, 1.1));
  const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(5, 9, 4); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8 }); scene.add(sun);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ color: 0xe9e7e1, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const truckG = new THREE.Group(), cargoG = new THREE.Group(); scene.add(truckG); scene.add(cargoG);
  const fit = () => { const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return; r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); };
  const ro = new ResizeObserver(fit); ro.observe(stage); fit();
  const clear = (g) => { g.children.slice().forEach((c) => { g.remove(c); c.traverse((m) => { if (m.geometry) m.geometry.dispose(); if (m.material) m.material.dispose(); }); }); };

  // 트럭: 한국 흔한 화물차(포터·봉고·마이티) 느낌 — 흰 캡, 앞유리, 그릴·전조등, 사이드미러, 바퀴 휠, 짐칸 난간
  const M = (c, o) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: 0.55, metalness: 0.05 }, o || {}));
  const add = (g, geo, mat, x, y, z, rx, ry, rz) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); if (rx || ry || rz) m.rotation.set(rx || 0, ry || 0, rz || 0); m.castShadow = true; m.receiveShadow = true; g.add(m); return m; };
  function rounded(w, h, d, r) { // 모서리 둥근 상자 (캡 몸통)
    const sh = new THREE.Shape(), x = -w / 2, y = -h / 2;
    sh.moveTo(x + r, y); sh.lineTo(x + w - r, y); sh.quadraticCurveTo(x + w, y, x + w, y + r); sh.lineTo(x + w, y + h - r); sh.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    sh.lineTo(x + r, y + h); sh.quadraticCurveTo(x, y + h, x, y + h - r); sh.lineTo(x, y + r); sh.quadraticCurveTo(x, y, x + r, y);
    const g = new THREE.ExtrudeGeometry(sh, { depth: d, bevelEnabled: true, bevelSize: 0.04, bevelThickness: 0.04, bevelSegments: 3, curveSegments: 8 }); g.translate(0, 0, -d / 2); return g;
  }
  const floorOf = (T) => (T[0] !== '1톤' ? 1.05 : 0.9);
  function drawTruck(T) {
    clear(truckG); const [name, L, W, H] = T, big = name !== '1톤', floor = floorOf(T);
    const white = M(0xf4f5f8), dark = M(0x1d2030, { roughness: 0.9 }), metal = M(0xb9bdcc, { metalness: 0.6, roughness: 0.35 }), glassM = M(0x2a3150, { roughness: 0.08, metalness: 0.2 }), rail = M(0x9aa0b4, { metalness: 0.4, roughness: 0.4 });
    // 짐칸 바닥·난간(카고)
    add(truckG, new THREE.BoxGeometry(L + 0.08, 0.1, W + 0.08), M(0x8b8f9e), 0, floor - 0.05, 0);
    const rh = 0.42; [[0, W / 2], [0, -W / 2]].forEach(([x, z]) => add(truckG, new THREE.BoxGeometry(L, rh, 0.04), rail, x, floor + rh / 2, z));
    add(truckG, new THREE.BoxGeometry(0.04, rh, W), rail, -L / 2, floor + rh / 2, 0);
    add(truckG, new THREE.BoxGeometry(0.06, H, W), M(0x9aa0b4, { metalness: 0.3 }), L / 2 + 0.03, floor + H / 2, 0); // 앞 보호판
    // 짐칸 가이드(투명 상자 + 선)
    const guide = new THREE.Mesh(new THREE.BoxGeometry(L, H, W), new THREE.MeshBasicMaterial({ color: 0x6a6fd6, transparent: true, opacity: 0.06, depthWrite: false })); guide.position.set(0, floor + H / 2, 0); truckG.add(guide);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(L, H, W)), new THREE.LineDashedMaterial({ color: 0x6a6fd6, dashSize: 0.12, gapSize: 0.08 })); e.computeLineDistances(); e.position.copy(guide.position); truckG.add(e);
    // 차대
    add(truckG, new THREE.BoxGeometry(L + 1.9, 0.18, W * 0.55), dark, 0.5, floor - 0.22, 0);
    // 캡
    const cw = big ? 1.75 : 1.5, ch = big ? 1.9 : 1.6, cx = L / 2 + 0.12 + cw / 2, cy = floor - 0.25 + ch / 2;
    const cab = add(truckG, rounded(cw, ch, W + 0.06, 0.22), white, cx, cy, 0); cab.castShadow = true;
    add(truckG, new THREE.BoxGeometry(0.06, ch * 0.42, W - 0.18), glassM, cx + cw / 2 + 0.03, cy + ch * 0.18, 0, 0, 0, -0.18); // 앞유리
    [1, -1].forEach((sd) => {
      add(truckG, new THREE.BoxGeometry(cw * 0.55, ch * 0.34, 0.04), glassM, cx + cw * 0.12, cy + ch * 0.2, sd * (W / 2 + 0.07)); // 옆 유리
      add(truckG, new THREE.BoxGeometry(0.04, 0.24, 0.12), dark, cx + cw / 2 - 0.05, cy + ch * 0.14, sd * (W / 2 + 0.25)); // 사이드미러
      add(truckG, new THREE.BoxGeometry(0.03, 0.03, 0.2), dark, cx + cw / 2 - 0.05, cy + ch * 0.14, sd * (W / 2 + 0.13));
      add(truckG, new THREE.BoxGeometry(0.05, 0.12, 0.26), M(0xfff6d8, { emissive: 0x3a3420 }), cx + cw / 2 + 0.05, floor - 0.02, sd * (W / 2 - 0.22)); // 전조등
      add(truckG, new THREE.BoxGeometry(0.02, 0.02, cw * 0.5), dark, cx - cw * 0.05, cy - ch * 0.05, sd * (W / 2 + 0.05), 0, Math.PI / 2, 0); // 문 선
    });
    add(truckG, new THREE.BoxGeometry(0.05, 0.22, W * 0.5), dark, cx + cw / 2 + 0.05, floor - 0.02, 0); // 그릴
    add(truckG, new THREE.BoxGeometry(0.16, 0.2, W + 0.1), M(0x2c3040, { roughness: 0.7 }), cx + cw / 2 + 0.02, floor - 0.32, 0); // 범퍼
    // 바퀴: 타이어 + 휠
    const wr = big ? 0.46 : 0.38, tire = new THREE.CylinderGeometry(wr, wr, 0.28, 28), rim = new THREE.CylinderGeometry(wr * 0.58, wr * 0.58, 0.3, 20);
    const axles = big ? [-L / 2 + 0.9, -L / 2 + 0.9 + wr * 2.3, cx] : [-L / 2 + 0.75, cx];
    axles.forEach((x) => [1, -1].forEach((sd) => {
      add(truckG, tire, M(0x1b1d26, { roughness: 0.95 }), x, wr, sd * (W / 2 - 0.12), Math.PI / 2);
      add(truckG, rim, metal, x, wr, sd * (W / 2 - 0.12), Math.PI / 2);
    }));
    const k = cam.aspect < 1 ? 1.55 : 1; ctl.target.set(0.6, floor + H / 2, 0); cam.position.set(0.6 + (L * 0.9 + 2.6) * k, floor + H / 2 + (H + 2.2) * k, (W + 5.4) * k);
  }
  let anim = [];
  const total = () => cnt.reduce((s, c, i) => s + c * vol(KINDS[i]), 0);
  function update() {
    el.querySelectorAll('[data-c]').forEach((o) => { o.textContent = cnt[+o.dataset.c]; });
    let ti = truck;
    if (ti < 0) { ti = TRUCKS.length - 1; for (let i = 0; i < TRUCKS.length; i++) { const p = pack(TRUCKS[i], cnt, KINDS), v = TRUCKS[i][1] * TRUCKS[i][2] * TRUCKS[i][3]; if (!p.left.length && total() / v <= 0.85) { ti = i; break; } } }
    const T = TRUCKS[ti], res = pack(T, cnt, KINDS); drawTruck(T);
    el.querySelectorAll('[data-t]').forEach((b) => b.setAttribute('aria-pressed', String(+b.dataset.t === truck)));
    clear(cargoG); anim = []; const [, L, W] = T, floor = floorOf(T), now = performance.now();
    res.placed.forEach((p, n) => {
      const k = KINDS[p.i], g = new THREE.BoxGeometry(p.l - 0.01, p.h - 0.01, p.w - 0.01);
      const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: k[5], roughness: 0.85 })); m.castShadow = true; m.receiveShadow = true;
      m.add(new THREE.LineSegments(new THREE.EdgesGeometry(g), new THREE.LineBasicMaterial({ color: k[6] === '박스' ? 0x8a6a42 : 0x6a6fd6, transparent: true, opacity: 0.6 })));
      const ty = floor + p.z + p.h / 2; m.position.set(-L / 2 + p.x + p.l / 2, ty + 3, -W / 2 + p.y + p.w / 2); cargoG.add(m);
      anim.push({ m, ty, t0: now + Math.min(n, 120) * 30 });
    });
    const big5 = [TRUCKS[2][1], TRUCKS[2][2], TRUCKS[2][3]].sort((a, b) => b - a), tooBig = KINDS.filter((k, i) => cnt[i] > 0 && [k[2], k[3], k[4]].sort((a, b) => b - a).some((d, j) => d > big5[j] + 1e-9)).map((k) => k[0]);
    if (!cnt.some((c) => c > 0)) { sum.innerHTML = '<div>짐을 하나 이상 골라 주세요.</div>'; return; }
    const v = total(), cap = T[1] * T[2] * T[3], pct = (v / cap) * 100, auto = truck < 0, names = {};
    res.left.forEach((i) => { names[KINDS[i][0]] = (names[KINDS[i][0]] || 0) + 1; });
    sum.innerHTML = '<div>' + (auto ? '추천 트럭' : '고른 트럭') + '</div><div class="mv3-big">' + T[0] + ' 트럭' + (auto && res.left.length ? ' 1대로는 부족해요 — 트럭 2대가 필요할 수 있어요' : '') + '</div>' +
      '<div class="mv3-meter' + (pct > 100 || res.left.length ? ' over' : '') + '"><i style="width:' + Math.min(100, pct) + '%"></i></div>' +
      '<p>짐 부피 약 ' + fmt(v, 1) + '㎥ · 짐칸 약 ' + fmt(cap, 1) + '㎥ · ' + fmt(pct, 0) + '% 참</p>' +
      '<p>짐 ' + (res.placed.length + res.left.length) + '개 중 ' + res.placed.length + '개 실음' + (pct > 85 && !res.left.length ? ' · 85%가 넘어서 실제로는 빠듯할 수 있어요' : '') + '</p>' +
      (tooBig.length ? '<p class="mv3-left">어느 트럭 짐칸(가장 큰 5톤: 6.2×2.3×2.4m)보다도 큰 짐: ' + tooBig.map(escH).join(', ') + ' — 분해하거나 따로 옮겨야 해요</p>' : '') + (res.left.length ? '<p class="mv3-left">안 들어간 짐: ' + Object.entries(names).map(([a, b]) => escH(a) + ' ' + b + '개').join(', ') + '</p>' : '');
  }
  const onClick = (e) => {
    const b = e.target.closest('button'); if (!b || !el.contains(b)) return;
    if (b.dataset.i != null) { const i = +b.dataset.i; cnt[i] = Math.max(0, Math.min(60, cnt[i] + +b.dataset.d)); update(); }
    else if (b.dataset.p != null) { PRESETS[+b.dataset.p][1].forEach((v, i) => { cnt[i] = v; }); update(); }
    else if (b.dataset.t != null) { truck = +b.dataset.t; update(); }
    else if (b.dataset.e != null) { const f = el.querySelector('[data-f="' + b.dataset.e + '"]'); f.hidden = !f.hidden; b.setAttribute('aria-expanded', String(!f.hidden)); }
    else if (b.hasAttribute('data-add')) {
      const g = (a) => el.querySelector('[data-a="' + a + '"]'), err = el.querySelector('.mv3-err');
      const nm = g('n').value.trim() || '내 짐', l = +g('l').value, w = +g('w').value, h = +g('h').value, c = Math.max(1, Math.min(60, Math.round(+g('c').value || 1)));
      if (!(l > 0 && w > 0 && h > 0) || [l, w, h].sort((a, b) => b - a).some((d, j) => d > [620, 240, 230][j])) { err.textContent = '가로·세로·높이를 cm로 넣어 주세요. 가장 큰 5톤 짐칸(620×230×240cm)에 들어가는 크기까지 돼요.'; err.hidden = false; return; }
      err.hidden = true; KINDS.push([nm, '', l / 100, w / 100, h / 100, 0xa9b0e6, '내 짐', g('u').checked]); cnt.push(c);
      ['n', 'l', 'w', 'h'].forEach((a) => { g(a).value = ''; }); g('c').value = 1; g('u').checked = false; renderList(); update();
    }
  };
  const onInput = (e) => { const t = e.target; if (t.dataset.k == null) return; const v = +t.value; t.setCustomValidity(v > 0 && v <= 620 ? '' : '1~620cm'); if (!(v > 0) || v > 620) { t.reportValidity && t.reportValidity(); return; } KINDS[+t.dataset.k][+t.dataset.j] = v / 100; clearTimeout(onInput.t); onInput.t = setTimeout(() => { const keep = [...el.querySelectorAll('.mv3-edf:not([hidden])')].map((f) => f.dataset.f); const foc = t.dataset.k + ':' + t.dataset.j; renderList(); keep.forEach((i) => { el.querySelector('[data-f="' + i + '"]').hidden = false; el.querySelector('[data-e="' + i + '"]').setAttribute('aria-expanded', 'true'); }); const n = el.querySelector('[data-k="' + foc.split(':')[0] + '"][data-j="' + foc.split(':')[1] + '"]'); if (n) { n.focus(); const L = n.value.length; try { n.setSelectionRange(L, L); } catch (x) {} } update(); }, 400); };
  el.addEventListener('input', onInput);
  el.addEventListener('click', onClick);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let raf = 0, seen = true; const io = new IntersectionObserver((e) => { seen = e[0].isIntersecting; }); io.observe(stage);
  const loop = (now) => { raf = requestAnimationFrame(loop); if (!seen) return; for (const a of anim) { const t = reduce ? 1 : Math.min(1, Math.max(0, (now - a.t0) / 380)), e = 1 - (1 - t) ** 3; a.m.position.y = a.ty + 3 * (1 - e); a.m.visible = t > 0; } ctl.update(); r.render(scene, cam); };
  update(); raf = requestAnimationFrame(loop);
  return { unmount() { cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); el.removeEventListener('click', onClick); el.removeEventListener('input', onInput); clear(truckG); clear(cargoG); ctl.dispose(); r.dispose(); try { r.forceContextLoss(); } catch (e) {} el.innerHTML = ''; } };
}
window.HLMOVE3D = { mount };
