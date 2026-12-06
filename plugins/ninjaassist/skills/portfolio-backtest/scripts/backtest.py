#!/usr/bin/env python3
"""Replay long-only portfolios on a daily closing-price panel."""
from __future__ import annotations

from bisect import bisect_left
from calendar import monthrange
from collections import deque
import csv
import hashlib
import io
from dataclasses import dataclass
from datetime import date
from itertools import chain
import json
import math
import os
from pathlib import Path
from statistics import fmean, stdev
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ninjaassist" / "scripts"))
from analysis_io import AnalysisArgumentParser, MAX_OUTPUT_BYTES, csv_rows, read_json, terminal_text
from analysis_consent import InputConfirmationRequired, input_consent

from experiments import Calculation, EXPERIMENTS, prepare_experiment
from performance import diagnostics, drawdown_from_peak, portfolio_metrics


CASH = "CASH"
FEE_SOLVER_STEPS = 48
RETURN_SOLVER_STEPS = 72
PERIODS = {
    "daily": date.toordinal,
    "weekly": lambda day: (day.toordinal() - 1) // 7,
    "monthly": lambda day: day.year * 12 + day.month - 1,
    "quarterly": lambda day: day.year * 4 + (day.month - 1) // 3,
    "semiannual": lambda day: day.year * 2 + (day.month - 1) // 6,
    "yearly": lambda day: day.year,
}


@dataclass(frozen=True)
class Market:
    dates: list
    closes: dict
    start: int
    end: int
    metadata: dict


@dataclass(frozen=True)
class Signal:
    symbol: str
    kind: str
    lookback: int
    lag: int
    threshold: float
    risk_on: dict
    risk_off: dict


@dataclass(frozen=True)
class RebalancePolicy:
    frequency: str
    offset: int = 0
    band: float | None = None
    anchor: str = "first"

    def calendar_work(self, start, end):
        if self.frequency in {"none", "daily"}:
            return 0
        return end - start + 1 + start.bit_length()

    def event_bound(self, dates, start, end):
        if start > end or self.frequency == "none":
            return 0
        if self.frequency == "daily":
            return end - start + 1
        period = PERIODS[self.frequency]
        last = period(dates[end])
        groups = last - period(dates[start]) + 1
        if self.anchor == "last" and last == period(dates[-1]):
            groups -= 1
        return min(groups, end - start + 1)

    def sessions(self, dates, start=0):
        if start >= len(dates) or self.frequency == "none":
            return set()
        if self.frequency == "daily":
            return range(start, len(dates))

        period = PERIODS[self.frequency]
        current = period(dates[start])
        lower, upper = 0, start
        while lower < upper:
            middle = (lower + upper) // 2
            if period(dates[middle]) < current:
                lower = middle + 1
            else:
                upper = middle

        # Preserve the first active period's original offsets without
        # revisiting the skipped history.
        group_start = lower
        scheduled = set()
        for index in range(start + 1, len(dates)):
            following = period(dates[index])
            if following == current:
                continue
            selected = (group_start + self.offset if self.anchor == "first"
                        else index - 1 - self.offset)
            if max(start, group_start) <= selected < index:
                scheduled.add(selected)
            group_start, current = index, following
        if self.anchor == "first" and start <= group_start + self.offset < len(dates):
            scheduled.add(group_start + self.offset)
        return scheduled

    def outside_band(self, holdings, target, equity):
        if self.band is None or not equity:
            return False
        for symbol in holdings.keys() | target.keys():
            drift = abs(holdings.get(symbol, 0.0) / equity - target.get(symbol, 0.0))
            if drift >= self.band or math.isclose(drift, self.band, rel_tol=1e-12):
                return True
        return False


@dataclass(frozen=True)
class DrawdownFilter:
    symbol: str
    lookback: int
    threshold: float

    def regimes(self, market):
        series = market.closes[self.symbol]
        first = max(market.start, self.lookback)
        for _ in range(market.start, min(first, market.end)):
            yield "unavailable"
        if first < market.end:
            peaks = window_levels(series, first - 1, market.end - 2, self.lookback, "drawdown")
            for start, peak in enumerate(peaks, start=first):
                yield "drawdown" if series[start - 1] <= peak * (1 - self.threshold) else "other"


@dataclass(frozen=True)
class Portfolio:
    name: str
    target: dict
    rebalance: RebalancePolicy
    signal: Signal | None = None


def number(value, label, minimum=0):
    if type(value) not in (int, float) or not math.isfinite(value) or value < minimum:
        raise ValueError(f"{label} must be a finite number >= {minimum}")
    return float(value)


def integer(value, label):
    if type(value) is not int or value < 1:
        raise ValueError(f"{label} must be a positive integer")
    return value


def iso_day(value):
    if not isinstance(value, str) or len(value) != 10:
        raise ValueError("dates must use YYYY-MM-DD")
    return date.fromisoformat(value)


def weights(value):
    if not isinstance(value, dict) or not value:
        raise ValueError("weights must be an object of symbol-to-fraction values")
    target = {symbol: number(weight, f"weight of {symbol}") for symbol, weight in value.items()}
    if not math.isclose(sum(target.values()), 1, rel_tol=0, abs_tol=1e-9):
        raise ValueError("weights must sum to 1")
    total = sum(target.values())
    return {symbol: weight / total for symbol, weight in target.items() if weight > 0}


