# Exact MSRV and locked dependencies — 29 December 2026 UTC

Status: PR #78 was automatically received at
`e51b1cbc32897c55e0cef298d4f29d6c1a28c152` with failed mutation and
patch-coverage acceptance. Its exact 1.99.0 check, 57 tests, lint, existing
builder checks and eight native jobs passed. **Received is not fully qualified.**
The original 1.85.0 failure and first 1.99 Clippy/builder failures remain below.
The [credential and modifier correction](credential-metadata-contract.md)
requires its own hosted qualification and protected receiving.

## Owner and decision

Q07 owns CM-S01/R-S04 compiler and SDK compatibility; Q02 owns existing-workflow
reliability. The baseline is received PR #77 at
`e6d5419eee0f78ad9a5a6302630fdfee7c970ebb`, tree
`2f2aad404e3cad079c2174cbbf95f34e4fcf50bc`. PR #78 owns the recorded compiler
and builder correction; its actual receiving and outstanding acceptance are
reconciled below. The follow-up stays in the same Conductor track.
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
stays unqualified; corrective PRs remain draft until all applicable gates pass.
The actual automatic receiving below did not satisfy this acceptance contract.
Do not use `--ignore-rust-version`, remove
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

## First 1.99 candidate and maintenance correction

Candidate `3ce512744fb74926052d3ef1d2966be2c6a6adae` was tested at merge
`820d053c9956c6f0d19dd8a4a8be58dc460d95ca`, with the same tree
`a090edd6dfaf627ec9ccf0f1c44e6bcce1ab8c33`. Its terminal observation has **36
checks: 34 success and two failure; 11 workflows: nine success and two failure;
33 jobs: 31 success and two failure**. All runs were attempt 1, with no skipped
or cancelled jobs. Skipped downstream steps remain explicit below.

