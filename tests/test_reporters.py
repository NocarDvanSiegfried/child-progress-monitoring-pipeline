from pathlib import Path

import pandas as pd

from src.infrastructure.reporters import export_reports


def test_export_reports_creates_files(tmp_path: Path) -> None:
    report = pd.DataFrame(
        [
            {
                "child_code": "СП01",
                "domain": "speech",
                "window_start": pd.Timestamp("2026-01-10"),
                "window_end": pd.Timestamp("2026-02-10"),
                "days_without_progress": 31,
                "sessions_count": 3,
                "first_score": 10.0,
                "last_score": 9.0,
                "delta": -1.0,
                "latest_comment": "worse",
                "risk_level": "high",
                "risk_reason": "stagnation with negative trend",
                "possible_regression": True,
            }
        ]
    )
    sessions = pd.DataFrame(
        {
            "child_code": ["СП01", "СП01", "СП01"],
            "session_date": pd.to_datetime(["2026-01-01", "2026-01-20", "2026-02-10"]),
            "domain": ["speech", "speech", "speech"],
            "score": [10.0, 10.0, 9.0],
            "comment": ["a", "b", "c"],
        }
    )

    paths = export_reports(report_df=report, sessions_df=sessions, output_dir=tmp_path)

    assert paths["csv"].exists()
    assert paths["xlsx"].exists()
    assert paths["summary"].exists()
    assert paths["plots_dir"].exists()

