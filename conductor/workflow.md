# Project Workflow

## Authority and delivery unit

Read [AGENTS.md](../AGENTS.md), [requirements](./requirements.md),
[design](./design.md), [readiness](./readiness.json) and the owning
[track](./tracks.md) before implementation. The readiness record is the current
programme status authority; track plans contain the work breakdown and linked
history. Keep them reconciled without creating another acceptance ledger.

Deliver a coherent work package with one acceptance and rollback boundary.
Tasks, fixes, evidence and Conductor reconciliation may share one branch and
PR. Extend a compatible candidate; split only for a distinct ownership,
acceptance, access, integration or rollback boundary. One integrator owns
overlapping paths; contributors receive nonoverlapping files and reviewers
remain read-only. This follows the
[central work-package contract](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/work-package-standard.md).

## Work sequence

1. Re-observe the current default branch, candidate, open PRs, path ownership
   and required checks. Inspect the relevant implementation; do not infer
   current behavior from an old plan or a successful unrelated run.
2. Reserve the bounded scope in the owning track and update the applicable
   readiness state. Map work to requirement IDs and acceptance evidence.
3. Record material architecture/runtime decisions in the design and
   [tech stack](./tech-stack.md) before implementation. Distinguish target
   contracts from existing behavior, including protocol/MSRV/platform changes.
4. For behavioral code changes, add focused regression or contract checks that
   exercise the requirement. Security changes retain the mandatory Red-to-Green
   evidence required by AGENTS.md. Do not add tests that merely restate code.
5. Implement and run the relevant checks on exact candidate bytes. Use bounded,
   non-interactive commands and preserve meaningful failure output. Investigate
   failures rather than rerunning until a desired result appears.
6. Obtain a fresh independent read-only review of scope, correctness, evidence,
   documentation and relevant safety boundaries. Repair on the same candidate
   and rerun checks affected by changed bytes.
7. Publish the reviewed candidate through the existing authorized route. Normal
   required checks and protection apply. Refresh current base/head and check
   results before receiving; do not bypass protection or relabel a failed gate.
8. Record the actual received commit and bounded acceptance evidence. Keep
   release, provider, hardware or other external prerequisites open until
   independently observed. Update the same work package's record.

Routine documentation does not require a new manual confirmation checkpoint,
an empty checkpoint commit, a Git note or a separate PR for each task. Existing
authorization persists. Request missing decisions or access only when needed;
this workflow grants no new release, device-operation or upstream-message
authority.

## Proportionate validation

Select checks by changed behavior and the acceptance claim. Record commands,
source, runtime, results and skipped/unavailable capabilities. The complete
one-command receipt wrapper is planned; do not describe it as delivered.

