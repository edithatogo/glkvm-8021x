# PR82 receiving — 30 December 2026

[PR #82](https://github.com/edithatogo/glkvm-8021x/pull/82) was received through
ordinary protected squash merge at `d185b43dbba751baf6511e104b785e568455c3a6`.
The reviewed head `f933adb57216c56d3478534c47e0f4b28f28f41a`, hosted test merge
`c2454e006a61afc5be21834015bc168453260d99` and receiving commit share tree
`ea2f31a08c76d061f5d38bb59374da46d22a6f5a`. All nine required checks passed;
no protection was bypassed. The completed branch was automatically pruned.

## Evidence and scope

The [receiving record](receiving.json) binds the original provider observation,
[independent source review](independent-review.json),
[hosted result audit](hosted-results.json), [original native audit](native-audit.json)
and [direct Git object follow-through](direct-git-identity-followthrough.json).
The preparation snapshot remains in
[the original increment](../metadata-benchmark-increment-20261230.md).
The original native audit's pre-merge state is historical; this later record
adds receiving evidence without rewriting it.

All 12 PR workflows succeeded. Their 41 terminal checks comprise 39 successes,
two scheduled-only mutation skips, no failures and no cancellations. Lint ran
191 Python tests: 189 passed and two agent-plane methods explicitly skipped
because optional aiohttp/PIL dependencies were absent. The separate Python
coverage job passed 204 tests. Stable Rust and exact Rust 1.99.0 each passed
62 tests; formatting and strict all-target Clippy passed. Miri passed its
three selected pure-Rust tests with 14 others filtered. These overlapping
counts are not independent replications.

The original eight native archives from
[run 52751408792](https://github.com/edithatogo/glkvm-8021x/actions/runs/52751408792)
passed immutable archive/executable, 72 source-binding and 75 command-log checks.
Each target ran three legacy stdio and five device-list methods. Two maintained
official SDK clients passed the isolated legacy `2024-11-05` metadata profile;
their nine fixture methods do not qualify modern or operational interoperability.

Python line coverage was 5,431/5,761 (94.27%) across the exported 57 source/test
classes. Codecov reported 100% patch coverage against the existing 90% target,
and both existing authenticated publication jobs completed. Rust's hosted 50%
floor passed. Its LCOV exported summary (2,446/3,483) and direct positive line
records (2,442/3,408) differ; both original counts and the failed additional
equivalence assertion are preserved. No independently reconciled overall Rust
percentage or upstream defect is asserted by this record.

The corrections qualify bounded reporting and metadata behavior. Minimum OS,
complete runtime/package lifecycle, physical devices, complete protocol,
authenticated release provenance, independent reproducibility, full built SBOM
and production support remain separate acceptance requirements. The publication
hold remains in force.

## Natural receiving follow-through

The ordinary main push and its existing completion follow-up subsequently
finished with all 12 workflows successful: 33 successful checks and two
conditional skips (`Detect ipkvm changes` and `dependency-review`), with no
failed, cancelled or neutral terminal results. The
[derived receiving summary](received-main-checks.json) retains check/run identities
and outcomes. Its hash-bound original remains in the private evidence packet;
account and author identity fields are omitted from this public projection.
No workflow was manually dispatched, rerun or cancelled for this follow-through.

The [received-main native audit](received-main-native-audit.json) verifies
another eight original archives, eight executables, 72 source bindings and
75 command-log hashes from
[run 52755974083](https://github.com/edithatogo/glkvm-8021x/actions/runs/52755974083).
All eight executable sizes and digests match the PR run; archive digests differ.
The [paired comparison](observed-repeatability.json) is observed repeatability
of these two same-workflow executions, not independent reproducibility.
The already reviewed static inspection applies to those identical executable
bytes without repeating it. Every runtime, lifecycle, release and support hold
remains unchanged.

## Coverage accounting adjudication

The subsequent [independent adjudication](lcov-accounting-adjudication.json)
verified 15 distinct file sections and 3,408 unique file/line coverpoints,
with no duplicate DA rows, testcase sections or optional multi-line spans.
Stored `LH/LF` gives 2,446/3,483 (70.2268%); positive detailed `DA` records give
2,442/3,408 (71.6549%). These are two named observations of the same artifact,
not interchangeable estimates to average or substitute.

The [maintained LCOV documentation](https://github.com/linux-test-project/lcov/blob/master/docs/man/geninfo.rst)
describes recomputing summaries from coverpoints. That explains the distinction
between reader conventions but does not establish why this LLVM export's
per-file summaries differ. The artifact lacks merged profiles, instrumented
objects and the internal threshold summary. The exact producer cause remains
unresolved. The original failed equality assertion remains unchanged; the
separately observed successful hosted 50% gate remains successful.
No new coverage execution or speculative defect report was made.
