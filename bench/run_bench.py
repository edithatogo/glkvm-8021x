#!/usr/bin/env python3
"""CLI entrypoint for the Tier A + Tier B IP-KVM efficiency benchmark suite."""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bench import fault_chaos, layers, metrics, otel, report, scenes, sota_eval, tier_a, tier_b


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="run_bench",
        description="Compare non-agentic vs agentic IP-KVM setups (Tier A/B + beyond-frontier).",
    )
    parser.add_argument(
        "--tier",
        choices=["a", "b", "all", "fault-matrix", "soak", "chaos", "layered", "sota"],
        default="a",
    )
    parser.add_argument(
        "--replay",
        default="",
        help="Optional failure-bundle JSON path for offline replay determinism evaluation",
    )
    parser.add_argument(
        "--overlay",
        choices=list(layers.OVERLAY_BACKENDS),
        default="lan",
        help="Overlay backend label recorded in L2_transport_overlay",
    )
    parser.add_argument("--device", required=True, help="Target ipkvm device id (e.g. nas)")
    parser.add_argument("--ssh-alias", default="", help="SSH alias for KVM telemetry/agent-kvm")
    parser.add_argument("--device-profile", default="GL-RM1V2 / RV1126BP")
    parser.add_argument("--firmware-version", default="")
    parser.add_argument("--codec", default="mjpeg")
    parser.add_argument("--resolution", default="")
    parser.add_argument("--network-mode", default="ethernet")
    parser.add_argument("--trials", type=int, default=20)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--mock", action="store_true", help="Run deterministic mock mode")
    parser.add_argument(
        "--allow-hid",
        action="store_true",
        help="Explicit opt-in to send live HID events during Tier B",
    )
    parser.add_argument(
        "--allow-chaos",
        action="store_true",
        help="Explicit opt-in for destructive chaos/MTTR fault injection",
    )
    parser.add_argument(
        "--wake-input",
        action="store_true",
        help="Explicit opt-in harmless ShiftLeft tap to wake a host screensaver before Tier A",
    )
    parser.add_argument(
        "--telemetry",
        choices=["off", "syslog", "otlp"],
        default="off",
        help="Optional telemetry emitter (default: off, zero overhead)",
    )
    parser.add_argument("--skip-browser", action="store_true", default=True)
    parser.add_argument(
        "--out", default="", help="Output directory (defaults to bench/results/<ts>)"
    )
    parser.add_argument(
        "--export-baseline",
        default="",
        help="Write sanitized summary to bench/baselines/<name>.{json,md}",
    )
    args = parser.parse_args(argv)

    ts = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    repo_root = Path(__file__).resolve().parent.parent
    out_dir = Path(args.out) if args.out else repo_root / "bench" / "results" / ts
    ssh_alias = args.ssh_alias or args.device

    fw_version = args.firmware_version or ("mock-1.0.0" if args.mock else "unknown")
    resolution = args.resolution or ("1280x720" if args.mock else "unknown")
    baseline_metadata = scenes.validate_baseline_metadata(
        {
            "device": args.device_profile,
            "firmware_version": fw_version,
            "codec": args.codec,
            "resolution": resolution,
            "network_mode": args.network_mode,
        }
    )

    data: dict[str, Any] = {
        "schema_version": 1,
        "timestamp_utc": ts,
        "source": "mock" if args.mock else "hardware",
        "device_profile": args.device_profile,
        "baseline_metadata": baseline_metadata,
        "mock": bool(args.mock),
        "scenes": scenes.list_scenes()
        if args.tier in ("a", "all", "fault-matrix", "soak")
        else None,
        "glass_to_glass": metrics.compute_glass_to_glass_breakdown(
            capture_ms=8.0,
            encode_ms=14.0,
            transport_ms=11.0,
            decode_ms=6.0,
            hid_return_ms=4.0,
        )
        if args.mock and args.tier in ("a", "all")
        else None,
        "tier_a": None,
        "tier_b": None,
        "fault_matrix": None,
        "soak": None,
        "chaos": None,
        "layered": None,
        "sota_eval": None,
    }

    if args.tier in ("a", "all"):
        data["tier_a"] = tier_a.run_tier_a(
            device=args.device,
            ssh_alias=ssh_alias,
            trials=args.trials,
            warmup=args.warmup,
            mock=args.mock,
            skip_browser=args.skip_browser,
            wake_input=args.wake_input,
        )
    if args.tier in ("b", "all"):
        data["tier_b"] = tier_b.run_tier_b(
            device=args.device,
            ssh_alias=ssh_alias,
            mock=args.mock,
            allow_hid=args.allow_hid,
        )
    if args.tier == "fault-matrix":
        data["fault_matrix"] = fault_chaos.run_fault_matrix(device=args.device, mock=args.mock)
    if args.tier == "soak":
        data["soak"] = fault_chaos.run_soak(device=args.device, mock=args.mock)
    if args.tier == "chaos":
        data["chaos"] = fault_chaos.run_chaos_mttr(
            device=args.device, mock=args.mock, allow_chaos=args.allow_chaos
        )
    if args.tier in ("layered", "all"):
        data["layered"] = layers.run_layered_profile(
            codec=args.codec,
            resolution=resolution,
            overlay=args.overlay,
            mock=args.mock,
        )
    if args.tier in ("sota", "all") or args.replay:
        data["sota_eval"] = sota_eval.run_sota_suite(
            mock=args.mock,
            replay_path=Path(args.replay) if args.replay else None,
        )

    event = otel.emit_event(args.telemetry, "ipkvm-bench", {"tier": args.tier, "mock": args.mock})
    if event is not None:
        data["telemetry_event"] = event

    report.write_reports(data, out_dir)
    print(f"Wrote benchmark reports to {out_dir}")
    if args.export_baseline:
        json_path, md_path = report.export_baseline(
            data, repo_root / "bench" / "baselines", args.export_baseline
        )
        print(f"Exported sanitized baseline: {json_path}, {md_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
