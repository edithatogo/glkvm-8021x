# Plan: platform support and deployment lifecycle

Track status: **in progress**. Planning, inert host/archive fixtures and bounded
native application builds/contracts are received. Full runtime, distribution, adapter and
physical qualification remain separate open requirements. The dated snapshot
below records the received scope without promoting platform support.

## Phase 1 — accept scope and evidence rules

- [x] **PS-01:** Review and reconcile the platform design, MoSCoW specification
  and canonical registry. Preserve initial source
  `367599d04a475047661376ee071dc552837526e6` and two provider-reported published
  assets as historical unqualified metadata. Record all eight primary targets'
  received #71 build/bounded-contract evidence and retain all experimental,
  conditional, appliance and deferred dispositions. Planning acceptance grants
  no full-runtime, lifecycle or support promotion.
- [x] **PS-02:** Verify required fields, 39 unique target IDs, eight source IDs,
  source/evidence references, eight-primary scope and document links. Complete
  independent planning review and normal protected receiving in
  [#74](https://github.com/edithatogo/glkvm-8021x/pull/74), received at
  `c82db17943b689f7c6de5bdfbc7da6a758c69d10`; all nine required contexts and
  the six-track hosted coherence audit passed. Reviewed/tested/receiving tree
  `173a8fd2498f75a71d06973379e244ae5dc08b2b` is identical. Local structural
  validation and independent review bound the registry to SHA-256
  `69844bd699a5f0fdca2d336976d7eaad09c8312c09643e5541d8f8fdb0de7225`;
  all 99 target source references and 14 design/specification links resolved.
  Full qualification items below remain open.
- [ ] **PS-03:** Agree artifact/receipt handoff with release, protocol, testbed
  and physical-recovery owners; avoid parallel edits to their shared workflows.

## Phase 2 — primary CLI/MCP host qualification (Q06)

- [ ] **PS-10:** Qualify Linux GNU x64/ARM64 using locked dependencies and
  deliberate minimum-runtime environments. Execute packaged artifacts.
- [ ] **PS-11:** Qualify Linux musl x64/ARM64 in architecture-matched pinned
  runtimes. Record linkage, startup, DNS and trust-store behaviour.
- [ ] **PS-12:** Qualify macOS Intel/ARM64 with explicit deployment targets,
  paths, credential-provider behaviour and installation lifecycle.
- [ ] **PS-13:** Qualify Windows MSVC x64/ARM64 with native runner tooling,
  `.exe` packaging, paths, credentials and installation lifecycle.
- [ ] **PS-14:** Run the shared CLI/MCP fixtures and local protocol-simulator
  round trips on every primary target. Record skips as unqualified scope.

## Phase 3 — artifact distribution and release handoff (Q06)

- [ ] **PS-20:** Produce target-specific archives/manifests from the exact
  tested bytes and provide immutable artifact IDs/digests to the release owner.
- [ ] **PS-21:** Verify install/uninstall, version/configuration output and
  upgrade behaviour for every primary release artifact.
- [ ] **PS-22:** Verify the aggregate release gate receives every required
  target's evidence, checksum and provenance before publication. Keep release
  transport/publishing changes with the release/standards owner.
- [ ] **PS-23:** Publish support tables from accepted registry state and record
  actual receiving/release identities. Do not mark planned targets supported.

## Phase 4 — experimental architecture qualification

- [ ] **PS-30:** Qualify GNU RISC-V64 cross-build and QEMU functional execution
  with exact toolchain/sysroot/CPU configuration.
- [ ] **PS-31:** Qualify musl RISC-V64, including the locked native dependency
  graph. Keep the result experimental until native/vendor ABI evidence exists.
- [ ] **PS-32:** Qualify GNU/musl ARMv7 hard-float for a named board profile.
- [ ] **PS-33:** Prepare a supported x64/ARM64 Actions controller route for any
  native RISC-V/ARM32 board or BSD guest work; record real target availability
  and ownership rather than assuming a supported runner binary.
- [ ] **PS-34:** Admit conditional BSD/mobile/library/legacy targets only after
  a named consumer and owner select an exact scope. Deferred families remain
  explicit decisions and do not expand the primary release gate silently.

## Phase 5 — Linux appliance adapters (Q09)

- [ ] **PS-40:** Extract portable schemas, capabilities, leases, deadlines and
  mode transitions from Comet-specific lifecycle and backend assumptions.
- [ ] **PS-41:** Preserve the existing Comet implementation as an explicit
  provider/service adapter with unchanged documented behaviour.
- [ ] **PS-42:** Select and implement a second Linux firmware/service adapter;
  respect its vendor filesystem, service and persistence conventions.
- [ ] **PS-43:** Qualify both adapters using ordinary functional/lifecycle
  fixtures, then obtain separate model/firmware-bound physical receipts for
  installation, upgrade, rollback, lease expiry and human restoration.
- [ ] **PS-44:** Declare unsupported capabilities explicitly. Native desktop
  control and Windows/macOS gateways remain separate scope decisions.

## Phase 6 — enterprise lifecycle and acceptance (Q09)

- [ ] **PS-50:** Publish supported configuration, credential provisioning and
  rotation, audit retention, service supervision and operational diagnostics.
- [ ] **PS-51:** Publish a firmware compatibility/support policy and verified
  upgrade/rollback runbook, including how to regain the human interface.
- [ ] **PS-52:** Reconcile all target and appliance states with retained
  receipts; preserve unsuccessful/skipped historical results.
- [ ] **PS-53:** Obtain independent review and normal receiving checks. Close
  only the exact accepted scope and report conditional/deferred targets.

## Preparation receipt

On 2026-12-29, read-only review checked official runner/target documentation,
the current source and v1.1.0 release metadata. Two primary assets were observed;
their provider-reported digests were not independently downloaded or rehashed.
The documentation and initial registry are prepared for review. No native,
emulated, guest, appliance or hardware execution is claimed by this receipt.

## Promotion and lifecycle hold — 29 December 2026

See [Q04 recovery adjudication and downstream holds](../maturity_alignment_20261229/qualification-adjudication-20261229.md). Historical RM1V2 restoration failed. Q06-A package evidence, Q07/Q08 acceptance and independent human-access/lifecycle receipts remain open. No Q06-B support promotion or Q09 second-adapter implementation is established.

## Q06 inert evidence increment — 29 December 2026

- [x] Re-observe the existing two release archives and all eight primary target records without promoting support.
- [x] Prepare the separate eight-row non-executable fixture workflow, including both musl rows, and six passing isolated regression tests.
- [x] Record the historical eight-row hosted fixture outcomes and received [PR #69](https://github.com/edithatogo/glkvm-8021x/pull/69) at `f00c3e0d1ab9dbd1b5e183dba610adbb7c3ee65f`; see [fixture receipts](q06-fixture-evidence.md).
- [ ] Retain separate actual application/native-runtime and lifecycle qualification gates. The fixture is not Q06-A acceptance and cannot close Q06-B.

## Received fixture snapshot — as observed 29 December 2026

Received main `ab31508bffe2914f4b84950fbeff9e2a9739c151` contains #69, tested
head `6eea9c08dbc8e38d62b8c79142d08222e0997123`, received at
`f00c3e0d1ab9dbd1b5e183dba610adbb7c3ee65f`. The retained
[earlier eight-row run](https://github.com/edithatogo/glkvm-8021x/actions/runs/52496246379)
has its own source `93f2913f3336cd99599f43d24d1ad2579ba72d29`; receiving does
not change that run's identity or scope. Prior failed lint, quality and
coverage observations remain historical evidence, with their follow-up
tracked in [programme readiness](../../readiness.json).

This increment verifies host identities and non-executable text archives.
The musl-labelled rows establish neither a musl environment nor application
execution. Minimum runtime, DNS/trust stores, complete CLI/MCP and simulator
coverage, package lifecycle, experimental RISC-V/ARMv7 routes, the second
Linux adapter and physical recovery remain open. No Q06-A package acceptance,
Q06-B supported-release promotion or Q09 qualification follows from #69.

## Received bounded native increment — 29 December 2026

- [x] Receive [PR #71](https://github.com/edithatogo/glkvm-8021x/pull/71) at
  `6f7f4a05c502717c0b7c523d900e4347d7b9ec8b`, reviewed head `96a0e60479ff27fa174cccc3a9d2130fb96d9bc8`,
  tested checkout `2ccfa972dee6ea892ef55024a4d1d1a7e6e5794c` and matching tree
  `2a2ad5c5f4c364bdbd77ad20927bd5d9bf91db4c`. All 37 checks terminated with 35 successes,
  two skips and no failures, neutral or pending results; Codecov passed 97.31%/90%.
- [x] Observe [native run 52516287502](https://github.com/edithatogo/glkvm-8021x/actions/runs/52516287502),
  attempt 1: actual locked native builds, staged version/help, one legacy stdio
  test and five matched-list metadata tests on all eight primary targets.
- [x] Retain the [new final verification receipt](native-platform-final-receipt-20261229.json) verbatim,
  SHA-256 `e32a209f4a67d7ff101d35acaa2a7af61a11e5c4784a5b2e1f5295e786573d93`.
  Independent review verified eight ZIP hashes, eight executable hashes,
  72 source bindings and 75 final log digests; both musl binaries are static ELF.
  No downloaded executable was run locally by the reviewer.

The [historical native receipt](native-platform-receipt-20261229.json) remains
unchanged: initial run `52512290063` at `ef9aaa23d1a80344641d0319856d67cc46cb9601`
passed eight targets for the original legacy-only scope. Windows x64 run
`52514984027`, job `162470008055`, at `fab4fd8d7c320c990172e90ab4269a9f73abe228`
failed during fixture cleanup before the build. The working-directory fix at
`f292a5e109ae85038215a59cdc9d22fcb26ded3f` produced run `52515505899` with seven
passes and one cancelled macOS x64 job (`162471790246`). The final receiving
receipt does not convert either incomplete or failed historical run into a pass.

The new receipt accepts a bounded part of PS-10 through PS-14 and supplies
candidate artifacts for the separate handoff. Those broad phase tasks remain
open for their complete scope. Deliberate minimum-runtime environments, musl
DNS/trust stores, all operation/simulator fixtures, package lifecycle, exact
release-byte qualification, modern MCP, reproducibility, release publication,
Q06-B support promotion and Q09 adapters/physical lifecycle are still held.
Compiler versions are recorded from the existing stable channel; this is not
an immutable compiler or reproducible-build claim. Registry support dispositions
are unchanged. This section records an already received event and creates no
self-receiving task for the ledger snapshot.

## Offline follow-through — 29 December 2026

Registry evidence is reconciled with #71. All eight primary targets retain full-runtime, minimum-runtime, lifecycle and production-support holds. Offline GNU linkage and retained-byte revalidation are recorded alongside the original native receipts.

## Received request-shape expansion and repeatability follow-through

PR #75 was received at `07e3b630781e3b1614da69cd917bd5c110457888` with
the complete three-test legacy stdio and five-test device-list gates passing
on all eight primary hosts. The [original native verification receipt](native-request-shape-receipt-20261229.json)
binds run `52549740529` to tested checkout
`9a9e59553a1270975ded044327a5577949812a9b`; the tested and receiving trees
both equal `a50ef5a3d45c5763a14b0d2a78d041c55e9b78d4`. Independent byte
inspection verified eight archives, eight executables, 72 selected source-file
bindings and 75 command-log hashes. This supersedes the one-test stdio scope
for the received implementation while retaining the original #71 evidence.
The separate automatic receiving-main run `52551391479` had seven successful
jobs and a macOS x64 toolchain/upload DNS failure; its build and contracts were
skipped. The [original failed observation](native-request-shape-postmerge-20261229.json)
remains distinct from the successful candidate matrix.

Comparison with the initial PR #75 build found six byte-identical executables
and two Windows metadata mismatches. The Q08-owned [repeatability increment](../release_evidence_20261229/windows-reproducibility-20261229.md)
records the mismatch and a bounded Windows linking correction. Its hosted
and repeated-output acceptance are recorded in the [subsequent PR #76 receiving record](../release_evidence_20261229/native-profile-receiving-20261229.md).
The native build/contract correction is received. The separate receiving-tree
run `52558119822` passed all eight targets and independently inspected untouched
executables match all eight candidate outputs. This bounded observation does
not qualify independent release reproducibility or change the platform
registry, minimum-runtime requirements or production-support holds.

## Source inventory and original-artifact metadata — 30 December 2026

- [x] Reconcile all 230 source-lock package metadata entries and verify 229
  registry archive checksums; retain five packages without selected notice text.
- [x] Independently audit the original eight PR82 native archives, executables,
  72 input bindings and 75 command-log hashes.
- [x] Capture standard LLVM header/linkage/import metadata for all eight exact
  binaries without executing them; retain the distinct GNU weak-version flags.
- [x] Independently review the interpretation against the actual retained logs.
- [ ] Receive this documentation increment through its own exact-candidate
  checks and protected path.

See the [static inspection](native-static-inspection-20261230/README.md) and
[full evidence assessment](../maturity_alignment_20261229/offline-contract-assurance-20261230.md).
PS minimum-runtime, package lifecycle, complete target-built inventory,
experimental target execution and production-support gates remain open.
