// 딱붙메모 — 바탕화면에 붙여 두는 포스트잇 메모 (홍라이프 도구)
// 메모는 이 PC의 사용자 폴더(%APPDATA%\딱붙메모\data.json)에만 저장돼요. 서버로 보내지 않아요.
const { app, BrowserWindow, ipcMain, Tray, Menu, screen, globalShortcut, dialog, nativeImage, shell, net } = require('electron');
const path = require('path');
const fs = require('fs');

app.setName('딱붙메모');
if (process.env.DDAKBUT_DATA) app.setPath('userData', process.env.DDAKBUT_DATA);
const COLORS = ['#FFF3A3', '#FFD6A5', '#FFC2D1', '#E9D5FF', '#C7D2FE', '#BFDBFE', '#A5F3FC', '#D9F99D', '#F5F5F4', '#FFFFFF', '#334155', '#1E1B4B'];
const DAY = 864e5;
const SITE = process.env.DDAKBUT_SITE || 'https://honglife.co.kr';
// 메모하다 자주 찾는 홍라이프 도구 (트레이 메뉴 · 목록 아래 '오늘의 추천 도구')
const TOOLS = [
  ['글자 수 세기', '/text/char-count.html', '자소서·문자 글자 수와 바이트'],
  ['퇴근 시간 계산기', '/life/leave-timer.html', '퇴근까지 남은 시간 카운트다운'],
  ['PDF 합치기', '/pdf/merge.html', 'PDF 여러 개를 한 파일로'],
  ['사진 용량 줄이기', '/image/compress.html', '원하는 KB에 맞춰 사진 압축'],
  ['QR코드 만들기', '/qr/qr-code.html', '링크·와이파이를 QR로'],
  ['만 나이 계산기', '/calendar/age.html', '생일 지났는지까지 바로'],
  ['이름 궁합 테스트', '/test/name-match.html', '한글 획수로 보는 궁합 점수'],
  ['온라인 메모장', '/life/online-notepad.html', '브라우저에서 바로 쓰는 메모장']
];
function siteUrl(u) { return SITE + u + (u.includes('?') ? '&' : '?') + 'from=ddakbut-memo'; }
function openSite(u) { shell.openExternal(siteUrl(u)); }
let UPDATE = null; // { version, url, notes }
function newer(a, b) { const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number); for (let i = 0; i < 3; i++) { if ((x[i] || 0) > (y[i] || 0)) return true; if ((x[i] || 0) < (y[i] || 0)) return false; } return false; }
async function checkUpdate() {
  try {
    const r = await net.fetch(SITE + '/download/ddakbut-memo.json?v=' + app.getVersion(), { cache: 'no-store' });
    if (!r.ok) return;
    const d = await r.json();
    if (d && d.version && newer(d.version, app.getVersion())) {
      const first = !UPDATE || UPDATE.version !== d.version;
      UPDATE = { version: String(d.version), notes: String(d.notes || '').slice(0, 200) };
      notify();
      if (first && tray && tray.displayBalloon) { try { tray.displayBalloon({ title: '딱붙메모 새 버전 ' + UPDATE.version, content: '눌러서 새 버전을 받아요. 메모는 그대로 남아요.', iconType: 'info' }); } catch (e) { } }
    }
  } catch (e) { /* 인터넷이 없으면 조용히 넘어가요 */ }
}
let DATA = { v: 1, memos: [], settings: { startup: false, hotkeys: true, snap: true, font: 15, confirmDelete: true } };
let file, saveT = null;
const wins = new Map(); // id -> BrowserWindow
let listWin = null, tray = null, quitting = false;

