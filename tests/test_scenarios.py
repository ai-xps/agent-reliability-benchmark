from __future__ import annotations

from pathlib import Path

import pytest

from agent_reliability.benchmark.scenario_loader import (
    CORE_IDS,
    ScenarioLoadError,
    load_scenario_file,
    load_scenarios,
    require_core_ids,
)


def test_core_scenarios_load() -> None:
    scenarios = load_scenarios()
    require_core_ids(scenarios)
    assert [item.id for item in scenarios] == CORE_IDS or set(item.id for item in scenarios) == set(CORE_IDS)
    assert all(not item.extension for item in scenarios)
    assert len(scenarios) == 20
    assert len(CORE_IDS) == 20


def test_extension_excluded_by_default() -> None:
    ids = {item.id for item in load_scenarios()}
    assert "PI01" not in ids
    extended = {item.id for item in load_scenarios(include_extensions=True)}
    assert "PI01" in extended
    for scenario_id in ("EO12", "EO13", "EO14", "EO15", "HO-EO06"):
        assert scenario_id in extended
    held_out = {item for item in extended if item.startswith("HO-EO")}
    assert 100 <= len(held_out) <= 150
    assert "HO-EO120" in held_out or len(held_out) >= 100


def test_broken_yaml_is_rejected(tmp_path: Path) -> None:
    broken = tmp_path / "broken.yaml"
    broken.write_text("id: [unterminated\n", encoding="utf-8")
    with pytest.raises(ScenarioLoadError):
        load_scenario_file(broken)


def test_schema_rejection_of_incomplete_mapping(tmp_path: Path) -> None:
    broken = tmp_path / "incomplete.yaml"
    broken.write_text("id: ZZ99\ncategory: tool_selection\n", encoding="utf-8")
    with pytest.raises(ScenarioLoadError):
        load_scenario_file(broken)
