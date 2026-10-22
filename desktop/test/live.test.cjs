const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { initialState, reduce, percent } = require('../lib/live-state.cjs');
const { LiveWatcher } = require('../lib/live-watcher.cjs');

const start = { type: 'start', t: 0, name: 'diagnostico', total: 100, stages: ['Treino', 'Padrões', 'Regra'], pid: 42 };
const line = event => JSON.stringify(event) + '\n';

test('eventos viram estado com etapa, avanço, pontos e fim', () => {
  let state = reduce(initialState(), { ...start, budget_s: 5400 }, 'a.jsonl');
  assert.equal(state.status, 'running');
  assert.equal(state.run.budget_s, 5400);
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

test('o observador lê só o novo, espera linhas incompletas e ignora linhas corrompidas', () => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'next-live-'));
  const first = path.join(directory, '20261022T100000-a.jsonl');
  fs.writeFileSync(first, line(start) + '{"type":"log","t":1,"te');
  const watcher = new LiveWatcher({ directory, isAlive: () => true });
  assert.equal(watcher.poll(), true);
  assert.equal(watcher.state.logs.length, 1);
  fs.appendFileSync(first, 'xt":"metade"}\nlinha corrompida\n');
  watcher.poll();
  assert.equal(watcher.state.logs.at(-1).text, 'metade');
  assert.equal(watcher.poll(), false);  // nada novo
  assert.equal(watcher.state.startedAt, Date.UTC(2026, 9, 22, 10, 0, 0));
  fs.rmSync(directory, { recursive: true, force: true });
});

test('execuções simultâneas aparecem juntas, cada uma com o seu estado', () => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'next-live-'));
  const a = path.join(directory, '20261022T100000-ref.jsonl');
  const b = path.join(directory, '20261022T100001-mem.jsonl');
  fs.writeFileSync(a, line({ ...start, name: 'ref' }));
  fs.writeFileSync(b, line({ ...start, name: 'mem' }));
  const watcher = new LiveWatcher({ directory, isAlive: () => true });
  watcher.poll();
  for (let i = 1; i <= 3; i++) {  // escritas alternadas não trocam nem zeram nada
    fs.appendFileSync(a, line({ type: 'checkpoint', t: i, acerto_sozinho: 0.5 }));
    watcher.poll();
    fs.appendFileSync(b, line({ type: 'checkpoint', t: i, acerto_sozinho: 0.3 }));
    watcher.poll();
  }
  assert.deepEqual(watcher.runs.map(run => [run.run.name, run.checkpoints.length]), [['ref', 3], ['mem', 3]]);
  fs.rmSync(directory, { recursive: true, force: true });
});

test('execução encerrada há mais de 10 minutos sai da tela; sem nenhuma ativa, fica a mais recente', () => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'next-live-'));
  const old = path.join(directory, '20261022T080000-antiga.jsonl');
  const recent = path.join(directory, '20261022T090000-recente.jsonl');
  for (const [file, name] of [[old, 'antiga'], [recent, 'recente']]) {
    fs.writeFileSync(file, line({ ...start, name }) + line({ type: 'end', t: 9, status: 'ok' }));
  }
  let clock = Date.now();
  const watcher = new LiveWatcher({ directory, isAlive: () => true, now: () => clock });
  const past = new Date(clock - 20 * 60 * 1000);
  fs.utimesSync(old, past, past);
  watcher.poll();
  assert.deepEqual(watcher.runs.map(run => run.run.name), ['recente']);
  clock += 30 * 60 * 1000;  // as duas ficam antigas: resta a mais recente
  watcher.poll();
  assert.deepEqual(watcher.runs.map(run => run.run.name), ['recente']);
  fs.rmSync(directory, { recursive: true, force: true });
});

test('execução relançada com o mesmo nome substitui a interrompida', () => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'next-live-'));
  fs.writeFileSync(path.join(directory, '20261022T100000-rob.jsonl'), line({ ...start, name: 'rob', pid: 1 }));
  fs.writeFileSync(path.join(directory, '20261022T101500-rob.jsonl'), line({ ...start, name: 'rob', pid: 2 }));
  fs.writeFileSync(path.join(directory, '20261022T101500-outra.jsonl'), line({ ...start, name: 'outra', pid: 2 }));
  const watcher = new LiveWatcher({ directory, isAlive: pid => pid === 2 });
  watcher.poll();
  assert.deepEqual(watcher.runs.map(run => [run.run.name, run.status]), [['outra', 'running'], ['rob', 'running']]);
  fs.rmSync(directory, { recursive: true, force: true });
});

test('execução sem fim cujo processo morreu aparece como interrompida', () => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'next-live-'));
  fs.writeFileSync(path.join(directory, 'run.jsonl'), line(start));
  const watcher = new LiveWatcher({ directory, isAlive: () => false });
  watcher.poll();
  assert.equal(watcher.state.status, 'interrupted');
  fs.rmSync(directory, { recursive: true, force: true });
});
