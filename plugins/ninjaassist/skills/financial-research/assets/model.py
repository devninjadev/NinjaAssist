#!/usr/bin/env python3
"""Compare one-feature OLS candidates on a chronological holdout."""
import argparse
import csv
import json
import io
import math
import re
import statistics
import sys
import unicodedata
from pathlib import Path

script_dir = Path(__file__).resolve().parent
shared_dir = script_dir.parent.parent / "ninjaassist" / "scripts"
if (shared_dir / "analysis_io.py").is_file():
    sys.path.insert(0, str(shared_dir))
else:
    sys.path.insert(0, str(script_dir))
import analysis_io
from analysis_consent import InputConfirmationRequired, input_consent

MAX_MODEL_ROWS = 24_000
MAX_MODEL_CELLS = 250_000
MAX_MODEL_OUTPUT_BYTES = 1024 * 1024

# Edit these settings to adapt the starter model to another CSV.
TARGET_COLUMN = "next_change"
FEATURE_COLUMNS = ("inflation", "unemployment")
HOLDOUT_START = "2024-01"
BASELINE_PREDICTION = 0.0
DEFAULT_CSV = Path(__file__).with_name("example.csv")

class InputError(Exception):
    pass

def month_key(value, where):
    if not re.fullmatch(r"(?!0000)[0-9]{4}-(0[1-9]|1[0-2])", value):
        raise InputError(f"{where}: expected YYYY-MM, got {value!r}")
    return value

def load_rows(path, columns):
    rows, seen, previous = [], set(), None
    with analysis_io.csv_rows(path) as reader:
        header = reader.fieldnames or []
        if len(header) != len(set(header)):
            raise InputError(f"{path}: duplicate CSV column names")
        missing = [name for name in columns if name not in header]
        if missing:
            raise InputError(f"{path}: missing required columns: {', '.join(missing)}")
        for line, raw in enumerate(reader, 2):
            if len(rows) >= MAX_MODEL_ROWS or (len(rows) + 1) * len(columns) > MAX_MODEL_CELLS:
                raise InputError("Model data limit reached; select fewer months or feature columns")
            if None in raw:
                raise InputError(f"{path}: line {line}: too many cells")
            month = month_key((raw["month"] or "").strip(), f"{path}: line {line}, month")
            if month in seen:
                raise InputError(f"{path}: line {line}: duplicate month {month}")
            if previous is not None and month < previous:
                raise InputError(f"{path}: line {line}: months must be sorted")
            seen.add(month)
            previous = month
            values = {}
            for name in columns[1:]:
                cell = (raw[name] or "").strip()
                try:
                    value = None if not cell else float(cell)
                except ValueError as exc:
                    raise InputError(f"{path}: line {line}, {name}: expected a number") from exc
                if value is not None and not math.isfinite(value):
                    raise InputError(f"{path}: line {line}, {name}: value must be finite")
                values[name] = value
            rows.append({"month": month, **values})
    if not rows:
        raise InputError(f"{path}: no data rows")
    return rows

def complete_rows(rows, columns):
    missing = {name: sum(row[name] is None for row in rows) for name in columns}
    kept = [row for row in rows if all(row[name] is not None for name in columns)]
    return kept, len(rows) - len(kept), missing

def mae(actual, predicted):
    score = math.fsum(abs(y - p) for y, p in zip(actual, predicted)) / len(actual)
    if not math.isfinite(score):
        raise InputError("MAE is nonfinite")
    return score

def linear_regression(xs, ys):
    if hasattr(statistics, "linear_regression"):
        return statistics.linear_regression(xs, ys)
    n = len(xs)
    xbar = math.fsum(xs) / n
    ybar = math.fsum(ys) / n
    sxx = math.fsum((x - xbar) ** 2 for x in xs)
    if sxx == 0.0:
        raise statistics.StatisticsError("x is constant")
    sxy = math.fsum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = ybar - slope * xbar
    return slope, intercept

