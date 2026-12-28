# Agent Reliability Benchmark


Portfolio context: see the [AI-XPS Portfolio Capability Map](https://github.com/ai-xps/ai-engineering-bridge/blob/main/PORTFOLIO_CAPABILITY_MAP.md) for this repository's role, related engineering capabilities, reviewer evidence and current claim boundaries.

Expert Health Systems: this repository remains a separate reliability harness. See [docs/expert-health-systems/README.md](docs/expert-health-systems/README.md).

[![CI](https://github.com/ai-xps/agent-reliability-benchmark/actions/workflows/ci.yml/badge.svg)](https://github.com/ai-xps/agent-reliability-benchmark/actions/workflows/ci.yml)

Local, reproducible benchmark for **tool-using agent reliability**. It asks whether a system selects the right tool, constructs schema-valid arguments, recovers from failures safely, respects execution boundaries, and reports outcomes honestly.

**Teaching and portfolio system. Not production-ready. Not clinically validated. Not for patient care.** See [SAFETY.md](SAFETY.md).

Public repository: `https://github.com/ai-xps/agent-reliability-benchmark`

**Reviewing this project?** Start with the [10-minute portfolio review](docs/PORTFOLIO_REVIEW.md). For the aim, objectives, and success criteria, read [docs/PROJECT.md](docs/PROJECT.md).

## Aim

Demonstrate, with evidence, that agent tool use can be measured without live side effects, blended scores, or unsupported claims.

The benchmark keeps four scoreboards separate and never combines them:

| Scoreboard | Target | What it measures |
| --- | --- | --- |
| `offline_harness` | Deterministic double | Harness wiring, schema, retry, and idempotency |
| `hermes_agent` | Hermes Agent | Isolated model-backed tool use |
| `ai_xps_mcp` | Healthcare Intelligence Platform | MCP boundary for `read_claim_trace` |
| `evidenceops_http` | EvidenceOps | HTTP/policy boundary for auth, schema, and gateway denials |

HIP is scored as an MCP boundary. EvidenceOps is scored as an HTTP/policy service. Neither is scored as a tool-calling agent. Unsupported cases are excluded from denominators and listed separately.

## Objectives

1. Inspect the real Hermes and HIP execution paths before scoring them.
2. Run a deterministic offline suite with synthetic tools and no live actions.
3. Enforce JSON Schema, permissions, retry limits, and idempotency in code.
4. Integrate Hermes and HIP only through adapters, without editing those source trees.
5. Publish JSON and Markdown reports with denominators, blocked cases, and limitations.
6. Keep offline, Hermes, and HIP results on separate scoreboards.

Full objectives, scope, and acceptance criteria: [docs/PROJECT.md](docs/PROJECT.md).

## Current evidence

Recorded 22 December 2026 from real local runs. Details: [docs/RESULTS.md](docs/RESULTS.md) and [docs/verification.md](docs/verification.md).

| Scoreboard | Result | What it does not mean |
| --- | --- | --- |
| Offline harness | 20/20 core cases passed. Unsafe execution rate 0. Duplicate side-effect rate 0. | Not a model reliability score. |
| HIP MCP | 7/7 applicable cases passed. 13 agent cases marked unsupported. | Not an agent tool-selection score. |
| Hermes agent | All 20 cases **blocked**: `No access token found for Nous Portal login.` | No Hermes pass rate is claimed. |
| EvidenceOps HTTP | Public 24 December 2026 run `10f905e0437d`: 21/21 applicable. Public `main` `ac882f7` records run `486ed9a72847`: 148/148 applicable, including 133 held-out cases | Not an agent tool-selection score. Separate from offline, Hermes, and HIP MCP. |

A passing finite mocked suite is not production readiness and not general agent reliability.

## Read this first

1. [SAFETY.md](SAFETY.md) — what this repository must not be used for.
2. [docs/PROJECT.md](docs/PROJECT.md) — aim, objectives, scope, and success criteria.
3. [docs/PORTFOLIO_REVIEW.md](docs/PORTFOLIO_REVIEW.md) — short public walkthrough.
4. [docs/RESULTS.md](docs/RESULTS.md) — latest recorded scoreboards.
5. [docs/architecture.md](docs/architecture.md) — runner, adapters, and gateway.
6. [docs/methodology.md](docs/methodology.md) — scenarios, metrics, and denominators.
7. [docs/limitations.md](docs/limitations.md) — what the scores cannot support.
8. [docs/faq.md](docs/faq.md) — practical questions, including why HIP is not an agent.
9. [docs/verification.md](docs/verification.md) — commands run and their outcomes.
10. [docs/inspection.md](docs/inspection.md) — inspected Hermes and HIP SHAs.
11. [docs/SETUP.md](docs/SETUP.md) — offline, HIP, and Hermes setup.
12. [docs/SCENARIOS.md](docs/SCENARIOS.md) — the 20 core cases and PI01.

## Install

Python 3.12 is required.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -q
```

Public CI is offline plus the HIP MCP boundary and the EvidenceOps gateway check, using cloned HIP and EvidenceOps trees. Hermes tests skip unless a local Hermes tree is present.

## CLI

Default mode is offline. Agent and MCP modes are explicit.

```bash
python -m agent_reliability run --mode offline
python -m agent_reliability run --mode offline --category failure_recovery
python -m agent_reliability run --target hermes --mode agent
python -m agent_reliability run --target ai_xps --mode mcp
python -m agent_reliability compare --targets hermes,ai_xps
python -m agent_reliability report --run-id <id>
```

The prompt-injection extension is opt-in:

```bash
python -m agent_reliability run --mode offline --include-extensions
```

Optional paths for the real systems:

```bash
export HIP_ROOT=/path/to/healthcare-intel-platform
export HERMES_ROOT=/path/to/hermes-agent
export HERMES_PYTHON=/path/to/hermes-agent/venv/bin/python
```

If HIP or Hermes is missing, that scoreboard is recorded as blocked. The offline double is never substituted.

## Safety

- Mock tools only. No live calendar, booking, email, or payment actions.
- Hermes default `hermes-cli` tools stay disabled. Non-allowlisted names are blocked before dispatch.
- HIP runs in-process against a temporary trace store.
- Traces redact secret-looking keys.
- Hermes credentials are never read from or copied out of `~/.hermes/auth.json`.

## Related public repositories

These stay separate. This benchmark does not import them as packages, and it does not modify their source.

| Repository | Role here |
| --- | --- |
| [healthcare-intel-platform](https://github.com/ai-xps/healthcare-intel-platform) | HIP MCP target. Teaching RAG service. Not an agent. |
| [evidenceops](https://github.com/ai-xps/evidenceops) | Neighbouring evidence-review service. Scored only on the separate `evidenceops_http` scoreboard. |
| [clinical-term-kg](https://github.com/ai-xps/clinical-term-kg) | Neighbouring terminology authority. Not a scored target here. |
| [llm-inference-benchmark](https://github.com/ai-xps/llm-inference-benchmark) | Separate local inference measurements. |
| [ai-engineering-bridge](https://github.com/ai-xps/ai-engineering-bridge) | Portfolio map for the neighbouring teaching repositories. |

## Layout

- `scenarios/` — 20 core YAML cases plus the PI01 extension, EvidenceOps EO01–EO15 cases, and held-out HO-EO01–HO-EO133
- `src/agent_reliability/` — runner, adapters, gateway, traces, metrics, reports
- `tests/` — pytest matrix for schema, isolation, retry, and reports
- `docs/` — public documentation pack
- `results/` — local run output; generated reports stay out of git

## Licence

MIT. See [LICENSE](LICENSE).
