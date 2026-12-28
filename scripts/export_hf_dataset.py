#!/usr/bin/env python3
"""Export sanitized bench/baselines/*.json files to a Hugging Face-ready JSONL dataset."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bench import report


def baseline_to_rows(data: dict[str, Any], *, baseline_name: str) -> list[dict[str, Any]]:
    """Flatten one benchmark baseline JSON object into dataset rows."""
    source = str(data.get("source") or ("mock" if data.get("mock") else "hardware"))
    device = str(data.get("device_profile") or "unknown")
    ts = str(data.get("timestamp_utc") or "")
    tier_a = data.get("tier_a") or {}
    modes = tier_a.get("modes") or {}
    rows: list[dict[str, Any]] = []
    for cap in tier_a.get("captures") or []:
        mode = str(cap.get("mode") or "")
        lat = cap.get("latency") or {}
        tel = modes.get(mode) or {}
        row: dict[str, Any] = {
            "baseline": baseline_name,
            "timestamp_utc": ts,
            "source": source,
            "device_profile": device,
            "mode": mode,
            "method": str(cap.get("method") or ""),
            "status": str(cap.get("status") or ""),
            "p50_ms": float(lat.get("p50_ms") or 0.0),
            "p95_ms": float(lat.get("p95_ms") or 0.0),
            "mean_ms": float(lat.get("mean_ms") or 0.0),
            "bytes_mean": float(cap.get("bytes_mean") or 0.0),
            "tokens_mean": float(cap.get("tokens_mean") or 0.0),
            "cpu_pct": tel.get("cpu_pct"),
            "mem_available_mib": tel.get("mem_available_mib"),
            "temp_c": tel.get("temp_c"),
        }
        rows.append(row)
    return rows


def export_dataset(baselines_dir: Path, out_path: Path) -> int:
    """Read all *.json baselines, enforce privacy checks, and write JSONL."""
    all_rows: list[dict[str, Any]] = []
    for fpath in sorted(baselines_dir.glob("*.json")):
        payload = json.loads(fpath.read_text(encoding="utf-8"))
        all_rows.extend(baseline_to_rows(payload, baseline_name=fpath.stem))
    lines = [json.dumps(report.sanitize_obj(r), sort_keys=True) for r in all_rows]
    text = "\n".join(lines) + ("\n" if lines else "")
    report.assert_no_privacy_leaks(text)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    return len(all_rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export sanitized baselines to JSONL for HF.")
    parser.add_argument("--baselines-dir", default="bench/baselines")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    count = export_dataset(Path(args.baselines_dir), Path(args.out))
    print(f"Exported {count} dataset rows to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
