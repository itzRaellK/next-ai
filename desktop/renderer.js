/* global window, document */
const $ = selector => document.querySelector(selector);
const statusNames = { running: 'Em execução', stopping: 'Interrompendo', succeeded: 'Concluída', failed: 'Falhou', cancelled: 'Interrompida', idle: 'Aguardando' };
const state = { workspace: null, jobs: new Map(), selected: null, view: 'overview', toastTimer: null, starting: false,
  speaking: false, speechTimer: null, outcome: null, exampleIndex: 0 };
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
let drawerPreviousFocus;

function renderWindowState({ maximized }) {
  const button = $('#window-maximize');
  button.classList.toggle('is-maximized', maximized);
  button.setAttribute('aria-label', maximized ? 'Restaurar' : 'Maximizar');
  button.title = maximized ? 'Restaurar' : 'Maximizar';
}

function openLab() {
  if (!$('#lab-drawer').hidden) return;
  drawerPreviousFocus = document.activeElement;
  $('#lab-drawer').hidden = false;
  $('#lab-backdrop').hidden = false;
  $('.app-header').inert = true;
  $('#cube-stage').inert = true;
  $('#close-lab').focus();
}

function closeLab() {
  $('#lab-drawer').hidden = true;
  $('#lab-backdrop').hidden = true;
  $('.app-header').inert = false;
  $('#cube-stage').inert = false;
  drawerPreviousFocus?.focus();
}

function updateCube() {
  const active = activeJob();
  let mode = state.speaking ? 'speaking' : state.outcome ?? 'idle';
  if (active) mode = active.status === 'stopping' ? 'stopping' : active.taskId === 'validate-training' ? 'training' : 'working';
  $('#cube-stage').dataset.state = mode;
  const descriptions = {
    idle: ['Em repouso', 'Por aqui, esperando sua próxima ideia.'],
    training: ['Aprendendo', 'Teste de um peso na GPU em execução.'],
    working: ['Trabalhando', active?.title ?? 'Executando uma ação local.'],
    speaking: ['Falando', 'Mostrando uma mensagem no balão.'],
    succeeded: ['Concluído', 'A execução terminou com sucesso.'],
    failed: ['Algo deu errado', 'A saída está disponível no laboratório.'],
    cancelled: ['Interrompido', 'O processo foi encerrado.'],
    stopping: ['Interrompendo', 'Aguardando o processo encerrar.'],
  };
  $('#cube-status').textContent = descriptions[mode][0];
  $('#cube-detail').textContent = descriptions[mode][1];
  $('#scene-cancel').hidden = !active;
  $('#scene-cancel').disabled = active?.status === 'stopping';
  const rotation = $('#cube-turn').getAnimations()[0];
  if (rotation) {
    const rate = mode === 'training' ? 3 : mode === 'working' ? 2.4 : mode === 'speaking' ? 1.7 : 1;
    if (rotation.playbackRate !== rate) rotation.playbackRate = rate;
  }
}

function showSpeech({ text, source, caption, question = '', speak = true }) {
  clearTimeout(state.speechTimer);
  $('#speech-text').textContent = text;
  $('#speech-text').scrollTop = 0;
  $('#speech-source').textContent = source;
  $('#speech-caption').textContent = caption;
  $('#speech-question').textContent = question;
  $('#speech-question').hidden = !question;
  state.speaking = speak && !activeJob();
  if (!reducedMotion.matches && !document.hidden) {
    $('#speech-bubble').animate([{ opacity: .5, transform: 'translateY(5px)' }, { opacity: 1, transform: 'translateY(0)' }], { duration: 230 });
  }
  updateCube();
  if (state.speaking) state.speechTimer = setTimeout(() => { state.speaking = false; updateCube(); }, 1800);
}

