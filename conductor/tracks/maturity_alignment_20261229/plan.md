# Plan: maturity and standards alignment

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

- [ ] Q02: finish the maintenance caller's hosted receiving preview. Qualify the
  existing Conductor gitlink, loaded files and applicable coherence adapter.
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
- [ ] Q05: add versioned environment/raw-observation receipts, missing reasons
  and resolution checks. Keep synthetic fixtures separate from physical data.
- [ ] Q05: predeclare warm-up/order controls, paired conditions, uncertainty,
  effective samples and tail-estimation limits; repeat applicable measurements
  on qualified hardware and independently replicate material claims.

## Q08 non-release alignment

- [ ] Map inventories and gate owners. Resolve testbed scope and profile-policy
  differences through reviewed consumer changes; preserve existing required gates.
- [ ] Qualify coverage test/publication separation and exact artifact transport.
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

This increment leaves the shared readiness record to the active Q07 writer until normal integration reconciliation.

## Q04 follow-through — 29 December 2026

- [x] Add a fail-closed legacy report disposition that remains visible without
  successful capture rows; an all-true report remains unverified.
- [x] Run eight isolated standard-library classifier tests (test-first import
  failure, then eight passes). Renderer integration tests are added for hosted
  CI; the full suite and exact candidate receiving remain pending.
- [x] Prepare an unexecuted [physical recovery receipt](q04-physical-recovery-template.json)
  and [acceptance instructions](q04-physical-recovery.md).
- [ ] Obtain current human-interface and service observations, exact firmware
  and source identities, independently witnessed physical lifecycle evidence,
  and owner review. No physical action is taken by this reporting increment.