def schedule(config):
    value = config.get("rebalance", "none")
    if isinstance(value, str):
        value = {"frequency": value}
    if not isinstance(value, dict) or value.keys() - {"frequency", "offset", "band", "anchor"}:
        raise ValueError("rebalance requires a cadence or an object with frequency, offset, band, or anchor")
    frequency = value.get("frequency", "none")
    if not isinstance(frequency, str) or (frequency != "none" and frequency not in PERIODS):
        raise ValueError("rebalance frequency must be one of: none, " + ", ".join(PERIODS))
    offset = value.get("offset", 0)
    if type(offset) is not int or offset < 0 or (offset and frequency in {"daily", "none"}):
        raise ValueError("rebalance offset must be a nonnegative integer; daily and none require zero")
    anchor = value.get("anchor", "first")
    if anchor not in ("first", "last") or (frequency == "none" and anchor != "first"):
        raise ValueError("rebalance anchor must be first or last; none requires first")
    band = None
    if "band" in value:
        band = number(value["band"], "rebalance band")
        if not 0 < band < 1:
            raise ValueError("rebalance band must be between 0 and 1")
    return RebalancePolicy(frequency, offset, band, anchor)


def parse_drawdown_filter(config):
    symbol = config["symbol"]
    if not isinstance(symbol, str) or not symbol or symbol == CASH:
        raise ValueError("drawdown_filter.symbol must identify a price series")
    threshold = number(config["threshold"], "drawdown filter threshold")
    if not 0 < threshold < 1:
        raise ValueError("drawdown filter threshold must be between 0 and 1")
    return DrawdownFilter(symbol, integer(config["lookback"], "drawdown filter lookback"), threshold)


def parse_portfolio(config):
    name = config["name"]
    if not isinstance(name, str) or not name.strip():
        raise ValueError("portfolio names must be nonempty strings")
    if ("weights" in config) == ("signal" in config):
        raise ValueError(f"{name}: specify exactly one of weights or signal")
    if "weights" in config:
        return Portfolio(name, weights(config["weights"]), schedule(config))
    signal = config["signal"]
    rule = parse_signal(signal, weights(signal["risk_on"]), weights(signal["risk_off"]))
    return Portfolio(name, {}, schedule(config), rule)


def parse_signal(signal, risk_on, risk_off):
    kind = signal["kind"]
    if kind not in ("sma", "drawdown"):
        raise ValueError("signal kind must be sma or drawdown")
    if not isinstance(signal["symbol"], str) or not signal["symbol"] or signal["symbol"] == CASH:
        raise ValueError("signal symbol must identify a price series")
    threshold = number(signal["threshold"], "drawdown threshold") if kind == "drawdown" else 0
    if kind == "drawdown" and not 0 < threshold < 1:
        raise ValueError("drawdown threshold must be between 0 and 1")
    return Signal(signal["symbol"], kind, integer(signal["lookback"], "lookback"),
                  integer(signal.get("lag", 1), "lag"), threshold, risk_on, risk_off)


