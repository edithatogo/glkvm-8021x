# Implementation Plan: Overlay-Agnostic Remote Access & Tailscale Alternatives

## Phase 1: Documentation & Config Audit
- [x] Task: Audit `agent-plane/` and `ipkvm/` for any Tailscale-specific assumptions beyond docs/examples.
- [x] Task: Add overlay setup guide covering Headscale, NetBird, ZeroTier, and Octelium upstream gateway.
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Phase 2: Testbed Contract Checks
- [x] Task: Add optional contract checks verifying `--bind` / HTTPS URL behavior with `--overlay` labels from `bench/layers.py`.
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Notes
- Audit found no Tailscale-specific code; only help text (now overlay-neutral). Added `validate_bind_address` (rejects wildcard/public) and `docs/OVERLAY_NETWORKS.md`. Octelium is documented as gateway-only; no live overlay testing was done.
