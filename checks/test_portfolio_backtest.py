import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


DEFAULT_ENGINE = (
    Path(__file__).resolve().parents[1]
    / "plugins/ninjaassist/skills/portfolio-backtest/scripts/backtest.py"
)
ENGINE = Path(os.environ.get("NINJAASSIST_BACKTEST_ENGINE", DEFAULT_ENGINE))
METADATA = {
    "source": "hand-calculated fixture",
    "currency": "USD",
    "price_basis": "fixture",
    "initial": 100,
}
STOCK = {"name": "A", "weights": {"A": 1}}


class BacktestCLI(unittest.TestCase):
    def run_engine(self, csv, spec, error=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            prices = root / "prices.csv"
            configuration = root / "spec.json"
            prices.write_text(csv)
            configuration.write_text(json.dumps({**METADATA, **spec}))
            result = subprocess.run(
                [sys.executable, str(ENGINE), str(prices), str(configuration)],
                capture_output=True, text=True, check=False,
            )
        if error:
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn(error, result.stderr)
            return None
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_cost_conserves_value_and_does_not_charge_cash(self):
        result = self.run_engine(
            "date,A\n2024-01-02,100\n2024-01-03,110\n",
            {"mode": "compare", "fee_bps": 100,
             "portfolios": [{"name": "half cash", "weights": {"A": .5, "CASH": .5}}]},
        )["portfolios"][0]
        trade = result["trades"][0]
        self.assertAlmostEqual(trade["gross_notional"], 50 / 1.005)
        self.assertAlmostEqual(trade["fee"], trade["gross_notional"] * .01)
        self.assertAlmostEqual(result["stats"]["ending_value"], 105 / 1.005)

    def test_external_deposit_does_not_count_as_return(self):
        result = self.run_engine(
            "date,A\n2024-01-02,100\n2024-01-03,110\n",
            {"mode": "compare", "portfolios": [STOCK], "contributions": {"2024-01-03": 100}},
        )["portfolios"][0]["stats"]
        self.assertAlmostEqual(result["ending_value"], 210)
        self.assertAlmostEqual(result["cumulative_twr"], .10)
        self.assertIsNone(result["cagr"])

    def test_monthly_rebalance_changes_only_subsequent_returns(self):
        result = self.run_engine(
            "date,A,B\n2024-01-30,100,100\n2024-01-31,200,100\n"
            "2024-02-01,200,100\n2024-02-02,100,100\n",
            {"mode": "compare", "portfolios": [
                {"name": "hold", "weights": {"A": .5, "B": .5}},
                {"name": "monthly", "weights": {"A": .5, "B": .5}, "rebalance": "monthly"},
            ]},
        )["portfolios"]
        self.assertAlmostEqual(result[0]["stats"]["ending_value"], 100)
        self.assertAlmostEqual(result[1]["stats"]["ending_value"], 112.5)
        self.assertEqual(result[1]["trades"][1]["date"], "2024-02-01")

    def test_signal_lag_preserves_return_before_switch_and_benchmark_start(self):
        result = self.run_engine(
            "date,A,B\n2024-01-02,100,100\n2024-01-03,110,100\n"
            "2024-01-04,80,100\n2024-01-05,140,100\n2024-01-08,200,130\n",
            {"mode": "compare", "benchmark": "A", "portfolios": [
                {"name": "trend", "signal": {"symbol": "A", "kind": "sma", "lookback": 2,
                                             "risk_on": {"A": 1}, "risk_off": {"B": 1}}},
                STOCK,
            ]},
        )["portfolios"]
        trend, benchmark = result
        self.assertEqual(trend["ledger"][0]["date"], benchmark["ledger"][0]["date"])
        self.assertEqual(trend["ledger"][0]["date"], "2024-01-04")
        self.assertEqual(trend["trades"][1]["signal_date"], "2024-01-04")
        self.assertEqual(trend["trades"][1]["date"], "2024-01-05")
        self.assertAlmostEqual(trend["ledger"][1]["nav"], 175)
        self.assertAlmostEqual(trend["stats"]["ending_value"], 227.5)
        self.assertAlmostEqual(benchmark["stats"]["ending_value"], 250)

    def test_exact_drawdown_threshold_turns_on_defense(self):
        result = self.run_engine(
            "date,A,B\n2024-01-02,100,100\n2024-01-03,90,100\n"
            "2024-01-04,80,100\n2024-01-05,70,105\n",
            {"mode": "compare", "portfolios": [
                {"name": "drawdown", "signal": {
                    "symbol": "A", "kind": "drawdown", "lookback": 2, "threshold": .1,
                    "risk_on": {"A": 1}, "risk_off": {"B": 1},
                }},
            ]},
        )["portfolios"][0]
        first = result["trades"][0]
        self.assertEqual(first["signal_date"], "2024-01-03")
        self.assertEqual(first["date"], "2024-01-04")
        self.assertEqual(first["target"], {"B": 1})
        self.assertAlmostEqual(result["stats"]["ending_value"], 105)

    def test_rolling_dca_keeps_uninvested_reserve_in_ending_value(self):
        spec = {"mode": "dca", "months": 2, "weights": {"A": 1}}
        prices = "date,A,B\n2024-01-31,100,100\n2024-02-29,100,110\n2024-04-01,100,121\n"
        flat = self.run_engine(prices, spec)["summary"]
        self.assertEqual(flat["tie_rate"], 1)
        window = self.run_engine(prices, {**spec, "reserve": "B"})["windows"][0]
        self.assertEqual(window["end"], "2024-04-01")
        self.assertEqual(window["dca_purchases"][1]["date"], "2024-02-29")
        self.assertAlmostEqual(window["dca_reserve"], 5.5)
        self.assertAlmostEqual(window["dca_ending"], 105.5)
        self.assertAlmostEqual(window["lump_sum_ending"], 100)

    def test_missing_interior_bar_is_rejected(self):
        self.run_engine(
            "date,A,B\n2024-01-02,100,100\n2024-01-03,110,\n2024-01-04,120,102\n",
            {"mode": "compare", "portfolios": [STOCK, {"name": "B", "weights": {"B": 1}}]},
            error="missing interior closes on 2024-01-03",
        )

    def test_dca_requires_complete_window(self):
        self.run_engine(
            "date,A\n2024-01-02,100\n2024-02-01,105\n",
            {"mode": "dca", "months": 2, "weights": {"A": 1}},
            error="no complete rolling windows",
        )


    def test_metrics_and_diagnostics_use_time_weighted_path(self):
        from math import sqrt

        result = self.run_engine(
            "date,A\n2024-01-02,100\n2024-01-03,90\n2024-01-04,80\n"
            "2024-01-05,100\n2024-01-08,95\n",
            {"mode": "compare", "portfolios": [STOCK], "benchmark": "A",
             "diagnostics": True, "rolling_windows": [2],
             "metrics": ["beta", "sharpe", "max_drawdown"]},
        )["portfolios"][0]
        stats = result["stats"]
        self.assertAlmostEqual(stats["avg_drawdown"], (-.1 - .2 - .05) / 3)
        self.assertAlmostEqual(stats["ulcer_index"], sqrt((.1**2 + .2**2 + .05**2) / 5))
        self.assertEqual(stats["longest_drawdown_days"], 3)
        self.assertAlmostEqual(stats["beta"], 1)
        self.assertAlmostEqual(stats["diversification_ratio"], 1)
        self.assertEqual(stats["tracking_error"], 0)
        self.assertEqual(set(result["selected_stats"]), {"beta", "sharpe", "max_drawdown"})
        diagnostics = result["diagnostics"]
        self.assertEqual([row["recovered"] for row in diagnostics["drawdown_episodes"]], [True, False])
        self.assertAlmostEqual(diagnostics["rolling"]["2"][-1]["max_drawdown"], -.05)
        self.assertAlmostEqual(diagnostics["period_returns"]["monthly"][0]["return"], -.05)

    def test_rounding_at_recovery_does_not_extend_drawdown(self):
        result = self.run_engine(
            "date,A\n2024-01-02,62.49\n2024-01-03,9.56\n2024-01-04,62.49\n"
            "2025-01-02,62.49\n2026-01-02,62.49\n",
            {"mode": "compare", "portfolios": [STOCK], "diagnostics": True},
        )["portfolios"][0]
        self.assertEqual(result["stats"]["longest_drawdown_days"], 2)
        self.assertAlmostEqual(result["stats"]["avg_drawdown"], 9.56 / 62.49 - 1)
        self.assertTrue(result["diagnostics"]["drawdown_episodes"][0]["recovered"])

    def test_constant_benchmark_has_no_beta(self):
        result = self.run_engine(
            "date,A,B\n2024-01-02,100,10\n2024-01-03,102,10\n2024-01-04,101,10\n",
            {"mode": "compare", "portfolios": [STOCK, {"name": "B", "weights": {"B": 1}}],
             "benchmark": "B", "risk_free_rate": .03},
        )
        self.assertEqual(result["market"]["risk_free"], {"annual_rate": .03})
        self.assertIsNone(result["portfolios"][0]["stats"]["beta"])
        self.assertIsNone(result["portfolios"][0]["stats"]["benchmark_correlation"])

    def test_beta_reference_can_be_independent_or_pending(self):
        prices = (
            "date,A,B,C\n"
            "2024-01-02,100,100,100\n"
            "2024-01-03,110,107,105\n"
            "2024-01-04,99,109.14,99.75\n"
            "2024-01-05,103.95,108.0486,102.24375\n"
        )
        spec = {
            "mode": "compare",
            "portfolios": [STOCK, {"name": "B portfolio", "weights": {"B": 1}}],
            "benchmark": "B portfolio",
            "metrics": ["beta", "tracking_error"],
        }
        baseline = self.run_engine(prices, spec)
        separate = self.run_engine(prices, {**spec, "beta_benchmark": "C"})
        pending = self.run_engine(prices, {**spec, "beta_benchmark": None})
        self.assertEqual(baseline["market"]["beta_benchmark"], {"portfolio": "B portfolio"})
        self.assertEqual(separate["market"]["beta_benchmark"], {"symbol": "C"})
        self.assertIsNone(pending["market"]["beta_benchmark"])
        self.assertEqual([p["name"] for p in separate["portfolios"]], ["A", "B portfolio"])

        first = baseline["portfolios"][0]["stats"]
        second = separate["portfolios"][0]["stats"]
        third = pending["portfolios"][0]["stats"]
        self.assertIsNotNone(first["beta"])
        self.assertAlmostEqual(second["beta"], 2)
        self.assertNotAlmostEqual(first["beta"], second["beta"])
        self.assertIsNone(third["beta"])
        self.assertIsNone(pending["portfolios"][0]["selected_stats"]["beta"])
        for field in ("tracking_error", "benchmark_correlation", "excess_cumulative_twr"):
            self.assertEqual(first[field], second[field])
            self.assertEqual(first[field], third[field])

    def test_standalone_beta_reference_aligns_without_a_comparison_arm(self):
        result = self.run_engine(
            "date,A,C\n2024-01-02,50,\n2024-01-03,100,100\n"
            "2024-01-04,110,105\n2024-01-05,99,99.75\n",
            {"mode": "compare", "portfolios": [STOCK], "beta_benchmark": "C"},
        )
        self.assertEqual(result["market"]["effective_start"], "2024-01-03")
        self.assertEqual(result["market"]["beta_benchmark"], {"symbol": "C"})
        self.assertIsNone(result["benchmark"])
        stats = result["portfolios"][0]["stats"]
        self.assertAlmostEqual(stats["beta"], 2)
        self.assertIsNone(stats["benchmark_correlation"])
        self.assertIsNone(stats["tracking_error"])

    def test_beta_reference_rejects_invalid_column_identifiers(self):
        for value in ("", "  ", "CASH", 10):
            with self.subTest(value=value):
                self.run_engine(
                    "date,A\n2024-01-02,100\n2024-01-03,102\n",
                    {"mode": "compare", "portfolios": [STOCK], "beta_benchmark": value},
                    error="beta_benchmark must identify a price series or be null",
                )

    def test_band_uses_prior_close_and_trades_only_following_close(self):
        result = self.run_engine(
            "date,A,B\n2024-01-02,100,100\n2024-01-03,200,100\n"
            "2024-01-04,180,100\n2024-01-05,200,100\n",
            {"mode": "compare", "portfolios": [
                {"name": "band", "weights": {"A": .5, "B": .5}, "rebalance": {"band": .1}},
            ]},
        )["portfolios"][0]
        self.assertEqual([trade["date"] for trade in result["trades"]], ["2024-01-02", "2024-01-04"])
        self.assertEqual(result["trades"][1]["reason"], "band")
        self.assertAlmostEqual(result["ledger"][2]["nav"], 140)
        self.assertEqual(result["stats"]["rebalances"], 1)

    def test_month_end_offset_uses_confirmed_groups(self):
        result = self.run_engine(
            "date,A,B\n2024-01-29,100,100\n2024-01-30,130,100\n2024-01-31,140,100\n"
            "2024-02-01,150,100\n2024-02-02,160,100\n2024-02-05,180,100\n"
            "2024-03-01,190,100\n2024-03-04,200,100\n",
            {"mode": "compare", "portfolios": [
                {"name": "calendar", "weights": {"A": .5, "B": .5},
                 "rebalance": {"frequency": "monthly", "anchor": "last", "offset": 1}},
            ]},
        )["portfolios"][0]
        self.assertEqual([trade["date"] for trade in result["trades"]],
                         ["2024-01-29", "2024-01-30", "2024-02-02"])

    def test_dca_regime_uses_only_prior_observations(self):
        result = self.run_engine(
            "date,A\n2024-01-02,100\n2024-01-03,90\n2024-01-04,110\n"
            "2024-02-02,120\n2024-02-05,125\n",
            {"mode": "dca", "months": 1, "weights": {"A": 1},
             "drawdown_filter": {"symbol": "A", "lookback": 2, "threshold": .1}},
        )
        self.assertEqual([row["regime"] for row in result["windows"]],
                         ["unavailable", "unavailable", "drawdown"])
        self.assertEqual(sum(row["windows"] for row in result["regimes"].values()), 3)

    def test_sweeps_align_for_longest_signal_warmup(self):
        prices = "date,A,B\n" + "\n".join(
            f"2024-01-{day:02d},{100+day},{100+day/10}" for day in range(1, 10)
        )
        result = self.run_engine(
            prices,
            {"mode": "tactical_grid", "grid": {"lookback": [2, 4], "lag": [1, 2]},
             "signal": {"symbol": "A", "kind": "sma", "risk_on": {"A": 1}, "risk_off": {"B": 1}},
             "benchmark": "A"},
        )
        self.assertEqual(result["market"]["effective_start"], "2024-01-06")
        self.assertEqual(len(result["rows"]), 4)
        self.assertAlmostEqual(result["benchmark"]["stats"]["beta"], 1)

    def test_tactical_dca_deadlines_spend_only_overdue_lots(self):
        result = self.run_engine(
            "date,A,R\n2024-01-02,100,100\n2024-01-03,110,100\n"
            "2024-01-04,120,100\n2024-01-05,130,110\n2024-01-08,140,120\n2024-01-09,150,130\n",
            {"mode": "tactical_dca", "initial": 100, "weights": {"A": 1}, "reserve": "R",
             "contributions": {"2024-01-05": 50}, "max_wait_days": 4,
             "trigger": {"kind": "sma", "symbol": "A", "lookback": 2, "when": "risk_off"}},
        )
        tactical = result["tactical"]
        self.assertEqual(tactical["stats"]["total_contributions"], 150)
        self.assertEqual(tactical["stats"]["total_contributions"], result["regular"]["stats"]["total_contributions"])
        self.assertEqual([item["date"] for item in tactical["purchases"]], ["2024-01-08", "2024-01-09"])
        self.assertEqual([item["reason"] for item in tactical["purchases"]], ["deadline", "deadline"])
        self.assertAlmostEqual(tactical["purchases"][0]["amount"], 120)
        self.assertAlmostEqual(tactical["ledger"][-2]["reserve"], 50 * 120 / 110)
        self.assertAlmostEqual(tactical["stats"]["ending_value"], 120 * 150 / 140 + 50 * 130 / 110)

    def test_seeded_bootstrap_full_block_matches_original_returns(self):
        result = self.run_engine(
            "date,A\n2024-01-02,100\n2024-01-03,110\n2024-01-04,90\n",
            {"mode": "monte_carlo", "portfolios": [STOCK, {**STOCK, "name": "same"}], "fee_bps": 100,
             "simulations": 5, "horizon": 2, "block_size": 2, "seed": 8},
        )["portfolio_results"]
        self.assertEqual(result[0]["ending_value"], result[1]["ending_value"])
        self.assertAlmostEqual(result[0]["ending_value"]["p50"], 90 / 1.01)
        self.assertAlmostEqual(result[0]["max_drawdown"]["p95"], 90 / 110 - 1)

    def test_holdout_does_not_choose_future_winner(self):
        result = self.run_engine(
            "date,A,B\n2024-01-02,100,100\n2024-01-03,110,100\n2024-01-04,120,100\n"
            "2024-01-05,120,100\n2024-01-08,100,110\n2024-01-09,80,120\n",
            {"mode": "holdout", "train_end": "2024-01-04",
             "portfolios": [STOCK, {"name": "B", "weights": {"B": 1}}]},
        )
        self.assertEqual(result["selected"], "A")
        self.assertEqual(result["holdout"]["market"]["effective_start"], "2024-01-05")
        self.assertAlmostEqual(result["holdout"]["rows"][0]["stats"]["ending_value"], 100 * 80 / 120)

if __name__ == "__main__":
    unittest.main()
