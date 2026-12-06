// Machine-translated language editions (de / fr / es).
// The page is rendered in English, then its visible text is translated with
// Workers AI and cached for good in D1 (table `tr`). Pages that are not fully
// translated yet are served with noindex and are not cached, so each visit
// (or crawl) fills in more until the page is complete.
export const TR_LANGS = { de: 'German', fr: 'French', es: 'Spanish', zh: 'Simplified Chinese', hi: 'Hindi', id: 'Indonesian', vi: 'Vietnamese' };
export const TR_NAMES = { de: 'Deutsch', fr: 'Français', es: 'Español', zh: '中文', hi: 'हिन्दी', id: 'Bahasa Indonesia', vi: 'Tiếng Việt' };
// newer editions: only the home, shop list and info pages (keeps crawl volume down)
export const TR_LITE = new Set(['hi', 'id', 'vi']);
export const TR_LITE_PAGES = /^\/($|christmas$|new-year$|shop(\/c)?$|pricing$|about$|license$|privacy$|terms$)/;
export const trHas = (c, p) => !!TR_LANGS[c] && TR_PAGES.test(p) && (!TR_LITE.has(c) || TR_LITE_PAGES.test(p));
export const TR_PAGES = /^\/($|christmas$|new-year$|tools\/photo-paint-by-number$|tools\/ai-(coloring|art)$|shop(\/c(\/[a-z0-9-]+)?)?$|pricing$|about$|license$|privacy$|terms$)/;

// known machine-translation mistakes, corrected after translation
const FIX = { zh: [['李钟瑞', '李仲燮'], ['张承晖', '张承业'], ['何荣', '许炼']], es: [['reventaos', 'revendidos']] };
const MODEL = '@cf/meta/llama-3.1-8b-instruct-fast';
const MAX_NEW = 160; // strings translated per request
const CHUNK = 20;    // strings per AI call
const SKIP = new Set(['Arttrip', 'Arttrip Studio', 'Studio', 'English', '한국어', '日本語', 'Deutsch', 'Français', 'Español', '中文', 'हिन्दी', 'Bahasa Indonesia', 'Tiếng Việt', 'PDF', 'A4', 'Letter', 'US Letter', 'A3', 'A2']);

const dec = (s) => s.replace(/&(amp|lt|gt|quot|#39|#x27|nbsp);|&#(\d+);/g, (m, n, d) => d ? String.fromCharCode(+d) : ({ amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'", '#x27': "'", nbsp: ' ' }[n]));
const enc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
async function hash(s) { const b = await crypto.subtle.digest('SHA-1', new TextEncoder().encode(s)); return [...new Uint8Array(b)].slice(0, 12).map((x) => x.toString(16).padStart(2, '0')).join(''); }
const wanted = (s) => s.length <= 2000 && /[A-Za-z]{2,}/.test(s) && !SKIP.has(s) && !/^(https?:|\/|[\w.-]+@[\w.-]+$)/.test(s) && !/^[\d\s$.,:×x%·—–-]*[A-Za-z]{0,2}[\d\s$.,:×x%·—–-]*$/.test(s);

let ready = false; export let LAST = '';
async function ensure(db) { if (ready) return; await db.prepare('CREATE TABLE IF NOT EXISTS tr (lang TEXT NOT NULL, h TEXT NOT NULL, out TEXT NOT NULL, PRIMARY KEY (lang, h))').run(); ready = true; }


const G_DAILY = 15000; // characters per day (free tier: 500k / month)
async function gUsed(db, day) { await db.prepare('CREATE TABLE IF NOT EXISTS trusage (day TEXT PRIMARY KEY, chars INTEGER NOT NULL)').run(); const r = await db.prepare('SELECT chars FROM trusage WHERE day = ?').bind(day).first(); return r ? r.chars : 0; }
async function gBatch(env, lang, list) {
  if (!env.GOOGLE_TRANSLATE_KEY) return null;
  try {
    const r = await fetch('https://translation.googleapis.com/language/translate/v2?key=' + encodeURIComponent(env.GOOGLE_TRANSLATE_KEY), { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ q: list, source: 'en', target: lang, format: 'text' }) });
    const j = await r.json().catch(() => null);
    if (!r.ok) { LAST = 'google ' + r.status + ' ' + JSON.stringify(j && j.error && j.error.message || '').slice(0, 150); return null; }
    const out = j && j.data && j.data.translations && j.data.translations.map((x) => x.translatedText);
    return out && out.length === list.length ? out : null;
  } catch (e) { LAST = 'google ' + String(e).slice(0, 150); return null; }
}

