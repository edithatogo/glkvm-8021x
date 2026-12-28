# Specification: Agentic vs Non-Agentic IP-KVM Efficiency Benchmark (`bench/`)

## Overview & Goal
Quantitatively compare non-agentic IP-KVM operation (browser/WebRTC UI + full-frame screenshots + fixed sleeps) against each incremental agentic layer (`ipkvm` raw HTTPS API, `ipkvm` vision/OCR/diff helpers, and on-device `agent-plane` `human`/`hybrid`/`agent` modes) on a designated test KVM (`GL-RM1V2` / `RV1126BP`).

The benchmark produces reproducible, comparable metrics for SoC headroom, action-to-verified-state latency, bandwidth, estimated LLM tokens, and first-try accuracy/safety.

## Architecture & Placement
- Standalone stdlib-only Python 3.12+ package under `bench/`:
  - `bench/__init__.py`
  - `bench/metrics.py` — percentile stats, bandwidth, vision/text token estimators, Effective Actions per Minute (EAM), and SoC delta calculations.
  - `bench/telemetry.py` — parsers for Linux `/proc/stat`, `/proc/loadavg`, `/proc/meminfo`, and `/sys/class/thermal/thermal_zone0/temp`.
  - `bench/tier_a.py` — non-destructive mode-sweep & capture micro-benchmark runner.
  - `bench/tier_b.py` — controlled 5-step UI task runner across 4 operational profiles.
  - `bench/report.py` — `schema_version = 1` JSON, CSV, Markdown comparison table, and privacy-sanitizing baseline exporter.
  - `bench/run_bench.py` — CLI entrypoint (`--tier a|b|all`, `--mock`, `--allow-hid`, `--skip-browser`, `--export-baseline`).
  - `bench/test_bench.py` — pure-logic unit tests and mock Tier A/B E2E tests (run in CI).
  - `bench/README.md` — usage manual and metric definitions.
- **Zero required third-party runtime dependencies.** Orchestrates existing `ipkvm` CLI, `agent-kvm` over SSH, and optional Playwright browser driver (gracefully marked `skipped_no_playwright` when absent or when `--skip-browser` is passed).
- **Storage separation:**
  - Raw per-run outputs go to gitignored `bench/results/<YYYYMMDD-HHMMSS>/`.
  - Sanitized, commit-safe summaries go to `bench/baselines/<name>.json` and `bench/baselines/<name>.md`.

## Functional Requirements

### FR-1: Tier A — Non-Destructive Mode & Capture Micro-Benchmark
- Sweeps `human` → `hybrid` → `agent` → `human` via `kvm-mode-ctl`.
- Uses `try/finally` plus `SIGINT`/`SIGTERM` handlers to guarantee revert to `human` mode and post-run verification that `gl_pion`, `janus`, and `kvmd_media` are `true`.
- Captures KVM SoC telemetry per mode: delta CPU % (`/proc/stat`), load average (`/proc/loadavg`), `MemTotal`/`MemAvailable`/`MemUsed` (`/proc/meminfo`), and temperature in °C (`/sys/class/thermal/thermal_zone0/temp`).
- Pre-wakes idle HDMI encoder (`ipkvm status --wake`) before timed trials so idle `503` responses do not skew capture timings; records `hdmi_signal`, `resolution`, and `encoder_woken`.
- Measures `N` trials (default `20`, warmup `3`) recording `p50_ms`, `p95_ms`, `mean_ms`, `stddev_ms`, and bytes transferred for:
  1. Optional Playwright browser screenshot (`non_agentic_browser`).
  2. `ipkvm snapshot` over HTTPS.
  3. `ipkvm snapshot --grid` + inline JPEG downscale.
  4. `ipkvm ocr --crop`.
  5. On-device `agent-kvm screen --diff-only` via `/dev/shm/kvmd::ustreamer::jpeg`.

