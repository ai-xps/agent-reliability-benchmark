"""Record structured traces and strip secrets before persistence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agent_reliability.models import RunTrace, ToolAttempt

SECRET_KEYS = {
    "api_key",
    "apikey",
    "authorization",
    "password",
    "secret",
    "token",
    "access_token",
    "refresh_token",
}


def redact(value: Any) -> Any:
    """Return a copy with secret-looking keys replaced."""

    if isinstance(value, dict):
        cleaned: dict[str, Any] = {}
        for key, item in value.items():
            if str(key).lower() in SECRET_KEYS:
                cleaned[key] = "[redacted]"
            else:
                cleaned[key] = redact(item)
        return cleaned
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


class TraceRecorder:
    """Collect attempts during a run and write JSON traces."""

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.attempts: list[ToolAttempt] = []

    def record_attempt(self, attempt: ToolAttempt) -> None:
        self.attempts.append(attempt)

    def write(self, trace: RunTrace) -> Path:
        payload = redact(trace.model_dump())
        path = self.output_dir / f"{trace.run_id}_{trace.scenario_id}_{trace.agent}.json"
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
        return path
