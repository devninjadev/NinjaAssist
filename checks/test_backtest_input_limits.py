import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/ninjaassist/skills/portfolio-backtest/scripts"
sys.path.insert(0, str(SCRIPTS))
import backtest


class AnalysisBudgets(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.prices = Path(temp.name) / "prices.csv"
        self.prices.write_text("date,A\n2024-01-02,100\n2024-02-02,104\n2024-03-05,110\n2024-04-01,115\n")
        self.spec = dict(mode="compare", source="fixture", currency="USD", price_basis="close",
                         initial=100, portfolios=[{"name": "one", "weights": {"A": 1}}])

    def test_compare_diagnostics_and_nested_sweep_bound(self):
        with patch.object(backtest, "MAX_RETAINED_RECORDS", 8):
            self.assertEqual(backtest.run(self.prices, self.spec)["market"]["sessions"], 4)
            with patch.object(backtest, "replay", side_effect=AssertionError("replayed over budget")):
                with self.assertRaisesRegex(ValueError, "detailed-result limit"):
                    backtest.run(self.prices, dict(self.spec, rolling_windows=[1]))
                with self.assertRaisesRegex(ValueError, "detailed-result limit"):
                    backtest.run(self.prices, dict(self.spec, mode="rebalance_sensitivity",
                                                   policies=["monthly", "weekly"], weights={"A": 1}))

    def test_dca_and_tactical_stop_before_replay(self):
        with patch.object(backtest, "MAX_RETAINED_RECORDS", 1):
            with patch.object(backtest, "rolling_dca", side_effect=AssertionError("over budget")):
                with self.assertRaisesRegex(ValueError, "detailed-result limit"):
                    backtest.run(self.prices, dict(self.spec, mode="dca", months=1, weights={"A": 1}))
            trigger = {"symbol": "A", "kind": "sma", "lookback": 1}
            with patch.object(backtest, "tactical_funding", side_effect=AssertionError("over budget")):
                with self.assertRaisesRegex(ValueError, "detailed-result limit"):
                    backtest.run(self.prices, dict(self.spec, mode="tactical_dca",
                                                   trigger=trigger, weights={"A": 1}))

    def test_position_and_monte_carlo_limits(self):
        with patch.object(backtest, "MAX_LEDGER_POSITIONS", 7):
            with self.assertRaisesRegex(ValueError, "detailed-result limit"):
                backtest.run(self.prices, self.spec, approved_job="anything")
        with patch.object(backtest, "MAX_RETAINED_RECORDS", 9):
            spec = dict(self.spec, mode="monte_carlo", simulations=5, horizon=1)
            with patch.object(backtest, "replay", side_effect=AssertionError("over budget")):
                with self.assertRaisesRegex(ValueError, "detailed-result limit"):
                    backtest.run(self.prices, spec)

    def test_output_byte_limit_before_stdout(self):
        expected = '["한글"]\n'
        for delta in (0, -1):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), patch.object(
                backtest, "MAX_OUTPUT_BYTES", len(expected.encode("utf-8")) + delta
            ):
                if delta == 0:
                    backtest.write_json_result(["한글"])
                    self.assertEqual(out.getvalue(), expected)
                else:
                    with self.assertRaisesRegex(ValueError, "output exceeds"):
                        backtest.write_json_result(["한글"])
                    self.assertEqual(out.getvalue(), "")

    def test_panel_cell_limit(self):
        with patch.object(backtest, "MAX_PANEL_CELLS", 3):
            with self.assertRaisesRegex(ValueError, "panel exceeds"):
                backtest.run(self.prices, self.spec)
