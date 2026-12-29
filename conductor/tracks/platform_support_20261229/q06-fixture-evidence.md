# Q06 — eight-target inert packaging evidence candidate

Observed 29 December 2026, source base `2f240f0a5632e7ff84ad66d0aae8486571e841dd`. The existing
[platform registry](../../platform-targets.json) remains authoritative for
the actual primary target set. The [candidate receipt](q06-fixture-receipt-20261229.json)
records the eight rows, current release asset metadata, and evidence limits.

The v1.1.0 release (ID 500742043) still has two primary archives.
Their provider-reported sizes and SHA-256 digests match the historical
target records. No binary was downloaded, executed, rebuilt or promoted.

## Fixture boundary

The proposed read-only Actions matrix covers all eight declared runner
rows in parallel, including both musl rows from the start. Each job stages
an archive containing only a fixed non-executable text member, verifies
the member bytes and retains the archive and receipt. Windows uses ZIP;
the other rows use tar.gz. Receipt fields identify registry bytes, tested
source, workflow run/attempt, runner host OS/architecture and observed
Python/libc metadata. No application build, runtime control, credentials,
device access, installation, release upload or publication occurs.

For the musl rows the specified runner is the architecture-matched Ubuntu
host, not an established musl runtime. The fixture does not qualify libc,
static linkage, minimum runtime, the actual packaged application, or
application install/upgrade/rollback. Every receipt is explicitly held.
No target registry support state is promoted. Runtime acceptance needs
separate evidence on actual packaged bytes and the applicable Q07/Q08
gates; fixture results cannot substitute for that evidence.

## Test and receiving boundary

Isolated local Python 3.13.5 test-first import failed before the helper
existed. Six focused tests then passed. Exact source/test blobs are listed
in the receipt. Repository-wide lint/type checks, actual hosted runner
availability, all eight fixture executions, independent review and protected
receiving are pending. The Q09 lifecycle work and Q06-B promotion remain
separate and unqualified.

## Hosted fixture result and lint correction

At `bf47be28606c0c0c85ef10f20a4bf7c0720444fb`, [all eight inert fixture jobs passed](https://github.com/edithatogo/glkvm-8021x/actions/runs/52495985736). Eight retained artifacts were listed with provider-reported digests and are not expired. The exact job and artifact IDs are in the receipt; archive bytes were not independently downloaded or rehashed. Both musl-labelled rows ran on the architecture-matched host, not a musl runtime.

[Lint and Smoke](https://github.com/edithatogo/glkvm-8021x/actions/runs/52495985486/job/162405660462) failed on two SIM112 warnings for GitHub's case-sensitive `ImageOS` and `ImageVersion` variables. Preserve their correct spelling with narrowly scoped comments explaining the exception; do not disable the rule globally. The corrected helper passed all six focused local tests. Hosted full lint and receiving on the corrected candidate remain pending. No application binaries or publication qualification are established.

## Second hosted result and quality-gate correction

At `93f2913f3336cd99599f43d24d1ad2579ba72d29`, the [second eight-row fixture run](https://github.com/edithatogo/glkvm-8021x/actions/runs/52496246379) passed all eight jobs and retained eight artifacts. [Lint & Smoke](https://github.com/edithatogo/glkvm-8021x/actions/runs/52496246543) passed. [Quality Gates](https://github.com/edithatogo/glkvm-8021x/actions/runs/52496246453/job/162406565064) rejected the actual hosted label `ubuntu-26.04-arm` using actionlint 1.7.12. The label is added to the existing local allowlist for newer runner labels; no check is disabled. The two zizmor review findings in the fixture workflow are addressed by consuming quoted shell environment variables instead of template expansion inside the command. All eight target rows, read-only permissions, inert payload and publication holds remain unchanged. Corrected-head CI and independent review are pending. Neither fixture run qualifies the application or musl runtime.
