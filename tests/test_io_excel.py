from pathlib import Path

import pandas as pd

from src.infrastructure.io_excel import load_sessions_excel


def test_load_sessions_excel_maps_source_columns_to_canonical(tmp_path: Path) -> None:
    source = pd.DataFrame(
        {
            "child_id": ["СП01", "СП01"],
            "domain": ["speech", "speech"],
            "session_date": ["2026-01-01", "2026-01-29"],
            "assessment_score": [1, 1],
            "comment": ["a", "b"],
        }
    )
    input_file = tmp_path / "input.xlsx"
    source.to_excel(input_file, index=False)

    loaded = load_sessions_excel(input_file)

    assert list(loaded.columns) == ["child_code", "session_date", "domain", "score", "comment"]
    assert loaded["score"].tolist() == [1, 1]
