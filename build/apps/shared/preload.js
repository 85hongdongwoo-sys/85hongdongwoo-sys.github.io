const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('api', {
  call: (ch, ...a) => ipcRenderer.invoke(ch, ...a),
  on: (ch, cb) => { const f = (e, ...a) => cb(...a); ipcRenderer.on(ch, f); return () => ipcRenderer.removeListener(ch, f); }
});
