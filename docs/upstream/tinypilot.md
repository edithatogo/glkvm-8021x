# Upstream Draft: `tiny-pilot/tinypilot`

- **Target Repo:** `tiny-pilot/tinypilot`
- **Status:** Tier 1A simulator verified (`ipkvm/tests/conformance.rs`); **validate against real `tiny-pilot/tinypilot` (Tier 1B) before posting.**
- **Narrow Issue Title:** `Feature: include active resolution and keyboard CapsLock state in /api/v1/status`
- **Narrow PR Scope:**
  - Add optional `resolution`, `hdmi_signal`, and `caps_lock` fields to the JSON returned by `GET /api/v1/status` so automation clients can guard against CapsLock inversions before pasting.
- **Acceptance Criteria:** Upstream Python test suite passes + `ipkvm` conformance passes against Tier 1B `tiny-pilot/tinypilot` container.
