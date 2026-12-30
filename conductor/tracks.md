# Tracks Registry

## Qualification reconciliation — 29 December 2026

Planning authority: [MoSCoW requirements](requirements.md),
[Mermaid design](design.md), [readiness](readiness.json) and
[platform targets](platform-targets.json).
Supporting assessments: [maturity](../docs/MATURITY.md),
[platforms](../docs/PLATFORM_SUPPORT.md),
[CLI/MCP contract](../docs/CLI_MCP_CONTRACT.md) and
[Repository Standards](../docs/REPOSITORY_STANDARDS_GAP.md).

The following tracks hold the new assessment and qualification work. Their
in-progress status includes planning; it does not imply completed runtime
implementation or accepted evidence.

- [~] **Track: Maturity alignment, evidence reconciliation and completion criteria**
  *Link: [maturity_alignment_20261229](./tracks/maturity_alignment_20261229/index.md)*

- [~] **Track: Cross-platform CLI/MCP distribution, Linux agent adapters and enterprise lifecycle (Q06/Q09)**
  *Link: [platform_support_20261229](./tracks/platform_support_20261229/index.md)*

- [~] **Track: Stable MCP 2026-07-28 migration and matched versioned CLI/application contract**
  *Link: [cli_mcp_contract_20261229](./tracks/cli_mcp_contract_20261229/index.md)*

- [~] **Track: Release evidence, Repository Standards F05 reconciliation and binary reproducibility**
  *Link: [release_evidence_20261229](./tracks/release_evidence_20261229/index.md)*

### Received increments — 29 December 2026

Reconciliation base: `6f7f4a05c502717c0b7c523d900e4347d7b9ec8b`.
[Q02 receiving evidence](tracks/public_maintenance_20261228/receiving-receipt-20261229.md)
and the [Q08 coverage boundary](tracks/maturity_alignment_20261229/coverage-boundary-20261229.md)
record the exact observed and pending scopes.

