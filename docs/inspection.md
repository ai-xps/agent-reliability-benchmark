# Read-only inspection report

Checked: 22 December 2026.

This report records the repositories inspected before implementation. Hermes and HIP source trees were not modified.

## Workspace

| Item | Value |
| --- | --- |
| Path | `/Users/ante/Developer/AI-Engineering/06-PROJECTS/07-agent-reliability-benchmark` |
| Git | Not a Git repository at inspection start |
| Contents | Empty except `.kombai/` |

## Hermes Agent

| Item | Value |
| --- | --- |
| Path | `/Users/ante/.hermes/hermes-agent` |
| Remote | `https://github.com/NousResearch/hermes-agent.git` |
| Branch | `main` |
| HEAD | `0e87c0a41b6d468c541a0932c6465e0f8b209c23` |
| Working tree | Dirty only for untracked `.install_method` |
| Configured model | `stepfun/step-3.7-flash:free` via Nous |
| Default toolset | `hermes-cli` |

`hermes-cli` includes high-risk tools such as `terminal`, `write_file`, `browser_*`, `execute_code`, and `computer_use`. Benchmark agent mode must never enable that default toolset.

### Execution path

1. `run_agent.AIAgent.run_conversation`
2. `model_tools.handle_function_call`
3. `coerce_tool_args` (type coercion, not strict JSON Schema rejection)
4. `tools.registry.registry.dispatch`

Unknown tools return a JSON error from `dispatch` after the call has already been attempted. `pre_tool_call` can block before dispatch through `hermes_cli.plugins.get_pre_tool_call_block_message`.

### Integration seam

- Register scenario tools into toolset `arb_benchmark`.
- Construct `AIAgent` with `enabled_toolsets=["arb_benchmark"]`.
- Wrap `handle_function_call` and `registry.dispatch` so any non-allowlisted name is blocked before the original function runs.
- Do not read or copy `~/.hermes/auth.json`.

## AI-XPS / Healthcare Intelligence Platform

| Item | Value |
| --- | --- |
| Path | `/Users/ante/Documents/Projects/Learning/healthcare_intel_platform` |
| Remote | `https://github.com/ai-xps/healthcare-intel-platform.git` |
| Branch | `govern-bounded-workflow` |
| HEAD | `71d8cbc1fb946c3d2debe3e53101165af0b62093` |
| Working tree | Clean, tracking origin |
| Role | RAG teaching service, not a tool-calling agent |

README states: not a production agent. The only tool surface is MCP `read_claim_trace`.

### Execution path

1. `hip.govern.mcp.handle_mcp`
2. Deny any tool name other than `read_claim_trace` with JSON-RPC `-32001`
3. `call_read_claim_trace` validates `ReadClaimTraceInput`
4. Append a tool log line

`ReadClaimTraceInput` does not set `extra='forbid'`, so extra properties are ignored rather than rejected.

### What can be tested

| Mode | Offline without a model | Requires model |
| --- | --- | --- |
| Benchmark harness | Yes | No |
| HIP MCP boundary | Yes, in-process `handle_mcp` | No |
| HIP as an agent | Unsupported | N/A |
| Hermes isolated tool dispatch | Yes | No |
| Hermes model-backed selection | No | Yes, if credentials and runtime work |

## Commands used

```text
python3 --version
git -C /Users/ante/.hermes/hermes-agent status --porcelain=v1 -b
git -C /Users/ante/Documents/Projects/Learning/healthcare_intel_platform status --porcelain=v1 -b
```

Python on PATH was 3.10.11. The benchmark itself targets Python 3.12, matching HIP.
