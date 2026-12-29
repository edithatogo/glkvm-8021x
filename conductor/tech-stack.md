# Tech Stack — `glkvm-8021x`

Reconciled on 29 December 2026 against implementation
[`398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a`](https://github.com/edithatogo/glkvm-8021x/tree/398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a).
The observed stack below is distinct from the proposed portability and protocol
work. Read [readiness](./readiness.json) before claiming a proposal is implemented.

## Observed component stack

| Component | Runtime and dependencies | Current scope |
| --- | --- | --- |
| Root 802.1X toolkit | POSIX `#!/bin/sh`; BusyBox `ash`; `wpa_supplicant`, `wpa_cli`, `udhcpc`, `iw`, `ip`, `iptables`/`ip6tables`, optional `jq` | Comet Buildroot 2024.02, Linux 6.1.x baseline; zero added runtime dependencies applies here |
| `ipkvm/` | Rust **edition 2024**, declared **MSRV 1.85**; `clap`, blocking `reqwest` with `rustls`/`aws_lc_rs`, `tungstenite`, `image`, `serde`, `toml`, `zeroize`; optional local Tesseract | Version 1.1.0; library/CLI and bespoke stdio JSON-RPC MCP; `MIT OR Apache-2.0` |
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

The proposed official Rust SDK route requires an explicit dependency and MSRV
decision: the reviewed `rmcp` release declares Rust 1.88, while this project
currently declares 1.85. No dependency or MSRV changes are made by this planning
update. Retaining the bespoke implementation remains conditional on owning and
qualifying all applicable protocol behavior.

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

The initial transport baseline retains the declared Rust 1.85 floor and existing dependencies; no SDK or toolchain change is authorised by this increment. The candidate SDK is `rmcp` 3.17.1 (declared Rust 1.88), evaluated only against an isolated stdio metadata fixture before any production integration. See [Q07 SDK decision](tracks/cli_mcp_contract_20261229/sdk-decision.md). The legacy advertised version is unchanged.

A separately recorded local observation uses the official Python SDK 1.29.0
against the hash-verified Linux x64 musl artifact with an explicit empty
configuration. Legacy negotiation, ping, stable discovery, schema checks and
empty device-list equivalence passed. This is neither an `rmcp` execution nor
modern/operational interoperability qualification. See the
[probe evidence](tracks/cli_mcp_contract_20261229/official-client-metadata.md).