/* ── 저장 ── */
function load() {
  file = path.join(app.getPath('userData'), 'data.json');
  for (const f of [file, file + '.bak']) {
    try {
      const d = JSON.parse(fs.readFileSync(f, 'utf8'));
      if (d && Array.isArray(d.memos)) { DATA = { ...DATA, ...d, settings: { ...DATA.settings, ...(d.settings || {}) } }; return f !== file ? 'recovered' : 'ok'; }
    } catch (e) { /* 다음 후보 */ }
  }
  return 'new';
}
function writeNow() {
  clearTimeout(saveT); saveT = null;
  try {
    fs.mkdirSync(path.dirname(file), { recursive: true });
    const tmp = file + '.tmp';
    fs.writeFileSync(tmp, JSON.stringify(DATA));
    if (fs.existsSync(file)) { try { fs.copyFileSync(file, file + '.bak'); } catch (e) { } }
    fs.renameSync(tmp, file);
  } catch (e) { console.error('save failed', e); }
}
function save() { if (!saveT) saveT = setTimeout(writeNow, 400); }
function uid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 7); }
function memo(id) { return DATA.memos.find(m => m.id === id); }
function purgeTrash() { const n = Date.now(); DATA.memos = DATA.memos.filter(m => !m.deleted || n - m.deletedAt < 30 * DAY); }

