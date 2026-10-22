// Cubo ao vivo (plano 05): a janela só observa as execuções; nunca inicia treinos.
const { app, BrowserWindow, ipcMain } = require('electron');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { LiveWatcher } = require('./lib/live-watcher.cjs');
const { percent } = require('./lib/live-state.cjs');

const root = path.resolve(__dirname, '..');
const smoke = process.argv.includes('--smoke-test');
app.setPath('userData', path.join(__dirname, '.local', 'profile'));
app.setPath('crashDumps', path.join(__dirname, '.local', 'crash-dumps'));

// No teste de fumaça, uma pasta temporária com uma execução simulada.
const liveDirectory = smoke
  ? fs.mkdtempSync(path.join(os.tmpdir(), 'next-cubo-'))
  : process.env.NEXT_AI_LIVE_DIR || path.join(root, 'experiments', 'live');
const watcher = new LiveWatcher({ directory: liveDirectory });
let window;

const snapshot = () => ({ runs: watcher.runs.map(run => ({ ...run, percent: percent(run) })) });

if (!smoke && !app.requestSingleInstanceLock()) {
  app.quit();
} else {
  // Uma nova execução abre o app de novo: a instância existente só vem para frente.
  app.on('second-instance', () => {
    watcher.poll();
    if (window?.isMinimized()) window.restore();
    window?.show();
    window?.focus();
  });
  const trusted = event => {
    if (!window || event.sender !== window.webContents || event.senderFrame !== window.webContents.mainFrame) {
      throw new Error('Origem da solicitação inválida.');
    }
  };
  ipcMain.handle('live:state', event => { trusted(event); return snapshot(); });
  // Interrompe só uma execução que o app está mostrando e que ainda roda.
  ipcMain.handle('live:interrupt', (event, file) => {
    trusted(event);
    const target = watcher.runs.find(state => state.run?.file === file);
    if (!target || target.status !== 'running' || !target.run?.pid) return false;
    const { run } = target;
    try {
      process.kill(run.pid);
      return true;
    } catch {
      return false;
    }
  });
  ipcMain.handle('window:action', (event, action) => {
    trusted(event);
    if (action === 'minimize') window.minimize();
    else if (action === 'toggle-maximize') window.isMaximized() ? window.unmaximize() : window.maximize();
    else if (action === 'close') setTimeout(() => window?.close(), 0);
    else throw new Error('Controle de janela inválido.');
    return true;
  });
  watcher.on('state', () => {
    if (window && !window.isDestroyed()) window.webContents.send('live:state', snapshot());
  });

  app.whenReady().then(async () => {
    window = new BrowserWindow({
      width: 1120, height: 760, minWidth: 560, minHeight: 520,
      show: false, title: 'NEXT', backgroundColor: '#0d0c11',
      autoHideMenuBar: true, frame: false,
      webPreferences: {
        preload: path.join(__dirname, 'preload.cjs'),
        contextIsolation: true, nodeIntegration: false, sandbox: true,
      },
    });
    window.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
    window.webContents.on('will-navigate', event => event.preventDefault());
    window.on('closed', () => { window = null; });
    await window.loadFile(path.join(__dirname, 'index.html'));
    window.show();
    watcher.start();
    if (smoke) {
      try {
        await require('./smoke.cjs')(window, liveDirectory, path.join(__dirname, 'artifacts'));
        console.log('Teste de fumaça do cubo: OK');
      } catch (error) {
        console.error(error.stack || error.message);
        process.exitCode = 1;
      } finally {
        watcher.stop();
        fs.rmSync(liveDirectory, { recursive: true, force: true });
        app.quit();
      }
    }
  });
  app.on('window-all-closed', () => { watcher.stop(); app.quit(); });
}
