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

    // 논술 첨삭 (2026-12-20): POST /ns  {id, text} 또는 {id, img(dataURL)} — 사용자(IP)당 하루 첨삭 1회, 손글씨 읽기 하루 3회
    // 설정: Settings → Variables → ANTHROPIC_API_KEY (Secret, 직접 입력) · 선택 NS_DAILY_MAX (사이트 전체 하루 최대, 기본 300)
    if (url.pathname === '/ns' && req.method === 'POST') {
      if (!env.ANTHROPIC_API_KEY) return json({ ok: false, err: 'off', msg: '첨삭 기능을 준비 중이에요.' }, 503, origin);
      let d; try { d = await req.json(); } catch (e) { return json({ ok: false, err: 'bad' }, 400, origin); }
      const id = String(d.id || '');
      if (!/^[a-z0-9\-]{3,80}$/.test(id)) return json({ ok: false, err: 'bad' }, 400, origin);
      const ocr = !!d.img, iph = await sha(ip + '|ns'), day = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
      const lim = 'ns:' + (ocr ? 'o' : 'g') + ':' + day + ':' + iph, used = +(await env.RATE.get(lim)) || 0;
      if (used >= (ocr ? 3 : 1)) return json({ ok: false, err: 'limit', msg: ocr ? '손글씨 읽기는 하루 3번까지예요. 키보드로 고쳐 쓰고 첨삭받을 수 있어요.' : '첨삭은 하루 1번이에요. 내일 다시 받아 보세요. 모범 답안과 체크리스트는 지금도 볼 수 있어요.' }, 429, origin);
      const gk = 'ns:all:' + day, all = +(await env.RATE.get(gk)) || 0;
      if (all >= (+env.NS_DAILY_MAX || 300)) return json({ ok: false, err: 'busy', msg: '오늘 첨삭이 모두 찼어요. 내일 다시 받아 보세요.' }, 429, origin);
      const item = await (await fetch('https://honglife.co.kr/ipsi/nonsul/data/' + id + '.json', { cf: { cacheTtl: 600 } })).json().catch(() => null);
      if (!item || !item.prompt) return json({ ok: false, err: 'noitem' }, 404, origin);
      let body;
      if (ocr) {
        const m = /^data:image\/(png|jpeg|webp);base64,([A-Za-z0-9+/=]+)$/.exec(String(d.img));
        if (!m || m[2].length > 4.5e6) return json({ ok: false, err: 'bad' }, 400, origin);
        body = { model: env.NS_OCR_MODEL || 'claude-haiku-5-5', max_tokens: 4000, messages: [{ role: 'user', content: [
          { type: 'image', source: { type: 'base64', media_type: 'image/' + m[1], data: m[2] } },
          { type: 'text', text: '손글씨 한국어 논술 답안 사진이에요. 쓰인 글자를 고치지 말고 그대로 옮겨 적어 주세요. 알아보기 어려운 글자는 [?]로 표시하고, 설명 없이 옮긴 글만 출력하세요.' }] }] };
      } else {
        const t = String(d.text || '').slice(0, 6000);
        if (t.replace(/\s/g, '').length < 30) return json({ ok: false, err: 'short', msg: '답안이 너무 짧아요.' }, 400, origin);
        const sys = '당신은 대학 수시 논술 채점 위원이에요. 주어진 논제·채점 기준·모범 답안 요지를 기준으로 수험생 답안을 엄정하게 채점하고 첨삭해요. 반드시 JSON 하나만 출력하세요: {"score":0~100 정수,"items":[{"name":"평가 항목","got":점수,"max":배점,"comment":"한두 문장"}],"good":["잘한 점"],"fix":["고칠 점"],"edits":[{"from":"답안 속 원래 문장(그대로)","to":"고친 문장","why":"이유"}],"summary":"총평 2~3문장"}. edits는 최대 6개. 해요체로 쓰세요.';
        const u = '[대학] ' + (item.univ || '') + ' ' + (item.year || '') + '학년도 ' + (item.track || '') + '\n[논제] ' + item.prompt + '\n[글자 수] ' + (item.limit || '') +
          '\n[제시문]\n' + String(item.passages || '').slice(0, 9000) + '\n[채점 기준]\n' + JSON.stringify(item.rubric || '') + '\n[모범 답안 요지]\n' + String(item.key_points || item.model || '').slice(0, 4000) + '\n[수험생 답안]\n' + t;
        body = { model: env.NS_MODEL || 'claude-sonnet-5-5', max_tokens: 2500, system: sys, messages: [{ role: 'user', content: u }] };
      }
      const r = await fetch('https://api.anthropic.com/v1/messages', { method: 'POST', headers: { 'content-type': 'application/json', 'x-api-key': env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01' }, body: JSON.stringify(body) });
      if (!r.ok) return json({ ok: false, err: 'ai', msg: '첨삭 서버가 잠시 바빠요. 조금 뒤 다시 눌러 주세요.' }, 502, origin);
      const out = await r.json(), txt = (out.content || []).map(c => c.text || '').join('');
      await env.RATE.put(lim, String(used + 1), { expirationTtl: 60 * 60 * 26 });
      if (!ocr) await env.RATE.put(gk, String(all + 1), { expirationTtl: 60 * 60 * 26 });
      if (ocr) return json({ ok: true, text: txt.trim() }, 200, origin);
      let res = null; try { res = JSON.parse(txt.slice(txt.indexOf('{'), txt.lastIndexOf('}') + 1)); } catch (e) {}
      return json(res ? { ok: true, result: res } : { ok: true, raw: txt }, 200, origin);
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
