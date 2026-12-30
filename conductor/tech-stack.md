# Tech Stack — `glkvm-8021x`

Reconciled on 29 December 2026 against implementation
[`398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a`](https://github.com/edithatogo/glkvm-8021x/tree/398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a).
The observed stack below is distinct from the proposed portability and protocol
work. Read [readiness](./readiness.json) before claiming a proposal is implemented.

## Observed component stack

| Component | Runtime and dependencies | Current scope |
| --- | --- | --- |
| Root 802.1X toolkit | POSIX `#!/bin/sh`; BusyBox `ash`; `wpa_supplicant`, `wpa_cli`, `udhcpc`, `iw`, `ip`, `iptables`/`ip6tables`, optional `jq` | Comet Buildroot 2024.02, Linux 6.1.x baseline; zero added runtime dependencies applies here |
| `ipkvm/` | Rust **edition 2024**; declared compiler floor **1.99**, exact Linux x64 check and tests passed at received PR #78; additional assurance gates failed; `clap`, blocking `reqwest` with `rustls`/`aws_lc_rs`, `tungstenite`, `image`, `serde`, `toml`, `zeroize`; optional local Tesseract | Version 1.1.0; library/CLI and bespoke stdio JSON-RPC MCP; `MIT OR Apache-2.0` |
| `agent-plane/` | POSIX service/install/controller scripts and Python 3.12; `aiohttp`, Pillow, Unix sockets and `ustreamer-dump` shared-memory capture | Comet-specific SysV/cron, `/userdata` and service integration; human/hybrid/agent modes |
| `bench/` | Python 3.12+ measurement and report code, existing Tier A/B and layered suites | Mock, simulator and recorded device measurements; optional external tools have separate capability states |
| `testbed/` | Python simulators, Docker Compose, SHA-pinned upstream source snapshots, Lima/QEMU and Linux virtual hardware tools | Protocol/source-contract/guest layers, with physical qualification separate |

`scripts/` implements deterministic packaging, Cargo.lock inventory, local
release manifest generation, regression checks and supporting tooling. The
existing local manifest is not yet the complete central F05 schema, and the
source-lock SBOM is not verified target-specific built inventory. See the
[standards assessment](../docs/REPOSITORY_STANDARDS_GAP.md).

## Actual protocol and platform baseline

The bespoke MCP implementation advertises **2024-11-05** and accepts newline
JSON plus a separate auto-detected `Content-Length` framing path. The
[matched CLI/MCP target contract](../docs/CLI_MCP_CONTRACT.md) instead selects
stable **2026-07-28**, using a pinned specification snapshot and a separately
versioned shared operation/CLI contract. Changing an advertised date cannot
establish conformance.

The proposed official Rust SDK route still requires a dependency and measured
compatibility decision. The reviewed `rmcp` release declares Rust 1.88. The
separate compiler correction below responds to this repository's existing
locked dependencies; it does not adopt or qualify that SDK. Retaining the
bespoke implementation remains conditional on owning and qualifying all
applicable protocol behavior.

Version 1.1.0 published x86-64 Linux GNU and ARM64 macOS artifacts. Received
PR #71 adds eight-target native build/startup and bounded metadata contracts
across Linux GNU/musl, Windows and macOS. Full runtime, package lifecycle and
production support remain open. RISC-V, ARMv7 and conditional routes remain
proposals in [platform support](../docs/PLATFORM_SUPPORT.md) and
[platform-targets.json](./platform-targets.json). Rust compiler target support
does not establish this dependency graph's or appliance firmware's support.

## Existing validation and automation

- Shell: `sh -n`, `shellcheck -s sh`, `shfmt` and `./test.sh`.
- Rust: format, Clippy, nextest/doctests, MSRV check and selected Miri checks;
  shared Cargo audit and deny policy; unsafe code forbidden in this crate.
- Python: Ruff, type checks and unit/property suites using existing fixtures;
  runtime dependencies and optional capabilities differ between components.
- Coverage: Rust has an enforced **50% line floor**; Python reports coverage
  without a numeric floor in the inspected workflow. Component-aware improvement
  targets must be declared and measured, not inferred from a generic 80% goal.
- Existing specialist workflows include CodeQL, Scorecard, zizmor,
  privacy/secrets, configuration scanning, fuzzing and mutation jobs. Their
  existence is inventory, not evidence that every workflow ran on every commit.
  This planning update does not dispatch or broaden them.
- GitHub Actions references are full-SHA pinned, with top-level `contents: read`.
  Release builds currently select floating Rust `stable`; immutable release
  toolchain qualification remains open. Received #66 separates staged build,
  aggregate verification and a failing publication hold; received #72 separates
  coverage producers from authenticated report publication.
- Conductor uses the official submodule at
  `7a5c560a4fdf5297be58594cc37527eb12790272`. The received read-only audit checks
  gitlink/lock/loaded-context coherence for six tracks. Changes still require
  their own update qualification; no agent execution is implied by the audit.

## Proposed architecture changes

The [design](./design.md) introduces shared typed operation semantics behind
CLI/MCP adapters, appliance backend/OS/service adapters, and complete release
artifact handoff. It keeps the three OS boundaries separate. No general desktop
control agent, mobile daemon or firmware-independent installer is implemented
by this document.

Use [MoSCoW requirements](./requirements.md) to select the next bounded work
package, [workflow](./workflow.md) for validation and receiving, and the
[maturity rubric](../docs/MATURITY.md) for the exact evidence required before
promoting a capability. Consumer adoption of a central standards producer is
separate from that producer's own completed checks.

## Q07 SDK decision (29 December 2026)

The historical initial transport baseline retained the then-declared Rust 1.85
floor and existing dependencies. Its green job did not record the effective
Cargo compiler. The candidate SDK remains `rmcp` 3.17.1 (declared Rust 1.88),
evaluated only against an isolated stdio metadata fixture before production
integration. See [Q07 SDK decision](tracks/cli_mcp_contract_20261229/sdk-decision.md).
The legacy advertised version is unchanged.

### Compiler correction selected before implementation

Exact 1.85.0 failed against the committed lock in PR #78. The reviewed 1.88
lower-bound proposal was not hosted or received. Subsequent reconciliation of
the existing Repository Standards N-2 policy selects the development
floor of **1.99**, against official stable **1.101.0** observed on 29 December
2026 UTC. No exception is recorded. Preserve all dependency identities and use
explicit `+1.99.0` for locked checking and existing tests.

The final candidate requires hosted evidence, independent review and ordinary
protected receiving; package `--all-targets` does not mean all eight platforms.
This withdraws development compiler support below 1.99 and requires a disclosed
minor-version change at the next release. Existing tags, publication holds and
the floating development `stable` toolchain file remain unchanged. Recheck the
window at each stable update; this observation does not qualify other runtimes
or continuous drift control. See [D2a](design.md#d2a-correct-compiler-support-and-apply-the-existing-maintenance-window)
and the [exact compiler record](tracks/cli_mcp_contract_20261229/exact-msrv-qualification.md).

The exact Linux x64 1.99.0 check and 57 tests passed for received PR #78 at
tree `43cfd299eef4ec7f701be391880e08a2349f3178`, retaining the lock. The PR was
automatically received while additional mutation and patch-coverage acceptance
failed. Compiler execution evidence is established for those bytes; complete
increment acceptance remains open and does not transfer to later changes.

A separately recorded local observation uses the official Python SDK 1.29.0
against the hash-verified Linux x64 musl artifact with an explicit empty
configuration. Legacy negotiation, ping, stable discovery, schema checks and
empty device-list equivalence passed. This is neither an `rmcp` execution nor
modern/operational interoperability qualification. See the
[probe evidence](tracks/cli_mcp_contract_20261229/official-client-metadata.md).

### Maintained official-client metadata qualification

The separate [maintained-client metadata fixture](tracks/cli_mcp_contract_20261229/official-clients/README.md)
selects official `mcp==1.30.0` and `@modelcontextprotocol/client==2.6.0` as
test-only dependencies on Linux x64, Python 3.14.11 and Node 24.24.0. It does
not add an SDK or runtime dependency to `ipkvm`. Its wheel/npm hash locks,
declared licences and observed bundle labels are recorded separately from
the application graph. The current official-client scope remains legacy
metadata and an empty device list; full Q07 acceptance is unchanged. See
[D2b](design.md#d2b-qualify-maintained-clients-using-a-bounded-metadata-fixture).

### Existing fuzz-builder compiler maintenance

Decision recorded before the builder edit: retain the immutable base image and
select `nightly-2026-12-28` explicitly for the existing ClusterFuzzLite job.
Its previous 1.91 nightly cannot build the declared 1.99 package. The inspected
current upstream image still selects the old nightly, so an image refresh alone
does not resolve the failure. The dated official distribution manifest has
SHA-256 `f68231bd0f8ea92e39d76885e460ec6a056c1f446e8be17bf5268def5aa3f679`
and declares Rust 1.103.0-nightly with the required host components and
`rust-src` available. Install that toolchain without self-updating Rustup and
record actual manager/compiler/Cargo versions. Manifest availability is not a
successful container build.

This maintenance keeps the existing targets, sanitizer, flags, time limits,
permissions and action pins. It does not change the stable support floor or
activate an additional test campaign. Hosted build compatibility and the
existing bounded checks passed for PR #78 with the selected nightly; this is
separate from the failed mutation and patch-coverage gates. Its dated record
retains the pre-existing transitive mutable action image and the absence of
independent manifest-checksum enforcement during installation. Full immutable
build provenance remains unqualified.
