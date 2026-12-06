"""Summarize unweighted individual point forecasts from a normalized UTF-8 CSV."""

import csv
import json
import math
import statistics
import sys
import tempfile
import shutil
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

MAX_GROUPS = 4_096
MAX_RESPONDENTS_PER_GROUP = 25_000
MAX_SUMMARY_BYTES = 8 * 1024 * 1024

GROUP_COLUMNS = ("survey", "vintage", "geography", "question", "target", "unit")
COLUMNS = (*GROUP_COLUMNS, "respondent", "value")


def read_groups(reader):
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
        if group not in groups and len(groups) >= MAX_GROUPS:
            raise ValueError("Survey group limit reached; select fewer complete groups")
        responses = groups.setdefault(group, {})
        if respondent in responses:
            raise ValueError(f"Line {reader.line_num}: duplicate respondent in group")
        if len(responses) >= MAX_RESPONDENTS_PER_GROUP:
            raise ValueError("Respondent limit reached for one group; use an offline aggregation tool")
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


def escape_json_controls(chunk):
    if chunk.isascii() and "\x7f" not in chunk:
        return chunk
    return "".join(
        json.dumps(char)[1:-1]
        if ord(char) >= 0x7f and unicodedata.category(char) in {"Cc", "Cf", "Cs", "Zl", "Zp"}
        else char
        for char in chunk
    )


def write_summary(groups, output):
    encoder = json.JSONEncoder(ensure_ascii=False, allow_nan=False, indent=2)
    with tempfile.SpooledTemporaryFile(max_size=256 * 1024, mode="w+",
                                      encoding="utf-8", newline="") as spool:
        writer = analysis_io.BoundedTextWriter(spool, limit=MAX_SUMMARY_BYTES)
        writer.write("[")
        for index, group in enumerate(sorted(groups)):
            writer.write(",\n  " if index else "\n  ")
            row = {**dict(zip(GROUP_COLUMNS, group)), **summarize(groups[group])}
            for chunk in encoder.iterencode(row):
                writer.write(escape_json_controls(chunk).replace("\n", "\n  "))
        writer.write("\n]\n")
        spool.seek(0)
        shutil.copyfileobj(spool, output, length=64 * 1024)


def main():
    parser = analysis_io.AnalysisArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--approve-input", metavar="JOB_ID", help="confirm this large input after review")
    args = parser.parse_args()
    try:
        with input_consent("survey", [(args.csv_file, "csv")],
                           [], args.approve_input):
            with analysis_io.csv_rows(args.csv_file, strict=True) as reader:
                groups = read_groups(reader)
            write_summary(groups, sys.stdout)
    except InputConfirmationRequired as pending:
        parser.exit(3, str(pending) + "\n")
    except (OSError, ValueError, csv.Error, OverflowError) as error:
        parser.exit(2, f"{analysis_io.terminal_text(parser.prog)}: {analysis_io.terminal_text(error)}\n")


if __name__ == "__main__":
    main()
