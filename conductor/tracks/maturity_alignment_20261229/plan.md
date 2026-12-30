# Plan: maturity and standards alignment

## Active offline assurance follow-through — 29 December 2026

Baseline: `398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a`; upstream standards
`47d11100b2be3174c9f00d2031e532e3171eb304`. No open consumer PR was observed
before reserving this increment. One integrator owns readiness, shared plans
and documentation. Separate contributors own recovery evidence, benchmark
analysis and the upstream held-intake correction; reviewers do not edit.

- [x] Q03/Q04/Q09: reconcile original source/simulator/recovery receipts, add
  offline physical-recovery receipt validation and an owner-operated checklist.
- [x] Q05: validate versioned raw observations, retain missingness, distinguish
  experimental units from repeats, and qualify descriptive reporting with inert
  fixtures. Physical observations and independent replication remain separate.
- [x] Q06/Q07/Q08: revalidate retained native artifact/source identities without
  repeating builds, inspect metadata interoperability and reconcile upstream
  held evidence. Minimum runtime, lifecycle and publication remain held.
- [x] Q01/Q02/Q10: correct stale references and unsupported claims, map the
  remaining owners and evidence dependencies, and reconcile maturity/readiness.
- [x] Run focused tests, independent review and exact-candidate hosted checks;
  receive normally and verify the protected branch and final evidence state.
  [#74](https://github.com/edithatogo/glkvm-8021x/pull/74) was received at
  `c82db17943b689f7c6de5bdfbc7da6a758c69d10`, with reviewed head
  `c744fc600e74deebdc2e7ccce910c10cabb520bd` and identical tested/received tree
  `173a8fd2498f75a71d06973379e244ae5dc08b2b`. All 46 candidate checks finished:
  44 success, two expected skips and no failures or cancellations. See the
  [receiving record](assurance-followthrough-20261229.md) for the original
  failed spelling check and the exact hosted execution receipts.

Acceptance is limited to offline analytical/evidence-processing corrections and
the observations actually obtained. This package does not operate a device,
implement a new control adapter, publish a release or promote platform support.

## Q01 — planning and documentation reconciliation

- [x] Inspect source at `367599d04a475047661376ee071dc552837526e6` and standards
  at `2507ec6f847e2bcc9f5dc44159b15a47c08c90c5`; distinguish central completion
  from consumer qualification.
- [x] Prepare MoSCoW requirements, Mermaid design, platform dispositions,
  matched MCP/CLI contract and eight-dimension maturity rubric.
- [x] Map Q01–Q10 to the owners below; preserve historical implementation scopes.
- [x] Complete independent planning review and structural validation; see
  [review receipt](review.md). Acceptance covers documents, not runtime.
- [x] Observe normal protected receiving: PR #64, `2f240f0a5632e7ff84ad66d0aae8486571e841dd`, tree `266484b188fd4a167c4c64bc4ca3a99192d1e3f4`; five PR workflows passed.
  Receiving-main Rust CI subsequently passed 49 tests.

## Recommendation ownership

| Package | Priority | Primary owner | Required completion evidence |
| --- | --- | --- | --- |
| Q01 Product/design/docs | P0 | This track | Consistent reviewed planning package and actual receiving |
| Q02 Finish maintenance/integration | P0 | `public_maintenance_20261228`; this track coordinates coherence | Hosted maintenance preview and current-source receipt; Conductor lock/coherence adoption |
| Q03 Compatibility register | P0 | `maximal_testing_kvm_testbed_20261228` | Versioned vendor/model/firmware/API/capability records with evidence class and explicit gaps |
| Q04 Physical recovery | P0 | This track; existing resilience/agent-plane owners supply procedures | Historical failure adjudication and independently observed qualified recovery |
| Q05 Benchmark evidence | P1 | Existing `kvm_efficiency_benchmark_20261228` and `bench_beyond_frontier_20261228` implementation owners; this track owns new qualification | Schema, sample/uncertainty protocol, raw observations and replay/replication receipts |
| Q06 Host platforms/distribution | P1 | `platform_support_20261229` | Eight primary target receipts; experimental targets labelled; packages tested |
| Q07 CLI/library/MCP contract | P0 | `cli_mcp_contract_20261229` | Shared operations, modern and legacy qualification, matched CLI semantics |
| Q08 Standards/CI/release | P0 | `release_evidence_20261229`; this track coordinates non-release controls | Actual schema, artifact/builder binding, consumer control map and receiving |
| Q09 Agent adapters/lifecycle | P1 | `platform_support_20261229` | Second qualified Linux adapter, installation/rollback/recovery and operational docs |
| Q10 Upstream/distribution | P1 | This track; existing submitted GLKVM owners retained | Narrow reviewed drafts, explicit submission authorisation and external acceptance records |

## Q02–Q05 follow-through

- [x] Q02: verify the bounded owner-only preview at its recorded source and
  the received Conductor gitlink/context audit, including the latest tested
  source received with an identical tree through #72;
  see the [Q02 receiving receipt](../public_maintenance_20261228/receiving-receipt-20261229.md).
  Branch/PR publication was not executed or qualified.
- [ ] Q03: register six vendors with exact model/firmware/API/ABI, capabilities,
  evidence classes and unsupported/unknown fields. Finish ordinary upstream
  runtime conformance under the existing maximal-testing owner.
- [x] Q04: adjudicate the historical failed-restoration receipt without changing
  it or inferring current device failure.
- [ ] Q04: establish the actual owned-lab model/firmware identity and approved
  independent human-access/recovery arrangements before a physical repeat.
- [ ] Q04: obtain independent observations of human access and service recovery
  across lease expiry, restart, installation/upgrade/removal and approved recovery.
  Retain unsuccessful attempts.
- [x] Q05: implement versioned raw-observation intake and offline analysis with
  missing reasons and separate synthetic/physical declarations; see
  [assessment](../../../docs/BENCHMARK_EVIDENCE.md). Actual environment/raw
  observations and resolution reconciliation remain in the following gate.
- [ ] Q05: predeclare warm-up/order controls, paired conditions, uncertainty,
  effective samples and tail-estimation limits; repeat applicable measurements
  on qualified hardware and independently replicate material claims.
- [ ] Q05: receive actual raw observations, verify identities and reproduce
  uncertainty analysis; obtain independent scientific review and protected
  receiving. This remains the active qualification obligation formerly listed
  in the completed [historical implementation plan](../bench_beyond_frontier_20261228/plan.md).

## Q08 non-release alignment

This workstream received #72's coverage boundary and programme reconciliation
at `d7e3fe3de2293889570282b065ae8c5cf271abc9`. Q02's completed bounded
preview/coherence scope remains with its original owner. The remaining
non-release controls below stay open; the
[coverage receipt](coverage-boundary-20261229.md) retains the first audit failure,
corrected source-bound uploads and actual receiving.

- [ ] Map inventories and gate owners. Resolve testbed scope and profile-policy
  differences through reviewed consumer changes; preserve existing required gates.
- [x] Qualify coverage test/publication separation and exact report artifact
  transport through received #72; see the [coverage receipt](coverage-boundary-20261229.md).
- [ ] Add thin verification receipts, measured coverage ratchets, pinned-toolchain
  policy and CI budgets. Propose central registry/coherence updates to their owners.

## Q10 collaboration and distribution

- [ ] Prepare the narrow [upstream proposals](../../../docs/upstream/STRATEGY.md).
- [ ] Recheck duplicates, contribution rules and relevant source before proposing
  a submission. Preserve the existing GLKVM PR owners and follow-up threads.
- [ ] Obtain explicit owner authorisation before externally posting a draft.
- [ ] Run upstream's relevant ordinary tests for an actual patch and record
  external review/acceptance, released version and downstream integration.

## Delivery order

Receive planning first. Q07 and Q08 can then proceed in disjoint paths while
Q02/Q03 reconcile integration evidence. Q04 adjudication precedes new physical
performance claims. Q06 builds can qualify in parallel, but supported-release
promotion waits for applicable Q07/Q08 gates. Q09 follows the provider contract.
Submit Q10 work when each proposal is concrete and tested; broad socialisation
follows qualified releases.

Runtime packages remain open. Current state lives in
[readiness.json](../../readiness.json); historical evidence is retained separately.

Q06-A produces build/native/package evidence after Q01 and may supply that
evidence to Q07/Q08. Q06-B promotes supported releases only after Q07/Q08 pass;
it is not a prerequisite for those tracks to test candidate artifacts.
Q08 closes only when both its release owner and this track's non-release control
workstream have accepted evidence.

## Evidence adjudication increment — 29 December 2026

- [x] Record the failed historical physical recovery and contradictory prior checklist in [adjudication](qualification-adjudication-20261229.md).
- [x] Record six vendor evidence scopes, exact available source pins, observed simulator CI and unknown runtime/physical evidence in [register](qualification-evidence-20261229.json).
- [x] Adjudicate historical missing values, sample counts, synthetic duplication and resolution inconsistency; preserve original baselines.
- [ ] Independent repeat physical acceptance, actual upstream runtime qualification and new benchmark evidence remain open.
- [ ] Q06-B/Q09/Q10 remain held; no package promotion, second adapter, external vendor submission or distribution expansion established.

Historical ownership note: the active Q07 writer previously held shared readiness; the integration owner now reconciles all shared records.

## Q04 follow-through — 29 December 2026

- [x] Add a fail-closed legacy report disposition that remains visible without
  successful capture rows; an all-true report remains unverified.
- [x] Run eight isolated standard-library classifier tests (test-first import
  failure, then eight passes). Original hosted run `52478722933`, job
  `162347700456`, passed 50 benchmark tests including classifier/renderer checks;
  this bounded fix was received through #67 at `58995387f85812a3adc38ff1a5dca6a42592a91e`.
- [x] Prepare an unexecuted [physical recovery receipt](q04-physical-recovery-template.json)
  and [acceptance instructions](q04-physical-recovery.md).
- [ ] Obtain current human-interface and service observations, exact firmware
  and source identities, independently witnessed physical lifecycle evidence,
  and owner review. No physical action is taken by this reporting increment.

## Receiving and coverage reconciliation — 29 December 2026

This dated update supersedes earlier pending receiving statements at their
original scope. Base `6f7f4a05c502717c0b7c523d900e4347d7b9ec8b` includes:

- [x] #68: read-only Conductor coherence at
  `0c64726701e7c44a4fd85f479a4d7debc0e1d1ca`; Q02's separate bounded preview
  is verified from its original run and retained bytes.
- [x] #65: legacy stdio transport baseline at
  `4919b5be2bff843e0bad85f0060b20b41079e18e`; modern MCP/application acceptance
  remains with the Q07 owner.
- [x] #67: historical qualification/reporting correction at
  `58995387f85812a3adc38ff1a5dca6a42592a91e`; independent physical recovery,
  upstream runtime acceptance and new benchmark evidence remain open.
- [x] #69: inert host/archive evidence at
  `f00c3e0d1ab9dbd1b5e183dba610adbb7c3ee65f`; native application, musl-runtime, lifecycle and supported
  release promotion remain pending. Preserve its 88.14%/90% Codecov failure.
- [x] #66: held release staging at
  `4666aa83258e18f0a5b8bd39e7b575c453ef44a4`, tested head
  `8bdfef7de8438763abe72eb1f625937772624201`, identical tree
  `f5241a472a14d9407b74b8fde955deeb8898a752`, and final Codecov 96.75%/90%.
  Preserve the earlier 83.41%/90% failure; native/release qualification stays open.
- [x] Review the local non-release coverage boundary, four passing tests and
  corrected Ruff/format/type checks; see the [coverage note](coverage-boundary-20261229.md).
- [x] Observe hosted producer/publisher behavior and protected receiving for
  that coverage boundary and the nine-test Q06 coverage correction: #72 at
  `d7e3fe3de2293889570282b065ae8c5cf271abc9`, tested head `832ab97e7ff67e8c41b226da31ea1359ce8c60be`.
  Coverage run `52515323852` verifies both uploads; Codecov `162472250196`
  passes 97.50% against 90%.
- [x] #70: receive the first shared device-list contract at
  `ab31508bffe2914f4b84950fbeff9e2a9739c151`, tested head
  `144fc27a754499b63504f018a3764edc1d1b8ad8`: 25 successful checks, all nine
  required contexts, Codecov 98.51%, and 55 passing Rust tests with zero skipped,
  including all five device-list contract tests. Preserve the historical red
  and intermediate Clippy failure in the [operation receipt](../cli_mcp_contract_20261229/device-list-contract.md).
- [ ] Complete full modern MCP and remaining-operation Q07 qualification.
- [x] Receive #71's bounded native-build/startup and no-device contract scope
  at `6f7f4a05c502717c0b7c523d900e4347d7b9ec8b`, reviewed head `96a0e60479ff27fa174cccc3a9d2130fb96d9bc8`,
  tested checkout `2ccfa972dee6ea892ef55024a4d1d1a7e6e5794c`, matching tree `2a2ad5c5f4c364bdbd77ad20927bd5d9bf91db4c`.
  Native run `52516287502` passed all eight targets with one legacy stdio test
  and five matched-list metadata tests per target. Independent verification
  checked all eight ZIP/binary hashes, 72 source bindings and 75 final log hashes;
  see the [final native receipt](../platform_support_20261229/native-platform-final-receipt-20261229.json).
  Final checks were 35 successful and two skipped; Codecov passed 97.31%/90%.
  The [coverage note](coverage-boundary-20261229.md) preserves the initial
  legacy-only run, Windows cleanup failure and corrected seven-pass/one-cancelled
  intermediate run. Full Q06-A package/runtime acceptance and Q06-B supported
  release promotion remain with the platform owner; full Q07/Q08/Q09 remain open.
- [x] Validate and receive #72's reconciliation through normal checks at
  `d7e3fe3de2293889570282b065ae8c5cf271abc9`, with tested/received tree
  `185bec4cf3526300517d87688a6dccdf65348a27`. The final tested head has 35 successful
  checks, two skipped checks, and no failed, neutral or pending checks.
  Corrected audit `52515323727` / `162470966881` passes all six tracks;
  first failed audit `52514458399` / `162468042129` remains preserved.
  This records the completed programme-document event without adding a
  receiving task for this ledger snapshot.

Repository Standards #774 was received at
`861502242835c78fec6c8c0c702658ad7504b71a` for held metadata assessment only.
Native-profile issue #761 remains open. This does not close the Q08 release
component or transfer its ownership.

The coordinator now reconciles shared [readiness](../../readiness.json) after
these received increments. Historical Q03–Q10 records and remaining acceptance
gates are preserved; no maturity score, physical recovery or release
qualification is awarded by this documentation update.

## Current offline follow-through

See [the source-bound follow-through record](assurance-followthrough-20261229.md)
for local/hosted tests, resolved independent review findings, #74 receiving,
central release-evidence contributions,
remaining control owners and the consolidated human acceptance checklist.
The full Q03–Q10 requirements remain open as recorded in readiness.

Subsequent bounded increments are received: [PR #75's legacy request-shape
validation](../cli_mcp_contract_20261229/tools-call-shape-20261229.md) at
`07e3b630781e3b1614da69cd917bd5c110457888`, and [PR #76's offline native
adapter and Windows build-profile correction](../release_evidence_20261229/native-profile-receiving-20261229.md)
at `2b52f17b0f0db37dbca79806488268fb87b97b29`. Their original candidate,
receiving and failed/skipped historical observations remain separate. Full
native producer, runtime, physical, lifecycle and support gates stay open.

## Documentation reconciliation — 30 December 2026

Owning requirements: R-M01/R-M02 current documentation and receiving coherence,
R-M03 evidence classes, R-M07 bounded platform evidence, R-M14 standards mapping
and R-M17 upstream coordination. Source inspected:
`e51b1cbc32897c55e0cef298d4f29d6c1a28c152`. The integration owner retains the
shared readiness/maturity records and later protocol work; this increment
updates only the assigned documentation and evidence pointers.

- [x] Inspect the received PR74 recovery/benchmark/source-checker record and
  PR75/76 native/offline-profile receipts without repeating qualification.
- [x] Reconcile current track metadata and append the later received scopes to
  the track and platform summaries. Preserve the complete target registry
  byte for byte, every original receipt/failure and all qualification holds.
- [x] Link the received exact-checker evidence separately from historical
  source mismatch and still-missing vendor-runtime qualification.
- [x] Validate the documentation diff and all 23 Conductor tracks, three changed
  JSON files, six changed Markdown files and their two heading-anchor links.
  Original Boolean qualification fields and the complete registry are unchanged.
  These are local source/documentation checks, not hosted or runtime evidence.
- [x] Obtain independent final-diff review and integrate through the single
  receiving owner with applicable hosted checks and protected receiving in
  PR79; the [PR80 follow-through](client-transport-receiving-20261230.md) retains
  the later client, transport and documentation corrections.

The [source-checker follow-through](q03-upstream-receipts-20261229.md#received-checker-follow-through)
and [native-profile receiving record](../release_evidence_20261229/native-profile-receiving-20261229.md)
describe already received evidence. New documentation bytes are not attributed
to those historical implementation trees. No new device, upstream-runtime,
benchmark, archive or publication qualification is performed by this update.
## Q02 artifact retrieval follow-through — 30 December 2026

The bounded [caller-input correction](artifact-retrieval-20261230.md) retains
the original successful job and its five failed authentication observations.

- [x] Inspect original diagnostics and both exact pinned upstream input contracts.
- [x] Supply the existing ephemeral read-only token through the two missing
  inputs; independently verify all other configuration values are unchanged.
- [x] Inspect ordinary hosted execution for actual authenticated artifact access
  and retain absent artifacts, retrieval failures and other conditional outcomes.
- [x] Receive normally with the final reviewed source and reconcile the actual
  receiving outcome; see the [PR80 record](client-transport-receiving-20261230.md).
  Broader Q02, release and support limits remain explicit.

## Received client/transport and final documentation snapshot

Owning requirements: Q01/Q02 current-source coherence, Q07 CM-M06/CM-M08,
Q08 REL-M04 transport evidence, and Q06 bounded artifact inspection.
This snapshot starts from received PR80 at db144555d8190355ac8ca208b9368f654e0227f2.

- [x] Verify ordinary protected PR80 receiving and original exact-candidate
  client/transport/retrieval results, preserving the first spelling failure.
- [x] Preserve and correct the three remaining current-tense documentation
  inconsistencies, retaining original historical states and failure records.
- [x] Record the separately reviewed four-artifact Linux linkage inspection
  without changing the target registry or minimum-runtime/support dispositions.
- [x] Confirm ordinary protected PR81 receiving as the later implementation
  baseline. Its original local verification and independent review are reported
  in the PR description; this follow-through does not claim to have re-read
  those original review artifacts. Its hosted check states are recorded separately.

The [source-bound receipt](client-transport-receiving-20261230.md) records prior
PR80 receiving. This documentation snapshot's own receiving is observed in an
external receipt; it creates no recursive task to insert its future commit.
All unfulfilled Q03–Q10 runtime, physical, release and support criteria stay open.

## Bounded Q05/Q07 metadata and benchmark increment — 30 December 2026

- [x] Implement and locally test the source corrections described in the
  [increment assessment](metadata-benchmark-increment-20261230.md).
- [x] Resolve independent scientific and fixture-helper review findings.
- [x] Verify the exact published candidate's hosted checks and native receipts.
- [x] Receive through ordinary protections and bind the receiving evidence.

The separate Q08 adapter/pin adoption waits for received upstream #808.
Full Q01–Q10 reconciliation remains a separate pending evidence increment.

PR82 receiving is bound to [the source and hosted evidence](../maturity_alignment_20261229/metadata-benchmark-receiving-20261230/README.md). Its historical preparation and failed local attempts remain unchanged.

## Q06 evidence reconciliation and separate Q08 integration — 30 December 2026

Single integration owner: `maturity_alignment_20261229`; Q08 retains adapter
and producer-pin ownership, and Q06 retains platform acceptance.

- [x] Preserve PR82's original local failures, accepted reviews, all hosted
  outcomes and ordinary protected receiving; reconcile its natural main run.
- [x] Complete source-package metadata and independent static artifact
  inspection, retaining source-only and minimum-runtime limitations.
- [x] Implement the thin supplied-transport adapter using the existing central
  verifier; retain test-first failures and the accepted 16-test contract suite.
- [ ] Adopt the actual received upstream complete tooling lock and producer.
- [ ] Verify exact-candidate hosted installation, adapter and required checks.
- [ ] Obtain final adapter/pin combined-diff review and ordinary protected receiving.

This snapshot records already received PR82. Its own later receiving is
recorded in a separate external receipt; no future commit identity is invented.
See the [current assessment](offline-contract-assurance-20261230.md).

The current `docs/qualified-evidence-20261230` tranche contains documentation,
source inventory and original-evidence reconciliation only. The adapter's
local patch, tests and review remain retained separately until its producer
is received. This prevents the upstream dependency from blocking completed
Q06 and PR82 receiving documentation. Applicable documentation checks and
independent final review still precede ordinary protected receiving.
