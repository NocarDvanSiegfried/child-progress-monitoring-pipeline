from __future__ import annotations

import pandas as pd


def build_summary_markdown(report_df: pd.DataFrame, top_n: int = 5) -> str:
    """Build markdown summary for supervisor review."""
    total_cases = int(len(report_df))
    if total_cases == 0:
        return "# Stagnation Summary\n\nNo stagnation cases detected.\n"

    risk_counts = report_df["risk_level"].value_counts()
    unique_children = int(report_df["child_code"].nunique())

    lines = [
        "# Stagnation Summary",
        "",
        f"Total stagnation cases: {total_cases}",
        f"Total children affected: {unique_children}",
        "",
        "Risk distribution:",
        f"- high: {int(risk_counts.get('high', 0))}",
        f"- medium: {int(risk_counts.get('medium', 0))}",
        f"- low: {int(risk_counts.get('low', 0))}",
        "",
        "Top priority cases:",
    ]

    sortable = report_df.copy()
    if "days_without_progress" not in sortable.columns:
        sortable["days_without_progress"] = 0

    priority = sortable.sort_values(
        by=["risk_level", "days_without_progress"],
        ascending=[True, False],
        key=lambda s: s.map({"high": 0, "medium": 1, "low": 2}).fillna(3) if s.name == "risk_level" else s,
    ).head(top_n)

    for _, row in priority.iterrows():
        lines.append(
            f"- {row['child_code']} / {row['domain']} | risk={row['risk_level']} | "
            f"days={int(row.get('days_without_progress', 0))} | reason={row.get('risk_reason', '')}"
        )

    lines.append("")
    return "\n".join(lines)

