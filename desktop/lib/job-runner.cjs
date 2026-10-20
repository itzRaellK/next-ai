const { EventEmitter } = require('node:events');
const { spawn } = require('node:child_process');
const { randomUUID } = require('node:crypto');
const { StringDecoder } = require('node:string_decoder');

class JobRunner extends EventEmitter {
  constructor({ root, executable, tasks, maxLines = 800 }) {
    super();
    this.root = root;
    this.executable = executable;
    this.tasks = tasks;
    this.maxLines = maxLines;
    this.jobs = [];
    this.active = null;
  }

  snapshot() {
    return this.jobs.map(({ child, cancelRequested, finalized, ...job }) => structuredClone(job));
  }

  start(taskId) {
    if (typeof taskId !== 'string' || !Object.hasOwn(this.tasks, taskId)) {
      throw new Error('Esta ação não está disponível.');
    }
    if (this.active) throw new Error('Aguarde ou interrompa a execução atual.');
    const task = this.tasks[taskId];
    const job = {
      id: randomUUID(), taskId, title: task.title, status: 'running',
      startedAt: Date.now(), finishedAt: null, exitCode: null,
      logs: [], cancelRequested: false, finalized: false, child: null,
    };
    this.jobs.unshift(job);
    this.jobs.splice(12);
    this.active = job;
    this.emit('event', { type: 'started', job: this.snapshot()[0] });

    const streams = [];
    const finish = (code, error) => {
      if (job.finalized) return;
      job.finalized = true;
      for (const stream of streams) stream.flush();
      if (error) this.log(job, 'system', error.message);
      job.exitCode = code;
      job.finishedAt = Date.now();
      job.status = job.cancelRequested ? 'cancelled' : !error && code === 0 ? 'succeeded' : 'failed';
      if (this.active === job) this.active = null;
      this.emit('event', { type: 'finished', job: this.snapshot().find(item => item.id === job.id) });
    };

    try {
      job.child = spawn(this.executable, task.args, {
        cwd: this.root, shell: false, windowsHide: true,
        env: { ...process.env, PYTHONUTF8: '1', PYTHONUNBUFFERED: '1', PYTHONIOENCODING: 'utf-8' },
        stdio: ['ignore', 'pipe', 'pipe'],
      });
      for (const [name, pipe] of [['stdout', job.child.stdout], ['stderr', job.child.stderr]]) {
        const decoder = new StringDecoder('utf8');
        let pending = '';
        const consume = text => {
          pending += text;
          const lines = pending.split(/\r?\n/);
          pending = lines.pop();
          for (const line of lines) if (line) this.log(job, name, line);
          if (pending.length > 8192) {
            this.log(job, name, pending.slice(0, 8192));
            pending = '';
          }
        };
        pipe.on('data', buffer => consume(decoder.write(buffer)));
        streams.push({ flush: () => {
          consume(decoder.end());
          if (pending) this.log(job, name, pending);
          pending = '';
        } });
      }
      job.child.once('error', error => finish(null, error));
      job.child.once('close', code => finish(code));
    } catch (error) {
      finish(null, error);
    }
    return job.id;
  }

  log(job, stream, text) {
    const entry = { at: Date.now(), stream, text: text.slice(0, 8192) };
    job.logs.push(entry);
    if (job.logs.length > this.maxLines) job.logs.shift();
    this.emit('event', { type: 'log', jobId: job.id, entry });
  }

  cancel(jobId) {
    const job = this.active;
    if (!job || job.id !== jobId || job.finalized) return false;
    job.cancelRequested = true;
    job.status = 'stopping';
    this.emit('event', { type: 'updated', job: this.snapshot().find(item => item.id === job.id) });
    job.child?.kill();
    return true;
  }
}

module.exports = { JobRunner };
