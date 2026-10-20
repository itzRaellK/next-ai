const fs = require('node:fs');
const path = require('node:path');
const { createHash } = require('node:crypto');

function readWorkspace(root) {
  const warnings = [];
  const seedPath = path.join(root, 'data', 'office', 'seed.json');
  const prepared = path.join(root, 'data', 'office', 'prepared');
  let seed = null;
  let sourceHash = null;
  let manifest = null;
  let preview = [];
  try {
    const bytes = fs.readFileSync(seedPath);
    seed = JSON.parse(bytes.toString('utf8'));
    if (!Array.isArray(seed.people)) throw new Error('O campo people precisa ser uma lista.');
    sourceHash = createHash('sha256').update(bytes).digest('hex');
  } catch (error) {
    seed = null;
    warnings.push(`Não foi possível carregar a base: ${error.message}`);
  }
  try {
    manifest = JSON.parse(fs.readFileSync(path.join(prepared, 'manifest.json'), 'utf8'));
    const groups = new Set();
    preview = fs.readFileSync(path.join(prepared, 'train.jsonl'), 'utf8')
      .split(/\r?\n/).filter(Boolean).map(line => JSON.parse(line))
      .filter(item => {
        if (groups.has(item.group_id)) return false;
        groups.add(item.group_id);
        return true;
      }).slice(0, 12);
  } catch {
    warnings.push('Prepare os dados para atualizar os exemplos de treinamento.');
  }
  const stale = Boolean(sourceHash && manifest && manifest.source_sha256 !== sourceHash);
  if (stale) warnings.push('A base mudou desde a última preparação. Gere os exemplos novamente.');
  return {
    people: seed?.people ?? [], fictional: seed?.fictional === true,
    referenceDate: seed?.reference_date ?? null,
    counts: manifest?.counts ?? null, preview, stale, warnings,
    pythonAvailable: fs.existsSync(path.join(root, '.venv', 'Scripts', 'python.exe')),
  };
}

module.exports = { readWorkspace };
