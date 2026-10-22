// Observa a pasta de acompanhamento e acompanha todas as execuções em andamento.
// Cada arquivo tem o seu estado; lê só o que foi acrescentado, e linhas incompletas
// esperam a próxima leitura. Antes, só a execução mais recente era seguida: com duas
// rodando juntas, o painel alternava entre elas a cada escrita.

const fs = require('node:fs');
const path = require('node:path');
const { EventEmitter } = require('node:events');
const { initialState, reduce } = require('./live-state.cjs');

const RECENT_MS = 10 * 60 * 1000;  // execuções encerradas continuam visíveis por 10 minutos

function processAlive(pid) {
  if (!pid) return false;
  try {
    process.kill(pid, 0);
    return true;
  } catch (error) {
    return error.code === 'EPERM';
  }
}

// O nome começa pelo instante de início em UTC: 20261022T181958-nome.jsonl.
function startedAt(file) {
  const match = /^(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})/.exec(path.basename(file));
  return match ? Date.UTC(+match[1], match[2] - 1, +match[3], +match[4], +match[5], +match[6]) : null;
}

class LiveWatcher extends EventEmitter {
  constructor({ directory, intervalMs = 1000, isAlive = processAlive, now = () => Date.now() }) {
    super();
    this.directory = directory;
    this.intervalMs = intervalMs;
    this.isAlive = isAlive;
    this.now = now;
    this.tracked = new Map();  // arquivo -> { offset, pending, state, mtime }
    this.runs = [];
  }

  read(file, entry) {
    const size = fs.statSync(file).size;
    if (size <= entry.offset) return false;
    const handle = fs.openSync(file, 'r');
    const buffer = Buffer.alloc(size - entry.offset);
    fs.readSync(handle, buffer, 0, buffer.length, entry.offset);
    fs.closeSync(handle);
    entry.offset = size;
    const lines = (entry.pending + buffer.toString('utf8')).split('\n');
    entry.pending = lines.pop();
    let changed = false;
    for (const line of lines) {
      if (!line.trim()) continue;
      try {
        entry.state = reduce(entry.state, JSON.parse(line), file);
        changed = true;
      } catch {
        // Linha corrompida: ignorada sem derrubar o acompanhamento.
      }
    }
    return changed;
  }

  poll() {
    const names = fs.existsSync(this.directory) ? fs.readdirSync(this.directory).filter(n => n.endsWith('.jsonl')) : [];
    let changed = false;
    for (const name of names) {
      const file = path.join(this.directory, name);
      let entry = this.tracked.get(file);
      if (!entry) {
        entry = { offset: 0, pending: '', state: { ...initialState(), startedAt: startedAt(file) }, mtime: 0 };
        this.tracked.set(file, entry);
      }
      entry.mtime = fs.statSync(file).mtimeMs;
      if (this.read(file, entry)) {
        entry.state = { ...entry.state, startedAt: startedAt(file) };
        changed = true;
      }
      // Processo encerrado sem evento de fim: a execução foi interrompida.
      const { status, run } = entry.state;
      if (status === 'running' && run?.pid && !this.isAlive(run.pid)) {
        entry.state = { ...entry.state, status: 'interrupted' };
        changed = true;
      }
    }
    const visible = this.visible();
    if (changed || visible.map(r => r.run?.file).join() !== this.runs.map(r => r.run?.file).join()) {
      this.runs = visible;
      this.emit('state', this.runs);
      return true;
    }
    return false;
  }

  // Em andamento e encerradas há pouco; sem nenhuma, a mais recente. Uma execução relançada
  // com o mesmo nome substitui a anterior na tela (o nome do arquivo começa pelo instante de início).
  visible() {
    const newest = new Map();
    for (const [file, entry] of this.tracked) {
      const name = entry.state.run?.name;
      if (name && (!newest.has(name) || file > newest.get(name))) newest.set(name, file);
    }
    const entries = [...this.tracked.entries()].filter(([file, entry]) => entry.state.run && newest.get(entry.state.run.name) === file);
    const shown = entries.filter(([, entry]) => entry.state.status === 'running' || this.now() - entry.mtime < RECENT_MS);
    const chosen = shown.length ? shown : entries.sort((a, b) => b[1].mtime - a[1].mtime).slice(0, 1);
    return chosen.sort((a, b) => a[0].localeCompare(b[0])).map(([, entry]) => entry.state);
  }

  // A execução mais recente entre as visíveis.
  get state() {
    return this.runs.at(-1) || initialState();
  }

  start() {
    this.poll();
    this.timer = setInterval(() => this.poll(), this.intervalMs);
    return this;
  }

  stop() {
    clearInterval(this.timer);
  }
}

module.exports = { LiveWatcher, processAlive, startedAt };