| Original execution | Observed result and boundary |
| --- | --- |
| [Exact compiler, job 162664884911](https://github.com/edithatogo/glkvm-8021x/actions/runs/52571574827/job/162664884911) | Actual Rust 1.99.0 and Cargo 1.99.0; locked check and 57 tests passed, none failed, ignored or filtered. Before/after lock hashes both equal `5425ba2fbd0ed7daca21d8bc759292b6829f7fd5f195dab403547decaf6fd53f`. The strict-shell step containing the final clean-diff assertion passed. |
| [Stable Rust, job 162664778314](https://github.com/edithatogo/glkvm-8021x/actions/runs/52571574827/job/162664778314) | Formatting passed; Clippy failed with nine newly applicable diagnostics: three `collapsible_if`, four `map_unwrap_or`, two `chunks_exact_to_as_chunks`. The lib-test report repeats these same diagnostics. Nextest installation, stable nextest/doctests and the later unsafe-code invariant step were skipped. |
| [Existing fuzz build, job 162664777664](https://github.com/edithatogo/glkvm-8021x/actions/runs/52571574377/job/162664777664) | Failed before target builds: the retained container selected Rust 1.91.0-nightly, below the declared package floor. The run step was skipped. |
| [Native matrix, run 52571574171](https://github.com/edithatogo/glkvm-8021x/actions/runs/52571574171) | All eight jobs passed and eight artifacts were listed. This superseded candidate retains provider outcomes only; its archives were not downloaded for another full byte qualification. |

Rust coverage separately passed all 57 tests and the existing 50% line gate.
Miri passed three with fourteen filtered. The configured six Conductor audits
passed. Python lint suites reported 19 (two capability skips), 87, 77, one and
two tests; coverage suites reported 26, 89, 77, one, two and four. Existing
property suites passed seven plus two. The mutation observation was 29/40
killed (72.5%, eleven survivors), compared with an earlier 27/40; this is a
run-specific result, not evidence of a source improvement. Both separate
coverage publication jobs recorded matching download digests, OIDC token
acquisition and upload queue completion. The patch check reported that coverage was unaffected; no achieved
patch percentage is inferred.

The retained CI receipt has SHA-256
`5eb6777be9ce3d586b23fe8474da6e4712308490f826cf8a9cb927ec5d78b221`;
provider response set
`5fcf66ddb0140d160fce3ecbff0183a95a2d795c45cf2e9ed6704633b605d2c6`;
34-file evidence manifest
`69c63be0eb39c94b5f44bae79081e347b3e9c1bdc776cf477c33fe16fe4fdf85`.
Original logs and their hashes remain in the [adjudication](msrv-adjudication-20261229.json).
This candidate was not received.

The correction applies the nine lint suggestions across seven existing Rust
files. It preserves evaluation order, credential guards, defaults, block
iteration and operation behavior. Independent actual-diff review found no
substantive issue; review SHA-256
`22b0cea4a3032cc1b4f5972f3209f7fb9648f5f66fbdb26c038b19fcb7f869d9`,
with diagnostic/source-binding addendum
`9d8062653603b0f38a97abb9a9401278489ef404d2be3d34d3321094211f7519`.
The APIs fit the declared floor; this static assessment does not replace
formatting, Clippy and regression execution on the corrected bytes.

The [builder decision](../../tech-stack.md#existing-fuzz-builder-compiler-maintenance)
retains the immutable image and selects `nightly-2026-12-28`, installing minimal
host components and `rust-src` with `--no-self-update`. The existing build
script logs Rustup, rustc and Cargo versions. The current upstream image still
selects the old nightly, so merely refreshing its digest is not a fix.
The official dated distribution manifest was checked against its published
checksum; its SHA-256 is
`f68231bd0f8ea92e39d76885e460ec6a056c1f446e8be17bf5268def5aa3f679`.
This records available components, not installed bytes, container/linker
compatibility or hermetic reproducibility. Existing action pins, permissions,
targets, sanitizer, flags and budgets are unchanged. No additional test
campaign is activated. All applicable checks must pass on the final candidate.
The pinned action itself retains a transitive `clusterfuzzlite-build-fuzzers:v1`
image reference; this pre-existing mutable dependency is not converted into
immutable provenance by the project-base and compiler repair. The install
command also does not independently enforce the archived manifest checksum.
Actual-file builder reviews accepted this bounded correction for hosted
qualification, with SHA-256 receipts
`dd07f3b6fe4a8e3b8f58a709ada0022ca759bee029f802d77df44225f6592051`
and `91d048b8ba72a7360ae7d090034d1495b722523ae1c0bb74c9359786f165612f`.

## Received correction and outstanding acceptance

The corrected head `fd4f5abda1331163a60173511428dd464c2611e0`, actual tested
checkout `4e427bceba8897163153124553a9e31cf9f03035` and received commit
`e51b1cbc32897c55e0cef298d4f29d6c1a28c152` share tree
`43cfd299eef4ec7f701be391880e08a2349f3178`. The final PR observation records
**39 checks: 35 success, two failure, two skipped; 12 workflows: 11 success,
one failure; 36 jobs: 33 success, one failure, two skipped**. All runs were
attempt 1, with no cancellation. The skipped jobs were the full Cargo mutation
sweep and benchmark AST smoke; the existing PR-diff mutation job did execute.

| Execution | Original result |
| --- | --- |
| [Stable Rust 52574770815 / 162675915521](https://github.com/edithatogo/glkvm-8021x/actions/runs/52574770815/job/162675915521) | Formatting, denied-warning Clippy and all 57 tests passed; zero skipped and zero doc tests. |
| [Exact compiler 52574770815 / 162677065244](https://github.com/edithatogo/glkvm-8021x/actions/runs/52574770815/job/162677065244) | Actual rustc/Cargo 1.99.0; locked check and 57 tests passed, with zero failed, ignored or filtered. Before/after lock SHA-256 remained `5425ba2fbd0ed7daca21d8bc759292b6829f7fd5f195dab403547decaf6fd53f`; the step containing the final clean-diff assertion passed. |
| [Existing builder 52574770164 / 162675913368](https://github.com/edithatogo/glkvm-8021x/actions/runs/52574770164/job/162675913368) | Rustup 1.29.4, rustc/Cargo 1.103.0-nightly from selected `nightly-2026-12-28`; existing build and four bounded targets passed. This is not broader security qualification or immutable provenance. |
| [PR-diff mutation 52574770334 / 162675927369](https://github.com/edithatogo/glkvm-8021x/actions/runs/52574770334/job/162675927369) | Unmutated baseline passed. Of 13 substitutions, three were caught, three missed and seven unviable; exit 2. The missed cases replaced `resolve_password` with constant results. There was no timeout or harness failure. |
| [Patch check 162680274100](https://github.com/edithatogo/glkvm-8021x/runs/162680274100) | **64.29% against 90.00%**, with five missing changed lines across credential and modifier handling. Original provider percentage was 64.28571; exact annotation line numbers were unavailable. |
| [Native 52574770168](https://github.com/edithatogo/glkvm-8021x/actions/runs/52574770168) | Eight successful jobs and eight artifact metadata records. No ZIPs from this candidate were downloaded for independent archive/member verification; that work belongs to the final corrective candidate. |

Miri passed three with fourteen filtered. The configured six Conductor audits
passed. Both coverage publishing jobs recorded digest agreement, OIDC token
acquisition and upload-queue completion; provider processing completion is not
inferred. The temporary CodeQL neutral observation resolved to success.
The original CI observation has SHA-256
`036fcd795d9d9e90af56b78bfcd6390b71dea5c889b8da5512a74ba5e0455f89`,
provider response set
`23fa00bd0764d414e675d3b281f09c2323a22d72ec2985c322253d37a0906683`
and 23-file manifest
`f5d6e18a11d4b648a87f8ad4e3c48a562a9437b6a20a09c995a23bfedc27f191`.
Original job-log identities and the complete failure summaries are retained in
the [adjudication](msrv-adjudication-20261229.json).

GitHub's [PR #78 timeline](https://github.com/edithatogo/glkvm-8021x/pull/78)
records `auto_squash_enabled` event 41143888367 at `2026-12-29T17:20:51Z`,
merge event 41145292440 at `17:33:54Z`, and branch deletion event 41145295268
at `17:33:56Z`, all attributed to the public account `edithatogo`. The session
integrator did not enable or request that merge. The account event does not
identify which person or automation acted. No branch-protection bypass is
inferred: the nine required contexts were narrower than this package's full
acceptance. The merge preceded the exact MSRV job's completion at `17:34:54Z`
and did not resolve the failed mutation/coverage gates.

The later receiving-branch observation of `e51b1cbc` recorded 34 checks with
32 successes and two skips, and 12 successful workflow runs, all attempt 1.
Those main runs do not replace the PR-only gates. The main CI receipt has
SHA-256 `000f8880e17ed5be421c5a44d29b1bf31a916768e8dbbd009ff405903567cd07`;
its provider bundle is
`1ffba19456b7ca22177d0a9812c1093252f8be253f5ce23ab4676af9477dc63e`.
Keep the corrective PR draft until all applicable acceptance passes; leave
existing thresholds, protections, publication and production-support holds intact.

## Builder evidence limitation

Original successful job 162675913368 also records failed prior-coverage retrieval
and four historical-corpus downloads. Adjacent responses are HTTP 401,
`Bad credentials`; the underlying cause is unknown. Each target started with
one supplied seed file. Provider success is preserved, but historical-corpus
reuse and prior-coverage comparison are not established. No rerun or broader
qualification is inferred; original log SHA-256 remains
`ae05ef5441b464e5d6513c2f2b3df76ee46da15ce083e31aa7f3ce602f587191`.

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
The manifest and source changes also need the applicable existing native checks;
old receipts keep their original identities. The first 1.99 candidate's passing
compiler and native results do not qualify the later lint/builder correction.

The corrected detector includes its own exact workflow path and `ipkvm/`.
Its [original regression](exact-msrv-trigger-red-20261229.json) produced five
passes and one expected failure: a workflow-only change was missed. The
[initial corrected run](exact-msrv-trigger-green-20261229.json) passed all six.
The original [local validation](exact-msrv-local-validation-20261229.json)
remains bound to its original 1.85.0 candidate; a separate current validation
binds the revised workflow in [the correction receipt](exact-msrv-correction-local-20261229.json),
SHA-256 `05d7b7208795901d470907451b99a5cb167c2d11e859d99e6ccd7173fc767fbc`.
All six trigger cases, YAML parsing and the two shell syntax checks passed.
The receipt verifies the first 1.99 candidate's one-field manifest change,
unchanged lock, toolchain file, other jobs, pins and permissions. Its identity
is retained; it is not a later source/builder execution receipt. Local shell
checks do not execute Rust.

## Compatibility and remaining gates

[Cargo's version policy](https://doc.rust-lang.org/cargo/reference/rust-version.html)
expects supported functionality to be verified and treats an increased floor as
a compatibility change. Record it in Unreleased and disclose it in the next
appropriate minor release, without changing or reissuing historical v1.1.0.
This increment does not authorize publication. The declared 1.99 floor is within
the observed Rust window; exact execution at received PR #78 passed, while its
additional assurance acceptance failed. Later corrections need fresh evidence.
Reassess the window with each stable release. This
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

## Subsequent bounded acceptance — 30 December 2026

The earlier PR78 failures above retain their original scope. The final
credential/modifier correction in PR79 subsequently passed strict Clippy,
formatting, 62 ordinary Rust tests, exact locked Rust 1.99.0 checking and 62
selected tests, PR-diff mutation and the unchanged patch-coverage gate.
Independent review and verification of eight original native archives preceded
ordinary protected receiving at `375078f73b76c0c49707aec463b60b5c8948c7b7`.
The [receiving record](credential-receiving-20261230.md) binds candidate, tested
and received identities and separate receiving observations. These results
close the bounded corrective acceptance, without rewriting earlier failures.

The exact compiler-floor claim remains Linux x64 with the recorded feature and
lock selection. Other compiler/platform and minimum-runtime combinations,
modern/operational MCP, real credential stores, package lifecycle, release and
production support remain open. The next release must disclose the compiler
compatibility change; historical v1.1.0 is not reissued. Maintained-client and
inert transport consumer qualification keep their own subsequent gates.
