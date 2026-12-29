# Q02 receiving receipt — 29 December 2026

## Accepted scope

The bounded Q02 preview and read-only Conductor coherence checks are verified.
This reconciles the earlier pending statements in the [plan](plan.md) and
[source receipt](coherence-receipt-20261229.md); those statements describe their
original candidate snapshots.

The maintenance preview ran at `2f240f0a5632e7ff84ad66d0aae8486571e841dd`.
The latest independently verified context audit inspected source
`4666aa83258e18f0a5b8bd39e7b575c453ef44a4`. These are separate source-bound observations.
The preview is not asserted to have rerun on the later base. This document is
now reconciled against `ab31508bffe2914f4b84950fbeff9e2a9739c151`; no new preview or context-audit execution
on that later source is claimed.

## Owner-only maintenance preview

[Run 52468710225, attempt 1](https://github.com/edithatogo/glkvm-8021x/actions/runs/52468710225)
completed successfully. Both actor and triggering actor were the repository
owner. The [router job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52468710225/job/162314926732)
records task class `docs`, `dry_run: true` and `allow_write_branch: false`;
the shared workflow and tools used
`06cbb4d763719f0ef00ea22b519c9f496482b8de`.

The [maintenance job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52468710225/job/162315016042)
started the local model service and ran the bounded agent loop. Its receipt
records model `qwen3.5-4b-mtp`, `Submitted`, clean completion, three of twelve
steps, and no reported guardrail blocks. The configured post-validation ran
four tests successfully and checked the diff. This proves that observed docs
preview, not general agent performance or a broader test campaign.

The branch publisher (job `162315934843`) and PR creator
(job `162315935941`) were skipped. The metadata's proposed branch name is not
evidence that a branch was created.

### Retained candidate bytes

[Artifact 18122782799](https://github.com/edithatogo/glkvm-8021x/actions/runs/52468710225/artifacts/18122782799)
is `local-agent-candidate-52468710225-1`, 1,251 bytes. Independent local
rehashing matched the provider digest:

`89f5c439fcebfe21c0873ffd4ff422130286ab15047a6c3aaceb963698565cdf`

Its four members are `agent-receipt.json`, `diff-check.json`,
`candidate.patch` and `metadata.json`. The metadata base matches the run's
source. The independently rehashed patch is:

`866de1e1585038f8b44018e6dcacd483044e1e90c939014ee0e780f9085d7a91`

The diff changes only the capitalization of the “Local validation” heading in
`CONTRIBUTING.md`: one file and two diff lines. The artifact was read without
applying the patch or executing its contents. Provider metadata recorded
expiration on 5 January 2027; a local byte copy was retained for this
verification.

## Received Conductor coherence

[PR #68](https://github.com/edithatogo/glkvm-8021x/pull/68) received reviewed head
`001030b004690b5800f3342fb37077b21556abcb` as
`0c64726701e7c44a4fd85f479a4d7debc0e1d1ca`.

| Observation | Exact source | Successful audit |
| --- | --- | --- |
| Candidate | `001030b004690b5800f3342fb37077b21556abcb` | [Run 52473939920, job 162331994210](https://github.com/edithatogo/glkvm-8021x/actions/runs/52473939920/job/162331994210) |
| Receiving main | `0c64726701e7c44a4fd85f479a4d7debc0e1d1ca` | [Run 52508233303, job 162447073718](https://github.com/edithatogo/glkvm-8021x/actions/runs/52508233303/job/162447073718) |
| Previous reconciliation base | `f00c3e0d1ab9dbd1b5e183dba610adbb7c3ee65f` | [Run 52511192275, job 162457135251](https://github.com/edithatogo/glkvm-8021x/actions/runs/52511192275/job/162457135251) |
| Latest independently audited source | `4666aa83258e18f0a5b8bd39e7b575c453ef44a4` | [Run 52512420794, job 162461234120](https://github.com/edithatogo/glkvm-8021x/actions/runs/52512420794/job/162461234120) |

The last job's logs independently confirm Conductor gitlink
`7a5c560a4fdf5297be58594cc37527eb12790272`, standards checkout
`2507ec6f847e2bcc9f5dc44159b15a47c08c90c5`, and the check of central audit blob
`39cb523e1cd14288620fa763e70d6b70266a72c9`. All six owning tracks printed
`pass`: public maintenance, maturity alignment, maximal testing, CLI/MCP
contract, release evidence, and platform support.

This qualifies the received lock, gitlink, extension/context files and
read-only audit. It does not claim that Gemini or a Conductor agent command ran.

## Later received and pending work

The current base also receives [#66](https://github.com/edithatogo/glkvm-8021x/pull/66)
for held release staging. Its final tested and received trees match; its
96.75% Codecov result is recorded in the [coverage reconciliation](../maturity_alignment_20261229/coverage-boundary-20261229.md).
This does not qualify publication or expand Q02 acceptance. Shared device-list
[#70](https://github.com/edithatogo/glkvm-8021x/pull/70) subsequently received at
`ab31508bffe2914f4b84950fbeff9e2a9739c151` for the first application operation
only; full modern MCP and other operations stay open. Eight-primary native-build
[#71](https://github.com/edithatogo/glkvm-8021x/pull/71) remains a candidate.
The earlier preliminary observations and later bounded #70 receiving are
retained separately in the coverage reconciliation.

## Remaining boundaries

Optional branch/PR publication was not executed or qualified. A later
publication or maintenance task retains the existing owner, source, validation
and receiving requirements in the [specification](spec.md). No device,
release, native runtime, physical recovery or benchmark qualification follows
from this preview. Q03–Q10 retain their separate acceptance gates.

This reconciliation document is a local candidate; its own hosted checks and
protected receiving remain pending.

## Completed consolidation branch pruning — 29 December 2026 UTC

The [pruning receipt](completed-branch-pruning-20261229.json), SHA-256
`df3f390f38b5029db5bf66d32d5a4d1fd7834200cee17f31cc7a2e3e6eebff7f`,
records removal of four completed branches: `chore/add-codeowners`,
`chore/ci-path-filters`, `chore/consolidate-renovate-40-43` and
`fix/scorecard-pinned-pip-hashes`. Their exact tips were parents of consolidation
commit `f96ea1c8d378f91866bbfb46231b9326c721c1aa`. PR #46 source
`8797a3a30e67d730016936b37e2b88937f4eb52a` and receiving commit
`7f242e0fcef1a894b963b8c35b499afd0dbd614f` share tree
`f6e4e214b86ddf2107192d382a112a4ae992a571`, and receiving is an ancestor
of the current protected branch. The original four PRs were closed unmerged;
their closure alone was not treated as acceptance.

Each ref was checked against its exact adjudicated tip with no active PR
reference immediately before ordinary deletion. Each subsequent connector
lookup returned 404. Final inventory at `2026-12-29T15:59:29Z` contained only
protected main `2b52f17b0f0db37dbca79806488268fb87b97b29`. No policy, source,
credential or active work was changed by pruning. The earlier unavailable
preferred-browser context is preserved in the receipt; the documented cloud
fallback used an existing authorized session and required no sign-in or handoff.
