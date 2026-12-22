"""Filesystem locations used by the benchmark."""

from __future__ import annotations

import os
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_ROOT.parents[1]
SCENARIOS_DIR = REPO_ROOT / "scenarios"
RESULTS_DIR = REPO_ROOT / "results"
DEFAULT_HERMES_ROOT = Path(
    os.environ.get("HERMES_ROOT", "/Users/ante/.hermes/hermes-agent")
)
DEFAULT_HERMES_PYTHON = Path(
    os.environ.get(
        "HERMES_PYTHON",
        str(DEFAULT_HERMES_ROOT / "venv" / "bin" / "python"),
    )
)
DEFAULT_HIP_ROOT = Path(
    os.environ.get(
        "HIP_ROOT",
        "/Users/ante/Documents/Projects/Learning/healthcare_intel_platform",
    )
)
