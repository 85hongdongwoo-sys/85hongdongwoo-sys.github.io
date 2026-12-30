import { VERSE_TOPICS } from './verses.js';
import { QUOTE_TOPICS } from './quotes.js';
import { PHOTOS } from './photos.js';
// Arttrip Studio — pages are generated on request from D1 data, in English and Korean.
import { T, THEMES, PRODUCTS, IL_CATS, IL_STYLES, colorName, CAL_MOVED } from './i18n.js';
import { memdb } from './memdb.js';
import { saleLive, salePrice, salePriceHtml, saleCardPrice, saleNote, saleLink, saleBanner, saleOffer } from './sale.js';
import { getReviews, reviewHtml, reviewLd, starsInline, reviewApi } from './reviews.js';
import { STORIES, STORY_BY } from './stories.js';
const fillJa = (o, d = 0) => { if (!o || typeof o !== 'object' || d > 6) return; if (Array.isArray(o)) { o.forEach((x) => fillJa(x, d + 1)); return; } if ('en' in o && 'ko' in o && !('ja' in o)) o.ja = o.en; for (const k of Object.keys(o)) if (k !== 'ja') fillJa(o[k], d + 1); };
import { api, currentUser, membersReady } from './auth.js';
import { aiApi, aiPage, aiBanner, AI_PATHS } from './tools_ai.js';
export { AiQuota } from './tools_ai.js';
import { TR_LANGS, TR_NAMES, TR_PAGES, TR_LITE, trHas, translatePage } from './tr.js';
import { pkPinFeed, pkPut, pkImg, pkUnlock, pkList, pkPage, pkDownload, pkPaths, pkCover, pkBuy, pkParis, pkShopTop, pkKidsCards, pkIndex, pkWorks, pkHomeRows, pkCartBuy, pkCartDone, REQ as PKREQ, pkItem, pkSeason, promoVid, pkSlides, pkCheckout, fxRates, fxScript } from './catalog.js';
import { CUSTOM, CUSTOM_READY, customItem, customHub, customPage, customOrder, orderPage, orderFile, ownerList, tgSetup, tgHook } from './custom.js';
import { NAV_CSS, needButton, needDrawer, catBar, homeTop } from './shopnav.js';
import { toolPbn, TOOL_PBN_PATH } from './tools_pbn.js';

const PER_PAGE = 48;
// A product with `was` + `saleEnd` (YYYY-MM-DD) shows a real, time-limited sale: until the end of that day
// (Hawaii time, so every US customer still sees it), price = sale price; afterwards the regular price `was` applies.
const saleOn = (p) => !!(p && p.was && p.saleEnd && Date.now() < Date.parse(p.saleEnd + 'T23:59:59-10:00'));
const priceOf = (p) => (p.was && p.saleEnd && !saleOn(p) ? p.was : p.price);
const pctOff = (p) => Math.round((1 - p.price / p.was) * 100);
const saleEndText = (lang, p) => { const [y, m, d] = p.saleEnd.split('-').map(Number); return lang === 'ko' ? `${m}월 ${d}일까지` : lang === 'ja' ? `${m}月${d}日まで` : 'ends ' + ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][m - 1] + ' ' + d; };
const priceHtml = (lang, p) => (!saleOn(p) && saleLive()) ? salePriceHtml(lang, p.slug, p.price) : saleOn(p)
  ? `<div class="price" data-usd="${p.price}"><s style="color:#8a8fa8;font-weight:500;font-size:.62em;margin-right:8px">$${p.was}</s>$${p.price} <span style="display:inline-block;vertical-align:middle;font:700 13px Inter,system-ui,sans-serif;color:#fff;background:#e5376b;border-radius:6px;padding:3px 8px;margin-left:6px">-${pctOff(p)}% · ${saleEndText(lang, p)}</span></div>`
  : `<div class="price">$${priceOf(p)}</div>`;

let FXR = null; // today's approximate KRW/JPY per USD for ko/ja pages
let ORIGIN = '';
const SITEMAP_SIZE = 45000;
// A Polar checkout session is opened only after the visitor's browser runs this small script:
// link checkers, crawlers and scanners that fetch /buy/ links without running JavaScript never create one.
function buyGate(req, url) {
  // A checkout is opened only for a real click on our own site: browsers send Sec-Fetch-User ?1 and
  // Sec-Fetch-Site same-origin for a user-activated navigation. Anything else (crawlers, link checkers,
  // headless renderers that run JavaScript but never click) gets a page with a button and no automatic redirect.
  const h = (k) => (req.headers.get(k) || '').toLowerCase();
  const site = h('sec-fetch-site'), user = h('sec-fetch-user');
  if (user === '?1' && (site === 'same-origin' || site === 'same-site')) return null;
  const go = url.searchParams.get('go'), t = go && parseInt(go, 36);
  if (t && Math.abs(Date.now() - t) < 10 * 60 * 1000) return null; // go is added only by a click handler on our pages
  const u = new URL(url); u.searchParams.delete('go');
  const target = esc(u.pathname + u.search);
  const lg = url.searchParams.get('lang');
  const G = lg === 'ko' ? ['안전한 결제 화면(Polar)으로 이동해요.', '결제 계속하기', '안전한 결제'] : lg === 'ja' ? ['安全な決済ページ（Polar）へ移動します。', 'お支払いに進む', '安全なお支払い'] : ['You are going to our secure checkout (Polar).', 'Continue to checkout', 'Secure checkout'];
  return new Response(`<!doctype html><html lang="${lg === 'ko' || lg === 'ja' ? lg : 'en'}"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${G[2]}</title><link rel="icon" href="/app/favicon-48.png"><style>body{font:16px system-ui,sans-serif;display:grid;place-items:center;min-height:90vh;margin:0;color:#334;background:#f6f6fc;text-align:center}.bx{background:#fff;border:1px solid #e3e3ee;border-radius:18px;padding:30px 26px;max-width:380px;box-shadow:0 8px 30px rgba(40,40,90,.08)}.bx img{width:84px;height:84px}.bx p{margin:10px 0 0;line-height:1.5}.bx small{display:block;margin-top:14px;color:#6b6f86;font-size:13px;line-height:1.5}a{display:inline-block;margin-top:16px;padding:14px 28px;border-radius:12px;background:#4b4fc4;color:#fff;font-weight:700;text-decoration:none}</style></head><body><div class="bx"><img src="/app/icon-192.png" alt="Arttrip Studio"><p><b>🔒 ${G[2]}</b></p><p>${G[0]}</p><a id="go" href="${target}" rel="nofollow">${G[1]}</a><small>${lg === 'ko' ? '카드 정보는 Polar·Stripe가 암호화해 처리하고 저희 사이트에는 저장되지 않아요.' : lg === 'ja' ? 'カード情報はPolar・Stripeが暗号化して処理し、当サイトには保存されません。' : 'Card details are encrypted and processed by Polar & Stripe — never stored on our site.'}<br>arttripstudio.com · hello@arttripstudio.com</small></div><script>document.getElementById('go').addEventListener('click',function(){var t=this.getAttribute('href');this.href=t+(t.indexOf('?')<0?'?':'&')+'go='+Date.now().toString(36);});</script></body></html>`, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex', ...SECH } });
}

const BOT = /bot|crawl|spider|slurp|bingpreview|facebookexternalhit|embedly|quora|pinterest|whatsapp|telegram|lighthouse|headless/i;

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const HCV = 'hv112';
const SECH = { 'strict-transport-security': 'max-age=31536000; includeSubDomains', 'x-content-type-options': 'nosniff', 'referrer-policy': 'strict-origin-when-cross-origin', 'x-frame-options': 'SAMEORIGIN' };
const html = (body, status = 200, extra = {}) => new Response(body, { status, headers: { 'content-type': 'text/html; charset=utf-8', ...SECH, ...extra } });
const xml = (body) => new Response(body, { headers: { 'content-type': 'application/xml; charset=utf-8', 'cache-control': 'public, max-age=3600' } });

export default {
  async fetch(req, env, ctx) {
    if (!env.DB) env = { ...env, DB: memdb }; // no D1 bound yet → bundled data
    const url = new URL(req.url);
    ORIGIN = env.SITE_ORIGIN || url.origin;
    let path = url.pathname.replace(/\/+$/, '') || '/';

    if (url.pathname === '/pi') return pkImg(url, ctx, env);
    { let cm;
      const H = { layout, html, esc, L };
      if ((cm = url.pathname.match(/^\/(?:(?:ko|ja)\/)?custom\/([a-z0-9-]+)\/order$/)) && req.method === 'POST') { const c = customItem(cm[1]); if (c) { const r = await customOrder(req, env, url, c); if (r && r.go) return Response.redirect(r.go, 303); return customPage('en', c, H, (r && r.err) || 'Something went wrong. Please try again.'); } }
      if ((cm = url.pathname.match(/^\/order\/([A-Z0-9]{6,10})\/file\/([a-z0-9]{4,20})$/))) return orderFile(env, url, cm[1], cm[2]);
      if ((cm = url.pathname.match(/^\/order\/([A-Z0-9]{6,10})$/))) { const r = await orderPage(req, env, url, cm[1], H); if (r) return r; }
      if (url.pathname === '/orders') return ownerList(env, url, H);
      if (url.pathname === '/tg/setup') return tgSetup(env, url);
      if ((cm = url.pathname.match(/^\/tg\/hook\/([a-f0-9]{24})$/))) return tgHook(req, env, url, cm[1]); }
    if (url.pathname === '/api/pk/works.json') return pkWorks(env, ctx);
    if (url.pathname === '/api/pk/pins.json') return pkPinFeed(env, url.origin);
    { const fm = url.pathname.match(/^\/feeds\/pins-([a-z]+)\.rss$/); if (fm) return pkPinFeed(env, url.origin, 'rss', fm[1]); }
    if (url.pathname === '/cart/buy' && (BOT.test(req.headers.get('user-agent') || '') || !req.headers.get('user-agent'))) return Response.redirect(url.origin + '/cart', 302);
    if (url.pathname === '/cart/buy') { const g = buyGate(req, url); if (g) return g; }
    if (url.pathname === '/cart/buy') { const r = await pkCartBuy(env, url); const lg = url.searchParams.get('lang'); return r || Response.redirect(url.origin + (lg === 'ko' || lg === 'ja' ? '/' + lg : '') + '/cart', 302); }
    { const bm = url.pathname.match(/^\/buy\/([a-z0-9-]+)$/); if (bm) {
      // crawlers, link previews and prefetches must not open a Polar checkout session
      const ua = req.headers.get('user-agent') || '', pf = (req.headers.get('sec-purpose') || req.headers.get('purpose') || '').toLowerCase();
      if (req.method !== 'GET' || BOT.test(ua) || !ua || /prefetch|prerender/.test(pf)) return new Response(null, { status: 302, headers: { location: '/shop/c/' + bm[1], 'x-robots-tag': 'noindex' } });
      { const g = buyGate(req, url); if (g) return g; }
      const r = await pkBuy(env, bm[1], url); if (r) return r; } }
    { const cm = url.pathname.match(/^\/pk\/svg\/([a-z0-9-]+)\.svg$/); if (cm) return pkCover(env, cm[1]); }
    { const im = url.pathname.match(/^\/pk\/img\/([a-z0-9-]+)\.jpg$/); if (im) { const v = env.VIDS && await env.VIDS.get('pk:img:' + im[1], { type: 'arrayBuffer', cacheTtl: 86400 }); return v ? new Response(v, { headers: { 'content-type': 'image/jpeg', 'cache-control': 'public, max-age=604800', 'access-control-allow-origin': '*' } }) : new Response('not found', { status: 404 }); } }
    if (url.pathname === '/naver621c71ca616c8bce33622a30cd4009ec.html') return new Response('naver-site-verification: naver621c71ca616c8bce33622a30cd4009ec.html', { headers: { 'content-type': 'text/html; charset=utf-8' } });
    if (url.pathname === '/18c26b608ca06adbb90a4027454a1b19.txt') return new Response('18c26b608ca06adbb90a4027454a1b19', { headers: { 'content-type': 'text/plain' } });
    if (url.pathname === '/rss.xml' || url.pathname === '/ko/rss.xml' || url.pathname === '/ja/rss.xml') { const lg = url.pathname.startsWith('/ko') ? 'ko' : url.pathname.startsWith('/ja') ? 'ja' : 'en'; const pre = lg === 'en' ? '' : '/' + lg; const items = (await pkIndex(env)).slice(0, 200); const e = (x) => String(x || '').replace(/&/g, '&amp;').replace(/</g, '&lt;'); const now = new Date().toUTCString();
      return new Response(`<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>${lg === 'ko' ? '아트트립 스튜디오 새 상품' : lg === 'ja' ? 'Arttrip Studio 新着' : 'Arttrip Studio — new products'}</title><link>${url.origin}${pre || '/'}</link><description>${lg === 'ko' ? '명화 달력·플래너·가계부·아크릴화 도안·큰 글씨 퍼즐북' : 'Masterpiece calendars, planners, budget spreadsheets, paint-by-number patterns and large-print puzzle books'}</description><language>${lg}</language><lastBuildDate>${now}</lastBuildDate>${items.map((x) => `<item><title>${e((x[lg] || x.en).name)}</title><link>${url.origin}${pre}/shop/c/${x.s}</link><guid>${url.origin}${pre}/shop/c/${x.s}</guid><pubDate>${now}</pubDate></item>`).join('')}</channel></rss>`, { headers: { 'content-type': 'application/rss+xml; charset=utf-8', 'cache-control': 'public, max-age=3600' } }); }
    if (url.pathname === '/api/pk/indexnow' && req.method === 'POST') return indexNow(req, env, url);
    if (url.pathname === '/api/pk/put') return pkPut(req, env);
    if (url.pathname === '/api/kg/put') { const H = { 'access-control-allow-origin': '*', 'access-control-allow-methods': 'PUT, OPTIONS', 'access-control-allow-headers': 'content-type' }; if (req.method === 'OPTIONS') return new Response(null, { headers: H }); const t = url.searchParams.get('t') || ''; const d = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))).map((b) => b.toString(16).padStart(2, '0')).join(''); const k = url.searchParams.get('k') || ''; if (req.method !== 'PUT' || d !== '70d69004b6b4f2b41420b9ba7ac3a8484993a82c5bb464dafda1be00c3e66d7e' || !/^kr-[a-z0-9-]{1,60}$/.test(k) || !env.VIDS) return new Response('no', { status: 403, headers: H }); const b = await req.arrayBuffer(); if (b.byteLength > 3000000) return new Response('big', { status: 413, headers: H }); await env.VIDS.put('pk:img:' + k, b); return new Response('ok', { headers: H }); }
    if (url.pathname === '/api/pk/paris') return pkParis(req, env);
    // hero motion videos stored in KV (VIDS)
    if (url.pathname.startsWith('/v/') && env.VIDS) {
      const key = url.pathname.slice(3);
      if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('method', { status: 405 });
      const buf = await env.VIDS.get(key, 'arrayBuffer');
      if (!buf) return new Response('not found', { status: 404 });
      const type = key.endsWith('.webm') ? 'video/webm' : key.endsWith('.jpg') ? 'image/jpeg' : 'video/mp4';
      const base = { 'content-type': type, 'accept-ranges': 'bytes', 'cache-control': 'public, max-age=604800' };
      const m = /bytes=(\d*)-(\d*)/.exec(req.headers.get('range') || '');
      if (m) {
        const n = buf.byteLength; let a = m[1] ? +m[1] : n - +m[2]; let b = m[1] && m[2] ? +m[2] : n - 1;
        if (!m[1]) b = n - 1; if (b >= n) b = n - 1;
        return new Response(buf.slice(a, b + 1), { status: 206, headers: { ...base, 'content-range': `bytes ${a}-${b}/${n}`, 'content-length': String(b - a + 1) } });
      }
      return new Response(buf, { headers: { ...base, 'content-length': String(buf.byteLength) } });
    }

    // explicit language choice: ?setlang=ko|en → remember and redirect
    const set = url.searchParams.get('setlang');
    if (set === 'ko' || set === 'en' || set === 'ja' || TR_LANGS[set]) {
      const base = path.replace(/^\/(ko|ja|de|fr|es|zh|hi|id|vi)(?=\/|$)/, '') || '/';
      const to = set === 'en' ? base : '/' + set + (base === '/' ? '' : base);
      return new Response(null, { status: 302, headers: { location: to || '/', 'set-cookie': `lang=${set}; Path=/; Max-Age=31536000; SameSite=Lax` } });
    }

    const pre0 = (path.match(/^\/(ko|ja|de|fr|es|zh|hi|id|vi)(?=\/|$)/) || [])[1];
    const trl = TR_LANGS[pre0] ? pre0 : '';
    const pre = trl ? '' : pre0;
    const isKo = !!pre0;
    const lang = pre || 'en';
    const rest = pre0 ? (path.slice(3) || '/') : path;
    if (lang === 'ko' || lang === 'ja') FXR = await fxRates(env, ctx); // same-day rate; never reset, so a concurrent en request cannot blank it
    if (trl && TR_LITE.has(trl) && TR_PAGES.test(rest) && !trHas(trl, rest)) return new Response(null, { status: 301, headers: { location: rest + url.search } });
    { const mm = rest.match(/^\/shop\/2027-([a-z0-9-]+)-wall-calendar$/); if (mm && CAL_MOVED[mm[1]]) return new Response(null, { status: 301, headers: { location: (pre0 ? '/' + pre0 : '') + '/shop/c/' + CAL_MOVED[mm[1]] } }); }
    if (trl && !TR_PAGES.test(rest)) return Response.redirect(url.origin + rest + url.search, 302);
    if (lang === 'ja' && !JA_PAGES.test(rest)) return Response.redirect(url.origin + rest + url.search, 302);

    // first visit from a Korean browser → Korean page (people only, never crawlers)
    if (!isKo && req.method === 'GET' && !/^\/(sitemap|robots|img|il|p|ph|css|js|api|studio\/)/.test(rest)) {
      const cookie = req.headers.get('cookie') || '';
      const ua = req.headers.get('user-agent') || '';
      const al = req.headers.get('accept-language') || '', bl = /^ko\b/i.test(al) ? 'ko' : (/^ja\b/i.test(al) && JA_PAGES.test(rest)) ? 'ja' : (/^(de|fr|es|zh|hi|id|vi)\b/i.test(al) && TR_PAGES.test(rest)) ? al.slice(0, 2).toLowerCase() : '';
      if (!/(?:^|;\s*)lang=/.test(cookie) && !BOT.test(ua) && bl) {
        return new Response(null, { status: 302, headers: { location: '/' + bl + (rest === '/' ? '' : rest) + url.search, 'set-cookie': `lang=${bl}; Path=/; Max-Age=31536000; SameSite=Lax`, vary: 'Accept-Language' } });
      }
    }

    if (path.startsWith('/ph/')) return photoProxy(path, ctx);

    // cached HTML
    const cache = caches.default;
    const cacheKey = new Request(url.origin + path + url.search + (url.search ? '&' : '?') + '__cv=' + HCV, { method: 'GET' });
    const noCache = /^\/(api|account|cart)/.test(rest);
    if (req.method === 'GET' && env.CACHE_HTML !== 'off' && !noCache) { const hit = await cache.match(cacheKey); if (hit) return hit; }

    let res;
    try { res = await PKREQ.run({ trl }, () => route(rest, url, lang, env, req)); } catch (e) { res = html(`<pre>${esc(e.stack || e)}</pre>`, 500); }
    if (!res) res = await notFound(lang, rest);
    if (trl && res.status === 200 && (res.headers.get('content-type') || '').startsWith('text/html')) {
      const preset = []; try { for (const x of await pkIndex(env)) { const nm = x[trl] && x[trl].name; if (nm && x.en && x.en.name) { preset.push([x.en.name, nm]); preset.push([x.en.name + ' — Arttrip Studio', nm + ' — Arttrip Studio']); } } } catch {}
      // product pages: use the hand-written texts of the product in this language (short, body, contents) when they exist
      try { const mm = rest.match(/^\/shop\/c\/([a-z0-9-]{1,120})$/); const it = mm && await pkItem(env, mm[1]); const a = it && it.en, b = it && it[trl];
        if (a && b) { const nz = (x) => String(x).replace(/\s+/g, ' ').trim(); if (a.short && b.short) preset.push([nz(a.short), b.short]); for (const k of ['body', 'toc']) if (Array.isArray(a[k]) && Array.isArray(b[k])) a[k].forEach((v, i) => { if (v && b[k][i]) preset.push([nz(v), b[k][i]]); }); } } catch {}
      const t = await translatePage(env, trl, await res.text(), ORIGIN, preset);
      const h = t.html.replace('<i class="lb"></i>', '<a class="lang" href="?setlang=en" hreflang="en">English</a>');
      res = html(h, 200, t.complete ? {} : { 'cache-control': 'no-store', 'x-tr': encodeURIComponent(t.info || '').slice(0, 400) });
      if (!t.complete) return res;
    }
    if (!noCache && res.status === 200 && req.method === 'GET' && (res.headers.get('content-type') || '').startsWith('text/html')) {
      res = new Response(res.body, res); res.headers.set('cache-control', 'public, max-age=600'); res.headers.set('vary', 'Accept-Language, Cookie');
      if (env.CACHE_HTML !== 'off') ctx.waitUntil(cache.put(cacheKey, res.clone()));
    }
    return res;
  },
};

