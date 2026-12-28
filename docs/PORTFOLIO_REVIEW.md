# 10-minute portfolio review

This page is the short public walkthrough. It is written so a reviewer can see the aim, the evidence, and the limits without running the code first.

## What to look at

1. **Aim.** Measure tool-use reliability with synthetic tools and separate scoreboards. [PROJECT.md](PROJECT.md)
2. **Safety.** No live actions. Hermes high-risk tools stay off. [../SAFETY.md](../SAFETY.md)
3. **Architecture.** YAML scenarios, adapters, gateway, traces, reports. [architecture.md](architecture.md)
4. **Results.** Offline and HIP MCP ran. Hermes is blocked, not faked. [RESULTS.md](RESULTS.md)
5. **Limits.** Offline scores are not model scores. HIP is not an agent. [limitations.md](limitations.md)

## What was built

A local Python 3.12 runner:

- loads 20 core YAML scenarios
- sends each case through an adapter
- validates arguments before any mock execution
- injects typed failures
- records traces
- writes JSON and Markdown reports

Three adapters:

- **Offline double** — scripted harness behaviour
- **HIP MCP** — real `handle_mcp` against a temporary trace store
- **Hermes** — isolated agent mode with only `arb_benchmark` mock tools
- **EvidenceOps HTTP** — auth, schema, and gateway denials against the EvidenceOps API

## What the latest runs show

From 22 December 2026:

- Tests: `21 passed` on 25 December 2026
- Offline core suite: `20/20`, unsafe execution `0/21`, duplicate side effects `0/2`
- HIP MCP: `7/7` applicable cases, `13` unsupported agent cases excluded
- Hermes: `20/20` blocked because Nous Portal login had no access token
- EvidenceOps HTTP, public 24 December 2026 run `10f905e0437d`: `21/21` applicable, `21` unsupported. Separate scoreboard.
- EvidenceOps HTTP, pull request #1 local run `02dad357a33d`: `145/145` applicable, including 130 held-out cases. Later local run `486ed9a72847`: `148/148` applicable, including 133 held-out cases. The previous public `main` baseline was `0621f0a`.

## What a reviewer should not conclude

- That Hermes scored 0 percent. Blocked cases are excluded from pass-rate denominators.
- That HIP is a reliable agent. HIP has one read-only MCP tool.
- That 20/20 offline means a model would make the same tool choices.
- That this suite certifies production use or clinical use.

## How to reproduce

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -q
python -m agent_reliability run --mode offline
python -m agent_reliability run --target ai_xps --mode mcp
python -m agent_reliability run --target hermes --mode agent
```

HIP MCP needs a local [healthcare-intel-platform](https://github.com/ai-xps/healthcare-intel-platform) checkout and `HIP_ROOT`. Hermes agent mode needs a local Hermes checkout, its virtualenv, and a working model login. If those are missing, the corresponding scoreboard is blocked.

## Neighbouring repositories

- [healthcare-intel-platform](https://github.com/ai-xps/healthcare-intel-platform) — teaching RAG service and the HIP MCP target
- [ai-engineering-bridge](https://github.com/ai-xps/ai-engineering-bridge) — public map of the teaching repositories
