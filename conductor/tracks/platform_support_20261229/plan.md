# Plan: platform support and deployment lifecycle

Track status: **in progress**. This initial change is planning and reconciliation
only. It does not add a workflow, build a new target, install an adapter or
qualify a physical device.

## Phase 1 — accept scope and evidence rules

- [~] **PS-01:** Review the platform design, MoSCoW specification and canonical
  target registry against source `367599d04a475047661376ee071dc552837526e6`.
  Record two existing published archives as unqualified publication metadata;
  retain six planned primary targets and all experimental/conditional/deferred
  dispositions. Local preparation does not imply remote receiving.
- [ ] **PS-02:** Verify registry structure, unique target IDs, source references,
  scope consistency and document links. Obtain independent review and normal
  receiving checks for the planning change.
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
- [ ] Observe actual hosted fixture outcomes and normal receiving; see [candidate receipt](q06-fixture-evidence.md).
- [ ] Retain separate actual application/native-runtime and lifecycle qualification gates. The fixture is not Q06-A acceptance and cannot close Q06-B.
