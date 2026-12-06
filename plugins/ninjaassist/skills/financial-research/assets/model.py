"""Compare one-feature OLS candidates on a chronological holdout."""
import sys

if __name__ == "__main__" and not (sys.flags.isolated and sys.flags.no_site):
    sys.stderr.write("error: start this model with python3 -I -S\n")
    raise SystemExit(2)

import argparse
import csv
import hashlib
import json
import io
import math
import os
import re
import stat
import statistics
from pathlib import Path
from types import ModuleType

SUPPORT_HASHES = {
    'analysis_io': "689f46dc2819ea8f1418f43b5fe0ae94e79ea4b2cb95ef8df2d47ad34764d8f9",
    'analysis_consent': "eaccd2b9a53a261d603010404ee4bdafab8ee3cb3a8cb3713355523c15ef7e00",
}
MAX_SUPPORT_BYTES = 64 * 1024
analysis_io = None
analysis_consent = None
_support_root = None


def checked_source(filename, expected):
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(filename, flags | getattr(os, "O_BINARY", 0)), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_SUPPORT_BYTES:
            raise ImportError("invalid NinjaAssist support file")
        source = stream.read(MAX_SUPPORT_BYTES + 1)
    if len(source) > MAX_SUPPORT_BYTES or hashlib.sha256(source).hexdigest() != expected:
        raise ImportError("NinjaAssist helper does not match this model version")
    return source


def configure_support(directory):
    global analysis_io, analysis_consent, _support_root
    if not directory.is_absolute():
        raise ValueError("NinjaAssist support directory must be an absolute path")
    root = directory.resolve(strict=True)
    if _support_root is not None:
        if root != _support_root:
            raise ImportError("NinjaAssist support already configured for a different directory")
        return

    sources = []
    for name, expected in SUPPORT_HASHES.items():
        filename = root / f"{name}.py"
        sources.append((name, filename, checked_source(filename, expected)))

    loaded = []
    for name, filename, source in sources:
        module = sys.modules.get(name) if __name__ != "__main__" else None
        if module is None:
            module = ModuleType(name)
            module.__file__ = str(filename)
            sys.modules[name] = module
            try:
                exec(compile(source, str(filename), "exec"), module.__dict__)
            except Exception:
                del sys.modules[name]
                raise
        elif Path(module.__file__).resolve() != filename:
            raise ImportError("NinjaAssist support module was loaded from a different directory")
        loaded.append(module)
    analysis_io, analysis_consent = loaded
    _support_root = root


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

def model_parser(parser_type):
    parser = parser_type(
        prog="model.py",
        allow_abbrev=False,
        description="Compare one-feature OLS candidates with a fixed baseline. The bundled example.csv is synthetic. Requires Python 3.8+.",
        epilog=("month is the YYYY-MM forecast origin; the target is the next-period change; "
                "features must be known at that origin. Blank required values omit a row. "
                "Nonfinite values, duplicate months, and unsorted months are rejected. "
                "A single chronological holdout score is descriptive only."),
    )
    parser.add_argument("csv_file", nargs="?", default=str(DEFAULT_CSV), help="input CSV")
    parser.add_argument("holdout_start", nargs="?", default=HOLDOUT_START, help="first evaluation month, YYYY-MM")
    parser.add_argument("--approve-input", metavar="JOB_ID", help="confirm this large input after review")
    parser.add_argument("--support-dir", type=Path,
                        help="absolute path to trusted NinjaAssist skills/ninjaassist/scripts")
    return parser


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv in (["--help"], ["-h"]):
        model_parser(argparse.ArgumentParser).print_help()
        return 0
    bootstrap = argparse.ArgumentParser(prog="model.py", add_help=False, allow_abbrev=False)
    bootstrap.add_argument("--support-dir", type=Path)
    support, _ = bootstrap.parse_known_args(argv)
    if support.support_dir is not None:
        try:
            configure_support(support.support_dir)
        except (OSError, ImportError, ValueError):
            print("error: --support-dir must contain the matching NinjaAssist helper files",
                  file=sys.stderr)
            return 2
    if analysis_io is None:
        print("error: supply the trusted NinjaAssist scripts directory with --support-dir",
              file=sys.stderr)
        return 2
    args = model_parser(analysis_io.AnalysisArgumentParser).parse_args(argv)
    try:
        with analysis_consent.input_consent("model", [(args.csv_file, "csv")],
                           [args.holdout_start, TARGET_COLUMN, FEATURE_COLUMNS, BASELINE_PREDICTION], args.approve_input):
            result = run(Path(args.csv_file), args.holdout_start)
            output = io.StringIO()
            writer = analysis_io.BoundedTextWriter(output, limit=MAX_MODEL_OUTPUT_BYTES)
            json.dump(result, writer, indent=2, allow_nan=False)
            writer.write("\n")
    except analysis_consent.InputConfirmationRequired as pending:
        print(pending, file=sys.stderr)
        return 3
    except (InputError, OSError, UnicodeError, csv.Error, statistics.StatisticsError, OverflowError, ValueError) as exc:
        print(f"error: {analysis_io.terminal_text(exc)}", file=sys.stderr)
        return 2
    sys.stdout.write(output.getvalue())
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
