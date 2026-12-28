# Upstream Draft: `jetkvm/kvm`

- **Target Repo:** `jetkvm/kvm`
- **Status:** Tier 1A simulator verified (`ipkvm/tests/conformance.rs`); **validate against real `jetkvm/kvm` (Tier 1B) before posting.**
- **Narrow Issue Title:** `Feature: document/expose minimal headless JSON-RPC status + snapshot contract for automation clients`
- **Narrow PR Scope:**
  - Ensure `getDeviceStatus` reports `online`, `hdmi_signal`, `resolution`, and `hid_online` consistently.
  - Add Go unit test locking the response schema for non-browser clients.
- **Acceptance Criteria:** Upstream `go test ./...` passes + `ipkvm` conformance passes against Tier 1B `jetkvm/kvm` container.
