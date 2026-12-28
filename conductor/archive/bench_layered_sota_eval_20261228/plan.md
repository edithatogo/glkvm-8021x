# Implementation Plan: Layered L1–L5 Benchmark & SOTA Agentic-KVM Evaluations

## Phase 1: L1–L5 Layered Schema (Implemented Locally)
- [x] Task: Add `bench/layers.py` separating L1–L5 with 8 Pareto axes (no composite weighting) and honest `unmeasured`/`None` live-mode stubs.
- [x] Task: Wire `--tier layered` and `--overlay` into `bench/run_bench.py`, Markdown/CSV rendering in `bench/report.py`, and unit/CLI tests in `bench/test_bench.py`.
- [x] Task: Verify `ruff check bench/`, `ruff format --check bench/`, and `python3 -m unittest discover -s bench -q` (23/23 OK).

## Phase 2: Policy, Preemption & False-Recovery Benchmarks (PR 5a)
- [x] Task: Write failing tests for unauthorized tier blocking, hash-chain validation, kill-switch/preemption latency, and `stuck_keys_after_abort == 0`.
- [x] Task: Write failing tests for `no-cable`, `no-signal`, `unsupported-mode` vs real `kernel_panic` fault injection and `false_positive_atx_reboot_rate == 0.0`.
- [x] Task: Implement policy/preemption and false-recovery evaluators in `bench/sota_eval.py` and render tables in `bench/report.py`.
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Phase 3: Coordinate Drift, Fast-Path Efficiency & Replay Determinism (PR 5b)
- [x] Task: Write failing tests for `1920x1080 -> 640x480 -> 1280x720` drift rejection, pHash + OCR/serial fast-path savings, and offline `--replay <bundle>`.
- [x] Task: Implement transition accuracy, local-model efficiency comparison, and `run_bench.py --replay <bundle>` determinism checks.
- [x] Task: Wire measured values into `L3`/`L4`/`L5` reports via `--tier sota` / `--tier all`.
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Phase: Review Fixes
- [x] Task: Apply review suggestions (stat-based 2 MiB cap before reading replay bundle, and return None instead of 1.0 when zero replay expectations are present).
