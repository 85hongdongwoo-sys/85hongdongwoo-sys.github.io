// 착캡처 — 영역 캡처 → 화살표·번호·글자·모자이크 표시 → 복사·저장 (홍라이프 도구). 찍은 화면은 이 PC에만 남아요.
const { app, BrowserWindow, screen, globalShortcut, desktopCapturer, clipboard, nativeImage, dialog, shell } = require('electron');
const path = require('path'), fs = require('fs');
const core = require('./core');
const DEF_SET = { startup: false, hotkey: 'CommandOrControl+Alt+S', hotkeyFull: 'CommandOrControl+Alt+F', after: 'editor', autoCopy: true, format: 'png', dir: '', delay: 0, cursorHide: true, sound: false };
const C = core({ name: '착캡처', appId: 'kr.co.honglife.chakcapture', slug: 'chak-capture', page: '/image/screen-capture.html', dir: __dirname,
  tools: [['긴 캡처 이어 붙이기', '/image/scroll-stitch.html'], ['스크린샷 꾸미기', '/image/screenshot-beautify.html'], ['화살표·번호 표시하기', '/image/annotate.html'], ['사진 용량 줄이기', '/image/compress.html'], ['사진 배경 지우기', '/image/remove-bg.html'], ['PDF 합치기', '/pdf/merge.html'], ['딱붙메모 (바탕화면 메모)', '/life/sticky-memo.html']],
  defaults: { settings: DEF_SET, recent: [] } });
