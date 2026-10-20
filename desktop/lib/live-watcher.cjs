// Observa a pasta de acompanhamento e acompanha sempre a execução mais recente.
// Lê só o que foi acrescentado ao arquivo; linhas incompletas esperam a próxima leitura.

const fs = require('node:fs');
const path = require('node:path');
const { EventEmitter } = require('node:events');
const { initialState, reduce } = require('./live-state.cjs');

function newestRun(directory) {
  let newest = null;
  for (const name of fs.existsSync(directory) ? fs.readdirSync(directory) : []) {
    if (!name.endsWith('.jsonl')) continue;
    const file = path.join(directory, name);
    const mtime = fs.statSync(file).mtimeMs;
    if (!newest || mtime > newest.mtime) newest = { file, mtime };
  }
  return newest?.file ?? null;
}

function processAlive(pid) {
  if (!pid) return false;
  try {
    process.kill(pid, 0);
    return true;
  } catch (error) {
    return error.code === 'EPERM';
  }
}

class LiveWatcher extends EventEmitter {
  constructor({ directory, intervalMs = 1000, isAlive = processAlive }) {
    super();
    this.directory = directory;
    this.intervalMs = intervalMs;
    this.isAlive = isAlive;
    this.file = null;
    this.offset = 0;
    this.pending = '';
    this.state = initialState();
  }

  poll() {
    const file = newestRun(this.directory);
    let changed = false;
    if (file && file !== this.file) {
      Object.assign(this, { file, offset: 0, pending: '', state: initialState() });
      changed = true;
    }
    if (this.file && fs.existsSync(this.file)) {
      const size = fs.statSync(this.file).size;
      if (size > this.offset) {
        const handle = fs.openSync(this.file, 'r');
        const buffer = Buffer.alloc(size - this.offset);
        fs.readSync(handle, buffer, 0, buffer.length, this.offset);
        fs.closeSync(handle);
        this.offset = size;
        const lines = (this.pending + buffer.toString('utf8')).split('\n');
        this.pending = lines.pop();
        for (const line of lines) {
          if (!line.trim()) continue;
          try {
            this.state = reduce(this.state, JSON.parse(line), this.file);
            changed = true;
          } catch {
            // Linha corrompida: ignorada sem derrubar o acompanhamento.
          }
        }
      }
    }
    // Processo encerrado sem evento de fim: a execução foi interrompida.
    if (this.state.status === 'running' && this.state.run?.pid && !this.isAlive(this.state.run.pid)) {
      this.state = { ...this.state, status: 'interrupted' };
      changed = true;
    }
    if (changed) this.emit('state', this.state);
    return changed;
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

module.exports = { LiveWatcher, newestRun, processAlive };
