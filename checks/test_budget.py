import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "plugins/ninjaassist/skills/portfolio-backtest/scripts/backtest.py"
sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("backtest", SCRIPT)
backtest = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = backtest
SPEC.loader.exec_module(backtest)


class WorkBudgetTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.prices = Path(self.tempdir.name) / "prices.csv"
        self.prices.write_text(
            "date,AAA\n"
            "2024-01-02,100\n"
            "2024-01-31,101\n"
            "2024-03-05,102\n"
            "2024-05-15,103\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def compare_spec(self, **extra):
        return {
            "mode": "compare",
            "initial": 100,
            "source": "test",
            "currency": "USD",
            "price_basis": "close",
            "portfolios": [
                {"name": "one", "weights": {"AAA": 1}},
                {"name": "two", "weights": {"AAA": 1}},
            ],
            **extra,
        }

    def dca_spec(self, **extra):
        return {
            "mode": "dca",
            "initial": 100,
            "source": "test",
            "currency": "USD",
            "price_basis": "close",
            "weights": {"AAA": 1},
            "months": 1,
            **extra,
        }

    def test_existing_inputs_remain_unlimited(self):
        result = backtest.run(self.prices, self.compare_spec())
        self.assertEqual(len(result["portfolios"]), 2)

    def test_compare_budget_boundary_and_projected_rejection(self):
        accepted = backtest.run(self.prices, self.compare_spec(max_work_units=8))
        self.assertEqual(len(accepted["portfolios"]), 2)
        with patch.object(backtest, "replay", side_effect=AssertionError("replay ran")):
            with self.assertRaisesRegex(ValueError, r"projected work \(8 units\)"):
                backtest.run(self.prices, self.compare_spec(max_work_units=7))

    def test_dca_budget_includes_irregular_window_sessions_and_purchases(self):
        accepted = backtest.run(self.prices, self.dca_spec(max_work_units=17))
        self.assertEqual(len(accepted["windows"]), 3)
        with patch.object(backtest, "rolling_dca", side_effect=AssertionError("DCA ran")):
            with self.assertRaisesRegex(ValueError, r"projected work \(17 units\)"):
                backtest.run(self.prices, self.dca_spec(max_work_units=16))

    def test_gigantic_month_count_does_not_overflow_dates(self):
        with self.assertRaisesRegex(ValueError, "no complete rolling windows"):
            backtest.run(self.prices, self.dca_spec(months=10**100, max_work_units=1000))

    def test_budget_requires_positive_integer_and_supported_mode(self):
        for invalid in (0, -1, 1.0, True, None):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "positive integer"):
                backtest.run(self.prices, self.compare_spec(max_work_units=invalid))
        with self.assertRaisesRegex(ValueError, "only for compare and dca"):
            backtest.run(self.prices, {"mode": "tactical_dca", "max_work_units": 10})

    def test_host_budget_applies_without_spec_field_and_takes_lower_limit(self):
        with patch.dict(os.environ, {"NINJAASSIST_MAX_WORK_UNITS": "7"}):
            with patch.object(backtest, "replay", side_effect=AssertionError("replay ran")):
                with self.assertRaisesRegex(ValueError, r"projected work \(8 units\)"):
                    backtest.run(self.prices, self.compare_spec())
        with patch.dict(os.environ, {"NINJAASSIST_MAX_WORK_UNITS": "9"}):
            result = backtest.run(self.prices, self.compare_spec(max_work_units=8))
            self.assertEqual(len(result["portfolios"]), 2)

    def test_host_budget_rejects_unsupported_mode(self):
        with patch.dict(os.environ, {"NINJAASSIST_MAX_WORK_UNITS": "10"}):
            with self.assertRaisesRegex(ValueError, "only for compare and dca"):
                backtest.run(self.prices, {"mode": "tactical_dca"})


if __name__ == "__main__":
    unittest.main()
