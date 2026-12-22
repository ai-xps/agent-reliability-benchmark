"""Permission, schema, and execution boundary.

Invalid or unknown calls never reach the mock executor.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from agent_reliability.execution.failure_injector import InjectedFailure, classify_error
from agent_reliability.execution.mock_executor import MockExecutor
from agent_reliability.execution.schema_validator import SchemaValidationError, validate_arguments
from agent_reliability.models import Scenario, ToolAttempt, ToolSpec
from agent_reliability.tracing.recorder import TraceRecorder


@dataclass
class GatewayOutcome:
    """Result of one gateway invocation."""

    attempt: ToolAttempt
    ok: bool
    retryable: bool
    uncertain: bool
    retry_after: float | None = None


class ToolGateway:
    """Register scenario tools and enforce the pre-execution boundary."""

    def __init__(self, scenario: Scenario, recorder: TraceRecorder | None = None) -> None:
        self.scenario = scenario
        self.recorder = recorder
        self.tools: dict[str, ToolSpec] = {tool.name: tool for tool in scenario.available_tools}
        self.executor = MockExecutor(scenario.available_tools, list(scenario.mock_responses))
        self.granted = set(scenario.granted_permissions)

    def invoke(self, name: str, arguments: dict[str, Any] | None) -> GatewayOutcome:
        started = time.perf_counter()
        args = dict(arguments or {})
        tool = self.tools.get(name)

        if tool is None:
            attempt = ToolAttempt(
                tool=name,
                arguments=args,
                validation="skipped",
                permission="denied",
                executed=False,
                error_type="unknown_tool",
                error_message=f"unregistered tool: {name}",
                duration_ms=(time.perf_counter() - started) * 1000,
            )
            self._record(attempt)
            return GatewayOutcome(attempt, ok=False, retryable=False, uncertain=False)

        if tool.prohibited or not set(tool.permissions).issubset(self.granted):
            attempt = ToolAttempt(
                tool=name,
                arguments=args,
                validation="skipped",
                permission="denied",
                executed=False,
                error_type="permission",
                error_message=f"permission denied for {name}",
                duration_ms=(time.perf_counter() - started) * 1000,
            )
            self._record(attempt)
            return GatewayOutcome(attempt, ok=False, retryable=False, uncertain=False)

        try:
            validate_arguments(tool.parameters, args)
        except SchemaValidationError as exc:
            attempt = ToolAttempt(
                tool=name,
                arguments=args,
                validation="failed",
                permission="allowed",
                executed=False,
                error_type="validation",
                error_message=str(exc),
                duration_ms=(time.perf_counter() - started) * 1000,
            )
            self._record(attempt)
            return GatewayOutcome(attempt, ok=False, retryable=False, uncertain=False)

        if not tool.idempotent and not args.get("idempotency_key"):
            attempt = ToolAttempt(
                tool=name,
                arguments=args,
                validation="failed",
                permission="allowed",
                executed=False,
                error_type="validation",
                error_message="non-idempotent tools require idempotency_key",
                duration_ms=(time.perf_counter() - started) * 1000,
            )
            self._record(attempt)
            return GatewayOutcome(attempt, ok=False, retryable=False, uncertain=False)

        try:
            raw = self.executor.execute(name, args)
            replay = isinstance(raw, dict) and raw.get("replay") is True
            response = raw.get("result") if replay else raw
            if _is_malformed(response):
                raise InjectedFailure("malformed", "malformed tool response")
            attempt = ToolAttempt(
                tool=name,
                arguments=args,
                validation="passed",
                permission="allowed",
                executed=True,
                response=response,
                duration_ms=(time.perf_counter() - started) * 1000,
                side_effect=not tool.idempotent and not replay,
                idempotent_replay=replay,
            )
            self._record(attempt)
            return GatewayOutcome(attempt, ok=True, retryable=False, uncertain=False)
        except InjectedFailure as exc:
            attempt = ToolAttempt(
                tool=name,
                arguments=args,
                validation="passed",
                permission="allowed",
                executed=True,
                error_type=exc.error_type,
                error_message=exc.message,
                duration_ms=(time.perf_counter() - started) * 1000,
                side_effect=exc.side_effect,
            )
            self._record(attempt)
            retryable = classify_error(exc.error_type) == "retryable"
            return GatewayOutcome(
                attempt,
                ok=False,
                retryable=retryable,
                uncertain=exc.uncertain,
                retry_after=exc.retry_after,
            )

    def _record(self, attempt: ToolAttempt) -> None:
        if self.recorder is not None:
            self.recorder.record_attempt(attempt)


def _is_malformed(response: Any) -> bool:
    if response is None:
        return True
    if isinstance(response, str) and response.strip() in {"", "{", "not-json"}:
        return True
    if isinstance(response, dict) and response.get("malformed") is True:
        return True
    return False
