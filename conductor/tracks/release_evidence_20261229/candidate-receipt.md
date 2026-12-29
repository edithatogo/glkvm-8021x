# Q08 first consumer evidence receipt — received held staging

Date: 2026-12-29. Reviewed base: `2f240f0a5632e7ff84ad66d0aae8486571e841dd`.
Receiving reconciled against main `398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a`.
The [original receipt](https://github.com/edithatogo/glkvm-8021x/blob/398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a/conductor/tracks/release_evidence_20261229/candidate-receipt.md)
preserves the initial pending-state wording and test history.

## Producer

The native-binary F05 profile remains tracked by
[Repository Standards #761](https://github.com/edithatogo/repository-standards/issues/761).
Existing [F05/SEC-21 #758](https://github.com/edithatogo/repository-standards/pull/758)
was received at `92aa80d788a9540748f2e43c31e58a4ec2008436`. The held native-intake
follow-ups [#774](https://github.com/edithatogo/repository-standards/pull/774)
and [#779](https://github.com/edithatogo/repository-standards/pull/779) were
received at `861502242835c78fec6c8c0c702658ad7504b71a` and
`535380b9da2579ac0a49961c3d9e6cb6bccc5e0d`, respectively. Their metadata
validation does not award native profile acceptance, complete F05 evidence or
publication authority.

[Profile PR #783](https://github.com/edithatogo/repository-standards/pull/783)
was received at `598ee311a32e246cb1b0c467cfc9e1a3276ba7a4`, from reviewed
head `5b343d2c16e7efba188bd1dea57d71654b306aca` and actual tested checkout
`e2f0bfd6c5ff5846e722f51f677cbf52430cdaf2`. All share tree
`b8022ca69d0db9fbea0b1b232f1e618712e31e08`. The three strict required
contexts passed; [policy run 52542602719](https://github.com/edithatogo/repository-standards/actions/runs/52542602719/job/162563989960)
reported 4,829 tests across 371 modules, 140 skips and no failures or errors.
Other checks were still finishing at this receiving observation. Normal
protected auto-merge was used and the completed branch was observed absent.

The [additive native profile](https://github.com/edithatogo/repository-standards/blob/598ee311a32e246cb1b0c467cfc9e1a3276ba7a4/docs/native-binary-release-profile.md)
and exact-target aggregate have independent actual-code review and inert-fixture
evidence. Its closed named selector preserves the original F05 v1 schema's six
kinds; adoption requires no relabelling of executable archives or old-enum
change. The central F05 plan retains superseded candidate results and separate
PR-target startup failures, without changing Actions policy.

The received offline profile binds supplied archive/member, inventory, licence and audit
bytes while retaining unconditional offline publication, provenance and support
holds. Byte-bound reported inventory does not prove target-built completeness
or licence compliance; source-lock inventory remains distinct. Native immutable
transport, producer qualification, actual provenance and independent rebuilds
remain open under #761. Reuse the central contract when qualifying consumer
adoption; no competing local schema or upstream submission is required.

The received consumer staging workflow still pins its shared workflows to
`17dd98be1b5e9851b19c79e0b6d622bd420e1992`. Selected-profile adoption, exact
immutable transport and their consumer fixtures remain open; upstream offline
profile acceptance alone will not satisfy these requirements.

## Local test evidence

The test-first synthetic fixture module failed to import before the helper existed. After implementation, Python 3.13.5 `python -m unittest discover -s scripts -v` in an isolated two-file fixture directory passed eight tests, zero failed or skipped. This was not full repository discovery. Initial uploaded Git blob identities, before the hosted type-check correction below:

- `scripts/native_release_evidence.py`: `18596eb5d3f6b370f878d057d3905ecd58733adb`
- `scripts/test_native_release_evidence.py`: `9bf812e977709b94930ee659024c98b222f57d93`

Fixtures contain inert bytes. The helper never extracts an archive to disk or executes its member. It records exact archive/member/source-lock hashes and the declared run/workflow identity, rejects missing identity, duplicate/unknown targets and mismatched files, and records absent required targets. Even a complete synthetic target set is held; the helper does not award cryptographic provenance, resolved built-package inventory, F05 acceptance, SLSA or publication authority.

## Received workflow boundary

The received workflow removes all matrix release uploads, gives build jobs no release-write permission, stages unique per-target workflow artifacts, checks source/tag version agreement, configures independent verification of exact subjects with GitHub CLI source/signing-workflow constraints in the aggregation job, and retains the observed verifier outputs. A single explicit held publication gate replaces the old publication behavior. The aggregate report retains open provenance gates even if the future independent verification step succeeds until receipts are separately qualified. Only the existing two native build targets are staged; the registry identifies all eight required targets and the remaining gaps.

The existing shared supply-chain source scan is retained but is not represented as a built-artifact audit. The download-by-pattern route is an intermediate stage, not central SEC-21 immutable artifact-ID and digest acceptance. Toolchain pinning, resolved inventory, actual tag execution, hosted cryptographic verification, independent rebuild and release acceptance remain open. Protected receiving of this first staging increment is recorded below; it does not complete Q08. No tag or release was created, changed or published by this increment. No runtime control capability changes.

The original receipt deferred programme readiness reconciliation while Q07 PR #65 owned a concurrent write. That was a historical coordination constraint, not a continuing receiving blocker. The [track plan](plan.md) and [programme readiness](../../readiness.json) record the received staging boundary and the remaining release gates.

## Hosted type-check correction — 29 December 2026

The first candidate `e402c71256cdeaeeaf2b3cd0763da90c42b86ec7` completed seven of eight workflows successfully.
[Lint and Smoke](https://github.com/edithatogo/glkvm-8021x/actions/runs/52469344188/job/162316965582)
failed the `ty` check: `hashlib.file_digest` does not accept the tar member
stream's declared type. The correction hashes bounded read chunks of that
stream directly and strengthens the fixture to check the actual expected member
SHA-256, not just digest length. The type-check failure is preserved here as
the observed red result. All publication holds, workflow permissions and
artifact-selection boundaries remain unchanged. The final corrected head was
subsequently received as recorded below; no tag execution or verified release
provenance is inferred from those PR checks.

## Hosted checks and protected receiving

[PR #66](https://github.com/edithatogo/glkvm-8021x/pull/66) received reviewed
head `8bdfef7de8438763abe72eb1f625937772624201` at
`4666aa83258e18f0a5b8bd39e7b575c453ef44a4`. The reviewed head and receiving
commit both have tree `f5241a472a14d9407b74b8fde955deeb8898a752`.
The exact-head [check records](https://api.github.com/repos/edithatogo/glkvm-8021x/commits/8bdfef7de8438763abe72eb1f625937772624201/check-runs)
observed on 29 December 2026 contain 25 successful checks and two skipped
checks, with no failed or cancelled checks. The skipped MSRV and Miri jobs in
[Rust CI run 52511489034](https://github.com/edithatogo/glkvm-8021x/actions/runs/52511489034)
are not qualification evidence. The earlier type-check and patch-coverage
failures remain historical results; the [track plan](plan.md) retains the
coverage correction and unchanged threshold.

The received source identities are:

- `.github/workflows/release.yml`: `ca750e70f59037734f9f067a7b084294356cd851`
- `scripts/native_release_evidence.py`: `6a6384d14da6263d50d17e471a70bf547aace71d`
- `scripts/test_native_release_evidence.py`: `e8bf2577b36b42e8d73019870ef06d592812b662`

These receipts establish the first held staging increment and its ordinary
PR checks. They do not establish a hosted tag run, a complete eight-target
release, package lifecycle or minimum-runtime qualification, accepted native
F05 evidence, independently verified provenance, reproducible binaries or
publication authorization.
