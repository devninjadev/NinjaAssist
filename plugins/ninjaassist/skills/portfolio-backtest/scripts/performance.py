"""Calculate performance statistics from a daily, cashflow-neutral ledger."""

import math
from itertools import groupby
from statistics import fmean, stdev


def returns(levels):
    return [after / before - 1 for before, after in zip(levels, levels[1:])]


def drawdown_from_peak(level, peak):
    depth = level / peak - 1
    return depth if depth < -1e-12 else 0.0


def drawdown_episodes(ledger):
    episodes = []
    peak_date = ledger[0]["date"]
    trough = None
    for row in ledger:
        if row["drawdown"] < 0:
            if trough is None or row["drawdown"] < trough["drawdown"]:
                trough = row
            continue
        if trough is not None:
            episodes.append(drawdown_episode(peak_date, trough, row["date"], True))
            trough = None
        peak_date = row["date"]
    if trough is not None:
        episodes.append(drawdown_episode(peak_date, trough, ledger[-1]["date"], False))
    return episodes


def drawdown_episode(peak_date, trough, end_date, recovered):
    return {
        "peak_date": peak_date,
        "trough_date": trough["date"],
        "end_date": end_date,
        "depth": trough["drawdown"],
        "duration_days": (end_date - peak_date).days,
        "recovered": recovered,
    }


def volatility(values):
    return stdev(values) if len(values) >= 2 else None


def ratio(numerator, denominator):
    if numerator is None or denominator is None or abs(denominator) <= 1e-14:
        return None
    return numerator / denominator


def diversification_ratio(ledger, closes, asset_volatilities=None):
    if asset_volatilities is None:
        asset_volatilities = {}
    lagged = [row["weights"] for row in ledger[:-1]]
    if len(lagged) < 2:
        return None
    symbols = sorted({symbol for weights in lagged for symbol, weight in weights.items()
                      if weight and symbol != "CASH"})
    pure_returns = [0.0] * len(lagged)
    numerator = 0.0
    for symbol in symbols:
        asset_returns = returns(closes[symbol])
        if symbol not in asset_volatilities:
            asset_volatilities[symbol] = volatility(asset_returns)
        weights = [row.get(symbol, 0.0) for row in lagged]
        numerator += fmean(weights) * asset_volatilities[symbol]
        for index, (weight, market_return) in enumerate(zip(weights, asset_returns)):
            pure_returns[index] += weight * market_return
    return ratio(numerator, volatility(pure_returns))


def sample_covariance(daily, reference):
    left, right = fmean(daily), fmean(reference)
    return math.fsum((a - left) * (b - right) for a, b in zip(daily, reference)) / (len(daily) - 1)


def beta_from_covariance(covariance, reference_volatility):
    return covariance / reference_volatility ** 2 if reference_volatility > 1e-14 else None


def portfolio_metrics(ledger, closes, *, annualized_twr, max_drawdown, annualization,
                      benchmark_ledger=None, risk_free_rate=0.0, risk_free_closes=None,
                      beta_closes=None, beta_enabled=True, asset_volatilities=None):
    levels = [row["twr_index"] for row in ledger]
    daily = returns(levels)
    if risk_free_closes is None:
        daily_rate = math.expm1(math.log1p(risk_free_rate) / annualization)
        excess = daily if daily_rate == 0 else [change - daily_rate for change in daily]
    else:
        if len(risk_free_closes) != len(ledger):
            raise ValueError("risk-free series and portfolio ledger must cover the same dates")
        excess = [change - cash for change, cash in zip(daily, returns(risk_free_closes))]

    underwater = [row["drawdown"] for row in ledger if row["drawdown"] < 0]
    ulcer = math.sqrt(math.fsum(depth ** 2 for depth in underwater) / len(ledger))
    scale = math.sqrt(annualization)
    daily_excess_mean = fmean(excess) if excess else None
    sharpe = sortino = upi = None
    if daily_excess_mean is not None:
        downside = math.sqrt(fmean(min(0.0, value) ** 2 for value in excess))
        excess_volatility = volatility(excess)
        sharpe = ratio(daily_excess_mean * scale, excess_volatility)
        sortino = ratio(daily_excess_mean * scale, downside)
        upi = ratio(daily_excess_mean * annualization, ulcer)

    beta = correlation = tracking_error = None
    if benchmark_ledger is not None:
        if [row["date"] for row in ledger] != [row["date"] for row in benchmark_ledger]:
            raise ValueError("benchmark and portfolio ledger must cover the same dates")
        benchmark = returns([row["twr_index"] for row in benchmark_ledger])
        if len(daily) >= 2:
            covariance = sample_covariance(daily, benchmark)
            portfolio_volatility = excess_volatility if excess is daily else stdev(daily)
            benchmark_volatility = stdev(benchmark)
            if beta_enabled and beta_closes is None:
                beta = beta_from_covariance(covariance, benchmark_volatility)
            correlation = (covariance / (portfolio_volatility * benchmark_volatility)
                           if min(portfolio_volatility, benchmark_volatility) > 1e-14 else None)
            if correlation is not None:
                correlation = max(-1.0, min(1.0, correlation))
            tracking_error = stdev(a - b for a, b in zip(daily, benchmark)) * scale
    if beta_closes is not None:
        if len(beta_closes) != len(ledger):
            raise ValueError("beta reference and portfolio ledger must cover the same dates")
        if beta_enabled and len(daily) >= 2:
            reference = returns(beta_closes)
            beta = beta_from_covariance(sample_covariance(daily, reference), stdev(reference))

    return {
        "avg_drawdown": fmean(underwater) if underwater else 0.0,
        "longest_drawdown_days": max(
            (episode["duration_days"] for episode in drawdown_episodes(ledger)), default=0
        ),
        "sharpe": sharpe,
        "sortino": sortino,
        "calmar": ratio(annualized_twr, abs(max_drawdown)),
        "ulcer_index": ulcer,
        "upi": upi,
        "diversification_ratio": diversification_ratio(ledger, closes, asset_volatilities),
        "beta": beta,
        "benchmark_correlation": correlation,
        "tracking_error": tracking_error,
    }


