"""Compare policy variations and run seeded experiments on portfolio returns."""
from dataclasses import dataclass
from datetime import date, timedelta
from itertools import product
import math
from random import Random
from typing import Callable


MAX_CASES = 100
MAX_SIMULATION_STEPS = 5_000_000
GRID_PARAMETERS = {"lookback", "lag", "threshold"}
HOLDOUT_OBJECTIVES = {"annualized_twr", "sharpe", "sortino", "calmar", "max_drawdown"}


@dataclass(frozen=True)
class Calculation:
    markets: tuple
    evaluate: Callable[[], dict]


def _compare_spec(spec, portfolios=None, benchmark_name=None):
    fields = {
        "mode", "policies", "weights", "signal", "grid", "simulations",
        "horizon", "block_size", "seed", "train_end", "objective",
    }
    settings = {key: value for key, value in spec.items() if key not in fields}
    settings["mode"] = "compare"
    if portfolios is not None:
        settings["portfolios"] = portfolios
        settings["benchmark"] = benchmark_name
    return settings


def _candidate_sweep(spec, compare, variants, field):
    portfolios = []
    for index, config in enumerate(variants, start=1):
        if field == "policy":
            allocation = {"weights": spec["weights"], "rebalance": config}
        else:
            allocation = {"signal": {**spec["signal"], **config}}
            if "rebalance" in spec:
                allocation["rebalance"] = spec["rebalance"]
        portfolios.append({"name": f"Candidate {index}", **allocation})
    benchmark = spec.get("benchmark")
    benchmark_name = None
    if benchmark is not None:
        if not isinstance(benchmark, str) or not benchmark.strip():
            raise ValueError("sweep benchmark must be a price symbol")
        benchmark_name = "Benchmark"
        portfolios.append({"name": benchmark_name, "weights": {benchmark: 1}})

    comparison = compare(_compare_spec(spec, portfolios, benchmark_name))
    return Calculation(comparison.markets, lambda: _sweep_results(
        spec, comparison.evaluate(), variants, field, benchmark, benchmark_name))


def _sweep_results(spec, result, variants, field, benchmark, benchmark_name):
    rows = [
        {field: params, "stats": portfolio["stats"]}
        for params, portfolio in zip(variants, result["portfolios"])
    ]
    return {
        "mode": spec["mode"],
        "market": result["market"],
        "rows": rows,
        "benchmark": (
            {"symbol": benchmark, "stats": result["portfolios"][-1]["stats"]}
            if benchmark_name else None
        ),
    }


def _rebalance_sensitivity(spec, compare):
    policies = spec["policies"]
    if not isinstance(policies, list) or not 1 <= len(policies) <= MAX_CASES:
        raise ValueError(f"policies must list 1 to {MAX_CASES} rebalance policies")
    if any(not isinstance(policy, (str, dict)) for policy in policies):
        raise ValueError("each policy must be a rebalance frequency or object")
    return _candidate_sweep(spec, compare, policies, "policy")


def _tactical_grid(spec, compare):
    grid = spec["grid"]
    if not isinstance(grid, dict) or not grid or grid.keys() - GRID_PARAMETERS:
        raise ValueError("grid must specify lookback, lag, or threshold")
    signal = spec["signal"]
    if not isinstance(signal, dict):
        raise ValueError("tactical_grid signal must be an object")
    if "threshold" in grid and signal.get("kind") != "drawdown":
        raise ValueError("threshold grid requires a drawdown signal")
    count = 1
    for key, values in grid.items():
        if not isinstance(values, list) or not values:
            raise ValueError(f"grid {key} must be a nonempty list")
        count *= len(values)
    if count > MAX_CASES:
        raise ValueError(f"grid cannot exceed {MAX_CASES} parameter combinations")
    variants = [dict(zip(grid, values)) for values in product(*grid.values())]
    return _candidate_sweep(spec, compare, variants, "parameters")


def _integer(value, name, minimum, maximum=None):
    if type(value) is not int or value < minimum or (maximum is not None and value > maximum):
        constraint = f"{minimum} to {maximum}" if maximum is not None else f"at least {minimum}"
        raise ValueError(f"{name} must be an integer {constraint}")
    return value


def _quantiles(values):
    ordered = sorted(values)
    quantiles = {}
    for label, fraction in (("p05", 0.05), ("p50", 0.5), ("p95", 0.95)):
        index = (len(ordered) - 1) * fraction
        lower = int(index)
        quantiles[label] = ordered[lower] + (ordered[math.ceil(index)] - ordered[lower]) * (index - lower)
    return quantiles


