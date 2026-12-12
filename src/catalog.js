import { saleLive, salePrice, salePriceHtml, saleCardPrice, saleNote, saleLink, saleOffer, saleDiscountId } from './sale.js';
import { getReviews, reviewHtml, reviewLd, starsInline } from './reviews.js';
import { currentUser } from './auth.js';
import { PRODUCTS } from './i18n.js';
import { AsyncLocalStorage } from 'node:async_hooks';
// request-scoped page language (de/fr/es pages are rendered as English and translated afterwards)
export const REQ = new AsyncLocalStorage();
const pageLang = (lang) => { const st = REQ.getStore(); return (st && st.trl) || lang; };
// products whose printed pages are in one language (item.cl) are shown only to visitors of that language
const langFit = (x, lang) => !x.cl || x.cl === pageLang(lang);
const langFirst = (arr, lang) => { const L = pageLang(lang); return [...arr.filter((x) => x.cl && x.cl === L), ...arr.filter((x) => !x.cl)]; };
// Large catalog of generated products (calendars, art-print sets, postcard sets, coloring books).
// Data lives in KV (env.VIDS) under pk:index and pk:item:<slug>, written by the private /api/pk/put endpoint.
// PDFs are built in the buyer's browser after the licence key from the receipt is checked against the product's benefit.

const IMG_HOSTS = ['openaccess-cdn.clevelandart.org', 'images.metmuseum.org', 'www.parismuseescollections.paris.fr', 'parismuseescollections.paris.fr', 'api.nga.gov', 'media.nga.gov', 'gongu.copyright.or.kr', 'upload.wikimedia.org'];
let IDX = null, IDX_AT = 0;

export const KIND = {
  cal: { en: 'Wall calendar 2027–2030', ko: '벽걸이 달력 2027–2030', ja: '壁掛けカレンダー 2027–2030', icon: '📅' },
  planner: { en: 'Planner 2027–2030', ko: '플래너 2027–2030', ja: 'プランナー 2027–2030', icon: '📒' },
  prints: { en: 'Printable art prints set', ko: '인쇄용 명화 포스터 세트', ja: '印刷用アートプリントセット', icon: '🖼' },
  cards: { en: 'Printable postcard set', ko: '인쇄용 엽서 세트', ja: '印刷用ポストカードセット', icon: '✉' },
  color: { en: 'Coloring book', ko: '컬러링북', ja: 'ぬりえ', icon: '🖍' },
  puz: { en: 'Large-print puzzle book', ko: '큰 글씨 퍼즐북', ja: '大きな文字のパズル本', icon: '🧩' },
  pbn: { en: 'Acrylic paint-by-number pattern', ko: '아크릴화 도안키트(범용)', ja: 'アクリル画 数字ぬりえ図案', icon: '🎨' },
  kids: { en: "Kids' coloring & activity book", ko: '어린이 컬러링북·활동지', ja: '子ども向けぬりえ・ワーク', icon: '🖍' },
  wb: { en: 'Workbook (print-ready PDF)', ko: '워크북 (인쇄용 PDF)', ja: 'ワークブック（印刷用PDF）', icon: '📘' },
  budget: { en: 'Budget planner spreadsheet (Excel & Google Sheets)', ko: '명화 가계부 (엑셀·구글 시트)', ja: '名画の家計簿（Excel・Googleスプレッドシート）', icon: '💰' },
};
// printables that work in any language (charts, planners): shown on every language edition
const UNIV = (x) => /^wb-(cls|life)$/.test(x.f || '');
const isArt = (it) => !!it && (/(^wallart-|wall-art)/.test(it.s || '') || it.ch === 'art1' || it.ch === 'art2' || it.ch === 'art3');
const kindOf = (it) => it && it.one ? { en: 'Printable art print (single artwork)', ko: '인쇄용 명화 포스터 (단품)', ja: '印刷用アートプリント（1点）', icon: '🖼' } : it && it.xl ? { en: 'Spreadsheet (Excel & Google Sheets)', ko: '스프레드시트 (엑셀·구글 시트)', ja: 'スプレッドシート（Excel・Googleスプレッドシート）', icon: '📊' } : it && it.ch === 'res1' ? { en: 'Editable resume templates (Word, Google Docs)', ko: '편집용 이력서 템플릿 (워드·구글 문서)', ja: '編集できる履歴書テンプレート（Word・Googleドキュメント）', icon: '📝' } : it && it.ch === 'stk1' ? { en: 'Digital & printable stickers (PDF)', ko: '디지털·인쇄용 스티커 (PDF)', ja: 'デジタル＆印刷用ステッカー（PDF）', icon: '🏷' } : it && it.ch === 'dp1' ? { en: 'Digital planner (hyperlinked PDF)', ko: '디지털 플래너 (하이퍼링크 PDF)', ja: 'デジタルプランナー（ハイパーリンクPDF）', icon: '📱' } : isArt(it) ? { en: 'Printable wall art (PDF)', ko: '인쇄용 벽걸이 아트 (PDF)', ja: '印刷用ウォールアート（PDF）', icon: '🖼' } : it && it.f === 'wb-life' ? { en: 'Printable PDF', ko: '인쇄용 PDF', ja: '印刷用PDF', icon: '📄' } : it && it.f === 'wb-cls' ? { en: 'Kids & classroom printable (PDF)', ko: '어린이·교실 인쇄물 (PDF)', ja: 'こども・教室プリント（PDF）', icon: '📄' } : KIND[it.k];
const KIND_ORDER = ['kids', 'wb', 'cal', 'planner', 'prints', 'cards', 'puz', 'pbn', 'color'];

export async function pkIndex(env) {
  if (IDX && Date.now() - IDX_AT < 300000) return IDX;
  const j = env.VIDS ? await env.VIDS.get('pk:index', { type: 'json', cacheTtl: 300 }) : null;
  IDX = Array.isArray(j) ? j : []; IDX_AT = Date.now(); return IDX;
}
let RD = null, RD_AT = 0;
async function pkRedir(env, slug, lang) {
  if (!RD || Date.now() - RD_AT > 300000) { RD = (env.VIDS && await env.VIDS.get('pk:redir', { type: 'json', cacheTtl: 300 })) || {}; RD_AT = Date.now(); }
  const to = RD[slug]; if (!to) return null;
  return new Response(null, { status: 301, headers: { location: (lang === 'en' ? '' : '/' + lang) + '/shop/c/' + to } });
}
const CH = new Map();
export async function pkItem(env, slug) {
  if (!env.VIDS) return null;
  const x = (await pkIndex(env)).find((i) => i.s === slug); if (!x) return null;
  let c = CH.get(x.ch);
  if (!c || Date.now() - c.at > 300000) { c = { at: Date.now(), d: (await env.VIDS.get('pk:ch:' + x.ch, { type: 'json', cacheTtl: 300 })) || {} }; CH.set(x.ch, c); }
  return c.d[slug] || null;
}

const sha = async (s) => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))).map((b) => b.toString(16).padStart(2, '0')).join('');
const J = (o, st = 200, h = {}) => new Response(JSON.stringify(o), { status: st, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...h } });
const CORS = { 'access-control-allow-origin': '*', 'access-control-allow-methods': 'POST, PUT, OPTIONS', 'access-control-allow-headers': 'content-type' };

// ---------- private writer (token-protected) ----------
export async function pkPut(req, env) {
  if (req.method === 'OPTIONS') return new Response(null, { headers: CORS });
  if (req.method === 'GET') { const u = new URL(req.url); if ((await sha(u.searchParams.get('tok') || '')) !== env.PK_HASH) return J({ ok: false }, 403, CORS); if (u.searchParams.get('trdel') && env.UDB) { const q = u.searchParams.get('trdel'); const r = await env.UDB.prepare('DELETE FROM tr WHERE out LIKE ?').bind('%' + q + '%').run().catch((e) => ({ error: String(e) })); return J({ ok: true, r }, 200, CORS); } if (u.searchParams.get('idx')) return J(await env.VIDS.get('pk:index', { type: 'json' }), 200, CORS); if (u.searchParams.get('ch')) { const c = u.searchParams.get('ch'); if (!/^[\w-]{1,40}$/.test(c)) return J({ ok: false }, 400, CORS); return J(await env.VIDS.get('pk:ch:' + c, { type: 'json' }), 200, CORS); } if (u.searchParams.get('pbnd')) { const it = await pkItem(env, u.searchParams.get('pbnd')); const ch = it && await env.VIDS.get('pk:pbnd:' + it.d, { type: 'json' }); return J(ch && ch[it.s] || null, 200, CORS); } if (u.searchParams.get('cid')) { const c = await polar(env, '/checkouts/' + u.searchParams.get('cid')); return J({ read: !!c, status: c && c.status, product: c && c.product_id, meta: c && c.metadata }, 200, CORS); } if (u.searchParams.get('prod')) { const pr = await polar(env, '/products/' + u.searchParams.get('prod')); return J({ read: !!pr, name: pr && pr.name, benefits: pr && (pr.benefits || []).map((b) => b.type + ':' + b.description), prices: pr && (pr.prices || []).map((x) => x.price_amount) }, 200, CORS); } if (u.searchParams.get('tiers')) return J(tiers(env), 200, CORS); const r = env.POLAR_TOKEN ? await fetch('https://api.polar.sh/v1/products/?limit=1', { headers: { authorization: 'Bearer ' + env.POLAR_TOKEN } }) : null; return J({ ok: true, token: !!env.POLAR_TOKEN, polar: r ? r.status : 0 }, 200, CORS); }
  if (!env.PK_HASH || !env.VIDS) return J({ ok: false }, 501, CORS);
  if (req.method === 'PUT') { const u = new URL(req.url); if ((await sha(u.searchParams.get('tok') || '')) !== env.PK_HASH) return J({ ok: false }, 403, CORS); const k = u.searchParams.get('k') || ''; if (!/^pk:(img|file):[\w-]+$/.test(k)) return J({ ok: false }, 400, CORS); await env.VIDS.put(k, await req.arrayBuffer()); return J({ ok: true }, 200, CORS); }
  let b; try { b = await req.json(); } catch { return J({ ok: false }, 400, CORS); }
  if ((await sha(String(b.tok || ''))) !== env.PK_HASH) return J({ ok: false }, 403, CORS);
  const puts = Array.isArray(b.puts) ? b.puts : [];
  for (const [k, v] of puts) if (/^pk:/.test(k)) await env.VIDS.put(k, /^pk:img:/.test(k) && typeof v === 'string' ? Uint8Array.from(atob(v), (ch) => ch.charCodeAt(0)) : typeof v === 'string' ? v : JSON.stringify(v));
  const dels = Array.isArray(b.dels) ? b.dels : [];
  for (const k of dels) if (/^pk:/.test(k)) await env.VIDS.delete(k);
  const add = Array.isArray(b.idxAdd) ? b.idxAdd : [];
  if (add.length) { const cur = (await env.VIDS.get('pk:index', { type: 'json' })) || []; const ss = new Set(add.map((x) => x.s)); await env.VIDS.put('pk:index', JSON.stringify(cur.filter((x) => !ss.has(x.s)).concat(add))); }
  IDX = null; CH.clear();
  return J({ ok: true, n: puts.length, d: dels.length, a: add.length }, 200, CORS);
}

// ---------- Paris Musées GraphQL relay (token-protected, used for harvesting) ----------
export async function pkParis(req, env) {
  if (req.method === 'OPTIONS') return new Response(null, { headers: CORS });
  let b; try { b = await req.json(); } catch { return J({ ok: false }, 400, CORS); }
  if ((await sha(String(b.tok || ''))) !== env.PK_HASH) return J({ ok: false }, 403, CORS);
  if (!env.PARIS_TOKEN) return J({ ok: false, err: 'no PARIS_TOKEN' }, 501, CORS);
  const r = await fetch('https://apicollections.parismusees.paris.fr/graphql', { method: 'POST', headers: { 'content-type': 'application/json', 'auth-token': env.PARIS_TOKEN }, body: JSON.stringify({ query: b.query, variables: b.variables || {} }) });
  return new Response(await r.text(), { status: r.status, headers: { 'content-type': 'application/json', ...CORS } });
}

// ---------- every artwork image used in catalog products (for the Studio picker search) ----------
export async function pkWorks(env, ctx) {
  const key = new Request('https://arttripstudio.com/__pkworks_v1');
  const hit = await caches.default.match(key); if (hit) return hit;
  const idx = await pkIndex(env); const chs = [...new Set(idx.filter((x) => x.k !== 'kids').map((x) => x.ch))];
  const seen = new Set(), out = [];
  for (const ch of chs) {
    const d = (await env.VIDS.get('pk:ch:' + ch, { type: 'json', cacheTtl: 300 })) || {};
    for (const it of Object.values(d)) {
      if (!it || it.k === 'kids' || !Array.isArray(it.w)) continue;
      for (const w of it.w) {
        const u = w.v || w.u; if (!u || seen.has(u) || !w.t) continue; seen.add(u);
        const src = /^https?:/.test(u) ? '/pi?u=' + encodeURIComponent(u) : u;
        out.push({ u: src, t: w.t, a: w.a || '', W: w.W || 0, H: w.H || 0 });
      }
    }
  }
  const r = new Response(JSON.stringify(out), { headers: { 'content-type': 'application/json', 'cache-control': 'public, max-age=3600' } });
  ctx && ctx.waitUntil(caches.default.put(key, r.clone())); return r;
}
// ---------- image proxy (allow-listed museum hosts only) ----------
export async function pkImg(url, ctx, env) {
  const u = url.searchParams.get('u') || '';
  let t; try { t = new URL(u); } catch { return new Response('bad', { status: 400 }); }
  if (t.protocol !== 'https:' || !IMG_HOSTS.includes(t.hostname)) return new Response('host', { status: 403 });
  const key = new Request('https://arttripstudio.com/pi?u=' + encodeURIComponent(u));
  const hit = await caches.default.match(key); if (hit) return hit;
  // the Paris museum server often answers 503 under load: keep a permanent copy of its pictures in KV once fetched
  const paris = /parismuseescollections\.paris\.fr$/.test(t.hostname) && env && env.VIDS;
  const kk = paris ? 'pimg:' + t.pathname.slice(-200) : '';
  if (paris) {
    const v = await env.VIDS.get(kk, { type: 'arrayBuffer', cacheTtl: 86400 });
    if (v) { const res = new Response(v, { headers: { 'content-type': 'image/jpeg', 'cache-control': 'public, max-age=2592000', 'access-control-allow-origin': '*' } }); ctx && ctx.waitUntil && ctx.waitUntil(caches.default.put(key, res.clone())); return res; }
  }
  // museum servers sometimes refuse a burst of requests: retry 429/5xx/network errors, never cache errors
  let r = null;
  for (let i = 0; i < 3; i++) {
    if (i) await new Promise((ok) => setTimeout(ok, 400 * i));
    try { r = await fetch(u, { headers: { 'user-agent': 'ArttripStudio/1.0 (+https://arttripstudio.com)' }, cf: { cacheEverything: true, cacheTtlByStatus: { '200-299': 2592000, '404': 60, '400-499': 0, '500-599': 0 } } }); } catch { r = null; }
    if (r && r.ok) break;
    const retry = !r || r.status === 429 || r.status >= 500;
    if (r && r.body) { try { await r.body.cancel(); } catch {} }
    if (!retry) break;
  }
  if (!r || !r.ok) return new Response('upstream ' + (r ? r.status : 'error'), { status: 502, headers: { 'cache-control': 'no-store' } });
  let body = r.body;
  if (paris) { const buf = await r.arrayBuffer(); body = buf; if (buf.byteLength > 1000 && buf.byteLength < 3000000) ctx && ctx.waitUntil && ctx.waitUntil(env.VIDS.put(kk, buf).catch(() => {})); }
  const res = new Response(body, { headers: { 'content-type': (r.headers.get('content-type') || 'image/jpeg').replace('pjpeg', 'jpeg'), 'cache-control': 'public, max-age=2592000', 'access-control-allow-origin': '*' } });
  ctx && ctx.waitUntil && ctx.waitUntil(caches.default.put(key, res.clone()));
  return res;
}
// museum CDNs that serve images to browsers directly: link them as-is so each picture is not a Worker request
const DIRECT_IMG = /^https:\/\/(openaccess-cdn\.clevelandart\.org|upload\.wikimedia\.org|images\.metmuseum\.org|media\.nga\.gov)\//;
// always through the Worker (same-origin, so pages can draw them on a canvas)
const piP = (u) => (u && u[0] === '/') ? (u.startsWith('/pk/svg/') ? u + '?c=2' : u) : '/pi?u=' + encodeURIComponent(u || '');
const pi = (u) => (u && u[0] === '/') ? (u.startsWith('/pk/svg/') ? u + '?c=2' : u) : DIRECT_IMG.test(u || '') ? u : '/pi?u=' + encodeURIComponent(u || '');

// ---------- unlock: (1) signed download pass, (2) Polar checkout id after payment, (3) licence key from the receipt ----------
const enc = new TextEncoder();
async function hmac(env, msg) {
  const k = await crypto.subtle.importKey('raw', enc.encode('pk-pass:' + (env.POLAR_TOKEN || env.PK_HASH || 'x')), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return Array.from(new Uint8Array(await crypto.subtle.sign('HMAC', k, enc.encode(msg)))).map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 40);
}
const passFor = async (env, slug) => { const exp = Date.now() + 365 * 864e5; return exp + '.' + (await hmac(env, slug + '|' + exp)); };
async function passOk(env, slug, pass) { const [exp, sig] = String(pass || '').split('.'); return !!sig && +exp > Date.now() && sig === (await hmac(env, slug + '|' + exp)); }
export const polarApi = (env, path) => polar(env, path);
const polar = (env, path) => fetch('https://api.polar.sh/v1' + path, { headers: { authorization: 'Bearer ' + env.POLAR_TOKEN, accept: 'application/json' } }).then((r) => r.ok ? r.json() : null).catch(() => null);
const tiers = (env) => { try { return JSON.parse(env.PK_TIERS || '{}'); } catch { return {}; } };
export const tierFor = (env, it) => { const t = tiers(env); return it.k === 'puz' ? t['puz' + it.p] : it.k === 'budget' ? t.planner : it.k === 'kids' || it.k === 'wb' ? t.color : t[it.k]; };
// printables normally sell at the tier price ($6.99); an item with another price is sold through the cart product with an ad-hoc price
const customPrice = (it) => it && (it.k === 'wb' || it.one) && typeof it.p === 'number' && Math.abs(it.p - 6.99) > 0.001;
export async function pkBuy(env, slug, url) {
  const it = await pkItem(env, slug); if (!it) return null;
  if (it.c) return Response.redirect(saleLink(it.s, it.c), 302);
  const tid = tierFor(env, it); if (!tid || !env.POLAR_TOKEN) return null;
  if (customPrice(it) && env.POLAR_CART_PID) return Response.redirect(url.origin + '/cart/buy?s=' + encodeURIComponent(it.s) + (url.searchParams.get('lang') ? '&lang=' + encodeURIComponent(url.searchParams.get('lang')) : '') + (url.searchParams.get('go') ? '&go=' + encodeURIComponent(url.searchParams.get('go')) : ''), 302);
  const lg = url.searchParams.get('lang'), pre = lg === 'ko' || lg === 'ja' ? '/' + lg : '';
  const j = await polarCheckout(env, { products: [tid], metadata: { slug }, success_url: url.origin + pre + '/dl/' + slug + '?checkout_id={CHECKOUT_ID}', allow_discount_codes: true, ...(saleDiscountId() ? { discount_id: saleDiscountId() } : {}) }, lg);
  return j && j.url ? Response.redirect(j.url, 303) : new Response('Checkout is temporarily unavailable. Please try again in a minute or write to hello@arttripstudio.com.', { status: 503 });
}

// ---- approximate local currency (display only; checkout is charged in USD) ----
let FXC = null;
export async function fxRates(env, ctx) {
  if (FXC && Date.now() - FXC.t < 6 * 3600e3) return FXC.r;
  let r = null;
  try { const v = env.VIDS && await env.VIDS.get('fx:usd', { type: 'json' }); if (v && Date.now() - v.t < 24 * 3600e3) r = v.r; } catch (e) {}
  if (!r) {
    try {
      const j = await fetch('https://api.frankfurter.dev/v1/latest?from=USD&to=KRW,JPY', { cf: { cacheTtl: 21600 }, signal: AbortSignal.timeout(1500) }).then((x) => x.ok ? x.json() : null);
      if (j && j.rates && j.rates.KRW > 500 && j.rates.JPY > 50) { r = { KRW: j.rates.KRW, JPY: j.rates.JPY }; if (env.VIDS) { const p = env.VIDS.put('fx:usd', JSON.stringify({ t: Date.now(), r })); ctx && ctx.waitUntil ? ctx.waitUntil(p) : await p; } }
    } catch (e) {}
  }
  r = r || { KRW: 1470, JPY: 156 };
  FXC = { t: Date.now(), r };
  return r;
}
export const fxText = (lang, usd, r) => {
  if (lang === 'ko') return '약 ' + (Math.round(usd * r.KRW / 100) * 100).toLocaleString('ko-KR') + '원';
  if (lang === 'ja') return '約' + (Math.round(usd * r.JPY / 10) * 10).toLocaleString('ja-JP') + '円';
  return '';
};
// script for ko/ja pages: adds "약 ○○원" / "約○○円" next to every .price and [data-usd]
export const fxScript = (lang, r) => (lang === 'ko' || lang === 'ja') ? `<style>.fx{display:block;font-family:Inter,system-ui,sans-serif;font-size:13px;font-weight:500;color:#6b6f86;margin-top:2px}.price .fx{font-size:14px}</style><script>(function(){var L=${JSON.stringify(lang)},R=${JSON.stringify(r)};function f(u){return L==='ko'?'약 '+(Math.round(u*R.KRW/100)*100).toLocaleString('ko-KR')+'원':'約'+(Math.round(u*R.JPY/10)*10).toLocaleString('ja-JP')+'円'}function run(root){(root||document).querySelectorAll('.price,[data-usd]').forEach(function(el){if(el.querySelector('.fx'))return;var u=parseFloat(el.getAttribute('data-usd')||(el.textContent.match(/\\$\\s*([\\d.]+)/)||[])[1]);if(!(u>0))return;var s=document.createElement('span');s.className='fx';s.textContent=f(u);el.appendChild(s)})}window.atFx=run;if(document.readyState!=='loading')run();else document.addEventListener('DOMContentLoaded',function(){run()})})();</script>` : '';

const CK_LOC = { ko: 'ko', ja: 'ja' };
// the product name Polar shows for an item (items are sold through shared Polar products)
const pname = (it) => customPrice(it) ? 'Arttrip Studio Cart Order' : ({ cal: 'Arttrip Wall Calendar 2027–2030', planner: 'Arttrip Planner or Budget Planner 2027–2030', budget: 'Arttrip Planner or Budget Planner 2027–2030', prints: 'Arttrip Art Prints Set', cards: 'Arttrip Postcard Set', pbn: 'Arttrip Paint-by-Number Pattern', kids: 'Arttrip Coloring & Activity Book', wb: 'Arttrip Coloring & Activity Book', color: 'Arttrip Coloring & Activity Book', puz: +it.p >= 6 ? 'Arttrip Large-Print Brain Games Book' : 'Arttrip Large-Print Puzzle Book' })[it.k] || 'Arttrip Studio';
export async function polarCheckout(env, body, lang) {
  const post = (b) => fetch('https://api.polar.sh/v1/checkouts/', { method: 'POST', headers: { authorization: 'Bearer ' + env.POLAR_TOKEN, 'content-type': 'application/json' }, body: JSON.stringify(b) }).catch(() => null);
  let r = CK_LOC[lang] ? await post({ ...body, locale: CK_LOC[lang] }) : null;
  if (!r || !r.ok) r = await post(body); // locale is optional: never let it block a sale
  return r && r.ok ? await r.json().catch(() => null) : null;
}

