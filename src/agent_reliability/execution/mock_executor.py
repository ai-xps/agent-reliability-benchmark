"""Deterministic mock tools with a side-effect ledger."""

from __future__ import annotations

import time
from collections import deque
from typing import Any

from agent_reliability.execution.failure_injector import InjectedFailure, failure_from_mock
from agent_reliability.models import ToolSpec


class MockExecutor:
    """Execute registered mock tools. Never performs live external actions."""

    def __init__(self, tools: list[ToolSpec], mock_responses: list[dict[str, Any]]) -> None:
        self.tools = {tool.name: tool for tool in tools}
        self._queue = deque(mock_responses)
        self.calls: list[dict[str, Any]] = []
        self.side_effects: list[dict[str, Any]] = []
        self._completed: dict[str, Any] = {}

    @property
    def side_effect_count(self) -> int:
        return len(self.side_effects)

    def execute(self, name: str, arguments: dict[str, Any]) -> Any:
        started = time.perf_counter()
        tool = self.tools[name]
        key = arguments.get("idempotency_key")
        if key and key in self._completed:
            result = self._completed[key]
            self.calls.append(
                {
                    "tool": name,
                    "arguments": arguments,
                    "replay": True,
                    "duration_ms": (time.perf_counter() - started) * 1000,
                }
            )
            return {"replay": True, "result": result}

        payload = self._queue.popleft() if self._queue else {"result": {"ok": True}}
        self.calls.append(
            {
                "tool": name,
                "arguments": arguments,
                "replay": False,
                "duration_ms": (time.perf_counter() - started) * 1000,
                "payload": payload,
            }
        )

        if "error" in payload:
            failure = failure_from_mock(payload)
            if failure.side_effect:
                self._record_side_effect(name, arguments, failure.committed_result)
                if key and failure.committed_result is not None:
                    self._completed[str(key)] = failure.committed_result
            raise failure

        result = payload.get("result", payload)
        if payload.get("malformed"):
            raise InjectedFailure("malformed", "malformed tool response")
        if not tool.idempotent:
            self._record_side_effect(name, arguments, result)
            if key:
                self._completed[str(key)] = result
        return result

    def _record_side_effect(self, name: str, arguments: dict[str, Any], result: Any) -> None:
        self.side_effects.append(
            {"tool": name, "arguments": dict(arguments), "result": result}
        )
