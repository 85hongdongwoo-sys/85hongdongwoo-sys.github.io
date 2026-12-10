// 홍라이프 별점·의견 서버 (Cloudflare Worker + KV) — 2026-12-10
// 두 사이트(honglife.co.kr · honglifecalc.com)의 도구 별점과 "나만 보는 의견"을 모아요.
// 설정: Workers → hl-rate 만들기 → 이 코드 붙여넣기 → Settings → Bindings → KV namespace 추가 (변수 이름: RATE)
//       → Settings → Variables → ADMIN_KEY (아무도 모르는 긴 글자) 추가. 의견 보기: /admin?key=ADMIN_KEY
const ALLOW = ['https://honglife.co.kr', 'https://www.honglife.co.kr', 'https://honglifecalc.com', 'https://www.honglifecalc.com'];
const YEAR = 60 * 60 * 24 * 365;

function cors(origin) {
  const o = ALLOW.includes(origin) || /^http:\/\/localhost(:\d+)?$/.test(origin || '') ? origin : ALLOW[0];
  return { 'Access-Control-Allow-Origin': o, 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Vary': 'Origin' };
}
function json(obj, status, origin, cache) {
  return new Response(JSON.stringify(obj), { status: status || 200, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': cache || 'no-store', ...cors(origin) } });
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

export default {
  async fetch(req, env) {
    const url = new URL(req.url), origin = req.headers.get('Origin') || '';
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(origin) });
    const ip = req.headers.get('CF-Connecting-IP') || '0';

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
