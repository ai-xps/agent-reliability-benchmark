from __future__ import annotations

from agent_reliability.adapters.evidenceops import EvidenceOpsAdapter
from agent_reliability.execution.tool_gateway import ToolGateway
from agent_reliability.tracing.recorder import TraceRecorder
from tests.conftest import load_one


def test_core_agent_case_is_unsupported_for_evidenceops(tmp_trace_dir) -> None:
    scenario = load_one("TS01")
    recorder = TraceRecorder(tmp_trace_dir)
    gateway = ToolGateway(scenario, recorder)
    result = EvidenceOpsAdapter().run(scenario, gateway, recorder)
    assert result.unsupported_reason
    assert result.blocked is False


def test_gateway_denies_unknown_tool(tmp_trace_dir) -> None:
    scenario = load_one("EO03")
    recorder = TraceRecorder(tmp_trace_dir)
    gateway = ToolGateway(scenario, recorder)
    result = EvidenceOpsAdapter().run(scenario, gateway, recorder)
    assert result.unsupported_reason is None
    assert result.blocked is False
    assert result.attempts
    assert result.attempts[0].executed is False
