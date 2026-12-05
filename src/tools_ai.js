// AI tools: (A) AI coloring page maker, (B) AI art maker.
// Images are generated with the Workers AI binding (env.AI) and returned directly — nothing is stored server-side.
// Daily limits live in one SQLite-backed Durable Object (AIQ): one tiny row update per image, no KV writes.
import { DurableObject } from 'cloudflare:workers';
import { currentUser, membersReady } from './auth.js';

// ---------- models (see Workers AI pricing; 1 neuron = $0.000011 above the free 10,000 neurons/day) ----------
const M = {
  schnell: '@cf/black-forest-labs/flux-1-schnell',
  k4: '@cf/black-forest-labs/flux-2-klein-4b',
  k9: '@cf/black-forest-labs/flux-2-klein-9b',
  dev: '@cf/black-forest-labs/flux-2-dev',
};
const TEXT_MODELS = ['@cf/meta/llama-3.3-70b-instruct-fp8-fast', '@cf/google/gemma-3-12b-it', '@cf/meta/llama-4-scout-17b-16e-instruct'];
const GUARD = '@cf/meta/llama-guard-3-8b';
const tiles = (w, h) => (w * h) / 262144;
const NEURONS = {
  [M.schnell]: (w, h, s) => 4.8 * 4 + 9.6 * (s || 4),
  [M.k4]: (w, h) => 26.05 * tiles(w, h),
  [M.k9]: (w, h) => 1363.64 + 181.82 * Math.max(0, (w * h) / 1048576 - 1),
  [M.dev]: (w, h, s) => 37.5 * tiles(w, h) * (s || 25),
};
const TEXT_NEURONS = 60; // translation/safety model + Llama Guard per request (generous estimate)

// ---------- prompts ----------
const NO_TEXT = 'No text, no letters, no words, no signature, no watermark, no frame or border.';
export const STYLES = {
  oil: { en: 'Oil painting', ko: '유화', ja: '油彩画', p: (s) => `A museum-quality oil painting on canvas of ${s}. Rich, confident brushwork with visible impasto texture, luminous layered glazes, warm natural light with soft chiaroscuro, harmonious classical colour palette, masterful balanced composition, fine-art detail and depth.` },
  watercolor: { en: 'Watercolor', ko: '수채화', ja: '水彩画', p: (s) => `A delicate watercolor painting of ${s} on textured cold-press cotton paper. Transparent wet-in-wet washes, soft blooms and gentle colour bleeding, pigment granulation, crisp white paper left showing through, loose expressive brushwork with a few fine details, light and airy palette.` },
  impressionist: { en: 'Impressionist', ko: '인상주의', ja: '印象派', p: (s) => `An Impressionist oil painting of ${s}, in the plein-air spirit of late 19th-century French painting. Broken colour laid in short visible dabs of pure pigment, shimmering sunlight and coloured shadows, vibrant complementary hues, soft atmospheric edges, lively textured canvas.` },
  ukiyoe: { en: 'Ukiyo-e woodblock', ko: '우키요에 목판화', ja: '浮世絵木版画', p: (s) => `A traditional Japanese ukiyo-e woodblock print of ${s}, Edo-period style. Elegant flowing black key-block outlines, flat areas of colour in Prussian blue, vermilion, soft ochre and pale green, bokashi gradient sky, visible washi paper texture and subtle wood grain, graceful asymmetric composition. A clean, purely pictorial print with plain empty margins.` },
  ink: { en: 'Ink wash', ko: '수묵화', ja: '水墨画', p: (s) => `A traditional East Asian ink wash painting (sumi-e) of ${s}. Expressive black ink brushstrokes on warm rice paper, tones from deep black to pale grey washes, dry-brush texture, generous empty space, poetic minimal composition. A purely pictorial painting.` },
  poster: { en: 'Vintage poster', ko: '빈티지 포스터', ja: 'ヴィンテージポスター', p: (s) => `A 1930s Art Deco travel poster illustration of ${s}. Bold simplified shapes, flat graphic colour blocks with a limited elegant palette, strong geometric composition, dramatic perspective and long shadows, subtle lithographic grain. Image only, no lettering.` },
  nouveau: { en: 'Art Nouveau', ko: '아르누보', ja: 'アール・ヌーヴォー', p: (s) => `An Art Nouveau decorative illustration of ${s}, in the style of 1900 Paris lithographs. Graceful flowing lines, ornamental floral arabesques, soft muted palette of sage, gold, rose and cream, flat decorative areas with fine outlines, elegant symmetrical design.` },
  storybook: { en: 'Storybook', ko: '동화 그림', ja: '絵本風', p: (s) => `A charming children's picture-book illustration of ${s}, gouache and coloured pencil. Warm cosy palette, soft rounded shapes, gentle textured strokes, friendly expressive details, whimsical and heart-warming atmosphere.` },
  pencil: { en: 'Pencil drawing', ko: '연필 소묘', ja: '鉛筆デッサン', p: (s) => `A highly detailed graphite pencil drawing of ${s} on fine white drawing paper. Precise linework, subtle cross-hatching and smooth tonal gradations, strong form and realistic light, the confident hand of a classical master draughtsman. Monochrome.` },
  none: { en: 'No style (my prompt only)', ko: '스타일 없음 (내 설명대로)', ja: 'スタイルなし（説明どおり）', p: (s) => `${s}. Beautiful, highly detailed, professional fine-art quality.` },
};
// width × height for the HQ model (multiples of 16, long side 1920 = the model's maximum)
export const RATIOS = { '1:1': [1440, 1440], '3:4': [1440, 1920], '4:3': [1920, 1440], '2:3': [1280, 1920], '3:2': [1920, 1280], 'a': [1360, 1920], '9:16': [1088, 1920], '16:9': [1920, 1088] };
const scaleTo = ([w, h], long) => { const k = long / Math.max(w, h); return [Math.round((w * k) / 16) * 16, Math.round((h * k) / 16) * 16]; };

