# Upstream Draft: `pikvm/kvmd`

- **Target Repo:** `pikvm/kvmd`
- **Status:** Tier 1A simulator verified (`ipkvm/tests/conformance.rs`); **validate against real `pikvm/kvmd` (Tier 1B) before posting.**
- **Narrow Issue Title:** `Security/DX: ensure snapshot/file write paths reject symlinks (O_NOFOLLOW) and expose fast read-only health`
- **Narrow PR Scope:**
  - Document or enforce `O_NOFOLLOW` (`0o600`) semantics on user-supplied output paths where applicable.
  - Keep read-only health/status checks subprocess-free for automated agent polling.
- **Acceptance Criteria:** Upstream `pytest` suite passes + `ipkvm` conformance passes against Tier 1B `pikvm/kvmd` container.
