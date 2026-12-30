# Plan: Matched CLI and MCP contracts (`cli_mcp_contract_20261229`)

Owner: Q07. Status: legacy transport, the shared `device.list` contract and
bounded legacy request-shape validation received. Modern MCP, remaining
operations and full qualification remain open.
Follow [master requirements](../../requirements.md),
[master design](../../design.md), [readiness register](../../readiness.json)
and the [detailed contract](../../../docs/CLI_MCP_CONTRACT.md).

## Phase 0: Evidence-bound planning

- [x] Review current MCP and CLI source at `367599d04a475047661376ee071dc552837526e6`.
- [x] Verify latest stable MCP 2026-07-28 and record release/schema snapshots.
- [x] Prepare MoSCoW requirements, complete operation mapping and Mermaid design.
- [x] Independently review and receive the planning package: PR #64, `2f240f0a5632e7ff84ad66d0aae8486571e841dd`; all five PR workflows passed and the received tree matched.

These completed planning tasks do not establish runtime protocol support.

## Phase 1: SDK, MSRV and application-contract decisions

- [x] Reconfirm stable MCP `2026-07-28` and released `rmcp` 3.17.1 at `07b4ea9142046aa33d202ec3bc5a86ab64b606ce` (29 December 2026).
- [ ] Compare a minimal official `rmcp` stdio adapter with the maintained bespoke route against agreed startup, memory, binary-size and platform budgets.
- [~] The initial baseline retained the declared 1.85 floor; the later exact check rejected it. Qualify the explicit policy-aligned 1.99 correction below. SDK adoption remains conditional on a measured locked build comparison. See [decision](sdk-decision.md).
- [ ] Pin the selected SDK/toolchain and review the resolved dependency lock and target compatibility.
- [ ] Specify versioned request/result schemas for every operation and all intentional CLI-only exclusions.
- [ ] Specify input defaults/bounds, capability and confirmation policy, timeout/cancellation, artifact access and retry semantics.
- [~] Specify opt-in CLI JSON format, parser/application error distinctions, stable outcome categories and compatibility policy. The received v1 envelope covers `device.list` only.

## Phase 2: Shared operations and ordinary functional fixtures

- [~] Write deterministic fixture tests that expose the current CLI/MCP semantic differences before changing production dispatch. Five `device.list` tests are received; other operations remain open.
- [~] Add the shared typed operation layer and route both adapters through it. `device.list` is received; the complete operation layer remains open.
- [~] Add versioned CLI JSON output and MCP structured results/output schemas while preserving documented human-output compatibility. The received slice covers `device.list` only.
- [ ] Reconcile wait-for-text and wait-for-change timeout semantics and other documented result differences.
- [ ] Validate the complete catalogue, schemas and aliases against CLI help and MCP tool definitions.
- [ ] Verify all paired operations using inert simulated backends, including ordinary invalid arguments, missing capabilities and unsupported backend features.
- [ ] Review policy/audit equivalence and ensure diagnostic/output fixtures contain fictional, redacted data.

## Phase 3: Modern protocol and explicit legacy compatibility

- [ ] Implement modern per-request version/capability validation and `server/discover`.
- [ ] Implement required result types, deterministic tool lists and discovery/list caching fields.
- [ ] Implement protocol-versus-operation error mapping and accurate tool annotations.
- [ ] Qualify standard newline stdio, UTF-8, stdout/stderr separation and selected protocol/schema requirements.
- [ ] Implement bounded request handling that can observe cancellation and EOF during waits.
- [ ] Test each advertised legacy version separately, including era selection and fallback.
- [ ] Document any retained Content-Length compatibility mode separately from standard modern stdio.
- [ ] Confirm optional transports/extensions remain unadvertised unless their separate requirements have passed.

## Phase 4: Native lifecycle and external-client interoperability

- [ ] Coordinate with Q06 and run actual subprocess tests on native Linux, Windows and macOS for startup, cancellation, EOF and shutdown.
- [ ] Record GNU/musl and each architecture's build/run scope, separating native, emulated and cross-compiled evidence.
- [ ] Pin and run two maintained official SDK clients against the actual stdio binary with inert fixtures.
- [ ] Map applicable frozen official conformance requirements to the selected stdio profile; preserve omissions and transport limitations.
- [ ] Do not treat an HTTP wrapper or SDK-wide claim as qualification of this stdio process.
- [ ] Record source/schema/SDK/harness/platform identities and preserve every failed or skipped case.

## Phase 5: Review, protected receiving and release evidence

