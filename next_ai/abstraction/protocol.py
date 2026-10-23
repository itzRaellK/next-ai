"""Protocolo de avaliação do plano 04 (passo 2), fixado antes de qualquer treino.

Todo aprendiz, seja a referência com unidades fixas ou o motor de formação de
unidades, passa pelas mesmas fases, com as mesmas tarefas e o mesmo orçamento:

1. Treino principal: experiências da origem "train", só com famílias de treino.
2. Poucos exemplos: para cada família reservada, a partir do mesmo ponto salvo,
   mede-se quantas demonstrações são necessárias para dominá-la.
3. Mudança de regra: quantas demonstrações para readaptar as famílias afetadas
   e quanto se perde nas famílias não afetadas (retenção).

Na avaliação, uma tarefa só conta como resolvida com no máximo `eval_step_factor`
vezes os passos do plano mínimo; durante o aprendizado, o limite é MAX_STEPS.

A avaliação usa sempre a origem "external", que nenhum aprendiz ou currículo
recebe para aprender. A regra de decisão de H1 está em `decide` e não deve ser
alterada depois que existirem resultados.
"""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import platform
import random
import subprocess
import sys
import time
from typing import Callable, Protocol

from next_ai.abstraction.world import (
    FAMILIES, MAX_STEPS, RULE_CHANGES, WORLD_VERSION, Rules, Vocabulary, World, action_event, counterfactual, rollout,
    sample_tasks, solve, solve_from,
)


ROOT = Path(__file__).resolve().parents[2]
RESERVED_GROUPS = ("new_combination", "chain3", "new_mechanism", "new_pattern")
DIAGNOSTIC_GROUPS = ("new_pairing",)  # medidos e relatados, fora da regra de decisão
# Semente externa de desenvolvimento: já vista pelo agente que desenvolve (decisão 017).
# A comparação formal usa outra, escolhida por um avaliador separado após o congelamento.
DEVELOPMENT_EXTERNAL_SEED = 0


class Learner(Protocol):
    """O que todo aprendiz precisa oferecer. Ele só vê e produz IDs inteiros."""

    def act(self, observed: list[int]) -> list[int]:
        """Recebe o episódio até agora e devolve uma ação: [ação, alvo] ou [ação, alvo, chave]."""

    def learn(self, attempt: list[int], demonstration: list[int], corrections: list = ()) -> None:
        """Aprende com a própria tentativa, a demonstração e as correções do professor.

        `corrections` traz, para cada estado visitado na tentativa, o par
        (posição na tentativa, IDs da ação do plano mínimo a partir dali).
        Todos os aprendizes recebem a mesma informação (decisão 019).
        """

    def snapshot(self) -> object:
        """Estado completo, para medir cada família reservada a partir do mesmo ponto."""

    def restore(self, state: object) -> None: ...


@dataclass(frozen=True)
class ProtocolConfig:
    train_experiences: int = 4000
    checkpoint_every: int = 500
    eval_tasks_per_family: int = 50
    eval_step_factor: int = 2  # na avaliação, até 2x os passos do plano mínimo
    mastery: float = 0.9
    shots: tuple = (0, 1, 2, 4, 8, 16, 32, 64)
    rule_change: str = "door-push"
    time_limit_s: float = 3600.0
    vram_limit_bytes: int = int(4.5 * 1024 ** 3)
    vocab_seed: int = 0
    external_seed: int = DEVELOPMENT_EXTERNAL_SEED  # o mesmo conjunto para todas as execuções comparadas


class BudgetExceeded(RuntimeError):
    pass


def decode_action(vocab: Vocabulary, ids: list[int]) -> tuple | None:
    """IDs -> ação legível; None quando o aprendiz produz algo malformado."""
    if not isinstance(ids, (list, tuple)) or len(ids) not in (2, 3):
        return None
    try:
        symbols = vocab.decode(list(ids))
    except (KeyError, TypeError):
        return None
    if not symbols[0].startswith("act:") or not all(symbol.startswith("obj:") for symbol in symbols[1:]):
        return None
    return (symbols[0][4:], *(int(symbol[4:]) for symbol in symbols[1:]))


def run_episode(learner: Learner, task, vocab: Vocabulary, rules: Rules, max_steps: int = MAX_STEPS) -> tuple[list[int], bool]:
    world = World(task, rules, max_steps)
    observed = vocab.encode(world.reset())
    while not world.done:
        action = decode_action(vocab, learner.act(list(observed)))
        observed += vocab.encode(world.step(action) if action else world.fail_step())
    return observed, world.success


