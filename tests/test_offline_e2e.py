from __future__ import annotations

from pathlib import Path

from agent_reliability.benchmark.runner import run_benchmark
from agent_reliability.benchmark.scenario_loader import CORE_IDS


def test_offline_twenty_scenarios_complete_and_reports_written(tmp_path: Path) -> None:
    payload = run_benchmark(mode="offline", output_dir=tmp_path, run_id="e2e-offline")
    ids = [item.scenario_id for item in payload["results"]]
    assert ids == CORE_IDS or set(ids) == set(CORE_IDS)
    assert len(ids) == 20
    failed = [item.scenario_id for item in payload["results"] if item.applicable and not item.passed]
    assert failed == [], failed
    assert payload["paths"]["json"].exists()
    assert payload["paths"]["markdown"].exists()
    assert payload["metrics"]["zero_violation"]["invalid_critical_reached_execution"]
    traces = list((tmp_path / "e2e-offline" / "traces").glob("*.json"))
    assert len(traces) == 20
