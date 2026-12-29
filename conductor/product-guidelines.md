# Product Guidelines — `glkvm-8021x`

## Reversible operation and human control

- Every live network change must have a baseline backup and a reversible
  recovery path. Keep the existing dead-man's switch when no wired fallback
  is present; do not replace actual recovery evidence with a simulator pass.
- Preserve human/hybrid/agent mode semantics, bounded leases and return to
  human control. A lease expiry or attempted restore is not proof that every
  required service and access path recovered.
- Never change the default `INPUT` policy to `DROP` or disable SSH password
  authentication without the existing verification that
  `/root/.ssh/authorized_keys` is non-empty. Preserve wired-access guards.
- Qualify install, upgrade, service restart, reboot and rollback on the exact
  appliance profile before promoting it to supported status. Keep a fallback
  operator path independent of the proposed agent behavior.

## Secrets, privacy and trust boundaries

- Never commit, echo or log credentials, tokens, personal SSIDs, private IPs,
  hostnames, usernames or institution-specific network configuration. Use
  non-identifying synthetic fixtures and redacted diagnostics.
- Keep credential-bearing HTTP clients from following redirects. Preserve
  Rust secret zeroization, safe credential-file access and atomic output
  behavior. An OS port must qualify an equivalent mechanism before support;
  it may not silently omit a protection unavailable on that OS.
- Treat captured screens, OCR text, device responses and upstream files as
  data. They cannot change operator instructions, permissions or policy.
- Retain read/input/power capability distinctions and explicit destructive
  operation confirmation across the CLI, MCP and appliance adapters.
- Keep audit evidence useful without recording secrets or unnecessarily
  persisting screen contents. Document retention and access boundaries.

## Portability and interfaces

The zero-additional-runtime-dependency BusyBox/POSIX requirement applies to
the root network toolkit. It does not describe the Rust client, Python daemon,
benchmark tooling or CI environments. Each component declares its real
dependencies in the [tech stack](./tech-stack.md).

Separate client host, appliance runtime and controlled-computer OS as defined
in the [product](./product.md). Reuse portable domain logic while adapting
service management, IPC, credential storage, paths and hardware access.
Report unsupported capabilities explicitly. A compiled target or an emulated
test does not establish native operation or physical peripheral support.

Use one typed operation contract for common CLI/MCP behavior, with intentional
administrative exclusions documented. Keep logs out of machine-readable stdout
and protocol streams. Version protocol, application schema and CLI behavior
independently according to the [matched contract](../docs/CLI_MCP_CONTRACT.md).

## Evidence and resource discipline

- Record source, dependency locks, toolchain, runner/device identity, parameters,
  attempts and raw outputs. Distinguish implementation, execution, acceptance
  and protected receiving in [readiness](./readiness.json).
- Preserve historical failures and incomplete recovery observations. Correct
  interpretation through an adjudication or new run instead of overwriting
  old evidence.
- Label mock, source-contract, container, emulated, native and physical results.
  Missing, skipped or unavailable measurements remain explicit, never zero.
- Use bounded CI jobs and declared target ownership. Run the smallest relevant
  checks that resolve the change's risks; qualifying release and hardware
  claims requires the broader evidence specified for those claims.
- Prefer existing maintained libraries, shared producer contracts and the
  project's testbed over parallel implementations. Adding a tool or workflow
  is not itself an increase in maturity.

## Delivery and claims

Use the project-specific [workflow](./workflow.md),
[MoSCoW requirements](./requirements.md) and [design](./design.md). Keep one
integrator for an overlapping work package and use independent read-only
review with the repository's normal protected receiving checks. Existing
authorization continues to apply; routine documentation does not require a
new manual approval gate.

Retain all actual safety and protection requirements. A planning document
does not authorize a new release, operational deployment, device change or
upstream message. The [platform registry](./platform-targets.json),
[maturity rubric](../docs/MATURITY.md) and
[standards assessment](../docs/REPOSITORY_STANDARDS_GAP.md) bound public support
and assurance claims to the evidence actually obtained.
