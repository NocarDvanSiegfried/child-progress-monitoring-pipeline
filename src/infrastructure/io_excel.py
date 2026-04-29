from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.domain.constants import ALL_COLUMNS
from src.infrastructure.validators import validate_sessions_df

CANONICAL_COLUMN_ALIASES = {
    "child_id": "child_code",
    "assessment_score": "score",
}


def load_sessions_excel(
    path: str | Path,
    sheet_name: str | int = 0,
    allow_future_dates: bool = False,
    allow_duplicates: bool = False,
) -> pd.DataFrame:
    """Read sessions from Excel and return validated canonical DataFrame."""
    dataframe = pd.read_excel(path, sheet_name=sheet_name)
    canonical = _to_canonical_schema(dataframe)
    return validate_sessions_df(
        canonical,
        allow_future_dates=allow_future_dates,
        allow_duplicates=allow_duplicates,
    )


def _to_canonical_schema(df: pd.DataFrame) -> pd.DataFrame:
    renamed = df.rename(columns=CANONICAL_COLUMN_ALIASES).copy()

    for column in ALL_COLUMNS:
        if column not in renamed.columns:
            renamed[column] = None

    return renamed[list(ALL_COLUMNS)]
