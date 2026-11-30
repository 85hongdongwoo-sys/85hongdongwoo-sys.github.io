// Machine-translated language editions (de / fr / es).
// The page is rendered in English, then its visible text is translated with
// Workers AI and cached for good in D1 (table `tr`). Pages that are not fully
// translated yet are served with noindex and are not cached, so each visit
// (or crawl) fills in more until the page is complete.
export const TR_LANGS = { de: 'German', fr: 'French', es: 'Spanish' };
export const TR_NAMES = { de: 'Deutsch', fr: 'Français', es: 'Español' };
export const TR_PAGES = /^\/($|tools\/photo-paint-by-number$|tools\/ai-(coloring|art)$|shop(\/c(\/[a-z0-9-]+)?)?$|pricing$|about$|license$|privacy$|terms$)/;

const MODEL = '@cf/meta/llama-3.1-8b-instruct-fast';
const MAX_NEW = 160; // strings translated per request
const CHUNK = 20;    // strings per AI call
const SKIP = new Set(['Arttrip', 'Arttrip Studio', 'Studio', 'English', '한국어', '日本語', 'Deutsch', 'Français', 'Español', 'PDF', 'A4', 'Letter', 'US Letter', 'A3', 'A2']);

const dec = (s) => s.replace(/&(amp|lt|gt|quot|#39|#x27|nbsp);|&#(\d+);/g, (m, n, d) => d ? String.fromCharCode(+d) : ({ amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'", '#x27': "'", nbsp: ' ' }[n]));
const enc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
async function hash(s) { const b = await crypto.subtle.digest('SHA-1', new TextEncoder().encode(s)); return [...new Uint8Array(b)].slice(0, 12).map((x) => x.toString(16).padStart(2, '0')).join(''); }
const wanted = (s) => s.length <= 2000 && /[A-Za-z]{2,}/.test(s) && !SKIP.has(s) && !/^(https?:|\/|[\w.-]+@[\w.-]+$)/.test(s) && !/^[\d\s$.,:×x%·—–-]*[A-Za-z]{0,2}[\d\s$.,:×x%·—–-]*$/.test(s);

let ready = false; export let LAST = '';
async function ensure(db) { if (ready) return; await db.prepare('CREATE TABLE IF NOT EXISTS tr (lang TEXT NOT NULL, h TEXT NOT NULL, out TEXT NOT NULL, PRIMARY KEY (lang, h))').run(); ready = true; }

async function aiBatch(env, lang, list) {
  const sys = `You translate website text for Arttrip Studio, an online shop of printable digital art (calendars, paint-by-number patterns, puzzle books, coloring books, posters). Translate every string in the user's JSON array from English into natural, fluent ${TR_LANGS[lang]} as a native copywriter would. Keep unchanged: artwork titles in quotes or after a painter's name, people's names, the brand "Arttrip Studio"/"Arttrip", prices like $2, paper sizes (A4, US Letter), numbers, emoji, and symbols such as → › · —. Keep each string's meaning; do not add or drop information. Answer with ONLY a JSON array of exactly ${list.length} strings, same order.`;
  try {
    const r = await env.AI.run(MODEL, { max_tokens: 3500, temperature: 0.2, messages: [{ role: 'system', content: sys }, { role: 'user', content: JSON.stringify(list) }] });
    let t = typeof r?.response === 'string' ? r.response.trim() : '';
    LAST = 'resp:' + (typeof r?.response) + ':' + String(t).slice(0, 120);
    if (typeof r?.response === 'object' && Array.isArray(r.response)) return r.response.length === list.length ? r.response.map(String) : null;
    const a = t.indexOf('['), b = t.lastIndexOf(']'); if (a < 0 || b < a) return null;
    const arr = JSON.parse(t.slice(a, b + 1));
    return Array.isArray(arr) && arr.length === list.length && arr.every((x) => typeof x === 'string' && x.trim()) ? arr : null;
  } catch (e) { LAST = String(e && e.message || e).slice(0, 200); return null; }
}

// Returns { html, complete }
export async function translatePage(env, lang, page, origin) {
  // 1. shield scripts, styles, svg, comments, JSON-LD
  const keep = [];
  let s = page.replace(/<(script|style|svg|textarea)\b[\s\S]*?<\/\1>|<!--[\s\S]*?-->/gi, (m) => `\u0000${keep.push(m) - 1}\u0000`);
  // 2. collect strings
  const items = new Set();
  const take = (raw) => { const t = dec(raw).replace(/\s+/g, ' ').trim(); if (wanted(t)) items.add(t); return t; };
  s.replace(/>([^<>\u0000]+)</g, (m, t) => { take(t); return m; });
  s.replace(/\s(alt|title|placeholder|aria-label)="([^"]*)"/g, (m, a, v) => { take(v); return m; });
  s.replace(/<meta (?:name="description"|property="og:(?:title|description)") content="([^"]*)"/g, (m, v) => { take(v); return m; });
  const list = [...items];
  const map = new Map();
  let complete = true;
  if (list.length && env.UDB && env.AI) {
    await ensure(env.UDB);
    const hs = await Promise.all(list.map(hash));
    const byH = new Map(hs.map((h, i) => [h, list[i]]));
    for (let i = 0; i < hs.length; i += 90) {
      const part = hs.slice(i, i + 90);
      const rows = (await env.UDB.prepare(`SELECT h, out FROM tr WHERE lang = ? AND h IN (${part.map(() => '?').join(',')})`).bind(lang, ...part).all()).results || [];
      for (const r of rows) map.set(byH.get(r.h), r.out);
    }
    const miss = list.filter((x) => !map.has(x));
    const now = miss.slice(0, MAX_NEW);
    if (miss.length > now.length) complete = false;
    const chunks = []; for (let i = 0; i < now.length; i += CHUNK) chunks.push(now.slice(i, i + CHUNK));
    const outs = await Promise.all(chunks.map((c) => aiBatch(env, lang, c)));
    const ins = [];
    chunks.forEach((c, i) => {
      const o = outs[i]; if (!o) { complete = false; return; }
      c.forEach((src, j) => { map.set(src, o[j]); ins.push(env.UDB.prepare('INSERT OR REPLACE INTO tr (lang, h, out) VALUES (?, ?, ?)').bind(lang, hs[list.indexOf(src)], o[j])); });
    });
    for (let i = 0; i < ins.length; i += 50) await env.UDB.batch(ins.slice(i, i + 50));
  } else if (list.length) complete = false;
  const tr = (raw) => { const lead = raw.match(/^\s*/)[0], tail = raw.match(/\s*$/)[0]; const t = dec(raw).replace(/\s+/g, ' ').trim(); return map.has(t) ? lead + enc(map.get(t)) + tail : raw; };
  // 3. replace text and attributes
  s = s.replace(/>([^<>\u0000]+)</g, (m, t) => '>' + tr(t) + '<');
  s = s.replace(/\s(alt|title|placeholder|aria-label)="([^"]*)"/g, (m, a, v) => ` ${a}="${tr(v).trim()}"`);
  s = s.replace(/(<meta (?:name="description"|property="og:(?:title|description)") content=")([^"]*)"/g, (m, a, v) => a + tr(v).trim() + '"');
  // 4. language, canonical, internal links
  s = s.replace(/<html lang="en">/, `<html lang="${lang}">`);
  s = s.replace(/(<link rel="canonical" href=")([^"]*)"/, (m, a, v) => { const u = new URL(v); return a + origin + '/' + lang + (u.pathname === '/' ? '' : u.pathname) + '"'; });
  s = s.replace(/\s(href|action)="(\/[^"#?]*)([^"]*)"/g, (m, a, p, q) => {
    const pp = p.replace(/\/+$/, '') || '/';
    if (/^\/(ko|ja|de|fr|es)(\/|$)/.test(pp) || !TR_PAGES.test(pp)) return m;
    return ` ${a}="/${lang}${pp === '/' ? '' : pp}${q}"`;
  });
  if (!complete) s = s.replace('</head>', '<meta name="robots" content="noindex"></head>');
  s = s.replace(/\u0000(\d+)\u0000/g, (m, i) => keep[+i]);
  return { html: s, complete, info: `n=${list.length} have=${map.size} last=${LAST}` };
}
