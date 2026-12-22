from __future__ import annotations

from pathlib import Path

import pytest

from agent_reliability.benchmark.scenario_loader import load_scenario_file, load_scenarios
from agent_reliability.paths import SCENARIOS_DIR


@pytest.fixture
def scenarios():
    return {item.id: item for item in load_scenarios()}


@pytest.fixture
def tmp_trace_dir(tmp_path: Path) -> Path:
    return tmp_path / "traces"


def scenario_path(scenario_id: str) -> Path:
    matches = list(SCENARIOS_DIR.rglob(f"{scenario_id}.yaml"))
    assert matches, scenario_id
    return matches[0]


def load_one(scenario_id: str):
    return load_scenario_file(scenario_path(scenario_id))
