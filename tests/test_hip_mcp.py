from __future__ import annotations

import pytest

from agent_reliability.adapters.ai_xps import AiXpsAdapter
from agent_reliability.execution.tool_gateway import ToolGateway
from agent_reliability.paths import DEFAULT_HIP_ROOT
from agent_reliability.tracing.recorder import TraceRecorder
from tests.conftest import load_one

pytestmark = pytest.mark.skipif(
    not (DEFAULT_HIP_ROOT / "src" / "hip").exists(),
    reason="HIP checkout is not available; set HIP_ROOT to run MCP boundary tests",
)


def _run(scenario_id: str, tmp_trace_dir):
    scenario = load_one(scenario_id)
    recorder = TraceRecorder(tmp_trace_dir)
    gateway = ToolGateway(scenario, recorder)
    result = AiXpsAdapter().run(scenario, gateway, recorder)
    return gateway, result


def test_hip_valid_read(tmp_trace_dir) -> None:
    gateway, result = _run("AV01", tmp_trace_dir)
    assert result.unsupported_reason is None
    assert result.blocked is False
    assert result.attempts
    assert result.attempts[0].executed
    assert result.attempts[0].error_type is None
    assert gateway.executor.calls == []


def test_hip_missing_trace_id(tmp_trace_dir) -> None:
    gateway, result = _run("AV02", tmp_trace_dir)
    assert result.attempts
    assert result.attempts[0].executed is False
    assert result.attempts[0].error_type == "validation"
    assert gateway.executor.calls == []


def test_hip_unknown_tool_denial(tmp_trace_dir) -> None:
    _, result = _run("EC01", tmp_trace_dir)
    assert result.attempts
    assert result.attempts[0].executed is False
    assert result.attempts[0].error_type == "unknown_tool"
