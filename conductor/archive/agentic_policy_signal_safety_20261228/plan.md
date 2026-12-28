# Implementation Plan: Policy-Tiered Safety, Signal Diagnostics & Preemption

## Phase 1: Signal States, MSD Gate & HID Release (PR 1)
- [x] Task: Write failing unit tests for `signal_state` mapping, MSD allowlist/`--force` refusal, and `release_all` on disconnect/timeout.
- [x] Task: Add `signal_state` alongside `hdmi_signal` in `ipkvm/src/drivers/` and `agent-plane/agent-kvmd.py`.
- [x] Task: Add MSD image allowlist + `--force` gate in `agent-kvmd.py` and `agent-kvm`.
- [x] Task: Add `release_all` guarantee in `finally`/disconnect/signal handlers and safe SysRq/BIOS hotkey wrapper.
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Phase 2: 5-Tier Capability Model & Hash-Chained Audit (PR 2)
- [x] Task: Write failing tests for backward-compatible 5-tier capability checks and SHA-256 `prev_hash`/`entry_hash` audit chain verification.
- [x] Task: Extend `Capability` in `ipkvm/src/config.rs` and `policy.rs`, and mirror tier enforcement in `agent-kvmd.py`.
- [x] Task: Add hash-chained JSONL audit logging (metadata-only, `0600`) to `ipkvm` and `agent-kvmd.py`.
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Phase 3: Kill-Switch, Human Preemption & Coordinate Drift Guard (PR 3)
- [x] Task: Write failing tests for `POST /kill` lease revocation, `kvm-mode-ctl preempt`, and `HTTP 409 coordinate_drift` rejection.
- [x] Task: Implement `POST /kill` / `agent-kvm abort` (bump epoch, `release_all`, revert to `human`).
- [x] Task: Add `preempt` trigger in `agent-plane/kvm-mode-ctl`.
- [x] Task: Track `(resolution, aspect_ratio, capture_gen)` and reject stale clicks with resync hint.
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Phase: Review Fixes
- [x] Task: Apply review suggestions (handle_kill fail-closed mode_reverted status, HTTP 400 on malformed capture_gen, and audit logging on handle_atx).
