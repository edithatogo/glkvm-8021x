#!/usr/bin/env python3
"""cProfile + tracemalloc profiler for bench/ and agent-plane/ hot paths."""

from __future__ import annotations

import argparse
import cProfile
import importlib.util
import json
import pstats
import sys
import tempfile
import tracemalloc
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bench import run_bench


def _top_stats(profiler: cProfile.Profile, limit: int = 8) -> list[dict[str, Any]]:
    stats = pstats.Stats(profiler)
    stats.sort_stats("cumtime")
    rows: list[dict[str, Any]] = []
    # pstats.Stats exposes internal stats dict keyed by (filename, line, funcname).
    raw_stats: dict[Any, Any] = stats.stats  # type: ignore[attr-defined]
    ranked = sorted(raw_stats.items(), key=lambda kv: kv[1][3], reverse=True)
    for (fname, line, func), (cc, nc, tt, ct, _callers) in ranked[:limit]:
        rows.append(
            {
                "func": f"{Path(fname).name}:{line}:{func}",
                "calls": int(nc),
                "prim_calls": int(cc),
                "tottime_ms": round(float(tt) * 1000.0, 3),
                "cumtime_ms": round(float(ct) * 1000.0, 3),
            }
        )
    return rows


def profile_bench_mock(trials: int = 10) -> dict[str, Any]:
    """Profile a full deterministic bench/ run (Tier A+B) with cProfile + tracemalloc."""
    profiler = cProfile.Profile()
    tracemalloc.start()
    try:
        with tempfile.TemporaryDirectory() as td:
            profiler.enable()
            run_bench.main(
                [
                    "--tier",
                    "all",
                    "--device",
                    "mock",
                    "--mock",
                    "--trials",
                    str(trials),
                    "--out",
                    td,
                ]
            )
            profiler.disable()
        current_b, peak_b = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return {
        "target": "bench_tier_all_mock",
        "trials": trials,
        "mem_current_kib": round(current_b / 1024.0, 2),
        "mem_peak_kib": round(peak_b / 1024.0, 2),
        "top_functions": _top_stats(profiler),
    }


def profile_agent_plane_helpers(iterations: int = 200) -> dict[str, Any]:
    """Profile pure agent-kvmd.py frame-diff/dhash/path helpers with cProfile + tracemalloc."""
    mod_path = Path(__file__).resolve().parent.parent / "agent-plane" / "agent-kvmd.py"
    spec = importlib.util.spec_from_file_location("agent_kvmd_prof", mod_path)
    if not spec or not spec.loader:
        raise RuntimeError(f"failed to load {mod_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    luma_a = [10] * (160 * 90)
    luma_b = list(luma_a)
    for idx in range(0, 160 * 20, 3):
        luma_b[idx] = 220
    dhash_luma = [i % 256 for i in range(72)]

    profiler = cProfile.Profile()
    tracemalloc.start()
    try:
        profiler.enable()
        for _ in range(iterations):
            mod.compute_dhash_from_luma(dhash_luma)
            mod.compute_diff_and_rect_from_luma(luma_a, luma_b, 160, 90)
            mod.scale_coords(0.5, 0.25, 1920, 1080)
        profiler.disable()
        current_b, peak_b = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return {
        "target": "agent_plane_pure_helpers",
        "iterations": iterations,
        "mem_current_kib": round(current_b / 1024.0, 2),
        "mem_peak_kib": round(peak_b / 1024.0, 2),
        "top_functions": _top_stats(profiler),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Profile bench/ and agent-plane/ hot paths.")
    parser.add_argument("--trials", type=int, default=10)
    parser.add_argument("--iterations", type=int, default=200)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)

    result = {
        "schema_version": 1,
        "profiles": [
            profile_bench_mock(trials=args.trials),
            profile_agent_plane_helpers(iterations=args.iterations),
        ],
    }
    text = json.dumps(result, indent=2) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    if args.json:
        print(text, end="")
    else:
        for prof in result["profiles"]:
            print(
                f"{prof['target']}: peak={prof['mem_peak_kib']} KiB "
                f"top={prof['top_functions'][0]['func']} "
                f"({prof['top_functions'][0]['cumtime_ms']} ms)"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
