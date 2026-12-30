# Upstream contribution and distribution strategy

Status: **central contract contributions active; vendor proposals and distribution qualification pending**.
Reviewed on 29 December 2026. This document implements the planning portion of
Q10 and supplies upstream dependencies for Q06/Q07 and standards alignment.
See [Conductor](../../conductor/tracks.md),
[CLI/MCP contract](../CLI_MCP_CONTRACT.md) and the
[existing-submission register](README.md).

## Recommendation

Upstream collaboration is useful where it improves a maintained interface,
adds a reusable fixture or provides a supported installation path. Prioritize
existing GLKVM submissions, vendor API compatibility evidence, the Repository
Standards native-binary contract work and verified distribution packages.
Submission, acceptance, release and downstream adoption are separate outcomes.

There is no per-vendor submission quota. First check whether upstream already
supports the needed behaviour. A correction to this project's driver often
belongs here rather than in a vendor's firmware repository.

## Material changes in the upstream landscape

JetKVM's [release 0.5.12](https://github.com/jetkvm/kvm/releases/tag/release/0.5.12),
published 10 December 2026, already supplies an MCP server and API tokens. Its
release notes also describe integration with OS Services 0.4.7 installed on the
controlled computer. Prefer compatibility with those maintained interfaces
over a second device daemon. An OS Services application on the controlled
computer has different boot/availability constraints from an out-of-band KVM.

