# Benchmark evidence and offline analysis (Q05)

The offline analyzer in `bench/measurement_evidence.py` checks a versioned
latency dataset, preserves missing observations, separates declared conditions
and reports sampling uncertainty for one explicit estimand. It performs no
device operation. Its output never grants physical performance acceptance,
independent replication, a vendor comparison or production support.

The [30 December reporting follow-through](../conductor/tracks/maturity_alignment_20261229/metadata-benchmark-increment-20261230.md)
also labels standalone legacy summaries and withholds soak latency estimates
without a valid positive reported sample count. This preserves the analyzer's
estimand and historical raw files. Its exact local, review and receiving
state is recorded separately from physical benchmark qualification.

## Assessment of the retained evidence

Source inspected: `398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a`. The original
JSON baselines are unchanged by this implementation.

| Retained baseline | Observations reported | Scientific disposition |
| --- | --- | --- |
| [RM1V2](../bench/baselines/rm1v2-tier-a.json) | 15 capture cells: 9 successful summaries, 3 skipped, 3 unavailable; 5 samples in each successful cell | 45 reported measurements across different conditions, with no raw latency arrays. Independence and uncertainty cannot be reconstructed. The separately recorded restoration failure holds physical acceptance. |
| [PiKVM simulator](../bench/baselines/pikvm-sim-tier-a.json) | 12 successful synthetic cells with 20 samples each; 3 skipped | Synthetic fixture, not vendor or physical performance. Metadata says 1280x720 while Tier A says 1920x1080. |
| [NanoKVM simulator](../bench/baselines/nanokvm-sim-tier-a.json) | Same synthetic sections and counts as the PiKVM fixture | Scenes, glass-to-glass, Tier A and Tier B sections are identical. These files do not establish independent replication or a performance difference. |

Original file SHA-256 identities:

| Baseline | SHA-256 |
| --- | --- |
| RM1V2 | `e7b09040f8e4f3560b0275b98ecf763cb96153652a431c79b2dec7ea850b4dbf` |
| PiKVM simulator | `2883be63430e8d80fd374d3458d0c45cef0d2ce958acdcdea0d48ba37ddaf325` |
| NanoKVM simulator | `7055639e92f85b57f7ad1fa6cc9b6009e52a31b56fccecf758d5f7b9a8e63d02` |

The previous [methodology adjudication](../conductor/tracks/maturity_alignment_20261229/qualification-adjudication-20261229.md)
and [Q05 intake requirements](../conductor/tracks/maturity_alignment_20261229/q05-benchmark-methodology.md)
remain applicable. No raw measurements are imputed from the old summaries.

The current acquisition implementation retains summary statistics, runs modes
in fixed human/hybrid/agent order, estimates image token use with fixed
dimensions and supplies no independently verified calibration record. These
limitations need an owner-approved collection protocol before comparative
claims. This increment changes offline interpretation and reporting only.
The previously documented timing tolerances are requirements, not evidence
that a timing instrument meets them.

## Version 1 observation contract

`analyze_observations(dataset)` accepts exactly these top-level fields:

| Field | Meaning |
| --- | --- |
| `schema_version` | Integer `1`; Boolean values are rejected. |
| `evidence_class` | One declared class: `synthetic`, `simulator` or `physical`. Separate datasets are required for different classes. |
| `source_commit` | Full 40-character lowercase source commit identity. |
| `protocol_sha256` | Identity of the prespecified collection/analysis protocol. |
| `environment_sha256` | Identity of the environment record mapping each condition to model/firmware, tested artifact, codec, resolution, network, workload and timing setup. |
| `independence` | `unknown`, or `declared_independent_units` under the assumptions below. |
| `sampling_unit_definition` | Nonempty description of what each `unit_id` represents. |
| `sample_size_rationale` | Nonempty reference or rationale for precision/power and independent-unit count. Presence alone does not validate the rationale. |
| `order_and_warmup_policy` | Nonempty declaration of the applied order, warm-up and exclusion policy. |
| `condition_definition` | Nonempty definition of the condition labels and any departures from the protocol. |
| `measurement_uncertainty_ms` | Nonnegative finite declared instrumental uncertainty in milliseconds, or `null` when unknown. The referenced calibration record must define what this value means. |
| `observations` | Array containing every listed observation slot, including missing outcomes. An empty array has no estimate. |

Each observation has exactly `observation_id`, `condition_id`, `unit_id`,
`status`, `value_ms` and `missing_reason`. IDs and reason codes use redacted
ASCII labels of at most 80 characters; no network, account or screen details
belong here. Observation IDs are unique across the dataset. Repeats from the
same sampling unit share `unit_id`; changing the ID does not create biological
or engineering independence.

| Status | Value | Missing reason | Counted as attempted |
| --- | --- | --- | --- |
| `observed` | Finite, nonnegative milliseconds, including a genuinely measured zero | `null` | Yes |
| `failed` | `null` | Required code | Yes |
| `unavailable` | `null` | Required code; use only after an attempted acquisition could not obtain a measurement | Yes |
| `skipped` | `null` | Required code | No |
| `not_attempted` | `null` | Required code | No |