const PRE = path.join(__dirname, 'preload.js');
let overlays = [], shot = null, E = null, SW = null, busy = false, edWasOpen = false;
function saveDir() { const d = C.data.settings.dir && fs.existsSync(C.data.settings.dir) ? C.data.settings.dir : path.join(app.getPath('pictures'), '착캡처'); fs.mkdirSync(d, { recursive: true }); return d; }
function stamp() { const d = new Date(), p = n => String(n).padStart(2, '0'); return `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}`; }
async function grab() {
  const ds = screen.getAllDisplays();
  const maxW = Math.max(...ds.map(d => Math.round(d.size.width * d.scaleFactor))), maxH = Math.max(...ds.map(d => Math.round(d.size.height * d.scaleFactor)));
  const src = await desktopCapturer.getSources({ types: ['screen'], thumbnailSize: { width: maxW, height: maxH } });
  const used = new Set();
  return ds.map((d, i) => {
    let s = src.find(x => x.display_id && String(x.display_id) === String(d.id));
    if (!s) { const ar = d.size.width / d.size.height; s = src.filter(x => !used.has(x.id) && !x.display_id).sort((a, b) => { const sa = a.thumbnail.getSize(), sb = b.thumbnail.getSize(); return Math.abs(sa.width / sa.height - ar) - Math.abs(sb.width / sb.height - ar); })[0] || src[i]; }
    if (s) used.add(s.id);
    let img = s ? s.thumbnail : null;
    // 화면마다 해상도가 달라도 원래 크기로 맞춰요 (흐려지지 않게)
    if (img && !img.isEmpty()) { const tw = Math.round(d.size.width * d.scaleFactor), th = Math.round(d.size.height * d.scaleFactor), sz = img.getSize(); if (sz.width !== tw || sz.height !== th) img = img.resize({ width: tw, height: th, quality: 'best' }); }
    return { d, img };
  }).filter(x => x.img && !x.img.isEmpty());
}
async function startCapture(mode, delayOverride) {
  if (busy || overlays.length) return; busy = true;
  try {
    edWasOpen = !!(E && !E.isDestroyed() && E.isVisible());
    if (edWasOpen) E.hide();
    if (SW && !SW.isDestroyed() && SW.isFocused()) SW.hide();
    const delay = delayOverride != null ? delayOverride : (C.data.settings.delay || 0); await new Promise(r => setTimeout(r, 180 + delay * 1000));
    const caps = await grab();
    if (!caps.length) { if (edWasOpen) E.show(); dialog.showMessageBox({ type: 'warning', title: '착캡처', message: '화면을 찍지 못했어요.', detail: '잠시 뒤 다시 해 보세요. 계속 안 되면 컴퓨터를 다시 시작해 주세요.' }); return; }
    if (mode === 'full') { const c = caps.find(x => x.d.id === screen.getDisplayNearestPoint(screen.getCursorScreenPoint()).id) || caps[0]; done(c.img); return; }
    closeOverlays();
    shot = caps;
    for (const c of caps) {
      const b = c.d.bounds;
      const w = new BrowserWindow({ x: b.x, y: b.y, width: b.width, height: b.height, frame: false, resizable: false, movable: false, fullscreenable: false, skipTaskbar: true, alwaysOnTop: true, show: false, enableLargerThanScreen: true, hasShadow: false, backgroundColor: '#000000',
        webPreferences: { preload: PRE, contextIsolation: true, nodeIntegration: false, spellcheck: false } });
      C.guardWindow(w); w.setAlwaysOnTop(true, 'screen-saver'); w.setBounds(b);
      w.capId = c.d.id; w.loadFile('overlay.html', { query: { id: String(c.d.id) } });
      overlays.push(w);
    }
    setTimeout(() => { for (const w of overlays) if (!w.isDestroyed() && !w.isVisible()) w.show(); focusOverlay(); }, 2500);
  } finally { busy = false; }
}
function focusOverlay() { const id = screen.getDisplayNearestPoint(screen.getCursorScreenPoint()).id, w = overlays.find(x => !x.isDestroyed() && x.capId === id); if (w) w.focus(); }
function closeOverlays() { for (const w of overlays) if (!w.isDestroyed()) w.destroy(); overlays = []; }
function done(img) {
  closeOverlays(); shot = null;
  const S = C.data.settings;
  if (S.autoCopy) clipboard.writeImage(img);
  if (S.after === 'save') { const f = write(img); C.balloon('착캡처', '저장했어요: ' + path.basename(f) + (S.autoCopy ? ' (복사도 했어요)' : '') + ' — 눌러서 폴더 보기', () => shell.showItemInFolder(f)); if (edWasOpen) E.showInactive(); return; }
  if (S.after === 'copy') { clipboard.writeImage(img); C.balloon('착캡처', '복사했어요. Ctrl+V로 붙여 넣으세요.'); if (edWasOpen) E.showInactive(); return; }
  editor(img);
}
function write(img, file) {
  const S = C.data.settings; file = file || path.join(saveDir(), '착캡처-' + stamp() + '.' + (S.format === 'jpg' ? 'jpg' : 'png'));
  fs.writeFileSync(file, /\.jpe?g$/i.test(file) ? img.toJPEG(92) : img.toPNG());
  C.data.recent = [file].concat(C.data.recent.filter(x => x !== file)).slice(0, 20); C.save();
  return file;
}
let pending = null;
function editor(img) {
  if (img) pending = img;
  if (E && !E.isDestroyed()) { E.webContents.send('image'); E.show(); E.focus(); return; }
  const a = screen.getDisplayNearestPoint(screen.getCursorScreenPoint()).workArea;
  E = new BrowserWindow({ width: Math.min(1100, a.width - 80), height: Math.min(760, a.height - 60), minWidth: 640, minHeight: 460, title: '착캡처', backgroundColor: '#EEF1F6', autoHideMenuBar: true, show: false, icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: PRE, contextIsolation: true, nodeIntegration: false, spellcheck: false } });
  E.setMenu(null); C.guardWindow(E); E.loadFile('editor.html');
  E.once('ready-to-show', () => { E.show(); E.focus(); });
  E.on('close', (e) => { if (!C.quitting) { e.preventDefault(); E.hide(); } });
}
function settings() {
  if (SW && !SW.isDestroyed()) { SW.show(); SW.focus(); return; }
  SW = new BrowserWindow({ width: 400, height: 620, minWidth: 350, minHeight: 460, title: '착캡처 — 설정', backgroundColor: '#F7F9FC', autoHideMenuBar: true, show: false, icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: PRE, contextIsolation: true, nodeIntegration: false, spellcheck: false } });
  SW.setMenu(null); C.guardWindow(SW); SW.loadFile('settings.html'); SW.once('ready-to-show', () => SW.show()); SW.on('closed', () => { SW = null; });
}
// 오버레이: 이 화면의 캡처 이미지(data URL) 주기, 영역 확정, 취소
C.handle('ovReady', (e) => { const w = BrowserWindow.fromWebContents(e.sender); if (w && !w.isDestroyed()) { w.show(); if (w.capId === screen.getDisplayNearestPoint(screen.getCursorScreenPoint()).id) w.focus(); } });
C.handle('overlayImage', (e, id) => { const c = (shot || []).find(x => String(x.d.id) === String(id)); return c ? { url: 'data:image/jpeg;base64,' + c.img.toJPEG(90).toString('base64'), w: c.img.getSize().width, h: c.img.getSize().height, cw: c.d.bounds.width, ch: c.d.bounds.height } : null; });
C.handle('region', (e, id, r) => {
  const c = (shot || []).find(x => String(x.d.id) === String(id)); if (!c) return;
  const sz = c.img.getSize(), k = sz.width / c.d.bounds.width;
  const rect = { x: Math.max(0, Math.round(r.x * k)), y: Math.max(0, Math.round(r.y * k)), width: Math.round(r.w * k), height: Math.round(r.h * k) };
  rect.width = Math.max(1, Math.min(rect.width, sz.width - rect.x)); rect.height = Math.max(1, Math.min(rect.height, sz.height - rect.y));
  done(c.img.crop(rect));
});
C.handle('cancel', () => { closeOverlays(); shot = null; if (edWasOpen && E && !E.isDestroyed()) E.show(); });
// 편집기
C.handle('editorImage', () => pending ? { url: pending.toDataURL(), w: pending.getSize().width, h: pending.getSize().height } : null);
function fromData(url) { const img = nativeImage.createFromDataURL(String(url)); if (img.isEmpty()) throw new Error('empty'); return img; }
C.handle('copy', (e, url) => { clipboard.writeImage(fromData(url)); return true; });
C.handle('save', (e, url) => { const f = write(fromData(url)); return f; });
C.handle('saveAs', async (e, url) => {
  const S = C.data.settings, r = await dialog.showSaveDialog(BrowserWindow.fromWebContents(e.sender), { title: '다른 이름으로 저장', defaultPath: path.join(saveDir(), '착캡처-' + stamp() + '.' + (S.format === 'jpg' ? 'jpg' : 'png')), filters: [{ name: 'PNG 그림', extensions: ['png'] }, { name: 'JPG 그림', extensions: ['jpg', 'jpeg'] }] });
  if (r.canceled || !r.filePath) return null; return write(fromData(url), r.filePath);
});
C.handle('openDir', () => shell.openPath(saveDir()));
C.handle('showFile', (e, f) => { if (C.data.recent.includes(f)) shell.showItemInFolder(f); });
C.handle('capture', (e, mode) => startCapture(mode === 'full' ? 'full' : 'region'));
C.handle('settings', () => settings());
C.handle('get', () => ({ settings: C.data.settings, dir: saveDir(), recent: C.data.recent.filter(f => { try { return fs.existsSync(f); } catch (e) { return false; } }) }));
C.handle('pickDir', async (e) => { const r = await dialog.showOpenDialog(BrowserWindow.fromWebContents(e.sender), { title: '저장 폴더 고르기', properties: ['openDirectory', 'createDirectory'] }); if (r.canceled || !r.filePaths[0]) return null; C.data.settings.dir = r.filePaths[0]; C.save(); return saveDir(); });
C.handle('set', (e, p) => {
  const s = C.data.settings; p = p || {};
  const HK = ['CommandOrControl+Alt+S', 'CommandOrControl+Shift+S', 'CommandOrControl+Shift+A', 'PrintScreen', 'Alt+PrintScreen', ''];
  if ('hotkey' in p && HK.includes(p.hotkey)) s.hotkey = p.hotkey;
  if ('hotkeyFull' in p && ['CommandOrControl+Alt+F', 'CommandOrControl+Shift+F', 'CommandOrControl+PrintScreen', ''].includes(p.hotkeyFull)) s.hotkeyFull = p.hotkeyFull;
  if ('after' in p && ['editor', 'copy', 'save'].includes(p.after)) s.after = p.after;
  if ('format' in p && ['png', 'jpg'].includes(p.format)) s.format = p.format;
  if ('delay' in p && [0, 3, 5, 10].includes(+p.delay)) s.delay = +p.delay;
  if ('autoCopy' in p) s.autoCopy = !!p.autoCopy;
  if ('resetDir' in p) s.dir = '';
  if ('startup' in p) C.setStartup(p.startup);
  C.save(); const ok = hotkeys(); return { settings: s, dir: saveDir(), hotkeyOk: ok };
});
function hotkeys() {
  globalShortcut.unregisterAll(); let ok = true; const s = C.data.settings;
  try { if (s.hotkey) ok = globalShortcut.register(s.hotkey, () => startCapture('region')) && ok; } catch (e) { ok = false; }
  try { if (s.hotkeyFull) ok = globalShortcut.register(s.hotkeyFull, () => startCapture('full')) && ok; } catch (e) { ok = false; }
  return ok;
}
function keyName(k) { return (k || '없음').replace('CommandOrControl', 'Ctrl').replace('PrintScreen', 'PrtSc'); }
C.start((st) => {
  C.makeTray(() => [
    { label: '영역 캡처   ' + keyName(C.data.settings.hotkey), click: () => startCapture('region') },
    { label: '전체 화면 캡처   ' + keyName(C.data.settings.hotkeyFull), click: () => startCapture('full') },
    { label: '3초 뒤 영역 캡처', click: () => startCapture('region', 3) },
    { label: '표시 창 열기', click: () => { if (E && !E.isDestroyed()) { E.show(); E.focus(); } else editor(null); } },
    { label: '저장 폴더 열기', click: () => shell.openPath(saveDir()) },
    { label: '설정 열기', click: settings }
  ], () => startCapture('region'));
  const ok = hotkeys();
  if (st === 'new' && !process.argv.includes('--hidden-start')) settings();
  if (!ok) setTimeout(() => C.balloon('착캡처', '캡처 단축키가 다른 프로그램과 겹쳐요. 눌러서 다른 단축키를 골라 주세요.', settings), 3000);
  C.startUpdates(() => { });
});
app.on('second-instance', () => settings());
app.on('will-quit', () => globalShortcut.unregisterAll());
