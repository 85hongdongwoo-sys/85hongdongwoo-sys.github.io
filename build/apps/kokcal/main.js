// 콕달력 — 날짜를 콕 눌러 메모하는 PC 달력 (홍라이프 도구)
const { app, BrowserWindow, screen, dialog } = require('electron');
const path = require('path');
const fs = require('fs');
const core = require('./core');
const DEF_SET = { startup: false, top: false, opacity: 1, theme: 'navy', font: 14, memoFont: 16, weekStart: 0, showHol: true };
const C = core({ name: '콕달력', appId: 'kr.co.honglife.kokcalendar', slug: 'kok-calendar', page: '/calendar/memo.html', dir: __dirname,
  tools: [['2027 달력 메모 (웹)', '/calendar/memo.html'], ['공휴일 달력', '/calendar/holidays.html'], ['달력 인쇄', '/calendar/print.html'], ['디데이 계산기', '/calendar/dday.html'], ['주간 계획표', '/calendar/weekly-planner.html'], ['딱붙메모 (바탕화면 메모)', '/life/sticky-memo.html'], ['만 나이 계산기', '/calendar/age.html']],
  defaults: { settings: DEF_SET, memos: {}, bounds: null } });
let W = null;
const PRE = path.join(__dirname, 'preload.js');
const THEMES = ['navy', 'violet', 'blue', 'white', 'dark'];
function onScreen(b) { return b && screen.getAllDisplays().some(d => { const r = d.workArea; return b.x + 60 < r.x + r.width && b.x + b.width - 60 > r.x && b.y + 20 < r.y + r.height && b.y + 10 > r.y; }); }
function win(show) {
  if (W && !W.isDestroyed()) { if (show !== false) { W.show(); W.focus(); } return W; }
  // 처음엔 모니터 가로의 1/3쯤, 세로로 길게(작업 영역 높이의 90%) 오른쪽에 띄워요. 크기는 마음대로 바꿀 수 있고 다음에 그대로 열려요.
  const a = screen.getPrimaryDisplay().workArea;
  const w0 = Math.max(440, Math.min(760, Math.round(a.width / 3))), h0 = Math.max(560, Math.round(a.height * 0.9));
  const b = onScreen(C.data.bounds) ? C.data.bounds : { x: a.x + a.width - w0 - 16, y: a.y + Math.round((a.height - h0) / 2), width: w0, height: h0 };
  W = new BrowserWindow({ ...b, minWidth: 360, minHeight: 420, resizable: true, maximizable: true, title: '콕달력', backgroundColor: '#F7F9FC', autoHideMenuBar: true, show: false, alwaysOnTop: !!C.data.settings.top, icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: PRE, contextIsolation: true, nodeIntegration: false, spellcheck: false } });
  W.setMenu(null); C.guardWindow(W); W.setOpacity(Math.max(0.5, Math.min(1, C.data.settings.opacity || 1)));
  W.loadFile('cal.html'); W.once('ready-to-show', () => { if (show !== false) W.show(); });
  const keep = () => { if (!W.isMaximized() && !W.isMinimized()) { C.data.bounds = W.getBounds(); C.save(); } };
  W.on('moved', keep); W.on('resized', keep);
  W.on('close', (e) => { if (!C.quitting) { e.preventDefault(); W.hide(); C.refreshTray(); } });
  return W;
}
function cleanMemo(m) { if (!m || typeof m.t !== 'string') return null; const t = m.t.slice(0, 5000); if (!t.trim()) return null; return { t, c: Math.max(0, Math.min(7, +m.c || 0)), u: +m.u || Date.now() }; }
C.handle('get', () => C.data);
C.handle('memo', (e, k, m) => { if (!/^\d{4}-\d{2}-\d{2}$/.test(k)) return; const o = cleanMemo(m); if (o) C.data.memos[k] = o; else delete C.data.memos[k]; C.save(); return true; });
C.handle('set', (e, p) => {
  const s = C.data.settings; p = p || {};
  if ('font' in p) s.font = Math.max(12, Math.min(22, +p.font || 14));
  if ('memoFont' in p) s.memoFont = Math.max(12, Math.min(28, +p.memoFont || 16));
  if ('weekStart' in p) s.weekStart = +p.weekStart === 1 ? 1 : 0;
  if ('showHol' in p) s.showHol = !!p.showHol;
  if ('theme' in p && THEMES.includes(p.theme)) s.theme = p.theme;
  if ('top' in p) { s.top = !!p.top; if (W) W.setAlwaysOnTop(s.top); }
  if ('opacity' in p) { s.opacity = Math.max(0.5, Math.min(1, +p.opacity || 1)); if (W) W.setOpacity(s.opacity); }
  if ('startup' in p) C.setStartup(p.startup);
  C.save(); C.refreshTray(); return C.data.settings;
});
C.handle('reset', () => { const k = C.data.settings.startup; C.data.settings = { ...DEF_SET, startup: k }; C.save(); if (W) { W.setAlwaysOnTop(false); W.setOpacity(1); } return C.data.settings; });
C.handle('backup', async () => {
  const d = new Date(), n = '콕달력-백업-' + d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0') + '.json';
  const r = await dialog.showSaveDialog(W, { title: '메모 백업', defaultPath: path.join(app.getPath('documents'), n), filters: [{ name: '백업 파일', extensions: ['json'] }] });
  if (r.canceled || !r.filePath) return null;
  fs.writeFileSync(r.filePath, JSON.stringify({ app: 'hl-calmemo', v: 1, saved: d.toISOString(), memos: C.data.memos }, null, 1)); return r.filePath;
});
C.handle('restore', async () => {
  const r = await dialog.showOpenDialog(W, { title: '백업 불러오기', properties: ['openFile'], filters: [{ name: '백업 파일', extensions: ['json'] }] });
  if (r.canceled || !r.filePaths[0]) return null;
  try { const j = JSON.parse(fs.readFileSync(r.filePaths[0], 'utf8')), m = j.memos || j; let n = 0;
    for (const k of Object.keys(m)) { if (!/^\d{4}-\d{2}-\d{2}$/.test(k)) continue; const o = cleanMemo(m[k]); if (!o) continue; const cur = C.data.memos[k]; if (!cur || (o.u || 0) >= (cur.u || 0)) { C.data.memos[k] = o; n++; } }
    C.save(); return { n }; } catch (e) { return { error: '백업 파일을 읽지 못했어요.' }; }
});
C.handle('print', () => { if (W) W.webContents.print({ printBackground: true }); });
C.handle('top', (e, on) => { C.data.settings.top = !!on; if (W) W.setAlwaysOnTop(!!on); C.save(); C.refreshTray(); return !!on; });
C.start((st) => {
  C.makeTray(() => [
    { label: '콕달력 열기', click: () => win() },
    { label: '오늘 메모 쓰기', click: () => { win(); if (W) W.webContents.send('today'); } },
    { label: '항상 위에 두기', type: 'checkbox', checked: !!C.data.settings.top, click: (i) => { C.data.settings.top = i.checked; if (W) W.setAlwaysOnTop(i.checked); C.save(); if (W) W.webContents.send('changed'); } }
  ], () => win());
  win(!process.argv.includes('--hidden-start'));
  C.startUpdates(() => { if (W) W.webContents.send('changed'); });
  let day = new Date().getDate(); setInterval(() => { const d = new Date().getDate(); if (d !== day) { day = d; if (W) W.webContents.send('changed'); } }, 30000);
});
app.on('second-instance', () => win());
