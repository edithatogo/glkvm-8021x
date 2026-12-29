# Specification: platform support and agent adapters

## Objective

Deliver a supported, evidence-bound CLI/MCP distribution across mainstream
desktop/server platforms and a maintainable route to additional Linux
appliances. Keep experimental architectures and future client platforms
explicitly classified. All execution can be coordinated by GitHub Actions;
the evidence must distinguish hosted-native, container, emulator, guest VM and
physical-device routes.

The canonical scope is [platform-targets.json](../../platform-targets.json).
The rationale, Mermaid adapter design and official references are in
[PLATFORM_SUPPORT.md](../../../docs/PLATFORM_SUPPORT.md).

## MoSCoW requirements

| ID | Priority | Requirement | Acceptance evidence |
| --- | --- | --- | --- |
| PS-M01 | Must | Maintain one versioned target registry with component scope, triple/family, OS, architecture, libc/ABI, runner, execution class, state, runtime floor, owner and evidence. | Parsed registry with unique IDs, valid source references and explicit unknowns; no planned record presented as a run. |
| PS-M02 | Must | Qualify eight primary CLI/MCP combinations: Linux GNU/musl x64 and ARM64; macOS Intel and ARM64; Windows MSVC x64 and ARM64. | Native packaged-artifact receipts, CLI/MCP fixtures, simulator round trip and install/uninstall evidence for each. |
| PS-M03 | Must | Declare and test minimum runtime and native dependency requirements. | Compiler/lockfile/container/sysroot identities; linkage, trust-store, DNS, path and credential-provider outcomes. |
| PS-M04 | Must | Bind tested artifact bytes to release manifests and provenance. | Source/target/artifact digest linkage supplied to the release owner; no rebuild after qualification or substitution of a similarly named archive. |
| PS-M05 | Must | Keep appliance, workstation and controlled-computer OS claims separate. | Product/docs/target registry agree; CLI portability does not imply a portable appliance installer. |
| PS-M06 | Must | Require exact firmware/profile and observed recovery for every newly advertised appliance adapter. | Model/revision/firmware, provider and service-adapter identities; installation, upgrade, rollback, lease expiry and human-restoration receipts. |
| PS-M07 | Must | Preserve explicit unsupported capabilities and existing permission/credential semantics. | Ordinary functional fixtures for capability absence and platform-provider behaviour; no success result for unimplemented operations. |
| PS-M08 | Must | Document enterprise deployment and lifecycle for supported scope. | Operator runbook for configuration, credentials, audit retention, service supervision, upgrades, rollback and support/firmware compatibility policy. |
| PS-S01 | Should | Add GNU and musl Linux RISC-V64 cross-build/emulated functional checks. | Locked dependencies build and packaged binaries execute in identified QEMU runtimes; native and hardware state remains separate. |
| PS-S02 | Should | Add GNU/musl ARMv7 hard-float checks for named boards. | Exact ISA/ABI/sysroot and emulated functional receipt; physical promotion requires board evidence. |
| PS-S03 | Should | Extract reusable agent domain logic and qualify a second Linux service/firmware adapter. | Shared-core contract tests and separate Comet/second-provider lifecycle evidence. |
| PS-S04 | Should | Keep CI cost bounded while retaining required release coverage. | Fast relevant PR matrix plus complete primary release gate and separately scheduled slower routes, with explicit skips/timeouts. |
| PS-C01 | Could | Qualify BSD, legacy architectures and other listed OS/CPU families when a named consumer and owner exist. | Scope decision precedes activation; registry and tests change together. |
| PS-C02 | Could | Add Android/iOS/browser client or library adapters and Windows/macOS remote-KVM gateways as separate increments. | Separate transport, packaging, permission and lifecycle contracts; no full daemon/CLI portability assumption. |
| PS-W01 | Won't in this phase | Claim every Rust target, native desktop-control agent, mobile appliance daemon or bare-metal/RTOS implementation. | Explicit deferred records and accurate public support statements. |
| PS-W02 | Won't in this phase | Replace physical recovery evidence with cross-builds, emulation, source inspection or protocol simulators. | Evidence classes remain distinct in records and release claims. |

## Interface and adapter boundaries

The portable domain core owns schemas, capabilities, lease state, deadlines,
mode transitions and audit events. Backend providers own capture, input,
signal, power and media operations. OS/service adapters own local IPC, paths,
credentials, startup/shutdown, persistence, watchdog and rollback. An appliance
profile binds these to hardware and firmware.

Comet's current SysV scripts, nginx includes, `/userdata` paths and local `kvmd`
services remain a specific adapter implementation. A second Linux adapter must
respect its vendor's service and filesystem conventions. Windows/macOS gateway
work, if admitted later, coordinates remote KVMs rather than pretending those
OSs contain Comet services.

## Qualification receipt contract

Each claimed result must identify source commit, dependency lock, compiler,
target, runner image, execution class, runtime/sysroot/container identity,
packaged artifact digest, commands, outcomes and workflow/run/job references.
Record unsupported, skipped, failed and unavailable separately. Runtime floors
remain null/unqualified until measured against the supported application.

Physical receipts additionally bind model/revision/firmware, provider/adapter
versions, prerequisites, functional results and observed restoration of the
human interface. Performance from emulation is not native performance.

The initial registry's two release-asset records are provider-reported
publication metadata. They are not locally rehashed bytes or new runtime
receipts. No new execution evidence is created by adopting this specification.

## Dependencies and non-duplication

- Shared MCP/CLI contracts are owned by the protocol reconciliation track;
  platform tests consume them without changing protocol semantics per OS.
- Release transport, aggregate evidence and publishing policy are owned by
  release/standards reconciliation; this track supplies target results.
- Simulator and upstream/runtime fixtures remain with the existing testbed
  owner. This track records where and how those fixtures ran.
- Physical recovery qualification retains its separate acceptance authority.
  Installing a second adapter cannot close a recovery gap by documentation.

## Definition of done

Every primary target has current native runtime and distribution evidence for
the exact release bytes; support documentation matches the registry; new
appliance claims have firmware-bound lifecycle/recovery evidence; and normal
review and receiving checks pass. Should work remains visibly open until done
or explicitly deferred with rationale. Could/Won't records remain decisions,
not fabricated completed implementations.
