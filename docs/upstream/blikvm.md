# Upstream Draft: `blikvm/blikvm`

- **Target Repo:** `blikvm/blikvm`
- **Status:** Tier 1A simulator verified (`ipkvm/tests/conformance.rs`); **validate against real `blikvm/blikvm` (Tier 1B) before posting.**
- **Narrow Issue Title:** `API compatibility: align /api/streamer and /api/hid CapsLock LED schema with kvmd`
- **Narrow PR Scope:**
  - Add or document parity for `GET /api/streamer`, `GET /api/hid` (`keyboard.leds.caps`), and `X-KVMD-User`/`X-KVMD-Passwd` header auth so shared `kvmd` clients work unchanged.
- **Acceptance Criteria:** Upstream tests pass + `ipkvm` conformance passes against Tier 1B `blikvm/blikvm` container.
