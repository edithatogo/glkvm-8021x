# Bounded metadata and benchmark correction — 30 December 2026

Status: implemented, locally tested and independently reviewed. Exact-candidate
hosted qualification and ordinary protected receiving remain pending in the
[source-bound record](metadata-benchmark-increment-20261230.json).

## Ownership and acceptance

This increment starts from received main
`3196964cffa6fecac987d6c285ae18979da92903` (PR #81).
The maturity track owns integration and evidence; Q05 owns reporting and Q07
owns the legacy metadata correction and bounded fixture-helper maintenance.
Applicable requirements are R-M01/R-M02, the reporting part of R-M06, the
legacy error part of R-M10 and CM-M03/CM-M05. Broader requirements remain open.

The separately prepared Q08 transport adapter and workflow-pin changes are
excluded. They require the received Repository Standards #808 identity and
complete hash-locked tooling. This separation lets the current Rust source
undergo the existing eight-platform workflow while upstream checks complete.
The full Q01–Q10 reconciliation follows as a separate evidence increment.

## Corrections

- Legacy benchmark sections expose their evidence class, including standalone
  soak/fault/chaos input. Synthetic declarations remain visible and physical
  source claims remain unverified. Counts are descriptive observations.
- Missing, zero, Boolean, non-integer and negative soak counts withhold
  quantiles. A valid zero count remains zero; an actual zero latency remains
  `0.00` when a positive count exists. No missing observations are imputed.
- Unknown MCP tool names are rejected before device resolution with fixed
  legacy error `-32602` / `unknown tool`. Names are not echoed. Both retained
  framing modes preserve Unicode IDs and permit later ping/list requests.
- Eight test setup helpers return `Result`, retain context and propagate
  failure through callers. Assertions, dependency bytes and strict lint
  controls are unchanged. Neither `unwrap` nor `expect` suppression is used.

## Verification and review

Python 3.12.16 passed all 92 benchmark tests with no failures or skips.
Exact Rust 1.99.0 passed all 62 tests, with none ignored or filtered, plus
formatting and all-target Clippy with warnings denied. These are local fixture
and loopback results, not hosted, physical or operational-device evidence.
The native stdio suite retains three methods and the list suite five methods;
methods include multiple wire cases and counts must not be added as experiments.

Independent scientific review required empty-sample estimates to be withheld
and source-only declarations to be tested. Those findings were corrected and
re-reviewed. Independent architecture/correctness/defensive-boundary review
accepted the legacy metadata correction. It rejected an initial helper
`expect` substitution; the accepted `Result` correction then passed the same
independent exact-compiler all-target check. Original failures remain recorded.
Review snapshots include their source hashes and retain their exact scope.

Hosted checks must bind the published head and tested merge tree. Existing
native jobs will produce fresh evidence for the changed Rust source; older
eight-platform receipts remain historical. No new workflow, operational
device capability, release permission or dependency is introduced.

## Remaining qualification

This correction does not qualify modern MCP, operational official-client
interoperability, minimum OS/runtime, a physical device, recovery, package
lifecycle, release provenance or production support. The historical RM1V2
recovery failure remains unchanged. Raw physical benchmark observations,
sampling design and measurement uncertainty still require actual evidence.
No numerical maturity increase is awarded.

## Subsequent receiving

This preparation snapshot is preserved. The [PR82 receiving record](metadata-benchmark-receiving-20261230/README.md) records later exact-candidate hosted acceptance, independent original native verification and ordinary protected receiving of the same tree. Broader Q05/Q07 and release/support requirements remain open.