def _monte_carlo(spec, compare, charge):
    if spec.get("contributions"):
        raise ValueError("monte_carlo replays return paths without external contributions")
    simulations = _integer(spec.get("simulations", 500), "simulations", 1, 5000)
    horizon = _integer(spec.get("horizon", 252), "horizon", 1, 2520)
    seed = _integer(spec.get("seed", 0), "seed", 0)
    portfolios = spec["portfolios"]
    if simulations * horizon * len(portfolios) > MAX_SIMULATION_STEPS:
        raise ValueError("reduce the number of portfolios, simulations, or horizon")
    paths = simulations * len(portfolios)
    charge(work=paths * horizon, records=2 * paths)
    sample = compare(_compare_spec(spec))
    observations = sample.markets[0].metadata["sessions"] - 1
    max_block = min(horizon, observations)
    block_size = _integer(spec.get("block_size", min(20, max_block)), "block_size", 1, max_block)
    initial = float(spec["initial"])
    return Calculation(sample.markets, lambda: _simulate(
        sample.evaluate(), simulations, horizon, seed, block_size, initial))


def _simulate(sample, simulations, horizon, seed, block_size, initial):
    observations = sample["market"]["sessions"] - 1
    series = []
    for portfolio in sample["portfolios"]:
        levels = [row["twr_index"] for row in portfolio["ledger"]]
        series.append((
            portfolio["name"], initial * levels[0],
            [current / previous for previous, current in zip(levels, levels[1:])],
        ))

    rng = Random(seed)
    outcomes = {name: ([], []) for name, _, _ in series}
    for _ in range(simulations):
        sampled_steps = []
        while len(sampled_steps) < horizon:
            first = rng.randrange(observations - block_size + 1)
            count = min(block_size, horizon - len(sampled_steps))
            sampled_steps.extend(range(first, first + count))
        for name, starting_nav, factors in series:
            nav, peak = starting_nav, max(initial, starting_nav)
            worst_drawdown = nav / peak - 1
            for index in sampled_steps:
                nav *= factors[index]
                peak = max(peak, nav)
                worst_drawdown = min(worst_drawdown, nav / peak - 1)
            if not math.isfinite(nav):
                raise ValueError("simulated ending value exceeds numeric range")
            endings, drawdowns = outcomes[name]
            endings.append(nav)
            drawdowns.append(worst_drawdown)

    return {
        "mode": "monte_carlo",
        "method": "shared moving-block bootstrap of realized daily portfolio returns",
        "market": sample["market"],
        "simulations": simulations,
        "horizon": horizon,
        "block_size": block_size,
        "seed": seed,
        "portfolio_results": [
            {
                "name": name,
                "ending_value": _quantiles(endings),
                "max_drawdown": _quantiles(drawdowns),
                "loss_probability": sum(
                    value < initial and not math.isclose(value, initial, rel_tol=1e-10)
                    for value in endings
                ) / simulations,
            }
            for name, (endings, drawdowns) in outcomes.items()
        ],
    }


def _holdout(spec, compare):
    if spec.get("contributions"):
        raise ValueError("holdout uses a fresh initial allocation in each sample")
    train_end = date.fromisoformat(spec["train_end"])
    if "end" in spec and date.fromisoformat(spec["end"]) <= train_end:
        raise ValueError("holdout end must be after train_end")
    objective = spec.get("objective", "annualized_twr")
    if objective not in HOLDOUT_OBJECTIVES:
        raise ValueError("holdout objective must be annualized_twr, sharpe, sortino, calmar, or max_drawdown")

    settings = _compare_spec(spec)
    train = compare({**settings, "end": train_end.isoformat()})
    test_start = train_end + timedelta(days=1)
    test = compare({**settings, "start": test_start.isoformat()})
    return Calculation(train.markets + test.markets, lambda: _holdout_results(
        spec, objective, train_end, train.evaluate(), test.evaluate))


def _holdout_results(spec, objective, train_end, train, evaluate_test):
    benchmark = spec.get("benchmark")
    ranked = [
        arm for arm in train["portfolios"]
        if arm["name"] != benchmark and arm["stats"].get(objective) is not None
    ]
    if not ranked:
        raise ValueError(f"holdout has no candidate with a defined training {objective}")
    selected = max(ranked, key=lambda arm: arm["stats"][objective])["name"]
    test = evaluate_test()
    return {
        "mode": "holdout",
        "objective": objective,
        "train_end": train_end,
        "selected": selected,
        "benchmark": benchmark,
        "training": {
            "market": train["market"],
            "rows": [{"name": arm["name"], "stats": arm["stats"]} for arm in train["portfolios"]],
        },
        "holdout": {
            "market": test["market"],
            "rows": [
                {"name": arm["name"], "stats": arm["stats"]}
                for arm in test["portfolios"] if arm["name"] in (selected, benchmark)
            ],
        },
    }


EXPERIMENTS = {
    "rebalance_sensitivity": _rebalance_sensitivity,
    "tactical_grid": _tactical_grid,
    "monte_carlo": _monte_carlo,
    "holdout": _holdout,
}


def prepare_experiment(spec, compare, charge):
    if spec["mode"] == "monte_carlo":
        return _monte_carlo(spec, compare, charge)
    return EXPERIMENTS[spec["mode"]](spec, compare)
