# Track: Security Hardening, E2E + Fuzzing Harness, and `repository-standards` Alignment

- **ID:** `security_fuzz_standards_20261227`
- **Status:** Completed (`[x]`)

## Deliverables
- Fixed MCP unbounded `Content-Length` allocation (`MAX_MCP_FRAME_BYTES = 4 MiB`), `NormCrop::parse` non-finite rejection, `normalized_to_hid` non-finite guard, and `parse_tesseract_tsv` saturating arithmetic.
- Fixed `agent-kvmd.py` bearer-token constant-time compare (`hmac.compare_digest`), `/screen?out=` canonical `/tmp/` containment, mouse button / ATX action allowlists, and `urllib.parse.quote(..., safe="")` query encoding.
- Added `ipkvm/tests/cli_e2e.rs` (exit codes `0/1/2/3`, `paste -` stdin, `--record` secret redaction), `ipkvm/tests/fuzz_smoke.rs` (deterministic adversarial fuzz smoke), and `agent-plane/test_agent_plane.py` (security helpers, `kvm-mode-ctl` watchdog TTL revert, live Unix-socket `aiohttp`/`PIL` E2E test).
- Added native `ipkvm/fuzz/` (`cargo-fuzz` / `libfuzzer-sys` targets), `.clusterfuzzlite/`, and `.github/workflows/cflite.yml`.
- Aligned repo with `edithatogo/repository-standards` (`17dd98be1b5e9851b19c79e0b6d622bd420e1992`): `ipkvm/deny.toml`, `rust-dependency-policy.yml`, `codeql.yml`, `scorecard.yml`, `zizmor.yml`, `dependency-review-action`, `security-insights.yml`, `AGENTS.md`, `CONTRIBUTING.md`.
- Verified hardened `agent-plane/` live on `nas-kvm` only (`kitchen-kvm` untouched).
- Remediated CodeQL (`py/path-injection` via `os.path.normpath` + `startswith` sanitizer before `realpath`; `rust/hard-coded-cryptographic-value` via dynamic `mock_pass()`) and Scorecard alerts (`TokenPermissionsID` on `release.yml`, `PinnedDependenciesID` digest pin on `.clusterfuzzlite/Dockerfile`, `SecurityPolicyID` SLA/links in `SECURITY.md`).
- Offloaded blocking `agent-kvmd.py` I/O handlers to `asyncio.to_thread` and closed failed Unix sockets to eliminate `ResourceWarning`.
