"""Verifica a publicação de progresso para o cubo ao vivo, sem abrir janela."""

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from next_ai import live
from next_ai.live import LiveRun


def events(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


class LiveRunTests(unittest.TestCase):
    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="next-live-"))

    def test_run_keeps_the_pc_awake_only_while_open(self):
        with mock.patch.object(live, "keep_awake") as awake:
            with LiveRun("teste", ui=False, directory=self.directory):
                awake.assert_called_once_with(True)
            awake.assert_called_with(False)

    def test_events_follow_the_run_and_progress_is_spaced(self):
        run = LiveRun("teste", total=10, stages=["A", "B"], ui=False, min_interval_s=60, directory=self.directory)
        run.stage(1)
        for done in range(1, 11):
            run.progress(done, 10)
        run.checkpoint(acerto=0.5)
        run.end("ok", testes=10)
        kinds = [event["type"] for event in events(run.path)]
        self.assertEqual(kinds, ["start", "stage", "progress", "progress", "checkpoint", "end"])
        written = events(run.path)
        self.assertEqual(written[0]["ui_open"], False)
        self.assertEqual(written[1]["name"], "B")
        self.assertEqual([e["done"] for e in written if e["type"] == "progress"], [1, 10])  # o último sempre sai

    def test_errors_close_the_run(self):
        with self.assertRaises(ValueError):
            with LiveRun("falha", ui=False, directory=self.directory) as run:
                raise ValueError("quebrou")
        last = events(run.path)[-1]
        self.assertEqual((last["type"], last["status"]), ("end", "erro"))
        self.assertIn("quebrou", last["message"])

    def test_viewer_is_not_opened_when_disabled(self):
        with mock.patch.dict(os.environ, {"NEXT_AI_NO_UI": "1"}), mock.patch.object(live.subprocess, "Popen") as popen:
            self.assertFalse(live.open_viewer())
            popen.assert_not_called()


if __name__ == "__main__":
    unittest.main()
