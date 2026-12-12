// 홍라이프 PC 프로그램 공통 부분: 저장(원자적 쓰기·백업·손상 보관), 한 번만 실행, 트레이 메뉴(홍라이프 도구 바로가기),
// 새 버전 확인, 윈도우 시작 시 실행, IPC 보호. 데이터는 이 PC의 사용자 폴더에만 저장해요.
const { app, ipcMain, shell, net, Menu, Tray, nativeImage, dialog } = require('electron');
const path = require('path');
const fs = require('fs');

const SITE = process.env.HL_SITE || 'https://honglife.co.kr';
const TOOLS = [
  ['딱붙메모 (바탕화면 메모)', '/life/sticky-memo.html'],
  ['퇴근 시간 계산기', '/life/leave-timer.html'],
  ['디데이 계산기', '/calendar/dday.html'],
  ['글자 수 세기', '/text/char-count.html'],
  ['PDF 합치기', '/pdf/merge.html'],
  ['사진 용량 줄이기', '/image/compress.html'],
  ['QR코드 만들기', '/qr/qr-code.html'],
  ['만 나이 계산기', '/calendar/age.html']
];
function sleep(ms) { Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms); }

module.exports = function core(o) {
  // o: { name, appId, slug, page, defaults, tools }
  app.setName(o.name);
  if (process.env.HL_DATA) app.setPath('userData', process.env.HL_DATA);
  app.setAppUserModelId(o.appId);
  const C = { SITE, TOOLS: o.tools || TOOLS, quitting: false, update: null, tray: null };
  let file, saveT = null;
  C.data = JSON.parse(JSON.stringify(o.defaults));

  C.siteUrl = (u) => SITE + u + (u.includes('?') ? '&' : '?') + 'from=' + o.slug;
  C.openSite = (u) => { u = String(u || o.page); if (!/^\/[\w\-\/.]*$/.test(u)) u = '/'; shell.openExternal(C.siteUrl(u)); };

  C.load = () => {
    file = path.join(app.getPath('userData'), 'data.json');
    const read = (f) => { try { const d = JSON.parse(fs.readFileSync(f, 'utf8')); return d && typeof d === 'object' ? d : null; } catch (e) { return null; } };
    const use = (d) => { for (const k in o.defaults) if (k in d) C.data[k] = (o.defaults[k] && typeof o.defaults[k] === 'object' && !Array.isArray(o.defaults[k])) ? { ...o.defaults[k], ...d[k] } : d[k]; };
    for (let t = 0; t < 2; t++) {
      for (const f of [file, file + '.bak']) { const d = read(f); if (d) { use(d); return f === file ? 'ok' : 'recovered'; } }
      if (!fs.existsSync(file) && !fs.existsSync(file + '.bak')) return 'new';
      sleep(600);
    }
    const ts = new Date().toISOString().replace(/[:.]/g, '-');
    for (const f of [file, file + '.bak']) { try { if (fs.existsSync(f)) fs.renameSync(f, f.replace(/data\.json(\.bak)?$/, 'data.broken-' + ts + '$1.json')); } catch (e) { } }
    return 'broken';
  };
  C.writeNow = () => {
    clearTimeout(saveT); saveT = null;
    if (!file) return;
    try {
      fs.mkdirSync(path.dirname(file), { recursive: true });
      const tmp = file + '.tmp';
      fs.writeFileSync(tmp, JSON.stringify(C.data));
      if (fs.existsSync(file)) { try { fs.copyFileSync(file, file + '.bak'); } catch (e) { } }
      let ok = false;
      for (let i = 0; i < 6 && !ok; i++) { try { fs.renameSync(tmp, file); ok = true; } catch (e) { sleep(60 + i * 40); } }
      if (!ok) { fs.writeFileSync(file, fs.readFileSync(tmp)); try { fs.unlinkSync(tmp); } catch (e) { } }
    } catch (e) { console.error('save failed', e); saveT = setTimeout(C.writeNow, 3000); }
  };
  C.save = () => { if (C.quitting) return C.writeNow(); if (!saveT) saveT = setTimeout(C.writeNow, 400); };
  C.dataDir = () => path.dirname(file);

  // 우리 앱 화면(file://)에서 온 요청만 받아요
  C.handle = (ch, fn) => ipcMain.handle(ch, (e, ...a) => { const u = (e.senderFrame && e.senderFrame.url) || ''; if (!u.startsWith('file://')) throw new Error('blocked'); return fn(e, ...a); });
  C.handle('hl:openSite', (e, u) => C.openSite(u));
  C.handle('hl:info', () => ({ version: app.getVersion(), update: C.update, tools: C.TOOLS, name: o.name }));

  C.guardWindow = (w) => {
    w.webContents.setWindowOpenHandler(({ url }) => ({ action: 'deny' }));
    w.webContents.on('will-navigate', (e) => e.preventDefault());
    w.on('query-session-end', () => { C.quitting = true; C.writeNow(); });
    w.on('session-end', () => { C.quitting = true; C.writeNow(); });
  };

  C.setStartup = (on) => { C.data.settings.startup = !!on; C.save(); try { app.setLoginItemSettings({ openAtLogin: !!on, args: ['--hidden-start'] }); } catch (e) { } };

  // 트레이: own = 앱 고유 메뉴 항목 배열을 돌려주는 함수
  C.makeTray = (own, onClick) => {
    const img = nativeImage.createFromPath(path.join(o.dir, 'tray.png'));
    C.tray = new Tray(img);
    C.tray.setToolTip(o.name);
    if (onClick) C.tray.on('click', onClick);
    C.tray.on('balloon-click', () => { const f = C.balloonClick; C.balloonClick = null; if (f) f(); });
    C.refreshTray = () => {
      if (!C.tray) return;
      C.tray.setContextMenu(Menu.buildFromTemplate([
        ...own(),
        { type: 'separator' },
        { label: '홍라이프 도구', submenu: C.TOOLS.map(t => ({ label: t[0], click: () => C.openSite(t[1]) })).concat([{ type: 'separator' }, { label: '도구 전체 보기', click: () => C.openSite('/') }]) },
        ...(C.update ? [{ label: '⬆ 새 버전 ' + C.update.version + ' 받기', click: () => C.openSite(o.page) }] : []),
        { label: '윈도우 시작할 때 실행', type: 'checkbox', checked: !!C.data.settings.startup, click: (i) => { C.setStartup(i.checked); C.refreshTray(); } },
        { type: 'separator' },
        { label: '종료', click: () => { C.quitting = true; app.quit(); } }
      ]));
    };
    C.refreshTray();
  };

  function newer(a, b) { const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number); for (let i = 0; i < 3; i++) { if ((x[i] || 0) > (y[i] || 0)) return true; if ((x[i] || 0) < (y[i] || 0)) return false; } return false; }
  C.checkUpdate = async (onNew) => {
    try {
      const r = await net.fetch(SITE + '/download/' + o.slug + '.json?v=' + app.getVersion(), { cache: 'no-store' });
      if (!r.ok) return;
      const d = await r.json();
      if (d && d.version && newer(d.version, app.getVersion())) {
        const first = !C.update || C.update.version !== d.version;
        C.update = { version: String(d.version) };
        if (C.refreshTray) C.refreshTray();
        if (onNew) onNew();
        if (first) C.balloon('새 버전이 나왔어요 (' + C.update.version + ')', '눌러서 새 버전을 받아요. 저장한 내용은 그대로 남아요.', () => C.openSite(o.page));
      }
    } catch (e) { /* 인터넷이 없으면 조용히 */ }
  };
  C.startUpdates = (onNew) => { setTimeout(() => C.checkUpdate(onNew), +process.env.HL_UPD_MS || 15000); setInterval(() => C.checkUpdate(onNew), 12 * 3600 * 1000); };

  // 풍선 알림: 누르면 할 일(fn)을 따로 정해요
  C.balloon = (title, content, fn) => { C.balloonClick = fn || null; try { if (C.tray && C.tray.displayBalloon) C.tray.displayBalloon({ title, content, iconType: 'info' }); } catch (e) { } };
  // 윈도우 알림(토스트)이 뜨려면 시작 메뉴 바로가기에 앱 ID가 있어야 해요
  function ensureShortcut() {
    if (process.platform !== 'win32' || !app.isPackaged) return;
    try {
      const lnk = path.join(app.getPath('appData'), 'Microsoft', 'Windows', 'Start Menu', 'Programs', o.name + '.lnk');
      shell.writeShortcutLink(lnk, fs.existsSync(lnk) ? 'update' : 'create', { target: process.execPath, appUserModelId: o.appId, icon: process.execPath, iconIndex: 0, description: o.name });
    } catch (e) { }
  }
  C.start = (ready) => {
    if (!app.requestSingleInstanceLock()) { app.quit(); return false; }
    app.whenReady().then(() => {
      const st = C.load();
      ensureShortcut();
      try { if (process.platform === 'win32') { const li = app.getLoginItemSettings({ args: ['--hidden-start'] }); if (C.data.settings.startup && li && li.executableWillLaunchAtLogin === false) C.data.settings.startup = false; } } catch (e) { }
      try { if (C.data.settings.startup) app.setLoginItemSettings({ openAtLogin: true, args: ['--hidden-start'] }); } catch (e) { }
      ready(st);
      if (st === 'broken') dialog.showMessageBox({ type: 'warning', title: o.name, message: '저장 파일을 읽지 못해서 새로 시작했어요.', detail: '원래 파일은 지우지 않고 ' + C.dataDir() + ' 폴더에 data.broken-….json 이름으로 남겨 두었어요.' });
    });
    app.on('window-all-closed', () => { /* 트레이에 남아 있어요 */ });
    app.on('before-quit', () => { C.quitting = true; C.writeNow(); });
    app.on('will-quit', () => { C.writeNow(); });
    return true;
  };
  return C;
};
