"""Exercise the three CLI entry points with a small test-only warning threshold."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILLS = Path(__file__).resolve().parents[1] / "plugins/ninjaassist/skills"
WRAPPER = """
import runpy, sys
from pathlib import Path
support = Path(sys.argv.pop(1))
sys.argv = sys.argv[1:]
script = Path(sys.argv[0])
if script.name == "model.py":
    model = runpy.run_path(str(script))
    model["configure_support"](support)
    model["main"].__globals__["analysis_consent"].CSV_WARNING_BYTES = 1
    raise SystemExit(model["main"]())
sys.path.insert(0, str(support))
import analysis_consent
analysis_consent.CSV_WARNING_BYTES = 1
sys.path.insert(0, str(script.parent))
runpy.run_path(str(script), run_name="__main__")
"""


class InputApprovalCLI(unittest.TestCase):
    def test_wait_and_resume_without_changing_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            prices, spec, survey = [folder/n for n in ("prices.csv", "spec.json", "survey.csv")]
            prices.write_text("date,A\n2024-01-02,100\n2024-01-03,104\n")
            spec.write_text(json.dumps(dict(mode="compare",initial=100,source="test",currency="USD",
                                            price_basis="close",portfolios=[dict(name="A",weights={"A":1})])))
            survey.write_text("survey,vintage,geography,question,target,unit,respondent,value\ns,v,g,q,t,u,r,1\n")
            support = SKILLS/"ninjaassist/scripts"
            cases = [
                (SKILLS/"portfolio-backtest/scripts/backtest.py", [prices, spec]),
                (SKILLS/"financial-research/assets/model.py",
                 ["--support-dir", support, SKILLS/"financial-research/assets/example.csv"]),
                (SKILLS/"macro-analysis/scripts/survey_summary.py", [survey]),
            ]
            for script, args in cases:
                with self.subTest(tool=script.name):
                    flags = ["-I", "-S", "-B"] if script.name == "model.py" else ["-B"]
                    runner = [sys.executable,*flags,"-c",WRAPPER,support,script,*args]
                    normal = subprocess.run([sys.executable,*flags,script,*args], capture_output=True,check=True)
                    pending = subprocess.run(runner,capture_output=True)
                    self.assertEqual((pending.returncode,pending.stdout),(3,b""),pending.stderr)
                    notice = json.loads(pending.stderr)
                    self.assertEqual(notice["status"],"input_confirmation_required")
                    resumed = subprocess.run(runner+["--approve-input",notice["job_id"]],
                                             capture_output=True,check=True)
                    self.assertEqual(resumed.stdout,normal.stdout)
