# Maturity assessment

Status: scoped qualification remains pending.

Reviewed 29 December 2026 against source
`367599d04a475047661376ee071dc552837526e6`. Earlier scores were qualitative
review estimates. This documentation change does not award a new rating.

## Meaning of 10/10

Ten means complete evidence for a declared supported scope and a maintained
process for keeping it current. It does not mean every platform or future
firmware works. All applicable Must requirements must pass. Unresolved recovery
or release-integrity gaps prevent an overall 10 regardless of stronger scores
elsewhere.

For future reassessment use: 0 = unscoped; 1–3 = planned or isolated examples;
4–6 = implemented with material gaps; 7–8 = repeatable verification across much
of the declared scope; 9 = qualified scope with limited lifecycle evidence;
10 = applicable gates and lifecycle requirements evidenced, independently
reviewed and received. Historical estimates predate this explicit rubric.

A Should requirement may be deferred for ordinary delivery. If a dimension's
10/10 criterion depends on it, that dimension remains below 10 until evidence
exists. Deferring the second Linux adapter (R-S03) defers the architecture
portability claim; it does not block maintaining the Comet product.

## Dimension acceptance criteria

| Dimension | Earlier estimate | Required for 10/10 in declared scope | Owners |
| --- | --- | --- | --- |
| Architecture | 8.5 | Shared typed operations; host/appliance boundaries; capability/provider contracts; second real Linux adapter proves separation; design matches implementation | Q01, Q07, Q09 |
| CI and software assurance | 9 | Every declared scope has meaningful checks; failures/skips retained; verification receipts; measured coverage ratchets; independent review, required receiving and maintenance lanes | Q02, Q03, Q08 |
| Security governance | 8 | Applicable controls qualified in this consumer; current guardrails preserved; correct inventories and owners; actual release verification and maintained dependency/incident procedures | Q08, Q09 |
| Cross-vendor interoperability | 6.5 | Register for all six backends with exact firmware/API/ABI ranges; upstream-runtime and hardware receipts for advertised operations; explicit unsupported features and upgrade drift checks | Q03, Q04, Q10 |
| Physical qualification | 4.5 | Exact model/firmware receipts for modes, restart, install/upgrade/uninstall and approved recovery; independent human-access observation; historical restoration failure adjudicated; repeatable maintenance qualification | Q04, Q09 |
| Benchmark methodology | 6 | Validated schema, sanitised raw data, matched conditions, justified samples/quantiles, uncertainty, order/warm-up controls, missing-data reasons and independent replication of material claims | Q05 |
| Distribution | 5.5 | Eight primary packages tested after packaging; minimum runtime and credential behaviour documented; verified aggregate release manifest and actual provenance; install/upgrade/rollback receipts | Q06, Q08, Q09 |
| Documentation consistency | 6.5 | Requirements, design, CLI/MCP schemas, support matrix, help and release claims agree; drift checks; tested installation, diagnostics and recovery instructions | Q01, Q07, Q10 |

## Evidence gaps that remain material

The historical [RM1V2 baseline](../bench/baselines/rm1v2-tier-a.json) records
`restored_human: false`, two expected services false, five samples per measured
capture method, skipped browser capture and unavailable agent diff capture.
This holds that run's recovery qualification. It does not establish the current
device state. Keep the original bytes and add an adjudication/new receipt.

The [PiKVM fixture](../bench/baselines/pikvm-sim-tier-a.json) is `mock: true` and
records inconsistent resolution metadata. Synthetic percentile values are not
physical measurements. New benchmark schema validation must distinguish null,
unavailable, skipped and measured zero; retain the historical fixtures as history.

The [standards assessment](REPOSITORY_STANDARDS_GAP.md) identifies actual release
contract, identity, publication and consumer-verification gaps. The
[matched protocol specification](CLI_MCP_CONTRACT.md) records the legacy runtime
and modern target separately. The [platform design](PLATFORM_SUPPORT.md) and
[target registry](../conductor/platform-targets.json) distinguish two published
packages from the desired eight qualified primary targets.

## Closure and maintenance

For each dimension retain source, exact tested binary/configuration, environment,
requirements, results, failed/skipped attempts, artifact locations, independent
review and receiving commit. Define firmware/dependency/OS changes that trigger
requalification. Use current evidence; stale receipts do not qualify changed
bytes. Record exceptions with an owner, rationale and review date.

Current programme state is [readiness.json](../conductor/readiness.json).
The [plan](../conductor/tracks/maturity_alignment_20261229/plan.md) orders work
without treating documentation completion as product qualification.

## Historical qualification reconciliation — 29 December 2026

[Source-bound adjudication](../conductor/tracks/maturity_alignment_20261229/qualification-adjudication-20261229.md) and [evidence register](../conductor/tracks/maturity_alignment_20261229/qualification-evidence-20261229.json) reconcile the failed historical recovery, simulator pass, source-only vendor pins and synthetic benchmark limitations. They confer no new maturity rating or supported package status.
