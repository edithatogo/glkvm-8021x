# Evidence adjudication: Q03, Q04, Q05 and downstream promotion

Reviewed 29 December 2026 against `2f240f0a5632e7ff84ad66d0aae8486571e841dd`. [Machine-readable register](qualification-evidence-20261229.json).

This is a read-only historical assessment and evidence reconciliation, not a new
execution or support declaration. Original baselines and prior checklist
entries are retained; the following adjudication supersedes their acceptance
interpretation, not their historical bytes.

## Q04 — historical physical recovery: failed acceptance

The [RM1V2 report](../../../bench/baselines/rm1v2-tier-a.json) records
`mock: false`, `restored_human: false`, and service status
`gl_pion: false`, `janus: false`, `kvmd_media: true`.
The [historical checklist](../kvm_efficiency_benchmark_20261228/plan.md)
asserts all three services restored. The recorded observation contradicts
that assertion. The historical gate is **failed**, not a current-device
diagnosis. Root cause, firmware release, independent human-interface access
and subsequent restoration are unknown. A cleanup attempt or a passing unit
test is not evidence of successful restoration.

Retain the original source/blob identity. Do not copy potentially
deployment-identifying diagnostic notes into new public receipts; use a
redacted evidence reference instead. Before any later physical acceptance,
the responsible lab owner must establish the exact model, firmware, tested
source and approved independent human-access/recovery arrangements. Record
independent observations of restored human access, expected service health,
lifecycle outcomes and all failures. A missing, failed or unverified outcome
holds acceptance. No physical repeat or recovery intervention was performed
by this review.

## Q03 — compatibility evidence classes

Receiving-main [Rust CI](https://github.com/edithatogo/glkvm-8021x/actions/runs/52465016586/job/162302786236)
reported 49 passed, zero failed or skipped; the named six-backend conformance
test passed. Source inspection establishes this as loopback-simulator
evidence, not vendor firmware execution. The five non-GLKVM container
definitions invoke a source-contract checker against pinned tarballs;
the GLKVM agent container tests local code rather than full upstream firmware.

| Backend | Evidence recorded | Upstream runtime / physical acceptance |
| --- | --- | --- |
| GLKVM | Simulator pass; local agent test container definition; historical RM1V2 failed restoration | Not established / held |
| PiKVM | Simulator pass; pinned source-contract definition | Not established / not established |
| JetKVM | Simulator pass; pinned source-contract definition | Not established / not established |
| NanoKVM | Simulator pass; pinned source-contract definition | Not established / not established |
| TinyPilot | Simulator pass; pinned source-contract definition | Not established / not established |
| BliKVM | Simulator pass; pinned source-contract definition | Not established / not established |

The register retains each exact source commit, tarball digest, Dockerfile blob
and execution scope. A pinned source is not a firmware version or a pass;
no new container execution is claimed. Unknown model, firmware, API and ABI
fields remain null rather than inferred. Do not promote any vendor capability
or supported firmware range from this record.

## Q05 — methodology adjudication

The physical-labelled historical report has 15 capture rows: 9 reported
successful (five samples each, 45 reported observations in total), 3 skipped,
and 3 unavailable. The 45 are pooled counts across different methods and
conditions, not 45 independent replications of one estimand. No raw sample
arrays are retained in this baseline. A zero latency or size in a skipped
or unavailable row is a legacy placeholder, not a measurement. The original
report is preserved but must not be interpreted as a qualified comparison.
Five observations per cell do not establish stable tail quantiles.

Both PiKVM and NanoKVM baselines are explicitly synthetic. Their scenes,
glass-to-glass, Tier A and Tier B sections are identical; their metadata
declares 1280x720 while Tier A declares 1920x1080. Neither establishes
independent replication, a vendor performance difference or hardware
resolution acceptance. Missing fault/soak/chaos sections remain missing.

Future benchmark evidence should include versioned provenance, explicit
observation status and missing reason, sample unit and independence, raw
observations or a restricted-access receipt, resolution consistency,
measurement units and uncertainty. Predeclare the estimand and conditions,
sample-size rationale, treatment of repeated observations and missing values,
and report quantiles only when justified. Distinguish fixture values from
measured observations. Preserve contradictory and unsuccessful evidence.
This is a data-quality requirement, not a new performance test or optimization
of the control runtime.

## Q06-B / Q09 / Q10 — held gates

No Q06-A eight-target package acceptance exists at this source. Q07 and Q08
have separate open drafts [#65](https://github.com/edithatogo/glkvm-8021x/pull/65)
and [#66](https://github.com/edithatogo/glkvm-8021x/pull/66).
Keep the two previously published archives at their historical, unqualified
disposition. Promotion requires accepted exact package identities and
installation/upgrade/removal/rollback receipts plus the applicable protocol
and release gates. A second Linux adapter has not been implemented or proven;
no lifecycle acceptance is inferred. Firmware-bound evidence and independent
human recovery are distinct prerequisites.

Existing vendor contribution threads are preserved. The evidence supports a
local documentation correction, not a verified upstream vendor defect.
No external vendor issue/PR, registry listing or additional package
publication is warranted by these records. Central native-archive evidence
coordination remains with [Repository Standards #761](https://github.com/edithatogo/repository-standards/issues/761).
A future submission needs a specific verified finding, applicable contribution
rules, review and appropriate scope; adoption is a separate outcome.

## Validation and receiving boundary

The source JSON and five Dockerfile pins were read at the reviewed commit.
Structural checks verified six unique vendor records, exact source/tar
digest formats, historical service result and missing/sample counts,
identical synthetic sections and resolution contradictions. The current
Rust suite result is historical receiving-main CI evidence, not a new
execution. This documentation/JSON candidate requires ordinary review and
protected receiving. Shared programme readiness remains with its active
Q07 writer until integration reconciliation. No maturity scores are raised.

## Q04 reporting follow-through

The [physical recovery acceptance record](q04-physical-recovery.md) separates
historical failure, present condition and new independent observations. The
legacy report classifier and unconditional recovery display prevent missing
capture data or positive service flags alone from implying physical acceptance.
The original baseline bytes and its failed adjudication are preserved.

## Q03 hosted evidence follow-through

[Original hosted receipts](q03-upstream-receipts-20261229.md) establish the
historical five source-contract checks and the local component tests, plus the
later isolated simulator/container results. This supersedes the earlier
source-only execution-unknown classification for the historical revision.
The checker bytes differ from the reviewed main source. Vendor runtime and
physical acceptance remain unestablished; no new support claim.

## Q05 evidence intake follow-through

The [methodology and intake specification](q05-benchmark-methodology.md) records
the original 50-test hosted reporting result, bounded raw-artifact discovery,
and versioned acceptance requirements. No raw observations were recovered;
physical performance and independent replication remain held.
