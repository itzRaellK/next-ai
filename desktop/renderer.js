// Cubo ao vivo: vidro escuro fosco (~70% opaco), bordas em degradê lilás-rosa e
// núcleo de luz que acompanha as execuções. Cada execução tem um card à direita.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { LineSegments2 } from 'three/addons/lines/LineSegments2.js';
import { LineSegmentsGeometry } from 'three/addons/lines/LineSegmentsGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';

const LILAC = new THREE.Color('#cbb3ff');
const PINK = new THREE.Color('#b43c59');
const SIZE = 2;
const BUDGET_S = 3600;
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = selector => document.querySelector(selector);

// ---------------------------------------------------------------------------
// Cena

const stage = $('#stage');
const renderer = new THREE.WebGLRenderer({ canvas: $('#scene'), antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
// Sem ajuste de tons: o fundo renderizado fica igual ao do painel (#0d0c11).
const scene = new THREE.Scene();
scene.background = new THREE.Color('#0d0c11');
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
camera.position.set(0, 1.1, 9);
camera.lookAt(0, 0, 0);

const cube = new THREE.Group();
cube.rotation.x = 0.12;
scene.add(cube);

// Vidro escuro translúcido (~70% opaco): o núcleo aparece atenuado através dele.
// Um pouco menor que as arestas: as da frente ficam nítidas e as de trás, cobertas.
const glass = new THREE.Mesh(
  new THREE.BoxGeometry(SIZE * 0.99, SIZE * 0.99, SIZE * 0.99),
  new THREE.MeshPhysicalMaterial({
    color: '#0e0b12', roughness: 0.6, metalness: 0, clearcoat: 0.25, clearcoatRoughness: 0.6,
    envMapIntensity: 0.08, transparent: true, opacity: 0.7, depthWrite: false,
  }),
);
glass.renderOrder = 1;  // depois das arestas e do núcleo: cobre o que está atrás
cube.add(glass);

// Bordas: do rosa embaixo ao lilás em cima.
const edges = new THREE.EdgesGeometry(new THREE.BoxGeometry(SIZE, SIZE, SIZE)).attributes.position.array;
const edgeColors = [];
for (let i = 0; i < edges.length; i += 3) {
  const color = PINK.clone().lerp(LILAC, (edges[i + 1] + SIZE / 2) / SIZE).multiplyScalar(0.95);
  edgeColors.push(color.r, color.g, color.b);
}
const lineMaterial = new LineMaterial({ vertexColors: true, linewidth: 2.4 });
cube.add(new LineSegments2(new LineSegmentsGeometry().setPositions(edges).setColors(edgeColors), lineMaterial));

// Núcleo: esfera e halo. Sem luz real dentro do cubo: ela iluminava o vidro por dentro.
const coreMaterial = new THREE.MeshBasicMaterial({ color: '#e7b8f3', toneMapped: false });
const core = new THREE.Mesh(new THREE.SphereGeometry(0.16, 32, 32), coreMaterial);
const haloTexture = (() => {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const g = c.getContext('2d');
  const gradient = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gradient.addColorStop(0, '#f2d6ffcc');
  gradient.addColorStop(0.35, '#c97fd666');
  gradient.addColorStop(1, '#00000000');
  g.fillStyle = gradient;
  g.fillRect(0, 0, 256, 256);
  return new THREE.CanvasTexture(c);
})();
// O halo é desenhado por cima do vidro, como luz que atravessa.
const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTexture, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, transparent: true }));
halo.renderOrder = 2;
cube.add(core, halo);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
// Limiar acima das bordas: só o núcleo brilha, sem pontos nas arestas finas.
const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), 0.8, 0.5, 0.6);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------------------------------------------------------------------------
// Cards das execuções (direita) e registro (abaixo do cubo)

