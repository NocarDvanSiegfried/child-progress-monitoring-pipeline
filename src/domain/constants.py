CHILD_CODE_REGEX = r"^СП\d{2,}$"

SCORE_MIN = 0.0
SCORE_MAX = 100.0

REQUIRED_COLUMNS = ("child_code", "session_date", "domain")
ALL_COLUMNS = ("child_code", "session_date", "domain", "score", "comment")

PROGRESS_EPS = 1e-9
DEFAULT_MIN_DAYS = 28
HIGH_RISK_NEGATIVE_DELTA = 0.0
LOW_RISK_MIN_SESSIONS = 2
