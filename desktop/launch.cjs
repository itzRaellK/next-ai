const { spawn } = require('node:child_process');
const path = require('node:path');

const env = { ...process.env };
// Editores podem definir esta variável para seus próprios processos Node.
delete env.ELECTRON_RUN_AS_NODE;
const child = spawn(require('electron'), [
  __dirname,
  `--user-data-dir=${path.join(__dirname, '.local', 'profile')}`,
  ...process.argv.slice(2),
], { env, stdio: 'inherit', windowsHide: true });
child.on('error', error => { console.error(error.message); process.exitCode = 1; });
child.on('exit', (code, signal) => { process.exitCode = code ?? (signal ? 1 : 0); });
