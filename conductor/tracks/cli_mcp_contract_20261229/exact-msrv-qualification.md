# Exact MSRV and locked dependencies — 29 December 2026 UTC

Status: implemented with local workflow checks; independent review, hosted
acceptance and protected receiving are not established by this authored record.

## Owner, baseline and acceptance

Q07 owns the compiler/SDK compatibility decision under CM-S01 and R-S04;
Q02 owns accurate existing-job selection and maintenance. This increment
corrects the existing Rust CI job and its change detector. It adds no new
workflow, dependency, SDK, application operation or platform-support claim.

The integration baseline is received PR #77 at
`e6d5419eee0f78ad9a5a6302630fdfee7c970ebb`, tree
`2f2aad404e3cad079c2174cbbf95f34e4fcf50bc`. The package continues to declare
`rust-version = "1.85"`. Source identities retained unchanged:

| Input | Git blob | SHA-256 |
| --- | --- | --- |
| `ipkvm/Cargo.toml` | `04405d0781620e3a1f2e2251f6a1f7d4dcae6881` | `d8113269a18078ffc0a35bcd0c885c1145339e477c896d642b67745bf41e98a1` |
| `ipkvm/Cargo.lock` | `2fcf5677a710400a70c1126c33352bb670d79b5d` | `5425ba2fbd0ed7daca21d8bc759292b6829f7fd5f195dab403547decaf6fd53f` |

Acceptance requires the exact Rust 1.85.0 compiler and Cargo identities,
successful locked compilation and existing fixture-test execution on the
recorded Linux x64 runner, and confirmation that the committed lock did not
change. A workflow-only correction must trigger the job. Required repository
checks, independent actual-diff review and normal protected receiving remain
separate gates. Any failure is retained and investigated; an incompatible
dependency cannot be made acceptable by dropping `--locked`, ignoring its
Rust-version requirement or silently raising this package's floor.

## Historical limitation

The [PR #76 receiving-main observation](../release_evidence_20261229/native-profile-receiving-20261229.md)
retains Rust run `52558120481`, job `162617901461`: the requested alias `1.85`
installed **1.85.1**, and `cargo check --all-targets` ran without `--locked`.
That successful observation remains valid for its actual command, compiler and
source. It does not establish exact 1.85.0 or unchanged dependency resolution.

PR #77's documentation-only candidate skipped MSRV under the existing filter;
its stable-toolchain tests are not substituted for MSRV evidence. Its separate
receiving-main results are recorded independently.

## Meaning and limits

The existing job now selects explicit `+1.85.0` for compiler, Cargo, locked
all-target compilation and the existing all-target test suite. It prints the
lock digest before and after, and checks the lock against the Git checkout.
The detector now selects changes to its own exact workflow path as well as
`ipkvm/`. Both existing conditional MSRV and Miri jobs use that detector; their
conditions, runner selection, action pins and permissions remain unchanged.

The [original trigger regression](exact-msrv-trigger-red-20261229.json) ran the
workflow's actual shell in temporary inert Git histories: five cases passed
and the workflow-only case incorrectly emitted `ipkvm=false`. The
[corrected receipt](exact-msrv-trigger-green-20261229.json) passes all six
cases, including Rust source, lock changes, documentation-only changes,
similar workflow names and no changes. These are local selection checks,
not local Rust compilation or execution.

The [focused validation receipt](exact-msrv-local-validation-20261229.json),
SHA-256 `665010bf90d32f1c11c273a57a95627f465ad987543edb2688f34fcdc9427094`,
binds the workflow blob `e4b510782312b7b49412096c7e77dc4d37bed964`, actual
shell/harness hashes, both trigger observations and successful shell syntax
checks. Local actionlint and shellcheck were unavailable; GitHub's existing
workflow validation remains authoritative. No local Cargo command or device
operation ran. An earlier check-only preparation is retained separately in
the original working evidence; the final candidate also runs the existing
fixture tests.

[Cargo's Rust-version guidance](https://doc.rust-lang.org/cargo/reference/rust-version.html)
describes a support expectation that includes verification. The
[`--locked` contract](https://doc.rust-lang.org/cargo/commands/cargo-check.html#manifest-options)
rejects missing locks and dependency resolutions that would change the lock.
The workflow records actual tools and lock identity alongside its result.

Cargo's `--all-targets` selects package targets such as binaries, tests,
examples and benchmarks on the current host. It does not mean the repository's
eight operating-system/architecture profiles. This candidate targets qualification
of one Linux x64 compiler/test profile with the existing feature selection; other
platform/compiler combinations, minimum operating-system runtimes and package
lifecycle remain separate requirements. The existing stable-toolchain native
receipts retain their original source/tool identities.

This does not select `rmcp` 3.17.1, which declares Rust 1.88, or qualify the
modern MCP adapter. The [SDK decision](sdk-decision.md), two-client metadata
acceptance, operational interoperability and full Q07 acceptance remain open.
The release publication and production-support holds remain unchanged.
