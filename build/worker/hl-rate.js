// 홍라이프 별점·의견 서버 (Cloudflare Worker + KV) — 2026-12-10
// 두 사이트(honglife.co.kr · honglifecalc.com)의 도구 별점과 "나만 보는 의견"을 모아요.
// 설정: Workers → hl-rate 만들기 → 이 코드 붙여넣기 → Settings → Bindings → KV namespace 추가 (변수 이름: RATE)
//       → Settings → Variables → ADMIN_KEY (아무도 모르는 긴 글자) 추가. 의견 보기: /admin?key=ADMIN_KEY
const ALLOW = ['https://honglife.co.kr', 'https://www.honglife.co.kr', 'https://honglifecalc.com', 'https://www.honglifecalc.com'];
const YEAR = 60 * 60 * 24 * 365;

// 회원 로그인·논술 첨삭(/auth/*, /ns)은 honglife.co.kr 에서만 (Authorization 헤더 허용)
const MEMBER_ALLOW = ['https://honglife.co.kr', 'https://www.honglife.co.kr'];
const isMemberPath = p => p === '/ns' || p.startsWith('/auth/');
function cors(origin, member) {
  if (member) return { 'Access-Control-Allow-Origin': MEMBER_ALLOW.includes(origin) ? origin : MEMBER_ALLOW[0], 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type, Authorization', 'Access-Control-Max-Age': '600', 'Vary': 'Origin' };
  const o = ALLOW.includes(origin) || /^http:\/\/localhost(:\d+)?$/.test(origin || '') ? origin : ALLOW[0];
  return { 'Access-Control-Allow-Origin': o, 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Vary': 'Origin' };
}
function json(obj, status, origin, cache, member) {
  return new Response(JSON.stringify(obj), { status: status || 200, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': cache || 'no-store', ...cors(origin, member) } });
}
async function sha(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 32);
}
// 페이지 키: "kr:/excel/vlookup.html" 처럼 사이트 + 경로
function pageKey(p) {
  p = String(p || '');
  return /^(kr|calc):\/[A-Za-z0-9\-_/.%]{0,200}$/.test(p) ? p : null;
}
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// ---------- 회원 로그인 (2026-12-20) — 카카오·구글·네이버 OAuth 2.0 (Authorization Code) ----------
// 비밀 값(Settings → Variables and Secrets, 종류 Secret): KAKAO_REST_KEY (+선택 KAKAO_CLIENT_SECRET) · GOOGLE_CLIENT_ID · GOOGLE_CLIENT_SECRET · NAVER_CLIENT_ID · NAVER_CLIENT_SECRET
// 저장(KV RATE): st:<state> 10분 · sess:<토큰 해시> 30일 = {p,id} · user:<p>:<id> = {nick,created,last,s:[세션 해시]} (마지막 이용 후 1년 뒤 자동 삭제)
// 이메일·프로필 사진·전화번호는 받지도 저장하지도 않아요 (동의 항목: 카카오 profile_nickname · 구글 openid profile · 네이버 별명)
const SITE = 'https://honglife.co.kr';
const SELF = 'https://hl-rate.85hongdongwoo.workers.dev';
const SESS_TTL = 60 * 60 * 24 * 30;
const PROV = {
  kakao: { name: '카카오', id: e => e.KAKAO_REST_KEY, secret: e => e.KAKAO_CLIENT_SECRET || '', need: e => !!e.KAKAO_REST_KEY,
    auth: 'https://kauth.kakao.com/oauth/authorize', token: 'https://kauth.kakao.com/oauth/token', me: 'https://kapi.kakao.com/v2/user/me', scope: 'profile_nickname',
    pick: j => ({ id: j && j.id, nick: j && ((j.kakao_account && j.kakao_account.profile && j.kakao_account.profile.nickname) || (j.properties && j.properties.nickname)) }) },
  google: { name: '구글', id: e => e.GOOGLE_CLIENT_ID, secret: e => e.GOOGLE_CLIENT_SECRET, need: e => !!(e.GOOGLE_CLIENT_ID && e.GOOGLE_CLIENT_SECRET), pkce: true,
    auth: 'https://accounts.google.com/o/oauth2/v2/auth', token: 'https://oauth2.googleapis.com/token', me: 'https://openidconnect.googleapis.com/v1/userinfo', scope: 'openid profile',
    pick: j => ({ id: j && j.sub, nick: j && (j.name || j.given_name) }) },
  naver: { name: '네이버', id: e => e.NAVER_CLIENT_ID, secret: e => e.NAVER_CLIENT_SECRET, need: e => !!(e.NAVER_CLIENT_ID && e.NAVER_CLIENT_SECRET),
    auth: 'https://nid.naver.com/oauth2.0/authorize', token: 'https://nid.naver.com/oauth2.0/token', me: 'https://openapi.naver.com/v1/nid/me', scope: '',
    pick: j => ({ id: j && j.response && j.response.id, nick: j && j.response && (j.response.nickname || j.response.name) }) }
};
const b64u = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const rand = n => { const a = new Uint8Array(n); crypto.getRandomValues(a); return [...a].map(x => x.toString(16).padStart(2, '0')).join(''); };
async function shaFull(s) { const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''); }
// 돌아갈 경로: honglife.co.kr 안의 경로만 (다른 사이트로 보내지 않음)
function backPath(r) { r = String(r || '/').split('#')[0]; return /^\/(?!\/)[A-Za-z0-9\-_/.%?=&]{0,300}$/.test(r) && !r.includes('\\') ? r : '/ipsi/nonsul.html'; }
function cleanNick(n) { n = String(n || '').replace(/[\u0000-\u001f\u007f<>"'`]/g, '').trim().slice(0, 20); return n || '회원'; }
function page(title, body, status) {
  return new Response('<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>' + esc(title) + ' | 홍라이프 도구</title>' +
    '<style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#F3F4FA;color:#1B1E3A;font:15px/1.7 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif}div{max-width:420px;margin:20px;padding:24px 22px;background:#fff;border:1px solid #E1E3F2;border-radius:16px}h1{margin:0 0 8px;font-size:18px;font-weight:500}p{margin:0 0 14px;color:#4D5480}a{display:inline-block;padding:7px 16px;border:1px solid #D6D8E5;border-radius:16px;background:#F4F5F9;color:#3E4260;text-decoration:none;font-size:14px}</style>' +
    '<div><h1>' + esc(title) + '</h1>' + body + '</div></html>', { status: status || 200, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer', 'X-Frame-Options': 'DENY' } });
}
const go = (url) => new Response(null, { status: 302, headers: { Location: url, 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' } });
function bearer(req) { const m = /^Bearer\s+([a-f0-9]{64})$/.exec(req.headers.get('Authorization') || ''); return m ? m[1] : null; }
// 세션 → {h, p, id, u(user)} 또는 null. 하루에 한 번만 마지막 이용 시각을 갱신(1년 미사용 자동 삭제용)
async function session(req, env) {
  const t = bearer(req); if (!t) return null;
  const h = await shaFull(t), s = await env.RATE.get('sess:' + h, { type: 'json' });
  if (!s || !s.p || !s.id) return null;
  const uk = 'user:' + s.p + ':' + s.id, u = await env.RATE.get(uk, { type: 'json' });
  if (!u) { await env.RATE.delete('sess:' + h); return null; }
  if (Date.now() - (u.last || 0) > 864e5) { u.last = Date.now(); await env.RATE.put(uk, JSON.stringify(u), { expirationTtl: YEAR }); }
  return { h, p: s.p, id: s.id, u, uk };
}
const kstDay = (ms) => new Date((ms || Date.now()) + 9 * 3600e3).toISOString().slice(0, 10);

async function auth(req, env, url, origin) {
  const path = url.pathname, m = /^\/auth\/(kakao|google|naver)\/(start|cb)$/.exec(path);
  if (m && req.method === 'GET') {
    const P = PROV[m[1]];
    if (!P.need(env)) return page(P.name + ' 로그인 준비 중', '<p>' + P.name + ' 로그인은 아직 준비 중이에요. 다른 방법으로 로그인하거나 잠시 뒤 다시 시도해 주세요.</p><a href="' + SITE + backPath(url.searchParams.get('r')) + '">돌아가기</a>', 503);
    const redirect = SELF + '/auth/' + m[1] + '/cb';
    if (m[2] === 'start') {
      const state = rand(16), r = backPath(url.searchParams.get('r')), v = P.pkce ? b64u(crypto.getRandomValues(new Uint8Array(32))) : '';
      await env.RATE.put('st:' + state, JSON.stringify({ p: m[1], r, v }), { expirationTtl: 600 });
      const q = new URLSearchParams({ response_type: 'code', client_id: P.id(env), redirect_uri: redirect, state });
      if (P.scope) q.set('scope', P.scope);
      if (P.pkce) { q.set('code_challenge', b64u(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(v)))); q.set('code_challenge_method', 'S256'); }
      return go(P.auth + '?' + q);
    }
    // 콜백
    const state = url.searchParams.get('state') || '', st = /^[a-f0-9]{32}$/.test(state) ? await env.RATE.get('st:' + state, { type: 'json' }) : null;
    if (!st || st.p !== m[1]) return page('로그인 시간이 지났어요', '<p>로그인 화면을 연 지 10분이 지났거나 잘못된 접근이에요. 다시 로그인해 주세요.</p><a href="' + SITE + '/ipsi/nonsul.html">돌아가기</a>', 400);
    await env.RATE.delete('st:' + state);
    const back = SITE + st.r, code = url.searchParams.get('code');
    if (!code || url.searchParams.get('error')) return go(back + '#hle=cancel');
    try {
      const f = new URLSearchParams({ grant_type: 'authorization_code', client_id: P.id(env), redirect_uri: redirect, code });
      if (P.secret(env)) f.set('client_secret', P.secret(env));
      if (P.pkce) f.set('code_verifier', st.v);
      if (m[1] === 'naver') f.set('state', state);
      const tr = await fetch(P.token, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded;charset=utf-8', Accept: 'application/json' }, body: f.toString() });
      const tj = await tr.json().catch(() => null);
      if (!tr.ok || !tj || !tj.access_token) return go(back + '#hle=token');
      const ur = await fetch(P.me, { headers: { Authorization: 'Bearer ' + tj.access_token, Accept: 'application/json' } });
      const who = P.pick(await ur.json().catch(() => null));
      const uid = String(who.id == null ? '' : who.id);
      if (!ur.ok || !/^[A-Za-z0-9_\-]{1,128}$/.test(uid)) return go(back + '#hle=profile');
      const uk = 'user:' + m[1] + ':' + uid, now = Date.now();
      const u = (await env.RATE.get(uk, { type: 'json' })) || { created: now, s: [] };
      const tok = rand(32), h = await shaFull(tok);
      u.nick = cleanNick(who.nick); u.last = now; u.s = [h].concat((u.s || []).filter(x => x !== h)).slice(0, 10);
      await env.RATE.put(uk, JSON.stringify(u), { expirationTtl: YEAR });
      await env.RATE.put('sess:' + h, JSON.stringify({ p: m[1], id: uid, at: now }), { expirationTtl: SESS_TTL });
      return go(back + '#hlt=' + tok);       // 토큰은 주소 # 뒤로만 전달 (서버 기록·Referer 에 안 남음) → 페이지가 localStorage 에 담고 # 를 지움
    } catch (e) { return go(back + '#hle=net'); }
  }
  if (req.method === 'POST' && origin && !MEMBER_ALLOW.includes(origin)) return json({ ok: false, err: 'origin' }, 403, origin, null, true);
  if (path === '/auth/me' && req.method === 'GET') {
    const prov = Object.keys(PROV).filter(k => PROV[k].need(env)), ns = !!env.ANTHROPIC_API_KEY;
    const s = await session(req, env);
    if (!s) return json({ ok: false, err: 'login', prov, ns }, 401, origin, null, true);
    return json({ ok: true, nick: s.u.nick || '회원', provider: s.p, prov, ns }, 200, origin, null, true);
  }
  if (path === '/auth/logout' && req.method === 'POST') {
    const s = await session(req, env);
    if (s) { await env.RATE.delete('sess:' + s.h); s.u.s = (s.u.s || []).filter(x => x !== s.h); await env.RATE.put(s.uk, JSON.stringify(s.u), { expirationTtl: YEAR }); }
    return json({ ok: true }, 200, origin, null, true);
  }
  if (path === '/auth/delete' && req.method === 'POST') {       // 회원 탈퇴: 회원 정보·모든 세션·첨삭 사용 기록 즉시 삭제
    const s = await session(req, env);
    if (!s) return json({ ok: false, err: 'login' }, 401, origin, null, true);
    const keys = (s.u.s || []).concat(s.h).map(h => 'sess:' + h);
    for (const d of [kstDay(), kstDay(Date.now() - 864e5)]) for (const k of ['g', 'o']) keys.push('ns:' + k + ':' + d + ':' + s.p + ':' + s.id);
    keys.push(s.uk);
    await Promise.all([...new Set(keys)].map(k => env.RATE.delete(k)));
    return json({ ok: true }, 200, origin, null, true);
  }
  return json({ ok: false, err: 'path' }, 404, origin, null, true);
}

// ---------- 기출 사이드바 (2026-12-20): 방문자 수 /v · 풀이 횟수 /v/solve·/v/top · 요청 게시판 /req ----------
// KV 쓰기를 줄이려고 숫자는 워커 메모리에 모았다가 GX_FLUSH_MS(기본 2분)마다 한 번에 KV 에 더한다. 방문자는 IP+UA 해시로만 구분(저장 안 함).
// 키: vd:<한국 날짜> 오늘 방문(브라우저 하루 1번) · vm:<5분 칸> 그 5분 안 고유 방문 · vtop {주소:풀이 수} · rq:<id> 요청 전문(1년) · rqidx 공개 목록(제목·분류·상태·날짜)
// 선택: TURNSTILE_SECRET (있으면 요청 쓰기에 Cloudflare Turnstile 확인)
const GXM = { timer: false, b: -1, seen: new Set(), dseen: new Set(), sseen: new Set(), day: '', vm: {}, vd: {}, sv: {}, last: Date.now(), cache: null };
const GX_CAT = ['문제 요청', '해설 요청', '기능 개선', '질문'];
const gxClean = (s, n) => String(s == null ? '' : s).replace(/[\u0000-\u001f\u007f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);
function gxTick() {
  const now = Date.now(), b = Math.floor(now / 300000), day = kstDay(now);
  if (b !== GXM.b) { GXM.b = b; GXM.seen = new Set(); }
  if (day !== GXM.day) { GXM.day = day; GXM.dseen = new Set(); GXM.sseen = new Set(); }
  return { now, b, day };
}
async function gxFlush(env) {
  const vm = GXM.vm, vd = GXM.vd, sv = GXM.sv;
  GXM.vm = {}; GXM.vd = {}; GXM.sv = {}; GXM.last = Date.now(); GXM.cache = null;
  for (const k of Object.keys(vd)) { const n = +(await env.RATE.get('vd:' + k)) || 0; await env.RATE.put('vd:' + k, String(n + vd[k]), { expirationTtl: 60 * 60 * 24 * 4 }); }
  for (const k of Object.keys(vm)) { const n = +(await env.RATE.get('vm:' + k)) || 0; await env.RATE.put('vm:' + k, String(n + vm[k]), { expirationTtl: 1800 }); }
  if (Object.keys(sv).length) {
    const t = (await env.RATE.get('vtop', { type: 'json' })) || {};
    for (const u of Object.keys(sv)) t[u] = (t[u] || 0) + sv[u];
    const keep = Object.entries(t).sort((a, b) => b[1] - a[1]).slice(0, 500);
    await env.RATE.put('vtop', JSON.stringify(Object.fromEntries(keep)));
  }
}
function gxMaybeFlush(env, ctx) {
  // 2026-12-21 고침: 예전엔 '다음 요청이 2분 뒤 같은 서버에 올 때'만 저장해서, 손님이 뜸하면 서버가 꺼지며 모아 둔 숫자가 사라졌다.
  // 이제는 숫자가 생기면 늦어도 GX_FLUSH_MS(기본 20초, 최대 25초) 안에 반드시 저장한다 (응답 뒤에도 waitUntil 로 서버를 붙잡아 둠).
  const ms = Math.min(env.GX_FLUSH_MS != null ? +env.GX_FLUSH_MS : 20000, 25000);
  if (!Object.keys(GXM.vm).length && !Object.keys(GXM.vd).length && !Object.keys(GXM.sv).length) return null;
  if (Date.now() - GXM.last >= ms) {
    const p = gxFlush(env);
    if (ctx && ctx.waitUntil) ctx.waitUntil(p);
    return p;
  }
  if (!GXM.timer && ctx && ctx.waitUntil) {
    GXM.timer = true;
    const wait = Math.max(1000, ms - (Date.now() - GXM.last));
    ctx.waitUntil(new Promise(r => setTimeout(r, wait)).then(() => { GXM.timer = false; return gxFlush(env); }).catch(() => { GXM.timer = false; }));
  }
  return null;
}
// ---------- 방문자 수·풀이 횟수 D1 집계 (2026-12-22) ----------
// D1(변수 이름 DB)이 연결돼 있으면 이쪽을 쓴다. D1 은 한 번에 하나씩 차례로 쓰기 때문에 여러 서버가 숫자를 덮어써 사라지는 일이 없다.
// '오늘·어제' = 방문 횟수: 같은 브라우저라도 30분 넘게 쉬었다 오거나 날짜가 바뀌면 한 번 더 센다 (구글 애널리틱스 '세션'과 같은 기준).
// '현재' = 최근 1분 안에 페이지를 본 브라우저 수. 표는 처음 쓸 때 저절로 만든다. D1 이 실패하면 예전 KV 방식으로 센다.
const GX_SESSION = 30 * 60e3;
let GXD_INIT = null, GXD_V = null;
const kstStart = ms => Date.parse(kstDay(ms) + 'T00:00:00+09:00');
function gxdInit(env) {
  if (!GXD_INIT) GXD_INIT = (async () => {
    await env.DB.batch([
      env.DB.prepare('CREATE TABLE IF NOT EXISTS gx_seen (h TEXT PRIMARY KEY, t INTEGER NOT NULL)'),
      env.DB.prepare('CREATE INDEX IF NOT EXISTS gx_seen_t ON gx_seen(t)'),
      env.DB.prepare('CREATE TABLE IF NOT EXISTS gx_day (day TEXT PRIMARY KEY, n INTEGER NOT NULL)'),
      env.DB.prepare('CREATE TABLE IF NOT EXISTS gx_top (u TEXT PRIMARY KEY, n INTEGER NOT NULL)'),
      env.DB.prepare('CREATE TABLE IF NOT EXISTS gx_solved (k TEXT PRIMARY KEY, day TEXT NOT NULL)'),
      env.DB.prepare('CREATE INDEX IF NOT EXISTS gx_top_n ON gx_top(n)'),   // 인기 순위 20개만 읽게 (2026-12-25 D1 읽기 한도 초과)
    ]);
    // 처음 한 번: KV 에 모여 있던 인기 기출 풀이 수를 옮겨 온다
    const c = await env.DB.prepare('SELECT 1 AS c FROM gx_top LIMIT 1').first('c');   // 표 전체를 세지 않고 1줄만 확인
    if (!c) {
      const t = (await env.RATE.get('vtop', { type: 'json' })) || {};
      const st = Object.entries(t).filter(x => x[1] > 0).map(([u, n]) => env.DB.prepare('INSERT OR IGNORE INTO gx_top (u, n) VALUES (?1, ?2)').bind(u, n));
      if (st.length) await env.DB.batch(st);
    }
  })().catch(e => { GXD_INIT = null; throw e; });
  return GXD_INIT;
}
async function gxdVisit(env, ctx, h) {
  await gxdInit(env);
  const now = Date.now(), day = kstDay(now), since = Math.max(now - GX_SESSION, kstStart(now));
  // 이어지는 방문이면 마지막 시각만 고친다
  const a = await env.DB.prepare('UPDATE gx_seen SET t = ?2 WHERE h = ?1 AND t >= ?3').bind(h, now, since).run();
  if (!a.meta.changes) {
    // 처음 왔거나 30분 넘게 쉬었다 옴(또는 날짜 바뀜) → 새 방문 1
    const b = await env.DB.prepare('INSERT INTO gx_seen (h, t) VALUES (?1, ?2) ON CONFLICT(h) DO UPDATE SET t = excluded.t WHERE gx_seen.t < ?3').bind(h, now, since).run();
    if (b.meta.changes) await env.DB.prepare('INSERT INTO gx_day (day, n) VALUES (?1, 1) ON CONFLICT(day) DO UPDATE SET n = n + 1').bind(day).run();
  }
  if (Math.random() < 0.01) ctx.waitUntil(env.DB.batch([   // 가끔 오래된 줄 정리
    env.DB.prepare('DELETE FROM gx_seen WHERE t < ?1').bind(now - 2 * 864e5),
    env.DB.prepare('DELETE FROM gx_solved WHERE day < ?1').bind(kstDay(now - 864e5)),
  ]).catch(() => {}));
  const yd = kstDay(now - 864e5);
  if (GXD_V && now - GXD_V.at < 10000 && GXD_V.day === day) return GXD_V.v;   // 10초 동안은 숫자를 다시 읽지 않음
  const [cur, rows, kt, ky] = await Promise.all([
    env.DB.prepare('SELECT COUNT(*) AS c FROM gx_seen WHERE t >= ?1').bind(now - 60000).first('c'),
    env.DB.prepare('SELECT day, n FROM gx_day WHERE day IN (?1, ?2)').bind(day, yd).all(),
    env.RATE.get('vd:' + day, { cacheTtl: 300 }), env.RATE.get('vd:' + yd, { cacheTtl: 300 }),   // D1 로 바꾸기 전 KV 에 센 숫자(바꾼 날·다음 날만 남아 있음)
  ]);
  const m = {}; for (const r of rows.results || []) m[r.day] = r.n;
  const v = { now: Math.max(1, +cur || 0), today: Math.max(1, (m[day] || 0) + (+kt || 0)), yday: (m[yd] || 0) + (+ky || 0) };
  GXD_V = { at: now, day, v };
  return v;
}
async function gxdSolve(env, h, u) {
  await gxdInit(env);
  const day = kstDay();
  const a = await env.DB.prepare('INSERT OR IGNORE INTO gx_solved (k, day) VALUES (?1, ?2)').bind(day + '|' + h, day).run();
  if (a.meta.changes) await env.DB.prepare('INSERT INTO gx_top (u, n) VALUES (?1, 1) ON CONFLICT(u) DO UPDATE SET n = n + 1').bind(u).run();
}
let GXD_TOP = null;
async function gxdTop(env) {
  if (GXD_TOP && Date.now() - GXD_TOP.at < 120000) return GXD_TOP.v;   // 2분 동안은 서버 기억에서
  await gxdInit(env);
  const r = await env.DB.prepare('SELECT u, n FROM gx_top ORDER BY n DESC LIMIT 20').all();
  const v = (r.results || []).map(x => [x.u, x.n]);
  GXD_TOP = { at: Date.now(), v };
  return v;
}
async function gxAdminList(env) {
  const idx = (await env.RATE.get('rqidx', { type: 'json' })) || [];
  return Promise.all(idx.slice(0, 150).map(async x => (await env.RATE.get('rq:' + x.id, { type: 'json' })) || x));
}
async function gx(req, env, ctx, url, origin, ip) {
  const path = url.pathname, okOrigin = !origin || ALLOW.includes(origin) || /^http:\/\/localhost(:\d+)?$/.test(origin);
  const ua = (req.headers.get('User-Agent') || '').slice(0, 200);
  if (path === '/v' && req.method === 'GET') {             // 방문 기록 + {now, today, yday}
    const t = gxTick();
    if (/bot|crawl|spider|slurp|preview|lighthouse/i.test(ua)) return json({ err: 'bot' }, 200, origin);
    const vid = (url.searchParams.get('id') || '').replace(/[^a-z0-9]/gi, '').slice(0, 32);  // 브라우저별 번호(hl_vid) — 있으면 이걸로, 없으면 IP+UA (2026-12-22)
    const h = vid.length >= 8 ? 'i:' + vid : await sha(ip + '|' + ua);
    if (env.DB) { try { return json(await gxdVisit(env, ctx, h), 200, origin); } catch (e) { /* D1 실패 → 아래 KV 방식 */ } }
    if (!GXM.seen.has(h)) { GXM.seen.add(h); GXM.vm[t.b] = (GXM.vm[t.b] || 0) + 1; }
    if (url.searchParams.get('n') === '1' && !GXM.dseen.has(h)) { GXM.dseen.add(h); GXM.vd[t.day] = (GXM.vd[t.day] || 0) + 1; }
    const fl = gxMaybeFlush(env, ctx); if (fl && env.GX_SYNC) await fl;
    if (!GXM.cache || t.now - GXM.cache.at > 30000 || GXM.cache.b !== t.b || GXM.cache.day !== t.day) {
      const yd = kstDay(t.now - 864e5);
      const [a, b0, b1, y] = await Promise.all([env.RATE.get('vd:' + t.day), env.RATE.get('vm:' + t.b), env.RATE.get('vm:' + (t.b - 1)), env.RATE.get('vd:' + yd)]);
      GXM.cache = { at: t.now, b: t.b, day: t.day, today: +a || 0, cur: +b0 || 0, prev: +b1 || 0, yday: +y || 0 };
    }
    const c = GXM.cache;
    return json({ now: Math.max(1, Math.max(c.cur + (GXM.vm[t.b] || 0), c.prev)), today: Math.max(c.today + (GXM.vd[t.day] || 0), 1), yday: c.yday }, 200, origin);
  }
  if (path === '/v/solve' && req.method === 'POST') {      // 풀기 한 번 (같은 사람·같은 기출은 하루 한 번)
    if (!okOrigin) return json({ err: 'origin' }, 403, origin);
    let d; try { d = JSON.parse(await req.text()); } catch (e) { return json({ err: 'json' }, 400, origin); }
    const u = String(d && d.url || '');
    if (!/^\/ipsi\/[a-z0-9\-\/._]{1,150}\.html$/.test(u) || u.includes('..') || u === '/ipsi/omr.html') return json({ err: 'url' }, 400, origin);
    if (env.DB) { try { await gxdSolve(env, await sha(ip + '|' + u), u); return json({ ok: true }, 200, origin); } catch (e) { /* D1 실패 → 아래 KV 방식 */ } }
    const t = gxTick(), h = await sha(ip + '|' + u);
    if (!GXM.sseen.has(h)) { GXM.sseen.add(h); GXM.sv[u] = (GXM.sv[u] || 0) + 1; }
    const fl = gxMaybeFlush(env, ctx); if (fl && env.GX_SYNC) await fl;
    return json({ ok: true }, 200, origin);
  }
  if (path === '/v/top' && req.method === 'GET') {
    if (env.DB) { try { return json({ top: await gxdTop(env) }, 200, origin, 'public, max-age=120'); } catch (e) { /* D1 실패 → 아래 KV 방식 */ } }
    const t = (await env.RATE.get('vtop', { type: 'json', cacheTtl: 60 })) || {};
    for (const u of Object.keys(GXM.sv)) t[u] = (t[u] || 0) + GXM.sv[u];
    return json({ top: Object.entries(t).sort((a, b) => b[1] - a[1]).slice(0, 20) }, 200, origin, 'public, max-age=120');
  }
  if (path === '/req' && req.method === 'POST') {          // 요청 쓰기 (로그인 없음)
    if (!okOrigin) return json({ ok: false, err: 'origin' }, 403, origin);
    let d; try { d = await req.json(); } catch (e) { return json({ ok: false, err: 'json' }, 400, origin); }
    const c = GX_CAT.includes(d.c) ? d.c : '', e = gxClean(d.e, 40), s = gxClean(d.s, 40), tx = String(d.t || '').replace(/[\u0000-\u0008\u000b-\u001f\u007f]/g, '').trim().slice(0, 1000), m = gxClean(d.m, 80);
    const ti = gxClean((e + ' ' + s).trim(), 70) || c;
    if (d.hp) return json({ ok: true, id: '0', ti }, 200, origin);                  // 허니팟: 사람 눈에 안 보이는 칸을 채운 봇
    if (!c || tx.length < 5 || (!e && !s)) return json({ ok: false, err: 'bad', msg: '분류·시험(또는 과목)·내용을 적어 주세요.' }, 400, origin);
    if (m && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(m)) return json({ ok: false, err: 'mail', msg: '이메일 형식을 확인해 주세요.' }, 400, origin);
    if (!(+d.el >= 3000)) return json({ ok: false, err: 'fast', msg: '조금 천천히 적은 뒤 보내 주세요.' }, 400, origin);
    if (env.TURNSTILE_SECRET) {
      const f = new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: String(d.tk || ''), remoteip: ip });
      const v = await (await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body: f })).json().catch(() => null);
      if (!v || !v.success) return json({ ok: false, err: 'bot', msg: '봇 확인을 다시 해 주세요.' }, 400, origin);
    }
    const iph = await sha('rq|' + ip), now = Date.now(), day = kstDay(now);
    const mk = 'rqm:' + iph + ':' + Math.floor(now / 60000), dk = 'rqd:' + day + ':' + iph;
    const [mu, du] = await Promise.all([env.RATE.get(mk), env.RATE.get(dk)]);
    if ((+mu || 0) >= 2 || (+du || 0) >= 10) return json({ ok: false, err: 'limit', msg: '잠시 뒤 다시 보내 주세요. (1분에 2번, 하루 10번까지)' }, 429, origin);
    await Promise.all([env.RATE.put(mk, String((+mu || 0) + 1), { expirationTtl: 120 }), env.RATE.put(dk, String((+du || 0) + 1), { expirationTtl: 60 * 60 * 26 })]);
    const id = now.toString(36) + rand(3);
    await env.RATE.put('rq:' + id, JSON.stringify({ id, c, ti, e, s, t: tx, m, st: 0, d: day, at: new Date(now).toISOString() }), { expirationTtl: YEAR });
    const idx = (await env.RATE.get('rqidx', { type: 'json' })) || [];
    idx.unshift({ id, c, ti, st: 0, d: day });
    await env.RATE.put('rqidx', JSON.stringify(idx.slice(0, 300)));
    return json({ ok: true, id, ti }, 200, origin);
  }
  if (path === '/req/list' && req.method === 'GET') {      // 공개 목록: 제목·분류·상태·날짜만 (내용·이메일 없음)
    const idx = (await env.RATE.get('rqidx', { type: 'json', cacheTtl: 60 })) || [];
    return json({ items: idx.filter(x => x.st !== 9).slice(0, 100).map(x => ({ id: x.id, c: x.c, ti: x.ti, st: x.st, d: x.d })) }, 200, origin, 'public, max-age=30');
  }
  // 관리자: /req/admin?key=ADMIN_KEY (기존 /admin 과 같은 키) · 상태 바꾸기 /req/st?key=&id=&st=0|1|2|9(숨김)
  if (path === '/req/admin' || path === '/req/st') {
    if (!env.ADMIN_KEY || url.searchParams.get('key') !== env.ADMIN_KEY) return new Response('no', { status: 403 });
    const key = url.searchParams.get('key');
    if (path === '/req/st') {
      const id = url.searchParams.get('id') || '', st = +url.searchParams.get('st');
      if (!/^[a-z0-9]{6,20}$/.test(id) || ![0, 1, 2, 9].includes(st)) return new Response('bad', { status: 400 });
      const r = await env.RATE.get('rq:' + id, { type: 'json' });
      if (r) { r.st = st; await env.RATE.put('rq:' + id, JSON.stringify(r), { expirationTtl: YEAR }); }
      const idx = (await env.RATE.get('rqidx', { type: 'json' })) || [];
      idx.forEach(x => { if (x.id === id) x.st = st; });
      await env.RATE.put('rqidx', JSON.stringify(idx));
      return new Response(null, { status: 303, headers: { Location: '/req/admin?key=' + encodeURIComponent(key), 'Cache-Control': 'no-store' } });
    }
    const L = await gxAdminList(env), SN = { 0: '접수', 1: '처리 중', 2: '완료', 9: '숨김' };
    const k = encodeURIComponent(key);
    const h = '<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><meta name=robots content=noindex><title>기출 요청</title><style>body{font:14px/1.5 system-ui;margin:16px;max-width:1000px}td,th{border-bottom:1px solid #eee;padding:6px;text-align:left;vertical-align:top}table{border-collapse:collapse;width:100%}a{margin-right:6px}</style>' +
      '<h2>기출 요청 (최근 ' + L.length + '개)</h2><table><tr><th>날짜</th><th>분류</th><th>제목</th><th>내용</th><th>이메일</th><th>상태</th></tr>' +
      L.map(r => '<tr><td>' + esc(r.d || '') + '</td><td>' + esc(r.c || '') + '</td><td>' + esc(r.ti || '') + '</td><td>' + esc(r.t || '') + '</td><td>' + esc(r.m || '') + '</td><td><b>' + (SN[r.st] || '') + '</b><br>' +
        [0, 1, 2, 9].map(s => '<a href="/req/st?key=' + k + '&id=' + esc(r.id) + '&st=' + s + '">' + SN[s] + '</a>').join('') + '</td></tr>').join('') + '</table>';
    return new Response(h, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' } });
  }
  return json({ err: 'path' }, 404, origin);
}

// ---------- 법령 조문·개정 프록시 (2026-12-20) — 국가법령정보센터 Open API(DRF) ----------
// 비밀 값: LAW_OC (Settings → Variables and Secrets, 종류 Secret). 값은 응답·로그에 절대 넣지 않음.
// GET /law/art?law=법령명&jo=조[&sub=가지]  → { ok, law, id, jo, sub, title, text, eff }   (현행 조문, KV 하루 캐시)
// GET /law/hist?laws=법령명,법령명(최대 12)   → { ok, items:[{law, kind:'예정'|'개정', name, ef, anc, rr}] } (시행예정 + 최근 개정, KV 하루 캐시)
// 허용: honglife.co.kr 에서 부른 요청만(Origin) · 한 IP 분당 60회(인스턴스 메모리)
const LAW_ALLOW = ['https://honglife.co.kr', 'https://www.honglife.co.kr'];
const DRF = 'https://www.law.go.kr/DRF/';
const LAW_DAY = 60 * 60 * 24;
const lawHits = new Map();
function lawLimit(ip) {
  const m = Math.floor(Date.now() / 60000), k = ip + ':' + m, n = (lawHits.get(k) || 0) + 1;
  lawHits.set(k, n);
  if (lawHits.size > 5000) for (const key of lawHits.keys()) if (!key.endsWith(':' + m)) lawHits.delete(key);
  return n > 60;
}
const lawName = s => String(s || '').replace(/[^\uAC00-\uD7A3A-Za-z0-9·ㆍ\s]/g, '').replace(/\s+/g, ' ').trim().slice(0, 60);
const lawKey = s => s.replace(/\s+/g, '');
async function drf(env, file, q) {
  const u = new URL(DRF + file);
  u.searchParams.set('OC', env.LAW_OC); u.searchParams.set('type', 'JSON');
  for (const k of Object.keys(q)) u.searchParams.set(k, q[k]);
  const r = await fetch(u.toString(), { headers: { 'User-Agent': 'honglife-law/1.0' }, cf: { cacheTtl: 3600 } });
  if (!r.ok) throw new Error('drf ' + r.status);
  const t = await r.text();
  try { return JSON.parse(t); } catch (e) { throw new Error('drf json'); }
}
// 응답 모양이 목록마다 달라서, 원하는 키를 가진 객체를 모두 찾아 모은다
function lawWalk(o, key, out) {
  out = out || [];
  if (Array.isArray(o)) o.forEach(x => lawWalk(x, key, out));
  else if (o && typeof o === 'object') { if (key in o) out.push(o); for (const k of Object.keys(o)) lawWalk(o[k], key, out); }
  return out;
}
const lawStr = v => Array.isArray(v) ? v.map(lawStr).join('\n') : v && typeof v === 'object' ? Object.values(v).map(lawStr).join('\n') : String(v == null ? '' : v);
async function lawId(env, name) {
  const ck = 'law:id:' + lawKey(name), c = await env.RATE.get(ck, { type: 'json' });
  if (c) return c;
  const want = lawKey(name), pick = rows => rows.find(x => lawKey(x['법령명한글']) === want) || rows.find(x => lawKey(x['법령약칭명'] || '') === want) || null;
  let hit = pick(lawWalk(await drf(env, 'lawSearch.do', { target: 'law', query: name, display: '20' }), '법령명한글'));
  // 띄어쓰기가 달라 못 찾으면 앞 글자 몇 개로 다시 찾고 띄어쓰기 없이 비교
  if (!hit && want.length > 4) hit = pick(lawWalk(await drf(env, 'lawSearch.do', { target: 'law', query: want.slice(0, 6), display: '100' }), '법령명한글'));
  if (!hit) return null;
  const v = { id: String(hit['법령ID']), mst: String(hit['법령일련번호'] || ''), name: hit['법령명한글'], ef: String(hit['시행일자'] || '') };
  await env.RATE.put(ck, JSON.stringify(v), { expirationTtl: LAW_DAY * 7 });
  return v;
}
async function lawApi(req, env, url, origin, ip) {
  const H = { 'Access-Control-Allow-Origin': LAW_ALLOW.includes(origin) ? origin : LAW_ALLOW[0], 'Vary': 'Origin' };
  const out = (o, st, cache) => new Response(JSON.stringify(o), { status: st || 200, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': cache || 'no-store', ...H } });
  if (req.method !== 'GET') return out({ ok: false, err: 'method' }, 405);
  if (!LAW_ALLOW.includes(origin) && !/^http:\/\/localhost(:\d+)?$/.test(origin)) return out({ ok: false, err: 'origin' }, 403);
  if (!env.LAW_OC) return out({ ok: false, err: 'nokey' }, 503);
  if (lawLimit(ip)) return out({ ok: false, err: 'rate' }, 429);
  try {
    if (url.pathname === '/law/art') {
      const name = lawName(url.searchParams.get('law')), jo = parseInt(url.searchParams.get('jo'), 10), sub = parseInt(url.searchParams.get('sub') || '0', 10) || 0;
      if (!name || !(jo >= 1 && jo <= 9999) || !(sub >= 0 && sub <= 99)) return out({ ok: false, err: 'bad' }, 400);
      const ck = 'law:art:' + lawKey(name) + ':' + jo + ':' + sub, c = await env.RATE.get(ck, { type: 'json' });
      if (c) return out(c, 200, 'public, max-age=3600');
      const L = await lawId(env, name);
      if (!L) return out({ ok: false, err: 'notfound' }, 404, 'public, max-age=3600');
      const JO = String(jo).padStart(4, '0') + String(sub).padStart(2, '0');
      const j = await drf(env, 'lawService.do', { target: 'lawjosub', ID: L.id, JO });
      const a = lawWalk(j, '조문내용')[0] || {};
      const hang = lawWalk(a, '항내용').map(h => [lawStr(h['항내용'])].concat(lawWalk(h, '호내용').map(x => lawStr(x['호내용'])) ).join('\n'));
      const text = [lawStr(a['조문내용'])].concat(hang).join('\n').replace(/\n{2,}/g, '\n').trim().slice(0, 4000);
      const v = { ok: !!text, law: L.name, id: L.id, jo, sub, title: lawStr(a['조문제목'] || ''), text, eff: lawStr(a['조문시행일자'] || L.ef) };
      await env.RATE.put(ck, JSON.stringify(v), { expirationTtl: LAW_DAY });
      return out(v, 200, 'public, max-age=3600');
    }
    if (url.pathname === '/law/hist') {
      const names = String(url.searchParams.get('laws') || '').split(',').map(lawName).filter(Boolean).slice(0, 12);
      if (!names.length) return out({ ok: false, err: 'bad' }, 400);
      const ck = 'law:hist:' + names.map(lawKey).join(','), c = await env.RATE.get(ck, { type: 'json' });
      if (c) return out(c, 200, 'public, max-age=3600');
      const items = [];
      for (const name of names) {
        for (const [nw, kind] of [['2', '예정'], ['1,3', '개정']]) {
          const j = await drf(env, 'lawSearch.do', { target: 'eflaw', query: name, nw, display: '5', sort: 'efdes' });
          lawWalk(j, '법령명한글').filter(x => lawKey(x['법령명한글']) === lawKey(name)).slice(0, kind === '예정' ? 3 : 2).forEach(x => items.push({
            law: name, kind, name: x['법령명한글'], ef: String(x['시행일자'] || ''), anc: String(x['공포일자'] || ''), rr: x['제개정구분명'] || '' }));
        }
      }
      const v = { ok: true, items, at: new Date().toISOString().slice(0, 10) };
      await env.RATE.put(ck, JSON.stringify(v), { expirationTtl: LAW_DAY });
      return out(v, 200, 'public, max-age=3600');
    }
    return out({ ok: false, err: 'path' }, 404);
  } catch (e) {
    return out({ ok: false, err: 'upstream' }, 502);
  }
}

// ---------- 맞춤법 AI 문맥 검사 (2027-01-02) — /spell POST {text} → {ok, items:[{from,to,why}]}
// 설정: Settings → Variables and Secrets → GEMINI_KEY (Google AI Studio 키). 없으면 {ok:false}. 글은 저장하지 않아요.
async function spellAi(req, env, origin, ip) {
  if (req.method !== 'POST') return json({ ok: false }, 405, origin);
  if (origin && !ALLOW.includes(origin) && !/^http:\/\/localhost(:\d+)?$/.test(origin)) return json({ ok: false, msg: 'origin' }, 403, origin);
  if (!env.GEMINI_KEY) return json({ ok: false, msg: 'AI 검사는 준비 중이에요. 규칙 검사는 그대로 돼요' }, 200, origin);
  let d; try { d = await req.json(); } catch (e) { return json({ ok: false, msg: '잘못된 요청이에요' }, 400, origin); }
  const text = String(d && d.text || '').slice(0, 4000);
  if (text.trim().length < 5) return json({ ok: false, msg: '글이 너무 짧아요' }, 200, origin);
  const day = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10), k = 'sp:' + day + ':' + (await sha(ip));
  const n = +(await env.RATE.get(k)) || 0;
  if (n >= 40) return json({ ok: false, msg: '오늘 AI 검사를 많이 썼어요. 내일 다시 써 주세요 (규칙 검사는 그대로 돼요)' }, 200, origin);
  await env.RATE.put(k, String(n + 1), { expirationTtl: 60 * 60 * 30 });
  const prompt = '너는 한국어 교정 전문가야. 아래 글에서 맞춤법·띄어쓰기·문맥상 틀린 낱말(로서/로써, 결재/결제, 맞히다/맞추다 등)·어색한 조사만 찾아. 문체나 내용은 바꾸지 마. ' +
    '반드시 JSON 배열만 답해: [{"from":"글에 실제로 있는 틀린 부분(그대로 복사, 2~15자)","to":"고친 말","why":"짧은 이유(한국어 40자 이내)"}]. 틀린 곳이 없으면 [].\n\n글:\n' + text;
  let r;
  try {
    r = await fetch('https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=' + env.GEMINI_KEY, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }], generationConfig: { temperature: 0.1, responseMimeType: 'application/json' } })
    });
  } catch (e) { return json({ ok: false, msg: 'AI 서버에 연결하지 못했어요' }, 200, origin); }
  if (!r.ok) return json({ ok: false, msg: 'AI 검사를 지금 쓸 수 없어요 (' + r.status + ')' }, 200, origin);
  const j = await r.json().catch(() => null);
  let items = [];
  try { items = JSON.parse(j.candidates[0].content.parts.map(x => x.text).join('')); } catch (e) { items = []; }
  if (!Array.isArray(items)) items = [];
  items = items.filter(x => x && typeof x.from === 'string' && typeof x.to === 'string' && x.from && x.from !== x.to && text.includes(x.from))
    .slice(0, 60).map(x => ({ from: x.from.slice(0, 40), to: String(x.to).slice(0, 40), why: String(x.why || '').slice(0, 80) }));
  return json({ ok: true, items }, 200, origin);
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url), origin = req.headers.get('Origin') || '';
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors(origin, isMemberPath(url.pathname)) });
    if (url.pathname.startsWith('/auth/')) return auth(req, env, url, origin);
    const ip = req.headers.get('CF-Connecting-IP') || '0';
    if (url.pathname.startsWith('/law/')) return lawApi(req, env, url, origin, ip);
    if (url.pathname === '/spell') return spellAi(req, env, origin, ip);
    // 업로드 속도 측정 — 받은 바이트만 세고 버림 (/net/speed-test.html)
    if (url.pathname === '/up' && req.method === 'POST') {
      let n = 0; const rd = req.body ? req.body.getReader() : null;
      if (rd) { for (;;) { const x = await rd.read(); if (x.done) break; n += x.value.length; if (n > 30e6) break; } }
      return json({ n }, 200, origin, 'no-store');
    }
    // 내 IP 정보 (Cloudflare가 붙여 주는 대략 위치·통신사) — /net/my-ip.html
    if (url.pathname === '/ip' && req.method === 'GET') {
      const cf = req.cf || {};
      return json({ ip, country: cf.country || '', region: cf.region || '', city: cf.city || '', asn: cf.asn || 0, org: cf.asOrganization || '', colo: cf.colo || '', tz: cf.timezone || '', http: cf.httpProtocol || '', tls: cf.tlsVersion || '' }, 200, origin, 'no-store');
    }

    if (url.pathname === '/v' || url.pathname.startsWith('/v/') || url.pathname === '/req' || url.pathname.startsWith('/req/')) return gx(req, env, ctx, url, origin, ip);

    // 별점 읽기
    if (url.pathname === '/r' && req.method === 'GET') {
      const p = pageKey(url.searchParams.get('p'));
      if (!p) return json({ err: 'page' }, 400, origin);
      const a = (await env.RATE.get('a:' + p, { type: 'json', cacheTtl: 60 })) || { s: 0, n: 0 };
      return json({ n: a.n, avg: a.n ? Math.round(a.s / a.n * 10) / 10 : 0 }, 200, origin, 'public, max-age=60');
    }

    if (req.method === 'POST' && origin && !ALLOW.includes(origin) && !/^http:\/\/localhost(:\d+)?$/.test(origin)) return json({ err: 'origin' }, 403, origin);

    // 별점 주기 (한 사람 한 번 — 다시 누르면 바꾸기)
    if (url.pathname === '/r' && req.method === 'POST') {
      let d; try { d = await req.json(); } catch (e) { return json({ err: 'json' }, 400, origin); }
      const p = pageKey(d.p), st = Math.round(+d.s);
      if (!p || !(st >= 1 && st <= 5) || !/^[a-z0-9]{12,40}$/.test(d.c || '')) return json({ err: 'bad' }, 400, origin);
      const who = 'v:' + p + ':' + (await sha(d.c + '|' + ip.split('.').slice(0, 3).join('.')));
      const ipKey = 'ip:' + (await sha(ip + ':' + p));
      const prev = await env.RATE.get(who);
      const ipCount = +(await env.RATE.get(ipKey)) || 0;
      if (!prev && ipCount >= 3) return json({ err: 'limit' }, 429, origin);
      const a = (await env.RATE.get('a:' + p, { type: 'json' })) || { s: 0, n: 0 };
      if (prev) { a.s += st - (+prev); } else { a.s += st; a.n += 1; await env.RATE.put(ipKey, String(ipCount + 1), { expirationTtl: YEAR }); }
      await env.RATE.put(who, String(st), { expirationTtl: YEAR });
      await env.RATE.put('a:' + p, JSON.stringify(a));
      return json({ ok: true, n: a.n, avg: Math.round(a.s / a.n * 10) / 10 }, 200, origin);
    }

    // 나만 보는 의견 (공개 안 됨)
    if (url.pathname === '/f' && req.method === 'POST') {
      let d; try { d = await req.json(); } catch (e) { return json({ err: 'json' }, 400, origin); }
      const p = pageKey(d.p), t = String(d.t || '').trim().slice(0, 600);
      if (!p || t.length < 2) return json({ err: 'bad' }, 400, origin);
      const day = new Date().toISOString().slice(0, 10), lim = 'fl:' + day + ':' + (await sha(ip));
      const used = +(await env.RATE.get(lim)) || 0;
      if (used >= 10) return json({ err: 'limit' }, 429, origin);
      await env.RATE.put(lim, String(used + 1), { expirationTtl: 60 * 60 * 26 });
      const id = 'f:' + (9999999999999 - Date.now()) + ':' + Math.random().toString(36).slice(2, 8); // 최신이 먼저 나오게
      await env.RATE.put(id, JSON.stringify({ p, t, s: +d.s || 0, at: new Date().toISOString(), lang: String(d.l || '').slice(0, 5) }), { expirationTtl: YEAR });
      return json({ ok: true }, 200, origin);
    }

    // 기출 통계 (2026-12-18): 시험별 체감 난이도 투표 + 문항별 선택 분포(정답률)
    // 키 x:<시험> = { d:[매우어려움,어려움,보통,쉬움,매우쉬움], n:채점 수, q:[[빈칸,①,②,③,④,⑤], ...] }
    if (url.pathname === '/x') {
      const e = String((req.method === 'GET' ? url.searchParams.get('e') : '') || '');
      if (req.method === 'GET') {
        if (!/^[a-z0-9-]{3,60}$/.test(e)) return json({ err: 'exam' }, 400, origin);
        const x = (await env.RATE.get('x:' + e, { type: 'json', cacheTtl: 60 })) || { d: [0, 0, 0, 0, 0], n: 0, q: [] };
        return json(x, 200, origin, 'public, max-age=60');
      }
      if (req.method !== 'POST') return json({ err: 'method' }, 405, origin);
      let d; try { d = await req.json(); } catch (_) { return json({ err: 'json' }, 400, origin); }
      const ex = String(d.e || '');
      if (!/^[a-z0-9-]{3,60}$/.test(ex)) return json({ err: 'exam' }, 400, origin);
      const key = 'x:' + ex, iph = await sha(ip + ':' + ex);
      const x = (await env.RATE.get(key, { type: 'json' })) || { d: [0, 0, 0, 0, 0], n: 0, q: [] };
      if (d.k === 'd') {                         // 난이도: 한 사람(IP) 한 표, 다시 누르면 바꾸기
        const v = Math.round(+d.v);
        if (!(v >= 0 && v <= 4)) return json({ err: 'bad' }, 400, origin);
        const who = 'xd:' + iph, prev = await env.RATE.get(who);
        if (prev !== null) x.d[+prev] = Math.max(0, x.d[+prev] - 1);
        x.d[v] += 1;
        await env.RATE.put(who, String(v), { expirationTtl: YEAR });
        await env.RATE.put(key, JSON.stringify(x));
        return json({ ok: true, d: x.d }, 200, origin);
      }
      if (d.k === 'q') {                         // 채점 결과: 문항마다 고른 번호(0=빈칸) — 이름·점수는 안 받음
        const a = String(d.a || '');
        if (!/^[0-5]{5,200}$/.test(a)) return json({ err: 'bad' }, 400, origin);
        if (a.replace(/0/g, '').length < Math.ceil(a.length / 2)) return json({ ok: true, skip: 'blank' }, 200, origin); // 절반 넘게 빈칸이면 통계에 안 넣음
        const day = new Date().toISOString().slice(0, 10), lim = 'xq:' + day + ':' + iph;
        const used = +(await env.RATE.get(lim)) || 0;
        if (used >= 2) return json({ ok: true, skip: 'limit' }, 200, origin);   // 같은 사람 하루 2번까지만 반영
        await env.RATE.put(lim, String(used + 1), { expirationTtl: 60 * 60 * 26 });
        for (let i = 0; i < a.length; i++) { if (!x.q[i]) x.q[i] = [0, 0, 0, 0, 0, 0]; x.q[i][+a[i]] += 1; }
        x.n += 1;
        await env.RATE.put(key, JSON.stringify(x));
        return json({ ok: true, n: x.n }, 200, origin);
      }
      return json({ err: 'kind' }, 400, origin);
    }

    // 논술 첨삭 (2026-12-20): POST /ns  {id, text} 또는 {id, img(dataURL)} — 로그인 회원만 (Authorization: Bearer <세션 토큰>)
    // 회원당 하루(한국 날짜) 첨삭 1회, 손글씨 읽기 3회. 로그인이 없으면 401 {err:'login'}
    // 설정: Settings → Variables → ANTHROPIC_API_KEY (Secret, 직접 입력) · 선택 NS_DAILY_MAX (사이트 전체 하루 최대, 기본 300)
    if (url.pathname === '/ns' && req.method === 'POST') {
      const M = true;
      if (origin && !MEMBER_ALLOW.includes(origin)) return json({ ok: false, err: 'origin' }, 403, origin, null, M);
      if (!env.ANTHROPIC_API_KEY) return json({ ok: false, err: 'off', msg: '첨삭 기능을 준비 중이에요.' }, 503, origin, null, M);
      const ses = await session(req, env);
      if (!ses) return json({ ok: false, err: 'login', msg: 'AI 첨삭은 회원만 쓸 수 있어요. 로그인해 주세요.' }, 401, origin, null, M);
      let d; try { d = await req.json(); } catch (e) { return json({ ok: false, err: 'bad' }, 400, origin, null, M); }
      const id = String(d.id || '');
      if (!/^[a-z0-9\-]{3,80}$/.test(id)) return json({ ok: false, err: 'bad' }, 400, origin, null, M);
      const ocr = !!d.img, day = kstDay();
      const lim = 'ns:' + (ocr ? 'o' : 'g') + ':' + day + ':' + ses.p + ':' + ses.id, used = +(await env.RATE.get(lim)) || 0;
      if (used >= (ocr ? 3 : 1)) return json({ ok: false, err: 'limit', msg: ocr ? '손글씨 읽기는 하루 3번까지예요. 키보드로 고쳐 쓰고 첨삭받을 수 있어요.' : '첨삭은 회원당 하루 1번이에요. 내일 다시 받아 보세요. 모범 답안과 채점 기준은 지금도 볼 수 있어요.' }, 429, origin, null, M);
      const gk = 'ns:all:' + day, all = +(await env.RATE.get(gk)) || 0;
      if (all >= (+env.NS_DAILY_MAX || 300)) return json({ ok: false, err: 'busy', msg: '오늘 첨삭이 모두 찼어요. 내일 다시 받아 보세요.' }, 429, origin, null, M);
      const item = await (await fetch('https://honglife.co.kr/ipsi/nonsul/data/' + id + '.json', { cf: { cacheTtl: 600 } })).json().catch(() => null);
      if (!item || !item.prompt) return json({ ok: false, err: 'noitem' }, 404, origin, null, M);
      let body;
      if (ocr) {
        const m = /^data:image\/(png|jpeg|webp);base64,([A-Za-z0-9+/=]+)$/.exec(String(d.img));
        if (!m || m[2].length > 4.5e6) return json({ ok: false, err: 'bad' }, 400, origin, null, M);
        body = { model: env.NS_OCR_MODEL || 'claude-haiku-5-5', max_tokens: 4000, messages: [{ role: 'user', content: [
          { type: 'image', source: { type: 'base64', media_type: 'image/' + m[1], data: m[2] } },
          { type: 'text', text: '줄 답안지(가로줄 노트 또는 원고지)에 손글씨로 쓴 한국어 논술 답안 사진이에요. 왼쪽 여백의 작은 회색 숫자는 줄 번호예요(옮기지 마세요). 답안지 줄 그대로 줄바꿈을 유지해서, 1번 줄부터 글씨가 있는 마지막 줄까지 답안지 한 줄을 출력 한 줄로 옮겨 주세요. 글씨가 없는 줄은 빈 줄로 두세요. 쓰인 글자를 고치지 말고 그대로 옮기고, 알아보기 어려운 글자는 [?]로 표시하고, 설명 없이 옮긴 글만 출력하세요.' }] }] };
      } else {
        const t = String(d.text || '').slice(0, 8000);
        if (t.replace(/\s/g, '').length < 30) return json({ ok: false, err: 'short', msg: '답안이 너무 짧아요.' }, 400, origin, null, M);
        const sys = '당신은 대학 수시 논술 채점 위원이에요. 주어진 논제·채점 기준·모범 답안 요지를 기준으로 수험생 답안을 엄정하게 채점하고 첨삭해요. 반드시 JSON 하나만 출력하세요: {"score":0~100 정수,"items":[{"name":"평가 항목","got":점수,"max":배점,"comment":"한두 문장"}],"good":["잘한 점"],"fix":["고칠 점"],"edits":[{"line":줄번호,"type":"fix|good|note","from":"그 줄에 실제 있는 문자열 그대로","to":"고친 표현(good이면 빈 문자열)","why":"짧은 이유(20자 안팎)"}],"summary":"총평 1~2문장"}. 수험생 답안은 답안지 줄마다 \'줄번호| 내용\' 형식이에요. edits는 최대 10개, line은 그 줄 번호(1부터), from은 그 줄 안에 실제로 있는 문자열을 한 글자도 바꾸지 말고 그대로 옮기고(줄을 넘기지 말 것, 2~20자), type은 고칠 곳 fix·잘한 곳 good·짧은 메모 note 중 하나예요. 잘한 곳(good)도 1~3개 넣으세요. 해요체로 쓰세요.';
        const u = '[대학] ' + (item.univ || '') + ' ' + (item.year || '') + '학년도 ' + (item.track || '') + '\n[논제] ' + item.prompt + '\n[글자 수] ' + (item.limit || '') +
          '\n[제시문]\n' + String(item.passages || '').slice(0, 9000) + '\n[채점 기준]\n' + JSON.stringify(item.rubric || '') + '\n[모범 답안 요지]\n' + String(item.key_points || item.model || '').slice(0, 4000) + '\n[수험생 답안]\n' + t;
        body = { model: env.NS_MODEL || 'claude-sonnet-5-5', max_tokens: 3000, system: sys, messages: [{ role: 'user', content: u }] };
      }
      const r = await fetch('https://api.anthropic.com/v1/messages', { method: 'POST', headers: { 'content-type': 'application/json', 'x-api-key': env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01' }, body: JSON.stringify(body) });
      if (!r.ok) return json({ ok: false, err: 'ai', msg: '첨삭 서버가 잠시 바빠요. 조금 뒤 다시 눌러 주세요.' }, 502, origin, null, M);
      const out = await r.json(), txt = (out.content || []).map(c => c.text || '').join('');
      await env.RATE.put(lim, String(used + 1), { expirationTtl: 60 * 60 * 26 });
      if (!ocr) await env.RATE.put(gk, String(all + 1), { expirationTtl: 60 * 60 * 26 });
      if (ocr) return json({ ok: true, text: txt.trim() }, 200, origin, null, M);
      let res = null; try { res = JSON.parse(txt.slice(txt.indexOf('{'), txt.lastIndexOf('}') + 1)); } catch (e) {}
      return json(res ? { ok: true, result: res } : { ok: true, raw: txt }, 200, origin, null, M);
    }

    // 사장님 전용: 의견 모아보기 + 별점 순위
    if (url.pathname === '/admin') {
      if (!env.ADMIN_KEY || url.searchParams.get('key') !== env.ADMIN_KEY) return new Response('no', { status: 403 });
      const fl = await env.RATE.list({ prefix: 'f:', limit: 200 });
      const fb = await Promise.all(fl.keys.map(k => env.RATE.get(k.name, { type: 'json' })));
      const al = await env.RATE.list({ prefix: 'a:', limit: 1000 });
      const ag = (await Promise.all(al.keys.map(async k => ({ p: k.name.slice(2), ...(await env.RATE.get(k.name, { type: 'json' })) })))).filter(x => x.n).sort((x, y) => y.n - x.n);
      const html = '<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>별점·의견</title><style>body{font:15px/1.5 system-ui;margin:16px;max-width:900px}td,th{border-bottom:1px solid #eee;padding:6px;text-align:left;vertical-align:top}table{border-collapse:collapse;width:100%}h2{margin-top:28px}</style>' +
        '<h2>의견 (최근 ' + fb.length + '개)</h2><table><tr><th>날짜</th><th>도구</th><th>별점</th><th>의견</th></tr>' +
        fb.filter(Boolean).map(f => '<tr><td>' + esc(f.at.slice(0, 16).replace('T', ' ')) + '</td><td>' + esc(f.p) + '</td><td>' + (f.s ? '★' + f.s : '') + '</td><td>' + esc(f.t) + '</td></tr>').join('') + '</table>' +
        '<h2>별점 (참여 많은 순)</h2><table><tr><th>도구</th><th>평균</th><th>참여</th></tr>' +
        ag.map(a => '<tr><td>' + esc(a.p) + '</td><td>' + (Math.round(a.s / a.n * 10) / 10) + '</td><td>' + a.n + '</td></tr>').join('') + '</table>';
      return new Response(html, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' } });
    }
    return json({ ok: true, service: 'hl-rate' }, 200, origin);
  }
};
