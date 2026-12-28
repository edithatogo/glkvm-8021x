# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Conductor track cross-references for open GitHub issues (`#6`–`#20`) and upstream PRs/issues.
- Astral `ty` static type checking for `agent-plane/` and `bench/` and `ubuntu-26.04` CI runners (`#24`).
- Repository-standards parity files: `CHANGELOG.md`, `.pre-commit-config.yaml`, `codecov.yml`, and `ipkvm/rust-toolchain.toml`.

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
