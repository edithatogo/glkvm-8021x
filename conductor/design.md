# Design decisions and qualification boundaries

Status: accepted direction, implementation qualification pending.
Baseline: `367599d04a475047661376ee071dc552837526e6`; reviewed 29 December 2026.
Requirements: [MoSCoW](requirements.md). Delivery: [tracks](tracks.md).

## D1. Separate host, appliance and controlled-computer OSs

The host CLI/MCP is the first portability priority. The appliance plane gains
firmware/service adapters. The controlled computer continues to use standard
HDMI/USB/ATX interfaces. A Windows/macOS gateway is conditional future scope;
native desktop capture/control is a separate product decision.

```mermaid
flowchart TD
    H["Linux, macOS or Windows host"] --> C["CLI and MCP adapters"]
    C --> O["Typed operations and policy"]
    O --> V["Vendor network drivers"]
    O --> A["Optional appliance agent API"]
    A --> P["Capture, input and power providers"]
    A --> S["OS service and recovery adapter"]
    V --> K["Hardware KVM appliance"]
    P --> K
    S --> K
    K --> T["Controlled computer: HDMI, USB, ATX"]
```

This preserves existing drivers. The portable core owns leases, modes, typed
results and audit semantics. Adapters own service names, filesystems, IPC,
capture engines and credentials. Unsupported capabilities are explicit.
Comet/SysV remains the initial implementation; a second Linux adapter proves
the boundary before claiming broad portability. See [platform design](../docs/PLATFORM_SUPPORT.md).

## D2. One application contract, separate protocol adapters

Target MCP 2026-07-28 and version CLI/operation semantics independently.
Use shared typed operations beneath both entry points, with transport-specific
errors/lifecycle and an explicit legacy compatibility adapter. Evaluate the
official Rust SDK against MSRV, binary-size and platform constraints.
The current 2024-11-05 implementation remains labelled legacy until qualified.
See [matched contract and operation diagram](../docs/CLI_MCP_CONTRACT.md).

### D2a. Correct compiler support and apply the existing maintenance window

