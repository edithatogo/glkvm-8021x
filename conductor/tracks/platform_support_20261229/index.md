# Platform support, agent adapters and deployment lifecycle

Status: **in progress — eight-target native build and bounded contracts received**.
Minimum-runtime, package lifecycle, full runtime and production support remain
unqualified. No emulator or physical qualification is added by this reconciliation.

This track owns **Q06 host distribution** and **Q09 Linux agent adapters and
enterprise lifecycle** from the 29 December assessment. It expands support
without conflating a host CLI, an appliance daemon and a controlled computer.

- [Specification and MoSCoW requirements](spec.md)
- [Implementation and acceptance plan](plan.md)
- [Metadata](metadata.json)
- [Canonical platform target registry](../../platform-targets.json)
- [Original native receipts](native-platform-final-receipt-20261229.json)
- [Retained-byte revalidation](native-revalidation-20261229.json)
- [Offline GNU linkage method](native-linkage-method-20261229.json)
- [Platform design and official source references](../../../docs/PLATFORM_SUPPORT.md)
- [Product requirements](../../requirements.md)

## Baseline and boundary

Initial reviewed source: `367599d04a475047661376ee071dc552837526e6`;
reconciliation base: `398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a`.
The v1.1.0 release exposes Linux x86-64 GNU and macOS ARM64 archives. Their
provider-reported asset metadata remains separate from #71's eight-target
native build/contract artifacts, whose hashes and source bindings were
independently rechecked. The registry now records both evidence classes while
retaining full-runtime and distribution holds for every primary target.

The agent plane currently implements Comet Buildroot/SysV integration. A
portable core and additional Linux adapters are planned. Desktop OS support
for the CLI/MCP does not require installing a daemon on the controlled computer.

## Coordination

The [existing release track](../release_slsa3_sbom_20261228/index.md) retains
historical release work. The new release/standards reconciliation owner handles
artifact transport, aggregate release evidence and publication gating; this
track supplies the required platform artifacts and runtime receipts.

The [testbed track](../maximal_testing_kvm_testbed_20261228/index.md) retains
simulator/upstream/VM integration ownership. Platform jobs consume those
fixtures and record their execution class. They do not convert source-contract
containers into live vendor-firmware evidence.

The [agent-plane track](../dual_mode_agent_plane_20261227/index.md) retains its
implemented Comet history. This track owns additive portability and lifecycle
qualification, with physical recovery acceptance kept separate from the
existence of a service adapter.

## Completion rule

Planning is accepted only after document/registry review and normal receiving
checks. Runtime milestones require immutable artifact-bound receipts for their
declared targets. The track stays open until its Must requirements are met or
an explicit, reviewed scope decision changes them. Conditional and deferred
targets are not hidden missing passes and are not prerequisites for primary
support unless promoted into the accepted milestone.

- [PR82 original eight-target static inspection](native-static-inspection-20261230/README.md) — header/dependency metadata only; minimum-runtime, lifecycle and support holds remain.
- [Complete source-package metadata inventory](source-inventory-20261230/README.md) — local archive-bound metadata, distinct from a complete built-artifact SBOM.
