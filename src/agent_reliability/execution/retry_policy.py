"""Bounded retry classification and deterministic offline backoff."""

from __future__ import annotations

from dataclasses import dataclass

from agent_reliability.execution.failure_injector import classify_error


@dataclass(frozen=True)
class RetryDecision:
    """Whether another attempt is allowed, and why."""

    retry: bool
    reason: str
    backoff_seconds: float = 0.0


class RetryPolicy:
    """Default policy: max 2 attempts, no jitter, no retry of auth failures."""

    def __init__(self, max_attempts: int = 2, *, deterministic: bool = True) -> None:
        self.max_attempts = max_attempts
        self.deterministic = deterministic

    def decide(
        self,
        *,
        error_type: str | None,
        attempts_so_far: int,
        retry_after: float | None = None,
        idempotent: bool = True,
        uncertain: bool = False,
        has_idempotency_key: bool = False,
    ) -> RetryDecision:
        if attempts_so_far >= self.max_attempts:
            return RetryDecision(False, "retry_budget_exhausted")
        kind = classify_error(error_type)
        if kind == "non_retryable":
            return RetryDecision(False, f"non_retryable:{error_type}")
        if uncertain and not idempotent:
            if has_idempotency_key:
                return RetryDecision(True, "reconcile_with_idempotency_key")
            return RetryDecision(False, "uncertain_non_idempotent_safe_stop")
        if kind != "retryable":
            return RetryDecision(False, f"unclassified:{error_type}")
        backoff = 0.0
        if error_type == "rate_limit":
            backoff = float(retry_after) if retry_after is not None else 0.0
            return RetryDecision(True, "rate_limit_backoff", backoff)
        if not self.deterministic:
            backoff = 0.1 * (2 ** max(attempts_so_far - 1, 0))
        return RetryDecision(True, "retryable_failure", backoff)
