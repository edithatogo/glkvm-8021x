# Q08 non-release coverage boundary — 29 December 2026

Owner: `maturity_alignment_20261229`. Coverage-boundary receiving:
`d7e3fe3de2293889570282b065ae8c5cf271abc9`, tested head
`832ab97e7ff67e8c41b226da31ea1359ce8c60be`, matching tree
`185bec4cf3526300517d87688a6dccdf65348a27`. The release component remains owned by
`release_evidence_20261229`; remaining non-release controls and release
qualification must be accepted before Q08 closes.

## Implementation and initial local review

The received coverage boundary separates coverage generation from report publication.
The Rust and Python producer jobs run repository tests with `contents: read`
and no `id-token` grant. Each retains its report and exposes the upload's
artifact ID. A publisher matrix consumes those exact IDs and uploads the
explicit report paths to Codecov with OIDC.

The publisher has no repository `run` step. Its checkout persists no
credentials; `plugins: noop` disables Codecov plugins and
`disable_search: true` restricts report discovery. Trusted pinned actions
still execute their own action code.

```mermaid
flowchart TD
  subgraph Generate["Producer jobs: contents read"]
    R["Rust tests and 50% floor"] --> RA["Rust report artifact ID"]
    P["Six Python test suites"] --> PA["Python report artifact ID"]
  end
  subgraph Publish["Publisher jobs: OIDC"]
    D["Download exact ID; digest mismatch fails"] --> C["Codecov explicit file; plugins disabled"]
  end
  RA --> D
  PA --> D
```

