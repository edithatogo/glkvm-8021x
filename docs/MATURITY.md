# Maturity assessment

Status: scoped qualification remains pending.

## Current reconciliation — 31 December 2026

Documentation/evidence PR83 is received at
`daec04a1f37630da0934b3419c8b30fb9a3d162c`; Q06/Q07 functional receiving remains
PR82 at `d185b43dbba751baf6511e104b785e568455c3a6`.
The [upstream qualification record](../conductor/tracks/release_evidence_20261229/upstream-qualification-20261231.md)
adds actual hosted complete-lock installation, both verifier imports, 43 tests
and eight inert F05 cases, while keeping upstream PR808 unreceived and current
producer/caller/privacy dependencies explicit. The consumer adapter proposal
remains local and excluded. All ordinal bands and physical, runtime, lifecycle,
release and production-support holds remain unchanged.

## Previous reconciliation — 30 December 2026

The latest received source recorded here is
`d185b43dbba751baf6511e104b785e568455c3a6` (PR #82).
The [receiving record](../conductor/tracks/maturity_alignment_20261229/metadata-benchmark-receiving-20261230/README.md)
binds its benchmark/legacy metadata correction, 39 successful checks, two
scheduled-only skips and all eight independently verified native archives.
The [offline contract assessment](../conductor/tracks/maturity_alignment_20261229/offline-contract-assurance-20261230.md)
also records complete source-package metadata, independently reviewed static
artifact inspection and the separately pending upstream transport/profile integration.
Its [evidence record](../conductor/tracks/maturity_alignment_20261229/offline-contract-assurance-20261230.json)
distinguishes local tests, independent review, hosted checks and receiving.
The ordinal bands below remain unchanged: these corrections do not supply
missing physical, minimum-runtime, lifecycle, release or support acceptance.

## Earlier receiving checkpoints

Reconciled from the 29 December 2026 baseline
`398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a` through the bounded offline follow-through
received in [#74](https://github.com/edithatogo/glkvm-8021x/pull/74) at
`c82db17943b689f7c6de5bdfbc7da6a758c69d10`, and the bounded legacy request-shape
correction received in [#75](https://github.com/edithatogo/glkvm-8021x/pull/75)
at `07e3b630781e3b1614da69cd917bd5c110457888`, followed by the bounded offline
native-profile adapter and build-profile correction received in
[#76](https://github.com/edithatogo/glkvm-8021x/pull/76) at
`2b52f17b0f0db37dbca79806488268fb87b97b29`. PR #77 received that snapshot and
the bounded current-source official-client observation at
`e6d5419eee0f78ad9a5a6302630fdfee7c970ebb`. PR #78 was automatically received
at `e51b1cbc32897c55e0cef298d4f29d6c1a28c152` with exact compiler, lint,
builder and native-job passes, but failed PR-only mutation and patch coverage.
See the [source-bound adjudication](../conductor/tracks/cli_mcp_contract_20261229/exact-msrv-qualification.md).
It is received but not fully qualified; later main-branch checks do not erase
the failed PR gates. Earlier scores were qualitative review estimates. This
documentation change does not award a new rating.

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

**Historical compiler checkpoint before final PR79 qualification:** the next
paragraph preserves the earlier received and unreceived candidate outcomes.
Current corrective acceptance is stated immediately after it.

Exact Rust 1.85.0 failed against the current committed dependency lock in
[PR #78](https://github.com/edithatogo/glkvm-8021x/pull/78). Earlier green jobs
installed 1.85.1 but did not bind their Cargo command to it; they do not qualify
the advertised floor. The [compiler correction](../conductor/tracks/cli_mcp_contract_20261229/exact-msrv-qualification.md)
received the policy-aligned 1.99 floor and passed exact Linux x64 locked
checking and tests. Its failed additional mutation and patch-coverage gates
remain preserved. The corrective PR #79 passed those two gates on its second
candidate, but that candidate failed Clippy and the privacy guard. Its next
correction still requires exact-candidate acceptance and protected receiving.
These observations earn no maturity increase and do not qualify the compiler
floor on every platform or establish minimum OS support. Stable native receipts
retain their original scope.

**Current corrective disposition:** PR79 subsequently passed all applicable
final-candidate gates, independent review and ordinary protected receiving at
375078f73b76c0c49707aec463b60b5c8948c7b7. PR80 received the maintained-client
legacy metadata and inert transport scope at
db144555d8190355ac8ca208b9368f654e0227f2. The
[source-bound receiving record](../conductor/tracks/maturity_alignment_20261229/client-transport-receiving-20261230.md)
preserves the separate first spelling failure and every qualification limit.
Earlier unsuccessful candidates remain unsuccessful at their original source.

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
packages from eight targets with received build/bounded-contract evidence and still-unqualified production support.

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

## Evidence-based reassessment — offline assurance follow-through

These are ordinal rubric bands, not calibrated measurements or new maturity
awards. A single decimal score would imply precision the evidence does not
support. The older estimates above remain historical and are not comparable
with these explicit gates. Hosted/receiving state of the new increment is
tracked in [readiness](../conductor/readiness.json).

| Dimension | Defensible current band | Evidence basis and gate preventing 10 |
| --- | --- | --- |
| Architecture | 4–6 | Shared typed device-list slice and clear boundaries; remaining operations and second real Linux adapter unqualified |
| CI and software assurance | 7–8 | Required checks, received eight-native-target receipts, independent byte verification, coverage transport and coherence; incomplete declared-scope/lifecycle qualification and coverage ratchets |
| Security governance | 4–6 | Existing dependency/privacy/static gates and fail-closed held release; built inventory, provenance/rebuild and complete consumer controls unqualified |
| Cross-vendor interoperability | 4–6 | Six simulator backends and exact source-pin register; actual upstream firmware runtime and firmware-specific physical capability receipts missing |
| Physical qualification | 1–3 | Historical physical report with failed recovery; no independently accepted repeat or lifecycle series |
| Benchmark methodology | 4–6 | Independently reviewed offline validator/statistical construction and deterministic fixtures; valid physical raw data, sampling design verification and replication missing |
| Distribution | 4–6 | Eight received native build/startup/metadata checks and verified artifacts; minimum runtimes, package lifecycle, complete release evidence and support approval missing |
| Documentation consistency | 7–8 | Requirements/readiness/registry/history reconciled and unsupported recovery claims corrected; operational installation and recovery instructions still need human qualification |

The [follow-through record](../conductor/tracks/maturity_alignment_20261229/assurance-followthrough-20261229.md)
binds these conclusions to actual receipts, review outcomes, owners and remaining
requirements. No dimension is 10/10, and no overall average is awarded. Stronger
CI evidence cannot compensate for failed or absent physical/release gates.


The current release follow-through adds a locally and hosted-tested, independently reviewed and received
[consumer adapter](../conductor/tracks/release_evidence_20261229/native-profile-adoption.md)
and records [Windows executable repeatability](../conductor/tracks/release_evidence_20261229/windows-reproducibility-20261229.md).
Its exact hosted/receiving state is recorded in the [receiving receipt](../conductor/tracks/release_evidence_20261229/native-profile-receiving-20261229.md).
Before the Windows correction, six repeated
native executables matched, while both Windows executables differed only in
linker metadata. That failed repeatability observation remains historical.
After the correction, separate candidate and receiving-tree runs produced
eight byte-identical executable pairs at the same source tree. This bounded
two-run result leaves independent-builder, full-environment, authenticated
provenance and complete release reproducibility requirements open.
These bounded changes confer no higher maturity band or release/support approval.

The current [credential and modifier fixture correction](../conductor/tracks/cli_mcp_contract_20261229/credential-metadata-contract.md)
has historical independent source reviews, and its reconstructed assertion
correction passed local formatting, strict Clippy, the exact library modifier
test and the isolated credential integration test on 30 December 2026 in
Brisbane. A first local command selected zero modifier tests; that result is
preserved and superseded by the explicitly checked library-test selection.
All applicable final PR79 hosted gates, fresh independent final-diff review and
protected receiving subsequently passed; the [receiving record](../conductor/tracks/cli_mcp_contract_20261229/credential-receiving-20261230.md)
binds the exact source and eight original native archives. The earlier failures
remain historical. Two maintained official-client probes subsequently passed
exact-candidate hosted legacy metadata qualification and ordinary protected
receiving through PR80. The [inert native transport consumer](../conductor/tracks/release_evidence_20261229/native-transport-consumer.md)
reuses a received upstream contract and retains all release holds. These bounded
improvements do not alter the maturity bands or close broader acceptance gates.
