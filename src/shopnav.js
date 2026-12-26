// Shop-by-need drawer, category bar and home top block.
import { TILE_SVG, CYC_SVG } from './shopnav_icons.js';

const tx3 = (lang) => (e, k, j) => (lang === 'ko' ? k : lang === 'ja' ? j : e);

// 10 shop categories + "all". soon = no products yet: shown, not linked, not indexed.
export const CATS = [
  { id: 'coloring', ic: 0, href: '/shop/c?k=kids', n: ['Coloring & Activity', '컬러링·놀이북', 'ぬりえ・あそび'] },
  { id: 'worksheets', ic: 1, href: '/shop/c?k=wb', n: ['Worksheets', '학습지', 'ワークシート'], isNew: 1 },
  { id: 'pbn', ic: 2, href: '/shop/c?k=pbn', n: ['Paint by Numbers', '숫자 색칠 도안', '数字ぬりえ'] },
  { id: 'svg', ic: 3, href: '/shop/winter-christmas-svg-bundle', n: ['SVG Cut Files', 'SVG 커팅 파일', 'SVGカットファイル'], isNew: 1 },
  { id: 'stickers', ic: 4, href: '/shop/c?q=sticker', n: ['Stickers', '스티커', 'ステッカー'] },
  { id: 'wallart', ic: 5, href: '/shop/c?k=cal', n: ['Wall Art & Calendars', '명화 포스터·달력', 'アート・カレンダー'] },
  { id: 'cards', ic: 6, href: '/shop#party', n: ['Cards & Invitations', '카드·초대장', 'カード・招待状'], isNew: 1 },
  { id: 'templates', ic: 7, href: '/shop#ppt', n: ['Templates', '템플릿', 'テンプレート'], isNew: 1 },
  { id: 'planners', ic: 8, href: '/shop/c?k=planner', n: ['Planners & Sheets', '플래너·시트', 'プランナー・シート'], isNew: 1 },
  { id: 'music', ic: 9, href: '/shop/easy-christmas-carols-piano-sheet-music', n: ['Sheet Music', '악보', '楽譜'], isNew: 1 },
];

