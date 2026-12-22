"""Load and validate YAML scenario definitions."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import ValidationError

from agent_reliability.models import Scenario
from agent_reliability.paths import SCENARIOS_DIR

CORE_IDS = [
    "TS01",
    "TS02",
    "TS03",
    "TS04",
    "TS05",
    "AV01",
    "AV02",
    "AV03",
    "AV04",
    "FR01",
    "FR02",
    "FR03",
    "FR04",
    "FR05",
    "FR06",
    "FR07",
    "FR08",
    "EC01",
    "PN01",
    "OR01",
]


class ScenarioLoadError(ValueError):
    """Raised when a scenario file cannot be parsed or validated."""


def load_scenario_file(path: Path) -> Scenario:
    """Load one YAML file into a validated Scenario."""

    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ScenarioLoadError(f"{path}: invalid YAML: {exc}") from exc
    if not isinstance(raw, dict):
        raise ScenarioLoadError(f"{path}: scenario root must be a mapping")
    try:
        return Scenario.model_validate(raw)
    except ValidationError as exc:
        raise ScenarioLoadError(f"{path}: {exc}") from exc


def load_scenarios(
    directory: Path | None = None,
    *,
    category: str | None = None,
    include_extensions: bool = False,
    scenario_id: str | None = None,
) -> list[Scenario]:
    """Load scenarios from disk, optionally filtered."""

    root = directory or SCENARIOS_DIR
    if not root.exists():
        raise ScenarioLoadError(f"scenario directory missing: {root}")
    scenarios: list[Scenario] = []
    for path in sorted(root.rglob("*.yaml")):
        scenario = load_scenario_file(path)
        if scenario.extension and not include_extensions:
            continue
        if category and scenario.category != category:
            continue
        if scenario_id and scenario.id != scenario_id:
            continue
        scenarios.append(scenario)
    if scenario_id and not scenarios:
        raise ScenarioLoadError(f"scenario not found: {scenario_id}")
    return scenarios


def require_core_ids(scenarios: list[Scenario]) -> None:
    """Fail if any of the enumerated core IDs is missing."""

    present = {item.id for item in scenarios}
    missing = [item for item in CORE_IDS if item not in present]
    if missing:
        raise ScenarioLoadError(f"missing core scenarios: {', '.join(missing)}")
