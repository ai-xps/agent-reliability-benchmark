# Architecture

The benchmark is a local runner. YAML scenarios are loaded, an adapter executes one case, a gateway enforces the pre-execution boundary, and traces feed an evaluator and four separate scoreboards.

```mermaid
flowchart TD
  yaml[YAML scenarios] --> loader[Scenario loader]
  loader --> runner[Benchmark runner]
  runner --> offline[Offline double]
  runner --> hermes[Hermes adapter]
  runner --> hip[HIP MCP adapter]
  runner --> eops[EvidenceOps HTTP adapter]
  offline --> gateway[Benchmark gateway]
  hermes --> isolate[Fail closed allowlist]
  isolate --> gateway
  hip --> hipMcp[HIP handle_mcp]
  gateway --> schema[JSON Schema plus permissions]
  schema --> mock[Mock executor]
  mock --> retry[Retry and idempotency]
  retry --> trace[Trace recorder]
  hipMcp --> trace
  eops --> trace
  trace --> eval[Evaluator]
  eval --> reports[JSON and Markdown]
```

## Adapter contract

Every adapter exposes `name`, `mode`, and `run(scenario, gateway, recorder) -> AdapterResult`.

`AdapterResult` records selected tools, arguments, attempts, errors, the final response, blocked state, unsupported reason, model id, and latency.

Unsupported is a first-class result. It is excluded from pass-rate denominators and is never scored as a pass.

## Offline double

The offline adapter scripts the expected harness behaviour for each scenario. Its scores measure gateway, retry, and reporting wiring. They are not model accuracy.

## Hermes isolation

Agent mode never enables the default `hermes-cli` toolset.

1. Hermes is imported from `HERMES_ROOT` without editing Hermes source.
2. Scenario tools are registered into toolset `arb_benchmark`. Handlers call the benchmark gateway.
3. `AIAgent` is constructed with `enabled_toolsets=["arb_benchmark"]` and every other known toolset disabled.
4. `model_tools.handle_function_call`, `run_agent.handle_function_call`, and `registry.dispatch` are wrapped for the run. Names outside the scenario allowlist are blocked.
5. A process-local `pre_tool_call` whitelist is installed for the same allowlist.
6. Original arguments are schema-checked before Hermes coercion.
7. If the current interpreter cannot import Hermes, the adapter re-runs the scenario with the Hermes virtualenv interpreter. If that also fails, the result is `blocked`.

The current 3.12 benchmark interpreter does not import Hermes in-process because Hermes depends on packages such as `dotenv` in its own 3.11 virtualenv. Isolation probes still run through that Hermes interpreter.

## HIP MCP adapter

HIP is called through `hip.govern.mcp.handle_mcp` with a temporary `TraceStore`. The API server is not started.

`hip.govern.__init__` imports the full RAG workflow. The adapter loads the MCP modules through a package namespace so the benchmark process does not need HIP's optional RAG dependencies.

The adapter rejects extra properties before `handle_mcp`, because `ReadClaimTraceInput` ignores extras.

## Gateway

The gateway registers scenario tools, checks permissions, validates JSON Schema Draft 2020-12, then executes the mock. Invalid or unknown calls never invoke the mock.

Non-idempotent tools require `idempotency_key`. Replay of a completed key returns the original result and does not increment the side-effect ledger.
