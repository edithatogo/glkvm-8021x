# Tracks Registry

---

- [x] **Track: Reversible 802.1X / eduroam toolkit, watchdog, hardening, and upstream submission**
  *Link: [./tracks/eduroam_hardening_20261224/index.md](./tracks/eduroam_hardening_20261224/index.md)*

- [~] **Track: Owner-requested maintenance**
  *Link: [./tracks/public_maintenance_20261228/index.md](./tracks/public_maintenance_20261228/index.md)*

- [x] **Track: Read-only public checks**
  *Link: [./tracks/public_checks_20261226/index.md](./tracks/public_checks_20261226/index.md)*

- [x] **Track: Rust multi-KVM CLI, `kvmd` driver, local OCR/vision, policy/audit, and stdio MCP server (`ipkvm/`)**
  *Link: [./tracks/ipkvm_core_mcp_20261224/index.md](./tracks/ipkvm_core_mcp_20261224/index.md)*

- [x] **Track: Agentic vision (`find-text`, `--grid`, `wait-for-change`), `status --wake`, inline MCP images, `doctor`, and TLS DNS guard (`v0.3.0`)**
  *Link: [./tracks/agentic_vision_v03_20261227/index.md](./tracks/agentic_vision_v03_20261227/index.md)*

- [x] **Track: `v1.0` readiness (`aws-lc-rs`, latest deps, `schema_version = 1`, guardrails, exit codes, `rust-audit`, release CI, `v0.9.0` RC)**
  *Link: [./tracks/v1_readiness_20261227/index.md](./tracks/v1_readiness_20261227/index.md)*

- [x] **Track: Dual-mode on-device `agent-plane/` + `ipkvm` `v0.9.1` (CapsLock guard, `wait-for-change --crop`, `--record`)**
  *Link: [./tracks/dual_mode_agent_plane_20261227/index.md](./tracks/dual_mode_agent_plane_20261227/index.md)*

- [x] **Track: Security hardening, CLI/Unix-socket E2E, Rust fuzzing/ClusterFuzzLite, and `repository-standards` alignment**
  *Link: [./tracks/security_fuzz_standards_20261227/index.md](./tracks/security_fuzz_standards_20261227/index.md)*

- [x] **Track: Property-based testing (`proptest`), mutation testing (`cargo-mutants`), `ruff`/`shfmt` CI, profiling, and CodeQL `#14`**
  *Link: [./tracks/assurance_mutants_proptest_profile_20261227/index.md](./tracks/assurance_mutants_proptest_profile_20261227/index.md)*

- [x] **Track: Agentic vs non-agentic IP-KVM efficiency benchmark (`bench/`, Tier A + Tier B)**
  *Link: [./tracks/kvm_efficiency_benchmark_20261228/index.md](./tracks/kvm_efficiency_benchmark_20261228/index.md)*

- [x] **Track: CI Astral `ty` typing & `ubuntu-26.04` runner upgrade (`#6`, `#20`, PR `#24`)**
  *Link: [./tracks/ci_ty_runners_20261228/index.md](./tracks/ci_ty_runners_20261228/index.md)*

- [x] **Track: Rust edition 2024, credential `zeroize`, TOCTOU & safety lints (`#7`, `#18`, PR `#25`)**
  *Link: [./tracks/rust_edition2024_hardening_20261228/index.md](./tracks/rust_edition2024_hardening_20261228/index.md)*

- [x] **Track: Virtualized 802.1X + KVM CI integration harness (`#8`)**
  *Link: [./tracks/ci_8021x_integration_harness_20261228/index.md](./tracks/ci_8021x_integration_harness_20261228/index.md)*

- [x] **Track: Zero-lockout survivability & optional TPM/SE key storage (`#9`)**
  *Link: [./tracks/resilience_zero_lockout_tpm_20261228/index.md](./tracks/resilience_zero_lockout_tpm_20261228/index.md)*

- [x] **Track: SLSA Level 3, reproducible builds & SBOM/attestation gating (`#10`)**
  *Link: [./tracks/release_slsa3_sbom_20261228/index.md](./tracks/release_slsa3_sbom_20261228/index.md)*

- [x] **Track: Expanded fuzzing, seed corpora, UBSan/LSan, Miri & state-machine properties (`#11`, `#19`)**
  *Link: [./tracks/assurance_fuzz_corpora_miri_20261228/index.md](./tracks/assurance_fuzz_corpora_miri_20261228/index.md)*

- [x] **Track: Beyond-frontier cross-device benchmarking, fault matrices & telemetry (`#12`–`#17`)**
  *Link: [./tracks/bench_beyond_frontier_20261228/index.md](./tracks/bench_beyond_frontier_20261228/index.md)*

- [~] **Track: Maximal testing strategy & multi-KVM container/VM testbed (PiKVM, GLKVM, JetKVM, NanoKVM, TinyPilot, BliKVM)**
  *Link: [./tracks/maximal_testing_kvm_testbed_20261228/index.md](./tracks/maximal_testing_kvm_testbed_20261228/index.md)*