def read_market(path, symbols, spec, warmup):
    symbols = sorted(set(symbols) - {CASH})
    with csv_rows(path) as reader:
        fields = reader.fieldnames or []
        if "date" not in fields or len(set(fields)) != len(fields):
            raise ValueError("CSV requires a date column and unique headers")
        missing = set(symbols) - set(fields)
        if missing:
            raise ValueError(f"CSV lacks symbols: {', '.join(sorted(missing))}")
        panel = {}
        for row in reader:
            if (len(panel) + 1) * max(1, len(symbols)) > MAX_PANEL_CELLS:
                raise ValueError("price panel exceeds the cell limit; reduce dates or symbols")
            if None in row:
                raise ValueError(f"CSV line {reader.line_num} has extra columns")
            day = iso_day(row["date"])
            if day in panel:
                raise ValueError(f"duplicate session {day}")
            parsed = {}
            for symbol in symbols:
                raw = row[symbol]
                if raw is not None and raw.strip():
                    close = float(raw)
                    if not math.isfinite(close) or close <= 0:
                        raise ValueError(f"{symbol} at {day}: close must be finite and positive")
                    parsed[symbol] = close
            panel[day] = parsed
    if not panel:
        raise ValueError("CSV has no sessions")
    days = sorted(panel)
    requested_start = iso_day(spec["start"]) if "start" in spec else None
    requested_end = iso_day(spec["end"]) if "end" in spec else None
    if requested_start and requested_end and requested_start > requested_end:
        raise ValueError("start must not be after end")
    firsts, lasts = [days[0]], [days[-1]]
    for symbol in symbols:
        available = [day for day in days if symbol in panel[day]]
        if not available:
            raise ValueError(f"{symbol} has no usable closes")
        firsts.append(available[0])
        lasts.append(available[-1])
    common_start, common_end = max(firsts), min(lasts)
    dates = [day for day in days if common_start <= day <= common_end
             and (requested_end is None or day <= requested_end)]
    for day in dates:
        missing = set(symbols) - panel[day].keys()
        if missing:
            raise ValueError(f"missing interior closes on {day}: {', '.join(sorted(missing))}")
    first_requested = bisect_left(dates, requested_start) if requested_start else 0
    start = max(first_requested, warmup)
    if len(dates) - start < 2:
        raise ValueError("comparison needs at least two common sessions after dates and warmup")
    metadata = {}
    for field in ("source", "currency", "price_basis"):
        value = spec[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a nonempty string")
        metadata[field] = value
    metadata.update(
        requested_start=requested_start, requested_end=requested_end,
        input_start=days[0], input_end=days[-1],
        common_start=common_start, common_end=common_end,
        effective_start=dates[start], effective_end=dates[-1],
        sessions=len(dates) - start, warmup_required_sessions=warmup,
        warmup_start_shift=max(0, start - first_requested),
        discarded_leading_sessions=bisect_left(days, common_start),
        discarded_trailing_sessions=len(days) - bisect_left(days, common_end) - 1,
        annualization=integer(spec.get("annualization", 252), "annualization"),
    )
    closes = {symbol: [panel[day][symbol] for day in dates] for symbol in symbols}
    return Market(dates, closes, start, len(dates) - 1, metadata)


def mark(market, holdings, index):
    for symbol, amount in holdings.items():
        if symbol != CASH:
            series = market.closes[symbol]
            holdings[symbol] = amount * (series[index] / series[index - 1])


def rebalance(holdings, target, rate):
    total = sum(holdings.values())
    symbols = sorted((holdings.keys() | target.keys()) - {CASH})

    def trades_at(equity):
        return {symbol: equity * target.get(symbol, 0) - holdings.get(symbol, 0)
                for symbol in symbols}

    equity = total
    if rate:
        positions = [(target.get(symbol, 0), holdings.get(symbol, 0)) for symbol in symbols]
        lower, upper = 0.0, total
        for _ in range(FEE_SOLVER_STEPS):
            midpoint = (lower + upper) / 2
            notional = sum(abs(midpoint * weight - amount) for weight, amount in positions)
            if midpoint + rate * notional > total:
                upper = midpoint
            else:
                lower = midpoint
        equity = (lower + upper) / 2
    deltas = trades_at(equity)
    notional = sum(abs(delta) for delta in deltas.values())
    cost = rate * notional
    holdings.clear()
    holdings.update({symbol: (total - cost) * weight for symbol, weight in target.items()})
    return deltas, notional, cost


def window_levels(series, first, last, size, kind):
    """Yield the same rounded SMA or maximum for each observation in order."""
    if kind == "drawdown":
        peaks = deque()
        for i in range(first - size + 1, last + 1):
            if peaks and peaks[0] <= i - size:
                peaks.popleft()
            while peaks and series[peaks[-1]] <= series[i]:
                peaks.pop()
            peaks.append(i)
            if i >= first:
                yield series[peaks[0]]
        return
    if size <= 64:
        for i in range(first, last + 1):
            yield fmean(series[i - size + 1:i + 1])
        return

    # All binary64 prices are exact multiples of 2**-1074. Add and remove
    # integer units to avoid rolling drift at the strategy's trade threshold.
    unit = 1 << 1074
    amounts = deque()
    total = 0
    for i in range(first - size + 1, last + 1):
        numerator, denominator = series[i].as_integer_ratio()
        amount = numerator << (1075 - denominator.bit_length())
        if len(amounts) == size:
            total -= amounts.popleft()
        amounts.append(amount)
        total += amount
        if i >= first:
            # Round the sum before division, just as fmean does.
            yield (total / unit) / size


def signal_observations(market, signal):
    series = market.closes[signal.symbol]
    first, last = market.start - signal.lag, market.end - signal.lag
    levels = window_levels(series, first, last, signal.lookback, signal.kind)
    for i, level in enumerate(levels, start=first):
        threshold = level if signal.kind == "sma" else level * (1 - signal.threshold)
        is_on = series[i] > threshold
        yield is_on, (signal.risk_on if is_on else signal.risk_off), market.dates[i]


def annualized_return(factor, years):
    try:
        result = math.expm1(math.log(factor) / years)
    except (ValueError, OverflowError):
        return None
    return result if math.isfinite(result) else None


def money_weighted_return(start, end, flows, ending):
    years = (end - start).days / 365.25
    amounts = [((end - day).days / 365.25, amount / ending)
               for day, amount in flows.items()]

    def excess(log_growth):
        terms = [elapsed * log_growth for elapsed, _ in amounts]
        if max(terms) > 700:
            return math.inf
        return math.fsum(amount * math.exp(power)
                         for power, (_, amount) in zip(terms, amounts)) - 1

    if excess(-745 / years) >= 0 or excess(709) <= 0:
        return None
    lower, upper = -745 / years, 709.0
    for _ in range(RETURN_SOLVER_STEPS):
        midpoint = (lower + upper) / 2
        if excess(midpoint) > 0:
            upper = midpoint
        else:
            lower = midpoint
    return math.expm1((lower + upper) / 2)


def replay(market, portfolio, initial, rate, contributions):
    holdings = {CASH: initial}
    ledger, trades, daily_returns = [], [], []
    target, last_state = portfolio.target, None
    total_notional, total_fees = 0.0, 0.0
    cumulative, peak, max_drawdown = 1.0, 1.0, 0.0
    switches, rebalances = 0, 0
    previous = initial
    policy = portfolio.rebalance
    scheduled = policy.sessions(market.dates, market.start)
    observations = signal_observations(market, portfolio.signal) if portfolio.signal else None
    for index in range(market.start, market.end + 1):
        day = market.dates[index]
        first = index == market.start
        contribution = contributions.get(day, 0.0)
        band_hit = not first and policy.outside_band(holdings, target, previous)
        if not first:
            mark(market, holdings, index)
        marked = sum(holdings.values())
        holdings[CASH] = holdings.get(CASH, 0.0) + contribution
        observed, state = None, last_state
        if observations is not None:
            state, target, observed = next(observations)
        switched = not first and state != last_state
        last_state = state
        switches += switched
        reason = next((label for active, label in (
            (first, "initial"), (switched, "signal_switch"), (contribution, "contribution"),
            (index in scheduled, "calendar"), (band_hit, "band"),
        ) if active), None)
        if reason:
            deltas, notional, cost = rebalance(holdings, target, rate)
            total_notional += notional
            total_fees += cost
            rebalances += reason in {"calendar", "band"} and notional > marked * 1e-12
            trades.append(dict(date=day, signal_date=observed, state=state, switched=switched,
                               contribution=contribution, target=target, asset_trades=deltas,
                               gross_notional=notional, fee=cost, reason=reason))
        ending = sum(holdings.values())
        factor = (marked / previous) * (ending / (marked + contribution))
        cumulative *= factor
        if not first:
            daily_returns.append(factor - 1)
        peak = max(peak, cumulative)
        drawdown = drawdown_from_peak(cumulative, peak)
        max_drawdown = min(max_drawdown, drawdown)
        ledger.append(dict(date=day, nav=ending, cash=holdings.get(CASH, 0.0),
                           contribution=contribution + (initial if first else 0.0),
                           twr_index=cumulative, drawdown=drawdown, state=state,
                           weights={symbol: value / ending for symbol, value in holdings.items()}))
        previous = ending
    start, end = market.dates[market.start], market.dates[market.end]
    years = (end - start).days / 365.25
    annualized = annualized_return(cumulative, years)
    flows = {**contributions, start: initial + contributions.get(start, 0.0)}
    stats = dict(ending_value=ending, total_contributions=sum(flows.values()),
                 cumulative_twr=cumulative - 1, annualized_twr=annualized,
                 cagr=annualized_return(ending / sum(flows.values()), years)
                 if len(flows) == 1 else None,
                 mwrr=money_weighted_return(start, end, flows, ending),
                 max_drawdown=max_drawdown, volatility=stdev(daily_returns)
                 * math.sqrt(market.metadata["annualization"]) if len(daily_returns) > 1 else None,
                 gross_notional=total_notional, fees=total_fees, switches=switches,
                 rebalances=rebalances)
    return dict(name=portfolio.name, stats=stats, ledger=ledger, trades=trades)


def add_months(day, months):
    months_since_zero = day.year * 12 + day.month - 1 + months
    year, month_index = divmod(months_since_zero, 12)
    month = month_index + 1
    return date(year, month, min(day.day, monthrange(year, month)[1]))


def purchase(holdings, amount, target, rate):
    equity = amount / (1 + rate * (1 - target.get(CASH, 0)))
    for symbol, weight in target.items():
        holdings[symbol] = holdings.get(symbol, 0.0) + equity * weight
    return amount - equity


def buy_and_hold_path(market, target, reserve, rate, initial, installments, start, end, ratios):
    invested, side_cash, fees = {}, initial, 0.0
    purchases = []
    first = start + 1
    # Each balance compounds in the original daily order between purchases.
    # The final interval values the holdings through the end of the window.
    for index, amount in chain(installments.items(), ((end, None),)):
        for symbol, value in invested.items():
            if symbol != CASH:
                for factor in ratios[symbol][first:index + 1]:
                    value *= factor
                invested[symbol] = value
        if reserve in ratios:
            for factor in ratios[reserve][first:index + 1]:
                side_cash *= factor
        if amount is not None:
            payment = min(side_cash, amount)
            if payment:
                fees += purchase(invested, payment, target, rate)
            purchases.append(dict(date=market.dates[index], amount=payment))
            side_cash -= payment
        first = index + 1
    return sum(invested.values()) + side_cash, side_cash, fees, purchases


def funding_path(market, target, policy, scheduled, reserve, rate, initial, installments,
                 start, end, price_ratios=None):
    if policy.frequency == "none" and policy.band is None and price_ratios is not None:
        return buy_and_hold_path(market, target, reserve, rate, initial, installments,
                                 start, end, price_ratios)

    invested, side_cash = {}, initial
    reserve_prices = market.closes.get(reserve)
    fees = 0.0
    actual_purchases = []
    for index in range(start, end + 1):
        band_hit = False
        if index > start:
            if policy.band is not None:
                band_hit = policy.outside_band(invested, target, sum(invested.values()))
            if price_ratios is None:
                mark(market, invested, index)
                if reserve_prices is not None:
                    side_cash *= reserve_prices[index] / reserve_prices[index - 1]
            else:
                for symbol, amount in invested.items():
                    if symbol != CASH:
                        invested[symbol] = amount * price_ratios[symbol][index]
                if reserve_prices is not None:
                    side_cash *= price_ratios[reserve][index]
        installment = min(side_cash, installments.get(index, 0.0))
        if index > start and (index in scheduled or band_hit):
            invested[CASH] = invested.get(CASH, 0.0) + installment
            _, _, cost = rebalance(invested, target, rate)
            fees += cost
        elif installment:
            fees += purchase(invested, installment, target, rate)
        if index in installments:
            actual_purchases.append(dict(date=market.dates[index], amount=installment))
        side_cash -= installment
    return sum(invested.values()) + side_cash, side_cash, fees, actual_purchases

def percentile(values, fraction):
    position = (len(values) - 1) * fraction
    lower = int(position)
    return values[lower] + (values[math.ceil(position)] - values[lower]) * (position - lower)


def dca_window_bounds(market, months):
    dates = market.dates
    last = dates[market.end]
    for start in range(market.start, market.end):
        day = dates[start]
        remaining_months = (last.year - day.year) * 12 + last.month - day.month
        if months > remaining_months:
            break
        end = bisect_left(dates, add_months(day, months), lo=start)
        if end > market.end:
            break
        yield start, end


def rolling_dca(market, spec, target, rate, initial, reserve, drawdown_filter=None):
    months = integer(spec["months"], "months")
    policy = schedule(spec)
    dates = market.dates
    scheduled = policy.sessions(dates, market.start)
    price_ratios = {
        symbol: [1.0] + [prices[index] / prices[index - 1]
                         for index in range(1, len(prices))]
        for symbol, prices in market.closes.items()
    }
    windows = []
    regimes = drawdown_filter.regimes(market) if drawdown_filter else None
    for start, end in dca_window_bounds(market, months):
        day = dates[start]
        installments = {}
        for month in range(months):
            index = bisect_left(dates, add_months(day, month), lo=start, hi=end + 1)
            installments[index] = installments.get(index, 0) + initial / months
        lump, _, lump_fees, _ = funding_path(
            market, target, policy, scheduled, None, rate, initial, {start: initial}, start, end,
            price_ratios=price_ratios)
        dca, cash, dca_fees, purchases = funding_path(
            market, target, policy, scheduled, reserve, rate, initial, installments, start, end,
            price_ratios=price_ratios)
        window = dict(start=day, end=dates[end], lump_sum_ending=lump,
                      dca_ending=dca, dca_reserve=cash, dca_purchases=purchases,
                      lump_sum_fees=lump_fees, dca_fees=dca_fees, difference=lump - dca)
        if regimes is not None:
            window["regime"] = next(regimes)
        windows.append(window)
    if not windows:
        raise ValueError("no complete rolling windows for the requested DCA horizon")
    summary = summarize_dca(windows, initial, months, reserve)
    result = dict(mode="dca", market=market.metadata, summary=summary, windows=windows)
    if drawdown_filter:
        groups = {"drawdown": [], "other": [], "unavailable": []}
        for window in windows:
            groups[window["regime"]].append(window)
        result["regimes"] = {
            name: summarize_dca(rows, initial, months, reserve) for name, rows in groups.items()
        }
    return result


def summarize_dca(windows, initial, months, reserve):
    if not windows:
        return {"windows": 0, "initial": initial, "months": months, "reserve": reserve or CASH}
    differences = sorted(window["difference"] for window in windows)
    tolerance = initial * 1e-10
    lump_wins = sum(value > tolerance for value in differences)
    dca_wins = sum(value < -tolerance for value in differences)
    count = len(windows)
    return dict(windows=count, initial=initial, months=months, reserve=reserve or CASH,
                first_window=windows[0]["start"], last_window=windows[-1]["start"],
                last_window_end=windows[-1]["end"], lump_win_rate=lump_wins / count,
                dca_win_rate=dca_wins / count, tie_rate=1 - (lump_wins + dca_wins) / count,
                difference_mean=fmean(differences), difference_p10=percentile(differences, .1),
                difference_median=percentile(differences, .5),
                difference_p90=percentile(differences, .9))


def tactical_funding(market, target, trigger, contributions, reserve, rate, max_wait_days):
    lots = deque()
    invested, reserve_units = {}, 0.0
    reserve_prices = market.closes.get(reserve)
    index_value, peak, maximum_drawdown = 1.0, 1.0, 0.0
    fees, previous = 0.0, 0.0
    ledger, purchases = [], []
    observations = signal_observations(market, trigger[0]) if trigger else None
    for index in range(market.start, market.end + 1):
        day = market.dates[index]
        if index > market.start:
            mark(market, invested, index)
        unit_price = reserve_prices[index] if reserve_prices is not None else 1.0
        gross = sum(invested.values()) + reserve_units * unit_price
        contribution = contributions.get(day, 0.0)
        if contribution:
            units = contribution / unit_price
            lots.append((day, units))
            reserve_units += units
        state, observed, deploy = None, None, True
        if observations is not None:
            state, _, observed = next(observations)
            deploy = state is trigger[1]
        reason = ("immediate" if trigger is None else "signal") if deploy else "deadline"
        purchased_units = 0.0
        while lots and (deploy or (
            max_wait_days is not None and (day - lots[0][0]).days >= max_wait_days
        )):
            _, units = lots.popleft()
            purchased_units += units
        if purchased_units:
            reserve_units = max(0.0, reserve_units - purchased_units) if lots else 0.0
            amount = purchased_units * unit_price
            cost = purchase(invested, amount, target, rate)
            fees += cost
            purchases.append(dict(date=day, amount=amount, fee=cost, reason=reason,
                                  signal_date=observed, signal_state=state))
        reserve_value = reserve_units * unit_price
        investment_value = sum(invested.values())
        ending = investment_value + reserve_value
        if previous:
            index_value *= gross / previous
        if gross + contribution:
            index_value *= ending / (gross + contribution)
        peak = max(peak, index_value)
        drawdown = drawdown_from_peak(index_value, peak)
        maximum_drawdown = min(maximum_drawdown, drawdown)
        ledger.append(dict(date=day, nav=ending, invested=investment_value, reserve=reserve_value,
                           contribution=contribution, twr_index=index_value, drawdown=drawdown))
        previous = ending
    funded = min(contributions)
    years = (market.dates[market.end] - funded).days / 365.25
    stats = dict(ending_value=ending, invested_value=investment_value, reserve_value=reserve_value,
                 total_contributions=sum(contributions.values()), fees=fees,
                 purchase_count=len(purchases), cumulative_twr=index_value - 1,
                 annualized_twr=annualized_return(index_value, years) if years else None,
                 mwrr=money_weighted_return(funded, market.dates[market.end], contributions, ending)
                 if years else None, max_drawdown=maximum_drawdown)
    return dict(stats=stats, ledger=ledger, purchases=purchases)


def prepare_tactical_dca(path, spec, initial, rate, budget):
    target = weights(spec["weights"])
    reserve = spec.get("reserve", CASH)
    if not isinstance(reserve, str) or not reserve:
        raise ValueError("reserve must be a symbol or CASH")
    if schedule(spec) != RebalancePolicy("none"):
        raise ValueError("tactical DCA accepts trade-only target weights with rebalance none")
    trigger = spec["trigger"]
    when = trigger.get("when", "risk_off")
    if when not in ("risk_on", "risk_off"):
        raise ValueError("trigger when must be risk_on or risk_off")
    rule = parse_signal(trigger, {}, {})
    max_wait = integer(spec["max_wait_days"], "max_wait_days") if "max_wait_days" in spec else None
    monthly = number(spec.get("monthly_contribution", 0), "monthly_contribution")
    warmup = rule.lookback + rule.lag - 1
    market = read_market(path, set(target) | {reserve, rule.symbol}, spec, warmup)
    sessions = market.end - market.start + 1
    budget.charge(work=2 * sessions * len(target) + signal_work(market, rule),
                  records=4 * sessions)
    dates = market.dates[market.start:market.end + 1]
    active = set(dates)
    contributions = {}
    if initial:
        contributions[dates[0]] = initial
    previous_month = None
    for day in dates:
        month = (day.year, day.month)
        if monthly and month != previous_month:
            contributions[day] = contributions.get(day, 0.0) + monthly
        previous_month = month
    for key, amount in spec.get("contributions", {}).items():
        day = iso_day(key)
        if day not in active:
            raise ValueError(f"contribution {day} is not in the effective session calendar")
        amount = number(amount, f"contribution {day}")
        if amount:
            contributions[day] = contributions.get(day, 0.0) + amount
    if not contributions:
        raise ValueError("tactical DCA needs initial funds or contributions")
    budget.charge(work=2 * len(contributions) * (RETURN_SOLVER_STEPS + 2))

    def evaluate():
        regular = tactical_funding(market, target, None, contributions, reserve, rate, None)
        tactical = tactical_funding(market, target, (rule, when == "risk_on"),
                                   contributions, reserve, rate, max_wait)
        return dict(mode="tactical_dca", market=market.metadata, reserve=reserve,
                    max_wait_days=max_wait, regular=regular, tactical=tactical,
                    ending_value_difference=tactical["stats"]["ending_value"] - regular["stats"]["ending_value"])
    return Calculation((market,), evaluate)


def attach_performance(results, market, spec, benchmark, risk_free_symbol, risk_free_rate):
    active = slice(market.start, market.end + 1)
    closes = {symbol: prices[active] for symbol, prices in market.closes.items()}
    benchmark_arm = next((arm for arm in results if arm["name"] == benchmark), None)
    beta_symbol = spec.get("beta_benchmark")
    beta_enabled = beta_symbol is not None or "beta_benchmark" not in spec
    beta_reference = None
    if beta_symbol is not None:
        beta_reference = {"symbol": beta_symbol}
    elif beta_enabled and benchmark_arm is not None:
        beta_reference = {"portfolio": benchmark}
    market.metadata["beta_benchmark"] = beta_reference
    cash_closes = closes.get(risk_free_symbol)
    market.metadata["risk_free"] = (
        {"symbol": risk_free_symbol} if risk_free_symbol else {"annual_rate": risk_free_rate}
    )
    windows = spec.get("rolling_windows", [])
    show_diagnostics = spec.get("diagnostics", False)
    if type(show_diagnostics) is not bool:
        raise ValueError("diagnostics must be true or false")
    selected = spec.get("metrics")
    if selected is not None and (
        not isinstance(selected, list) or not selected or
        any(not isinstance(name, str) for name in selected) or len(set(selected)) != len(selected)
    ):
        raise ValueError("metrics must list unique metric names")
    annualization = market.metadata["annualization"]
    asset_volatilities = {}
    for arm in results:
        stats, ledger = arm["stats"], arm["ledger"]
        stats.update(portfolio_metrics(
            ledger, closes, annualized_twr=stats["annualized_twr"],
            max_drawdown=stats["max_drawdown"], annualization=annualization,
            benchmark_ledger=benchmark_arm["ledger"] if benchmark_arm else None,
            risk_free_rate=risk_free_rate, risk_free_closes=cash_closes,
            beta_closes=closes.get(beta_symbol), beta_enabled=beta_enabled, asset_volatilities=asset_volatilities,
        ))
        traded_ex_initial = stats["gross_notional"] - arm["trades"][0]["gross_notional"]
        stats["gross_turnover"] = traded_ex_initial / fmean(row["nav"] for row in ledger)
        if selected is not None:
            unknown = set(selected) - stats.keys()
            if unknown:
                raise ValueError("unavailable metrics: " + ", ".join(sorted(unknown)))
            arm["selected_stats"] = {name: stats[name] for name in selected}
        if show_diagnostics or windows:
            arm["diagnostics"] = diagnostics(ledger, annualization=annualization,
                                             rolling_windows=windows)


def work_limit(spec, mode):
    host_limit = os.environ.get("NINJAASSIST_MAX_WORK_UNITS")
    if "max_work_units" not in spec and host_limit is None:
        return
    if mode not in {"compare", "dca"}:
        raise ValueError("max_work_units is supported only for compare and dca modes")
    limits = []
    if "max_work_units" in spec:
        limit = spec["max_work_units"]
        if type(limit) is not int or limit < 1:
            raise ValueError("max_work_units must be a positive integer")
        limits.append(limit)
    if host_limit is not None:
        try:
            parsed_host_limit = int(host_limit)
        except ValueError as error:
            raise ValueError("NINJAASSIST_MAX_WORK_UNITS must be a positive integer") from error
        if str(parsed_host_limit) != host_limit or parsed_host_limit < 1:
            raise ValueError("NINJAASSIST_MAX_WORK_UNITS must be a positive integer")
        limits.append(parsed_host_limit)
    return min(limits)


MAX_PANEL_CELLS = 1_000_000
MAX_RETAINED_RECORDS = 300_000
MAX_LEDGER_POSITIONS = 1_000_000
MAX_WORK_UNITS = 60_000_000


@dataclass
class JobBudget:
    configured_work_limit: int | None = None
    records: int = 0
    positions: int = 0
    projected_units: int = 0

    def charge(self, *, work=0, records=0, positions=0):
        self.projected_units += work
        self.records += records
        self.positions += positions
        if self.projected_units > MAX_WORK_UNITS:
            raise ValueError("job exceeds the absolute work limit; reduce dates or strategy variants")
        if self.records > MAX_RETAINED_RECORDS or self.positions > MAX_LEDGER_POSITIONS:
            raise ValueError("job exceeds the detailed-result limit; reduce dates, windows, or portfolios")
        limit = self.configured_work_limit
        if limit is not None and self.projected_units > limit:
            raise ValueError(f"projected work ({self.projected_units} units) exceeds max_work_units ({limit})")


WORK_WARNING = {"compare": 250_000, "dca": 15_000_000}


class WorkConfirmationRequired(ValueError):
    def __init__(self, mode, units, threshold, job_id):
        self.notice = dict(status="confirmation_required", mode=mode, work_units=units,
                           warning_threshold=threshold, job_id=job_id,
                           message="계산 시간과 메모리 사용량이 커질 수 있습니다. 상세 원장을 대화로 읽으면 토큰 사용량도 늘어납니다. 이 조건으로 진행할까요?")
        super().__init__(self.notice["message"])


def signal_work(market, signal):
    sessions = market.end - market.start + 1
    if signal.kind == "sma" and signal.lookback <= 64:
        return sessions * signal.lookback
    return sessions + signal.lookback - 1


def fee_solver_work(market, portfolio, symbols, contributions):
    policy = portfolio.rebalance
    days = market.end - market.start + 1
    if portfolio.signal or policy.band is not None or policy.frequency == "daily":
        events = days
    else:
        calendar_events = policy.event_bound(market.dates, market.start + 1, market.end)
        extra_contributions = len(contributions) - (market.dates[market.start] in contributions)
        events = min(days, 1 + calendar_events + extra_contributions)
    return FEE_SOLVER_STEPS * events * max(1, len(symbols - {CASH}))

def confirm_work(spec, markets, units, approved_job):
    threshold = WORK_WARNING.get(spec["mode"], WORK_WARNING["compare"])
    if units <= threshold:
        return
    digest = hashlib.sha256()
    encoder = json.JSONEncoder(default=date.isoformat, ensure_ascii=True, allow_nan=False)
    inputs = [spec, [(m.metadata, m.dates, m.closes) for m in markets]]
    for part in encoder.iterencode(inputs):
        digest.update(part.encode("ascii"))
    job_id = digest.hexdigest()
    if approved_job != job_id:
        raise WorkConfirmationRequired(spec["mode"], units, threshold, job_id)


def run(path, spec, *, approved_job=None):
    budget = JobBudget(configured_work_limit=work_limit(spec, spec["mode"]))
    calculation = prepare_calculation(path, spec, budget)
    confirm_work(spec, calculation.markets, budget.projected_units, approved_job)
    return calculation.evaluate()


def prepare_calculation(path, spec, budget):
    mode = spec["mode"]
    if mode in EXPERIMENTS:
        return prepare_experiment(spec, lambda comparison: prepare_calculation(path, comparison, budget),
                                  charge=budget.charge)
    initial = number(spec.get("initial", 0) if mode == "tactical_dca" else spec["initial"], "initial")
    rate = number(spec.get("fee_bps", 0), "fee_bps") / 10000
    if rate >= 1:
        raise ValueError("fee_bps must be below 10000")
    if mode == "tactical_dca":
        return prepare_tactical_dca(path, spec, initial, rate, budget)
    if not initial:
        raise ValueError("initial must be positive")
    if mode == "dca":
        if spec.get("contributions"):
            raise ValueError("rolling DCA uses only the equal initial capital")
        target = weights(spec["weights"])
        reserve = spec.get("reserve", CASH)
        if not isinstance(reserve, str) or not reserve:
            raise ValueError("reserve must be a symbol or CASH")
        symbols = set(target) | {reserve}
        drawdown_filter = None
        if "drawdown_filter" in spec:
            drawdown_filter = parse_drawdown_filter(spec["drawdown_filter"])
            symbols.add(drawdown_filter.symbol)
        market = read_market(path, symbols, spec, 0)
        months = integer(spec["months"], "months")
        policy = schedule(spec)
        budget.charge(work=policy.calendar_work(market.start, market.end))
        solver_per_session = 2 * FEE_SOLVER_STEPS * max(1, len(target.keys() - {CASH}))
        for start, end in dca_window_bounds(market, months):
            span = end - start + 1
            units = 2 * span * len(target) + months
            if rate:
                events = (span - 1 if policy.band is not None else
                          policy.event_bound(market.dates, start + 1, end))
                units += events * solver_per_session
            budget.charge(work=units, records=1 + min(months, span))
        return Calculation((market,), lambda: rolling_dca(
            market, spec, target, rate, initial, reserve, drawdown_filter))
    if mode != "compare":
        raise ValueError("unknown backtest mode: " + str(mode))
    portfolios = [parse_portfolio(config) for config in spec["portfolios"]]
    names = {portfolio.name for portfolio in portfolios}
    if not portfolios or len(names) != len(portfolios):
        raise ValueError("compare requires one or more uniquely named portfolios")
    benchmark = spec.get("benchmark")
    if benchmark is not None and benchmark not in names:
        raise ValueError("benchmark must name a compared portfolio")
    warmup, symbols = 0, set()
    for portfolio in portfolios:
        if portfolio.signal:
            signal = portfolio.signal
            symbols.update(signal.risk_on.keys() | signal.risk_off.keys() | {signal.symbol})
            warmup = max(warmup, signal.lookback + signal.lag - 1)
        else:
            symbols.update(portfolio.target)
    beta_symbol = spec.get("beta_benchmark")
    if beta_symbol is not None:
        if not isinstance(beta_symbol, str) or not beta_symbol.strip() or beta_symbol == CASH:
            raise ValueError("beta_benchmark must identify a price series or be null")
        symbols.add(beta_symbol)
    risk_free_symbol = spec.get("risk_free_symbol")
    risk_free_rate = number(spec.get("risk_free_rate", 0), "risk_free_rate", -1)
    if risk_free_rate <= -1:
        raise ValueError("risk_free_rate must be greater than -1")
    if risk_free_symbol is not None:
        if not isinstance(risk_free_symbol, str) or not risk_free_symbol or risk_free_symbol == CASH:
            raise ValueError("risk_free_symbol must identify a price series")
        if "risk_free_rate" in spec:
            raise ValueError("specify either risk_free_rate or risk_free_symbol")
        symbols.add(risk_free_symbol)
    market = read_market(path, symbols, spec, warmup)
    sessions = market.end - market.start + 1
    targets = [p.signal.risk_on.keys() | p.signal.risk_off.keys() if p.signal
               else set(p.target) for p in portfolios]
    units = sessions * sum(map(len, targets))
    windows = spec.get("rolling_windows", [])
    if not isinstance(windows, list) or len(windows) > 10 or any(
        type(size) is not int or size < 1 for size in windows
    ):
        raise ValueError("rolling_windows must contain up to 10 positive session counts")
    # Trades, ledgers, drawdowns and the three period summaries have at most
    # one row per session each. Each rolling window omits its warmup rows.
    diagnostics_rows = (4 * sessions + sum(max(0, sessions - size) for size in windows)
                        if windows or spec.get("diagnostics") else 0)
    signal_units = sum(signal_work(market, p.signal) for p in portfolios if p.signal)
    calendar_units = sum(p.rebalance.calendar_work(market.start, market.end) for p in portfolios)
    budget.charge(work=units + signal_units + calendar_units + diagnostics_rows * len(portfolios),
                  records=len(portfolios) * (2 * sessions + diagnostics_rows), positions=2 * units)
    contributions = {}
    active_dates = set(market.dates[market.start:market.end + 1])
    for raw_day, amount in spec.get("contributions", {}).items():
        day = iso_day(raw_day)
        if day not in active_dates:
            raise ValueError(f"contribution {day} is not in the effective session calendar")
        amount = number(amount, f"contribution {day}")
        if amount:
            contributions[day] = amount
    budget.charge(work=len(contributions) * len(portfolios) * (RETURN_SOLVER_STEPS + 2))
    if rate:
        for portfolio, target_symbols in zip(portfolios, targets):
            budget.charge(work=fee_solver_work(market, portfolio, target_symbols, contributions))

    def evaluate():
        results = [replay(market, portfolio, initial, rate, contributions) for portfolio in portfolios]
        if benchmark is not None:
            baseline = next(result["stats"] for result in results if result["name"] == benchmark)
            for result in results:
                stats = result["stats"]
                stats["excess_cumulative_twr"] = stats["cumulative_twr"] - baseline["cumulative_twr"]
        attach_performance(results, market, spec, benchmark, risk_free_symbol, risk_free_rate)
        return dict(mode="compare", market=market.metadata, benchmark=benchmark, portfolios=results)
    return Calculation((market,), evaluate)


class CappedOutput(io.RawIOBase):
    def __init__(self, spool):
        self.spool = spool
        self.size = 0

    def writable(self):
        return True

    def write(self, data):
        if self.size + len(data) > MAX_OUTPUT_BYTES:
            raise ValueError("JSON output exceeds the byte limit; request fewer dates or diagnostics")
        count = self.spool.write(data)
        self.size += count
        return count


def _small_json_record(row):
    # The C encoder can format batches of ordinary rows. Bound the byte
    # estimate before calling it, including nested positions or purchases.
    remaining = 16_384

    def fits(value):
        nonlocal remaining
        remaining -= 32
        if remaining < 0:
            return False
        if isinstance(value, str):
            remaining -= 6 * len(value)
        elif isinstance(value, dict):
            if len(value) * 32 > remaining:
                return False
            for key, item in value.items():
                remaining -= 6 * len(key)
                if not fits(item):
                    return False
        elif isinstance(value, (list, tuple)):
            if len(value) * 32 > remaining:
                return False
            for item in value:
                if not fits(item):
                    return False
        elif isinstance(value, int):
            remaining -= value.bit_length()
        return remaining >= 0

    return fits(row)


def _json_chunks(value, encoder):
    if isinstance(value, dict):
        yield "{"
        for i, (name, item) in enumerate(value.items()):
            if i:
                yield ", "
            yield encoder.encode(name) + ": "
            yield from _json_chunks(item, encoder)
        yield "}"
    elif isinstance(value, list):
        yield "["
        for start in range(0, len(value), 64):
            if start:
                yield ", "
            batch = value[start:start + 64]
            if all(_small_json_record(item) for item in batch):
                yield encoder.encode(batch)[1:-1]
            else:
                for i, item in enumerate(batch):
                    if i:
                        yield ", "
                    yield from _json_chunks(item, encoder)
        yield "]"
    else:
        yield encoder.encode(value)


def write_json_result(result):
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    errors = getattr(sys.stdout, "errors", None) or "strict"
    with tempfile.SpooledTemporaryFile(max_size=4 * 1024 * 1024, mode="w+b") as spool:
        sink = CappedOutput(spool)
        with io.TextIOWrapper(sink, encoding=encoding, errors=errors) as text:
            encoder = json.JSONEncoder(ensure_ascii=False, default=date.isoformat, allow_nan=False)
            text.writelines(_json_chunks(result, encoder))
            text.write("\n")
        spool.seek(0)
        if hasattr(sys.stdout, "buffer"):
            sys.stdout.flush()
            while chunk := spool.read(64 * 1024):
                sys.stdout.buffer.write(chunk)
        else:
            with io.TextIOWrapper(spool, encoding=encoding, errors=errors) as text:
                while chunk := text.read(64 * 1024):
                    sys.stdout.write(chunk)


def main():
    parser = AnalysisArgumentParser(description=__doc__)
    parser.add_argument("prices", type=Path, help="wide daily CSV with date and symbol columns")
    parser.add_argument("spec", type=Path, help="compare or dca JSON specification")
    parser.add_argument("--approve-work", metavar="JOB_ID",
                        help="resume this exact job after explicit user confirmation")
    parser.add_argument("--approve-input", metavar="JOB_ID", help="confirm this large input after review")
    args = parser.parse_args()
    try:
        files = [(args.prices, "csv"), (args.spec, "json")]
        with input_consent("backtest", files, [], args.approve_input):
            spec = read_json(args.spec)
            result = run(args.prices, spec, approved_job=args.approve_work)
            write_json_result(result)
    except InputConfirmationRequired as pending:
        parser.exit(3, str(pending) + "\n")
    except WorkConfirmationRequired as pending:
        parser.exit(3, json.dumps(pending.notice, ensure_ascii=False) + "\n")
    except (OSError, csv.Error, ValueError, TypeError, KeyError, AttributeError, ArithmeticError) as error:
        parser.exit(2, f"backtest: {terminal_text(error)}\n")


if __name__ == "__main__":
    main()
