// Verified-buyer product reviews: stars + text, stored in D1 (UDB).
// A review is accepted only with a valid Polar license key from an order of that product.
import { pkItem, paidByKey, polarApi } from './catalog.js';
import { PRODUCTS } from './i18n.js';

let ready = false;
async function ensure(db) {
  if (ready) return;
  await db.prepare('CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY AUTOINCREMENT, slug TEXT NOT NULL, rating INTEGER NOT NULL, name TEXT, body TEXT, lang TEXT, cust TEXT, created INTEGER, hidden INTEGER DEFAULT 0, UNIQUE(slug, cust))').run();
  await db.prepare('CREATE INDEX IF NOT EXISTS reviews_slug ON reviews(slug, hidden, created)').run();
  try { await db.prepare('ALTER TABLE reviews ADD COLUMN free INTEGER DEFAULT 0').run(); } catch { }
  ready = true;
}
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
const sha = async (s) => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))).map((b) => b.toString(16).padStart(2, '0')).join('');

export async function getReviews(env, slug) {
  if (!env.UDB) return { n: 0, avg: 0, list: [] };
  try {
    await ensure(env.UDB);
    const s = await env.UDB.prepare('SELECT COUNT(*) n, AVG(rating) a FROM reviews WHERE slug = ? AND hidden = 0').bind(slug).first();
    const list = s && s.n ? ((await env.UDB.prepare('SELECT rating, name, body, created, free FROM reviews WHERE slug = ? AND hidden = 0 ORDER BY created DESC LIMIT 30').bind(slug).all()).results || []) : [];
    return { n: (s && s.n) || 0, avg: s && s.n ? Math.round(s.a * 10) / 10 : 0, list };
  } catch { return { n: 0, avg: 0, list: [] }; }
}

// structured data: only when real reviews exist
export function reviewLd(r, name) {
  if (!r || !r.n) return {};
  return {
    aggregateRating: { '@type': 'AggregateRating', ratingValue: r.avg, reviewCount: r.n, bestRating: 5, worstRating: 1 },
    review: r.list.slice(0, 5).map((x) => ({ '@type': 'Review', reviewRating: { '@type': 'Rating', ratingValue: x.rating, bestRating: 5 }, author: { '@type': 'Person', name: x.name || 'Verified buyer' }, datePublished: new Date(x.created).toISOString().slice(0, 10), reviewBody: (x.free ? '[Received a free copy for review] ' : '') + (x.body || '') })),
  };
}

const STAR = (v, size = 16) => {
  let o = '';
  for (let i = 1; i <= 5; i++) { const f = Math.max(0, Math.min(1, v - i + 1)); o += `<i style="width:${size}px;height:${size}px"><b style="width:${Math.round(f * 100)}%"></b></i>`; }
  return `<span class="rvs" role="img" aria-label="${v} / 5">${o}</span>`;
};
export const RV_CSS = `<style>.rvs{display:inline-flex;gap:2px;vertical-align:-2px}.rvs i{position:relative;display:inline-block;background:#d9d6e8;-webkit-mask:var(--st) center/contain no-repeat;mask:var(--st) center/contain no-repeat}.rvs b{position:absolute;inset:0 auto 0 0;background:#f2b01e}
:root{--st:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M12 2l2.9 6.6 7.1.6-5.4 4.7 1.6 7L12 17.3 5.8 20.9l1.6-7L2 9.2l7.1-.6z'/%3E%3C/svg%3E")}
.rvbox{max-width:860px;margin:40px auto 0;scroll-margin-top:130px}.rvbox h3{margin:0 0 10px}.rvsum{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:14px}.rvsum .big{font:600 30px/1 Inter,sans-serif}
.rvl{list-style:none;padding:0;margin:0 0 18px;display:grid;gap:12px}.rvl li{border:1px solid var(--line,#e3e3ee);border-radius:12px;padding:14px 16px;background:#fff}.rvl .who{font-size:13px;color:var(--mute,#666);margin-top:6px}.rvl .vb{color:#2f7d4f;font-weight:600}
.rvl p{margin:8px 0 0;white-space:pre-line;overflow-wrap:anywhere}.rvf{border:1px solid var(--line,#e3e3ee);border-radius:12px;padding:6px 16px;background:#fafaff}.rvf summary{cursor:pointer;font-weight:600;padding:8px 0}
.rvf form{display:grid;gap:10px;padding:6px 0 14px}.rvf label{font-size:13px;font-weight:600}.rvf input[type=text],.rvf textarea{width:100%;box-sizing:border-box;border:1px solid #cfcfe0;border-radius:8px;padding:9px 10px;font:inherit}.rvf textarea{min-height:96px}
.rvpick{display:flex;flex-direction:row-reverse;justify-content:flex-end;gap:4px}.rvpick input{position:absolute;opacity:0;width:1px;height:1px}.rvpick label{width:30px;height:30px;cursor:pointer;background:#d9d6e8;-webkit-mask:var(--st) center/contain no-repeat;mask:var(--st) center/contain no-repeat}
.rvpick input:checked~label,.rvpick label:hover,.rvpick label:hover~label{background:#f2b01e}.rvpick input:focus-visible+label{outline:2px solid #5b4bd6}.rvmsg{font-size:14px;margin:0}.rvf button{justify-self:start}</style>`;