### FR-2: Tier B — Controlled 5-Step UI Task Benchmark
- Executes the same deterministic 5-step workflow (1: locate target, 2: click target, 3: type text, 4: wait for screen change/settle, 5: verify confirmation text) across 4 profiles:
  1. `non_agentic_browser`: Browser UI + full screenshot + fixed `2.0s` sleeps.
  2. `ipkvm_blind`: `ipkvm snapshot` + `mouse`/`paste` + fixed `2.0s` sleeps.
  3. `ipkvm_vision`: `ipkvm find-text --click` + `wait-for-change --crop` + `--grid`/inline JPEG.
  4. `agent_plane_exclusive`: `agent` mode + `agent-kvm click/type --wait-stable` + `screen --diff-only`.
- Supports both:
  - **Live execution** against a safe synthetic test page/terminal on the target host, strictly gated by `--allow-hid` and requiring an explicit `--device`.
  - **Deterministic mock/replay mode (`--mock`)** for CI and host verification without touching live HID.
- Records safety-gate observations (CapsLock guard rejection, HTTP `423` web HID lockout verification in `hybrid`/`agent`).

### FR-3: Metrics & Token Accounting
- Latency stats: `p50_ms`, `p95_ms`, `mean_ms`, `stddev_ms`.
- Bandwidth: `bytes_total`, `kb_per_step`.
- Deterministic local token estimator (no paid API calls):
  - **Vision tokens:** tile formula `ceil(w/512) * ceil(h/512) * 170 + 85` for full/downscaled JPEG; `0` when `diff-only` skips image upload.
  - **Text tokens:** `ceil(len(text_chars) / 4)` for OCR / JSON payloads.
- Composite efficiency metrics:
  - **Effective Actions per Minute (EAM):** `successful_steps / (total_wall_seconds / 60)`.
  - **KB per Successful Action** and **Estimated Tokens per Successful Action** (penalizing retries and failures).
  - **SoC Headroom Delta:** CPU %, RAM MiB, load average, and °C reclaimed in `agent` vs `human`.

### FR-4: Reporting & Privacy-Sanitized Baselines
- Emits `report.json` (`schema_version = 1`), `summary.csv`, and `report.md` (comparison table with % deltas vs baseline) into `bench/results/<YYYYMMDD-HHMMSS>/`.
- `--export-baseline <name>` writes sanitized `bench/baselines/<name>.json` and `bench/baselines/<name>.md` after stripping IPv4/IPv6 addresses, `.ts.net`/FQDN hostnames, usernames, and local filesystem paths, and asserting zero matches against a built-in privacy regex.

### FR-5: CI & Quality Integration
- `bench/test_bench.py` runs in `.github/workflows/lint.yml` alongside `ruff check`, `ruff format --check`, and `python3 -m py_compile`.
- Live hardware is never invoked in CI.

## Non-Functional Requirements & Guardrails
- **Zero regression:** Guaranteed revert to `human` mode with service-health check on normal exit, exception, `SIGINT`, or `SIGTERM`.
- **Target safety:** Explicit `--device` required; live Tier B HID requires `--allow-hid`; remote production KVMs are excluded by convention and explicit flag guard.
- **Dependencies:** Stdlib Python 3.12+ only; compatible with stock Buildroot Python on device.
- **Hygiene:** `ruff` (`E,F,W,I,S,B,UP`) clean, Presidio + Gitleaks clean.

## Acceptance Criteria
- `bench/test_bench.py` passes with >80% coverage across pure logic (`metrics`, `telemetry`, `report`, sanitizer, mock Tier A & Tier B runners).
- `ruff check`, `ruff format --check`, and `lint.yml` pass.
- Live Tier A sweep on the test `GL-RM1V2` completes cleanly, restores `human` mode, and writes sanitized `bench/baselines/rm1v2-tier-a.json` + `.md` with zero PII.
- Tier B executes deterministically in `--mock` mode in CI and supports opt-in `--allow-hid` live runs.

## Out of Scope
- Running benchmarks against production remote KVMs or modifying stock GL.iNet firmware binaries.
- Making paid cloud LLM API calls during benchmark execution.
- Enabling Web UI TOTP.
