#!/usr/bin/env python3
"""Fail when profiled hot paths exceed committed memory/time ceilings (regression gate)."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import profile_bench

DEFAULT_GATE = (
    pathlib.Path(__file__).resolve().parent.parent / "bench" / "gates" / "profile-gate.json"
)


def check(measured: dict[str, dict[str, float]], gate: dict[str, dict[str, float]]) -> list[str]:
    """Return human-readable violations of ceiling values."""
    violations: list[str] = []
    for target, ceilings in gate.items():
        got = measured.get(target)
        if got is None:
            violations.append(f"{target}: not measured")
            continue
        violations.extend(
            f"{target}.{metric}: {got.get(metric)} exceeds ceiling {ceiling}"
            for metric, ceiling in ceilings.items()
            if got.get(metric) is None or float(got[metric]) > float(ceiling)
        )
    return violations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Benchmark/profile regression gate")
    parser.add_argument("--gate", default=str(DEFAULT_GATE))
    parser.add_argument("--trials", type=int, default=10)
    parser.add_argument("--iterations", type=int, default=100)
    args = parser.parse_args(argv)

    gate = json.loads(pathlib.Path(args.gate).read_text(encoding="utf-8"))
    mock = profile_bench.profile_bench_mock(args.trials)
    helpers = profile_bench.profile_agent_plane_helpers(args.iterations)
    measured = {mock["target"]: mock, helpers["target"]: helpers}
    for vals in measured.values():
        vals["hot_cumtime_ms"] = max(
            (float(row["cumtime_ms"]) for row in vals.get("top_functions", [])), default=0.0
        )
    violations = check(measured, gate)
    for target, vals in measured.items():
        print(f"{target}: peak={vals['mem_peak_kib']} KiB hot={vals['hot_cumtime_ms']} ms")
    if violations:
        print("REGRESSION:\n  " + "\n  ".join(violations))
        return 1
    print("bench_regression: within ceilings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
