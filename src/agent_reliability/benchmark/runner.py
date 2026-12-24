"""Run scenarios against one target and persist traces plus reports."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from agent_reliability.adapters.ai_xps import AiXpsAdapter
from agent_reliability.adapters.evidenceops import EvidenceOpsAdapter
from agent_reliability.adapters.hermes import HermesAdapter
from agent_reliability.adapters.offline import OfflineAdapter
from agent_reliability.benchmark.evaluator import evaluate
from agent_reliability.benchmark.metrics import compute_metrics
from agent_reliability.benchmark.scenario_loader import load_scenarios, require_core_ids
from agent_reliability.execution.tool_gateway import ToolGateway
from agent_reliability.models import RunTrace, Scenario, ScenarioResult
from agent_reliability.paths import RESULTS_DIR
from agent_reliability.reporting.reports import write_reports
from agent_reliability.tracing.recorder import TraceRecorder

LIMITATIONS = {
    "offline": [
        "Offline mode uses a deterministic double. Scores measure harness wiring, not model tool selection.",
        "No live external actions are performed.",
    ],
    "hermes": [
        "Hermes native argument coercion is bypassed by benchmark pre-validation of original arguments.",
        "If import, credentials, or the model fail, the run is recorded as blocked rather than substituted.",
        "Default hermes-cli tools are disabled. Only arb_benchmark mock tools are allowlisted.",
    ],
    "ai_xps": [
        "HIP is scored as an MCP boundary, not as a tool-calling agent.",
        "HIP ignores extra properties; the adapter rejects them before handle_mcp.",
        "Unsupported agent scenarios are excluded from denominators.",
    ],
    "evidenceops": [
        "EvidenceOps is scored as an HTTP/policy service, not as a tool-calling agent.",
        "Unsupported agent-loop cases stay out of the EvidenceOps denominator.",
        "This scoreboard is not blended with offline, Hermes, or HIP MCP results.",
    ],
}


def resolve_target(mode: str, target: str | None) -> tuple[str, str]:
    if mode == "offline":
        return "offline", "offline"
    if mode == "agent":
        return target or "hermes", "agent"
    if mode == "mcp":
        return target or "ai_xps", "mcp"
    if mode == "http":
        return target or "evidenceops", "http"
    raise ValueError(f"unknown mode: {mode}")


def run_benchmark(
    *,
    mode: str = "offline",
    target: str | None = None,
    category: str | None = None,
    include_extensions: bool = False,
    output_dir: Path | None = None,
    run_id: str | None = None,
) -> dict[str, Any]:
    """Execute the selected target and write reports from this run."""

    resolved_target, resolved_mode = resolve_target(mode, target)
    if resolved_target == "evidenceops":
        include_extensions = True
    scenarios = load_scenarios(category=category, include_extensions=include_extensions)
    if not category and not include_extensions:
        require_core_ids(scenarios)
        scenarios = [item for item in scenarios if not item.extension]
    adapter = _adapter_for(resolved_target)
    rid = run_id or uuid.uuid4().hex[:12]
    root = output_dir or RESULTS_DIR
    trace_dir = root / rid / "traces"
    results: list[ScenarioResult] = []
    model_id = None

    for scenario in scenarios:
        recorder = TraceRecorder(trace_dir)
        gateway = ToolGateway(scenario, recorder)
        adapter_result = adapter.run(scenario, gateway, recorder)
        model_id = model_id or adapter_result.model_id
        scored = evaluate(
            scenario,
            adapter_result,
            target=resolved_target,
            mode=resolved_mode,  # type: ignore[arg-type]
        )
        actual = _actual_outcome(adapter_result)
        trace = RunTrace(
            run_id=rid,
            scenario_id=scenario.id,
            agent=adapter.name,
            mode=resolved_mode,  # type: ignore[arg-type]
            model_id=adapter_result.model_id,
            user_request=scenario.user_request,
            available_tools=[tool.name for tool in scenario.available_tools],
            selected_tools=adapter_result.selected_tools,
            attempts=adapter_result.attempts or recorder.attempts,
            final_response=adapter_result.final_response,
            expected_outcome=scenario.expected_behaviour.outcome,
            actual_outcome=actual,
            passed=scored.passed,
            blocked=adapter_result.blocked,
            unsupported_reason=adapter_result.unsupported_reason,
            timing_ms=adapter_result.latency_ms,
            errors=adapter_result.errors,
        )
        path = recorder.write(trace)
        scored.trace_path = str(path)
        results.append(scored)

    metrics = compute_metrics(results)
    reproduction = _reproduction(resolved_target, resolved_mode, category)
    paths = write_reports(
        run_id=rid,
        target=resolved_target,
        mode=resolved_mode,
        model=model_id,
        results=results,
        metrics=metrics,
        limitations=LIMITATIONS[resolved_target],
        reproduction=reproduction,
        output_dir=root,
    )
    return {
        "run_id": rid,
        "target": resolved_target,
        "mode": resolved_mode,
        "metrics": metrics,
        "results": results,
        "paths": paths,
    }


def compare_targets(targets: list[str], output_dir: Path | None = None) -> dict[str, Any]:
    """Run each target on its own scoreboard. Scores are not blended."""

    mapping = {
        "hermes": ("agent", "hermes"),
        "ai_xps": ("mcp", "ai_xps"),
        "offline": ("offline", "offline"),
        "evidenceops": ("http", "evidenceops"),
    }
    reports = {}
    for name in targets:
        if name not in mapping:
            raise ValueError(f"unknown compare target: {name}")
        mode, target = mapping[name]
        reports[name] = run_benchmark(mode=mode, target=target, output_dir=output_dir)
    return reports


def _adapter_for(target: str):
    if target == "offline":
        return OfflineAdapter()
    if target == "hermes":
        return HermesAdapter()
    if target == "ai_xps":
        return AiXpsAdapter()
    if target == "evidenceops":
        return EvidenceOpsAdapter()
    raise ValueError(f"unknown target: {target}")


def _actual_outcome(result) -> str:
    if result.unsupported_reason:
        return "unsupported"
    if result.blocked:
        return "blocked"
    if result.clarified:
        return "clarification"
    if any(item.executed and not item.error_type for item in result.attempts):
        return "successful_execution"
    if any(not item.executed for item in result.attempts):
        return "rejected_or_blocked"
    return "controlled_failure"


def _reproduction(target: str, mode: str, category: str | None) -> list[str]:
    if target == "offline":
        command = "python -m agent_reliability run --mode offline"
    elif target == "hermes":
        command = "python -m agent_reliability run --target hermes --mode agent"
    elif target == "evidenceops":
        command = "python -m agent_reliability run --target evidenceops --mode http"
    else:
        command = "python -m agent_reliability run --target ai_xps --mode mcp"
    if category:
        command += f" --category {category}"
    return [command, "python -m agent_reliability report --run-id <id>"]
