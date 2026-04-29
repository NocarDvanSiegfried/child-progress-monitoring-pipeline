from __future__ import annotations

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

from src.application.summarize import build_summary_markdown

matplotlib.use("Agg")


def export_reports(report_df: pd.DataFrame, sessions_df: pd.DataFrame, output_dir: str | Path) -> dict[str, Path]:
    """Export stagnation report to csv/xlsx, plots, and markdown summary."""
    target_dir = Path(output_dir)
    plots_dir = target_dir / "plots"
    target_dir.mkdir(parents=True, exist_ok=True)
    plots_dir.mkdir(parents=True, exist_ok=True)

    csv_path = target_dir / "stagnation_report.csv"
    xlsx_path = target_dir / "stagnation_report.xlsx"
    summary_path = target_dir / "summary.md"

    report_df.to_csv(csv_path, index=False)
    report_df.to_excel(xlsx_path, index=False)
    _generate_plots(report_df=report_df, sessions_df=sessions_df, plots_dir=plots_dir)
    summary_path.write_text(build_summary_markdown(report_df), encoding="utf-8")

    return {
        "csv": csv_path,
        "xlsx": xlsx_path,
        "summary": summary_path,
        "plots_dir": plots_dir,
    }


def _generate_plots(report_df: pd.DataFrame, sessions_df: pd.DataFrame, plots_dir: Path) -> None:
    if report_df.empty:
        return

    ordered_sessions = sessions_df.sort_values(["child_code", "domain", "session_date"])

    for _, case in report_df.iterrows():
        child_code = case["child_code"]
        domain = case["domain"]
        case_sessions = ordered_sessions[
            (ordered_sessions["child_code"] == child_code) & (ordered_sessions["domain"] == domain)
        ]

        if case_sessions.empty:
            continue

        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(case_sessions["session_date"], case_sessions["score"], marker="o")
        ax.axvline(pd.to_datetime(case["window_start"]), linestyle="--")
        ax.set_title(f"{child_code} - {domain}")
        ax.set_xlabel("Session date")
        ax.set_ylabel("Score")
        ax.grid(True, alpha=0.3)
        fig.tight_layout()

        plot_path = plots_dir / f"{child_code}_{domain}.png"
        fig.savefig(plot_path, dpi=150)
        plt.close(fig)