function showJobSpeech(job) {
  state.outcome = job.finishedAt ? job.status : null;
  const messages = {
    'validate-training': 'Estou ajustando um único peso na GPU. Você pode acompanhar o cálculo no laboratório.',
    'prepare-data': 'Estou preparando as perguntas e respostas a partir dos dados do escritório.',
    'test-data': 'Estou conferindo as relações e a separação dos exemplos. Os resultados aparecem no laboratório.',
    'inspect-tokens': 'Estou transformando texto em números e conferindo se consigo reconstruí-lo. Essa é a entrada que a futura rede receberá.',
  };
  let text = messages[job.taskId];
  if (job.status === 'stopping') text = 'Interrupção solicitada. Estou aguardando o processo encerrar.';
  else if (job.status === 'cancelled') text = 'A execução foi interrompida. Podemos tentar de novo quando você quiser.';
  else if (job.status === 'failed') text = 'Essa execução encontrou um erro. Abra o laboratório para consultar a saída e investigar.';
  else if (job.status === 'succeeded') text = `Pronto! ${job.title} terminou com sucesso. Os resultados estão no laboratório.`;
  showSpeech({ text, source: 'EXECUÇÃO LOCAL', caption: job.title, speak: false });
}

function showExample(record) {
  state.outcome = null;
  showSpeech({ text: record.answer, question: record.question, source: 'EXEMPLO DA BASE',
    caption: 'Resposta cadastrada · exemplo da base' });
}

function normalizeQuestion(value) {
  return value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase('pt-BR').replace(/[^\p{L}\p{N}\s]/gu, ' ').replace(/\s+/g, ' ').trim();
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function toast(message, error = false) {
  $('#toast').textContent = message;
  $('#toast').className = error ? 'error' : '';
  $('#toast').hidden = false;
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => { $('#toast').hidden = true; $('#toast').textContent = ''; }, 5500);
}

function setView(view) {
  state.view = view;
  document.querySelectorAll('.view').forEach(node => { node.hidden = node.id !== `view-${view}`; });
  document.querySelectorAll('[data-view]').forEach(node => node.classList.toggle('selected', node.dataset.view === view));
  $('#breadcrumb').textContent = { overview: 'Visão geral', data: 'Dados do escritório', history: 'Execuções' }[view];
  if (view === 'history') renderHistory();
}

function duration(job) {
  const seconds = Math.max(0, Math.floor(((job.finishedAt ?? Date.now()) - job.startedAt) / 1000));
  return `${Math.floor(seconds / 60).toString().padStart(2, '0')}:${(seconds % 60).toString().padStart(2, '0')}`;
}

async function refreshWorkspace() {
  state.workspace = await window.nextAi.workspace();
  const workspace = state.workspace;
  const people = workspace.people;
  const units = new Set(people.map(person => person.unit).filter(Boolean));
  $('#people-count').textContent = people.length;
  $('#nav-people').textContent = people.length;
  $('#people-caption').textContent = `${units.size} unidades · ${workspace.fictional ? 'Dados fictícios' : 'Base local'}`;
  const counts = workspace.counts;
  $('#examples-count').textContent = counts ? Object.values(counts).reduce((sum, count) => sum + Number(count), 0) : '—';
  $('#examples-caption').textContent = counts ? `${counts.train} treino · ${counts.validation} validação · ${counts.test} teste` : 'Prepare os dados para gerar os exemplos';
  $('#python-status').textContent = workspace.pythonAvailable ? 'Python do projeto encontrado' : 'O ambiente Python não foi encontrado';
  $('#workspace-warning').textContent = workspace.warnings.join(' ');
  $('#workspace-warning').hidden = !workspace.warnings.length;
  $('#people-table-count').textContent = `${people.length} REGISTROS`;
  const body = $('#people-table tbody');
  body.replaceChildren();
  for (const person of people) {
    const row = element('tr');
    const name = element('td', '', person.name);
    name.append(element('span', 'person-id', person.id));
    row.append(name);
    for (const field of ['sector', 'unit']) row.append(element('td', person[field] ? '' : 'unknown', person[field] ?? 'Não informado'));
    const tasks = element('td');
    const chips = element('div', 'task-chips');
    if (person.tasks === null) chips.append(element('span', 'unknown', 'Não informadas'));
    else if (!person.tasks?.length) chips.append(element('span', 'unknown', 'Sem tarefas cadastradas'));
    else for (const task of person.tasks) chips.append(element('span', 'task-chip', task));
    tasks.append(chips);
    row.append(tasks);
    body.append(row);
  }
  const previews = $('#preview-grid');
  previews.replaceChildren();
  for (const record of workspace.preview) {
    const card = element('article', 'preview-card');
    card.append(element('small', '', record.id), element('h3', '', record.question), element('p', '', record.answer));
    previews.append(card);
  }
  updateActions();
}