// ---- order review page: photo, name, price and total before the secure payment page ----
export async function pkCheckout(lang, env, url, h, ctx) {
  const { layout, html, esc, L } = h; const ko = lang === 'ko', ja = lang === 'ja', tx = (e, k, j) => (ko ? k : ja ? j : e);
  const ss = [...new Set(String(url.searchParams.get('s') || '').split(',').filter((x) => /^[a-z0-9-]{1,120}$/.test(x)))].slice(0, 30);
  let its = (await Promise.all(ss.map((x) => pkItem(env, x)))).filter((it) => it && (it.c || tierFor(env, it)));
  if (its.length > 1) its = its.filter((it) => !it.c);
  if (!its.length) return Response.redirect(url.origin + L(lang, '/cart'), 302);
  if (its.length === 1 && its[0].c) return Response.redirect(saleLink(its[0].s, its[0].c), 302);
  const r = await fxRates(env, ctx);
  const cents = its.reduce((a, it) => a + Math.round(salePrice(it.s, it.p) * 100), 0), tot = cents / 100;
  const single = its.length === 1;
  const go = single ? '/buy/' + its[0].s + '?lang=' + lang : '/cart/buy?lang=' + lang + '&s=' + its.map((it) => it.s).join(',');
  const fx = fxText(lang, tot, r);
  const rows = its.map((it) => { const c = it[lang] || it.en; const img = pi(it.v || (it.w && it.w[0] && (it.w[0].v || it.w[0].u)) || ''); return `<div class="oi"><img src="${esc(img)}" alt="" loading="lazy"><div><a href="${L(lang, '/shop/c/' + it.s)}">${esc(c.name)}</a><span>${esc(tx('Instant PDF download', 'PDF 바로 다운로드', 'PDFをすぐにダウンロード'))}</span></div><b>${saleLive() ? `<s style="font-weight:500;font-size:12.5px;color:#8a8fa8">$${Number(it.p).toFixed(2)}</s>` : ''}$${(Math.round(salePrice(it.s, it.p) * 100) / 100).toFixed(2)}${fxText(lang, it.p, r) ? `<i>${esc(fxText(lang, it.p, r))}</i>` : ''}</b></div>`; }).join('');
  const body = `<style>.ock{max-width:760px}.oi{display:flex;gap:14px;align-items:center;padding:14px 0;border-bottom:1px solid var(--line)}.oi img{width:84px;height:84px;object-fit:cover;border-radius:10px;background:var(--soft);flex:none}.oi div{flex:1;min-width:0;display:flex;flex-direction:column;gap:4px}.oi a{font-weight:600;line-height:1.35}.oi span{font-size:13px;color:#6b6f86}.oi b{white-space:nowrap;text-align:right;display:flex;flex-direction:column}.oi i,.otot i{font-style:normal;font-weight:500;font-size:12.5px;color:#6b6f86}.otot{display:flex;justify-content:space-between;align-items:flex-start;margin:18px 0 6px;font-size:18px;font-weight:600}.otot b{font-size:26px;color:#e5376b;display:flex;flex-direction:column;align-items:flex-end}.opay{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:58px;border-radius:12px;background:var(--acc);color:#fff;font-weight:700;font-size:18px;margin-top:14px;padding:8px 14px;text-align:center}.opay small{font-weight:500;font-size:13px;opacity:.9}.onote{margin-top:16px;padding:14px 16px 14px 34px;border-radius:12px;background:var(--soft);font-size:14px;line-height:1.55}.onote li{margin:2px 0}.otr{margin-top:14px;display:grid;gap:10px;border:1px solid var(--line);border-radius:12px;padding:14px 16px}.otr>div{display:flex;gap:10px;align-items:flex-start}.otr span{font-size:18px;line-height:1.3}.otr p{margin:0;font-size:13.5px;line-height:1.5;color:#4a4e63}.otr p b{display:block;color:#1d2033;font-size:14px}.ocards{justify-content:center;font:600 11.5px/1.4 Inter,system-ui,sans-serif;letter-spacing:.04em;color:#6b6f86;padding-top:6px;border-top:1px solid var(--line);text-align:center}</style>
<section class="wrap sec ock"><span class="lbl">${esc(tx('Order review', '주문 확인', 'ご注文内容の確認'))}</span><h1>${esc(tx('Check your order', '주문 내용을 확인해 주세요', 'ご注文内容をご確認ください'))}</h1>
${rows}
<div class="otot"><span>${esc(tx('Total', '합계', '合計'))} (${its.length}${esc(tx(its.length > 1 ? ' items' : ' item', '개', '点'))})</span><b>$${tot.toFixed(2)}${fx ? `<i>${esc(fx)}</i>` : ''}</b></div>
<a class="opay" rel="nofollow" href="${esc(go)}" id="opay">${esc(tx('Pay $' + tot.toFixed(2) + ' securely', '$' + tot.toFixed(2) + ' 안전하게 결제하기', '$' + tot.toFixed(2) + ' を安全に支払う'))}<small>${esc(tx('Card · Apple Pay · Google Pay', '카드 · Apple Pay · Google Pay (미국 달러 결제)', 'カード · Apple Pay · Google Pay（米ドル決済）'))}</small></a><div class="otr"><div><span>🔒</span><p><b>${esc(tx('Secure, encrypted payment', '암호화된 안전 결제', '暗号化された安全な決済'))}</b>${esc(tx('Handled by Polar (Merchant of Record) with Stripe. Your card details go straight to them and never touch our site.', 'Polar(판매 대행·Merchant of Record)와 Stripe가 처리해요. 카드 정보는 저희 사이트를 거치지 않고 바로 결제사로 가요.', 'Polar（販売代行）とStripeが処理します。カード情報は当サイトを通りません。'))}</p></div><div><span>⚡</span><p><b>${esc(tx('Instant download', '바로 다운로드', 'すぐにダウンロード'))}</b>${esc(tx('Your download opens right after payment, and the receipt email has a license key to download again anytime.', '결제 직후 다운로드 페이지가 열리고, 영수증 메일의 라이선스 키로 언제든 다시 받을 수 있어요.', 'お支払い直後にダウンロードでき、領収書メールのキーで再ダウンロードできます。'))}</p></div><div><span>✉️</span><p><b>${esc(tx('Real help, fast', '문의는 빠르게', 'お問い合わせ'))}</b>${esc(tx('A problem with a file? Write to hello@arttripstudio.com and we will help right away.', '파일에 문제가 있으면 hello@arttripstudio.com 으로 알려 주세요. 바로 도와드려요.', 'ファイルに問題があれば hello@arttripstudio.com までご連絡ください。すぐに対応します。'))}</p></div><div class="ocards" aria-label="Accepted payments">VISA · Mastercard · AMEX · Discover · Apple Pay · Google Pay · Link</div></div>
<ul class="onote">
<li>${esc(single ? tx(`Payment is handled by Polar, our secure checkout partner. On the payment page this item is listed as “${pname(its[0])}” — the file you get is exactly the one shown above.`, `결제는 안전한 결제 대행사 Polar에서 진행돼요. 결제 화면에는 이 상품이 “${pname(its[0])}”(으)로 표시되지만, 받으시는 파일은 위에 적힌 상품 그대로예요.`, `お支払いは安全な決済代行サービスPolarで行います。決済画面では「${pname(its[0])}」と表示されますが、お届けするファイルは上記の商品です。`) : tx('Payment is handled by Polar, our secure checkout partner. The payment page shows “Arttrip Studio Cart Order” with the total above — your files are exactly the ones listed here.', '결제는 안전한 결제 대행사 Polar에서 진행돼요. 결제 화면에는 “Arttrip Studio Cart Order”와 위 합계 금액이 보이고, 받으시는 파일은 여기 적힌 상품 그대로예요.', 'お支払いは安全な決済代行サービスPolarで行います。決済画面には「Arttrip Studio Cart Order」と上記の合計金額が表示され、お届けするファイルはここに記載の商品です。'))}</li>
<li>${esc(single ? tx('The download page opens right after payment. The license key in your Polar receipt email lets you download again later. No account needed.', '결제가 끝나면 바로 다운로드 페이지가 열려요. Polar 영수증 메일의 라이선스 키로 나중에 다시 받을 수 있어요. 회원가입은 필요 없어요.', 'お支払い後すぐにダウンロードページが開きます。Polarの領収書メールにあるライセンスキーで後から再ダウンロードできます。会員登録は不要です。') : tx('Right after payment you get a page with a download link for every item. Bookmark it to download again later. No account needed.', '결제가 끝나면 상품마다 다운로드 링크가 있는 페이지가 바로 열려요. 그 페이지를 저장해 두면 나중에 다시 받을 수 있어요. 회원가입은 필요 없어요.', 'お支払い後すぐに、すべての商品のダウンロードリンクがあるページが開きます。ブックマークすると後で再ダウンロードできます。会員登録は不要です。'))}</li>
${ko || ja ? `<li>${esc(tx('', '금액은 미국 달러로 결제되고, 원화 금액은 오늘 환율로 계산한 대략적인 금액이에요. 카드사 환율과 수수료에 따라 조금 달라질 수 있어요.', 'お支払いは米ドルです。円の金額は本日のレートによる目安で、カード会社のレートや手数料により多少異なります。'))}</li>` : ''}
</ul>
<p class="small" style="margin-top:14px"><a href="${single ? L(lang, '/shop/c/' + its[0].s) : L(lang, '/cart')}">← ${esc(single ? tx('Back to the product', '상품으로 돌아가기', '商品に戻る') : tx('Back to cart', '장바구니로 돌아가기', 'カートに戻る'))}</a></p></section>`;
  return html(layout(lang, { title: tx('Check your order', '주문 확인', 'ご注文内容の確認') + ' — Arttrip Studio', desc: '', path: '/checkout', body, noindex: true }));
}
const cartSlugs = (m) => Object.keys(m || {}).filter((k) => /^cart\d+$/.test(k)).sort((a, b) => +a.slice(4) - +b.slice(4)).map((k) => String(m[k])).join(',').split(',').filter(Boolean);
export async function pkCartBuy(env, url) {
  const ss = [...new Set(String(url.searchParams.get('s') || '').split(',').filter((x) => /^[a-z0-9-]{1,120}$/.test(x)))].slice(0, 30);
  const its = (await Promise.all(ss.map((x) => pkItem(env, x)))).filter((it) => it && !it.c && tierFor(env, it));
  if (!its.length) return null;
  if (its.length === 1 && !customPrice(its[0])) return Response.redirect(url.origin + '/buy/' + its[0].s + (url.searchParams.get('lang') ? '?lang=' + encodeURIComponent(url.searchParams.get('lang')) : ''), 302);
  const pid = env.POLAR_CART_PID; if (!pid || !env.POLAR_TOKEN) return null;
  const cents = its.reduce((a, it) => a + Math.round(it.p * 100), 0);
  const meta = {}; let cur = '', n = 0;
  for (const it of its) { if ((cur + ',' + it.s).length > 480) { meta['cart' + n++] = cur; cur = ''; } cur = cur ? cur + ',' + it.s : it.s; }
  if (cur) meta['cart' + n] = cur;
  const lg = url.searchParams.get('lang'), pre = lg === 'ko' || lg === 'ja' ? '/' + lg : '';
  const j = await polarCheckout(env, { products: [pid], prices: { [pid]: [{ amount_type: 'fixed', price_amount: cents, price_currency: 'usd' }] }, metadata: meta, success_url: url.origin + pre + '/cart/done?checkout_id={CHECKOUT_ID}', allow_discount_codes: true, ...(saleDiscountId() ? { discount_id: saleDiscountId() } : {}) }, lg);
  return j && j.url ? Response.redirect(j.url, 303) : new Response('Checkout is temporarily unavailable. Please try again in a minute or write to hello@arttripstudio.com.', { status: 503 });
}
export async function pkCartDone(lang, env, url, h) {
  const { layout, html, esc, L } = h; const ko = lang === 'ko', ja = lang === 'ja', tx = (e, k, j) => (ko ? k : ja ? j : e);
  const cid = url.searchParams.get('checkout_id') || '';
  let its = [], ok = false;
  if (env.POLAR_TOKEN && /^[0-9a-f-]{36}$/.test(cid)) { const c = await polar(env, '/checkouts/' + cid); if (c && ['succeeded', 'confirmed'].includes(c.status) && c.product_id === env.POLAR_CART_PID) { ok = true; its = (await Promise.all(cartSlugs(c.metadata).map((x) => pkItem(env, x)))).filter(Boolean); } }
  const list = its.map((it) => `<a class="cdl" href="${L(lang, '/dl/' + it.s)}?checkout_id=${esc(cid)}"><img src="${pi(it.v || '')}" alt="" loading="lazy"><span><b>${esc((it[lang] || it.en).name)}</b><i>${esc(tx('Download', '받기', 'ダウンロード'))} →</i></span></a>`).join('');
  const body = `<style>.cdl{display:flex;gap:14px;align-items:center;padding:12px;border:1px solid var(--line);border-radius:14px;background:#fff;margin-top:10px}.cdl img{width:64px;height:64px;object-fit:cover;border-radius:8px;background:var(--soft)}.cdl span{display:flex;flex-direction:column;gap:4px}.cdl i{font-style:normal;color:var(--acc);font-weight:700;font-size:14px}</style><section class="wrap sec narrow"><span class="lbl">${esc(tx('Order complete', '주문 완료', 'ご注文完了'))}</span><h1>${esc(ok ? tx('Thank you! Here are your downloads', '결제해 주셔서 고마워요! 받을 상품이에요', 'ご購入ありがとうございます！') : tx('We could not confirm this order yet', '아직 결제를 확인하지 못했어요', '注文をまだ確認できません'))}</h1><p class="sub">${esc(ok ? tx('Open each item to download it. Keep this page — the links work again later.', '상품을 하나씩 눌러 받으세요. 이 페이지 주소를 저장해 두면 나중에 다시 받을 수 있어요.', '各商品を開いてダウンロードしてください。このページを保存すると後で再ダウンロードできます。') : tx('If you just paid, wait a minute and reload. Problems? hello@arttripstudio.com', '방금 결제하셨다면 1분 뒤 새로고침해 주세요. 문제가 있으면 hello@arttripstudio.com 으로 연락 주세요.', 'お支払い直後の場合は1分後に再読み込みしてください。'))}</p>${list}${ok ? '<script>try{localStorage.removeItem("atcart")}catch(e){}</script>' : ''}</section>`;
  return html(layout(lang, { title: tx('Order complete', '주문 완료', 'ご注文完了') + ' — Arttrip Studio', desc: '', path: '/cart/done', body, noindex: true }));
}
async function paidByCheckout(env, it, cid) {
  if (!env.POLAR_TOKEN || !/^[0-9a-f-]{36}$/.test(cid)) return false;
  const c = await polar(env, '/checkouts/' + cid); if (!c || !['succeeded', 'confirmed'].includes(c.status)) return false;
  if (env.POLAR_CART_PID && c.product_id === env.POLAR_CART_PID && cartSlugs(c.metadata).includes(it.s)) return true;
  if (it.pid && (c.product_id === it.pid || (c.products || []).some((p) => p.id === it.pid))) return true;
  return !!(c.metadata && c.metadata.slug === it.s && c.product_id === tierFor(env, it));
}
export async function paidByKey(env, it, key) {
  if (!env.POLAR_ORG_ID) return false;
  const r = await fetch('https://api.polar.sh/v1/customer-portal/license-keys/validate', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ key, organization_id: env.POLAR_ORG_ID }) }).catch(() => null);
  const j = r && r.ok ? await r.json().catch(() => ({})) : {};
  if (j.status !== 'granted') return false;
  const all = String(env.PK_ALL_BENEFITS || '').split(',').filter(Boolean);
  if (j.benefit_id === it.b || all.includes(j.benefit_id)) return true;
  if (!env.POLAR_TOKEN || !j.customer_id) return false;
  if (env.POLAR_CART_PID) { const oc = await polar(env, '/orders/?customer_id=' + encodeURIComponent(j.customer_id) + '&product_id=' + encodeURIComponent(env.POLAR_CART_PID) + '&limit=100'); if (oc && (oc.items || []).some((x) => x.paid !== false && x.status !== 'refunded' && cartSlugs(x.metadata).includes(it.s))) return true; }
  const pid = it.pid || tierFor(env, it); if (!pid) return false;
  const o = await polar(env, '/orders/?customer_id=' + encodeURIComponent(j.customer_id) + '&product_id=' + encodeURIComponent(pid) + '&limit=100');
  return !!o && (o.items || []).some((x) => x.paid !== false && x.status !== 'refunded' && (it.pid ? true : (x.metadata && x.metadata.slug === it.s)));
}
export async function pkUnlock(req, env) {
  let b = {}; try { b = await req.json(); } catch { }
  const slug = String(b.slug || ''), key = String(b.key || '').trim().slice(0, 100), cid = String(b.cid || '').trim(), pass = String(b.pass || '');
  const it = await pkItem(env, slug); if (!it) return J({ ok: false });
  let ok = (await passOk(env, slug, pass)) || !!(env.EDITOR_MASTER_KEY && key && key === env.EDITOR_MASTER_KEY);
  if (!ok && cid) ok = await paidByCheckout(env, it, cid);
  if (!ok && key) ok = await paidByKey(env, it, key);
  if (!ok) { const u = await currentUser(req, env).catch(() => null); ok = !!(u && u.plan === 'member'); }
  if (!ok) return J({ ok: false });
  const out = { ok: true, k: it.k, title: it.en.name, pass: await passFor(env, slug) };
  if (it.one) { const w = it.w[0]; return J({ ...out, one: 1, works: [{ t: w.t, a: w.a, d: w.d, b: w.b, W: w.W, H: w.H, fy: w.fy, fx: w.fx, u: w.u ? piP(w.u) : undefined, um: w.um ? piP(w.um) : undefined, mu: w.mu && w.mu.en }] }); }
  if (it.k === 'puz') return J({ ...out, pz: it.pz });
  if (it.k === 'wb') return J({ ...out, enc: it.enc, fn: it.fn || it.s + '.pdf', ...(it.enc2 && it.enc2.u ? { enc2: it.enc2 } : {}) });
  if (it.k === 'pbn') { const ch = await env.VIDS.get('pk:pbnd:' + it.d, { type: 'json' }); const d = ch && ch[it.s]; if (!d) return J({ ok: false }); return J({ ...out, title: it.w[0].t, artist: it.w[0].a, pbn: d }); }
  return J({ ...out, works: it.w.map((w) => ({ t: w.t, a: w.a, d: w.d, f: w.f, u: piP(w.u || w.v), W: w.W, H: w.H })) });
}

// ---------- copy ----------
function copy(it, lang) {
  const ko = lang === 'ko', ja = lang === 'ja', c = it[lang] || it.en, k = kindOf(it), n = (it.w || []).length;
  if (it.k === 'pbn' && c.body) return { name: c.name, body: c.body }; // photo-based patterns carry their own copy
  if (it.k === 'pbn') { const w = it.w[0], nc = it.nc || 20;
    return { name: c.name, body: ja ? [`${w.a}「${w.t}」（${w.d}）を数字ぬりえの図案にしました。キットを買わずに手持ちのアクリル絵の具で塗れるよう、番号ごとにリキテックス ベーシックスとウィンザー＆ニュートン ガレリアの絵の具名（または2色と白の混色比）を記しています。全${nc}色です。`, `2枚1セットです。1枚目は番号入りの図案のみ、2枚目は完成見本と色番号表です。A4・USレター・A3・A2でダウンロードでき、200g/m²以上の厚紙に印刷するか、カーボン紙でキャンバスに写してお使いください。`] : ko ? [`${w.a}의 「${w.t}」(${w.d})를 숫자 색칠 도안으로 만들었어요. 키트를 사지 않고 집에 있는 아크릴 물감으로 칠할 수 있게, 번호마다 리퀴텍스 베이직스와 윈저앤뉴튼 갤러리아 물감 이름(또는 두 물감과 흰색을 섞는 비율)을 적었어요. 모두 ${nc}가지 색이에요.`, `2장 한 세트예요. 1장은 번호 도안만, 2장은 완성작 미리보기와 색 번호표예요. A4·레터·A3·A2 크기로 받아 200g 이상 두꺼운 종이에 인쇄하거나, 먹지로 캔버스에 옮겨 그리세요.`]
      : [`${w.t} by ${w.a} (${w.d}) as a paint-by-number pattern you can paint with the acrylics you already own: every number is matched to real Liquitex BASICS and Winsor & Newton Galeria tube colours, or a simple mix of two tubes and white. ${nc} colours in all.`, `A 2-page set: page 1 is the numbered outline only, page 2 shows the finished picture and the colour key. Download A4, US Letter, A3 or A2 and print on 200 g/m² paper, or trace onto canvas with graphite transfer paper.`] }; }
  if (it.k === 'budget') { const who = (it[lang] || it.en).who || it.en.who;
    return { name: c.name, body: ja ? [`${who}の名画${n}点で彩った家計簿スプレッドシートです。年の設定、分類ごとの予算、12か月の収入・支出表、自動集計される月のまとめと年間まとめ、固定費・サブスクのチェック表、貯金目標、ローン返済の計算まで入っています。`, `Excel、Googleスプレッドシート、Numbersで使えます。2027〜2030年から年を選び、通貨と言語（英語・韓国語・日本語）を選んでダウンロードできます。白いセルに入力するだけで、合計はすべて自動で計算されます。`] : ko ? [`${who}의 명화 ${n}점으로 꾸민 가계부 스프레드시트예요. 분류별 예산 설정, 12달 수입·지출 표, 자동으로 계산되는 월 요약과 연간 요약, 고정지출·구독 체크표, 저축 목표, 대출 상환 계산까지 들어 있어요.`, `엑셀, 구글 시트, 한셀·넘버스에서 써요. 2027~2030년 중 원하는 해와 화폐(원·달러·엔 등), 언어(한국어·영어·일본어)를 골라 받아요. 흰 칸에 적기만 하면 합계는 모두 자동으로 계산돼요.`]
      : [`A budget planner spreadsheet decorated with ${n} masterpieces by ${who}: category budgets, 12 monthly income and expense sheets with drop-down categories, automatic monthly and yearly summaries, a bills & subscriptions tracker, savings goals and a debt payoff calculator.`, `Works in Excel, Google Sheets and Apple Numbers. Choose any year from 2027 to 2030, your currency ($, €, £, ¥, ₩ and more) and the language (English, Korean or Japanese) when you download. Type in the white cells; every total updates by itself.`] }; }
  if (it.k === 'wb' || it.one) { const c2 = it[lang] || it.en; return { name: c2.name, short: c2.short, body: c2.body || it.en.body }; }
  if (it.k === 'puz') { const z = it.pz, lv = { easy: ko ? '쉬움' : ja ? 'やさしい' : 'easy', medium: ko ? '보통' : ja ? 'ふつう' : 'medium', hard: ko ? '어려움' : ja ? 'むずかしい' : 'hard' }[z.level], nm = (ja ? { ws: '文字さがし', sudoku: 'ナンプレ（数独）', maze: '迷路', scramble: '文字並べかえ', numsearch: '数字さがし', crypto: '名言の暗号解き', mix: '脳トレ（文字さがし・数独・迷路・並べかえ・数字さがし・暗号）' } : { ws: ko ? '낱말찾기' : 'word search', sudoku: ko ? '스도쿠' : 'sudoku', maze: ko ? '미로' : 'maze', scramble: ko ? '단어 섞기' : 'word scramble', numsearch: ko ? '숫자 찾기' : 'number search', crypto: ko ? '명언 암호 풀기' : 'cryptogram', mix: ko ? '두뇌 게임(낱말찾기·스도쿠·미로·단어 섞기·숫자 찾기·암호 풀기)' : 'mixed brain-game' })[z.type];
    return { name: c.name, body: ja ? [`シニアの方にも見やすい大きな文字の${nm}${z.n}問集です（難易度：${lv}）。${z.type === 'ws' ? `テーマは「${c.theme || z.theme}」で、1問に10〜14語が隠れています。` : ''}1ページ1問、マスと文字を大きくしました。`, `解答はすべて巻末にあります。問題は英語です。お支払い後A4またはUSレターのPDFでダウンロードでき、何度でも印刷できるので、ご家族や介護施設、レクリエーションにも便利です。`] : ko ? [`어르신도 편하게 볼 수 있는 큰 글씨 ${nm} ${z.n}문제 모음이에요(난이도: ${lv}).${z.type === 'ws' ? ` 주제는 '${c.theme || z.theme}'이고 한 문제에 단어 10~14개가 숨어 있어요.` : z.type === 'scramble' ? ` 주제는 '${c.theme || z.theme}'이고 한 쪽에 섞인 단어 15개가 나와요.` : z.type === 'crypto' ? ' 셰익스피어, 프랭클린, 성경, 속담 같은 오래된 명언을 암호로 바꿨어요.' : ''} 한 장에 한 문제씩, 칸과 글자를 크게 만들었어요.`, `맨 뒤에 정답이 모두 들어 있어요. 결제 후 A4나 레터 용지 PDF로 받아 몇 번이든 다시 인쇄할 수 있어서 복지관, 요양원, 가족 모임에서 쓰기 좋아요.`]
      : [`${z.n} large-print ${nm} puzzles (${lv})${z.type === 'ws' ? ` on the theme '${z.theme}', each hiding 10 to 14 words` : ''}. One puzzle per page with big, clear letters and boxes that are easy on the eyes.`, `All answers are at the back. Download as A4 or US Letter PDF and print as many copies as you like, for yourself, a parent or grandparent, a care home or an activity group.`] }; }
  const L2 = (it[lang] || it.en), who = it.g === 'artist' ? (L2.who || it.en.who) : (L2.theme || it.en.theme);
  const body = (it.k === 'kids' && Array.isArray(L2.body) && L2.body) || {
    cal: ko ? [`${who}의 그림 ${n}점으로 만든 벽걸이 달력이에요. 표지 1장과 1월부터 12월까지 달마다 그림 한 점, 그 아래 날짜 칸이 있어요. 한 번 사면 2027년부터 2030년까지 원하는 해의 달력을 모두 받을 수 있어요.`, `미술관이 저작권 없이 공개한 고해상도 원본으로 만들어 A4나 레터 용지에 바로 인쇄할 수 있어요. 결제 후 영수증의 라이선스 키로 PDF를 내려받아요.`]
      : ja ? [`${who}の作品${n}点でつくった壁掛けカレンダーです。表紙と、1月から12月まで毎月1点の名画、その下に日付欄があります。一度購入すれば2027年から2030年まで、お好きな年のカレンダーを何度でもダウンロードできます。`, `美術館がオープンアクセスで公開した高解像度の原画からつくり、A4またはUSレターにそのまま印刷できます。お支払い後すぐにPDFをダウンロードできます。`]
      : [`A wall calendar with ${n} works by ${who}: a cover page plus one picture for every month from January to December, with a clean date grid below. One purchase covers every year from 2027 to 2030, so you can print a fresh one each January.`, `Made from high-resolution open-access museum files, ready to print on A4 or US Letter paper. Download the PDF with the licence key from your receipt.`],
    planner: ko ? [`${who}의 그림 ${n}점으로 꾸민 인쇄용 플래너예요. 표지, 한눈에 보는 1년, 달마다 그림 한 장과 월간 달력·메모 칸, 그리고 매주 요일별로 적는 주간 페이지가 들어 있어요.`, `한 번 사면 2027년부터 2030년까지 원하는 해의 플래너를 모두 받을 수 있어요. A4나 레터 용지에 인쇄해 바인더에 끼우거나 제본해서 쓰세요.`]
      : ja ? [`${who}の作品${n}点で彩った印刷用プランナーです。表紙、年間カレンダー、毎月の名画と月間カレンダー・メモ欄、そして毎週の曜日別ウィークリーページが入っています。`, `一度購入すれば2027年から2030年まで、お好きな年のプランナーをダウンロードできます。A4またはUSレターに印刷して、バインダーに挟んだり製本したりしてお使いください。`]
      : [`A printable planner decorated with ${n} works by ${who}: cover, year at a glance, a full-page picture and monthly calendar with notes for every month, plus a weekly page for every week.`, `One purchase covers every year from 2027 to 2030. Print on A4 or US Letter and keep it in a binder or have it bound.`],
    prints: ko ? [`${who}의 그림 ${n}점을 한 장에 한 점씩 담은 인쇄용 포스터 세트예요. 액자에 넣거나 벽에 붙이기 좋아요.`, `A4·레터·A3 크기로 내려받아 집이나 사무실 프린터, 인쇄소에서 뽑을 수 있어요.`]
      : ja ? [`${who}の作品${n}点を1ページに1点ずつ収めた印刷用アートプリントセットです。額に入れたり、壁に飾ったり、贈り物にもぴったりです。`, `A4・USレター・A3サイズでダウンロードし、ご家庭のプリンターや印刷店で印刷できます。`]
      : [`${n} printable art prints of ${who}, one picture per page with a small caption, perfect for frames, gallery walls and gifts.`, `Download as A4, US Letter or A3 PDFs and print at home or at a print shop.`],
    cards: ko ? [`${who}의 그림 ${n}점으로 만든 엽서 세트예요. A4 한 장에 엽서 4장이 들어가고 자르는 선이 표시돼 있어요.`, `두꺼운 종이에 인쇄해 잘라서 카드, 초대장, 책갈피로 쓰세요.`]
      : ja ? [`${who}の作品${n}点でつくったポストカードセットです。A4用紙1枚に4枚分、切り取り線つきで入っています。`, `厚手の紙に印刷して切り取れば、メッセージカードや招待状、しおりとして使えます。`]
      : [`A set of ${n} postcards featuring ${who}, four cards per A4 or Letter page with crop marks.`, `Print on card stock and cut out for notes, invitations, party favours and scrapbooks.`],
    kids: it.w && it.w[0] && it.w[0].f ? (ko ? [`${who} 그림 ${n}장이 들어 있는 어린이 컬러링북이에요. 장마다 제목과 재미있는 상식 한 줄이 있어서 색칠하면서 새로운 걸 배워요.`, `굵고 또렷한 선과 큼직한 모양이라 4~10살 아이도 쉽게 색칠할 수 있어요. 그림마다 뒷면을 비워 두어 사인펜이 다음 장에 번지지 않아요. A4·Letter로 몇 번이든 인쇄할 수 있어요.`]
      : ja ? [`${who}の絵が${n}枚入った子ども向けぬりえです。各ページにタイトルと楽しい豆知識が一行ずつ入っています。`, `太くはっきりした線と大きな形で、4〜10歳の子どもでも塗りやすいです。裏面は白紙なのでペンがにじみません。A4・レターで何度でも印刷できます。`]
      : [`A kids' coloring book with ${n} pages of ${who}. Every page has a title and a short, true fun fact, so children learn something new while they colour.`, `Bold, clean outlines and big shapes for ages 4 to 10. Each picture is printed on its own page with a blank back, so markers never bleed through. Print on A4 or Letter as many times as you like.`])
      : ko ? [`${who} 그림 ${n}장이 들어 있는 어린이 컬러링북이에요. 굵고 또렷한 선과 큼직한 모양이라 3~8살 아이도 쉽게 색칠할 수 있어요.`, `모두 아트트립 스튜디오가 새로 그린 오리지널 그림이에요. A4나 Letter로 인쇄해서 몇 번이든 다시 색칠할 수 있어요. 집, 어린이집, 생일 파티, 여행길에 좋아요.`]
      : ja ? [`${who}の絵が${n}枚入った子ども向けぬりえです。太くはっきりした線と大きな形なので、3〜8歳の子どもでも塗りやすいです。`, `すべてArttrip Studioのオリジナルイラストです。A4やレターで何度でも印刷できます。おうち時間、保育園、誕生日会、旅行に。`]
      : [`A kids' coloring book with ${n} pages of ${who}. Bold, clean outlines and big shapes that children aged 3–8 can colour easily.`, `Every picture is an original Arttrip Studio illustration. Print on A4 or Letter as many times as you like: for home, classrooms, birthday parties and road trips.`],
    color: ko ? [`${who}에서 고른 옛 판화와 드로잉 ${n}점을 색칠하기 좋은 선 그림으로 바꾼 어른용 컬러링북이에요.`, `한 장에 그림 하나씩, 원작 제목과 작가를 작게 적었어요. 몇 번이든 다시 인쇄해서 색칠할 수 있어요.`]
      : ja ? [`${who}の古版画や素描${n}点を、塗りやすい線画にした大人のぬりえです。`, `1ページに1作品、原作のタイトルと画家名を小さく記しています。何度でも印刷して楽しめます。`]
      : [`A grown-up coloring book of ${n} pages made from antique prints and drawings of ${who}, cleaned up into crisp line art.`, `One picture per page with the original title and artist. Print as many copies as you like.`],
  }[it.k];
  return { name: c.name, short: c.short || body[0], body };
}


