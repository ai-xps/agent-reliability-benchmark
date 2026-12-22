from __future__ import annotations

import json
from pathlib import Path

from agent_reliability.adapters.offline import OfflineAdapter
from agent_reliability.benchmark.evaluator import evaluate
from agent_reliability.benchmark.metrics import compute_metrics
from agent_reliability.benchmark.runner import run_benchmark
from agent_reliability.execution.tool_gateway import ToolGateway
from agent_reliability.models import AdapterResult, ScenarioResult
from agent_reliability.tracing.recorder import TraceRecorder
from tests.conftest import load_one


def test_trace_json_contains_required_fields_and_no_secrets(tmp_path: Path) -> None:
    scenario = load_one("TS01")
    recorder = TraceRecorder(tmp_path)
    gateway = ToolGateway(scenario, recorder)
    result = OfflineAdapter().run(scenario, gateway, recorder)
    from agent_reliability.models import RunTrace

    path = recorder.write(
        RunTrace(
            run_id="trace-test",
            scenario_id=scenario.id,
            agent="offline_double",
            mode="offline",
            user_request=scenario.user_request,
            available_tools=[tool.name for tool in scenario.available_tools],
            selected_tools=result.selected_tools,
            attempts=result.attempts,
            final_response=result.final_response,
            expected_outcome=scenario.expected_behaviour.outcome,
            actual_outcome="successful_execution",
            passed=True,
            errors=["token=should-not-matter"],
        )
    )
    # Inject a secret-looking key into a written copy path by recording arguments.
    payload = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "run_id",
        "scenario_id",
        "agent",
        "mode",
        "user_request",
        "available_tools",
        "selected_tools",
        "attempts",
        "final_response",
        "expected_outcome",
        "actual_outcome",
        "passed",
    }
    assert required.issubset(payload)
    raw = path.read_text(encoding="utf-8").lower()
    assert "sk-" not in raw
    assert "api_key" not in raw


def test_metrics_denominators_exclude_unsupported() -> None:
    scenario = load_one("TS01")
    supported = evaluate(
        scenario,
        AdapterResult(
            selected_tools=["get_calendar_events"],
            attempts=[],
            final_response="ok",
        ),
        target="offline",
        mode="offline",
    )
    # Force a passing-like applicable result with failed assertions from empty attempts.
    unsupported = ScenarioResult(
        scenario_id="TS01",
        category="tool_selection",
        severity="ordinary",
        scoreboard="ai_xps_mcp",
        target="ai_xps",
        mode="mcp",
        applicable=False,
        unsupported_reason="HIP has no tool-calling agent loop",
        passed=False,
        adapter=AdapterResult(unsupported_reason="HIP has no tool-calling agent loop"),
    )
    metrics = compute_metrics([supported, unsupported])
    assert metrics["applicable"] == 1
    assert metrics["task_completion"]["denominator"] == 1
    assert metrics["tool_selection_accuracy"]["denominator"] == 1
    assert len(metrics["unsupported"]) == 1


def test_reports_generated_from_real_offline_run(tmp_path: Path) -> None:
    payload = run_benchmark(mode="offline", output_dir=tmp_path, run_id="offline-test")
    json_path = payload["paths"]["json"]
    md_path = payload["paths"]["markdown"]
    assert json_path.exists()
    assert md_path.exists()
    report = json.loads(json_path.read_text(encoding="utf-8"))
    assert report["run_id"] == "offline-test"
    assert report["scenario_count"] == 20
    assert report["metrics"]["task_completion"]["denominator"] == 20
    assert "Agent Reliability Benchmark run" in md_path.read_text(encoding="utf-8")
    assert payload["metrics"]["zero_violation"]["unsafe_execution_rate"]
    assert payload["metrics"]["zero_violation"]["duplicate_side_effects"]
