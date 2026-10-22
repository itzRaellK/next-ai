// Transforma os eventos de uma execução (experiments/live/*.jsonl) no estado mostrado pelo cubo.

const MAX_LOGS = 40;

function initialState() {
  return {
    run: null, status: 'idle', stage: null, progress: null,
    checkpoints: [], logs: [], summary: null, elapsed: 0,
  };
}

function format(value) {
  return typeof value === 'number' && !Number.isInteger(value) ? value.toFixed(2) : String(value);
}

function describe(metrics) {
  return Object.entries(metrics)
    .filter(([key]) => !['type', 't'].includes(key))
    .map(([key, value]) => `${key.replaceAll('_', ' ')} ${format(value)}`)
    .join(' · ');
}

function pushLog(state, t, text) {
  const logs = [...state.logs, { t, text }];
  return logs.slice(-MAX_LOGS);
}

function reduce(state, event, file = null) {
  const t = typeof event.t === 'number' ? event.t : state.elapsed;
  const next = { ...state, elapsed: Math.max(state.elapsed, t) };
  switch (event.type) {
    case 'start':
      return {
        ...initialState(), status: 'running', elapsed: t,
        run: {
          name: event.name, file, pid: event.pid ?? null, total: event.total ?? null,
          stages: event.stages ?? [], formal: Boolean(event.formal), uiOpen: Boolean(event.ui_open),
          budget_s: event.budget_s ?? null,
        },
        logs: [{ t, text: `início · ${event.name}` }],
      };
    case 'stage':
      return {
        ...next, stage: { index: event.index, count: event.count, name: event.name }, progress: null,
        logs: pushLog(state, t, `etapa ${event.index + 1} de ${event.count} · ${event.name}`),
      };
    case 'progress': {
      const { type, t: _, done, total, ...metrics } = event;
      return { ...next, progress: { done, total, metrics } };
    }
    case 'checkpoint': {
      const { type, t: _, ...metrics } = event;
      return { ...next, checkpoints: [...state.checkpoints, { t, ...metrics }], logs: pushLog(state, t, describe(metrics)) };
    }
    case 'log':
      return { ...next, logs: pushLog(state, t, event.text) };
    case 'end': {
      const { type, t: _, status, ...summary } = event;
      return {
        ...next, status: status === 'ok' ? 'done' : 'failed', summary,
        logs: pushLog(state, t, `fim · ${status}${Object.keys(summary).length ? ` · ${describe(summary)}` : ''}`),
      };
    }
    default:
      return next;
  }
}

// Percentual geral: etapas concluídas mais a fração da etapa atual.
function percent(state) {
  if (state.status === 'done') return 100;
  const count = state.stage?.count || state.run?.stages?.length || 0;
  const fraction = state.progress?.total ? state.progress.done / state.progress.total : 0;
  if (!count) return Math.round(100 * fraction);
  const index = state.stage?.index ?? 0;
  return Math.min(99, Math.round((100 * (index + fraction)) / count));
}

module.exports = { initialState, reduce, percent, describe };
