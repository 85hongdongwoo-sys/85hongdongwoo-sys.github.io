// 집중시계 — 뽀모도로(집중·휴식) 미니 타이머 + 하루 집중 기록 (홍라이프 도구)
const { app, BrowserWindow, screen, globalShortcut } = require('electron');
const path = require('path');
const core = require('./core');
const DEF_SET = { startup: false, focus: 25, short: 5, long: 15, every: 4, autoNext: false, sound: true, volume: 60, top: true, opacity: 1, theme: 'navy', hotkeys: true, goal: 8 };
const C = core({ name: '집중시계', appId: 'kr.co.honglife.focusclock', slug: 'focus-timer', page: '/calendar/focus-timer.html', dir: __dirname,
  tools: [['뽀모도로 타이머 (웹)', '/calendar/pomodoro.html'], ['집중 잠금 (폰 내려놓기)', '/life/focus-lock.html'], ['타이머·스톱워치', '/calendar/timer.html'], ['딱붙메모 (바탕화면 메모)', '/life/sticky-memo.html'], ['퇴근 시간 계산기', '/life/leave-timer.html'], ['글자 수 세기', '/text/char-count.html']],
  defaults: { settings: DEF_SET, log: {}, pos: null, hidden: false, task: '', timer: null } });
const { powerMonitor } = require('electron');
// timer: { mode:'focus'|'short'|'long', endAt, left(ms, 멈춤 때), running, count(오늘 끝낸 집중 수 순번) }
let W = null, SW = null;
const PRE = path.join(__dirname, 'preload.js');
function dkey(d) { d = d || new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
function T() { if (!C.data.timer) C.data.timer = { mode: 'focus', running: false, left: C.data.settings.focus * 60000, endAt: 0, round: 0 }; return C.data.timer; }
function len(mode) { const s = C.data.settings; return (mode === 'focus' ? s.focus : mode === 'short' ? s.short : s.long) * 60000; }
function left() { const t = T(); return t.running ? Math.max(0, t.endAt - Date.now()) : t.left; }
function setMode(mode, run) { const t = T(); t.mode = mode; t.left = len(mode); t.len = t.left; t.running = !!run; t.endAt = run ? Date.now() + t.left : 0; C.save(); broadcast(); }
function toggle() { const t = T(); if (t.running) { t.left = left(); t.running = false; } else { if (t.left <= 0 || !t.len) { t.left = t.left > 0 ? t.left : len(t.mode); t.len = t.len || len(t.mode); } t.endAt = Date.now() + t.left; t.running = true; } C.save(); broadcast(); }
function finish(skipped) {
  const t = T(), s = C.data.settings;
  // 잠자기 등으로 끝난 지 1분이 넘었으면 집중으로 세지 않아요
  const away = !skipped && t.running && Date.now() - t.endAt > 60000;
  if (away) skipped = 'away';
  let credited = false;
  if (t.mode === 'focus' && !skipped) {
    credited = true;
    const k = dkey(); const L = C.data.log[k] || { n: 0, min: 0, tasks: {} };
    const m = Math.max(1, Math.round((t.len || len('focus')) / 60000));
    L.n++; L.min += m; const tk = (C.data.task || '').trim().slice(0, 40); if (tk) L.tasks[tk] = (L.tasks[tk] || 0) + m;
    C.data.log[k] = L; t.round = (t.round || 0) + 1;
    const keys = Object.keys(C.data.log).sort(); if (keys.length > 400) keys.slice(0, keys.length - 400).forEach(x => delete C.data.log[x]);
  }
  const next = t.mode === 'focus' ? (credited && (t.round || 0) % s.every === 0 ? 'long' : 'short') : 'focus';
  if (W && !W.isDestroyed()) W.webContents.send('done', { from: t.mode, to: next, skipped: !!skipped, away: skipped === 'away' });
  setMode(next, s.autoNext && !skipped ? true : false);
}
function broadcast() { for (const w of BrowserWindow.getAllWindows()) if (!w.isDestroyed()) w.webContents.send('changed'); if (C.refreshTray) C.refreshTray(); }
setInterval(() => { const t = C.data.timer; if (t && t.running && Date.now() >= t.endAt) finish(false); }, 500);
function widget(show) {
  if (W && !W.isDestroyed()) { if (show !== false) W.showInactive(); return W; }
  const a = screen.getPrimaryDisplay().workArea, w = 240, h = 132;
  let p = C.data.pos;
  if (!p || !screen.getAllDisplays().some(d => { const r = d.workArea; return p.x + 40 < r.x + r.width && p.x + w - 40 > r.x && p.y + 20 < r.y + r.height && p.y + 10 > r.y; })) p = { x: a.x + a.width - w - 16, y: a.y + a.height - h - 170 };
  W = new BrowserWindow({ x: p.x, y: p.y, width: w, height: h, frame: false, resizable: false, maximizable: false, minimizable: false, fullscreenable: false, skipTaskbar: true, show: false,
    transparent: true, backgroundColor: '#00000000', hasShadow: false, alwaysOnTop: !!C.data.settings.top, title: '집중시계', icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: PRE, contextIsolation: true, nodeIntegration: false, spellcheck: false, backgroundThrottling: false } });
  C.guardWindow(W); W.setOpacity(Math.max(0.4, Math.min(1, C.data.settings.opacity || 1)));
  W.loadFile('widget.html'); W.once('ready-to-show', () => { if (show !== false) W.showInactive(); });
  W.on('moved', () => { const b = W.getBounds(); C.data.pos = { x: b.x, y: b.y }; C.save(); });
  W.on('close', (e) => { if (!C.quitting) { e.preventDefault(); W.hide(); C.data.hidden = true; C.save(); C.refreshTray(); } });
  return W;
}
function settings() {
  if (SW && !SW.isDestroyed()) { SW.show(); SW.focus(); return; }
  SW = new BrowserWindow({ width: 400, height: 660, minWidth: 350, minHeight: 480, title: '집중시계 — 기록·설정', backgroundColor: '#F7F9FC', autoHideMenuBar: true, show: false, icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: PRE, contextIsolation: true, nodeIntegration: false, spellcheck: false } });
  SW.setMenu(null); C.guardWindow(SW); SW.loadFile('settings.html'); SW.once('ready-to-show', () => SW.show()); SW.on('closed', () => { SW = null; });
}
function hotkeys() { globalShortcut.unregisterAll(); if (!C.data.settings.hotkeys) return true; try { return globalShortcut.register('CommandOrControl+Alt+P', toggle); } catch (e) { return false; } }
C.handle('get', () => ({ data: C.data, left: left(), today: dkey() }));
C.handle('toggle', () => toggle());
C.handle('skip', () => finish(true));
C.handle('reset', () => { const t = T(); t.left = len(t.mode); t.running = false; C.save(); broadcast(); });
C.handle('mode', (e, m) => { if (['focus', 'short', 'long'].includes(m)) setMode(m, false); });
C.handle('task', (e, v) => { C.data.task = String(v || '').slice(0, 40); C.save(); broadcast(); });
C.handle('settings', () => settings());
C.handle('hide', () => { if (W) W.hide(); C.data.hidden = true; C.save(); C.refreshTray(); });
C.handle('set', (e, p) => {
  const s = C.data.settings; p = p || {}; const num = (v, lo, hi) => { v = Math.round(+v); return Number.isFinite(v) ? Math.max(lo, Math.min(hi, v)) : null; };
  for (const [k, lo, hi] of [['focus', 1, 180], ['short', 1, 60], ['long', 1, 90], ['every', 2, 10], ['volume', 0, 100], ['goal', 1, 30]]) if (k in p && num(p[k], lo, hi) != null) s[k] = num(p[k], lo, hi);
  for (const k of ['autoNext', 'sound', 'hotkeys']) if (k in p) s[k] = !!p[k];
  if ('top' in p) { s.top = !!p.top; if (W && !W.isDestroyed()) W.setAlwaysOnTop(s.top); }
  if ('opacity' in p) { s.opacity = Math.max(0.4, Math.min(1, +p.opacity || 1)); if (W && !W.isDestroyed()) W.setOpacity(s.opacity); }
  if ('theme' in p && ['navy', 'white', 'violet'].includes(p.theme)) s.theme = p.theme;
  if ('startup' in p) C.setStartup(p.startup);
  const t = T(); if (!t.running && ['focus', 'short', 'long'].some(k => k in p)) { t.left = len(t.mode); t.len = t.left; }
  C.save(); const ok = hotkeys(); broadcast(); return { data: C.data, hotkeyOk: ok };
});
C.handle('resetAll', () => { const k = C.data.settings.startup; C.data.settings = { ...DEF_SET, startup: k }; const t = T(); if (!t.running) t.left = len(t.mode); C.save(); if (W) { W.setAlwaysOnTop(true); W.setOpacity(1); } hotkeys(); broadcast(); return C.data; });
C.handle('clearLog', () => { C.data.log = {}; C.save(); broadcast(); });
C.handle('resetPos', () => { C.data.pos = null; if (W && !W.isDestroyed()) { const a = screen.getPrimaryDisplay().workArea, b = W.getBounds(); W.setPosition(a.x + a.width - b.width - 16, a.y + a.height - b.height - 170); } C.save(); });
C.start((st) => {
  const t = T(); if (t.running && Date.now() >= t.endAt) { t.running = false; t.left = len(t.mode); }
  C.makeTray(() => [
    { label: (T().running ? '⏸ 멈추기' : '▶ 시작') + '   Ctrl+Alt+P', click: toggle },
    { label: '⏭ 다음으로 건너뛰기', click: () => finish(true) },
    { label: W && W.isVisible() ? '시계 숨기기' : '시계 보이기', click: () => { if (W && W.isVisible()) { W.hide(); C.data.hidden = true; } else { widget(); C.data.hidden = false; } C.save(); C.refreshTray(); } },
    { label: '기록·설정 열기', click: settings }
  ], () => { if (!W || !W.isVisible()) { widget(); C.data.hidden = false; C.save(); C.refreshTray(); } else settings(); });
  widget(!C.data.hidden); hotkeys();
  try { powerMonitor.on('resume', () => { const t = C.data.timer; if (t && t.running && Date.now() >= t.endAt) finish(false); }); } catch (e) { }
  if (st === 'new' && !process.argv.includes('--hidden-start')) settings();
  C.startUpdates(broadcast);
});
app.on('second-instance', () => { widget(); settings(); });
app.on('will-quit', () => globalShortcut.unregisterAll());
