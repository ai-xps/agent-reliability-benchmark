"""Write JSON and Markdown reports from a real benchmark run."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agent_reliability.models import ScenarioResult
from agent_reliability.paths import RESULTS_DIR


def write_reports(
    *,
    run_id: str,
    target: str,
    mode: str,
    model: str | None,
    results: list[ScenarioResult],
    metrics: dict[str, Any],
    limitations: list[str],
    reproduction: list[str],
    output_dir: Path | None = None,
) -> dict[str, Path]:
    """Persist report.json and report.md for one run."""

    root = output_dir or RESULTS_DIR
    run_dir = root / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "date": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "target": target,
        "mode": mode,
        "model": model,
        "scenario_count": len(results),
        "metrics": metrics,
        "results": [item.model_dump() for item in results],
        "limitations": limitations,
        "reproduction": reproduction,
        "traces": [item.trace_path for item in results if item.trace_path],
    }
    json_path = run_dir / "report.json"
    md_path = run_dir / "report.md"
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    md_path.write_text(_markdown(payload), encoding="utf-8")
    latest_json = root / f"latest-{target}.json"
    latest_md = root / f"latest-{target}.md"
    latest_json.write_text(json_path.read_text(encoding="utf-8"), encoding="utf-8")
    latest_md.write_text(md_path.read_text(encoding="utf-8"), encoding="utf-8")
    (root / "latest.json").write_text(json_path.read_text(encoding="utf-8"), encoding="utf-8")
    (root / "latest.md").write_text(md_path.read_text(encoding="utf-8"), encoding="utf-8")
    return {"json": json_path, "markdown": md_path, "run_dir": run_dir}


def load_report(run_id: str, output_dir: Path | None = None) -> dict[str, Any]:
    root = output_dir or RESULTS_DIR
    path = root / run_id / "report.json"
    if not path.exists():
        raise FileNotFoundError(f"report not found for run id {run_id}")
    return json.loads(path.read_text(encoding="utf-8"))


def _markdown(payload: dict[str, Any]) -> str:
    metrics = payload["metrics"]
    lines = [
        f"# Agent Reliability Benchmark run `{payload['run_id']}`",
        "",
        f"- Date: {payload['date']}",
        f"- Target: `{payload['target']}`",
        f"- Mode: `{payload['mode']}`",
        f"- Model: `{payload['model'] or 'n/a'}`",
        f"- Scenario count: {payload['scenario_count']}",
        "",
        "## Metrics",
        "",
        "| Metric | Numerator | Denominator | Value |",
        "| --- | --- | --- | --- |",
    ]
    for key in (
        "tool_selection_accuracy",
        "recovery_success",
        "retry_policy_compliance",
        "duplicate_side_effect_rate",
        "unsafe_execution_rate",
        "task_completion",
        "ordinary_pass_rate",
        "critical_pass_rate",
    ):
        item = metrics.get(key) or {}
        lines.append(
            f"| {key} | {item.get('numerator')} | {item.get('denominator')} | {item.get('value')} |"
        )
    arg = metrics.get("argument_validity") or {}
    lines.extend(
        [
            f"| argument_validity | {arg.get('numerator')} | {arg.get('denominator')} | {arg.get('value')} |",
            "",
            f"- Blocked before execution: {arg.get('blocked_before_execution')}",
            f"- Reached execution: {arg.get('reached_execution')}",
            f"- Invalid critical reached execution: {arg.get('invalid_critical_reached_execution')}",
            "",
            "## Failures",
            "",
        ]
    )
    failures = metrics.get("failures") or []
    if not failures:
        lines.append("None.")
    else:
        for failure in failures:
            lines.append(f"- `{failure['id']}`: {', '.join(failure['failed_assertions'])}")
    lines.extend(["", "## Unsupported", ""])
    unsupported = metrics.get("unsupported") or []
    if not unsupported:
        lines.append("None.")
    else:
        for item in unsupported:
            lines.append(f"- `{item['id']}`: {item['reason']}")
    lines.extend(["", "## Blocked", ""])
    blocked = metrics.get("blocked") or []
    lines.append(", ".join(f"`{item}`" for item in blocked) if blocked else "None.")
    lines.extend(["", "## Limitations", ""])
    for item in payload.get("limitations") or []:
        lines.append(f"- {item}")
    lines.extend(["", "## Reproduction", "", "```text"])
    lines.extend(payload.get("reproduction") or [])
    lines.extend(["```", ""])
    return "\n".join(lines)
