import pandas as pd
import pytest

from src.infrastructure.validators import DataValidationError, validate_sessions_df


def _valid_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "child_code": ["СП01", "СП01", "СП02"],
            "session_date": ["2026-01-01", "2026-01-15", "2026-01-20"],
            "domain": ["speech", "speech", "motor"],
            "score": [10.0, 12.0, 20.0],
            "comment": ["ok", None, "steady"],
        }
    )


def test_validate_sessions_df_accepts_valid_data() -> None:
    df = _valid_df()

    validated = validate_sessions_df(df)

    assert list(validated.columns) == ["child_code", "session_date", "domain", "score", "comment"]
    assert pd.api.types.is_datetime64_any_dtype(validated["session_date"])
    assert validated["comment"].isna().sum() == 1


def test_validate_sessions_df_rejects_pii_in_child_code() -> None:
    df = _valid_df()
    df.loc[0, "child_code"] = "Иван"

    with pytest.raises(DataValidationError, match="child_code"):
        validate_sessions_df(df)


def test_validate_sessions_df_rejects_invalid_child_code_format() -> None:
    df = _valid_df()
    df.loc[0, "child_code"] = "SP01"

    with pytest.raises(DataValidationError, match="СП"):
        validate_sessions_df(df)


def test_validate_sessions_df_rejects_out_of_range_score() -> None:
    df = _valid_df()
    df.loc[1, "score"] = 101.0

    with pytest.raises(DataValidationError, match="score"):
        validate_sessions_df(df)


def test_validate_sessions_df_rejects_duplicate_rows() -> None:
    df = _valid_df()
    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)

    with pytest.raises(DataValidationError, match="duplicate"):
        validate_sessions_df(df)


def test_validate_sessions_df_rejects_future_dates() -> None:
    df = _valid_df()
    df.loc[0, "session_date"] = "2099-01-01"

    with pytest.raises(DataValidationError, match="future"):
        validate_sessions_df(df)


def test_validate_sessions_df_rejects_missing_required_fields() -> None:
    df = _valid_df()
    df.loc[0, "domain"] = None

    with pytest.raises(DataValidationError, match="required"):
        validate_sessions_df(df)


def test_validate_sessions_df_drops_rows_with_missing_score() -> None:
    df = _valid_df()
    df.loc[1, "score"] = None

    validated = validate_sessions_df(df)

    assert len(validated) == 2
    assert validated["score"].isna().sum() == 0
