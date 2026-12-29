# Q05 — benchmark evidence intake and scientific acceptance

Status: the historical reporting checks below and the later PR #74 offline
analytical contract have been received. Physical evidence and study-level
scientific qualification remain held. See the current
[analytical assessment](../../../docs/BENCHMARK_EVIDENCE.md) for the independently
reviewed validator, conditional intervals and deterministic regression results.
The earlier counts below retain their original source and reporting scope.

## Observed evidence

At `79488670091a575474937dd125e1b6f6f4344d77`, all ten PR workflows passed. The
[hosted benchmark suite](https://github.com/edithatogo/glkvm-8021x/actions/runs/52478722933/job/162347700456)
reported 50 tests passed. The new classifier and renderer checks establish
missing-value presentation, not the accuracy of hardware measurements.

Five pages of GitHub Actions artifact metadata were inspected (406 listed
artifacts); no benchmark-labelled raw physical-observation archive was
identified. This is a bounded discovery result, not proof that no raw data
exist: archive contents, private storage and the local gitignored results
directory were not accessible or inspected. Preserve the original historical
summaries and their limitations. Do not regenerate or impute individual
measurements from quantiles, means or standard deviations.

## Versioned evidence intake

Use [the v1 blank receipt](q05-benchmark-intake-v1.json) to record actual
evidence from the responsible data owner. Null means unknown or not yet
established, not zero or a passed gate. The receipt is deliberately
unexecuted and carries no physical-qualification or publication authority.

Before interpreting any data, establish the exact study/protocol revision,
source and artifact identities, measured environment, and observation units.
Keep raw observations immutable in appropriate controlled storage, with a
SHA-256 identity and an access receipt. Public evidence should contain only
redacted metadata; do not include credentials, private screen contents,
network identifiers or device-specific access details.

A versioned observation dataset must distinguish measured, skipped,
unavailable, failed and not-attempted outcomes. Preserve all attempted
observations, explicit missing reasons, units and independent sampling
identities. For absent measurements the value is null; a genuinely observed
zero remains zero. Do not infer the number of independent units from a count
of repeated measurements. Link the immutable raw evidence rather than
publishing a reconstructed dataset.

## Methodological acceptance

| Check | Acceptance evidence |
| --- | --- |
| Provenance | Actual protocol and dataset identities; analysis revision; source and environment binding |
| Measurement integrity | Consistent units and observed/declared resolution; calibration evidence as applicable |
| Denominator | Reconciled attempted, observed, missing and independent-unit counts |
| Design | Predeclared estimand, sampling and dependence structure; rationale for sample size; documented order/warm-up and missing-data policy |
| Uncertainty | Analysis appropriate to the sampling unit and dependence; reproducible estimates and uncertainty from retained observations |
| Tail summaries | Justification based on the actual effective sample and method; otherwise descriptive or withheld |
| Review | Independent scientific review of observations, analysis, exceptions and the scope of claims |

For example, five observed samples in a cell are insufficient on their own
to establish a reliable extreme-tail estimate. Repeated observations on one
device or condition do not establish independent cross-device replication.
Do not use synthetic fixtures as physical data or pool non-comparable
conditions as independent observations. No sample-size requirement or
measurement outcome is invented in this receipt.

## Closure boundary

Q05 requires actual raw observations or a verified restricted-access receipt,
reconciled analysis and independent review. Q04 physical recovery acceptance
remains separate and must not be superseded by benchmark statistics. This
intake specification changes no acquisition code, operational test procedure,
device permissions, or performance behavior; it is evidence governance only.
No physical observations have been generated in this increment.
