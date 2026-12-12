// 딱붙메모 — 바탕화면에 붙여 두는 포스트잇 메모 (홍라이프 도구)
// 메모는 이 PC의 사용자 폴더(%APPDATA%\딱붙메모\data.json)에만 저장돼요. 서버로 보내지 않아요.
const { app, BrowserWindow, ipcMain, Tray, Menu, screen, globalShortcut, dialog, nativeImage, shell, net, nativeTheme } = require('electron');
const crypto = require('crypto');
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
let DATA = { v: 1, memos: [], settings: { startup: false, hotkeys: true, snap: true, font: 15, confirmDelete: true, theme: 'system' } };
let file, saveT = null;
const wins = new Map(); // id -> BrowserWindow
let listWin = null, tray = null, quitting = false;

/* ── 저장 ── */
function load() {
  file = path.join(app.getPath('userData'), 'data.json');
  const read = (f) => { try { const d = JSON.parse(fs.readFileSync(f, 'utf8')); return d && Array.isArray(d.memos) ? d : null; } catch (e) { return null; } };
  const use = (d) => { DATA = { ...DATA, ...d, settings: { ...DATA.settings, ...(d.settings || {}) } }; };
  for (let tryNo = 0; tryNo < 2; tryNo++) {
    for (const f of [file, file + '.bak']) { const d = read(f); if (d) { use(d); return f !== file ? 'recovered' : 'ok'; } }
    if (!fs.existsSync(file) && !fs.existsSync(file + '.bak')) return 'new';
    Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 600); // 백신·동기화 프로그램이 잠깐 잡고 있을 수 있어 한 번 더
  }
  // 파일은 있는데 읽을 수 없음: 덮어쓰지 않고 따로 보관
  const ts = new Date().toISOString().replace(/[:.]/g, '-');
  for (const f of [file, file + '.bak']) { try { if (fs.existsSync(f)) fs.renameSync(f, f.replace(/data\.json(\.bak)?$/, 'data.broken-' + ts + '$1.json')); } catch (e) { } }
  return 'broken';
}
function writeNow() {
  clearTimeout(saveT); saveT = null;
  try {
    fs.mkdirSync(path.dirname(file), { recursive: true });
    const tmp = file + '.tmp';
    fs.writeFileSync(tmp, JSON.stringify(DATA));
    if (fs.existsSync(file)) { try { fs.copyFileSync(file, file + '.bak'); } catch (e) { } }
    let ok = false;
    for (let i = 0; i < 6 && !ok; i++) { try { fs.renameSync(tmp, file); ok = true; } catch (e) { Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 60 + i * 40); } }
    if (!ok) { fs.writeFileSync(file, fs.readFileSync(tmp)); try { fs.unlinkSync(tmp); } catch (e) { } }
  } catch (e) { console.error('save failed', e); saveT = setTimeout(writeNow, 3000); }
}
function save() { if (quitting) { writeNow(); return; } if (!saveT) saveT = setTimeout(writeNow, 400); }
function uid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 7); }
function memo(id) { return DATA.memos.find(m => m.id === id); }
function purgeTrash() { const n = Date.now(); DATA.memos = DATA.memos.filter(m => !m.deleted || n - m.deletedAt < 30 * DAY); }