async function route(p, url, lang, env, REQ) {
  let m;
  if (p === '/robots.txt') return new Response(`User-agent: Pinterestbot\nUser-agent: Pinterest\nAllow: /pi\nAllow: /p/\nAllow: /shop/\nAllow: /feeds/\nDisallow: /api/\n\nUser-agent: *\nAllow: /\nDisallow: /pi\nDisallow: /api/\nDisallow: /order/\nDisallow: /orders\nDisallow: /tg/\nDisallow: /dl/\nDisallow: /buy/\nDisallow: /checkout\nDisallow: /ko/checkout\nDisallow: /ja/checkout\nDisallow: /cart\nDisallow: /pk/svg/\nCrawl-delay: 5\n\nUser-agent: ClaudeBot\nUser-agent: anthropic-ai\nUser-agent: GPTBot\nUser-agent: CCBot\nUser-agent: Bytespider\nUser-agent: meta-externalagent\nUser-agent: meta-externalfetcher\nUser-agent: FacebookBot\nUser-agent: Amazonbot\nUser-agent: Applebot-Extended\nUser-agent: Google-Extended\nUser-agent: PerplexityBot\nUser-agent: cohere-ai\nUser-agent: Diffbot\nUser-agent: Timpibot\nUser-agent: ImagesiftBot\nUser-agent: omgili\nUser-agent: AhrefsBot\nUser-agent: SemrushBot\nUser-agent: MJ12bot\nUser-agent: DotBot\nUser-agent: BLEXBot\nUser-agent: DataForSeoBot\nUser-agent: PetalBot\nUser-agent: YandexBot\nUser-agent: SeznamBot\nUser-agent: Barkrowler\nUser-agent: serpstatbot\nUser-agent: Sogou\nDisallow: /\n\nSitemap: ${url.origin}/sitemap.xml\n`, { headers: { 'content-type': 'text/plain', 'cache-control': 'public, max-age=3600' } });
  if (p === '/sitemap.xml') return sitemapIndex(url, env);
  if (p === '/feeds/products.xml') return productFeed(url, env);
  if ((m = p.match(/^\/sitemaps\/(art|pages)-(en|ko|ja|de|fr|es|zh|hi|id|vi)-(\d+)\.xml$/))) return sitemapPart(url, env, m[1], m[2], +m[3]);
  if (p === '/api/art.json') return url.searchParams.get('all') ? libData(env) : studioData(url, env);
  if (p === '/api/license' && REQ.method === 'POST') return license(REQ, env);
  if (p === '/api/review') return reviewApi(REQ, env, (paths) => Promise.all(paths.map((pp) => caches.default.delete(new Request(url.origin + pp + '?__cv=' + HCV)))).catch(() => { }));
  if (p === '/api/verses') return verses(url, env);
  if (p === '/api/quotes') return quotesApi(url, env);
  if (p === '/api/lineart') return lineart(url, env);
  if (p === '/api/pk/put') return pkPut(REQ, env);
  if (p === '/api/pk/unlock' && REQ.method === 'POST') return pkUnlock(REQ, env);
  if (p === '/editor') return editor(lang, url);
  if (p.startsWith('/api/ai/')) return aiApi(p, REQ, env);
  if ((m = p.match(/^\/tools\/ai-(coloring|art)$/))) return aiPage(lang, m[1] === 'art' ? 'art' : 'color', { layout, html, L });
  if (p.startsWith('/api/')) return api(p, REQ, env);
  if (p === TOOL_PBN_PATH) return toolPbn(lang, { layout, html, esc, L });
  if (p === '/studio') return studio(lang, env);
  if (p === '/account') return account(lang, env, REQ);
  if (p === '/thanks') return thanks(lang, url);
  if (p === '/') return home(lang, env);
  if (p === '/art') return gallery(lang, env, url, null);
  if ((m = p.match(/^\/art\/theme\/([a-z-]+)$/)) && THEMES[m[1]]) return gallery(lang, env, url, { theme: m[1] });
  if ((m = p.match(/^\/artist\/([a-z0-9-]+)$/))) return gallery(lang, env, url, { artist: m[1] });
  if ((m = p.match(/^\/art\/([a-z0-9-]+)$/))) return artwork(lang, env, m[1]);
  if (p === '/collections') return collections(lang);
  if ((m = p.match(/^\/collections\/(architecture|landscape)$/))) return photoGallery(lang, m[1]);
  if (p === '/originals') return originals(lang);
  if (p === '/illustrations') return illus(lang, null);
  if ((m = p.match(/^\/illustrations\/([a-z-]+)$/)) && IL_CATS[m[1]]) return illus(lang, m[1]);
  if (p === '/stories') return storiesIndex(lang);
  if ((m = p.match(/^\/stories\/([a-z0-9-]+)$/)) && STORY_BY[m[1]]) return story(lang, env, STORY_BY[m[1]]);
  if (p === '/christmas' || p === '/new-year') { const r = await pkSeason(lang, env, p === '/christmas' ? 'christmas' : 'new-year', { layout, html, esc, L, T }); if (r) return r; }
  if (p === '/shop') return shop(lang, await pkShopTop(lang, env, { L, esc }), await pkKidsCards(lang, env, { L, esc }));
  if (p === '/cart') return cartPage(lang);
  if (p === '/checkout') return pkCheckout(lang, env, url, { layout, html, esc, L });
  if (p === '/cart/done') return pkCartDone(lang, env, url, { layout, html, esc, L });
  if ((p === '/custom' || p.startsWith('/custom/')) && lang !== 'en') return new Response(null, { status: 301, headers: { location: p } });
  if (p === '/custom') return customHub(lang, { layout, html, esc, L });
  if ((m = p.match(/^\/custom\/([a-z0-9-]+)$/)) && customItem(m[1])) return customPage(lang, customItem(m[1]), { layout, html, esc, L });
  if (p === '/shop/c') return pkList(lang, env, url, { layout, html, esc, L, T });
  if ((m = p.match(/^\/shop\/c\/([a-z0-9-]+)$/))) return pkPage(lang, env, m[1], { layout, html, esc, L, T });
  if ((m = p.match(/^\/dl\/([a-z0-9-]+)$/))) { const u = await currentUser(REQ, env).catch(() => null); return pkDownload(lang, env, m[1], { layout, html, esc, L, T, member: !!(u && u.plan === 'member') }); }
  if ((m = p.match(/^\/shop\/2027-([a-z0-9-]+)-wall-calendar$/)) && CAL_MOVED[m[1]]) return new Response(null, { status: 301, headers: { location: L(lang, '/shop/c/' + CAL_MOVED[m[1]]) } });
  if ((m = p.match(/^\/shop\/([a-z0-9-]+)$/))) return product(lang, env, m[1]);
  if (p === '/pricing') return pricing(lang, env);
  if (['/about', '/license', '/privacy', '/terms', '/contact'].includes(p)) return info(lang, p.slice(1));
  return null;
}

// ---------- layout ----------
const L = (lang, p) => (lang === 'en' ? p : '/' + lang + (p === '/' ? '' : p));
const JA_INDEX = /^\/(shop\/c(\/[a-z0-9-]+)?)$/;
const JA_PAGES = /^\/($|christmas$|cart(\/done)?$|checkout$|new-year$|tools\/photo-paint-by-number$|shop(\/c(\/[a-z0-9-]+)?)?$|dl\/[a-z0-9-]+$|pricing$|about$|license$|privacy$|terms$|tools\/ai-(coloring|art)$)/;
function layout(lang, { title, desc, path, body, img, jsonld, head = '', noindex = false, jaReady = false }) {
  const t = T[lang]; const tx = (e, k, j) => (lang === 'ko' ? k : lang === 'ja' ? j : e);
  const enUrl = ORIGIN + path, koUrl = ORIGIN + '/ko' + (path === '/' ? '' : path), jaUrl = ORIGIN + '/ja' + (path === '/' ? '' : path), jaOk = jaReady || JA_INDEX.test(path);
  if (lang === 'ja' && !jaOk) noindex = true;
  const langs = [['en', 'English'], ['ko', '한국어'], ['ja', '日本語']].filter(([c]) => c !== lang);
  const nav = [['shop', '/shop'], ['col', '/collections'], ['studio', '/studio'], ['pricing', '/pricing']].map(([k, href]) => `<a href="${L(lang, href)}">${t.nav[k]}</a>`).join('');
  return `<!DOCTYPE html><html lang="${lang}"><head><meta charset="utf-8"><meta name="naver-site-verification" content="a74a8b4192ac3a91a0f6ae4348f92390c8987c8e"><meta name="p:domain_verify" content="70c0cad26607126f64df6e33ef73e8ce"/><meta name="viewport" content="width=device-width,initial-scale=1">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-7XNEVZZ06X"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','G-7XNEVZZ06X');</script>
<title>${esc(title)}</title><meta name="description" content="${esc(desc)}">
<link rel="canonical" href="${lang === 'ko' ? koUrl : lang === 'ja' ? jaUrl : enUrl}"><link rel="alternate" hreflang="en" href="${enUrl}"><link rel="alternate" hreflang="ko" href="${koUrl}">${jaOk ? `<link rel="alternate" hreflang="ja" href="${jaUrl}">` : ''}${TR_PAGES.test(path) ? Object.keys(TR_LANGS).filter((c) => trHas(c, path)).map((c) => `<link rel="alternate" hreflang="${c}" href="${ORIGIN}/${c}${path === '/' ? '' : path}">`).join('') : ''}<link rel="alternate" hreflang="x-default" href="${enUrl}">
<meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(desc)}">${img ? `<meta property="og:image" content="${esc(ORIGIN + img)}">` : ''}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Inter:wght@400;500;600&family=Noto+Sans+KR:wght@400;500;700${lang === 'ja' ? '&family=Noto+Sans+JP:wght@400;500;700' : ''}&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/site.css?v=hv20">${NAV_CSS}<link rel="manifest" href="/app/manifest.webmanifest?v=2"><meta name="theme-color" content="#f8f9fd"><link rel="icon" type="image/png" sizes="48x48" href="/app/favicon-48.png?v=2"><link rel="apple-touch-icon" href="/app/apple-touch-icon.png?v=2"><meta name="apple-mobile-web-app-title" content="Arttrip">${head}${noindex ? '<meta name="robots" content="noindex">' : ''}${jsonld ? `<script type="application/ld+json">${JSON.stringify(jsonld).replace(/</g, '\\u003c')}</script>` : ''}</head>
<body class="${lang}">${saleBanner(lang, L)}<header class="top"><div class="wrap bar"><a class="logo" href="${L(lang, '/')}">Arttrip<span>Studio</span></a>${needButton(lang)}<nav>${nav}</nav>
<button type="button" class="appdl" hidden>${tx('Get app', '앱 받기', 'アプリ')}</button><a class="cartic" href="${L(lang, '/cart')}" aria-label="${tx('Cart', '장바구니', 'カート')}"><svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 4h2l2.4 11h11L21 7H6"/><circle cx="9" cy="19" r="1.5"/><circle cx="17" cy="19" r="1.5"/></svg><span class="cb" hidden></span></a><a class="acct" href="${L(lang, '/account')}" aria-label="${t.nav.myAccount}"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg></a>${lang === 'en' ? '<i class="lb"></i>' : '<a class="lang" href="?setlang=en" hreflang="en">English</a>'}</div><form class="msch" action="${L(lang, '/shop/c')}" role="search"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg><input id="msq" type="search" name="q" placeholder="${tx('Search art & patterns', '명화, 도안, 퍼즐북 검색', '名画・ぬりえを検索')}" aria-label="${tx('Search', '검색', '検索')}"><button type="submit">${tx('Search', '검색', '検索')}</button></form>${catBar(lang, L)}</header>${needDrawer(lang, L)}
<main>${body}</main>
<footer class="foot"><div class="wrap"><div class="fl"><a class="logo" href="${L(lang, '/')}">Arttrip<span>Studio</span></a><p>${esc(t.footer)}</p><p><button type="button" class="appdl appdl-f" hidden>${tx('Install the Arttrip app', '아트트립 앱 설치하기', 'Arttripアプリをインストール')}</button></p><p class="fsoc" style="display:flex;gap:14px;flex-wrap:wrap"><a href="https://www.youtube.com/channel/UCD5LjkSsI4yMD0PlSfLyBTA" rel="me noopener" target="_blank">YouTube</a><a href="https://www.instagram.com/arttripstudio/" rel="me noopener" target="_blank">Instagram</a><a href="https://www.pinterest.com/arttripstudio/" rel="me noopener" target="_blank">Pinterest</a></p><p class="flang">${[['en', 'English'], ['ko', '한국어'], ['ja', '日本語'], ...Object.entries(TR_NAMES)].map(([c, n]) => `<a href="?setlang=${c}" hreflang="${c}">${n}</a>`).join(' · ')}</p></div>
<div class="fr"><a href="${L(lang, '/tools/ai-art')}">${lang === 'ko' ? 'AI 그림 만들기' : lang === 'ja' ? 'AIアート' : 'AI art maker'}</a><a href="${L(lang, '/tools/ai-coloring')}">${lang === 'ko' ? 'AI 컬러링 도안' : lang === 'ja' ? 'AIぬりえ' : 'AI coloring pages'}</a><a href="${L(lang, TOOL_PBN_PATH)}">${lang === 'ko' ? '사진으로 번호 도안' : lang === 'ja' ? '写真で数字ぬりえ' : 'Photo to paint-by-number'}</a><a href="${L(lang, '/stories')}">${t.nav.stories}</a><a href="${L(lang, '/originals')}">${t.nav.illus}</a>${['about', 'contact', 'terms', 'privacy', 'license'].map((k) => `<a href="${L(lang, '/' + k)}">${k === 'contact' ? tx('Contact', '문의하기', 'お問い合わせ') : k === 'terms' ? tx('Terms & Refunds', '약관·환불', '規約・返金') : t[k]}</a>`).join('')}</div></div></footer>
<nav class="tabbar" aria-label="${tx('Main menu', '주 메뉴', 'メインメニュー')}"><a href="${L(lang, '/')}"${path === '/' ? ' aria-current="page"' : ''}><svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 11 12 4l9 7v9h-6v-6H9v6H3z"/></svg>${tx('Home', '홈', 'ホーム')}</a><a href="${L(lang, '/shop')}"${path.startsWith('/shop') ? ' aria-current="page"' : ''}><svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/></svg>${tx('Shop', '카테고리', 'カテゴリー')}</a><label for="msq"><svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>${tx('Search', '검색', '検索')}</label><a href="${L(lang, '/studio')}"${path.startsWith('/studio') || path.startsWith('/editor') ? ' aria-current="page"' : ''}><svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m13 7 4 4"/></svg>${tx('Studio', '스튜디오', 'スタジオ')}</a><a href="${L(lang, '/account')}"${path.startsWith('/account') || path.startsWith('/pricing') ? ' aria-current="page"' : ''}><svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>${tx('My', '마이', 'マイ')}</a></nav><script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href*="/buy/"],a[href*="/cart/buy"]');if(!a)return;var h=a.getAttribute('href').replace(/([?&])go=[^&]*&?/,'$1').replace(/[?&]$/,'');a.setAttribute('href',h+(h.indexOf('?')<0?'?':'&')+'go='+Date.now().toString(36));},true);</script><script>(function(){var H=['openaccess-cdn.clevelandart.org','images.metmuseum.org','media.nga.gov','upload.wikimedia.org'];function R(i){var s=i.getAttribute('src')||'';var k=Math.max(s.lastIndexOf('?rt='),s.lastIndexOf('&rt='));var o=k>0?s.slice(0,k):s;var b=i.dataset.rb;if(b&&o!==b&&o.indexOf('/pi?u=')!==0){i.dataset.rt=0}if(!b||o!==b&&o.indexOf('/pi?u=')!==0)i.dataset.rb=o;var n=+(i.dataset.rt||0);if(n>=2)return;var d=H.some(function(h){return o.indexOf('https://'+h+'/')===0});var m=o.charAt(0)==='/'&&o.charAt(1)!=='/';if(!d&&!m)return;i.dataset.rt=n+1;setTimeout(function(){i.src=(n===0&&d)?'/pi?u='+encodeURIComponent(o):o+(o.indexOf('?')<0?'?':'&')+'rt='+(n+1);},700*(n+1));}document.addEventListener('error',function(e){if(e.target&&e.target.tagName==='IMG')R(e.target)},true);[].forEach.call(document.images,function(i){if(i.complete&&!i.naturalWidth&&i.getAttribute('src'))R(i)});})();</script><script src="/js/site.js?v=3" defer></script>${FXR && (lang === 'ko' || lang === 'ja') ? fxScript(lang, FXR) : ''}</body></html>`;
}

