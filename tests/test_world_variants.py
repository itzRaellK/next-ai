"""Verifica as variantes de mundo do plano 09, cada uma num processo próprio (a variante é lida ao importar)."""

import os
import subprocess
import sys
import unittest

from next_ai.abstraction import world
from next_ai.abstraction.protocol import ROOT


class VariantTests(unittest.TestCase):
    def test_default_world_is_still_v2(self):
        if os.environ.get("NEXT_AI_WORLD", "v2") == "v2":
            self.assertEqual((world.WORLD_VERSION, world.MAX_OBJECTS, len(world.SYMBOLS)), ("v2", 8, 48))

    def test_map_world_leaves_the_equality_pattern(self):
        env = {**os.environ, "NEXT_AI_WORLD": "v3-mapa", "PYTHONIOENCODING": "utf-8"}
        done = subprocess.run([sys.executable, "-m", "scripts.validate_world_v3", "8"], cwd=ROOT, env=env,
                              capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("v3-mapa OK", done.stdout)

    def test_taxonomy_world_uses_real_hierarchy_and_held_out_pairs(self):
        env = {**os.environ, "NEXT_AI_WORLD": "v3-taxonomia", "PYTHONIOENCODING": "utf-8"}
        done = subprocess.run([sys.executable, "-m", "scripts.validate_world_tax", "8"], cwd=ROOT, env=env,
                              capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("v3-taxonomia OK", done.stdout)


if __name__ == "__main__":
    unittest.main()
