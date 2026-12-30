# Upstream tooling qualification and receiving dependencies — 31 December 2026

Owner: Q08 `release_evidence_20261229`, with Q01/Q02 documentation and Q10
coordination. Requirements: R-M01, R-M02, R-M12, R-M13, R-M14 and R-M17.
Dates in this heading use Australia/Brisbane; provider observations below retain
UTC. The [public projection](upstream-qualification-20261231.json) binds the
original private receipts by digest and records the narrow acceptance scope.
This documentation increment changes no application, workflow or platform registry.

## Consumer receiving and baseline

[PR83](https://github.com/edithatogo/glkvm-8021x/pull/83) was normally received at
`daec04a1f37630da0934b3419c8b30fb9a3d162c` on 30 December at 14:10:47 UTC.
Its candidate `9e266828cbac90fc781173e0c3692b0a50027f43`, tested merge
`5089909b0c647ac403f58352e621e5a87621a768` and receiving commit share tree
`e7517695c4cdc6552171592a106abb7d999a8450`. The 39-file tranche receives evidence,
documentation and the two exact spelling identifiers. The original first-candidate
spelling failure remains preserved.

The corrected PR had **17 successful checks and three conditional skips**, with
all nine required checks successful and all **six PR workflows successful**.
The original [Conductor job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52764709827/job/163314066667)
passed all six declared tracks at that tested merge; the broader local 23-track
audit remains a separate observation.
Natural receiving observations at 14:23:27 UTC separately record **24 successful
checks and two conditional skips**, with **ten successful workflows and one
cancelled workflow**. Direct-push reconciliation
[52767014207](https://github.com/edithatogo/glkvm-8021x/actions/runs/52767014207)
was cancelled with zero jobs; its natural
[successor 52767277603](https://github.com/edithatogo/glkvm-8021x/actions/runs/52767277603)
succeeded. The cause of cancellation is not inferred.

The completed branch was pruned. Preparation re-observed the same consumer
`main`, no open PRs and only the main branch, so the proposed documentation
branch has no observed collision. Q06/Q07 **functional receiving remains PR82 at
`d185b43dbba751baf6511e104b785e568455c3a6`** with its original scope and receipts.
No new native matrix ran for PR83, and the documentation receiving does not turn
PR82 artifacts into new PR83 builds.

## Actual hosted complete-lock qualification

[Repository Standards PR808](https://github.com/edithatogo/repository-standards/pull/808)
published `bb1fe0e5d8c57c8804460224d7212fec59ff0b12`, reviewed tree
`c50c960299a89a333571edbe6fdc692044d09e1d`, on integration/preflight base
`527fa9a17e1fcc6a8b6616e815ba49d4d57b78a3`. The preserved concurrent base-only
parent is `e1dc2b9052ba2c6af71f9e716ecc3c3d66f78927`; it was not initiated by
this task's integrator. All nine reviewed files retained their bytes.

GitHub actually checked out merge `0681125dbe8db348f0a3573f75babaa58ccb1fa5`,
tree `b5b3dd0f6e2d30b57072c79af52bba8464187753`, combining the published head
with received PR820 base `36c80ae67d0059676274df8da80c2b3fb6596903`.
The independent source comparison verified all nine owned blobs unchanged and
seven disjoint incoming paths. These are different complete trees: policy,
F05, privacy and enrolled jobs used the merge; CodeQL used the published head.

The existing [F05 canary job](https://github.com/edithatogo/repository-standards/actions/runs/52772128389/job/163339325600),
attempt 1, completed successfully at **14:50:46 UTC**. Original logs and artifact
bytes establish:

- Actual installation into the private copied Python **3.15.1** interpreter,
  with binary-only packages and required hashes from the complete release lock.
- Installed fastjsonschema **2.22.3** and PyYAML **6.0.5**, followed by actual
  imports of both `release_supply_chain` and `native_release_profile`.
- **43 unit tests**, with strict warnings and zero failures, errors or skips.
- **Eight inert CLI cases**: both positive fixture paths remain held and all
  six negative cases return their expected rejection. No publication or hosted
  attestation authority is granted by these fixture results.

The original [artifact 18250671843](https://github.com/edithatogo/repository-standards/actions/runs/52772128389/artifacts/18250671843)
has SHA-256 `768abd9d290aa147996105fa0b026ad71ec11a219ef2866aca927e496363f066`.
Its report has SHA-256
`058a2b98967a6676b342995ec6608dcac03c6405d6efcc2f6c82bb31a2a611bd`.
The workflow and complete-lock digests, original log digest and source bindings
are retained in the projection. Earlier successful transport guards skipped
this installer; those historical results were not substituted for this run.

The separate [policy job](https://github.com/edithatogo/repository-standards/actions/runs/52772128276/job/163339337195)
completed successfully, recording **5,161 tests across 390 modules, including
154 skips**, with zero failures, errors, crashes or timeouts. Its 152-test relevant subset and six
socket tests had no failures, errors or skips. Counts overlap. This broader
bootstrap environment is separate from the F05 complete-lock installation.

## Receiving remains held

The **14:59:15 UTC** PR808 snapshot records **23 successful, seven skipped,
two failed, two queued and one pending checks**. All three required checks
passed, but the applicable
[enrolled job](https://github.com/edithatogo/repository-standards/actions/runs/52772128504/job/163339337580)
and [privacy job](https://github.com/edithatogo/repository-standards/actions/runs/52772128350/job/163339336251)
failed. The snapshot is dated and not terminal; later job changes must retain
their own observations. Required-check success does not waive these failures.
**PR808 is not protected-received.**

The original enrolled observations distinguish PR808's old producer from
[PR821's successful enrolled job](https://github.com/edithatogo/repository-standards/actions/runs/52772583904/job/163340876562)
on tested merge `33482e8337d35b831356b0f7b6b110883ca0900b`, tree
`4d06fd3db7e75708f7b4f2d1b2590c8b4349ed1f`. The latter used received producer
`cfa1392c7939bc201b591684a1ce7d2a63f7f770`. These are separate source trees,
not a controlled single-variable experiment. PR821 remained unreceived, and
its success does not qualify later source changes.

## Current dependency and ownership boundary

The prior main36/cfa compatibility review verified 106 source/prerequisite
bindings and remains valid historical evidence for that source. At **14:55:38 UTC**,
PR816 was received as `f6d5b1e5b2a1ded6ceee43b96c2533550be27d99`, changing the
queue source. The current owner review at **15:02:05 UTC** therefore identifies
six bindings requiring the already-owned PR822 renewal. The earlier conclusion
that no additional renewal was needed must not be applied to current main.

| Requirement | Existing owner | Acceptance still required |
| --- | --- | --- |
| Six source-binding renewals after PR816 | [PR822](https://github.com/edithatogo/repository-standards/pull/822) | Independent qualification and protected receiving of the current producer. |
| Enrolled caller pin and matching test | [PR821](https://github.com/edithatogo/repository-standards/pull/821), overlapping [PR826](https://github.com/edithatogo/repository-standards/pull/826) | One coordinated writer, then explicit adoption of the actually received producer and exact-source checks. |
| Privacy disposition and trusted producer | PR826, overlapping [PR805](https://github.com/edithatogo/repository-standards/pull/805) and [PR819](https://github.com/edithatogo/repository-standards/pull/819) | Reconcile the registry contract and complete disposition evidence; qualify, receive and explicitly adopt the producer. |
| PR808 integration and receiving | Existing PR808 integrator | Integrate the resulting received main and pass every required and applicable exact-candidate gate. |

At reviewed PR826 head `8cf580a1278c84401a634eb7947fa1efb2a1d3a2`, the candidate
registry is **312,962 UTF-8 bytes**, exceeding the unchanged **311,296-byte**
loader bound by **1,666 bytes**. This is a static source/size finding; no scanner
or loader was executed for that review. The current trusted privacy-action pin
also does not consume the candidate registry. A new record alone therefore
cannot clear the original job. Existing owners must resolve both boundaries;
this consumer adds no replacement registry, limit increase, suppression or
unreceived producer pin.

The privacy diagnosis remains an applicable failure. The public projection
omits the original diagnostic field/value pair and unrelated provider personal
fields. It uses `public_commit_sha` for public source identities. No missing
native-finding identity is reconstructed from a sanitized summary, and no
local source classification grants a check waiver.

## Consumer scope and next acceptance

The two pending adapter Python files retain their separately reviewed local
proposal hashes and are **excluded from this documentation tranche**. PR83 did
not receive them. The received historical aggregate adapter remains unchanged;
its broader transport/profile composition is neither hosted-qualified in this
consumer nor received. Current consumer workflow pins are unchanged.

1. Existing producer, caller and privacy owners resolve the current dependencies
   above without competing branches or weakening acceptance.
2. PR808 integrates the resulting received source, passes applicable hosted gates
   and is received through ordinary protections.
3. The separate consumer composition package adopts the actual immutable
   received producer and complete lock, then receives independent review,
   hosted installation/adapter qualification and protected receiving.
4. Real release artifacts, complete target-built inventories, authenticated
   provenance, independent reproducibility, minimum-runtime/package lifecycle,
   physical qualification and support approval remain their own open gates.

Original failures, cancellations and superseded proposals remain retained:
local test-first/setup failures, the local 5,090-test environment limitation,
metadata-writer disk exhaustion with missing stdout/child exit, the initial
audit-only log-inspection assertion about the omitted workflow-step display
name, and the failed applicable hosted jobs.
The full policy and F05 success do not rewrite those observations.

This checkpoint is prepared before its own review, hosted checks and receiving.
Those outcomes must be recorded externally against the final candidate. It
awards no maturity increase and preserves every release, physical and support
hold. See [readiness](../../readiness.json), the
[release plan](plan.md) and [maturity criteria](../../../docs/MATURITY.md).