/* ── 비밀번호 잠금: AES-256-GCM, 키는 scrypt(비밀번호, 소금)로 만들어요. 비밀번호와 키는 파일에 저장하지 않아요 ── */
const KEYS = new Map(); // id -> { key, salt } (잠금을 연 동안만 메모리에)
const FAIL = new Map(); // id -> { n, until }
function deriveKey(pw, salt) { return crypto.scryptSync(String(pw), salt, 32, { N: 16384, r: 8, p: 1 }); }
function enc(text, key, salt) {
  const iv = crypto.randomBytes(12), c = crypto.createCipheriv('aes-256-gcm', key, iv);
  const data = Buffer.concat([c.update(String(text), 'utf8'), c.final()]);
  return { v: 1, salt: salt.toString('base64'), iv: iv.toString('base64'), tag: c.getAuthTag().toString('base64'), data: data.toString('base64') };
}
function dec(e, key) {
  const d = crypto.createDecipheriv('aes-256-gcm', key, Buffer.from(e.iv, 'base64'));
  d.setAuthTag(Buffer.from(e.tag, 'base64'));
  return Buffer.concat([d.update(Buffer.from(e.data, 'base64')), d.final()]).toString('utf8');
}
function plain(m) { if (!m.enc) return m.text || ''; const k = KEYS.get(m.id); if (!k) return null; try { return dec(m.enc, k.key); } catch (e) { return null; } }
function pub(m) { if (!m) return null; const t = plain(m); return { ...m, enc: undefined, text: m.enc ? (t == null ? '' : t) : m.text, locked: !!m.enc, open: !!m.enc && t != null }; }
function relock(id) { if (KEYS.delete(id)) { const w = wins.get(id); if (w && !w.isDestroyed()) w.webContents.send('changed'); } }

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
    ...b, minWidth: 180, minHeight: 110, frame: false, show: false, skipTaskbar: true, alwaysOnTop: !!m.top, maximizable: false, minimizable: false, fullscreenable: false,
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
  w.on('close', () => { if (!quitting && !w.forceClosing) { const mm = memo(m.id); if (mm && mm.visible) { mm.visible = false; save(); setImmediate(notify); } } });
  w.on('closed', () => { wins.delete(m.id); KEYS.delete(m.id); });
  w.on('query-session-end', () => { quitting = true; writeNow(); });
  w.on('session-end', () => { quitting = true; writeNow(); });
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
  if ((bx != null && bx !== x) || (by != null && by !== y)) w.setPosition(Math.round(bx ?? x), Math.round(by ?? y));
}
function createMemo(extra) {
  const m = { id: uid(), text: '', color: COLORS[0], opacity: 1, top: false, visible: true, font: DATA.settings.font, created: Date.now(), updated: Date.now(), ...(extra || {}) };
  DATA.memos.push(m); save(); openMemo(m, true); notify(); return m;
}
// 보이는 메모를 화면 오른쪽 위부터 격자로 줄 세우기
function arrange() {
  const list = DATA.memos.filter(m => !m.deleted && m.visible).sort((a, b) => a.created - b.created);
  if (!list.length) return;
  const a = screen.getPrimaryDisplay().workArea, G = 12;
  let x = a.x + a.width - G, y = a.y + G, colW = 0;
  for (const m of list) {
    const w = wins.get(m.id); const b = w && !w.isDestroyed() ? w.getBounds() : { width: m.w || 270, height: m.h || 250 };
    if (y + b.height > a.y + a.height && y > a.y + G) { x -= colW + G; y = a.y + G; colW = 0; }
    const nx = Math.max(a.x, x - b.width); colW = Math.max(colW, b.width);
    Object.assign(m, { x: nx, y, w: b.width, h: b.height });
    if (w && !w.isDestroyed()) w.setPosition(nx, y);
    y += b.height + G;
  }
  save();
}
function setVisible(m, v) {
  m.visible = v; save();
  if (v) openMemo(m, false); else { const w = wins.get(m.id); if (w && !w.isDestroyed()) { w.forceClosing = true; w.close(); } }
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
  listWin.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  listWin.webContents.on('will-navigate', (e) => e.preventDefault());
  listWin.on('query-session-end', () => { quitting = true; writeNow(); });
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
    { label: '새 메모', accelerator: 'Ctrl+Alt+N', registerAccelerator: false, click: () => createMemo() },
    { label: '메모 목록 열기', click: openList },
    { type: 'separator' },
    { label: '모든 메모 보이기', click: () => showAll(true) },
    { label: '모든 메모 숨기기', click: () => showAll(false) },
    { label: '보이는 메모 자동 정렬', click: arrange },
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
// 우리 앱 화면(file://)에서 온 요청만 받아요
const _handle = ipcMain.handle.bind(ipcMain);
ipcMain.handle = (ch, fn) => _handle(ch, (e, ...a) => { const u = (e.senderFrame && e.senderFrame.url) || ''; if (!u.startsWith('file://')) throw new Error('blocked'); return fn(e, ...a); });
ipcMain.handle('get', (e, id) => ({ memo: pub(memo(id)), colors: COLORS, settings: DATA.settings }));
ipcMain.handle('all', () => ({ memos: DATA.memos.map(m => m.enc ? { ...m, enc: undefined, text: '', locked: true } : m), colors: COLORS, settings: DATA.settings, version: app.getVersion(), tools: TOOLS, update: UPDATE }));
ipcMain.handle('update', (e, id, patch) => {
  const m = memo(id); if (!m) return false;
  const ok = {}; for (const k of ['text', 'color', 'opacity', 'top', 'font']) if (k in patch) ok[k] = patch[k];
  if ('text' in ok) {
    ok.text = String(ok.text).slice(0, 200000); ok.updated = Date.now();
    if (m.enc) { const k = KEYS.get(id); if (!k) return false; m.enc = enc(ok.text, k.key, k.salt); ok.text = ''; }
  }
  if ('font' in ok) ok.font = Math.max(10, Math.min(36, +ok.font || 15));
  if ('opacity' in ok) ok.opacity = Math.max(0.3, Math.min(1, +ok.opacity || 1));
  if ('color' in ok && !COLORS.includes(ok.color)) delete ok.color;
  if ('top' in ok) ok.top = !!ok.top;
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
  else if (['hotkeys', 'snap'].includes(k)) { DATA.settings[k] = !!v; save(); if (k === 'hotkeys') setHotkeys(); notify(); }
  else if (k === 'theme') { DATA.settings.theme = ['system', 'light', 'dark'].includes(v) ? v : 'system'; nativeTheme.themeSource = DATA.settings.theme; save(); notify(); }
  else if (k === 'font') { DATA.settings.font = Math.max(10, Math.min(36, Math.round(+v) || 15)); save(); notify(); }
});
ipcMain.handle('lock', (e, id, pw) => {
  const m = memo(id); pw = String(pw || '');
  if (!m || m.enc || pw.length < 4 || pw.length > 64) return { error: '비밀번호는 4~64자로 정해 주세요.' };
  const salt = crypto.randomBytes(16), key = deriveKey(pw, salt);
  m.enc = enc(m.text || '', key, salt); m.text = ''; m.updated = Date.now(); writeNow();
  try { fs.copyFileSync(file, file + '.bak'); } catch (e) { } // 예전 백업에 남은 평문도 지워요
  notify();
  return { ok: true };
});
ipcMain.handle('unlock', async (e, id, pw) => {
  const m = memo(id); if (!m || !m.enc) return { ok: true };
  const f = FAIL.get(id) || { n: 0, until: 0 };
  if (Date.now() < f.until) return { error: '여러 번 틀려서 ' + Math.ceil((f.until - Date.now()) / 1000) + '초 뒤에 다시 해 주세요.' };
  try {
    const salt = Buffer.from(m.enc.salt, 'base64'), key = deriveKey(pw, salt); dec(m.enc, key);
    KEYS.set(id, { key, salt }); FAIL.delete(id); return { ok: true };
  } catch (err) {
    f.n++; if (f.n >= 5) f.until = Date.now() + Math.min(60, 5 * (f.n - 4)) * 1000; FAIL.set(id, f);
    return { error: '비밀번호가 맞지 않아요.' + (f.n >= 3 ? ' (' + f.n + '번 틀림)' : '') };
  }
});
ipcMain.handle('relock', (e, id) => { relock(id); return true; });
ipcMain.handle('unlockForever', (e, id) => {
  const m = memo(id); if (!m || !m.enc) return { ok: true };
  const t = plain(m); if (t == null) return { error: '먼저 비밀번호로 열어 주세요.' };
  m.text = t; delete m.enc; KEYS.delete(id); m.updated = Date.now(); writeNow(); notify(); return { ok: true };
});
ipcMain.handle('arrange', () => { arrange(); });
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
    const xe = x.enc && ['salt', 'iv', 'tag', 'data'].every(k => typeof x.enc[k] === 'string') ? { v: 1, salt: x.enc.salt, iv: x.enc.iv, tag: x.enc.tag, data: x.enc.data } : null;
    const id = x.id && !memo(x.id) ? String(x.id) : uid();
    const n = (v, lo, hi, d) => { v = +v; return Number.isFinite(v) ? Math.max(lo, Math.min(hi, Math.round(v))) : d; };
    DATA.memos.push({ id, text: x.text.slice(0, 200000), color: COLORS.includes(x.color) ? x.color : COLORS[0], opacity: Math.max(0.3, Math.min(1, +x.opacity || 1)), top: !!x.top, visible: false, font: n(x.font, 10, 36, 15), x: n(x.x, -50000, 50000, null), y: n(x.y, -50000, 50000, null), w: n(x.w, 180, 4000, 270), h: n(x.h, 110, 4000, 250), created: +x.created || Date.now(), updated: +x.updated || Date.now(), ...(xe ? { enc: xe, text: '' } : {}) });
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
    if (st === 'new' || st === 'broken') {
      DATA.memos.push({ id: uid(), color: COLORS[0], opacity: 1, top: false, visible: true, font: 15, created: Date.now(), updated: Date.now(),
        text: '딱붙메모에 오신 걸 환영해요 👋\n\n• 여기에 바로 적으면 자동으로 저장돼요\n• 위쪽 띠를 잡고 끌면 옮겨져요\n• ＋ 새 메모 · 🎨 색 · 📌 항상 위 · ⋯ 투명도·글자 크기·비밀번호 잠금\n☐ Ctrl+L 하면 이렇게 체크 줄이 돼요 (두 번 누르면 ☑)\n• Ctrl+Alt+N 새 메모, Ctrl+Alt+M 모두 숨기기/보이기\n• 작업 표시줄 오른쪽 아이콘에서 메모 목록·시작 시 실행\n\n이 메모는 지워도 돼요.' });
      save();
    }
    const img = nativeImage.createFromPath(path.join(__dirname, 'tray.png'));
    tray = new Tray(img.isEmpty() ? nativeImage.createFromPath(path.join(__dirname, 'icon.png')).resize({ width: 16, height: 16 }) : img);
    tray.on('click', openList);
    tray.on('balloon-click', () => openSite('/life/sticky-memo.html'));
    refreshTray();
    setHotkeys();
    try { nativeTheme.themeSource = ['light', 'dark'].includes(DATA.settings.theme) ? DATA.settings.theme : 'system'; } catch (e) { }
    try { if (DATA.settings.startup) app.setLoginItemSettings({ openAtLogin: true, args: ['--hidden-start'] }); } catch (e) { }
    const shown = DATA.memos.filter(m => !m.deleted && m.visible);
    shown.forEach(m => openMemo(m, false));
    if (st === 'broken') dialog.showMessageBox({ type: 'warning', title: '딱붙메모', message: '저장 파일을 읽지 못해서 새로 시작했어요.', detail: '원래 파일은 지우지 않고 ' + path.dirname(file) + ' 폴더에 data.broken-….json 이름으로 남겨 두었어요. 메모 목록 › 설정 › 백업 불러오기로 그 파일을 골라 되살릴 수 있어요.' });
    if (st === 'recovered') dialog.showMessageBox({ type: 'info', title: '딱붙메모', message: '저장 파일이 손상되어 바로 전 백업에서 메모를 되살렸어요.' });
    if (!shown.length && !process.argv.includes('--hidden-start')) openList();
    setTimeout(checkUpdate, +process.env.DDAKBUT_UPD_MS || 15000); setInterval(checkUpdate, 12 * 3600 * 1000);
  });
  app.on('window-all-closed', (e) => { /* 트레이에 남아 있어요 */ });
  app.on('before-quit', () => { quitting = true; writeNow(); });
  app.on('will-quit', () => { writeNow(); globalShortcut.unregisterAll(); });
}
