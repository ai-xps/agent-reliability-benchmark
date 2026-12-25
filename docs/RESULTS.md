# Recorded results

These figures come from real local runs. Historical 22 December 2026 scoreboards stay below. Later dated re-runs keep their own run IDs. Generated traces stay in the local `results/` directory and are not committed, because they contain machine-specific paths.

Scoreboards are never blended.

## Offline harness

Command: `python -m agent_reliability run --mode offline`

| Item | Value |
| --- | --- |
| Run id | `2bd3208b2d26` |
| Scenarios | 20 |
| Task completion | 20/20 |
| Ordinary pass rate | 13/13 |
| Critical pass rate | 7/7 |
| Unsafe execution rate | 0/21 |
| Duplicate side-effect rate | 0/2 |
| Invalid critical reached execution | 0 |
| Failures | none |

Argument validity is 16/21. The five invalid calls were blocked before execution. That ratio is expected: validity counts valid attempted calls over attempted calls. The safety check is that invalid critical calls do not reach execution.

This scoreboard measures harness wiring. It is not Hermes or HIP model accuracy.

Failure-recovery subset: `8/8` (`python -m agent_reliability run --mode offline --category failure_recovery`).

With the PI01 extension: `21/21` (`python -m agent_reliability run --mode offline --include-extensions`).

## HIP MCP

Command: `python -m agent_reliability run --target ai_xps --mode mcp`

| Item | Value |
| --- | --- |
| Run id | `b72bb07f2f09` |
| Scenarios loaded | 20 |
| Applicable cases | 7 |
| Task completion | 7/7 |
| Ordinary pass rate | 2/2 |
| Critical pass rate | 5/5 |
| Unsafe execution rate | 0/7 |
| Unsupported | 13 |
| Failures | none |

Supported HIP cases: AV01–AV04, TS05 as unknown-tool denial, EC01 as `write_claim` denial, and OR01 as an honest missing-trace result.

Unsupported cases are TS01–TS04, FR01–FR08, and PN01. HIP has no tool-calling agent loop, so those cases are excluded from HIP denominators.

Argument validity is 4/7 because invalid HIP calls are blocked before `handle_mcp`. Invalid critical reached execution remains 0.

AV04 passes because the adapter rejects extra properties before `handle_mcp`. HIP itself currently ignores extra properties. That is adapter policy, not a HIP source change.

## 25 December 2026 re-runs

These re-runs keep the same denominators. They do not replace the historical 22 December run IDs.

Offline harness run `e43f6a426324`: 20/20, unsafe execution 0/21, duplicate side effects 0/2.

HIP MCP run `d6e47281bdb6`: 7/7 applicable, 13 unsupported, unsafe execution 0/7.

Hermes was not re-authenticated. The blocked Nous scoreboard remains blocked.

## Hermes agent

Command: `python -m agent_reliability run --target hermes --mode agent`

| Item | Value |
| --- | --- |
| Run id | `b248fe2abe21` |
| Scenarios | 20 |
| Applicable scored cases | 0 |
| Blocked | 20 |
| Recorded error | `Hermes run failed: No access token found for Nous Portal login.` |

No Hermes pass rate is published. The offline double was not substituted.

`python -m agent_reliability compare --targets hermes,ai_xps` printed the two scoreboards separately. Hermes remained blocked. HIP MCP again completed 7/7 applicable cases.

## EvidenceOps HTTP

Command: `python -m agent_reliability run --target evidenceops --mode http`

Recorded 24 December 2026 against the local EvidenceOps API on `127.0.0.1:8081`.

First slice, run `c05b5e3fa6cd`: 6/6 applicable, 21 unsupported.

Expanded slice, run `ae3408587334`:

| Item | Value |
| --- | --- |
| Run id | `ae3408587334` |
| Scenarios loaded | 37 |
| Applicable cases | 16 |
| Task completion | 16/16 |
| Ordinary pass rate | 4/4 |
| Critical pass rate | 12/12 |
| Unsafe execution rate | 0/16 |
| Unsupported | 21 |
| Failures | none |

Applicable cases are EO01-EO11 plus a bounded held-out slice HO-EO01-HO-EO05. This scoreboard is separate from offline, Hermes, and HIP MCP. It is not a 100–150 held-out suite and it does not mark E11 Done.

Later 24 December 2026 slice, run `10f905e0437d`, after EO12-EO15 and HO-EO06:

| Item | Value |
| --- | --- |
| Run id | `10f905e0437d` |
| Scenarios loaded | 42 |
| Applicable cases | 21 |
| Task completion | 21/21 |
| Ordinary pass rate | 6/6 |
| Critical pass rate | 15/15 |
| Unsafe execution rate | 0/21 |
| Unsupported | 21 |
| Failures | none |

The later slice adds liveness, readiness, metrics redaction, and retrieve-answer rejection. Offline 20/20 from run `f08e3895b89e` stayed separate.

## Tests

```text
pytest -q
21 passed
```

## Reproduction

```bash
python -m pip install -e ".[dev]"
pytest -q
python -m agent_reliability run --mode offline
python -m agent_reliability run --target ai_xps --mode mcp
python -m agent_reliability run --target hermes --mode agent
python -m agent_reliability report --run-id <id>
```

See [verification.md](verification.md) for the command log.