def run(path, cutoff):
    if not FEATURE_COLUMNS:
        raise InputError("FEATURE_COLUMNS must contain at least one feature")
    columns = ("month", TARGET_COLUMN, *FEATURE_COLUMNS)
    if len(set(columns)) != len(columns):
        raise InputError("month, target, and feature column names must be distinct")
    month_key(cutoff, "holdout start")
    rows = load_rows(path, columns)
    train_source = [row for row in rows if row["month"] < cutoff]
    test_source = [row for row in rows if row["month"] >= cutoff]
    if not train_source or not test_source:
        raise InputError("holdout must leave source rows on both sides")
    train, train_omitted, train_missing = complete_rows(train_source, columns[1:])
    test, test_omitted, test_missing = complete_rows(test_source, columns[1:])
    if len(train) < 2:
        raise InputError("fewer than two complete training rows remain before holdout")
    if not test:
        raise InputError("no complete evaluation rows remain at or after holdout")

    actual = [row[TARGET_COLUMN] for row in test]
    models = [{"name": "baseline", "prediction": BASELINE_PREDICTION,
               "mae": mae(actual, [BASELINE_PREDICTION] * len(test))}]
    for feature in FEATURE_COLUMNS:
        xs = [row[feature] for row in train]
        if len(set(xs)) < 2:
            raise InputError(f"candidate {feature!r} is unusable: constant in training rows")
        slope, intercept = linear_regression(
            xs, [row[TARGET_COLUMN] for row in train]
        )
        if not math.isfinite(slope) or not math.isfinite(intercept):
            raise InputError(f"candidate {feature!r} produced nonfinite coefficients")
        predictions = [intercept + slope * row[feature] for row in test]
        if not all(math.isfinite(value) for value in predictions):
            raise InputError(f"candidate {feature!r} produced nonfinite predictions")
        models.append({"name": feature, "coefficients": {"intercept": intercept, "slope": slope},
                       "mae": mae(actual, predictions)})

    return {
        "csv_file": str(path),
        "target_column": TARGET_COLUMN,
        "feature_columns": list(FEATURE_COLUMNS),
        "split": {"holdout_start": cutoff},
        "counts": {"source_rows": len(rows), "common_training_rows": len(train),
                   "common_evaluation_rows": len(test)},
        "omissions": {"incomplete_training_rows": train_omitted,
                      "incomplete_evaluation_rows": test_omitted,
                      "missing_cells": {"training": train_missing, "evaluation": test_missing}},
        "method": "Separate OLS-with-intercept candidates fit before cutoff; all share complete holdout rows. MAE uses target-column units. One holdout score is descriptive, not evidence of causality or stable forecast skill.",
        "models": models,
    }

def terminal_text(value):
    return "".join(
        ascii(char)[1:-1] if unicodedata.category(char) in {"Cc", "Cf", "Cs", "Zl", "Zp"} else char
        for char in str(value)
    )


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Compare one-feature OLS candidates with a fixed baseline. The bundled example.csv is synthetic. Requires Python 3.8+.",
        epilog=("month is the YYYY-MM forecast origin; the target is the next-period change; "
                "features must be known at that origin. Blank required values omit a row. "
                "Nonfinite values, duplicate months, and unsorted months are rejected. "
                "A single chronological holdout score is descriptive only."),
    )
    parser.add_argument("csv_file", nargs="?", default=str(DEFAULT_CSV), help="input CSV")
    parser.add_argument("holdout_start", nargs="?", default=HOLDOUT_START, help="first evaluation month, YYYY-MM")
    parser.add_argument("--approve-input", metavar="JOB_ID", help="confirm this large input after review")
    args = parser.parse_args(argv)
    try:
        with input_consent("model", [(args.csv_file, "csv")],
                           [args.holdout_start, TARGET_COLUMN, FEATURE_COLUMNS, BASELINE_PREDICTION], args.approve_input):
            result = run(Path(args.csv_file), args.holdout_start)
            output = io.StringIO()
            writer = analysis_io.BoundedTextWriter(output, limit=MAX_MODEL_OUTPUT_BYTES)
            json.dump(result, writer, indent=2, allow_nan=False)
            writer.write("\n")
    except InputConfirmationRequired as pending:
        print(pending, file=sys.stderr)
        return 3
    except (InputError, OSError, UnicodeError, csv.Error, statistics.StatisticsError, OverflowError, ValueError) as exc:
        print(f"error: {terminal_text(exc)}", file=sys.stderr)
        return 2
    sys.stdout.write(output.getvalue())
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