export function reviewHtml(lang, slug, r) {
  const tx = (e, k, j) => (lang === 'ko' ? k : lang === 'ja' ? (j || e) : e);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const d = (t) => new Date(t).toLocaleDateString(lang === 'ko' ? 'ko-KR' : lang === 'ja' ? 'ja-JP' : 'en-US', { year: 'numeric', month: 'short', day: 'numeric' });
  const sum = r.n
    ? `<div class="rvsum"><span class="big">${r.avg.toFixed(1)}</span>${STAR(r.avg, 22)}<span>${esc(tx(`${r.n} verified review${r.n > 1 ? 's' : ''}`, `구매 인증 리뷰 ${r.n}개`, `購入者レビュー ${r.n}件`))}</span></div>`
    : `<p class="small">${esc(tx('No reviews yet. Bought this? Your review helps other shoppers.', '아직 리뷰가 없어요. 구매하셨다면 첫 리뷰를 남겨 주세요.', 'まだレビューはありません。ご購入の方はぜひレビューをお寄せください。'))}</p>`;
  const list = r.n ? `<ul class="rvl">${r.list.map((x) => `<li>${STAR(x.rating)}${x.body ? `<p>${esc(x.body)}</p>` : ''}<div class="who">${esc(x.name || tx('Customer', '구매자', '購入者'))} · ${x.free ? `<span class="vb" style="color:#7a5bd0">✓ ${esc(tx('Received a free copy for an honest review', '솔직한 후기 조건으로 무료 제공받음', 'レビュー用に無料提供'))}</span>` : `<span class="vb">✓ ${esc(tx('Verified purchase', '구매 인증', '購入確認済み'))}</span>`} · ${d(x.created)}</div></li>`).join('')}</ul>` : '';
  const radios = [5, 4, 3, 2, 1].map((v) => `<input type="radio" name="rating" id="rv${v}" value="${v}"${v === 5 ? ' checked' : ''}><label for="rv${v}" title="${v}"></label>`).join('');
  const form = `<details class="rvf"${r.n ? '' : ' open'}><summary>${esc(tx('Write a review', '리뷰 쓰기', 'レビューを書く'))}</summary><form id="rvform" novalidate>
<div><label>${esc(tx('Your rating', '별점', '評価'))}</label><div class="rvpick">${radios}</div></div>
<div><label for="rvbody">${esc(tx('Your review', '후기', 'レビュー'))}</label><textarea id="rvbody" name="body" maxlength="1500" placeholder="${esc(tx('How did you use it? What did you like?', '어떻게 쓰셨나요? 어떤 점이 좋았나요?', 'どのように使いましたか？'))}"></textarea></div>
<div><label for="rvname">${esc(tx('Name shown (optional)', '표시할 이름 (선택)', '表示名（任意）'))}</label><input type="text" id="rvname" name="name" maxlength="40" autocomplete="given-name"></div>
<div><label for="rvkey">${esc(tx('License key from your purchase email', '구매 메일의 라이선스 키', '購入メールのライセンスキー'))}</label><input type="text" id="rvkey" name="key" maxlength="100" autocomplete="off" spellcheck="false" placeholder="XXXX-XXXX-…"><p class="small" style="margin:4px 0 0">${esc(tx('Only buyers can post. Find the key in your Polar receipt email or customer portal. It is never shown.', '구매한 분만 쓸 수 있어요. 폴라 결제 메일이나 고객 포털에 있는 키를 넣어 주세요. 키는 공개되지 않아요.', 'ご購入者のみ投稿できます。キーは公開されません。'))}</p></div>
<button class="pill" type="submit">${esc(tx('Post review', '리뷰 등록', '投稿する'))}</button><p class="rvmsg" id="rvmsg" role="status"></p></form></details>`;
  const js = `<script>(function(){var f=document.getElementById('rvform');if(!f)return;f.addEventListener('submit',function(e){e.preventDefault();var m=document.getElementById('rvmsg'),b=f.querySelector('button');var d={slug:${JSON.stringify(slug)},lang:${JSON.stringify(lang)},rating:+(f.querySelector('input[name=rating]:checked')||{}).value,body:f.body.value,name:f.name.value,key:f.key.value};if(!d.key.trim()){m.textContent=${JSON.stringify(tx('Please enter the license key from your purchase email.', '구매 메일의 라이선스 키를 넣어 주세요.', 'ライセンスキーを入力してください。'))};return}b.disabled=true;m.textContent='…';fetch('/api/review',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(d)}).then(function(r){return r.json()}).then(function(j){b.disabled=false;m.textContent=j.msg||(j.ok?'OK':'Error');if(j.ok){f.reset();setTimeout(function(){location.reload()},1200)}}).catch(function(){b.disabled=false;m.textContent='Error'})})})()</script>`;
  return `${RV_CSS}<section class="rvbox" id="reviews"><h3>${esc(tx('Customer reviews', '구매 후기', 'カスタマーレビュー'))}</h3>${sum}${list}${form}</section>${js}`;
}