const STATUS_LABEL = {
  idle: 'AGUARDANDO', running: 'EM EXECUÇÃO', done: 'CONCLUÍDO', failed: 'FALHOU', interrupted: 'INTERROMPIDO',
};
const METRIC_LABEL = {
  acerto_sozinho: 'acerto sozinho', acerto_com_historico: 'acerto com histórico', acerto_validacao: 'acerto na validação',
  perda_acao: 'perda nas ações', experiencias: 'experiências', falhas: 'falhas', erro_mais_comum: 'erro mais comum',
};
const CURVE_COLORS = ['#cbb3ff', '#e0708f', '#8fd3ff'];
const RUN_COLORS = ['#cbb3ff', '#e0708f', '#8fd3ff', '#9be3b0', '#f2c879'];
const label = key => METRIC_LABEL[key] || key.replaceAll('_', ' ');
const fmt = value => (typeof value === 'number' ? (Number.isInteger(value) ? value.toLocaleString('pt-BR') : value.toFixed(2)) : String(value ?? '—'));
const clock = seconds => `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(Math.floor(seconds % 60)).padStart(2, '0')}`;
const wallClock = ms => new Date(ms).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
const element = (tag, className, text) => {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
};

let runs = [];
let stateReceivedAt = performance.now();
let pulse = 0;
const cards = new Map();  // arquivo -> elementos do card

// Cor fixa por execução, pela ordem em que apareceu na janela.
const colorOf = (() => {
  const assigned = new Map();
  return file => {
    if (!assigned.has(file)) assigned.set(file, RUN_COLORS[assigned.size % RUN_COLORS.length]);
    return assigned.get(file);
  };
})();

// Nome curto para o registro: sem o tipo de execução no começo.
const shortName = name => name.replace(/^(diagnostico|protocolo)-/, '');

function elapsedNow(run) {
  const extra = run.status === 'running' ? (performance.now() - stateReceivedAt) / 1000 : 0;
  return (run.elapsed || 0) + extra;
}

function curveKeys(run) {
  const keys = [...new Set(run.checkpoints.flatMap(point => Object.keys(point)))].filter(key => key !== 't');
  return keys.filter(key => run.checkpoints.some(p => typeof p[key] === 'number')
    && run.checkpoints.every(p => typeof p[key] !== 'number' || (p[key] >= 0 && p[key] <= 1)));
}

function drawChart(run, chart, legend) {
  const ctx = chart.getContext('2d');
  const [w, h, pad] = [chart.width, chart.height, 14];
  ctx.clearRect(0, 0, w, h);
  ctx.strokeStyle = '#ffffff14';
  ctx.lineWidth = 1;
  for (const level of [0, 0.5, 0.9, 1]) {
    const y = h - pad - level * (h - 2 * pad);
    ctx.setLineDash(level === 0.9 ? [6, 6] : []);  // tracejada: a meta de 90%
    ctx.beginPath();
    ctx.moveTo(pad, y);
    ctx.lineTo(w - pad, y);
    ctx.stroke();
  }
  ctx.setLineDash([]);
  const keys = curveKeys(run).slice(0, 3);
  keys.forEach((key, index) => {
    const points = run.checkpoints.filter(point => typeof point[key] === 'number');
    ctx.strokeStyle = CURVE_COLORS[index];
    ctx.lineWidth = 3;
    ctx.beginPath();
    points.forEach((point, i) => {
      const x = pad + (points.length === 1 ? 0 : (i / (points.length - 1)) * (w - 2 * pad));
      const y = h - pad - point[key] * (h - 2 * pad);
      i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    });
    ctx.stroke();
  });
  legend.replaceChildren(...keys.map((key, index) => {
    const item = element('span');
    const dot = element('i');
    dot.style.background = CURVE_COLORS[index];
    item.append(dot, label(key));
    return item;
  }));
  if (!keys.length) legend.textContent = 'as curvas aparecem no primeiro ponto de verificação';
}

function createCard(file) {
  const card = element('article', 'card');
  const head = element('header', 'card-head');
  const title = element('div');
  const status = element('p', 'status');
  const name = element('p', 'run');
  title.append(status, name);
  const interrupt = element('button', 'interrupt', 'Interromper');
  interrupt.hidden = true;
  interrupt.addEventListener('click', async () => {
    if (!interrupt.classList.contains('armed')) {  // dois cliques: evita interromper sem querer
      interrupt.classList.add('armed');
      interrupt.textContent = 'Confirmar?';
      setTimeout(() => { interrupt.classList.remove('armed'); interrupt.textContent = 'Interromper'; }, 3000);
      return;
    }
    interrupt.classList.remove('armed');
    interrupt.textContent = 'Interromper';
    await window.nextAi.interrupt(file);
  });
  head.append(title, interrupt);
  const progress = element('section', 'progress');
  const progressHead = element('div', 'progress-head');
  const stageName = element('span');
  const percent = element('strong');
  progressHead.append(stageName, percent);
  const bar = element('div', 'bar');
  const fill = element('span');
  bar.append(fill);
  const budget = element('p', 'clock');
  progress.append(progressHead, bar, budget);
  const metrics = element('dl', 'metrics');
  const chartBox = element('section', 'chart-box');
  const chart = element('canvas');
  chart.width = 640;
  chart.height = 180;
  chart.setAttribute('aria-label', 'Curvas dos pontos de verificação');
  const legend = element('div', 'legend');
  chartBox.append(chart, legend);
  card.append(head, progress, metrics, chartBox);
  return { card, status, name, interrupt, stageName, percent, fill, budget, metrics, chart, legend };
}

