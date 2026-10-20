"""Roda a suíte de testes Python e mostra o andamento no cubo ao vivo."""

import sys
import unittest

from next_ai.live import LiveRun


class LiveResult(unittest.TextTestResult):
    def __init__(self, *args, live: LiveRun, total: int, **kwargs):
        super().__init__(*args, **kwargs)
        self.live, self.total = live, total

    def stopTest(self, test):
        super().stopTest(test)
        self.live.progress(self.testsRun, self.total, falhas=len(self.failures) + len(self.errors))

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.live.log(f"falhou: {test.id()}")

    def addError(self, test, err):
        super().addError(test, err)
        self.live.log(f"erro: {test.id()}")


def main() -> int:
    suite = unittest.defaultTestLoader.discover("tests")
    total = suite.countTestCases()
    with LiveRun("testes", total=total, stages=["Testes Python"], min_interval_s=0.5) as live:
        live.stage(0)
        runner = unittest.TextTestRunner(verbosity=1, resultclass=lambda *a, **k: LiveResult(*a, live=live, total=total, **k))
        result = runner.run(suite)
        failed = len(result.failures) + len(result.errors)
        live.end("ok" if result.wasSuccessful() else "falhou", testes=result.testsRun, falhas=failed)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
