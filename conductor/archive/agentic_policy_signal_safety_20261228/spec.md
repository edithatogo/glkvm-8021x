# Specification: Policy-Tiered Safety, Signal Diagnostics & Preemption

## Overview
Harden the dual-mode control plane (`agent-plane/` + `ipkvm/`) against false-recovery ATX loops, stuck keys, unauthorized high-blast-radius actions, stale-coordinate clicks, and human/agent HID contention. Covers PRs 1–3 from the read-only architectural review.

## Functional Requirements
1. **Granular Signal States (PR 1):** Expose `signal_state: "no-cable" | "no-signal" | "unsupported-mode" | "active-signal" | "unknown"` alongside existing `hdmi_signal: Option<bool>` in `ipkvm/src/drivers/mod.rs` and `agent-plane/agent-kvmd.py`.
2. **MSD & ATX Gates + HID Safety (PR 1):** Enforce an allowlist directory + `--force` gate on `handle_msd` mounts; guarantee `release_all` on disconnect, timeout, `SIGINT`/`SIGTERM`, and abort; add safe SysRq/BIOS hotkey wrapper.
3. **5-Tier Capability Model & Tamper-Evident Audit (PR 2):** Extend `Capability` backward-compatibly (`Read -> Observe`, `Input -> Operate`, `Power -> Interrupt | Destroy`, plus `Mutate` for MSD/EDID) across `ipkvm/src/policy.rs` and `agent-kvmd.py`. Chain JSONL audit entries with `prev_hash` + `entry_hash` (SHA-256 over canonical metadata JSON).
4. **Hard Kill-Switch & Human Preemption (PR 3):** Add `POST /kill` (`agent-kvm abort`) and `kvm-mode-ctl preempt` to atomically bump a lease epoch, execute `release_all`, clear nginx HID lock, and revert to `human`.
5. **Coordinate Drift Guard (PR 3):** Track `(resolution, aspect_ratio, capture_gen)`; reject stale absolute clicks with `HTTP 409 coordinate_drift` and a resync hint when `capture_gen` changes.

## Non-Functional Requirements
- Backward-compatible with existing `schema_version = 1` configs and `hdmi_signal` callers.
- Metadata-only audit logs (`chmod 0600`, zero passwords/keystrokes/PII).
- Zero new daemons or brokers; reuse Unix socket + HTTP/JSON.

## Out of Scope
- Bundling VPN daemons or modifying physical `kitchen-kvm` during development.
