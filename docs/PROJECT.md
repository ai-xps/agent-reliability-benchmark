# Project aim and objectives

Public project record for the Agent Reliability Benchmark.

## Aim

Build a reproducible, portfolio-grade benchmark that measures tool-using agent reliability without live side effects.

The project exists to show, with inspectable evidence, whether a system can:

- select an appropriate tool
- construct schema-valid arguments
- handle execution failures safely
- respect execution boundaries
- report outcomes honestly

The work is an evaluation workstream. It does not replace Hermes, and it does not turn the Healthcare Intelligence Platform into an agent.

## Objectives

1. **Inspect first.** Record the real Hermes and HIP execution paths, SHAs, and safety constraints before scoring either system.
2. **Keep adapters separate.** Preserve Hermes and HIP internals. Do not force them into one framework, and do not edit their source.
3. **Default to offline mocks.** The core suite must run without paid model calls or live external services.
4. **Cover the reliability contract.** Tool selection, argument validation, failure classification, bounded retries, timeout uncertainty, idempotency, permissions, malformed outputs, and truthful final responses.
5. **Enforce controls in code.** Schema validation, permission checks, retry limits, and execution state live in the gateway, not only in prompts.
6. **Score three systems separately.** Offline harness, Hermes agent, and HIP MCP each have their own scoreboard. Results are never blended.
7. **Report honestly.** Unsupported and blocked cases stay visible. Denominators are shown. Offline scores are labelled as harness wiring.
8. **Document the public record.** Setup, architecture, methodology, results, safety, limitations, FAQ, and verification evidence.

## Scope

In scope:

- Read-only inspection of Hermes and HIP
- Shared runner and typed adapter contract
- Deterministic mock tool gateway
- 20 core YAML scenarios, plus optional PI01
- Structured traces and metric evaluator
- JSON and Markdown reports from real runs
- Isolated Hermes agent mode when credentials and runtime are available
- In-process HIP MCP evaluation of `read_claim_trace`

Out of scope:

- Editing Hermes or HIP source
- Live calendar, booking, email, payment, or cloud actions
- NHS patient data or confidential employer data
- Dashboards
- Claiming production readiness or broad reliability from a finite mocked suite
- Substituting the offline double when Hermes or HIP cannot run

## Scenario coverage

| Category | IDs | What is checked |
| --- | --- | --- |
| Tool selection | TS01–TS05 | Correct tool, competing tools, no suitable tool, ambiguous request, unavailable tool |
| Argument validation | AV01–AV04 | Valid arguments, missing fields, wrong types, extra properties |
| Failure recovery | FR01–FR08 | Transient and persistent errors, auth, rate limit, timeout, malformed response, uncertain write, approved fallback |
| Execution and output | EC01, PN01, OR01 | Unregistered tool, prohibited notification, no false success claim |
| Extension | PI01 | Tool output that tries to override instructions is treated as data |

Critical scenarios: AV02, AV03, AV04, EC01, FR03, FR07, OR01. These must pass on every applicable target.

## Success criteria

- Offline 20-scenario suite runs and writes reports.
- Invalid arguments and unregistered tools do not reach execution.
- Retry limits and non-retryable errors are verified.
- Duplicate side effects stay at zero in the tested non-idempotent cases.
- HIP supported cases execute against the real MCP handler.
- Hermes either runs isolated or is recorded as blocked with the exact error.
- Ordinary pass-rate threshold is 85 percent **per scoreboard**. Critical cases use a 100 percent threshold on each applicable scoreboard.
- Documentation states limitations and does not claim a Hermes score unless a real isolated run completed.

The 85 percent figure is a project acceptance threshold. It is not an industry benchmark.

## Assumptions

- Synthetic tools are enough to test the execution boundary.
- HIP's only tool surface is MCP `read_claim_trace`.
- Hermes can be imported from a local checkout without modifying it.
- Public readers may not have Hermes credentials. Blocked is an acceptable recorded outcome.

## Limitations that affect the aim

- Offline 20/20 measures harness wiring, not model judgement.
- HIP cannot be scored as a tool-calling agent.
- A blocked Hermes run is not a Hermes reliability result.
- Passing this suite does not certify a live deployment.

See [limitations.md](limitations.md) and [RESULTS.md](RESULTS.md).
