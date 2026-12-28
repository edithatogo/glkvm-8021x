# Implementation Plan: Fast-Path Routing, Action Receipts, Replay Bundles & EDID/Serial

## Phase 1: pHash Gate, Action Receipts & Failure Ring Buffer (PR 4)
- [x] Task: Write failing tests for static-frame pHash gate suppression, `max_stale_ms` override, bounded retry/backoff, and `<= 2 MiB` ring-buffer eviction/redaction.
- [x] Task: Wire existing `dhash` + `diff_pct` gate and fast-path `prev_luma == cur_luma` comparison in `agent-plane/agent-kvmd.py`.
- [x] Task: Add compact `{pre_hash, post_hash, diff_pct, signal_state, capture_gen, retries}` receipts and post-condition checks on `click`/`type`/`key-chord`/`atx`.
- [x] Task: Implement fixed-size ring buffer and `GET /bundle/latest` dump on error or `POST /kill`.
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Phase 2: Optional EDID Presets & Serial-over-USB Sidechannel (PR 6)
- [x] Task: Write failing contract tests for `/edid` allowlist enforcement and read-only serial console tail routing on text-heavy screens.
- [x] Task: Add driver-scoped `GET/POST /edid` for supported backends (`kvmd`/PiKVM).
- [x] Task: Add optional read-only Serial-over-USB reader integrated with OCR fast-path routing.
- [x] Task: Phase Verification & Checkpoint (Refer to workflow.md).

## Phase: Review Fixes
- [x] Task: Apply review suggestions (honest HTTP 501 on unimplemented EDID preset write, bounded 4 KiB seek-tail read in handle_serial, and clamp FailureRingBuffer max_bytes >= 0).