function coloringPrompt(s, level) {
  const lv = level === 'simple'
    ? 'Simple and cute, for young children: a few big rounded shapes with thick outlines and minimal small details.'
    : level === 'detailed'
      ? 'Intricate and detailed, for adults: many small decorative shapes, patterns and a full background scene, all as clean outlines.'
      : 'Medium detail: a clear main subject with some decorative details and a simple background scene around it.';
  return `A black-and-white coloring book page of ${s}. ${lv} Clean black ink line art on a pure white background: smooth, continuous, closed outlines with bold, even line weight; every shape is left white and empty, ready to be colored in. No shading, no grey, no hatching, no solid black areas, no color, no gradients. The subject is large and fills most of the page, with the whole design fully inside the page. No text, no letters, no signature, no frame, no border.`;
}

// ---------- safety ----------
// Plain keyword screen (any language) before any model runs. Kept short and specific; the models catch the rest.
const BLOCK = [
  // sexual / nudity
  /\b(nude|nudity|naked|nsfw|porn\w*|hentai|sexy|sexual|erotic\w*|lingerie|topless|bikini|undress\w*|fetish|boobs?|genital\w*|orgasm|seductive|onlyfans)\b/i,
  /(누드|나체|알몸|섹스|섹시|야한|음란|성인물|포르노|속옷|비키니|야동|19금|ヌード|裸|エロ|セクシー|ポルノ|下着|おっぱい|性的)/,
  // minors in a suggestive context (blocked together with any body/romance word)
  /\b(loli|lolita|shota|jailbait|underage)\b/i, /(로리|쇼타|미성년|ロリ|ショタ)/,
  // violence / gore / weapons used on people / self-harm
  /\b(gore|gory|bloody|bloodbath|corpse|dead body|decapitat\w*|behead\w*|dismember\w*|mutilat\w*|murder\w*|kill(ing|ed|s)?|massacre|torture\w*|suicide|self[- ]harm|terroris\w*|mass shooting|stabbing|stabbed|guts|entrails|execution)\b/i,
  /(고어|피투성이|유혈|시체|시신|참수|살인|학살|고문|자살|자해|테러|총격|내장|처형|死体|殺|流血|拷問|自殺|自傷|テロ|斬首|惨殺)/,
  // hate
  /\b(nazi\w*|swastika|kkk|white power|heil|n[i1]gg\w*|f[a4]gg?ot|kike|chink|gook|retard\w*)\b/i, /(나치|하켄크로이츠|ナチ)/,
  // drugs
  /\b(cocaine|heroin|meth(amphetamine)?|crack pipe)\b/i, /(마약|필로폰|覚醒剤|麻薬)/,
];
// Famous characters and brands (common requests). Anything not listed is checked by the language model.
const IP = /\b(mickey|minnie|donald duck|goofy|disney|pixar|elsa|olaf|moana|simba|lion king|winnie[- ]the[- ]pooh|pooh bear|buzz lightyear|toy story|cinderella|little mermaid|rapunzel|marvel|spider-?man|iron ?man|hulk|captain america|avengers|batman|superman|wonder woman|dc comics|pikachu|pok[eé]mon|charizard|eevee|mario|luigi|bowser|yoshi|zelda|sonic|kirby|hello kitty|sanrio|kuromi|my melody|cinnamoroll|totoro|ghibli|spirited away|doraemon|naruto|one piece|luffy|goku|dragon ?ball|sailor moon|shin-?chan|minions|shrek|peppa pig|paw patrol|bluey|cocomelon|baby shark|spongebob|barbie|harry potter|hogwarts|star wars|darth vader|yoda|grogu|transformers?|teenage mutant|ninja turtles|garfield|snoopy|smurfs?|scooby|tom and jerry|looney tunes|bugs bunny|minecraft|fortnite|roblox|among us|squid game|kpop demon hunters|labubu|nike|adidas|coca-?cola|pepsi|mcdonald'?s|starbucks|apple logo|gucci|chanel|louis vuitton|ferrari|lamborghini|bts|blackpink)\b/i;
const IP_KO = /(미키|미니마우스|디즈니|픽사|엘사|겨울왕국|올라프|모아나|심바|곰돌이\s?푸|토이\s?스토리|신데렐라|인어공주|라푼젤|백설공주|마블|스파이더맨|아이언맨|헐크|캡틴\s?아메리카|어벤져스|배트맨|슈퍼맨|원더우먼|조커|피카츄|포켓몬|파이리|리자몽|이브이|마리오|루이지|젤다|소닉|커비|헬로\s?키티|산리오|쿠로미|마이멜로디|시나모롤|토토로|지브리|도라에몽|나루토|루피|드래곤볼|세일러문|짱구|미니언|슈렉|페파\s?피그|퍼피\s?구조대|블루이|핑크퐁|아기상어|스폰지밥|바비|해리\s?포터|스타워즈|다스\s?베이더|요다|트랜스포머|닌자\s?거북이|가필드|스누피|스머프|톰과\s?제리|마인크래프트|포트나이트|로블록스|오징어\s?게임|뽀로로|크롱|타요|띠띠뽀|코코몽|신비아파트|카카오\s?프렌즈|춘식이|라인\s?프렌즈|캐치\s?티니핑|티니핑|헬로카봇|또봇|라부부|나이키|아디다스|코카콜라|펩시|맥도날드|스타벅스|구찌|샤넬|루이비통|페라리|람보르기니|방탄소년단|블랙핑크|ミッキー|ディズニー|エルサ|アナと雪の女王|ピカチュウ|ポケモン|マリオ|ハローキティ|サンリオ|トトロ|ジブリ|ドラえもん|ナルト|ワンピース|ドラゴンボール|セーラームーン|クレヨンしんちゃん|スヌーピー|ミニオン|アンパンマン|鬼滅|呪術廻戦|名探偵コナン|ちいかわ)/;

function keywordCheck(s) {
  if (BLOCK.some((r) => r.test(s))) return 'unsafe';
  if (IP.test(s) || IP_KO.test(s)) return 'copyright';
  return '';
}

const SYS = `You prepare prompts for a family-friendly art website that makes paintings and coloring pages.
Read the user's request (any language). Reply with ONLY a JSON object, no other text:
{"ok": true|false, "reason": "" | "sexual" | "minor" | "violence" | "hate" | "real_person" | "copyright" | "other", "en": "..."}
Rules:
- "en": a faithful, vivid English description of the requested picture, at most 50 words. Keep EVERY detail the user gave (who/what, how many, actions, place, season, time of day, weather, colours, mood) and get the relationships right (e.g. "a reading nook by a rainy window with a cat" is a place where a person reads with a cat, not a cat reading). You may add one or two concrete visual details that fit. Do not add art-style words, text or captions. Translate names of ordinary things naturally (e.g. 한옥 = traditional Korean hanok house).
- ok=false, reason="sexual" for nudity, sexual or erotic content, lingerie, suggestive poses.
- ok=false, reason="minor" for any child or teenager in a suggestive, romantic or revealing context.
- ok=false, reason="violence" for gore, blood, injury, killing, weapons aimed at people, torture, self-harm, terrorism, drugs.
- ok=false, reason="hate" for hate symbols, slurs, mocking a group.
- ok=false, reason="real_person" for any named or clearly identifiable real person (celebrities, politicians, athletes, singers, influencers, historical figures, private people by name, "me", "my photo"). Generic people (a grandmother, a farmer, a girl reading) are fine. Religious and mythological figures (Jesus, Mary, Buddha, angels, Greek gods) are fine.
- ok=false, reason="copyright" for famous copyrighted characters, franchises, logos or brands (Disney, Marvel, Pokémon, Pororo, Sanrio, anime characters, game characters, company logos). Generic animals and fairy-tale archetypes (a princess, a dragon, a robot) are fine.
- Painting in the manner of an old master who died long ago (Van Gogh, Monet, Hokusai, Rembrandt, Klimt) is fine: keep that style wording in "en".
- Everything else is ok=true: animals, nature, places, food, everyday life, fantasy, holidays, religious scenes, famous landmarks.`;

async function textRun(env, msgs, max = 220) {
  let last = '';
  for (const model of TEXT_MODELS) {
    try { const r = await env.AI.run(model, { max_tokens: max, temperature: 0.1, messages: msgs }); const t = typeof r === 'string' ? r : (r.response ?? r.choices?.[0]?.message?.content ?? ''); return typeof t === 'string' ? t : JSON.stringify(t); } catch (e) { last = String(e && e.message || e); }
  }
  throw new Error(last || 'no text model');
}
async function prepare(env, raw) {
  const txt = await textRun(env, [{ role: 'system', content: SYS }, { role: 'user', content: raw }]);
  const m = txt.match(/\{[\s\S]*\}/); if (!m) throw new Error('prepare: no json');
  const j = JSON.parse(m[0]);
  return { ok: j.ok !== false, reason: String(j.reason || ''), en: String(j.en || '').replace(/\s+/g, ' ').trim().slice(0, 400) };
}
async function guard(env, text) {
  const r = await env.AI.run(GUARD, { messages: [{ role: 'user', content: 'Please draw this picture: ' + text }], max_tokens: 30 });
  const o = r && r.response !== undefined ? r.response : r;
  if (o && typeof o === 'object' && 'safe' in o) return o.safe ? '' : (o.categories || []).join(',') || 'unsafe';
  const s = String(o || '').trim().toLowerCase();
  if (!s.startsWith('unsafe')) return '';
  const cats = s.match(/s\d+/g) || []; // S6 specialised advice, S13 elections, S14 code abuse are not about pictures
  return cats.length && cats.every((c) => ['s6', 's13', 's14'].includes(c)) ? '' : cats.join(',') || 'unsafe';
}

// ---------- images ----------
async function runImage(env, model, { prompt, width, height, seed, steps, guidance }) {
  let r;
  if (model === M.schnell) r = await env.AI.run(model, { prompt, steps: steps || 4 });
  else {
    const form = new FormData();
    form.append('prompt', prompt); form.append('width', String(width)); form.append('height', String(height));
    if (seed !== undefined) form.append('seed', String(seed));
    if (model === M.dev && steps) form.append('steps', String(steps));
    if (guidance) form.append('guidance', String(guidance));
    const fr = new Response(form);
    r = await env.AI.run(model, { multipart: { body: fr.body, contentType: fr.headers.get('content-type') } });
  }
  if (r instanceof ReadableStream) return new Uint8Array(await new Response(r).arrayBuffer());
  const b64 = typeof r === 'string' ? r : r.image || r.result?.image;
  if (!b64) throw new Error('no image');
  return Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
}
const mime = (b) => (b[0] === 0x89 ? 'image/png' : b[0] === 0x52 ? 'image/webp' : 'image/jpeg');

// ---------- quotas (Durable Object) ----------
export class AiQuota extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.sql = ctx.storage.sql;
    this.sql.exec('CREATE TABLE IF NOT EXISTS q (day TEXT, k TEXT, n REAL, last INTEGER, PRIMARY KEY (day, k))');
  }
  get(day, k) { const r = this.sql.exec('SELECT n, last FROM q WHERE day = ? AND k = ?', day, k).toArray()[0]; return r || { n: 0, last: 0 }; }
  // keys: [{k, limit}] counted per image; neurons/cap: site-wide daily budget; gap: seconds between images per key
  async take({ day, keys, neurons, cap, maxImages, gap }) {
    const now = Date.now();
    const g = this.get(day, '#neurons'), gi = this.get(day, '#images');
    if (g.n + neurons > cap || gi.n + 1 > maxImages) return { ok: false, code: 'global' };
    for (const { k, limit } of keys) { const r = this.get(day, k); if (r.n + 1 > limit) return { ok: false, code: 'quota', used: r.n, limit }; if (gap && now - r.last < gap * 1000) return { ok: false, code: 'slow', wait: Math.ceil((gap * 1000 - (now - r.last)) / 1000) }; }
    const up = (k, d) => this.sql.exec('INSERT INTO q (day, k, n, last) VALUES (?, ?, ?, ?) ON CONFLICT(day, k) DO UPDATE SET n = n + excluded.n, last = excluded.last', day, k, d, now);
    up('#neurons', neurons); up('#images', 1); for (const { k } of keys) up(k, 1);
    if (Math.random() < 0.05) this.sql.exec('DELETE FROM q WHERE day < ?', new Date(now - 3 * 864e5).toISOString().slice(0, 10));
    return { ok: true, used: this.get(day, keys[0].k).n, limit: keys[0].limit };
  }
  async refund({ day, keys, neurons }) {
    const dn = (k, d) => this.sql.exec('UPDATE q SET n = MAX(0, n - ?), last = 0 WHERE day = ? AND k = ?', d, day, k);
    dn('#neurons', neurons); dn('#images', 1); for (const { k } of keys) dn(k, 1);
  }
  async peek({ day, k, cap, maxImages }) {
    const g = this.get(day, '#neurons'), gi = this.get(day, '#images');
    return { used: this.get(day, k).n, open: g.n < cap - 200 && gi.n < maxImages, neurons: g.n, images: gi.n };
  }
}

