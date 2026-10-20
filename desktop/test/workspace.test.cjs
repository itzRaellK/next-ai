const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { createHash } = require('node:crypto');
const { readWorkspace } = require('../lib/workspace.cjs');

test('identifica exemplos desatualizados e evita repetir o mesmo grupo na prévia', t => {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'next-ai-workspace-'));
  t.after(() => {
    assert.equal(path.dirname(path.resolve(root)), path.resolve(os.tmpdir()));
    assert.ok(path.basename(root).startsWith('next-ai-workspace-'));
    fs.rmSync(root, { recursive: true, force: true });
  });
  const office = path.join(root, 'data', 'office');
  const prepared = path.join(office, 'prepared');
  fs.mkdirSync(prepared, { recursive: true });
  const source = JSON.stringify({ fictional: true, people: [{ id: '1', name: 'Ana' }] });
  fs.writeFileSync(path.join(office, 'seed.json'), source);
  fs.writeFileSync(path.join(prepared, 'manifest.json'), JSON.stringify({
    source_sha256: createHash('sha256').update(source).digest('hex'),
    counts: { train: 3, validation: 1, test: 1 },
  }));
  fs.writeFileSync(path.join(prepared, 'train.jsonl'), [
    { group_id: 'a', question: 'A?' }, { group_id: 'a', question: 'Outra A?' },
    { group_id: 'b', question: 'B?' },
  ].map(item => JSON.stringify(item)).join('\n'));
  const fresh = readWorkspace(root);
  assert.equal(fresh.stale, false);
  assert.equal(fresh.warnings.length, 0);
  assert.equal(fresh.pythonAvailable, false);
  assert.deepEqual(fresh.preview.map(item => item.question), ['A?', 'B?']);
  fs.appendFileSync(path.join(office, 'seed.json'), '\n');
  const stale = readWorkspace(root);
  assert.equal(stale.stale, true);
  assert.match(stale.warnings.join(' '), /base mudou/);
  fs.writeFileSync(path.join(office, 'seed.json'), JSON.stringify({ people: {} }));
  const invalid = readWorkspace(root);
  assert.deepEqual(invalid.people, []);
  assert.match(invalid.warnings.join(' '), /people precisa ser uma lista/);
});

test('arquivos ausentes geram avisos e permitem abrir a interface', () => {
  const result = readWorkspace(path.join(__dirname, 'workspace-inexistente'));
  assert.deepEqual(result.people, []);
  assert.equal(result.warnings.length, 2);
  assert.equal(result.pythonAvailable, false);
});