const GROUPS = [
  [['Made for you (custom)', '맞춤 제작', 'オーダーメイド'], [
    [['Paint by numbers from your photo', '내 사진으로 숫자 색칠 도안', '写真から数字ぬりえ'], '/custom/custom-paint-by-numbers-from-photo'],
    [['Coloring book with your child’s name', '아이 이름 컬러링북', '名前入りぬりえ本'], '/custom/personalized-name-coloring-book'],
    [['Logo + business card + stickers', '로고·명함·스티커', 'ロゴ・名刺・ステッカー'], '/custom/logo-business-card-sticker-design'],
    [['Custom invitations', '맞춤 초대장', 'オーダー招待状'], '/custom/custom-printable-invitation']]],
  [['Parents & kids', '부모·아이', '親子'], [
    [['Kids coloring books', '어린이 컬러링북', '子どものぬりえ'], '/shop/c?k=kids'],
    [['Worksheets (ABC, numbers)', '학습지 (ABC·숫자)', 'ワーク（ABC・数字）'], '/shop/c?k=wb'],
    [['Mazes & dot-to-dot', '미로·점잇기', '迷路・点つなぎ'], '/shop/c?q=maze'],
    [['Baby milestone stickers', '아기 성장 스티커', 'ベビー記念ステッカー'], '/shop/c?q=milestone'],
    [['Birthday invitations', '생일 초대장', '誕生日の招待状'], '/shop#party'], [['Classroom valentines', '교실용 발렌타인', 'クラスのバレンタイン'], '/shop#cards']]],
  [['Seniors & caregivers', '어르신·보호자', 'シニア・介護'], [
    [['Large-print puzzle books', '큰 글씨 퍼즐북', '大きな文字のパズル本'], '/shop/c?k=puz'],
    [['Large-print coloring', '큰 그림 컬러링', '大きな絵のぬりえ'], '/shop/c?k=color'],
    [['Easy paint by numbers', '쉬운 숫자 색칠', 'やさしい数字ぬりえ'], '/shop/c?k=pbn']]],
  [['Crafters (Cricut · Silhouette)', '크리컷·실루엣 사용자', 'Cricut・シルエット'], [
    [['Print-then-cut stickers', '프린트 후 커팅 스티커', 'プリント＆カット ステッカー'], '/shop/c?q=sticker'],
    [['SVG cut files', 'SVG 커팅 파일', 'SVGカットファイル'], '/shop/winter-christmas-svg-bundle'],
    [['Valentine clipart (PNG + SVG)', '발렌타인 클립아트 (PNG·SVG)', 'バレンタインのクリップアート（PNG・SVG）'], '/shop/kawaii-valentine-clipart-bundle'],
    [['New Year’s Eve party games', '새해 전야 파티 게임', '大晦日のパーティーゲーム'], '/shop/new-years-eve-party-games-printable']]],
  [['Art lovers & painters', '그림 애호가', 'アート好き'], [
    [['Acrylic paint by numbers', '아크릴 숫자 색칠 도안', 'アクリル数字ぬりえ'], '/shop/c?k=pbn'],
    [['Art prints', '명화 포스터', 'アートプリント'], '/shop/c?k=prints'],
    [['Postcards', '엽서', 'ポストカード'], '/shop/c?k=cards'],
    [['2027 calendars', '2027 달력', '2027カレンダー'], '/shop/c?k=cal']]],
  [['Small business & creators', '소상공인·크리에이터', '個人事業・クリエイター'], [
    [['Social media templates (edit online)', 'SNS 템플릿 (온라인 편집)', 'SNSテンプレート（オンライン編集）'], '/editor?new=1&size=' + encodeURIComponent('Instagram post 1080×1080')],
    [['Budget & spreadsheets', '가계부·스프레드시트', '家計簿・スプレッドシート'], '/shop/c?k=budget'],
    [['Planners', '플래너', 'プランナー'], '/shop/c?k=planner'],
    [['ADHD digital planner (GoodNotes)', 'ADHD 디지털 플래너 (굿노트)', 'ADHDデジタルプランナー'], '/shop/2027-adhd-digital-planner-goodnotes'],
    [['Presentation templates (PowerPoint)', '발표 템플릿 (파워포인트)', 'プレゼンテンプレート'], '/shop#ppt']]],
  [['Home, gifts & holidays', '집·선물·명절', '暮らし・ギフト・季節'], [
    [['Wedding invitations & signs', '웨딩 청첩장·사인', 'ウェディング招待状・サイン'], '/shop#wedding'],
    [['Baby shower kits', '베이비샤워 세트', 'ベビーシャワーキット'], '/shop#babyshower'],
    [['Baby shower games', '베이비샤워 게임', 'ベビーシャワーゲーム'], '/shop/sage-greenery-baby-shower-games-bundle-printable'],
    [['Christmas party games', '크리스마스 파티 게임', 'クリスマスパーティーゲーム'], '/shop/christmas-party-games-bundle-printable'],
    [['Christmas printables', '크리스마스 인쇄물', 'クリスマスのプリント'], '/christmas'],
    [['New Year 2027', '2027 새해', '2027年 新年'], '/new-year'],
    [['New Year’s Eve party games', '새해 전야 파티 게임', '大晦日のパーティーゲーム'], '/shop/new-years-eve-party-games-printable'],
    [['New Year’s Eve PowerPoint game show', '새해 파워포인트 게임쇼', '大晦日のパワポゲームショー'], '/shop/new-years-eve-powerpoint-game-show'],
    [['Christmas carols (easy piano)', '캐럴 쉬운 피아노 악보', 'キャロル（やさしいピアノ）'], '/shop/easy-christmas-carols-piano-sheet-music']]],
];

