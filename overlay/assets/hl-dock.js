/* 홍라이프 도구 — 저장·공유 바 (2026-11-29)
   본문 맨 아래에 '이 도구 저장·공유하기' 묶음을 넣고, 스크롤하면 작은 바가 화면 아래(PC는 오른쪽)에 따라다닌다.
   다른 회사 로고는 쓰지 않고 글자로만 표시. 카카오톡은 링크 복사로 대신. */
(function () {
  if (window.__hlDock) return; window.__hlDock = 1;
  var D = document, W = window, url = location.href.split('#')[0], title = (D.title || '').split(' | ')[0];
  if (/\/(widget|embed)\//.test(location.pathname)) return;
  var enc = encodeURIComponent;
  var L = [
    ['blog', '네이버 블로그', 'https://share.naver.com/web/shareView?url=' + enc(url) + '&title=' + enc(title)],
    ['band', '밴드', 'https://band.us/plugin/share?body=' + enc(title + '\n' + url) + '&route=' + enc(location.host)],
    ['x', 'X', 'https://twitter.com/intent/tweet?url=' + enc(url) + '&text=' + enc(title)],
    ['fb', '페이스북', 'https://www.facebook.com/sharer/sharer.php?u=' + enc(url)],
    ['th', '스레드', 'https://www.threads.net/intent/post?text=' + enc(title + ' ' + url)],
    ['ig', '인스타그램', ''],
    ['fav', '즐겨찾기', ''],
    ['copy', '링크 복사', '']
  ];
  var css = '.hl-dk{--dk:#1e1b4b;--dk2:#4f46e5;font-family:inherit}' +
    '.hl-dk-box{margin:28px auto 12px;max-width:960px;padding:18px 18px 14px;border:1px solid #e5e7eb;border-radius:16px;background:#fff;box-sizing:border-box}' +
    '.hl-dk-box h2{margin:0 0 4px;font-size:17px;color:#0f172a}.hl-dk-box p{margin:0 0 12px;font-size:13.5px;color:#64748b}' +
    '.hl-dk-row{display:flex;flex-wrap:wrap;gap:8px}' +
    '.hl-dk a,.hl-dk button{appearance:none;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:9px 14px;border-radius:999px;border:1px solid #e5e7eb;background:#f8fafc;color:#0f172a;font-family:inherit;font-weight:600;font-size:14px;line-height:1.2;text-decoration:none;white-space:nowrap}' +
    '.hl-dk a:hover,.hl-dk button:hover{border-color:#a5b4fc;background:#eef2ff;color:#3730a3}' +
    '.hl-dk .pri{background:var(--dk2);color:#fff;border-color:transparent}.hl-dk .pri:hover{background:#4338ca;color:#fff}' +
    '.hl-dk-fl{position:fixed;z-index:9990;left:50%;bottom:12px;transform:translate(-50%,140%);transition:transform .28s ease,opacity .28s;opacity:0;display:flex;gap:6px;padding:6px;border-radius:999px;background:rgba(30,27,75,.94);box-shadow:0 8px 28px rgba(15,23,42,.28);max-width:calc(100vw - 20px);overflow-x:auto;scrollbar-width:none}' +
    '.hl-dk-fl::-webkit-scrollbar{display:none}.hl-dk-fl.on{transform:translate(-50%,0);opacity:1}' +
    '.hl-dk-fl a,.hl-dk-fl button{background:transparent;border-color:rgba(255,255,255,.18);color:#fff;padding:8px 12px;font-size:13px}' +
    '.hl-dk-fl a:hover,.hl-dk-fl button:hover{background:rgba(255,255,255,.12);color:#fff;border-color:rgba(255,255,255,.35)}' +
    '.hl-dk-fl .x{border:0;padding:8px 10px;opacity:.7}' +
    '@media(min-width:1100px){.hl-dk-fl{left:auto;right:16px;bottom:50%;transform:translate(140%,50%);flex-direction:column;border-radius:18px;overflow:visible}.hl-dk-fl.on{transform:translate(0,50%)}}' +
    '.hl-dk-toast{position:fixed;z-index:9999;left:50%;bottom:76px;transform:translateX(-50%);background:#0f172a;color:#fff;padding:10px 16px;border-radius:12px;font-size:14px;max-width:calc(100vw - 32px);box-shadow:0 8px 24px rgba(0,0,0,.25)}' +
    '@media print{.hl-dk-box,.hl-dk-fl{display:none}}';
  function toast(m) { var t = D.createElement('div'); t.className = 'hl-dk-toast'; t.textContent = m; D.body.appendChild(t); setTimeout(function () { t.remove(); }, 3200); }
  function copy(cb) {
    var done = function () { cb && cb(); };
    if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { prompt('이 주소를 복사해 주세요', url); });
    else { prompt('이 주소를 복사해 주세요', url); }
  }
  function act(k, href) {
    if (href) { W.open(href, '_blank', 'noopener,width=620,height=640'); return; }
    if (k === 'copy') copy(function () { toast('링크를 복사했어요. 카카오톡·문자에 붙여 넣으면 돼요.'); });
    else if (k === 'ig') copy(function () { toast('링크를 복사했어요. 인스타그램 스토리의 링크 스티커나 프로필에 붙여 넣어 주세요.'); });
    else if (k === 'fav') {
      var mac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent), mob = /Android|iPhone|iPad/.test(navigator.userAgent);
      toast(mob ? '브라우저 메뉴(⋮ 또는 공유)에서 "홈 화면에 추가"나 "북마크"를 눌러 주세요.' : (mac ? '⌘ + D 를 누르면 즐겨찾기에 저장돼요.' : 'Ctrl + D 를 누르면 즐겨찾기에 저장돼요.'));
    } else if (k === 'share') navigator.share({ title: title, url: url }).catch(function () {});
  }
  function btn(k, label, href, cls) {
    var b = D.createElement(href ? 'a' : 'button');
    if (href) { b.href = href; b.target = '_blank'; b.rel = 'noopener nofollow'; } else b.type = 'button';
    b.textContent = label; if (cls) b.className = cls; b.setAttribute('data-k', k);
    b.addEventListener('click', function (e) { e.preventDefault(); act(k, href); try { gtag('event', 'dock_share', { method: k }); } catch (_) {} });
    return b;
  }
  function init() {
    var st = D.createElement('style'); st.textContent = css; D.head.appendChild(st);
    var main = D.querySelector('main') || D.body;
    var box = D.createElement('section'); box.className = 'hl-dk hl-dk-box'; box.setAttribute('aria-label', '저장·공유');
    box.innerHTML = '<h2>이 도구 저장·공유하기</h2><p>나중에 다시 쓰려면 즐겨찾기에 넣거나, 블로그·SNS에 공유해 두세요.</p>';
    var row = D.createElement('div'); row.className = 'hl-dk-row';
    if (navigator.share) row.appendChild(btn('share', '휴대폰으로 공유', '', 'pri'));
    L.forEach(function (x) { row.appendChild(btn(x[0], x[1], x[2], x[0] === 'fav' && !navigator.share ? 'pri' : '')); });
    box.appendChild(row);
    var foot = main.querySelector('footer'); if (foot && foot.parentNode === main) main.insertBefore(box, foot); else main.appendChild(box);
    var fl = D.createElement('div'); fl.className = 'hl-dk hl-dk-fl'; fl.setAttribute('aria-label', '빠른 저장·공유');
    [navigator.share ? ['share', '공유'] : null, ['fav', '즐겨찾기'], ['blog', '블로그', L[0][2]], ['x', 'X', L[2][2]], ['copy', '링크']].forEach(function (x) { if (x) fl.appendChild(btn(x[0], x[1], x[2] || '')); });
    var close = D.createElement('button'); close.type = 'button'; close.className = 'x'; close.textContent = '✕'; close.setAttribute('aria-label', '닫기');
    var shut = false; close.onclick = function () { shut = true; fl.classList.remove('on'); };
    fl.appendChild(close); D.body.appendChild(fl);
    var tick = false;
    function upd() {
      tick = false; if (shut) return;
      var sc = W.scrollY || D.documentElement.scrollTop, h = D.documentElement.scrollHeight - innerHeight;
      var r = box.getBoundingClientRect(), boxVis = r.top < innerHeight && r.bottom > 0;
      fl.classList.toggle('on', sc > Math.min(500, h * 0.2) && !boxVis);
    }
    W.addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(upd); } }, { passive: true });
    upd();
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init); else init();
})();
