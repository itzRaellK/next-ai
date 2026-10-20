const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { JobRunner } = require('../lib/job-runner.cjs');

function createRunner(program, options = {}) {
  return new JobRunner({
    root: path.resolve(__dirname, '../..'), executable: process.execPath,
    tasks: { check: { title: 'Teste', args: ['-e', program] } }, ...options,
  });
}

function finished(runner) {
  return new Promise(resolve => {
    const listener = event => {
      if (event.type === 'finished') {
        runner.off('event', listener);
        resolve(event.job);
      }
    };
    runner.on('event', listener);
  });
}

test('recusa ações desconhecidas e duas execuções simultâneas', { timeout: 5000 }, async () => {
  const runner = createRunner('setTimeout(() => console.log("ok"), 100)');
  assert.throws(() => runner.start('cmd /c anything'), /não está disponível/);
  assert.throws(() => runner.start('__proto__'), /não está disponível/);
  const done = finished(runner);
  runner.start('check');
  assert.throws(() => runner.start('check'), /execução atual/);
  assert.equal((await done).status, 'succeeded');
});

test('transmite UTF-8 fragmentado e stderr antes do fim sem confundir stderr com falha', { timeout: 5000 }, async () => {
  const runner = createRunner(String.raw`
    const data = Buffer.from('ação');
    process.stdout.write(data.subarray(0, 2));
    setTimeout(() => {
      process.stdout.write(data.subarray(2));
      process.stdout.write('\n');
      process.stderr.write('diagnóstico\n');
      setTimeout(() => process.stdout.write('fim'), 80);
    }, 30);
  `);
  let streamed = false;
  runner.on('event', event => {
    if (event.type === 'log' && event.entry.text === 'ação') streamed = runner.active !== null;
  });
  const done = finished(runner);
  runner.start('check');
  const job = await done;
  assert.equal(job.status, 'succeeded');
  assert.equal(streamed, true);
  assert.deepEqual(job.logs.map(entry => entry.text), ['ação', 'diagnóstico', 'fim']);
  assert.equal(job.logs[1].stream, 'stderr');
});

test('código de saída diferente de zero produz falha e preserva a mensagem', { timeout: 5000 }, async () => {
  const runner = createRunner('console.error("dados inválidos"); process.exitCode = 3');
  const done = finished(runner);
  runner.start('check');
  const job = await done;
  assert.equal(job.status, 'failed');
  assert.equal(job.exitCode, 3);
  assert.equal(job.logs[0].text, 'dados inválidos');
  assert.equal(runner.active, null);
});

test('interrupção encerra o filho e libera uma próxima execução', { timeout: 5000 }, async () => {
  const runner = createRunner('setInterval(() => {}, 1000)');
  const done = finished(runner);
  const id = runner.start('check');
  assert.equal(runner.cancel('id-inexistente'), false);
  assert.equal(runner.cancel(id), true);
  assert.equal((await done).status, 'cancelled');
  assert.equal(runner.active, null);
  runner.tasks.check.args = ['-e', 'console.log("outra execução")'];
  const nextDone = finished(runner);
  runner.start('check');
  assert.equal((await nextDone).status, 'succeeded');
});

test('executável ausente informa erro e libera o controle', { timeout: 5000 }, async () => {
  const runner = createRunner('', { executable: path.join(__dirname, 'python-inexistente.exe') });
  const done = finished(runner);
  runner.start('check');
  const job = await done;
  assert.equal(job.status, 'failed');
  assert.match(job.logs[0].text, /ENOENT/);
  assert.equal(runner.active, null);
});

test('saída retida tem limite e snapshots não alteram o histórico interno', { timeout: 5000 }, async () => {
  const runner = createRunner('for(let i = 0; i < 20; i++) console.log(i)', { maxLines: 5 });
  const done = finished(runner);
  runner.start('check');
  const job = await done;
  assert.deepEqual(job.logs.map(entry => entry.text), ['15', '16', '17', '18', '19']);
  const snapshot = runner.snapshot();
  snapshot[0].logs.length = 0;
  assert.equal(runner.snapshot()[0].logs.length, 5);
});
