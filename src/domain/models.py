from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class SessionRecord:
    child_code: str
    session_date: datetime
    domain: str
    score: float
    comment: Optional[str] = None
