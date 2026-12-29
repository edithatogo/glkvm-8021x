# Repository Standards alignment assessment

Observed on **29 December 2026**. This assessment records source and settings
evidence; it does not establish new runtime, release or physical-device
qualification. Track readiness remains in [Conductor](../conductor/tracks.md).

## Source identities and scope

| Source | Reviewed revision |
| --- | --- |
| Consumer, `edithatogo/glkvm-8021x` | [`367599d04a475047661376ee071dc552837526e6`](https://github.com/edithatogo/glkvm-8021x/tree/367599d04a475047661376ee071dc552837526e6) |
| Producer, `edithatogo/repository-standards` | [`2507ec6f847e2bcc9f5dc44159b15a47c08c90c5`](https://github.com/edithatogo/repository-standards/tree/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5) |
| Consumer's observed reusable standards pin | `17dd98be1b5e9851b19c79e0b6d622bd420e1992` |
| Consumer's observed Conductor gitlink | `6e8f9a860bcdd6a2c423473c12e745200688c633` |

Consumer file descriptions below refer to that immutable baseline, even where
the current planning package subsequently reconciles documentation. A newer
central revision is an assessment reference, not an instruction to update every
consumer pin. Each producer change needs its own applicability review and
consumer qualification. No scanner, hardware operation or workflow dispatch was
performed for this assessment.

The central registry classified this repository as `generic-software`,
`supply_chain_profile: baseline`, `maintenance_tier: best_effort`, with
`release_maturity` and `canonical_status` both `review_required` and
`verification_receipt: required`. Its published Rust CLI, Python service and
shell tooling warrant a reviewed `polyglot-cli`/published-profile assessment;
that is a recommendation, not an observed registry change. [S1]

## Applicable controls and gaps

Status meanings: **present** means inspected source/configuration exists;
**partial** means part of the applicable contract exists; **missing** means the
specific inspected implementation is absent; **divergent** means the inspected
declaration does not match the referenced contract; **unknown** means the
necessary independent observation was not obtained. None means certified.

| ID / priority | Control and applicability | Baseline status and evidence | Requirement and acceptance evidence | Recommended owner |
| --- | --- | --- | --- | --- |
| RS-01 / P0 | F05 evidence for published artifacts | **Divergent.** `scripts/generate_f05_contract.py` emits five top-level fields; central F05 requires fifteen. The release caller supplies no `contract-path`, so the reusable verifier skips contract checking. | Implement a thin adapter to the received central schema/verifier, or rename the local manifest until it conforms. Validate the actual release object, retain explicit held/unknown states, and require consumer acceptance. [S2, C1] | Release qualification; successor to `release_slsa3_sbom_20261228` |
| RS-02 / P0 | Actual builder and attestation identity | **Divergent.** The generator defaults to the generic SLSA3 builder URI while the workflow invokes `actions/attest-build-provenance`. | Derive and independently verify the actual builder/workflow/source/subject identities for exact released bytes. Attestation existence alone cannot establish SLSA3 or another level. [S2, C1] | Release qualification |
| RS-03 / P0 | Complete release artifact handoff | **Partial.** Each build matrix entry uploads directly, uses shared SBOM/F05 filenames and `--clobber`; the per-entry manifest names one target archive. Build does not depend on `supply-chain-evidence`. | Retain immutable per-target artifact IDs and digests; validate the complete target set; aggregate once; publish in a separate job after all release gates. No rebuild after scanning. [S2, C1] | Release qualification |
| RS-04 / P0 | SBOM inventory scope | **Partial.** `scripts/generate_sbom.py` inventories all Cargo.lock entries, not verified target-specific linked/built packages. | Label the existing output as source-lock inventory. Qualify target-specific built inventory and relevant native components; record completeness and unknowns. Preserve source and shipped inventory as distinct evidence. [S2, S3, C2] | Release qualification with dependency owner |
| RS-05 / P1 | Reproducible release inputs | **Partial.** Packaging is deterministic and actions are SHA-pinned, but Rust uses floating `stable`, tag tests omit `--locked`, and no independent two-build comparison is declared. | Pin release toolchain/environment identities, use locked builds, compare independently built bytes, and document concrete nondeterminism where present. Deterministic tar metadata alone does not qualify binary reproducibility. [S2, C1] | Release and platform qualification |
| RS-06 / P1 | Project-specific Conductor workflow | **Divergent at baseline.** `conductor/workflow.md` contains generic Node/database/mobile examples, a blanket >80% coverage target, manual-confirmation checkpoints and repeated task/plan commits. | Use coherent work packages, one integrator, nonoverlapping writers, fresh read-only review and exact receiving evidence. Keep physical-device acceptance separate. Reconcile the five actual product components. [S4, C3] | Conductor reconciliation |
| RS-07 / P1 | Conductor dependency coherence | **Partial.** A gitlink exists; no `tooling/conductor-lock.json`, release-coherence check or explicit release update rule was present. | Bind source release, gitlink and loaded/adapted files; qualify a deterministic coherence check and reviewed update route. Reuse the existing installation. [S5, C4] | Conductor and maintenance |
| RS-08 / P1 | One-command verification receipt | **Missing for whole-project scope.** `CONTRIBUTING.md` gives a partial command list; it omits several scripts, benchmark and testbed suites and no common receipt wrapper was present. | Add a thin selector over existing checks, with source/runtime/command/result/skip/failure-artifact evidence. Distinguish documentation validation from runtime qualification. [S1, C5] | Assurance and developer experience |
| RS-09 / P1 | Coverage requirements | **Divergent.** Conductor says >80%; Rust CI enforces 50%; Python generates coverage without a numeric floor. | Declare component/patch-aware expectations, critical behavior coverage and deliberate ratchet increments. Updating prose must not imply improved coverage or weaken existing gates. [S1, C3, C6] | Assurance |
| RS-10 / P1 | Coverage publication separation | **Partial.** Tests and Codecov run in the same OIDC-enabled jobs in `coverage.yml`. | Separate test execution from a publisher consuming one exact same-run artifact ID/digest and explicit report path. Verify actual Codecov ingestion separately from local report generation. [S6, C6] | CI assurance |
| RS-11 / P1 | Declared static-analysis inventory | **Partial.** `opengrep.yml` triggers for `testbed/**` but declares scan jobs only for `agent-plane`, `bench` and `scripts`. | Account for testbed Python explicitly, through the selected owner or a reviewed scope exclusion. Record complete target inventories and execution status separately from findings. [S7, C7] | Static-analysis owner |
| RS-12 / P1 | Received deterministic static profile | **Not adopted.** The consumer uses older reusable OpenGrep and a standalone zizmor wrapper. | Qualify a chosen received producer without replacing the incumbent blocking OpenGrep gate with an advisory supplement while claiming parity. Keep one owner per surface and no duplicate automatic alert feed. [S7, C7] | Static-analysis owner |
| RS-13 / P1 | Retired Harden-Runner reconciliation | **Divergent with current central policy.** Several consumer workflows retain `step-security/harden-runner`; the central policy marks it retired. | Review the consumer's rationale and reconcile with the control owner. Preserve least privilege, no persisted credentials, immutable pins and workflow linting. Removing the step is not equivalent runtime/egress monitoring. [S7, S8, C1, C6] | CI assurance |
| RS-14 / P2 | Dependency inventory ownership | **Present/partial.** Cargo audit and deny, Python audit and lockfiles exist; newer frozen built-inventory replay is not adopted. | Record one owner per inventory. Keep required checks; review advisory overlap explicitly. Additional OSV requires unique coverage or qualified replacement. Built inventories remain distinct from source locks. [S3, S9] | Dependency maintenance |
| RS-15 / P2 | Classification and product metadata | **Review required.** Central classification remains generic software; published polyglot scope and benchmark use now warrant review. No `CITATION.cff` was present. | Propose registry reconciliation through its incumbent owner. Decide citation applicability and keep genuine metadata/version authority aligned. Do not invent publication or identifier claims. [S1, S10] | Product/docs and central registry owner |
| RS-16 / P2 | Community files and live settings | **Mixed/unknown.** Local README, AGENTS, SECURITY, CONTRIBUTING and licences exist; supported account defaults may supply other files. | Resolve actual public account defaults before declaring missing files. Qualify any community gate at this consumer; source presence cannot establish live protection or provider settings. [S11] | Community/bootstrap |
| RS-17 / P1 | Benchmark evidence semantics | **Partial.** Existing baseline records distinguish mock data but include absent measurements represented as zero and incomplete environment/recovery evidence. | Freeze protocol/workload/environment, retain all attempts and raw observations, distinguish missing from zero, report measurement scope/uncertainty and verify artifact identity. Reuse existing benchmark/evidence machinery. [S12, C8] | Benchmark and physical qualification |

P0 denotes release-trust and claim-correctness work to complete before promoting
the next release's assurance claims. P1 closes material qualification and
maintainability gaps. P2 improves lifecycle consistency. These priorities are
work ordering, not a rating of exploit severity.

## F05 reconciliation in detail

The local generator's fields are `schema_version`, `tag`, `commit`,
`trusted_builder_id` and `artifacts`. Central F05 v1 requires:

`schema_version`, `repository`, `release_tag`, `archetype`, `source`,
`toolchain`, `artifacts`, `sbom`, `dependency_audit`, `provenance`,
`reproducibility`, `publication`, `rollback`, `pinned_actions_monitoring`,
and `verification`. [S2, C1]

Keep the existing manifest as historical evidence. A replacement must bind the
actual build and its real builder; filling missing fields with unverified
success values would not close this gap. Central offline verification permits
structural and digest consistency while withholding hosted-attestation and
publication claims. Exact bytes, complete target membership, independent
verification and release authorization remain separate requirements. [S2]

Central **SEC-20** is received for frozen Grype acquisition, offline replay and
compact evidence transport. It is not consumer adoption. **SEC-21**, covering
artifact transport and release trust, and **SEC-22**, covering connected
governance and consumer reception, remain open at the reviewed producer
revision. The consumer release track should reuse those owners rather than
declare their missing producer capability complete locally. [S13]

## Existing controls to preserve

The baseline already has full-SHA action references, top-level read-only
permissions, many explicit timeout/concurrency controls, checkout credential
persistence disabled, Cargo.lock and deny policy, shared Cargo audit/deny,
several hash-pinned Python requirements, shared Gitleaks/Presidio, CodeQL,
Scorecard, coverage and property tests, simulator/source-contract/VM
infrastructure, scoped licences and a pinned official Conductor gitlink.
These are substantive adoption, though their exact execution and acceptance
must be assessed independently. [C1, C4, C6, C7]

Do not add another Cargo advisory job solely for another view of the same
RustSec data. Do not manufacture audit attestations or apply blanket
exemptions. A future producer update must preserve this consumer's stricter
existing requirements and independently qualify changed scope. [S7, S9]

## Observed repository protection

The live [main-protection ruleset](https://github.com/edithatogo/glkvm-8021x/rules/30374837)
was active when inspected on 29 December 2026. This observation is not stored
in the source commit and must be refreshed before integration.

| Setting | Observed value |
| --- | --- |
| Scope | Default branch |
| Deletion / non-fast-forward protection | Enabled |
| Status-check policy | Strict |
| Required approving reviews | 0 |
| Required CODEOWNERS review | False |
| Bypass actors | None |
| Current user's bypass capability | Never |
| Required review-thread resolution | False |

Required contexts were `test`, `rust`, `advisory-audit / advisory-audit`,
`dependency-policy / dependency-policy`, `privacy-and-secrets`,
`Analyze (actions)`, `Analyze (python)`, `Analyze (rust)` and
`dependency-review`. The central archetype default recommends conversation
resolution; any settings reconciliation requires a separate reviewed change
and actual readback. This document changes no protection setting. [S1]

The local `.github/CODEOWNERS` names the existing maintainer. Its presence is
not an additional required reviewer. Central solo-maintainer policy retains
zero mandatory human approvals, automated checks and independent agent review;
do not introduce a second-maintainer dependency. [S4]

## Conditional and inapplicable profiles

- Research experiment and performance evidence apply where this repository
  makes benchmark claims. Reuse those contracts; do not add a second experiment
  engine or receipt store. [S12]
- Medallion storage, Iceberg, GraphRAG, clinical-data governance, institutional
  scientific admission and numerical replacement profiles are not blanket
  requirements for this KVM project.
- Android/iOS publishing profiles apply only if actual mobile applications
  enter scope, not merely because client architecture targets are listed.
- Runtime monitoring needs a real maintained deployment, operator and runner
  scope. Its absence is not a generic quality failure. [S13]
- The new central dependency-snapshot profile is qualified for Linux x86-64.
  Native Windows, macOS and Linux arm64 are not qualified by that profile;
  application platform CI can run separately from its Linux assurance job. [S3]
- Additional paid review, a mandatory second human maintainer, duplicate update
  bots and model inference are not prerequisites for alignment. [S4, S9]
- Account-default community inheritance must be checked before local absence
  is called a defect. A local issue-template group replaces the inherited group,
  rather than supplementing its missing forms. [S11]

## Completion criteria

Alignment is complete for a declared scope when every applicable control maps
to an exact received producer or justified local equivalent, runs against this
consumer's declared source/artifact inventory, receives independent review,
and passes the actual receiving checks. Optional/inapplicable controls retain
explicit dispositions. Producer completion, configured YAML, generated JSON
and unrelated green jobs do not establish consumer qualification.

Requirements, implementation, execution, acceptance and receiving are separate
states. Preserve failed and historical observations. The Conductor track remains
open until its own receiving and operational prerequisites are satisfied; this
assessment is not a competing readiness ledger. [S4]

## Pinned evidence sources

- [S1: Registry entry](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/registry/repositories.json) and [archetype profiles](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/profiles/archetype-profiles.json).
- [S2: Release supply-chain standard](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/release-supply-chain-standard.md), [F05 schema](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/schemas/release-supply-chain-v1.schema.json) and [reusable verifier](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/.github/workflows/supply-chain-evidence.yml).
- [S3: Frozen dependency snapshots](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/dependency-snapshots.md).
- [S4: Work-package contract](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/work-package-standard.md) and [maintainer instructions](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/AGENTS.md).
- [S5: Agent skill dependency updates](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/agent-skill-dependencies.md).
- [S6: Reusable CI and coverage separation](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/reusable-ci-security.md).
- [S7: Deterministic static profiles](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/security-static-standard.md).
- [S8: Retired Harden-Runner policy](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/ast-grep/rules/gha-ban-step-security.yml).
- [S9: Rust supply-chain policy](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/rust-supply-chain-policy.md).
- [S10: Product metadata standard](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/repository-product-metadata-standard.md).
- [S11: Community/bootstrap standard](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/community-bootstrap-standard.md).
- [S12: Performance measurement contract](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/performance-engineering-standard.md).
- [S13: Central security-stack plan and open gates](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/conductor/tracks/security_stack_alignment_20261228/plan.md).
- [C1: Consumer release workflow](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/.github/workflows/release.yml) and [local F05 generator](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/scripts/generate_f05_contract.py).
- [C2: Source-lock SBOM generator](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/scripts/generate_sbom.py).
- [C3: Baseline Conductor workflow](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/conductor/workflow.md).
- [C4: Consumer tree](https://github.com/edithatogo/glkvm-8021x/tree/367599d04a475047661376ee071dc552837526e6) and [dependency update configuration](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/renovate.json).
- [C5: Contributor validation commands](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/CONTRIBUTING.md).
- [C6: Coverage workflow](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/.github/workflows/coverage.yml).
- [C7: OpenGrep inventory](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/.github/workflows/opengrep.yml).
- [C8: Baseline benchmark records](https://github.com/edithatogo/glkvm-8021x/tree/367599d04a475047661376ee071dc552837526e6/bench/baselines).


## Native profile follow-through — 29 December 2026 UTC

The table above retains its reviewed source baseline. The additive upstream
native profile was subsequently received in
[PR #783](https://github.com/edithatogo/repository-standards/pull/783) at
`598ee311a32e246cb1b0c467cfc9e1a3276ba7a4`; its receiving documentation was
received in [#790](https://github.com/edithatogo/repository-standards/pull/790)
at `ed5f3c1f7e612459cc15657830ff67771b065320`.

The [received consumer adapter](../conductor/tracks/release_evidence_20261229/native-profile-adoption.md)
uses that complete immutable producer, its production verifier and its existing
hash-locked schema tooling. Ten inert integration tests and independent review
passed locally and in the existing hosted lint/coverage jobs. The bounded
increment was received in PR #76 at `2b52f17b0f0db37dbca79806488268fb87b97b29`;
the [receiving record](../conductor/tracks/release_evidence_20261229/native-profile-receiving-20261229.md)
retains the exact checks, artifacts and limits. The original six-kind F05 contract remains
unchanged, and native archives are not relabelled as source crates.

This addresses the bounded RS-01 consumer mapping prerequisite. It does not
supply real native F05 producer inputs, immutable native artifact transport,
complete built inventory/licensing, authenticated provenance, controlled
independent rebuild or publisher/support acceptance. Existing release workflow
pins remain unchanged because the received wheel workflow's interface does not
accept this repository's source-directory call. Issue #761 remains open for
its broader acceptance requirements.