The analyzer rejects unsupported versions, unknown fields, mixed row-level
contracts, duplicate IDs, Boolean/negative/non-finite measurements and
inconsistent missing-value records. Listed, attempted, observed, missing and
observed-unit counts reconcile within each condition. A listed count is not
independent verification that all planned observations were supplied: the
data owner and reviewer must reconcile the list to the prespecified schedule.

The analysis includes `input_canonical_sha256`, computed over the entire
parsed dataset serialized with sorted keys, compact separators and strict
JSON numbers. This binds the analysis to its parsed input and declarations.
It is **not** the digest of an original file's bytes, a verified provenance
chain or a check of the external protocol/environment artifacts. Retain
original file-byte digests and access receipts in the existing Q05 intake.

## Estimand, dependence and confidence interval

Within each condition, repeated observations are collapsed to a median per
sampling unit. The reported estimate is the **median of those unit medians**.
Every observed unit receives equal weight, regardless of its repeat count.
It is not a pooled observation median, a pooled mean or a treatment effect.
The reported minimum and maximum are descriptive raw observation limits.

`declared_independent_units` means the owner declares independent sampling
units from the same target population, measured with the same repeat protocol,
so their unit medians are identically distributed within that condition.
Neither distinct IDs nor a parser can verify that claim. Correlated sessions
on one device cannot be relabelled as independent devices. The output keeps
`independence_verified: false` even when it computes a conditional interval.

For a complete condition with equal repeat counts and at least six declared
independent units, the analyzer computes a two-sided order-statistic interval
with binomial coverage of at least 95%. For sorted unit medians `X[1]..X[n]`,
it selects the largest integer `k >= 1` for which

```text
1 - 2 * sum(comb(n, j), j=0..k-1) / 2**n >= 0.95
```

and reports the closed interval `[X[k], X[n-k+1]]`. The threshold comparison
uses exact integers; no normal approximation or random bootstrap is used.
The reported coverage is exact for continuous iid unit medians and a lower
bound when ties/discreteness make the closed interval conservative. This is
the binomial order-statistic construction described in
[NIST Technical Note 2119, section 5.3, pp. 32–33 (PDF pp. 40–41)](https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.2119.pdf).

With five units, even the observed minimum–maximum interval has only 93.75%
coverage in the continuous iid case, so a finite 95% interval is withheld.
Six units provide a finite minimum–maximum interval with 96.875% coverage.
**Six is a mathematical boundary, not a sufficient scientific sample-size
recommendation.** Precision, heterogeneity, repeated-measure reliability and
the intended claims still require a justified study design.

Intervals are also withheld when independence is unknown, any listed value
is missing, or repeat counts differ between units. No selective deletion or
imputation is performed. Descriptive estimates remain available with their
counts. Other estimands, paired effects, hierarchical designs, missing-data
models and tail quantiles need a separately justified analysis. This code
does not emit p95/p99 claims or rankings from small samples.

Sampling intervals do not include timing quantization, clock drift, systematic
calibration error or mismatched conditions. Instrumental uncertainty remains
separate. A narrower sampling interval cannot resolve those problems.

## Offline use and reporting

From the repository root, using a supplied, redacted observation dataset:

```python
import json
from pathlib import Path
from bench.measurement_evidence import analyze_observations
from bench.report import write_reports

dataset = json.loads(Path("observations.json").read_text(encoding="utf-8"))
analysis = analyze_observations(dataset)
write_reports({"benchmark_observations": dataset}, Path("analysis-output"))
```

The existing Markdown renderer includes counts, unit-based estimates,
conditional intervals, coverage and withheld reasons. It validates the raw
observation contract before report files are written. The report JSON retains
the supplied dataset unchanged. Legacy Tier A and Tier B projections continue
to preserve raw JSON, but skipped/unavailable tasks display `n/a` and blank
CSV numeric fields. A measured zero remains zero. A rate with an unknown or
zero denominator is not displayed as measured efficiency.

The CSV layout is unchanged, but its `bytes` column now consistently uses
bytes: Tier B's legacy `kb_per_action` summary is converted from KiB (1024
bytes), correcting the former unit mismatch. Tier A values remain bytes per
capture; Tier B values are bytes per successful action, as identified by the
`tier` column. These different estimands must not be pooled. The Markdown
heading now correctly says KiB/action. Historical JSON and exported files
remain unchanged until explicitly rendered again.

The focused regression suite uses deterministic synthetic values only:

```sh
python3 -m unittest bench.test_observation_analysis bench.test_measurement_evidence bench.test_bench.TestReportAndSanitizer -v
```

## Physical evidence still required

The owner and independent scientific reviewer need to provide or verify:

1. A qualified recovery context under Q04 and the exact model/firmware,
   application artifact, source, environment and protocol identities.
2. Immutable raw observations, including failures, skips, unavailable and
   not-attempted slots; original byte digests and an appropriate access receipt.
3. Sampling-unit identity, independent-unit selection, repeat design,
   sample-size rationale, order/warm-up policy and all protocol departures.
4. Observed and declared resolution agreement; matched workloads, codec,
   network, thermal and timing conditions; actual calibration/uncertainty evidence.
5. A reproducible analysis appropriate to those observations and the intended
   estimand, with independent review and replication of material claims.

The existing held Q05 intake remains the acceptance record. This analytical
capability does not supply any of those external observations or close Q05.