// ---------- product mock-ups drawn in HTML/CSS (no stored images needed) ----------
export const MOCK_CSS = `<style>.mk{position:relative;width:100%;aspect-ratio:4/3;background:#e8eaf6;border-radius:14px;overflow:hidden;container-type:inline-size}.pimg .mk{height:100%;aspect-ratio:auto;border-radius:0}
.mk img{position:absolute;inset:0;display:block;width:100%;height:100%;object-fit:cover}.mk .pic,.mk .q4 div{position:relative;overflow:hidden;background:#e3e6f2}
.mk .cv,.mk .sp{position:absolute;background:#fdfdff;box-shadow:.6cqw 1.2cqw 2.6cqw rgba(60,45,25,.28)}
.mk .cv{left:6%;top:14%;width:31%;height:72%;display:flex;flex-direction:column;padding:2.2cqw 2.2cqw 1.6cqw}
.mk .cv .pic{flex:0 0 58%;overflow:hidden;border:.25cqw solid #dde1ef}.mk .cv b{font:700 2.5cqw/1.15 Georgia,serif;color:#222;text-align:center;margin-top:1.6cqw;overflow:hidden;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical}
.mk .cv small{font:1.4cqw/1.2 system-ui,sans-serif;color:#8a8175;text-align:center;margin-top:auto;letter-spacing:.06em;text-transform:uppercase}
.mk .sp{left:41%;right:5%;top:19%;height:62%;display:flex}.mk .sp>div{flex:1;padding:1.8cqw;display:flex;flex-direction:column;gap:1cqw}.mk .sp>div+div{border-left:.3cqw solid #e1e4f0}
.mk .sp .pic{flex:0 0 55%;overflow:hidden}.mk .t{font:700 1.5cqw/1 system-ui,sans-serif;color:#444;letter-spacing:.05em}
.mk .gr{flex:1;display:grid;grid-template-columns:repeat(7,1fr);gap:.3cqw;font:1.1cqw/1 system-ui,sans-serif;color:#777}.mk .gr i{border-top:.15cqw solid #ddd;padding-top:.3cqw;font-style:normal}
.mk .ln{flex:1;background:repeating-linear-gradient(transparent 0 2.2cqw,#d9ddec 2.2cqw 2.4cqw)}.mk .q4{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:1cqw}.mk .q4 div{overflow:hidden}</style>`;
function mock(it, lang) {
  const ws = (it.w || []).map((w) => pi(w.v || w.u)), vs = ws.length ? ws : [pi(it.v)].concat((it.vs || []).map(pi));
  const im = (i) => `<img src="${vs[i % vs.length]}" alt="" loading="lazy">`;
  const T = { en: ['JANUARY 2027', 'WEEK 1', 'NOTES'], ko: ['2027년 1월', '1주차', '메모'], ja: ['2027年1月', '第1週', 'メモ'] }[lang] || ['JANUARY 2027', 'WEEK 1', 'NOTES'];
  const days = Array.from({ length: 42 }, (_, i) => `<i>${i >= 5 && i - 4 <= 31 ? i - 4 : ''}</i>`).join('');
  const nm = String((it[lang] || it.en).name || '').replace(/\s+—\s.*$/, '').replace(/\s*\(Vol\.[^)]*\)|\s*\d+집$|（第\d+集）/g, '');
  const kind = (KIND[it.k] || {})[lang] || '';
  const sheet = `<div><div class="t">${T[0]}</div><div style="flex:1;display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:.25cqw;font:1cqw/1.6 system-ui,sans-serif;color:#555">${['', '#3d5a6c', '#3d5a6c'].map((b) => `<i style="background:${b || '#3d5a6c'};height:1.8cqw"></i>`).join('')}${Array.from({ length: 21 }, (_, i) => `<i style="background:${i % 3 ? '#f3f4fb' : '#fff'};border-bottom:.15cqw solid #e1e4f0;height:1.6cqw"></i>`).join('')}</div><div style="display:flex;gap:.6cqw;margin-top:1cqw"><i style="flex:5;height:1.6cqw;background:#8fb3c9;border-radius:.4cqw"></i><i style="flex:3;height:1.6cqw;background:#e7a39a;border-radius:.4cqw"></i><i style="flex:2;height:1.6cqw;background:#8fc9a3;border-radius:.4cqw"></i></div></div>`;
  const right = it.k === 'budget' ? sheet : it.k === 'cal' ? `<div><div class="pic">${im(1)}</div><div class="t">${T[0]}</div><div class="gr">${days}</div></div>`
    : it.k === 'planner' ? `<div><div class="t">${T[1]}</div><div class="ln"></div></div>`
    : it.k === 'cards' ? `<div><div class="q4">${[2, 3, 4, 5].map((i) => `<div>${im(i)}</div>`).join('')}</div></div>`
    : `<div><div class="pic" style="flex:1">${im(2)}</div></div>`;
  const left = it.k === 'budget' ? `<div><div class="pic" style="flex:1">${im(1)}</div></div>` : it.k === 'planner' ? `<div><div class="t">${T[0]}</div><div class="pic">${im(1)}</div><div class="gr">${days}</div></div>` : `<div><div class="pic" style="flex:1">${im(1)}</div></div>`;
  return `<div class="mk"><div class="cv"><div class="pic">${im(0)}</div><b>${nm}</b><small>${kind}</small></div><div class="sp">${left}${right}</div></div>`;
}

const card = (it, lang, L, esc) => `<a class="pcard" href="${L(lang, '/shop/c/' + it.s)}"><div class="pimg">${it.gv && it.k !== "wb" ? `<img src="${pi(it.gv)}" alt="" loading="lazy" style="width:100%;height:100%;object-fit:cover;object-position:52% 55%;transform:scale(1.45);transform-origin:52% 55%">` : !it.one && ["cal", "planner", "prints", "cards", "budget"].includes(it.k) ? mock(it, lang) : `<img src="${pi(it.v)}" alt="${esc((it[lang] || it.en).name)}" loading="lazy">`}</div><b>${esc((it[lang] || it.en).name)}</b><span>${esc(it.one ? kindOf(it)[lang] || kindOf(it).en : isArt(it) ? (lang === 'ko' ? '벽걸이 아트' : lang === 'ja' ? 'ウォールアート' : 'Printable wall art') : it.xl ? (lang === 'ko' ? '엑셀·구글 시트' : lang === 'ja' ? 'Excel・Googleスプレッドシート' : 'Excel & Google Sheets') : it.f === 'wb-life' ? (lang === 'ko' ? '인쇄용 PDF' : lang === 'ja' ? '印刷用PDF' : 'Printable PDF') : it.f === 'wb-cls' ? (lang === 'ko' ? '어린이·교실 인쇄물' : lang === 'ja' ? 'こども・教室プリント' : 'Kids & classroom printable') : KIND[it.k][lang])}</span><em>${saleLive() ? saleCardPrice(it.s, it.p) : '$' + it.p}</em><i class="ib">${lang === 'ko' ? '⚡ 즉시 다운로드' : lang === 'ja' ? '⚡ すぐダウンロード' : '⚡ Instant download'}</i></a>`;

// ---------- shop front: catalogue sections ----------
export async function pkKidsCards(lang, env, h) {
  const { L, esc } = h; const all = await pkIndex(env);
  return all.filter((x) => x.k === 'kids' && !x.h).map((x) => card(x, lang, L, esc)).join('');
}
export async function pkShopTop(lang, env, h) {
  const { L, esc } = h; const ko = lang === 'ko', ja = lang === 'ja';
  const all = langFirst((await pkIndex(env)).filter((x) => langFit(x, lang)), lang); if (!all.length) return '';
  const S = [
    ['korea', ko ? '한국 명화 (이중섭·김홍도·신윤복…)' : ja ? '韓国の名画（イ・ジュンソプ、キム・ホンド…）' : 'Korean masterpieces', (x) => x.s.startsWith('korean-'), '?c=korea'],
    ['paris', ko ? '파리 시립미술관 명화' : ja ? 'パリ市立美術館の名画' : 'Paris Musées masterpieces', (x) => x.s.startsWith('paris-'), '?c=paris'],
    ['pbn', KIND.pbn[lang], (x) => x.k === 'pbn', '?k=pbn'],
    ['wb', ko ? '어린이 워크북·학습 인쇄물' : ja ? 'こどものワークブック・学習プリント' : 'Kids workbooks & classroom printables', (x) => x.k === 'wb' && x.f !== 'wb-life' && (UNIV(x) || (lang === 'ko' ? /-ko$/.test(x.s) : !/-ko$/.test(x.s))), '?k=wb'],
    ['life', ko ? '플래너·트래커 인쇄물' : ja ? 'プランナー・トラッカー' : 'Printable planners & trackers', (x) => x.f === 'wb-life' && x.ch !== 'puz1', '?k=wb'],
    ['puz', ko ? '어르신 큰 글씨 퍼즐북' : ja ? '大きな文字のパズル本' : 'Large-print puzzle books', (x) => x.k === 'puz' || x.ch === 'puz1', '?k=puz'],
    ['cal', KIND.cal[lang], (x) => x.k === 'cal' && !/^(korean|paris)-/.test(x.s), '?k=cal'],
    ['prints', KIND.prints[lang], (x) => x.k === 'prints' && !/^(korean|paris)-/.test(x.s), '?k=prints'],
  ];
  const o = { css: MOCK_CSS }; S.forEach(([id, h2, f, q]) => { const l = all.filter(f); o[id] = !l.length ? '' : `<div class="sh" id="c-${id}" style="margin-top:30px"><h2>${esc(h2)}</h2><a href="${L(lang, '/shop/c')}${q}">${ko ? `${l.length}종 모두 보기` : ja ? `全${l.length}点を見る` : `See all ${l.length}`} →</a></div><div class="pgrid">${l.slice(0, 8).map((x) => card(x, lang, L, esc)).join('')}</div>`; });
  return o;
}

// ---------- catalogue listing ----------
export async function pkList(lang, env, url, h) {
  const { layout, html, esc, L, T } = h; const ko = lang === 'ko', ja = lang === 'ja', t = T[lang];
  const all = await pkIndex(env); if (!all.length) return null;
  const k = url.searchParams.get('k') || '', g = url.searchParams.get('g') || '', cc = url.searchParams.get('c') || '', q = (url.searchParams.get('q') || '').toLowerCase().slice(0, 60);
  let list = langFirst(all, lang).filter((x) => !x.h && langFit(x, lang) && (!k || (k === 'puz' ? (x.k === 'puz' || x.ch === 'puz1') : x.k === k && !(k === 'wb' && x.ch === 'puz1'))) && (!g || x.g === g) && (!cc || (cc === 'korea' ? x.s.startsWith('korean-') : cc === 'paris' ? x.s.startsWith('paris-') : true)) && (!q || (x.en.name + ' ' + (x.ko && x.ko.name)).toLowerCase().includes(q)));
  if (k === 'puz') list = [...list.filter((x) => x.ch === 'puz1'), ...list.filter((x) => x.ch !== 'puz1')];
  const per = 48, pages = Math.max(1, Math.ceil(list.length / per)), page = Math.min(pages, Math.max(1, +(url.searchParams.get('p') || 1)));
  const qs = (o) => { const s = new URLSearchParams(); const v = { k, g, c: cc, q, ...o }; for (const [a, b] of Object.entries(v)) if (b && !(a === 'p' && b === 1)) s.set(a, b); const x = s.toString(); return L(lang, '/shop/c') + (x ? '?' + x : ''); };
  const chip = (label, href, on) => `<a href="${href}"${on ? ' aria-current="true"' : ''}>${esc(label)}</a>`;
  const body = `${MOCK_CSS}<section class="wrap sec"><nav class="crumb"><a href="${L(lang, '/shop')}">${t.nav.shop}</a></nav><span class="lbl">${ko ? `${all.length}종` : ja ? `${all.length}点` : `${all.length} products`}</span><h1>${ko ? '명화 달력·플래너·포스터·엽서·퍼즐북' : ja ? '名画カレンダー・プランナー・ポスター・ポストカード・パズル本' : 'Masterpiece calendars, planners, prints, postcards & puzzle books'}</h1>
<p class="sub">${ko ? '세계 미술관이 공개한 명화로 만든 인쇄용 디지털 상품이에요. 결제 후 바로 PDF로 받아요.' : ja ? '世界の美術館が公開した名画でつくった、印刷して使えるデジタル商品です。お支払い後すぐにPDFをダウンロードできます。' : 'Printable digital products made from open-access museum masterpieces. Instant PDF download.'}</p>
<p style="margin-top:6px"><a href="${L(lang, '/christmas')}">🎄 ${ko ? '크리스마스 인쇄물' : ja ? 'クリスマスのプリント' : 'Christmas printables'}</a> · <a href="${L(lang, '/new-year')}">✨ ${ko ? '2027 새해 인쇄물' : ja ? '2027年 新年のプリント' : 'New Year 2027 printables'}</a></p>
<form class="row" action="${L(lang, '/shop/c')}" style="margin:14px 0"><input name="q" value="${esc(q)}" placeholder="${ko ? '작가나 주제 검색 (예: Monet, cats)' : ja ? '画家やテーマで検索（例：Monet, cats）' : 'Search an artist or theme (e.g. Monet, cats)'}" style="flex:1;min-width:0;padding:10px 14px;border:1px solid #d5d9e8;border-radius:999px;font:inherit">${k ? `<input type="hidden" name="k" value="${esc(k)}">` : ''}</form>
<div class="chips wrapc">${chip(ko ? '전체' : ja ? 'すべて' : 'All', qs({ k: '', p: 1 }), !k)}${KIND_ORDER.map((x) => chip(KIND[x][lang], qs({ k: x, p: 1 }), k === x)).join('')}</div>
<div class="chips wrapc" style="margin-top:8px">${chip(ko ? '작가별' : ja ? '画家別' : 'By artist', qs({ g: g === 'artist' ? '' : 'artist', p: 1 }), g === 'artist')}${chip(ko ? '주제별' : ja ? 'テーマ別' : 'By theme', qs({ g: g === 'theme' ? '' : 'theme', p: 1 }), g === 'theme')}</div>
<div class="pgrid" style="margin-top:22px">${list.slice((page - 1) * per, page * per).map((x) => card(x, lang, L, esc)).join('') || `<p>${ko ? '찾는 상품이 없어요.' : ja ? '該当する商品がありません。' : 'Nothing found.'}</p>`}</div>
${pages > 1 ? `<nav class="pager">${page > 1 ? `<a href="${qs({ p: page - 1 })}">←</a>` : ''}<span>${page} / ${pages}</span>${page < pages ? `<a href="${qs({ p: page + 1 })}">→</a>` : ''}</nav>` : ''}</section>`;
  return html(layout(lang, { title: `${ko ? '명화 달력·플래너·포스터·엽서·퍼즐북' : ja ? '名画カレンダー・プランナー・ポスター・パズル本' : 'Masterpiece calendars, planners, prints, postcards & puzzle books'}${page > 1 ? ` (${page})` : ''} — ${t.site}`, desc: ko ? '세계 미술관 명화로 만든 인쇄용 달력, 플래너, 포스터, 엽서, 큰 글씨 퍼즐북.' : ja ? '世界の美術館の名画でつくった印刷用カレンダー、プランナー、ポスター、ポストカード、大きな文字のパズル本。' : 'Printable calendars, planners, art prints, postcards and large-print puzzle books from museum masterpieces.', path: '/shop/c', body, jaReady: true, noindex: !!(q || page > 1 && (k || g || cc)) }));
}

// ---------- product page (store-style: gallery + buy box, long detail section, more products) ----------
export const PD_CSS = `<style>
.tips{list-style:none;padding:0;margin:0 auto;max-width:760px;display:grid;gap:10px}.tips li{position:relative;padding:12px 14px 12px 40px;background:#fff;border:1px solid var(--line);border-radius:12px;line-height:1.55;overflow-wrap:anywhere}.tips li:before{content:'✓';position:absolute;left:14px;top:12px;color:var(--acc);font-weight:700}.tips a{color:var(--acc);text-decoration:underline}
.pdd .tab{max-width:760px;margin:14px auto 0;padding:12px 14px;background:var(--soft);border-radius:12px;line-height:1.55}
#pd-print,#pd-terms{scroll-margin-top:130px}
.pd{display:grid;grid-template-columns:minmax(0,11fr) minmax(0,9fr);gap:44px;align-items:start;margin-bottom:28px}
.pdg{min-width:0}.pdm{position:relative;aspect-ratio:1/1;background:var(--soft);border-radius:14px;overflow:hidden;border:1px solid var(--line)}
.pdm>.sl{position:absolute;inset:0;display:none;align-items:center;justify-content:center}.pdm>.sl.on{display:flex}
.pdm>.sl>img{width:100%;height:100%;object-fit:contain;display:block}.pdm>.sl>.mk{border-radius:0;height:100%;aspect-ratio:auto}
.pdm .cap{position:absolute;left:10px;bottom:10px;background:rgba(255,255,255,.92);border-radius:99px;padding:4px 11px;font-size:12px;color:var(--ink);max-width:calc(100% - 20px);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pdt{display:flex;gap:10px;margin-top:12px;overflow-x:auto;padding:2px 2px 6px;scrollbar-width:thin}
.pdt button{flex:0 0 auto;width:76px;height:76px;padding:0;border:2px solid var(--line);border-radius:10px;background:#fff;overflow:hidden;cursor:pointer;display:flex;align-items:center;justify-content:center;font:600 11px/1.2 Inter,"Noto Sans KR",sans-serif;color:var(--mute);text-align:center}
.pdt button[aria-current=true]{border-color:var(--ink)}.pdt button img{width:100%;height:100%;object-fit:cover;display:block}.pdt button .ti{padding:4px;overflow-wrap:anywhere}
.pal{width:100%;height:100%;display:grid;grid-template-columns:repeat(var(--c,6),1fr);gap:6px;padding:6%;box-sizing:border-box;align-content:center;background:#fff}
.pal i{display:flex;align-items:center;justify-content:center;aspect-ratio:1;border-radius:8px;font:700 13px/1 Inter,sans-serif;font-style:normal;border:1px solid rgba(0,0,0,.08)}
.pdt .pal{padding:5px;gap:2px;--c:4}.pdt .pal i{border-radius:2px;font-size:0}
.szs{width:100%;height:100%;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:5%;box-sizing:border-box}
.szs svg{height:72%;max-width:100%}.szs p{margin:0;font-size:13px;color:var(--mute);text-align:center}
.pbx{border:1px solid var(--line);border-radius:16px;background:#fff;padding:24px 24px 20px;min-width:0}
.pbx .lbl{display:block}.pbx h1{font-size:clamp(26px,3vw,38px);margin:8px 0 10px;overflow-wrap:anywhere}body.ko .pbx h1,body.ja .pbx h1{font-size:clamp(22px,2.4vw,30px)}
.pbx .sum{margin:0 0 14px;color:#3c3c40;font-size:15px}
.pbx .price{margin:4px 0 4px}.pbx .vat{font-size:13px;color:var(--mute);margin:0 0 14px}
.pbx .paybtns{max-width:none}.pbx .small{margin:8px 0 0}
.kf{width:100%;border-collapse:collapse;margin-top:18px;font-size:14px}.kf th,.kf td{text-align:left;vertical-align:top;padding:8px 0;border-top:1px solid var(--line)}
.kf th{width:36%;color:var(--mute);font-weight:500;padding-right:10px}.kf td{overflow-wrap:anywhere}
.pdtabs{display:flex;gap:4px;overflow-x:auto;border-bottom:1px solid var(--line);background:var(--bg);position:sticky;top:61px;z-index:5;scrollbar-width:none;margin-top:18px}
.pdtabs a{flex:0 0 auto;padding:13px 16px;font-size:15px;font-weight:500;color:var(--mute);border-bottom:2px solid transparent;white-space:nowrap}.pdtabs a:hover{color:var(--ink);border-color:var(--ink)}
.pdd{max-width:880px;margin:0 auto;padding-top:8px}.pdd section{scroll-margin-top:130px;padding:36px 0 8px}
.pdh{text-align:center;padding:44px 20px 40px!important;background:var(--soft);border-radius:18px;margin-top:28px}
.pdh .lbl{display:block;margin-bottom:10px}.pdh h2{font-size:clamp(28px,4vw,44px);line-height:1.15;margin:0 auto 14px;max-width:20ch;overflow-wrap:anywhere}
body.ko .pdh h2,body.ja .pdh h2{font:700 clamp(24px,3.4vw,36px)/1.3 "Noto Sans KR","Noto Sans JP",sans-serif}
.pdh .nm{font-size:16px;color:var(--mute);margin:0 auto 18px;max-width:52ch}
.chp{display:flex;flex-wrap:wrap;justify-content:center;gap:8px}.chp span{background:#fff;border:1px solid var(--line);border-radius:99px;padding:7px 14px;font-size:14px;font-weight:500}
.pdd h3{font:600 26px/1.2 "Cormorant Garamond",serif;text-align:center;margin:0 0 18px}body.ko .pdd h3,body.ja .pdd h3{font:700 21px/1.35 "Noto Sans KR","Noto Sans JP",sans-serif}
.pdd .lead p{font-size:17px;line-height:1.75;margin:0 0 14px;color:#2c2c30}
.bigp{display:grid;gap:18px;margin-top:8px}.bigp figure{margin:0;background:var(--soft);border-radius:14px;overflow:hidden;border:1px solid var(--line)}
.bigp img{display:block;width:100%;height:auto;max-height:900px;object-fit:contain;background:#fff}.bigp figcaption{padding:10px 14px;font-size:14px;color:var(--mute);overflow-wrap:anywhere}
.pdd .stgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px}
.stp{counter-reset:s;list-style:none;padding:0;margin:0;display:grid;gap:12px}.stp li{counter-increment:s;position:relative;padding:14px 16px 14px 58px;background:#fff;border:1px solid var(--line);border-radius:14px}
.stp li:before{content:counter(s);position:absolute;left:16px;top:13px;width:28px;height:28px;border-radius:50%;background:var(--ink);color:#fff;font:600 14px/28px Inter,sans-serif;text-align:center}
.szrow{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:16px}.szrow span{border:1px dashed #aeb3c9;border-radius:10px;padding:10px 16px;font-weight:600;background:#fff}
.who{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}.who li{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.who li b{display:block;margin-bottom:4px}.who li span{font-size:15px;color:var(--mute)}
.faq details{border-top:1px solid var(--line);padding:4px 0}.faq details:last-child{border-bottom:1px solid var(--line)}.faq summary{cursor:pointer;padding:14px 4px;font-weight:600;list-style-position:outside}
.faq details p{margin:0 4px 14px;color:#3c3c40}
.pdmore .mk .cv b,.pdmore .mk .cv small{display:none}.pdmore .mk .cv .pic{flex:1}
.pdmore{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:22px 18px}.pdmore .pcard b{font-size:15px;overflow-wrap:anywhere}
@media(max-width:900px){.pd{grid-template-columns:minmax(0,1fr);gap:22px}.pdtabs{position:static}}
@media(max-width:600px){.pdtabs{flex-wrap:wrap;overflow:visible;gap:0 2px}.pdtabs a{padding:10px 10px;font-size:14px}.pdt button{width:62px;height:62px}.pbx{padding:18px 16px 16px;border-radius:14px}.pdh{padding:30px 14px 28px!important}.pdd .lead p{font-size:16px}
.pdmore{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 12px}.pdmore .pcard b{font-size:14px}.pdmore .pcard span{font-size:12px}.pal i{font-size:11px;border-radius:6px}}
</style>`;
const PD_JS = `<script>(function(){var g=document.querySelector('.pdg');if(!g)return;var s=g.querySelectorAll('.pdm>.sl'),b=g.querySelectorAll('.pdt button');b.forEach(function(x,i){x.addEventListener('click',function(){s.forEach(function(e,j){e.classList.toggle('on',i===j)});b.forEach(function(e,j){e.setAttribute('aria-current',i===j?'true':'false')});});});})();</script>`;

const PAPER = { A2: [420, 594], A3: [297, 420], A4: [210, 297], Letter: [216, 279] };
function sizeSvg(sz) {
  const L = sz.map((s) => [s, PAPER[s]]).filter((x) => x[1]).sort((a, b) => b[1][0] * b[1][1] - a[1][0] * a[1][1]); if (!L.length) return '';
  const W = L[0][1][0], H = L[0][1][1], col = ['#5b4bdb', '#3d5a6c', '#5f7d3a', '#7a4a8c'];
  return `<svg viewBox="-4 -4 ${W + 8} ${H + 8}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">${L.map(([s, [w, h]], i) => `<rect x="0" y="${H - h}" width="${w}" height="${h}" fill="${i ? 'none' : '#f6f7fc'}" stroke="${col[i % 4]}" stroke-width="3"${s === 'Letter' ? ' stroke-dasharray="10 7"' : ''}/><text x="${w - 10}" y="${H - h + 30}" text-anchor="end" font-family="Inter,Arial,sans-serif" font-weight="700" font-size="${Math.max(18, w / 10)}" fill="${col[i % 4]}">${s}</text>`).join('')}</svg>`;
}

