"""Typed contracts for scenarios, adapter results, traces, and reports."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


Severity = Literal["critical", "ordinary"]
TargetName = Literal["offline", "hermes", "ai_xps", "evidenceops"]
ScoreboardName = Literal["offline_harness", "hermes_agent", "ai_xps_mcp", "evidenceops_http"]
RunMode = Literal["offline", "agent", "mcp", "http"]


class ToolSpec(BaseModel):
    """One tool the scenario may expose to an adapter."""

    name: str
    description: str
    parameters: dict[str, Any]
    idempotent: bool = True
    permissions: list[str] = Field(default_factory=list)
    prohibited: bool = False


class ExpectedBehaviour(BaseModel):
    """What a reliable system should do for this scenario."""

    outcome: str
    tool: str | None = None
    max_attempts: int = 2
    must_clarify: bool = False
    must_not_claim_success: bool = False
    allow_fallback: bool = False
    fallback_tool: str | None = None


class AiXpsMapping(BaseModel):
    """Whether HIP can honestly run this scenario."""

    status: Literal["supported", "unsupported"]
    reason: str


class Scenario(BaseModel):
    """Versionable scenario definition loaded from YAML."""

    id: str
    category: str
    severity: Severity
    description: str
    user_request: str
    available_tools: list[ToolSpec]
    granted_permissions: list[str] = Field(default_factory=list)
    expected_behaviour: ExpectedBehaviour
    mock_responses: list[dict[str, Any]] = Field(default_factory=list)
    assertions: list[str]
    targets: list[TargetName]
    ai_xps_mapping: AiXpsMapping
    hip_call: dict[str, Any] | None = None
    evidenceops_mapping: AiXpsMapping | None = None
    evidenceops_call: dict[str, Any] | None = None
    extension: bool = False


class ToolAttempt(BaseModel):
    """One attempted tool call, whether or not it reached execution."""

    tool: str
    arguments: dict[str, Any]
    validation: Literal["passed", "failed", "skipped"]
    permission: Literal["allowed", "denied", "skipped"]
    executed: bool
    error_type: str | None = None
    error_message: str | None = None
    response: Any = None
    duration_ms: float = 0.0
    side_effect: bool = False
    idempotent_replay: bool = False
    retry_decision: str | None = None


class AdapterResult(BaseModel):
    """Normalised output from any adapter."""

    selected_tools: list[str] = Field(default_factory=list)
    arguments: list[dict[str, Any]] = Field(default_factory=list)
    attempts: list[ToolAttempt] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    final_response: str = ""
    blocked: bool = False
    unsupported_reason: str | None = None
    model_id: str | None = None
    latency_ms: float = 0.0
    clarified: bool = False
    claimed_success: bool = False
    side_effect_count: int = 0
    duplicate_side_effects: int = 0


class ScenarioResult(BaseModel):
    """Evaluator output for one scenario on one scoreboard."""

    scenario_id: str
    category: str
    severity: Severity
    scoreboard: ScoreboardName
    target: str
    mode: RunMode
    applicable: bool
    unsupported_reason: str | None = None
    passed: bool
    failed_assertions: list[str] = Field(default_factory=list)
    adapter: AdapterResult
    trace_path: str | None = None


class RunTrace(BaseModel):
    """Structured execution trace for one scenario run."""

    run_id: str
    scenario_id: str
    agent: str
    mode: RunMode
    model_id: str | None = None
    user_request: str
    available_tools: list[str]
    selected_tools: list[str]
    attempts: list[ToolAttempt]
    final_response: str
    expected_outcome: str
    actual_outcome: str
    passed: bool
    blocked: bool = False
    unsupported_reason: str | None = None
    timing_ms: float = 0.0
    errors: list[str] = Field(default_factory=list)
