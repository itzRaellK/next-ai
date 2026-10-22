"""Publica o progresso das execuções para o cubo ao vivo (plano 05).

Cada execução grava eventos em linhas JSON em experiments/live/<execução>.jsonl.
O app desktop só observa esses arquivos: ele nunca inicia treinos. Ao começar,
a execução abre o app se ele não estiver aberto; com NEXT_AI_NO_UI=1 ou
`ui=False`, roda sem janela.
"""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]
LIVE_DIR = ROOT / "experiments" / "live"
ELECTRON = ROOT / "desktop" / "node_modules" / "electron" / "dist" / "electron.exe"


def open_viewer() -> bool:
    """Abre o cubo, se disponível. Uma segunda abertura só traz a janela para frente."""
    if os.environ.get("NEXT_AI_NO_UI") == "1" or not ELECTRON.exists():
        return False
    env = {key: value for key, value in os.environ.items() if key != "ELECTRON_RUN_AS_NODE"}
    flags = 0
    if sys.platform == "win32":
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    subprocess.Popen(
        [str(ELECTRON), str(ROOT / "desktop"), f"--user-data-dir={ROOT / 'desktop' / '.local' / 'profile'}"],
        env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        creationflags=flags, close_fds=True,
    )
    return True


def keep_awake(active: bool) -> bool:
    """Impede que o Windows suspenda o PC durante a execução; a tela ainda pode apagar.

    Uma suspensão no meio de um treino congela o processo e estoura a trava de tempo
    (ocorreu em 21/10/2026). Vale só para a thread que chamou, até ser desligado.
    """
    if sys.platform != "win32":
        return False
    import ctypes
    es_continuous, es_system_required = 0x80000000, 0x00000001
    flags = es_continuous | (es_system_required if active else 0)
    return bool(ctypes.windll.kernel32.SetThreadExecutionState(flags))


class LiveRun:
    """Escreve eventos de uma execução. Atualizações frequentes são espaçadas."""

    def __init__(self, name: str, *, total: int | None = None, stages: list[str] | None = None,
                 formal: bool = False, ui: bool = True, min_interval_s: float = 2.0, directory: Path | None = None,
                 budget_s: float | None = None):
        self.started = time.perf_counter()
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
        directory = directory or LIVE_DIR
        directory.mkdir(parents=True, exist_ok=True)
        self.path = directory / f"{stamp}-{name}.jsonl"
        self.min_interval_s = min_interval_s
        self._last_progress = 0.0
        self.stages = stages or []
        self.ui_open = open_viewer() if ui else False
        self.emit("start", name=name, total=total, stages=self.stages, formal=formal, pid=os.getpid(),
                  ui_open=self.ui_open, budget_s=budget_s)

    def emit(self, kind: str, **fields) -> None:
        event = {"type": kind, "t": round(time.perf_counter() - self.started, 2), **fields}
        with self.path.open("a", encoding="utf-8", newline="\n") as file:
            file.write(json.dumps(event, ensure_ascii=False) + "\n")

    def stage(self, index: int, name: str | None = None) -> None:
        name = name or (self.stages[index] if index < len(self.stages) else str(index))
        self.emit("stage", index=index, count=len(self.stages), name=name)

    def progress(self, done: int, total: int, **metrics) -> None:
        """Avanço barato, como experiências feitas; espaçado para não pesar."""
        now = time.perf_counter()
        if done < total and now - self._last_progress < self.min_interval_s:
            return
        self._last_progress = now
        self.emit("progress", done=done, total=total, **metrics)

    def checkpoint(self, **metrics) -> None:
        self.emit("checkpoint", **metrics)

    def log(self, text: str) -> None:
        self.emit("log", text=text)

    def end(self, status: str = "ok", **summary) -> None:
        self.emit("end", status=status, **summary)

    def __enter__(self) -> "LiveRun":
        keep_awake(True)
        return self

    def __exit__(self, kind, error, _traceback) -> bool:
        keep_awake(False)
        if error is not None:
            self.end("erro", message=f"{kind.__name__}: {error}")
        return False
