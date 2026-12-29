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