| PR | Received commit | Scope retained |
| --- | --- | --- |
| [#68](https://github.com/edithatogo/glkvm-8021x/pull/68) | `0c64726701e7c44a4fd85f479a4d7debc0e1d1ca` | Read-only Conductor coherence; bounded owner preview verified separately |
| [#65](https://github.com/edithatogo/glkvm-8021x/pull/65) | `4919b5be2bff843e0bad85f0060b20b41079e18e` | Legacy stdio transport baseline; modern contract qualification open |
| [#67](https://github.com/edithatogo/glkvm-8021x/pull/67) | `58995387f85812a3adc38ff1a5dca6a42592a91e` | Historical qualification/reporting correction; physical/runtime evidence open |
| [#69](https://github.com/edithatogo/glkvm-8021x/pull/69) | `f00c3e0d1ab9dbd1b5e183dba610adbb7c3ee65f` | Inert host/archive evidence; native, musl and lifecycle acceptance open |
| [#66](https://github.com/edithatogo/glkvm-8021x/pull/66) | `4666aa83258e18f0a5b8bd39e7b575c453ef44a4` | Held release staging; final Codecov 96.75%, release qualification open |
| [#70](https://github.com/edithatogo/glkvm-8021x/pull/70) | `ab31508bffe2914f4b84950fbeff9e2a9739c151` | First shared device-list contract; full modern MCP and remaining operations open |
| [#72](https://github.com/edithatogo/glkvm-8021x/pull/72) | `d7e3fe3de2293889570282b065ae8c5cf271abc9` | Coverage publication boundary, exact report transport, fixture-test correction and source-bound ledger reconciliation; broader Q08 remains open |
| [#71](https://github.com/edithatogo/glkvm-8021x/pull/71) | `6f7f4a05c502717c0b7c523d900e4347d7b9ec8b` | Eight-target locked native build/startup and one legacy plus five matched-list tests; remaining Q06/Q07/Q08/Q09 qualification open |

#69's received head retains the observed Codecov result **88.14% against 90%**.
The nine-test correction and four-test coverage publication boundary received
in #72 from tested head `832ab97e7ff67e8c41b226da31ea1359ce8c60be`, with matching
received tree `185bec4cf3526300517d87688a6dccdf65348a27`, actual uploads from both
publishers, six passing Conductor audits and **97.50% against 90%** patch
coverage. The first #72 audit failure remains in the receipt history.
Repository Standards
[#774](https://github.com/edithatogo/repository-standards/pull/774), received at
`861502242835c78fec6c8c0c702658ad7504b71a`, supplies held metadata assessment
only; native-profile [#761](https://github.com/edithatogo/repository-standards/issues/761)
remains open. Q03–Q10 remain unqualified at their runtime/physical/release scope.

The original #66 83.41%/90% failure remains part of the receipt history; its
final tested head `8bdfef7de8438763abe72eb1f625937772624201` passed at 96.75%.
This correction does not close Q08. #70 received tested head
`144fc27a754499b63504f018a3764edc1d1b8ad8` with 25 successful checks, Codecov
98.51%, and 55 passing Rust tests including all five device-list contract tests.
Its earlier pending observation is retained in the [operation receipt](tracks/cli_mcp_contract_20261229/device-list-contract.md).
Full modern MCP and other-operation qualification remain open. #71 received
reviewed head `96a0e60479ff27fa174cccc3a9d2130fb96d9bc8` through checkout `2ccfa972dee6ea892ef55024a4d1d1a7e6e5794c`
with matching received tree `2a2ad5c5f4c364bdbd77ad20927bd5d9bf91db4c`. Native run
`52516287502` passed all eight targets; independent review verified every ZIP
and executable digest, 72 source bindings and 75 final log digests. Both musl
executables are static ELF. The [final native receipt](tracks/platform_support_20261229/native-platform-final-receipt-20261229.json)
retains the bounded scope; complete runtime, minimum-runtime, lifecycle,
reproducibility and release acceptance remain open. Earlier legacy-only run
`52512290063` at `ef9aaa23d1a80344641d0319856d67cc46cb9601`, Windows failure
`52514984027` / `162470008055`, and fixed-head
run `52515505899` with seven passes and one cancellation remain historical
observations. Final Codecov was 97.31%/90%, with 35 successful checks and two
skips; no failed, neutral or pending checks remained.

### Later received offline and native increments — reconciled 30 December 2026

Source inspected: `e51b1cbc32897c55e0cef298d4f29d6c1a28c152`.
The earlier table and its failures retain their original reconciliation scope.
The following received records complete its offline/platform follow-through;
the [readiness register](readiness.json) remains the programme authority.

| PR | Received commit | Bounded received scope and original evidence |
| --- | --- | --- |
| [#73](https://github.com/edithatogo/glkvm-8021x/pull/73) | `398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a` | Historical native/coverage/receiving documentation snapshot |
| [#74](https://github.com/edithatogo/glkvm-8021x/pull/74) | `c82db17943b689f7c6de5bdfbc7da6a758c69d10` | Recovery intake, benchmark analysis, exact checker/source evidence and documentation; [original receiving record](tracks/maturity_alignment_20261229/assurance-followthrough-20261229.md) |
| [#75](https://github.com/edithatogo/glkvm-8021x/pull/75) | `07e3b630781e3b1614da69cd917bd5c110457888` | Legacy request-shape validation and all eight hosts' three stdio plus five list tests; [candidate archive verification](tracks/platform_support_20261229/native-request-shape-receipt-20261229.json) |
| [#76](https://github.com/edithatogo/glkvm-8021x/pull/76) | `2b52f17b0f0db37dbca79806488268fb87b97b29` | Offline native-profile consumer adapter and bounded Windows build-profile correction; [hosted and receiving evidence](tracks/release_evidence_20261229/native-profile-receiving-20261229.md) |

The original #74 spelling failure, #75 formatter failure and separate
receiving-main macOS DNS failure remain in their linked records. The prior
six matching/two mismatched Windows executable comparison also remains
distinct from #76's eight matching pairs at one identical source tree.
These observations do not establish independent release reproducibility.

The offline adapter uses received Repository Standards
`598ee311a32e246cb1b0c467cfc9e1a3276ba7a4`. Actual native release production,
immutable transport, built inventory, provenance, minimum runtime, package
lifecycle, physical observations and support acceptance remain open. This
documentation reconciliation supplies no new execution or artifact verification.

### Historical qualification clarification

The existing records below preserve completed implementation history. At the
reviewed source `367599d04a475047661376ee071dc552837526e6`, published binary
packages cover Linux x86-64 GNU and macOS ARM64; the MCP runtime advertises
`2024-11-05`. The modern MCP target and other primary packages remain pending.

The historical release track's title and completed tasks record local manifest,
attestation and deterministic-packaging work. The `.f05.json` file does not yet
establish the central F05 contract, and deterministic archive metadata does not
establish independently reproducible binaries or SLSA Level 3. The release
evidence successor owns those open qualification requirements without deleting
or reinterpreting the prior receipts.

## Existing implementation and maintenance tracks

---

- [x] **Track: Reversible 802.1X / eduroam toolkit, watchdog, hardening, and upstream submission**
  *Link: [./tracks/eduroam_hardening_20261224/index.md](./tracks/eduroam_hardening_20261224/index.md)*

- [x] **Track: Owner-requested maintenance — bounded preview and read-only Conductor coherence**
  *Link: [./tracks/public_maintenance_20261228/index.md](./tracks/public_maintenance_20261228/index.md)*
  *Accepted scope: source-bound preview and received context audit; branch/PR publication remains unexecuted and unqualified.*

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