// small inline stars for product cards / headers
export function starsInline(r, lang) {
  if (!r || !r.n) return '';
  return `${RV_CSS}<a href="#reviews" style="display:inline-flex;align-items:center;gap:6px;font-size:14px;margin:4px 0 8px">${STAR(r.avg)}<span>${r.avg.toFixed(1)} (${r.n})</span></a>`;
}

// checkout-link id -> product ids (cached 12h in KV)
async function linkProducts(env, linkUrl) {
  const id = (String(linkUrl).match(/polar_cl_([A-Za-z0-9]+)/) || [])[1]; if (!id) return [];
  let map = await env.VIDS.get('rv:clmap', { type: 'json' }).catch(() => null);
  if (!map || !map[id]) {
    map = {};
    for (let p = 1; p <= 15; p++) {
      const r = await polarApi(env, '/checkout-links/?limit=100&page=' + p); if (!r) break;
      (r.items || []).forEach((c) => { const k = (String(c.url || '').match(/polar_cl_([A-Za-z0-9]+)/) || [])[1]; if (k) map[k] = (c.products || []).map((x) => x.id); });
      if ((r.items || []).length < 100) break;
    }
    await env.VIDS.put('rv:clmap', JSON.stringify(map), { expirationTtl: 43200 }).catch(() => { });
  }
  return map[id] || [];
}

async function boughtProduct(env, slug, key) {
  const it = await pkItem(env, slug).catch(() => null);
  const v = await fetch('https://api.polar.sh/v1/customer-portal/license-keys/validate', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ key, organization_id: env.POLAR_ORG_ID }) }).catch(() => null);
  const j = v && v.ok ? await v.json().catch(() => ({})) : {};
  if (j.status !== 'granted' || !j.customer_id) return null;
  if (it) return (await paidByKey(env, it, key)) ? { cust: j.customer_id, free: 0 } : '';
  const p = PRODUCTS.find((x) => x.slug === slug); if (!p) return '';
  const link = /^https:\/\/buy\.polar\.sh\//.test(p.checkout || '') ? p.checkout : env[p.checkout];
  const pids = await linkProducts(env, link || '');
  for (const pid of pids) {
    const o = await polarApi(env, '/orders/?customer_id=' + encodeURIComponent(j.customer_id) + '&product_id=' + encodeURIComponent(pid) + '&limit=20');
    const ok = o && (o.items || []).filter((x) => x.paid !== false && x.status !== 'refunded');
    if (ok && ok.length) return { cust: j.customer_id, free: ok.every((x) => !(x.net_amount > 0)) ? 1 : 0 };
  }
  return '';
}

