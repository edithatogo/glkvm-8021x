# Legacy tools/call parameter contract — 29 December 2026 UTC

Status: implemented, independently reviewed, hosted-tested and received in
[PR #75](https://github.com/edithatogo/glkvm-8021x/pull/75) at
`07e3b630781e3b1614da69cd917bd5c110457888` on `2026-12-29T15:22:00Z`.
This bounded CM-M05/CM-M08 increment starts from received
`c82db17943b689f7c6de5bdfbc7da6a758c69d10` and leaves overall Q07 open.
Initial failed and corrected successful candidates remain separately identified below.

## Requirement and correction

The [official dated schema](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/b01915d4bbce59b39f65a36a89282f40e72921a4/schema/2024-11-05/schema.ts)
requires a string `params.name` and, when supplied, object `params.arguments`.
That source defines JSON-RPC Invalid params as `-32602`; schema blob
`b8ff883fdc2d46d22ca5cae54cbcce42ab72ad13` was independently inspected.

The previous handler defaulted malformed names to an empty name and passed
nonobject arguments into dispatch. The configuration-only list operation
accepted those arguments as success. The correction checks the request shape
before dispatch and returns a fixed `invalid tools/call parameters` protocol
error with the original request ID and no result. The message echoes no
provided name or argument data. Omitted arguments retain their empty-object
default; valid object arguments and existing operation-error handling retain
their previous behavior. No SDK, dependency, protocol revision, toolchain or
operation capability changes.

## Test-first observation and source applicability

Two Rust tests were added before the production correction. Each covers 17
malformed shapes, ping continuation and three valid object/default cases, using
an empty `FleetConfig`. One uses newline stdio; the other tests the separately
retained Content-Length compatibility mode. The original legacy subprocess
test remains byte-identical, giving three stdio tests in total.

Cargo, rustc and rustup were unavailable locally. An equivalent bounded Python
transcript ran against the retained Linux x64 musl executable, SHA-256
`2908d869d6339aa8e3d2492c0febc870b714257a6e34847917e527ba43398a9e`,
with an explicit empty configuration. It returned exit 1: 34 expected
malformed-shape assertions failed, while 44 positive checks passed. Both
processes exited successfully with empty stderr. Of the malformed calls, 24
were incorrectly reported as ordinary tool errors and ten as successful lists.
These are local original-binary observations, not green Rust source tests.

The [original JSON receipt](tools-call-shape-red-20261229.json) is retained
byte for byte, SHA-256
`9fc1fc089497070aec3aa25a9d002465cdd467a0ac60daa903a421cd929c0716`.
Its six original application tree/blob bindings match received `c82db179…`;
the provider's immutable original source is
`2ccfa972dee6ea892ef55024a4d1d1a7e6e5794c`. The retained red transcript's
Python harness SHA-256 is
`30496aa3db03c7d1ab704bde293cb8587094faae0fb73a46fe721901dd81c0a2`.
The receipt contains every observed case and original output digest; no
physical, device-operation or modern-protocol qualification follows.

## Native integration and independent review

The existing native helper now runs the whole locked release stdio suite and
requires exactly three passed tests with zero failed, ignored, measured or
filtered tests. Five existing device-list tests remain separately required.
No workflow, runner or target is added. Incomplete suite results stay failed
and held, before device-list execution. This prevents the new source tests
from being silently omitted by the old single-test selection.

Helper tests first reported 23 tests with 20 expected failures from the old
selection; the corrected helper passed all 23. The full 67-test tooling suite
also passed locally; those counts overlap. Red/green hashes and exact reviewed
helper/test blobs are recorded in programme readiness. Ruff check/format and
diff checks passed. Fresh independent actual-code reviews accepted the Rust
boundary and the helper integration without a substantive finding. Reviewers
verified the red receipt and all four retained stdout/stderr hashes. Source
inspection found no apparent new MSRV requirement; the later hosted compiler
observation and its limits are recorded below.

| Initially reviewed file | Git blob |
| --- | --- |
| `ipkvm/src/mcp.rs` | `7384e73475021442e400c3a2bd4cef6643fa871a` |
| `ipkvm/tests/stdio_contract.rs` | `9d65ed9e82ad31e2884c19564727758bfd799971` |
| `scripts/native_platform_evidence.py` | `8b717d14315a56c6b190e75bcfc1ed445cf93750` |
| `scripts/test_native_platform_evidence.py` | `b94b32e4407d57839b53fbf0e25405c36b515141` |

## Remaining qualification

The received compilation, rustfmt, Clippy, Rust execution and bounded native
receipts below close this request-shape increment only. The separate local
official-client receipt still describes the older exact artifact; it is not
relabelled as a client test of the new handler. Unknown-tool mapping, per-tool semantic
validation, modern MCP, two maintained official clients, cancellation/EOF,
minimum runtime, operational interoperability and release/support acceptance
remain open. Neither test framing exercises a configured device.


## Initial hosted attempt and formatter correction

PR [#75](https://github.com/edithatogo/glkvm-8021x/pull/75) first reviewed head
`f7d5092150896cbe60a5120623190174007bb72c` was actually checked out as
`6ba1dd43ae74ff280050290df4b734bd574666cf`; both have tree
`1e6093bc97442de129435d97f42d80477e230843`.

The original Rust [coverage execution](https://github.com/edithatogo/glkvm-8021x/actions/runs/52544990647/job/162572260256)
passed all 57 tests, including both new parameter-shape tests and the complete
three-test stdio suite, with no failures, ignored or filtered tests. It used
`cargo llvm-cov --locked --all-targets --fail-under-lines 50`. The unchanged
50% gate passed; no achieved percentage is inferred from the log. Provider
coverage artifact `18153539917` has SHA-256
`a5703f4e98d933be3c59fb6e7d139e155b08aff67f06cf20e141d983b2a4477a`.
This provider digest alone is not independent artifact rehashing.

The separate Rust [CI job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52544991397/job/162572262844)
failed `cargo fmt --check` at `2026-12-29T15:02:06Z`, before Clippy or that
job's test command. Its only requested change expanded one test array into
multiline form. The correction applies that exact formatting with unchanged
request semantics and assertions. The failed check remains part of the history;
coverage success does not replace format, Clippy or protected receiving.
The corrected candidate therefore required fresh applicable hosted checks;
their later observed results are recorded separately below.

Independent review confirmed the exact formatter-proposed layout and optional
trailing comma, with unchanged request expressions, order, framing and test
count. The corrected test blob is
`3d9a55925d3365a47f9c6e8177f16b444b28ca76`; the production handler and
native helper/test blobs remain unchanged. No local rustfmt execution is claimed.

The initial [native matrix](https://github.com/edithatogo/glkvm-8021x/actions/runs/52544990745)
completed all eight jobs successfully at the same tested checkout. The reviewed
helper requires all three stdio and five device-list tests on each target.
Independent download/rehashing at the initial snapshot covered Windows ARM64 artifact
`18153699695` only: archive SHA-256
`19e1f2123c292f6cc214797b0f3db6435f6ff94c8411ab48fb246fc946ab1729`,
executable SHA-256
`779c1b20e6e6b4eba5738ab90eeda60b9e0d850d3f76034cfe521e0c119381e9`,
nine source bindings and nine original command-log hashes, with the complete
three/five-test summaries. Provider success for the other seven targets did not
then establish independent archive rehashing. This first candidate remains
unreceived because its formatting gate failed.

The terminal initial-head snapshot at `2026-12-29T15:11:39.144Z` contained
40 check runs: 37 success, two skips and the one formatter failure, with no
pending, cancelled or neutral checks. All 12 workflow runs were terminal:
11 succeeded and Rust CI failed at formatting. The patch coverage check
`162584018091` reported 100.00% against the unchanged 90.00% gate. These results
remain bound to the initial head; corrected-candidate checks are separate.

Subsequent read-only inspection completed all eight initial-run archive and
executable rehashes, 72 source-file bindings and 75 original command-log digests.
The retained initial verification report has SHA-256
`d7cabbf2c4545dbbba46a5c324472755bd6e895400f47e898428bf5c69e4b530`.
It confirms three stdio and five device-list tests per target, without failed,
ignored, measured or filtered tests. This additional byte verification does
not erase the initial formatter failure or make that candidate received.

## Corrected candidate, native evidence and protected receiving

The corrected reviewed head
`0e1b012374a76e6d352e1dfab041f2a0cf810332` was actually tested at
`9a9e59553a1270975ded044327a5577949812a9b` and received at
`07e3b630781e3b1614da69cd917bd5c110457888`. All three commits have tree
`a50ef5a3d45c5763a14b0d2a78d041c55e9b78d4`. The production handler and
native helper/test blobs above are unchanged; the received stdio test blob is
the formatter-corrected `3d9a55925d3365a47f9c6e8177f16b444b28ca76`.

At `2026-12-29T15:20:55.995Z`, the corrected head had 40 terminal checks:
38 success, two skipped, no failures, cancellations, pending or neutral checks.
All 12 workflows succeeded on attempt 1. The two conditional skips were
`cargo-mutants sweep (ipkvm)` and `AST mutation smoke (bench/metrics.py)`;
an interim CodeQL neutral result resolved to success.

| Hosted evidence | Observed result |
| --- | --- |
| [Rust CI, run 52549734052, job 162588632924](https://github.com/edithatogo/glkvm-8021x/actions/runs/52549734052/job/162588632924) | `cargo fmt --check`, Clippy with `-D warnings`, and 57/57 nextest tests passed with zero skipped; doc tests reported zero tests. |
| [Rust coverage, job 162588629551](https://github.com/edithatogo/glkvm-8021x/actions/runs/52549733174/job/162588629551) | All 57 tests passed, including three stdio and five device-list tests. The unchanged 50% line-coverage gate passed; the log is not used to infer an achieved percentage. |
| [Coverage workflow 52549733174](https://github.com/edithatogo/glkvm-8021x/actions/runs/52549733174) | Rust and Python producers passed. Both separate OIDC publishers passed and recorded matching producer/download digests. [Patch check 162590302489](https://github.com/edithatogo/glkvm-8021x/runs/162590302489) reported 100.00% against the unchanged 90.00% gate. |
| [Native workflow 52549740529](https://github.com/edithatogo/glkvm-8021x/actions/runs/52549740529) | All eight primary hosts passed 23 helper tests and the locked release-build, complete three-test stdio, five-test device-list, version and help gates. |
| [Conductor audit, job 162588629413](https://github.com/edithatogo/glkvm-8021x/actions/runs/52549733383/job/162588629413) | All six track audits passed. |
| [MSRV check, job 162588919297](https://github.com/edithatogo/glkvm-8021x/actions/runs/52549734052/job/162588919297) | Installed Rust 1.85.1, then passed unqualified `cargo check --all-targets` without `--locked`; the effective Cargo compiler was not recorded. The [adjudication](exact-msrv-qualification.md) withdraws the earlier 1.85.1 compatibility inference. No test execution or lock immutability is established. |
| [Miri, job 162588919325](https://github.com/edithatogo/glkvm-8021x/actions/runs/52549734052/job/162588919325) | Three selected tests passed, 14 were filtered, on Rust 1.103.0-nightly. |

The independent read-only hosted observation report has SHA-256
`5ef325f4637d5296df6cdad9ca1fee4e061bded6b627c0bb6366c01fe50cd1e9`.
It retains exact check/run/job identities, source-tree equality, original log
excerpts, coverage transport digests and the intermediate observation history.

The [corrected native verification receipt](../platform_support_20261229/native-request-shape-receipt-20261229.json)
is copied byte for byte from the independent archive inspection, SHA-256
`86a0b753e59ce6ec05f96f4de41c8dd02b57efc0303a619dadcbbee942c88a90`.
It records eight archive and executable rehashes, 72 source-file bindings and
75 original command-log digests. Every target's original logs show all three
stdio and five device-list tests passed with zero failed, ignored, measured or
filtered tests. Windows source inputs match the exact Git source after the
documented LF-to-CRLF checkout conversion; other targets match Git blob bytes.
A separate reviewer rechecked both candidates' retained archives, binaries,
source bindings and command logs without executing any downloaded binary.

GitHub reports PR #75 merged at `2026-12-29T15:22:00Z`; the receiving commit's
tree matches the reviewed and tested tree above. The completed branch
`fix/mcp-request-shape-receiving-20261229` was pruned and a subsequent ref lookup
returned 404. The bounded hosted and receiving acceptance items in the
[plan](plan.md) are complete. The broad Q07 phases remain open.

These records establish bounded host contract execution and byte consistency.
They grant no physical-device, minimum-runtime, package-lifecycle, operational
client, modern-protocol, release-reproducibility or production-support approval.
The native receipt retains `held` disposition and publication authorization false.

## Separate postmerge native observation

The automatic push [run 52551391479](https://github.com/edithatogo/glkvm-8021x/actions/runs/52551391479)
on received `07e3b630781e3b1614da69cd917bd5c110457888` failed, with seven
successful jobs and one failed macOS x64 job `162594384090`. Its 23 offline
helper tests and preparation passed. Rustup then failed DNS resolution while
fetching the stable-channel checksum; native build and contract execution were
skipped. Finalization succeeded, but artifact creation also failed with
`ENOTFOUND`. The broader DNS cause and whether it was transient are not
established. Provider success for the other seven jobs is not an independent
artifact rehash.

The [original postmerge failure receipt](../platform_support_20261229/native-request-shape-postmerge-20261229.json)
has SHA-256 `54e3df51b62c58c0f03e7d198701931c2e6f09aef94ba072074cc7523d393477`.
The retained decoded UTF-8 job log has SHA-256
`269d87d81aec4389e588501ebbe2d52df13a10132f7c4af42c315acf2df10db3`;
this identifies decoded connector text, not raw provider transport bytes.
No rerun was requested. This separate failure does not erase the successful
candidate matrix above or establish a code regression. The subsequent Q08
adapter and Windows linking changes were absent from this source; their
required new candidate and receiving-tree executions remain separate.
