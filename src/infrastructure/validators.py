from __future__ import annotations

import re

import pandas as pd

from src.domain.constants import ALL_COLUMNS, CHILD_CODE_REGEX, REQUIRED_COLUMNS, SCORE_MAX, SCORE_MIN


class DataValidationError(ValueError):
    """Raised when source data does not satisfy the pipeline contract."""


def validate_sessions_df(
    df: pd.DataFrame,
    allow_future_dates: bool = False,
    allow_duplicates: bool = False,
) -> pd.DataFrame:
    """
    Validate and normalize children sessions data.

    Contract:
    - Columns: child_code, session_date, domain, score, comment
    - child_code must match pseudonymized format: СПxx...
    - session_date must be parseable date and not in the future
    - domain is required and non-empty
    - score in [SCORE_MIN, SCORE_MAX], rows with missing score are dropped
    - exact duplicate rows are rejected
    """
    _validate_columns(df)

    normalized = df.copy()
    normalized = normalized[list(ALL_COLUMNS)]

    _validate_required_fields(normalized)
    _validate_child_code(normalized["child_code"])

    normalized["session_date"] = _coerce_session_date(normalized["session_date"])
    if not allow_future_dates:
        _validate_not_future_date(normalized["session_date"])

    normalized = _drop_rows_with_missing_score(normalized)
    _validate_score_range(normalized["score"])
    if allow_duplicates:
        normalized = normalized.drop_duplicates()
    else:
        _validate_no_duplicates(normalized)

    return normalized.reset_index(drop=True)


def _validate_columns(df: pd.DataFrame) -> None:
    missing = [column for column in ALL_COLUMNS if column not in df.columns]
    if missing:
        raise DataValidationError(f"required columns are missing: {missing}")


def _validate_required_fields(df: pd.DataFrame) -> None:
    for column in REQUIRED_COLUMNS:
        if df[column].isna().any():
            raise DataValidationError(f"required field has nulls: {column}")

    if (df["domain"].astype(str).str.strip() == "").any():
        raise DataValidationError("required field has empty values: domain")


def _validate_child_code(series: pd.Series) -> None:
    pattern = re.compile(CHILD_CODE_REGEX)
    is_valid = series.astype(str).apply(lambda value: bool(pattern.match(value)))
    if not is_valid.all():
        raise DataValidationError("child_code must be pseudonymized in format СПxx")


def _coerce_session_date(series: pd.Series) -> pd.Series:
    coerced = pd.to_datetime(series, errors="coerce")
    if coerced.isna().any():
        raise DataValidationError("session_date contains invalid date values")
    return coerced


def _validate_not_future_date(series: pd.Series) -> None:
    today = pd.Timestamp.utcnow().tz_localize(None).normalize()
    normalized_dates = series.dt.tz_localize(None).dt.normalize()
    if (normalized_dates > today).any():
        raise DataValidationError("session_date contains future dates")


def _drop_rows_with_missing_score(df: pd.DataFrame) -> pd.DataFrame:
    return df.dropna(subset=["score"])


def _validate_score_range(series: pd.Series) -> None:
    numeric = pd.to_numeric(series, errors="coerce")
    if numeric.isna().any():
        raise DataValidationError("score must be numeric")
    if ((numeric < SCORE_MIN) | (numeric > SCORE_MAX)).any():
        raise DataValidationError(f"score must be within range [{SCORE_MIN}, {SCORE_MAX}]")


def _validate_no_duplicates(df: pd.DataFrame) -> None:
    if df.duplicated().any():
        raise DataValidationError("duplicate rows detected")
