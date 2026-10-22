"""Roda a comparação de H1 inteira numa máquina: 4 aprendizes x sementes, com a emenda da decisão 025.

Aprendizes: Transformer (C + DAgger 0,9), Transformer com memória consultável,
motor de abstrações isolado e motor acoplado ao Transformer. Todos com o mesmo
protocolo: até 16.000 experiências e até 90 minutos por execução.

Cada execução é um processo separado (os scripts de sempre), com o registro em
experiments/<versão>/runs/h1-<máquina>/. Execuções já gravadas com sucesso são
puladas: interrompido, basta rodar o mesmo comando de novo.

Sem --external-seed, usa o conjunto externo de desenvolvimento: é um ensaio, não
a avaliação formal (decisões 017 e 025). Os mesmos comandos em outra máquina
dão o benchmark entre elas.

    python -m scripts.run_h1 --maquina trabalho
    python -m scripts.run_h1 --maquina casa

Com --rapido, roda o protocolo reduzido (300 experiências, 5 tarefas por família):
uns 15 minutos para os 4 aprendizes. Serve de benchmark de velocidade entre as
máquinas e de conferência de ponta a ponta; não diz nada sobre H1.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import subprocess
import sys
import time

from next_ai.abstraction.protocol import ROOT, code_version, machine_info
from next_ai.abstraction.world import WORLD_VERSION

DAGGER = ["--dagger", "--recent-fraction", "0.5", "--correction-fraction", "0.9"]
LEARNERS = {
    # nome no registro: (script, opções)
    "motor": ("scripts.run_engine", []),
    "motor-transformer": ("scripts.run_engine", ["--acoplado"]),
    "transformer-fixo": ("scripts.run_baseline", DAGGER),
    "transformer-memoria": ("scripts.run_baseline", DAGGER + ["--memoria"]),
}


def done(directory, learner: str, seed: int) -> bool:
    for path in directory.glob(f"*-{learner}-seed{seed}.json"):
        if json.loads(path.read_text(encoding="utf-8")).get("status") == "ok":
            return True
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--maquina", required=True, help="rótulo da máquina: trabalho, casa...")
    parser.add_argument("--seeds", default="0,1,2,3,4")
    parser.add_argument("--learners", default=",".join(LEARNERS))
    parser.add_argument("--experiences", type=int, default=16000)
    parser.add_argument("--time-limit", type=float, default=5400.0)
    parser.add_argument("--external-seed", type=int)
    parser.add_argument("--rapido", action="store_true", help="protocolo reduzido: benchmark curto, sem valor para H1")
    parser.add_argument("--parallel", type=int, default=1, help="processos simultâneos (tempos só se comparam com o mesmo valor)")
    args = parser.parse_args()

    folder = f"h1-{args.maquina}"
    directory = ROOT / "experiments" / WORLD_VERSION / "runs" / folder / ("quick" if args.rapido else "")
    logs = directory / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    seeds = [int(s) for s in args.seeds.split(",")]
    learners = args.learners.split(",")
    common = ["--time-limit", str(args.time_limit), "--pasta", folder]
    common += ["--quick"] if args.rapido else ["--experiences", str(args.experiences)]
    if args.external_seed is not None:
        common += ["--external-seed", str(args.external_seed)]
    # Por semente: os 4 aprendizes da primeira semente terminam cedo e já servem de ensaio
    # (tempo real de cada um); o motor isolado, rápido, abre cada semente.
    jobs = [(learner, seed) for seed in seeds for learner in learners if not done(directory, learner, seed)]
    manifest_path = directory / "execucao.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"sessions": []}
    session = {"started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "machine": machine_info(),
               "code": code_version(), "args": vars(args), "jobs": []}
    manifest["sessions"].append(session)

    def save():
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    save()
    print(f"{len(jobs)} execuções a fazer em {directory} ({args.parallel} por vez)", flush=True)

    def run(job):
        learner, seed = job
        script, options = LEARNERS[learner]
        command = [sys.executable, "-m", script, "--seed", str(seed), *options, *common]
        began = time.perf_counter()
        with (logs / f"{learner}-s{seed}.log").open("w", encoding="utf-8") as log:
            code = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode
        entry = {"learner": learner, "seed": seed, "command": command[1:], "exit": code,
                 "wall_s": round(time.perf_counter() - began, 1)}
        session["jobs"].append(entry)
        save()
        print(f"{learner} s{seed}: saída {code}, {entry['wall_s'] / 60:.1f} min", flush=True)
        return entry

    with ThreadPoolExecutor(max_workers=args.parallel) as pool:
        list(pool.map(run, jobs))
    session["ended_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    save()
    print("Concluído. Resultado: python -m scripts.compare_h1 --maquina", args.maquina, "--rapido" if args.rapido else "")


if __name__ == "__main__":
    main()