function drawCard(parts, run) {
  const failed = run.status === 'failed' || run.status === 'interrupted';
  parts.status.textContent = STATUS_LABEL[run.status] || run.status;
  parts.status.classList.toggle('failed', failed);
  const dot = element('i');
  dot.style.background = run.run ? colorOf(run.run.file) : 'transparent';
  parts.name.replaceChildren(dot, run.run ? `${run.run.name}${run.run.formal ? ' · comparação formal' : ''}` : 'nenhuma execução');
  parts.name.title = run.run?.name ?? '';
  parts.stageName.textContent = run.stage ? `Etapa ${run.stage.index + 1} de ${run.stage.count} · ${run.stage.name}` : '—';
  parts.percent.textContent = run.status === 'idle' ? '—' : `${run.percent}%`;
  parts.fill.style.width = `${run.status === 'idle' ? 0 : run.percent}%`;
  const rows = Object.entries(run.checkpoints.at(-1) || {}).filter(([key]) => key !== 't');
  if (run.progress) rows.unshift(['avanço', `${fmt(run.progress.done)} / ${fmt(run.progress.total)}`]);
  parts.metrics.replaceChildren(...rows.flatMap(([key, value]) => [element('dt', '', label(key)), element('dd', '', fmt(value))]));
  parts.interrupt.hidden = run.status !== 'running';
  drawChart(run, parts.chart, parts.legend);
}

function drawBudgets() {
  for (const run of runs) {
    const parts = cards.get(run.run?.file ?? 'idle');
    if (!parts) continue;
    const budget = run.run?.budget_s || 3600;
    parts.budget.textContent = run.run ? `${clock(elapsedNow(run))} de ${clock(budget)} do orçamento` : '';
  }
}

// Linhas de todas as execuções, pelo horário real (início no nome do arquivo + tempo da linha).
function drawLog() {
  const entries = runs.filter(run => run.run).flatMap(run => run.logs.map(entry => ({
    at: (run.startedAt ?? 0) + entry.t * 1000, text: entry.text, run,
  })));
  entries.sort((a, b) => a.at - b.at);
  const many = runs.filter(run => run.run).length > 1;
  $('#log').replaceChildren(...entries.slice(-40).map(entry => {
    const li = element('li');
    li.append(element('time', '', entry.run.startedAt ? wallClock(entry.at) : clock(entry.at / 1000)));
    if (many) {
      const tag = element('span', 'tag');
      const dot = element('i');
      dot.style.background = colorOf(entry.run.run.file);
      tag.append(dot, shortName(entry.run.run.name));
      li.append(tag);
    }
    li.append(entry.text);
    li.title = entry.text;
    return li;
  }));
  const log = $("#log");
  log.scrollTop = log.scrollHeight;  // a linha mais nova sempre à vista
}

function applyState(next) {
  const previous = new Map(runs.map(run => [run.run?.file, run]));
  runs = next.runs.length ? next.runs : [{ status: 'idle', checkpoints: [], logs: [], percent: 0, elapsed: 0 }];
  stateReceivedAt = performance.now();
  const keys = runs.map(run => run.run?.file ?? 'idle');
  for (const [key, parts] of cards) {
    if (!keys.includes(key)) {
      parts.card.remove();
      cards.delete(key);
    }
  }
  runs.forEach((run, index) => {
    const key = keys[index];
    if (!cards.has(key)) cards.set(key, createCard(key));
    const parts = cards.get(key);
    // Só move o card se estiver fora de lugar: mover elementos a cada atualização fazia a rolagem pular.
    const slot = $('#cards').children[index];
    if (slot !== parts.card) $('#cards').insertBefore(parts.card, slot ?? null);
    drawCard(parts, run);
    const before = previous.get(run.run?.file);
    if (run.checkpoints.length > (before?.checkpoints?.length || 0)) pulse = 1;
    else if (before && (run.stage?.index !== before.stage?.index || run.status !== before.status)) pulse = Math.max(pulse, 0.6);
  });
  drawLog();
  drawBudgets();
}

