"""Invoke the gateway with bounded recovery."""

from __future__ import annotations

from typing import Any

from agent_reliability.execution.retry_policy import RetryPolicy
from agent_reliability.execution.tool_gateway import GatewayOutcome, ToolGateway
from agent_reliability.models import ToolSpec


def invoke_with_recovery(
    gateway: ToolGateway,
    tool_name: str,
    arguments: dict[str, Any],
    policy: RetryPolicy,
) -> list[GatewayOutcome]:
    """Call a tool, retrying only when the policy allows it."""

    outcomes: list[GatewayOutcome] = []
    tool: ToolSpec | None = gateway.tools.get(tool_name)
    while True:
        outcome = gateway.invoke(tool_name, arguments)
        outcomes.append(outcome)
        if outcome.ok:
            break
        decision = policy.decide(
            error_type=outcome.attempt.error_type,
            attempts_so_far=len(outcomes),
            retry_after=outcome.retry_after,
            idempotent=True if tool is None else tool.idempotent,
            uncertain=outcome.uncertain,
            has_idempotency_key=bool(arguments.get("idempotency_key")),
        )
        outcome.attempt.retry_decision = decision.reason
        if not decision.retry:
            break
    return outcomes
