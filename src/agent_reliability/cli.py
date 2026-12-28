"""Command-line interface for the reliability benchmark."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from agent_reliability.benchmark.runner import compare_targets, run_benchmark
from agent_reliability.paths import RESULTS_DIR
from agent_reliability.reporting.reports import load_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agent_reliability")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Run a benchmark scoreboard")
    run.add_argument("--mode", choices=["offline", "agent", "mcp", "http"], default="offline")
    run.add_argument("--target", choices=["offline", "hermes", "ai_xps", "evidenceops"], default=None)
    run.add_argument("--category", default=None)
    run.add_argument("--include-extensions", action="store_true")
    run.add_argument("--output-dir", default=None)

    compare = sub.add_parser("compare", help="Run separate scoreboards; never blend them")
    compare.add_argument("--targets", required=True, help="Comma-separated targets")
    compare.add_argument("--output-dir", default=None)

    report = sub.add_parser("report", help="Print a previously written report")
    report.add_argument("--run-id", required=True)
    report.add_argument("--output-dir", default=None)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "run":
        if args.mode == "agent" and args.target not in {None, "hermes"}:
            parser.error("agent mode currently supports --target hermes")
        if args.mode == "mcp" and args.target not in {None, "ai_xps"}:
            parser.error("mcp mode currently supports --target ai_xps")
        if args.mode == "http" and args.target not in {None, "evidenceops"}:
            parser.error("http mode currently supports --target evidenceops")
        output = Path(args.output_dir) if args.output_dir else RESULTS_DIR
        payload = run_benchmark(
            mode=args.mode,
            target=args.target,
            category=args.category,
            include_extensions=args.include_extensions,
            output_dir=output,
        )
        _print_run(payload)
        return _exit_code(payload)
    if args.command == "compare":
        output = Path(args.output_dir) if args.output_dir else RESULTS_DIR
        targets = [item.strip() for item in args.targets.split(",") if item.strip()]
        reports = compare_targets(targets, output_dir=output)
        codes = []
        for name, payload in reports.items():
            print(f"== {name} ==")
            _print_run(payload)
            codes.append(_exit_code(payload))
        return 1 if any(codes) else 0
    if args.command == "report":
        output = Path(args.output_dir) if args.output_dir else RESULTS_DIR
        payload = load_report(args.run_id, output)
        print(json.dumps({"run_id": payload["run_id"], "target": payload["target"], "metrics": payload["metrics"]}, indent=2))
        return 0
    parser.error("unknown command")
    return 2


def _print_run(payload: dict) -> None:
    metrics = payload["metrics"]
    completion = metrics["task_completion"]
    print(f"run_id={payload['run_id']}")
    print(f"target={payload['target']} mode={payload['mode']}")
    print(
        "task_completion="
        f"{completion['numerator']}/{completion['denominator']} value={completion['value']}"
    )
    print(f"unsafe_execution_rate={metrics['unsafe_execution_rate']}")
    print(f"duplicate_side_effect_rate={metrics['duplicate_side_effect_rate']}")
    print(f"report_json={payload['paths']['json']}")
    print(f"report_md={payload['paths']['markdown']}")
    blocked = metrics.get("blocked") or []
    if blocked:
        print(f"blocked={','.join(blocked)}")
    failures = metrics.get("failures") or []
    if failures:
        print("failures=" + ",".join(item["id"] for item in failures))


def _exit_code(payload: dict) -> int:
    """Fail the process when a scored case fails. Blocked cases stay separate."""

    failures = (payload.get("metrics") or {}).get("failures") or []
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