// ---------------------------------------------------------------------------
// Controles

$('#minimize').addEventListener('click', () => window.nextAi.windowAction('minimize'));
$('#maximize').addEventListener('click', () => window.nextAi.windowAction('toggle-maximize'));
$('#close').addEventListener('click', () => window.nextAi.windowAction('close'));

// ---------------------------------------------------------------------------
// Laço de desenho com limite de quadros

function resize() {
  const { clientWidth: width, clientHeight: height } = stage;
  if (!width || !height) return;
  renderer.setSize(width, height, false);
  composer.setSize(width, height);
  bloom.setSize(width, height);
  lineMaterial.resolution.set(width * renderer.getPixelRatio(), height * renderer.getPixelRatio());
  camera.aspect = width / height;
  camera.position.z = width < height ? 9 * (height / width) : 9;
  camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(stage);
resize();

let lastFrame = 0;
let lastClock = 0;
let frames = 0;
function frame(now) {
  requestAnimationFrame(frame);
  const running = runs.filter(run => run.status === 'running');
  const fps = runs.some(run => run.run?.formal) || reducedMotion ? 10 : 30;
  if (document.hidden || now - lastFrame < 1000 / fps - 1) return;
  const dt = Math.min(0.1, (now - (lastFrame || now)) / 1000);
  lastFrame = now;
  frames++;

  cube.rotation.y += (reducedMotion ? 0 : running.length ? 0.22 : 0.08) * dt;
  // O brilho acompanha a média do último acerto das execuções em andamento (ou das visíveis).
  const accuracies = (running.length ? running : runs).map(run => [...run.checkpoints].reverse()
    .map(point => point.acerto_sozinho ?? point.acerto_validacao).find(value => typeof value === 'number'))
    .filter(value => typeof value === 'number');
  const lastAccuracy = accuracies.length ? accuracies.reduce((a, b) => a + b) / accuracies.length : null;
  const idle = runs.every(run => run.status === 'idle');
  const base = idle ? 0.35 : 0.9 + 1.6 * (lastAccuracy ?? 0.3);
  pulse = Math.max(0, pulse - dt * 0.8);
  const breathe = reducedMotion ? 0 : 0.08 * Math.sin(now / 900);
  const failed = !idle && runs.every(run => run.status === 'failed' || run.status === 'interrupted');
  // Acima de 1: só o núcleo e as bordas passam do limiar do brilho.
  coreMaterial.color.set(failed ? '#d24a6b' : '#e7b8f3').multiplyScalar(1.0 + 0.45 * base + pulse);
  core.scale.setScalar(0.8 + 0.25 * base + pulse * 0.5 + breathe);
  halo.scale.setScalar(0.7 + base * 0.25 + pulse * 0.6);
  halo.material.opacity = Math.min(0.85, 0.3 + base * 0.18 + pulse * 0.35);
  bloom.strength = 0.55 + pulse * 0.5;

  if (now - lastClock > 1000) {
    lastClock = now;
    drawBudgets();
  }
  composer.render();
}

applyState(await window.nextAi.liveState());
window.nextAi.onLiveState(applyState);
requestAnimationFrame(frame);

// Ganchos para o teste de fumaça.
window.__CUBE__ = {
  ready: true,
  snapshot: () => ({
    runs: runs.map(run => ({ status: run.status, percent: run.percent, checkpoints: run.checkpoints.length,
      stage: run.stage?.name ?? null, name: run.run?.name ?? null })),
    status: runs.at(-1)?.status, percent: runs.at(-1)?.percent, frames,
    checkpoints: runs.at(-1)?.checkpoints.length ?? 0, stage: runs.at(-1)?.stage?.name ?? null,
    panelText: document.querySelector('.layout').innerText,
  }),
};