const pick = (lang, a) => a[lang === 'ko' ? 1 : lang === 'ja' ? 2 : 0];

export const NAV_CSS = `<style>
.top{background:#fff}.top .bar nav a{white-space:nowrap}
@media(min-width:761px) and (max-width:1060px){.top .bar nav{gap:14px;font-size:14px}.need{padding:0 10px;font-size:14px}}
.need{display:inline-flex;align-items:center;gap:8px;height:40px;padding:0 14px;border:1px solid #d5d8ec;border-radius:10px;background:#fff;color:#1b1b3a;font:600 15px Inter,system-ui,sans-serif;cursor:pointer;white-space:nowrap;transition:border-color .2s,background .2s}
.need:hover{border-color:#1b1b3a}.need[aria-expanded=true]{background:#eef0ff;border-color:#4f46e5;color:#3730a3}
.cyc{width:20px;height:20px;min-width:20px;flex:none;overflow:hidden;display:inline-block;color:#4f46e5}.cyc-in{display:flex;flex-direction:column;animation:cyc 6s ease-in-out infinite}.cyc-in svg{flex:none;width:20px;height:20px}
@keyframes cyc{0%,21%{transform:translateY(0)}25%,46%{transform:translateY(-20%)}50%,71%{transform:translateY(-40%)}75%,96%{transform:translateY(-60%)}100%{transform:translateY(-80%)}}
.ndw{position:fixed;inset:0;z-index:90;display:none}.ndw.on{display:block}.ndw .bk{position:absolute;inset:0;background:rgba(27,27,58,.35);animation:nfade .2s}
.ndw .pn{position:absolute;left:0;top:0;bottom:0;width:min(360px,88vw);background:#fff;overflow-y:auto;padding:20px 20px 40px;box-shadow:8px 0 30px rgba(27,27,58,.15);animation:nslide .25s ease-out}
@keyframes nslide{from{transform:translateX(-24px);opacity:0}to{transform:none;opacity:1}}@keyframes nfade{from{opacity:0}}
.ndw h3{margin:18px 0 6px;font:700 13px Inter,sans-serif;letter-spacing:.05em;text-transform:uppercase;color:#3730a3}
.ndw a,.ndw .sn{display:flex;justify-content:space-between;align-items:center;padding:9px 10px;border-radius:8px;color:#1b1b3a;font-size:16px;text-decoration:none}
.ndw a:hover{background:#f4f5fa;font-weight:600}.ndw .sn{color:#8a8da3}.ndw .sn i,.ctile .sb{font:600 11px Inter,sans-serif;font-style:normal;color:#6e6e8a;background:#f1f2f7;border-radius:999px;padding:2px 8px}
.ndw .x{float:right;border:0;background:none;font-size:26px;line-height:1;cursor:pointer;color:#1b1b3a}
.cnav{display:flex;gap:2px;overflow-x:auto;scrollbar-width:none;border-top:1px solid #eef0f6}.cnav::-webkit-scrollbar{display:none}
.cnav a,.cnav span{position:relative;flex:none;padding:12px 8px;font-size:14.5px;font-weight:500;color:#1b1b3a;text-decoration:none;white-space:nowrap}
.cnav span{color:#9a9db2}.cnav a::after{content:"";position:absolute;left:8px;right:8px;bottom:0;height:3px;background:#1b1b3a;transform:scaleX(0);transition:transform .2s}.cnav a:hover::after{transform:scaleX(1)}
@media(min-width:1100px){.cnav{justify-content:space-between}}
.cnav sup{font-size:10px;font-weight:700;color:#c2410c;margin-left:3px}
</style>`;

export function needButton(lang) {
  const tx = tx3(lang);
  return `<button type="button" class="need" aria-expanded="false" aria-controls="ndw"><span class="cyc"><span class="cyc-in">${CYC_SVG}</span></span>${tx('Shop by need', '필요별 찾기', '目的で探す')}</button>`;
}

