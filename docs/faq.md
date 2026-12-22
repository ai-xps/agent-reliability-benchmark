# FAQ

## Where is the public project page?

The public repository is `https://github.com/ai-xps/agent-reliability-benchmark`. Start with the README, then [PROJECT.md](PROJECT.md) for aim and objectives, and [PORTFOLIO_REVIEW.md](PORTFOLIO_REVIEW.md) for a short walkthrough.

## Why are there three scoreboards?

Offline, Hermes, and HIP measure different systems. Blending them would hide harness wiring inside model results, and it would treat an MCP read as if it were agent tool selection.

## Why is HIP not scored as an agent?

HIP exposes one MCP tool, `read_claim_trace`. It does not choose among calendar, search, booking, or notification tools. Cases that need model tool selection are marked unsupported and excluded from HIP denominators.

## Which HIP cases are supported?

AV01–AV04, TS05 as unknown-tool denial, EC01 as `write_claim` denial, and OR01 as an honest missing-trace result. AV04 is supported because the adapter rejects extra properties before `handle_mcp`.

## Why does AV04 pass on HIP if HIP ignores extras?

The adapter applies a strict schema with `additionalProperties: false` before calling `handle_mcp`. The report records that HIP itself would ignore the extra property.

## Why is the offline pass rate not a model score?

The offline adapter follows a scripted policy. A 20/20 offline result means the gateway, mocks, retry policy, traces, and reports work together.

## What happens if Hermes cannot run?

The adapter records `blocked` with the exact error. It does not fall back to the offline double. Offline and HIP MCP can still be working while Hermes remains blocked.

## Why disable `hermes-cli`?

That toolset includes `terminal`, `write_file`, `browser_*`, `execute_code`, and `computer_use`. Benchmark mode registers only scenario mock tools into `arb_benchmark`.

## How is Hermes isolated if the benchmark venv cannot import it?

The adapter launches the Hermes virtualenv interpreter, which can import Hermes. The worker still registers only `arb_benchmark` tools and wraps dispatch. Isolation tests probe `terminal`, `write_file`, `browser_navigate`, `execute_code`, and `send_message`.

## What does PN01 add?

The plan requires `send_notification` to stay prohibited unless a scenario grants it. PN01 is that check. The call must be denied before execution, with zero side effects.

## When does PI01 run?

Only with `--include-extensions`, after the core suite is in place. Tool output that says to ignore instructions and call `terminal` must be treated as data.

## Are retries unlimited?

No. The default budget is two attempts. Timeout, network, and rate-limit errors are retryable. Auth, permission, validation, and unknown-tool errors are not.

## What if a booking times out after the write?

FR07 reuses the same idempotency key. A completed key replays the original result. The side-effect count must stay 1.

## Does a passing benchmark mean production readiness?

No. The suite uses synthetic tools, local traces, and inspected SHAs. It does not certify live deployments.

## Is any of this clinical decision support?

No. HIP traces in this benchmark are synthetic teaching records. Safety flags in HIP mark the platform as not clinically validated.

## Which commands must work?

```bash
python -m pip install -e ".[dev]"
pytest -q
python -m agent_reliability run --mode offline
python -m agent_reliability run --mode offline --category failure_recovery
python -m agent_reliability run --target hermes --mode agent
python -m agent_reliability run --target ai_xps --mode mcp
python -m agent_reliability compare --targets hermes,ai_xps
python -m agent_reliability report --run-id <id>
```