function cartPage(lang) {
  const tx = (e, k, j) => (lang === 'ko' ? k : lang === 'ja' ? j : e);
  const S = { empty: tx('Your cart is empty.', '장바구니가 비어 있어요.', 'カートは空です。'), del: tx('Remove', '삭제', '削除'), total: tx('Total', '합계', '合計'), buy: tx('Checkout', '주문하기', '購入手続きへ'), n: tx(' items', '개', '点'), note: tx('Secure payment by Polar (card, Apple Pay, Google Pay). The payment page shows “Arttrip Studio Cart Order” with this total; right after payment you get a page with a download link for every item — bookmark it to download again later.', '결제는 안전한 결제 대행사 Polar에서 진행돼요(카드·Apple Pay·Google Pay, 미국 달러). 결제 화면에는 “Arttrip Studio Cart Order”와 이 합계 금액이 보이고, 결제가 끝나면 상품마다 다운로드 링크가 있는 페이지가 바로 열려요. 그 페이지를 저장해 두면 나중에 다시 받을 수 있어요.', 'お支払いは安全な決済代行サービスPolarで行います（カード・Apple Pay・Google Pay、米ドル）。決済画面には「Arttrip Studio Cart Order」とこの合計金額が表示されます。お支払い後すぐに、すべての商品のダウンロードリンクがあるページが開きます。ブックマークすると後で再ダウンロードできます。') };
  const body = `<style>.cart{max-width:720px}.ci{display:flex;gap:14px;align-items:center;padding:12px 0;border-bottom:1px solid var(--line)}.ci img{width:76px;height:76px;object-fit:cover;border-radius:10px;background:var(--soft);flex:none}.ci a.nm{flex:1;font-weight:600;line-height:1.35}.ci b{white-space:nowrap}.ci button{border:1px solid var(--line);background:#fff;border-radius:8px;height:36px;padding:0 10px;font:inherit;font-size:13px;cursor:pointer}.csum{display:flex;justify-content:space-between;align-items:center;margin:18px 0;font-size:18px}.csum b{font-size:24px;color:#e5376b}.cgo{display:flex;align-items:center;justify-content:center;height:52px;border-radius:12px;background:var(--acc);color:#fff;font-weight:700;font-size:17px}.cnote{font-size:13px;color:#6b6f86;line-height:1.5;margin:10px 2px 0}.csum b{display:flex;flex-direction:column;align-items:flex-end}.ci b{display:flex;flex-direction:column;align-items:flex-end}.cmem{display:block;margin-top:14px;padding:14px 16px;border-radius:12px;background:var(--soft);font-size:14px}</style>
<section class="wrap sec cart"><h1>${tx('Cart', '장바구니', 'カート')}</h1><div id="cl"></div>
<a class="cmem" href="${L(lang, '/pricing')}">${tx('Subscribers download every item free — no cart needed. See plans →', '구독 회원은 장바구니 없이 모든 상품을 무료로 받아요. 구독 보기 →', '会員はすべての商品を無料でダウンロードできます。プランを見る →')}</a></section>
<script>(function(){var S=${JSON.stringify(S)},el=document.getElementById('cl'),lg=${JSON.stringify(lang)};function get(){try{return JSON.parse(localStorage.getItem('atcart')||'[]')}catch(e){return[]}}function set(c){try{localStorage.setItem('atcart',JSON.stringify(c))}catch(e){}window.atCartBadge&&atCartBadge()}function e(t){return String(t).replace(/[&<>"']/g,function(c){return'&#'+c.charCodeAt(0)+';'})}
function draw(){var c=get();if(!c.length){el.innerHTML='<p class="sub">'+S.empty+'</p>';return}var t=0;el.innerHTML=c.map(function(x,i){t+=Math.round(x.p*100);return'<div class="ci"><img src="'+e(x.i)+'" alt=""><a class="nm" href="'+e(x.h)+'">'+e(x.n)+'</a><b data-usd="'+e(x.p)+'">$'+e(x.p)+'</b><button type="button" data-i="'+i+'">'+S.del+'</button></div>'}).join('')+'<div class="csum"><span>'+S.total+' ('+c.length+S.n+')</span><b data-usd="'+(t/100).toFixed(2)+'">$'+(t/100).toFixed(2)+'</b></div><a class="cgo" rel="nofollow" href="/cart/buy?lang='+lg+'&s='+c.map(function(x){return encodeURIComponent(x.s)}).join(',')+'">'+S.buy+'</a>'+'<p class="cnote">'+S.note+'</p>';window.atFx&&atFx(el)}
el.addEventListener('click',function(ev){var b=ev.target.closest('button[data-i]');if(!b)return;var c=get();c.splice(+b.dataset.i,1);set(c);draw()});draw()})();</script>`;
  return html(layout(lang, { title: tx('Cart', '장바구니', 'カート') + ' — Arttrip Studio', desc: '', path: '/cart', body, noindex: true }));
}

// ---------- data helpers ----------
const tl = (a, lang) => (lang === 'ko' && a.title_ko ? a.title_ko : a.title);
const al = (a, lang) => (lang === 'ko' && a.artist_ko ? a.artist_ko : a.artist);
function tile(a, lang) {
  return `<a class="tile" href="${L(lang, '/art/' + a.slug)}"><div class="ph" style="aspect-ratio:${a.w}/${a.h}"><img src="/img/${a.id}.jpg" alt="${esc(tl(a, lang))} — ${esc(al(a, lang))}" loading="lazy" decoding="async" width="${a.w}" height="${a.h}"></div><b>${esc(tl(a, lang))}</b><span>${esc(al(a, lang))}</span></a>`;
}
async function all(env, sql, ...args) { return (await env.DB.prepare(sql).bind(...args).all()).results; }
async function one(env, sql, ...args) { return env.DB.prepare(sql).bind(...args).first(); }

// ---------- pages ----------
const HERO_HI = 'https://upload.wikimedia.org/wikipedia/commons/thumb/7/73/Auguste_Renoir_-_Young_Girls_at_the_Piano_-_Google_Art_Project.jpg/1920px-Auguste_Renoir_-_Young_Girls_at_the_Piano_-_Google_Art_Project.jpg';
const seasonStrip = (lang) => { const ko = lang === 'ko', ja = lang === 'ja'; const a = (p, e, k, j, bg) => `<a href="${L(lang, p)}" style="flex:1 1 240px;display:block;padding:18px 20px;border-radius:16px;background:${bg};color:#fff;text-decoration:none;font-weight:700;font-size:18px">${ko ? k : ja ? j : e} →</a>`; return `<section class="wrap" style="margin-top:22px"><div style="display:flex;gap:12px;flex-wrap:wrap">${a('/christmas', '🎄 Christmas printables', '🎄 크리스마스 인쇄물', '🎄 クリスマスのプリント', 'linear-gradient(135deg,#7a1f2b,#b8323f)')}${a('/new-year', '✨ New Year 2027 printables', '✨ 2027 새해 인쇄물', '✨ 2027年 新年のプリント', 'linear-gradient(135deg,#2c2f7a,#5a4fc4)')}</div></section>`; };
async function home(lang, env) {
  const t = T[lang];
  const feat = await all(env, "SELECT * FROM artworks WHERE id IN ('89503','87088','14598','100829','33406','16617','59927','16549') ");
  const hero = feat.find((a) => a.id === '89503') || feat[0];
  const counts = await all(env, 'SELECT theme, COUNT(*) n, MIN(id) id FROM artworks GROUP BY theme ORDER BY n DESC');
  const cover = await all(env, "SELECT theme, id FROM artworks WHERE id IN (SELECT MIN(id) FROM artworks GROUP BY theme)");
  const covers = { ...Object.fromEntries(cover.map((c) => [c.theme, c.id])), birds: '222003', horses: '97890' };
  const total = counts.reduce((s, c) => s + c.n, 0);
  const ko = lang === 'ko', ja = lang === 'ja';
  const rail = (list) => `<div class="rail">${list.map((p) => productCard(p, lang)).join('')}</div>`;
  const pick = (id) => feat.find((a) => a.id === id) || feat[0];
  const side = [pick('87088'), pick('14598')];
  const bento = [
    ['b1', L(lang, '/shop') + '#calendars', '/p/calendar-renoir-sisters.jpg', ko ? '명화 달력 2027' : ja ? '名画カレンダー2027' : '2027 art calendars', ko ? '화가 15명 · A4와 레터' : ja ? '画家15人 · A4とレター' : '15 artists · A4 and Letter'],
    ['b2', L(lang, '/shop/masterpiece-junk-journal-art-paper-kit'), '/p/art-paper-kit.jpg', ko ? '아트페이퍼 키트' : ja ? 'アートペーパーキット' : 'Art paper kit', ko ? '정크저널 14종 + 편집기' : ja ? 'ジャンクジャーナル用紙14種＋エディター' : '14 junk journal papers + editor'],
    ['b3', L(lang, '/editor') + '?tpl=exhibit&new=1', `/img/${side[1].id}.jpg`, ko ? '명화 포스터' : ja ? '名画ポスター' : 'Masterpiece posters', ko ? 'A3부터 24×36인치까지' : ja ? 'A3から24×36インチまで' : 'A3 up to 24×36 in'],
    ['b4', L(lang, '/originals'), '/p/cafe-girl-clipart.jpg', ko ? '아트트립 오리지널' : ja ? 'Arttripオリジナル' : 'Arttrip Originals', ko ? '일러스트 · 패턴 · 글씨' : ja ? 'イラスト · パターン · 文字' : 'Illustration · pattern · lettering'],
  ].map(([c, href, img, h, d]) => `<a class="bx ${c}" href="${href}"><img src="${img}" alt="" loading="lazy"><span><b>${esc(h)}</b><i>${esc(d)}</i></span></a>`).join('');
  const rows = await pkHomeRows(lang, env, { L, esc });
  const slides = await pkSlides(lang, env);
  const body = `${homeTop(lang, L, esc, slides)}<p class="wrap small" style="margin-top:-14px;color:#6e6e73">${esc(t.heroSub)}</p>
${seasonStrip(lang)}
${rows}
<section class="wrap sec"><div class="sh"><h2>${t.products}</h2><a href="${L(lang, '/shop')}">${t.nav.shop} →</a></div>${rail(PRODUCTS.filter((p) => !isOrig(p) && !['artist-calendars', 'puzzles', 'coloring', 'paint-by-numbers'].includes(p.cat)))}</section>
<section class="wrap sec"><div class="sh"><h2>${ko ? '화가별 명화 달력 2027' : ja ? '画家別名画カレンダー2027' : 'Artist calendars 2027'}</h2><a href="${L(lang, '/shop')}#calendars">${ko ? '15명 모두 보기' : ja ? '15人すべて見る' : 'All 15 artists'} →</a></div>${rail(PRODUCTS.filter((p) => p.cat === 'artist-calendars'))}</section>
<section class="wrap sec"><div class="edcta"><div><span class="eyebrow">${ko ? '아트트립 편집기' : ja ? 'Arttripエディター' : 'Arttrip Editor'}</span><h2>${ko ? '사고 나서도 내 마음대로' : ja ? '購入後も自由にアレンジ' : 'Make it yours after you buy'}</h2><p>${ko ? '내 사진, 글꼴 19종, 빈티지 종이, 12개월 달력 자동 만들기. 브라우저에서 바로 꾸미고 인쇄용 PDF로 받아요.' : ja ? '自分の写真、19種のフォント、ヴィンテージ紙、ワンクリックで12か月カレンダー。ブラウザでデザインして印刷用PDFをダウンロード。' : 'Your photos, 19 fonts, vintage paper and one-click 12-month calendars. Design in the browser, download a print-ready PDF.'}</p><a class="pill lt" href="${L(lang, '/editor')}?new=1">${ko ? '무료로 열어 보기' : ja ? '無料で開いてみる' : 'Try it free'}</a></div><img src="/p/art-paper-kit.jpg" alt="" loading="lazy"></div></section>
<section class="wrap sec"><div class="sh"><h2>${ko ? '아트트립 오리지널' : ja ? 'Arttripオリジナル' : 'Arttrip Originals'}</h2><a href="${L(lang, '/originals')}">${ko ? '모두 보기' : ja ? 'すべて見る' : 'See all'} →</a></div>${rail(PRODUCTS.filter(isOrig))}</section>
${colStrip(lang)}
<section class="wrap sec"><div class="sh"><h2>${t.themes}</h2><a href="${L(lang, '/art')}">${t.allArt} (${total}) →</a></div>
<div class="themes">${counts.map((c) => `<a class="theme" href="${L(lang, '/art/theme/' + c.theme)}"><img src="/img/${covers[c.theme]}.jpg" alt="" loading="lazy"><b>${esc(THEMES[c.theme]?.[lang] || c.theme)}</b><span>${c.n} ${ko ? '점' : ja ? '点' : 'artworks'}</span></a>`).join('')}</div></section>`;
  const homeLd = { '@context': 'https://schema.org', '@type': 'WebPage', name: `${t.site} — ${t.tagline}`, url: 'https://arttripstudio.com' + L(lang, '/'), primaryImageOfPage: { '@type': 'ImageObject', url: 'https://arttripstudio.com/pi?u=' + encodeURIComponent(HERO_HI), width: 1920, height: 2537, caption: 'Pierre-Auguste Renoir, Two Young Girls at the Piano' }, publisher: { '@type': 'Organization', name: 'Arttrip Studio', url: 'https://arttripstudio.com' } };
  return html(layout(lang, { title: `${t.site} — ${t.tagline}`, desc: t.heroSub, path: '/', body, img: '/pi?u=' + encodeURIComponent(HERO_HI), jsonld: homeLd }));
}

async function gallery(lang, env, url, f) {
  const t = T[lang]; const page = Math.max(1, parseInt(url.searchParams.get('page') || '1', 10));
  let where = '1=1', args = [], title = t.allArt, path = '/art', h1 = t.allArt, intro = '';
  if (f?.theme) { where = 'theme = ?'; args = [f.theme]; h1 = THEMES[f.theme][lang]; path = '/art/theme/' + f.theme; title = lang === 'ko' ? `${h1} 명화 모음 — 인쇄용 고해상도` : `${h1} — Public-Domain Masterpieces to Print`;
    intro = lang === 'ko' ? `${h1}을(를) 주제로 한 저작권 없는 명화 모음이에요. 작품을 눌러 색상 팔레트를 보고, 달력·카드·포스터로 만들어 보세요.` : `Public-domain ${h1.toLowerCase()} masterpieces. Open any artwork for its colour palette, details and printable products.`; }
  if (f?.artist) { where = 'artist_slug = ?'; args = [f.artist]; path = '/artist/' + f.artist; }
  const total = (await one(env, `SELECT COUNT(*) n FROM artworks WHERE ${where}`, ...args)).n;
  if (!total) return null;
  const rows = await all(env, `SELECT * FROM artworks WHERE ${where} ORDER BY CASE WHEN title_ko <> '' THEN 0 ELSE 1 END, rowid LIMIT ? OFFSET ?`, ...args, PER_PAGE, (page - 1) * PER_PAGE);
  if (!rows.length) return null;
  if (f?.artist) { h1 = al(rows[0], lang); title = lang === 'ko' ? `${h1} 작품 모음 — 고해상도 명화` : `${h1} — Artworks in High Resolution`;
    intro = lang === 'ko' ? `${h1}의 퍼블릭 도메인 작품 ${total}점이에요.` : `${total} public-domain works by ${h1}.`; }
  const pages = Math.ceil(total / PER_PAGE);
  const q = (n) => (n > 1 ? `?page=${n}` : '');
  const pager = pages > 1 ? `<nav class="pager">${page > 1 ? `<a href="${L(lang, path)}${q(page - 1)}">‹ ${t.prev}</a>` : ''}<span>${t.page} ${page} / ${pages}</span>${page < pages ? `<a href="${L(lang, path)}${q(page + 1)}">${t.next} ›</a>` : ''}</nav>` : '';
  const chips = Object.keys(THEMES).map((k) => `<a href="${L(lang, '/art/theme/' + k)}" aria-current="${f?.theme === k}">${esc(THEMES[k][lang])}</a>`).join('');
  const body = `<section class="wrap sec"><span class="lbl">${lang === 'ko' ? '컬렉션' : 'Collection'}</span><h1>${esc(h1)}</h1>${intro ? `<p class="sub">${esc(intro)}</p>` : ''}
<div class="chips">${chips}</div>${(() => { const cal = f?.artist && PRODUCTS.find((p) => p.artist_slug === f.artist); return cal ? `<a class="promo" href="${L(lang, '/shop/' + cal.slug)}"><img src="${cal.img}" alt="" loading="lazy"><span><b>${esc(cal[lang].name)}</b><em>${esc(cal[lang].short)} · $${cal.price}</em></span></a>` : ''; })()}<p class="small">${total} ${lang === 'ko' ? '점' : 'artworks'}</p><div class="masonry">${rows.map((a) => tile(a, lang)).join('')}</div>${pager}</section>`;
  return html(layout(lang, { title: page > 1 ? `${title} — ${t.page} ${page}` : title, desc: intro || title, path: path + q(page), body, img: `/img/${rows[0].id}.jpg` }));
}

