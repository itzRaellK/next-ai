const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { initialState, reduce, percent } = require('../lib/live-state.cjs');
const { LiveWatcher } = require('../lib/live-watcher.cjs');

const start = { type: 'start', t: 0, name: 'diagnostico', total: 100, stages: ['Treino', 'Padrões', 'Regra'], pid: 42 };

test('eventos viram estado com etapa, avanço, pontos e fim', () => {
  let state = reduce(initialState(), start, 'a.jsonl');
  assert.equal(state.status, 'running');
  state = reduce(state, { type: 'stage', t: 1, index: 1, count: 3, name: 'Padrões' });
  state = reduce(state, { type: 'progress', t: 2, done: 50, total: 100, falhas: 0 });
  assert.equal(percent(state), 50);  // (1 + 0,5) / 3
  state = reduce(state, { type: 'checkpoint', t: 3, acerto_sozinho: 0.7123 });
  assert.equal(state.checkpoints.length, 1);
  assert.match(state.logs.at(-1).text, /acerto sozinho 0\.71/);
  state = reduce(state, { type: 'end', t: 4, status: 'ok', duracao_s: 4 });
  assert.equal(state.status, 'done');
  assert.equal(percent(state), 100);
  assert.equal(reduce(state, { type: 'end', t: 5, status: 'erro' }).status, 'failed');
});

test('o registro de log guarda só as linhas mais recentes', () => {
  let state = reduce(initialState(), start);
  for (let i = 0; i < 100; i++) state = reduce(state, { type: 'log', t: i, text: `linha ${i}` });
  assert.equal(state.logs.length, 40);
  assert.equal(state.logs.at(-1).text, 'linha 99');
});

test('o observador lê só o novo, espera linhas incompletas e segue a execução mais recente', () => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'next-live-'));
  const first = path.join(directory, '1-a.jsonl');
  fs.writeFileSync(first, JSON.stringify(start) + '\n{"type":"log","t":1,"te');
  const watcher = new LiveWatcher({ directory, isAlive: () => true });
  assert.equal(watcher.poll(), true);
  assert.equal(watcher.state.logs.length, 1);
  fs.appendFileSync(first, 'xt":"metade"}\n');
  watcher.poll();
  assert.equal(watcher.state.logs.at(-1).text, 'metade');
  assert.equal(watcher.poll(), false);  // nada novo

  const second = path.join(directory, '2-b.jsonl');
  fs.writeFileSync(second, JSON.stringify({ ...start, name: 'testes' }) + '\nlinha corrompida\n');
  const future = new Date(Date.now() + 5000);
  fs.utimesSync(second, future, future);
  watcher.poll();
  assert.equal(watcher.state.run.name, 'testes');
  fs.rmSync(directory, { recursive: true, force: true });
});

test('execução sem fim cujo processo morreu aparece como interrompida', () => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'next-live-'));
  fs.writeFileSync(path.join(directory, 'run.jsonl'), JSON.stringify(start) + '\n');
  const watcher = new LiveWatcher({ directory, isAlive: () => false });
  watcher.poll();
  assert.equal(watcher.state.status, 'interrupted');
  fs.rmSync(directory, { recursive: true, force: true });
});