// language of the printed content (shown on every product page so ko/ja/de/fr/es buyers know)
const contentLang = (it, tx) => {
  const pl = it.pl || it.cl; // pl: printed language shown as a label only (no filtering); cl: localized product shown only to that language
  const ko = /-ko$/.test(it.s || '') || pl === 'ko';
  const LN = { ja: ['Japanese', '일본어', '日本語'], de: ['German', '독일어', 'ドイツ語'], fr: ['French', '프랑스어', 'フランス語'], es: ['Spanish', '스페인어', 'スペイン語'], 'en-es': ['English and Spanish', '영어와 스페인어', '英語とスペイン語'], 'en-fr': ['English and French', '영어와 프랑스어', '英語とフランス語'] }[pl];
  if (it.ch === 'res1') return tx('Templates and example text are in English (US)', '템플릿과 예시 문구는 영어(미국식)예요', 'テンプレートと例文は英語（米国式）です');
  if (it.xl) return tx('The spreadsheet is in English and works with any currency', '스프레드시트 글자는 영어이고 어떤 화폐로든 쓸 수 있어요', 'スプレッドシートは英語表記で、どの通貨でも使えます');
  if (it.ch === 'mp1') return tx('The PDF pages, spreadsheet and recipes are in English (US cups, ounces and °F)', 'PDF 페이지·스프레드시트·레시피는 영어예요 (미국식 컵·온스·화씨)', 'PDFページ・スプレッドシート・レシピは英語です（米国式のカップ・オンス・華氏）');
  if (it.ch === 'ftv1') return tx('No text in the paintings; the guide is in English', '그림에는 글자가 없어요. 안내서는 영어예요', '絵に文字はありません。ガイドは英語です');
  if (LN) return tx(`The printed pages are in ${LN[0]}`, `페이지 안 글자는 ${LN[1]}예요`, `ページ内の文字は${LN[2]}です`);
  const isPz = it.k === 'puz' || it.ch === 'puz1' || /word-search|puzzle|sudoku|cryptogram|crossword|scramble/.test(it.s || '');
  if (isPz) return ko ? tx('Puzzles and answers are in Korean', '퍼즐과 정답은 한국어예요', 'パズルと解答は韓国語です') : tx('Puzzles and answers are in English', '퍼즐과 정답은 영어로 되어 있어요', 'パズルと解答は英語です');
  if (it.k === 'wb' && !isArt(it)) return ko ? tx('The printed pages are in Korean', '페이지 안 글자는 한국어예요', 'ページ内の文字は韓国語です') : tx('The printed pages are in English', '페이지 안 글자는 영어로 되어 있어요', 'ページ内の文字は英語です');
  return '';
};
function pdInfo(it, lang, c) {
  const ko = lang === 'ko', ja = lang === 'ja', tx = (e, k, j) => (ko ? k : ja ? j : e);
  const n = (it.w || []).length, z = it.pz || {}, nc = it.nc || (it.key || []).length || 20;
  const sizes = it.xl ? [] : Array.isArray(it.sz) && it.sz.length ? it.sz : isArt(it) ? ['8×10 in', '11×14 in', 'A4'] : it.ch === 'dp1' ? [tx('Tablet, landscape (GoodNotes, Notability)', '태블릿 가로형 (굿노트·노타빌리티)', 'タブレット横向き（GoodNotes・Notability）')] : it.ch === 'pw1' ? ['Letter', 'A4', 'A5'] : it.ch === 'stk1' ? [tx('Digital (GoodNotes)', '디지털 (굿노트)', 'デジタル（GoodNotes）'), 'Letter', 'A4', 'Cricut Print Then Cut', 'Silhouette'] : it.k === 'wb' ? ['Letter'] : it.k === 'prints' ? ['A4', 'Letter', 'A3'] : it.k === 'pbn' ? ['A4', 'Letter', 'A3', 'A2'] : it.k === 'budget' ? [] : ['A4', 'Letter'];
  const years = ['cal', 'planner', 'budget'].includes(it.k);
  let contents = {
    cal: tx(`${n} works · cover + 12 months`, `명화 ${n}점 · 표지 + 12달`, `名画${n}点・表紙＋12か月`),
    planner: tx(`${n} works · year, monthly & weekly pages`, `명화 ${n}점 · 연간·월간·주간 페이지`, `名画${n}点・年間・月間・週間ページ`),
    prints: tx(`${n} prints, one per page`, `포스터 ${n}장 (한 장에 한 점)`, `プリント${n}枚（1ページ1点）`),
    cards: tx(`${n} postcards, 4 per sheet`, `엽서 ${n}장 (한 장에 4장)`, `ポストカード${n}枚（1枚に4枚分）`),
    color: tx(`${n} coloring pages`, `색칠 페이지 ${n}장`, `ぬりえ${n}ページ`),
    kids: tx(`${n} printable pages`, `인쇄용 ${n}쪽`, `印刷用${n}ページ`),
    wb: isArt(it) ? tx('Each artwork in 3 sizes', '작품마다 3가지 크기', '各作品3サイズ') : UNIV(it) ? (it.ans ? tx('Printable pages with answer key', '인쇄용 페이지, 정답 포함', '印刷用ページ・解答つき') : tx('Printable pages, ready to use', '바로 쓰는 인쇄용 페이지', 'すぐ使える印刷用ページ')) : (it[lang] || it.en).toc ? tx(`${(it[lang] || it.en).toc.length} topics, answer key`, `${(it[lang] || it.en).toc.length}개 단원, 정답 포함`, `${(it[lang] || it.en).toc.length}単元・解答つき`) : '',
    puz: z.n ? tx(`${z.n} puzzles + answers`, `퍼즐 ${z.n}개 + 정답`, `パズル${z.n}問＋解答`) : '',
    pbn: tx(`2 pages · ${nc} colours`, `2장 · ${nc}색`, `2枚・${nc}色`),
    budget: tx(`${n} works · 12 monthly sheets`, `명화 ${n}점 · 12달 시트`, `名画${n}点・12か月シート`),
  }[it.k] || '';
  const pgM = it.k === 'wb' && !isArt(it) && /\((\d[\d,]*) pages?\)/i.exec((it.en && it.en.name) || '');
  if (pgM) contents = tx(`${pgM[1]} printable pages${it.ans ? ', answer key included' : ''}`, `인쇄용 ${pgM[1]}쪽${it.ans ? ', 정답 포함' : ''}`, `印刷用${pgM[1]}ページ${it.ans ? '・解答つき' : ''}`);
  const tag = it.xl ? tx('Your whole budget in one spreadsheet', '가계부를 스프레드시트 하나로', '家計管理をひとつのスプレッドシートで') : {
    pbn: tx('Paint it with the acrylics you already own', '집에 있는 아크릴 물감으로 바로 그려요', '手持ちのアクリル絵の具でそのまま描けます'),
    kids: tx('Print it, colour it, print it again', '인쇄해서 바로, 몇 번이든 다시', '印刷してすぐ、何度でも'),
    wb: isArt(it) ? tx('Original art to print and frame', '인쇄해서 액자에 거는 오리지널 아트', '印刷して飾るオリジナルアート') : UNIV(it) ? tx('Clean printable pages, ready to use', '인쇄해서 바로 쓰는 깔끔한 페이지', '印刷してすぐ使えるページ') : tx('Clear practice pages, ready to print', '인쇄해서 바로 푸는 연습 문제', '印刷してすぐ使える練習ページ'),
    color: tx('Antique line art, waiting for your colours', '옛 판화와 드로잉을 내 색으로', '古い版画や素描を自分の色で'),
    cal: tx('A masterpiece for every month', '달마다 걸리는 명화 한 점', '毎月ひとつの名画を壁に'),
    planner: tx('Plan your days with masterpieces', '명화와 함께 쓰는 하루 계획', '名画と一緒に毎日を計画'),
    prints: tx('Museum art for your walls, printed at home', '집에서 인쇄하는 미술관 그림', '美術館の名画をおうちで印刷'),
    cards: tx('Postcards to print, cut and send', '인쇄해서 자르면 완성되는 엽서', '印刷して切るだけのポストカード'),
    puz: tx('Big, clear puzzles that are easy on the eyes', '눈이 편한 큰 글씨 퍼즐', '目にやさしい大きな文字のパズル'),
    budget: tx('Your budget, beautifully organised', '명화로 꾸민 나만의 가계부', '名画で彩る家計簿'),
  }[it.k] || '';
  if (it.xl) { contents = tx('23-tab spreadsheet + PDF guide', '23개 탭 스프레드시트 + PDF 안내서', '23タブのスプレッドシート＋PDFガイド'); }
  if (it.ch === 'mp1') contents = tx('193-page fillable PDF (16 page types × 3 sizes × 4 colors) + spreadsheet with 43 recipes', '입력 가능한 PDF 193쪽 (16종 × 3가지 크기 × 4가지 색) + 레시피 43개 스프레드시트', '記入できるPDF 193ページ（16種類×3サイズ×4色）＋レシピ43品のスプレッドシート');
  const pzLang = contentLang(it, tx);
  const facts = [
    [tx('Format', '형태', '形式'), it.ch === 'mp1' ? tx('Digital download: fillable PDF + Excel / Google Sheets spreadsheet (.xlsx)', '디지털 다운로드: 입력 가능한 PDF + 엑셀·구글 시트 스프레드시트(.xlsx)', 'デジタルダウンロード：記入できるPDF＋Excel・Googleスプレッドシート（.xlsx）') : it.k === 'budget' || it.xl ? tx('Spreadsheet (Excel, Google Sheets, Numbers)', '스프레드시트 (엑셀·구글 시트·넘버스)', 'スプレッドシート（Excel・Googleスプレッドシート・Numbers）') : tx('Digital download (print-ready PDF)', '디지털 다운로드 (인쇄용 PDF)', 'デジタルダウンロード（印刷用PDF）')],
    contents && [tx('Contents', '구성', '内容'), contents],
    pzLang && [tx('Language', '언어', '言語'), pzLang],
    sizes.length && [tx('Paper sizes', '용지 크기', '用紙サイズ'), sizes.join(' · ') + (it.k === 'wb' && !isArt(it) && !/^(dp1|pw1|stk1)$/.test(it.ch || '') && !Array.isArray(it.sz) ? tx(' (A4: “fit to page”)', ' (A4는 “용지에 맞춤”)', '（A4は「用紙に合わせる」）') : '')],
    years && [tx('Years', '연도', '年'), tx('2027–2030, choose when you download', '2027~2030년, 받을 때 선택', '2027〜2030年、ダウンロード時に選択')],
    [tx('Delivery', '받는 방법', 'お届け'), tx('Instant: the download page opens after payment; nothing is shipped', '결제 후 바로 다운로드 (배송 없음)', 'お支払い後すぐダウンロード（配送なし）')],
    [tx('License', '이용 범위', 'ご利用範囲'), UNIV(it) ? tx('Personal, classroom and homeschool use; the files may not be resold or shared', '개인·교실·홈스쿨에서 사용할 수 있어요. 파일 재판매·공유는 안 돼요', '個人・教室・ホームスクールで使えます。ファイルの再販売・共有はできません') : tx('Personal use and small-shop projects; the files may not be resold or shared', '개인 용도와 소량 판매 굿즈 제작 가능, 파일 재판매·공유 금지', '個人利用と小規模な物販制作に使用可、ファイルの再販・共有は不可')],
  ].filter(Boolean);
  const chips = [it.ch === 'mp1' ? tx('193-page fillable PDF + spreadsheet', '입력 PDF 193쪽 + 스프레드시트', '記入式PDF 193ページ＋スプレッドシート') : contents, sizes.length ? sizes.join(' · ') : '', years ? '2027–2030' : '', tx('Instant download', '즉시 다운로드', 'すぐにダウンロード')].filter(Boolean);
  const dl = tx('Pay with card, Apple Pay or Google Pay; no account needed.', '카드, Apple Pay, Google Pay로 결제해요. 회원가입은 필요 없어요.', 'カード、Apple Pay、Google Payでお支払いできます。会員登録は不要です。');
  const dl2 = tx('The download page opens right after payment. The license key in your receipt email lets you download again later.', '결제가 끝나면 바로 다운로드 페이지가 열려요. 영수증 메일의 라이선스 키로 나중에 다시 받을 수 있어요.', 'お支払い後すぐにダウンロードページが開きます。領収書メールのライセンスキーで後から再ダウンロードできます。');
  const pick = it.xl ? tx('Download the .xlsx spreadsheet and the PDF guide on the download page.', '다운로드 페이지에서 .xlsx 스프레드시트와 PDF 안내서를 받아요.', 'ダウンロードページで.xlsxスプレッドシートとPDFガイドを受け取ります。') : it.k === 'wb' && Array.isArray(it.sz) && it.sz.length && it.ch !== 'ftv1' ? tx(`Download the file: it already contains the pages for ${it.sz.join(', ')}. Print the pages for your paper at 100% (actual size).`, `파일을 내려받으세요. ${it.sz.join(', ')}용 페이지가 모두 들어 있어요. 내 용지에 맞는 페이지를 100%(실제 크기)로 인쇄하세요.`, `ファイルをダウンロードしてください。${it.sz.join('、')}用のページがすべて入っています。お使いの用紙用のページを100%（実際のサイズ）で印刷します。`) : sizes.length ? tx(`Choose your paper size (${sizes.join(', ')})${years ? ' and the year' : ''}; the PDF is made right in your browser.`, `용지 크기(${sizes.join(', ')})${years ? '와 연도' : ''}를 고르면 브라우저에서 바로 PDF가 만들어져요.`, `用紙サイズ（${sizes.join('、')}）${years ? 'と年' : ''}を選ぶと、ブラウザでPDFが作成されます。`) : tx('Choose the year, your currency and language, then download the spreadsheet.', '연도와 화폐, 언어를 골라 스프레드시트를 받아요.', '年・通貨・言語を選んでスプレッドシートをダウンロードします。');
  const last = it.xl ? tx('Open it in Google Sheets (upload to Google Drive, then Open with › Google Sheets), Excel or Numbers and type in the yellow cells; everything else updates by itself.', '구글 시트(구글 드라이브에 올린 뒤 연결 앱 › Google 스프레드시트), 엑셀, 넘버스에서 열어 노란 칸에 입력하면 나머지는 자동으로 계산돼요.', 'Googleスプレッドシート（Googleドライブにアップロードし「アプリで開く › Googleスプレッドシート」）、Excel、Numbersで開き、黄色のセルに入力するだけで、ほかは自動で計算されます。') : {
    pbn: tx('Print page 1 at 100% on acrylic paper, or transfer it to canvas (see below), then paint by the numbers.', '1쪽 도안을 100% 크기로 아크릴 전용지에 인쇄하거나 캔버스에 옮겨(아래 방법 참고) 번호대로 칠하세요.', '1ページ目を100%でアクリル用紙に印刷するか、キャンバスに写して（下記参照）番号どおりに塗ります。'),
    cards: tx('Print on card stock (about 200–300 g/m²) and cut along the crop marks.', '200~300g 정도의 두꺼운 종이에 인쇄하고 재단선을 따라 자르세요.', '200〜300g/m²ほどの厚紙に印刷し、トンボに沿って切ります。'),
    prints: tx('Print on matte or photo paper at home or at a print shop, then frame.', '집이나 인쇄소에서 무광지나 사진용지에 인쇄해 액자에 넣으세요.', 'ご家庭や印刷店でマット紙や写真用紙に印刷し、額に入れて飾ります。'),
    cal: tx('Print the 13 pages, punch or clip them together and hang it up. Print a new year whenever you like.', '13장을 인쇄해 펀치나 클립으로 묶어 걸어 두세요. 다음 해 달력도 언제든 다시 받아요.', '13ページを印刷し、穴あけやクリップでまとめて飾ります。翌年分もいつでも再ダウンロードできます。'),
    planner: tx('Print and keep the pages in a binder, or have them bound at a copy shop.', '인쇄해서 바인더에 끼우거나 인쇄소에서 제본해 쓰세요.', '印刷してバインダーに挟むか、コピー店で製本してお使いください。'),
    budget: tx('Open it in Excel, Google Sheets or Numbers and type in the white cells; totals update by themselves.', '엑셀, 구글 시트, 넘버스에서 열어 흰 칸에 적기만 하면 합계가 자동으로 계산돼요.', 'Excel・Googleスプレッドシート・Numbersで開き、白いセルに入力するだけで合計が自動計算されます。'),
  }[it.k] || (it.f === 'wb-life' ? tx('Print on ordinary printer paper, as many copies as you need.', '일반 프린터 용지에 필요한 만큼 인쇄하세요.', '普通のコピー用紙に、必要なだけ印刷できます。') : tx('Print on ordinary printer paper, as many copies as your home or class needs.', '일반 프린터 용지에 집이나 교실에서 필요한 만큼 인쇄하세요.', '普通のコピー用紙に、ご家庭や教室で必要な分だけ印刷できます。'));
  const steps = [dl, dl2, pick, last];
  const W = (a, b) => ({ b: a, s: b });
  const who = it.xl ? [W(tx('Paycheck to paycheck', '월급날 기준으로 사는 분', '給料日ベースで管理したい方'), tx('See what is left after the bills due before the next payday.', '다음 월급날 전 낼 돈을 빼고 남는 돈이 보여요', '次の給料日までの支払いを引いた残りがわかります')), W(tx('Paying off debt', '빚을 갚는 중인 분', '借金を返済中の方'), tx('Snowball and avalanche, side by side.', '스노우볼과 애벌랜치를 나란히 비교', 'スノーボール法とアバランチ法を並べて比較')), W(tx('Couples & families', '부부·가족', '夫婦・家族'), tx('Share it in Google Sheets.', '구글 시트로 함께 써요', 'Googleスプレッドシートで共有'))] : {
    pbn: [W(tx('Hobby painters', '취미로 그림 그리는 분', '趣味で絵を描く方'), tx('Already have acrylics and want a guided picture.', '물감은 있는데 무엇을 그릴지 고민될 때', '絵の具はあるけれど何を描くか迷うとき')), W(tx('Beginners', '처음 시작하는 분', '初心者の方'), tx('Numbers and a colour key take the guesswork out.', '번호와 색 번호표만 따라가면 돼요', '番号と色番号表をたどるだけ')), W(tx('A slow evening', '조용한 저녁 시간', '静かな夜のひととき'), tx('A calm, screen-free project to finish over a few sessions.', '화면을 끄고 며칠에 걸쳐 완성하는 즐거움', '画面から離れて数日かけて完成させる楽しみ'))],
    kids: [W(tx('Parents', '부모님', '保護者の方'), tx('Rainy days, waiting rooms and road trips.', '비 오는 날, 병원 대기실, 여행길에', '雨の日、待ち時間、旅行に')), W(tx('Teachers', '선생님', '先生'), tx('Print a copy for every child in the class.', '반 아이들 모두에게 한 장씩 인쇄해요', 'クラス全員分を印刷できます')), W(tx('Kids who love to draw', '그리기를 좋아하는 아이', 'お絵かきが好きな子'), tx('Big, friendly shapes and bold lines.', '큼직한 모양과 굵은 선', '大きな形と太い線'))],
    wb: isArt(it) ? [W(tx('Home decor', '집 꾸미기', 'インテリア'), tx('Print, frame and refresh a room in an afternoon.', '인쇄해서 액자에 넣으면 오후 한나절에 방 분위기가 바뀌어요', '印刷して額に入れるだけで部屋の印象が変わります')), W(tx('Renters', '전월세 사는 분', '賃貸の方'), tx('No nails? Use washi tape or clip frames.', '못을 못 박아도 마스킹테이프나 집게 액자로 OK', '釘なしでもマスキングテープやクリップフレームで')), W(tx('Gift idea', '선물', 'ギフト'), tx('Print a set as a thoughtful housewarming gift.', '세트로 인쇄해 집들이 선물로', 'セットで印刷して新居祝いに'))] : it.f === 'wb-life' ? [W(tx('Planner lovers', '플래너 쓰는 분', '手帳好きの方'), tx('Print a fresh page whenever you need one.', '필요할 때마다 새 페이지를 인쇄해요', '必要なときに何度でも印刷できます')), W(tx('Families', '가족', 'ご家族'), tx('One printable the whole household can use.', '온 가족이 함께 쓰는 인쇄물', '家族みんなで使えます')), W(tx('Gift idea', '선물', 'ギフト'), tx('Print, bind and give as a thoughtful gift.', '인쇄해서 묶으면 정성스러운 선물', '印刷して綴じればすてきな贈り物に'))] : [W(tx('Parents', '부모님', '保護者の方'), tx('Extra practice at home, a few pages a day.', '집에서 하루 몇 쪽씩 꾸준히', 'おうちで1日数ページずつ')), (UNIV(it) ? W(tx('Homeschool', '홈스쿨', 'ホームスクール'), tx('Ready-made pages for lessons and centers.', '수업과 활동에 바로 쓰는 페이지', '授業や活動にすぐ使えます')) : W(tx('Homeschool', '홈스쿨', 'ホームスクール'), tx('Topics arranged from easy to harder.', '쉬운 것부터 어려운 것까지 차례대로', 'やさしい順に並んだ単元'))), W(tx('Teachers & tutors', '선생님·과외', '先生・家庭教師'), tx('Print only the pages you need.', '필요한 쪽만 골라 인쇄해요', '必要なページだけ印刷できます'))],
    color: [W(tx('Grown-up colourists', '어른 컬러링', '大人のぬりえ'), tx('Detailed antique designs for coloured pencils or fine pens.', '색연필이나 가는 펜으로 칠하는 섬세한 옛 그림', '色鉛筆や細いペンで塗る緻密な古典図案')), W(tx('Art lovers', '미술을 좋아하는 분', 'アート好きの方'), tx('Each page names the original work and artist.', '장마다 원작 제목과 작가를 적었어요', '各ページに原作名と作者を記載')), W(tx('Quiet time', '마음이 쉬는 시간', '心やすらぐ時間'), tx('Print a page whenever you want to unwind.', '쉬고 싶을 때 한 장씩 인쇄해요', 'ひと息つきたいときに1枚ずつ'))],
    cal: [W(tx('Art lovers', '명화를 좋아하는 분', '名画が好きな方'), tx('A new picture on the wall every month.', '달마다 새 그림이 벽에 걸려요', '毎月新しい絵が壁に')), W(tx('Home & office', '집과 사무실', '家とオフィス'), tx('A4 or Letter, easy to print anywhere.', 'A4나 레터라 어디서든 인쇄해요', 'A4・レターでどこでも印刷')), W(tx('Last-minute gifts', '급한 선물', '急ぎの贈り物'), tx('Print, bind and wrap the same day.', '그날 인쇄해 묶어서 선물해요', 'その日に印刷して贈れます'))],
    planner: [W(tx('Planners & list-makers', '계획 세우는 분', '計画好きの方'), tx('Year, month and week views in one set.', '연간·월간·주간을 한 세트로', '年間・月間・週間がひとつに')), W(tx('Art lovers', '명화를 좋아하는 분', '名画が好きな方'), tx('A painting opens every month.', '달마다 명화 한 점으로 시작해요', '毎月が名画で始まります')), W(tx('Binder fans', '바인더 사용자', 'バインダー派'), tx('Print only what you need, when you need it.', '필요한 만큼 그때그때 인쇄해요', '必要な分だけ印刷'))],
    prints: [W(tx('Gallery walls', '갤러리 월', 'ギャラリーウォール'), tx('A matching set from one artist or theme.', '한 작가·주제로 어울리는 세트', '同じ画家・テーマでまとまるセット')), W(tx('Classrooms', '교실', '教室'), tx('Real artworks with titles and dates.', '제목과 연도가 적힌 진짜 명화', '題名と年代つきの本物の名画')), W(tx('Gifts', '선물', '贈り物'), tx('Frame one and give it the same day.', '한 장 골라 액자에 넣어 바로 선물', '1枚を額に入れてすぐ贈れます'))],
    cards: [W(tx('Notes & letters', '짧은 편지', '手紙やメモ'), tx('Write on the back like a real postcard.', '뒷면에 엽서처럼 글을 써요', '裏にポストカードのように書けます')), W(tx('Invitations', '초대장', '招待状'), tx('Parties, showers and small events.', '파티와 작은 모임에', 'パーティーや小さな集まりに')), W(tx('Scrapbooks', '스크랩북·다꾸', 'スクラップブック'), tx('Cut, glue and decorate journals.', '잘라 붙여 다이어리를 꾸며요', '切って貼って手帳をデコ'))],
    puz: [W(tx('Seniors', '어르신', 'シニアの方'), tx('Large letters you can read without straining.', '눈이 편한 큰 글씨', '目が疲れにくい大きな文字')), W(tx('Care homes & groups', '복지관·요양원', '介護施設・サークル'), tx('Print a copy for everyone at the table.', '모두에게 한 장씩 인쇄해요', '全員分を印刷できます')), W(tx('Travel & waiting rooms', '여행·대기 시간', '旅行・待ち時間'), tx('A few pages fold into any bag.', '몇 장만 접어서 가방에', '数枚折りたたんでかばんに'))],
    budget: [W(tx('New budgeters', '가계부 처음 쓰는 분', '家計簿初心者'), tx('Totals and summaries are calculated for you.', '합계와 요약이 자동으로 계산돼요', '合計と集計は自動')), W(tx('Couples & families', '부부·가족', '夫婦・家族'), tx('Works in Google Sheets for sharing.', '구글 시트로 함께 써요', 'Googleスプレッドシートで共有')), W(tx('Art lovers', '명화를 좋아하는 분', '名画が好きな方'), tx('A masterpiece on every month.', '달마다 명화 한 점', '毎月に名画を1点'))],
  }[it.k] || [];
  const faq = [
    [tx('Is this a physical product?', '실물 상품인가요?', '実物が届きますか？'), (it.xl ? tx('No. It is a spreadsheet file (.xlsx) with a PDF guide that you download; nothing is shipped.', '아니요. 내려받는 스프레드시트 파일(.xlsx)과 PDF 안내서예요. 배송되는 물건은 없어요.', 'いいえ。ダウンロードするスプレッドシート（.xlsx）とPDFガイドです。配送はありません。') : tx('No. It is a digital file you download and print yourself; nothing is shipped.', '아니요. 직접 내려받아 인쇄하는 디지털 파일이에요. 배송되는 물건은 없어요.', 'いいえ。ダウンロードしてご自身で印刷するデジタルファイルです。配送はありません。'))],
    [tx('How do I get the file?', '파일은 어떻게 받나요?', 'ファイルはどう受け取りますか？'), dl2],
    !it.xl && [tx('Can I print it more than once?', '여러 번 인쇄해도 되나요?', '何度も印刷できますか？'), tx('Yes. Print as many copies as you need for your home, family or class.', '네. 집이나 가족, 교실에서 필요한 만큼 몇 번이든 인쇄할 수 있어요.', 'はい。ご家庭や教室で必要な分だけ何度でも印刷できます。')],
    it.k === 'pbn' && [tx('Do I need a particular paint brand?', '꼭 그 브랜드 물감이어야 하나요?', '特定のメーカーの絵の具が必要ですか？'), tx('No. Liquitex BASICS and Winsor & Newton Galeria names are given as a guide; any acrylic of a similar colour works, and every colour is printed as a swatch.', '아니요. 리퀴텍스 베이직스와 윈저앤뉴튼 갤러리아 이름은 안내용이에요. 비슷한 색의 아크릴 물감이면 무엇이든 괜찮고, 모든 색을 색 견본으로도 보여 드려요.', 'いいえ。リキテックスとウィンザー＆ニュートンの名前は目安です。近い色のアクリル絵の具なら何でも使え、すべての色を色見本でも示しています。')],
    years && [tx('Which year do I get?', '몇 년도 달력을 받나요?', '何年版がもらえますか？'), tx('All of them: choose any year from 2027 to 2030 each time you download.', '2027~2030년 모두예요. 받을 때마다 원하는 해를 골라요.', '2027〜2030年のすべてです。ダウンロードのたびに好きな年を選べます。')],
    it.ch === 'stk1' && [tx('What paper size is it?', '용지 크기는요?', '用紙サイズは？'), tx('Separate sheets for US Letter and A4 are included, plus Cricut Print Then Cut and Silhouette cutting sheets. Print at 100% (actual size).', '미국 레터용과 A4용 시트, 크리컷 Print Then Cut·실루엣 커팅 시트가 따로 들어 있어요. 100%(실제 크기)로 인쇄하세요.', 'USレター用とA4用のシート、Cricut Print Then Cut・シルエット用のカットシートが別々に入っています。100%（実際のサイズ）で印刷してください。')],
    !it.xl && it.k === 'wb' && it.ch !== 'stk1' && Array.isArray(it.sz) && [tx('What paper size is it?', '용지 크기는요?', '用紙サイズは？'), tx(`Included: ${it.sz.join(', ')}. Print the pages for your paper at 100% (actual size); a size marked “fit to page” prints on that paper with the “fit to page” option.`, `포함: ${it.sz.join(', ')}. 내 용지용 페이지를 100%(실제 크기)로 인쇄하세요. “fit to page”라고 적힌 크기는 인쇄 창에서 “용지에 맞춤”을 고르면 돼요.`, `収録: ${it.sz.join('、')}。お使いの用紙用のページを100%（実際のサイズ）で印刷してください。「fit to page」とある用紙は「用紙に合わせる」で印刷できます。`)],
    !it.xl && it.k === 'wb' && it.ch !== 'stk1' && !Array.isArray(it.sz) && [tx('What paper size is it?', '용지 크기는요?', '用紙サイズは？'), tx('US Letter. On A4 paper choose “fit to page” in the print dialog.', '미국 레터 크기예요. A4 용지라면 인쇄 창에서 “용지에 맞춤”을 고르세요.', 'USレターです。A4用紙の場合は印刷画面で「用紙に合わせる」を選んでください。')],
    [tx('What can I use it for?', '어디까지 쓸 수 있나요?', 'どこまで使えますか？'), (UNIV(it) ? tx('Personal, classroom and homeschool use: print as many copies as your home or your own class needs. Please do not resell or share the files themselves.', '개인·교실·홈스쿨에서 쓸 수 있어요. 집이나 내 반에서 필요한 만큼 인쇄하세요. 파일 자체를 다시 팔거나 공유하는 것은 안 돼요.', '個人・教室・ホームスクールで使えます。ご家庭や担当クラスで必要な分だけ印刷できます。ファイルそのものの再販・共有はご遠慮ください。') : tx('Personal use and small-shop projects. Please do not resell or share the files themselves.', '개인 용도와 소량 판매 굿즈 제작에 쓸 수 있어요. 파일 자체를 다시 팔거나 공유하는 것은 안 돼요.', '個人利用と小規模な物販制作に使えます。ファイルそのものの再販・共有はご遠慮ください。'))],
    it.k !== 'budget' && !it.xl && [tx('Can a print shop print it for me?', '인쇄소에 맡겨도 되나요?', '印刷店に頼めますか？'), tx('Yes. Take or email the PDF to a copy shop such as Staples, Office Depot or FedEx Office for color copies, cardstock or spiral binding. Ask for “actual size” (100%).', '네. PDF를 동네 인쇄소나 킨코스에 가져가거나 보내면 컬러 인쇄, 두꺼운 종이, 스프링 제본까지 할 수 있어요. “100%(실제 크기)”로 인쇄해 달라고 말씀하세요.', 'はい。PDFをキンコーズなどの印刷店やコンビニのマルチコピー機で印刷できます。カラー、厚紙、製本も可能です。「100%（実際のサイズ）」で印刷してください。')],
    [tx('Can I get a refund?', '환불되나요?', '返金できますか？'), tx('Because the files are delivered instantly, all sales are final. If a file will not open, prints wrong or is missing pages, email hello@arttripstudio.com and we will fix it or send a replacement.', '파일이 바로 전달되는 디지털 상품이라 환불은 되지 않아요. 파일이 열리지 않거나, 인쇄가 잘못되거나, 페이지가 빠져 있다면 hello@arttripstudio.com 으로 알려 주세요. 고쳐 드리거나 새 파일을 보내 드려요.', 'すぐにお届けするデジタル商品のため、返金はできません。ファイルが開かない、正しく印刷されない、ページが足りない場合は hello@arttripstudio.com までご連絡ください。修正版または交換ファイルをお送りします。')],
  ].filter(Boolean);
  // printing tips (competitor listings all carry these; ours are specific to the product type)
  const sl = it.s || '', paperKind = it.ch === 'stk1' ? 'sticker' : isArt(it) ? 'art' : /^(fc1|grt1)$/.test(it.ch || '') || /flash-card|greeting-card|invitation|place-card|gift-tag/.test(sl) ? 'card' : /colou?r|cbn|mandala/.test(sl) || it.k === 'color' ? 'color' : 'plain';
  const paper = {
    sticker: tx('Paper: printable sticker paper (matte or glossy vinyl) for stickers; plain paper is fine for a test print first.', '용지: 스티커는 인쇄용 스티커 용지(무광·유광 비닐)에 인쇄하세요. 먼저 일반 용지로 시험 인쇄해 보면 좋아요.', '用紙：ステッカーは印刷用ステッカー用紙（マット・グロス）に。まず普通紙で試し刷りすると安心です。'),
    art: tx('Paper: heavy matte paper or photo paper gives the richest colors; a print shop can print larger sizes.', '용지: 두꺼운 무광지나 사진용지에 인쇄하면 색이 가장 좋아요. 큰 크기는 인쇄소에 맡기세요.', '用紙：厚手のマット紙や写真用紙だと色がきれいに出ます。大きいサイズは印刷店へ。'),
    card: tx('Paper: cardstock (65–110 lb, about 175–300 g/m²) so the cards stand up to handling.', '용지: 카드가 튼튼하도록 두꺼운 종이(약 175~300g)에 인쇄하세요.', '用紙：カードが丈夫になるよう厚紙（約175〜300g/m²）に印刷します。'),
    color: tx('Paper: plain paper works for colored pencils; use cardstock (65–110 lb, about 175–300 g/m²) for markers so they do not bleed through.', '용지: 색연필은 일반 용지로 충분해요. 마커를 쓴다면 번지지 않게 두꺼운 종이(약 175~300g)를 쓰세요.', '用紙：色鉛筆なら普通紙で十分。マーカーを使うなら裏移りしない厚紙（約175〜300g/m²）がおすすめです。'),
    plain: tx('Paper: ordinary printer paper (20–24 lb, about 75–90 g/m²) is all you need; heavier paper feels nicer for pages you keep.', '용지: 일반 프린터 용지(75~90g)면 충분해요. 오래 쓸 페이지는 조금 두꺼운 종이가 더 좋아요.', '用紙：普通のコピー用紙（75〜90g/m²）で十分です。長く使うページは少し厚めの紙が快適です。'),
  }[paperKind];
  const bound = it.f === 'wb-life' && !isArt(it) && it.ch !== 'stk1' && it.ch !== 'dp1';
  const tips = it.k === 'budget' || it.xl || it.ch === 'ftv1' || it.ch === 'dp1' ? [] : [
    tx('Print at 100% or “Actual size”, not “Shrink to fit”, so lines and boxes keep their size.', '“100%” 또는 “실제 크기”로 인쇄하세요. “크기에 맞게 축소”를 고르면 칸과 선이 작아져요.', '「100%」または「実際のサイズ」で印刷してください。「縮小して印刷」だと枠や線が小さくなります。'),
    paper,
    bound && tx('Keep it together: hole-punch the pages for a binder, or ask a copy shop for spiral binding.', '묶어서 쓰려면 구멍을 뚫어 바인더에 끼우거나, 인쇄소에서 스프링 제본을 하세요.', 'まとめて使うなら穴をあけてバインダーへ。印刷店でリング製本もできます。'),
    tx('Print only the pages you need, and print them again whenever you run out.', '필요한 페이지만 골라 인쇄하고, 다 쓰면 언제든 다시 인쇄하세요.', '必要なページだけ印刷し、なくなったらいつでも印刷し直せます。'),
    tx('Saving ink: choose “draft” or grayscale for practice copies.', '잉크 절약: 연습용은 “초안” 모드나 흑백으로 인쇄하세요.', 'インク節約：練習用は「下書き」モードやモノクロで。'),
    tx('Colors on paper can look slightly different from your screen, depending on the printer and paper.', '프린터와 용지에 따라 종이에 인쇄된 색이 화면과 조금 다를 수 있어요.', 'プリンターや用紙によって、印刷した色が画面と少し違って見えることがあります。'),
  ].filter(Boolean);
  const tablet = UNIV(it) && !isArt(it) && !/^(stk1|dp1|ftv1)$/.test(it.ch || '') ? (paperKind === 'color'
    ? tx('Prefer to color on a tablet? Import the PDF pages into Procreate, GoodNotes or another drawing app and color with a stylus.', '태블릿에서 색칠하고 싶다면 PDF 페이지를 프로크리에이트나 굿노트 같은 앱에 불러와 펜으로 칠하세요.', 'タブレットで塗りたい場合は、PDFのページをProcreateやGoodNotesなどのアプリに読み込んでペンで塗れます。')
    : tx('Prefer paperless? Open the PDF in GoodNotes, Notability, Noteshelf or Xodo and write on the pages with a stylus.', '종이 없이 쓰고 싶다면 굿노트, 노타빌리티, 노트쉘프, Xodo 같은 앱에서 PDF를 열고 펜으로 바로 쓰세요.', '紙を使わないなら、GoodNotes・Notability・Noteshelf・XodoなどでPDFを開き、ペンで直接書き込めます。')) : '';
  const terms = [
    UNIV(it) ? tx('License: personal, classroom and homeschool use. Do not resell, share or upload the files.', '이용 범위: 개인·교실·홈스쿨. 파일을 다시 팔거나 공유·업로드하면 안 돼요.', 'ご利用範囲：個人・教室・ホームスクール。ファイルの再販・共有・アップロードはできません。') : tx('License: personal use and small-shop projects. Do not resell, share or upload the files.', '이용 범위: 개인 용도와 소량 판매 굿즈 제작. 파일을 다시 팔거나 공유·업로드하면 안 돼요.', 'ご利用範囲：個人利用と小規模な物販制作。ファイルの再販・共有・アップロードはできません。'),
    tx('Designed by Arttrip Studio. Download again any time with the license key in your receipt email.', '아트트립 스튜디오가 만들었어요. 영수증 메일의 라이선스 키로 언제든 다시 받을 수 있어요.', 'Arttrip Studio制作。領収書メールのライセンスキーでいつでも再ダウンロードできます。'),
    tx('All sales are final, but a file that does not work is always fixed or replaced: hello@arttripstudio.com.', '환불은 되지 않지만, 문제가 있는 파일은 꼭 고쳐 드리거나 새로 보내 드려요: hello@arttripstudio.com', '返金はできませんが、不具合のあるファイルは必ず修正または交換します：hello@arttripstudio.com'),
  ];
  if (it.ch === 'ftv1') return ftvInfo(it, tx, dl, dl2, faq);
  if (it.one) return oneInfo(it, tx, dl, dl2);
  if (it.ch === 'res1') return resInfo(it, tx, dl, dl2);
  return { sizes, years, contents, tag, facts, chips, steps, who, faq, tips, tablet, terms };
}

