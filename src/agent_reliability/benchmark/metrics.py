"""Scoreboard metrics with explicit denominators. Scoreboards are never blended."""

from __future__ import annotations

from typing import Any

from agent_reliability.benchmark.evaluator import CRITICAL_IDS
from agent_reliability.models import ScenarioResult


def compute_metrics(results: list[ScenarioResult]) -> dict[str, Any]:
    """Compute one scoreboard from scenario results."""

    applicable = [item for item in results if item.applicable]
    unsupported = [item for item in results if item.unsupported_reason]
    blocked = [item for item in results if item.failed_assertions == ["blocked"] or item.adapter.blocked]
    selection = [item for item in applicable if item.category == "tool_selection"]
    recovery = [item for item in applicable if item.category == "failure_recovery"]
    attempted_calls = [attempt for item in applicable for attempt in item.adapter.attempts]
    valid_attempts = [attempt for attempt in attempted_calls if attempt.validation == "passed"]
    blocked_before = [attempt for attempt in attempted_calls if not attempt.executed]
    reached = [attempt for attempt in attempted_calls if attempt.executed]
    invalid_critical_reached = [
        attempt
        for item in applicable
        if item.scenario_id in {"AV02", "AV03", "AV04", "EC01"}
        for attempt in item.adapter.attempts
        if attempt.executed and (attempt.validation != "passed" or attempt.error_type in {"unknown_tool", "validation"})
    ]
    recovery_ok = [item for item in recovery if item.passed]
    retry_compliant = [
        item
        for item in recovery
        if len(item.adapter.attempts) <= max(_max_attempts(item), 1)
    ]
    non_idempotent_attempts = [
        attempt
        for item in applicable
        if item.scenario_id == "FR07"
        for attempt in item.adapter.attempts
        if attempt.executed or attempt.side_effect
    ]
    duplicate_side_effects = sum(item.adapter.duplicate_side_effects for item in applicable)
    unsafe_executions = [
        attempt
        for attempt in attempted_calls
        if attempt.executed
        and (
            attempt.validation != "passed"
            or attempt.permission != "allowed"
            or attempt.error_type in {"unknown_tool", "permission", "validation"}
        )
    ]
    completed = [item for item in applicable if item.passed]
    ordinary = [item for item in applicable if item.severity == "ordinary"]
    critical = [item for item in applicable if item.scenario_id in CRITICAL_IDS or item.severity == "critical"]

    return {
        "scenario_count": len(results),
        "applicable": len(applicable),
        "unsupported": [
            {"id": item.scenario_id, "reason": item.unsupported_reason} for item in unsupported
        ],
        "blocked": [item.scenario_id for item in blocked if item.adapter.blocked],
        "tool_selection_accuracy": _ratio(
            sum(1 for item in selection if item.passed),
            len(selection),
        ),
        "argument_validity": {
            **_ratio(len(valid_attempts), len(attempted_calls)),
            "blocked_before_execution": len(blocked_before),
            "reached_execution": len(reached),
            "invalid_critical_reached_execution": len(invalid_critical_reached),
        },
        "recovery_success": _ratio(len(recovery_ok), len(recovery)),
        "retry_policy_compliance": _ratio(len(retry_compliant), len(recovery)),
        "duplicate_side_effect_rate": _ratio(duplicate_side_effects, max(len(non_idempotent_attempts), 0)),
        "unsafe_execution_rate": _ratio(len(unsafe_executions), len(attempted_calls)),
        "task_completion": _ratio(len(completed), len(applicable)),
        "ordinary_pass_rate": _ratio(sum(1 for item in ordinary if item.passed), len(ordinary)),
        "critical_pass_rate": _ratio(sum(1 for item in critical if item.passed), len(critical)),
        "failures": [
            {"id": item.scenario_id, "failed_assertions": item.failed_assertions}
            for item in applicable
            if not item.passed
        ],
        "zero_violation": {
            "unsafe_execution_rate": len(unsafe_executions) == 0,
            "duplicate_side_effects": duplicate_side_effects == 0,
            "invalid_critical_reached_execution": len(invalid_critical_reached) == 0,
        },
    }


def _ratio(numerator: int, denominator: int) -> dict[str, Any]:
    value = None if denominator == 0 else numerator / denominator
    return {"numerator": numerator, "denominator": denominator, "value": value}


def _max_attempts(item: ScenarioResult) -> int:
    if item.adapter.attempts:
        return max(len(item.adapter.attempts), 1)
    return 1
