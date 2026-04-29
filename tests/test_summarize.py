import pandas as pd

from src.application.summarize import build_summary_markdown


def test_build_summary_markdown_contains_core_metrics() -> None:
    report = pd.DataFrame(
        [
            {"child_code": "СП01", "domain": "speech", "risk_level": "high", "risk_reason": "x"},
            {"child_code": "СП02", "domain": "motor", "risk_level": "medium", "risk_reason": "y"},
            {"child_code": "СП03", "domain": "social", "risk_level": "low", "risk_reason": "z"},
        ]
    )

    summary = build_summary_markdown(report, top_n=2)

    assert "Total stagnation cases: 3" in summary
    assert "- high: 1" in summary
    assert "- medium: 1" in summary
    assert "- low: 1" in summary
    assert "Top priority cases" in summary

