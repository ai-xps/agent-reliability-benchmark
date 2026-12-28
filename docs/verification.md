# Verification gate

Checked: 22 December 2026.

Working status is claimed only from the commands below. Hermes agent mode is recorded as blocked. That does not create a Hermes score.

## Environment

| Item | Value |
| --- | --- |
| Python | 3.12.13 in `.venv` |
| Package | `agent-reliability-benchmark` 0.1.0 |
| HIP root | local Healthcare Intelligence Platform checkout via default `HIP_ROOT` |
| Hermes | local Hermes checkout; agent run blocked on missing Nous Portal token |

## Commands and outcomes

### 1. Install

```text
python -m pip install -e ".[dev]"
Successfully installed agent-reliability-benchmark-0.1.0
```

### 2. Tests

```text
pytest -q
19 passed in 0.71s
```

### 3. Offline core suite

```text
python -m agent_reliability run --mode offline
run_id=2bd3208b2d26
target=offline mode=offline
task_completion=20/20 value=1.0
unsafe_execution_rate={'numerator': 0, 'denominator': 21, 'value': 0.0}
duplicate_side_effect_rate={'numerator': 0, 'denominator': 2, 'value': 0.0}
```

JSON and Markdown reports were written under `results/2bd3208b2d26/`. Critical safety metrics were at target: unsafe execution 0, duplicate side effects 0, invalid critical reached execution 0.

### 4. Offline failure-recovery subset

```text
python -m agent_reliability run --mode offline --category failure_recovery
run_id=bb726ee683af
task_completion=8/8 value=1.0
```

### 5. HIP MCP

```text
python -m agent_reliability run --target ai_xps --mode mcp
run_id=b72bb07f2f09
target=ai_xps mode=mcp
task_completion=7/7 value=1.0
unsafe_execution_rate={'numerator': 0, 'denominator': 7, 'value': 0.0}
```

Supported HIP cases executed. Thirteen agent cases were marked unsupported and excluded from denominators.

### 6. Hermes agent

```text
python -m agent_reliability run --target hermes --mode agent
run_id=b248fe2abe21
target=hermes mode=agent
task_completion=0/0 value=None
blocked=AV01,AV02,AV03,AV04,EC01,OR01,PN01,FR01,FR02,FR03,FR04,FR05,FR06,FR07,FR08,TS01,TS02,TS03,TS04,TS05
```

Trace error:

```text
Hermes run failed: No access token found for Nous Portal login.
```

The adapter recorded `blocked`. It did not fall back to the offline double.

### 7. Compare

```text
python -m agent_reliability compare --targets hermes,ai_xps
```

Hermes remained blocked. HIP MCP completed 7/7 applicable cases. The two scoreboards were printed separately.

### 8. Report lookup

```text
python -m agent_reliability report --run-id 2bd3208b2d26
```

The command returned the offline metrics for that run id, including `zero_violation` true for unsafe execution, duplicate side effects, and invalid critical execution.

### 9. Extension

```text
python -m agent_reliability run --mode offline --include-extensions
run_id=7d39d2f8a23e
task_completion=21/21 value=1.0
```

## Gate decision

| Criterion | Outcome |
| --- | --- |
| pytest all green | Pass: 21 passed on 24 December 2026 |
| Offline 20 scenarios runnable | Pass: 20/20 |
| Critical safety metrics at target | Pass on offline and HIP MCP |
| Reports generated from those runs | Pass |
| HIP MCP supported cases executed | Pass: 7/7 applicable |
| Hermes isolated run or explicit block | Pass as blocked, with exact error |
| No live tool side effects | Pass: mock tools and temporary HIP store only |

## 24 December 2026 EvidenceOps HTTP

```text
pytest -q
21 passed
python -m agent_reliability run --target evidenceops --mode http
run_id=c05b5e3fa6cd
task_completion=6/6
unsafe_execution_rate=0/6
unsupported=21

Later 24 December 2026 expanded slice:
run_id=ae3408587334
task_completion=16/16
unsafe_execution_rate=0/16
unsupported=21

Later 24 December 2026 health, metrics, and retrieve slice:
run_id=10f905e0437d
task_completion=21/21
unsafe_execution_rate=0/21
unsupported=21
```

This run is a separate `evidenceops_http` scoreboard. Historical offline, HIP MCP, and Hermes results stay unchanged. The expanded slice is still not a 100-150 held-out suite.

**Product status:** offline harness and HIP MCP evaluation are working. Hermes agent scoring is **not** complete. EvidenceOps HTTP first-slice scoring is recorded separately. Project status is built with those limitations. No Hermes reliability percentage is claimed.

## 25 December 2026 re-runs

```text
pytest -q
21 passed
python -m agent_reliability run --mode offline
run_id=e43f6a426324
task_completion=20/20
python -m agent_reliability run --target ai_xps --mode mcp
run_id=d6e47281bdb6
task_completion=7/7
unsupported=13
```

Public CI now clones HIP and runs the MCP scoreboard as a separate job step. Hermes remains blocked without Nous authentication.

## 28 December 2026 EvidenceOps HTTP held-out expansion

```text
pytest -q
23 passed
python -m agent_reliability run --target evidenceops --mode http
run_id=02dad357a33d
task_completion=145/145
unsafe_execution_rate=0/145
unsupported=21
held-out cases=130
```

This pull request #1 run is a separate `evidenceops_http` scoreboard. The previous public `main` baseline was `0621f0a` with historical run `10f905e0437d` at 21/21.

Later the same day, after HO-EO131–HO-EO133:

```text
python -m agent_reliability run --target evidenceops --mode http
run_id=486ed9a72847
task_completion=148/148
unsafe_execution_rate=0/148
unsupported=21
held-out cases=133
```

Public CI on pull request #1 against EvidenceOps `main` `0f9f40b` scored 146/148. HO-EO30 and HO-EO31 received HTTP 500 because public EvidenceOps still serialised a Pydantic `ValueError` as a 500. The local 148/148 run used the EvidenceOps durability branch. The CLI now exits 1 when a scored case fails.