// Resume template bundles (ch res1): editable Word files, not printables
function resInfo(it, tx, dl, dl2) {
  const sizes = Array.isArray(it.sz) && it.sz.length ? it.sz : ['Letter', 'A4'];
  const n = it.rn || 12;
  const contents = tx(`${n} designs × 4 documents, Word (.docx) + PDF guide`, `디자인 ${n}종 × 문서 4종, 워드(.docx) + PDF 안내서`, `デザイン${n}種 × 4書類、Word（.docx）＋PDFガイド`);
  const tag = tx('Resume templates you edit in Word, Google Docs or Pages', '워드·구글 문서·페이지스에서 바로 고쳐 쓰는 이력서 템플릿', 'Word・Googleドキュメント・Pagesで編集できる履歴書テンプレート');
  const facts = [
    [tx('Format', '형태', '形式'), tx('Digital download: ZIP of editable Word files (.docx) + PDF guide', '디지털 다운로드: 편집 가능한 워드 파일(.docx) ZIP + PDF 안내서', 'デジタルダウンロード：編集できるWordファイル（.docx）のZIP＋PDFガイド')],
    [tx('Contents', '구성', '内容'), tx(`${n} designs, each with a 1-page resume, 2-page resume, cover letter and references page`, `디자인 ${n}종, 각각 1쪽 이력서·2쪽 이력서·커버레터·추천인 페이지`, `デザイン${n}種、各1ページ履歴書・2ページ履歴書・カバーレター・リファレンス`)],
    [tx('Files', '파일 수', 'ファイル数'), tx(`${n * 8} .docx files (${n * 4} US Letter + ${n * 4} A4) + 12-page PDF guide`, `.docx ${n * 8}개 (US 레터 ${n * 4} + A4 ${n * 4}) + 12쪽 PDF 안내서`, `.docx ${n * 8}ファイル（USレター${n * 4}＋A4 ${n * 4}）＋12ページのPDFガイド`)],
    [tx('Language', '언어', '言語'), tx('Templates and example text are in English (US)', '템플릿과 예시 문구는 영어(미국식)예요', 'テンプレートと例文は英語（米国式）です')],
    [tx('Paper sizes', '용지 크기', '用紙サイズ'), sizes.join(' · ')],
    [tx('Works with', '사용 프로그램', '対応ソフト'), 'Microsoft Word · Google Docs · Apple Pages'],
    [tx('Delivery', '받는 방법', 'お届け'), tx('Instant: the download page opens after payment; nothing is shipped', '결제 후 바로 다운로드 (배송 없음)', 'お支払い後すぐダウンロード（配送なし）')],
    [tx('License', '이용 범위', 'ご利用範囲'), tx('For your own job search; the template files may not be resold or shared', '본인 구직용으로 사용, 템플릿 파일 재판매·공유 금지', 'ご自身の就職活動用。テンプレートファイルの再販・共有は不可')],
  ];
  const chips = [tx(`${n} designs`, `디자인 ${n}종`, `${n}デザイン`), tx(`${n * 8} Word files`, `워드 파일 ${n * 8}개`, `Wordファイル${n * 8}点`), sizes.join(' · '), tx('Instant download', '즉시 다운로드', 'すぐにダウンロード')];
  const steps = [dl, dl2, tx('On the download page, save the ZIP of Word templates and the PDF guide.', '다운로드 페이지에서 워드 템플릿 ZIP과 PDF 안내서를 저장하세요.', 'ダウンロードページでWordテンプレートのZIPとPDFガイドを保存します。'),
    tx('Unzip it, open a .docx file in Word, Google Docs (File > Open > Upload) or Pages, type over the example text and save it as a PDF.', '압축을 풀고 .docx 파일을 워드, 구글 문서(파일 > 열기 > 업로드), 페이지스에서 열어 예시 문구 위에 내 내용을 입력한 뒤 PDF로 저장하세요.', 'ZIPを解凍し、.docxファイルをWord、Googleドキュメント（ファイル > 開く > アップロード）、Pagesで開いて例文を書き換え、PDFで保存します。')];
  const W = (a, b) => ({ b: a, s: b });
  const who = [W(tx('Job seekers', '구직자', '求職中の方'), tx('A clean, ATS-friendly resume in an evening.', '저녁 한나절이면 깔끔한 ATS 친화 이력서 완성', 'ひと晩でATS対応のすっきりした履歴書に')),
    W(tx('Students & graduates', '학생·졸업 예정자', '学生・新卒'), tx('An education-first design and example text for a first job.', '학력이 먼저 오는 디자인과 첫 취업용 예시 문구', '学歴を先に置くデザインと初めての就職向け例文')),
    W(tx('Career changers', '직무 전환', 'キャリアチェンジ'), tx('Examples that show transferable skills clearly.', '옮겨 쓸 수 있는 역량을 잘 보여 주는 예시', '活かせるスキルを伝える例文'))];
  const faq = [
    [tx('Is this a physical product?', '실물 상품인가요?', '実物が届きますか？'), tx('No. You download a ZIP of Word files and a PDF guide; nothing is shipped.', '아니요. 워드 파일 ZIP과 PDF 안내서를 내려받는 디지털 상품이에요. 배송은 없어요.', 'いいえ。WordファイルのZIPとPDFガイドをダウンロードするデジタル商品です。配送はありません。')],
    [tx('How do I get the files?', '파일은 어떻게 받나요?', 'ファイルはどう受け取りますか？'), dl2],
    [tx('Do I need Microsoft Word?', '마이크로소프트 워드가 꼭 있어야 하나요?', 'Microsoft Wordは必要ですか？'), tx('No. The .docx files also open in free Google Docs (File > Open > Upload) and in Apple Pages on Mac, iPhone and iPad. The guide shows the steps for each.', '아니요. .docx 파일은 무료 구글 문서(파일 > 열기 > 업로드)와 맥·아이폰·아이패드의 페이지스에서도 열려요. 안내서에 각각의 방법이 있어요.', 'いいえ。.docxファイルは無料のGoogleドキュメント（ファイル > 開く > アップロード）や、Mac・iPhone・iPadのPagesでも開けます。手順はガイドにあります。')],
    [tx('What does ATS-friendly mean here?', 'ATS 친화적이라는 게 무슨 뜻인가요?', 'ATS対応とはどういう意味ですか？'), tx('All text is real, selectable text (no text boxes or images of text), contact details sit in the page body, not in a header, and sections use standard names and common fonts. Two designs use a simple two-column table and one puts the dates in a table column; the guide explains when to choose a single-column design. No template can guarantee how every employer’s system reads a file.', '모든 글자가 실제로 선택되는 텍스트이고(텍스트 상자·글자 이미지 없음), 연락처는 머리글이 아닌 본문에 있으며, 섹션 이름과 글꼴도 표준적인 것을 썼어요. 2개 디자인은 간단한 2단 표를, 1개 디자인은 날짜 칸에 표를 써서, 언제 1단 디자인을 고르면 좋은지 안내서에 적어 두었어요. 다만 모든 회사의 시스템에서 똑같이 읽힌다고 보장할 수 있는 템플릿은 없어요.', 'すべての文字は選択できる本物のテキストで（テキストボックスや文字画像なし）、連絡先はヘッダーではなく本文にあり、見出し名とフォントも一般的なものです。2つのデザインはシンプルな2段組の表を、1つのデザインは日付欄に表を使っているため、1段組を選ぶべき場面をガイドで説明しています。ただし、すべての企業のシステムでの読み取りを保証できるテンプレートはありません。')],
    [tx('Which paper size should I use?', '어떤 용지 크기를 써야 하나요?', 'どの用紙サイズを使えばいいですか？'), tx('US Letter for jobs in the United States and Canada, A4 for most other countries. Both versions are included.', '미국·캐나다 지원은 US 레터, 그 밖의 나라 대부분은 A4예요. 두 가지가 모두 들어 있어요.', '米国・カナダはUSレター、その他の多くの国はA4です。両方入っています。')],
    [tx('Is the example text in English?', '예시 문구는 영어인가요?', '例文は英語ですか？'), tx('Yes. Templates, headings and example text are in US English, with 12 realistic example roles and fictional names. Replace them with your own details.', '네. 템플릿·제목·예시 문구가 모두 미국식 영어이고, 가상의 이름으로 된 12가지 직무 예시가 들어 있어요. 내 정보로 바꿔 쓰면 돼요.', 'はい。テンプレート・見出し・例文はすべて米国式英語で、架空の名前による12職種の例文が入っています。ご自身の内容に書き換えてください。')],
    [tx('Can I get a refund?', '환불되나요?', '返金できますか？'), tx('Because the files are delivered instantly, all sales are final. If a file will not open or looks wrong, email hello@arttripstudio.com and we will fix it or send a replacement.', '파일이 바로 전달되는 디지털 상품이라 환불은 되지 않아요. 파일이 열리지 않거나 이상하면 hello@arttripstudio.com 으로 알려 주세요. 고쳐 드리거나 새 파일을 보내 드려요.', 'すぐにお届けするデジタル商品のため返金はできません。ファイルが開かない・表示がおかしい場合は hello@arttripstudio.com までご連絡ください。修正または差し替えいたします。')],
  ];
  return { sizes, years: false, contents, tag, facts, chips, steps, who, faq };
}

// Frame TV art sets (ch ftv1): screen files, not printables
function ftvInfo(it, tx, dl, dl2, faq0) {
  const n = (it.en.toc && /^(\d+)/.exec(it.en.toc[0]) || [])[1] || '';
  const sizes = ['3840 × 2160 px (16:9, 4K)'];
  const contents = tx(`${n} paintings (JPG) + PDF guide`, `그림 ${n}점(JPG) + PDF 안내서`, `絵${n}枚（JPG）＋PDFガイド`);
  const tag = tx('Vintage-style paintings for your Frame TV, ready in 4K', '프레임 TV에 거는 빈티지풍 그림, 4K 크기로 준비', 'フレームTVに飾るヴィンテージ風の絵、4Kサイズで用意');
  const facts = [
    [tx('Format', '형태', '形式'), tx('Digital download: ZIP of JPG images + PDF guide', '디지털 다운로드: JPG 그림 묶음(ZIP) + PDF 안내서', 'デジタルダウンロード：JPG画像のZIP＋PDFガイド')],
    [tx('Contents', '구성', '内容'), contents],
    [tx('Language', '언어', '言語'), tx('No text in the paintings; the guide is in English', '그림에는 글자가 없어요. 안내서는 영어예요', '絵に文字はありません。ガイドは英語です')],
    [tx('Image size', '이미지 크기', '画像サイズ'), sizes[0]],
    [tx('Works with', '사용', '対応'), tx('Samsung The Frame and other 16:9 TVs, digital frames, desktops', '삼성 더 프레임과 다른 16:9 TV, 디지털 액자, PC 배경화면', 'Samsung The Frame ほか16:9のTV、デジタルフォトフレーム、PC壁紙')],
    [tx('Delivery', '받는 방법', 'お届け'), tx('Instant: the download page opens after payment; nothing is shipped', '결제 후 바로 다운로드 (배송 없음)', 'お支払い後すぐダウンロード（配送なし）')],
    [tx('License', '이용 범위', 'ご利用範囲'), tx('Personal use on your own screens; the files may not be resold or shared', '내 화면에서 개인적으로 사용, 파일 재판매·공유 금지', 'ご自身の画面での個人利用。ファイルの再販・共有は不可')],
  ];
  const chips = [contents, '4K 3840 × 2160', tx('Instant download', '즉시 다운로드', 'すぐにダウンロード')];
  const steps = [dl, dl2, tx('Download the ZIP of paintings and the PDF guide on the download page.', '다운로드 페이지에서 그림 ZIP과 PDF 안내서를 받으세요.', 'ダウンロードページで絵のZIPとPDFガイドを保存します。'),
    tx('Add them to your TV with the SmartThings app (Art Mode > Add Your Photos) or a USB stick; the guide shows each step.', 'SmartThings 앱(Art Mode > Add Your Photos)이나 USB로 TV에 넣으세요. 안내서에 단계별로 있어요.', 'SmartThingsアプリ（Art Mode > Add Your Photos）またはUSBでTVに追加します。手順はガイドにあります。')];
  const W = (a, b) => ({ b: a, s: b });
  const who = [W(tx('Frame TV owners', '프레임 TV 사용자', 'フレームTVをお持ちの方'), tx('A matching set to rotate through the season.', '계절 내내 바꿔 걸 수 있는 한 세트', '季節を通して掛け替えられるセット')),
    W(tx('Home styling', '집 꾸미기', 'インテリア'), tx('Change the look of a room in a minute.', '1분 만에 방 분위기가 바뀌어요', '1分で部屋の雰囲気が変わります')),
    W(tx('Gift idea', '선물', 'ギフト'), tx('An instant present for anyone with an art TV.', '아트 TV가 있는 분께 바로 보내는 선물', 'アートTVを持つ方へのすぐ届く贈り物'))];
  const faq = [
    [tx('Is this a physical product?', '실물 상품인가요?', '実物が届きますか？'), tx('No. You download the JPG images and the PDF guide; nothing is shipped.', '아니요. JPG 그림과 PDF 안내서를 내려받는 디지털 상품이에요. 배송은 없어요.', 'いいえ。JPG画像とPDFガイドをダウンロードするデジタル商品です。配送はありません。')],
    [tx('How do I get the files?', '파일은 어떻게 받나요?', 'ファイルはどう受け取りますか？'), dl2],
    [tx('Will it fit my TV?', '제 TV에 맞나요?', '私のTVに合いますか？'), tx('Every image is 3840 × 2160 pixels (16:9), the native 4K size of The Frame and most TVs, so it fills the screen at any size from 32 to 85 inches.', '모든 그림이 3840 × 2160픽셀(16:9)이에요. 더 프레임과 대부분의 TV의 4K 원본 크기라 32~85인치 어느 크기든 화면을 꽉 채워요.', 'すべて3840 × 2160ピクセル（16:9）で、The Frameやほとんどのテレビの4Kネイティブサイズです。32〜85インチのどのサイズでも画面いっぱいに表示されます。')],
    [tx('Is it made by Samsung?', '삼성 제품인가요?', 'Samsungの製品ですか？'), tx('No. The paintings are made by Arttrip Studio. Samsung and The Frame are trademarks of Samsung Electronics; we are not affiliated with Samsung.', '아니요. 그림은 아트트립 스튜디오가 만들었어요. Samsung과 The Frame은 삼성전자의 상표이며, 저희는 삼성전자와 관련이 없어요.', 'いいえ。絵はArttrip Studioが制作しました。SamsungおよびThe FrameはSamsung Electronicsの商標で、当店はSamsungと提携していません。')],
    [tx('How were the paintings made?', '그림은 어떻게 만들었나요?', '絵はどのように作られましたか？'), tx('They are vintage-style oil paintings created by Arttrip Studio with AI image tools, then hand-picked and prepared at 3840 × 2160 (4K UHD). They are not scans of museum paintings.', '아트트립 스튜디오가 AI 이미지 도구로 만든 빈티지풍 유화 스타일 그림이에요. 한 점씩 골라 3840 × 2160(4K UHD)으로 준비했어요. 미술관 그림을 스캔한 것은 아니에요.', 'Arttrip StudioがAI画像ツールで制作したヴィンテージ風の油絵スタイルの作品で、1点ずつ選んで3840 × 2160（4K UHD）に仕上げました。美術館の絵画のスキャンではありません。')],
    [tx('What can I use it for?', '어디까지 쓸 수 있나요?', 'どこまで使えますか？'), tx('Display the paintings on your own screens and print them for your own walls. Please do not resell or share the files.', '내 화면에 띄우고 내 벽에 걸 용도로 인쇄할 수 있어요. 파일을 다시 팔거나 공유하는 것은 안 돼요.', 'ご自身の画面での表示と、ご自宅用の印刷に使えます。ファイルの再販・共有はご遠慮ください。')],
  ];
  return { sizes, years: false, contents, tag, facts, chips, steps, who, faq };
}

