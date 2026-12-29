# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Correct the development Rust compiler floor from the unsupported 1.85 claim
  to 1.99 while retaining the committed dependency lock. This follows the
  existing N-2 support policy against observed stable 1.101.0, explicitly
  withdrawing development compiler support below 1.99. Exact 1.85.0 rejected
  dependencies requiring 1.86/1.88; older green jobs installed 1.85.1 but did not
  record the effective Cargo compiler. The correction requires exact 1.99.0
  locked checking and tests before acceptance. Preserve the failure and
  qualification scope in [the compiler record](conductor/tracks/cli_mcp_contract_20261229/exact-msrv-qualification.md).
  Announce this compiler compatibility change in the next minor release after
  release gates pass; do not reissue historical version 1.1.0.

### Added

- Planning and qualification documents dated 2026-12-29: MoSCoW requirements,
  Mermaid design, readiness and platform registries, maturity criteria,
  Repository Standards applicability review, and a matched CLI/MCP target
  specification.
- Conductor tracks for maturity alignment, platform support and deployment
  lifecycle, CLI/MCP contract migration, and release-evidence qualification.

### Clarified

- The two published v1.1.0 binary targets are Linux x86-64 GNU and macOS ARM64.
  Additional host platforms, Linux musl, RISC-V qualification and Linux agent
  adapters are planned; this documentation update adds no runtime support.
- The current MCP implementation advertises `2024-11-05`; stable `2026-07-28`
  is the target for a separately qualified migration and matched CLI contract.
- Historical references to F05 and reproducibility below describe the shipped
  local manifest and deterministic packaging. They do not establish complete
  Repository Standards F05 acceptance, independent binary reproducibility or
  SLSA Level 3. Those qualification gaps remain open in the new tracks.

The planning entries above remain documentation reconciliation. The compiler
correction has its own execution and receiving gates; this entry does not
establish runtime, interoperability or physical-device qualification.

## [1.1.0] - 2026-12-28

### Added
- Multi-KVM drivers (`jetkvm`, `nanokvm`, `tinypilot`, `blikvm`) with shared conformance suite (`ipkvm/tests/conformance.rs`).
- Pure-Rust FIPS 180-4 SHA-256 certificate pinning (`ipkvm/src/tls.rs`) wired across all HTTP drivers and `kvmd` WebSocket transport.
- Cross-platform reproducible release tarballs (`scripts/deterministic_tar.py`), CycloneDX 1.5 SBOM with dependency graph (`scripts/generate_sbom.py`), F05 release contract (`scripts/generate_f05_contract.py`), `supply-chain-evidence.yml`, and `supply-chain-rust.yml` (`cargo-geiger`).
- Virtualized 802.1X + KVM container/VM testbeds (`testbed/kvm-sim/`, `testbed/8021x/`, `testbed/upstream/` Tier 1B Dockerfiles, `testbed/vm/setup_virtual_hw.sh --start-video`).
- Beyond-frontier `bench/` metrics (`p99`/`p999`, glass-to-glass breakdown, scenes, fault/chaos matrix, default-off OTel exporter).
- Fuzz seed corpora, ASan/UBSan ClusterFuzzLite, MSRV `1.85` + Miri CI, coverage/mutation workflows (`scripts/py_mutants.py`), Trivy/OpenGrep scans, and `docs/THREAT_MODEL.md`.
- Astral `ty` static type checking for `agent-plane/` and `bench/` and `ubuntu-26.04` CI runners (`#24`).
- Repository-standards parity files: `CHANGELOG.md`, `.pre-commit-config.yaml`, `codecov.yml`, and `ipkvm/rust-toolchain.toml`.
- Submitted upstream narrow issues + PRs to `gl-inet/glkvm` (`#185`/`#186` loopback DNS cleanup, `#187`/`#188` opt-in `agent-plane`).

### Fixed
- Upgraded `ipkvm` to Rust edition 2024 with `unsafe_code = "forbid"`, `zeroize` credential wiping, `O_NOFOLLOW`/`fstat` TOCTOU protection, and HTTP `Policy::none()` redirect refusal.
- Atomic `write_bytes_nofollow` (`O_NOFOLLOW`, `0o600`) in `agent-plane/agent-kvmd.py`, fast `/health` reads, and `screen --wake` via `/ws?stream=1`.
- Atomic `apply.sh`/`harden.sh` writes and 3-strike boot-loop guard in `S99glkvm-8021x`.
- Remediated OpenGrep, Trivy, zizmor `template-injection`, and CodeQL findings across workflows and scripts.

## [1.0.0] - 2026-12-28

### Added
- Agentic vs non-agentic efficiency benchmark suite (`bench/`, Tier A + Tier B) with sanitized RM1V2 baseline.
- Property-based testing (`ipkvm/tests/proptest_invariants.rs`), mutation testing improvements (`coords.rs`, `policy.rs`), and `ruff`/`shfmt` CI gates.
- CLI E2E tests (`ipkvm/tests/cli_e2e.rs`), fuzz smoke test (`ipkvm/tests/fuzz_smoke.rs`), native `cargo-fuzz` targets (`ipkvm/fuzz/`), and ClusterFuzzLite CI (`.clusterfuzzlite/`).
- CodeQL, OpenSSF Scorecard, zizmor, `cargo-deny`, dependency-review, and security-insights workflows.

### Fixed
- Stripped stale ConnMan loopback DNS entries in `S99glkvm-8021x` after `apply.sh`.
- Hardened MCP framing (`4 MiB` `Content-Length` cap), non-finite coordinate/crop guards, and TSV saturating arithmetic.
- Hardened `agent-kvmd.py` bearer-token comparison, `/tmp/` path containment, allowlists, percent-encoding, and non-blocking `asyncio.to_thread` I/O.
- Remediated CodeQL alerts (`py/path-injection`, `rust/hard-coded-cryptographic-value`) and Scorecard findings.

## [0.9.0] - 2026-12-27

### Added
- Dual-mode on-device `agent-plane/` (`agent-kvmd.py`, `agent-kvm`, `kvm-mode-ctl`) with `human`, `hybrid`, and `agent` modes.
- CapsLock guard, `wait-for-change --crop`, and `--record` support in `ipkvm`.
- `aws-lc-rs` TLS backend, `schema_version = 1` config, exit codes, paste/rate limits, `rust-audit`, and release CI.

## [0.3.0] - 2026-12-27

### Added
- `find-text`, `--grid` overlay, `wait-for-change`, `status --wake`, inline MCP images, `doctor`, and TLS DNS guard.

## [0.2.0] - 2026-12-24

### Added
- Rust multi-KVM CLI and stdio MCP server crate (`ipkvm/`, `MIT OR Apache-2.0`).

## [0.1.0] - 2026-12-24

### Added
- Reversible 802.1X / eduroam toolkit, dead-man's switch, watchdog, and hardening scripts for GL.iNet Comet IP-KVMs.
