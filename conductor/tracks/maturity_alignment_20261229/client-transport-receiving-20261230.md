# PR80 client, transport and maintenance receiving

Observation: 30 December 2026, Australia/Brisbane. Owners: Q02 maintenance,
Q07 CM-M06/CM-M08 and Q08 REL-M04. This is a dated record of a received bounded
increment. The [machine-readable receipt](client-transport-receiving-20261230.json)
retains source identities, original workflow and artifact references, independent
reviews, historical failures and qualification limits.

## Protected receiving and original qualification

[PR80](https://github.com/edithatogo/glkvm-8021x/pull/80) was received normally at
[db144555d8190355ac8ca208b9368f654e0227f2](https://github.com/edithatogo/glkvm-8021x/commit/db144555d8190355ac8ca208b9368f654e0227f2),
with parent `375078f73b76c0c49707aec463b60b5c8948c7b7`. The accepted candidate
`7b23d57f8306d9ad099b06218190395c069f3d1b`, tested merge
`9baa0b945d777aee894e8cd1a95a60c4f330604b` and receiving commit have the same
tree, `2d526b5c2b811e93d0a87efe7cf9d65c5b464d7e`.

| Original observation | Result |
| --- | --- |
| Corrected candidate | Nine workflows, 24 jobs and 26 check observations succeeded; all nine strict required contexts passed before receiving |
| Receiving push | Thirteen workflows succeeded; 29 jobs/checks succeeded and two PR-only jobs were skipped |
| Conditional steps | Eleven wheel/profile steps skipped in each scoped transport execution; no full native-profile qualification inferred |
| Independent review | Two final integration reviews, a separate exact spelling-identity review, and root verification of original candidate and receiving material |
| Receiving events (UTC) | Ready 01:26:56; Git commit 01:27:08; PR merge 01:27:09; branch deletion 01:27:11 |
| Completed branch | Deletion event corroborated by an absent-reference readback |

The receiving skips are `dependency-review` and `Detect ipkvm changes`, whose
existing conditions select pull requests. They do not replace the candidate's
successful required contexts. No protection bypass or automatic merge was used.
All observed receiving jobs were terminal by 01:33:33 UTC.

The original candidate `2b0aab3a21b4788a647017a68bae42f502997852` had eight
successful workflows and one failure: the
[spelling job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52651621629/job/162938011019)
reported two diagnostics for the actual Python distribution identity `certifi`.
One exact identifier mapping corrected that failure. The dependency inventory,
previous spelling configuration, thresholds and exclusions were unchanged.
All original failed-head logs and artifacts remain retained; the failure is not
relabelled as a successful run.

## Q07 maintained-client legacy metadata

The [candidate SDK job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52652704124/job/162941678227)
and [receiving SDK job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52654616274/job/162947930437)
both passed all nine inert fixture methods and both actual metadata probes.
Python SDK 1.30.0 and TypeScript client 2.6.0 preferred revision 2025-11-25 and
negotiated the application's legacy 2024-11-05 revision. Each probe made two
actual catalogue requests, observed 14 tools, and verified empty CLI/MCP data
and schema consistency with empty stderr. No device was selected or actuated.

Original candidate artifact `18199754003` and receiving artifact `18200597499`
were downloaded and verified against provider byte counts and ZIP digests.
Each report binds 15 source inputs and 21 output/log hashes. The receiving
source receipt explicitly names the receiving commit, its tree and the push
event. The nine fixture methods use 17 client invocations; these are regression
cases, not independent scientific replicates.

Both hosted probes report the same CI-built executable hash. The SDK artifacts
do not contain that executable, so its bytes were not independently rehashed.
The separate eight-platform artifact verification remains its own source-bound
proof. Neither repeated reported hashes nor the inert transport fixture establish
an independently reproduced release.

The client environment has 29 hash-locked Python packages and 14 external npm
packages. Original audits report no known client-dependency vulnerabilities;
npm signatures report no invalid or missing entries. The audit tool's separate
28-package environment is inventoried but is not fully hash locked. Its clean
Python audit did not create the optional per-package JSON report; the original
process log is retained without claiming that missing report exists. The
TypeScript SDK's upstream schema meta-validation setting and incomplete embedded
inventory remain explicit in the [client assessment](../cli_mcp_contract_20261229/maintained-client-metadata.md).

Modern protocol support, operational interoperability, real credential stores,
SDK qualification on other hosts and production support remain open.

## Q08 inert transport through received Repository Standards

The [candidate verifier](https://github.com/edithatogo/glkvm-8021x/actions/runs/52652704070/job/162941734519)
and [receiving verifier](https://github.com/edithatogo/glkvm-8021x/actions/runs/52654616069/job/162948138602)
reuse central Standards revision `4350153a8f0fb264da1c17a428c4b3610b6d1ec4`.
Original producer and receipt artifacts were verified in both runs:

| Scope | Producer artifact | Receipt artifact |
| --- | --- | --- |
| Accepted candidate | 18198869361 | 18198399496 |
| Actual receiving | 18201570249 | 18200768590 |

Both transport receipts bind repository, head, workflow run and attempt, outer
ZIP identity and the opaque 146-byte payload. The known fixture contains one
53-byte inert text member. Material inspection read those bytes in memory;
it did not extract or execute an application.

The receipt disposition is **held**, with SLSA claim **none**. Publication,
writes, support approval, hosted-attestation verification, complete inventory
and native-member qualification are all false. The generic F05 job's eight
offline profile steps were skipped; the native transport job also skipped three
wheel/Syft steps. A successful job title is not evidence that those skipped
contracts ran. Actual release staging, full built-artifact SBOM/licences,
authenticated provenance, independent clean rebuilds, exact release target
acceptance and lifecycle qualification remain separate requirements.

## Q02 retrieval, coverage and coherence

The original accepted-candidate
[artifact-retrieval job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52652703631/job/162941583015)
records four completed corpus downloads after the two missing ephemeral-token
inputs were supplied. No corresponding HTTP 401 or failed-download diagnostic
remained. The earlier five HTTP 401 observations and four failed downloads are
preserved in the [maintenance record](artifact-retrieval-20261230.md).
That workflow did not run on the receiving push. Its observed candidate result
applies to the identical received workflow bytes; no receiving replay is claimed.
Corpus archive byte identity, version-tagged container source equivalence and
broader testing effectiveness remain outside this observation.

Receiving coverage generation and publication remain separate. Both
[publishers](https://github.com/edithatogo/glkvm-8021x/actions/runs/52654615752)
verified their exact produced artifact IDs/digests and logged uploads queued
for processing. GitHub also records a successful `codecov/patch` status for the
receiving commit, with coverage unaffected relative to its parent. Complete
downstream ingestion of each uploaded artifact was not independently inspected;
the inherited `fail_ci_if_error: false` publication setting remains disclosed.

The original [receiving Conductor audit](https://github.com/edithatogo/glkvm-8021x/actions/runs/52654615579/job/162947927475)
passed its six named tracks. This does not imply all 23 tracks checked locally
were audited by that hosted job. Privacy retains 19 advisories, zero blocking
observations and the explicit submodule coverage skip. The inherited general
Python audit exception remains unresolved; the maintained-client audit has no
ignored advisory identifiers.

## Applicable native evidence and upstream state

The application tree, dependency lock, target registry, native workflow and
native evidence helper are unchanged from received PR79. The original eight
archives, eight executables, 72 source bindings and 75 command-log hashes remain
verified with three stdio and five device-list tests per target. No native
workflow or unchanged native archive download was added for PR80. The separate
[four-Linux-artifact linkage inspection](../platform_support_20261229/native-linkage-inspection-20261230.json)
establishes static metadata only; minimum runtime, package lifecycle, complete
built inventory and support remain unqualified.

Repository Standards [PR800](https://github.com/edithatogo/repository-standards/pull/800)
was received at `1313d04e369aed9cbd23064cb44ebecc51ebf23d`. Its receiving state
includes two failed Starter monitor jobs: nine unreviewed upstream identities
remain in an unchanged response compared with PR799. This is not a fully green
main or a finding that all nine identities are applicable vulnerabilities.
Existing upstream owners and holds remain in force.

## Evidence retention and snapshot boundary

| Original packet | SHA256 of manifest |
| --- | --- |
| Failed first PR80 candidate | `c04557c62746e380e51cc6368abaab9b4e579ab0965f44ce93239fb091481959` |
| Accepted corrected PR80 candidate | `6081bc9353415747cb16b6e813906e41b9c85267485f3f869813dc53a172c352` |
| Actual PR80 receiving | `1c8a79386e27813287011f6e7320b022e52dd8b63945c19f023a4414e27033ce` |
| Repository Standards PR800 receiving | `a14fb7a488b1ca4ec9c7233d9240b6d7c119cd4f547a101de9df6e5b6b3d2c01` |

Root independently rehashed all 121 receiving-packet files, ten external
bindings, three original ZIPs, the 15 SDK source inputs and 21 output hashes.
The root material-verification record has SHA256
`b751b1b54560e1b57794c3c7359f9141fc0b04a59548bace08599c305a658f46`.
Original artifacts, logs, reviews and helper failures remain in the retained
evidence bundle. No missing original is reconstructed.

This later documentation snapshot records PR80; it does not claim its new text
was present in PR80. Its own local checks, independent review, hosted checks and
protected receiving are recorded externally, avoiding a recursive self-receipt
edit. No maturity-band increase, physical restoration, production support or
release publication follows from this bounded increment.
