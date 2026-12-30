# Credential and modifier fixture qualification — 29 December 2026 UTC

Current status: the final corrective scope was independently reviewed,
hosted-qualified and received through PR79 at
375078f73b76c0c49707aec463b60b5c8948c7b7; see the
[receiving record](credential-receiving-20261230.md). The following preparation
checkpoint and every earlier failure remain historical.

## Historical opening checkpoint before final PR79 qualification

Status: the reconstructed assertion correction passed local Rust checks on
30 December 2026 in Brisbane. The second hosted candidate's Clippy and privacy
failures remain preserved below. Fresh final-diff review, all applicable hosted
checks and protected receiving remain pending for the latest changed bytes.
The earlier review objects are not execution or receiving receipts.

## Owning scope and baseline

Q07 owns preservation of credential and application semantics under R-M11 and
CM-M05; Q02 owns the existing assurance gates. This is a bounded follow-up in
`cli_mcp_contract_20261229`, based on main
`e51b1cbc32897c55e0cef298d4f29d6c1a28c152`, tree
`43cfd299eef4ec7f701be391880e08a2349f3178`. The integrator owns shared
Conductor, readiness and documentation files. No competing work package is
created for the same correction.

PR #78's original [mutation job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52574770334/job/162675927369)
passed the unmutated baseline but missed three constant replacements of
`resolve_password`. Its [patch check](https://github.com/edithatogo/glkvm-8021x/runs/162680274100)
failed at 64.29% against 90.00%, identifying missing changed lines in credentials
and modifier parsing. These original failures are the regression motivation;
the [compiler adjudication](exact-msrv-qualification.md) preserves their source,
logs, automatic receiving and limitations. Neither gate is waived.

## Smallest correction

The credential integration fixture starts its own exact selected test in
isolated child processes. It clears the inherited environment, supplies only
an explicit case and synthetic password when applicable, and forwards
`LLVM_PROFILE_FILE` only when configured for coverage. Cases require the exact
nonempty value or the exact missing-credential error for empty and unset values.
Each child prints its completion marker after the assertions; the parent checks
both successful exit and that marker, so selecting zero tests cannot pass.
It uses no hosts, password files, Keychain service, SSH or wake command.

A private function accepts an inert lookup callback to exercise the existing
Keychain decision. Tests cover absent service, disabled platform, lookup failure
and successful return, checking when the callback may execute and its arguments.
The public resolver retains environment → macOS Keychain → password file →
error ordering. `Zeroizing`, file protections and real platform gating remain
unchanged. These tests do not exercise macOS `security`, real stored credentials,
interactive prompts or operating-system Keychain permissions.

A second private function extracts the existing modifier-array conversion.
Pure fixtures cover missing, null, nonarray, empty and mixed arrays, preserving
string order, empty strings and duplicates while filtering nonstrings. Dispatch
guards, rate limiting, key parsing and backend order remain unchanged. This
targets existing conversion behavior; it does not introduce strict per-tool
semantic validation or execute a tool, backend or device operation.

There is no new dependency, public API, advertised protocol version, workflow,
coverage exclusion or mutation exemption. Existing thresholds and limits remain.

## Source-bound independent review

The three code files were frozen at review object
`5de6e85d9d4163c0684e8bb8235b8e261adc105b`, tree
`258a228ddde8e54d80c333442b1cad5dcd58240b`, with sole parent `e51b1cbc`.
These bindings describe the first candidate before the layout-only correction
below. The child-fixture binding remains unchanged. The modifier binding is
historical and is superseded by the assertion correction below.

| File | Git blob | SHA-256 |
| --- | --- | --- |
| `ipkvm/src/creds.rs` | `034b9c1a12ab819b77f641f0a816d4be0370f94a` | `45e8733497a9c68ad6f94b8b68f1b011316fcfe071d94ef089a9122a7b723e39` |
| `ipkvm/src/mcp.rs` | `9074e2531f325f83431381096c3e7c4f971fdeb1` | `bd8d0fc3af4892a9f82d9cfcb3eff7851a5e64f305eceae387d7d77a75093541` |
| `ipkvm/tests/credential_contract.rs` | `ce3acd576c75424596c32a04e22c097a6f0ec32e` | `a4084edc7ed142b40abb0c2371302b04ded0931114c70ebaf2b9d5a368fdb1e0` |

The architecture/correctness reviewer inspected the actual helper changes and
saved review SHA-256
`3ff8a4ab15a13bb7539dedc6198ae1ff322cf9d1678f576fd69ebac8d115550d`.
That reviewer authored the child fixture; its separate privacy/maintainability
review was performed by a different agent, receipt
`44875cab4962f2cf21100052ecde0cfbfc9c2f9b6e76c6781e773955ec577111`.
A third independent code/evidence review is
`499cd1566684ba69e6b04baac44a7a13174263da138fb9fe6cd7af7bbdbb9a8b`.
All accepted the actual code for hosted qualification without blocking findings.
The recovered filesystem bytes were independently rehashed and matched the
remote review object. No reviewer claims local Rust compilation or execution.

The local documentation check at tree
`ef9f4e9a175ec7e1103b1dd508e690541cf60ed5` passed all 23 Conductor track
audits, local-file links in 12 changed Markdown files, parsing of three changed
JSON files and all three reviewed code bindings. Whitespace and repository
typos checks passed. Local-file checks do not validate Markdown anchors.
The retained local receipt has SHA-256
`c4b09fa9aa4cc00c29a4f35d1e5b4d782946cf0e48078097642fedda5d67ae25`.
This is a documentation/source check, not Rust or hosted execution.

## Acceptance and remaining boundaries

The corrective PR remains draft until the exact candidate passes applicable
formatting, strict Clippy, ordinary tests, exact locked 1.99.0 checks/tests,
existing coverage and PR-diff mutation gates, dependency/privacy/static checks,
Conductor checks, existing builder checks and the eight native build/contract
jobs. Independent archive/member/source/log verification binds the final native
artifacts without executing downloaded binaries. Native stdio/list receipts
remain bounded to their selected suites and do not imply native execution of
every new credential test.

Only after successful candidate checks and independent review may it become
ready for ordinary protected receiving with the exact expected head. Record the
receiving commit/tree and branch cleanup separately. The narrower GitHub required
context set is not the whole package acceptance contract.

Modern protocol, strict per-tool semantic schemas, SDK/resource comparison,
two maintained official clients, operational interoperability, minimum runtimes,
real Keychain integration, physical lifecycle and full release evidence remain
open. Publication and production support remain held.

## Initial hosted attempt and layout correction

First head `94e83112be6f11516a94b9cebdcf960895f21ddd` ran at
`dade21f3c435c54132b99db42359adaf867298f7`; both share tree
`2f1a8e6893005d55bee0d56bd8f6843b27bb6ee1`.
[Formatting job 162700535002](https://github.com/edithatogo/glkvm-8021x/actions/runs/52581857226/job/162700535002)
failed `cargo fmt --check` with exit 1. Its sole diagnostic expands the three-case
array in `keychain_guard_does_not_invoke_unavailable_lookup` across lines.
Clippy, nextest installation, nextest/doctests and the unsafe-invariant step
were skipped. Original 33,160-byte log SHA-256:
`15f67e4315f0139183a96d2c6118d891429892ddca7d11a36c014eb5a12fe269`.

The correction follows that exact diagnostic, including the optional trailing
array comma. Expressions, values, cases and assertions are unchanged. The new
credential source blob is `d2af1d5773d8939237ac6690ca37d21820cd1a7f`, SHA-256
`f8159119da0a8a98495047d77431b56fb6e3a1d34ef94bef79713b925b641632`.
Independent actual-diff review matched the original formatter output; receipt
SHA-256 `c52655faf19d0ec92e2c193e29e1dcb233ade82a53e045fcf66675ec465dc851`.
This static comparison does not claim a local rustfmt execution. The corrected
candidate must pass all applicable hosted gates before receiving; this draft
retains the first failed source and all original execution results.

## Second hosted attempt: original failures retained

The second head `3dd13872e0723b1464d26e496e47b661ee22cca2` ran at
`f48ce1becb80b4295230c92490e382fcf5222fc8`. Their tree is
`530f6eff7295aff39c78dd41f9b782a8675f40ac`; the temporary merge's other
parent is received main `e51b1cbc32897c55e0cef298d4f29d6c1a28c152`.

Original provider responses recovered on 30 December 2026 in Brisbane show
12 terminal workflows: ten success and two failure. All used attempt one;
none was cancelled. Forty check runs comprise 36 success, two failure and two
skip. The 38 workflow jobs comprise 34 success, two failure and two skip.
The two scheduled-only mutation jobs were skipped; the PR-diff mutation job
executed. These are historical candidate results, not checks for the new bytes.

| Gate | Original observation |
| --- | --- |
| [Rust CI](https://github.com/edithatogo/glkvm-8021x/actions/runs/52584719314/job/162710493536) | Formatting passed; `clippy::assert_is_empty` failed at the modifier fixture with exit 101. Nextest installation, nextest/doctests and unsafe-invariant verification were not executed. |
| [Privacy](https://github.com/edithatogo/glkvm-8021x/actions/runs/52584718684/job/162710491444) | Gitleaks reported five detections, one reviewed nonsecret and four blockers. They concern two source identities in readiness and their temporary-merge copies; the original failure is preserved. Presidio scanned 387 of 388 selected entries, with 18 advisory findings, zero blocking findings and one skipped submodule; coverage was incomplete. |
| [Exact MSRV](https://github.com/edithatogo/glkvm-8021x/actions/runs/52584719314/job/162710610463) | Explicit Rust/Cargo 1.99.0 locked checking and 62 tests passed; the lock remained unchanged. This is Linux x64 evidence. |
| [Rust coverage](https://github.com/edithatogo/glkvm-8021x/actions/runs/52584718606/job/162710491611) | All 62 tests passed. The separate [patch check](https://github.com/edithatogo/glkvm-8021x/runs/162712289550) passed its 90% floor at 97.80220%; two changed lines remained uncovered. |
| [PR-diff mutation](https://github.com/edithatogo/glkvm-8021x/actions/runs/52584718500/job/162710490727) | Sixteen substitutions tested: eight caught, eight unviable, zero missed and zero timeouts. Unviable substitutions are not counted as caught. |
| [Miri](https://github.com/edithatogo/glkvm-8021x/actions/runs/52584719314/job/162710610715) | Three selected tests passed; fourteen were filtered. |
| [Conductor](https://github.com/edithatogo/glkvm-8021x/actions/runs/52584718516/job/162710491209) | All six tracks selected by the hosted workflow passed. |
| [Existing builder](https://github.com/edithatogo/glkvm-8021x/actions/runs/52584718607/job/162710491345) | The job succeeded, while prior-coverage retrieval and four corpus downloads reported HTTP 401 `Bad credentials`. The underlying cause remains unestablished. |
| [Native platforms](https://github.com/edithatogo/glkvm-8021x/actions/runs/52584718741) | All eight jobs passed and eight artifact records were recovered. No archive was downloaded or independently rehashed for this superseded candidate; final-candidate byte verification remains required. |

The recovered original Clippy log is 59,981 bytes with SHA-256
`fc3e6b2ee96546cbe47a31c0a0701e3413531fa918ec446aa6dfb91e2bbee44a`.
The privacy log is 48,550 bytes with SHA-256
`ee43bdb8e275775e1e75f154f9c0675d390f0f137ba485370735972398c06185`.
Both exactly match the earlier reported identities. The new recovery receipt,
which binds the original responses and eight decoded job logs, has SHA-256
`b0adbaa0586164aac0cd4ee4194914a3778d6ae8924f0e53f6a819aed02bf2ea`.
It is a recovery of existing evidence, not a new hosted execution.

## Reconstructed correction and fresh local verification

The resumed scratch workspace no longer contained the earlier unpublished
correction or its local logs. Published source and original hosted records were
restored. The earlier local report identified receipt
`4fddb5dcfec6a4f608fd31bebbedaf8dc6b9a549eb84b2d600fa9e333c3aea2b`;
its original bytes remain unavailable and were not recreated. Historical
review and execution references above retain their original scope. Fresh
review of the reconstructed final diff is required.

The single code change uses an equivalent empty-array equality assertion,
which supplies the actual value in failure diagnostics. The reconstructed
`ipkvm/src/mcp.rs` is 30,509 bytes, blob
`58656e241707be665850d9c193950f01eec5f61a`, SHA-256
`7eb128044ad77e5b23ac10488558d62926db5769ce2e67790338936997433cbc`.
This matches the earlier reported corrected source identity. Production code,
the lock, public behavior, fixtures and thresholds are unchanged. The two
public credential-source identities in readiness use explicit `git-blob:` and
`sha256:` notation; their decoded values are unchanged. The historical privacy
finding still needs the received central exact-identity review, followed by
this consumer's own hosted check.

Fresh local execution used Rust 1.101.0
`4fe83d837d4fb63f0c49e9bf5c74ea07cb8ced25`, Cargo 1.101.0
`6b5fa4792519f6f5da5af5cc67d7f00ae8170532`, and LLVM 23.1.8.
The isolated installer matched its official HTTPS checksum sidecar before
execution; this is not a complete authenticated toolchain-provenance claim.
Formatting and locked all-target Clippy with warnings denied passed. The
isolated credential integration test passed one method.

The first modifier command selected the binary target and ran zero tests.
Its exit zero is not accepted as a modifier-test pass; the original log and
receipt remain preserved. The corrected command explicitly selected the
library and exact named modifier test, and the verification required that
test's result: one passed, zero failed or ignored, eighteen filtered. No
repository test or threshold was weakened to correct the selection.

All 387 tracked regular-file bytes, modes and the Conductor gitlink remained
unchanged throughout these local commands. `Cargo.lock` retained SHA-256
`5425ba2fbd0ed7daca21d8bc759292b6829f7fd5f195dab403547decaf6fd53f`.
The actual execution was in a dirty worktree at HEAD `3dd13872`, with only the
assertion correction applied; the documentation updates were made afterwards.
Final local verification receipt SHA-256:
`1687b503c6b6529d3bb6664e6ec034def8720c48a95435e3566d772420ce4439`.
These are bounded local checks, not the full Rust suite, hosted qualification,
eight-platform execution, real Keychain integration or physical observations.

The existing draft and publication hold remain until the received upstream pin,
fresh independent final-diff review, all applicable exact-candidate hosted gates,
final native artifact verification and ordinary protected receiving are complete.

## Received upstream prerequisite and final consumer integration

[Repository Standards PR #794](https://github.com/edithatogo/repository-standards/pull/794)
was received through ordinary protected squash merge at
`dc1e1c1a673b05ea7fbf5dfb07c62a309b0553e0` on
`2026-12-30T00:09:55Z` according to the PR receiving record. The Git commit
committer timestamp is separately `2026-12-30T00:09:54Z`. Its reviewed, tested and receiving tree is
`f37759c54c883b6fbb63ec7bf971d1c3796b0bc8`. This consumer adopts that exact
received revision. The retained 451-entry registry reviews the two original
public source identities; historical temporary-merge copies and unrelated F01
findings remain unadmitted. The source proof does not weaken scanner behavior
or claim complete-history cleanliness.

All 43 upstream checks finished before readiness: 34 succeeded and nine were
skipped. Policy selected 5,060 tests with 154 skips and no failures, errors,
crashes or timeouts. Both complete privacy actions and the maintained dependency
audit passed. The original 21-workflow draft snapshot retains 19 successes and
two zero-job startup failures; two further zero-job failures followed readiness
and the PR description update. These failed automation attempts are preserved
separately from executed qualification. The hosted packet manifest is
`d96bf240aaeb594d97dc74a4d97c70b2f3544148d764009a78bf175da166cd70`.

The final consumer candidate combines this pin with the previously reviewed
assertion correction and the separately reviewed nine-file documentation
catch-up. Those documentation changes retain the exact platform registry and
all existing qualification boundaries. The Rust assertion, committed dependency
lock and native receipt producer retain their reviewed bytes. Consumer privacy,
Rust, coverage, mutation, native archive verification and protected receiving
still require fresh results on this candidate. No upstream result substitutes
for that consumer evidence.

## Subsequent protected receiving — 30 December 2026

The preceding candidate statements are historical. All applicable final
candidate gates, independent final-diff review and original eight-platform byte
verification subsequently passed. PR79 was received at
`375078f73b76c0c49707aec463b60b5c8948c7b7`; see the separate
[receiving record](credential-receiving-20261230.md). Earlier failures and
missing evidence retain their original dispositions. Broader Q07, release and
support gates remain open.
