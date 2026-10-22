// Teste de fumaça: simula uma execução e confere que o cubo e o painel a acompanham.
const fs = require('node:fs');
const path = require('node:path');

const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

async function until(window, expression, timeoutMs = 10000) {
  const started = Date.now();
  while (Date.now() - started < timeoutMs) {
    const value = await window.webContents.executeJavaScript(expression).catch(() => null);
    if (value) return value;
    await wait(100);
  }
  throw new Error(`Tempo esgotado esperando: ${expression}`);
}

const snapshot = window => window.webContents.executeJavaScript('window.__CUBE__.snapshot()');

module.exports = async function smoke(window, directory, artifacts) {
  await until(window, 'window.__CUBE__?.ready === true');
  const idle = await snapshot(window);
  if (idle.status !== 'idle' || !idle.panelText.includes('AGUARDANDO')) throw new Error(`Esperado AGUARDANDO: ${JSON.stringify(idle)}`);

  const file = path.join(directory, '20261020T000000-diagnostico-smoke.jsonl');
  const write = event => fs.appendFileSync(file, JSON.stringify(event) + '\n');
  write({ type: 'start', t: 0, name: 'diagnostico-smoke', total: 4000, stages: ['Treino', 'Padrões e contrafactual', 'Mudança de regra'], pid: process.pid });
  write({ type: 'stage', t: 0.1, index: 0, count: 3, name: 'Treino' });
  const points = [[500, 0.45, 0.80, 0.56], [1000, 0.53, 0.83, 0.45], [1500, 0.67, 0.88, 0.35], [2000, 0.65, 0.89, 0.35], [2500, 0.73, 0.92, 0.27]];
  for (const [done, alone, guided, loss] of points) {
    write({ type: 'progress', t: done / 20, done, total: 4000 });
    write({ type: 'checkpoint', t: done / 20, experiencias: done, perda_acao: loss, acerto_com_historico: guided, acerto_sozinho: alone });
  }
  write({ type: 'log', t: 126, text: 'erro mais comum: chave errada' });

  const running = await until(window, `(() => { const s = window.__CUBE__.snapshot(); return s.checkpoints === 5 && s; })()`);
  const expected = ['EM EXECUÇÃO', 'Etapa 1 de 3 · Treino', '21%', 'acerto sozinho', '0.73', 'erro mais comum: chave errada'];
  const missing = expected.filter(fragment => !running.panelText.includes(fragment));
  if (running.status !== 'running' || running.percent !== 21 || missing.length) {
    throw new Error(`Painel inesperado; faltam ${JSON.stringify(missing)}: ${JSON.stringify(running)}`);
  }
  const before = running.frames;
  await wait(1200);
  const after = await snapshot(window);
  if (after.frames <= before) throw new Error('O cubo não está sendo desenhado.');
  const fps = (after.frames - before) / 1.2;
  if (fps > 35) throw new Error(`Limite de quadros não respeitado: ${fps.toFixed(1)} por segundo.`);

  fs.mkdirSync(artifacts, { recursive: true });
  fs.writeFileSync(path.join(artifacts, 'cubo-ao-vivo.png'), (await window.webContents.capturePage()).toPNG());
  window.setSize(640, 760);
  await wait(900);
  fs.writeFileSync(path.join(artifacts, 'cubo-ao-vivo-estreito.png'), (await window.webContents.capturePage()).toPNG());
  window.setSize(1120, 760);
  await wait(600);

  // Segunda execução ao mesmo tempo: um card para cada, sem alternar entre elas.
  const second = path.join(directory, '20261020T000100-protocolo-smoke-memoria.jsonl');
  const writeSecond = event => fs.appendFileSync(second, JSON.stringify(event) + '\n');
  writeSecond({ type: 'start', t: 0, name: 'protocolo-smoke-memoria', stages: ['Treino'], pid: process.pid, budget_s: 5400 });
  writeSecond({ type: 'checkpoint', t: 5, experiencias: 500, acerto_sozinho: 0.31 });
  const both = await until(window, `(() => { const s = window.__CUBE__.snapshot(); return s.runs.length === 2 && s; })()`);
  const cardsText = ['diagnostico-smoke', 'protocolo-smoke-memoria', '0.73', '0.31', 'de 90:00 do orçamento'];
  const absent = cardsText.filter(fragment => !both.panelText.includes(fragment));
  if (absent.length || both.runs[0].checkpoints !== 5) throw new Error(`Cards inesperados; faltam ${JSON.stringify(absent)}`);
  write({ type: 'log', t: 131, text: 'outra linha' });
  await wait(1500);
  const still = await snapshot(window);
  if (still.runs.length !== 2 || still.runs[0].checkpoints !== 5) throw new Error('Um card zerou ou sumiu.');
  fs.writeFileSync(path.join(artifacts, 'cubo-ao-vivo-duas.png'), (await window.webContents.capturePage()).toPNG());

  write({ type: 'end', t: 130, status: 'ok', acerto_sozinho: 0.73 });
  await until(window, `window.__CUBE__.snapshot().runs[0].status === 'done'`);
  return { fps };
};
