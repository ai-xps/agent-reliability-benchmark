"""Hermes-interpreter worker for hosts that cannot import Hermes in-process."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from agent_reliability.adapters.hermes import HermesAdapter
from agent_reliability.execution.tool_gateway import ToolGateway
from agent_reliability.models import Scenario
from agent_reliability.tracing.recorder import TraceRecorder


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe-only", action="store_true")
    args = parser.parse_args()
    payload = json.loads(sys.stdin.read() or "{}")
    adapter = HermesAdapter()
    if args.probe_only:
        allowlist = set(payload.get("allowlist") or [])
        try:
            runtime = adapter._import_runtime()
        except Exception as exc:  # noqa: BLE001
            print(json.dumps({"failures": [f"Hermes import failed: {exc}"]}))
            return 0
        with adapter._isolate(runtime, allowlist, gateway=None):
            failures = adapter.probe_isolation(runtime, allowlist)
        print(json.dumps({"failures": failures}))
        return 0

    scenario = Scenario.model_validate(payload["scenario"])
    recorder = TraceRecorder(Path(payload["trace_dir"]))
    gateway = ToolGateway(scenario, recorder)
    try:
        runtime = adapter._import_runtime()
    except Exception as exc:  # noqa: BLE001
        result = {
            "blocked": True,
            "errors": [f"Hermes import failed: {exc}"],
            "final_response": "Hermes agent mode is blocked.",
        }
        print(json.dumps({"result": result}))
        return 0
    started = time.perf_counter()
    adapter_result = adapter._run_in_process(runtime, scenario, gateway, recorder, started)
    print(json.dumps({"result": adapter_result.model_dump()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