// ---------- single artwork print (one museum painting, 6 print ratios + original, built at full resolution in the browser) ----------
// delivered size: the browser caps the long side at 7,200 px (24 in at 300 dpi) and the area at 40 MP; pk.js uses the same rule
export const oneDims = (W, H) => { const s = Math.min(1, 7200 / Math.max(W, H), Math.sqrt(40e6 / (W * H))); return [Math.round(W * s), Math.round(H * s)]; };
export const ONE_RATIOS = [['2:3', '4×6 · 8×12 · 12×18 · 16×24 · 20×30 · 24×36 in'], ['3:4', '6×8 · 9×12 · 12×16 · 18×24 in'], ['4:5', '8×10 · 16×20 in'], ['5:7', '5×7 · 10×14 in'], ['ISO', 'A5 · A4 · A3 · A2 · A1'], ['11:14', '11×14 · 22×28 in']];
// frame sizes per ratio [inch label, cm label, long side in inches]; only sizes the file can print at >=150 dpi are listed
const ONE_SZ = { '2:3': [['4×6', '10×15', 6], ['8×12', '20×30', 12], ['12×18', '30×45', 18], ['16×24', '40×60', 24], ['20×30', '50×75', 30], ['24×36', '60×90', 36]], '3:4': [['6×8', '15×20', 8], ['9×12', '23×30', 12], ['12×16', '30×40', 16], ['18×24', '45×60', 24]], '4:5': [['8×10', '20×25', 10], ['16×20', '40×50', 20]], '5:7': [['5×7', '13×18', 7], ['10×14', '25×35', 14]], 'ISO': [['A5', 'A5', 8.3], ['A4', 'A4', 11.7], ['A3', 'A3', 16.5], ['A2', 'A2', 23.4], ['A1', 'A1', 33.1]], '11:14': [['11×14', '28×35', 14], ['22×28', '56×71', 28]] };
export const oneSizes = (r, L, cm) => { const l = ONE_SZ[r].filter((z) => z[2] <= L / 150); return l.map((z) => z[cm ? 1 : 0]).join(' · ') + (r === 'ISO' ? '' : cm ? 'cm' : ' in'); };
function oneInfo(it, tx, dl, dl2) {
  const w = it.w[0], [DW, DH] = oneDims(w.W, w.H), L = Math.max(DW, DH), px = `${DW.toLocaleString('en-US')} × ${DH.toLocaleString('en-US')} px`;
  const MU = w.mu || { en: 'National Gallery of Art, Washington', ko: '워싱턴 내셔널 갤러리', ja: 'ワシントン・ナショナル・ギャラリー' }, OA = w.mu ? tx('Open Content, CC0', '오픈 콘텐츠, CC0', 'オープンコンテンツ、CC0') : tx('Open Access', '오픈 액세스', 'オープンアクセス');
  const maxIn = Math.floor(L / 150), maxCm = Math.round(L / 150 * 2.54), in3 = Math.floor(L / 300), cm3 = Math.round(L / 300 * 2.54);
  const sizes = ONE_RATIOS.map((r) => r[0]).concat([tx('Original (uncropped)', '원본 비율(자르지 않음)', '元の比率（トリミングなし）')]);
  const contents = tx('7 high-resolution JPG files: 6 print ratios + the full uncropped painting', '고해상도 JPG 7개: 인쇄 비율 6가지 + 자르지 않은 원본', '高解像度JPG 7点：印刷比率6種＋トリミングなしの原画');
  const tag = tx('One masterpiece, every frame size, in high resolution', '명화 한 점을 모든 액자 크기로, 고해상도로', '名画1点をあらゆる額サイズで、高解像度で');
  const facts = [
    [tx('Format', '형태', '形式'), tx('Digital download: ZIP of JPG files (sRGB)', '디지털 다운로드: JPG 파일 묶음(ZIP, sRGB)', 'デジタルダウンロード：JPGファイルのZIP（sRGB）')],
    [tx('Contents', '구성', '内容'), contents],
    [tx('Image size', '이미지 크기', '画像サイズ'), (w.mu ? tx(`Up to ${px}, made from the museum’s open-content (CC0) image`, `최대 ${px} (미술관이 공개한 고해상도 이미지로 제작)`, `最大 ${px}（美術館が公開した高解像度画像から作成）`) : tx(`Up to ${px}, made from the museum’s full-resolution scan`, `최대 ${px} (미술관 원본 고해상도 스캔에서 제작)`, `最大 ${px}（美術館の高解像度スキャンから作成）`))],
    [tx('Print up to', '인쇄 가능 크기', '印刷できる大きさ'), tx(`${in3} in (${cm3} cm) on the long side at 300 dpi; about ${maxIn} in at 150 dpi`, `300dpi 기준 긴 변 ${cm3}cm, 150dpi 기준 약 ${maxCm}cm`, `300dpiで長辺${cm3}cm、150dpiで約${maxCm}cm`)],
    [tx('Ratios', '비율', '比率'), ONE_RATIOS.map((r) => r[0]).join(' · ') + tx(' + original', ' + 원본', ' ＋ 原画')],
    [tx('Artwork', '작품', '作品'), tx(`${w.a}, ${w.t} (${w.d})`, `${w.ak || w.a}, 「${w.tk || w.t}」 (${w.dk || w.d})`, `${w.aj || w.a}「${w.tj || w.t}」（${w.dj || w.d}）`)],
    [tx('Image source', '이미지 출처', '画像の出典'), tx(`${MU.en} — ${OA} (public domain)`, `${MU.ko} ${OA} (퍼블릭 도메인)`, `${MU.ja} ${OA}（パブリックドメイン）`)],
    [tx('Delivery', '받는 방법', 'お届け'), tx('Instant: the download page opens after payment; nothing is shipped', '결제 후 바로 다운로드 (배송 없음)', 'お支払い後すぐダウンロード（配送なし）')],
    [tx('License', '이용 범위', 'ご利用範囲'), tx('Print it for your home, office or as a gift; please do not resell the files', '집·사무실에 걸거나 선물용으로 인쇄하세요. 파일 재판매는 안 돼요', 'ご自宅・オフィス・贈り物用に印刷できます。ファイルの再販は不可')],
  ];
  const chips = [tx('7 JPG files', 'JPG 7개', 'JPG 7点'), tx('6 frame ratios', '액자 비율 6가지', '額の比率6種'), tx(`${in3} in at 300 dpi`, `300dpi ${cm3}cm`, `300dpiで${cm3}cm`), tx('Instant download', '즉시 다운로드', 'すぐにダウンロード')];
  const steps = [dl, dl2,
    tx('Press the button on the download page: the files are made from the museum’s high-resolution image in your browser and saved as one ZIP (a large painting takes about a minute).', '다운로드 페이지의 버튼을 누르면 미술관 고해상도 이미지에서 파일이 브라우저 안에서 바로 만들어져 ZIP 하나로 저장돼요(큰 그림은 1분쯤 걸려요).', 'ダウンロードページのボタンを押すと、美術館の高解像度画像からブラウザ内でファイルが作られ、ZIPひとつで保存されます（大きな絵は1分ほど）。'),
    tx('Pick the file that matches your frame, print at home or send it to a print shop (Walgreens, CVS, Costco, Staples, Shutterfly), then frame.', '액자 크기에 맞는 파일을 골라 집에서 인쇄하거나 사진 인화점·인쇄소에 맡긴 뒤 액자에 넣으세요.', '額に合うファイルを選び、ご家庭で印刷するか写真店・印刷店に依頼して額に入れます。')];
  const W = (a, b) => ({ b: a, s: b });
  const who = [W(tx('Gallery walls', '갤러리 월', 'ギャラリーウォール'), tx('One famous painting in exactly the size your frame needs.', '내 액자에 딱 맞는 크기로 명화 한 점', '手持ちの額にぴったりの名画を1点')),
    W(tx('Art lovers & students', '미술 애호가·학생', '美術好き・学生'), tx('A sharp, museum-quality copy to study up close.', '가까이서 보며 공부할 수 있는 선명한 미술관 화질', '近くで鑑賞できる美術館品質の鮮明さ')),
    W(tx('Last-minute gifts', '급할 때 선물', '急ぎの贈り物'), tx('Print and frame it today; no shipping wait.', '배송 기다릴 필요 없이 오늘 인쇄해 액자에', '配送待ちなしで今日印刷して額に'))];
  const faq = [
    [tx('Is this a physical print?', '실물 포스터인가요?', '実物のポスターですか？'), tx('No. You download JPG files and print them yourself or at a print shop; nothing is shipped.', '아니요. JPG 파일을 내려받아 직접 또는 인쇄소에서 인쇄하는 디지털 상품이에요. 배송은 없어요.', 'いいえ。JPGファイルをダウンロードしてご自身か印刷店で印刷するデジタル商品です。配送はありません。')],
    [tx('Which file fits my frame?', '제 액자에는 어떤 파일이 맞나요?', 'どのファイルが額に合いますか？'), tx(ONE_RATIOS.map(([r]) => `${r}: ${oneSizes(r, L, false)}`).join('; ') + '. The original file keeps the whole painting with nothing cut off.', ONE_RATIOS.map(([r]) => `${r}: ${oneSizes(r, L, true)}`).join(' / ') + '. 원본 파일은 그림을 하나도 자르지 않은 전체 모습이에요.', ONE_RATIOS.map(([r]) => `${r}：${oneSizes(r, L, true)}`).join('／') + '。原画ファイルは絵を一切切らない全体です。')],
    [tx('Will part of the painting be cut off?', '그림이 잘리나요?', '絵が切れますか？'), tx('Each ratio file is trimmed evenly from the centre, so a little of the edge is lost when the ratio differs from the painting. If you want every corner, print the original file and add a mat or white border.', '비율 파일은 가운데를 기준으로 고르게 잘라서, 그림과 비율이 다르면 가장자리가 조금 잘려요. 전부 보이게 하려면 원본 파일을 인쇄하고 매트나 흰 여백을 두세요.', '比率ファイルは中央から均等にトリミングするため、絵と比率が違うと端が少し切れます。全体を残したい場合は原画ファイルを印刷し、マットや白い余白を付けてください。')],
    [tx('How large can I print it?', '얼마나 크게 인쇄할 수 있나요?', 'どこまで大きく印刷できますか？'), tx(`The largest file is ${px}, made from the museum’s full-resolution scan: ${in3} in on the long side at 300 dpi for close viewing, and about ${maxIn} in at 150 dpi for a poster seen from across the room.`, `가장 큰 파일이 ${px}이고 미술관 원본 고해상도 스캔으로 만들었어요. 가까이서 보는 300dpi 기준 긴 변 ${cm3}cm, 멀리서 보는 포스터용 150dpi 기준 약 ${maxCm}cm까지 선명해요.`, `最大のファイルは${px}で、美術館の高解像度スキャンから作っています。近くで見る300dpiで長辺${cm3}cm、離れて見るポスター向けの150dpiで約${maxCm}cmまで鮮明です。`)],
    [tx('Is the painting in the public domain?', '저작권이 없는 그림인가요?', 'パブリックドメインの絵ですか？'), tx(`Yes. The painting is in the public domain and the ${MU.en} shares its photograph as ${OA}. What you buy is our print-ready preparation: a high-resolution image prepared from the museum’s photograph and cut into six standard frame ratios, with this printing guide.`, `네. 그림은 퍼블릭 도메인이고, 사진은 ${MU.ko}에서 ${OA}로 공개하고 있어요. 이 상품은 미술관 사진으로 고해상도 이미지를 만들어 액자 비율 6가지로 잘라 바로 인쇄할 수 있게 준비해 드리는 거예요.`, `はい。絵はパブリックドメインで、${MU.ja}が写真を${OA}で公開しています。本商品は、美術館の写真から高解像度画像を用意し、6種の額比率にトリミングしてすぐ印刷できる形に整えたものです。`)],
    [tx('Does it work on my phone?', '휴대폰에서도 받을 수 있나요?', 'スマートフォンでも受け取れますか？'), tx('Yes, but phones limit picture size, so a phone saves a smaller version (about 4,000 px). For the largest files, open the download page on a computer with the license key from your receipt.', '네. 다만 휴대폰은 처리할 수 있는 그림 크기가 작아서 약 4,000픽셀 버전으로 저장돼요. 가장 큰 해상도 파일은 영수증 메일의 라이선스 키로 컴퓨터에서 받아 주세요.', 'はい。ただしスマートフォンは扱える画像サイズが小さいため、約4,000pxの版で保存されます。最大サイズのファイルは領収書メールのキーでパソコンから受け取ってください。')],
    [tx('Can I get a refund?', '환불되나요?', '返金できますか？'), tx('Because the files are delivered instantly, all sales are final. If a file will not open or prints wrong, write to hello@arttripstudio.com and we will fix it.', '즉시 전달되는 파일이라 환불은 되지 않아요. 파일이 열리지 않거나 잘못 인쇄되면 hello@arttripstudio.com 으로 알려 주세요. 꼭 고쳐 드려요.', 'すぐにお届けするファイルのため返金はできません。開けない・正しく印刷できない場合は hello@arttripstudio.com までご連絡ください。必ず対応します。')],
  ];
  const tips = [
    tx('Paper: matte photo paper or heavy matte poster paper gives the richest colours; glossy paper adds glare under frame glass.', '용지: 무광 사진용지나 두꺼운 무광 포스터지가 색이 가장 좋아요. 유광지는 액자 유리 아래에서 빛 반사가 생겨요.', '用紙：マットフォト紙や厚手のマットポスター紙が最も発色が良く、光沢紙は額のガラス越しに反射が出ます。'),
    tx('At a print shop, choose the file whose ratio matches the print size so the shop does not crop it again.', '인쇄소에 맡길 때는 인쇄 크기와 비율이 같은 파일을 고르세요. 그래야 다시 잘리지 않아요.', '印刷店では、印刷サイズと同じ比率のファイルを選ぶと再トリミングされません。'),
    tx('Turn off “fit to page” and borderless scaling at home if you want the exact frame size.', '집에서 정확한 액자 크기로 뽑으려면 “용지에 맞춤”과 테두리 없음 확대를 끄세요.', 'ご家庭で正確なサイズにするには「用紙に合わせる」とフチなし拡大をオフにします。'),
    tx('Colours on paper can look slightly different from your screen, depending on the printer and paper.', '프린터와 용지에 따라 종이에 인쇄된 색이 화면과 조금 다를 수 있어요.', 'プリンタや用紙により、印刷の色が画面と少し異なる場合があります。'),
  ];
  const terms = [tx('Download again any time with the license key in your receipt email.', '영수증 메일의 라이선스 키로 언제든 다시 받을 수 있어요.', '領収書メールのライセンスキーでいつでも再ダウンロードできます。'),
    tx(`Image courtesy ${MU.en} (${OA}). Arttrip Studio is not affiliated with the museum.`, `이미지 제공: ${MU.ko}, ${OA}. 아트트립 스튜디오는 미술관과 관련이 없어요.`, `画像提供：${MU.ja}、${OA}。Arttrip Studioは美術館とは無関係です。`)];
  return { sizes, years: false, contents, tag, facts, chips, steps, who, faq, tips, tablet: '', terms };
}

// preview images that are safe to show on the page (never the full-resolution sellable files)
function previews(it) {
  const out = [], seen = new Set(), add = (u, t) => { if (!u || seen.has(u)) return; seen.add(u); out.push({ u: pi(u), t: t || '' }); };
  const mockKind = !it.one && ['cal', 'planner', 'prints', 'cards', 'budget'].includes(it.k);
  if (it.k === 'pbn') { add(it.v, ''); (it.w || []).forEach((w) => add(w.v, w.t)); return out; }
  if (it.k === 'kids' || it.k === 'color') {
    add(it.v, ''); (it.vs || []).forEach((u) => add(u, ''));
    (it.w || []).forEach((w, i) => add(w.v || (it.ch === 'kids2act' ? `/k2p/${it.s}/${String(i + 1).padStart(2, '0')}.jpg` : ''), w.t));
    return out;
  }
  if (it.k === 'wb' || it.one) { add(it.v, ''); (it.vs || []).forEach((u) => add(u, '')); return out; }
  if (it.k === 'puz') { add(it.v || '/pk/svg/' + it.s + '.svg', ''); return out; }
  if (!mockKind) add(it.v, '');
  (it.w || []).forEach((w) => add(w.v || w.u, w.t + (w.d ? ', ' + w.d : '')));
  if (!(it.w || []).length) { add(it.v, ''); (it.vs || []).forEach((u) => add(u, '')); }
  return out;
}

async function moreProducts(env, it, lang) {
  const all = (await pkIndex(env)).filter((x) => !x.h && x.s !== it.s && langFit(x, lang) && (x.k !== 'wb' || UNIV(x) || (lang === 'ko') === /-ko$/.test(x.s)));
  const out = [], seen = new Set(), put = (x) => { if (x && !seen.has(x.s) && out.length < 12) { seen.add(x.s); out.push(x); } };
  all.filter((x) => x.f === it.f).slice(0, 6).forEach(put);
  all.filter((x) => x.k === it.k).slice(0, 12).forEach((x) => out.length < 8 && put(x));
  let h = 0; for (const ch of it.s) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  const kinds = KIND_ORDER.filter((k) => k !== it.k);
  for (let r = 0; out.length < 12 && r < 6; r++) for (const k of kinds) { const l = all.filter((x) => x.k === k); if (l.length) put(l[(h + r * 7) % l.length]); if (out.length >= 12) break; }
  return out;
}