- [x] **Track: Super-max defense-in-depth security hardening (redirect refusal, zeroize, TLS pinning, container/CI supply chain)**
  *Link: [./tracks/security_supermax_defense_20261228/index.md](./tracks/security_supermax_defense_20261228/index.md)*

- [x] **Track: Strict CI/lint (ruff, clippy pedantic) & additional test types (contract, negative-path, snapshot, property, mutation, bench-regression, extra linters)**
  *Link: [./tracks/strict_ci_test_types_20261228/index.md](./tracks/strict_ci_test_types_20261228/index.md)*

---

## Issue & Upstream Cross-Reference

| Repo | # | Type | State | Conductor Track |
| --- | --- | --- | --- | --- |
| `edithatogo/glkvm-8021x` | `#2` | Issue | OPEN | Dependency Dashboard (Renovate) — tracks `#6` / `ci_ty_runners_20261228` |
| `edithatogo/glkvm-8021x` | `#4` | Issue | CLOSED (PR `#23`) | Completed — `base64` 0.23 bump (`951d456`) |
| `edithatogo/glkvm-8021x` | `#5` | Issue | CLOSED (PR `#23`) | Completed — `zizmor-action` v0.9.2 (`951d456`) |
| `edithatogo/glkvm-8021x` | `#6` | Issue | CLOSED (PR `#24`) | [ci_ty_runners_20261228](./tracks/ci_ty_runners_20261228/index.md) |
| `edithatogo/glkvm-8021x` | `#7` | Issue | CLOSED (PR `#25`) | [rust_edition2024_hardening_20261228](./tracks/rust_edition2024_hardening_20261228/index.md) |
| `edithatogo/glkvm-8021x` | `#8` | Issue | CLOSED (PR `#26`/`#27`) | [ci_8021x_integration_harness_20261228](./tracks/ci_8021x_integration_harness_20261228/index.md) |
| `edithatogo/glkvm-8021x` | `#9` | Issue | CLOSED (PR `#26`) | [resilience_zero_lockout_tpm_20261228](./tracks/resilience_zero_lockout_tpm_20261228/index.md) |
| `edithatogo/glkvm-8021x` | `#10` | Issue | CLOSED (PR `#29`) | [release_slsa3_sbom_20261228](./tracks/release_slsa3_sbom_20261228/index.md) |
| `edithatogo/glkvm-8021x` | `#11` | Issue | CLOSED (PR `#25`/`#26`) | [assurance_fuzz_corpora_miri_20261228](./tracks/assurance_fuzz_corpora_miri_20261228/index.md) |
| `edithatogo/glkvm-8021x` | `#12`–`#17` | Issues | CLOSED (PR `#32`) | [bench_beyond_frontier_20261228](./tracks/bench_beyond_frontier_20261228/index.md) |
| `edithatogo/glkvm-8021x` | `#18` | Issue | CLOSED (PR `#25`) | [rust_edition2024_hardening_20261228](./tracks/rust_edition2024_hardening_20261228/index.md) |
| `edithatogo/glkvm-8021x` | `#19` | Issue | CLOSED (PR `#26`) | [assurance_fuzz_corpora_miri_20261228](./tracks/assurance_fuzz_corpora_miri_20261228/index.md) |
| `edithatogo/glkvm-8021x` | `#20` | Issue | CLOSED (PR `#24`) | [ci_ty_runners_20261228](./tracks/ci_ty_runners_20261228/index.md) |
| `edithatogo/glkvm-8021x` | `#21` | Issue | CLOSED (PR `#23`) | Completed — `bench/baselines/` privacy regression fixture (`951d456`) |
| `edithatogo/glkvm-8021x` | `#8`, `#11`, `#12`–`#17`, `#19` | Coordination | OPEN | [maximal_testing_kvm_testbed_20261228](./tracks/maximal_testing_kvm_testbed_20261228/index.md) — coverage, mutation & multi-KVM container/VM conformance |
| `gl-inet/glkvm` | `#183` | Issue | OPEN | [eduroam_hardening_20261224](./tracks/eduroam_hardening_20261224/index.md) |
| `gl-inet/glkvm` | `#184` | PR | OPEN (`MERGEABLE`) | [eduroam_hardening_20261224](./tracks/eduroam_hardening_20261224/index.md) |
| `gl-inet/glkvm` | `#185` / `#186` | Issue / PR | OPEN | [resilience_zero_lockout_tpm_20261228](./tracks/resilience_zero_lockout_tpm_20261228/index.md) — atomic stale loopback DNS cleanup |
| `gl-inet/glkvm` | `#187` / `#188` | Issue / PR | OPEN | [dual_mode_agent_plane_20261227](./tracks/dual_mode_agent_plane_20261227/index.md) — opt-in dual-mode `agent-plane` |
| `GLiNet-Community-Scripts/Issues` | `#2` | Issue | OPEN | [eduroam_hardening_20261224](./tracks/eduroam_hardening_20261224/index.md) |

---