- [ ] Independently review the exact source, schemas, compatibility decisions and evidence.
- [ ] Pass existing required hosted checks on the exact candidate or prove tested/reviewed tree equality after reconciliation.
- [ ] Complete ordinary protected receiving without bypassing branch rules or weakening checks.
- [ ] Bind protocol/application receipts to released platform binaries in cooperation with the release owner.
- [ ] Update README, contract version, supported MCP revisions and readiness records using observed evidence.
- [ ] Mark Q07 complete only after all applicable Must requirements and receiving criteria pass; document deferred Should/Could scope explicitly.

## Evidence boundaries

The initial planning package changed documentation only. The received
increments cover a legacy transport baseline and configuration-only device-list
metadata. Modern protocol, backend-operation, dependency and release
qualification remain open.

## Q07 first implementation increment

- [x] Add an actual binary subprocess test with an empty device configuration for legacy initialization, notification silence, ping and bounded EOF.
- [x] Observe the expected failing assertion at `86c3ceb30d876b08d21abd4a4602f4f18f57cfe2`: 49 passed, 1 failed, 0 skipped in Rust CI. The same assertion stopped Rust coverage; declared MSRV check, Miri and dependency gates passed. See [transport receipt](stdio-baseline.md).
- [x] Implement a minimal legacy protocol ping response without changing tool dispatch, device permissions, dependencies or the advertised protocol version.
- [x] Verify the original test and all nine hosted PR workflows on `dd3f8a048875d654879091dc8c8b7ffb27c9b5b6` (50/50 Rust tests); see [receipt](stdio-baseline.md).
- [x] Receive the added unsupported-method and UTF-8 request-ID regression in [PR #65](https://github.com/edithatogo/glkvm-8021x/pull/65), tested head `a08b14f090d5119b9648632c17dff4ba50058d16`, received at `4919b5be2bff843e0bad85f0060b20b41079e18e`. This closes the bounded legacy increment, not the full Q07 track.

No physical devices, remote endpoints, device operations, new protocol claims or additional tool capabilities are exercised by this increment.

## Q07 bounded decision and evidence reconciliation

- [x] Re-observe the official SDK's declared MSRV at the pinned source. The historical legacy increment retained 1.85; the later compiler adjudication supersedes that compatibility inference. Do not select 3.17.1 as a drop-in dependency.
- [ ] A measured, locked comparison and separately qualified modern application contract remain open. The fixture adds no runtime dispatch or tool capability.

## Received shared-list increment — as observed 29 December 2026

At received main `ab31508bffe2914f4b84950fbeff9e2a9739c151`:

- [x] Receive [PR #70](https://github.com/edithatogo/glkvm-8021x/pull/70), tested
  head `144fc27a754499b63504f018a3764edc1d1b8ad8`, received at
  `ab31508bffe2914f4b84950fbeff9e2a9739c151`, with identical tested/received
  tree `817adf53c42ffa16bc5ee02b53f0a99296818d71`.
- [x] Verify the five configuration-only list contract tests in the
  [55-test Rust result](https://github.com/edithatogo/glkvm-8021x/actions/runs/52512561688/job/162461712277),
  with zero failed or skipped tests. Retain the earlier behavioral red and
  intermediate formatting/Clippy failures as historical evidence.

The [operation contract](device-list-contract.md) describes preserved default
CLI output, opt-in `ipkvm-cli/v1`, shared MCP structured data and its output
schema. This dated receiving record supersedes pending-receiving statements
in the earlier legacy/list receipts for these exact increments only.
The advertised protocol remains `2024-11-05`; modern `2026-07-28`, the other
operations, cancellation, two official SDK-client receipts, full native
lifecycle and release qualification remain unfinished work. No broad phase
or overall Q07 completion is asserted by this snapshot.

## Offline follow-through — 29 December 2026

One official Python SDK client passed local legacy metadata checks against the exact Linux x64 musl artifact and explicit empty configuration. See [probe evidence](official-client-metadata.md). Two-client, modern protocol, other-operation and remaining native lifecycle requirements above remain open.


## Legacy request-shape increment — 29 December 2026 UTC

Baseline: received `c82db17943b689f7c6de5bdfbc7da6a758c69d10`. This bounded
CM-M05/CM-M08 increment owns `ipkvm/src/mcp.rs` and
`ipkvm/tests/stdio_contract.rs`; the session integrator owns the native evidence
helper/tests, this plan and programme readiness. No SDK, dependency, toolchain, operation dispatch,
protocol revision or device-control capability is added.

- [x] Inspect the actual legacy `tools/call` boundary and official dated schema
  at `b01915d4bbce59b39f65a36a89282f40e72921a4`: `params.name` must be a
  string and supplied `arguments` must be an object. The current configuration
  list operation incorrectly accepts nonobject arguments.
- [x] Add ordinary invalid-shape regressions and retain the observed red before
  production correction, binding any original-binary observation separately
  from source-test execution.
- [x] Return fixed JSON-RPC `-32602` for malformed shapes, preserve request IDs,
  and keep omitted/object arguments and subsequent ping behavior unchanged.
- [x] Require the complete three-test stdio suite in the existing native
  evidence helper, with zero ignored or filtered tests. Its test-first red
  retained 23 tests with 20 old-selection failures; corrected 23-test helper
  and 67-test tooling suites passed locally. Independent actual-code review
  accepted the helper and its failure/held-state regression fixtures.
- [x] Independently review the exact minimal Rust code and fixture changes; see
  the [source-bound receipt](tools-call-shape-20261229.md).
- [x] Verify actual hosted compilation/tests, unchanged coverage gates and
  applicable native regressions on corrected head
  `0e1b012374a76e6d352e1dfab041f2a0cf810332`, tested as
  `9a9e59553a1270975ded044327a5577949812a9b`: format, Clippy and 57 Rust
  tests passed; all eight native targets passed the complete three-test stdio
  and five-test device-list suites. Forty checks finished with 38 successes
  and two skips; all 12 workflows succeeded. Preserve the initial formatter
  failure and its separate source identity in the [receipt](tools-call-shape-20261229.md).
- [x] Receive [PR #75](https://github.com/edithatogo/glkvm-8021x/pull/75)
  normally at `07e3b630781e3b1614da69cd917bd5c110457888` on
  `2026-12-29T15:22:00Z`; reviewed, tested and received trees all equal
  `a50ef5a3d45c5763a14b0d2a78d041c55e9b78d4`. The completed branch was
  pruned. Bind the [native verification receipt](../platform_support_20261229/native-request-shape-receipt-20261229.json)
  for eight independently rehashed archives/executables, 72 source bindings
  and 75 original command-log digests. This closes only this bounded increment.

Only empty configuration listing and ping fixtures may run. Unknown-tool
mapping, per-tool semantic schemas, modern protocol, two maintained clients
and operational interoperability remain separate open requirements.

## Exact MSRV and dependency-lock qualification

Owning criteria: CM-S01/R-S04 compiler and SDK compatibility, with Q02 existing
workflow reliability. See [the source-bound scope](exact-msrv-qualification.md).
This uses existing fixture tests and an explicit, evidence-bound correction of
an unsupported compiler-floor claim; it does not adopt an SDK.

- [x] Preserve original 1.85.0 hosted failure, skipped subsequent commands and
  successful unrelated checks; withdraw the old installed-1.85.1 inference.
- [x] Record the policy-aligned 1.99 proposal in design and tech stack before implementation;
  retain the lock and disclose the compiler compatibility change in Unreleased.
- [x] Bind explicit compiler/Cargo selection, locked checking and tests, before/
  after lock identity and clean-diff assertion in the existing job; preserve
  the red-to-green workflow-only trigger regression.
- [x] Obtain independent actual-diff review and exact 1.99.0 hosted compiler,
  lock and test receipts, plus all applicable repository/native checks.
- [x] Preserve the first 1.99 candidate's successful exact compiler and test
  receipt, failed Clippy and old-builder gates, downstream skipped steps and
  eight native provider outcomes. This candidate was not received.
- [x] Apply independently reviewed semantics-preserving lint corrections and
  the dated builder decision while retaining existing test limits and guards.
- [x] Verify PR #78 corrected-source formatting, Clippy, exact locked tests and
  existing builder checks. Eight native jobs passed; original ZIP verification
  was deferred to the final corrective candidate. See [adjudication](exact-msrv-qualification.md).
- [x] Record actual automatic receiving of PR #78 at `e51b1cbc32897c55e0cef298d4f29d6c1a28c152`,
  with failed PR-only mutation and patch-coverage acceptance. Receiving does
  not satisfy the open acceptance task above or the remaining support gates.
- [x] Reconcile the applicable Repository Standards Rust N-2 policy against
  observed stable 1.101.0 and select its oldest floor, 1.99. Preserve the locally
  reviewed, never-hosted 1.88 proposal as superseded.
- [ ] Reassess the runtime window at stable releases through the existing
  maintenance owner; this dated candidate does not establish drift automation.

## Credential and modifier regression follow-up

See [bounded scope, source and review](credential-metadata-contract.md).

- [x] Preserve the original missed constant-result substitutions and failed
  patch check without suppressions, exclusions or threshold reductions.
- [x] Add isolated synthetic credential assertions and pure Keychain decision
  and modifier conversion fixtures; preserve existing public behavior.
- [x] Obtain independent actual-file architecture, correctness, privacy and
  evidence review with fixture authorship separated from review.
- [x] Verify local documentation/coherence checks: 23 track audits, changed-file
  links/JSON, reviewed code hashes, whitespace and typos passed.
- [x] Obtain independent final-diff evidence and Conductor review.
- [x] Keep the corrective PR draft until all applicable exact-candidate hosted
  gates, including mutation and patch coverage, pass.
- [x] Independently verify the final eight native artifacts and selected
  receipt inputs/logs without executing downloaded binaries.
- [x] Receive normally with expected head, verify the receiving tree/results
  and prune the completed branch; leave broader Q07 and publication held.

- [x] Preserve the first PR #79 formatter failure and downstream skipped steps;
  apply only its independently reviewed array-layout correction. The draft
  remains held for successful exact-candidate hosted acceptance above.

### Resumed corrective candidate — 30 December 2026

- [x] Recover original second-candidate provider responses and logs: Clippy and
  privacy failed, while exact MSRV, PR-diff mutation and patch coverage passed.
  Preserve all skips and the provider-only scope of its eight native results.
- [x] Reconstruct the equivalent modifier assertion from published source and
  reproduce its previously reported corrected source hash. Keep the lost prior
  local receipt unavailable rather than inventing replacement execution bytes.
- [x] Run fresh local formatting, strict locked Clippy, the exact library
  modifier test and isolated credential integration test. Preserve the first
  zero-test binary selection and its corrected, explicitly checked library run.
- [x] Adopt the normally received upstream exact-identity review, obtain fresh
  independent final-diff review and complete the existing hosted/receiving tasks
  above. Local success and historical passes do not satisfy those tasks.

The [qualification receipt](credential-metadata-contract.md) records the exact
original and reconstructed sources, recovered logs, new local observations and
remaining limits. The current privacy pin is unchanged during this preparation.


### Received upstream and final consumer candidate — 30 December 2026

- [x] Verify upstream PR #794 ordinary protected receiving at `dc1e1c1a673b05ea7fbf5dfb07c62a309b0553e0`, with reviewed/tested/received tree `f37759c54c883b6fbb63ec7bf971d1c3796b0bc8`.
- [x] Adopt that immutable privacy action revision in the existing PR #79 candidate and preserve the six-file correction plus independently reviewed historical documentation reconciliation.
- [x] Complete final consumer diff review, applicable hosted gates and original eight-target archive verification, then ordinary protected receiving.

The prior failed consumer attempts and upstream startup failures remain history.
This step grants no modern MCP, device, minimum-runtime, publication or support qualification.

## Received correction and maintained-client follow-through — 30 December 2026

The completed correction tasks above are bound to the [PR79 receiving record](credential-receiving-20261230.md).
All earlier preparation narratives and failures retain their historical scope.
This closes bounded exact-compiler/credential-fixture acceptance, with the
remaining modern, operational, platform and release requirements still open.

- [x] Preserve original PR79 provider records and independent eight-archive,
  eight-executable, 72-source-binding and 75-log-hash verification.
- [x] Implement two maintained official SDK clients with hash-locked fixture
  dependencies, isolated empty configuration and bounded metadata requests.
- [x] Preserve test-first failures, nine passing local methods, both actual
  local binary probes, dependency/licence inventory and two source reviews.
- [x] Integrate the unchanged reviewed client paths onto received PR79 source.
- [x] Obtain independent review of this combined final-base integration.
- [x] Obtain exact-candidate hosted official-client, dependency and applicable
  repository gate receipts; retain failures, skips and audit observations.
- [x] Receive normally, verify the actual tree and retain receiving evidence;
  see the [PR80 record](../maturity_alignment_20261229/client-transport-receiving-20261230.md).

See [maintained-client assessment](maintained-client-metadata.md). Nine fixture
methods and seventeen invocations are contract tests, not independent physical
or statistical reliability measurements. No device operation is added.

## Legacy metadata error and fixture maintenance — 30 December 2026

- [x] Reject unknown tool names before device resolution with a fixed legacy error.
- [x] Test both framing modes, Unicode request identity and subsequent metadata requests.
- [x] Correct fixture helpers using `Result` and preserve all assertions.
- [x] Pass local exact Rust 1.99.0 tests, formatting and strict all-target Clippy.
- [x] Resolve the independent helper review finding without lint suppression.
- [x] Verify exact-candidate hosted checks and fresh native receipts.
- [x] Complete protected receiving and reconcile its evidence.

See the [source-bound increment](../maturity_alignment_20261229/metadata-benchmark-increment-20261230.md).
Modern and operational-device interoperability remain unqualified.

PR82 receiving is bound to [the source and hosted evidence](../maturity_alignment_20261229/metadata-benchmark-receiving-20261230/README.md). Its historical preparation and failed local attempts remain unchanged.