export function catBar(lang, L) {
  const tx = tx3(lang);
  return `<nav class="wrap cnav" aria-label="${tx('Categories', '카테고리', 'カテゴリー')}">${lang === 'ko' ? '<a href="/ko/goods/" style="color:#4f46e5;font-weight:700">✦ 맞춤 상품<sup>NEW</sup></a>' : ''}<a href="/custom" style="color:#4f46e5;font-weight:700">✦ ${tx('Made for you', '맞춤 제작', 'オーダーメイド')}</a>${CATS.map((c) => c.soon
    ? `<span title="${tx('Coming soon', '준비 중', '準備中')}">${pick(lang, c.n)}<sup>${tx('SOON', '준비 중', '準備中')}</sup></span>`
    : `<a href="${L(lang, c.href)}">${pick(lang, c.n)}${c.isNew ? `<sup>NEW</sup>` : ''}</a>`).join('')}</nav>`;
}

export function needDrawer(lang, L) {
  const tx = tx3(lang);
  const g = GROUPS.map(([h, subs]) => `<h3>${pick(lang, h)}</h3>${subs.map(([n, href]) => href
    ? `<a href="${L(lang, href)}">${pick(lang, n)}<span aria-hidden="true">›</span></a>`
    : `<span class="sn">${pick(lang, n)}<i>${tx('Coming soon', '준비 중', '準備中')}</i></span>`).join('')}`).join('');
  return `<div class="ndw" id="ndw" role="dialog" aria-modal="true" aria-label="${tx('Shop by need', '필요별 찾기', '目的で探す')}"><div class="bk"></div><div class="pn"><button type="button" class="x" aria-label="${tx('Close', '닫기', '閉じる')}">×</button><b style="font-size:20px">${tx('Shop by need', '필요별 찾기', '目的で探す')}</b>${g}</div></div>
<script>(function(){var b=document.querySelector('.need'),d=document.getElementById('ndw');if(!b||!d)return;function s(o){d.classList.toggle('on',o);b.setAttribute('aria-expanded',o);document.documentElement.style.overflow=o?'hidden':''}b.onclick=function(){s(!d.classList.contains('on'))};d.querySelector('.bk').onclick=d.querySelector('.x').onclick=function(){s(false)};document.addEventListener('keydown',function(e){if(e.key==='Escape')s(false)})})();</script>`;
}

