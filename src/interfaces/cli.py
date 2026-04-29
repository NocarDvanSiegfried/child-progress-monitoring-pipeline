from __future__ import annotations

import argparse
from pathlib import Path

from src.application.detect_stagnation import detect_stagnation
from src.infrastructure.io_excel import load_sessions_excel
from src.infrastructure.reporters import export_reports


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Child progress stagnation pipeline")
    parser.add_argument("--input", required=True, help="Path to input Excel file")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument("--min-days", type=int, default=28, help="Stagnation threshold in days")
    parser.add_argument("--case", default=None, help="Optional child_code filter")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    sessions_df = load_sessions_excel(
        args.input,
        allow_future_dates=True,
        allow_duplicates=True,
    )
    if args.case:
        sessions_df = sessions_df[sessions_df["child_code"] == args.case].copy()

    report_df = detect_stagnation(
        sessions_df,
        min_days=args.min_days,
        allow_future_dates=True,
        allow_duplicates=True,
    )
    paths = export_reports(report_df=report_df, sessions_df=sessions_df, output_dir=Path(args.out))

    print(f"CSV: {paths['csv']}")
    print(f"XLSX: {paths['xlsx']}")
    print(f"Summary: {paths['summary']}")
    print(f"Plots: {paths['plots_dir']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