The pinned [download action](https://github.com/actions/download-artifact/blob/9000827ccba6bdab643e8b6fd33ac0654aef8333/action.yml)
defaults digest mismatch to `error`. Its
[implementation](https://github.com/actions/download-artifact/blob/9000827ccba6bdab643e8b6fd33ac0654aef8333/src/download-artifact.ts)
extracts a single selected artifact directly into the specified path.
The pinned [Codecov v7.2.0 inputs](https://github.com/codecov/codecov-action/blob/84b928902c8a96b3233d9019a0c1384c2a593d32/action.yml)
support all three selected controls: `use_oidc`, `disable_search` and
`plugins: noop`.

The existing PR trigger, Rust 50% line floor, six Python suites and Codecov
90% patch policy remain in place. `fail_ci_if_error: false` preserves the
existing Codecov service-error behavior; it does not lower the patch target.

| Requirement | MoSCoW | Current evidence |
| --- | --- | --- |
| Keep repository test execution outside the OIDC publisher | Must | Reviewed workflow/four boundary tests and actual separate producer/publisher jobs in received #72 |
| Use producer artifact IDs and fail artifact digest mismatches | Must | Both hosted downloads select exact IDs, enforce mismatch errors and match producer/provider digests |
| Preserve existing PR coverage, test suites and thresholds | Must | Six Python suites and Rust 50% floor pass; Codecov 97.50% exceeds unchanged 90% patch target |
| Observe both hosted publishers and normal receiving on the final source | Must | Verified actual uploads and received #72; source-bound details below |
| Retain source-bound report/artifact receipts and measured coverage ratchets | Should | Report/artifact receipts retained below; further measured ratchets and other non-release controls remain open |
| Record per-flag CI cost and duration | Could | No measurement claimed |
| Promote releases or infer native/physical qualification from coverage | Won't in this increment | Separate Q06/Q07/release/Q04 gates remain open |

### Reviewed local identities

| File | Git blob |
| --- | --- |
| `.github/workflows/coverage.yml` | `d1c67d86f091c36c8f3604a7e4558247b1bbf4da` |
| `scripts/test_coverage_workflow.py` | `d8593fb8b048df35d697d3fcadf693baa0571ede` |

Four ordinary boundary tests passed. Independent review accepted the boundary;
the reported import/format findings were corrected using the repository
configuration, and Ruff check, format check and `ty` passed. The initial local
test-first run reported five assertion failures across four tests; the final
four-test result was independently rerun. That local review snapshot did not
claim hosted execution or receiving. Subsequent observations are recorded below.

## First #72 hosted audit failure and ownership correction

[PR #72](https://github.com/edithatogo/glkvm-8021x/pull/72) was published at
head `158328856807755d42c2252df0a61c2bacdc5220`, tree
`8d4b499270f4fb4bc1b47fd479198ddeae90af37`, parent
`ab31508bffe2914f4b84950fbeff9e2a9739c151`. Its first
[Conductor audit run 52514458399, job 162468042129](https://github.com/edithatogo/glkvm-8021x/actions/runs/52514458399/job/162468042129)
failed on the PR test merge `5f69ad520bdaea785e0a8c6aed5bfab724e6446d`.
The actual log reports `public_maintenance_20261228: fail` and
`completed track still contains unfinished tasks`; all five other audited
tracks passed.

The pinned central checker at `2507ec6f847e2bcc9f5dc44159b15a47c08c90c5`,
blob `39cb523e1cd14288620fa763e70d6b70266a72c9`, correctly rejected
completed Q02 metadata paired with unfinished task boxes. Two boxes described
audit/preview work already verified from the [Q02 receiving receipt](../public_maintenance_20261228/receiving-receipt-20261229.md);
the third described receiving of the new programme reconciliation itself.

The correction at `832ab97e7ff67e8c41b226da31ea1359ce8c60be` dated the two observed
Q02 completions and retained their earlier pending history in prose and source
receipts. At that stage the active [maturity/Q08 plan](plan.md) owned #72's
pending validation/receiving and Q02 metadata recorded
`reconciliation_document_receiving: pending`. The later receiving below
supersedes that pending status. `publication_executed: false` and
`publication_qualified: false` remain unchanged. No Q02 implementation
requirement was moved and the checker was unchanged.

Successful producer jobs alone, or `fail_ci_if_error: false`, do not establish
successful Codecov publication. Acceptance required both publisher logs to
confirm their exact producer artifact IDs and successful uploads, a fresh
Codecov result against the unchanged 90% patch target, a passing Conductor
audit on the corrected source and normal protected receiving. The verified
receiving below satisfies those bounded requirements; the first failed audit
remains evidence.

## Verified #72 uploads and receiving

[PR #72](https://github.com/edithatogo/glkvm-8021x/pull/72) received normally at
`d7e3fe3de2293889570282b065ae8c5cf271abc9` from tested head
`832ab97e7ff67e8c41b226da31ea1359ce8c60be`. The tested head, actual PR test merge
`6975a5d7825df636d4f311ced1042fad02bb407c` and received commit share tree
`185bec4cf3526300517d87688a6dccdf65348a27`. Final checks were **35 successful and two
skipped out of 37**, with **zero failed, neutral or pending**. The skipped
checks were MSRV and Miri; Rust CodeQL analysis and its aggregate both succeeded.

The [corrected Conductor audit](https://github.com/edithatogo/glkvm-8021x/actions/runs/52515323727/job/162470966881)
passed all **six tracks** with the same pinned central checker. This is the
candidate audit of the exact subsequently received tree; it does not claim a
separate receiving-main execution.

[Coverage run 52515323852](https://github.com/edithatogo/glkvm-8021x/actions/runs/52515323852)
passed the Rust producer's **55 tests**, with zero failed or ignored, and the
six Python groups of **26 / 52 / 44 / 1 / 2 / 4 tests**. The producers retained
read-only repository permissions and the existing coverage floors.

| Flag | Producer job | Exact artifact ID | Publisher job | Explicit report / bytes sent |
| --- | --- | --- | --- | --- |
| Python | `162470967842` | `18142476960` | [162471833888](https://github.com/edithatogo/glkvm-8021x/actions/runs/52515323852/job/162471833888) | `coverage-input/coverage.xml` / 27,307 |
| Rust | `162470968165` | `18141008501` | [162471833807](https://github.com/edithatogo/glkvm-8021x/actions/runs/52515323852/job/162471833807) | `coverage-input/lcov.info` / 39,548 |

| Artifact | Producer/provider/download SHA-256 |
| --- | --- |
| `18142476960` | `afbb4eecfa29686ae9817b120ec1e3648f3fabb63b87e989f6b88f7d936ca104` |
| `18141008501` | `d318d104c4ffd1ebdad633d002a5d9121da33bfdf1a17b87b25802060fdbdf6c` |

Independent review matched the producer logs, GitHub artifact metadata and
actual download-action digests. Both publisher logs selected those exact IDs,
retained `digest-mismatch: error`, completed OIDC, found one explicit report
and recorded `Upload queued for processing complete` for the exact tested
head. Disabled report search and `plugins: noop` were present in both
commands. No local download of the report archives is claimed.

Fresh [Codecov check 162472250196](https://github.com/edithatogo/glkvm-8021x/commit/832ab97e7ff67e8c41b226da31ea1359ce8c60be/checks)
passed at **97.50% against 90.00%**. These are actual upload and processed
patch-assessment receipts, not an inference from a successful non-failing
service-error wrapper. The existing Rust 50% floor and Codecov 90% target
were unchanged.

The initial head `158328856807755d42c2252df0a61c2bacdc5220` separately
completed both publishers in [run 52514458480](https://github.com/edithatogo/glkvm-8021x/actions/runs/52514458480):
Python job `162469623740` used artifact `18141263261`; Rust job
`162469623762` used artifact `18141783140`. Both actual uploads were verified,
and Codecov `162470264725` passed at 97.50%/90%. That earlier coverage success
does not change the first Conductor audit's recorded failure.

Receiving accepts the coverage boundary, exact report transport, fixture-test
correction and source-bound document reconciliation. Other non-release
controls, full release qualification and applicable Q06/Q07 gates remain open.
This ledger records that completed event without adding a self-receiving task.

## Received increments and retained qualification limits

| Increment | Received commit | Accepted scope and remaining limit |
| --- | --- | --- |
| [#68](https://github.com/edithatogo/glkvm-8021x/pull/68) | `0c64726701e7c44a4fd85f479a4d7debc0e1d1ca` | Read-only Conductor coherence; the separate source-bound preview is recorded in the [Q02 receipt](../public_maintenance_20261228/receiving-receipt-20261229.md) |
| [#65](https://github.com/edithatogo/glkvm-8021x/pull/65) | `4919b5be2bff843e0bad85f0060b20b41079e18e` | Legacy stdio subprocess baseline; modern MCP and full matched contract remain pending |
| [#67](https://github.com/edithatogo/glkvm-8021x/pull/67) | `58995387f85812a3adc38ff1a5dca6a42592a91e` | Historical evidence/reporting correction; no successful physical recovery or new benchmark acceptance |
| [#69](https://github.com/edithatogo/glkvm-8021x/pull/69) | `f00c3e0d1ab9dbd1b5e183dba610adbb7c3ee65f` | Inert host/archive evidence; no application, musl-runtime or lifecycle qualification |
| [#66](https://github.com/edithatogo/glkvm-8021x/pull/66) | `4666aa83258e18f0a5b8bd39e7b575c453ef44a4` | Held release staging; full release acceptance remains open |
| [#70](https://github.com/edithatogo/glkvm-8021x/pull/70) | `ab31508bffe2914f4b84950fbeff9e2a9739c151` | First shared device-list contract only; full Q07 remains open |
| [#72](https://github.com/edithatogo/glkvm-8021x/pull/72) | `d7e3fe3de2293889570282b065ae8c5cf271abc9` | Coverage boundary, report transport, fixture-test correction and ledger reconciliation; remaining Q08 controls/release scope open |
| [#71](https://github.com/edithatogo/glkvm-8021x/pull/71) | `6f7f4a05c502717c0b7c523d900e4347d7b9ec8b` | Eight-target native build/startup and legacy/list metadata contracts; remaining platform, protocol, lifecycle and release gates open |

### Received #66 retains its publication hold

The final tested head is `8bdfef7de8438763abe72eb1f625937772624201`.
Its tree and received commit `4666aa83258e18f0a5b8bd39e7b575c453ef44a4`
share tree `f5241a472a14d9407b74b8fde955deeb8898a752`.
[Codecov check 162458876249](https://github.com/edithatogo/glkvm-8021x/commit/8bdfef7de8438763abe72eb1f625937772624201/checks)
passed at **96.75%** against **90%**. The earlier check `162330121594`
at `242392e211533a8d98c9759ee006aa1e4ebe92a5` failed at **83.41%**;
that source-bound result and the [release candidate history](../release_evidence_20261229/candidate-receipt.md)
are retained.

Acceptance covers archive/member/source-lock records and held aggregate staging.
Receiving intentionally preserves the tag-publication hold. Native tag
execution, central native F05, exact immutable transport, built inventory/audit,
independent provenance/rebuild and applicable Q06/Q07 acceptance remain open.
That received increment did not close Q08. #72 subsequently received the
coverage-boundary portion of non-release controls; other non-release work and
the release qualification requirements remain open.

### Historical candidate snapshots before #70 receiving

| Candidate | Observed head | Pending scope |
| --- | --- | --- |
| [#70 shared device-list](https://github.com/edithatogo/glkvm-8021x/pull/70) | `144fc27a754499b63504f018a3764edc1d1b8ad8` | Shared typed CLI/MCP application contract; open draft at observation, qualification and receiving pending |
| [#71 eight-primary native builds](https://github.com/edithatogo/glkvm-8021x/pull/71) | `ef9aaa23d1a80344641d0319856d67cc46cb9601` | Actual native-build and bounded no-device check candidate; open draft at observation, qualification and receiving pending |

The integrator supplied these preliminary, source-bound observations on
29 December; they are not final receiving receipts:

- #70 [Rust CI 52512561688](https://github.com/edithatogo/glkvm-8021x/actions/runs/52512561688)
  passed, including MSRV and Miri; [coverage 52512561083](https://github.com/edithatogo/glkvm-8021x/actions/runs/52512561083)
  passed and Codecov reported 98.51%. CodeQL Rust and long automatic checks
  were still running at that observation.
- #71 [native run 52512290063](https://github.com/edithatogo/glkvm-8021x/actions/runs/52512290063)
  passed all eight target jobs. Artifact-byte verification was underway;
  independent review required a timeout-log receipt correction being prepared.
  Final review, receiving and qualification remain pending.

These entries do not award modern MCP conformance, completed eight-target native
acceptance, minimum-runtime support, lifecycle qualification or supported-release
promotion. Later evidence must identify its own source instead of rewriting
these original observations.

### Subsequent bounded Q07 receiving — 29 December 2026

[PR #70](https://github.com/edithatogo/glkvm-8021x/pull/70) received normally at
`ab31508bffe2914f4b84950fbeff9e2a9739c151` from tested head
`144fc27a754499b63504f018a3764edc1d1b8ad8`. Both have tree
`817adf53c42ffa16bc5ee02b53f0a99296818d71`. The integrator verified all 25
executing checks successful, no failed or pending checks, the exact nine
required contexts and Codecov **98.51%**. This supersedes the pending check
state above while retaining its original observation.

The actual [Rust job 162461712277](https://github.com/edithatogo/glkvm-8021x/actions/runs/52512561688/job/162461712277)
logged **55/55 passing tests, zero skipped**, including all **five
`device_list_contract` tests**. The [operation receipt](../cli_mcp_contract_20261229/device-list-contract.md)
retains the earlier behavioral red and intermediate Clippy failure.
Receiving accepts only the first shared typed device-list CLI/MCP contract.
Full modern MCP, other operations, device behavior and release qualification
remain open. #71's historical observation above preserves its then-pending
review correction and artifact verification. Its later bounded receiving is
recorded below with a separate source-bound native receipt.

## Subsequent bounded #71 native receiving

[PR #71](https://github.com/edithatogo/glkvm-8021x/pull/71) received at
`6f7f4a05c502717c0b7c523d900e4347d7b9ec8b`, reviewed head `96a0e60479ff27fa174cccc3a9d2130fb96d9bc8`,
tested checkout `2ccfa972dee6ea892ef55024a4d1d1a7e6e5794c`. All three share tree
`2a2ad5c5f4c364bdbd77ad20927bd5d9bf91db4c`. Its complete final check set was **35 successful
and two skipped out of 37**, with zero failed, neutral or pending. Codecov
check `162475632661` passed **97.31% against 90%**.

[Native run 52516287502](https://github.com/edithatogo/glkvm-8021x/actions/runs/52516287502),
attempt 1, passed all **eight primary targets**: Linux GNU and musl, macOS and
Windows MSVC, each on x64 and ARM64. Each row performed an actual locked native
build, staged `--version`/`--help`, **one legacy stdio test and five matched-list
metadata tests**. This bounded transcript does not connect to device backends.

The independent platform reviewer rehashed all **eight ZIP archives and eight
executables**, verified **72 source-input bindings** and **75 final command-log
digests**, and independently checked static ELF linkage for both musl binaries.
The musl binaries executed on the reported Ubuntu/glibc hosts; no separate
musl-distribution, DNS/trust-store or minimum-runtime qualification is inferred.
Downloaded executables were not run locally by the reviewer.

The [new final native receipt](../platform_support_20261229/native-platform-final-receipt-20261229.json)
is a byte-for-byte copy of that review report, SHA-256
`e32a209f4a67d7ff101d35acaa2a7af61a11e5c4784a5b2e1f5295e786573d93`. The original
[native receipt](../platform_support_20261229/native-platform-receipt-20261229.json)
remains unchanged and records the earlier legacy-only scope.

| Historical source | Run / job | Preserved outcome and limit |
| --- | --- | --- |
| `ef9aaa23d1a80344641d0319856d67cc46cb9601` | [52512290063](https://github.com/edithatogo/glkvm-8021x/actions/runs/52512290063) | Eight original native passes; matched-list suite was not executed |
| `fab4fd8d7c320c990172e90ab4269a9f73abe228` | [52514984027 / 162470008055](https://github.com/edithatogo/glkvm-8021x/actions/runs/52514984027/job/162470008055) | Windows x64 fixture cleanup failed before application build |
| `f292a5e109ae85038215a59cdc9d22fcb26ded3f` | [52515505899](https://github.com/edithatogo/glkvm-8021x/actions/runs/52515505899) | Seven native passes; macOS x64 job `162471790246` cancelled; matrix incomplete |
| `96a0e60479ff27fa174cccc3a9d2130fb96d9bc8` | [52516287502](https://github.com/edithatogo/glkvm-8021x/actions/runs/52516287502) | Final eight-target bounded build/startup and both contract suites passed, with independently verified artifacts |

These receipts keep `qualified_release_or_full_runtime_support: false` and
all target publication flags false. Full runtime and other operations, minimum
runtime, installation/lifecycle, modern MCP, binary reproducibility and release
publication remain unqualified. The platform registry dispositions, remaining
Q06-A/Q06-B work and Q07/Q08/Q09 gates are unchanged. #72's coverage receipt
above retains its own source; #71 does not relabel those earlier uploads.

### Q06 coverage correction received through #72

At #69 head `6eea9c08dbc8e38d62b8c79142d08222e0997123`, Codecov check
`162455725108` reported **88.14%** against the **90%** target.
[Receiving #69](https://github.com/edithatogo/glkvm-8021x/pull/69) does not turn
that historical failure into a pass.

The focused test-only correction received in #72 has nine passing local tests, 95.00%
coverage of `q06_fixture_evidence.py`, and passing Ruff/format/`ty` checks.
Test blob: `4c34505828f54c8554d5399d7718c35bf2dd651c`.
The production helper stays at
`f0d2663f98e20775528816479ec0709a931a30f2`.
Local coverage used Coverage.py 7.15.2's Python tracer on Python 3.13.5.
The hosted script suite passed all 44 tests in run `52515323852`, and the
corrected PR #72 diff passed Codecov at 97.50%/90% on tested head
`832ab97e7ff67e8c41b226da31ea1359ce8c60be`, subsequently received at `d7e3fe3de2293889570282b065ae8c5cf271abc9`.
The 95.00% helper result remains a local measurement, distinct from hosted
patch coverage.

These tests exercise the fixture CLI, recorded host normalization, archive and
receipt bytes, preserved mismatch receipts, and held qualification fields.
Their mocked host observations do not add native-platform executions.

### Central native profile remains held

Repository Standards [#774](https://github.com/edithatogo/repository-standards/pull/774)
was received at `861502242835c78fec6c8c0c702658ad7504b71a`.
Its accepted scope is declared metadata assessment with authority held false.
It does not implement or qualify a native executable F05 release profile.
[Issue #761](https://github.com/edithatogo/repository-standards/issues/761)
remains open. The release component still requires actual target inventories,
immutable transport, provenance/rebuild acceptance and applicable Q06/Q07
evidence before publication.

The [readiness register](../../readiness.json) retains Q03–Q10 acceptance gates
and awards no maturity score from these partial receipts.
