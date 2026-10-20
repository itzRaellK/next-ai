const { contextBridge, ipcRenderer } = require('electron');

// Só o necessário para observar: estado da execução, interromper e controles da janela.
contextBridge.exposeInMainWorld('nextAi', {
  liveState: () => ipcRenderer.invoke('live:state'),
  interrupt: () => ipcRenderer.invoke('live:interrupt'),
  windowAction: action => ipcRenderer.invoke('window:action', action),
  onLiveState: callback => {
    const listener = (_event, payload) => callback(payload);
    ipcRenderer.on('live:state', listener);
    return () => ipcRenderer.removeListener('live:state', listener);
  },
});
