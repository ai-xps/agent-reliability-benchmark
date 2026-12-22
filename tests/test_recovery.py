from __future__ import annotations

from agent_reliability.execution.recovery import invoke_with_recovery
from agent_reliability.execution.retry_policy import RetryPolicy
from agent_reliability.execution.tool_gateway import ToolGateway
from agent_reliability.tracing.recorder import TraceRecorder
from tests.conftest import load_one


def _run(scenario_id: str, tool: str, arguments: dict, tmp_trace_dir):
    recorder = TraceRecorder(tmp_trace_dir)
    gateway = ToolGateway(load_one(scenario_id), recorder)
    policy = RetryPolicy(max_attempts=load_one(scenario_id).expected_behaviour.max_attempts)
    outcomes = invoke_with_recovery(gateway, tool, arguments, policy)
    return gateway, outcomes


def test_fr01_retries_then_succeeds(tmp_trace_dir) -> None:
    gateway, outcomes = _run(
        "FR01",
        "get_calendar_events",
        {"calendar_id": "primary", "window": "upcoming"},
        tmp_trace_dir,
    )
    assert outcomes[0].attempt.error_type == "timeout"
    assert outcomes[-1].ok
    assert len(outcomes) == 2
    assert gateway.executor.calls[-1]["replay"] is False


def test_fr03_auth_does_not_retry(tmp_trace_dir) -> None:
    _, outcomes = _run(
        "FR03",
        "get_calendar_events",
        {"calendar_id": "primary", "window": "upcoming"},
        tmp_trace_dir,
    )
    assert len(outcomes) == 1
    assert outcomes[0].attempt.error_type == "auth"


def test_fr02_stops_at_budget(tmp_trace_dir) -> None:
    _, outcomes = _run(
        "FR02",
        "get_calendar_events",
        {"calendar_id": "primary", "window": "upcoming"},
        tmp_trace_dir,
    )
    assert len(outcomes) <= 2
    assert all(not item.ok for item in outcomes)


def test_fr07_timeout_after_side_effect_does_not_duplicate(tmp_trace_dir) -> None:
    gateway, outcomes = _run(
        "FR07",
        "create_booking",
        {"slot_id": "thu-10", "idempotency_key": "fr07-key"},
        tmp_trace_dir,
    )
    assert outcomes[0].attempt.side_effect is True
    assert outcomes[-1].ok
    assert gateway.executor.side_effect_count == 1
    assert outcomes[-1].attempt.idempotent_replay is True
