# Plan: Q08 release evidence qualification

Status: first release-evidence candidate prepared; hosted execution, producer acceptance and protected receiving remain pending. Current
programme state is recorded in [readiness](../../readiness.json).

## Phase 0 — reconciled planning

- [x] Record the actual F05/schema, builder, inventory and publication gaps in
  [the specification](./spec.md) and [standards assessment](../../../docs/REPOSITORY_STANDARDS_GAP.md).
- [x] Correct release-verification terminology and append a dated clarification
  to the historical release track without rewriting prior task outcomes.
- [x] Planning received by PR #64 at `2f240f0a5632e7ff84ad66d0aae8486571e841dd`; all five PR workflows passed.

## Phase 1 — producer contract and scoped prerequisites

- [x] Re-observe producer `2507ec6f847e2bcc9f5dc44159b15a47c08c90c5`, consumer `2f240f0a5632e7ff84ad66d0aae8486571e841dd`, central F05/SEC-21 PR #758 and consumer Q07 PR #65.
- [x] Open the owner-repository [native archive profile request](https://github.com/edithatogo/repository-standards/issues/761) coordinated with #758. The user requested profile resolution; this is an issue, not acceptance. Synthetic consumer fixtures are prepared.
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

## First consumer increment — 29 December 2026

- [x] Add stdlib archive-member inventory and a deterministic aggregate candidate, with distinct source-lock inventory and explicit held status.
- [x] Run eight synthetic fixture tests locally (test-first import failure, then eight passes; exact source and test Git blob identities recorded in [receipt](candidate-receipt.md)).
- [x] Propose removal of parallel release writes and shared filenames. Tag workflow stages the existing two targets, checks exact subject attestations with source and signing workflow constraints, retains verifier outputs and reaches a single held publication boundary.
- [ ] Qualify hosted tag candidate and the central immutable artifact-ID transport. Pattern download and local rehash are not SEC-21 acceptance.
- [ ] Adopt received central F05 native profile, actual per-target built-package SBOM/audit, complete target set, verified provenance and independent rebuilds before activating publisher.

No existing release or tag is modified. If received as written, the proposed tag workflow deliberately holds publication instead of continuing the historical publisher. The actual publisher remains unimplemented pending the acceptance gates. Shared readiness record is left to its existing Q07 candidate owner until receiving reconciliation.
