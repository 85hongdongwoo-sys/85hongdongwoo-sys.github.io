// 디데이판 — 여러 디데이를 바탕화면에 띄워 두는 위젯 (홍라이프 도구)
const { app, BrowserWindow, screen } = require('electron');
const path = require('path');
const core = require('./core');
const DEF_SET = { startup: false, top: false, opacity: 1, theme: 'navy', notiDay: true, notiBefore: 1, max: 5, countFirst: false };
const C = core({ name: '디데이판', appId: 'kr.co.honglife.ddayboard', slug: 'dday-widget', page: '/calendar/dday-widget.html', dir: __dirname,
  tools: [['디데이 계산기', '/calendar/dday.html'], ['시험 D-day 모음', '/calendar/exam-dday.html'], ['커플 디데이 계산기', '/couple-dday.html'], ['군 전역일 계산기', '/calendar/discharge.html'], ['만 나이 계산기', '/calendar/age.html'], ['달력 인쇄', '/calendar/print.html'], ['딱붙메모 (바탕화면 메모)', '/life/sticky-memo.html']],
  defaults: { settings: DEF_SET, items: [], pos: null, hidden: false, notified: {} } });
let W = null, M = null;
const PRE = path.join(__dirname, 'preload.js');
const COLORS = ['#4F46E5', '#3182F6', '#7C3AED', '#EC4899', '#F59E0B', '#14B8A6', '#EF4444', '#64748B'];
function uid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 6); }
function sizeFor() { const n = Math.max(1, Math.min(C.data.settings.max, C.data.items.filter(i => i.show !== false).length)); return { w: 280, h: 58 + n * 50 }; }
function widget(show) {
  const sz = sizeFor();
  if (W && !W.isDestroyed()) { const b = W.getBounds(), r = screen.getDisplayMatching(b).workArea; const y = Math.max(r.y, Math.min(b.y, r.y + r.height - sz.h)); if (b.height !== sz.h || y !== b.y) W.setBounds({ x: b.x, y, width: sz.w, height: sz.h }); if (show !== false) W.showInactive(); return W; }
  const a = screen.getPrimaryDisplay().workArea;
  let p = C.data.pos;
  if (!p || !screen.getAllDisplays().some(d => { const r = d.workArea; return p.x + 40 < r.x + r.width && p.x + sz.w - 40 > r.x && p.y + 20 < r.y + r.height && p.y + 10 > r.y; })) p = { x: a.x + a.width - sz.w - 16, y: a.y + 16 };
  W = new BrowserWindow({ x: p.x, y: p.y, width: sz.w, height: sz.h, frame: false, resizable: false, maximizable: false, minimizable: false, fullscreenable: false, skipTaskbar: true, show: false,
    transparent: true, backgroundColor: '#00000000', hasShadow: false, alwaysOnTop: !!C.data.settings.top, title: '디데이판', icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: PRE, contextIsolation: true, nodeIntegration: false, spellcheck: false } });
  C.guardWindow(W); W.setOpacity(Math.max(0.4, Math.min(1, C.data.settings.opacity || 1)));
  W.loadFile('widget.html'); W.once('ready-to-show', () => { if (show !== false) W.showInactive(); });
  W.on('moved', () => { const b = W.getBounds(); C.data.pos = { x: b.x, y: b.y }; C.save(); });
  W.on('close', (e) => { if (!C.quitting) { e.preventDefault(); W.hide(); C.data.hidden = true; C.save(); C.refreshTray(); } });
  return W;
}
function manage() {
  if (M && !M.isDestroyed()) { M.show(); M.focus(); return; }
  M = new BrowserWindow({ width: 420, height: 660, minWidth: 360, minHeight: 480, title: '디데이판 — 디데이 관리', backgroundColor: '#F7F9FC', autoHideMenuBar: true, show: false, icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: PRE, contextIsolation: true, nodeIntegration: false, spellcheck: false } });
  M.setMenu(null); C.guardWindow(M); M.loadFile('manage.html'); M.once('ready-to-show', () => M.show()); M.on('closed', () => { M = null; });
}
function broadcast() { for (const w of BrowserWindow.getAllWindows()) if (!w.isDestroyed()) w.webContents.send('changed'); if (C.refreshTray) C.refreshTray(); if (W && !W.isDestroyed()) widget(W.isVisible()); }
function clean(it) {
  const o = {};
  o.id = typeof it.id === 'string' && it.id ? it.id.slice(0, 40) : uid();
  o.title = String(it.title || '').trim().slice(0, 40) || '이름 없는 디데이';
  o.date = /^\d{4}-\d{2}-\d{2}$/.test(it.date) ? it.date : null;
  o.kind = ['count', 'since', 'yearly'].includes(it.kind) ? it.kind : 'count';
  o.color = COLORS.includes(it.color) ? it.color : COLORS[0];
  o.show = it.show !== false;
  o.created = +it.created || Date.now();
  return o.date ? o : null;
}
C.handle('get', () => ({ data: C.data, colors: COLORS }));
C.handle('save', (e, it) => { const o = clean(it || {}); if (!o) return { error: '날짜를 골라 주세요.' }; const i = C.data.items.findIndex(x => x.id === o.id); if (i >= 0) C.data.items[i] = o; else C.data.items.push(o); C.save(); broadcast(); return { ok: true, id: o.id }; });
C.handle('del', (e, id) => { C.data.items = C.data.items.filter(x => x.id !== id); C.save(); broadcast(); });
C.handle('set', (e, p) => {
  const s = C.data.settings; p = p || {};
  for (const k of ['notiDay', 'countFirst']) if (k in p) s[k] = !!p[k];
  if ('notiBefore' in p && [0, 1, 3, 7].includes(+p.notiBefore)) s.notiBefore = +p.notiBefore;
  if ('max' in p && [3, 5, 8, 12].includes(+p.max)) s.max = +p.max;
  if ('top' in p) { s.top = !!p.top; if (W && !W.isDestroyed()) W.setAlwaysOnTop(s.top); }
  if ('opacity' in p) { s.opacity = Math.max(0.4, Math.min(1, +p.opacity || 1)); if (W && !W.isDestroyed()) W.setOpacity(s.opacity); }
  if ('theme' in p && ['navy', 'white', 'violet'].includes(p.theme)) s.theme = p.theme;
  if ('startup' in p) C.setStartup(p.startup);
  C.save(); broadcast(); return C.data;
});
C.handle('reset', () => { const k = C.data.settings.startup; C.data.settings = { ...DEF_SET, startup: k }; C.save(); if (W) { W.setAlwaysOnTop(false); W.setOpacity(1); } broadcast(); return C.data; });
C.handle('manage', () => manage());
C.handle('hide', () => { if (W) W.hide(); C.data.hidden = true; C.save(); C.refreshTray(); });
C.handle('notified', (e, key) => { C.data.notified[String(key).slice(0, 80)] = Date.now(); const keys = Object.keys(C.data.notified); if (keys.length > 300) keys.slice(0, keys.length - 300).forEach(k => delete C.data.notified[k]); C.save(); });
C.handle('resetPos', () => { C.data.pos = null; if (W && !W.isDestroyed()) { const a = screen.getPrimaryDisplay().workArea, b = W.getBounds(); W.setPosition(a.x + a.width - b.width - 16, a.y + 16); } C.save(); });
C.start((st) => {
  if (st === 'new') {
    const y = new Date().getFullYear();
    C.data.items.push({ id: uid(), title: '크리스마스 🎄', date: y + '-12-25', kind: 'yearly', color: '#EF4444', show: true, created: Date.now() });
    C.data.items.push({ id: uid(), title: '새해 첫날', date: (y + 1) + '-01-01', kind: 'yearly', color: '#4F46E5', show: true, created: Date.now() });
    C.save();
  }
  C.makeTray(() => [
    { label: W && W.isVisible() ? '디데이판 숨기기' : '디데이판 보이기', click: () => { if (W && W.isVisible()) { W.hide(); C.data.hidden = true; } else { widget(); C.data.hidden = false; } C.save(); C.refreshTray(); } },
    { label: '디데이 추가·관리', click: manage }
  ], () => { if (!W || !W.isVisible()) { widget(); C.data.hidden = false; C.save(); C.refreshTray(); } else manage(); });
  widget(!C.data.hidden);
  if (st === 'new' && !process.argv.includes('--hidden-start')) manage();
  C.startUpdates(broadcast);
  // 자정이 지나면 숫자를 다시 그려요
  let day = new Date().getDate(); setInterval(() => { const d = new Date().getDate(); if (d !== day) { day = d; broadcast(); } }, 30000);
});
app.on('second-instance', () => { widget(); manage(); });
