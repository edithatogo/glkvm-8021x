# Q08 first consumer evidence receipt

Date: 2026-12-29. Reviewed base: `2f240f0a5632e7ff84ad66d0aae8486571e841dd`.

## Producer

Native-binary F05 profile request [Repository Standards #761](https://github.com/edithatogo/repository-standards/issues/761), coordinated with existing [F05/SEC-21 #758](https://github.com/edithatogo/repository-standards/pull/758). No competing central changes. Per-target F05 plus aggregate profile is a proposal, not an accepted schema.

## Local test evidence

The test-first synthetic fixture module failed to import before the helper existed. After implementation, Python 3.13.5 `python -m unittest discover -s scripts -v` in an isolated two-file fixture directory passed eight tests, zero failed or skipped. This was not full repository discovery. Exact uploaded Git blob identities:

- `scripts/native_release_evidence.py`: `18596eb5d3f6b370f878d057d3905ecd58733adb`
- `scripts/test_native_release_evidence.py`: `9bf812e977709b94930ee659024c98b222f57d93`

Fixtures contain inert bytes. The helper never extracts an archive to disk or executes its member. It records exact archive/member/source-lock hashes and the declared run/workflow identity, rejects missing identity, duplicate/unknown targets and mismatched files, and records absent required targets. Even a complete synthetic target set is held; the helper does not award cryptographic provenance, resolved built-package inventory, F05 acceptance, SLSA or publication authority.

## Workflow candidate boundary

The proposed workflow removes all matrix release uploads, gives build jobs no release-write permission, stages unique per-target workflow artifacts, checks source/tag version agreement, independently verifies exact subjects with GitHub CLI source/signing-workflow constraints in the aggregation job, and retains the raw verification outputs. A single explicit held publication gate replaces the old publication behavior. The aggregate report retains open provenance gates even if the future independent verification step succeeds until receipts are separately qualified. Only the existing two native build targets are staged; the registry identifies all eight required targets and the remaining gaps.

The existing shared supply-chain source scan is retained but is not represented as a built-artifact audit. The download-by-pattern route is an intermediate stage, not central SEC-21 immutable artifact-ID and digest acceptance. Toolchain pinning, resolved inventory, actual tag execution, hosted cryptographic verification, independent rebuild, release acceptance, and ordinary protected receiving remain open. No tag or release was created, changed or published. No runtime control capability changes.

The candidate does not change the shared programme readiness record while Q07 PR #65 has an open write to that file. Reconcile on protected receiving.

## Hosted type-check correction — 29 December 2026

The first candidate `e402c71256cdeaeeaf2b3cd0763da90c42b86ec7` completed seven of eight workflows successfully.
[Lint and Smoke](https://github.com/edithatogo/glkvm-8021x/actions/runs/52469344188/job/162316965582)
failed the `ty` check: `hashlib.file_digest` does not accept the tar member
stream's declared type. The correction hashes bounded read chunks of that
stream directly and strengthens the fixture to check the actual expected member
SHA-256, not just digest length. The type-check failure is preserved here as
the observed red result. All publication holds, workflow permissions and
artifact-selection boundaries remain unchanged. Green hosted verification is
pending for the corrected head; no new release or provenance claim is made.
