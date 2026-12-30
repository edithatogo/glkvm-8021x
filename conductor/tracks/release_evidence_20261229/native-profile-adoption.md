# Q08 consumer native-profile adapter

This is the historical aggregate-adapter receiving record. The separately
retained 30 December transport/profile composition proposal is locally
implemented and reviewed, but its two Python files are excluded from PR83 and
this documentation follow-through. It is not hosted-qualified or received in
this consumer. The received aggregate-only API below remains unchanged.

The [31 December upstream qualification](upstream-qualification-20261231.md)
records actual hosted complete-lock installation and inert F05 contracts at
PR808's tested merge, plus current producer/caller/privacy receiving holds.
Upstream PR808 remains unreceived; consumer pins and workflow installation
remain unchanged until the actual received producer is adopted and qualified.

Status: implemented, locally and hosted-tested, independently reviewed and
received in PR #76 at `2b52f17b0f0db37dbca79806488268fb87b97b29`.
The [receiving record](native-profile-receiving-20261229.md) binds the exact
candidate, original artifacts, coverage and protected receiving evidence.
This increment does not qualify a release, device, minimum runtime or support.

## Ownership and baseline

The Q08 `release_evidence_20261229` track owns this increment. The session
integrator owns CI, programme readiness and receiving; one implementation agent
owns the two new adapter/test files. Development began from protected consumer
main `c82db17943b689f7c6de5bdfbc7da6a758c69d10`. Q07 PR #75 was subsequently
received at `07e3b630781e3b1614da69cd917bd5c110457888`; this candidate is
integrated on that receiving commit before publication. Its complete three-test
stdio and five-test list gates remain intact.

The received producer is Repository Standards
`598ee311a32e246cb1b0c467cfc9e1a3276ba7a4` (PR #783). The consumer will pin the
complete checkout, reuse its production verifier and schemas, and use its
fixture helpers only in tests. Its hash-locked fastjsonschema dependency is
supplied by the same producer's `tooling/estate-evidence-requirements.txt`.

## Design and acceptance

The smallest interface is a function that reuses the consumer's existing
workflow-context validation and required-target selection, converts its trusted
context to the producer's source/run schema, and calls the upstream aggregate
verifier. Expected contract digest, builder policy and freshness window remain
separate caller inputs. Expected targets come from the consumer registry's
primary Must host entries, not from the evidence bundle. The adapter preserves
the producer result and all unconditional holds.

Acceptance requires test-first evidence that the actual eight-target registry
maps correctly; a complete synthetic bundle verifies while held; missing,
extra or substituted targets, mismatched caller context and altered digests
fail; source-lock-only staging cannot satisfy the native profile; and producer
errors propagate without becoming successful verification. Tests must execute
in existing lint and Python coverage jobs with the pinned producer and locked
dependency available. Missing dependencies must fail, not skip. No new verifier,
schema copy, download/execution facility, permission or device operation is
introduced.

The existing tag workflow's two-target staging format remains useful but does
not contain the target-built inventory, audit and full native F05 evidence.
It must not be relabelled or padded with inferred success. The existing held
release boundary remains in place. Actual native production, immutable transport,
inventory completeness, licensing, provenance authentication, independent
rebuild, complete platform/protocol qualification and support/publication
acceptance remain distinct open requirements.


## Local dependency prerequisite

The producer's unchanged dependency lock has SHA-256
`3e66e34227e918ef76e97f9b3494b526e11abb049a9d884c6e85146bbd9f70b4`.
Installation with `--require-hashes --no-deps --only-binary=:all:` succeeded
into an isolated local dependency directory. Installed distribution metadata
reports fastjsonschema 2.22.3, BSD-3-Clause, requiring Python >=3.10; the consumer
development interpreter is Python 3.12.16. This establishes the schema tooling
used for local fixtures, not an inventory of an application binary.

The lint and Python coverage producers obtain the complete immutable producer
checkout and verify its commit before installing this lock. Their explicit
`PYTHONPATH` supplies producer modules and fixture helpers. Type checking uses
explicit extra module search paths; no diagnostic suppression or skip is used.
The authenticated coverage publisher retains its separate permissions and
performs no new repository command. No release workflow pin is changed.


## Implementation and local verification

The adapter contains 45 lines and calls the received production
`verify_aggregate_contract` directly after existing consumer context validation
and target selection. It converts validated run/attempt strings to integers.
No evidence field is invented or promoted to verified release authority.

| Reviewed file | Git blob |
| --- | --- |
| `scripts/native_profile_adapter.py` | `0c72685c50415b559381f4545d72e0f84195036d` |
| `scripts/test_native_profile_adapter.py` | `a8b3cf7f4d49d47bd75bba50ef03c6c1a3b6ffb6` |
| `.github/workflows/lint.yml` | `cbbb2becbf4ab47ad94ed5c2ce35a4170dfcb1b0` |
| `.github/workflows/coverage.yml` | `85ed37e64e0e2b0a01f7828e613a7e90f440c725` |

The genuine test-first red was a missing-adapter import failure after verifying
that the pinned producer and dependency imported successfully; red log SHA-256
`02c85d0d736a9c854338a141f33bd8ede74b1645db7d0ae3c075a9afb660eca9`.
After implementation, Python 3.12.16 passed ten new adapter tests plus 17
existing native-staging tests: 27 total, no failures/errors/skips; green log
SHA-256 `b55bdf0025e94deb6a1e8f016621d05da3283f729cf62a4c9404b89fb44a6084`.
The integration owner passed all 77 tooling tests, including these tests;
full-suite log SHA-256
`5d5857eab390917e502ca58e1785ec559ab35183bb532e4997bab9c6599ee176`.
Counts overlap and must not be added. Four existing coverage boundary tests
also confirm the unchanged publication separation.

After integration on received `07e3b630781e3b1614da69cd917bd5c110457888`
and the scoped Windows linking change, all 77 tooling tests passed again on
Python 3.12.16, with no failures/errors/skips. The current integration log has
SHA-256 `0c357c04be8b74723661757cf319a74596e52c8a6bbcf7e305224ce1ce035d82`.
This repeated local run binds the combined candidate; it does not add 77 new
independent cases or constitute hosted native qualification.

Ruff 0.17.8 check/format, ty 1.5.0 with the declared producer/dependency search
paths, spelling, immutable action-reference inspection and diff checks passed.
The initial formatter findings and test-helper typing diagnostic were corrected
without suppressions. No local native binary or physical device was exercised
by these adapter tests.

## Independent review

A separate correctness reviewer inspected the actual adapter, consumer helpers,
registry, pinned producer and fixtures, then independently passed the ten new
tests on Python 3.12.16 with no failures or skips. The review receipt SHA-256 is
`2f06e5911eece7bb76b6e025dcab16d61ab5343a43b95aa468dee28c07cd8e66`;
its execution log SHA-256 is
`49407ee3515bd87dc55aaf64de2f7e9dccf34ad81e8f8ae317a9eb0624c99ce0`.

A separate architecture/supply-chain reviewer accepted the actual adapter and
workflow changes, independently checking the complete producer pin, dependency
lock/metadata, context/target mappings, held-result semantics and unchanged
OIDC publisher. Its review receipt SHA-256 is
`b58786f2417b707380573b3b21674947582ec2b469a52c442d54eb5d644e8a04`.
Neither review had a substantive finding. These are independent agent reviews,
not human physical qualification or hosted consumer evidence.