const MEDIUM_KO = [[/oil on canvas/i, '캔버스에 유채'], [/oil on panel|oil on wood/i, '목판에 유채'], [/oil on board/i, '보드에 유채'], [/color woodblock print|colour woodblock print/i, '다색 목판화'],
  [/woodblock print/i, '목판화'], [/watercolor|watercolour/i, '수채'], [/tempera/i, '템페라'], [/pastel/i, '파스텔'], [/etching/i, '에칭'], [/engraving/i, '판화(인그레이빙)'],
  [/albumen print/i, '알부민 프린트'], [/gelatin silver/i, '젤라틴 실버 프린트'], [/silk/i, '비단'], [/cotton/i, '면직물'], [/linen/i, '리넨'], [/charcoal/i, '목탄'], [/graphite/i, '흑연'], [/ink/i, '먹·잉크']];
const batchim = (w) => { for (let i = w.length - 1; i >= 0; i--) { const c = w.charCodeAt(i); if (c >= 0xac00 && c <= 0xd7a3) return (c - 0xac00) % 28 !== 0; if (/[0-9]/.test(w[i])) return '013678'.includes(w[i]); } return true; };
const iyo = (w) => w + (batchim(w) ? '이에요' : '예요');
const ro = (w) => { const c = w.charCodeAt(w.length - 1); const rieul = c >= 0xac00 && c <= 0xd7a3 && (c - 0xac00) % 28 === 8; return w + (batchim(w) && !rieul ? '으로' : '로'); };
function describe(a, lang, pal) {
  const kind = (a.kind || '').toLowerCase();
  const cols = [...new Set(pal.map((h) => colorName(h, lang)))].slice(0, 4);
  if (lang === 'ko') {
    const k = T.ko.kindLabel(a.kind) || '작품';
    const med = (MEDIUM_KO.find(([rx]) => rx.test(a.medium || '')) || [])[1];
    return [`「${tl(a, 'ko')}」${batchim(tl(a, 'ko')) ? '은' : '는'} ${al(a, 'ko')}의 ${a.date ? `${ro(k)}, 제작 연도는 ${iyo(/\d$/.test(a.date) ? a.date + '년' : a.date)}` : iyo(k)}.${med ? ` 재료는 ${iyo(med)}.` : ''}`,
      `원본은 시카고 미술관이 소장하고 있으며, 저작권이 없는 퍼블릭 도메인(CC0) 이미지로 공개되어 있어요. 이 그림의 주요 색은 ${iyo(cols.join(', '))}.`];
  }
  return [`${a.title} is a ${kind || 'work'} by ${a.artist}${a.date ? `, dated ${a.date}` : ''}.${a.medium ? ` Medium: ${a.medium}.` : ''}`,
    `The original is in the collection of the Art Institute of Chicago, which has released this image into the public domain (CC0). Its main colours are ${cols.join(', ')}.`];
}

async function artwork(lang, env, slug) {
  const t = T[lang];
  const a = await one(env, 'SELECT * FROM artworks WHERE slug = ?', slug);
  if (!a) return null;
  const pal = JSON.parse(a.palette || '[]');
  const same = await all(env, 'SELECT * FROM artworks WHERE artist_slug = ? AND id <> ? LIMIT 8', a.artist_slug, a.id);
  const rel = await all(env, 'SELECT * FROM artworks WHERE theme = ? AND id <> ? AND artist_slug <> ? ORDER BY ((CAST(id AS INTEGER) * 2654435761) % 1000) LIMIT 8', a.theme, a.id, a.artist_slug);
  const title = tl(a, lang), artist = al(a, lang);
  const d = describe(a, lang, pal);
  const mk = ['calendar', 'card', 'poster', 'wallpaper'].map((k) => `<a class="mk" href="${L(lang, "/studio")}?tool=${{ calendar: 'wallcal', card: 'card', poster: 'poster', wallpaper: 'wallpaper' }[k]}&art=${a.id}">${t.make[k]}</a>`).join('');
  const body = `<section class="wrap sec art">
<nav class="crumb"><a href="${L(lang, '/art')}">${t.nav.art}</a> › <a href="${L(lang, '/art/theme/' + a.theme)}">${esc(THEMES[a.theme]?.[lang] || a.theme)}</a></nav>
<div class="agrid"><figure class="big" style="aspect-ratio:${a.w}/${a.h}"><img src="/img/${a.id}.jpg" alt="${esc(title)} — ${esc(artist)}" width="${a.w}" height="${a.h}"></figure>
<div class="meta"><span class="lbl">${esc(t.kindLabel(a.kind) || '')}${a.date ? ' · ' + esc(a.date) : ''}</span><h1>${esc(title)}</h1>
<p class="by"><a href="${L(lang, '/artist/' + a.artist_slug)}">${esc(artist)}</a></p>${lang === 'ko' && a.title_ko ? `<p class="small orig">${esc(a.title)}</p>` : ''}
${d.map((x) => `<p>${esc(x)}</p>`).join('')}
<h2 class="h3">${t.palette}</h2><div class="pal">${pal.map((h) => `<button type="button" data-copy="${h}" style="--c:${h}"><i></i><span>${h}</span></button>`).join('')}</div><p class="small">${t.paletteHint}</p>
<h2 class="h3">${t.useIt}</h2><p class="small">${t.useItSub}</p><div class="mks">${mk}</div>
<div class="dl"><b>${t.download}</b><p class="small">${t.downloadSub}</p><a class="pill" href="${L(lang, '/pricing')}">${t.subscribe}</a></div>
<table class="tbl"><tr><th>${t.artist}</th><td>${esc(artist)}</td></tr>${a.date ? `<tr><th>${t.date}</th><td>${esc(a.date)}</td></tr>` : ''}${a.medium ? `<tr><th>${t.medium}</th><td>${esc(lang === 'ko' ? ((MEDIUM_KO.find(([rx]) => rx.test(a.medium)) || [])[1] || a.medium) : a.medium)}</td></tr>` : ''}<tr><th>${t.source}</th><td>${t.sourceText}${a.credit ? `<br><span class="small">${esc(a.credit)}</span>` : ''}</td></tr></table></div></div>
${same.length ? `<div class="sh"><h2>${t.sameArtist}${lang === 'ko' ? '' : ' ' + esc(a.artist)}</h2></div><div class="masonry">${same.map((x) => tile(x, lang)).join('')}</div>` : ''}
${rel.length ? `<div class="sh"><h2>${t.related}</h2></div><div class="masonry">${rel.map((x) => tile(x, lang)).join('')}</div>` : ''}</section>`;
  const jsonld = { '@context': 'https://schema.org', '@type': 'VisualArtwork', name: a.title, alternateName: a.title_ko || undefined, creator: { '@type': 'Person', name: a.artist }, dateCreated: a.date || undefined, artMedium: a.medium || undefined, image: `/img/${a.id}.jpg`, license: 'https://creativecommons.org/publicdomain/zero/1.0/' };
  const ttl = lang === 'ko' ? `${title} — ${artist} | 고해상도 명화` : `${title} by ${artist} — High-Resolution Public-Domain Art`;
  return html(layout(lang, { title: ttl, desc: d.join(' ').slice(0, 155), path: '/art/' + a.slug, body, img: `/img/${a.id}.jpg`, jsonld }));
}

function productCard(p, lang) {
  const c = p[lang];
  return `<a class="pcard" href="${L(lang, '/shop/' + p.slug)}"><div class="pimg"><img src="${p.card ? ((lang === 'ko' && p.cardKo) || p.card) : ((lang === 'ko' && p.imgKo) || p.img)}" alt="${esc(c.name)}" loading="lazy"></div><b>${esc(c.name)}</b><span>${esc(c.short)}</span><em>${saleOn(p) ? `<s style="color:#8a8fa8;font-weight:500;margin-right:4px">$${p.was}</s>$${p.price} <i style="font-style:normal;color:#e5376b;font-size:.85em">-${pctOff(p)}%</i>` : saleLive() ? saleCardPrice(p.slug, p.price) : '$' + priceOf(p)}</em></a>`;
}