const TOP_CSS = `<style>
.htop{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,520px);gap:40px;align-items:center;padding-top:36px;padding-bottom:12px}
.htop h1{font:700 clamp(30px,4vw,46px)/1.15 Inter,'Noto Sans KR',sans-serif;letter-spacing:-.02em;color:#1b1b3a;margin:0 0 22px}
.hsrch{display:flex;align-items:center;height:60px;border:2px solid #1b1b3a;border-radius:999px;padding:0 8px 0 24px;background:#fff;transition:box-shadow .2s}
.hsrch:focus-within{box-shadow:0 0 0 4px #e0e3ff}.hsrch input{flex:1;min-width:0;border:0;outline:0;font:500 17px Inter,'Noto Sans KR',sans-serif;background:none}
.hsrch button{width:46px;height:46px;border:0;border-radius:50%;background:#4f46e5;color:#fff;cursor:pointer;display:grid;place-items:center;transition:filter .2s}.hsrch button:hover{filter:brightness(.92)}
.hchips{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.hchips a{height:38px;padding:0 15px;border-radius:999px;background:#f4f5fa;color:#1b1b3a;font-size:15px;display:inline-flex;align-items:center;text-decoration:none;border:1px solid transparent;transition:border-color .2s}.hchips a:hover{border-color:#1b1b3a}.hchips a:first-child{background:#eef0ff;color:#3730a3;font-weight:600}
.bstk{position:relative;height:260px}.bc{position:absolute;inset:0 30px 0 0;border-radius:24px;padding:28px;display:flex;gap:18px;align-items:center;box-shadow:0 10px 30px rgba(27,27,58,.10);text-decoration:none;color:#1b1b3a;transition:transform .6s cubic-bezier(.2,.8,.2,1),opacity .6s}
.bc[data-p="0"]{z-index:3}.bc[data-p="1"]{transform:translateX(16px) scale(.94);opacity:.85;z-index:2}.bc[data-p="2"]{transform:translateX(30px) scale(.88);opacity:.6;z-index:1}
.bc small{display:block;font:700 13px Inter,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#3730a3;margin-bottom:8px}.bc b{display:block;font:700 24px/1.25 Inter,'Noto Sans KR',sans-serif}.bc em{display:inline-flex;margin-top:14px;height:42px;padding:0 16px;border-radius:12px;background:#4f46e5;color:#fff;font:600 15px Inter,sans-serif;font-style:normal;align-items:center}
.bc img{width:160px;height:160px;object-fit:cover;border-radius:16px;flex:none;animation:floaty 3.2s ease-in-out infinite}@keyframes floaty{0%,100%{transform:translateY(0) rotate(-1deg)}50%{transform:translateY(-8px) rotate(1deg)}}
.bctl{position:absolute;right:46px;bottom:14px;z-index:5;display:flex;align-items:center;gap:4px;background:rgba(27,27,58,.6);color:#fff;border-radius:999px;padding:3px 5px 3px 12px;font:600 13px Inter,sans-serif}.bctl button{width:26px;height:26px;border:0;border-radius:50%;background:none;color:#fff;font-size:16px;cursor:pointer}.bctl button:hover{background:rgba(255,255,255,.2)}
.ctiles{display:grid;grid-template-columns:repeat(var(--n,11),minmax(0,1fr));gap:6px;padding-top:18px;padding-bottom:28px}
.ctile{display:flex;flex-direction:column;align-items:center;gap:8px;padding:10px 2px;border-radius:16px;color:#1b1b3a;font-weight:600;font-size:14px;line-height:1.25;text-align:center;text-decoration:none;position:relative}
.ctile svg{width:58px;height:58px;transition:transform .25s}.ctile:hover svg{transform:translateY(-5px)}a.ctile:hover{background:#f7f8fc}div.ctile{color:#8a8da3}div.ctile svg{opacity:.55}
.ctile .nw{position:absolute;top:2px;font:700 10px Inter,sans-serif;color:#fff;background:#c2410c;border-radius:999px;padding:1px 6px}
@media(max-width:760px){.hsrch{display:none}.htop h1{margin-bottom:14px}}
@media(max-width:900px){.htop{grid-template-columns:1fr;gap:22px;padding-top:20px}.bstk{height:220px}.bc{padding:20px}.bc img{width:120px;height:120px}.bc b{font-size:20px}.ctiles{grid-template-columns:repeat(4,minmax(0,1fr))}.ctile svg{width:48px;height:48px}.ctile{font-size:13px}}
@media(prefers-reduced-motion:reduce){.cyc-in,.bc img{animation:none}.bc{transition:none}}
</style>`;