function orderedJobs() { return [...state.jobs.values()].sort((a, b) => b.startedAt - a.startedAt); }
function activeJob() { return orderedJobs().find(job => ['running', 'stopping'].includes(job.status)); }
function selectedJob() { return state.jobs.get(state.selected); }

function updateActions() {
  const active = activeJob();
  for (const button of document.querySelectorAll('[data-action]')) {
    button.disabled = Boolean(active || state.starting || !state.workspace?.pythonAvailable);
    button.classList.toggle('active', Boolean(active && active.taskId === button.dataset.action));
  }
  $('#example-question').disabled = Boolean(active || !state.workspace?.preview.length);
  $('#question-input').disabled = Boolean(active);
  $('#question-form button').disabled = Boolean(active);
}

function renderLogs(job) {
  const box = $('#console');
  const nearBottom = box.scrollHeight - box.scrollTop - box.clientHeight < 65;
  const lines = $('#log-lines');
  lines.replaceChildren();
  for (const entry of job?.logs ?? []) {
    const line = element('div', `log-entry ${entry.stream}${/Traceback|^ERROR|^FAILED/.test(entry.text) ? ' error' : ''}`);
    const time = new Date(entry.at).toLocaleTimeString('pt-BR', { hour12: false });
    line.append(element('span', 'log-time', time), element('span', 'log-text', entry.text));
    lines.append(line);
  }
  const count = job?.logs.length ?? 0;
  $('#line-count').textContent = `${count} ${count === 1 ? 'linha' : 'linhas'}`;
  $('#console-empty').hidden = Boolean(job);
  if (job && !count) lines.append(element('div', 'log-entry', 'Aguardando a saída do Python…'));
  if (nearBottom) box.scrollTop = box.scrollHeight;
}

