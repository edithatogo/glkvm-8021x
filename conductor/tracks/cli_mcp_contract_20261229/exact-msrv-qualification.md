# Exact MSRV and locked dependencies — 29 December 2026 UTC

Status: original exact 1.85.0 qualification failed. The proposed policy-aligned 1.99 correction
requires fresh hosted qualification, independent review and protected receiving.
This authored record does not claim those later stages.

## Owner and decision

Q07 owns CM-S01/R-S04 compiler and SDK compatibility; Q02 owns existing-workflow
reliability. The baseline is received PR #77 at
`e6d5419eee0f78ad9a5a6302630fdfee7c970ebb`, tree
`2f2aad404e3cad079c2174cbbf95f34e4fcf50bc`. One existing PR #78 owns this work.
The [design decision D2a](../../design.md#d2a-correct-compiler-support-and-apply-the-existing-maintenance-window)
and [tech stack](../../tech-stack.md#compiler-correction-selected-before-implementation)
record the compiler-support correction before implementation.

The selected candidate declares **1.99** and keeps the current dependency lock.
This explicitly withdraws development compiler support below 1.99. The locked
packages declare a lower bound of 1.88, but that is not the selected support
policy. The authoritative [Repository Standards runtime policy](https://github.com/edithatogo/repository-standards/blob/17dd98be1b5e9851b19c79e0b6d622bd420e1992/registry/runtime-support-policy.json)
requires a floor within two minor releases of stable. Its bytes are identical
at the adopted pin and observed upstream main
`81ea2e3fbd8692ed684bc5a75aa20c36518d3a4c`; registry blob
`dd2e11c644d638e5e8682ecc3e8088d772f80f62`.
Official stable [1.101.0](https://github.com/rust-lang/rust/releases/tag/1.101.0)
was observed on 29 December 2026 UTC, making 1.99 the oldest in-window minor.
No consumer exception is recorded. This is a dated support-policy choice, not
an inference that Rust 1.88 through 1.98 cannot compile the code.

An initial 1.88 proposal at local tree
`683072250c2700c1e84eb5d6f201ad665844d570` passed local workflow checks and
independent correctness review, but was never hosted, remotely published or
received. It is superseded by this policy reconciliation; its patch and receipt
hashes remain in the [adjudication](msrv-adjudication-20261229.json).
The original 1.85.0 failure remains a failure. Older individually compatible
package versions do not establish a maintained 1.85 graph. No dependency, SDK
or application operation changes are selected.

Exact 1.99.0 checking and tests run on the final candidate before acceptance.
A separate diagnostic head is not a policy prerequisite. A failed candidate
stays unqualified and unreceived. Do not use `--ignore-rust-version`, remove
`--locked`, downgrade dependencies without review, reduce tests or bypass checks.

## Original exact-floor failure

Original candidate `7ed7b4ebe768c784866fb528243a104720895438` was tested at
`9fc00bcf275fc2c51cc364eb671117522dd8ed7b`; both have tree
`5b24e10423aea963cceb230f35abff0c0441bc0e`. Its terminal snapshot has **21 checks:
20 success, one failure; seven workflows: six success, one failure**, all attempt
1. All nine branch-required contexts passed, but this scoped acceptance failed.
No job was cancelled or skipped. Native and coverage workflows were not triggered.

[Run 52566925169, job 162648682758](https://github.com/edithatogo/glkvm-8021x/actions/runs/52566925169/job/162648682758)
recorded `rustc 1.85.0 (4d91de4e4 2025-02-17)` and
`cargo 1.85.0 (d73d2caf9 2024-12-31)`, then printed the expected input lock hash.
`cargo +1.85.0 check --locked --all-targets` exited **101**:

| Locked package | Declared Rust requirement |
| --- | --- |
| `icu_collections`, `icu_locale_core`, `icu_normalizer`, `icu_normalizer_data`, `icu_properties`, `icu_properties_data`, `icu_provider`, all 2.4.0 | 1.88 |
| `idna_adapter` 1.2.2 | 1.86 |
| `image` 0.25.10 | 1.88.0 |
| `proptest` 1.12.0 | 1.88 |

The tests, after-lock hash and final Git-diff assertion were **not reached**.
All ten checksums were matched independently to the committed lock using registry
index commit `2b5826a8620e1b3eaca8d330e30a5200b8008612`. The declarations establish
a lower bound for this graph, not a successful 1.88 build. Stable Rust separately
passed formatting, Clippy and 57 tests; Miri passed three with fourteen filtered.
Those results do not replace the failed exact-toolchain acceptance.

[Adjudication and source bindings](msrv-adjudication-20261229.json) retain the
original failure-log SHA-256
`ef9b0b39ac5e31948fa8973065745085c99c65caefb6492a6c50fce9a31ff4a9`,
CI receipt `f6d728367ed29f28d3bbd357705ee6b1897ab8c537cb9df2d0868c671b765809`
and complete provider observation
`36e61674b432b534ffcbefd609ddf5be9d9f3ae98c2441e48a2b44461d8be22d`.

## Historical compiler-selection adjudication

Earlier green MSRV jobs installed alias `1.85` and reported explicit
`rustc +1.85` as **1.85.1**, but then used unqualified
`cargo check --all-targets`. The inspected action at
[`e3de266d830a87de7ef0d2a8fd0427848d6e58f1`](https://github.com/dtolnay/rust-toolchain/blob/e3de266d830a87de7ef0d2a8fd0427848d6e58f1/action.yml),
blob `62252504fab44d94e1bf3a73df1c976b3dec35c4`, sets the global default and no
`RUSTUP_TOOLCHAIN` or directory override. The unchanged project toolchain file,
blob `33893d44f1f0a199f3db7918178b5f751f3f8bbb`, selects `stable`.
[Rustup precedence](https://rust-lang.github.io/rustup/overrides.html) places that
file above the global default; explicit `+toolchain` overrides both.

The old effective Cargo compiler was **not recorded**. The earlier interpretation
as verified 1.85.1 compilation is withdrawn. The original results, logs and frozen
receipts stay unchanged. The representative PR #77 main
[job 162640776318](https://github.com/edithatogo/glkvm-8021x/actions/runs/52564705778/job/162640776318)
log has SHA-256 `c99b2468a8635ae708a85ee65267bf4b8b53e173f124fc385841e8d425687c10`.
It visibly checked or compiled the same ten package versions rejected by 1.85.0.
There is no basis to invent an older resolved graph or a specific stable compiler.
Omitting `--locked` proves neither lock mutation nor lock immutability.

Historical SDK decisions and receipts that say the named MSRV job passed remain
job-result observations, not proof of 1.85 compatibility. The current readiness
fields distinguish installed versions from the unrecorded effective compiler,
with their previous interpretations preserved in the adjudication.

## Final-candidate acceptance

The only manifest change is `rust-version = "1.99"`. Package version 1.1.0,
dependencies, features and the lock remain unchanged. Relevant input identities:

| Input | Git blob | SHA-256 |
| --- | --- | --- |
| Original `ipkvm/Cargo.toml` | `04405d0781620e3a1f2e2251f6a1f7d4dcae6881` | `d8113269a18078ffc0a35bcd0c885c1145339e477c896d642b67745bf41e98a1` |
| Candidate `ipkvm/Cargo.toml` | `3d684cec6f9eaaeb54d74136a7e0eaabb63c32d6` | `9e14fd6509f65b97e3ff51265a2ddeb3268fee7809fd1a5e60e1c93bbda2ff9c` |
| Unchanged `ipkvm/Cargo.lock` | `2fcf5677a710400a70c1126c33352bb670d79b5d` | `5425ba2fbd0ed7daca21d8bc759292b6829f7fd5f195dab403547decaf6fd53f` |

The existing job records actual `rustc +1.99.0` and `cargo +1.99.0` versions,
prints the lock digest before and after, performs both `check --locked
--all-targets` and `test --locked --all-targets`, and verifies no lock diff.
All must finish successfully. Required checks, maintained advisory/licence gates,
independent actual-diff review and ordinary protected receiving remain separate.
The manifest identity change also needs the applicable existing native checks;
old receipts keep their original identities.

The corrected detector includes its own exact workflow path and `ipkvm/`.
Its [original regression](exact-msrv-trigger-red-20261229.json) produced five
passes and one expected failure: a workflow-only change was missed. The
[initial corrected run](exact-msrv-trigger-green-20261229.json) passed all six.
The original [local validation](exact-msrv-local-validation-20261229.json)
remains bound to its original 1.85.0 candidate; a separate current validation
binds the revised workflow in [the correction receipt](exact-msrv-correction-local-20261229.json),
SHA-256 `05d7b7208795901d470907451b99a5cb167c2d11e859d99e6ccd7173fc767fbc`.
All six trigger cases, YAML parsing and the two shell syntax checks passed.
The receipt verifies the one-field manifest change, unchanged lock, toolchain
file, other jobs, pins and permissions. Local shell checks do not execute Rust.

## Compatibility and remaining gates

[Cargo's version policy](https://doc.rust-lang.org/cargo/reference/rust-version.html)
expects supported functionality to be verified and treats an increased floor as
a compatibility change. Record it in Unreleased and disclose it in the next
appropriate minor release, without changing or reissuing historical v1.1.0.
This candidate does not authorize publication. The declared 1.99 floor is within the observed Rust window; execution and
receiving remain pending. Reassess the window with each stable release. This
does not establish continuous drift control, other runtime-policy compliance
or complete Repository Standards adoption.

Cargo `--all-targets` selects this package's binaries, tests, examples and
benchmarks on the current host; it does not select all eight OS/architecture
profiles. The exact floor claim is bounded to the observed Linux x64 profile
and feature selection. Other compiler/platform combinations, minimum OS/libc
runtimes, lifecycle and production support remain open. Stable native receipts
remain valid only for their recorded sources and tools.

The compiler correction does not adopt `rmcp` 3.17.1 or qualify modern MCP.
Measured SDK comparison, two-client metadata acceptance, operational
interoperability, publication and full Q07 acceptance retain separate gates.