NanoKVM source at
[`432e8505082d8df0ab6effc385692e67c1bd7d35`](https://github.com/sipeed/NanoKVM/tree/432e8505082d8df0ab6effc385692e67c1bd7d35/server/service/mcp)
contains an MCP service and tests. Source presence does not prove deployment
on a user's device. NanoKVM has separate full-image and application release
streams: the reviewed [release listing](https://github.com/sipeed/NanoKVM/releases)
includes application 2.5.4 and image v1.4.3, as well as a rolling prerelease.
Compatibility records must name the hardware model, image version, application
version and exact source; do not collapse these into one ambiguous firmware label.

These observations support a capability-discovery adapter architecture. Extend
the common agent-plane contract only where a vendor's existing interface cannot
meet a documented requirement, and keep native provider/service integration
explicit.

## Preserve existing GLKVM submissions

The GitHub PR API was checked for all three submissions. They remain open and
unmerged. The API reported them mergeable at review time; this is neither a
review approval nor a prediction of merge.

| PR | Observed head | Submitted scope | Evidence to retain or add |
| --- | --- | --- | --- |
| [#184](https://github.com/gl-inet/glkvm/pull/184) | `381d609a100fde6863c32383c30ca297a745ecf1` | Reversible 802.1X setup/watchdog contribution | Preserve its declared firmware and lease-renewal observation and its explicit untested cold-boot/recovery paths |
| [#186](https://github.com/gl-inet/glkvm/pull/186) | `8616e25a5c46529aad40e4566efdb4426c02f212` | Optional stale DNS cleanup helper | Preserve narrow local test evidence and reported hardware timing observation; qualify later changes separately |
| [#188](https://github.com/gl-inet/glkvm/pull/188) | `fcd58b9916898bd38ab64c6f02ae0e760d513fd3` | Optional human/hybrid/agent control plane | Preserve submission-era checks and reported measurements; bind any recovery qualification to an exact new source/firmware receipt |

Do not copy later standalone-repository results into an upstream PR as if they
tested its older head. Compare source and dependencies, state the difference,
and supply a new receipt when the relevant candidate is tested. Hardware
statements above are reports in the submitted PR bodies, not independently
repeated observations from this review.

## Candidate vendor contributions

The following are concrete proposal outlines, not assertions that upstream
currently has a defect. Duplicate searching and ordinary qualification against
each then-current upstream head remain submission prerequisites.

### PiKVM: document status/capture semantics with a reusable fixture

**Candidate title:** `docs(test): describe status and capture capability fixtures`.
Target [pikvm/kvmd](https://github.com/pikvm/kvmd) only for changes directly
related to that daemon. Its
[README](https://github.com/pikvm/kvmd/blob/14a84c782b33fd6f9ab69da97f62947224185d34/README.md)
routes broader product requests to `pikvm/pikvm`.

The issue outline would identify the client use case, exact daemon revision,
supported status fields and how an unavailable field is represented. Offer a
small fixture and documentation example for normal signal, absent signal and
optional HID indicators. A PR would add or clarify that fixture using the
project's existing test style, without imposing this repository's API names.
Required evidence: upstream source mapping, relevant tests, adapter conformance
and any physical observations separately labelled. If existing documentation
already specifies the behaviour, update the local client instead.

### JetKVM: qualify existing MCP/API and OS Services capabilities

**Candidate title:** `docs(test): cover native MCP capability and capture-source semantics`.
Target [jetkvm/kvm](https://github.com/jetkvm/kvm), or its documentation project
when maintainers prefer a docs-only change.

The outline should compare the released MCP/API interface with the local
driver's assumptions and describe which operations use the KVM capture path
versus optional OS Services. Offer a minimal documented capability example and
one relevant ordinary fixture. Required evidence: exact release/source,
redacted transcripts from an inert test setup, current upstream tests and
accurate host-service prerequisites. Do not propose adding MCP as a new feature.

The reviewed [README](https://github.com/jetkvm/kvm/blob/d2d243fe2c07fdb148ef665ff4ed6e732a522f82/README.md)
asks for firmware and platform details. The
[feature form](https://github.com/jetkvm/kvm/blob/d2d243fe2c07fdb148ef665ff4ed6e732a522f82/.github/ISSUE_TEMPLATE/feature.yml)
asks contributors to check existing documentation and roadmap first.
[DEVELOPMENT.md](https://github.com/jetkvm/kvm/blob/d2d243fe2c07fdb148ef665ff4ed6e732a522f82/DEVELOPMENT.md)
contains distinct local and hardware testing procedures; use only the relevant
procedure and retain its actual scope.

### NanoKVM: version and qualify the RISC-V compatibility fixture

**Candidate title:** `docs(test): bind headless-client fixtures to model, image and app versions`.
Target [sipeed/NanoKVM](https://github.com/sipeed/NanoKVM).

The outline should name the Cube/PCIe or other model, full-image version,
application version, toolchain/libc and API/MCP source revision. Offer a small
fixture for the already-supported status/capture operations and a build record
that distinguishes cross-compilation, QEMU execution and physical execution.
Required evidence: exact model-specific interface and dependency mapping,
relevant upstream component tests and an explicit list of hardware paths not
covered by emulation. This is a concrete reason to maintain a RISC-V lane,
without claiming QEMU reproduces the capture hardware.

The reviewed [README](https://github.com/sipeed/NanoKVM/blob/432e8505082d8df0ab6effc385692e67c1bd7d35/README.md)
requests small focused PRs and directs backend validation to the target
toolchain or device. It documents an x86-64 builder image and emulation on
Apple Silicon; that development route is not itself native RISC-V evidence.

### TinyPilot: clarify optional status fields and capture outcomes

**Candidate title:** `docs(test): record headless status and capture response examples`.
Target [tiny-pilot/tinypilot](https://github.com/tiny-pilot/tinypilot).

The outline should establish which current API fields a headless client can
rely on, including whether resolution or keyboard indicators are absent,
unknown or available. Propose documentation and an ordinary response fixture
before adding new endpoints. Required evidence: exact API/source version,
relevant local development tests and, if claimed, device checks. The proposal
must not treat the local simulator's invented fields as an upstream contract.

Its [contribution guide](https://github.com/tiny-pilot/tinypilot/blob/75d8d96e6a6a6fe0cf660290b1caa48ce1d9fbee/CONTRIBUTING.md)
allows small changes as PRs directly, but asks for an issue before changes over
100 lines or three hours of work. Follow that threshold and the upstream CI
requirements rather than creating both an issue and a PR automatically.

### BliKVM: document its native server contract

**Candidate title:** `docs(test): add a versioned status and snapshot capability fixture`.
The code target is
[blikvm/blikvm-web-server](https://github.com/blikvm/blikvm-web-server), which
is the source repository used by this project's upstream testbed.

The outline should trace the actual server routes and distinguish native
BliKVM behaviour from the local driver's shared `kvmd` assumptions. Offer a
small documented fixture and corresponding adapter test. Required evidence:
exact upstream route/response source, relevant Jest tests and model/firmware
scope. Do not demand compatibility with a different vendor's API without
first discussing a clear maintainer benefit. The
[README](https://github.com/blikvm/blikvm-web-server/blob/cecede74ebe75239576c5eebf2eed7c4003a26fa/README.md)
documents code conventions, commit style and testing; no broader contribution
acceptance promise is inferred from it.

## Shared upstream work

### Repository Standards: native binary release evidence

**Existing issue:** [Repository Standards #761](https://github.com/edithatogo/repository-standards/issues/761).
The original schema gap was verified at standards source
`2507ec6f847e2bcc9f5dc44159b15a47c08c90c5`: the
[F05 schema](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/schemas/release-supply-chain-v1.schema.json)
has six artifact categories and no native executable archive category.
The [standard](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/release-supply-chain-standard.md)
describes `rust_crate` as a Rust crate. A compiled executable tarball must not
be mislabelled as a crate to make validation pass.

The existing F05 owner has received [#758](https://github.com/edithatogo/repository-standards/pull/758)
at `92aa80d788a9540748f2e43c31e58a4ec2008436`, held native metadata intake
[#774](https://github.com/edithatogo/repository-standards/pull/774) at
`861502242835c78fec6c8c0c702658ad7504b71a`, and expected-context validation
[#779](https://github.com/edithatogo/repository-standards/pull/779) at
`535380b9da2579ac0a49961c3d9e6cb6bccc5e0d`. These received contracts do not
establish complete native release evidence or grant publication authority.

The additive native profile was independently reviewed and received through
[#783](https://github.com/edithatogo/repository-standards/pull/783) at
`598ee311a32e246cb1b0c467cfc9e1a3276ba7a4`. Required checks and the 4,829-test
hosted policy run passed, with 140 skips and no failures or errors. Its
[versioned contract](https://github.com/edithatogo/repository-standards/blob/598ee311a32e246cb1b0c467cfc9e1a3276ba7a4/docs/native-binary-release-profile.md)
binds supplied archive/member, inventory, licence and audit bytes and reconciles
the exact target set. The closed named native profile preserves the default
F05 v1 schema and its six artifact kinds; no old-kind relabelling or change to
that enum is required. This is bounded offline acceptance.

The bounded local offline adapter was subsequently received in
[GL PR76](https://github.com/edithatogo/glkvm-8021x/pull/76) at
`2b52f17b0f0db37dbca79806488268fb87b97b29`. Its
[source-bound receiving record](../../conductor/tracks/release_evidence_20261229/native-profile-receiving-20261229.md)
records the exact producer `598ee311a32e246cb1b0c467cfc9e1a3276ba7a4`, ten
inert adapter tests, independent review and hosted integration. This corrects
the earlier pending-consumer interpretation for that offline scope. The
historical intake and original receiving records remain unchanged.

Continue the existing #761 work package and reuse its central contract. Actual
native release production and consumer transport/profile/aggregate binding,
producer-qualified built inventory/licences, independently verified provenance
and rebuilds remain engineering prerequisites. Supplied-byte consistency does
not establish a complete built-artifact SBOM. The two-target held tag staging
remains separate from the received offline adapter; publication and support
holds remain. This reconciliation reads received records available at
`e51b1cbc32897c55e0cef298d4f29d6c1a28c152`; it makes no new upstream issue-state,
hosted transport or production-acceptance observation.

### Repository Standards: reconcile existing enrollment

**Candidate issue/PR:** `registry: reconcile glkvm component profile and receiving receipts`.
The current
[registry](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/registry/repositories.json)
already includes this repository under `generic-software`, with
`release_maturity` and `canonical_status` both `review_required`, a `baseline`
supply-chain profile, required verification receipts and `detect_and_issue`
managed-file mode. Do not create a duplicate enrollment.

The outline should compare the registered profile with the actual Rust,
Python, shell and container components, record applicable standards and
explicit exceptions, and attach exact consumer receipts. A profile or maturity
update requires evidence; central producer completion is insufficient. Keep
automatic maintenance/admission settings with their existing owners.

### Rust MCP SDK and conformance framework

Only propose a change to
[modelcontextprotocol/rust-sdk](https://github.com/modelcontextprotocol/rust-sdk)
or [modelcontextprotocol/conformance](https://github.com/modelcontextprotocol/conformance)
after Q07 finds a real ordinary interoperability gap at a pinned current
version. The local 2024-era adapter is not evidence of an SDK defect.

**Conditional issue outline:** state the applicable dated specification
requirement, SDK/harness versions, a minimal inert JSON transcript, expected
versus observed result, and whether stdio or HTTP is involved. **Conditional
PR outline:** one focused fixture or documentation correction, preserving
legacy and modern profiles and existing upstream tests. Check for an existing
issue first. No speculative defect report or unrequested protocol extension
is prepared as a confirmed finding.

## Distribution sequence and gates

Distribute the host CLI/MCP binary separately from optional appliance installers.
Installing a host package must not silently install a device daemon or change
802.1X configuration. All channels require a tested source/binary identity,
clear supported targets and an owner for updates and rollback.

| Channel | Recommendation | Before publication |
| --- | --- | --- |
| Project-owned GitHub Releases | Primary initial binary channel for qualified targets | Single assembled release manifest, per-target checksums/inventory/provenance, verification guide and native smoke receipts |
| crates.io | Publish the actual Rust source package when ready; useful to Rust users and library consumers | Verify name/ownership, licensing, package contents, locked clean install, declared MSRV and release contract; `cargo publish --dry-run` is preparation, not publication |
| Project-owned Homebrew tap | Practical early macOS/Linux installation route | Source formula or qualified bottles, dependencies, tests, upgrade/uninstall and maintenance ownership |
| Homebrew/core | Consider later if current acceptance policy is met | Demonstrated eligibility/notability, source build, formula tests and maintainer review; do not promise acceptance |
| Project-owned Scoop bucket | Practical early Windows portable CLI distribution | Per-architecture ZIPs, exact hashes, shims, config preservation and install/upgrade/uninstall tests |
| WinGet community repository | Useful after qualified Windows packages exist | Current manifest schema, unique package identity, validated installer/portable format, native tests for each claimed architecture and submission review |
| MCP Registry via Cargo | Discoverability after Q07 and crates.io release | Correct public package/version, ownership verification, actual stdio launch arguments and supported protocol claims |
| MCP Registry via MCPB | Optional prebuilt installation without a Rust toolchain | Valid bundle and client compatibility, per-platform binaries, exact bundle digest, and release/registry ownership verification |
| Linux distribution packages | Conditional later work for a named maintainer/user need | Distribution policy, ABI/runtime dependencies, install/upgrade/uninstall qualification and sustained ownership |

The [Cargo publishing guide](https://doc.rust-lang.org/cargo/reference/publishing.html)
distinguishes source packaging from publishing. Homebrew's
[tap guide](https://docs.brew.sh/How-to-Create-and-Maintain-a-Tap) and
[acceptance policy](https://docs.brew.sh/Package-Acceptance-Policy) distinguish
maintaining an independent tap from admission to official repositories.
Scoop documents [independent buckets](https://github.com/ScoopInstaller/Scoop/wiki/Buckets)
and [manifests](https://github.com/ScoopInstaller/Scoop/wiki/App-Manifests).
WinGet requires a [package manifest](https://learn.microsoft.com/en-us/windows/package-manager/package/manifest)
and [community submission](https://learn.microsoft.com/en-us/windows/package-manager/package/).

The current [MCP Registry package guide](https://modelcontextprotocol.io/registry/package-types)
supports both Cargo packages and release-hosted MCPB bundles; an npm wrapper is
not required. Cargo installation and execution are separate steps, and its
ownership marker must survive the published README rendering. The
[registry remains in preview](https://modelcontextprotocol.io/registry/about),
so validate the then-current publication schema. Register the public software
distribution, not private KVM endpoints or device credentials. Registry
listing is discoverability, not protocol or hardware certification.

## Proposal evidence and authorization checklist

Each candidate must include a named maintainer/owner, current source revision,
duplicate-search result, precise scope, licence compatibility, relevant test
receipt and explicit evidence level. A source-pattern check, simulator run,
QEMU run and real firmware/hardware run are distinct observations. Preserve
failed and untested paths.

For a bug report, demonstrate ordinary incorrect behaviour with a minimal
inert fixture. For a documentation request, show the ambiguity and proposed
wording. For packaging, show validated install, upgrade and uninstall behaviour
for each claimed target. Do not attach private screenshots or deployment data.

Prepare the candidate fully before requesting authorization to post it.
This planning review grants no new permission to send upstream messages,
create upstream PRs, publish packages or alter maintenance enrollment.
Existing submissions remain intact; future work should continue their threads
where applicable. Record submission, maintainer review, acceptance, release and
consumer adoption as separate states.

## Evidence hold — 29 December 2026

The [compatibility and recovery adjudication](../../conductor/tracks/maturity_alignment_20261229/qualification-adjudication-20261229.md) identifies simulator results and pinned source definitions, not vendor runtime or physical compatibility. This supports local documentation corrections; it does not establish a specific upstream defect, package qualification or new distribution eligibility. Preserve existing submissions; no new external vendor submission or package publication is recorded.
