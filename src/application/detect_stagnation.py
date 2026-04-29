from __future__ import annotations

from datetime import timedelta

import pandas as pd

from src.domain.constants import (
    DEFAULT_MIN_DAYS,
    HIGH_RISK_NEGATIVE_DELTA,
    LOW_RISK_MIN_SESSIONS,
    PROGRESS_EPS,
)
from src.infrastructure.validators import validate_sessions_df


def detect_stagnation(
    df: pd.DataFrame,
    min_days: int = DEFAULT_MIN_DAYS,
    allow_future_dates: bool = False,
    allow_duplicates: bool = False,
) -> pd.DataFrame:
    """
    Find child-domain trajectories with no positive progress for at least min_days.

    Returns a structured report with contextual fields used by supervisors.
    """
    validated = validate_sessions_df(
        df,
        allow_future_dates=allow_future_dates,
        allow_duplicates=allow_duplicates,
    )
    ordered = validated.sort_values(["child_code", "domain", "session_date"]).reset_index(drop=True)

    report_rows: list[dict[str, object]] = []
    grouped = ordered.groupby(["child_code", "domain"], sort=False)

    for (child_code, domain), group in grouped:
        row = _build_stagnation_row(child_code=child_code, domain=domain, group=group, min_days=min_days)
        if row is not None:
            report_rows.append(row)

    return pd.DataFrame(report_rows)


def _build_stagnation_row(
    child_code: str,
    domain: str,
    group: pd.DataFrame,
    min_days: int,
) -> dict[str, object] | None:
    first_date = group["session_date"].iloc[0]
    last_date = group["session_date"].iloc[-1]
    days_without_progress = int((last_date - first_date).days)

    if days_without_progress < min_days:
        return None

    score_diff = group["score"].diff()
    has_positive_progress = (score_diff > PROGRESS_EPS).any()
    if has_positive_progress:
        return None

    first_score = float(group["score"].iloc[0])
    last_score = float(group["score"].iloc[-1])
    delta = last_score - first_score
    sessions_count = int(len(group))

    risk_level = _risk_level(delta=delta, sessions_count=sessions_count)
    possible_regression = bool((score_diff < -PROGRESS_EPS).any())

    return {
        "child_code": child_code,
        "domain": domain,
        "window_start": (last_date - timedelta(days=min_days)).normalize(),
        "window_end": last_date.normalize(),
        "days_without_progress": days_without_progress,
        "sessions_count": sessions_count,
        "first_score": first_score,
        "last_score": last_score,
        "delta": delta,
        "latest_comment": _latest_comment(group),
        "risk_level": risk_level,
        "risk_reason": _risk_reason(risk_level=risk_level, delta=delta, sessions_count=sessions_count),
        "possible_regression": possible_regression,
    }


def _risk_level(delta: float, sessions_count: int) -> str:
    if sessions_count <= LOW_RISK_MIN_SESSIONS:
        return "low"
    if delta < HIGH_RISK_NEGATIVE_DELTA:
        return "high"
    return "medium"


def _latest_comment(group: pd.DataFrame) -> str:
    not_null_comments = group["comment"].dropna()
    if not not_null_comments.empty:
        return str(not_null_comments.iloc[-1])
    return ""


def _risk_reason(risk_level: str, delta: float, sessions_count: int) -> str:
    if risk_level == "high":
        return f"stagnation with negative trend (delta={delta:.2f}, sessions={sessions_count})"
    if risk_level == "medium":
        return f"stagnation without improvement (delta={delta:.2f}, sessions={sessions_count})"
    return f"stagnation but insufficient evidence (delta={delta:.2f}, sessions={sessions_count})"
