"""Command-line interface."""

import argparse
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any, cast

from .engine import evaluate

Json = dict[str, Any]


def _load_object(path: str) -> Json:
    return cast(Json, json.loads(Path(path).read_text()))


def _load_list(path: str) -> list[Json]:
    return cast(list[Json], json.loads(Path(path).read_text()))


def run(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="vdc-qc")
    sub = parser.add_subparsers(dest="command", required=True)
    cmd = sub.add_parser("evaluate")
    for flag in ("model", "rules", "at", "output"):
        cmd.add_argument(f"--{flag}", required=True)
    cmd.add_argument("--waivers")
    cmd.add_argument("--remediations")
    args = parser.parse_args(argv)
    report = evaluate(
        _load_list(args.model),
        _load_object(args.rules),
        waivers=_load_list(args.waivers) if args.waivers else [],
        remediations=_load_list(args.remediations) if args.remediations else [],
        evaluated_at=args.at,
    )
    Path(args.output).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(report["gate"]["decision"])
    return 0


def main() -> None:
    raise SystemExit(run())
