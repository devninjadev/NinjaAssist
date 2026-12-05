"""Summarize unweighted individual point forecasts from a normalized UTF-8 CSV."""

import argparse
import csv
import json
import math
import statistics
from pathlib import Path

GROUP_COLUMNS = ("survey", "vintage", "geography", "question", "target", "unit")
COLUMNS = (*GROUP_COLUMNS, "respondent", "value")


def read_groups(stream):
    reader = csv.DictReader(stream, strict=True)
    if not reader.fieldnames or sorted(reader.fieldnames) != sorted(COLUMNS):
        raise ValueError(f"Expected these columns exactly once: {', '.join(COLUMNS)}")

    groups = {}
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"Line {reader.line_num}: wrong number of fields")
        fields = {key: value.strip() for key, value in row.items()}
        group = tuple(fields[col] for col in GROUP_COLUMNS)
        respondent = fields["respondent"]
        if not all(group) or not respondent:
            raise ValueError(f"Line {reader.line_num}: missing group or respondent")
        responses = groups.setdefault(group, {})
        if respondent in responses:
            raise ValueError(f"Line {reader.line_num}: duplicate respondent in group")
        value = fields["value"]
        if value:
            try:
                number = float(value)
            except ValueError:
                raise ValueError(f"Line {reader.line_num}: invalid number {value!r}") from None
            if not math.isfinite(number):
                raise ValueError(f"Line {reader.line_num}: nonfinite number")
            responses[respondent] = number
        else:
            responses[respondent] = None
    if not groups:
        raise ValueError("No response rows")
    return groups


def summarize(responses):
    values = [value for value in responses.values() if value is not None]
    count = len(values)
    result = dict(n=count, missing=len(responses) - count, mean=None, median=None,
                  p25=None, p75=None, iqr=None)
    if values:
        result.update(mean=statistics.mean(values), median=statistics.median(values))
    if count > 1:
        lower, _, upper = statistics.quantiles(values, n=4, method="inclusive")
        result.update(p25=lower, p75=upper, iqr=upper - lower)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args()
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as stream:
            groups = read_groups(stream)
        results = [
            {**dict(zip(GROUP_COLUMNS, group)), **summarize(responses)}
            for group, responses in sorted(groups.items())
        ]
        print(json.dumps(results, ensure_ascii=False, allow_nan=False, indent=2))
    except (OSError, ValueError, csv.Error, OverflowError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