| Changed scope | Ordinary validation |
| --- | --- |
| Documentation and planning only | Diff/whitespace review, local link/anchor checks, JSON parsing/schema and cross-reference coherence where relevant; inspect Mermaid source/rendering and distinguish proposals from completed work |
| Root POSIX toolkit | Existing `./test.sh`, shell syntax, ShellCheck and formatting for changed scripts; no live network configuration from a documentation or unit-test check |
| `ipkvm/` | `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, focused then appropriate Cargo tests; preserve configured nextest/doctest, MSRV and dependency gates |
| `agent-plane/` | Shell syntax/ShellCheck for changed scripts; relevant Python unit/ordinary functional tests and declared dependency availability |
| `bench/`, `scripts/`, `testbed/` | Relevant existing Python suite, schema/fixture validation and artifact checks; execute container/VM/device work only within the selected qualification scope |
| Build/CI/release contracts | Workflow syntax/pin checks, deterministic artifact/schema tests and exact hosted consumer runs; published-byte and external provider evidence remain separate |

Typical existing component commands, run from the appropriate directory with
the repository's declared dependencies, include:

```sh
./test.sh
python3 -m unittest discover -s agent-plane -v
python3 -m unittest discover -s bench -v
python3 -m unittest discover -s scripts -v
python3 -m unittest discover -s testbed/kvm-sim -v
python3 -m unittest discover -s testbed/upstream -v
python3 -m unittest discover -s testbed/vm -v
```

The scripts suite's Q08 native-profile adapter fixtures also require the complete
Repository Standards checkout at
`598ee311a32e246cb1b0c467cfc9e1a3276ba7a4`, its hash-locked
`tooling/estate-evidence-requirements.txt`, and that checkout's `scripts` and
`tests` directories on `PYTHONPATH`. The existing lint and Python coverage jobs
supply these prerequisites. Missing producer/tooling fails the suite; it is not
an optional skipped qualification. See the
[bounded adoption record](./tracks/release_evidence_20261229/native-profile-adoption.md).

These are component entry points, not an instruction to execute every suite
for every change. Read test behavior before running it and retain each suite's
capability and environment boundaries. Documentation edits need no new runtime
tests. Existing specialist checks retain their scope; this workflow does not
activate a new fuzz, mutation, adversarial or physical-device campaign.

### Coverage and quality

The inspected Rust coverage workflow enforces **50% lines**. Python coverage
is collected without a numeric threshold. Preserve those actual gates and add
component/patch-aware requirements through reviewed increments. A maximum
maturity score needs meaningful critical-behavior evidence; it is not awarded
for a blanket percentage or a new badge. Track missing tests, ownership,
exceptions and intended ratchets in the relevant plan.

Keep public API documentation and CLI/MCP help consistent with implementation.
Type, lint and formatting gates remain in force for their applicable components.
The [CLI/MCP contract](../docs/CLI_MCP_CONTRACT.md),
[platform target registry](./platform-targets.json) and
[platform design](../docs/PLATFORM_SUPPORT.md) define additional portability
and interoperability acceptance, rather than generic mobile or database tasks.

## Security engineering invariants

For changes touching `ipkvm/`, `agent-plane/`, `testbed/` or workflows, retain
the existing requirements:

- All GitHub Actions use full 40-character commit SHAs and top-level
  `permissions: { contents: read }`; elevated permissions remain explicitly
  scoped to the jobs that need them. Checkout credentials are not persisted.
- Docker base images use immutable digests. Python installation inputs use
  exact versions and `--require-hashes`. Record any existing qualification gap;
  this document does not claim every historical installation already meets it.
- Credential-bearing HTTP clients sending `X-KVMD-Passwd` or bearer credentials
  use `Policy::none()` and do not follow redirects.
- Rust credentials remain wrapped in `Zeroizing<String>` end-to-end; no secrets
  are logged or committed. Preserve the crate's `unsafe_code = "forbid"` policy.
- Secret reads and untrusted output writes retain `O_NOFOLLOW` and regular-file
  checks or sibling temporary-file, `chmod` and atomic `mv` semantics. Qualify
  equivalent behavior for a new OS before claiming support.
- Simulator containers remain non-root (`USER 65532:65532`), `read_only: true`,
  with `cap_drop: [ALL]` and `no-new-privileges:true`.
- New trust boundaries, drivers and parsers update
  [THREAT_MODEL.md](../docs/THREAT_MODEL.md). Capability checks, destructive
  confirmation and untrusted screen/OCR handling remain intact.
- Network and appliance changes retain baseline backups, dead-man's switches,
  verified SSH-key/wired-access guards and the recovery rules in
  [product guidelines](./product-guidelines.md).

Never weaken a protection to make a port, benchmark or gate pass. When a
platform cannot yet meet a requirement, record it as unsupported or held with
the exact prerequisite. Central producer adoption must preserve this
consumer's stronger requirements. See the
[standards gap assessment](../docs/REPOSITORY_STANDARDS_GAP.md).

## Evidence, receiving and completion

Record implementation, local execution, hosted execution, independent review,
acceptance and protected receiving separately. A source commit is not proof
that a workflow executed. A compiled or emulated target is not native execution;
a simulator or source-contract test is not physical appliance qualification.
Keep original failures and unknown measurements visible.

Refresh the actual protected-branch requirements before integration. The
observed repository has zero mandatory human approvals, normal automated
checks, no bypass and strict required status checks. Independent agent review
supplements those gates; it does not replace them or grant merge authority.
Preserve existing protection, review-cost and publication settings.

A work package can be **implementation complete** while hardware, release or
provider qualification remains open. Mark a claim **accepted** only when its
specified evidence exists; mark **received** only after observing the actual
receiving commit and relevant checks. The [maturity rubric](../docs/MATURITY.md)
defines maximum maturity for a declared supported scope, with no unknown Must
requirements hidden by an average score.

For a failed deployment or recovery attempt, preserve evidence, use the known
rollback path within existing authority and verify restored behavior. Do not
infer success from issuing a command. Release tagging/publication, live device
changes and external communication retain their own authorization and
operational boundaries.
