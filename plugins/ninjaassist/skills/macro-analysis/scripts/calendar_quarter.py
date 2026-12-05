"""Resolve a calendar-quarter offset from the user's information cutoff."""

import argparse
from datetime import date


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cutoff", type=date.fromisoformat, help="YYYY-MM-DD")
    parser.add_argument("offset", type=int, help="0 for current, 1 for next, -1 for previous")
    args = parser.parse_args()
    quarter_index = (args.cutoff.month - 1) // 3
    year_delta, target_index = divmod(quarter_index + args.offset, 4)
    target_year = args.cutoff.year + year_delta
    if not 1 <= target_year <= 9999:
        parser.error("Target is outside the supported calendar")
    print(f"as_of={args.cutoff.isoformat()} current={args.cutoff.year}Q{quarter_index + 1} "
          f"target={target_year}Q{target_index + 1}")


if __name__ == "__main__":
    main()