export async function reviewApi(req, env, purge) {
  const url = new URL(req.url);
  if (req.method === 'GET') {
    // owner moderation: /api/review?tok=…&slug=… (list) or &hide=ID / &show=ID
    if (!env.PK_HASH || (await sha(url.searchParams.get('tok') || '')) !== env.PK_HASH) return J({ ok: false }, 403);
    await ensure(env.UDB);
    const hide = +url.searchParams.get('hide') || 0, show = +url.searchParams.get('show') || 0;
    if (hide || show) { await env.UDB.prepare('UPDATE reviews SET hidden = ? WHERE id = ?').bind(hide ? 1 : 0, hide || show).run(); const rw = await env.UDB.prepare('SELECT slug FROM reviews WHERE id = ?').bind(hide || show).first(); if (rw && purge) await purge(['', '/ko', '/ja'].flatMap((l) => [l + '/shop/' + rw.slug, l + '/shop/c/' + rw.slug])); }
    const rows = (await env.UDB.prepare('SELECT id, slug, rating, name, body, created, hidden FROM reviews ORDER BY created DESC LIMIT 200').all()).results || [];
    return J({ ok: true, rows });
  }
  let b = {}; try { b = await req.json(); } catch { }
  const lang = ['ko', 'ja'].includes(b.lang) ? b.lang : 'en';
  const tx = (e, k, j) => (lang === 'ko' ? k : lang === 'ja' ? (j || e) : e);
  const slug = String(b.slug || '').slice(0, 120), key = String(b.key || '').trim().slice(0, 100), rating = Math.round(+b.rating);
  const body = String(b.body || '').replace(/\r/g, '').trim().slice(0, 1500), name = String(b.name || '').replace(/[<>]/g, '').trim().slice(0, 40);
  if (!/^[a-z0-9-]+$/.test(slug) || !key || !(rating >= 1 && rating <= 5)) return J({ ok: false, msg: tx('Please choose a rating and enter your license key.', '별점을 고르고 라이선스 키를 넣어 주세요.', '評価とキーを入力してください。') });
  if (!env.UDB || !env.POLAR_ORG_ID) return J({ ok: false, msg: 'Reviews are not available right now.' });
  if (/(https?:\/\/|www\.)/i.test(body)) return J({ ok: false, msg: tx('Please remove links from your review.', '후기에서 링크를 빼 주세요.', 'リンクを削除してください。') });
  const got = await boughtProduct(env, slug, key), cust = got && got.cust;
  if (got === null) return J({ ok: false, msg: tx('That license key was not found. Please copy it from your purchase email.', '라이선스 키를 찾을 수 없어요. 구매 메일에서 다시 복사해 주세요.', 'キーが見つかりません。') });
  if (!cust) return J({ ok: false, msg: tx('This key is from a different product. Please use the key from this product\'s purchase.', '다른 상품의 키예요. 이 상품을 구매할 때 받은 키를 넣어 주세요.', '別の商品のキーです。') });
  await ensure(env.UDB);
  await env.UDB.prepare('INSERT INTO reviews (slug, rating, name, body, lang, cust, created, free) VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(slug, cust) DO UPDATE SET rating = excluded.rating, name = excluded.name, body = excluded.body, lang = excluded.lang, created = excluded.created, free = excluded.free')
    .bind(slug, rating, name, body, lang, cust, Date.now(), got.free || 0).run();
  if (purge) await purge(['', '/ko', '/ja'].flatMap((l) => [l + '/shop/' + slug, l + '/shop/c/' + slug]));
  return J({ ok: true, msg: tx('Thank you! Your review is posted.', '감사합니다! 리뷰가 등록됐어요.', 'ありがとうございます！') });
}