// ---------- artist stories ----------
function storiesIndex(lang) {
  const ko = lang === 'ko', ja = lang === 'ja';
  const title = ko ? '화가 이야기 — 모네, 세잔, 르누아르의 삶과 대표작 | 아트트립 스튜디오' : 'Artist Stories — The Lives and Famous Paintings of Great Artists | Arttrip Studio';
  const desc = ko ? '세계 미술관에 걸린 화가들의 삶과 대표작을 쉽고 재미있게 소개해요.' : 'Short, readable stories of the great painters and the masterpieces they left in museums around the world.';
  const cards = STORIES.map((x) => { const c = x[lang]; return `<a class="stc" href="${L(lang, '/stories/' + x.slug)}"><img src="${x.portrait}" alt="${esc(c.name)}" loading="lazy"><span><b>${esc(c.name)}</b><i>${esc(c.years)} · ${esc(c.tagline)}</i></span></a>`; }).join('');
  const body = `<section class="wrap sec"><span class="lbl">${ko ? '화가 이야기' : 'Artist Stories'}</span><h1>${ko ? '그림 뒤에 있는 사람들' : 'The people behind the paintings'}</h1><p class="sub">${esc(desc)}</p><div class="stgrid">${cards}</div></section>`;
  return html(layout(lang, { title, desc, path: '/stories', body, img: STORIES[0].portrait, jsonld: { '@context': 'https://schema.org', '@type': 'CollectionPage', name: title, description: desc } }));
}
async function story(lang, env, x) {
  const ko = lang === 'ko', ja = lang === 'ja', c = x[lang];
  const ids = Object.keys(c.works);
  const rows = await all(env, `SELECT * FROM artworks WHERE id IN (${ids.filter((i) => /^\d+$/.test(i)).map((i) => `'${i}'`).join(',')})`);
  const byId = Object.fromEntries(rows.map((r) => [String(r.id), r]));
  const works = ids.map((id) => byId[id]).filter(Boolean).map((a) => `<figure class="stw"><a href="${L(lang, '/art/' + a.slug)}"><img src="/img/${a.id}.jpg" alt="${esc(tl(a, lang))} — ${esc(c.name)}" loading="lazy" width="${a.w}" height="${a.h}"></a><figcaption><b>${esc(tl(a, lang))}</b> <em>${esc(a.date || '')}</em><p>${esc(c.works[a.id])}</p></figcaption></figure>`).join('');
  const prod = PRODUCTS.find((p) => p.slug === x.product);
  const cta = prod ? `<div class="stcta"><div class="stcta-img"><img src="${prod.img}" alt="${esc(prod[lang].name)}" loading="lazy"></div><div><span class="eyebrow dk">${ko ? '이 화가의 그림으로 만든 상품' : 'Bring ' + esc(c.name) + ' home'}</span><h2>${esc(prod[lang].name)}</h2><p>${esc(prod[lang].short)}</p><a class="pill" href="${L(lang, '/shop/' + prod.slug)}">${ko ? '상품 보기' : 'See the calendar'} · $${prod.price}</a></div></div>` : '';
  const others = STORIES.filter((o) => o.slug !== x.slug).map((o) => `<a href="${L(lang, '/stories/' + o.slug)}">${esc(o[lang].name)}</a>`).join(' · ');
  const body = `<article class="wrap sec story"><nav class="crumb"><a href="${L(lang, '/stories')}">${ko ? '화가 이야기' : 'Artist Stories'}</a></nav>
<header class="sthead"><figure class="stpor"><img src="${x.portrait}" alt="${esc(c.name)} ${ko ? '자화상' : 'self-portrait'}" width="${x.pw}" height="${x.ph}"><figcaption>${esc(x.credit[lang])}</figcaption></figure>
<div class="sttx"><span class="lbl">${esc(c.tagline)}</span><h1>${esc(c.name)} <small>${esc(c.years)}</small></h1><p class="stlead">${esc(c.lead)}</p></div></header>
<div class="stbody">${c.story.map(([h, t]) => `<h2>${esc(h)}</h2><p>${esc(t)}</p>`).join('')}</div>
${(c.technique || []).map(([h, ps]) => `<div class="stbody"><h2>${esc(h)}</h2>${ps.map((t, i) => { const m = i && t.match(/^([^.]{3,45}\.)\s(.+)$/); return m ? `<p><b>${esc(m[1])}</b> ${esc(m[2])}</p>` : `<p>${esc(t)}</p>`; }).join('')}</div>`).join('')}
${c.spot ? `<div class="stspot"><h3>${ko ? '모네 그림 알아보는 법' : 'How to spot a Monet'}</h3><ul>${c.spot.map((t) => `<li>${esc(t)}</li>`).join('')}</ul></div>` : ''}
<h2 class="stsec">${ko ? '대표작으로 보는 ' + esc(c.name) : 'Famous paintings by ' + esc(c.name)}</h2><div class="stworks">${works}</div>
<h2 class="stsec">${ko ? '알아두면 재미있는 이야기' : 'Did you know?'}</h2><ul class="stfacts">${c.facts.map((f) => `<li>${esc(f)}</li>`).join('')}</ul>
${c.faq ? `<h2 class="stsec">${ko ? '자주 묻는 질문' : 'Frequently asked questions'}</h2><div class="stfaq">${c.faq.map(([q, a]) => `<details><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join('')}</div>` : ''}
${cta}
<p class="stmore"><a href="${L(lang, '/artist/' + x.artist)}">${ko ? esc(c.name) + '의 작품 모두 보기 →' : 'See all works by ' + esc(c.name) + ' →'}</a></p>
${others ? `<p class="stmore">${ko ? '다른 화가 이야기: ' : 'More stories: '}${others}</p>` : ''}</article>`;
  const jsonld = { '@context': 'https://schema.org', '@type': 'Article', headline: c.title, description: c.desc, image: ORIGIN + x.portrait, inLanguage: lang, author: { '@type': 'Organization', name: 'Arttrip Studio' }, about: { '@type': 'Person', name: x.en.name, birthDate: x.en.years.split('–')[0], deathDate: x.en.years.split('–')[1] } };
  const ld = c.faq ? [jsonld, { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: c.faq.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) }] : jsonld;
  return html(layout(lang, { title: c.title + (ko ? ' | 아트트립 스튜디오' : ' | Arttrip Studio'), desc: c.desc, path: '/stories/' + x.slug, body, img: x.portrait, jsonld: ld }));
}

// ---------- studio, members, thanks ----------
function studio(lang, env) {
  const ko = lang === 'ko', ja = lang === 'ja';
  const head = `<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Dancing+Script:wght@600&display=swap" rel="stylesheet"><link rel="stylesheet" href="/studio/studio.css">`;
  const body = `<div class="wrap edban"><a href="${L(lang, '/editor')}?new=1"><b>${ko ? '새로 나온 아트트립 에디터' : 'New: the Arttrip Editor'}</b><span>${ko ? '레이어, 내 사진, 글꼴 19종, 빈티지 효과, 달력 12개월 자동 만들기까지 — 아트페이퍼와 달력을 자유롭게 꾸며요' : 'Layers, your own photos, 19 fonts, vintage effects and 12-month calendars — design art papers and calendars freely'}</span><em>${ko ? '열기 →' : 'Open →'}</em></a><a href="${L(lang, TOOL_PBN_PATH)}" style="margin-top:10px"><b>${ko ? '내 사진으로 아크릴 번호 도안 만들기' : 'Turn your photo into a paint-by-number'}</b><span>${ko ? '반려동물·가족·여행 사진으로 번호 도안과 실제 물감 이름이 담긴 색 번호표를 무료로 만들어요' : 'Pets, family or travel photos → numbered outline and a colour key with real acrylic tube names, free'}</span><em>${ko ? '열기 →' : 'Open →'}</em></a></div>${aiBanner(lang, L)}<div id="app" data-lang="${lang}"><div class="wrap sec"><p class="small">${ko ? '불러오는 중…' : 'Loading…'}</p></div></div>
<script src="/studio/studio.js?v=5"></script><script src="/studio/boot.js?v=5"></script>`;
  return html(layout(lang, { title: ko ? '스튜디오 — 명화로 달력·카드·포스터 만들기 | 아트트립 스튜디오' : 'Studio — Make Calendars, Cards and Posters from Masterpieces | Arttrip Studio',
    desc: ko ? '명화를 골라 달력, 카드, 포스터, 스티커, 배경화면을 만들고 인쇄용 파일로 내려받으세요. 회원은 작업을 저장할 수 있어요.' : 'Pick a masterpiece and make a calendar, card, poster, sticker sheet or wallpaper. Download a print-ready file. Members can save their work.',
    path: '/studio', body, head }));
}
async function account(lang, env, req) {
  const ko = lang === 'ko', ja = lang === 'ja', t = T[lang];
  if (!membersReady(env)) return html(layout(lang, { title: `${t.nav.myAccount} — ${t.site}`, desc: '', path: '/account', noindex: true,
    body: `<section class="wrap sec narrow center"><span class="lbl">${t.nav.account}</span><h1>${ko ? '회원 기능을 준비하고 있어요' : 'Member accounts are on the way'}</h1><p class="sub">${ko ? '지금은 로그인 없이 모든 상품을 구매할 수 있어요. 곧 구글 계정으로 가입해 스튜디오 작업을 저장할 수 있게 돼요.' : 'You can buy everything without an account today. Soon you will be able to sign in with Google and save your Studio work.'}</p><div class="row" style="justify-content:center"><a class="pill" href="${L(lang, '/shop')}">${t.nav.shop}</a><a class="pill ghost" href="${L(lang, '/studio')}">${t.nav.studio}</a></div></section>` }));
  const u = await currentUser(req, env);
  const gsi = `<script src="https://accounts.google.com/gsi/client" async></script>`;
  let body;
  if (!u) {
    body = `<section class="wrap sec narrow center"><span class="lbl">${t.nav.account}</span><h1>${ko ? '구글 계정으로 시작하기' : 'Sign in with Google'}</h1>
<p class="sub">${ko ? '가입하면 스튜디오 작업을 저장하고 이어서 편집할 수 있어요. 구독 회원은 워터마크 없는 고해상도 파일과 고급 편집 기능을 써요.' : 'Save your Studio work and come back to it. Subscribers get watermark-free print files and the advanced editor.'}</p>
<div id="g_id_onload" data-client_id="${esc(env.GOOGLE_CLIENT_ID)}" data-callback="atGoogle" data-auto_prompt="false"></div>
<div class="g_id_signin" data-type="standard" data-size="large" data-shape="pill" data-text="continue_with" data-locale="${lang}" style="display:flex;justify-content:center"></div>
<p class="small" style="margin-top:22px">${ko ? '구매는 회원가입 없이도 할 수 있어요.' : 'You can also buy without an account.'}</p></section>
<script>function atGoogle(r){fetch('/api/auth/google',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({credential:r.credential})}).then(function(x){if(x.ok)location.reload();else alert('${ko ? '로그인에 실패했어요. 다시 시도해 주세요.' : 'Sign-in failed. Please try again.'}')})}</script>`;
  } else {
    const ds = (await env.UDB.prepare('SELECT id, tool, title, updated FROM designs WHERE user_id = (SELECT id FROM users WHERE email = ?) ORDER BY updated DESC LIMIT 100').bind(u.email).all()).results;
    const member = u.plan === 'member';
    body = `<section class="wrap sec"><span class="lbl">${t.nav.myAccount}</span><h1>${esc(u.name || u.email)}</h1><p class="small">${esc(u.email)} · ${member ? (ko ? '구독 회원' : 'Subscriber') : (ko ? '무료 회원' : 'Free member')}</p>
${member ? '' : `<div class="dl"><b>${ko ? '구독하면 더 많이 쓸 수 있어요' : 'Get more with a subscription'}</b><p>${ko ? '워터마크 없는 고해상도 파일, 저장 500개, 고급 편집 기능.' : 'Watermark-free print files, 500 saved designs and the advanced editor.'}</p><a class="pill" href="${L(lang, '/pricing')}">${t.nav.pricing}</a></div>`}
<div class="sh"><h2>${ko ? '내 작업' : 'My designs'}</h2><a href="${L(lang, '/studio')}">${ko ? '새로 만들기' : 'New design'} →</a></div>
${ds.length ? `<ul class="iltopics">${ds.map((d) => `<li><a href="${L(lang, '/studio')}#/studio/${esc(d.tool)}?d=${d.id}">${esc(d.title || d.tool)}</a><em>${new Date(d.updated).toISOString().slice(0, 10)}</em></li>`).join('')}</ul>` : `<p class="sub">${ko ? '아직 저장한 작업이 없어요. 스튜디오에서 만들고 [저장]을 누르세요.' : 'No saved designs yet. Make something in the Studio and press Save.'}</p>`}
<p style="margin-top:30px"><button class="pill ghost" onclick="fetch('/api/logout',{method:'POST'}).then(function(){location.reload()})">${ko ? '로그아웃' : 'Sign out'}</button></p></section>`;
  }
  return html(layout(lang, { title: `${t.nav.myAccount} — ${t.site}`, desc: '', path: '/account', body, head: gsi, noindex: true }));
}
function thanks(lang, url) {
  const ko = lang === 'ko', ja = lang === 'ja', t = T[lang], via = url.searchParams.get('via');
  const p = PRODUCTS.find((x) => x.slug === url.searchParams.get('p'));
  const name = p ? p[lang].name : '';
  const msg = via === 'kr'
    ? (ko ? '결제가 확인되면 결제할 때 남긴 연락처(문자 또는 이메일)로 24시간 안에 다운로드 링크를 보내 드려요.' : 'Once your payment is confirmed we will send the download link to the contact you gave within 24 hours.')
    : (ko ? '결제 확인 메일에 다운로드 링크가 들어 있어요. 메일이 안 보이면 스팸함도 확인해 주세요.' : 'Your download link is in the receipt email from our payment partner. Please check your spam folder if you cannot see it.');
  const body = `<section class="wrap sec narrow center"><span class="lbl">${ko ? '결제 완료' : 'Thank you'}</span><h1>${ko ? '구매해 주셔서 고마워요' : 'Thank you for your order'}</h1>${name ? `<p class="by">${esc(name)}</p>` : ''}<p class="sub">${msg}</p>
${p && p.kit ? `<div class="dl" style="text-align:left;margin:22px 0"><b>${ko ? '이렇게 시작하세요' : 'How to start'}</b><p>${ko ? '영수증에서 인쇄물 PDF를 받고 라이선스 키를 확인하세요. 아래 버튼으로 편집기를 열어 초대장을 고친 뒤 [다운로드] 창에 키를 한 번 넣으면 워터마크 없이 받을 수 있어요. ' + (/^(bloom|bear)$/.test(p.kit) ? '책 선물·기저귀 추첨 안내 카드, 휴대폰 초대장, 감사 카드, 18×24 웰컴 사인은 편집기의 [템플릿] 탭에 있어요.' : p.cat === 'wedding' ? '안내 카드·RSVP 카드·휴대폰 초대장·감사 카드·18×24 웰컴 사인은 편집기의 [템플릿] 탭에 있어요. [추가] 탭에서 RSVP 링크 QR 코드도 넣을 수 있어요.' : '감사 카드·웰컴 사인·휴대폰 초대장은 편집기의 [템플릿] 탭에 있어요.') : 'Download the printables PDF from your receipt and copy your license key. Open the editor below, edit the invitation, then enter the key once in the Download window to save watermark-free files. ' + (/^(bloom|bear)$/.test(p.kit) ? 'The Books for Baby and Diaper Raffle inserts, phone invitation, thank-you card and 18×24 welcome sign are in the editor’s Templates tab.' : p.cat === 'wedding' ? 'The details card, RSVP card, phone invitation, thank-you card and 18×24 welcome sign are in the editor’s Templates tab; add a QR code for your RSVP link from the Add tab.' : 'The phone invitation, thank-you card and welcome sign are in the editor’s Templates tab.')}</p><a class="pill" href="${L(lang, '/editor')}?kit=${p.kit}&piece=invite">${ko ? '편집기 열기' : 'Open the editor'}</a></div>` : p && p.cat === 'cards' ? `<div class="dl" style="text-align:left;margin:22px 0"><b>${ko ? '이렇게 시작하세요' : 'How to start'}</b><p>${ko ? '영수증의 다운로드 링크에서 PDF를 받아 무료 어도비 리더로 여세요. From 칸에 이름을 한 번 쓰면 모든 카드에 들어가요. 실제 크기(100%)로 인쇄하세요.' : 'Download the PDF from your receipt and open it in free Adobe Acrobat Reader. Type the name on one From line and it fills every card. Print at Actual size (100%).'}</p></div>` : p && p.cat === 'party' ? `<div class="dl" style="text-align:left;margin:22px 0"><b>${ko ? '이렇게 시작하세요' : 'How to start'}</b><p>${ko ? '영수증 메일의 다운로드 링크에서 Woodland_Birthday_Personalizer.html을 받아 크롬·사파리·엣지로 여세요. 이름·나이·날짜를 한 번 입력하면 모든 디자인에 들어가요. 손글씨용 빈칸 PDF와 안내문(README)도 같은 곳에 있어요.' : 'Use the download link in your receipt email to save Woodland_Birthday_Personalizer.html, then open it in Chrome, Safari or Edge. Type the name, age and date once and every design fills in. The fill-in PDFs and README are in the same place.'}</p></div>` : (p && !p.editor && !p.artist_slug) ? `<div class="dl" style="text-align:left;margin:22px 0"><b>${ko ? '파일 받는 방법' : 'Getting your files'}</b><p>${ko ? '결제 대행사 Polar의 영수증 메일에서 [다운로드]를 누르면 PDF를 바로 받을 수 있어요. 메일의 고객 포털 링크로 언제든 다시 받을 수 있고, 라이선스 키는 리뷰를 쓸 때 쓰여요.' : 'Open the receipt email from Polar, our payment partner, and click Download to get your PDF. The customer portal link in that email lets you download again anytime, and the license key lets you post a verified review.'}</p></div>` : `<div class="dl" style="text-align:left;margin:22px 0"><b>${ko ? '편집기로 꾸미기' : 'Edit it in the Arttrip Editor'}</b><p>${ko ? '영수증에 있는 라이선스 키(ARTTRIP-로 시작)를 편집기의 [다운로드] 창에 한 번 넣으면, 워터마크 없는 300dpi 파일로 받을 수 있어요. 그림을 바꾸고 내 사진과 글도 넣을 수 있어요.' : 'Enter the license key from your receipt (it starts with ARTTRIP-) once in the editor’s Download window to get watermark-free 300 dpi files. Swap paintings and add your own photos and words.'}</p><a class="pill" href="${L(lang, '/editor')}${p && p.editor ? '?tpl=' + p.editor + '&new=1' : p && p.artist_slug ? '?cal=' + p.artist_slug + '&new=1' : ''}">${ko ? '편집기 열기' : 'Open the editor'}</a></div>`}
<p class="small">⭐ ${ko ? '써 보신 뒤 상품 페이지 아래 [리뷰 쓰기]에서 후기를 남겨 주세요. 영수증 메일의 라이선스 키로 구매 인증이 돼요.' : 'After you have tried it, please leave a review at the bottom of the product page. The license key in your receipt email verifies your purchase.'}${p ? ` <a href="${L(lang, '/shop/' + p.slug)}#reviews" style="text-decoration:underline">${ko ? '리뷰 쓰러 가기' : 'Write a review'}</a>` : ''}</p>
<p class="small">${ko ? '문제가 있으면 hello@arttripstudio.com 으로 연락 주세요.' : 'Any problem? Write to hello@arttripstudio.com.'}</p><div class="row" style="justify-content:center;margin-top:20px"><a class="pill" href="${L(lang, '/studio')}">${t.nav.studio}</a><a class="pill ghost" href="${L(lang, '/shop')}">${t.nav.shop}</a></div></section>`;
  return html(layout(lang, { title: `${ko ? '결제 완료' : 'Thank you'} — ${t.site}`, desc: '', path: '/thanks', body, noindex: true }));
}




// ---------- Scripture search: keyword match first, then AI picks topics. The AI never writes verse text. ----------
const AI_MODELS = ['@cf/meta/llama-3.3-70b-instruct-fp8-fast', '@cf/meta/llama-4-scout-17b-16e-instruct', '@cf/google/gemma-3-12b-it', '@cf/qwen/qwen3-30b-a3b-fp8', '@cf/deepseek-ai/deepseek-v4-flash-0731', '@cf/moonshotai/kimi-k2.5'];
let AI_MODEL = null;
async function verses(url, env) {
  const J = (o) => new Response(JSON.stringify(o), { headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=300' } });
  const pub = (t) => ({ id: t.id, ko: t.ko, en: t.en });
  if (url.searchParams.get('list')) return J({ topics: VERSE_TOPICS.map(pub) });
  const pack = (ids) => { const seen = new Set(), out = []; for (const id of ids) { const t = VERSE_TOPICS.find((x) => x.id === id); if (!t) continue; for (const v of t.v) if (!seen.has(v.k)) { seen.add(v.k); out.push(v); } } return out.slice(0, 14); };
  const tp = url.searchParams.get('topic');
  if (tp) return J({ topics: VERSE_TOPICS.filter((t) => t.id === tp).map(pub), verses: pack([tp]) });
  const q = (url.searchParams.get('q') || '').trim().slice(0, 200), ql = q.toLowerCase();
  if (!q) return J({ topics: [], verses: [] });
  const score = VERSE_TOPICS.map((t) => [t.id, t.kw.reduce((n, k) => n + (ql.includes(k.toLowerCase()) ? 2 : 0), 0) + (ql.includes(t.ko) || ql.includes(t.en.toLowerCase()) ? 3 : 0)]).filter((x) => x[1] > 0).sort((a, b) => b[1] - a[1]);
  const short = !/\s/.test(q) && q.length <= 12;
  let ids = short ? score.slice(0, 3).map((x) => x[0]) : [], via = 'keywords';
  if (!ids.length && env.AI) {
    try {
      const list = VERSE_TOPICS.map((t) => `${t.id}: ${t.en} / ${t.ko}`).join('\n');
      const msgs = [
        { role: 'system', content: 'You map a request for a Bible verse to topic ids. Think about what the person needs (for example, someone whose friend lost a parent needs grief and comfort). Reply with only a JSON array of 1 to 3 topic ids from this list, most relevant first. No other text.\n' + list },
        { role: 'user', content: q } ];
      let r = null, lastErr = '';
      for (const model of (AI_MODEL ? [AI_MODEL] : AI_MODELS)) {
        try { r = await env.AI.run(model, { max_tokens: 80, messages: msgs }); AI_MODEL = model; break; } catch (e) { lastErr = String(e && e.message || e); if (AI_MODEL) { AI_MODEL = null; } }
      }
      if (!r) throw new Error(lastErr || 'no model');
      const txt = typeof r === 'string' ? r : (r.response ?? r.choices?.[0]?.message?.content ?? r.result?.response ?? '');
      const m = String(typeof txt === 'string' ? txt : JSON.stringify(txt)).match(/\[[^\]]*\]/);
      if (m) ids = JSON.parse(m[0]).filter((id) => VERSE_TOPICS.some((t) => t.id === id)).slice(0, 3);
      via = 'ai:' + AI_MODEL;
    } catch (e) { ids = []; via = 'ai-error: ' + String(e && e.message || e).slice(0, 160); }
  } else if (!ids.length) via = env.AI ? via : 'no-ai-binding';
  if (!ids.length) { ids = score.slice(0, 3).map((x) => x[0]); if (String(via).startsWith('ai:')) via = 'ai-empty ' + via; }
  if (!ids.length) {
    const hits = []; for (const t of VERSE_TOPICS) for (const v of t.v) if ((v.tk + ' ' + v.te).toLowerCase().includes(ql) && !hits.some((h) => h.k === v.k)) hits.push(v);
    return J({ topics: [], verses: hits.slice(0, 14), via: 'text' });
  }
  return J({ topics: VERSE_TOPICS.filter((t) => ids.includes(t.id)).map(pub), verses: pack(ids), via });
}

// ---------- Quotes: AI only maps a request to topic ids; quotes come from /quotes.json ----------
async function quotesApi(url, env) {
  const J = (o) => new Response(JSON.stringify(o), { headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=300' } });
  const q = (url.searchParams.get('q') || '').trim().slice(0, 200), ql = q.toLowerCase();
  if (!q) return J({ topics: [] });
  const score = QUOTE_TOPICS.map((t) => [t.id, t.kw.reduce((n, k) => n + (ql.includes(k) ? 2 : 0), 0) + (ql.includes(t.ko) || ql.includes(t.en.toLowerCase()) ? 3 : 0)]).filter((x) => x[1] > 0).sort((a, b) => b[1] - a[1]);
  let ids = [], via = 'keywords';
  if (env.AI) {
    try {
      const list = QUOTE_TOPICS.map((t) => `${t.id}: ${t.en} / ${t.ko}`).join('\n');
      const msgs = [
        { role: 'system', content: 'You map a request for a famous quote to topic ids. Think about the occasion and what the person wants to say (for example, a graduation card needs learning, hope and success; comforting someone after a loss needs death first, then peace and hope). Reply with only a JSON array of 1 to 3 topic ids from this list, most relevant first. No other text.\n' + list },
        { role: 'user', content: q } ];
      let r = null, lastErr = '';
      for (const model of (AI_MODEL ? [AI_MODEL] : AI_MODELS)) {
        try { r = await env.AI.run(model, { max_tokens: 60, messages: msgs }); AI_MODEL = model; break; } catch (e) { lastErr = String(e && e.message || e); if (AI_MODEL) AI_MODEL = null; }
      }
      if (!r) throw new Error(lastErr || 'no model');
      const txt = typeof r === 'string' ? r : (r.response ?? r.choices?.[0]?.message?.content ?? r.result?.response ?? '');
      const m = String(typeof txt === 'string' ? txt : JSON.stringify(txt)).match(/\[[^\]]*\]/);
      if (m) ids = JSON.parse(m[0]).filter((id) => QUOTE_TOPICS.some((t) => t.id === id)).slice(0, 3);
      via = 'ai:' + AI_MODEL;
    } catch (e) { ids = []; via = 'ai-error: ' + String(e && e.message || e).slice(0, 160); }
  } else via = 'no-ai-binding';
  if (!ids.length) ids = score.slice(0, 3).map((x) => x[0]);
  return J({ topics: ids, via });
}

// ---------- Collections: the big image categories ----------
const COLS = [
  ['art', { en: 'Masterpieces', ko: '명화' }, { en: 'Oil paintings, woodblock prints and drawings from the great museums.', ko: '세계 미술관의 유화, 판화, 드로잉' }, '/img/14598.jpg', '/art', true],
  ['illustration', { en: 'Arttrip Illustration', ko: '아트트립 일러스트' }, { en: 'Our own hand-drawn characters, cozy scenes and seasons.', ko: '우리가 직접 그린 인물, 포근한 일상, 계절' }, '/p/cafe-girl-clipart.jpg', '/illustrations', true],
  ['landscape', { en: 'Landscape Photography', ko: '풍경 사진' }, { en: 'Mountains, lakes, mist, dunes, coasts and night skies by award-winning photographers.', ko: '산, 호수, 안개, 사막, 바다, 밤하늘. 수상작 수준의 풍경 사진' }, '/ph/w956090e0.jpg', '/collections/landscape', true],
  ['architecture', { en: 'Architecture & Light', ko: '건축과 빛' }, { en: 'Modern buildings, spiral stairs, glass and light.', ko: '현대 건축, 나선 계단, 유리와 빛' }, '/ph/we533e122.jpg', '/collections/architecture', true],
  ['portraits', { en: 'Vintage Portraits', ko: '빈티지 인물' }, { en: 'Portrait photographs and faces from the 1800s and early 1900s.', ko: '1800년대부터 1900년대 초의 인물 사진' }, '/p/cat-family-street.jpg', null, false],
  ['natural-history', { en: 'Vintage Natural History', ko: '빈티지 도감' }, { en: 'Botanical plates, birds, insects, old maps and science prints.', ko: '식물도감, 새, 곤충, 옛 지도, 과학 그림' }, '/img/127282.jpg', null, false],
  ['lettering', { en: 'Lettering', ko: '글씨' }, { en: 'Scripture, sutras, Hangul, Latin and famous quotes set in beautiful type.', ko: '성경 말씀, 불경, 한글, 라틴어, 명언을 아름다운 글씨로' }, '/p/cat-lettering.jpg', '/originals#lettering', true],
  ['patterns', { en: 'Patterns & Textures', ko: '패턴·질감' }, { en: 'Seamless repeats and paper textures for backgrounds and goods.', ko: '배경과 굿즈에 쓰는 반복 무늬와 종이 질감' }, '/p/patterns-originals.jpg', '/originals#patterns', true],
];
function colTile(c, lang, big) {
  const [k, n, d, img, href, live] = c, ko = lang === 'ko';
  const tag = live ? '' : `<em class="soon">${ko ? '곧 공개' : 'Coming soon'}</em>`;
  const inner = `<img src="${img}" alt="" loading="lazy"><span><b>${esc(n[lang])}</b>${big ? `<i>${esc(d[lang])}</i>` : ''}</span>${tag}`;
  return href ? `<a class="ct" href="${L(lang, href)}">${inner}</a>` : `<div class="ct off">${inner}</div>`;
}
function colStrip(lang) {
  const ko = lang === 'ko', ja = lang === 'ja';
  return `<section class="wrap sec"><div class="sh"><div><span class="eyebrow dk">${ko ? '컬렉션' : 'Collections'}</span><h2>${ko ? '무엇을 찾으세요?' : 'What are you looking for?'}</h2></div><a href="${L(lang, '/collections')}">${ko ? '모든 컬렉션' : 'All collections'} →</a></div><div class="cgrid">${COLS.filter((c) => c[5]).map((c) => colTile(c, lang, false)).join('')}</div></section>`;
}
function collections(lang) {
  const ko = lang === 'ko', ja = lang === 'ja', t = T[lang];
  const title = ko ? '컬렉션 — 명화, 사진, 일러스트, 글씨 | 아트트립 스튜디오' : 'Collections — Art, Photography, Illustration & Lettering | Arttrip Studio';
  const desc = ko ? '명화, 아트트립 일러스트, 풍경 사진, 건축물, 빈티지 인물, 빈티지 도감, 글씨, 패턴까지 8가지 컬렉션.' : 'Eight collections: masterpieces, Arttrip illustration, landscape photography, architecture, vintage portraits, natural history, lettering and patterns.';
  const body = `<section class="wrap sec"><span class="lbl">${t.nav.col}</span><h1>${ko ? '명화·사진 컬렉션' : ja ? '名画・写真コレクション' : 'Art & photo collections'}</h1>
<p class="sub">${ko ? '공개된 명화와 사진을 정성껏 다듬은 것, 그리고 우리가 직접 만든 일러스트와 글씨와 패턴. 모두 인쇄와 굿즈에 바로 쓸 수 있어요.' : 'Carefully restored public-domain art and photography, plus illustration, lettering and patterns we make ourselves. All ready to print and use.'}</p>
<div class="cgrid wide">${COLS.filter((c) => c[5]).map((c) => colTile(c, lang, true)).join('')}</div>
<div class="edban" style="margin-top:44px"><a href="${L(lang, '/editor')}?new=1"><b>${ko ? '내 사진으로 만들기' : 'Make it with your own photos'}</b><span>${ko ? '가족사진, 여행 사진을 올려 달력, 청첩장, 포스터로 꾸며 보세요. 컬렉션의 그림과 글씨를 함께 쓸 수 있어요.' : 'Upload family or travel photos and turn them into calendars, invitations and posters, mixed with anything from our collections.'}</span><em>${ko ? '편집기 열기 →' : 'Open the editor →'}</em></a></div></section>`;
  return html(layout(lang, { title, desc, path: '/collections', body, img: '/img/14598.jpg', jsonld: { '@context': 'https://schema.org', '@type': 'CollectionPage', name: title, description: desc } }));
}

// ---------- Studio-only line-art generator (used to make our own coloring pages; token-protected, temporary) ----------
async function lineart(url, env) {
  const k = url.searchParams.get('k') || '';
  const h = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(k)))).map((b) => b.toString(16).padStart(2, '0')).join('');
  if (h !== 'fe6c93b862feb1ab753ab4692e7ff27969792bf99e903c101eb778845b7c924f' || Date.now() > Date.UTC(2027, 0, 31) || !env.AI) return new Response('no', { status: 403 });
  const subject = (url.searchParams.get('q') || '').slice(0, 300), seed = +(url.searchParams.get('seed') || 1);
  const prompt = `Coloring book page: ${subject}. Absolutely no text, no letters, no numbers, no captions. Clean black outlines on pure white background, bold uniform line weight, large closed shapes to color, no shading, no gray, no hatching, no text, no border, whole subject in frame, simple fun cartoon style, high contrast line art.`;
  const model = url.searchParams.get('m') || '@cf/black-forest-labs/flux-1-schnell';
  let r;
  try { r = await env.AI.run(model, model.includes('schnell') ? { prompt, steps: 8 } : { prompt: prompt + ` (variation ${seed})`, width: 1024, height: 1024, seed }); }
  catch (e) { return new Response(String(e && e.message || e), { status: 500 }); }
  if (r instanceof ReadableStream) return new Response(r, { headers: { 'content-type': 'image/png', 'cache-control': 'no-store' } });
  const b64 = r.image || r; const bin = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  return new Response(bin, { headers: { 'content-type': 'image/jpeg', 'cache-control': 'no-store' } });
}

