# Plan: Agentic vs Non-Agentic IP-KVM Efficiency Benchmark (`bench/`)

Follows `conductor/workflow.md` strictly: Red→Green TDD before implementation, >80% coverage on new code, and Phase Verification & Checkpoint at the end of every phase.

## Phase 1: Core Metrics, Telemetry Parsers & Privacy Sanitizer (TDD)
- [ ] Task: Write failing unit tests for percentile stats, token estimators, EAM, `/proc` parsers, and PII sanitizer (`bench/test_bench.py`)
  - [ ] Percentile stats (`p50_ms`, `p95_ms`, `mean_ms`, `stddev_ms`) including empty/single-sample edge cases
  - [ ] Vision tile token estimator (`diff-only` = 0, downscaled vs 1080p) and text token estimator
  - [ ] EAM, KB/successful action, tokens/successful action (retry penalty), and SoC delta math
  - [ ] `/proc/stat`, `/proc/loadavg`, `/proc/meminfo`, and thermal zone parsers
  - [ ] Privacy sanitizer stripping IPs, FQDNs, `.ts.net` names, usernames, and local paths
- [ ] Task: Implement `bench/__init__.py`, `bench/metrics.py`, and `bench/telemetry.py` to pass all unit tests
  - [ ] Run `python3 -m unittest bench/test_bench.py -v` and verify GREEN
- [ ] Task: Implement `bench/report.py` (`schema_version = 1` JSON, CSV, Markdown comparison table, `--export-baseline` sanitizer gate)
  - [ ] Verify JSON/CSV/Markdown output formatting and privacy regex failure mode
- [ ] Task: Phase 1 Verification & Checkpoint (Refer to workflow.md)

## Phase 2: Tier A Mode & Capture Micro-Benchmark Runner (TDD)
- [ ] Task: Write failing mock tests for Tier A mode-sweep state machine, guaranteed `human` restore on exception/signal, idle encoder wake, and capture timings
  - [ ] Assert `human` → `hybrid` → `agent` → `human` transition order and post-run daemon check
  - [ ] Assert simulated exception / `SIGINT` still restores `human` mode
  - [ ] Assert `skipped_no_playwright` graceful fallback when Playwright is absent
- [ ] Task: Implement `bench/tier_a.py` orchestrating `kvm-mode-ctl` telemetry, `ipkvm` HTTPS/vision commands, `agent-kvm screen --diff-only`, and optional Playwright screenshot
  - [ ] Run `python3 -m unittest discover -s bench -v` and verify GREEN
- [ ] Task: Phase 2 Verification & Checkpoint (Refer to workflow.md)

## Phase 3: Tier B 5-Step Task Benchmark & CLI Entrypoint (TDD)
- [ ] Task: Write failing mock E2E tests for all 4 Tier B profiles (`non_agentic_browser`, `ipkvm_blind`, `ipkvm_vision`, `agent_plane_exclusive`), `--allow-hid` safety gate, and retry/safety accounting
  - [ ] Assert live Tier B refuses to run without `--allow-hid`
  - [ ] Assert CapsLock guard and HTTP `423` web HID lockout events are recorded accurately
- [ ] Task: Implement `bench/tier_b.py` and `bench/run_bench.py` CLI (`--tier a|b|all`, `--mock`, `--allow-hid`, `--skip-browser`, `--export-baseline`) + `bench/README.md`
  - [ ] Add `bench/results/` to `.gitignore`
  - [ ] Verify `--mock` full end-to-end run emits `report.json`, `summary.csv`, and `report.md`
- [ ] Task: Phase 3 Verification & Checkpoint (Refer to workflow.md)

## Phase 4: CI Wiring, Live Test-KVM Baseline Capture & Final Verification
- [ ] Task: Update `ruff.toml`, `.github/workflows/lint.yml`, and `conductor/tech-stack.md` to lint & unit-test `bench/` in CI
  - [ ] Confirm `ruff check`, `ruff format --check`, and `python3 -m unittest discover -s bench -v` pass locally
- [ ] Task: Execute live Tier A (and opt-in Tier B if target UI available) on designated test `GL-RM1V2` only, verify `human` restore, and export sanitized baseline into `bench/baselines/` (zero PII)
  - [ ] Confirm `gl_pion`, `janus`, and `kvmd_media` are `true` after sweep
  - [ ] Confirm exported baseline passes privacy/PII grep (`CLEAN`)
- [ ] Task: Run full local gates (`ruff`, `unittest`, `./test.sh`, `cargo test`, secrets/PII scan) and Phase 4 Verification & Checkpoint (Refer to workflow.md)