Decision revised before implementation on 29 December 2026 UTC: propose
Rust **1.99** as the development compiler floor, retaining the existing
`Cargo.lock`. Exact Rust 1.85.0 rejected ten locked packages in
[PR #78's original hosted check](https://github.com/edithatogo/glkvm-8021x/actions/runs/52566925169/job/162648682758).
Older successful jobs installed 1.85.1 but invoked unqualified Cargo; the
project's `stable` toolchain file takes precedence over that global default.
Their effective compiler was not recorded. Preserve those results and withdraw
the interpretation as verified 1.85 compatibility.

The locked package declarations establish a lower bound of 1.88, without a
successful 1.88 build. An initial reviewed 1.88 proposal at tree
`683072250c2700c1e84eb5d6f201ad665844d570` was never hosted, published or received.
The subsequent standards review confirmed the applicable
[existing policy](https://github.com/edithatogo/repository-standards/blob/17dd98be1b5e9851b19c79e0b6d622bd420e1992/registry/runtime-support-policy.json):
MSRV within two minor versions of current stable. Official stable
[1.101.0](https://github.com/rust-lang/rust/releases/tag/1.101.0) makes 1.99 the
oldest in-window choice at this observation. No consumer exception is recorded.
This policy requirement supersedes the unexecuted 1.88 proposal and explicitly
withdraws compiler support below 1.99 for this development branch. It is not a
claim that the code intrinsically requires 1.99 or a new SDK selection.

Keep the dependency graph and require exact `+1.99.0` locked checking and existing
tests on the final candidate before acceptance. The manifest changes only its
declared floor. Failed acceptance keeps a candidate unqualified; subsequent
corrective work must remain draft until its applicable gates pass. PR #78 was
automatically received despite failed additional gates, as recorded in the
[compiler adjudication](tracks/cli_mcp_contract_20261229/exact-msrv-qualification.md).
Receiving does not override those failures. No
ignored Rust-version checks, relaxed dependency policy or reduced tests are
permitted. The current-date window calculation does not establish ongoing drift
control or other runtime-policy compliance; reassess at each Rust stable update.

The next release must disclose the compatibility change and use an appropriate
new minor version; this increment does not retag or republish version 1.1.0.
Qualification remains scoped to the observed host, features and tests. Other
compiler/platform combinations, minimum operating-system runtimes and modern
MCP retain separate gates. See the [source-bound decision and acceptance](tracks/cli_mcp_contract_20261229/exact-msrv-qualification.md).

The first 1.99 candidate passed the exact compiler check and tests but exposed
newly applicable Clippy diagnostics and the existing fuzz image's older nightly.
Preserve those failures. Apply only the semantics-preserving lint suggestions
and the [dated builder decision](tech-stack.md#existing-fuzz-builder-compiler-maintenance),
then qualify the final source again. The builder override retains the immutable
image and existing bounded test configuration; it is not a supported-release
toolchain or a broader testing requirement.

The correction's exact 1.99.0, lint and builder checks subsequently passed at
received tree `43cfd299eef4ec7f701be391880e08a2349f3178`. PR-only mutation and
patch-coverage checks failed. The
[credential and modifier fixture increment](tracks/cli_mcp_contract_20261229/credential-metadata-contract.md)
addresses the observed assertions and coverage gaps without changing credential
precedence, the public interface or device-control capabilities.

### D2b. Qualify maintained clients using a bounded metadata fixture

For CM-M06/CM-M08, use the official Python SDK **1.30.0** and TypeScript
client **2.6.0** as test dependencies only. Keep the application Rust lock and
legacy protocol unchanged. The Linux x64 qualification environment selects
Python **3.14.11** and Node **24.24.0**; this does not extend the product's
runtime or platform support. Hash-lock Python wheels and npm packages, retain
licence declarations and explicitly inventory observed bundled source-map
labels. Neither inventory is a complete built-artifact SBOM.

Both probes require an explicit binary digest and empty configuration. Their
only protocol requests are legacy initialization, ping, two uncached complete
tool lists and `kvm_list_devices` with empty arguments. Child environments
contain no inherited user configuration or credential values. Bound request
time and process cleanup through the official clients, preserve diagnostics
only as fixed failure categories, and verify the binary digest again after
execution. Python checks advertised schemas against Draft 2020-12; the
TypeScript SDK's validator compiles schemas and validates results but disables
schema meta-validation upstream. These are distinct evidence scopes.

Use an inert local executable to test ordinary contract failures, timeout and
cleanup before qualifying the real binary. Reuse the existing Rust workflow,
lint gate and upstream audit action; preserve every existing gate and its
threshold. Test dependencies and audit tools have separate inventories: the
pinned audit action resolves its own `pip-audit` 2.x environment, whose actual
version and report must be retained without claiming a fully locked auditor.

The earlier unpublished maintained-client files were unavailable after the
workspace interruption. This increment has newly written fixtures, new
dependency observations and new test receipts; it does not reconstruct those
missing original bytes. Modern MCP, operational calls, other-host client
lifecycle, SDK adoption and release support remain separate requirements.

## D3. Qualify exact release bytes before publication

Build once per target, retain immutable artifacts, test those artifacts and
aggregate the declared target set. A single publishing job consumes accepted
bytes; it does not rebuild them. Use target-specific evidence and one complete
release manifest, avoiding shared per-matrix filenames and clobbering uploads.

```mermaid
flowchart TD
    SRC["Pinned source and toolchains"] --> B["Per-target builds"]
    B --> ART["Immutable artifacts and identities"]
    ART --> RUN["Packaged runtime checks"]
    ART --> INV["Per-target inventory and provenance"]
    RUN --> G["Aggregate verification gate"]
    INV --> G
    G -->|"complete evidence"| PUB["One authorised publisher"]
    G -->|"missing or failed"| HOLD["Hold with retained evidence"]
    PUB --> RECEIPT["Release readback and installation receipt"]
```

The existing local F05-named object is a legacy manifest. The original central
F05 v1 schema retains its six kinds; the existing additive native profile in
[#783](https://github.com/edithatogo/repository-standards/pull/783) addresses
native archives without changing that enum. It was received at
`598ee311a32e246cb1b0c467cfc9e1a3276ba7a4`. The [Q08 consumer adapter](tracks/release_evidence_20261229/native-profile-adoption.md)
reuses that exact verifier, the existing context validator and primary-target
registry. Its inert contract tests preserve all release holds; hosted execution
and protected receiving are recorded in [PR #76's receipt](tracks/release_evidence_20261229/native-profile-receiving-20261229.md).
Actual tag producer
adoption remains a separate gate. Reuse the central contract; do not create a
competing profile or label a binary tarball a Rust
source crate. Actual builder identity and independently verified subjects matter
more than a workflow's title. Deterministic tar metadata does not establish
repeatable binary builds. See [release evidence](../docs/RELEASE_VERIFICATION.md)
and the historical [standards gaps](../docs/REPOSITORY_STANDARDS_GAP.md).

## D4. Evidence types do not form an automatic promotion chain

```mermaid
flowchart TD
    REQ["Declared support claim"] --> HOST["Native host and packaged checks"]
    REQ --> PROTO["Simulator and upstream runtime checks"]
    REQ --> LAB["Owned-device qualification"]
    HOST --> REVIEW["Independent claim review"]
    PROTO --> REVIEW
    LAB --> REVIEW
    REVIEW -->|"all applicable gates pass"| SUPPORT["Scoped supported release"]
    REVIEW -->|"gap or contradiction"| OPEN["Pending or held claim"]
```

Compilation, QEMU, source-contract inspection, hosted execution and physical
operation each answer different questions. A native runner does not contain a
KVM board. GitHub Actions can coordinate lab work through a supported controller,
but untrusted PRs must not gain access to the lab or its credentials.

Physical recovery has a separate pass condition: independently observed human
access and expected service state after the approved recovery procedure.
Keep the historical RM1V2 failed-restoration record; add an adjudication and new
receipt instead of rewriting it. Missing benchmark observations remain missing.

## D5. Reuse standards selectively

Keep existing controls and their receiving checks while qualifying applicable
central producers. One owner per source/artifact inventory avoids duplicate
alert streams. A central completed track does not close this consumer's gate.
Medallion, graph retrieval and scientific model pipelines are not blanket
requirements for this software project. See the [maturity rubric](../docs/MATURITY.md).
