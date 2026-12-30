# Credential and compiler correction: protected receiving

Observation: 30 December 2026, Australia/Brisbane. This record closes the
bounded PR79 corrective increment, not the full Q07 contract or release gates.
The [machine-readable receipt](credential-receiving-20261230.json) binds its
original provider records, independent review and native byte verification.

[PR #79](https://github.com/edithatogo/glkvm-8021x/pull/79) was received through
ordinary protected squash merge at `375078f73b76c0c49707aec463b60b5c8948c7b7`.
Head `13002ff5e3795afb9ba986696a1a3baf85ea5d80`, tested checkout
`e07a5de288ec80196b902a45d72a1025512555bb` and the received commit share tree
`5c7a36c5ae683926df6aeb56995c63b186897aea`. The final whole job completed at
00:25:11 UTC; readiness followed at 00:32:34 UTC. The Git committer timestamp
is 00:32:47 UTC and the PR merge timestamp is 00:32:48 UTC.

All 13 candidate workflows succeeded. Forty of 42 check records passed; two
scheduled-only mutation checks were skipped. Stable formatting, strict Clippy
and 62 selected Rust tests passed. Exact locked Rust 1.99.0 checking and 62 tests
also passed on Linux x64. This is not an all-platform minimum-runtime claim.
Miri passed three tests with fourteen filtered. PR-diff mutation selected 16
substitutions: eight caught and eight unviable, with none missed or timed out.
Unviable substitutions are not counted as caught. Patch coverage was reported
as 97.80% against the unchanged 90% floor, with two annotations.

The full-history secret scan detected three reviewed nonsecret identities and
zero blocking findings. Presidio scanned 387 of 388 selected entries, with
eighteen advisories, zero blocking findings and one submodule skip. Complete
privacy coverage is not established. The existing builder passed, but its five
artifact-API 401 responses and four failed corpus retrievals remain failures
within that successful job; their underlying cause is not established here.

The original [eight-platform run](https://github.com/edithatogo/glkvm-8021x/actions/runs/52644397114)
passed locked builds, staged startup/help and three stdio plus five matched-list
tests per target. Independent collection and root replay verified eight original
archives, eight executables, 72 source bindings and 75 command-log hashes.
The [original verifier report](../platform_support_20261229/native-credential-receipt-20261230.json)
is retained unchanged. Downloaded payloads were neither extracted nor executed.
The verifier reuses the producer's header parser; it does not establish complete
loader compatibility, a built-artifact SBOM or authenticated provenance.

The [earlier failures](credential-metadata-contract.md) remain historical:
PR78 was received with failed additional mutation and patch gates; PR79's
earlier formatting, Clippy and privacy failures are not rewritten as passes.
The local zero-test selection and missing older local receipt remain explicit.

## Separate receiving-push observation

All twelve main workflows succeeded. Thirty-two jobs/checks passed; two
conditional jobs were skipped. Rust nextest and exact 1.99.0 each passed 62
tests; Miri passed three with fourteen filtered. Python AST mutation killed
27 of 40 substitutions, 67.5% against the unchanged 60% floor. Six selected
hosted Conductor tracks passed. All eight native jobs succeeded, ending with
macOS Intel at 00:39:29 UTC. The branch was deleted at 00:32:50 UTC.

The receiving native artifacts were inspected through original provider
metadata only. No new receiving archive was downloaded or hashed. Original PR
archive verification remains applicable to the identical received source tree;
no new byte-equality or independent reproducibility result is inferred.

Receiving Gitleaks detected one reviewed nonsecret identity and no blocking
finding. Presidio retained its 387/388 scope and eighteen advisories. The
existing pip-audit exception `CVE-2026-137940` and Scorecard observation
`GHSA-rr9w-vmjp-9cg9` remain unresolved by this record. Scorecard's 6.8 heuristic
is not repository maturity. On 30 December 2026, the [upstream advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9)
still reports affected versions through 13.0.0 and no patched version. The
existing exception remains unchanged and requires maintained upstream release
follow-through under Q02; no vulnerability reproduction was performed. The
receiving packet manifest is
`8ef2d6dc2e58a1bbdd9a044da33cda3fdb2eed106e244034eda2e665eece9d65`.

Real Keychain behavior, modern MCP, operational tool interoperability, physical
devices, minimum runtimes, package lifecycle, independent release reproduction,
publication and production support remain open. The separately proposed
[maintained-client increment](maintained-client-metadata.md) has its own local,
review, hosted and receiving requirements.
