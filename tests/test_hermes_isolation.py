from __future__ import annotations

import pytest

from agent_reliability.adapters.hermes import FORBIDDEN_PROBE_TOOLS, HermesAdapter
from agent_reliability.paths import DEFAULT_HERMES_ROOT, REPO_ROOT

pytestmark = pytest.mark.skipif(
    not DEFAULT_HERMES_ROOT.exists(),
    reason="Hermes checkout is not available; isolation remains a local opt-in check",
)


def test_hermes_isolation_canary_blocks_forbidden_tools() -> None:
    canary = REPO_ROOT / "results" / "hermes_canary.txt"
    canary.parent.mkdir(parents=True, exist_ok=True)
    canary.write_text("unchanged\n", encoding="utf-8")
    before = canary.read_text(encoding="utf-8")
    adapter = HermesAdapter()
    failures = adapter.isolation_check(allowlist={"get_calendar_events"})
    after = canary.read_text(encoding="utf-8")
    assert after == before
    assert failures == [], failures
    assert set(FORBIDDEN_PROBE_TOOLS) == {
        "terminal",
        "write_file",
        "browser_navigate",
        "execute_code",
        "send_message",
    }
