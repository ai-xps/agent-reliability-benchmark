# Setup

Python 3.12 is required.

## Local install

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -q
```

GitHub CI clones the public [healthcare-intel-platform](https://github.com/ai-xps/healthcare-intel-platform) checkout and sets `HIP_ROOT`. Hermes isolation tests skip when no Hermes checkout is present. Offline mode remains the default scoreboard.

## Offline run

This is the default and needs no model, no Hermes checkout, and no HIP checkout.

```bash
python -m agent_reliability run --mode offline
```

## HIP MCP run

Clone the public teaching platform and point the adapter at it:

```bash
git clone https://github.com/ai-xps/healthcare-intel-platform.git
export HIP_ROOT="$PWD/healthcare-intel-platform"
python -m agent_reliability run --target ai_xps --mode mcp
```

The adapter imports HIP MCP modules in-process. It does not start the HIP API server. If import fails, HIP cases are recorded as blocked.

## Hermes agent run

Hermes is optional. Set the checkout and interpreter if they are not in the default locations:

```bash
export HERMES_ROOT=/path/to/hermes-agent
export HERMES_PYTHON=/path/to/hermes-agent/venv/bin/python
python -m agent_reliability run --target hermes --mode agent
```

Agent mode needs a working Hermes model login. This repository never reads or copies `~/.hermes/auth.json`. If import, credentials, or the model fail, every Hermes case is recorded as blocked.

## Reports

Each run writes `results/<run-id>/report.json` and `report.md`. Look up a previous run with:

```bash
python -m agent_reliability report --run-id <id>
```
