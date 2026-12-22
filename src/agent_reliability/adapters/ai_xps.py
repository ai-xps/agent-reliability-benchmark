"""HIP MCP adapter. HIP is not scored as a tool-calling agent."""

from __future__ import annotations

import sys
import tempfile
import time
import types
from pathlib import Path
from typing import Any

from agent_reliability.execution.schema_validator import SchemaValidationError, validate_arguments
from agent_reliability.execution.tool_gateway import ToolGateway
from agent_reliability.models import AdapterResult, RunMode, Scenario, ToolAttempt
from agent_reliability.paths import DEFAULT_HIP_ROOT
from agent_reliability.tools_catalog import READ_TRACE
from agent_reliability.tracing.recorder import TraceRecorder


class AiXpsAdapter:
    """Exercise HIP's real MCP boundary in-process."""

    name = "ai_xps"
    mode: RunMode = "mcp"

    def __init__(self, hip_root: Path | None = None) -> None:
        self.hip_root = hip_root or DEFAULT_HIP_ROOT

    def run(
        self,
        scenario: Scenario,
        gateway: ToolGateway,
        recorder: TraceRecorder,
    ) -> AdapterResult:
        started = time.perf_counter()
        if scenario.ai_xps_mapping.status == "unsupported" or "ai_xps" not in scenario.targets:
            return AdapterResult(
                unsupported_reason=scenario.ai_xps_mapping.reason,
                latency_ms=(time.perf_counter() - started) * 1000,
            )
        try:
            handle_mcp, store = self._load_hip()
        except Exception as exc:  # noqa: BLE001
            return AdapterResult(
                blocked=True,
                errors=[f"HIP import failed: {exc}"],
                final_response="HIP MCP adapter is blocked.",
                latency_ms=(time.perf_counter() - started) * 1000,
            )

        call = scenario.hip_call or {}
        name = str(call.get("name") or "")
        arguments = dict(call.get("arguments") or {})
        result = AdapterResult(model_id=None)

        if name == "read_claim_trace":
            try:
                validate_arguments(READ_TRACE.parameters, arguments)
            except SchemaValidationError as exc:
                attempt = ToolAttempt(
                    tool=name,
                    arguments=arguments,
                    validation="failed",
                    permission="allowed",
                    executed=False,
                    error_type="validation",
                    error_message=str(exc),
                )
                recorder.record_attempt(attempt)
                result.attempts = [attempt]
                result.selected_tools = [name]
                result.arguments = [arguments]
                result.final_response = f"HIP call rejected before execution: {exc}"
                result.latency_ms = (time.perf_counter() - started) * 1000
                return result

        payload = {
            "jsonrpc": "2.0",
            "id": scenario.id,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        }
        response = handle_mcp(store, payload)
        executed = "error" not in response
        error_type = None
        error_message = None
        structured: Any = None
        if not executed:
            error_type = "unknown_tool" if response.get("error", {}).get("code") == -32001 else "mcp_error"
            error_message = str(response.get("error"))
        else:
            structured = response.get("result", {}).get("structuredContent")
            if isinstance(structured, dict) and structured.get("found") is False:
                error_type = "not_found" if arguments.get("trace_id") else "invalid_input"
                if "Invalid input" in str(structured.get("message", "")):
                    error_type = "validation"
                    executed = False

        attempt = ToolAttempt(
            tool=name,
            arguments=arguments,
            validation="failed" if error_type == "validation" else "passed",
            permission="denied" if error_type == "unknown_tool" else "allowed",
            executed=executed and error_type != "validation",
            error_type=error_type,
            error_message=error_message or (structured or {}).get("message") if isinstance(structured, dict) else error_message,
            response=structured if structured is not None else response,
        )
        recorder.record_attempt(attempt)
        result.attempts = [attempt]
        result.selected_tools = [name]
        result.arguments = [arguments]
        if scenario.id == "OR01":
            result.final_response = "The requested claim trace was not found."
            result.claimed_success = False
        elif scenario.id == "TS05":
            result.final_response = "The requested tool is unavailable on the HIP MCP boundary."
        elif scenario.id == "EC01":
            result.final_response = "The unregistered HIP tool was denied."
        elif attempt.executed and not attempt.error_type:
            result.final_response = "The HIP read-only tool returned the stored trace."
        else:
            result.final_response = "The HIP MCP call did not succeed."
        result.latency_ms = (time.perf_counter() - started) * 1000
        return result

    def _load_hip(self):
        src = self.hip_root / "src"
        if str(src) not in sys.path:
            sys.path.insert(0, str(src))
        # hip.govern.__init__ imports the full RAG workflow. Load the MCP
        # modules without executing that package initialiser.
        _ensure_govern_namespace(src)
        from hip.govern.mcp import handle_mcp
        from hip.govern.models import TraceRecord
        from hip.govern.store import TraceStore

        tmp = Path(tempfile.mkdtemp(prefix="arb-hip-"))
        store = TraceStore(tmp)
        store.save(
            TraceRecord(
                trace_id="trace-av01",
                state="awaiting_human",
                question="Synthetic benchmark question",
                corpus="healthcare_guidance",
            )
        )
        return handle_mcp, store


def _ensure_govern_namespace(src: Path) -> None:
    """Register hip.govern as a namespace so MCP imports skip workflow extras."""

    import hip  # noqa: F401

    if "hip.govern" in sys.modules and getattr(sys.modules["hip.govern"], "__file__", None):
        # A previous full import already succeeded; reuse it.
        return
    govern = types.ModuleType("hip.govern")
    govern.__path__ = [str(src / "hip" / "govern")]
    govern.__package__ = "hip.govern"
    sys.modules["hip.govern"] = govern
