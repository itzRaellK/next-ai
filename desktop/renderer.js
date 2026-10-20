// Cubo ao vivo: vidro escuro fosco (~70% opaco), bordas em degradê lilás-rosa e
// núcleo de luz que acompanha a execução. As informações ficam no painel ao lado.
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
// Painel ao lado

const STATUS_LABEL = {
  idle: 'AGUARDANDO', running: 'EM EXECUÇÃO', done: 'CONCLUÍDO', failed: 'FALHOU', interrupted: 'INTERROMPIDO',
};
const METRIC_LABEL = {
  acerto_sozinho: 'acerto sozinho', acerto_com_historico: 'acerto com histórico', acerto_validacao: 'acerto na validação',
  perda_acao: 'perda nas ações', experiencias: 'experiências', falhas: 'falhas', erro_mais_comum: 'erro mais comum',
};
const CURVE_COLORS = ['#cbb3ff', '#e0708f', '#8fd3ff'];
const label = key => METRIC_LABEL[key] || key.replaceAll('_', ' ');
const fmt = value => (typeof value === 'number' ? (Number.isInteger(value) ? value.toLocaleString('pt-BR') : value.toFixed(2)) : String(value ?? '—'));
const clock = seconds => `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(Math.floor(seconds % 60)).padStart(2, '0')}`;

let state = { status: 'idle', checkpoints: [], logs: [], percent: 0, elapsed: 0 };
let stateReceivedAt = performance.now();
let pulse = 0;

function elapsedNow() {
  const extra = state.status === 'running' ? (performance.now() - stateReceivedAt) / 1000 : 0;
  return (state.elapsed || 0) + extra;
}

function curveKeys() {
  const keys = [...new Set(state.checkpoints.flatMap(point => Object.keys(point)))].filter(key => key !== 't');
  return keys.filter(key => state.checkpoints.some(p => typeof p[key] === 'number')
    && state.checkpoints.every(p => typeof p[key] !== 'number' || (p[key] >= 0 && p[key] <= 1)));
}

function drawChart() {
  const chart = $('#chart');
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
  const keys = curveKeys().slice(0, 3);
  keys.forEach((key, index) => {
    const points = state.checkpoints.filter(point => typeof point[key] === 'number');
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
  $('#legend').replaceChildren(...keys.map((key, index) => {
    const item = document.createElement('span');
    const dot = document.createElement('i');
    dot.style.background = CURVE_COLORS[index];
    item.append(dot, label(key));
    return item;
  }));
  if (!keys.length) $('#legend').textContent = 'as curvas aparecem no primeiro ponto de verificação';
}

function drawPanel() {
  const failed = state.status === 'failed' || state.status === 'interrupted';
  $('#status').textContent = STATUS_LABEL[state.status] || state.status;
  $('#status').classList.toggle('failed', failed);
  $('#run').textContent = state.run ? `${state.run.name}${state.run.formal ? ' · comparação formal' : ''}` : 'nenhuma execução';
  $('#stage-name').textContent = state.stage ? `Etapa ${state.stage.index + 1} de ${state.stage.count} · ${state.stage.name}` : '—';
  $('#percent').textContent = state.status === 'idle' ? '—' : `${state.percent}%`;
  $('#bar').style.width = `${state.status === 'idle' ? 0 : state.percent}%`;
  const rows = Object.entries(state.checkpoints.at(-1) || {}).filter(([key]) => key !== 't');
  if (state.progress) rows.unshift(['avanço', `${fmt(state.progress.done)} / ${fmt(state.progress.total)}`]);
  $('#metrics').replaceChildren(...rows.flatMap(([key, value]) => {
    const dt = document.createElement('dt');
    const dd = document.createElement('dd');
    dt.textContent = label(key);
    dd.textContent = fmt(value);
    return [dt, dd];
  }));
  $('#log').replaceChildren(...state.logs.slice(-14).map(entry => {
    const li = document.createElement('li');
    const time = document.createElement('time');
    time.textContent = clock(entry.t);
    li.append(time, entry.text);
    li.title = entry.text;
    return li;
  }));
  drawChart();
  $('#interrupt').hidden = state.status !== 'running';
}

function drawClock() {
  $('#clock').textContent = state.run ? `${clock(elapsedNow())} de ${clock(BUDGET_S)} do orçamento` : '';
}

function applyState(next) {
  const previous = state;
  state = next;
  stateReceivedAt = performance.now();
  drawPanel();
  drawClock();
  if (state.checkpoints.length > (previous.checkpoints?.length || 0)) pulse = 1;
  else if (state.stage?.index !== previous.stage?.index || state.status !== previous.status) pulse = 0.6;
}

// ---------------------------------------------------------------------------
// Controles

$('#minimize').addEventListener('click', () => window.nextAi.windowAction('minimize'));
$('#close').addEventListener('click', () => window.nextAi.windowAction('close'));
$('#interrupt').addEventListener('click', async event => {
  const button = event.currentTarget;
  if (!button.classList.contains('armed')) {
    button.classList.add('armed');
    button.textContent = 'Confirmar?';
    setTimeout(() => { button.classList.remove('armed'); button.textContent = 'Interromper'; }, 3000);
    return;
  }
  button.classList.remove('armed');
  button.textContent = 'Interromper';
  await window.nextAi.interrupt();
});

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
  const fps = state.run?.formal || reducedMotion ? 10 : 30;
  if (document.hidden || now - lastFrame < 1000 / fps - 1) return;
  const dt = Math.min(0.1, (now - (lastFrame || now)) / 1000);
  lastFrame = now;
  frames++;

  cube.rotation.y += (reducedMotion ? 0 : state.status === 'running' ? 0.22 : 0.08) * dt;
  const lastAccuracy = [...state.checkpoints].reverse()
    .map(point => point.acerto_sozinho ?? point.acerto_validacao).find(value => typeof value === 'number');
  const base = state.status === 'idle' ? 0.35 : 0.9 + 1.6 * (lastAccuracy ?? 0.3);
  pulse = Math.max(0, pulse - dt * 0.8);
  const breathe = reducedMotion ? 0 : 0.08 * Math.sin(now / 900);
  const failed = state.status === 'failed' || state.status === 'interrupted';
  // Acima de 1: só o núcleo e as bordas passam do limiar do brilho.
  coreMaterial.color.set(failed ? '#d24a6b' : '#e7b8f3').multiplyScalar(1.0 + 0.45 * base + pulse);
  core.scale.setScalar(0.8 + 0.25 * base + pulse * 0.5 + breathe);
  halo.scale.setScalar(0.7 + base * 0.25 + pulse * 0.6);
  halo.material.opacity = Math.min(0.85, 0.3 + base * 0.18 + pulse * 0.35);
  bloom.strength = 0.55 + pulse * 0.5;

  if (now - lastClock > 1000) {
    lastClock = now;
    drawClock();
  }
  composer.render();
}

applyState(await window.nextAi.liveState());
window.nextAi.onLiveState(applyState);
requestAnimationFrame(frame);

// Ganchos para o teste de fumaça.
window.__CUBE__ = {
  ready: true,
  snapshot: () => ({ status: state.status, percent: state.percent, frames, checkpoints: state.checkpoints.length,
    stage: state.stage?.name ?? null, panelText: $('#panel').innerText }),
};
