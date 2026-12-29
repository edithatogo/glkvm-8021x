# Q08 offline native-profile receiving — 29 December 2026 UTC

Status: the offline consumer adapter, existing-job fixture integration and
bounded Windows build-profile correction are hosted-tested, independently
reviewed and received. The separate receiving-tree native comparison is
recorded below. Full release and production-support qualification remain open.

This dated snapshot records an already received implementation. Its own new
receipt text was authored afterward and is not attributed to the implementation
tree. The snapshot's eventual protected receiving is visible in Git history;
it does not require a recursive self-receiving edit.

## Source and protected receiving

| Identity | Value |
| --- | --- |
| Pull request | [#76](https://github.com/edithatogo/glkvm-8021x/pull/76) |
| Previous protected main | `07e3b630781e3b1614da69cd917bd5c110457888` |
| Reviewed head | `5605ffc2fcb9ac78c2179b116e788074998946db` |
| Actual hosted checkout | `90e0164bb55448794624574567358a20b14edb99` |
| Receiving commit | `2b52f17b0f0db37dbca79806488268fb87b97b29` |
| Tree shared by reviewed, tested and receiving commits | `08a869cb14a7f6b2dd8af0f1684f3ad497e0d555` |
| Receiving time | `2026-12-29T15:57:52Z` |
| Method | Ordinary protected squash with exact expected head |

Immediately before receiving, active ruleset `30374837` had strict status
checks, nine required contexts and no bypass actors. All nine passed. All
37 observed checks were terminal: 35 successful and two conditionally skipped,
with no failure, cancellation, pending or neutral result. All ten workflow
runs succeeded on attempt 1. The completed branch
`feat/native-profile-consumer-20261229` was automatically pruned; its ref
subsequently returned 404.

## Exact-candidate hosted verification

| Receipt | Observed scope and outcome |
| --- | --- |
| [Lint 52556173491 / job 162611080900](https://github.com/edithatogo/glkvm-8021x/actions/runs/52556173491/job/162611080900) | The 19-test suite completed with two capability skips; suites of 87, 77, one and two tests passed. The 77-test scripts suite named all ten new adapter tests. |
| [Rust 52556174450 / job 162611083696](https://github.com/edithatogo/glkvm-8021x/actions/runs/52556174450/job/162611083696) | Format and Clippy with warnings denied passed; 57/57 nextest tests passed, zero skipped; doc tests reported zero tests. |
| [Coverage 52556173728](https://github.com/edithatogo/glkvm-8021x/actions/runs/52556173728) | Rust producer passed all 57 tests and the unchanged 50% line gate. Python suites of 26, 89, 77, one, two and four tests passed. No achieved total line percentage is inferred. |
| [Patch check 162612135335](https://github.com/edithatogo/glkvm-8021x/runs/162612135335) | 99.22% against the unchanged 90.00% requirement. |
| [Conductor 52556173657 / job 162611081169](https://github.com/edithatogo/glkvm-8021x/actions/runs/52556173657/job/162611081169) | All six existing track audits passed. |
| [Native 52556173706](https://github.com/edithatogo/glkvm-8021x/actions/runs/52556173706) | All eight primary hosts passed 23 helper tests, locked release compilation, the complete three-test stdio and five-test list suites, version and help gates. |

Lint and Python coverage independently checked out the complete received
producer `598ee311a32e246cb1b0c467cfc9e1a3276ba7a4` and successfully installed
its unchanged hash-locked schema requirements with `--require-hashes --no-deps
--only-binary=:all:`. The pinned file specifies fastjsonschema 2.22.3 and has
Git blob `f71301855d28740ba44ca6fb0c6bf814e5ca1d36`. The tested producer is
not a floating upstream main checkout.

The two conditional check skips were MSRV and Miri; the candidate changes no
`ipkvm/` paths. Their earlier PR #75 executions remain separate evidence and
are not presented as new PR #76 results. The interim CodeQL neutral observation
resolved to success and is retained in the original observation history.
Repeated suite counts overlap and must not be added as independent cases.

Both coverage publishers completed their OIDC steps and recorded exact
producer/provider/download digest agreement. Rust artifact `18158689759`
has SHA-256 `103dd030fb3e8dfba164f6059ec92f8beb74df93a75b3bf4ad2aa60f40f0a446`;
Python artifact `18159726313` has SHA-256
`ac475ec15e0632e174a86f4c7effaa3a87bad69e8798d18dbfd814a8ec37c09f`.
This records successful coverage transport and publication steps; release
publication remains held.

The retained source-bound CI observation is 85,036 bytes, SHA-256
`3e9b113d610a2ac715d95167647e04010833b71070bb612cdc6b00655f44537a`.
It preserves exact check/run/job identities, 16 complete decoded-log hashes,
selected original excerpts, coverage relationships and observation history.

## Independent candidate artifact inspection

The [candidate verification receipt](native-profile-candidate-receipt-20261229.json)
is copied byte for byte from the independent inspection, SHA-256
`28e0a772f5894d9c14c073ec3bae62cea327de14bd704f1e1fd3da63ea9a3bea`.
The reviewer rehashed eight original ZIPs and eight executables, checked
72 source bindings across nine selected receipt inputs and verified all
75 original command-log hashes. The application source is also bound by the
actual immutable checkout and its complete tree; the nine inputs are not
represented as an exhaustive inventory of application sources.

All targets passed three stdio and five list tests with zero failed, ignored,
measured or filtered tests. Windows receipt inputs match exact Git contents
after the documented LF-to-CRLF checkout conversion. No downloaded executable
was run or modified by the reviewer.

The [Windows profile observation](windows-profile-candidate-observation-20261229.json),
SHA-256 `521cf95a2ccdc8845deb9032c637cb3d5740bdf255829891877f342772c262e2`,
checks helper blob `3849b16a0686b2033dd911532ec8f74018d978b9`, verifies the
six unchanged non-Windows override profiles and the exact additional Windows
`-C link-arg=/Brepro` override. Both Windows executables contain PE type-16
REPRO metadata, with linker header version 14.52. The report preserves raw
timestamp integers, GUIDs and section identities without treating hash-derived
timestamps as build times.

This first hosted observation alone establishes neither repeated-output
equality nor the full effective linker invocation. Its PDB bytes and complete
linker/SDK binary identities were not retained. The independent artifact-review
receipt has SHA-256
`114bddae3b784e6d347ce060cec7d34a9f5a39a677f5921e59e8d3fa5a215fb0`.

## Independent review and preserved findings

The [adoption record](native-profile-adoption.md) retains the genuine test-first
adapter failure, ten new fixtures, local integration tests and separate
correctness/architecture/supply-chain reviews. The [Windows record](windows-reproducibility-20261229.md)
retains the two expected Windows red cases, 23 passing helper tests and the
separate actual-code/PE review.

Final document/readiness review accepted the received candidate after correcting
the distinction between prior received implementation and newly authored
receipt text. Receipt SHA-256:
`34f3ba6c45966ad50ec851d33711948c0e9626332d826f3d000c524232cd66a0`.
The final two-file correction of stale Q07/Q10 status statements was separately
reviewed; addendum SHA-256:
`07ca9cbd3dfa4138733479cc3f999054fb5549353c3ff0c24adda14151803c4b`.
No substantive finding remained before publication.

The narrow `eh_fram` spelling entry preserves an actual eight-byte PE section
name. The initial false-positive log is retained with SHA-256
`1e8b29ae704dba91c6a547fe437008eb31cc01f9809e50893410a1e74e7a65c0`;
no evidence file or directory was excluded. Earlier Rust formatting failures,
native cancellations, the six-match/two-mismatch pre-correction comparison and
the [separate PR #75 postmerge DNS/upload failure](../platform_support_20261229/native-request-shape-postmerge-20261229.json)
remain historical observations. The successful new candidate does not erase them.

## Separate receiving-tree qualification

The automatic native [run 52558119822](https://github.com/edithatogo/glkvm-8021x/actions/runs/52558119822)
uses received commit `2b52f17b0f0db37dbca79806488268fb87b97b29`. All eight
jobs succeeded on attempt 1. The [receiving artifact receipt](native-profile-received-receipt-20261229.json),
SHA-256 `d20a0c3c7695776652938a5257282f4d4535ced3e4f39098d8c8f1bfbda535d9`,
independently verifies eight original archives, eight executables, 72 selected
source bindings and 75 command-log hashes. Every target again passed all three
stdio and five device-list tests without failed, ignored or filtered cases.

The [untouched-output comparison](candidate-receiving-comparison-20261229.json),
SHA-256 `6d276bbc31784242ac3208ad6350bef6e3db7d6ad995dd3a02a3d3b3617bef2b`,
finds **eight of eight byte-identical executable pairs**, including both Windows
architectures. Both runs use tree `08a869cb14a7f6b2dd8af0f1684f3ad497e0d555`.
All nine selected source inputs, recorded tool outputs, environment overrides
and host metadata agree for each pair. Their provider job and runner identities
are distinct; this does not establish physical-machine, cache or trust-domain
independence. Archive bytes differ because their evidence includes run-specific
identities. Both Windows outputs retain type-16 REPRO metadata.

The independent comparison reviewer retained receipt SHA-256
`0c9b515685e60fcb52972fe19f95096f0abd72f7f297fc59964e853196a37595`.
The integrator separately rehashed all sixteen original ZIPs and directly
compared all eight executable pairs, with receipt SHA-256
`a2ce10f9ed9b4bdcee853b4c9e08c3c518608fb45816f76cd240764703dd3273`.
Neither comparison executed, normalized, patched or stripped the binaries.
This is a successful bounded two-run observation. Moving toolchain/image
channels, the full inherited environment, effective linker invocation, complete
linker/SDK identities, PDB bytes and independently controlled rebuild conditions
remain limitations. Full release reproducibility stays unqualified.

## Receiving-main verification

The final observation at `2026-12-29T16:07:59.484Z` records **34 checks: 32
successful and two skipped**, with no failure, cancellation, pending or neutral
result. All **12 workflow runs** succeeded on attempt 1, including two distinct
merge-reconciliation runs. The conditional check skips were `Detect ipkvm
changes` and `dependency-review`.

The source-bound CI receipt is 238,791 bytes, SHA-256
`38eecdfc4afc662df7041fb8bf6d810c444faad77dbf6715451a0c56c49039ae`.
It retains original check/run/job identities, observation history and hashes
of twenty complete decoded logs. Its functional results are:

- Rust format, Clippy and all 57 nextest tests passed, with zero skipped tests
  and zero doc tests. The MSRV action installed **1.85.1**; the following
  unqualified Cargo command did not record its effective compiler and omitted
  `--locked`. The earlier interpretation as actual 1.85.1 compilation is
  withdrawn in the [compiler adjudication](../cli_mcp_contract_20261229/exact-msrv-qualification.md).
  The original receipt and logs remain unchanged; neither 1.85 compatibility
  nor lock immutability is established by this job.
- Miri passed three tests with fourteen filtered out. Those filtered tests are
  not Miri-qualified.
- Lint completed its 19-test suite with two absent-dependency capability skips,
  then passed suites of 87, 77, one and two tests. Coverage passed suites of 26,
  89, 77, one, two and four tests. Counts overlap across suites and runs.
- Both jobs used the exact pinned producer and hash-locked dependency. All ten
  adapter tests were named in lint. All six Conductor track audits passed.
- Property suites passed seven and two cases. The existing mutation gate killed
  **27 of 40 mutations (67.5%)** against its unchanged 60% floor; **13 survivors**
  remain. The mock profile gate supplies fixture evidence only.

The Rust coverage artifact `18160646342` has SHA-256
`71785f41bee65bf95b86c6495b5db51a537b8df2ee513618761bf3d7ff3f6141`;
Python artifact `18159308213` has SHA-256
`9eb472e1f8bfd46c20e87a4ab6de21db34d8e60a1b082b62dc95db618f1e1897`.
Both OIDC publication paths and producer/provider/download digests agreed.
The unchanged Rust 50% line floor passed; no achieved line percentage or
receiving-main patch percentage is inferred.

The [current-source official-client observation](../cli_mcp_contract_20261229/official-client-metadata.md)
is separately local-only. It uses this tree's verified Linux x64 musl executable,
an empty configuration and the existing guarded probe, with one official client
and legacy negotiation only. It does not expand hosted or operational evidence.

## Remaining acceptance

The received adapter uses real consumer policy to exercise a held offline
contract. The actual tag staging remains a two-target source-lock report and
has not become a native F05 producer. Complete built inventories and licence
review, immutable native artifact transport, authenticated provenance,
controlled independent rebuilds, minimum runtimes, package lifecycle, modern
protocol acceptance and publication/support decisions remain open.

The [readiness register](../../readiness.json) remains the current programme
authority. Q03–Q10 retain their full acceptance gates. The [owner recovery
instructions](../maturity_alignment_20261229/q04-physical-recovery.md),
[benchmark methodology](../maturity_alignment_20261229/q05-benchmark-methodology.md)
and [consolidated follow-through](../maturity_alignment_20261229/assurance-followthrough-20261229.md)
distinguish physical observations and external decisions from engineering
still available. No maturity score, SLSA level or production-support approval
is awarded by this receiving record.
