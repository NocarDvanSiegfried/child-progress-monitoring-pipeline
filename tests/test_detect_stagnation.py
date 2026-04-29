import pandas as pd

from src.application.detect_stagnation import detect_stagnation


def _base_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "child_code": ["СП01", "СП01", "СП01", "СП02", "СП02", "СП03", "СП03"],
            "session_date": [
                "2026-01-01",
                "2026-01-20",
                "2026-02-10",
                "2026-01-05",
                "2026-02-15",
                "2026-01-01",
                "2026-01-29",
            ],
            "domain": ["speech", "speech", "speech", "motor", "motor", "social", "social"],
            "score": [10.0, 10.0, 9.0, 5.0, 8.0, 4.0, 4.0],
            "comment": ["stable", "stable", "worse", "start", "improved", "steady", "steady"],
        }
    )


def test_detect_stagnation_flags_case_without_progress_over_min_days() -> None:
    report = detect_stagnation(_base_df(), min_days=28)

    stagnated = report[(report["child_code"] == "СП01") & (report["domain"] == "speech")]
    assert len(stagnated) == 1
    assert stagnated.iloc[0]["risk_level"] == "high"


def test_detect_stagnation_ignores_case_with_progress() -> None:
    report = detect_stagnation(_base_df(), min_days=28)

    improved = report[(report["child_code"] == "СП02") & (report["domain"] == "motor")]
    assert improved.empty


def test_detect_stagnation_flags_edge_equal_to_min_days() -> None:
    report = detect_stagnation(_base_df(), min_days=28)

    edge_case = report[(report["child_code"] == "СП03") & (report["domain"] == "social")]
    assert len(edge_case) == 1
    assert edge_case.iloc[0]["days_without_progress"] == 28


def test_detect_stagnation_handles_irregular_sessions() -> None:
    df = pd.DataFrame(
        {
            "child_code": ["СП10", "СП10", "СП10"],
            "session_date": ["2026-01-01", "2026-01-03", "2026-02-20"],
            "domain": ["motor", "motor", "motor"],
            "score": [7.0, 7.0, 7.0],
            "comment": ["same", "same", "same"],
        }
    )

    report = detect_stagnation(df, min_days=28)
    assert len(report) == 1
    assert report.iloc[0]["days_without_progress"] >= 28


def test_detect_stagnation_drops_missing_scores_before_calc() -> None:
    df = pd.DataFrame(
        {
            "child_code": ["СП20", "СП20", "СП20"],
            "session_date": ["2026-01-01", "2026-01-10", "2026-02-15"],
            "domain": ["speech", "speech", "speech"],
            "score": [2.0, None, 2.0],
            "comment": ["a", "b", "c"],
        }
    )

    report = detect_stagnation(df, min_days=28)
    assert len(report) == 1
    assert report.iloc[0]["sessions_count"] == 2


def test_detect_stagnation_sets_medium_and_low_risk_levels() -> None:
    df = pd.DataFrame(
        {
            "child_code": ["СП30", "СП30", "СП30", "СП31", "СП31"],
            "session_date": ["2026-01-01", "2026-01-20", "2026-02-15", "2026-01-01", "2026-02-15"],
            "domain": ["speech", "speech", "speech", "motor", "motor"],
            "score": [3.0, 3.0, 3.0, 6.0, 6.0],
            "comment": ["s", "s", "s", "m", "m"],
        }
    )

    report = detect_stagnation(df, min_days=28)

    medium_row = report[(report["child_code"] == "СП30") & (report["domain"] == "speech")].iloc[0]
    low_row = report[(report["child_code"] == "СП31") & (report["domain"] == "motor")].iloc[0]

    assert medium_row["risk_level"] == "medium"
    assert low_row["risk_level"] == "low"
