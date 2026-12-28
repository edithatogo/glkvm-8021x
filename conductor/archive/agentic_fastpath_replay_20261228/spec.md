# Specification: Fast-Path Routing, Action Receipts, Replay Bundles & EDID/Serial

## Overview
Reduce redundant VLM calls and enable deterministic offline debugging on constrained IP-KVM hardware (RV1126BP-class RAM budgets). Covers PRs 4 and 6 from the read-only review.

## Functional Requirements
1. **pHash VLM Gate (PR 4):** Wire existing 64-bit `dhash` + `diff_pct` in `agent-kvmd.py` as a static-frame suppression gate with configurable threshold and `max_stale_ms` override.
2. **Post-Action Receipts & Bounded Retries (PR 4):** Return compact `{ok, pre_hash, post_hash, diff_pct, signal_state, capture_gen, retries}` receipts on mutating HID/ATX calls with optional post-conditions (`diff_min`, `signal_state`, `ocr_contains`) and bounded retry/backoff limits.
3. **Failure-Bundle Ring Buffer (PR 4):** Maintain an in-memory ring buffer (`<= 2 MiB`) of recent downscaled frames, HID events, signal states, and API calls dumped on error/kill via `GET /bundle/latest`.
4. **Optional EDID & Serial-over-USB Sidechannel (PR 6):** Add driver-scoped `GET/POST /edid` (allowlisted presets only) and a read-only serial console tail for text-heavy BIOS/GRUB/TTY/panic fast-path routing before VLM fallback.

## Non-Functional Requirements
- Hard `<= 2048 KiB` memory cap on the ring buffer.
- Zero external dependencies in `agent-plane/`.
- No secrets or printable keystrokes stored in failure bundles by default.
