// 칼퇴시계 PC — 바탕화면 구석에 퇴근까지 남은 시간을 띄워 두는 위젯 (홍라이프 도구)
const { app, BrowserWindow, screen, Menu, powerMonitor } = require('electron');
const path = require('path');
const core = require('./core');
const C = core({ name: '칼퇴시계 PC', appId: 'kr.co.honglife.kaltoe', slug: 'kaltoe-widget', page: '/life/leave-widget.html', dir: __dirname,
  defaults: { settings: { startup: false, start: '09:00', workMin: 480, brk: 60, noti: 10, notiEnd: true, autoStart: false, weekend: true, top: true, opacity: 1, theme: 'navy', sec: true, h24: false }, pos: null, lastDay: '', hidden: false } });
let W = null, SW = null;
const PRE = path.join(__dirname, 'preload.js');
function dkey(d) { return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); }
function widget(show) {
  if (W && !W.isDestroyed()) { if (show !== false) { W.showInactive(); } return W; }
  const a = screen.getPrimaryDisplay().workArea, w = 300, h = 138;
  let p = C.data.pos;
  if (!p || !screen.getAllDisplays().some(d => { const r = d.workArea; return p.x + 40 < r.x + r.width && p.x + w - 40 > r.x && p.y + 20 < r.y + r.height && p.y + 10 > r.y; })) p = { x: a.x + a.width - w - 16, y: a.y + a.height - h - 16 };
  W = new BrowserWindow({ x: p.x, y: p.y, width: w, height: h, frame: false, resizable: false, maximizable: false, minimizable: false, fullscreenable: false, skipTaskbar: true, show: false,
    transparent: true, backgroundColor: '#00000000', hasShadow: false, alwaysOnTop: !!C.data.settings.top, title: '칼퇴시계', icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: PRE, contextIsolation: true, nodeIntegration: false, spellcheck: false, backgroundThrottling: false } });
  C.guardWindow(W);
  W.setOpacity(Math.max(0.4, Math.min(1, C.data.settings.opacity || 1)));
  W.loadFile('widget.html');
  W.once('ready-to-show', () => { if (show !== false) W.showInactive(); });
  W.on('moved', () => { const b = W.getBounds(); C.data.pos = { x: b.x, y: b.y }; C.save(); });
  W.on('close', (e) => { if (!C.quitting) { e.preventDefault(); W.hide(); C.data.hidden = true; C.save(); C.refreshTray(); } });
  return W;
}
function settings() {
  if (SW && !SW.isDestroyed()) { SW.show(); SW.focus(); return; }
  SW = new BrowserWindow({ width: 380, height: 640, minWidth: 340, minHeight: 480, title: '칼퇴시계 PC — 설정', backgroundColor: '#F7F9FC', autoHideMenuBar: true, show: false, icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: PRE, contextIsolation: true, nodeIntegration: false, spellcheck: false } });
  SW.setMenu(null); C.guardWindow(SW); SW.loadFile('settings.html'); SW.once('ready-to-show', () => SW.show()); SW.on('closed', () => { SW = null; });
}
function broadcast() { for (const w of BrowserWindow.getAllWindows()) if (!w.isDestroyed()) w.webContents.send('changed'); C.refreshTray(); }
function punchNow() { const n = new Date(); C.data.settings.start = String(n.getHours()).padStart(2, '0') + ':' + String(n.getMinutes()).padStart(2, '0'); C.data.lastDay = dkey(n); C.save(); broadcast(); }
C.handle('get', () => ({ data: C.data }));
C.handle('set', (e, patch) => {
  const s = C.data.settings, p = patch || {};
  if (typeof p.start === 'string' && /^\d{2}:\d{2}$/.test(p.start)) { s.start = p.start; C.data.lastDay = dkey(new Date()); }
  const num = (v, lo, hi) => { v = Math.round(+v); return Number.isFinite(v) ? Math.max(lo, Math.min(hi, v)) : null; };
  if ('workMin' in p && num(p.workMin, 1, 1439) != null) s.workMin = num(p.workMin, 1, 1439);
  if ('brk' in p && num(p.brk, 0, 600) != null) s.brk = num(p.brk, 0, 600);
  if ('noti' in p && [0, 5, 10, 30, 60].includes(+p.noti)) s.noti = +p.noti;
  for (const k of ['notiEnd', 'autoStart', 'weekend', 'sec', 'h24']) if (k in p) s[k] = !!p[k];
  if ('top' in p) { s.top = !!p.top; if (W && !W.isDestroyed()) W.setAlwaysOnTop(s.top); }
  if ('opacity' in p) { s.opacity = Math.max(0.4, Math.min(1, +p.opacity || 1)); if (W && !W.isDestroyed()) W.setOpacity(s.opacity); }
  if ('theme' in p && ['navy', 'white', 'violet'].includes(p.theme)) s.theme = p.theme;
  if ('startup' in p) C.setStartup(p.startup);
  C.save(); broadcast(); return C.data;
});
C.handle('punch', () => { punchNow(); return C.data; });
C.handle('settings', () => settings());
C.handle('hide', () => { if (W) W.hide(); C.data.hidden = true; C.save(); C.refreshTray(); });
C.handle('reset', () => { const keep = C.data.settings.startup; C.data.settings = { startup: keep, start: '09:00', workMin: 480, brk: 60, noti: 10, notiEnd: true, autoStart: false, weekend: true, top: true, opacity: 1, theme: 'navy', sec: true, h24: false }; C.save(); if (W) { W.setAlwaysOnTop(true); W.setOpacity(1); } broadcast(); return C.data; });
C.handle('resetPos', () => { C.data.pos = null; if (W && !W.isDestroyed()) { const a = screen.getPrimaryDisplay().workArea, b = W.getBounds(); W.setPosition(a.x + a.width - b.width - 16, a.y + a.height - b.height - 16); } C.save(); });
C.start((st) => {
  if (C.data.settings.autoStart && C.data.lastDay !== dkey(new Date()) && new Date().getHours() >= 4) punchNow();
  C.makeTray(() => [
    { label: W && W.isVisible() ? '위젯 숨기기' : '위젯 보이기', click: () => { if (W && W.isVisible()) { W.hide(); C.data.hidden = true; } else { widget(); C.data.hidden = false; } C.save(); C.refreshTray(); } },
    { label: '지금 출근 (지금 시각으로)', click: punchNow },
    { label: '설정 열기', click: settings }
  ], () => { if (W && W.isVisible()) W.focus(); else { widget(); C.data.hidden = false; C.save(); C.refreshTray(); } });
  widget(!C.data.hidden);
  if (st === 'new' && !process.argv.includes('--hidden-start')) settings();
  C.startUpdates(broadcast);
  // 날이 바뀌면 자동 출근 다시
  // 새벽 4시 이후, 잠자기에서 깨거나 화면 잠금을 풀 때 그날 첫 출근으로 적어요 (밤새 켜 둔 PC가 자정에 출근으로 찍히지 않게)
  const autoPunch = () => { const n = new Date(); if (C.data.settings.autoStart && C.data.lastDay !== dkey(n) && n.getHours() >= 4) punchNow(); };
  try { powerMonitor.on('resume', autoPunch); powerMonitor.on('unlock-screen', autoPunch); powerMonitor.on('user-did-become-active', autoPunch); } catch (e) { }
  setInterval(() => { try { if (powerMonitor.getSystemIdleTime() < 60) autoPunch(); } catch (e) { } }, 300000);
});
app.on('second-instance', () => { widget(); settings(); });
