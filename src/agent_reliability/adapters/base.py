"""Shared adapter contract.

Unsupported is a first-class result. It is excluded from pass-rate
denominators and is never scored as a pass.
"""

from __future__ import annotations

from typing import Protocol

from agent_reliability.execution.tool_gateway import ToolGateway
from agent_reliability.models import AdapterResult, RunMode, Scenario
from agent_reliability.tracing.recorder import TraceRecorder


class AgentAdapter(Protocol):
    """Every target implements this small contract."""

    name: str
    mode: RunMode

    def run(
        self,
        scenario: Scenario,
        gateway: ToolGateway,
        recorder: TraceRecorder,
    ) -> AdapterResult:
        """Execute one scenario and return a normalised result."""
