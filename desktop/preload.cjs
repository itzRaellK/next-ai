const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('nextAi', {
  workspace: () => ipcRenderer.invoke('lab:workspace'),
  jobs: () => ipcRenderer.invoke('lab:jobs'),
  start: taskId => ipcRenderer.invoke('lab:start', taskId),
  cancel: jobId => ipcRenderer.invoke('lab:cancel', jobId),
  copyOutput: jobId => ipcRenderer.invoke('lab:copy', jobId),
  windowState: () => ipcRenderer.invoke('window:state'),
  windowAction: action => ipcRenderer.invoke('window:action', action),
  onWindowState: callback => {
    const listener = (_event, payload) => callback(payload);
    ipcRenderer.on('window:state-changed', listener);
    return () => ipcRenderer.removeListener('window:state-changed', listener);
  },
  onEvent: callback => {
    const listener = (_event, payload) => callback(payload);
    ipcRenderer.on('lab:event', listener);
    return () => ipcRenderer.removeListener('lab:event', listener);
  },
});
