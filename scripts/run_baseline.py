"""Executa o protocolo do plano 04 com a referência de unidades fixas.

Uma semente por execução, dentro do orçamento do protocolo (60 min, 4,5 GB de
VRAM). Com --quick, roda uma versão reduzida só para estimar custo e conferir
o funcionamento; esses registros não entram na decisão de H1.
"""

import argparse
from dataclasses import replace

from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.protocol import ROOT, ProtocolConfig, run_protocol, save_record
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
    args = parser.parse_args()

    protocol = QUICK if args.quick else ProtocolConfig()
    config = replace(BaselineConfig(), steps_per_experience=args.steps_per_experience,
                     recent_fraction=args.recent_fraction, use_corrections=args.dagger,
                     correction_fraction=args.correction_fraction)
    vocab = Vocabulary(protocol.vocab_seed)
    learner_config = config.to_dict()
    learner_config["parameters"] = TransformerLearner(vocab, config, 0).parameters()

    with LiveRun(f"protocolo-{TransformerLearner.name}-s{args.seed}", stages=PROTOCOL_STAGES,
                 formal=not args.quick) as live:
        record = run_protocol(lambda seed: TransformerLearner(vocab, config, seed), TransformerLearner.name,
                              args.seed, protocol, learner_config, live)
    record["quick"] = args.quick
    path = save_record(record, ROOT / "experiments" / record["world_version"] / "runs" / ("quick" if args.quick else ""))

    print(f"Estado: {record['status']}  duracao: {record['duration_s']:.0f} s  experiencias: {record['experiences']}"
          f"  consultas ao professor: {record['teacher_queries']}")
    print(f"Pesos: {learner_config['parameters']['total']}  RAM pico: {record['peak_ram_bytes'] / 2**20:.0f} MB"
          f"  VRAM pico reservada: {record['peak_vram_bytes']['reserved'] / 2**20:.0f} MB")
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