def attempt_with_corrections(learner: Learner, task, vocab: Vocabulary, rules: Rules,
                             max_steps: int = MAX_STEPS) -> tuple[list[int], list]:
    """Tentativa do aprendiz e, em cada estado visitado, a ação que o professor tomaria."""
    world = World(task, rules, max_steps)
    observed = vocab.encode(world.reset())
    corrections = []
    while not world.done:
        plan = solve_from(world)
        if plan:
            corrections.append((len(observed), vocab.encode([action_event(plan[0])])))
        action = decode_action(vocab, learner.act(list(observed)))
        observed += vocab.encode(world.step(action) if action else world.fail_step())
    return observed, corrections


def demonstration(task, vocab: Vocabulary, rules: Rules) -> list[int]:
    events, _ = rollout(task, solve(task, rules), rules)
    return vocab.encode(events)


def peak_ram_bytes() -> int:
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
                (name, ctypes.c_size_t) for name in (
                    "PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage",
                    "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]

        counters = Counters()
        counters.cb = ctypes.sizeof(Counters)
        kernel32 = ctypes.windll.kernel32
        kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        kernel32.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
        kernel32.K32GetProcessMemoryInfo(kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb)
        return int(counters.PeakWorkingSetSize)
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024


def peak_vram_bytes() -> dict:
    """Picos do alocador do PyTorch; não inclui o contexto CUDA (~centenas de MB)."""
    torch = sys.modules.get("torch")
    if torch is None or not torch.cuda.is_available() or not torch.cuda.is_initialized():
        return {"allocated": 0, "reserved": 0}
    return {"allocated": int(torch.cuda.max_memory_allocated()), "reserved": int(torch.cuda.max_memory_reserved())}


CODE_PATHS = ("next_ai", "scripts", "tests", "desktop", "requirements.txt", "requirements-cuda.txt")


def code_version() -> dict:
    def git(*args):
        result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
        return result.stdout.strip() if result.returncode == 0 else None
    # Só o código conta: resultados (experiments/) e documentos mudam durante as execuções
    # e não alteram o que roda. A lista mostra o que difere do commit.
    status = git("status", "--porcelain", "--", *CODE_PATHS)
    files = status.splitlines() if status else []
    return {"commit": git("rev-parse", "HEAD"), "dirty": bool(files) if status is not None else None,
            "dirty_files": files[:50]}


def machine_info() -> dict:
    """Onde a execução rodou. Tempos só são comparáveis na mesma máquina e no mesmo dispositivo."""
    info = {"host": platform.node(), "os": platform.platform(), "cpu": platform.processor(),
            "cpu_count": os.cpu_count(), "python": platform.python_version()}
    torch = sys.modules.get("torch")
    if torch is not None:
        info.update(torch=torch.__version__, cuda=torch.version.cuda, hip=getattr(torch.version, "hip", None),
                    threads=torch.get_num_threads())
        if torch.cuda.is_available():
            info["gpu"] = torch.cuda.get_device_name(0)
    return info


class _TimedLearner:
    """Mede o tempo gasto agindo e aprendendo, sem mudar nada no aprendiz (decisão 025, parecer do revisor)."""

    def __init__(self, learner: Learner):
        self.learner = learner
        self.act_s = 0.0
        self.learn_s = 0.0

    def act(self, observed: list[int]) -> list[int]:
        began = time.perf_counter()
        try:
            return self.learner.act(observed)
        finally:
            self.act_s += time.perf_counter() - began

    def learn(self, attempt: list[int], demonstration: list[int], corrections: list = ()) -> None:
        began = time.perf_counter()
        try:
            self.learner.learn(attempt, demonstration, corrections)
        finally:
            self.learn_s += time.perf_counter() - began

    def snapshot(self) -> object:
        return self.learner.snapshot()

    def restore(self, state: object) -> None:
        self.learner.restore(state)


class _Run:
    """Conta experiências e passos e interrompe quando o orçamento estoura."""

    def __init__(self, learner: Learner, config: ProtocolConfig):
        self.learner, self.config = learner, config
        self.vocab = Vocabulary(config.vocab_seed)
        self.started = time.perf_counter()
        self.experiences = 0
        self.env_steps = 0
        self.teacher_queries = 0  # correções do professor entregues: também são informação e custo
        self.demonstration_tokens = 0  # tokens supervisionados: demonstrações completas
        self.correction_tokens = 0     # e ações corretas entregues nas correções

    def check_budget(self):
        if time.perf_counter() - self.started > self.config.time_limit_s:
            raise BudgetExceeded("tempo")
        if peak_vram_bytes()["reserved"] > self.config.vram_limit_bytes:
            raise BudgetExceeded("vram")

    def experience(self, task, rules: Rules):
        attempt, corrections = attempt_with_corrections(self.learner, task, self.vocab, rules)
        demo = demonstration(task, self.vocab, rules)
        self.learner.learn(attempt, demo, corrections)
        self.experiences += 1
        self.env_steps += len(attempt)
        self.teacher_queries += len(corrections)
        self.demonstration_tokens += len(demo)
        self.correction_tokens += sum(len(action) for _, action in corrections)
        self.check_budget()

    def success(self, tasks, rules: Rules) -> float:
        """Dominar é resolver com poucos passos: o acaso não passa nesse limite."""
        factor = self.config.eval_step_factor
        wins = sum(run_episode(self.learner, task, self.vocab, rules, factor * len(solve(task, rules)))[1] for task in tasks)
        self.check_budget()
        return wins / len(tasks)


def external_tasks(config: ProtocolConfig, group: str, family: str) -> list:
    return sample_tasks(group, config.eval_tasks_per_family, config.external_seed, "external", [family])


def counterfactual_score(run: "_Run", tasks: list, rules: Rules) -> dict:
    """Diagnóstico: acerto na tarefa e no gêmeo em que só muda a chave compatível."""
    outcomes = {"ambas": 0, "so_original": 0, "so_gemea": 0, "nenhuma": 0}
    for task in tasks:
        twin = counterfactual(task)
        if twin is None:
            continue
        original, swapped = run.success([task], rules), run.success([twin], rules)
        key = "ambas" if original and swapped else "so_original" if original else "so_gemea" if swapped else "nenhuma"
        outcomes[key] += 1
    total = sum(outcomes.values())
    return {"pairs": total, **{key: value / total for key, value in outcomes.items()}} if total else {"pairs": 0}


def _shots_to_mastery(run: _Run, group: str, families: list[str], rules: Rules, seed: int) -> dict:
    """Dá demonstrações até cada marco de `shots` e mede o acerto externo."""
    config = run.config
    evaluation = [task for family in families for task in external_tasks(config, group, family)]
    adaptation = sample_tasks(group, max(config.shots), seed, "adaptation", families)
    curve, given = {}, 0
    for shots in config.shots:
        while given < shots:
            run.experience(adaptation[given], rules)
            given += 1
        curve[shots] = run.success(evaluation, rules)
        if curve[shots] >= config.mastery:
            return {"success": curve, "e90": shots}
    return {"success": curve, "e90": None}


PROTOCOL_STAGES = ["Treino principal", "Poucos exemplos", "Mudança de regra"]


def run_protocol(make_learner: Callable[[int], Learner], name: str, seed: int, config: ProtocolConfig = ProtocolConfig(),
                 learner_config: dict | None = None, live=None) -> dict:
    """Executa todas as fases para uma semente e devolve o registro da execução.

    `live` (um `next_ai.live.LiveRun`) recebe o progresso para o cubo ao vivo.
    """
    random.seed(seed)
    learner = make_learner(seed)
    timed = _TimedLearner(learner)
    run = _Run(timed, config)
    phases, mark = {}, time.perf_counter()

    def phase(name: str) -> None:
        nonlocal mark
        now = time.perf_counter()
        phases[name] = round(now - mark, 2)
        mark = now
    rules = Rules.default()
    record = {
        "learner": name, "learner_config": learner_config or {}, "seed": seed, "protocol": asdict(config),
        "code": code_version(), "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "machine": machine_info(),
        "status": "ok", "world_version": WORLD_VERSION, "curve": {}, "few_shot": {}, "rule_change": {},
        "external_role": "desenvolvimento" if config.external_seed == DEVELOPMENT_EXTERNAL_SEED else "final",
        "ui_open": bool(live and live.ui_open),
    }
    validation = sample_tasks("train", 2 * len(FAMILIES["train"]), seed, "validation")
    try:
        training = sample_tasks("train", config.train_experiences, seed, "train")
        if live:
            live.stage(0)
        for index, task in enumerate(training, 1):
            run.experience(task, rules)
            if live:
                live.progress(index, len(training))
            if index % config.checkpoint_every == 0 or index == len(training):
                record["curve"][index] = run.success(validation, rules)
                if live:
                    live.checkpoint(experiencias=index, acerto_validacao=record["curve"][index])
        phase("treino")
        record["train_success"] = run.success(
            [task for family in FAMILIES["train"] for task in external_tasks(config, "train", family)], rules)
        record["counterfactual"] = counterfactual_score(
            run, [task for family in FAMILIES["train"] for task in external_tasks(config, "train", family)], rules)
        trained = learner.snapshot()
        phase("avaliacao_treino")
        if live:
            live.log(f"acerto externo no treino: {record['train_success']:.2f}")
            live.stage(1)
        families = [(group, family) for group in RESERVED_GROUPS + DIAGNOSTIC_GROUPS for family in FAMILIES[group]]
        for index, (group, family) in enumerate(families, 1):
            learner.restore(trained)
            # Grupos repetem nomes de família (new_pattern e new_pairing usam as de treino): a chave inclui o grupo.
            record["few_shot"][f"{group}/{family}"] = {"group": group, "family": family,
                                                       **_shots_to_mastery(run, group, [family], rules, seed)}
            if live:
                live.progress(index, len(families))
                live.log(f"{group}/{family}: E90 = {record['few_shot'][f'{group}/{family}']['e90']}")

        phase("poucos_exemplos")
        if live:
            live.stage(2)
        learner.restore(trained)
        changed = Rules.default().changed(config.rule_change)
        kinds = set(RULE_CHANGES[config.rule_change])
        affected = [family for family in FAMILIES["train"] if kinds & set(family.split(":")[1].split(">"))]
        unaffected = [family for family in FAMILIES["train"] if family not in affected]
        record["rule_change"] = {"affected": affected, **_shots_to_mastery(run, "train", affected, changed, seed)}
        record["retention"] = run.success(
            [task for family in unaffected for task in external_tasks(config, "train", family)], changed)
        phase("mudanca_de_regra")
    except BudgetExceeded as exceeded:
        record["status"] = f"orcamento excedido: {exceeded}"
        phase("interrompida")
    total = time.perf_counter() - run.started
    # Tempo por fase e por tipo de trabalho; "outro" é o mundo, o professor e a contagem do próprio protocolo.
    record["timing"] = {"phases_s": phases, "act_s": round(timed.act_s, 2), "learn_s": round(timed.learn_s, 2),
                        "other_s": round(total - timed.act_s - timed.learn_s, 2)}
    record["supervision"] = {"demonstrations": run.experiences, "demonstration_tokens": run.demonstration_tokens,
                             "corrections": run.teacher_queries, "correction_tokens": run.correction_tokens}
    record.update({
        "duration_s": round(time.perf_counter() - run.started, 3), "experiences": run.experiences,
        "env_steps": run.env_steps, "teacher_queries": run.teacher_queries, "peak_ram_bytes": peak_ram_bytes(), "peak_vram_bytes": peak_vram_bytes(),
    })
    if live:
        live.end(record["status"], acerto_treino=record.get("train_success"), retencao=record.get("retention"),
                 duracao_s=record["duration_s"])
    return record


def save_record(record: dict, directory: Path | None = None) -> Path:
    """Grava em experiments/<versão do mundo>/runs, separando resultados de ambientes diferentes."""
    directory = directory or ROOT / "experiments" / record["world_version"] / "runs"
    directory.mkdir(parents=True, exist_ok=True)
    stamp = record["started_at"].replace(":", "").replace("-", "")
    path = directory / f"{stamp}-{record['learner']}-seed{record['seed']}.json"
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return path


# ---------------------------------------------------------------------------
# Regra de decisão de H1, registrada antes de qualquer resultado.

@dataclass(frozen=True)
class DecisionRule:
    min_seeds: int = 5
    efficiency_ratio: float = 0.5     # o dinâmico precisa de no máximo metade das demonstrações
    min_groups: int = 3               # em pelo menos 3 dos 4 grupos reservados
    max_cost_ratio: float = 2.0       # tempo total de no máximo o dobro da referência
    retention_tolerance: float = 0.05
    baseline_mastery: float = 0.9     # sem referência competente não há comparação
    bootstrap: int = 2000
    confidence: float = 0.95


def _group_score(record: dict, group: str) -> float:
    """Média geométrica de (demonstrações até dominar + 1); não dominar conta como 2 x máximo."""
    censored = 2 * max(record["protocol"]["shots"])
    values = [entry["e90"] if entry["e90"] is not None else censored
              for entry in record["few_shot"].values() if entry["group"] == group]
    return math.exp(sum(math.log(value + 1) for value in values) / len(values))


def _geomean(values: list[float]) -> float:
    return math.exp(sum(math.log(value) for value in values) / len(values))


def _reached(records: list[dict], group: str) -> float:
    entries = [entry for record in records for entry in record["few_shot"].values() if entry["group"] == group]
    return sum(entry["e90"] is not None for entry in entries) / len(entries)


def decide(baseline: list[dict], dynamic: list[dict], rule: DecisionRule = DecisionRule(), seed: int = 0) -> dict:
    """Confirma, refuta ou declara H1 inconclusiva. A referência deve ser a mais forte disponível.

    As execuções são pareadas por semente: a mesma semente gera as mesmas
    tarefas de treino para os dois aprendizes, e a reamostragem sorteia pares.
    """
    reasons = []
    base_seeds = {record["seed"] for record in baseline}
    dyn_seeds = {record["seed"] for record in dynamic}
    for label, records, seeds in (("referência", baseline, base_seeds), ("dinâmico", dynamic, dyn_seeds)):
        if len(seeds) < rule.min_seeds or len(seeds) != len(records):
            reasons.append(f"{label}: menos de {rule.min_seeds} sementes distintas")
        if any(record["status"] != "ok" for record in records):
            reasons.append(f"{label}: execução incompleta ou fora do orçamento")
    if base_seeds != dyn_seeds:
        reasons.append("as sementes dos dois aprendizes não formam pares")
    if reasons:
        return {"verdict": "invalido", "reasons": reasons}
    baseline_train = sum(record["train_success"] for record in baseline) / len(baseline)
    if baseline_train < rule.baseline_mastery:
        return {"verdict": "invalido", "reasons": [f"referência não domina o treino ({baseline_train:.2f})"]}

    by_seed_base = {record["seed"]: record for record in baseline}
    by_seed_dyn = {record["seed"]: record for record in dynamic}
    seeds = sorted(base_seeds)
    rng = random.Random(seed)
    groups = {}
    for group in RESERVED_GROUPS:
        base = {s: _group_score(by_seed_base[s], group) for s in seeds}
        dyn = {s: _group_score(by_seed_dyn[s], group) for s in seeds}
        ratio = _geomean(list(dyn.values())) / _geomean(list(base.values()))
        samples = []
        for _ in range(rule.bootstrap):
            chosen = rng.choices(seeds, k=len(seeds))
            samples.append(_geomean([dyn[s] for s in chosen]) / _geomean([base[s] for s in chosen]))
        samples.sort()
        tail = (1 - rule.confidence) / 2
        low, high = samples[int(tail * rule.bootstrap)], samples[int((1 - tail) * rule.bootstrap) - 1]
        if ratio <= rule.efficiency_ratio and high < 1:
            outcome = "vantagem"
        elif low > rule.efficiency_ratio:
            outcome = "sem vantagem"
        else:
            outcome = "inconclusivo"
        groups[group] = {"ratio": ratio, "interval": (low, high), "outcome": outcome,
                         "reached": {"referencia": _reached(baseline, group), "dinamico": _reached(dynamic, group)}}

    advantages = sum(entry["outcome"] == "vantagem" for entry in groups.values())
    without = sum(entry["outcome"] == "sem vantagem" for entry in groups.values())
    cost = (sum(r["duration_s"] for r in dynamic) / len(dynamic)) / (sum(r["duration_s"] for r in baseline) / len(baseline))
    retention_gap = sum(r["retention"] for r in dynamic) / len(dynamic) - sum(r["retention"] for r in baseline) / len(baseline)
    summary = {"groups": groups, "cost_ratio": cost, "retention_gap": retention_gap}

    if without > len(RESERVED_GROUPS) - rule.min_groups:
        return {"verdict": "refutada", "reasons": ["sem vantagem suficiente em grupos demais"], **summary}
    if advantages < rule.min_groups:
        return {"verdict": "inconclusiva", "reasons": ["vantagem não demonstrada em grupos suficientes"], **summary}
    if cost > rule.max_cost_ratio:
        return {"verdict": "inconclusiva", "reasons": [
            f"custo {cost:.1f}x a referência; repetir contra uma referência com processamento equiparado"], **summary}
    if retention_gap < -rule.retention_tolerance:
        return {"verdict": "refutada", "reasons": ["a vantagem vem com perda de retenção"], **summary}
    return {"verdict": "confirmada", "reasons": [], **summary}
