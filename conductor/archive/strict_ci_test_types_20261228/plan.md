# Implementation Plan: Strict CI/Lint & Additional Test Types

## Phase 1: Lint strictness
- [x] Task: Expand `ruff.toml` and fix or justify every finding.
- [x] Task: Enable clippy pedantic + unwrap/expect lints and fix findings.
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Phase 2: Test types
- [x] Task: JSON-schema contract tests.
- [x] Task: Negative-path (fail-closed) tests.
- [x] Task: Snapshot/golden report tests.
- [x] Task: Hypothesis property tests + pinned CI job.
- [x] Task: Python mutation over `agent-plane/agent-kvmd.py`.
- [x] Task: Benchmark regression gate.
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Phase 3: CI gates
- [x] Task: actionlint, hadolint, typos, lychee, pip-audit workflow.
- [x] Task: nextest, cargo-deny `yanked = deny`, tighter Codecov threshold, Python mutation floor (50%).
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Deferred / Notes
- `cargo-semver-checks`: deferred until a crate release exists to diff against.
- `cargo-deny` `multiple-versions` stays `warn`: duplicates are transitive and audited (#18).
- `pip-audit` ignores `CVE-2026-137940` (Pillow ImageMath, no patched release, API unused); remove when patched.
- Clippy allow-list (casts, `needless_pass_by_value`, doc lints) and ruff per-file ignores are documented in `ipkvm/Cargo.toml` and `ruff.toml`.

## Phase: Review Fixes
- [x] Task: Apply review suggestions (ratchet Python mutation floor 50->60% vs 62.5% measured in CI, tighten bench-regression ceilings to ~2-6x measured, scope typos allowance to the OCR fixture only).
