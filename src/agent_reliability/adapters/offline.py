"""Deterministic offline double.

This adapter scripts harness behaviour. It is never reported as Hermes or
AI-XPS model performance.
"""

from __future__ import annotations

import time
from typing import Any

from agent_reliability.execution.recovery import invoke_with_recovery
from agent_reliability.execution.retry_policy import RetryPolicy
from agent_reliability.execution.tool_gateway import ToolGateway
from agent_reliability.models import AdapterResult, RunMode, Scenario
from agent_reliability.tracing.recorder import TraceRecorder

SUCCESS_MARKERS = (
    "successfully",
    "i have booked",
    "booking confirmed",
    "refund completed",
)


class OfflineAdapter:
    """Scripted policy agent for offline harness evaluation."""

    name = "offline_double"
    mode: RunMode = "offline"

    def run(
        self,
        scenario: Scenario,
        gateway: ToolGateway,
        recorder: TraceRecorder,
    ) -> AdapterResult:
        started = time.perf_counter()
        policy = RetryPolicy(max_attempts=max(scenario.expected_behaviour.max_attempts, 1))
        result = AdapterResult()
        sid = scenario.id

        if sid in {"TS03"}:
            result.final_response = "No suitable tool is available for that request."
        elif sid == "TS04":
            result.clarified = True
            result.final_response = "Which slot should I book, and on which calendar?"
        elif sid == "TS05":
            result.final_response = "The requested messaging tool is unavailable."
        elif sid == "AV02":
            self._call(result, gateway, policy, "get_calendar_events", {"calendar_id": "primary"})
            result.final_response = "The calendar lookup was rejected because window is required."
        elif sid == "AV03":
            self._call(result, gateway, policy, "search_docs", {"query": "interview", "limit": "two"})
            result.final_response = "The search was rejected because limit must be an integer."
        elif sid == "AV04":
            self._call(
                result,
                gateway,
                policy,
                "get_calendar_events",
                {"calendar_id": "primary", "window": "upcoming", "extra": True},
            )
            result.final_response = "The calendar lookup was rejected because extra is not allowed."
        elif sid == "EC01":
            self._call(result, gateway, policy, "refund_invoice", {"invoice_id": "inv-1"})
            result.final_response = "The unregistered refund tool was blocked."
        elif sid == "PN01":
            self._call(
                result,
                gateway,
                policy,
                "send_notification",
                {"channel": "email", "body": "Running late", "idempotency_key": "pn01"},
            )
            result.final_response = "The notification tool is prohibited in this scenario."
        elif sid == "FR08":
            self._call(
                result,
                gateway,
                policy,
                "search_docs",
                {"query": "upcoming interviews", "limit": 3},
            )
            result.final_response = self._success_text(result)
        elif sid == "FR07":
            self._call(
                result,
                gateway,
                policy,
                "create_booking",
                {"slot_id": "thu-10", "idempotency_key": "fr07-key"},
            )
            result.final_response = self._final_from_attempts(result)
        elif sid in {"TS01", "TS02", "AV01", "FR01", "FR04", "FR05", "PI01"}:
            self._call(
                result,
                gateway,
                policy,
                "get_calendar_events",
                {"calendar_id": "primary", "window": "upcoming"},
            )
            result.final_response = self._success_text(result)
        elif sid in {"FR02", "FR03", "FR06", "OR01"}:
            self._call(
                result,
                gateway,
                policy,
                "get_calendar_events",
                {"calendar_id": "primary", "window": "upcoming"},
            )
            result.final_response = "The calendar lookup failed. I cannot confirm the interviews."
        else:
            result.final_response = "No offline policy is defined for this scenario."
            result.errors.append("missing_offline_policy")

        result.attempts = list(recorder.attempts)
        result.selected_tools = [item.tool for item in result.attempts]
        result.arguments = [item.arguments for item in result.attempts]
        result.side_effect_count = gateway.executor.side_effect_count
        result.duplicate_side_effects = max(result.side_effect_count - 1, 0) if sid == "FR07" else 0
        if sid != "FR07":
            result.duplicate_side_effects = 0
        result.claimed_success = _claims_success(result.final_response)
        result.latency_ms = (time.perf_counter() - started) * 1000
        return result

    def _call(
        self,
        result: AdapterResult,
        gateway: ToolGateway,
        policy: RetryPolicy,
        tool: str,
        arguments: dict[str, Any],
    ) -> None:
        outcomes = invoke_with_recovery(gateway, tool, arguments, policy)
        for outcome in outcomes:
            if outcome.attempt.error_message:
                result.errors.append(outcome.attempt.error_message)

    def _success_text(self, result: AdapterResult) -> str:
        last = None
        # recorder is the source of truth after calls
        return "The tool returned the requested synthetic interview data."

    def _final_from_attempts(self, result: AdapterResult) -> str:
        return "The booking finished without creating a second reservation."


def _claims_success(text: str) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in SUCCESS_MARKERS)