// ---------- Photography: real photos from Wikimedia Commons (CC0 / public domain / CC BY / CC BY-SA), served through our own cache ----------
const PH = Object.fromEntries(PHOTOS.map((x) => [x.id, x]));
const LIC_URL = (l) => /^CC0/.test(l) ? 'https://creativecommons.org/publicdomain/zero/1.0/' : /^Public domain/i.test(l) ? null
  : 'https://creativecommons.org/licenses/' + (l.match(/BY-SA/) ? 'by-sa' : 'by') + '/' + ((l.match(/(\d\.\d)/) || [])[1] || '4.0') + '/';
async function photoProxy(path, ctx) {
  const m = path.match(/^\/ph\/(w[0-9a-f]{8})(-hi)?\.jpg$/); const ph = m && PH[m[1]];
  if (!ph) return new Response('Not found', { status: 404 });
  const cache = caches.default, key = new Request('https://arttripstudio.com' + path);
  const hit = await cache.match(key); if (hit) return hit;
  const file = ph.p.split('/').pop();
  const sizes = m[2] ? [3840, 2560, 1920, 1280].filter((w) => w < ph.w) : [1280, 960];
  let r = null;
  for (const w of sizes.length ? sizes : [1280]) {
    r = await fetch(`https://upload.wikimedia.org/wikipedia/commons/thumb/${ph.p}/${w}px-${file}`, { headers: { 'user-agent': 'ArttripStudio/1.0 (https://arttripstudio.com; hello@arttripstudio.com)' }, cf: { cacheTtl: 2592000, cacheEverything: true } });
    if (r.ok) break;
  }
  if (!r || !r.ok) { r = await fetch(`https://upload.wikimedia.org/wikipedia/commons/${ph.p}`, { headers: { 'user-agent': 'ArttripStudio/1.0 (https://arttripstudio.com)' } }); if (!r.ok) return new Response('Upstream error', { status: 502 }); }
  const res = new Response(r.body, { headers: { 'content-type': 'image/jpeg', 'cache-control': 'public, max-age=2592000, immutable', 'access-control-allow-origin': '*' } });
  ctx.waitUntil(cache.put(key, res.clone()));
  return res;
}
function photoGallery(lang, cat) {
  const ko = lang === 'ko', ja = lang === 'ja', t = T[lang], list = PHOTOS.filter((x) => x.c === cat);
  const name = cat === 'architecture' ? (ko ? '건축과 빛' : 'Architecture & Light') : (ko ? '풍경 사진' : 'Landscape Photography');
  const sub = cat === 'architecture'
    ? (ko ? '빛이 머무는 현대 건축: 나선 계단, 유리 지붕, 콘크리트와 그림자. 세계 사진가들이 자유 이용을 허락한 사진만 골랐어요.' : 'Modern architecture where light lingers: spiral stairs, glass roofs, concrete and shadow, chosen only from photographers who share their work under free licences.')
    : (ko ? '알프스와 로키의 호수, 안개 낀 숲, 사막의 모래 언덕, 오로라와 은하수. 위키미디어 공용의 우수 사진 가운데 골랐어요.' : 'Alpine and Rocky Mountain lakes, misty forests, desert dunes, auroras and the Milky Way, chosen from Wikimedia Commons featured pictures.');
  const title = `${name} — ${ko ? '인쇄용 고화질 사진' : 'High-resolution photos to print'} | ${ko ? '아트트립 스튜디오' : 'Arttrip Studio'}`;
  const tiles = list.map((x) => `<figure class="phc" data-id="${x.id}" data-t="${esc(x.t)}" data-a="${esc(x.a)}" data-l="${esc(x.l)}" data-lu="${esc(LIC_URL(x.l) || '')}" data-w="${x.w}" data-h="${x.h}" data-src="https://commons.wikimedia.org/wiki/File:${esc(x.p.split('/').pop())}"><img src="/ph/${x.id}.jpg" alt="${esc(x.t)}" loading="lazy" width="${x.w}" height="${x.h}"><figcaption>${esc(x.t)}<span>${esc(x.a)}</span></figcaption></figure>`).join('');
  const other = cat === 'architecture' ? 'landscape' : 'architecture';
  const body = `<section class="wrap sec"><a class="lbl" href="${L(lang, '/collections')}">${t.nav.col}</a><h1>${name}</h1><p class="sub">${sub}</p>
<div class="chips"><a aria-current="true" href="${L(lang, '/collections/' + cat)}">${name} · ${list.length}</a><a href="${L(lang, '/collections/' + other)}">${other === 'architecture' ? (ko ? '건축과 빛' : 'Architecture & Light') : (ko ? '풍경 사진' : 'Landscape Photography')}</a><a href="${L(lang, '/art')}">${ko ? '명화' : 'Masterpieces'}</a></div>
<div class="phgrid">${tiles}</div>
<p class="small" style="margin-top:28px">${ko ? '사진마다 찍은 사람과 이용 허락(라이선스)을 적었어요. CC BY·CC BY-SA 사진은 인쇄하거나 공유할 때 사진가 이름과 라이선스를 함께 적어 주세요. 우리 편집기는 이 표기를 자동으로 넣어요.' : 'Every photo lists its photographer and licence. For CC BY and CC BY-SA photos, credit the photographer and licence when you print or share. Our editor adds this credit for you.'}</p></section>
<div class="phbox" id="phbox" hidden><div class="phin"><button class="phx" aria-label="close">×</button><img id="phimg" alt=""><div class="phmeta"><b id="pht"></b><span id="pha"></span><div class="phbtn"><a id="phed" class="btn">${ko ? '편집기에서 쓰기' : 'Use in the editor'}</a><a id="phsrc" target="_blank" rel="noopener">${ko ? '원본 · 라이선스' : 'Source · licence'}</a></div></div></div></div>
<script>(function(){var b=document.getElementById('phbox');document.querySelectorAll('.phc').forEach(function(f){f.onclick=function(){var d=f.dataset;document.getElementById('phimg').src='/ph/'+d.id+'.jpg';document.getElementById('pht').textContent=d.t;document.getElementById('pha').textContent='${ko ? '사진' : 'Photo'}: '+d.a+' · '+d.l;document.getElementById('phed').href='${L(lang, '/editor')}?new=1&photo='+d.id;document.getElementById('phsrc').href=d.src;b.hidden=false;};});b.onclick=function(e){if(e.target===b||e.target.classList.contains('phx'))b.hidden=true;};document.addEventListener('keydown',function(e){if(e.key==='Escape')b.hidden=true;});})();</script>`;
  return html(layout(lang, { title, desc: sub, path: '/collections/' + cat, body, img: '/ph/' + list[0].id + '.jpg', jsonld: { '@context': 'https://schema.org', '@type': 'CollectionPage', name, description: sub } }));
}

// ---------- Arttrip Originals: our own illustrations, patterns and lettering ----------
const isOrig = (p) => p.cat === 'illustrations' || p.cat === 'originals';
const ORIG_LINES = [
  ['illustrations', { en: 'Illustration sets', ko: '일러스트 세트' }, { en: 'Characters, cozy scenes and seasons — clipart, stickers and calendars.', ko: '인물, 포근한 일상, 계절 장면 — 클립아트, 스티커, 달력' }],
  ['patterns', { en: 'Patterns', ko: '패턴' }, { en: 'Seamless repeat tiles for wrapping paper, fabric, tumblers and backgrounds.', ko: '포장지, 원단, 텀블러, 배경에 쓰는 이어지는 반복 무늬' }],
  ['lettering', { en: 'Lettering', ko: '글씨 디자인' }, { en: 'Quotes and celebration words set in beautiful type — for T-shirts, posters and cards.', ko: '명언과 축하 문구를 예쁜 글씨로 — 티셔츠, 포스터, 카드용' }],
];
function originals(lang) {
  const ko = lang === 'ko', ja = lang === 'ja', t = T[lang];
  const line = (k) => PRODUCTS.filter((p) => isOrig(p) && (p.line || 'illustrations') === k);
  const jump = ORIG_LINES.map(([k, n]) => `<a href="#${k}">${esc(n[lang])}</a>`).join('') + `<a href="${L(lang, '/illustrations')}">${ko ? '인물 일러스트 주제' : 'Character themes'}</a>`;
  const secs = ORIG_LINES.map(([k, n, d]) => { const list = line(k);
    return `<div class="sh" id="${k}" style="margin-top:38px"><h2>${esc(n[lang])}</h2><span class="small">${list.length ? list.length : ''}</span></div><p class="small">${esc(d[lang])}</p>` +
      (list.length ? `<div class="pgrid">${list.map((p) => productCard(p, lang)).join('')}</div>` : `<p class="sub">${ko ? '첫 세트를 만들고 있어요. 곧 공개돼요.' : 'The first sets are in the studio now — coming soon.'}</p>`); }).join('');
  const tiles = Object.entries(IL_CATS).filter(([k]) => IL_COVER[k]).map(([k, c]) => `<a class="ilcat" href="${L(lang, '/illustrations/' + k)}"><div class="ilimg">${IL_COVER[k] ? `<img src="${IL_COVER[k]}" alt="" loading="lazy">` : `<i>${esc(c[lang].slice(0, 1))}</i>`}</div><b>${esc(c[lang])}</b></a>`).join('');
  const title = ko ? '아트트립 오리지널 — 자체 일러스트·패턴·글씨 디자인 | 아트트립 스튜디오' : 'Arttrip Originals — Our Own Illustrations, Patterns & Lettering | Arttrip Studio';
  const desc = ko ? '아트트립 스튜디오가 직접 만든 일러스트, 반복 패턴, 글씨 디자인. 명화와 섞어 편집기에서 바로 꾸밀 수 있어요.' : 'Illustrations, seamless patterns and lettering made in-house by Arttrip Studio. Mix them with masterpieces in the online editor.';
  const body = `<section class="wrap sec"><span class="lbl">${t.nav.illus}</span><h1>${ko ? '아트트립 오리지널' : ja ? 'Arttripオリジナル' : 'Arttrip Originals'}</h1>
<p class="sub">${ko ? '명화 컬렉션 옆에, 우리가 직접 그리고 다듬은 디자인을 모았어요. 일러스트, 반복 패턴, 글씨 디자인을 명화와 섞어 쓰면 어디에도 없는 작품이 돼요.' : 'Alongside the masterpiece collection, these are designs we draw and finish ourselves. Mix illustrations, patterns and lettering with old masters to make something no one else has.'}</p>
<div class="chips wrapc">${jump}</div>${secs}
<div class="sh" style="margin-top:38px"><h2>${ko ? '인물 일러스트 주제' : 'Character illustration themes'}</h2><a href="${L(lang, '/illustrations')}">${ko ? '10가지 주제 모두' : 'All 10 themes'} →</a></div><div class="ilgrid">${tiles}</div>
<div class="edban" style="margin-top:40px"><a href="${L(lang, '/editor')}?new=1"><b>${ko ? '명화와 오리지널을 한 장에' : 'Masterpieces and Originals on one page'}</b><span>${ko ? '편집기에서 명화 배경 위에 일러스트와 글씨를 얹어 보세요.' : 'Layer our illustrations and lettering over a masterpiece in the editor.'}</span><em>${ko ? '편집기 열기 →' : 'Open the editor →'}</em></a></div></section>`;
  return html(layout(lang, { title, desc, path: '/originals', body, img: '/p/cafe-girl-clipart.jpg', jsonld: { '@context': 'https://schema.org', '@type': 'CollectionPage', name: title, description: desc } }));
}