async function aiBatch(env, lang, list) {
  const sys = `You translate website text for Arttrip Studio, an online shop of printable digital art (calendars, paint-by-number patterns, puzzle books, coloring books, posters). Translate every string in the user's JSON array from English into natural, fluent ${TR_LANGS[lang]} as a native copywriter would. Keep unchanged: artwork titles in quotes or after a painter's name, people's names, the brand "Arttrip Studio"/"Arttrip", prices like $2, paper sizes (A4, US Letter), numbers, emoji, and symbols such as → › · —. Keep each string's meaning; do not add or drop information. Glossary: "Printable" (as in a product you print at home) = German "zum Ausdrucken", French "à imprimer", Spanish "para imprimir" — never "Imprescindible"/"Druck"; "Undated" = "undatiert"/"non daté"/"sin fecha"; "Pantry" = "Vorratskammer"/"garde-manger"/"despensa"; "Instant download" = "Sofort-Download"/"Téléchargement immédiat"/"Descarga inmediata"; "Pages" in product names must be translated too; "Worksheets" = "Arbeitsblätter"/"fiches d'exercices"/"hojas de ejercicios"; "Answer key" = "Lösungen"/"corrigé"/"solucionario"; "Fact families" = "Rechenfamilien"/"familles de calcul"/"familias de operaciones"; "Mazes" = "Labyrinthe"/"labyrinthes"/"laberintos"; "Handwriting paper" = "Schreiblernpapier"/"papier d'écriture"/"papel para caligrafía"; "Counting money" = "Geld zählen"/"compter l'argent"/"contar dinero"; "Drills" = "Übungsblätter"/"exercices"/"ejercicios"; "Edges" (of 3D shapes) = "Kanten"/"arêtes"/"aristas"; "Shade" = "ausmalen"/"colorier"/"sombrear". Answer with ONLY a JSON array of exactly ${list.length} strings, same order.`;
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
export async function translatePage(env, lang, page, origin, preset) {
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
  const map = new Map(preset || []);
  let complete = true;
  if (list.length && env.UDB && (env.AI || env.GOOGLE_TRANSLATE_KEY)) {
    await ensure(env.UDB);
    const hs = await Promise.all(list.map(hash));
    const byH = new Map(hs.map((h, i) => [h, list[i]]));
    for (let i = 0; i < hs.length; i += 90) {
      const part = hs.slice(i, i + 90);
      const rows = (await env.UDB.prepare(`SELECT h, out FROM tr WHERE lang = ? AND h IN (${part.map(() => '?').join(',')})`).bind(lang, ...part).all()).results || [];
      for (const r of rows) { const k = byH.get(r.h); if (!map.has(k)) map.set(k, r.out); }
    }
    const miss = list.filter((x) => !map.has(x));
    const now = miss.slice(0, MAX_NEW);
    if (miss.length > now.length) complete = false;
    const chunks = []; for (let i = 0; i < now.length; i += CHUNK) chunks.push(now.slice(i, i + CHUNK));
    let outs = chunks.map(() => null);
    if (env.GOOGLE_TRANSLATE_KEY) {
      const day = new Date().toISOString().slice(0, 10); let used = await gUsed(env.UDB, day), spent = 0;
      for (let i = 0; i < chunks.length; i++) { const n = chunks[i].join('').length; if (used + spent + n > G_DAILY) break; outs[i] = await gBatch(env, lang, chunks[i]); if (outs[i]) spent += n; }
      if (spent) await env.UDB.prepare('INSERT INTO trusage (day, chars) VALUES (?, ?) ON CONFLICT(day) DO UPDATE SET chars = chars + excluded.chars').bind(day, spent).run();
    }
    const rest = chunks.map((c, i) => (outs[i] ? null : i)).filter((i) => i !== null);
    if (env.AI && rest.length) { const ai = await Promise.all(rest.map((i) => aiBatch(env, lang, chunks[i]))); rest.forEach((i, k) => { outs[i] = ai[k]; }); }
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
    if (/^\/(ko|ja|de|fr|es|zh|hi|id|vi)(\/|$)/.test(pp) || !TR_PAGES.test(pp)) return m;
    return ` ${a}="/${lang}${pp === '/' ? '' : pp}${q}"`;
  });
  for (const [a, b] of (FIX[lang] || [])) s = s.split(a).join(b);
  if (!complete) s = s.replace('</head>', '<meta name="robots" content="noindex"></head>');
  s = s.replace(/\u0000(\d+)\u0000/g, (m, i) => keep[+i]);
  return { html: s, complete, info: `n=${list.length} have=${map.size} last=${LAST}` };
}