function renderJob() {
  const job = selectedJob();
  const status = job?.status ?? 'idle';
  $('#job-status').textContent = statusNames[status];
  $('#job-status').className = `status-pill ${status}`;
  $('#job-title').textContent = job?.title ?? 'Pronto para o primeiro teste';
  $('#job-description').textContent = !job ? 'Escolha uma ação ao lado para começar.' : ({ running: 'Processamento em andamento. A saída aparece abaixo.', stopping: 'Interrupção solicitada. Aguardando o processo encerrar.', succeeded: 'A execução terminou com sucesso.', failed: 'A execução encontrou um erro. Confira a saída abaixo.', cancelled: 'A execução foi interrompida.' })[status];
  $('#elapsed').textContent = job ? duration(job) : '00:00';
  $('#progress').className = `progress-track ${status === 'stopping' ? 'running' : status}`;
  $('#cancel-job').hidden = !job || !['running', 'stopping'].includes(status);
  $('#cancel-job').disabled = status === 'stopping';
  $('#copy-output').disabled = !job?.logs.length;
  $('#console-footer').textContent = job ? job.finishedAt ? `Processo encerrado · ${statusNames[status].toLowerCase()}` : 'Recebendo mensagens do processo Python' : 'Nenhuma execução iniciada';
  const metrics = {};
  for (const entry of job?.logs ?? []) {
    for (const [prefix, key] of [['Peso atualizado:', 'weight'], ['Erro inicial:', 'before'], ['Erro apos o ajuste:', 'after']]) {
      if (entry.text.startsWith(prefix)) metrics[key] = entry.text.slice(prefix.length).trim();
    }
    if (entry.text.startsWith('GPU:')) $('#gpu-name').textContent = entry.text.slice(4).trim();
  }
  $('#results').hidden = !Object.keys(metrics).length;
  const tokenizer = {};
  for (const entry of job?.logs ?? []) {
    for (const [prefix, key] of [['Texto de exemplo:', 'text'], ['IDs do exemplo:', 'ids'], ['Texto reconstruido:', 'decoded']]) {
      if (entry.text.startsWith(prefix)) tokenizer[key] = entry.text.slice(prefix.length).trim();
    }
  }
  $('#tokenizer-result').hidden = job?.taskId !== 'inspect-tokens' || !tokenizer.decoded;
  $('#tokenizer-text').textContent = tokenizer.text ?? '';
  $('#tokenizer-decoded').textContent = tokenizer.decoded ?? '';
  $('#tokenizer-ids').replaceChildren();
  if (tokenizer.ids) {
    try {
      const ids = JSON.parse(tokenizer.ids);
      if (Array.isArray(ids)) for (const id of ids) $('#tokenizer-ids').append(element('span', 'token-chip', String(id)));
    } catch { /* A linha pode estar incompleta enquanto o processo ainda escreve. */ }
  }
  for (const [key, id] of [['weight', 'weight'], ['before', 'before'], ['after', 'after']]) $('#result-' + id).textContent = metrics[key] ?? '—';
  renderLogs(job);
  updateActions();
  $('#nav-jobs').textContent = state.jobs.size;
  updateCube();
}

function renderHistory() {
  const list = $('#history-list');
  list.replaceChildren();
  const jobs = orderedJobs();
  $('#history-empty').hidden = Boolean(jobs.length);
  for (const job of jobs) {
    const card = element('button', 'history-card');
    const description = element('div');
    description.append(element('h3', '', job.title), element('p', '', `${new Date(job.startedAt).toLocaleString('pt-BR')} · ${duration(job)}`));
    const right = element('div', 'history-card-right');
    right.append(element('span', `status-pill ${job.status}`, statusNames[job.status]), element('span', '', '→'));
    card.append(description, right);
    card.addEventListener('click', () => { state.selected = job.id; setView('overview'); renderJob(); });
    list.append(card);
  }
}

window.nextAi.onEvent(event => {
  if (event.type === 'log') {
    const job = state.jobs.get(event.jobId);
    if (job) { job.logs.push(event.entry); if (job.logs.length > 800) job.logs.shift(); }
  } else {
    state.jobs.set(event.job.id, event.job);
    if (event.type === 'started') {
      state.selected = event.job.id;
      if (!$('#lab-drawer').hidden) window.requestAnimationFrame(() => {
        $('.run-panel').scrollIntoView({ block: 'start', behavior: reducedMotion.matches ? 'instant' : 'smooth' });
      });
    }
    showJobSpeech(event.job);
    if (event.type === 'finished' && event.job.taskId === 'prepare-data') refreshWorkspace().catch(error => toast(error.message, true));
    const ids = orderedJobs().slice(12).map(job => job.id);
    for (const id of ids) state.jobs.delete(id);
  }
  renderJob();
  if (state.view === 'history') renderHistory();
});