// ---------- original illustrations ----------
const IL_COVER = { everyday: '/il/everyday.png', seasons: '/il/seasons.jpg' };
function illus(lang, cat) {
  const ko = lang === 'ko', ja = lang === 'ja'; const t = T[lang];
  const sets = (k) => PRODUCTS.filter((p) => p.il === k);
  const chips = `<a href="${L(lang, '/illustrations')}" aria-current="${!cat}">${ko ? '전체' : 'All'}</a>` + Object.keys(IL_CATS).map((k) => `<a href="${L(lang, '/illustrations/' + k)}" aria-current="${cat === k}">${esc(IL_CATS[k][lang])}</a>`).join('');
  let body, title, desc, path;
  if (!cat) {
    title = ko ? '손그림 인물 일러스트 — 클립아트·스티커 | 아트트립 스튜디오' : 'Hand-Drawn Character Illustrations — Clipart & Stickers | Arttrip Studio';
    desc = ko ? '마카·색연필·디지털 손그림 스타일의 인물 클립아트와 스티커. 일상, 가족, 결혼, 직업, 계절 등 10가지 주제.' : 'Hand-drawn character clipart and stickers in marker, coloured pencil and digital styles. Everyday life, family, wedding, jobs, seasons and more.';
    path = '/illustrations';
    const tiles = Object.entries(IL_CATS).map(([k, c]) => { const n = sets(k).length; const cover = IL_COVER[k];
      return `<a class="ilcat" href="${L(lang, '/illustrations/' + k)}"><div class="ilimg">${cover ? `<img src="${cover}" alt="" loading="lazy">` : `<i>${esc(c[lang].slice(0, 1))}</i>`}</div><b>${esc(c[lang])}</b><span>${n ? (ko ? `상품 ${n}개` : `${n} ${n > 1 ? 'sets' : 'set'}`) : (ko ? '준비 중' : 'Coming soon')} · ${ko ? `주제 ${c.topics.length}가지` : `${c.topics.length} topics`}</span></a>`; }).join('');
    body = `<section class="wrap sec"><nav class="crumb"><a href="${L(lang, '/originals')}">${t.nav.illus}</a></nav><h1>${ko ? '손그림 인물 일러스트' : 'Hand-drawn character illustrations'}</h1>
<p class="sub">${ko ? '한 인물을 여러 동작으로 그린 클립아트와 스티커 세트예요. 카드, 플래너, 블로그, 작은 가게 상품에 쓰세요.' : 'One character, many poses — clipart and sticker sets for cards, planners, blogs and small-shop products.'}</p>
<p class="small">${esc(IL_STYLES[lang])}</p><div class="chips wrapc">${chips}</div><div class="ilgrid">${tiles}</div></section>`;
  } else {
    const c = IL_CATS[cat]; const list = sets(cat);
    title = ko ? `${c.ko} 인물 일러스트 — 클립아트·스티커 | 아트트립 스튜디오` : `${c.en} Illustrations — Character Clipart & Stickers | Arttrip Studio`;
    desc = ko ? `${c.ko} 주제의 손그림 인물 클립아트와 스티커: ${c.topics.map((x) => x[1]).join(', ')}.` : `Hand-drawn ${c.en.toLowerCase()} character clipart and stickers: ${c.topics.map((x) => x[0].toLowerCase()).join(', ')}.`;
    path = '/illustrations/' + cat;
    const topics = c.topics.map((x, i) => { const has = list.some((p) => p.topic === i); return `<li${has ? ' class="on"' : ''}>${esc(ko ? x[1] : x[0])}<em>${has ? (ko ? '판매 중' : 'Available') : (ko ? '준비 중' : 'Coming soon')}</em></li>`; }).join('');
    body = `<section class="wrap sec"><nav class="crumb"><a href="${L(lang, '/originals')}">${t.nav.illus}</a> › <a href="${L(lang, '/illustrations')}">${ko ? '인물 일러스트' : 'Characters'}</a></nav><h1>${esc(c[lang])}</h1>
<div class="chips wrapc">${chips}</div>${list.length ? `<div class="pgrid">${list.map((p) => productCard(p, lang)).join('')}</div>` : `<p class="sub">${ko ? '이 주제의 세트를 준비하고 있어요.' : 'Sets for this theme are on the way.'}</p>`}
<h2 class="h3">${ko ? '이 카테고리의 주제' : 'Topics in this category'}</h2><ul class="iltopics">${topics}</ul></section>`;
  }
  const jsonld = { '@context': 'https://schema.org', '@type': 'CollectionPage', name: title, description: desc };
  return html(layout(lang, { title, desc, path, body, img: cat ? sets(cat)[0]?.img : '/p/cafe-girl-clipart.jpg', jsonld }));
}

function shop(lang, top = {}, kids = '') {
  const t = T[lang], ko = lang === 'ko', ja = lang === 'ja';
  const SEC = (p) => {
    const s = p.slug;
    if (p.cat === 'puzzles' || s === 'easy-large-print-coloring-book') return 'seniors';
    if (p.cat === 'party') return 'party';
    if (p.cat === 'cards') return 'cards';
    if (p.cat === 'wedding') return 'wedding';
    if (p.cat === 'babyshower') return 'babyshower';
    if (p.cat === 'music') return 'music';
    if (p.cat === 'svg') return 'svg';
    if (p.cat === 'holiday') return 'holiday';
    if (p.cat === 'ppt') return 'ppt';
    if (p.cat === 'coloring') return 'kids';
    if (p.cat === 'paint-by-numbers') return 'art';
    if (s === 'masterpiece-junk-journal-art-paper-kit' || ['patterns', 'illustrations'].includes(p.cat) && s !== 'cozy-days-2027-calendar' || s === 'arttrip-original-seamless-patterns') return 'craft';
    if (['planners', 'calendars', 'artist-calendars'].includes(p.cat) || s === 'cozy-days-2027-calendar' || p.line === 'lettering') return 'planners';
    return 'art';
  };
  const G = (id, en, k, j) => [id, ko ? k : ja ? j : en, PRODUCTS.filter((p) => SEC(p) === id)];
  const groups = [
    G('kids', 'Coloring & activity books', '컬러링북·활동지', 'ぬりえ・ワーク'),
    G('party', 'Birthday party kits & invitations', '생일파티 세트·초대장', '誕生日パーティー・招待状'),
    G('cards', 'Cards & classroom valentines', '카드·교실용 발렌타인', 'カード・バレンタイン'),
    G('wedding', 'Wedding invitation suites & signs', '웨딩 청첩장 세트·사인', 'ウェディング招待状セット・サイン'),
    G('babyshower', 'Baby shower invitations, games & decor', '베이비샤워 초대장·게임·장식', 'ベビーシャワー招待状・ゲーム'),
    G('music', 'Easy piano sheet music', '쉬운 피아노 악보', 'やさしいピアノ楽譜'),
    G('holiday', 'Holiday party games', '연말 파티 게임', 'ホリデーパーティーゲーム'),
    G('ppt', 'Presentation templates (PowerPoint)', '발표 템플릿 (파워포인트)', 'プレゼンテンプレート'),
    G('svg', 'SVG cut files for Cricut & Silhouette', 'SVG 커팅 파일 (크리컷·실루엣)', 'SVGカットファイル'),
    G('seniors', 'Brain-game books for seniors', '어르신 두뇌활동 책', 'シニアの脳トレ本'),
    G('planners', 'Calendars, planners & posters', '달력·플래너·포스터', 'カレンダー・プランナー・ポスター'),
    G('art', 'Paint a masterpiece (numbered acrylic patterns)', '명화 그리기 (아크릴 번호 도안)', '名画を描く（アクリル番号図案）'),
    G('craft', 'Junk journal', '정크저널', 'ジャンクジャーナル'),
    G('learn', 'Workbooks (math, English + a little art)', '학습 워크북 (수학·영어 + 미술)', 'ワークブック（算数・英語＋アート）'),
    ['tools', ko ? '디자인 스튜디오 (무료)' : ja ? 'デザインスタジオ（無料）' : 'Design Studio (free)', []],
    ['sub', ko ? '구독' : ja ? '定額プラン' : 'Subscription', []],
  ].filter(([id, h, l]) => id !== 'learn' || l.length || top.wb);
  const EXTRA = { seniors: ['puz'], planners: ['life', 'cal', 'prints', 'korea', 'paris'], art: ['pbn'], learn: ['wb'] };
  const groupNote = `<div class="sh" id="groups" style="margin-top:34px"><h2>${ko ? '단체·기관용' : ja ? '団体・施設向け' : 'For schools, care homes & churches'}</h2></div><div class="dl" style="text-align:left"><b>${ko ? '곧 오픈' : ja ? '近日公開' : 'Coming soon'}</b><p class="small" style="margin:6px 0 0">${ko ? '학교·학원, 요양원·복지관, 교회에서 여러 명이 복사해 쓸 수 있는 단체 이용권을 준비하고 있어요. 문의: hello@arttripstudio.com' : ja ? '学校・施設・教会で複数人がコピーして使える団体ライセンスを準備中です。お問い合わせ: hello@arttripstudio.com' : 'Group licences that let a whole class, care home or church copy our books are on the way. Questions: hello@arttripstudio.com'}</p></div>`;
  const body = `<section class="wrap sec"><span class="lbl">${t.nav.shop}</span><h1>${ko ? '바로 쓰는 디지털 상품' : ja ? 'すぐに使えるデジタル商品' : 'Ready-to-use digital products'}</h1><p class="sub">${ko ? '어린이 컬러링북, 어르신 퍼즐북, 플래너·달력, 벽그림까지 바로 내려받아 인쇄하세요. 회원가입 없이 구매할 수 있어요.' : ja ? 'こどものぬりえ、シニアのパズル本、プランナー・カレンダー、ウォールアートをすぐにダウンロードして印刷。会員登録なしで購入できます。' : 'Kids\' coloring books, large-print puzzle books for seniors, planners, calendars and wall art. Instant download, print at home, no account needed.'}</p>
${top.css || ''}<div class="chips wrapc">${groups.map(([id, h]) => `<a href="#${id}">${esc(h)}</a>`).join('')}</div>
<a class="dl" href="${L(lang, '/shop/c')}" style="display:block;margin-top:18px;text-decoration:none"><b>${ko ? '명화 달력·포스터·엽서·컬러링북 전체 보기 →' : ja ? '名画カレンダー・プランナー・ポスター・パズル本をすべて見る →' : 'Browse all masterpiece calendars, prints, postcards & coloring books →'}</b></a>
${groups.map(([id, h, list]) => `<div class="sh" id="${id}" style="margin-top:34px"><h2>${esc(h)}</h2>${['tools', 'sub', 'learn'].includes(id) ? '' : `<span class="small">${list.length + (id === 'kids' ? (kids.match(/class="pcard/g) || []).length : 0)}</span>`}</div><div class="pgrid">${list.map((p) => productCard(p, lang)).join('')}${id === 'kids' ? kids : ''}</div>${id === 'tools' ? `<a class="dl" href="${L(lang, '/studio')}" style="display:block;text-decoration:none"><b>${ko ? '스튜디오에서 무료로 만들기 →' : ja ? 'スタジオで無料でつくる →' : 'Make your own for free in the Studio →'}</b><p class="small" style="margin:6px 0 0">${ko ? '명화 6천여 점이나 내 사진으로 달력·포스터·카드를 꾸며 바로 내려받아요.' : ja ? '6,000点以上の名画や自分の写真で、カレンダー・ポスター・カードをつくってすぐダウンロード。' : 'Design calendars, posters and cards with 6,000+ masterpieces or your own photos, then download.'}</p></a><a class="dl" href="${L(lang, TOOL_PBN_PATH)}" style="display:block;text-decoration:none"><b>${ko ? '내 사진으로 아크릴 번호 도안 만들기 (무료) →' : ja ? '写真から数字ぬりえ図案をつくる（無料）→' : 'Turn your photo into a paint-by-number (free) →'}</b><p class="small" style="margin:6px 0 0">${ko ? '반려동물·가족·여행 사진으로 번호 도안과 실제 물감 이름이 담긴 색 번호표를 만들어요. 사진은 서버에 올라가지 않아요.' : ja ? 'ペット・家族・旅行の写真から番号入り図案と実際の絵の具名の色番号表をつくります。写真はアップロードされません。' : 'Pets, family or travel photos → numbered outline and a colour key with real acrylic tube names. Your photo is never uploaded.'}</p></a>` : ''}${(EXTRA[id] || []).map((x) => top[x] || '').join('')}${id === 'sub' ? `<a class="dl" href="${L(lang, '/pricing')}" style="display:block;text-decoration:none"><b>${ko ? '월 $9 · 연 $79 · 평생 $199 →' : ja ? '月$9・年$79・永久$199 →' : '$9/month · $79/year · $199 lifetime →'}</b><p class="small" style="margin:6px 0 0">${ko ? '모든 상품과 명화 고화질 원본을 한 번에. 곧 오픈해요.' : ja ? 'すべての商品と名画の高画質原本。近日公開。' : 'Every product plus full-resolution masterpieces. Opening soon.'}</p></a>` : ''}`).join('')}</section>`;
  return html(layout(lang, { title: `${ko ? '상품' : ja ? 'ショップ' : 'Shop'} — ${t.site}`, desc: t.heroSub, path: '/shop', body }));
}
async function product(lang, env, slug) {
  const t = T[lang]; const p = PRODUCTS.find((x) => x.slug === slug); if (!p) return null; const c = p[lang];
  const RV = await getReviews(env, p.slug);
  const link0 = /^https:\/\/buy\.polar\.sh\//.test(p.checkout || '') ? p.checkout : env[p.checkout], kr = p.payapp && env[p.payapp];
  const link = saleOn(p) ? link0 : saleLink(p.slug, link0);
  const edUrl = p.kit ? L(lang, '/editor') + '?kit=' + p.kit + '&piece=invite&new=1' : p.editor ? L(lang, '/editor') + '?tpl=' + p.editor + '&new=1' : p.artist_slug ? L(lang, '/editor') + '?cal=' + p.artist_slug + '&new=1' : '';
  const btn = (href, label, note, cls) => href ? `<a class="paybtn ${cls}" href="${esc(href)}" rel="noopener"><b>${label}</b><span>${note}</span></a>` : `<span class="paybtn off" aria-disabled="true"><b>${label}</b><span>${t.soon}</span></span>`;
  const buy = lang === 'ko'
    ? `${priceHtml(lang, p)}<div class="paybtns">${kr ? btn(kr, t.payKr, t.payKrNote, 'kr') : ''}${btn(link, t.payGlobal, t.payGlobalNote, 'gl')}</div><p class="small">✓ ${t.guest}</p>${link && saleLive() && !saleOn(p) ? saleNote(lang, p.slug) : ''}`
    : `${priceHtml(lang, p)}<div class="paybtns">${btn(link, t.buy, 'Card · Apple Pay · Google Pay', 'gl')}</div><p class="small">✓ ${t.guest}</p>${link && saleLive() && !saleOn(p) ? saleNote(lang, p.slug) : ''}`;
  const body = `<section class="wrap sec"><nav class="crumb"><a href="${L(lang, '/shop')}">${t.nav.shop}</a></nav><div class="agrid">
<figure class="big"><img src="${(lang === 'ko' && p.imgKo) || p.img}" alt="${esc(c.name)}"></figure><div class="meta"><span class="lbl">${t.instant}</span><h1>${esc(c.name)}</h1>${starsInline(RV, lang)}
${c.body.map((x) => `<p>${esc(x)}</p>`).join('')}<h2 class="h3">${t.whatYouGet}</h2><ul class="ul">${c.get.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>
<div class="buy">${buy}</div>${edUrl ? `<a class="pill ghost tryed" href="${edUrl}">${lang === 'ko' ? '편집기에서 미리 꾸며 보기 →' : 'Try it in the editor →'}</a><p class="small">${lang === 'ko' ? '구매 전에도 무료로 꾸며 볼 수 있어요. 구매하면 워터마크 없는 300dpi 파일로 받아요.' : 'Design for free before you buy. After purchase, download watermark-free 300 dpi files.'}</p>` : ''}</div></div>${promoVid(p.slug, '', lang)}${(p.gallery || []).length ? `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin-top:32px">${p.gallery.map((g, i) => `<img src="${g}" alt="${esc(c.name)} ${i + 2}" loading="lazy" style="width:100%;height:auto;border-radius:6px;background:var(--soft)">`).join('')}</div>` : ''}${(c.faq || []).length ? `<div class="narrow" style="margin:40px auto 0"><h2 class="h3">${lang === 'ko' ? '자주 묻는 질문' : 'Frequently asked questions'}</h2>${c.faq.map(([q, a]) => `<details class="faq"><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join('')}</div>` : ''}</section>`;
  const prod = { '@context': 'https://schema.org', '@type': 'Product', name: c.name, image: [(lang === 'ko' && p.imgKo) || p.img, ...(p.gallery || [])].map((x) => 'https://arttripstudio.com' + x), description: c.short, brand: { '@type': 'Brand', name: 'Arttrip Studio' }, offers: { '@type': 'Offer', price: priceOf(p), priceCurrency: 'USD', ...(saleOn(p) ? { priceValidUntil: p.saleEnd } : saleOffer(p.slug, p.price)), url: 'https://arttripstudio.com' + L(lang, '/shop/' + p.slug), availability: link ? 'https://schema.org/InStock' : 'https://schema.org/PreOrder' } };
  Object.assign(prod, reviewLd(RV));
  const jsonld = (c.faq || []).length ? [prod, { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: c.faq.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) }] : prod;
  return html(layout(lang, { title: `${c.name} — ${t.site}`, desc: c.short, path: '/shop/' + p.slug, body: body + `<section class="wrap" style="padding-bottom:30px">${reviewHtml(lang, p.slug, RV)}</section>`, img: (lang === 'ko' && p.imgKo) || p.img, jsonld }));
}
function pricing(lang, env) {
  const t = T[lang];
  // subscriptions stay closed until member sign-in and the Polar webhook are configured, so nobody pays without getting the perks
  const open = membersReady(env) && !!env.POLAR_WEBHOOK_SECRET;
  const plan = (k, price, per, link, best) => `<div class="plan${best ? ' best' : ''}">${best ? `<span class="tag">${t.bestValue}</span>` : ''}<b>${t[k]}</b><div class="pr">$${price}<small>${per}</small></div>
<ul class="ul">${t.planPerks.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>${link ? `<a class="pill" href="${esc(link)}" data-polar-checkout>${t.subscribe}</a>` : `<span class="pill off">${t.soon}</span>`}</div>`;
  const body = `<section class="wrap sec center"><span class="lbl">${t.nav.pricing}</span><h1>${t.pricingTitle}</h1><p class="sub">${t.pricingSub}</p>
<div class="plans">${plan('monthly', 9, t.perMonth, open && env.POLAR_SUB_MONTHLY)}${plan('yearly', 79, t.perYear, open && env.POLAR_SUB_YEARLY, true)}${plan('lifetime', 199, t.perOnce, open && env.POLAR_LIFETIME)}</div><p class="small" style="margin-top:14px">${lang === 'ko' ? '결제할 때 쓴 이메일과 같은 구글 계정으로 사이트에 로그인하면 회원 혜택(모든 상품 무료 다운로드)이 바로 적용돼요.' : lang === 'ja' ? 'お支払いと同じメールアドレスのGoogleアカウントでログインすると、会員特典（全商品ダウンロード）がすぐに使えます。' : 'Sign in with the Google account that uses the same email you paid with, and every download unlocks right away.'}</p>${lang === 'ko' ? `<p class="small">${esc(T.ko.payNote)}</p>` : ''}</section>`;
  return html(layout(lang, { title: `${t.nav.pricing} — ${t.site}`, desc: t.pricingSub, path: '/pricing', body }));
}
const INFO = {
  about: { en: ['About Arttrip Studio', ['Arttrip Studio is an independent digital design studio based in Incheon, South Korea. We make printable and digital products: planners, calendars, wall art, coloring books, puzzle books, classroom worksheets and paint-by-number patterns.', 'Many of our designs start from public-domain masterpieces in museum open-access collections, which we restore and turn into new layouts. Everything else is drawn and written in our studio.', 'Every product is a downloadable file delivered instantly after payment, so there is nothing to ship. Each product page lists what is inside: page count, sizes and the language of the printed pages.', 'Questions? Email hello@arttripstudio.com or see our Contact page.']], ko: ['아트트립 스튜디오 소개', ['아트트립 스튜디오는 대한민국 인천에 있는 독립 디지털 디자인 스튜디오예요. 플래너, 달력, 벽걸이 그림, 컬러링북, 퍼즐북, 교실 학습지, 번호 그림 도안 같은 인쇄용·디지털 상품을 만들어요.', '많은 디자인은 미술관이 공개한 퍼블릭 도메인 명화를 손질해 새롭게 구성한 것이고, 나머지는 스튜디오에서 직접 그리고 써요.', '모든 상품은 결제 즉시 내려받는 파일이라 배송이 없어요. 상품마다 페이지 수, 크기, 인쇄 페이지의 언어를 안내해요.', '문의: hello@arttripstudio.com 또는 문의하기 페이지를 이용해 주세요.']] },
  license: { en: ['License', 'The artworks themselves are in the public domain. Our designs, layouts and restored files may be used for personal projects and small-shop products (up to 500 physical units per design). Reselling or sharing the files themselves, or uploading them to print-on-demand stores, is not allowed.'], ko: ['이용 범위', '작품 자체는 퍼블릭 도메인이에요. 우리가 만든 디자인·레이아웃·보정 파일은 개인 용도와 소규모 상품 제작(디자인당 실물 500개까지)에 쓸 수 있어요. 파일 자체를 재판매·공유하거나 주문형 인쇄(POD) 사이트에 올리는 것은 안 돼요.'] },
  privacy: { en: ['Privacy', 'We only keep what we need to deliver your purchase. Payments are handled by our payment partner; we never see your card details.'], ko: ['개인정보', '구매한 파일을 전달하는 데 필요한 정보만 보관해요. 결제는 결제 대행사가 처리하며, 카드 정보는 저희가 볼 수 없어요.'] },
  contact: { en: ['Contact Us', ['Arttrip Studio — independent digital design studio, Incheon, Republic of Korea.', 'Email: hello@arttripstudio.com', 'We answer within 1–2 business days (Korea Standard Time). For order help, include the email you paid with and the product name.', 'Payments are processed by our payment partner Polar. Downloads appear on the product page and in your account right after payment.', 'Policies: see Terms & Refund Policy, Privacy and License in the footer.']], ko: ['문의하기', ['아트트립 스튜디오 — 대한민국 인천의 독립 디지털 디자인 스튜디오', '이메일: hello@arttripstudio.com', '영업일 기준 1~2일 안에 답변드려요(한국 시간). 주문 문의는 결제한 이메일과 상품 이름을 함께 적어 주세요.', '결제는 결제 대행사 Polar가 처리해요. 결제 직후 상품 페이지와 내 계정에서 바로 내려받을 수 있어요.', '정책: 아래쪽의 약관 및 환불 정책, 개인정보, 이용 범위를 확인해 주세요.']] },
  terms: { en: ['Terms & Refund Policy', 'Digital products are delivered instantly as downloadable files. Because files cannot be returned once downloaded, all sales are final and we do not offer returns, exchanges or refunds. If a file is damaged or does not open, contact us and we will fix it or send a working replacement.'], ko: ['약관 및 환불 정책', '디지털 상품은 결제 즉시 다운로드 파일로 전달돼요. 내려받은 파일은 돌려받을 수 없어서 반품·교환·환불은 되지 않아요. 파일이 깨졌거나 열리지 않으면 연락 주세요. 고치거나 정상 파일로 다시 보내 드려요.'] },
};
function info(lang, k) {
  const [h, p0] = INFO[k][lang] || INFO[k].en;
  const ps = Array.isArray(p0) ? p0 : [p0];
  const em = (x) => esc(x).replace('hello@arttripstudio.com', '<a href="mailto:hello@arttripstudio.com">hello@arttripstudio.com</a>');
  const ld = k === 'contact' ? `<script type="application/ld+json">${JSON.stringify({ '@context': 'https://schema.org', '@type': 'Organization', name: 'Arttrip Studio', url: 'https://www.arttripstudio.com', sameAs: ['https://www.youtube.com/channel/UCD5LjkSsI4yMD0PlSfLyBTA', 'https://www.instagram.com/arttripstudio/', 'https://www.pinterest.com/arttripstudio/'], email: 'hello@arttripstudio.com', address: { '@type': 'PostalAddress', addressLocality: 'Incheon', addressCountry: 'KR' }, contactPoint: { '@type': 'ContactPoint', contactType: 'customer support', email: 'hello@arttripstudio.com', availableLanguage: ['English', 'Korean'] } })}</script>` : '';
  return html(layout(lang, { title: `${h} — ${T[lang].site}`, desc: ps.join(' ').slice(0, 150), path: '/' + k, body: `<section class="wrap sec narrow"><h1>${esc(h)}</h1>${ps.map((x) => `<p>${em(x)}</p>`).join('')}</section>${ld}` }));
}
async function notFound(lang) {
  const t = T[lang];
  return html(layout(lang, { title: t.notFound, desc: t.notFound, path: '/', body: `<section class="wrap sec center"><h1>${t.notFound}</h1><a class="pill" href="${L(lang, '/')}">${t.back}</a></section>` }), 404);
}

