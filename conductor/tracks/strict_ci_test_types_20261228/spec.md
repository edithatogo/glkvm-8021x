# Specification: Strict CI/Lint & Additional Test Types

## Overview
Raise lint strictness to a meaningful maximum and add the missing test types identified in the CI audit.

## Requirements
1. **Ruff:** enable `SIM, RUF, PERF, PTH, C4, PL, BLE, ASYNC, C90, A, T20, DTZ, ERA, TC, RET, ARG, PIE, FURB` with documented, per-file rationale ignores only.
2. **Clippy:** `clippy::pedantic` plus `unwrap_used`/`expect_used`/`dbg_macro`/`todo` via `[lints.clippy]`, with a short documented allow-list; CI keeps `-D warnings`.
3. **JSON-schema contract tests** for bench reports, failure bundles, receipts and audit entries (stdlib validator).
4. **Negative-path tests** (fail-closed `/kill`, corrupted audit log, policy denials).
5. **Snapshot/golden tests** for bench Markdown reports.
6. **Hypothesis property tests** for pure agent-plane/bench helpers (hash-pinned dev dependency, separate CI job).
7. **Python mutation testing** extended to `agent-plane/agent-kvmd.py`.
8. **Benchmark regression gate** on deterministic profile metrics.
9. **Extra linters:** actionlint, hadolint, typos, lychee (links), pip-audit/OSV; checksum-verified binaries.
10. **Rust extras:** cargo-nextest, cargo-semver-checks (non-blocking until first published API), cargo-deny `multiple-versions = "deny"` where feasible, coverage floor.
11. **Coverage/mutation floors that fail the build** (Codecov project target and Python mutation kill %).

## Out of Scope
Hardware smoke tests (stay manual, `nas-kvm` only).