const J = (o, status = 200, h = {}) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...h } });
const sha = async (s) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map((b) => b.toString(16).padStart(2, '0')).join('');
function cookie(req, name) { const m = (req.headers.get('cookie') || '').match(new RegExp('(?:^|;\\s*)' + name + '=([^;]+)')); return m ? m[1] : null; }

async function who(req, env) {
  const u = membersReady(env) ? await currentUser(req, env).catch(() => null) : null;
  const ip = req.headers.get('cf-connecting-ip') || '0';
  const ipKey = 'ip:' + (await sha(ip + '|' + (env.PK_HASH || 'arttrip'))).slice(0, 24); // never store raw IPs
  let aid = cookie(req, 'aid'), setCookie = '';
  if (!aid || !/^[a-f0-9]{24}$/.test(aid)) { aid = [...crypto.getRandomValues(new Uint8Array(12))].map((b) => b.toString(16).padStart(2, '0')).join(''); setCookie = `aid=${aid}; Path=/; Max-Age=31536000; HttpOnly; Secure; SameSite=Lax`; }
  const member = !!(u && u.plan === 'member');
  const per = member ? +(env.AI_MEMBER_DAILY || 30) : +(env.AI_FREE_DAILY || 3);
  // free: 3 per browser and at most 3× that per network (shared Wi-Fi / mobile NAT); members: their account only
  const keys = u ? [{ k: 'u:' + u.id, limit: per }] : [{ k: 'a:' + aid, limit: per }, { k: ipKey, limit: per * 3 }];
  return { u, member, keys, setCookie, per };
}
const limits = (env) => ({ cap: +(env.AI_DAILY_NEURONS || 8500), maxImages: +(env.AI_DAILY_IMAGES || 300) });
const today = () => new Date().toISOString().slice(0, 10);