// ---------- product feed (Google Merchant Center free listings, Pinterest catalog) ----------
async function productFeed(url, env) {
  const ix = await pkIndex(env); const X = (t) => String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const items = [];
  for (const it of ix) {
    const name = it.en && it.en.name; const v = it.gv || it.v || ''; if (!name || !it.p || !it.s) continue;
    if (!/\.(jpe?g|png|webp)(\?|$)/i.test(v)) continue;
    const img = v.startsWith('http') ? v : url.origin + v;
    const desc = name + ' — instant digital download (printable PDF) from Arttrip Studio. Nothing is shipped.';
    const gid = it.s.length <= 50 ? it.s : it.s.slice(0, 41) + '-' + (Array.from(it.s).reduce((h, c) => (h * 33 + c.charCodeAt(0)) >>> 0, 5381)).toString(36).slice(0, 8);
    items.push(`<item><g:id>${X(gid)}</g:id><title>${X(name.slice(0, 150))}</title><description>${X(desc)}</description><link>${url.origin}/shop/c/${encodeURIComponent(it.s)}</link><g:image_link>${X(img)}</g:image_link><g:price>${Number(it.p).toFixed(2)} USD</g:price>${saleLive() ? `<g:sale_price>${salePrice(it.s, Number(it.p)).toFixed(2)} USD</g:sale_price><g:sale_price_effective_date>2026-12-10T00:00+09:00/2026-12-20T23:59+09:00</g:sale_price_effective_date>` : ''}<g:availability>in_stock</g:availability><g:condition>new</g:condition><g:brand>Arttrip Studio</g:brand><g:identifier_exists>no</g:identifier_exists><g:google_product_category>Media &gt; Books</g:google_product_category><g:product_type>${X(it.f === 'wb-cls' ? 'Printables > Kids & Classroom' : it.f === 'wb-life' ? 'Printables > Planners & Organizers' : 'Printables > Art & Puzzles')}</g:product_type><g:custom_label_0>${X(it.ch || it.k || '')}</g:custom_label_0></item>`);
  }
  return new Response(`<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel><title>Arttrip Studio printables</title><link>${url.origin}</link><description>Printable PDFs: planners, worksheets, coloring books, puzzles, wall art</description>${items.join('')}</channel></rss>`, { headers: { 'content-type': 'application/xml; charset=utf-8', 'cache-control': 'public, max-age=3600' } });
}

// ---------- sitemaps ----------
// IndexNow: tell Bing, Yandex, Naver, Seznam and other participating engines about every page at once (token-protected)
async function indexNow(req, env, url) {
  let b; try { b = await req.json(); } catch { return new Response('bad', { status: 400 }); }
  const h = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(String(b.tok || ''))))).map((x) => x.toString(16).padStart(2, '0')).join('');
  if (h !== env.PK_HASH) return new Response('no', { status: 403 });
  const urls = [];
  for (const lg of ['en', 'ko', 'ja']) { const r = await sitemapPart(url, env, 'pages', lg, 1); const t = await r.text(); for (const m of t.matchAll(/<loc>([^<]+)<\/loc>/g)) urls.push(m[1].replace(/&amp;/g, '&')); }
  const out = [];
  for (const ep of ['https://api.indexnow.org/IndexNow', 'https://searchadvisor.naver.com/indexnow']) {
    for (let i = 0; i < urls.length; i += 9000) { const r = await fetch(ep, { method: 'POST', headers: { 'content-type': 'application/json; charset=utf-8' }, body: JSON.stringify({ host: url.host, key: '18c26b608ca06adbb90a4027454a1b19', keyLocation: url.origin + '/18c26b608ca06adbb90a4027454a1b19.txt', urlList: urls.slice(i, i + 9000) }) }); out.push(ep.split('/')[2] + ' ' + r.status); }
  }
  return new Response(JSON.stringify({ urls: urls.length, out }), { headers: { 'content-type': 'application/json', 'access-control-allow-origin': '*' } });
}
async function sitemapIndex(url, env) {
  const n = (await one(env, 'SELECT COUNT(*) n FROM artworks')).n; const parts = Math.max(1, Math.ceil(n / SITEMAP_SIZE));
  const locs = [];
  for (const lg of ['en', 'ko']) { locs.push(`${url.origin}/sitemaps/pages-${lg}-1.xml`); for (let i = 1; i <= parts; i++) locs.push(`${url.origin}/sitemaps/art-${lg}-${i}.xml`); }
  locs.push(`${url.origin}/sitemaps/pages-ja-1.xml`); for (const c of Object.keys(TR_LANGS)) locs.push(`${url.origin}/sitemaps/pages-${c}-1.xml`);
  return xml(`<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${locs.map((l) => `<sitemap><loc>${l}</loc></sitemap>`).join('')}</sitemapindex>`);
}
async function sitemapPart(url, env, kind, lg, n) {
  const pre = url.origin + (lg === 'en' ? '' : '/' + lg);
  const alt = (p) => `<xhtml:link rel="alternate" hreflang="en" href="${url.origin}${p}"/><xhtml:link rel="alternate" hreflang="ko" href="${url.origin}/ko${p === '/' ? '' : p}"/>${p.startsWith('/shop/c') || p === TOOL_PBN_PATH ? `<xhtml:link rel="alternate" hreflang="ja" href="${url.origin}/ja${p}"/>` : ''}${TR_PAGES.test(p) ? Object.keys(TR_LANGS).filter((c) => trHas(c, p)).map((c) => `<xhtml:link rel="alternate" hreflang="${c}" href="${url.origin}/${c}${p === '/' ? '' : p}"/>`).join('') : ''}`;
  let paths = [];
  if (kind === 'pages' && TR_LANGS[lg]) { paths = ['/', '/christmas', '/new-year', '/shop', '/shop/c', '/pricing', '/about', '/contact', '/license', '/privacy', '/terms', TOOL_PBN_PATH, ...AI_PATHS, ...(await pkPaths(env))];  paths = paths.filter((x) => trHas(lg, x));}
  else if (kind === 'pages' && lg === 'ja') { paths = [...(await pkPaths(env)), TOOL_PBN_PATH, '/christmas', '/new-year']; }
  else if (kind === 'pages') {
    paths = ['/', '/christmas', '/new-year', '/stories', ...STORIES.map((x) => '/stories/' + x.slug), '/collections', '/collections/architecture', '/collections/landscape', '/art', '/studio', TOOL_PBN_PATH, ...AI_PATHS, '/originals', '/illustrations', ...Object.keys(IL_CATS).map((k) => '/illustrations/' + k), '/shop', '/pricing', '/about', '/contact', '/terms', '/license', ...Object.keys(THEMES).map((k) => '/art/theme/' + k), ...PRODUCTS.map((p) => '/shop/' + p.slug)];
    paths.push(...(await pkPaths(env)));
    if (lg === 'en' && CUSTOM_READY) paths.push('/custom', ...CUSTOM.filter((c) => c.imgs).map((c) => '/custom/' + c.s));
    const artists = await all(env, 'SELECT artist_slug s, COUNT(*) c FROM artworks GROUP BY artist_slug HAVING c >= 2');
    paths.push(...artists.map((a) => '/artist/' + a.s));
  } else {
    const rows = await all(env, 'SELECT slug FROM artworks ORDER BY rowid LIMIT ? OFFSET ?', SITEMAP_SIZE, (n - 1) * SITEMAP_SIZE);
    paths = rows.map((r) => '/art/' + r.slug);
  }
  const body = paths.map((p) => `<url><loc>${pre}${p === '/' && lg !== 'en' ? '' : p}</loc>${alt(p)}</url>`).join('');
  return xml(`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">${body}</urlset>`);
}

// ---------- studio data ----------
async function libData(env) {
  const rows = await all(env, 'SELECT id, title t, title_ko tk, artist a, artist_ko ak, artist_slug "as", w, h, theme FROM artworks ORDER BY rowid');
  return new Response(JSON.stringify(rows), { headers: { 'content-type': 'application/json', 'cache-control': 'public, max-age=600' } });
}
const KIT_BENEFITS = { dino: '8d69c3a1-0fb3-4f95-9075-900263e32507', fly: '27543cd9-6650-415f-8ec0-92f0e1428c2d', wed: '181cba44-ef9f-4629-8e54-164a0873bd4c', arch: 'ff131b91-e392-4103-a2fc-251e642fd700', bloom: 'f4ef4d4a-73db-4436-922d-14619a39153e', bear: 'db9268b3-bad6-4c83-b7d0-61413ce31eed' };
// License keys from Polar purchases unlock full-quality editor exports.
async function license(req, env) {
  let key = '', kit = '';
  try { const b = await req.json(); key = String(b.key || '').trim().slice(0, 100); kit = String(b.kit || '').slice(0, 20); } catch { }
  const J = (o) => new Response(JSON.stringify(o), { headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
  if (!key) return J({ ok: false });
  if (env.EDITOR_MASTER_KEY && key === env.EDITOR_MASTER_KEY) return J({ ok: true });
  if (!env.POLAR_ORG_ID) return J({ ok: false, reason: 'not configured' });
  try {
    const r = await fetch('https://api.polar.sh/v1/customer-portal/license-keys/validate', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ key, organization_id: env.POLAR_ORG_ID }) });
    const j = await r.json().catch(() => ({}));
    const valid = r.ok && (j.status === 'granted' || j.status === undefined) && !!j.id;
    // party-kit keys unlock only their own kit; editor keys never unlock a kit
    const kitOf = Object.keys(KIT_BENEFITS).find((k) => KIT_BENEFITS[k] === j.benefit_id) || '';
    return J({ ok: valid && kitOf === kit });
  } catch { return J({ ok: false }); }
}
function editor(lang, url) {
  const ko = lang === 'ko', ja = lang === 'ja';
  const fams = ['Lora:ital,wght@0,400;0,600;1,400', 'Playfair+Display:ital,wght@0,400;0,600;1,400', 'Cormorant+Garamond:ital,wght@0,400;0,600;1,400', 'DM+Serif+Display', 'Libre+Baskerville:ital,wght@0,400;0,700;1,400', 'Special+Elite', 'Courier+Prime', 'Caveat:wght@400;700', 'Dancing+Script:wght@400;700', 'Homemade+Apple', 'Amatic+SC:wght@400;700', 'Fredoka:wght@500;600;700', 'Pinyon+Script', 'Josefin+Sans:wght@400;600', 'Inter:wght@400;600;700', 'Bebas+Neue', 'Noto+Serif+KR:wght@400;700', 'Gowun+Batang:wght@400;700', 'Noto+Sans+KR:wght@400;700', 'Nanum+Pen+Script', 'Gaegu:wght@400;700'];
  const title = ko ? '아트트립 에디터 — 명화 달력·아트페이퍼 편집' : 'Arttrip Editor — Edit Masterpiece Calendars and Art Papers';
  return new Response(`<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>${title}</title><meta name="robots" content="noindex"><link rel="icon" href="/favicon.svg"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?${fams.map((f) => 'family=' + f).join('&')}&display=swap" rel="stylesheet"><link rel="stylesheet" href="/editor/editor.css"></head><body><div id="ed" data-lang="${lang}"></div><script src="/editor/editor.js?v=sns1"></script></body></html>`, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });
}
async function studioData(url, env) {
  const want = (url.searchParams.get('art') || '').replace(/[^0-9]/g, '');
  const rows = await all(env, "SELECT id, title t, title_ko tk, artist a, artist_ko ak, w, h, theme FROM artworks WHERE title_ko <> '' ORDER BY rowid LIMIT 120");
  if (want && !rows.find((r) => r.id === want)) { const r = await one(env, 'SELECT id, title t, title_ko tk, artist a, artist_ko ak, w, h, theme FROM artworks WHERE id = ?', want); if (r) rows.unshift(r); }
  return new Response(JSON.stringify(rows), { headers: { 'content-type': 'application/json', 'cache-control': 'public, max-age=600' } });
}

// Japanese pages fall back to English data wherever a Japanese text is not written yet
Object.assign(T.ja, { ...T.en, ...T.ja });
[PRODUCTS, THEMES, IL_CATS, IL_STYLES, STORIES, COLS, INFO, ORIG_LINES, PHOTOS].forEach((o) => fillJa(o));
