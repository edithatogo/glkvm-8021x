# Product requirements — MoSCoW

Reviewed 29 December 2026 against source
`367599d04a475047661376ee071dc552837526e6` and Repository Standards
`2507ec6f847e2bcc9f5dc44159b15a47c08c90c5`.
These are accepted planning requirements. They are not implementation receipts.

Must defines the release/support scope required for the maturity programme.
Should defines the next justified expansion. Could requires a named consumer
and owner. Won't applies to this programme, not an irreversible product ban.
The [plan](tracks/maturity_alignment_20261229/plan.md) maps Q01–Q10 to owners;
[readiness](readiness.json) records their current state.

## Must

| ID | Requirement | Acceptance evidence | Owner package |
| --- | --- | --- | --- |
| R-M01 | Keep product, stack, docs, requirements and tracks consistent with actual source | Dated reconciliation and link/claim review; implementation and qualification recorded separately | Q01 |
| R-M02 | Preserve one readiness authority, existing owners and historical receipts | Fresh source/PR reconciliation, exact acceptance and receiving identities | Q01, Q02 |
| R-M03 | Separate simulator, source-contract, runtime, VM, native-host and physical evidence | Versioned compatibility register with explicit unknown/unsupported fields | Q03 |
| R-M04 | Qualify human recovery for every advertised agent-plane firmware combination | Operator-approved lab receipt for mode expiry, restart, recovery, upgrade and uninstall; independently observed human access | Q04 |
| R-M05 | Preserve and adjudicate the historical failed-restoration baseline | Original bytes retained, reasoned adjudication and new source-bound successful receipt before qualification | Q04 |
| R-M06 | Make benchmark comparisons reproducible and statistically defensible | Raw sanitised observations, environment, warm-up/order, uncertainty, sample justification and missing-data reasons | Q05 |
| R-M07 | Qualify all eight primary CLI/MCP targets in the target registry | Packaged-artifact tests on the specified native OS/libc, declared minimum runtime and release receipt | Q06 |
| R-M08 | Include Linux musl x64 and ARM64 explicitly | Locked build, linkage inspection and execution in the intended minimal runtime, including DNS/CA configuration | Q06 |
| R-M09 | Use stable MCP 2026-07-28 for the modern stdio profile | Official-schema requirements and real stdio interoperability receipts; no date-only upgrade | Q07 |
| R-M10 | Publish a matched versioned CLI/application contract | Complete command/tool inventory, typed requests/results, JSON output, error/exit/cancellation semantics and paired fixtures | Q07 |
| R-M11 | Preserve current policy, confirmation, credential and recovery semantics across adapters | Ordinary functional acceptance cases and explicit compatibility decisions | Q07, Q09 |
| R-M12 | Bind release evidence to the exact complete target set and bytes | Immutable build artifacts, actual builder/source identity, aggregate manifest and verification before one publisher | Q08 |
| R-M13 | Use an honestly named release contract compatible with its declared schema | Qualified central F05 adapter or explicitly named legacy format; no false native-binary archetype | Q08 |
| R-M14 | Reconcile applicable Repository Standards controls without duplicating alert ownership | Control-to-source/artifact map, exclusions, received producer pins and this consumer's execution/receiving evidence | Q08 |
| R-M15 | Separate portable agent logic from appliance-specific services and paths | Provider/service/IPC contracts, capability discovery and independently qualified adapters | Q09 |
| R-M16 | Document lifecycle and minimum environment for each supported package | Installation, upgrade, rollback, uninstall, credential storage, audit rotation and troubleshooting receipts | Q06, Q09 |
| R-M17 | Keep publication and upstream acceptance distinct from drafting | Concrete patch, upstream test evidence, duplicate check, owner authorisation and observed acceptance | Q10 |
| R-M18 | Make 10/10 depend on complete scoped evidence and maintenance | All applicable Must gates pass, exclusions reviewed, no unresolved critical recovery/release gap and a retained lifecycle receipt | Q01–Q10 |

## Should

| ID | Requirement | Acceptance evidence | Owner package |
| --- | --- | --- | --- |
| R-S01 | Add RISC-V64 Linux GNU and musl qualification | Locked-dependency cross-build and QEMU receipts; exact device ABI and native receipt before promotion | Q06, Q09 |
| R-S02 | Add ARMv7 GNU/musl for relevant KVM boards | Named model/firmware and sysroot; labelled emulated/native evidence | Q06, Q09 |
| R-S03 | Qualify a second Linux agent-plane adapter | Comet regression plus one systemd or other justified provider receipt | Q09 |
| R-S04 | Prefer a maintained official MCP SDK after evaluation | SDK/MSRV decision, locked dependencies and platform/resource comparison | Q07 |
| R-S05 | Offer one thin component-aware verification command | Existing checks selected correctly; exact source, commands, skips and results retained | Q02, Q08 |
| R-S06 | Reconcile Conductor source/release/loaded-file coherence | Reviewed gitlink/lock/adapter and deterministic verification | Q02 |
| R-S07 | Improve coverage and binary reproducibility | Measured ratchets; independent builds or declared nondeterminism | Q08 |
| R-S08 | Contribute compatibility fixtures and distribution metadata upstream | Narrow tested patch; external acceptance recorded separately | Q10 |
| R-S09 | Add package-manager installation after binary qualification | Installation/removal tests consuming verified bytes | Q06, Q10 |
| R-S10 | Measure CI cost and avoid duplicating every suite on every target | Path-aware lanes, budgets and observed CI minutes | Q08 |

## Could

| ID | Conditional capability | Admission condition |
| --- | --- | --- |
| R-C01 | BSD, legacy x86/ARM and other CPU families | Named consumer, maintained toolchain and owner; VM/lab route explicitly labelled |
| R-C02 | Android CLI/library and future iOS/browser clients | Separate runtime/API subset and consumer need; no implied daemon support |
| R-C03 | Windows/macOS gateway using remote KVM drivers | Benefit beyond CLI/MCP plus an OS lifecycle and credential contract |
| R-C04 | Benchmark publication and citation metadata | Rights/privacy review and qualified versioned measurements |

## Won't in this programme

| ID | Boundary | Reason |
| --- | --- | --- |
| R-W01 | Claim every Rust target as supported | Compiler support does not establish application qualification |
| R-W02 | Port Comet scripts unchanged to other OSs | Vendor service, IPC and network assumptions need adapters |
| R-W03 | Require a desktop agent for out-of-band KVM | Controlled computer and appliance are separate systems |
| R-W04 | Infer MCP or SLSA/F05 compliance from labels | Exact applicable evidence is required |
| R-W05 | Use mock or emulated data for physical performance claims | These results answer different questions |
| R-W06 | Add mandatory second-human review, duplicate scanners or research platforms by default | Adopt applicable standards for a scoped consumer need |

## Traceability

The [CLI/MCP contract](../docs/CLI_MCP_CONTRACT.md) adds CM-* requirements beneath
R-M09–R-M11. The [target registry](platform-targets.json) and
[platform design](../docs/PLATFORM_SUPPORT.md) elaborate platform requirements.
The [standards assessment](../docs/REPOSITORY_STANDARDS_GAP.md) records observed
gaps; the [maturity rubric](../docs/MATURITY.md) defines closure.

Receipts identify requirements, exact source, environment, execution class,
attempted checks, failures/skips, artifact identities and review/receiving.
A planned test is not a passed test. A Should may be deferred with an owner
and rationale. An applicable Must cannot be waived by averaging stronger scores.
