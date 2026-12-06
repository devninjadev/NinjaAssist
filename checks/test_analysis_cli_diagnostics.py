from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

SKILLS = Path(__file__).resolve().parents[1]/"plugins/ninjaassist/skills"
BACKTEST = SKILLS/"portfolio-backtest/scripts/backtest.py"


class AnalysisDiagnostics(unittest.TestCase):
    def test_backtest_cli_keeps_error_on_one_line(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/"prices.csv").write_text("date,A\n2024-01-02,100\n")
            (root/"input.json").write_text(json.dumps({
                "mode": "비교" + chr(9) + "잘못된 모드",
                "initial": 100
            }))
            result = subprocess.run(
                [sys.executable, "-B", BACKTEST, root/"prices.csv", root/"input.json"],
                capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn(r"비교\t잘못된 모드", result.stderr)
        self.assertNotIn(chr(9), result.stderr)
        self.assertEqual(len(result.stderr.splitlines()), 1)
