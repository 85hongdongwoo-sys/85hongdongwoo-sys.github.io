// Free tool: turn your own photo into an acrylic paint-by-number pattern.
// Everything happens in the visitor's browser (public/js/photo-pbn.js + photo-pbn-worker.js); the photo is never uploaded.
export const TOOL_PBN_PATH = '/tools/photo-paint-by-number';

const TX = {
  en: {
    title: 'Turn Your Photo into a Paint-by-Number — Free Acrylic Pattern Maker | Arttrip Studio',
    desc: 'Make a paint-by-number pattern from your own photo — pets, family, travel. Numbered outline, finished preview and a colour key with real Liquitex BASICS and Winsor & Newton Galeria tube names. Free, runs in your browser, nothing is uploaded.',
    lbl: 'Free tool', h1: 'Turn your photo into a paint-by-number',
    sub: 'Pick a photo of your pet, family or a favourite trip. In a few seconds you get a numbered outline, a finished-look preview and a colour key with real acrylic tube names and simple mixes.',
    privacy: 'Your photo never leaves your device. Everything is made right here in your browser.',
    s1: '1. Choose a photo', drop: 'Tap to choose a photo', dropSub: 'or drag it here · JPG, PNG, HEIC from iPhone (as JPG)', samples: 'No photo handy? Try a sample:', sCat: 'Cat', sVillage: 'Lake village',
    s2: '2. Crop', aOrig: 'Original', aSq: 'Square', aPor: 'Portrait 3:4', aLand: 'Landscape 4:3', zoom: 'Zoom', dragHint: 'Drag the frame to move it.', change: 'Change photo',
    s3: '3. Choose colours and detail', colours: 'Number of colours', detail: 'Detail', dSimple: 'Simple', dSimpleSub: 'big shapes, relaxing', dStd: 'Standard', dStdSub: 'balanced', dFine: 'Fine', dFineSub: 'more small areas',
    name: 'Name on the pattern (optional)', namePh: 'e.g. Bori by the sea', make: 'Make my pattern',
    r1: 'Your pattern', tOutline: 'Numbered outline', tPreview: 'Finished look', tPhoto: 'Your photo', wm: 'Preview with watermark — the PDF has none.',
    keyH: 'Colour key', keyNote: 'Bold = closest single tube. Mix = a closer match from simple tube mixes (White = Titanium White).', no: 'No.',
    dlH: 'Download & print', a4: 'Download A4 PDF (free)', a4Sub: '3 pages: numbered outline, finished look + key, shopping list',
    big: 'A3 / A2 large size', bigSub: 'Large print files for canvas painting are included in the subscription.', bigBtnA3: 'A3 PDF', bigBtnA2: 'A2 PDF', bigLocked: 'Subscribers only', bigCta: 'See subscription',
    again: 'Try other settings',
    howH: 'How it works', how: [
      ['Simplify', 'We smooth the photo into flat patches of colour, the way a painter would block in shapes.'],
      ['Match real paint', 'Every patch is matched to a real tube colour from Liquitex BASICS and Winsor & Newton Galeria, or a simple mix of two tubes and white.'],
      ['Make it paintable', 'Tiny specks and slivers are merged into their neighbours, so every area is big enough to paint and to hold its number.']],
    tipsH: 'Tips for a great result', tips: ['Choose a sharp, well-lit photo where the subject fills most of the frame.', 'Crop close to faces — a face that is small in the photo loses its eyes and mouth.', 'Start with 12 or 18 colours and Simple detail for a first painting; use 24 colours and Fine for A3/A2 canvases.', 'Print page 1 at 100% on 200 g/m² paper, or trace it onto canvas with graphite paper.'],
    moreH: 'Prefer a masterpiece?', more: 'Paint Monet, Van Gogh, Hokusai and travel scenes with our ready-made patterns.', moreBtn: 'Browse paint-by-number patterns',
  },
  ko: {
    title: '내 사진으로 아크릴 번호 도안 만들기 (무료) — 반려동물·가족·여행 사진 | 아트트립 스튜디오',
    desc: '반려동물, 가족, 여행 사진으로 숫자 색칠(아크릴 번호 그리기) 도안을 만들어요. 번호 도안, 완성 미리보기, 리퀴텍스 베이직스·윈저앤뉴튼 갤러리아 물감 이름과 섞는 법까지. 사진은 서버에 올라가지 않아요.',
    lbl: '무료 도구', h1: '내 사진으로 아크릴 번호 도안 만들기',
    sub: '반려동물, 가족, 여행 사진을 골라 보세요. 몇 초 만에 번호 도안, 완성 미리보기, 실제 아크릴 물감 이름과 간단한 섞는 법이 담긴 색 번호표가 만들어져요.',
    privacy: '사진은 기기 밖으로 나가지 않아요. 모든 작업이 지금 이 브라우저 안에서 이뤄져요.',
    s1: '1. 사진 고르기', drop: '눌러서 사진 고르기', dropSub: '또는 여기로 끌어다 놓기 · JPG, PNG', samples: '사진이 없나요? 예시로 해 보기:', sCat: '고양이', sVillage: '호숫가 마을',
    s2: '2. 자르기', aOrig: '원본 비율', aSq: '정사각형', aPor: '세로 3:4', aLand: '가로 4:3', zoom: '확대', dragHint: '틀을 끌어서 위치를 옮기세요.', change: '다른 사진',
    s3: '3. 색 개수와 세밀함 고르기', colours: '색 개수', detail: '세밀함', dSimple: '간단', dSimpleSub: '큰 면, 편하게', dStd: '보통', dStdSub: '균형', dFine: '세밀', dFineSub: '작은 칸이 많아요',
    name: '도안에 넣을 이름 (영문, 선택)', namePh: '예: Bori', make: '도안 만들기',
    r1: '완성된 도안', tOutline: '번호 도안', tPreview: '완성 미리보기', tPhoto: '원본 사진', wm: '화면 미리보기에는 워터마크가 있어요. PDF에는 없어요.',
    keyH: '색 번호표', keyNote: '굵은 글씨 = 가장 가까운 물감 한 가지. 섞기 = 더 가까운 색을 내는 간단한 섞는 법 (White = 티타늄 화이트).', no: '번호',
    dlH: '내려받아 인쇄하기', a4: 'A4 PDF 내려받기 (무료)', a4Sub: '3장: 번호 도안, 완성 미리보기와 색 번호표, 물감 구매 목록',
    big: 'A3 / A2 큰 크기', bigSub: '캔버스에 그리기 좋은 큰 인쇄 파일은 구독에 포함돼요.', bigBtnA3: 'A3 PDF', bigBtnA2: 'A2 PDF', bigLocked: '구독 회원 전용', bigCta: '구독 알아보기',
    again: '다른 설정으로 다시',
    howH: '이렇게 만들어져요', how: [
      ['단순하게', '화가가 큰 면부터 잡듯, 사진을 평평한 색 면으로 정리해요.'],
      ['실제 물감과 맞추기', '면마다 리퀴텍스 베이직스와 윈저앤뉴튼 갤러리아의 실제 물감 색, 또는 두 물감과 흰색을 섞은 색을 짝지어요.'],
      ['칠하기 좋게', '아주 작은 점과 가는 조각은 옆 칸과 합쳐서, 모든 칸이 칠하기 좋고 번호가 들어갈 만큼 커요.']],
    tipsH: '잘 나오는 사진 고르는 법', tips: ['초점이 맞고 밝은 사진, 주인공이 화면을 크게 채우는 사진이 좋아요.', '얼굴은 가깝게 잘라 주세요. 사진 속 얼굴이 작으면 눈·입이 사라질 수 있어요.', '처음이라면 12~18색, ‘간단’으로 시작하세요. A3·A2 캔버스는 24색, ‘세밀’을 추천해요.', '1장을 배율 100%로 200g 이상 두꺼운 종이에 인쇄하거나, 먹지로 캔버스에 옮겨 그리세요.'],
    moreH: '명화를 그려 보고 싶다면', more: '모네, 고흐, 호쿠사이와 여행 풍경을 미리 만들어 둔 도안으로 그려 보세요.', moreBtn: '아크릴 번호 도안 보기',
  },
  ja: {
    title: '写真から数字ぬりえ図案をつくる（無料）— ペット・家族・旅行のアクリル画 | Arttrip Studio',
    desc: 'ペット、家族、旅行の写真からアクリル画の数字ぬりえ図案をつくれます。番号入り線画、完成見本、リキテックス ベーシックス／ウィンザー＆ニュートン ガレリアの絵の具名と混色まで。写真はアップロードされません。',
    lbl: '無料ツール', h1: '写真から数字ぬりえ（アクリル画）図案をつくる',
    sub: 'ペットや家族、旅の写真を選んでください。数秒で番号入りの線画、完成見本、実際のアクリル絵の具名とかんたんな混色を載せた色番号表ができあがります。',
    privacy: '写真は端末の外に出ません。すべての処理はこのブラウザの中で行われます。',
    s1: '1. 写真を選ぶ', drop: 'タップして写真を選ぶ', dropSub: 'またはここにドラッグ · JPG、PNG', samples: '写真がなければサンプルで:', sCat: 'ねこ', sVillage: '湖畔の村',
    s2: '2. トリミング', aOrig: '元の比率', aSq: '正方形', aPor: '縦 3:4', aLand: '横 4:3', zoom: 'ズーム', dragHint: '枠をドラッグして位置を調整できます。', change: '写真を変える',
    s3: '3. 色数と細かさを選ぶ', colours: '色数', detail: '細かさ', dSimple: 'シンプル', dSimpleSub: '大きな面でのんびり', dStd: 'ふつう', dStdSub: 'バランス', dFine: '細かい', dFineSub: '小さな面が多め',
    name: '図案に入れる名前（英字・任意）', namePh: '例：Bori', make: '図案をつくる',
    r1: 'できあがった図案', tOutline: '番号入り線画', tPreview: '完成見本', tPhoto: '元の写真', wm: '画面の見本には透かしが入ります。PDFには入りません。',
    keyH: '色番号表', keyNote: '太字 = いちばん近い1本の絵の具。混色 = より近い色になるかんたんな混ぜ方（White = チタニウムホワイト）。', no: '番号',
    dlH: 'ダウンロードして印刷', a4: 'A4 PDFをダウンロード（無料）', a4Sub: '3ページ：番号入り線画、完成見本と色番号表、絵の具の買い物リスト',
    big: 'A3 / A2 大きいサイズ', bigSub: 'キャンバス向けの大きな印刷ファイルは定額プランに含まれます。', bigBtnA3: 'A3 PDF', bigBtnA2: 'A2 PDF', bigLocked: '定額プラン会員限定', bigCta: '定額プランを見る',
    again: '別の設定でもう一度',
    howH: 'しくみ', how: [
      ['シンプルに', '画家が大きな面から塗っていくように、写真を平らな色の面に整理します。'],
      ['実際の絵の具に合わせる', '各面をリキテックス ベーシックスとウィンザー＆ニュートン ガレリアの実在の色、または2色と白の混色に合わせます。'],
      ['塗りやすく', 'ごく小さな点や細い切れ端はとなりの面とまとめ、どの面も塗りやすく番号が入る大きさにします。']],
    tipsH: 'きれいに仕上げるコツ', tips: ['ピントが合った明るい写真、主役が画面いっぱいに写った写真がおすすめです。', '顔は大きめにトリミングしてください。写真の中の顔が小さいと目や口が消えることがあります。', 'はじめてなら12〜18色・「シンプル」から。A3・A2のキャンバスには24色・「細かい」がおすすめです。', '1ページ目を100%でA4の厚紙（200g/m²以上）に印刷するか、カーボン紙でキャンバスに写してください。'],
    moreH: '名画を描いてみたいなら', more: 'モネ、ゴッホ、北斎や旅の風景を、用意された図案で描いてみませんか。', moreBtn: '数字ぬりえ図案を見る',
  },
};

