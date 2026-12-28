# Spec: Security Hardening, E2E + Fuzzing Harness, and `repository-standards` Alignment

- Bound MCP `Content-Length` framing (`4 MiB`), reject non-finite coordinates/crops, and prevent TSV coordinate overflow.
- Harden `agent-kvmd.py` with constant-time bearer-token comparison, `/tmp/` path containment, allowlists, percent-encoding, and non-blocking `asyncio.to_thread` I/O.
- Add CLI E2E, deterministic fuzz smoke, `cargo-fuzz` + ClusterFuzzLite targets, and `agent-plane` E2E tests.
- Align workflows and governance with `edithatogo/repository-standards` (`deny.toml`, CodeQL, Scorecard, zizmor, dependency-review, `AGENTS.md`, `CONTRIBUTING.md`, `SECURITY.md`).
- Clear CodeQL and Scorecard alerts and verify hardened `agent-plane/` live on `nas-kvm` only.
