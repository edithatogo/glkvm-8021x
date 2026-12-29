# Plan: Agentic vs Non-Agentic IP-KVM Efficiency Benchmark (`bench/`)

Follows `conductor/workflow.md` strictly: Red→Green TDD before implementation, >80% coverage on new code, and Phase Verification & Checkpoint at the end of every phase.

## Phase 1: Core Metrics, Telemetry Parsers & Privacy Sanitizer (TDD)
- [x] Task: Write failing unit tests for percentile stats, token estimators, EAM, `/proc` parsers, and PII sanitizer (`bench/test_bench.py`)
  - [x] Percentile stats (`p50_ms`, `p95_ms`, `mean_ms`, `stddev_ms`) including empty/single-sample edge cases
  - [x] Vision tile token estimator (`diff-only` = 0, downscaled vs 1080p) and text token estimator
  - [x] EAM, KB/successful action, tokens/successful action (retry penalty), and SoC delta math
  - [x] `/proc/stat`, `/proc/loadavg`, `/proc/meminfo`, and thermal zone parsers
  - [x] Privacy sanitizer stripping IPs, FQDNs, `.ts.net` names, usernames, and local paths
- [x] Task: Implement `bench/__init__.py`, `bench/metrics.py`, and `bench/telemetry.py` to pass all unit tests
  - [x] Run `python3 -m unittest bench/test_bench.py -v` and verify GREEN
- [x] Task: Implement `bench/report.py` (`schema_version = 1` JSON, CSV, Markdown comparison table, `--export-baseline` sanitizer gate)
  - [x] Verify JSON/CSV/Markdown output formatting and privacy regex failure mode
- [x] Task: Phase 1 Verification & Checkpoint (Refer to workflow.md)

## Phase 2: Tier A Mode & Capture Micro-Benchmark Runner (TDD)
- [x] Task: Write failing mock tests for Tier A mode-sweep state machine, guaranteed `human` restore on exception/signal, idle encoder wake, and capture timings
  - [x] Assert `human` → `hybrid` → `agent` → `human` transition order and post-run daemon check
  - [x] Assert simulated exception / `SIGINT` still restores `human` mode
  - [x] Assert `skipped_no_playwright` graceful fallback when Playwright is absent
- [x] Task: Implement `bench/tier_a.py` orchestrating `kvm-mode-ctl` telemetry, `ipkvm` HTTPS/vision commands, `agent-kvm screen --diff-only`, and optional Playwright screenshot
  - [x] Run `python3 -m unittest discover -s bench -v` and verify GREEN
- [x] Task: Phase 2 Verification & Checkpoint (Refer to workflow.md)

## Phase 3: Tier B 5-Step Task Benchmark & CLI Entrypoint (TDD)
- [x] Task: Write failing mock E2E tests for all 4 Tier B profiles (`non_agentic_browser`, `ipkvm_blind`, `ipkvm_vision`, `agent_plane_exclusive`), `--allow-hid` safety gate, and retry/safety accounting
  - [x] Assert live Tier B refuses to run without `--allow-hid`
  - [x] Assert CapsLock guard and HTTP `423` web HID lockout events are recorded accurately
- [x] Task: Implement `bench/tier_b.py` and `bench/run_bench.py` CLI (`--tier a|b|all`, `--mock`, `--allow-hid`, `--skip-browser`, `--export-baseline`) + `bench/README.md`
  - [x] Add `bench/results/` to `.gitignore`
  - [x] Verify `--mock` full end-to-end run emits `report.json`, `summary.csv`, and `report.md`
- [x] Task: Phase 3 Verification & Checkpoint (Refer to workflow.md)

## Phase 4: CI Wiring, Live Test-KVM Baseline Capture & Final Verification
- [x] Task: Update `ruff.toml`, `.github/workflows/lint.yml`, and `conductor/tech-stack.md` to lint & unit-test `bench/` in CI
  - [x] Confirm `ruff check`, `ruff format --check`, and `python3 -m unittest discover -s bench -v` pass locally
- [x] Task: Execute live Tier A on designated test `GL-RM1V2` only, verify `human` restore, and export sanitized baseline into `bench/baselines/` (zero PII)
  - [x] Confirm `gl_pion`, `janus`, and `kvmd_media` are `true` after sweep
  - [x] Confirm exported baseline passes privacy/PII grep (`CLEAN`)
- [x] Task: Run full local gates (`ruff`, `unittest`, `./test.sh`, `cargo test`, secrets/PII scan) and Phase 4 Verification & Checkpoint (Refer to workflow.md)

## Historical acceptance correction — 29 December 2026

The checked Phase 4 restoration claim is contradicted by the retained RM1V2 baseline, which records failed human restoration and two failed expected services. Keep the earlier checklist as history; [the adjudication](../maturity_alignment_20261229/qualification-adjudication-20261229.md) controls current acceptance. Q04 remains failed for that run, current device condition unknown, and no repeat is established. Q05 remains held for missing raw samples and insufficient comparative evidence.