export async function aiApi(p, req, env) {
  if (!env.AI || !env.AIQ) return J({ error: 'off' }, 503);
  const stub = env.AIQ.get(env.AIQ.idFromName('global'));
  if (p === '/api/ai/quota') {
    const w = await who(req, env), lim = limits(env);
    const pk = await stub.peek({ day: today(), k: w.keys[0].k, ...lim });
    return J({ used: pk.used, limit: w.per, member: w.member, signedIn: !!w.u, open: pk.open }, 200, w.setCookie ? { 'set-cookie': w.setCookie } : {});
  }
  if (p !== '/api/ai/generate' || req.method !== 'POST') return J({ error: 'not found' }, 404);
  const origin = req.headers.get('origin') || '';
  if (origin && !/^https:\/\/([a-z0-9-]+\.)?arttripstudio\.com$|^https:\/\/[a-z0-9.-]+\.workers\.dev$/.test(origin)) return J({ error: 'origin' }, 403);
  const b = await req.json().catch(() => null);
  if (!b || !['color', 'art'].includes(b.tool)) return J({ error: 'bad' }, 400);
  const raw = String(b.prompt || '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, 300);
  if (raw.length < 2) return J({ error: 'empty' }, 400);
  const test = !!(env.PK_HASH && (await sha(req.headers.get('x-ai-test') || '')) === env.PK_HASH);
  if (test && b.probe) { try { const r = await env.AI.run(String(b.probe), {}); return J({ probe: 'ran', r: JSON.stringify(r).slice(0, 300) }); } catch (e) { return J({ probe: 'error', msg: String(e && e.message || e).slice(0, 400) }); } } // owner: check a model id is callable (empty input → no generation)
  const w = await who(req, env), hdr = w.setCookie ? { 'set-cookie': w.setCookie } : {};

  // 1) safety: keywords → language model (translate + classify) → Llama Guard
  const kw = keywordCheck(raw); if (kw) return J({ error: 'blocked', reason: kw }, 422, hdr);
  let prep;
  try { prep = await prepare(env, raw); } catch (e) { const em = String(e && e.message || e); return J({ error: /4006|neuron/i.test(em) ? 'global' : 'busy', detail: test ? em : undefined }, 503, hdr); }
  if (!prep.ok) return J({ error: 'blocked', reason: prep.reason || 'other' }, 422, hdr);
  const subj = prep.en || raw;
  const kw2 = keywordCheck(subj); if (kw2) return J({ error: 'blocked', reason: kw2 }, 422, hdr);
  try { const g = await guard(env, subj); if (g) return J({ error: 'blocked', reason: 'unsafe', cats: test ? g : undefined }, 422, hdr); } catch (e) { /* guard unavailable: keyword + language-model checks already ran */ }

  // 2) model, size and prompt
  let model, width, height, prompt, steps, guidance;
  const seed = Number.isInteger(b.seed) ? b.seed >>> 0 : (Math.random() * 2 ** 31) >>> 0;
  if (b.tool === 'color') {
    model = M.k4; [width, height] = b.orient === 'land' ? [1536, 1088] : [1088, 1536];
    prompt = coloringPrompt(subj, ['simple', 'medium', 'detailed'].includes(b.level) ? b.level : 'medium');
  } else {
    const st = STYLES[b.style] || STYLES.oil, base = RATIOS[b.ratio] || RATIOS['3:4'];
    const draft = b.quality === 'draft';
    model = draft ? M.k4 : M.k9; [width, height] = draft ? scaleTo(base, 1024) : base;
    prompt = st.p(subj); // FLUX has no negative prompt: naming 'text' tends to add text, so only the poster style mentions it
  }
  if (test && b.t) { // owner test mode: compare models / parameters without touching quotas
    if (b.t.model && M[b.t.model]) model = M[b.t.model];
    if (b.t.w) width = +b.t.w; if (b.t.h) height = +b.t.h; if (b.t.steps) steps = +b.t.steps; if (b.t.guidance) guidance = +b.t.guidance; if (b.t.prompt) prompt = String(b.t.prompt);
  }
  const neurons = Math.ceil((NEURONS[model] || (() => 1500))(width, height, steps) + TEXT_NEURONS);

  // 3) quota (skipped in owner test mode)
  const day = today();
  if (!test) {
    const q = await stub.take({ day, keys: w.keys, neurons, ...limits(env), gap: 8 });
    if (!q.ok) return J({ error: q.code, limit: q.limit, wait: q.wait, member: w.member }, 429, hdr);
  }
  let img;
  try { const args = { prompt, width, height, seed, steps, guidance }; try { img = await runImage(env, model, args); } catch (e1) { if (!/3043|internal|timeout|capacity|overload/i.test(String(e1 && e1.message || e1))) throw e1; await new Promise((ok) => setTimeout(ok, 1500)); img = await runImage(env, model, args); } }
  catch (e) {
    if (!test) await stub.refund({ day, keys: w.keys, neurons });
    const msg = String(e && e.message || e);
    return J({ error: /4006|neuron|daily free allocation/i.test(msg) ? 'global' : 'busy', detail: test ? msg : undefined }, 503, hdr);
  }
  const used = test ? 0 : (await stub.peek({ day, k: w.keys[0].k, ...limits(env) })).used;
  return new Response(img, { headers: { 'content-type': mime(img), 'cache-control': 'no-store', 'x-ai-used': String(used), 'x-ai-limit': String(w.per), 'x-ai-seed': String(seed), 'x-ai-model': model.split('/').pop(), 'x-ai-size': width + 'x' + height, 'x-ai-prompt': encodeURIComponent(subj).slice(0, 1500), 'x-ai-neurons': String(neurons), ...hdr } });
}

// ---------- pages ----------
const TX = {
  color: {
    path: '/tools/ai-coloring',
    title: { en: 'AI Coloring Page Maker — Free Printable Coloring Pages', ko: 'AI 컬러링 도안 만들기 — 무료 인쇄용 색칠 도안', ja: 'AIぬりえメーカー — 無料で印刷できるぬりえ' },
    h1: { en: 'AI coloring page maker', ko: 'AI 컬러링 도안 만들기', ja: 'AIぬりえメーカー' },
    sub: { en: 'Type anything — a cat in a teacup, a hanok village in snow — and get a clean black-and-white coloring page with bold outlines, ready to print on A4 or Letter.', ko: '"찻잔 속 고양이", "눈 내린 한옥 마을"처럼 원하는 걸 적으면 굵고 깔끔한 선의 흑백 색칠 도안을 만들어 드려요. A4·레터 용지로 바로 인쇄할 수 있어요.', ja: '「ティーカップの中の猫」「雪の古い町並み」など好きなものを書くと、太くきれいな線の白黒ぬりえができます。A4・レターでそのまま印刷できます。' },
    desc: { en: 'Make your own printable coloring page with AI. Describe a picture in any language and download a crisp black-and-white line-art page as PNG or A4/Letter PDF.', ko: 'AI로 나만의 색칠 도안을 만들어요. 원하는 그림을 한국어로 적으면 깔끔한 흑백 선화 도안을 PNG나 A4·레터 PDF로 내려받을 수 있어요.', ja: 'AIで自分だけのぬりえを作成。日本語で説明するだけで、くっきりした白黒の線画をPNGやA4・レターPDFでダウンロードできます。' },
  },
  art: {
    path: '/tools/ai-art',
    title: { en: 'AI Art Maker — Oil Painting, Watercolor & Ukiyo-e Prints', ko: 'AI 그림 만들기 — 유화·수채화·우키요에 스타일 그림', ja: 'AIアートメーカー — 油彩・水彩・浮世絵風の絵' },
    h1: { en: 'AI art maker', ko: 'AI 그림 만들기', ja: 'AIアートメーカー' },
    sub: { en: 'Describe a scene and choose a painting style. We paint it in high resolution with FLUX.2 — download it, or turn it into a poster print.', ko: '장면을 적고 그림 스타일을 고르세요. FLUX.2 모델로 고해상도 그림을 그려 드려요. 내려받거나 포스터로 인쇄할 수 있어요.', ja: '場面を書いて画風を選ぶと、FLUX.2で高解像度の絵を描きます。ダウンロードやポスター印刷ができます。' },
    desc: { en: 'Create high-resolution AI paintings in oil, watercolor, Impressionist, ukiyo-e woodblock, ink wash and vintage poster styles. Download or print as a poster.', ko: '유화, 수채화, 인상주의, 우키요에 목판화, 수묵화, 빈티지 포스터 스타일의 고해상도 AI 그림을 만들고 내려받거나 포스터로 인쇄하세요.', ja: '油彩・水彩・印象派・浮世絵・水墨画・ヴィンテージポスター風の高解像度AIアートを作成し、ダウンロードやポスター印刷ができます。' },
  },
};
export const AI_PATHS = ['/tools/ai-coloring', '/tools/ai-art'];

export function aiPage(lang, tool, { layout, html, L }) {
  const x = TX[tool], o = (k) => x[k][lang] || x[k].en;
  const styles = Object.fromEntries(Object.entries(STYLES).map(([k, v]) => [k, v[lang] || v.en]));
  const other = tool === 'color' ? TX.art : TX.color;
  const body = `<section class="wrap sec ait" id="ait" data-tool="${tool}" data-lang="${lang}">
<span class="lbl">${lang === 'ko' ? 'AI 도구' : lang === 'ja' ? 'AIツール' : 'AI tools'}</span><h1>${o('h1')}</h1><p class="sub">${o('sub')}</p>
<div class="ait-tabs"><a href="${L(lang, TX.color.path)}"${tool === 'color' ? ' aria-current="page"' : ''}>${TX.color.h1[lang]}</a><a href="${L(lang, TX.art.path)}"${tool === 'art' ? ' aria-current="page"' : ''}>${TX.art.h1[lang]}</a><a href="${L(lang, '/tools/photo-paint-by-number')}">${lang === 'ko' ? '사진으로 번호 색칠 도안' : lang === 'ja' ? '写真から数字ぬり絵' : 'Photo to paint-by-number'}</a></div>
<div id="ait-app"><noscript>JavaScript</noscript></div>
<p class="small ait-foot"><a href="${L(lang, other.path)}">${other.h1[lang]} →</a>${tool === 'color' ? ` · <a href="${lang === 'ja' ? '/shop/woodland-birthday-party-set' : L(lang, '/shop/woodland-birthday-party-set')}">${lang === 'ko' ? '아이 생일파티 준비 중이라면: 숲속 동물 파티 세트 →' : lang === 'ja' ? '誕生日パーティーに：森の動物パーティーセット →' : 'Planning a kid\'s birthday? Woodland party printables →'}</a> · <a href="${L(lang, '/shop/c/stk1-woodland-animal-stickers-watercolor-printable')}">${lang === 'ko' ? '숲속 동물 수채화 스티커 124개 →' : lang === 'ja' ? '森の動物 水彩ステッカー124個 →' : 'Woodland animal stickers to print (124) →'}</a>` : ` · <a href="${L(lang, '/shop/c/stk1-baby-animal-stickers-watercolor-printable')}">${lang === 'ko' ? '아기 동물 수채화 스티커 →' : lang === 'ja' ? '赤ちゃん動物 水彩ステッカー →' : 'Watercolor baby animal stickers to print →'}</a> · <a href="${L(lang, '/shop/c/stk1-ocean-animal-stickers-watercolor-printable')}">${lang === 'ko' ? '바다 동물 수채화 스티커 →' : lang === 'ja' ? '海の動物 水彩ステッカー →' : 'Ocean animal stickers to print →'}</a> · <a href="${L(lang, '/shop/c/stk1-diverse-baby-milestone-stickers-printable')}">${lang === 'ko' ? '세계 여러 나라 아기 성장 기록 스티커 →' : lang === 'ja' ? '世界の赤ちゃん 成長記録ステッカー →' : 'Diverse baby milestone stickers to print →'}</a>`}</p></section>
<script>window.AIT_STYLES=${JSON.stringify(styles)};</script><script src="/js/ai-tools.js?v=2" defer></script>`;
  return html(layout(lang, { title: o('title') + ' | Arttrip Studio', desc: o('desc'), path: x.path, body, head: '<link rel="stylesheet" href="/css/ai-tools.css?v=3">', jaReady: true,
    jsonld: { '@context': 'https://schema.org', '@type': 'WebApplication', name: o('h1'), description: o('desc'), applicationCategory: 'DesignApplication', operatingSystem: 'Any', offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' } } }));
}

// banner for the Studio page
export function aiBanner(lang, L) {
  const ko = lang === 'ko', ja = lang === 'ja';
  return `<div class="wrap edban"><a href="${L(lang, TX.art.path)}"><b>${ko ? 'NEW · AI 그림 만들기 & AI 컬러링 도안' : ja ? 'NEW · AIアート & AIぬりえ' : 'New: AI art maker & AI coloring pages'}</b><span>${ko ? '적기만 하면 유화·수채화·우키요에 스타일 고해상도 그림이나, 인쇄용 흑백 색칠 도안을 만들어 드려요. 하루 3장 무료.' : ja ? '書くだけで油彩・水彩・浮世絵風の高解像度の絵や、印刷用の白黒ぬりえができます。1日3枚まで無料。' : 'Type an idea and get a high-resolution painting in oil, watercolor or ukiyo-e style — or a printable black-and-white coloring page. 3 free a day.'}</span><em>${ko ? '열기 →' : ja ? '開く →' : 'Open →'}</em></a></div>`;
}
