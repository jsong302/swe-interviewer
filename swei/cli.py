"""Commands: start (default), doctor, check."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def cmd_check(paths: list[str]) -> int:
    from .check import check
    from .problems import SHIPPED, Problem, ProblemError

    folders = [Path(p).resolve() for p in paths] or sorted(f.parent for f in SHIPPED.glob("*/problem.json"))
    bad = 0
    for f in folders:
        try:
            p = Problem(f)
            if p.id != f.resolve().name:
                raise ProblemError("The id does not match the folder name.")
            check(p)
            print(f"ok    {f.name}")
        except (ProblemError, OSError, ValueError, KeyError) as e:
            bad += 1
            print(f"FAIL  {f.name}: {e}")
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="swei")
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("check", help="prove that problems are sound")
    c.add_argument("paths", nargs="*")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        return cmd_check(a.paths)
    ap.print_help(sys.stderr)
    return 2