export function toolPbn(lang, { layout, html, esc, L }) {
  const t = TX[lang] || TX.en, e = esc;
  const seg = (name, opts, def) => `<div class="pp-seg" role="radiogroup">${opts.map(([v, a, b]) => `<label><input type="radio" name="${name}" value="${v}"${v === def ? ' checked' : ''}><span><b>${e(a)}</b>${b ? `<small>${e(b)}</small>` : ''}</span></label>`).join('')}</div>`;
  const body = `<section class="wrap sec pp">
<span class="lbl">${e(t.lbl)}</span><h1>${e(t.h1)}</h1><p class="sub">${e(t.sub)}</p>
<p class="pp-priv"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>${e(t.privacy)}</p>
<figure class="pp-hero"><img src="/tools/pbn/hero.jpg?v=1" alt="${e(t.tPhoto)} → ${e(t.tOutline)} → ${e(t.tPreview)}" width="1500" height="326"></figure>
<div id="pp-app" class="pp-app">
 <div class="pp-step" id="pp-s1"><h2 class="pp-h">${e(t.s1)}</h2>
  <label class="pp-drop" id="pp-drop"><input type="file" id="pp-file" accept="image/*"><svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m21 16-5-5-9 8"/></svg><b>${e(t.drop)}</b><span>${e(t.dropSub)}</span></label>
  <div class="pp-samples"><span>${e(t.samples)}</span><button type="button" class="pp-chip" data-sample="/tools/pbn/sample-cat.jpg">${e(t.sCat)}</button><button type="button" class="pp-chip" data-sample="/tools/pbn/sample-village.jpg">${e(t.sVillage)}</button></div>
 </div>
 <div class="pp-step" id="pp-s2" hidden><div class="pp-hrow"><h2 class="pp-h">${e(t.s2)}</h2><button type="button" class="pp-link" id="pp-change">${e(t.change)}</button></div>
  <div class="pp-aspect">${[['orig', t.aOrig], ['1', t.aSq], ['0.75', t.aPor], ['1.3333', t.aLand]].map(([v, n], i) => `<button type="button" class="pp-chip${i ? '' : ' on'}" data-aspect="${v}">${e(n)}</button>`).join('')}</div>
  <div class="pp-cropwrap"><canvas id="pp-crop" aria-label="${e(t.s2)}"></canvas></div>
  <div class="pp-zoom"><label for="pp-zoomr">${e(t.zoom)}</label><input type="range" id="pp-zoomr" min="30" max="100" value="100"><span class="small">${e(t.dragHint)}</span></div>
  <h2 class="pp-h">${e(t.s3)}</h2>
  <div class="pp-opts"><div><b class="pp-ol">${e(t.colours)}</b>${seg('ncol', [['12', '12'], ['18', '18'], ['24', '24']], '18')}</div>
  <div><b class="pp-ol">${e(t.detail)}</b>${seg('detail', [['simple', t.dSimple, t.dSimpleSub], ['standard', t.dStd, t.dStdSub], ['fine', t.dFine, t.dFineSub]], 'standard')}</div>
  <div><label class="pp-ol" for="pp-name">${e(t.name)}</label><input id="pp-name" class="pp-in" maxlength="60" placeholder="${e(t.namePh)}"></div></div>
  <button type="button" class="pill pp-go" id="pp-go">${e(t.make)}</button>
  <div class="pp-prog" id="pp-prog" hidden><div><i id="pp-bar"></i></div><span id="pp-msg"></span></div>
 </div>
 <div class="pp-step" id="pp-res" hidden><div class="pp-hrow"><h2 class="pp-h">${e(t.r1)}</h2><button type="button" class="pp-link" id="pp-again">${e(t.again)}</button></div>
  <div class="pp-tabs" role="tablist"><button type="button" class="pp-chip on" data-view="outline">${e(t.tOutline)}</button><button type="button" class="pp-chip" data-view="preview">${e(t.tPreview)}</button><button type="button" class="pp-chip" data-view="photo">${e(t.tPhoto)}</button></div>
  <div class="pp-view"><canvas id="pp-out"></canvas></div><p class="small">${e(t.wm)} <span id="pp-stats"></span></p>
  <div class="pp-dl"><h3 class="pp-h3">${e(t.dlH)}</h3>
   <div class="pp-dlgrid"><div class="pp-card"><button type="button" class="pill" id="pp-a4">${e(t.a4)}</button><p class="small">${e(t.a4Sub)}</p></div>
   <div class="pp-card"><b>${e(t.big)}</b><p class="small">${e(t.bigSub)}</p><div class="row"><button type="button" class="pill ghost" id="pp-a3" disabled>${e(t.bigBtnA3)}</button><button type="button" class="pill ghost" id="pp-a2" disabled>${e(t.bigBtnA2)}</button></div><p class="small pp-lock" id="pp-lock">${e(t.bigLocked)} · <a href="${L(lang, '/pricing')}">${e(t.bigCta)} →</a></p></div></div>
   <p class="small" id="pp-dlmsg" aria-live="polite"></p></div>
  <h3 class="pp-h3">${e(t.keyH)}</h3><p class="small">${e(t.keyNote)}</p>
  <div class="pp-tabs"><button type="button" class="pp-chip on" data-brand="0">Liquitex BASICS</button><button type="button" class="pp-chip" data-brand="1">Winsor &amp; Newton Galeria</button></div>
  <div class="pp-key" id="pp-key"></div>
 </div>
</div>
<div class="pp-info"><div><h2>${e(t.howH)}</h2><ol class="pp-how">${t.how.map(([a, b]) => `<li><b>${e(a)}</b><span>${e(b)}</span></li>`).join('')}</ol></div>
<div><h2>${e(t.tipsH)}</h2><ul class="ul">${t.tips.map((x) => `<li>${e(x)}</li>`).join('')}</ul></div></div>
<a class="dl pp-more" href="${L(lang, '/shop')}#art"><b>${e(t.moreH)}</b><span class="small">${e(t.more)}</span><em>${e(t.moreBtn)} →</em></a>
</section>`;
  const S = { lang, wmText: 'Arttrip Studio · preview', ...pick(lang) };
  const head = `<link rel="stylesheet" href="/tools/pbn/photo-pbn.css?v=1">`;
  const tail = `<script src="/editor/jspdf.umd.min.js" defer></script><script src="/js/pbn.js?v=8" defer></script><script>window.PP_CFG=${JSON.stringify(S).replace(/</g, '\\u003c')}</script><script src="/js/photo-pbn.js?v=1" defer></script>`;
  const jsonld = { '@context': 'https://schema.org', '@type': 'WebApplication', name: t.h1, description: t.desc, applicationCategory: 'DesignApplication', operatingSystem: 'Any (web browser)', offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' }, url: 'https://arttripstudio.com' + L(lang, TOOL_PBN_PATH) };
  return html(layout(lang, { title: t.title, desc: t.desc, path: TOOL_PBN_PATH, body: body + tail, head, img: '/tools/pbn/hero.jpg?v=1', jsonld, jaReady: true }));
}

// short runtime messages for the browser script
function pick(lang) {
  const M = {
    en: { loading: 'Loading the photo…', working: 'Making your pattern…', s1: 'Simplifying the photo', s2: 'Matching real paint colours', s3: 'Cleaning up tiny areas', s4: 'Placing the numbers', err: 'Sorry, something went wrong. Please try another photo.', badFile: 'This file could not be opened as a picture. Please choose a JPG or PNG.', stats: '{c} colours · {n} areas', pdf: 'Drawing your PDF…', pdfDone: 'Done! Check your downloads.', member: 'Subscriber — large sizes unlocked.', white: 'White', mix: 'Mix', lq: 'Liquitex BASICS', wn: 'Winsor & Newton Galeria', defTitle: 'My paint-by-number', from: 'From your photo' },
    ko: { loading: '사진을 불러오는 중…', working: '도안을 만드는 중…', s1: '사진을 단순하게 정리하는 중', s2: '실제 물감 색과 맞추는 중', s3: '아주 작은 칸을 정리하는 중', s4: '번호를 넣는 중', err: '죄송해요, 문제가 생겼어요. 다른 사진으로 해 보세요.', badFile: '그림 파일로 열 수 없어요. JPG나 PNG 사진을 골라 주세요.', stats: '{c}가지 색 · {n}칸', pdf: 'PDF를 그리는 중…', pdfDone: '완료! 다운로드 폴더를 확인하세요.', member: '구독 회원 — 큰 크기를 받을 수 있어요.', white: 'White', mix: '섞기', lq: '리퀴텍스 베이직스', wn: '윈저앤뉴튼 갤러리아', defTitle: 'My paint-by-number', from: 'From your photo' },
    ja: { loading: '写真を読み込んでいます…', working: '図案をつくっています…', s1: '写真をシンプルにしています', s2: '実際の絵の具の色に合わせています', s3: '小さな面を整えています', s4: '番号を入れています', err: '申し訳ありません、問題が起きました。別の写真でお試しください。', badFile: '画像として開けませんでした。JPGかPNGを選んでください。', stats: '{c}色 · {n}面', pdf: 'PDFを作成しています…', pdfDone: '完了しました！ダウンロードフォルダをご確認ください。', member: '定額プラン会員 — 大きいサイズを使えます。', white: 'White', mix: '混色', lq: 'リキテックス ベーシックス', wn: 'ウィンザー＆ニュートン ガレリア', defTitle: 'My paint-by-number', from: 'From your photo' },
  };
  return M[lang] || M.en;
}
