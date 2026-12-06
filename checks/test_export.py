import contextlib
from datetime import date
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'plugins/ninjaassist/skills/portfolio-backtest/scripts'))
from backtest import write_json_result

class ExportTests(unittest.TestCase):
    def test_nested_and_wide_results(self):
        day = date(2024, 1, 2)
        result = {'windows':[{'시작':day, 'dca_purchases':[{'date':day,'amount':n} for n in range(70)]}],
                  'portfolios':[{'ledger':[{'date':day,'nav':n} for n in range(150)]}]}
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            write_json_result(result)
        self.assertEqual(out.getvalue(), json.dumps(result, ensure_ascii=False, default=date.isoformat)+'\n')

    def test_serialization_failure_has_empty_stdout(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(ValueError):
            write_json_result({'trades':[1]*100+[float('nan')]})
        self.assertEqual(out.getvalue(), '')