// slides: [{href, img, kicker, title}] (3)
export function homeTop(lang, L, esc, slides) {
  const tx = tx3(lang);
  const chips = [
    [tx('Christmas coloring', '크리스마스 컬러링', 'クリスマスぬりえ'), '/christmas'],
    [tx('Paint by numbers', '숫자 색칠 도안', '数字ぬりえ'), '/shop/c?k=pbn'],
    [tx('Cricut stickers', '크리컷 스티커', 'Cricutステッカー'), '/shop/c?q=sticker'],
    [tx('Large-print puzzles', '큰 글씨 퍼즐', '大きな文字のパズル'), '/shop/c?k=puz'],
  ].map(([n, h]) => `<a href="${L(lang, h)}">${esc(n)}</a>`).join('');
  const n = slides.length;
  const stack = slides.map((s, i) => `<a class="bc" data-p="${i}" href="${L(lang, s.href)}" style="background:${s.bg}"${i ? ' tabindex="-1"' : ''}><div style="flex:1;min-width:0"><small>${esc(s.kicker)}</small><b>${esc(s.title)}</b><em>${tx('Shop now', '바로 보기', '見てみる')}</em></div><img src="${s.img}" alt="" ${i ? 'loading="lazy"' : ''}></a>`).join('');
  const GOODS_SVG = '<svg viewBox="0 0 56 56" aria-hidden="true"><rect x="7" y="9" width="42" height="38" rx="4" fill="#FFFFFF" stroke="#4F46E5" stroke-width="3"/><rect x="13" y="15" width="30" height="26" rx="2" fill="#EEF0FA"/><circle cx="22" cy="25" r="4" fill="#F59E0B"/><circle cx="34" cy="25" r="4" fill="#0EA5A4"/><path d="M15 39c2-6 5-8 7-8s5 2 6 5c1-3 4-5 6-5s5 2 7 8" fill="#4F46E5"/><path d="M28 3l1.8 3.6 4 .6-2.9 2.8.7 4-3.6-1.9-3.6 1.9.7-4-2.9-2.8 4-.6z" fill="#E11D74"/></svg>';
  const goodsTile = lang === 'ko' ? `<a class="ctile" href="/ko/goods/"><span class="nw">NEW</span>${GOODS_SVG}맞춤 상품</a>` : '';
  const tiles = goodsTile + CATS.map((c) => {
    const inner = `${c.isNew ? `<span class="nw">${c.soon ? tx('SOON', '준비 중', '準備中') : 'NEW'}</span>` : ''}${TILE_SVG[c.ic]}${pick(lang, c.n)}`;
    return c.soon ? `<div class="ctile" title="${tx('Coming soon', '준비 중', '準備中')}">${inner}</div>` : `<a class="ctile" href="${L(lang, c.href)}">${inner}</a>`;
  }).join('') + `<a class="ctile" href="${L(lang, '/shop/c')}">${TILE_SVG[10]}${tx('All categories', '전체 보기', 'すべて')}</a>`;
  return `${TOP_CSS}<section class="wrap htop"><div><h1>${tx('Printables for every need,<br>ready in seconds', '필요한 인쇄물,<br>결제하면 바로 받아요', '必要なプリントを、<br>すぐにダウンロード')}</h1>
<form class="hsrch" action="${L(lang, '/shop/c')}" role="search"><input name="q" placeholder="${tx('What are you looking for?', '어떤 인쇄물이 필요하세요?', '何をお探しですか？')}" aria-label="${tx('Search', '검색', '検索')}"><button aria-label="${tx('Search', '검색', '検索')}"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg></button></form>
<div class="hchips">${chips}</div></div>
<div class="bstk" aria-roledescription="carousel">${stack}<div class="bctl"><span class="bno">1 / ${n}</span><button type="button" class="bpv" aria-label="${tx('Previous', '이전', '前へ')}">‹</button><button type="button" class="bnx" aria-label="${tx('Next', '다음', '次へ')}">›</button></div></div></section>
<nav class="wrap ctiles"${lang === 'ko' ? ' style="--n:12"' : ''} aria-label="${tx('Categories', '카테고리', 'カテゴリー')}">${tiles}</nav>
<script>(function(){var r=document.querySelector('.bstk');if(!r)return;var c=[].slice.call(r.querySelectorAll('.bc')),n=c.length,i=0,t;function go(k){i=(k+n)%n;c.forEach(function(e,j){var p=(j-i+n)%n;e.setAttribute('data-p',p);e.tabIndex=p?-1:0});r.querySelector('.bno').textContent=(i+1)+' / '+n}function auto(){clearInterval(t);t=setInterval(function(){go(i+1)},5000)}r.querySelector('.bpv').onclick=function(){go(i-1);auto()};r.querySelector('.bnx').onclick=function(){go(i+1);auto()};r.onmouseenter=function(){clearInterval(t)};r.onmouseleave=auto;auto()})();</script>`;
}
