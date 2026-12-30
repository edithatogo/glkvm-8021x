# IP-KVM Efficiency Benchmark (`bench/`)

Standalone stdlib-only Python benchmark comparing non-agentic IP-KVM operation against each agentic layer (`ipkvm` raw API, vision/OCR/diff helpers, and on-device `agent-plane` modes), plus beyond-frontier glass-to-glass, fault-matrix, soak, scene-corpus, chaos/MTTR, and optional telemetry modules (`#12`–`#17`).

## Usage

The received PR #74 analytical contract and its deterministic validation are
documented in [benchmark evidence](../docs/BENCHMARK_EVIDENCE.md). That dated
record supplements the historical 50-test reporting increment and distinguishes
raw observations, missingness, independent units and conditional intervals.
It does not qualify physical measurements or the live acquisition design.

```sh
# Deterministic mock run (CI-safe, no hardware required)
python3 bench/run_bench.py --tier all --device mock --mock --out /tmp/bench-mock-out

# Fault matrix, soak, chaos, and layered L1–L5 SOTA profiles (mock mode)
python3 bench/run_bench.py --tier fault-matrix --device mock --mock --out /tmp/bench-fm
python3 bench/run_bench.py --tier soak --device mock --mock --out /tmp/bench-soak
python3 bench/run_bench.py --tier chaos --device mock --mock --out /tmp/bench-chaos
python3 bench/run_bench.py --tier layered --device mock --overlay netbird --mock --out /tmp/bench-layered
python3 bench/run_bench.py --tier sota --device mock --mock --out /tmp/bench-sota

# Optional telemetry (default: off, zero overhead when disabled)
python3 bench/run_bench.py --tier all --device mock --mock --telemetry syslog
python3 bench/run_bench.py --tier all --device mock --mock --telemetry otlp

# Live Tier A mode sweep & capture benchmark on a designated test KVM
python3 bench/run_bench.py --tier a --device <device-id> --ssh-alias <ssh-alias> \
  --trials 20 --warmup 3 --export-baseline rm1v2-tier-a
```

## Hardware Glass-to-Glass Timing (`#13`)
- **Wiring:** Connect a photodiode over the target monitor's high-contrast trigger patch to a microcontroller/GPIO timer alongside the USB-HID injection line; record monotonic timestamps for `capture_ms`, `encode_ms`, `transport_ms`, `decode_ms`, and `hid_return_ms`.
- **Calibration tolerance:** ±1 ms end-to-end on a 60 Hz display (±8.3 ms frame quantization).
- **Clock sync:** Prefer a single monotonic clock domain on the capture jig, or chrony/PTP (<1 ms skew) when correlating host and KVM timestamps.

## Pass/Fail & Drift Thresholds (`#14`, `#15`)
- **Fault matrix (`tc`/netem & 802.1X):** `max_dropped_frames=10`, `max_hid_error_rate=0.05`, `max_reauth_recovery_ms=5000.0`.
- **Soak drift:** `max_rss_growth_mib=16.0`, `max_fd_growth=8.0`, `max_temp_c=80.0`, reporting `p50`–`p99.9` and `max_jitter_spike_ms`.

## Scene Corpus & Baselines (`#16`)
- Scenes (`bench/scenes.py`): `static_text`, `modal_dialog`, `terminal_scroll`, `gradient_ramp`, `bios_uefi_transition`, `high_motion_video`.
- Required metadata: `device`, `firmware_version`, `codec`, `resolution`, `network_mode`.
- Raw runs: `bench/results/<YYYYMMDD-HHMMSS>/` (`report.json`, `summary.csv`, `report.md`, gitignored).
- Sanitized baselines: `bench/baselines/<name>.json` and `<name>.md` (IPv4/IPv6, `.ts.net` hostnames, `user@host`, MACs, SSIDs, cert CNs, and local home paths stripped; fail-closed privacy check before write).

## Safety (`#17`)
- Tier A and chaos runners attempt restoration to `human` mode via `try/finally` and `SIGINT`/`SIGTERM` handlers. Verify actual human access and service health separately; the historical RM1V2 receipt records a failed restoration. See [recovery acceptance](../conductor/tracks/maturity_alignment_20261229/q04-physical-recovery.md) and [benchmark evidence](../docs/BENCHMARK_EVIDENCE.md).
- Live Tier B requires explicit `--allow-hid`; live chaos requires explicit `--allow-chaos`.

## Historical baseline interpretation — 29 December 2026

See the [qualification adjudication](../conductor/tracks/maturity_alignment_20261229/qualification-adjudication-20261229.md). The RM1V2 restoration result failed; zero-valued summaries for skipped/unavailable rows are placeholders. PiKVM and NanoKVM reports are identical synthetic fixtures, with inconsistent resolution metadata. Retain original bytes but do not use these records as independent physical comparisons.

## Missing-measurement display (Q05 candidate)

Legacy JSON remains the original reported observation. Markdown distinguishes
missing/skipped/unavailable and incomplete summaries, displays reported counts,
and does not infer raw observations or qualified comparative rankings. CSV keeps
its existing column layout with blank numeric fields for missing measurements.
The Q04 recovery hold remains separate. No new physical measurement is claimed.

## Versioned evidence intake (Q05)

See [the scientific acceptance specification](../conductor/tracks/maturity_alignment_20261229/q05-benchmark-methodology.md). The hosted reporting suite passed 50 tests on the reviewed candidate. A legacy summary or simulator fixture is not a raw physical dataset. The blank receipt remains held until actual observations and independent review exist.