document.querySelectorAll('[data-view]').forEach(button => button.addEventListener('click', () => setView(button.dataset.view)));
document.querySelectorAll('[data-go]').forEach(button => button.addEventListener('click', () => setView(button.dataset.go)));
document.querySelectorAll('.refresh-workspace').forEach(button => button.addEventListener('click', () => refreshWorkspace().catch(error => toast(error.message, true))));
document.querySelectorAll('[data-action]').forEach(button => button.addEventListener('click', async () => {
  state.starting = true;
  updateActions();
  try { await window.nextAi.start(button.dataset.action); }
  catch (error) { toast(error.message.replace(/^Error invoking remote method '[^']+': Error: /, ''), true); }
  finally { state.starting = false; updateActions(); }
}));
$('#cancel-job').addEventListener('click', async () => {
  if (selectedJob()) await window.nextAi.cancel(state.selected).catch(error => toast(error.message, true));
});
$('#copy-output').addEventListener('click', async () => {
  try { if (await window.nextAi.copyOutput(state.selected)) toast('Saída copiada.'); }
  catch (error) { toast(error.message, true); }
});
$('#open-lab').addEventListener('click', openLab);
$('#close-lab').addEventListener('click', closeLab);
$('#lab-backdrop').addEventListener('click', closeLab);
document.addEventListener('keydown', event => {
  if ($('#lab-drawer').hidden) return;
  if (event.key === 'Escape') { event.preventDefault(); closeLab(); }
  if (event.key === 'Tab') {
    const controls = [...document.querySelectorAll('.window-controls button, #lab-drawer button:not(:disabled), #lab-drawer [tabindex="0"]')]
      .filter(node => node.getClientRects().length);
    const first = controls[0];
    const last = controls.at(-1);
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  }
});
window.nextAi.onWindowState(renderWindowState);
for (const [id, action] of [['window-minimize', 'minimize'], ['window-maximize', 'toggle-maximize'], ['window-close', 'close']]) {
  $(`#${id}`).addEventListener('click', () => {
    window.nextAi.windowAction(action).then(renderWindowState).catch(error => toast(error.message, true));
  });
}
$('#scene-cancel').addEventListener('click', async () => {
  const job = activeJob();
  if (job) await window.nextAi.cancel(job.id).catch(error => toast(error.message, true));
});
$('#example-question').addEventListener('click', () => {
  const examples = state.workspace?.preview ?? [];
  if (examples.length && !activeJob()) showExample(examples[state.exampleIndex++ % examples.length]);
});
$('#question-form').addEventListener('submit', event => {
  event.preventDefault();
  if (activeJob()) return;
  const question = $('#question-input').value.trim();
  const normalized = normalizeQuestion(question);
  if (!normalized) { $('#question-input').focus(); return; }
  const examples = state.workspace?.preview ?? [];
  const record = examples.find(item => normalizeQuestion(item.question) === normalized)
    ?? examples.find(item => normalizeQuestion(item.question).includes(normalized));
  if (record) showExample(record);
  else {
    state.outcome = null;
    showSpeech({ text: 'Essa pergunta ainda não está entre os exemplos desta prévia. Use “Me mostre uma fala de exemplo” para explorar a base comigo.',
      question, source: 'PRÉVIA DA INTERFACE', caption: 'O modelo de linguagem ainda será treinado.' });
  }
  $('#question-input').value = '';
});
document.addEventListener('visibilitychange', () => { document.body.classList.toggle('is-hidden', document.hidden); });
reducedMotion.addEventListener('change', updateCube);
$('#today').textContent = new Date().toLocaleDateString('pt-BR', { day: '2-digit', month: 'short', year: 'numeric' });
setInterval(() => { const job = selectedJob(); if (job && !job.finishedAt) $('#elapsed').textContent = duration(job); }, 500);

Promise.all([refreshWorkspace(), window.nextAi.jobs(), window.nextAi.windowState()]).then(([, jobs, windowState]) => {
  renderWindowState(windowState);
  for (const job of jobs) state.jobs.set(job.id, job);
  if (jobs.length) state.selected = jobs[0].id;
  if (activeJob()) showJobSpeech(activeJob());
  renderJob();
  window.__NEXT_AI_READY__ = true;
}).catch(error => { toast(`Não foi possível iniciar o laboratório: ${error.message}`, true); });
