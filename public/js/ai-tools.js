/* AI coloring page maker + AI art maker (arttripstudio.com/tools/ai-coloring, /tools/ai-art).
   The image comes straight back from /api/ai/generate; cleanup, upscaling and PDFs are made here in the browser. */
(function () {
  var root = document.getElementById('ait'); if (!root) return;
  var app = document.getElementById('ait-app'), tool = root.dataset.tool, lang = root.dataset.lang || 'en';
  var S = {
    en: { ph: tool === 'color' ? 'What should the coloring page show? e.g. a cat sleeping in a teacup' : 'Describe your picture, e.g. a quiet harbour at sunset with fishing boats',
      ex: 'Ideas', go: tool === 'color' ? 'Make coloring page' : 'Paint it', again: 'Try another version', level: 'Detail', simple: 'Simple (kids)', medium: 'Medium', detailed: 'Detailed (adults)',
      orient: 'Page', port: 'Portrait', land: 'Landscape', style: 'Style', ratio: 'Shape', quality: 'Quality', hq: 'Best quality (high resolution)', draft: 'Quick draft',
      left: function (n, l) { return 'Free today: ' + n + ' of ' + l + ' left'; }, leftM: function (n, l) { return 'Today: ' + n + ' of ' + l + ' left'; },
      wait: 'Drawing… this takes about 10–30 seconds', clean: 'Cleaning up lines for print…', up: 'Upscaling for print…',
      png: 'PNG', pdfA4: 'PDF · A4', pdfLt: 'PDF · Letter', orig: 'Download image', print: 'Print size (2× upscale)', poster: 'Poster PDF',
      blocked: { unsafe: 'Sorry, we can’t make that picture. Please keep it family-friendly — no nudity, violence, gore or hate.', sexual: 'Sorry, we can’t make sexual or revealing pictures.', minor: 'Sorry, we can’t make that picture of children.', violence: 'Sorry, we can’t make violent or gory pictures.', hate: 'Sorry, we can’t make that picture.', real_person: 'Sorry, we can’t draw real, identifiable people. Try a general description instead (e.g. “a grandmother knitting”).', copyright: 'Sorry, we can’t draw famous characters or brands — they belong to their owners. Try an original idea (e.g. “a little yellow electric mouse” → “a cheerful hamster”).', other: 'Sorry, we can’t make that picture. Please try a different idea.' },
      quota: function (l) { return 'You have used today’s ' + l + ' free images. Come back tomorrow (resets 09:00 KST / 00:00 UTC).'; },
      global: 'Our AI studio has reached today’s limit. Please try again tomorrow.', slow: function (s) { return 'Please wait ' + s + ' seconds before the next image.'; }, busy: 'The AI is busy right now. Please try again in a moment.', empty: 'Please describe a picture first.',
      tip: tool === 'color' ? 'Tip: one clear subject with a simple setting gives the best coloring pages.' : 'Tip: describe the subject, place, time of day and mood. The style is added for you.',
      note: 'Made with AI. Images are not stored on our server — download the ones you like. Personal and classroom use is free.', made: 'Your picture' },
    ko: { ph: tool === 'color' ? '어떤 도안을 만들까요? 예: 찻잔 속에서 잠든 고양이' : '그리고 싶은 장면을 적어 주세요. 예: 해 질 녘 고깃배가 있는 조용한 항구',
      ex: '예시', go: tool === 'color' ? '도안 만들기' : '그림 그리기', again: '다른 버전으로 다시', level: '난이도', simple: '쉬움 (어린이)', medium: '보통', detailed: '세밀 (어른)',
      orient: '용지 방향', port: '세로', land: '가로', style: '스타일', ratio: '비율', quality: '품질', hq: '최고 품질 (고해상도)', draft: '빠른 초안',
      left: function (n, l) { return '오늘 무료 ' + l + '장 중 ' + n + '장 남음'; }, leftM: function (n, l) { return '오늘 ' + l + '장 중 ' + n + '장 남음'; },
      wait: '그리는 중… 10~30초쯤 걸려요', clean: '인쇄용으로 선을 다듬는 중…', up: '인쇄용으로 크게 만드는 중…',
      png: 'PNG', pdfA4: 'PDF · A4', pdfLt: 'PDF · 레터', orig: '그림 내려받기', print: '인쇄용 크기 (2배 확대)', poster: '포스터 PDF',
      blocked: { unsafe: '죄송해요, 그 그림은 만들 수 없어요. 노출·폭력·잔인한 장면·혐오 표현이 없는 그림으로 부탁드려요.', sexual: '죄송해요, 선정적이거나 노출이 있는 그림은 만들 수 없어요.', minor: '죄송해요, 아이가 나오는 그런 그림은 만들 수 없어요.', violence: '죄송해요, 폭력적이거나 잔인한 그림은 만들 수 없어요.', hate: '죄송해요, 그 그림은 만들 수 없어요.', real_person: '죄송해요, 실제 인물(연예인·정치인 등)은 그릴 수 없어요. "뜨개질하는 할머니"처럼 일반적인 인물로 적어 주세요.', copyright: '죄송해요, 유명 캐릭터나 브랜드는 저작권이 있어서 그릴 수 없어요. "노란 우비를 입은 아기 펭귄"처럼 나만의 아이디어로 적어 주세요.', other: '죄송해요, 그 그림은 만들 수 없어요. 다른 아이디어로 시도해 주세요.' },
      quota: function (l) { return '오늘 무료 ' + l + '장을 모두 사용했어요. 내일 오전 9시에 다시 채워져요.'; },
      global: '오늘 AI 스튜디오 사용량이 모두 찼어요. 내일 다시 이용해 주세요.', slow: function (s) { return s + '초 뒤에 다음 그림을 만들 수 있어요.'; }, busy: 'AI가 지금 바빠요. 잠시 후 다시 시도해 주세요.', empty: '먼저 그림 설명을 적어 주세요.',
      tip: tool === 'color' ? '팁: 주인공 하나와 단순한 배경을 적으면 색칠하기 좋은 도안이 나와요.' : '팁: 무엇을, 어디서, 언제(시간·계절), 어떤 분위기인지 적어 주세요. 스타일은 자동으로 더해져요.',
      note: 'AI로 만든 그림이에요. 서버에 저장하지 않으니 마음에 드는 그림은 꼭 내려받으세요. 개인·수업용으로 자유롭게 쓸 수 있어요.', made: '완성된 그림' },
    ja: { ph: tool === 'color' ? 'どんなぬりえにしますか？ 例：ティーカップの中で眠る猫' : '描きたい場面を書いてください。例：夕暮れの静かな港と漁船',
      ex: '例', go: tool === 'color' ? 'ぬりえをつくる' : '絵を描く', again: '別のバージョンをつくる', level: '難しさ', simple: 'かんたん（子ども）', medium: 'ふつう', detailed: '細かい（大人）',
      orient: '用紙の向き', port: '縦', land: '横', style: 'スタイル', ratio: '比率', quality: '品質', hq: '最高品質（高解像度）', draft: 'クイック下書き',
      left: function (n, l) { return '今日の無料枠：' + l + '枚中 残り' + n + '枚'; }, leftM: function (n, l) { return '今日：' + l + '枚中 残り' + n + '枚'; },
      wait: '描いています…10〜30秒ほどかかります', clean: '印刷用に線を整えています…', up: '印刷用に拡大しています…',
      png: 'PNG', pdfA4: 'PDF · A4', pdfLt: 'PDF · レター', orig: '画像をダウンロード', print: '印刷サイズ（2倍拡大）', poster: 'ポスターPDF',
      blocked: { unsafe: '申し訳ありません、その絵はつくれません。露出・暴力・残酷な表現・差別のない内容でお願いします。', sexual: '申し訳ありません、性的・露出のある絵はつくれません。', minor: '申し訳ありません、子どものそのような絵はつくれません。', violence: '申し訳ありません、暴力的・残酷な絵はつくれません。', hate: '申し訳ありません、その絵はつくれません。', real_person: '申し訳ありません、実在の人物は描けません。「編み物をするおばあさん」のように一般的な人物で書いてください。', copyright: '申し訳ありません、有名キャラクターやブランドは著作権があるため描けません。オリジナルのアイデアでお試しください。', other: '申し訳ありません、その絵はつくれません。別のアイデアでお試しください。' },
      quota: function (l) { return '今日の無料' + l + '枚を使い切りました。明日（日本時間9時）にまた使えます。'; },
      global: '本日のAIスタジオの利用上限に達しました。明日またお試しください。', slow: function (s) { return s + '秒後に次の絵をつくれます。'; }, busy: 'AIが混み合っています。少し後でお試しください。', empty: 'まず絵の説明を書いてください。',
      tip: tool === 'color' ? 'ヒント：主役をひとつ、背景はシンプルに書くと塗りやすいぬりえになります。' : 'ヒント：何を・どこで・いつ・どんな雰囲気かを書いてください。スタイルは自動で加わります。',
      note: 'AIでつくった絵です。サーバーには保存しないので、気に入った絵はダウンロードしてください。個人・授業での利用は自由です。', made: '完成した絵' },
  }[lang] || null;
  if (!S) return;
  var EX = {
    color: { en: ['a cat sleeping in a teacup', 'a lighthouse by the sea with seagulls', 'a Korean hanok village in snow', 'a dinosaur family in a jungle', 'a bouquet of roses and peonies', 'a hot air balloon over mountains'],
      ko: ['찻잔 속에서 잠든 고양이', '갈매기가 나는 바닷가 등대', '눈 내린 한옥 마을', '정글 속 공룡 가족', '장미와 작약 꽃다발', '산 위를 나는 열기구'],
      ja: ['ティーカップの中で眠る猫', 'カモメが飛ぶ海辺の灯台', '雪の古い日本の町並み', 'ジャングルの恐竜の家族', 'バラと芍薬の花束', '山の上を飛ぶ気球'] },
    art: { en: ['a quiet harbour at sunset with fishing boats', 'a cherry blossom path along a river in spring', 'a cosy reading corner with a cat by a rainy window', 'a red fox in a snowy birch forest', 'lavender fields and a stone farmhouse in Provence', 'Mount Fuji above a sea of clouds at dawn'],
      ko: ['해 질 녘 고깃배가 있는 조용한 항구', '봄날 강가의 벚꽃길', '비 오는 창가에서 고양이와 책 읽는 구석', '눈 덮인 자작나무 숲의 붉은 여우', '프로방스의 라벤더 밭과 돌집', '새벽 구름바다 위의 후지산'],
      ja: ['夕暮れの漁船が浮かぶ静かな港', '春の川沿いの桜並木', '雨の窓辺で猫と読書する片隅', '雪の白樺林にいる赤いキツネ', 'プロヴァンスのラベンダー畑と石の家', '夜明けの雲海に浮かぶ富士山'] },
  };
  var RAT = [['3:4', '3:4'], ['a', 'A4'], ['2:3', '2:3'], ['1:1', '1:1'], ['4:3', '4:3'], ['3:2', '3:2'], ['16:9', '16:9'], ['9:16', '9:16']];
  var st = { level: 'medium', orient: 'port', style: 'oil', ratio: '3:4', quality: 'hq' }, q = { used: 0, limit: 3, member: false };
  var h = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var seg = function (name, opts) { return '<div class="ait-seg" data-k="' + name + '">' + opts.map(function (o) { return '<button type="button" data-v="' + o[0] + '"' + (st[name] === o[0] ? ' aria-pressed="true"' : '') + '>' + h(o[1]) + '</button>'; }).join('') + '</div>'; };
  var opts = tool === 'color'
    ? '<div class="ait-opt"><b>' + S.level + '</b>' + seg('level', [['simple', S.simple], ['medium', S.medium], ['detailed', S.detailed]]) + '</div><div class="ait-opt"><b>' + S.orient + '</b>' + seg('orient', [['port', S.port], ['land', S.land]]) + '</div>'
    : '<div class="ait-opt"><b>' + S.style + '</b>' + seg('style', Object.keys(window.AIT_STYLES || {}).map(function (k) { return [k, window.AIT_STYLES[k]]; })) + '</div><div class="ait-opt"><b>' + S.ratio + '</b>' + seg('ratio', RAT) + '</div><div class="ait-opt"><b>' + S.quality + '</b>' + seg('quality', [['hq', S.hq], ['draft', S.draft]]) + '</div>';
  app.innerHTML = '<div class="ait-grid"><form class="ait-form" novalidate><label class="ait-lab" for="ait-p">' + (tool === 'color' ? (lang === 'ko' ? '무엇을 그릴까요?' : lang === 'ja' ? '何を描きますか？' : 'What should we draw?') : (lang === 'ko' ? '어떤 그림을 그릴까요?' : lang === 'ja' ? 'どんな絵を描きますか？' : 'What should we paint?')) + '</label>'
    + '<textarea id="ait-p" maxlength="300" rows="3" placeholder="' + h(S.ph) + '"></textarea>'
    + '<div class="ait-ex"><span>' + S.ex + '</span>' + (EX[tool][lang] || EX[tool].en).map(function (e) { return '<button type="button">' + h(e) + '</button>'; }).join('') + '</div>'
    + opts + '<button class="pill big ait-go" type="submit">' + S.go + '</button><p class="ait-q small" aria-live="polite"></p><p class="small ait-tip">' + S.tip + '</p></form>'
    + '<div class="ait-out"><div class="ait-stage' + (tool === 'color' ? ' paper' : '') + '"><div class="ait-empty">' + (tool === 'color' ? '<svg viewBox="0 0 64 64" width="64" height="64" fill="none" stroke="currentColor" stroke-width="2"><rect x="12" y="6" width="40" height="52" rx="2"/><path d="M22 40c4-10 16-10 20 0M26 26a3 3 0 1 0 0 .1M38 26a3 3 0 1 0 0 .1"/></svg>' : '<svg viewBox="0 0 64 64" width="64" height="64" fill="none" stroke="currentColor" stroke-width="2"><rect x="6" y="10" width="52" height="44" rx="2"/><path d="M6 46l16-16 12 12 8-8 16 16"/><circle cx="44" cy="22" r="5"/></svg>') + '</div></div>'
    + '<p class="ait-msg" role="status"></p><div class="ait-dl"></div><p class="small ait-note">' + S.note + '</p></div></div>';
  var $ = function (s) { return app.querySelector(s); }, ta = $('#ait-p'), stage = $('.ait-stage'), msg = $('.ait-msg'), dl = $('.ait-dl'), go = $('.ait-go'), qel = $('.ait-q');
  app.querySelectorAll('.ait-seg').forEach(function (g) { g.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; st[g.dataset.k] = b.dataset.v; g.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }); }); });
  $('.ait-ex').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { ta.value = b.textContent; ta.focus(); } });
  var showQ = function () { var left = Math.max(0, q.limit - q.used); qel.textContent = (q.member ? S.leftM : S.left)(left, q.limit); qel.classList.toggle('none', left === 0); };
  fetch('/api/ai/quota', { credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) { if (j && j.limit) { q = j; showQ(); } }).catch(function () {});

  var last = null, busy = false, timer = null;
  var say = function (t, bad) { msg.textContent = t || ''; msg.className = 'ait-msg' + (bad ? ' bad' : ''); };
  var fname = function (ext) { var b = (ta.value || 'picture').replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-|-$/g, '').slice(0, 40) || 'picture'; return (tool === 'color' ? 'coloring-' : 'art-') + b + ext; };
  var dlBtn = function (label, fn, cls) { var b = document.createElement('button'); b.type = 'button'; b.className = 'pill ' + (cls || 'ghost'); b.textContent = label; b.addEventListener('click', fn); dl.appendChild(b); return b; };
  var save = function (blob, name) { var u = URL.createObjectURL(blob), a = document.createElement('a'); a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 4000); };
  var toBlob = function (c, type, qual) { return new Promise(function (res) { c.toBlob(res, type, qual); }); };
  var pdfLib = null;
  var loadPdf = function () { return pdfLib || (pdfLib = new Promise(function (res, rej) { if (window.jspdf) return res(window.jspdf.jsPDF); var s = document.createElement('script'); s.src = '/editor/jspdf.umd.min.js'; s.onload = function () { res(window.jspdf.jsPDF); }; s.onerror = rej; document.head.appendChild(s); })); };
  var loadImg = function (blob) { return new Promise(function (res, rej) { var i = new Image(); i.onload = function () { res(i); }; i.onerror = rej; i.src = URL.createObjectURL(blob); }); };

  // coloring page cleanup: 2× smooth upscale → threshold → remove specks and pinholes
  function cleanLines(img) {
    var W = img.naturalWidth * 2, H = img.naturalHeight * 2, c = document.createElement('canvas'); c.width = W; c.height = H;
    var x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high'; x.fillStyle = '#fff'; x.fillRect(0, 0, W, H); x.drawImage(img, 0, 0, W, H);
    var d = x.getImageData(0, 0, W, H), p = d.data, N = W * H, bw = new Uint8Array(N), i;
    for (i = 0; i < N; i++) bw[i] = (p[i * 4] * 0.3 + p[i * 4 + 1] * 0.59 + p[i * 4 + 2] * 0.11) < 165 ? 1 : 0;
    // remove a drawn page frame: long straight lines near the edges
    var bandY = Math.round(H * 0.12), bandX = Math.round(W * 0.12), y0, x0, cnt, kill = [];
    for (y0 = 0; y0 < H; y0++) { if (y0 >= bandY && y0 < H - bandY) continue; cnt = 0; for (x0 = 0; x0 < W; x0++) cnt += bw[y0 * W + x0]; if (cnt > W * 0.45) kill.push(['r', y0]); }
    for (x0 = 0; x0 < W; x0++) { if (x0 >= bandX && x0 < W - bandX) continue; cnt = 0; for (y0 = 0; y0 < H; y0++) cnt += bw[y0 * W + x0]; if (cnt > H * 0.45) kill.push(['c', x0]); }
    kill.forEach(function (k) { for (var o = -3; o <= 3; o++) { var v = k[1] + o, z; if (k[0] === 'r') { if (v >= 0 && v < H) for (z = 0; z < W; z++) bw[v * W + z] = 0; } else if (v >= 0 && v < W) for (z = 0; z < H; z++) bw[z * W + v] = 0; } });
    var lab = new Int32Array(N), stack = new Int32Array(N);
    var sweep = function (val, minA, eight) { lab.fill(0); var id = 0; for (var s = 0; s < N; s++) { if (bw[s] !== val || lab[s]) continue; id++; var sp = 0, n = 0, list = []; stack[sp++] = s; lab[s] = id; var touch = false;
      while (sp) { var k = stack[--sp]; n++; if (n <= minA) list.push(k); var y = (k / W) | 0, xx = k - y * W; if (xx === 0 || y === 0 || xx === W - 1 || y === H - 1) touch = true;
        for (var dy = -1; dy <= 1; dy++) for (var dx = -1; dx <= 1; dx++) { if (!dx && !dy) continue; if (!eight && dx && dy) continue; var yy = y + dy, x2 = xx + dx; if (yy < 0 || x2 < 0 || yy >= H || x2 >= W) continue; var t = yy * W + x2; if (bw[t] === val && !lab[t]) { lab[t] = id; stack[sp++] = t; } } }
      if (n < minA && !(val === 0 && touch)) for (var j = 0; j < list.length; j++) bw[list[j]] = 1 - val; } };
    sweep(1, Math.max(24, Math.round(N * 0.000025)), true);  // black specks
    sweep(0, Math.max(10, Math.round(N * 0.000006)), false); // white pinholes inside lines
    for (i = 0; i < N; i++) { var v = bw[i] ? 0 : 255; p[i * 4] = p[i * 4 + 1] = p[i * 4 + 2] = v; p[i * 4 + 3] = 255; }
    x.putImageData(d, 0, 0); return c;
  }
  // art print: 2× upscale with gentle unsharp mask
  function upscale(img) {
    var W = img.naturalWidth * 2, H = img.naturalHeight * 2, c = document.createElement('canvas'); c.width = W; c.height = H;
    var x = c.getContext('2d'); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high'; x.drawImage(img, 0, 0, W, H);
    if ('filter' in x) { try { var b = document.createElement('canvas'); b.width = W; b.height = H; var bx = b.getContext('2d'); bx.filter = 'blur(1.6px)'; bx.drawImage(c, 0, 0);
      var o = x.getImageData(0, 0, W, H), bl = bx.getImageData(0, 0, W, H).data, p = o.data, a = 0.55; for (var i = 0; i < p.length; i += 4) { for (var k = 0; k < 3; k++) { var v = p[i + k] + a * (p[i + k] - bl[i + k]); p[i + k] = v < 0 ? 0 : v > 255 ? 255 : v; } } x.putImageData(o, 0, 0); } catch (e) {} }
    return c;
  }
  // PDF: one page, image fitted inside margins
  async function pdf(canvas, fmt, land, name, jpeg) {
    var J = await loadPdf(), doc = new J({ orientation: land ? 'landscape' : 'portrait', unit: 'mm', format: fmt, compress: true });
    var pw = doc.internal.pageSize.getWidth(), ph = doc.internal.pageSize.getHeight(), m = tool === 'color' ? 10 : 8, k = Math.min((pw - 2 * m) / canvas.width, (ph - 2 * m) / canvas.height);
    var w = canvas.width * k, hh = canvas.height * k;
    doc.addImage(jpeg ? canvas.toDataURL('image/jpeg', 0.93) : canvas.toDataURL('image/png'), jpeg ? 'JPEG' : 'PNG', (pw - w) / 2, (ph - hh) / 2, w, hh, undefined, 'FAST');
    save(doc.output('blob'), name);
  }

  $('.ait-form').addEventListener('submit', async function (e) {
    e.preventDefault(); if (busy) return;
    var text = ta.value.trim(); if (text.length < 2) { say(S.empty, true); ta.focus(); return; }
    busy = true; go.disabled = true; dl.innerHTML = ''; stage.classList.add('busy'); var t0 = Date.now();
    say(S.wait + ' (0s)'); timer = setInterval(function () { say(S.wait + ' (' + Math.round((Date.now() - t0) / 1000) + 's)'); }, 1000);
    var body = { tool: tool, prompt: text, level: st.level, orient: st.orient, style: st.style, ratio: st.ratio, quality: st.quality };
    try {
      var r = await fetch('/api/ai/generate', { method: 'POST', credentials: 'same-origin', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
      clearInterval(timer);
      if (!r.ok) { var j = await r.json().catch(function () { return {}; });
        if (j.error === 'blocked') say(S.blocked[j.reason] || S.blocked.other, true);
        else if (j.error === 'quota') { q.used = q.limit = j.limit || q.limit; showQ(); say(S.quota(j.limit || q.limit), true); }
        else if (j.error === 'slow') say(S.slow(j.wait || 8), true);
        else say(S[j.error] || S.busy, true);
        return; }
      q.used = +(r.headers.get('x-ai-used') || q.used + 1); q.limit = +(r.headers.get('x-ai-limit') || q.limit); showQ();
      var blob = await r.blob(), img = await loadImg(blob), shown;
      if (tool === 'color') {
        say(S.clean); await new Promise(function (res) { setTimeout(res, 30); });
        var c = cleanLines(img), png = await toBlob(c, 'image/png'); shown = URL.createObjectURL(png); last = { c: c, png: png };
        var land = c.width > c.height;
        dlBtn(S.png, function () { save(png, fname('.png')); }, '');
        dlBtn(S.pdfA4, function () { pdf(c, 'a4', land, fname('-A4.pdf')); });
        dlBtn(S.pdfLt, function () { pdf(c, 'letter', land, fname('-Letter.pdf')); });
      } else {
        shown = URL.createObjectURL(blob); last = { blob: blob, img: img };
        var land2 = img.naturalWidth > img.naturalHeight, big = null, getBig = async function () { if (!big) { say(S.up); await new Promise(function (res) { setTimeout(res, 30); }); big = upscale(img); say(''); } return big; };
        dlBtn(S.orig + ' (' + img.naturalWidth + '×' + img.naturalHeight + ')', function () { save(blob, fname(blob.type === 'image/png' ? '.png' : '.jpg')); }, '');
        dlBtn(S.print + ' (' + img.naturalWidth * 2 + '×' + img.naturalHeight * 2 + ')', async function () { var c2 = await getBig(); save(await toBlob(c2, 'image/jpeg', 0.95), fname('-print.jpg')); });
        [['a4', 'A4'], ['a3', 'A3'], ['letter', 'Letter'], ['tabloid', '11×17']].forEach(function (f) { dlBtn(S.poster + ' · ' + f[1], async function () { var c2 = await getBig(); pdf(c2, f[0], land2, fname('-' + f[1].replace('×', 'x') + '.pdf'), true); }); });
      }
      stage.innerHTML = '<img src="' + shown + '" alt="' + h(text) + '">'; stage.classList.toggle('land', img.naturalWidth > img.naturalHeight);
      say(''); go.textContent = S.again;
      if (window.gtag) gtag('event', 'ai_generate', { tool: tool, style: st.style || '' });
    } catch (err) { clearInterval(timer); say(S.busy, true); }
    finally { busy = false; go.disabled = false; stage.classList.remove('busy'); }
  });
})();
