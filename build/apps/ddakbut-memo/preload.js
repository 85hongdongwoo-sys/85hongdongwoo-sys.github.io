const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('memo', {
  get: (id) => ipcRenderer.invoke('get', id),
  all: () => ipcRenderer.invoke('all'),
  update: (id, p) => ipcRenderer.invoke('update', id, p),
  create: () => ipcRenderer.invoke('create'),
  hide: (id) => ipcRenderer.invoke('hide', id),
  show: (id) => ipcRenderer.invoke('show', id),
  trash: (id) => ipcRenderer.invoke('trash', id),
  restore: (id) => ipcRenderer.invoke('restore', id),
  purge: (id) => ipcRenderer.invoke('purge', id),
  emptyTrash: () => ipcRenderer.invoke('emptyTrash'),
  showAll: (v) => ipcRenderer.invoke('showAll', v),
  openList: () => ipcRenderer.invoke('openList'),
  setting: (k, v) => ipcRenderer.invoke('setting', k, v),
  backup: () => ipcRenderer.invoke('backup'),
  restoreBackup: () => ipcRenderer.invoke('restoreBackup'),
  openSite: (u) => ipcRenderer.invoke('openSite', u),
  onChanged: (cb) => ipcRenderer.on('changed', () => cb())
});
