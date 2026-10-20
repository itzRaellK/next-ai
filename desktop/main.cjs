const { app, BrowserWindow, ipcMain, clipboard } = require('electron');
const path = require('node:path');
const fs = require('node:fs');
const { JobRunner } = require('./lib/job-runner.cjs');
const { readWorkspace } = require('./lib/workspace.cjs');

const root = path.resolve(__dirname, '..');
const smoke = process.argv.includes('--smoke-test');
app.setPath('userData', path.join(__dirname, '.local', 'profile'));
app.setPath('crashDumps', path.join(__dirname, '.local', 'crash-dumps'));
let window;
const runner = new JobRunner({
  root,
  executable: path.join(root, '.venv', 'Scripts', 'python.exe'),
  tasks: {
    'validate-training': { title: 'Validar aprendizado na GPU', args: ['-u', '-X', 'utf8', path.join(root, 'scripts', 'validate_training.py')] },
    'prepare-data': { title: 'Preparar dados do escritório', args: ['-u', '-X', 'utf8', path.join(root, 'scripts', 'prepare_office_data.py')] },
    'test-data': { title: 'Verificar consistência dos dados', args: ['-u', '-X', 'utf8', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_prepare_office_data.py', '-v'] },
    'inspect-tokens': { title: 'Texto em números', args: ['-u', '-X', 'utf8', '-m', 'scripts.inspect_tokens'] },
  },
});

if (!smoke && !app.requestSingleInstanceLock()) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (window?.isMinimized()) window.restore();
    window?.show();
    window?.focus();
  });
  const trusted = event => {
    if (!window || event.sender !== window.webContents || event.senderFrame !== window.webContents.mainFrame) {
      throw new Error('Origem da solicitação inválida.');
    }
  };
  ipcMain.handle('lab:workspace', event => { trusted(event); return readWorkspace(root); });
  ipcMain.handle('lab:jobs', event => { trusted(event); return runner.snapshot(); });
  ipcMain.handle('window:state', event => { trusted(event); return { maximized: window.isMaximized() }; });
  ipcMain.handle('window:action', (event, action) => {
    trusted(event);
    if (action === 'minimize') window.minimize();
    else if (action === 'toggle-maximize') {
      if (window.isMaximized()) window.unmaximize();
      else window.maximize();
    } else if (action === 'close') setTimeout(() => window?.close(), 0);
    else throw new Error('Controle de janela inválido.');
    return { maximized: window.isMaximized() };
  });
  ipcMain.handle('lab:start', (event, taskId) => { trusted(event); return runner.start(taskId); });
  ipcMain.handle('lab:cancel', (event, jobId) => { trusted(event); return runner.cancel(jobId); });
  ipcMain.handle('lab:copy', (event, jobId) => {
    trusted(event);
    const job = runner.snapshot().find(item => item.id === jobId);
    if (!job) return false;
    clipboard.writeText(job.logs.map(entry => entry.text).join('\n'));
    return true;
  });
  runner.on('event', event => {
    if (window && !window.isDestroyed()) window.webContents.send('lab:event', event);
  });

  app.whenReady().then(async () => {
    window = new BrowserWindow({
      width: 1280, height: 860, minWidth: 880, minHeight: 660,
      show: false, title: 'NEXT — Cubo', backgroundColor: '#0d0c11',
      autoHideMenuBar: true, frame: false,
      webPreferences: {
        preload: path.join(__dirname, 'preload.cjs'),
        contextIsolation: true, nodeIntegration: false, sandbox: true,
        backgroundThrottling: !smoke,
      },
    });
    const reportWindowState = () => {
      if (window && !window.isDestroyed()) window.webContents.send('window:state-changed', { maximized: window.isMaximized() });
    };
    window.on('maximize', reportWindowState);
    window.on('unmaximize', reportWindowState);
    window.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
    window.webContents.on('will-navigate', event => event.preventDefault());
    window.on('closed', () => { window = null; });
    await window.loadFile(path.join(__dirname, 'index.html'));
    if (!smoke) window.show();
    else {
      // Uma janela visível permite verificar a linha do tempo real das animações.
      window.show();
      try {
        for (let attempt = 0; attempt < 100; attempt++) {
          if (await window.webContents.executeJavaScript('window.__NEXT_AI_READY__ === true')) break;
          await new Promise(resolve => setTimeout(resolve, 100));
        }
        const state = await window.webContents.executeJavaScript(`({
          ready: window.__NEXT_AI_READY__ === true,
          actions: document.querySelectorAll('[data-action]').length,
          api: typeof window.nextAi?.start === 'function',
          people: document.querySelector('#people-count').textContent,
          error: document.querySelector('#toast').textContent
        })`);
        if (!state.ready || state.actions !== 4 || !state.api) throw new Error(JSON.stringify(state));
        const artifacts = path.join(__dirname, 'artifacts');
        fs.mkdirSync(artifacts, { recursive: true });
        const cube = await window.webContents.executeJavaScript(`({
          faces: document.querySelectorAll('.cube-face').length,
          depth: getComputedStyle(document.querySelector('#cube-turn')).transformStyle,
          state: document.querySelector('#cube-stage').dataset.state,
          hasMessage: document.querySelector('#speech-text').textContent.length > 0
        })`);
        if (cube.faces !== 6 || cube.depth !== 'preserve-3d' || cube.state !== 'idle' || !cube.hasMessage) {
          throw new Error(JSON.stringify(cube));
        }
        for (let attempt = 0; attempt < 100; attempt++) {
          if (await window.webContents.executeJavaScript('document.timeline.currentTime > 0')) break;
          await new Promise(resolve => setTimeout(resolve, 100));
        }
        const firstRotation = await window.webContents.executeJavaScript(`getComputedStyle(document.querySelector('#cube-turn')).transform`);
        await new Promise(resolve => setTimeout(resolve, 160));
        const rotation = await window.webContents.executeJavaScript(`({
          transform: getComputedStyle(document.querySelector('#cube-turn')).transform,
          reduced: matchMedia('(prefers-reduced-motion: reduce)').matches
        })`);
        if (!rotation.reduced && rotation.transform === firstRotation) {
          const diagnostic = await window.webContents.executeJavaScript(`({
            hidden: document.hidden, paused: document.body.classList.contains('is-hidden'), timeline: document.timeline.currentTime,
            animations: document.querySelector('#cube-turn').getAnimations().map(a => ({ time: a.currentTime, state: a.playState, start: a.startTime }))
          })`);
          throw new Error('O cubo não está girando: ' + JSON.stringify(diagnostic));
        }
        await new Promise(resolve => setTimeout(resolve, 300));
        const screenshot = await window.webContents.capturePage();
        fs.writeFileSync(path.join(artifacts, 'desktop-smoke.png'), screenshot.toPNG());
        await window.webContents.executeJavaScript(`document.querySelector('#example-question').click()`);
        const speech = await window.webContents.executeJavaScript(`({
          state: document.querySelector('#cube-stage').dataset.state,
          source: document.querySelector('#speech-source').textContent,
          text: document.querySelector('#speech-text').textContent,
          question: document.querySelector('#speech-question').textContent
        })`);
        if (speech.state !== 'speaking' || speech.source !== 'EXEMPLO DA BASE' || !speech.text || !speech.question) {
          throw new Error(JSON.stringify(speech));
        }
        await new Promise(resolve => setTimeout(resolve, 300));
        fs.writeFileSync(path.join(artifacts, 'cube-speaking.png'), (await window.webContents.capturePage()).toPNG());
        await window.webContents.executeJavaScript(`
          window.__CUBE_STATES__ = [];
          new MutationObserver(() => window.__CUBE_STATES__.push(document.querySelector('#cube-stage').dataset.state))
            .observe(document.querySelector('#cube-stage'), { attributes: true, attributeFilter: ['data-state'] });
          document.querySelector('#open-lab').click();
        `);
        // O modo de verificação executa apenas testes de dados, sem iniciar aprendizado na GPU.
        await window.webContents.executeJavaScript(`document.querySelector('[data-action="test-data"]').click()`);
        let execution;
        for (let attempt = 0; attempt < 150; attempt++) {
          execution = await window.webContents.executeJavaScript(`({
            status: document.querySelector('#job-status').textContent,
            output: document.querySelector('#log-lines').textContent,
            jobs: document.querySelector('#nav-jobs').textContent,
            enabled: !document.querySelector('[data-action="test-data"]').disabled
          })`);
          if (['Concluída', 'Falhou'].includes(execution.status) && execution.enabled) break;
          await new Promise(resolve => setTimeout(resolve, 100));
        }
        if (execution.status !== 'Concluída' || !execution.output.includes('Ran 7 tests') || execution.jobs !== '1') {
          throw new Error(JSON.stringify(execution));
        }
        const activity = await window.webContents.executeJavaScript(`({
          states: window.__CUBE_STATES__,
          state: document.querySelector('#cube-stage').dataset.state,
          message: document.querySelector('#speech-text').textContent
        })`);
        if (!activity.states.includes('working') || activity.state !== 'succeeded' || !activity.message.includes('sucesso')) {
          throw new Error(JSON.stringify(activity));
        }
        await new Promise(resolve => setTimeout(resolve, 200));
        fs.writeFileSync(path.join(artifacts, 'desktop-results.png'), (await window.webContents.capturePage()).toPNG());
        await window.webContents.executeJavaScript(`document.querySelector('[data-view="data"]').click()`);
        const data = await window.webContents.executeJavaScript(`({
          rows: document.querySelectorAll('#people-table tbody tr').length,
          previews: document.querySelectorAll('.preview-card').length,
          visible: !document.querySelector('#view-data').hidden
        })`);
        if (!data.visible || data.rows < 1 || data.previews < 1) throw new Error(JSON.stringify(data));
        await new Promise(resolve => setTimeout(resolve, 200));
        fs.writeFileSync(path.join(artifacts, 'desktop-data.png'), (await window.webContents.capturePage()).toPNG());
        await window.webContents.executeJavaScript(`
          document.querySelector('[data-view="overview"]').click();
          document.querySelector('[data-action="inspect-tokens"]').click();
        `);
        let tokens;
        for (let attempt = 0; attempt < 100; attempt++) {
          tokens = await window.webContents.executeJavaScript(`({
            status: document.querySelector('#job-status').textContent,
            visible: !document.querySelector('#tokenizer-result').hidden,
            text: document.querySelector('#tokenizer-text').textContent,
            decoded: document.querySelector('#tokenizer-decoded').textContent,
            ids: [...document.querySelectorAll('.token-chip')].map(node => node.textContent),
            output: document.querySelector('#log-lines').textContent
          })`);
          if (['Concluída', 'Falhou'].includes(tokens.status) && tokens.visible) break;
          await new Promise(resolve => setTimeout(resolve, 100));
        }
        if (tokens.status !== 'Concluída' || tokens.text !== 'Ana' || tokens.decoded !== 'Ana'
          || tokens.ids.join(',') !== '68,113,100' || !tokens.output.includes('264 textos de treino')) {
          throw new Error(JSON.stringify(tokens));
        }
        await new Promise(resolve => setTimeout(resolve, 400));
        fs.writeFileSync(path.join(artifacts, 'tokenizer-result.png'), (await window.webContents.capturePage()).toPNG());
        // Os controles continuam disponíveis mesmo quando o laboratório está aberto.
        const titlebar = await window.webContents.executeJavaScript(`(() => {
          const button = document.querySelector('#window-maximize');
          const bounds = button.getBoundingClientRect();
          return {
            count: document.querySelectorAll('.window-controls button').length,
            drag: getComputedStyle(document.querySelector('#window-titlebar')).getPropertyValue('app-region'),
            buttonDrag: getComputedStyle(button).getPropertyValue('app-region'),
            reachable: document.elementFromPoint(bounds.x + bounds.width / 2, bounds.y + bounds.height / 2)?.closest('button')?.id === button.id,
            inert: Boolean(button.closest('[inert]'))
          };
        })()`);
        if (titlebar.count !== 3 || titlebar.drag !== 'drag' || titlebar.buttonDrag !== 'no-drag' || !titlebar.reachable || titlebar.inert) {
          throw new Error(JSON.stringify(titlebar));
        }
        const waitForWindow = async condition => {
          for (let attempt = 0; attempt < 100; attempt++) {
            if (condition()) return;
            await new Promise(resolve => setTimeout(resolve, 20));
          }
          throw new Error('O controle não alterou o estado da janela.');
        };
        await window.webContents.executeJavaScript(`document.querySelector('#window-maximize').click()`);
        await waitForWindow(() => window.isMaximized());
        await new Promise(resolve => setTimeout(resolve, 100));
        const maximizeLabel = await window.webContents.executeJavaScript(`document.querySelector('#window-maximize').getAttribute('aria-label')`);
        if (maximizeLabel !== 'Restaurar') throw new Error(maximizeLabel);
        await window.webContents.executeJavaScript(`document.querySelector('#window-maximize').click()`);
        await waitForWindow(() => !window.isMaximized());
        await window.webContents.executeJavaScript(`document.querySelector('#window-minimize').click()`);
        await waitForWindow(() => window.isMinimized());
        window.restore();
        window.show();
        await waitForWindow(() => !window.isMinimized());
        await window.webContents.executeJavaScript(`
          document.querySelector('#close-lab').click();
          document.querySelector('#question-input').value = 'pergunta sem exemplo cadastrado';
          document.querySelector('#question-form').requestSubmit();
        `);
        const missing = await window.webContents.executeJavaScript(`document.querySelector('#speech-text').textContent`);
        if (!missing.includes('ainda não está entre os exemplos')) throw new Error(missing);
        // A preferência de acessibilidade é verificada no próprio Chromium.
        window.webContents.debugger.attach('1.3');
        await window.webContents.debugger.sendCommand('Emulation.setEmulatedMedia', {
          features: [{ name: 'prefers-reduced-motion', value: 'reduce' }],
        });
        const reduced = await window.webContents.executeJavaScript(`({
          preference: matchMedia('(prefers-reduced-motion: reduce)').matches,
          cube: getComputedStyle(document.querySelector('#cube-turn')).animationName,
          float: getComputedStyle(document.querySelector('.levitation')).animationName
        })`);
        if (!reduced.preference || reduced.cube !== 'none' || reduced.float !== 'none') throw new Error(JSON.stringify(reduced));
        window.webContents.debugger.detach();
        console.log(JSON.stringify({ smoke: 'ok', ...state, cube, speech: speech.source,
          activity: [...new Set(activity.states)], execution: execution.status, data,
          tokenizer: { text: tokens.text, ids: tokens.ids, decoded: tokens.decoded }, reducedMotion: 'ok', titlebar }));
        const closing = setTimeout(() => { console.error('O botão de fechar não encerrou a janela.'); app.exit(1); }, 2000);
        window.once('closed', () => { clearTimeout(closing); console.log('Controles de janela: minimizar, maximizar, restaurar e fechar OK'); });
        await window.webContents.executeJavaScript(`document.querySelector('#window-close').click()`);
      } catch (error) {
        console.error(error);
        app.exit(1);
      }
    }
  }).catch(error => { console.error(error); app.exit(1); });
  app.on('window-all-closed', () => app.quit());
  app.on('before-quit', () => {
    if (runner.active) runner.cancel(runner.active.id);
  });
}