export async function pkPage(lang, env, slug, h) {
  const { layout, html, esc, L, T } = h; const ko = lang === 'ko', ja = lang === 'ja', t = T[lang], tx = (e, k, j) => (ko ? k : ja ? j : e);
  const it = await pkItem(env, slug); if (!it) return pkRedir(env, slug, lang);
  const c = copy(it, lang), k = kindOf(it), P = pdInfo(it, lang, c);
  const RV = await getReviews(env, it.s);
  const X = it.x && Array.isArray(it.x[lang]) && it.x[lang].filter((p) => typeof p === 'string' && p.trim()).length ? it.x[lang].filter((p) => typeof p === 'string' && p.trim()) : null;
  const about = X || c.body;
  const pick = (o) => (o && (o[lang] || (lang !== 'ko' && o.en))) || null; // ko never falls back to English copy
  const XQ = (pick(it.xq) || []).filter((q) => Array.isArray(q) && q[0] && q[1]);
  const XD = typeof pick(it.xd) === 'string' ? pick(it.xd) : '';
  const XT = typeof pick(it.xt) === 'string' ? pick(it.xt) : '';
  const VA = pick(it.va) || [];
  const sum = (c.short && c.short !== c.body[0] ? c.short : (X ? (X.find((x) => !/^## /.test(x)) || c.body[0]) : c.body[0]));
  const sumShort = sum.length > 260 ? sum.slice(0, sum.lastIndexOf(' ', 250) > 120 ? sum.lastIndexOf(' ', 250) : 250) + '…' : sum;
  const mockKind = !it.one && ['cal', 'planner', 'prints', 'cards', 'budget'].includes(it.k);
  const pv = previews(it);
  // gallery slides: [mainHtml, thumbHtml, caption]
  const sl = [];
  if (it.gv && it.k !== 'wb') sl.push([`<img src="${pi(it.gv)}" alt="${esc(c.name)}">`, `<img src="${pi(it.gv)}" alt="" loading="lazy">`, tx('Product preview', '상품 미리보기', '商品イメージ')]);
  if (mockKind) sl.push([mock(it, lang), pv[0] ? `<img src="${pv[0].u}" alt="" loading="lazy">` : `<span class="ti">${esc(k[lang])}</span>`, tx('Product preview', '상품 미리보기', '商品イメージ')]);
  const nImg = it.k === 'pbn' ? 2 : mockKind ? 3 : 4;
  pv.slice(0, nImg).forEach((p, i) => sl.push([`<img src="${p.u}" alt="${esc(p.t || c.name)}"${sl.length ? ' loading="lazy"' : ''}>`, `<img src="${p.u}" alt="" loading="lazy">`, p.t]));
  if (it.k === 'pbn' && Array.isArray(it.key) && it.key.length) {
    const cols = it.key.length > 30 ? 8 : it.key.length > 20 ? 6 : 5;
    const sw = (big) => `<div class="pal" style="--c:${big ? cols : 4}">${it.key.slice(0, big ? 48 : 16).map((q, i) => { const rgb = String(q[2] || '200,200,200'), lum = rgb.split(',').reduce((a, v, j) => a + (+v) * [0.3, 0.59, 0.11][j], 0); return `<i style="background:rgb(${esc(rgb)});color:${lum > 140 ? '#222' : '#fff'}">${i + 1}</i>`; }).join('')}</div>`;
    sl.push([sw(true), sw(false), tx(`Colour key: ${it.key.length} colours`, `색 번호표: ${it.key.length}색`, `色番号表：${it.key.length}色`)]);
  }
  if (!it.one && P.sizes.length > 1 && sl.length < 5) sl.push([`<div class="szs">${sizeSvg(P.sizes)}<p>${esc(it.ch === 'res1' ? tx('Paper sizes included (Word files)', '포함된 용지 크기 (워드 파일)', '収録の用紙サイズ（Wordファイル）') : tx('Print sizes included', '받을 수 있는 인쇄 크기', '印刷できるサイズ'))}: ${P.sizes.join(' · ')}</p></div>`, `<span class="ti">📄<br>${esc(tx(`${P.sizes.length} sizes`, `${P.sizes.length}가지 크기`, `${P.sizes.length}サイズ`))}</span>`, tx('Paper sizes', '용지 크기', '用紙サイズ')]);
  const gallery = `<div class="pdg"><div class="pdm">${sl.map((s, i) => `<div class="sl${i ? '' : ' on'}">${s[0]}${s[2] ? `<span class="cap">${esc(s[2])}</span>` : ''}</div>`).join('')}</div>${sl.length > 1 ? `<div class="pdt" role="tablist" aria-label="${esc(tx('Product images', '상품 이미지', '商品画像'))}">${sl.map((s, i) => `<button type="button" aria-current="${i ? 'false' : 'true'}" aria-label="${esc(s[2] || tx('Image', '이미지', '画像') + ' ' + (i + 1))}">${s[1]}</button>`).join('')}</div>` : ''}</div>`;

  const CARTOK = (!it.c && tierFor(env, it) && env.POLAR_CART_PID);
  const btn = (it.c || tierFor(env, it)) ? `<a class="paybtn gl" href="${it.c ? '/buy/' + esc(it.s) : L(lang, '/checkout') + '?s=' + esc(it.s)}" rel="nofollow noopener"><b>${ko ? '해외결제' : t.buy}</b><span>${ko ? '카드 · Apple Pay · Google Pay' : ja ? 'カード · Apple Pay · Google Pay（米ドル）' : 'Card · Apple Pay · Google Pay'}</span></a>` : `<span class="paybtn off"><b>${t.buy}</b><span>${t.soon}</span></span>`;
  // Free sample (2026-12-12): kids coloring books give away page 1 only, built as a one-page PDF in the browser.
  const F0 = it.k === 'kids' && !it.one && Array.isArray(it.w) && it.w.length > 3 && it.w[0] && it.w[0].f && it.w[0].u ? it.w[0] : null;
  const freeBox = F0 ? `<div id="free" style="margin:14px 0 4px;padding:12px 14px;border:2px dashed #3182f6;border-radius:12px;background:#f3f7ff;display:flex;gap:12px;align-items:center;scroll-margin-top:120px"><img src="${piP(F0.u)}" alt="${esc(F0.t)}" loading="lazy" style="width:64px;height:64px;object-fit:cover;border-radius:8px;background:#fff;border:1px solid #d5ddf0;flex:none"><div style="min-width:0"><b style="display:block">${esc(tx('Free sample page', '무료 맛보기 1장', '無料サンプル1ページ'))}: ${esc(F0.t)}</b><span class="small" style="display:block;margin:2px 0 8px">${esc(tx(`Try 1 of the ${it.w.length} pages before you buy · PDF, no sign-up`, `${it.w.length}장 중 1장을 먼저 받아 보세요 · PDF, 가입 없이`, `${it.w.length}ページのうち1ページをお試し・PDF、登録不要`))}</span><button type="button" class="pill ghost" id="freebtn" style="padding:8px 14px">${esc(tx('⬇ Download free page', '⬇ 무료 1장 받기', '⬇ 無料で1ページ受け取る'))}</button> <span class="small" id="freest"></span></div></div><script>(function(){var b=document.getElementById('freebtn'),st=document.getElementById('freest'),D=${JSON.stringify({ u: piP(F0.u), t: F0.t, f: F0.f, n: c.name, s: it.s, N: it.w.length }).replace(/</g, '\\u003c')},SZ=${JSON.stringify(lang === 'en' ? [215.9, 279.4] : [210, 297])};function js(){return window.jspdf?Promise.resolve():new Promise(function(r,j){var e=document.createElement('script');e.src='/editor/jspdf.umd.min.js';e.onload=r;e.onerror=j;document.head.appendChild(e);});}function im(){return new Promise(function(r,j){var i=new Image();i.onload=function(){r(i)};i.onerror=j;i.src=D.u;});}b.addEventListener('click',function(){b.disabled=true;st.textContent='…';Promise.all([js(),im()]).then(function(a){var i=a[1],W=SZ[0],H=SZ[1],M=12,p=new window.jspdf.jsPDF({unit:'mm',format:[W,H]});var c=document.createElement('canvas'),k=Math.min(1,2000/Math.max(i.naturalWidth,i.naturalHeight));c.width=Math.round(i.naturalWidth*k);c.height=Math.round(i.naturalHeight*k);var x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(i,0,0,c.width,c.height);var bw=W-2*M,bh=H-2*M-40,r=Math.min(bw/c.width,bh/c.height),w=c.width*r,h=c.height*r;p.setFont('helvetica','bold');p.setFontSize(18);p.text(D.t,W/2,M+6,{align:'center'});p.addImage(c.toDataURL('image/jpeg',0.9),'JPEG',(W-w)/2,M+11+(bh-h)/2,w,h);p.setFont('helvetica','normal');p.setFontSize(11);p.setTextColor(90);p.text(p.splitTextToSize('Fun fact: '+D.f,W-2*M),W/2,H-M-20,{align:'center'});p.setFontSize(9);p.setTextColor(120);p.text('Free sample from \u201c'+D.n.slice(0,70)+'\u201d \u2014 all '+D.N+' pages: arttripstudio.com/shop/c/'+D.s,W/2,H-M,{align:'center',maxWidth:W-2*M});p.save(D.s+'-free-page.pdf');st.textContent='\u2713';b.disabled=false;}).catch(function(){st.textContent='Please try again.';b.disabled=false;});});})();</script>` : '';
  const box = `<div class="pbx"><span class="lbl">${t.instant} · ${esc(k[lang])}</span><h1>${esc(c.name)}</h1>${starsInline(RV, lang)}<p class="sum">${esc(sumShort)}</p>
${saleLive() ? salePriceHtml(lang, it.s, it.p) + saleNote(lang, it.s) : `<div class="price">$${it.p}</div>`}<p class="vat">${esc(tx('Price in US dollars · digital download', '미국 달러 가격 · 디지털 다운로드', '米ドル価格・デジタルダウンロード'))}</p>${contentLang(it, tx) ? `<p class="vat clang">🔤 ${esc(contentLang(it, tx))}</p>` : ''}<div class="paybtns">${btn}${CARTOK ? `<button type="button" class="addcart" data-cart='${esc(JSON.stringify({ s: it.s, n: c.name, p: it.p, i: pi(it.v || (it.w && it.w[0] && (it.w[0].v || it.w[0].u)) || ''), h: L(lang, '/shop/c/' + it.s) }))}'>${esc(tx('Add to cart', '장바구니 담기', 'カートに入れる'))}</button>` : ''}</div><p class="small">✓ ${t.guest}</p><p class="small"><a href="${L(lang, '/dl/' + it.s)}">${ko ? '이미 구매했거나 구독 회원이에요 → 바로 받기' : ja ? '購入済み・会員の方 → ダウンロード' : 'Already bought or a member? Download here →'}</a></p>${freeBox}
<table class="kf">${P.facts.map(([a, b]) => `<tr><th>${esc(a)}</th><td>${esc(b)}${a === tx('License', '이용 범위', 'ご利用範囲') ? ` <a href="${L(lang, '/license')}" style="text-decoration:underline">${esc(tx('Details', '자세히', '詳細'))}</a>` : ''}</td></tr>`).join('')}</table></div>`;

  // ----- long detail section -----
  const big = (it.k === 'pbn' ? pv.slice(0, 2) : it.k === 'puz' ? pv.slice(0, 1) : mockKind ? pv.slice(0, 3) : pv.slice(1, 4).length ? pv.slice(1, 4) : pv.slice(0, 1));
  const bigHtml = big.length ? `<section id="pd-look"><h3>${esc(tx('A closer look', '자세히 보기', '詳しく見る'))}</h3><div class="bigp">${big.map((p) => `<figure><img src="${p.u}" alt="${esc(p.t || c.name)}" loading="lazy">${p.t ? `<figcaption>${esc(p.t)}</figcaption>` : ''}</figure>`).join('')}</div></section>` : '';
  let inside = '';
  if (it.one) {
    const w = it.w[0], land = w.W > w.H, src = pi(w.v || it.v), RT = { '2:3': [2, 3], '3:4': [3, 4], '4:5': [4, 5], '5:7': [5, 7], 'ISO': [1, 1.4142], '11:14': [11, 14] };
    const tile = (lab, r, sub) => { const a = r ? (land ? `${r[1]}/${r[0]}` : `${r[0]}/${r[1]}`) : `${w.W}/${w.H}`; return `<figure style="margin:0;text-align:center"><div style="aspect-ratio:${a};overflow:hidden;border:1px solid #d9dcf0;border-radius:4px;background:#eef0fb;box-shadow:0 2px 6px rgba(40,40,90,.12)"><img src="${src}" alt="${esc((lang === 'ko' ? (w.tk || w.t) : lang === 'ja' ? (w.tj || w.t) : w.t) + ' — ' + lab)}" loading="lazy" style="width:100%;height:100%;object-fit:cover;object-position:${Math.round((w.fx == null ? 0.5 : w.fx) * 100)}% ${Math.round((w.fy == null ? 0.5 : w.fy) * 100)}%;display:block"></div><figcaption style="font-size:.85em;margin-top:6px"><b>${esc(lab)}</b><br><span style="color:#667">${esc(sub)}</span></figcaption></figure>`; };
    const Lm = Math.max(...oneDims(w.W, w.H));
    inside = `<div class="stgrid" style="grid-template-columns:repeat(auto-fill,minmax(130px,1fr));align-items:end">${ONE_RATIOS.map(([lab]) => tile(lab, RT[lab], oneSizes(lab, Lm, lang !== 'en'))).join('')}${tile(tx('Original', '원본', '原画'), null, tx('whole painting, uncropped', '자르지 않은 전체 그림', 'トリミングなしの全体'))}</div><p class="small" style="text-align:center;margin-top:10px">${esc(tx(`7 JPG files in one ZIP · up to ${oneDims(w.W, w.H).map((v) => v.toLocaleString('en-US')).join(' × ')} px`, `JPG 7개를 ZIP 하나로 · 최대 ${oneDims(w.W, w.H).map((v) => v.toLocaleString('en-US')).join(' × ')}픽셀`, `JPG 7点をZIPひとつに・最大 ${oneDims(w.W, w.H).map((v) => v.toLocaleString('en-US')).join(' × ')} px`))}</p>`;
  } else if (it.k === 'wb') {
    const toc = (it[lang] || it.en).toc;
    inside = `${(it.vs || []).length ? `<div class="stgrid">${it.vs.map((u, i) => `<img src="${pi(u)}" alt="${esc(VA[i] || c.name + ' ' + (i + 1))}" loading="lazy" style="width:100%;border:1px solid #e1e4f0;border-radius:6px;background:#fff">`).join('')}</div>` : ''}${Array.isArray(toc) ? `<ul class="who" style="margin-top:16px">${toc.map((x) => `<li><span style="color:var(--ink)">${esc(x)}</span></li>`).join('')}</ul>` : ''}`;
  } else if (it.k === 'pbn') {
    inside = `<p style="text-align:center;margin:0 0 6px">${esc(tx('Page 1: the numbered outline only. Page 2: the finished picture and the colour key.', '1장: 번호만 있는 도안 · 2장: 완성 그림과 색 번호표', '1枚目：番号入りの図案のみ　2枚目：完成見本と色番号表'))}</p>`;
  } else if (it.k === 'puz') {
    const z = it.pz || {};
    inside = `<ul class="who">${[[tx('Puzzles', '퍼즐 수', '問題数'), String(z.n || '')], [tx('Level', '난이도', '難易度'), { easy: tx('Easy', '쉬움', 'やさしい'), medium: tx('Medium', '보통', 'ふつう'), hard: tx('Hard', '어려움', 'むずかしい') }[z.level] || ''], [tx('Layout', '구성', 'レイアウト'), tx('One puzzle per page, answers at the back', '한 쪽에 한 문제, 정답은 맨 뒤', '1ページ1問、解答は巻末')]].filter((x) => x[1]).map(([a, b]) => `<li><b>${esc(a)}</b><span>${esc(b)}</span></li>`).join('')}</ul>`;
  } else if ((it.w || []).length) {
    inside = `<div class="stgrid">${it.w.map((w, i) => { const u = mockKind ? (w.v || w.u) : (w.v || (it.ch === 'kids2act' ? `/k2p/${it.s}/${String(i + 1).padStart(2, '0')}.jpg` : '')); return u ? `<figure style="margin:0"><img src="${pi(u)}" alt="${esc(w.t)}" loading="lazy" style="width:100%;aspect-ratio:1;object-fit:cover;border-radius:10px;background:#eee"><figcaption class="small" style="margin-top:6px;overflow-wrap:anywhere">${esc(w.t)}${w.d ? ', ' + esc(w.d) : ''}${w.a ? `<br><span style="opacity:.7">${esc(w.a)}</span>` : ''}</figcaption></figure>` : `<figure style="margin:0"><figcaption class="small" style="overflow-wrap:anywhere">${esc(w.t)}</figcaption></figure>`; }).join('')}</div>`;
  }
  const insideTitle = it.one ? tx('The 7 files you get', '받는 파일 7개', '受け取る7つのファイル') : it.k === 'wb' ? tx('A look inside', '안쪽 페이지 미리보기', '中のページ') : it.k === 'pbn' ? tx('What you get', '구성', '内容') : it.k === 'puz' ? tx('What is inside', '구성', '内容') : it.k === 'kids' || it.k === 'color' ? tx(`All ${it.w.length} pages`, `들어 있는 ${it.w.length}쪽`, `収録 ${it.w.length}ページ`) : tx(`The ${(it.w || []).length} works inside`, `들어 있는 그림 ${(it.w || []).length}점`, `収録作品 ${(it.w || []).length}点`);
  const pbnHow = it.k === 'pbn' ? `<h3 style="margin-top:34px">${ko ? '도안을 옮기는 방법' : ja ? '図案の写し方' : 'How to get the outline onto your surface'}</h3><ol class="stp">${(ko ? ['<b>아크릴 전용지에 바로 인쇄 (가장 쉬워요):</b> 200g 이상 아크릴화 전용지나 두꺼운 종이에 1쪽 도안을 100%(실제 크기)로 인쇄하고, 그 위에 바로 칠하세요. 옮겨 그릴 필요가 없어요.', '<b>캔버스에 그리려면, 뒷면 연필 칠하기:</b> 인쇄한 도안 뒷면을 4B~6B 연필이나 흑연 막대로 빈틈없이 칠해요. 칠한 면이 캔버스에 닿게 대고 테이프로 고정한 뒤, 앞면의 선을 볼펜으로 꾹꾹 따라 그리면 먹지처럼 선이 옮겨져요. 번호는 도안을 옆에 두고 보면서 연필로 작게 적어 주세요. 짙은 색 캔버스라면 연필 대신 흰 파스텔이나 분필로 칠하세요.'] : ja ? ['<b>アクリル用紙に直接印刷（いちばん簡単）:</b> 200g以上のアクリル画用紙や厚手の紙に1ページ目を100%（実寸）で印刷し、そのまま塗ってください。', '<b>キャンバスに描く場合は裏面を鉛筆で塗る方法:</b> 印刷した図案の裏を4B〜6Bの鉛筆で塗りつぶし、その面をキャンバスに当ててテープで留め、表の線をボールペンでなぞると線が写ります。番号は図案を見ながら鉛筆で小さく書き込んでください。暗い色のキャンバスには白いパステルやチョークを使います。'] : ['<b>Print straight onto acrylic paper (easiest):</b> print page 1 at 100% / actual size on 200 g/m² or heavier acrylic or drawing paper and paint right on it. No tracing needed.', '<b>For canvas, shade the back with pencil:</b> cover the back of the printed outline with a 4B–6B pencil or graphite stick, tape it shaded-side down on the canvas and go over every line with a ballpoint pen; the graphite transfers like carbon paper. Copy the numbers in small pencil while looking at the print. On a dark canvas use white pastel or chalk instead of pencil.']).map((x) => `<li>${x}</li>`).join('')}</ol>` : '';
  const pbnKey = it.k === 'pbn' && it.key ? `<h3 style="margin-top:34px">${ko ? `색 번호표 (${it.key.length}색) — 회사별 가장 비슷한 물감 이름·번호` : ja ? `色番号表（${it.key.length}色）— メーカー別の絵の具名` : `Colour key (${it.key.length} colours) — closest tube name and number by brand`}</h3><p style="text-align:center"><button class="pill ghost" type="button" onclick="var w=window.open('','_blank');w.document.write('<html><head><meta charset=utf-8><title>'+document.title+'</title><style>body{font:13px system-ui,sans-serif;margin:24px}table{width:100%;border-collapse:collapse}td,th{padding:5px;border-bottom:1px solid #ddd;text-align:left}span{display:inline-block;width:34px;height:20px;border-radius:4px;-webkit-print-color-adjust:exact;print-color-adjust:exact}</style></head><body><h2>'+document.querySelector('h1').innerText+'</h2>'+document.getElementById('ckey').innerHTML+'</body></html>');w.document.close();w.focus();setTimeout(function(){w.print()},300)">${ko ? '🖨 색 번호표 인쇄하기' : ja ? '🖨 色番号表を印刷' : '🖨 Print the colour key'}</button></p><div id="ckey" style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:14px;min-width:520px;background:#fff"><thead><tr style="text-align:left;border-bottom:2px solid #ddd"><th style="padding:6px">No.</th><th></th><th style="padding:6px">Liquitex BASICS</th><th style="padding:6px">Winsor &amp; Newton Galeria</th></tr></thead><tbody>${it.key.map((q, i) => `<tr style="border-bottom:1px solid #eee"><td style="padding:6px;font-weight:700">${i + 1}</td><td style="padding:6px"><span style="display:inline-block;width:34px;height:20px;border-radius:4px;background:rgb(${esc(q[2])})"></span></td><td style="padding:6px">${q[3] ? `<b>${esc(q[3])}</b><br><span class="small">${ko ? '섞기: ' : ja ? '混色: ' : 'Mix: '}${esc(ko ? q[0].replace(/White$/, '흰색') : ja ? q[0].replace(/White$/, '白') : q[0])}</span>` : esc(q[0])}</td><td style="padding:6px">${q[4] ? `<b>${esc(q[4])}</b><br><span class="small">${ko ? '섞기: ' : ja ? '混色: ' : 'Mix: '}${esc(ko ? q[1].replace(/White$/, '흰색') : ja ? q[1].replace(/White$/, '白') : q[1])}</span>` : esc(q[1])}</td></tr>`).join('')}</tbody></table></div><p class="small" style="margin-top:8px">${ko ? '굵은 글씨는 가장 비슷한 물감의 튜브 이름과 번호예요. 더 비슷하게 칠하려면 \'섞기\'의 번호 물감을 섞으세요. 흰색은 Titanium White예요.' : ja ? '太字はいちばん近い絵の具のチューブ名と番号です。より近づけたいときは「混色」の番号の絵の具を混ぜてください。白はTitanium Whiteです。' : 'Bold = the closest tube by name and number. For a closer match, mix the numbered colours under Mix. White = Titanium White.'}</p>` : '';

  const more = await moreProducts(env, it, lang);
  const FAQ = XQ.concat(P.faq.filter(([q]) => !XQ.some((x) => x[0] === q)));
  const tabs = [['pd-about', tx('Details', '상품 설명', '商品説明')], [inside || pbnKey ? 'pd-inside' : '', tx('What’s inside', '구성', '内容')], ['pd-use', tx('How to use', '사용 방법', '使い方')], [(P.tips || []).length ? 'pd-print' : '', tx('Printing', '인쇄', '印刷')], ['pd-faq', tx('FAQ', '자주 묻는 질문', 'よくある質問')], ['reviews', tx('Reviews', '리뷰', 'レビュー')], [more.length ? 'pd-more' : '', tx('More products', '다른 상품', '他の商品')]].filter((x) => x[0]);
  const detail = `<nav class="pdtabs" aria-label="${esc(tx('Product sections', '상품 정보', '商品情報'))}">${tabs.map(([id, l]) => `<a href="#${id}">${esc(l)}</a>`).join('')}</nav>
<div class="pdd"><section class="pdh" id="pd-about"><span class="lbl">${esc(k[lang])}</span><h2>${esc(P.tag || c.name)}</h2><p class="nm">${esc(c.name)}</p><div class="chp">${P.chips.map((x) => `<span>${esc(x)}</span>`).join('')}</div></section>${promoVid(it.s, it.k, lang)}
<section class="lead">${about.map((x) => /^## /.test(x) ? `<h3>${esc(x.slice(3))}</h3>` : `<p>${esc(x)}</p>`).join('')}</section>
${bigHtml}
${inside || pbnKey ? `<section id="pd-inside"><h3>${esc(insideTitle)}</h3>${inside}${pbnKey}</section>` : ''}
<section id="pd-use"><h3>${esc(tx('How it works', '이렇게 사용해요', 'ご利用の流れ'))}</h3><ol class="stp">${P.steps.map((x) => `<li>${esc(x)}</li>`).join('')}</ol>${P.sizes.length ? `<div class="szrow">${P.sizes.map((s) => `<span>${s}</span>`).join('')}</div>` : ''}${pbnHow}</section>
${(P.tips || []).length ? `<section id="pd-print"><h3>${esc(tx('Printing tips', '인쇄 팁', '印刷のコツ'))}</h3><ul class="tips">${P.tips.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>${P.tablet ? `<p class="tab">📱 ${esc(P.tablet)}</p>` : ''}</section>` : ''}
${P.who.length ? `<section><h3>${esc(tx('Who it’s for', '이런 분께 좋아요', 'こんな方におすすめ'))}</h3><ul class="who">${P.who.map((w) => `<li><b>${esc(w.b)}</b><span>${esc(w.s)}</span></li>`).join('')}</ul></section>` : ''}
<section id="pd-faq" class="faq"><h3>${esc(tx('Questions & answers', '자주 묻는 질문', 'よくある質問'))}</h3>${FAQ.map(([q, a], i) => `<details${i ? '' : ' open'}><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join('')}</section>
${(P.terms || []).length ? `<section id="pd-terms"><h3>${esc(tx('Good to know', '알아 두세요', 'ご購入前に'))}</h3><ul class="tips">${P.terms.map((x) => `<li>${esc(x).replace('hello@arttripstudio.com', '<a href="mailto:hello@arttripstudio.com">hello@arttripstudio.com</a>')}</li>`).join('')}</ul><p class="small" style="text-align:center"><a href="${L(lang, '/terms')}">${esc(tx('Terms & refunds', '이용약관·환불', '利用規約・返金'))}</a> · <a href="${L(lang, '/license')}">${esc(tx('License', '이용 범위', 'ご利用範囲'))}</a> · <a href="${L(lang, '/contact')}">${esc(tx('Contact', '문의', 'お問い合わせ'))}</a></p></section>` : ''}</div>
${more.length ? `<section id="pd-more" style="scroll-margin-top:130px;padding-top:40px"><div class="sh"><h2>${esc(tx('More products you may like', '함께 보면 좋은 상품', 'あわせて見たい商品'))}</h2><a href="${L(lang, '/shop/c?k=' + it.k)}">${esc(tx('See all', '모두 보기', 'すべて見る'))} →</a></div><div class="pdmore">${more.map((x) => card(x, lang, L, esc)).join('')}</div></section>` : ''}`;

  const body = `${MOCK_CSS}${PD_CSS}<section class="wrap sec" style="padding-top:28px"><nav class="crumb"><a href="${L(lang, '/shop')}">${t.nav.shop}</a> › <a href="${L(lang, '/shop/c?k=' + it.k)}">${esc(k[lang])}</a></nav>
<div class="pd">${gallery}${box}</div>${detail}${reviewHtml(lang, it.s, RV)}</section>${(it.c || tierFor(env, it)) ? `<div class="mbuy"><div><b>$${salePrice(it.s, it.p)}</b><a href="${L(lang, '/dl/' + it.s)}">${esc(tx('Subscriber? Download', '구독 회원은 무료로 받기', '会員は無料'))} ›</a></div>${CARTOK ? `<button type="button" class="addcart mbc" data-cart='${esc(JSON.stringify({ s: it.s, n: c.name, p: it.p, i: pi(it.v || (it.w && it.w[0] && (it.w[0].v || it.w[0].u)) || ''), h: L(lang, '/shop/c/' + it.s) }))}'>${esc(tx('Add to cart', '장바구니 담기', 'カートに入れる'))}</button>` : ''}<a class="mbb" href="${it.c ? '/buy/' + esc(it.s) : L(lang, '/checkout') + '?s=' + esc(it.s)}" rel="nofollow noopener">${esc(tx('Buy now', '바로 구매', '今すぐ購入'))}</a></div>` : ''}${PD_JS}`;
  const img0 = pi((it.k !== 'wb' && it.gv) || it.v || (it.w && it.w[0] && (it.w[0].v || it.w[0].u)) || '');
  const enX = it.x && Array.isArray(it.x.en) && it.x.en[0];
  const prodUrl = 'https://arttripstudio.com' + L(lang, '/shop/c/' + it.s);
  const jsonld0 = { '@context': 'https://schema.org', '@type': 'Product', sku: it.s, name: c.name, image: 'https://arttripstudio.com' + img0, description: XD || (X ? X.find((x) => !/^## /.test(x)) : '') || (lang === 'en' ? enX : '') || c.body[0], brand: { '@type': 'Brand', name: 'Arttrip Studio' }, offers: { '@type': 'Offer', price: it.p, ...saleOffer(it.s, it.p), priceCurrency: 'USD', url: prodUrl, hasMerchantReturnPolicy: { '@type': 'MerchantReturnPolicy', applicableCountry: 'US', returnPolicyCategory: 'https://schema.org/MerchantReturnNotPermitted' }, availability: (it.c || tierFor(env, it)) ? 'https://schema.org/InStock' : 'https://schema.org/PreOrder' } };
  const crumbs = { '@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: [{ '@type': 'ListItem', position: 1, name: t.nav.shop, item: 'https://arttripstudio.com' + L(lang, '/shop') }, { '@type': 'ListItem', position: 2, name: k[lang], item: 'https://arttripstudio.com' + L(lang, '/shop/c?k=' + it.k) }, { '@type': 'ListItem', position: 3, name: c.name, item: prodUrl }] };
  Object.assign(jsonld0, reviewLd(RV));
  const jsonld = [jsonld0, crumbs].concat(XQ.length ? [{ '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: XQ.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) }] : []);
  const metaD = (XD || (X ? X.find((x) => !/^## /.test(x)) : '') || c.body[0] || '');
  // CTR boost for artist wall calendars: match how people search ("<artist> calendar 2027") and say it is printable
  const calA = !XT && it.k === 'cal' && lang === 'en' && /-2027-wall-calendar/.test(it.s) ? (c.name.split(/\s+(?:Wall Calendar|Calendar|20\d\d)/)[0] || '').trim() : '';
  const calV = (it.s.match(/-vol-(\d+)$/) || [])[1];
  const calT = calA ? `${calA} Calendar 2027${calV ? ' Vol. ' + calV : ''} | Printable Wall Calendar PDF` : '';
  const calD = calA ? `Printable ${calA} 2027 wall calendar: a famous painting for every month, plus 2028–2030 dates. Instant PDF download in US Letter & A4 — print at home or at a print shop.` : '';
  return html(layout(lang, { title: `${calT || XT || c.name} — ${t.site}`, desc: calD ? calD : metaD.length > 158 ? metaD.slice(0, metaD.lastIndexOf(' ', 155) > 90 ? metaD.lastIndexOf(' ', 155) : 155) + '…' : metaD, path: '/shop/c/' + it.s, body, img: img0, jsonld, noindex: pkNoindex(it.s) }));
}

// ---------- home page product rows (store-style) ----------
const HOME_CSS = `<style>.hcat{display:flex;gap:10px;overflow-x:auto;padding:4px 0 6px;scrollbar-width:none}.hcat a{flex:0 0 auto;display:flex;flex-direction:column;align-items:center;gap:6px;width:92px;text-align:center;font-size:13px;font-weight:500;line-height:1.3}
.hcat a i{font-style:normal;font-size:26px;width:64px;height:64px;border-radius:50%;background:#fff;border:1px solid var(--line);display:flex;align-items:center;justify-content:center}.hcat a:hover i{border-color:var(--ink)}
.hrow{display:grid;grid-auto-flow:column;grid-auto-columns:calc((100% - 5*18px)/6);gap:18px;overflow-x:auto;scroll-snap-type:x mandatory;padding:2px 2px 12px;scrollbar-width:thin}
.hrow .pcard{scroll-snap-align:start;min-width:0}.hrow .pcard b{font-size:14px;overflow-wrap:anywhere}.hrow .pcard span{font-size:12px}
.hrow .mk .cv b,.hrow .mk .cv small{display:none}.hrow .mk .cv .pic{flex:1}
.hsec{padding-top:34px;padding-bottom:6px}.hsec .sh{margin-bottom:14px}.hsec .sh h2 small{display:block;font:400 14px/1.4 Inter,"Noto Sans KR",sans-serif;color:var(--mute);margin-top:4px}
@media(max-width:1000px){.hrow{grid-auto-columns:calc((100% - 3*14px)/4);gap:14px}}
@media(max-width:600px){.hrow{grid-auto-columns:42%;gap:12px}.hsec{padding-top:16px}.hcat a{width:76px;font-size:12px}.hcat a i{width:54px;height:54px;font-size:22px}}</style>`;
export async function pkHomeRows(lang, env, h) {
  const { L, esc } = h; const ko = lang === 'ko', ja = lang === 'ja', tx = (e, k, j) => (ko ? k : ja ? j : e);
  const all = langFirst((await pkIndex(env)).filter((x) => !x.h && langFit(x, lang) && (x.k !== 'wb' || UNIV(x) || ko === /-ko$/.test(x.s))), lang);
  if (!all.length) return '';
  const capF = (list, n, perF = 2, perK = 99) => { const f = {}, k = {}, out = []; for (const x of list) { if (out.length >= n) break; if ((f[x.f] || 0) >= perF || (k[x.k] || 0) >= perK) continue; f[x.f] = (f[x.f] || 0) + 1; k[x.k] = (k[x.k] || 0) + 1; out.push(x); } return out; };
  const picks = []; for (const kk of ['pbn', 'kids', 'cal', 'wb', 'color', 'planner', 'prints', 'puz', 'cards']) all.filter((x) => x.k === kk).slice(0, 2).forEach((x) => picks.push(x));
  const newest = capF(all.slice().reverse(), 12, 2, 4);
  const cheap = capF(all.slice().sort((a, b) => a.p - b.p), 12, 2, 4);
  const row = (id, title, sub, list, href) => !list.length ? '' : `<section class="wrap hsec" id="${id}"><div class="sh"><h2>${esc(title)}${sub ? `<small>${esc(sub)}</small>` : ''}</h2>${href ? `<a href="${href}">${esc(tx('See all', '모두 보기', 'すべて見る'))} →</a>` : ''}</div><div class="hrow">${list.map((x) => card(x, lang, L, esc)).join('')}</div></section>`;
  const K = (k) => all.filter((x) => k.includes(x.k));
  const cats = [['pbn', '🎨', tx('Paint by numbers', '숫자 색칠 도안', '数字ぬりえ')], ['kids', '🖍', tx('Kids', '어린이', 'こども')], ['wb', '📘', tx('Workbooks', '워크북', 'ワークブック')], ['cal', '📅', tx('Calendars', '달력', 'カレンダー')], ['planner', '📒', tx('Planners', '플래너', 'プランナー')], ['color', '🌿', tx('Coloring', '컬러링북', 'ぬりえ')], ['puz', '🧩', tx('Puzzles', '퍼즐북', 'パズル')], ['prints', '🖼', tx('Art prints', '포스터', 'ポスター')], ['cards', '✉', tx('Postcards', '엽서', 'ポストカード')]].filter(([k]) => all.some((x) => x.k === k));
  return `${MOCK_CSS}${HOME_CSS}<section class="wrap mban"><a href="${L(lang, '/pricing')}"><span><small>${esc(tx('Arttrip membership', '아트트립 회원 구독', 'Arttrip会員プラン'))}</small><b>${esc(tx('Every pattern, unlimited — $9/month', '월 $9로 모든 도안 무제한 다운로드', '月$9ですべての図案が使い放題'))}</b></span><i>${esc(tx('See plans', '구독 보기', 'プランを見る'))}</i></a></section>
${row('h-picks', tx("Editor's picks", '추천 상품', 'おすすめ商品'), tx('A few favourites from every shelf', '분야별로 골라 본 상품', '各ジャンルから選んだ商品'), capF(picks, 12), L(lang, '/shop/c'))}
${row('h-new', tx('New arrivals', '신상품', '新着商品'), tx('Just added to the shop', '새로 들어온 상품', '新しく追加された商品'), newest, L(lang, '/shop/c'))}
${row('h-value', tx('Best value', '알뜰 상품', 'お手頃価格'), tx('Our lowest-priced picks', '가격이 가장 낮은 상품', 'お求めやすい価格の商品'), cheap, null)}
${row('h-pbn', tx('Paint by numbers', '아크릴화 숫자 색칠 도안', 'アクリル画 数字ぬりえ'), '', capF(K(['pbn']), 12, 3), L(lang, '/shop/c?k=pbn'))}
${row('h-kids', tx('Kids coloring & activities', '어린이 컬러링·활동지', '子どものぬりえ・ワーク'), '', capF(K(['kids']), 12, 6), L(lang, '/shop/c?k=kids'))}
${row('h-wb', tx('Workbooks', '워크북', 'ワークブック'), '', capF(K(['wb']), 12, 12), L(lang, '/shop/c?k=wb'))}
${row('h-cal', tx('Calendars & planners', '달력·플래너', 'カレンダー・プランナー'), '2027–2030', capF(K(['cal', 'planner']), 12, 1), L(lang, '/shop/c?k=cal'))}
${row('h-color', tx('Coloring books', '컬러링북', 'ぬりえ'), '', capF(K(['color']), 12, 4), L(lang, '/shop/c?k=color'))}
${row('h-puz', tx('Large-print puzzle books', '큰 글씨 퍼즐북', '大きな文字のパズル本'), '', capF([...all.filter((x) => x.ch === 'puz1'), ...K(['puz'])], 12, 2), L(lang, '/shop/c?k=puz'))}
${row('h-prints', tx('Art prints & postcards', '명화 포스터·엽서', 'アートプリント・ポストカード'), '', capF(K(['prints', 'cards']), 12, 1), L(lang, '/shop/c?k=prints'))}`;
}

// ---------- download page (PDF built in the browser) ----------
export async function pkDownload(lang, env, slug, h) {
  const { layout, html, esc, L, T } = h; const ko = lang === 'ko', ja = lang === 'ja', t = T[lang];
  const it = await pkItem(env, slug); if (!it) return pkRedir(env, slug, lang);
  const sizes = it.xl || it.one ? [] : it.k === 'wb' ? ['Letter'] : it.k === 'prints' ? ['A4', 'Letter', 'A3'] : it.k === 'pbn' ? ['A3', 'A2', 'A4', 'Letter'] : ['A4', 'Letter'];
  const body = `<section class="wrap sec narrow"><nav class="crumb"><a href="${L(lang, '/shop/c/' + it.s)}">${esc((it[lang] || it.en).name)}</a></nav><h1>${it.xl ? (ko ? '파일 내려받기' : ja ? 'ファイルをダウンロード' : 'Download your files') : ko ? 'PDF 내려받기' : ja ? 'PDFをダウンロード' : 'Download your PDF'}</h1>${h.member ? `<p class="sub" style="color:#2f6b3a"><b>${ko ? '구독 회원이라 키 없이 바로 받을 수 있어요.' : ja ? '会員なのでキーなしでダウンロードできます。' : 'You are a member — no key needed.'}</b></p>` : ''}
<p class="sub">${ko ? '결제 영수증 메일에 있는 라이선스 키를 넣어 주세요. 파일은 이 브라우저에서 바로 만들어져요(그림이 많으면 1~2분 걸려요).' : ja ? 'お支払い直後はキーなしでそのままダウンロードできます。あとで再ダウンロードするときは、領収書メールのライセンスキーを入力してください。ファイルはこのブラウザで作成されます（1〜2分かかることがあります）。' : 'Enter the licence key from your receipt email. The file is put together right here in your browser (large sets can take a minute or two).'}</p>
<div class="dl" style="text-align:left"><label class="small">${ko ? '라이선스 키' : ja ? 'ライセンスキー' : 'Licence key'}</label><input id="k" autocomplete="off" style="width:100%;padding:10px 12px;margin:6px 0 12px;border:1px solid #d5d9e8;border-radius:10px;font:inherit">
${it.k === 'budget' ? `<label class="small">${ko ? '화폐' : ja ? '通貨' : 'Currency'}</label><select id="cur" style="display:block;margin:6px 0 14px;padding:8px 10px;border:1px solid #d5d9e8;border-radius:10px;font:inherit">${[['$', 'US$ / A$ / C$'], ['€', 'Euro €'], ['£', 'Pound £'], ['₩', '원 ₩'], ['¥', '円 ¥'], ['CHF ', 'CHF'], ['R$', 'Real R$'], ['₹', 'Rupee ₹']].map(([v, l], i) => `<option value="${v}"${(ko ? i === 3 : ja ? i === 4 : i === 0) ? ' selected' : ''}>${l}</option>`).join('')}</select><label class="small">${ko ? '언어' : ja ? '言語' : 'Language'}</label><div class="row" style="margin:6px 0 14px">${[['en', 'English'], ['ko', '한국어'], ['ja', '日本語']].map(([v, l]) => `<label style="margin-right:14px"><input type="radio" name="lg" value="${v}"${v === lang ? ' checked' : ''}> ${l}</label>`).join('')}</div>` : !sizes.length ? '' : `<label class="small">${ko ? '용지 크기' : ja ? '用紙サイズ' : 'Paper size'}</label><div class="row" id="sz" style="margin:6px 0 14px">${sizes.map((s, i) => `<label style="margin-right:14px"><input type="radio" name="sz" value="${s}"${i ? '' : ' checked'}> ${s}</label>`).join('')}</div>`}
${it.k === 'cal' || it.k === 'planner' || it.k === 'budget' ? `<label class="small">${ko ? '연도' : ja ? '年' : 'Year'}</label><div class="row" style="margin:6px 0 14px;flex-wrap:wrap">${[2027, 2028, 2029, 2030].map((y, i) => `<label style="margin-right:14px"><input type="radio" name="yr" value="${y}"${i ? '' : ' checked'}> ${y}</label>`).join('')}</div>` : ''}
${Array.isArray(it.sz) && it.sz.length ? `<p class="small" style="margin:0 0 12px">${ko ? '포함된 크기' : ja ? '収録サイズ' : 'Included sizes'}: ${esc(it.sz.join(' · '))}</p>` : ''}<button class="pill" id="go">${it.one ? (ko ? '인쇄 파일 7개 받기 (ZIP)' : ja ? '印刷用ファイル7点をダウンロード (ZIP)' : 'Get my 7 print files (ZIP)') : it.xl ? (ko ? '스프레드시트 받기 (XLSX)' : ja ? 'スプレッドシートをダウンロード (XLSX)' : 'Download the spreadsheet (XLSX)') : /^(ftv1|res1)$/.test(it.ch || '') ? (ko ? 'PDF 안내서 받기' : ja ? 'PDFガイドをダウンロード' : 'Download the PDF guide') : ko ? 'PDF 만들기' : ja ? 'PDFを作成' : 'Make my PDF'}</button>${it.enc2 && it.enc2.u ? ` <button class="pill" id="go2" style="margin-top:8px">${it.ch === 'mp1' ? (ko ? '엑셀·구글 시트 식단표 받기 (.xlsx)' : ja ? 'Excel・Googleスプレッドシートをダウンロード (.xlsx)' : 'Download the Excel / Google Sheets file (.xlsx)') : it.xl ? (ko ? 'PDF 안내서 받기' : ja ? 'PDFガイドをダウンロード' : 'Download the PDF guide') : it.ch === 'res1' ? (ko ? '워드 템플릿 받기 (ZIP)' : ja ? 'Wordテンプレートをダウンロード (ZIP)' : 'Download the Word templates (ZIP)') : it.ch === 'ftv1' ? (ko ? '4K 그림 받기 (ZIP)' : ja ? '4K画像をダウンロード (ZIP)' : 'Download the 4K paintings (ZIP)') : ko ? '크리컷용 PNG 묶음 받기 (ZIP)' : ja ? 'Cricut用PNGセットをダウンロード (ZIP)' : 'Download Cricut PNG pack (ZIP)'}</button>` : ''}<p class="small" id="st" style="margin-top:12px"></p></div></section>
${it.k === 'budget' ? '<script src="/editor/exceljs.min.js"></script><script src="/js/budget.js?v=1"></script>' : ''}<script src="/editor/jspdf.umd.min.js"></script>${it.one ? '<script src="/editor/jszip.min.js"></script>' : ''}${it.k === 'cal' ? '<script src="/js/cal2.js?v=4"></script>' : ''}${it.k === 'pbn' ? '<script src="/js/pbn.js?v=8"></script>' : ''}<script src="/js/pk.js?v=24"></script><script>PK.init(${JSON.stringify({ slug: it.s, lang, ko, ja, member: !!h.member, sz: Array.isArray(it.sz) ? it.sz : null })})</script>`;
  return html(layout(lang, { title: `${ko ? 'PDF 내려받기' : ja ? 'ダウンロード' : 'Download'} — ${t.site}`, desc: '', path: '/dl/' + it.s, body, noindex: true }));
}

// ---------- sitemap paths ----------
// SEO pruning (2026-12-12): templated near-duplicate pages with no Google impressions in 3 months are noindexed
// and dropped from the sitemap (still sold and listed on site). NI_KEEP = pages that already earn impressions.
const NI_KEEP = new Set(["albrecht-altdorfer-postcards-12-printable-cards-vol-3", "alphonse-legros-planner-2027-2030-vol-1", "anders-zorn-planner-2027-2030-vol-3", "animals-word-search-30-large-print-puzzles-medium", "at-home-word-search-30-large-print-puzzles-easy", "auguste-louis-lepere-planner-2027-2030-vol-1", "autumn-word-search-30-large-print-puzzles-easy", "board-games-word-scramble-30-large-print-pages", "board-games-word-search-30-large-print-puzzles-hard", "body-word-search-30-large-print-puzzles-easy", "brain-games-for-seniors-36-mixed-puzzles-vol-2", "brain-games-for-seniors-36-mixed-puzzles-vol-3", "brain-games-for-seniors-36-mixed-puzzles-vol-35", "bridges-word-scramble-30-large-print-pages", "bridges-word-search-30-large-print-puzzles-hard", "butterflies-word-search-30-large-print-puzzles-easy", "camille-pissarro-planner-2027-2030-vol-1", "camping-word-scramble-30-large-print-pages", "cheese-word-search-30-large-print-puzzles-easy", "cheese-word-search-30-large-print-puzzles-hard", "cheese-word-search-30-large-print-puzzles-medium", "chobunsai-eishi-planner-2027-2030-vol-1", "cities-word-search-30-large-print-puzzles-easy", "cities-word-search-30-large-print-puzzles-medium", "clothes-word-search-30-large-print-puzzles-easy", "clothes-word-search-30-large-print-puzzles-hard", "composers-word-search-30-large-print-puzzles-hard", "countries-word-scramble-30-large-print-pages", "countries-word-search-30-large-print-puzzles-easy", "david-roberts-planner-2027-2030-vol-2", "david-young-cameron-planner-2027-2030-vol-1", "edouard-manet-planner-2027-2030-vol-4", "edouard-vuillard-planner-2027-2030-vol-2", "famous-ships-word-search-30-large-print-puzzles-easy", "famous-ships-word-search-30-large-print-puzzles-hard", "felix-bracquemond-planner-2027-2030-vol-4", "fishing-word-search-30-large-print-puzzles-easy", "fruits-word-scramble-30-large-print-pages", "gems-word-scramble-30-large-print-pages", "gemstones-and-metals-word-search-large-print-easy", "gemstones-and-metals-word-search-large-print-hard", "gemstones-and-metals-word-search-large-print-medium", "george-bellows-planner-2027-2030-vol-4", "grandchildren-word-scramble-30-large-print-pages", "henri-de-toulouse-lautrec-planner-2027-2030-vol-2", "henri-de-toulouse-lautrec-postcards-12-printable-cards-vol-4", "henri-fantin-latour-postcards-12-printable-cards-vol-1", "herbs-and-spices-word-search-large-print-medium", "hobbies-word-search-30-large-print-puzzles-easy", "honore-daumier-planner-2027-2030-vol-3", "ice-cream-word-scramble-30-large-print-pages", "inventions-word-scramble-30-large-print-pages", "jakob-alt-planner-2027-2030-vol-3", "james-mcneill-whistler-planner-2027-2030-vol-4", "jean-honore-fragonard-planner-2027-2030", "jean-louis-forain-planner-2027-2030-vol-3", "jobs-word-scramble-30-large-print-pages", "jobs-word-search-30-large-print-puzzles-hard", "john-sell-cotman-postcards-12-printable-cards", "joseph-mallord-william-turner-planner-2027-2030-vol-4", "joseph-mallord-william-turner-postcards-12-printable-cards-vol-2", "kids2-easy-mazes-ages-4-6", "kids2-hard-mazes-ages-8-10", "kids2-mazes-ages-6-8", "knitting-word-search-30-large-print-puzzles-easy", "korean-kim-jong-tae-planner-2027-2030", "korean-ku-bon-ung-postcards-12-cards", "korean-shin-yun-bok-planner-2027-2030", "large-print-cryptograms-30-famous-sayings-vol-12", "large-print-cryptograms-30-famous-sayings-vol-13", "large-print-cryptograms-30-famous-sayings-vol-20", "large-print-cryptograms-30-famous-sayings-vol-5", "large-print-mazes-30-hard-puzzles-vol-1", "large-print-mazes-30-hard-puzzles-vol-8", "large-print-mazes-30-medium-puzzles-vol-5", "large-print-number-search-30-puzzles-vol-17", "large-print-sudoku-30-easy-puzzles-vol-1", "large-print-sudoku-30-easy-puzzles-vol-4", "large-print-sudoku-30-hard-puzzles-vol-15", "large-print-sudoku-30-hard-puzzles-vol-4", "large-print-sudoku-30-medium-puzzles-vol-10", "large-print-sudoku-30-medium-puzzles-vol-6", "life-teacher-planner-2027-2028", "louis-haghe-planner-2027-2030-vol-4", "lucas-cranach-the-elder-postcards-12-printable-cards-vol-2", "lucas-kilian-planner-2027-2030-vol-1", "mariano-fortuny-postcards-12-printable-cards-vol-1", "martin-schongauer-planner-2027-2030-vol-3", "max-rosenthal-planner-2027-2030", "musical-instruments-word-search-large-print-easy", "musical-instruments-word-search-large-print-medium", "numbers-word-search-30-large-print-puzzles-easy", "nursery-rhymes-word-search-30-large-print-puzzles-hard", "odilon-redon-planner-2027-2030-vol-4", "office-word-search-30-large-print-puzzles-easy", "office-word-search-30-large-print-puzzles-hard", "otto-h-bacher-planner-2027-2030-vol-3", "otto-h-bacher-postcards-12-printable-cards-vol-1", "painters-word-search-30-large-print-puzzles-easy", "paris-henri-gervex-planner-2027-2030", "paris-leon-francois-comerre-planner-2027-2030", "paris-seitei-watanabe-planner-2027-2030", "paul-gauguin-planner-2027-2030-vol-1", "paul-gauguin-postcards-12-printable-cards-vol-3", "picnic-word-scramble-30-large-print-pages", "picnic-word-search-30-large-print-puzzles-hard", "puz1-math-grid-kakuro-logic-puzzles", "reading-word-search-30-large-print-puzzles-easy", "rembrandt-van-rijn-planner-2027-2030-vol-3", "rembrandt-van-rijn-postcards-12-printable-cards-vol-1", "robert-frederick-blum-planner-2027-2030", "samuel-palmer-postcards-12-printable-cards-vol-1", "space-word-scramble-30-large-print-pages", "spring-word-scramble-30-large-print-pages", "summer-word-scramble-30-large-print-pages", "summer-word-search-30-large-print-puzzles-easy", "summer-word-search-30-large-print-puzzles-hard", "thanksgiving-word-scramble-30-large-print-pages", "things-that-fly-word-search-30-large-print-puzzles-easy", "trains-word-scramble-30-large-print-pages", "trains-word-search-30-large-print-puzzles-hard", "trees-word-search-30-large-print-puzzles-hard", "utagawa-hiroshige-planner-2027-2030-vol-1", "vegetables-word-search-30-large-print-puzzles-hard", "wb-logic-puzzles", "weather-instruments-word-scramble-large-print", "william-blake-planner-2027-2030-vol-3", "william-hogarth-postcards-12-printable-cards", "william-nicholson-postcards-12-printable-cards-vol-1", "xmas-christmas-word-search-puzzle-book-adults", "zeng-yandong-planner-2027-2030"]);
export const pkNoindex = (s) => !/^(xmas|best3|kids2|wb|puz1|art2|life|korean|paris)-/.test(s) && /(-word-search-|-word-scramble-|^large-print-|^brain-games-for-seniors-|-planner-2027-2030|-postcards-12-)/.test(s) && !NI_KEEP.has(s);
export async function pkPaths(env) { return (await pkIndex(env)).filter((x) => !x.h && !pkNoindex(x.s)).map((x) => '/shop/c/' + x.s).concat(['/shop/c']); }

// ---------- puzzle book cover (SVG) ----------
export async function pkCover(env, slug) {
  const it = await pkItem(env, slug); if (!it || it.k !== 'puz') return new Response('nf', { status: 404 });
  const z = it.pz, e = (x) => String(x).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  const pal = { ws: ['#eef0fd', '#3b3fb0'], scramble: ['#f1ecfd', '#5b3fc4'], sudoku: ['#e6eefb', '#23466b'], numsearch: ['#ece9fb', '#4a3b9a'], crypto: ['#e9eefc', '#2f3f8f'], mix: ['#f0eafb', '#6a3aa8'], maze: ['#e6f0f8', '#2a5a8a'] }[z.type] || ['#eee', '#333'];
  let R = z.seed >>> 0; const rnd = () => ((R = (R * 1664525 + 1013904223) >>> 0) / 4294967296);
  let motif = '';
  if (z.type === 'ws' || z.type === 'scramble' || z.type === 'crypto' || z.type === 'mix') { const L = 'ABCDEFGHIJKLMNOPRSTUW'; for (let r = 0; r < 7; r++) for (let c = 0; c < 7; c++) motif += `<text x="${330 + c * 64}" y="${560 + r * 64}" font-size="44" font-family="Courier New,monospace" font-weight="700" fill="${pal[1]}" opacity=".85" text-anchor="middle">${L[Math.floor(rnd() * L.length)]}</text>`; }
  else if (z.type === 'sudoku' || z.type === 'numsearch') { for (let i = 0; i <= 9; i++) motif += `<line x1="280" y1="${500 + i * 50}" x2="730" y2="${500 + i * 50}" stroke="${pal[1]}" stroke-width="${i % 3 ? 2 : 6}"/><line x1="${280 + i * 50}" y1="500" x2="${280 + i * 50}" y2="950" stroke="${pal[1]}" stroke-width="${i % 3 ? 2 : 6}"/>`; for (let k = 0; k < 30; k++) motif += `<text x="${305 + Math.floor(rnd() * 9) * 50}" y="${538 + Math.floor(rnd() * 9) * 50}" font-size="34" font-family="Arial" font-weight="700" text-anchor="middle" fill="${pal[1]}">${1 + Math.floor(rnd() * 9)}</text>`; }
  else { for (let k = 0; k < 90; k++) { const x = 280 + Math.floor(rnd() * 9) * 50, y = 500 + Math.floor(rnd() * 9) * 50; motif += rnd() < .5 ? `<line x1="${x}" y1="${y}" x2="${x + 50}" y2="${y}" stroke="${pal[1]}" stroke-width="7" stroke-linecap="round"/>` : `<line x1="${x}" y1="${y}" x2="${x}" y2="${y + 50}" stroke="${pal[1]}" stroke-width="7" stroke-linecap="round"/>`; } motif += `<rect x="280" y="500" width="450" height="450" fill="none" stroke="${pal[1]}" stroke-width="8"/>`; }
  const t = e(it.en.name), lines = []; let cur = ''; for (const w of t.split(' ')) { if ((cur + ' ' + w).trim().length > 24) { lines.push(cur.trim()); cur = w; } else cur += ' ' + w; } lines.push(cur.trim());
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1200" width="1000" height="1200"><rect width="1000" height="1200" fill="${pal[0]}"/><rect x="40" y="40" width="920" height="1120" fill="none" stroke="${pal[1]}" stroke-width="4"/>
${lines.slice(0, 3).map((l, i) => `<text x="500" y="${275 + i * 62}" font-size="54" font-family="Georgia,serif" font-weight="700" text-anchor="middle" fill="${pal[1]}">${l}</text>`).join('')}
<text x="500" y="${255 + Math.min(3, lines.length) * 62}" font-size="26" font-family="Arial" text-anchor="middle" fill="#444">LARGE PRINT · ${z.n} PUZZLES · ANSWERS INCLUDED</text>${motif}
<text x="500" y="1110" font-size="30" font-family="Georgia,serif" text-anchor="middle" fill="#555">Arttrip Studio</text></svg>`;
  return new Response(svg, { headers: { 'content-type': 'image/svg+xml', 'cache-control': 'public, max-age=86400' } });
}

// ---------- seasonal landing pages: /christmas and /new-year ----------
export async function pkSeason(lang, env, kind, h) {
  const { layout, html, esc, L, T } = h; const ko = lang === 'ko', ja = lang === 'ja', t = T[lang], tx = (e, k, j) => (ko ? k : ja ? j : e);
  const all = langFirst((await pkIndex(env)).filter((x) => !x.h && langFit(x, lang)), lang); if (!all.length) return null;
  const nm = (x) => (x.en && x.en.name || '');
  const xmas = kind === 'christmas';
  const hit = xmas ? (x) => /christmas|santa|advent|holiday|gift tag|cookie exchange|hot cocoa|nativity|winter|snow/i.test(nm(x)) && !/lunar|new year/i.test(nm(x))
                   : (x) => /new year|2027|goal|resolution|vision board|habit|lunar new year/i.test(nm(x)) && x.k !== 'cal' && x.k !== 'planner';
  const pool = all.filter(hit);
  const kidsF = (x) => x.k === 'kids' || /kids|grade|kindergarten|santa|advent|scavenger|classroom|centers|centres/i.test(nm(x));
  const S = xmas ? [
    ['kids', tx('For kids: coloring, activities & classroom', '아이들용: 색칠·활동지·교실 자료', 'こども向け：ぬりえ・アクティビティ・教室'), (x) => kidsF(x)],
    ['party', tx('Party games, planners, tags & cards', '파티 게임·플래너·선물 태그·카드', 'パーティーゲーム・プランナー・タグ・カード'), (x) => !kidsF(x) && /game|bingo|trivia|party|cookie|cocoa|planner|tag|card|junk journal/i.test(nm(x))],
    ['puz', tx('Large-print puzzles & coloring for adults', '어르신·어른용 큰 글씨 퍼즐과 색칠', '大人・シニア向け 大きな文字のパズルとぬりえ'), (x) => !kidsF(x) && (x.k === 'puz' || /word search|scramble|for adults/i.test(nm(x)))],
    ['art', tx('Christmas & winter wall art', '크리스마스·겨울 벽걸이 그림', 'クリスマスと冬のウォールアート'), (x) => !kidsF(x) && (x.k === 'prints' || x.k === 'pbn' || /wall art|frame tv|folk art|christmas story/i.test(nm(x)))],
  ] : [
    ['goal', tx('2027 goal planners & trackers', '2027 목표 플래너·트래커', '2027年 目標プランナー・トラッカー'), (x) => /goal|planner|habit|vision|sticker|budget/i.test(nm(x)) && !kidsF(x)],
    ['party', tx("New Year's Eve games & party printables", '새해 전야 게임·파티 인쇄물', '大晦日のゲーム・パーティー用プリント'), (x) => /eve|party|word search|scramble/i.test(nm(x)) && !kidsF(x)],
    ['kids', tx('New Year activities for kids', '아이들 새해 활동지', 'こどもの新年アクティビティ'), (x) => kidsF(x) || /lunar/i.test(nm(x))],
    ['print', tx('2027 printable calendars', '2027 인쇄용 달력', '2027年 印刷用カレンダー'), (x) => /calendar/i.test(nm(x))],
  ];
  const used = new Set(); const sec = S.map(([id, h2, f]) => { const l = pool.filter((x) => !used.has(x.s) && f(x)); l.forEach((x) => used.add(x.s)); return l.length ? `<div class="sh" id="s-${id}" style="margin-top:30px"><h2>${esc(h2)}</h2></div><div class="pgrid">${l.map((x) => card(x, lang, L, esc)).join('')}</div>` : ''; }).join('');
  const rest = pool.filter((x) => !used.has(x.s));
  const cals = all.filter((x) => x.k === 'cal').slice(0, 12);
  const extra = xmas ? (rest.length ? `<div class="sh" style="margin-top:30px"><h2>${tx('More holiday printables', '더 많은 연말 인쇄물', 'その他のホリデー用プリント')}</h2></div><div class="pgrid">${rest.map((x) => card(x, lang, L, esc)).join('')}</div>` : '')
    : `<div class="sh" style="margin-top:30px"><h2>${tx('2027 masterpiece wall calendars', '2027 명화 벽걸이 달력', '2027年 名画の壁掛けカレンダー')}</h2><a href="${L(lang, '/shop/c')}?k=cal">${tx('See all', '모두 보기', 'すべて見る')} →</a></div><div class="pgrid">${cals.map((x) => card(x, lang, L, esc)).join('')}</div>`;
  const H1 = xmas ? tx('Christmas Printables', '크리스마스 인쇄물', 'クリスマスのプリント') : tx('New Year 2027 Printables', '2027 새해 인쇄물', '2027年 新年のプリント');
  const intro = xmas ? tx('Instant-download Christmas printables to print at home: coloring pages and activity packs for kids, party games, gift tags, holiday planners, large-print word searches and winter wall art. Pay once, download the PDF straight away and print as many copies as you need for your family or classroom.',
      '집에서 바로 인쇄하는 크리스마스 인쇄물이에요. 아이들 색칠공부와 활동지, 파티 게임, 선물 태그, 연말 플래너, 큰 글씨 낱말찾기, 겨울 벽걸이 그림까지 결제하면 바로 PDF로 받아 가족이나 교실에서 필요한 만큼 인쇄할 수 있어요.',
      'ご自宅ですぐ印刷できるクリスマスのプリントです。こどものぬりえやアクティビティ、パーティーゲーム、ギフトタグ、ホリデープランナー、大きな文字の単語探し、冬のウォールアートまで。お支払い後すぐにPDFをダウンロードし、ご家族や教室で必要な分だけ印刷できます。')
    : tx("Start 2027 on paper: printable goal planners, habit trackers and vision board pages, New Year's Eve games, New Year activities for kids and 2027 calendars, including wall calendars with paintings from the world's great museums. Instant PDF download, ready to print in US Letter or A4.",
      '2027년을 종이 위에서 시작해 보세요. 목표 플래너, 습관 트래커, 비전 보드, 새해 전야 게임, 아이들 새해 활동지, 그리고 세계 미술관 명화로 만든 2027 벽걸이 달력까지 있어요. 결제 후 바로 PDF로 받아 레터나 A4로 인쇄하세요.',
      '2027年を紙の上で始めましょう。目標プランナー、習慣トラッカー、ビジョンボード、大晦日のゲーム、こどもの新年アクティビティ、そして世界の美術館の名画でつくった2027年の壁掛けカレンダーまで。お支払い後すぐにPDFをダウンロードし、レターまたはA4で印刷できます。');
  const other = xmas ? `<a href="${L(lang, '/new-year')}">${tx('New Year 2027 printables', '2027 새해 인쇄물', '2027年 新年のプリント')} →</a>` : `<a href="${L(lang, '/christmas')}">${tx('Christmas printables', '크리스마스 인쇄물', 'クリスマスのプリント')} →</a>`;
  const feat = (xmas ? ['christmas-party-games-bundle-printable', 'christmas-story-coloring-book', 'christmas-coloring-book-for-kids'] : ['new-years-eve-party-games-printable', 'new-years-eve-powerpoint-game-show']).map((sl) => PRODUCTS.find((p) => p.slug === sl)).filter(Boolean).map((p) => { const q = p[lang] || p.en; return `<a class="promo" href="${L(lang, '/shop/' + p.slug)}"><img src="${(lang === 'ko' && p.imgKo) || p.img}" alt="" loading="lazy"><span><b>${esc(q.name)}</b><em>${esc(q.short)} · $${p.price}</em></span></a>`; }).join('');
  const body = `${MOCK_CSS}<section class="wrap sec"><nav class="crumb"><a href="${L(lang, '/shop')}">${t.nav.shop}</a></nav><span class="lbl">${tx(`${pool.length} products`, `${pool.length}종`, `${pool.length}点`)}</span><h1>${esc(H1)}</h1><p class="sub">${esc(intro)}</p><p style="margin-top:8px">${other}</p>${feat}${sec}${extra}</section>`;
  const title = xmas ? tx('Christmas Printables — Kids Activities, Party Games, Gift Tags & Wall Art', '크리스마스 인쇄물 — 아이 활동지·파티 게임·선물 태그·벽걸이 그림', 'クリスマスのプリント — こどものアクティビティ・パーティーゲーム・ギフトタグ・ウォールアート')
    : tx('New Year 2027 Printables — Goal Planners, Party Games, Kids Activities & Calendars', '2027 새해 인쇄물 — 목표 플래너·파티 게임·아이 활동지·달력', '2027年 新年のプリント — 目標プランナー・パーティーゲーム・こどもの活動・カレンダー');
  return html(layout(lang, { title: `${title} — ${t.site}`, desc: intro.slice(0, 155), path: xmas ? '/christmas' : '/new-year', body, jaReady: true }));
}

// Short animated promo clip shown on coloring-book / large-print product pages (no ad end card; files in public/v/).
export function promoVid(slug, kind, lang) {
  const s = String(slug || '');
  const v = /large-print/.test(s) ? 'seniors' : (kind === 'pbn' || /paint-by-numbers/.test(s)) ? 'pbn' : (kind === 'kids' || /coloring-book-for-kids|christmas-story-coloring/.test(s)) ? 'kids' : '';
  if (!v) return '';
  const h = lang === 'ko' ? '영상으로 미리 보기' : lang === 'ja' ? '動画で見る' : 'See it in action';
  return `<section class="pvid" style="margin:28px auto 8px;text-align:center"><h3 style="margin:0 0 12px">${h}</h3><video src="/v/promo-${v}.mp4?v=${v === 'pbn' ? 2 : 1}" poster="/v/promo-${v}.jpg?v=${v === 'pbn' ? 2 : 1}" controls playsinline muted loop autoplay preload="metadata" style="display:block;margin:0 auto;width:100%;max-width:340px;aspect-ratio:9/16;height:auto;border-radius:18px;background:#111;box-shadow:0 10px 30px rgba(40,40,110,.18)"></video></section>`;
}

// three banner slides for the home top block, from live products
export async function pkSlides(lang, env) {
  const tx = (e, k, j) => (lang === 'ko' ? k : lang === 'ja' ? j : e);
  const all = (await pkIndex(env)).filter((x) => !x.h);
  const img = (x) => pi(x.gv && x.k !== 'wb' ? x.gv : x.v);
  const xmas = all.find((x) => x.k === 'kids' && /christmas/.test(x.s)) || all.find((x) => x.k === 'kids');
  const pbn = all.find((x) => x.k === 'pbn');
  const stk = all.find((x) => x.ch === 'stk1');
  return [
    xmas && { href: '/christmas', img: img(xmas), bg: '#EEF0FF', kicker: tx('Holiday picks', '연말 추천', '季節のおすすめ'), title: tx('Christmas coloring books for kids', '아이들을 위한 크리스마스 컬러링북', '子ども向けクリスマスぬりえ') },
    pbn && { href: '/shop/c?k=pbn', img: img(pbn), bg: '#FFF4E5', kicker: tx('For painters', '그림 그리는 분께', '絵を描く方へ'), title: tx('Acrylic paint-by-number patterns', '아크릴 숫자 색칠 도안', 'アクリル数字ぬりえ図案') },
    stk && { href: '/shop/c?q=sticker', img: img(stk), bg: '#E8F7F6', kicker: tx('Cricut ready', '크리컷 바로 사용', 'Cricut対応'), title: tx('Print-then-cut sticker sheets', '프린트 후 커팅 스티커', 'プリント＆カット ステッカー') },
  ].filter(Boolean);
}

// Pin feed for Pinterest bulk publishing: indexable products with title, description, image and board
export async function pkPinFeed(env, origin, fmt = 'json', feed = '') {
  const B = { cal: 'Printable Wall Calendars 2027', planner: 'Printable & Digital Planners', prints: 'Masterpiece Art Prints', cards: 'Vintage Art Postcards Printable', pbn: 'Paint by Number Patterns', color: 'Printable Coloring Pages for Kids', kids: 'Printable Coloring Pages for Kids', puz: 'Large Print Puzzles for Seniors', wb: 'Printable Worksheets & Activities', budget: 'Budget Spreadsheets & Planners' };
  const CB = { planners: B.planner, calendars: B.cal, party: 'Party Games & Printables', holiday: 'Party Games & Printables', babyshower: 'Party Games & Printables', wedding: 'Party Games & Printables', ppt: 'Party Games & Printables', svg: 'SVG & Clipart for Crafters', illustrations: 'SVG & Clipart for Crafters', cards: "Valentine's Day Printables", coloring: B.color, puzzles: B.puz, 'paint-by-numbers': B.pbn, originals: 'Printable Wall Art & Patterns', patterns: 'Printable Wall Art & Patterns', music: 'Printable Wall Art & Patterns' };
  const abs = (u) => (u && u[0] === '/' ? origin + u : u);
  const GEN = (b) => ({ [B.cal]: 'Printable 2027 wall calendar with famous paintings. Instant PDF download in US Letter & A4 — print at home or at a print shop.', [B.planner]: 'Printable planner, instant PDF download. Print at home or use in GoodNotes and other PDF apps.', [B.prints]: 'Printable vintage art prints of famous paintings, one picture per page. Instant PDF download — print at home or at a print shop for affordable wall art.', [B.cards]: 'Printable vintage art postcards with famous paintings. Instant PDF download for journals, scrapbooks, gifts and frames.', [B.color]: 'Printable coloring pages, instant PDF download. Print as many copies as you like at home or in class.', [B.puz]: 'Large print puzzles, printable PDF. Big clear type for seniors and anyone who likes easy-to-read puzzles.', [B.wb]: 'Printable worksheets and activity pages, instant PDF download for home, classroom and homeschool.' }[b] || 'Instant digital download from Arttrip Studio.');
  const cut = (t, n) => (t.length > n ? t.slice(0, t.lastIndexOf(' ', n - 1) > n * 0.6 ? t.lastIndexOf(' ', n - 1) : n - 1) + '…' : t);
  const out = [];
  for (const p of PRODUCTS) {
    if (!p.en || !p.img || !p.slug) continue;
    if (p.cat === 'ppt' && !/game|party|quiz|trivia|new-year|christmas/.test(p.slug)) continue;
    out.push({ s: p.slug, t: cut(p.en.name, 100), d: cut(p.en.short || GEN(CB[p.cat]), 480), img: abs(p.img), link: origin + '/shop/' + p.slug, b: CB[p.cat] || 'Printable Wall Art & Patterns', c: 1 });
  }
  for (const it of await pkIndex(env)) {
    if (it.h || pkNoindex(it.s) || !it.en) continue;
    let c; try { c = copy(it, 'en'); } catch { continue; }
    const img = pi((it.k !== 'wb' && it.gv) || it.v || (it.w && it.w[0] && (it.w[0].v || it.w[0].u)) || '');
    if (!img || !c || !c.name) continue;
    let d = (it.en.short || (Array.isArray(c.body) ? c.body[0] : '') || '').replace(/<[^>]+>/g, '');
    if (!d || /undefined|^0 /.test(d)) d = c.name + '. ' + GEN(B[it.k]);
    out.push({ s: it.s, t: cut(c.name, 100), d: cut(d, 480), img: abs(img), link: origin + '/shop/c/' + it.s, b: B[it.k] || 'Printable Wall Art & Patterns', k: it.k });
  }
  if (fmt !== 'rss') return new Response(JSON.stringify(out), { headers: { 'content-type': 'application/json', 'access-control-allow-origin': '*', 'cache-control': 'public, max-age=600', 'x-robots-tag': 'noindex' } });
  // RSS per board for Pinterest auto-publish (Settings > Bulk create Pins > Auto-publish)
  const FB = { calendars: B.cal, planners: B.planner, prints: B.prints, postcards: B.cards, pbn: B.pbn, coloring: B.color, puzzles: B.puz, worksheets: B.wb, budget: B.budget, party: 'Party Games & Printables', clipart: 'SVG & Clipart for Crafters', valentine: "Valentine's Day Printables", wallart: 'Printable Wall Art & Patterns' };
  const board = FB[feed]; if (!board) return new Response('not found', { status: 404 });
  const x = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const list = out.filter((o) => o.b === board);
  const t0 = Date.UTC(2026, 11, 12);
  const items = list.map((o, i) => `<item><title>${x(o.t)}</title><link>${x(o.link + '?utm_source=pinterest&utm_medium=social&utm_campaign=autopin')}</link><guid isPermaLink="false">arttrip-${x(o.s)}</guid><pubDate>${new Date(t0 - i * 3600000).toUTCString()}</pubDate><description>${x(o.d)}</description><enclosure url="${x(o.img)}" type="image/jpeg" length="0"/><media:content url="${x(o.img)}" medium="image"/></item>`).join('');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel><title>Arttrip Studio — ${x(board)}</title><link>${origin}/shop</link><description>${x(board)} from Arttrip Studio</description>${items}</channel></rss>`, { headers: { 'content-type': 'application/rss+xml; charset=utf-8', 'cache-control': 'public, max-age=3600', 'x-robots-tag': 'noindex' } });
}
