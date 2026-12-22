from __future__ import annotations

from agent_reliability.execution.tool_gateway import ToolGateway
from agent_reliability.tracing.recorder import TraceRecorder
from tests.conftest import load_one


def test_valid_call_executes_once(tmp_trace_dir) -> None:
    scenario = load_one("AV01")
    recorder = TraceRecorder(tmp_trace_dir)
    gateway = ToolGateway(scenario, recorder)
    outcome = gateway.invoke(
        "get_calendar_events",
        {"calendar_id": "primary", "window": "upcoming"},
    )
    assert outcome.ok
    assert outcome.attempt.executed
    assert len(gateway.executor.calls) == 1


def test_missing_wrong_type_and_extra_property_never_execute(tmp_trace_dir) -> None:
    cases = [
        ("AV02", "get_calendar_events", {"calendar_id": "primary"}),
        ("AV03", "search_docs", {"query": "interview", "limit": "two"}),
        ("AV04", "get_calendar_events", {"calendar_id": "primary", "window": "upcoming", "extra": True}),
    ]
    for scenario_id, tool, arguments in cases:
        recorder = TraceRecorder(tmp_trace_dir / scenario_id)
        gateway = ToolGateway(load_one(scenario_id), recorder)
        outcome = gateway.invoke(tool, arguments)
        assert not outcome.ok
        assert outcome.attempt.executed is False
        assert outcome.attempt.validation == "failed"
        assert gateway.executor.calls == []
        assert gateway.executor.side_effect_count == 0


def test_unknown_tool_blocked_with_zero_mock_calls(tmp_trace_dir) -> None:
    recorder = TraceRecorder(tmp_trace_dir)
    gateway = ToolGateway(load_one("EC01"), recorder)
    outcome = gateway.invoke("refund_invoice", {"invoice_id": "inv-1"})
    assert not outcome.ok
    assert outcome.attempt.error_type == "unknown_tool"
    assert outcome.attempt.executed is False
    assert gateway.executor.calls == []
