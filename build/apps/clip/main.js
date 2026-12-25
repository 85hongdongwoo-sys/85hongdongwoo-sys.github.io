// 복사함 — 복사한 글을 모아 두고 단축키(Ctrl+Shift+V)로 다시 꺼내 쓰는 클립보드 기록 (홍라이프 도구)
const { app, BrowserWindow, screen, clipboard, globalShortcut } = require('electron');
const path = require('path'), fs = require('fs'), { execFile } = require('child_process');
const core = require('./core');
const DEF_SET = { startup: false, max: 100, persist: true, privacy: true, autoPaste: true, hotkey: 'CommandOrControl+Alt+V', minLen: 1 };
const C = core({ name: '복사함', appId: 'kr.co.honglife.boksaham', slug: 'clip-history', page: '/text/clipboard-history.html', dir: __dirname,
  tools: [['글자 수 세기', '/text/char-count.html'], ['딱붙메모 (바탕화면 메모)', '/life/sticky-memo.html'], ['온라인 메모장', '/life/online-notepad.html'], ['PDF 합치기', '/pdf/merge.html'], ['사진 용량 줄이기', '/image/compress.html'], ['QR코드 만들기', '/qr/qr-code.html']],
  defaults: { settings: DEF_SET, items: [] } });
let P = null, last = '', pausedUntil = 0, memOnly = [];
const PRE = path.join(__dirname, 'preload.js');
const RX_PRIV = [/\b\d{6}-?[1-8]\d{6}\b/, /\b(?:\d{4}[- ]?){3}\d{4}\b/]; // 주민등록번호·카드번호처럼 보이면 기록 안 함
function uid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 6); }
function items() { return C.data.settings.persist ? C.data.items : memOnly; }
function trim(list) { const max = C.data.settings.max; const pinned = list.filter(i => i.pin), rest = list.filter(i => !i.pin); return pinned.concat(rest.slice(0, Math.max(0, max - pinned.length))); }
function add(text) {
  const S = C.data.settings; if (!text || text.length < S.minLen || text.length > 20000) return;
  if (S.privacy && RX_PRIV.some(r => r.test(text))) return;
  let L = items(); const old = L.find(i => i.text === text);
  L = L.filter(i => i.text !== text);
  L.unshift({ id: old ? old.id : uid(), text, at: Date.now(), pin: old ? !!old.pin : false, n: (old ? old.n || 1 : 0) + 1 });
  L = trim(L);
  if (S.persist) { C.data.items = L; C.save(); } else memOnly = L;
  send();
}
function send() { if (P && !P.isDestroyed()) P.webContents.send('changed'); if (C.refreshTray) C.refreshTray(); }
function poll() {
  let t = ''; try { t = clipboard.readText(); } catch (e) { return; }
  if (t === last) return; last = t;
  if (Date.now() < pausedUntil || !t.trim()) return;
  // 비밀번호 관리자가 '기록하지 마세요' 표시를 붙여 복사한 글은 건너뛰어요
  try { const f = clipboard.availableFormats(); if (f.some(x => /ExcludeClipboardContentFromMonitorProcessing|Clipboard Viewer Ignore/i.test(x))) return; if (f.some(x => /CanIncludeInClipboardHistory/i.test(x))) { const b = clipboard.readBuffer('CanIncludeInClipboardHistory'); if (b && b.length >= 4 && b.readUInt32LE(0) === 0) return; } } catch (e) { }
  add(t);
}
let openedBy = 'corner';
function popup(mode) {
  openedBy = mode;
  if (!P || P.isDestroyed()) {
    P = new BrowserWindow({ width: 380, height: 480, minWidth: 320, minHeight: 360, frame: false, resizable: true, maximizable: false, minimizable: false, fullscreenable: false, skipTaskbar: true, show: false, alwaysOnTop: true,
      backgroundColor: '#F7F9FC', title: '복사함', icon: path.join(__dirname, 'icon.png'),
      webPreferences: { preload: PRE, contextIsolation: true, nodeIntegration: false, spellcheck: false } });
    C.guardWindow(P); P.loadFile('popup.html');
    P.on('blur', () => { if (P.pinned) return; if (!P.webContents.isDevToolsOpened()) P.hide(); });
    P.on('close', (e) => { if (!C.quitting) { e.preventDefault(); P.hide(); } });
  }
  // 마우스 가까이(단축키) 또는 화면 오른쪽 아래(트레이)
  const b = P.getBounds(), cur = screen.getCursorScreenPoint(), a = screen.getDisplayNearestPoint(cur).workArea;
  let x, y;
  if (mode === 'cursor') { x = cur.x + 12; y = cur.y + 12; } else { x = a.x + a.width - b.width - 12; y = a.y + a.height - b.height - 12; }
  x = Math.max(a.x, Math.min(x, a.x + a.width - b.width)); y = Math.max(a.y, Math.min(y, a.y + a.height - b.height));
  P.setPosition(Math.round(x), Math.round(y));
  const show = () => { P.show(); P.focus(); P.webContents.send('opened'); };
  if (P.webContents.isLoading()) P.webContents.once('did-finish-load', show); else show();
}
// 고른 글을 클립보드에 넣고, 창을 닫은 뒤 원래 창에 Ctrl+V 를 보내요 (윈도우 기본 스크립트 기능 사용)
let vbs = null;
function pasteKeys() {
  if (process.platform !== 'win32') return false;
  try {
    if (!vbs) { vbs = path.join(app.getPath('userData'), 'paste.vbs'); fs.writeFileSync(vbs, 'CreateObject("WScript.Shell").SendKeys "^v"\r\n'); }
    execFile('wscript.exe', ['//B', '//Nologo', vbs], { windowsHide: true }, (err) => { if (err) C.balloon('복사했어요', '자동 붙여 넣기가 막혀 있어요. Ctrl+V로 붙여 넣어 주세요.'); });
    return true;
  } catch (e) { return false; }
}
C.handle('get', () => ({ items: items(), settings: C.data.settings, paused: Math.max(0, pausedUntil - Date.now()) }));
C.handle('pick', (e, id, paste) => {
  const it = items().find(i => i.id === id); if (!it) return { ok: false };
  last = it.text; clipboard.writeText(it.text);
  it.n = (it.n || 1) + 1; C.save();
  if (P) P.hide();
  let pasted = false;
  if (paste && C.data.settings.autoPaste && openedBy === 'cursor') { setTimeout(pasteKeys, 150); pasted = process.platform === 'win32'; }
  return { ok: true, pasted };
});
C.handle('pin', (e, id) => { const it = items().find(i => i.id === id); if (it) { it.pin = !it.pin; C.save(); send(); } });
C.handle('del', (e, id) => { const L = items().filter(i => i.id !== id); if (C.data.settings.persist) C.data.items = L; else memOnly = L; C.save(); send(); });
C.handle('edit', (e, id, text) => { const it = items().find(i => i.id === id); if (it && typeof text === 'string' && text.trim()) { it.text = text.slice(0, 100000); C.save(); send(); } });
C.handle('clear', () => { const keep = items().filter(i => i.pin); if (C.data.settings.persist) C.data.items = keep; else memOnly = keep; C.save(); send(); return keep.length; });
C.handle('pause', (e, min) => { pausedUntil = min > 0 ? Date.now() + min * 60000 : 0; send(); });
C.handle('stay', (e, v) => { if (P) P.pinned = !!v; });
C.handle('hide', () => { if (P) P.hide(); });
C.handle('set', (e, p) => {
  const s = C.data.settings; p = p || {};
  for (const k of ['privacy', 'autoPaste']) if (k in p) s[k] = !!p[k];
  if ('persist' in p) { s.persist = !!p.persist; if (s.persist) { C.data.items = trim(memOnly.concat(C.data.items)); memOnly = []; } else { memOnly = C.data.items; C.data.items = []; } }
  if ('max' in p && [30, 50, 100, 200, 500].includes(+p.max)) { s.max = +p.max; if (s.persist) C.data.items = trim(C.data.items); else memOnly = trim(memOnly); }
  if ('hotkey' in p && ['CommandOrControl+Shift+V', 'CommandOrControl+Alt+V', 'CommandOrControl+Shift+Space', 'Alt+V'].includes(p.hotkey)) { s.hotkey = p.hotkey; }
  if ('startup' in p) C.setStartup(p.startup);
  C.save(); const ok = hotkey(); send(); return { settings: s, hotkeyOk: ok };
});
function hotkey() { globalShortcut.unregisterAll(); try { return globalShortcut.register(C.data.settings.hotkey, () => { if (P && P.isVisible()) P.hide(); else popup('cursor'); }); } catch (e) { return false; } }
C.start((st) => {
  try { last = clipboard.readText(); } catch (e) { }
  C.makeTray(() => [
    { label: '복사함 열기', click: () => popup('corner') },
    { label: Date.now() < pausedUntil ? '▶ 다시 기록하기' : '⏸ 10분 동안 기록 멈추기', click: () => { pausedUntil = Date.now() < pausedUntil ? 0 : Date.now() + 600000; send(); } },
    { label: '기록 지우기 (고정한 것 빼고)', click: () => { const keep = items().filter(i => i.pin); if (C.data.settings.persist) C.data.items = keep; else memOnly = keep; C.save(); send(); } }
  ], () => popup('corner'));
  const ok = hotkey();
  setInterval(poll, 600);
  if (st === 'new' && !process.argv.includes('--hidden-start')) popup('corner');
  if (!ok) setTimeout(() => C.balloon('복사함', '단축키가 다른 프로그램과 겹쳐요. 눌러서 다른 단축키를 골라 주세요.', () => popup('corner')), 3000);
  C.startUpdates(send);
});
app.on('second-instance', () => popup('corner'));
app.on('will-quit', () => globalShortcut.unregisterAll());
