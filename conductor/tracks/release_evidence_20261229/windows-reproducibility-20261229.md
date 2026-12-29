# Windows executable repeatability — 29 December 2026 UTC

Status: the historical metadata mismatch remains established from retained
bytes. A bounded native-build-profile correction is implemented, locally and
hosted-tested, independently reviewed and received in PR #76 at
`2b52f17b0f0db37dbca79806488268fb87b97b29`. The separate receiving-tree
comparison now finds eight matching untouched executable pairs, including both
Windows builds; see the [receiving record](native-profile-receiving-20261229.md).
Release reproducibility and publication/support acceptance remain held.

## Observed source and byte evidence

The initial request-shape native run `52544990745` and formatter-corrected run
`52549740529` have identical application source trees, Cargo manifest/lock,
toolchain declaration, native workflow and evidence helper. Their receipt-bound
stdio test source differs only by the formatter correction. Both eight-target
matrices completed; each archive, executable, selected source binding and
original command-log digest was independently rechecked.

The [eight-target comparison](repeated-build-comparison-20261229.json) reports
six byte-identical executables. Both Windows executables differ. Independent
[PE comparison](windows-pe-comparison-20261229.json), SHA-256
`184767dc5a175d1ba53a6fd38461a7b4c7e0b132585947756b435b6c9c696832`,
finds the following for each Windows architecture:

- Exactly 24 changed bytes across five ranges: four timestamp fields each
  differ in two bytes, and the CodeView/PDB GUID differs in all 16 bytes.
- No changed bytes outside those fields. Executable code sections match;
  `.rdata` contains the changed debug metadata. All other sections match.
- Section layout, linker version 14.52, checksum, PDB age and PDB path hash
  match. Neither initial nor corrected binary has a type-16 REPRO debug entry.

The retained read-only inspection script has SHA-256
`054ca77a97a1c2a012248fdf4f1b57f305c03a13352ac3350969a72e60ff7986`.
No executable was run, patched, normalized or stripped for the comparison.
The original artifacts and unsuccessful repeatability observation remain valid
history even if a later candidate produces matching bytes.

## Bounded correction and acceptance

The existing native helper already supplies target-specific build environment
flags. The candidate adds `-C link-arg=/Brepro` only to the two existing Windows
MSVC build profiles, preserving their C/C++ compiler settings and all other
platform profiles. Rust documents [link-argument pass-through](https://doc.rust-lang.org/rustc/codegen-options/#link-arg),
and its [official bootstrap source](https://doc.rust-lang.org/stable/nightly-rustc/src/bootstrap/core/build_steps/compile.rs.html)
uses this option for MSVC when building Rust itself. That bootstrap choice does
not mean application builds already receive the option.

Microsoft's [PE specification](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format#debug-type)
describes REPRO metadata and hash-derived timestamp fields. A declaration or
header marker alone is not this consumer's qualification: actual untouched
output comparison is still required.

The implementation adds one assignment to the existing Windows build
environment. The strengthened eight-target orchestration test first failed for
both Windows targets, then all 23 helper tests passed after the correction.
The confirmed red log has SHA-256
`ca7b147637952bee643456a6f6b90196b6c08b70b97977b8e6d6038bc4580637`;
the final green log has SHA-256
`971e580dfd57b54294a9f9cb6261dd3441c17c80f8c674541d2e24621cf8a219`.
The earlier test-only mock-indexing error and formatter finding are retained
separately; they are not the behavioral red evidence. The test checks the
recorded environment and every subprocess environment, all other target
profiles, and unchanged qualification/publication flags. Reviewed source
identities are helper blob `3849b16a0686b2033dd911532ec8f74018d978b9` and
test blob `fe7a32aa525afab8081997abb46f471e0b499aca`. Ruff check/format,
type checking and whitespace validation passed locally. These mocked commands
are neither native linking nor executable repeatability evidence.

The receipt records environment overrides, not the full effective compiler or
linker invocation. [Cargo's documented precedence](https://doc.rust-lang.org/cargo/reference/config.html#buildrustflags)
gives inherited `CARGO_ENCODED_RUSTFLAGS` or `RUSTFLAGS`
precedence over target-specific flags. The inspected workflow defines neither;
local dictionary propagation alone therefore does not establish that the
linker used this option. The later hosted PE and untouched-output comparison
records observed REPRO entries and matching outputs; the full effective linker
invocation remains unavailable.

A separate reviewer inspected the actual helper/test changes and behavioral
red, then independently passed all 23 tests on Python 3.12.16. The reviewer
also reran the read-only PE comparison and confirmed the retained differences
without running or modifying an executable. The review accepted proceeding to
hosted qualification after correcting the environment wording above; review
receipt SHA-256 `8b7ab55585a2b6dc57320b0edf41e95ed3e4afdd05485e95f05990cfd8b2759c`,
execution log SHA-256
`9024e78fe36da7484bf8eb6e63cf9ec0d7bdef1cb97d86ec74923481a53b0ea5`.

Acceptance for this bounded increment requires:

1. Test-first offline evidence for Windows flag propagation, unchanged other
   target profiles and unchanged qualification/publication holds.
2. Independent actual-code review and successful required hosted checks.
3. Successful native builds and the complete three-test stdio/five-test list
   suites on the exact candidate; retain source and recorded environment
   overrides, with the actual linker-option effect still to be observed.
4. A separate hosted build of the identical received tree, followed by
   independent archive/executable rehashing and Windows output comparison.
5. Retain mismatches as failures of the repeatability observation. Never edit
   outputs to make their digests agree or infer a full release qualification.

The existing PR and receiving-main native workflows supply the two executions;
no additional deployment target or device operation is introduced. These
observations remain bounded to their recorded source tree and hosted
conditions. Full linker invocation, linker/SDK binary identities, authenticated
release provenance and broader independent release reproducibility remain
separate open requirements. No SLSA level is claimed.
