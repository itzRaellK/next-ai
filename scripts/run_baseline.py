"""Executa o protocolo do plano 04 com a referência de unidades fixas.

Uma semente por execução, dentro do orçamento do protocolo (60 min, 4,5 GB de
VRAM). Com --quick, roda uma versão reduzida só para estimar custo e conferir
o funcionamento; esses registros não entram na decisão de H1. Com --memoria, roda
o controle com memória consultável (decisões 017 e 025).
"""

import argparse
from dataclasses import replace

from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.protocol import ROOT, ProtocolConfig, run_protocol, save_record
from next_ai.abstraction.retrieval_baseline import RetrievalConfig, RetrievalTransformerLearner
from next_ai.abstraction.protocol import PROTOCOL_STAGES
from next_ai.abstraction.world import Vocabulary
from next_ai.live import LiveRun


QUICK = ProtocolConfig(train_experiences=300, checkpoint_every=100, eval_tasks_per_family=5, shots=(0, 4, 16))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--steps-per-experience", type=int, default=BaselineConfig().steps_per_experience)
    parser.add_argument("--recent-fraction", type=float, default=BaselineConfig().recent_fraction)
    parser.add_argument("--dagger", action="store_true", help="aprender também com as correções do professor")
    parser.add_argument("--correction-fraction", type=float, default=BaselineConfig().correction_fraction)
    parser.add_argument("--memoria", action="store_true", help="controle com memória consultável")
    parser.add_argument("--neighbors", type=int, default=RetrievalConfig().neighbors)
    parser.add_argument("--experiences", type=int, help="treino principal (padrão do protocolo: 4.000)")
    parser.add_argument("--time-limit", type=float, help="segundos por execução (padrão do protocolo: 3.600)")
    parser.add_argument("--pasta", default="", help="subpasta de experiments/<versão>/runs")
    parser.add_argument("--external-seed", type=int,
                        help="semente do conjunto externo; a final vem do avaliador separado (decisões 017 e 025)")
    args = parser.parse_args()

    protocol = QUICK if args.quick else ProtocolConfig()
    if args.experiences:
        protocol = replace(protocol, train_experiences=args.experiences)
    if args.time_limit:
        protocol = replace(protocol, time_limit_s=args.time_limit)
    if args.external_seed is not None:
        protocol = replace(protocol, external_seed=args.external_seed)
    config = replace(BaselineConfig(), steps_per_experience=args.steps_per_experience,
                     recent_fraction=args.recent_fraction, use_corrections=args.dagger,
                     correction_fraction=args.correction_fraction)
    vocab = Vocabulary(protocol.vocab_seed)
    retrieval = RetrievalConfig(base=config, neighbors=args.neighbors)
    kind = RetrievalTransformerLearner if args.memoria else TransformerLearner
    learner_config = retrieval.to_dict() if args.memoria else config.to_dict()
    learner_config["parameters"] = TransformerLearner(vocab, config, 0).parameters()
    learners = []

    def make(seed):
        learners.append(RetrievalTransformerLearner(vocab, retrieval, seed) if args.memoria
                        else TransformerLearner(vocab, config, seed))
        return learners[-1]

    with LiveRun(f"protocolo-{kind.name}-s{args.seed}", stages=PROTOCOL_STAGES,
                 formal=not args.quick, budget_s=protocol.time_limit_s) as live:
        record = run_protocol(make, kind.name, args.seed, protocol, learner_config, live)
    record["quick"] = args.quick
    if args.memoria:
        record["retrieval"] = learners[-1].summary()
    path = save_record(record, ROOT / "experiments" / record["world_version"] / "runs" / args.pasta
                       / ("quick" if args.quick else ""))

    print(f"Estado: {record['status']}  duracao: {record['duration_s']:.0f} s  experiencias: {record['experiences']}"
          f"  consultas ao professor: {record['teacher_queries']}")
    print(f"Pesos: {learner_config['parameters']['total']}  RAM pico: {record['peak_ram_bytes'] / 2**20:.0f} MB"
          f"  VRAM pico reservada: {record['peak_vram_bytes']['reserved'] / 2**20:.0f} MB")
    if args.memoria:
        print("Memoria:", record["retrieval"])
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
