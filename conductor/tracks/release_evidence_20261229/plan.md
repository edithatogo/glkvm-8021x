# Plan: Q08 release evidence qualification

Status: planning prepared; execution and receiving remain pending. Current
programme state is recorded in [readiness](../../readiness.json).

## Phase 0 — reconciled planning

- [x] Record the actual F05/schema, builder, inventory and publication gaps in
  [the specification](./spec.md) and [standards assessment](../../../docs/REPOSITORY_STANDARDS_GAP.md).
- [x] Correct release-verification terminology and append a dated clarification
  to the historical release track without rewriting prior task outcomes.
- [ ] Receive this planning package through normal independent review and
  protected receiving; local preparation is not a receiving receipt.

## Phase 1 — producer contract and scoped prerequisites

- [ ] Re-observe current producer/consumer heads, open candidates and owners.
- [ ] Prepare the upstream native-binary archive profile request and fixtures
  for the existing central F05/SEC-21 owner; record posting authorization
  separately from preparation.
- [ ] Receive and qualify the schema/profile extension, version compatibility
  and native archive fields. Keep the gate open while the central enum lacks
  an applicable kind.
- [ ] Pin the selected central schema/verifier and coordinate immutable
  artifact transport with SEC-21; no automatic whole-estate producer bump.
- [ ] Bind the release to the Q06 target registry and Q07 matched contract,
  including required versus conditional target dispositions.

## Phase 2 — consumer implementation

- [ ] Add a thin real F05 adapter with complete source/toolchain/artifact,
  inventory/audit, provenance, reproducibility and publication fields.
- [ ] Qualify compiler/image/sysroot and dependency locks; verify tag/Cargo
  version agreement and use locked builds for all release-target checks.
- [ ] Produce immutable per-target artifacts with unique evidence names and
  retain same-run IDs, digests, source and run/attempt identity.
- [ ] Qualify per-target built inventory, retaining the source-lock inventory
  separately and explicitly recording native-dependency scope/unknowns.
- [ ] Add exact-artifact download validation and target qualification before
  aggregation; never rebuild after the scanned artifact has been selected.
- [ ] Implement one separate publisher consuming the complete accepted set,
  with publication permissions confined to that job.
- [ ] Keep unavailable producer, platform, verification and release-authorization
  prerequisites held; preserve existing checks and protection settings.

## Phase 3 — actual qualification

- [ ] Run ordinary schema and artifact-transport fixtures, covering missing,
  duplicate or mismatched target artifacts and absent evidence.
- [ ] Run Q06 native/package installation and Q07 CLI/MCP checks on exact
  candidate bytes; retain every required target's independent receipt.
- [ ] Execute two independent clean builds and compare binary/archive digests.
  Record specific nondeterminism and its accepted limits instead of claiming
  reproducibility from deterministic tar headers.
- [ ] Obtain actual attestations/signatures under the selected authorized
  route, then independently verify bytes, subjects, source and signer/builder
  policy. Keep signing and verification outcomes distinct.
- [ ] Exercise candidate aggregation and the publisher's held-state behavior
  without publishing an unauthorized release.
- [ ] Verify retained evidence retrieval and the scoped withdrawal/rollback
  procedure; preserve historical artifacts and failures.
- [ ] Obtain fresh independent review of the exact implementation and evidence;
  repair on the same coherent candidate.

## Phase 4 — receiving and release acceptance

- [ ] Receive the exact reviewed consumer change through its normal required
  checks and record the actual merge commit and relevant hosted results.
- [ ] Re-observe release authorization and the exact source/tag/target set.
- [ ] Run the complete release gate with no missing required evidence, then
  publish only the verified artifact set through the one publisher.
- [ ] Independently retrieve and verify published bytes and attestations;
  record the immutable release evidence identity and bounded support claims.
- [ ] Reconcile this track and programme readiness with actual receiving and
  publication facts. Do not close unrelated hardware/provider gates.

## Evidence boundaries

No runtime tests, new builds, signatures, published artifacts or receiving
receipts were produced by this planning package. The old completed release
wiring remains historical. Implementation, execution, acceptance and receiving
require different evidence and remain pending here.
