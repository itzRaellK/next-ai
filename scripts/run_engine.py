"""Executa o protocolo do plano 04 com o motor de formação de abstrações.

Variantes: isolado (padrão), acoplado ao Transformer de referência (--acoplado) e
as ablações sem relações (--sem-relacoes) e sem face experimental (--sem-evidencia).
Com --mmn, acrescenta a Rede Morfogênica de Memória do plano 08: ligacoes (B, só
registra), recuperacao (C), reorganizacao (D) ou procedimentos (E).
Com --quick, roda uma versão reduzida só para conferir o funcionamento; esses
registros não entram na decisão de H1.
"""

import argparse
from dataclasses import replace

from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
from next_ai.abstraction.memory import CONFIGURATIONS, MorphogenicMemory
from next_ai.abstraction.protocol import PROTOCOL_STAGES, ROOT, ProtocolConfig, run_protocol, save_record
from next_ai.abstraction.world import Vocabulary
from next_ai.live import LiveRun


QUICK = ProtocolConfig(train_experiences=300, checkpoint_every=100, eval_tasks_per_family=5, shots=(0, 4, 16))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--acoplado", action="store_true", help="usar o Transformer quando nenhuma unidade for confiável")
    parser.add_argument("--sem-relacoes", action="store_true")
    parser.add_argument("--sem-evidencia", action="store_true")
    parser.add_argument("--mmn", choices=sorted(CONFIGURATIONS), help="camada de memória do plano 08")
    parser.add_argument("--pasta", default="", help="subpasta de experiments/<versão>/runs (ex.: mmn)")
    parser.add_argument("--experiences", type=int, help="treino principal (padrão do protocolo: 4.000)")
    parser.add_argument("--time-limit", type=float, help="segundos por execução (padrão do protocolo: 3.600)")
    parser.add_argument("--external-seed", type=int,
                        help="semente do conjunto externo; a final vem do avaliador separado (decisões 017 e 025)")
    parser.add_argument("--correction-fraction", type=float, default=0.9, help="DAgger da rede acoplada")
    args = parser.parse_args()

    protocol = QUICK if args.quick else ProtocolConfig()
    if args.experiences:
        protocol = replace(protocol, train_experiences=args.experiences)
    if args.time_limit:
        protocol = replace(protocol, time_limit_s=args.time_limit)
    if args.external_seed is not None:
        protocol = replace(protocol, external_seed=args.external_seed)
    config = EngineConfig(relations=not args.sem_relacoes, evidence=not args.sem_evidencia,
                          fallback="transformer" if args.acoplado else "explore")
    net_config = replace(BaselineConfig(), recent_fraction=0.5, use_corrections=True,
                         correction_fraction=args.correction_fraction)
    vocab = Vocabulary(protocol.vocab_seed)

    def make(seed):
        net = TransformerLearner(vocab, net_config, seed) if args.acoplado else None
        memory = MorphogenicMemory(replace(CONFIGURATIONS[args.mmn], seed=seed)) if args.mmn else None
        return AbstractionEngine(vocab, config, seed, net, memory)

    learners = []

    def tracked(seed):
        learners.append(make(seed))
        return learners[-1]

    name = make(0).name
    learner_config = {"engine": config.to_dict(), "net": net_config.to_dict() if args.acoplado else None,
                      "mmn": CONFIGURATIONS[args.mmn].to_dict() if args.mmn else None}
    with LiveRun(f"protocolo-{name}-s{args.seed}", stages=PROTOCOL_STAGES, formal=not args.quick,
                 budget_s=protocol.time_limit_s) as live:
        record = run_protocol(tracked, name, args.seed, protocol, learner_config, live)
    engine = learners[-1]
    record["quick"] = args.quick
    record["library"] = {"units": len(engine.units), "archived": len(engine.archive), "stats": engine.stats,
                         "top": engine.describe(vocab, 40)}
    if engine.mmn is not None:
        record["mmn"] = engine.mmn.summary(vocab)
    path = save_record(record, ROOT / "experiments" / record["world_version"] / "runs" / args.pasta
                       / ("quick" if args.quick else ""))

    print(f"Estado: {record['status']}  duracao: {record['duration_s']:.0f} s  experiencias: {record['experiences']}"
          f"  consultas ao professor: {record['teacher_queries']}")
    print(f"Biblioteca: {len(engine.units)} unidades, {len(engine.archive)} no arquivo, {engine.stats}")
    if engine.mmn is not None:
        print("MMN:", {key: record["mmn"][key] for key in ("graph", "stats", "costs", "procedures")})
    print("Curva em validacao:", {k: round(v, 2) for k, v in record["curve"].items()})
    if "train_success" in record:
        print(f"Acerto externo no treino: {record['train_success']:.2f}")
        groups = {}
        for entry in record["few_shot"].values():
            groups.setdefault(entry["group"], []).append(entry["e90"])
        for group, values in groups.items():
            print(f"  {group:16} E90 por familia: {values}")
        print("Mudanca de regra E90:", record["rule_change"].get("e90"), " retencao:", round(record.get("retention", 0), 2))
    print("Registro:", path)


if __name__ == "__main__":
    main()
