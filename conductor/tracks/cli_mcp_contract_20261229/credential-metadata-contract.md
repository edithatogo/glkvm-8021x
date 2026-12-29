# Credential and modifier fixture qualification — 29 December 2026 UTC

Status: implemented, locally checked for documentation/coherence and independently
reviewed for hosted qualification. Local Rust execution, hosted results and protected receiving are pending for
this correction. The code review object is not an execution or receiving receipt.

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
below. The modifier and child-fixture bindings remain unchanged.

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