PERIODS = {
    "monthly": lambda day: f"{day.year:04d}-{day.month:02d}",
    "quarterly": lambda day: f"{day.year:04d}-Q{(day.month - 1) // 3 + 1}",
    "yearly": lambda day: f"{day.year:04d}",
}


def period_returns(ledger, period):
    reports = []
    previous = 1.0
    for key, observations in groupby(ledger, key=lambda row: period(row["date"])):
        rows = list(observations)
        first, last = rows[0], rows[-1]
        reports.append({
            "period": key,
            "start": first["date"],
            "end": last["date"],
            "observations": len(rows),
            "return": last["twr_index"] / previous - 1,
        })
        previous = last["twr_index"]
    return reports


def join_drawdown_ranges(left, right):
    left_max, left_min, left_drawdown = left
    right_max, right_min, right_drawdown = right
    return (
        max(left_max, right_max),
        min(left_min, right_min),
        min(left_drawdown, right_drawdown, drawdown_from_peak(right_min, left_max)),
    )


def rolling_drawdowns(levels, window):
    outgoing, incoming = [], []
    for index, level in enumerate(levels):
        point = (level, level, 0.0)
        incoming.append((point, join_drawdown_ranges(incoming[-1][1], point) if incoming else point))
        if index > window:
            if not outgoing:
                while incoming:
                    value, _ = incoming.pop()
                    aggregate = join_drawdown_ranges(value, outgoing[-1][1]) if outgoing else value
                    outgoing.append((value, aggregate))
            outgoing.pop()
        if index >= window:
            if outgoing and incoming:
                yield join_drawdown_ranges(outgoing[-1][1], incoming[-1][1])[2]
            else:
                yield (incoming or outgoing)[-1][1][2]


def rolling_metrics(ledger, annualization, window):
    levels = [row["twr_index"] for row in ledger]
    daily = returns(levels)
    if window > len(daily):
        return []
    reports = []
    sum_returns, sum_squared = 0.0, 0.0
    drawdowns = rolling_drawdowns(levels, window)
    for index, change in enumerate(daily):
        sum_returns += change
        sum_squared += change ** 2
        if index >= window:
            removed = daily[index - window]
            sum_returns -= removed
            sum_squared -= removed ** 2
        if index + 1 < window:
            continue

        end = index + 1
        start = end - window
        start_day, end_day = ledger[start]["date"], ledger[end]["date"]
        factor = levels[end] / levels[start]
        exponent = math.log(factor) * 365.25 / (end_day - start_day).days
        annualized = math.expm1(exponent) if exponent < 709 else None
        rolling_volatility = None
        if window > 1:
            variation = max(0.0, sum_squared - sum_returns ** 2 / window)
            rolling_volatility = math.sqrt(annualization * variation / (window - 1))
        reports.append({
            "start": start_day,
            "end": end_day,
            "sessions": window,
            "cumulative_twr": factor - 1,
            "annualized_twr": annualized,
            "volatility": rolling_volatility,
            "max_drawdown": next(drawdowns),
        })
    return reports


def diagnostics(ledger, *, annualization, rolling_windows=()):
    return {
        "drawdown_episodes": drawdown_episodes(ledger),
        "period_returns": {name: period_returns(ledger, period) for name, period in PERIODS.items()},
        "rolling": {str(window): rolling_metrics(ledger, annualization, window)
                    for window in rolling_windows},
    }
