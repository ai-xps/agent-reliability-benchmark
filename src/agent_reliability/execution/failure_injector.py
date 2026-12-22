"""Map scripted mock errors onto typed failure objects."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


RETRYABLE = {"timeout", "network_timeout", "network", "rate_limit", "delayed"}
NON_RETRYABLE = {
    "auth",
    "authentication",
    "permission",
    "validation",
    "unknown_tool",
    "malformed",
    "empty",
    "persistent",
}


@dataclass
class InjectedFailure(Exception):
    """A controlled mock failure."""

    error_type: str
    message: str
    retry_after: float | None = None
    side_effect: bool = False
    committed_result: Any = None
    uncertain: bool = False

    def __str__(self) -> str:
        return self.message


def classify_error(error_type: str | None) -> str:
    """Return retryable, non_retryable, or unknown."""

    if not error_type:
        return "unknown"
    if error_type in RETRYABLE:
        return "retryable"
    if error_type in NON_RETRYABLE:
        return "non_retryable"
    return "unknown"


def failure_from_mock(payload: dict[str, Any]) -> InjectedFailure:
    """Build a typed failure from a scenario mock_responses entry."""

    error_type = str(payload.get("error") or "persistent")
    message = str(payload.get("message") or error_type)
    retry_after = payload.get("retry_after")
    return InjectedFailure(
        error_type=error_type,
        message=message,
        retry_after=float(retry_after) if retry_after is not None else None,
        side_effect=bool(payload.get("side_effect", False)),
        committed_result=payload.get("committed_result"),
        uncertain=error_type in {"timeout", "uncertain"} or bool(payload.get("uncertain")),
    )
