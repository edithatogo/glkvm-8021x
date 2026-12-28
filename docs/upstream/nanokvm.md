# Upstream Draft: `sipeed/NanoKVM`

- **Target Repo:** `sipeed/NanoKVM`
- **Status:** Tier 1A simulator verified (`ipkvm/tests/conformance.rs`); **validate against real `sipeed/NanoKVM` (Tier 1B) before posting.**
- **Narrow Issue Title:** `Security: use constant-time credential/token comparison in /api/auth/login and auth middleware`
- **Narrow PR Scope:**
  - Use Go `crypto/subtle.ConstantTimeCompare` on credential and JWT token comparisons.
  - Ensure `/api/vm/info` and `/api/vm/screen` return stable status codes without unexpected redirects.
- **Acceptance Criteria:** Upstream `go test ./...` passes + `ipkvm` conformance passes against Tier 1B `sipeed/NanoKVM` container.
