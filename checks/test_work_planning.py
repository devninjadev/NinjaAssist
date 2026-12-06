from datetime import date
from itertools import groupby
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/ninjaassist/skills/portfolio-backtest/scripts"
sys.path.insert(0, str(SCRIPTS))
import backtest


class WorkPlanning(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.prices = Path(temporary.name) / "prices.csv"
        self.prices.write_text(
            "date,A\n"
            + "".join(f"2024-{month:02}-02,{100 + month}\n" for month in range(1, 9)), encoding="ascii"
        )
        self.weights = {"A": 1}
        self.signal = dict(symbol="A", kind="sma", lookback=1,
                           risk_on=self.weights, risk_off={"CASH": 1})
        self.compare = dict(mode="compare", source="fixture", currency="USD",
                            price_basis="close", initial=100,
                            portfolios=[dict(name="one", weights=self.weights)])

    def test_all_modes_require_top_level_consent_before_execution(self):
        cases = [
            self.compare,
            dict(self.compare, mode="dca", months=1, weights=self.weights),
            dict(self.compare, mode="tactical_dca", trigger=self.signal, weights=self.weights),
            dict(self.compare, mode="rebalance_sensitivity", policies=["none", "monthly"],
                 weights=self.weights),
            dict(self.compare, mode="tactical_grid", grid={"lookback": [1, 2]},
                 signal=self.signal),
            dict(self.compare, mode="monte_carlo", simulations=3, horizon=2),
            dict(self.compare, mode="holdout", train_end="2024-04-02"),
        ]
        for settings in cases:
            mode = settings["mode"]
            with self.subTest(mode=mode):
                expected = backtest.run(self.prices, settings)
                with patch.dict(backtest.WORK_WARNING, {mode: 1}):
                    with patch.object(backtest, "replay", side_effect=AssertionError("ran before approval")), \
                         patch.object(backtest, "rolling_dca", side_effect=AssertionError("ran before approval")), \
                         patch.object(backtest, "tactical_funding", side_effect=AssertionError("ran before approval")):
                        with self.assertRaises(backtest.WorkConfirmationRequired) as context:
                            backtest.run(self.prices, settings)
                    notice = context.exception.notice
                    self.assertEqual(notice["mode"], mode)
                    self.assertEqual(backtest.run(self.prices, settings, approved_job=notice["job_id"]), expected)
                    with self.assertRaises(backtest.WorkConfirmationRequired):
                        backtest.run(self.prices, dict(settings, initial=101), approved_job=notice["job_id"])
                    with patch.object(backtest, "MAX_WORK_UNITS", 1):
                        with self.assertRaisesRegex(ValueError, "absolute work limit"):
                            backtest.run(self.prices, settings, approved_job=notice["job_id"])

    def test_holdout_combines_both_periods_before_replay(self):
        settings = dict(self.compare, mode="holdout", train_end="2024-04-02")
        with patch.dict(backtest.WORK_WARNING, compare=7):
            with patch.object(backtest, "replay", side_effect=AssertionError("ran before approval")):
                with self.assertRaises(backtest.WorkConfirmationRequired) as context:
                    backtest.run(self.prices, settings)
        self.assertEqual(context.exception.notice["work_units"], 8)

    def test_fee_solver_charges_scheduled_events(self):
        settings = dict(self.compare, fee_bps=5)
        with patch.dict(backtest.WORK_WARNING, compare=100):
            backtest.run(self.prices, settings)
            settings["portfolios"] = [dict(settings["portfolios"][0], rebalance="monthly")]
            with patch.object(backtest, "rebalance", side_effect=AssertionError("ran before approval")):
                with self.assertRaises(backtest.WorkConfirmationRequired) as context:
                    backtest.run(self.prices, settings)
            self.assertEqual(context.exception.notice["work_units"], 16 + 8 * backtest.FEE_SOLVER_STEPS)

    def test_fee_bearing_signal_waits_for_approval_before_evaluation(self):
        settings = dict(self.compare, fee_bps=5,
                        portfolios=[dict(name="signal", signal=dict(self.signal, lookback=2))])
        expected = backtest.run(self.prices, settings)
        with patch.dict(backtest.WORK_WARNING, compare=100):
            with patch.object(backtest, "signal_observations",
                              side_effect=AssertionError("evaluated before approval")):
                with self.assertRaisesRegex(ValueError, "exceeds max_work_units"):
                    backtest.run(self.prices, dict(settings, max_work_units=1))
                with self.assertRaises(backtest.WorkConfirmationRequired) as context:
                    backtest.run(self.prices, settings)
            notice = context.exception.notice
            sessions = expected["market"]["sessions"]
            self.assertEqual(notice["work_units"], sessions * (4 + backtest.FEE_SOLVER_STEPS))
            actual = backtest.run(self.prices, settings, approved_job=notice["job_id"])
            self.assertEqual(actual, expected)

    def test_rolling_dca_fee_accounting_skips_each_windows_initial_purchase(self):
        settings = dict(self.compare, mode="dca", months=1, weights=self.weights, fee_bps=5)
        with patch.dict(backtest.WORK_WARNING, dca=100):
            backtest.run(self.prices, settings)
            with patch.object(backtest.RebalancePolicy, "sessions",
                              side_effect=AssertionError("scheduled before approval")):
                with self.assertRaises(backtest.WorkConfirmationRequired) as context:
                    backtest.run(self.prices, dict(settings, rebalance="monthly"))
            self.assertEqual(context.exception.notice["work_units"],
                             8 + 7 * (5 + 2 * backtest.FEE_SOLVER_STEPS))

    def test_periodic_calendar_is_counted_and_only_built_after_approval(self):
        settings = dict(self.compare, fee_bps=5, start="2024-05-02",
                        portfolios=[dict(name="monthly", weights=self.weights, rebalance="monthly")])
        expected = backtest.run(self.prices, settings)
        with patch.dict(backtest.WORK_WARNING, compare=100):
            with patch.object(backtest.RebalancePolicy, "sessions",
                              side_effect=AssertionError("scheduled before approval")):
                with self.assertRaisesRegex(ValueError, "exceeds max_work_units"):
                    backtest.run(self.prices, dict(settings, max_work_units=10))
                with patch.object(backtest, "MAX_WORK_UNITS", 10):
                    with self.assertRaisesRegex(ValueError, "absolute work limit"):
                        backtest.run(self.prices, settings)
                with self.assertRaises(backtest.WorkConfirmationRequired) as context:
                    backtest.run(self.prices, settings)
            notice = context.exception.notice
            self.assertEqual(notice["work_units"], 4 + 4 + (4).bit_length()
                             + 4 * backtest.FEE_SOLVER_STEPS)
            build = backtest.RebalancePolicy.sessions
            calls = []

            def track(policy, dates, start):
                calls.append(start)
                return build(policy, dates, start)

            with patch.object(backtest.RebalancePolicy, "sessions", track):
                actual = backtest.run(self.prices, settings, approved_job=notice["job_id"])
            self.assertEqual(calls, [4])
            self.assertEqual(actual, expected)

    def test_overlapping_calendar_preserves_offsets_and_last_group_exclusion(self):
        dates = [date.fromisoformat(day) for day in (
            "2023-12-27", "2023-12-29", "2024-01-01", "2024-01-04",
            "2024-01-09", "2024-02-26", "2024-02-28", "2024-03-04",
            "2024-06-21", "2024-07-01", "2025-01-02", "2025-01-08",
        )]
        original_periods = {
            "weekly": lambda day: day.isocalendar()[:2],
            "monthly": lambda day: (day.year, day.month),
            "quarterly": lambda day: (day.year, (day.month - 1) // 3),
            "semiannual": lambda day: (day.year, (day.month - 1) // 6),
            "yearly": lambda day: day.year,
        }
        for frequency, group_key in original_periods.items():
            groups = [list(indices) for _, indices in groupby(range(len(dates)),
                                                               lambda i: group_key(dates[i]))]
            for anchor in ("first", "last"):
                for offset in range(3):
                    policy = backtest.RebalancePolicy(frequency, offset, anchor=anchor)
                    available = groups if anchor == "first" else groups[:-1]
                    expected = {group[offset if anchor == "first" else -offset - 1]
                                for group in available if len(group) > offset}
                    for start in range(len(dates)):
                        with self.subTest(frequency=frequency, anchor=anchor, offset=offset, start=start):
                            self.assertEqual(policy.sessions(dates, start),
                                             {i for i in expected if i >= start})
                            for end in range(start, len(dates)):
                                self.assertLessEqual(sum(start <= i <= end for i in expected),
                                                     policy.event_bound(dates, start, end))


if __name__ == "__main__":
    unittest.main()
