# Product Definition — `glkvm-8021x`

## Purpose

Provide reliable, reversible IP-KVM operation for human operators and local
automation, including enterprise network attachment, a multi-vendor CLI/MCP
client, an optional appliance agent plane and evidence that distinguishes
software tests from physical-device qualification.

This definition reconciles the implementation at
[`367599d04a475047661376ee071dc552837526e6`](https://github.com/edithatogo/glkvm-8021x/tree/367599d04a475047661376ee071dc552837526e6)
on 29 December 2026. Requirements and proposed expansion are recorded separately
from implemented or released support.

## Users and operating needs

Operators need sustained access to KVM appliances on enterprise 802.1X
networks, predictable remote interaction and a tested route back to human
control. Integrators need one stable operation contract across CLI and MCP.
Maintainers need reproducible artifacts, bounded CI and explicit compatibility
and recovery evidence for each supported device, firmware and host platform.

## Five product components

| Component | Existing scope | Qualification boundary |
| --- | --- | --- |
| Root network toolkit | POSIX shell 802.1X/eduroam configuration and optional Wi-Fi hardening for Buildroot GL.iNet Comet devices | Model/firmware-specific network installation, renewal, reboot and rollback; not a generic desktop network manager |
| `ipkvm/` | Rust library, CLI and stdio MCP server with GL.iNet, PiKVM, BliKVM, JetKVM, NanoKVM and TinyPilot backends | Each host target, operation and backend needs its own evidence; driver presence does not prove every vendor feature |
| `agent-plane/` | Optional Comet appliance service and human/hybrid/agent modes, with lease/watchdog recovery | Comet's service/filesystem/hardware assumptions; portable adapters are proposed work |
| `bench/` | Tier A/B and layered workload, efficiency and recovery measurements | Mock, simulator, VM and physical observations remain distinct; missing results are not zero |
| `testbed/` | Protocol simulators, pinned upstream source-contract checks and virtual hardware tools | Simulation, source inspection, guest execution and physical hardware qualify different claims |

`scripts/` and GitHub Actions support these components through packaging,
inventory generation, checks and evidence retention. They do not create a
separate product or substitute for operational acceptance.

## Three operating-system boundaries

| Boundary | Product decision |
| --- | --- |
| Client host running `ipkvm` | Qualify Linux GNU/musl, macOS and Windows host targets through the platform registry. Published artifacts and planned targets must be labelled separately. |
| KVM appliance running the optional agent plane | Expand across Linux firmware families through backend, OS and service adapters first. Windows/macOS gateways are conditional future work; they are not already portable appliance daemons. |
| Computer controlled through the KVM | Its OS, firmware setup or boot environment is separate from the client and appliance OS. Physical capture/HID/media/ATX behavior needs relevant device evidence, not a host compilation result. |

The [platform design](../docs/PLATFORM_SUPPORT.md) and
[target registry](./platform-targets.json) define the complete intended scope,
including RISC-V, ARM32, BSD, mobile/browser possibilities and explicit deferrals.
Listing a platform does not grant supported status.

## Established network behavior to preserve

- Interactive, echo-free configuration with quote/backslash/newline validation
  and mode-600 `wpa_supplicant` configuration.
- A one-time baseline backup, the existing 120-second dead-man's switch and
  reversible `rollback.sh` behavior.
- Persistent DHCP and roam renewal through `udhcpc -b`, `wpa_cli -a` and the
  lock-guarded watchdog.
- Opt-in hardening with wired access and the existing SSH-key guards preserved.

## Requirements, design and maturity

The [MoSCoW requirements](./requirements.md) define priorities and acceptance;
the [Mermaid design](./design.md) records component and release decisions.
[Readiness](./readiness.json) records current implementation, execution and
receiving states. [Tracks](./tracks.md) supply work ownership and history.

The [matched CLI/MCP contract](../docs/CLI_MCP_CONTRACT.md) targets MCP
2026-07-28 and a separately versioned application/CLI contract. The reviewed
runtime still advertises MCP 2024-11-05; the target specification does not claim
that migration has occurred. The [maturity rubric](../docs/MATURITY.md) makes
each maximum score conditional on complete evidence for its declared scope.
[Repository Standards alignment](../docs/REPOSITORY_STANDARDS_GAP.md) identifies
remaining release, governance and consumer-qualification work.
