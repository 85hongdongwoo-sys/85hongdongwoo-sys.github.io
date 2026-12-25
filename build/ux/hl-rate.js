/* 홍라이프 — 도구 별점 + 나만 보는 의견 (두 사이트 공용, 2026-12-10)
   서버: build/worker/hl-rate.js (Cloudflare Worker). API 주소가 비어 있으면 아무것도 안 보여요. */
(function () {
  'use strict';
  var API = window.HLRATE_API || 'https://hl-rate.85hongdongwoo.workers.dev';
  if (!API || API.indexOf('__') === 0) return;
  var site = /honglifecalc\.com$/.test(location.hostname) ? 'calc' : 'kr';
  var P = site + ':' + location.pathname.replace(/\/index\.html$/, '/');
  var ko = /^ko/i.test(document.documentElement.lang || '') || site === 'kr';
  var T = ko ? { q: '이 도구 어땠나요?', thx: '고마워요!', avg: '평균', ppl: '명', ask: '바라는 점이나 고쳤으면 하는 점이 있으면 남겨 주세요. 공개되지 않고 만든 사람에게만 전달돼요.', ph: '예: 결과를 엑셀로 받고 싶어요', send: '보내기', sent: '전달했어요. 고마워요!', err: '잠시 뒤 다시 해 주세요.', change: '별을 다시 누르면 바꿀 수 있어요.' }
    : { q: 'Was this tool helpful?', thx: 'Thanks!', avg: 'Average', ppl: 'ratings', ask: 'Anything we should add or fix? Only the maker sees this — it is never published.', ph: 'e.g. Let me download the result as a spreadsheet', send: 'Send', sent: 'Sent — thank you!', err: 'Please try again in a moment.', change: 'Tap a star again to change your rating.' };
  var anchor = document.getElementById('tool') || document.getElementById('bw') || document.getElementById('sk') || document.getElementById('hl-steps') || document.getElementById('out');
  if (!anchor) return;
  var host = anchor.closest('section') || anchor;
  if (document.querySelector('.hlrate')) return;
  function ls(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  var cid = ls('hlrate:cid'); if (!cid) { cid = (Math.random().toString(36).slice(2) + Date.now().toString(36) + Math.random().toString(36).slice(2)).replace(/[^a-z0-9]/g, '').slice(0, 24); ls('hlrate:cid', cid); }
  var mine = +ls('hlrate:' + P) || 0;
  var acc = site === 'calc' ? '#4F46E5' : '#14286A', star = site === 'calc' ? '#7C3AED' : '#F5B301';
  var css = '.hlrate{margin:14px 0 0;padding:16px 18px;border:1px solid #E5E7EB;border-radius:18px;background:#fff;color:#0F172A}' +
    '.hlrate .r1{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px}.hlrate b{font-size:16px}' +
    '.hlrate .st{display:inline-flex;gap:2px}.hlrate .st button{width:40px;height:40px;border:0;background:none;font-size:28px;line-height:1;color:#CBD5E1;cursor:pointer;padding:0}' +
    '.hlrate .st button.on{color:' + star + '}.hlrate .st button:focus-visible{outline:3px solid rgba(79,70,229,.35);border-radius:8px}' +
    '.hlrate .av{font-size:14px;color:#475569}.hlrate .fb{margin-top:10px}.hlrate .fb p{margin:0 0 6px;font-size:14px;color:#475569}' +
    '.hlrate textarea{width:100%;box-sizing:border-box;min-height:70px;font:16px/1.4 inherit;padding:10px 12px;border:1px solid #CBD5E1;border-radius:12px;resize:vertical}' +
    '.hlrate .sd{margin-top:6px;min-height:40px;padding:0 16px;border-radius:10px;border:0;background:' + acc + ';color:#fff;font:600 14px inherit;cursor:pointer}' +
    '.hlrate .ms{font-size:13px;color:#047857;margin-left:8px}';
  var stl = document.createElement('style'); stl.textContent = css; document.head.appendChild(stl);
  var box = document.createElement('section'); box.className = 'hlrate'; box.setAttribute('aria-label', T.q);
  box.innerHTML = '<div class="r1"><b>' + T.q + '</b><span class="st" role="radiogroup" aria-label="' + T.q + '">' +
    [1, 2, 3, 4, 5].map(function (i) { return '<button type="button" role="radio" aria-checked="false" aria-label="' + i + (ko ? '점' : ' star' + (i > 1 ? 's' : '')) + '" data-s="' + i + '">★</button>'; }).join('') +
    '</span><span class="av"></span></div><div class="fb" hidden><p>' + T.ask + '</p><textarea maxlength="600" placeholder="' + T.ph + '"></textarea><button type="button" class="sd">' + T.send + '</button><span class="ms" aria-live="polite"></span></div>';
  host.after(box);
  var btns = box.querySelectorAll('.st button'), av = box.querySelector('.av'), fb = box.querySelector('.fb');
  function paint(v) { btns.forEach(function (b) { var on = +b.dataset.s <= v; b.classList.toggle('on', on); b.setAttribute('aria-checked', String(+b.dataset.s === v)); }); }
  function showAvg(d) { if (d && d.n >= 3) av.textContent = T.avg + ' ' + d.avg.toFixed(1) + ' · ' + d.n.toLocaleString() + (ko ? T.ppl : ' ' + T.ppl); else if (mine) av.textContent = T.change; }
  paint(mine); if (mine) fb.hidden = false;
  fetch(API + '/r?p=' + encodeURIComponent(P)).then(function (r) { return r.json(); }).then(showAvg).catch(function () {});
  btns.forEach(function (b) {
    b.addEventListener('mouseenter', function () { paint(+b.dataset.s); });
    b.addEventListener('mouseleave', function () { paint(mine); });
    b.addEventListener('click', function () {
      mine = +b.dataset.s; ls('hlrate:' + P, String(mine)); paint(mine); fb.hidden = false; av.textContent = T.thx;
      fetch(API + '/r', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ p: P, s: mine, c: cid }) })
        .then(function (r) { return r.json(); }).then(function (d) { if (d && d.ok) showAvg(d); }).catch(function () {});
      try { if (window.gtag) gtag('event', 'tool_rating', { rating: mine, page_path: location.pathname }); } catch (e) {}
    });
  });
  box.querySelector('.sd').addEventListener('click', function () {
    var ta = box.querySelector('textarea'), ms = box.querySelector('.ms'), t = ta.value.trim();
    if (t.length < 2) { ta.focus(); return; }
    fetch(API + '/f', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ p: P, t: t, s: mine, l: document.documentElement.lang }) })
      .then(function (r) { if (!r.ok) throw 0; ta.value = ''; ms.textContent = T.sent; })
      .catch(function () { ms.style.color = '#B91C1C'; ms.textContent = T.err; });
  });
})();