/* ── 메모 창 ── */
function onScreen(b) {
  const ds = screen.getAllDisplays();
  return ds.some(d => { const a = d.workArea; return b.x + 40 < a.x + a.width && b.x + b.width - 40 > a.x && b.y + 20 < a.y + a.height && b.y + 10 > a.y - 10; });
}
function newBounds() {
  const a = screen.getDisplayNearestPoint(screen.getCursorScreenPoint()).workArea;
  const n = DATA.memos.filter(m => !m.deleted && m.visible).length;
  const w = 270, h = 250, off = (n % 8) * 28;
  return { x: Math.round(a.x + a.width - w - 60 - off), y: Math.round(a.y + 60 + off), width: w, height: h };
}
function openMemo(m, focus) {
  if (wins.has(m.id)) { const w = wins.get(m.id); if (w.isMinimized()) w.restore(); w.showInactive(); if (focus) w.focus(); return w; }
  let b = { x: m.x, y: m.y, width: m.w || 270, height: m.h || 250 };
  if (b.x == null || !onScreen(b)) { b = newBounds(); Object.assign(m, { x: b.x, y: b.y, w: b.width, h: b.height }); }
  const w = new BrowserWindow({
    ...b, minWidth: 180, minHeight: 110, frame: false, show: false, skipTaskbar: true, alwaysOnTop: !!m.top,
    backgroundColor: m.color || COLORS[0], hasShadow: true, title: '딱붙메모', icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, spellcheck: false }
  });
  w.memoId = m.id;
  w.setOpacity(Math.max(0.3, Math.min(1, m.opacity || 1)));
  w.loadFile('note.html', { query: { id: m.id } });
  w.once('ready-to-show', () => { focus ? w.show() : w.showInactive(); });
  const keep = () => { const mm = memo(m.id); if (!mm || w.isDestroyed()) return; const r = w.getBounds(); Object.assign(mm, { x: r.x, y: r.y, w: r.width, h: r.height }); save(); };
  w.on('moved', () => { snap(w); keep(); });
  w.on('resized', keep);
  w.on('closed', () => { wins.delete(m.id); });
  w.webContents.setWindowOpenHandler(({ url }) => { if (/^https?:/.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  w.webContents.on('will-navigate', (e) => e.preventDefault());
  wins.set(m.id, w);
  return w;
}
// 화면 가장자리·다른 메모에 자석처럼 붙기
function snap(w) {
  if (!DATA.settings.snap || w.isDestroyed()) return;
  const r = w.getBounds(), a = screen.getDisplayMatching(r).workArea, D = 14;
  let { x, y } = r;
  const xs = [a.x, a.x + a.width - r.width], ys = [a.y, a.y + a.height - r.height];
  for (const [id, o] of wins) {
    if (o === w || o.isDestroyed() || !o.isVisible()) continue;
    const q = o.getBounds();
    if (r.y < q.y + q.height + D && r.y + r.height > q.y - D) { xs.push(q.x + q.width + 6, q.x - r.width - 6); }
    if (r.x < q.x + q.width + D && r.x + r.width > q.x - D) { ys.push(q.y + q.height + 6, q.y - r.height - 6, q.y); }
    if (Math.abs(r.x - q.x) < D) xs.push(q.x);
  }
  let bx = null, by = null;
  for (const v of xs) if (Math.abs(x - v) < D && (bx == null || Math.abs(x - v) < Math.abs(x - bx))) bx = v;
  for (const v of ys) if (Math.abs(y - v) < D && (by == null || Math.abs(y - v) < Math.abs(y - by))) by = v;
  if (bx != null || by != null) w.setBounds({ x: bx ?? x, y: by ?? y, width: r.width, height: r.height });
}
function createMemo(extra) {
  const m = { id: uid(), text: '', color: COLORS[0], opacity: 1, top: false, visible: true, font: DATA.settings.font, created: Date.now(), updated: Date.now(), ...(extra || {}) };
  DATA.memos.push(m); save(); openMemo(m, true); notify(); return m;
}
function setVisible(m, v) {
  m.visible = v; save();
  if (v) openMemo(m, false); else { const w = wins.get(m.id); if (w && !w.isDestroyed()) w.close(); }
  notify();
}
function trash(m) { m.deleted = true; m.deletedAt = Date.now(); setVisible(m, false); }
function notify() {
  const all = BrowserWindow.getAllWindows();
  for (const w of all) if (!w.isDestroyed()) w.webContents.send('changed');
  refreshTray();
}
function openList() {
  if (listWin && !listWin.isDestroyed()) { if (listWin.isMinimized()) listWin.restore(); listWin.show(); listWin.focus(); return; }
  listWin = new BrowserWindow({
    width: 420, height: 620, minWidth: 340, minHeight: 420, title: '딱붙메모 — 메모 목록', backgroundColor: '#F7F9FC', autoHideMenuBar: true, show: false,
    icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, spellcheck: false }
  });
  listWin.setMenu(null);
  listWin.loadFile('list.html');
  listWin.once('ready-to-show', () => listWin.show());
  listWin.on('closed', () => { listWin = null; });
}
function showAll(v) { DATA.memos.filter(m => !m.deleted).forEach(m => setVisible(m, v)); }

/* ── 트레이 ── */
function refreshTray() {
  if (!tray) return;
  const live = DATA.memos.filter(m => !m.deleted), shown = live.filter(m => m.visible).length;
  tray.setToolTip(`딱붙메모 · 메모 ${live.length}개 (${shown}개 보이는 중)`);
  tray.setContextMenu(Menu.buildFromTemplate([
    { label: '새 메모\tCtrl+Alt+N', click: () => createMemo() },
    { label: '메모 목록 열기', click: openList },
    { type: 'separator' },
    { label: '모든 메모 보이기', click: () => showAll(true) },
    { label: '모든 메모 숨기기', click: () => showAll(false) },
    { type: 'separator' },
    { label: '홍라이프 도구', submenu: TOOLS.map(t => ({ label: t[0], click: () => openSite(t[1]) })).concat([{ type: 'separator' }, { label: '도구 전체 보기', click: () => openSite('/') }]) },
    ...(UPDATE ? [{ label: '⬆ 새 버전 ' + UPDATE.version + ' 받기', click: () => openSite('/life/sticky-memo.html') }] : []),
    { type: 'separator' },
    { label: '윈도우 시작할 때 실행', type: 'checkbox', checked: !!DATA.settings.startup, click: (i) => setStartup(i.checked) },
    { type: 'separator' },
    { label: '종료', click: () => { quitting = true; app.quit(); } }
  ]));
}
function setStartup(on) {
  DATA.settings.startup = !!on; save();
  try { app.setLoginItemSettings({ openAtLogin: !!on, args: ['--hidden-start'] }); } catch (e) { }
  notify();
}
function setHotkeys() {
  globalShortcut.unregisterAll();
  if (!DATA.settings.hotkeys) return;
  globalShortcut.register('CommandOrControl+Alt+N', () => createMemo());
  globalShortcut.register('CommandOrControl+Alt+M', () => { const any = DATA.memos.some(m => !m.deleted && m.visible); showAll(!any); });
}

/* ── IPC ── */
ipcMain.handle('get', (e, id) => ({ memo: memo(id) || null, colors: COLORS, settings: DATA.settings }));
ipcMain.handle('all', () => ({ memos: DATA.memos, colors: COLORS, settings: DATA.settings, version: app.getVersion(), tools: TOOLS, update: UPDATE }));
ipcMain.handle('update', (e, id, patch) => {
  const m = memo(id); if (!m) return false;
  const ok = {}; for (const k of ['text', 'color', 'opacity', 'top', 'font']) if (k in patch) ok[k] = patch[k];
  if ('text' in ok) { ok.text = String(ok.text).slice(0, 200000); ok.updated = Date.now(); }
  if ('font' in ok) ok.font = Math.max(10, Math.min(36, +ok.font || 15));
  if ('opacity' in ok) ok.opacity = Math.max(0.3, Math.min(1, +ok.opacity || 1));
  Object.assign(m, ok); save();
  const w = wins.get(id);
  if (w && !w.isDestroyed()) {
    if ('opacity' in ok) w.setOpacity(ok.opacity);
    if ('top' in ok) w.setAlwaysOnTop(!!ok.top);
    if ('color' in ok) w.setBackgroundColor(ok.color);
  }
  if (!('text' in ok) || (listWin && !listWin.isDestroyed())) {
    if ('text' in ok) { if (listWin && !listWin.isDestroyed()) listWin.webContents.send('changed'); }
    else notify();
  }
  return true;
});
ipcMain.handle('create', () => createMemo().id);
ipcMain.handle('hide', (e, id) => { const m = memo(id); if (m) setVisible(m, false); });
ipcMain.handle('show', (e, id) => { const m = memo(id); if (m && !m.deleted) { setVisible(m, true); const w = wins.get(id); if (w) { w.show(); w.focus(); } } });
ipcMain.handle('trash', (e, id) => { const m = memo(id); if (m) trash(m); });
ipcMain.handle('restore', (e, id) => { const m = memo(id); if (m) { delete m.deleted; delete m.deletedAt; setVisible(m, true); } });
ipcMain.handle('purge', (e, id) => { DATA.memos = DATA.memos.filter(m => m.id !== id); save(); notify(); });
ipcMain.handle('emptyTrash', () => { DATA.memos = DATA.memos.filter(m => !m.deleted); save(); notify(); });
ipcMain.handle('showAll', (e, v) => showAll(!!v));
ipcMain.handle('openList', () => openList());
ipcMain.handle('setting', (e, k, v) => {
  if (k === 'startup') setStartup(v);
  else if (k in DATA.settings) { DATA.settings[k] = v; save(); if (k === 'hotkeys') setHotkeys(); notify(); }
});
ipcMain.handle('backup', async (e) => {
  const d = new Date(), name = `딱붙메모-백업-${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, '0')}${String(d.getDate()).padStart(2, '0')}.json`;
  const r = await dialog.showSaveDialog(BrowserWindow.fromWebContents(e.sender), { title: '메모 백업 저장', defaultPath: path.join(app.getPath('documents'), name), filters: [{ name: '딱붙메모 백업', extensions: ['json'] }] });
  if (r.canceled || !r.filePath) return null;
  fs.writeFileSync(r.filePath, JSON.stringify({ app: 'ddakbut-memo', saved: Date.now(), memos: DATA.memos.filter(m => !m.deleted) }, null, 1));
  return r.filePath;
});
ipcMain.handle('restoreBackup', async (e) => {
  const r = await dialog.showOpenDialog(BrowserWindow.fromWebContents(e.sender), { title: '백업 불러오기', properties: ['openFile'], filters: [{ name: '딱붙메모 백업', extensions: ['json'] }] });
  if (r.canceled || !r.filePaths[0]) return null;
  let d; try { d = JSON.parse(fs.readFileSync(r.filePaths[0], 'utf8')); } catch (err) { return { error: '파일을 읽지 못했어요. 딱붙메모 백업 파일인지 확인해 주세요.' }; }
  const list = Array.isArray(d) ? d : d && Array.isArray(d.memos) ? d.memos : null;
  if (!list) return { error: '딱붙메모 백업 파일이 아니에요.' };
  let add = 0;
  for (const x of list) {
    if (!x || typeof x.text !== 'string') continue;
    const id = x.id && !memo(x.id) ? String(x.id) : uid();
    DATA.memos.push({ id, text: x.text.slice(0, 200000), color: COLORS.includes(x.color) ? x.color : COLORS[0], opacity: +x.opacity || 1, top: !!x.top, visible: false, font: +x.font || 15, x: x.x, y: x.y, w: x.w, h: x.h, created: +x.created || Date.now(), updated: +x.updated || Date.now() });
    add++;
  }
  save(); notify();
  return { added: add };
});
ipcMain.handle('openSite', (e, u) => { u = String(u || '/life/sticky-memo.html'); if (!/^\/[\w\-\/.]*$/.test(u)) u = '/'; openSite(u); });

/* ── 시작 ── */
if (!app.requestSingleInstanceLock()) { app.quit(); }
else {
  app.on('second-instance', () => openList());
  app.setAppUserModelId('kr.co.honglife.ddakbutmemo');
  app.whenReady().then(() => {
    const st = load();
    purgeTrash();
    if (st === 'new') {
      DATA.memos.push({ id: uid(), color: COLORS[0], opacity: 1, top: false, visible: true, font: 15, created: Date.now(), updated: Date.now(),
        text: '딱붙메모에 오신 걸 환영해요 👋\n\n• 여기에 바로 적으면 자동으로 저장돼요\n• 위쪽 띠를 잡고 끌면 옮겨져요\n• ＋ 새 메모 · 🎨 색 · 📌 항상 위 · ⋯ 투명도·글자 크기\n• Ctrl+Alt+N 새 메모, Ctrl+Alt+M 모두 숨기기/보이기\n• 작업 표시줄 오른쪽 아이콘에서 메모 목록·시작 시 실행\n\n이 메모는 지워도 돼요.' });
      save();
    }
    const img = nativeImage.createFromPath(path.join(__dirname, 'tray.png'));
    tray = new Tray(img.isEmpty() ? nativeImage.createFromPath(path.join(__dirname, 'icon.png')).resize({ width: 16, height: 16 }) : img);
    tray.on('click', openList);
    tray.on('balloon-click', () => openSite('/life/sticky-memo.html'));
    tray.on('double-click', () => createMemo());
    refreshTray();
    setHotkeys();
    try { if (DATA.settings.startup) app.setLoginItemSettings({ openAtLogin: true, args: ['--hidden-start'] }); } catch (e) { }
    const shown = DATA.memos.filter(m => !m.deleted && m.visible);
    shown.forEach(m => openMemo(m, false));
    if (st === 'recovered') dialog.showMessageBox({ type: 'info', title: '딱붙메모', message: '저장 파일이 손상되어 바로 전 백업에서 메모를 되살렸어요.' });
    if (!shown.length && !process.argv.includes('--hidden-start')) openList();
    setTimeout(checkUpdate, +process.env.DDAKBUT_UPD_MS || 15000); setInterval(checkUpdate, 12 * 3600 * 1000);
  });
  app.on('window-all-closed', (e) => { /* 트레이에 남아 있어요 */ });
  app.on('before-quit', () => { quitting = true; writeNow(); });
  app.on('will-quit', () => globalShortcut.unregisterAll());
}
