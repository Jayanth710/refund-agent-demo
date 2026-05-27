"""Run offline demo-agent incident simulations."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from demo_agent.agent import run_refund_agent
from demo_agent.eval.canary_cases import CANARY_CASES
from demo_agent.traces import build_trace_for_message


def build_parser() -> argparse.ArgumentParser:
    """Build the simulation CLI parser."""

    parser = argparse.ArgumentParser(description="Run deterministic demo refund incidents.")
    parser.add_argument(
        "--trace-json",
        action="store_true",
        help="Print trace-like JSON lines instead of raw agent result JSON lines.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Print deterministic outputs for the demo canary cases."""

    args = build_parser().parse_args(argv)
    for case in CANARY_CASES:
        payload = build_trace_for_message(case) if args.trace_json else run_refund_agent(case)
        print(json.dumps(payload, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
