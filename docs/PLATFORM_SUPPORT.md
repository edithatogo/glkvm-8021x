# Platform support and qualification

## Status and scope

Decision recorded on **2026-12-29** against repository commit
`367599d04a475047661376ee071dc552837526e6`.
This is the proposed support envelope and acceptance design, not evidence that
the proposed targets already pass. The canonical inventory is
[platform-targets.json](../conductor/platform-targets.json); implementation and
acceptance belong to the
[platform support track](../conductor/tracks/platform_support_20261229/index.md).

The reviewed [release workflow](../.github/workflows/release.yml) configures
Linux x86-64 GNU and macOS ARM64, the two published v1.1.0 binary targets.
The current [agent plane](../agent-plane/AGENT_KVM.md) targets GL.iNet Comet
Buildroot/SysVinit. The other targets below are planned or explicitly deferred.
Existing simulator results do not establish native support on every host or
physical support on every appliance.

There are three independent operating-system boundaries:

| Boundary | Component | Meaning of support |
| --- | --- | --- |
| Workstation or automation host | `ipkvm` CLI and stdio MCP | The released application runs on the declared OS/CPU/libc combination. |
| KVM appliance | Optional `agent-plane` | The exact firmware, service adapter and device interfaces are qualified. |
| Controlled computer | HDMI, USB HID and optional ATX/media interfaces | The appliance operates the declared guest/firmware environment; this computer does not need the daemon. |

Windows and macOS host support is a priority for CLI/MCP. Supporting those OSs
on the controlled computer does not require porting Comet's appliance daemon.
Root 802.1X/eduroam installers retain their Comet/Buildroot scope.

## Evidence classes

Each target must distinguish these claims; a green workflow cannot substitute
one class for another:

| Class | Required evidence | Does not establish |
| --- | --- | --- |
| Planned | Owner, target, toolchain and acceptance plan | Successful compilation |
| Built | Source, lockfile, toolchain, target and artifact digest | Runtime correctness |
| Emulated | Packaged artifact executed in an identified emulator/runtime | Native performance or peripherals |
| Native runtime | Packaged artifact tested on its OS/CPU/libc | Appliance firmware or physical recovery |
| Device qualified | Model/revision/firmware and observed functional/recovery receipt | Other firmware or every model in the family |
| Distributed | Verified installation, provenance binding and lifecycle documentation | Every optional backend capability |

Record unsupported, failed, skipped and unavailable outcomes explicitly.
Missing evidence must not become a pass or a zero-valued measurement.

## Primary host CLI/MCP matrix

These eight targets are **Must** requirements for the proposed mainstream
distribution milestone. They are not all currently supported. Native runtime
and distribution gates must pass before a target is advertised as qualified.

| Rust target | Current state | Proposed Actions runner/runtime | Required milestone evidence |
| --- | --- | --- | --- |
| `x86_64-unknown-linux-gnu` | v1.1.0 artifact published | `ubuntu-26.04`; minimum-glibc runtime check | Native contract tests and packaged installation |
| `aarch64-unknown-linux-gnu` | Planned | `ubuntu-26.04-arm` | Native ARM64 tests and installation |
| `x86_64-unknown-linux-musl` | Planned | Ubuntu x64 with pinned musl toolchain and Alpine/minimal runtime | Packaged binary executed in the intended musl environment |
| `aarch64-unknown-linux-musl` | Planned | Ubuntu ARM64 with pinned musl toolchain and matching runtime | Native ARM64 musl execution and installation |
| `x86_64-apple-darwin` | Planned | `macos-15-intel` | Native tests, declared deployment target and installation |
| `aarch64-apple-darwin` | v1.1.0 artifact published | `macos-15` | Native tests, declared deployment target and installation |
| `x86_64-pc-windows-msvc` | Planned | `windows-2025` | Native tests, `.exe` packaging, paths and credentials |
| `aarch64-pc-windows-msvc` | Planned | `windows-11-arm` | Native ARM64 tests, dependency/tooling checks and installation |

The native runner combinations above are listed in GitHub's current
[hosted-runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).
Musl is a toolchain/runtime choice inside a Linux job, not a separate hosted OS.
Versioned runner labels still receive image updates: record the actual runner
image and pin compiler, dependency locks and container digests.

Build GNU artifacts against an intentional compatibility baseline. A build on
recent Ubuntu does not qualify an older glibc deployment. Declare minimum OS,
libc and CPU features from application qualification rather than copying the
compiler's minimums.

## Additional targets and explicit dispositions

This inventory assigns each relevant platform family a disposition; it does
not promise every target known to Rust. Expansion needs a consumer, owner and
maintainable qualification route.

| Platform family | MoSCoW | Actions route | Acceptance boundary |
| --- | --- | --- | --- |
| Linux RISC-V64 GNU: `riscv64gc-unknown-linux-gnu` | Should | Cross-build and QEMU functional smoke; later lab device | No native timing or vendor-peripheral claim from emulation. |
| Linux RISC-V64 musl: `riscv64gc-unknown-linux-musl` | Should | Pinned cross-toolchain/sysroot and QEMU musl runtime | Qualify locked dependencies and actual appliance ABI first. |
| Linux ARMv7 GNU/musl: `armv7-unknown-linux-gnueabihf`, `armv7-unknown-linux-musleabihf` | Should for named boards | Cross-build, QEMU, then board qualification | Match float ABI, ISA, kernel and vendor runtime. |
| Linux ARMv6/other ARM32 ABIs | Could | Toolchain-specific cross-build/emulation | Named older-board consumer required. |
| Linux x86 32-bit GNU/musl | Could | Cross-build and appropriate x86 runtime | Explicit legacy deployment and lifecycle owner required. |
| FreeBSD x64/ARM64 | Could | Pinned guest VM or lab guest controlled by a supported runner; cross-build where practical | No native GitHub-hosted FreeBSD runner claimed. |
| NetBSD/OpenBSD | Could | VM or lab controlled by a supported runner | Compiler/dependency support and native runtime separately qualified. |
| Android ARM64/x64 client/library | Could | NDK build; Linux-hosted emulator; later physical device | Emulator coverage does not qualify every phone/terminal or an appliance daemon. |
| iOS/iPadOS client library/app | Could as a separate increment | Apple SDK and simulator tests; later physical device | Current POSIX CLI/stdio server and daemon remain outside this scope. |
| Browser/WASM client/library | Could as a separate adapter | Library-subset build and browser/runtime tests | Raw TCP, subprocesses, local credentials and stdio are not assumed portable. |
| Linux PPC64LE, s390x, LoongArch; illumos/Solaris | Could with named consumer | Target-specific cross-toolchain, VM or lab | No general release promise or unowned matrix. |
| Bare-metal, RTOS and UEFI | Won't in this phase | Only a separately scoped future library subset | Current application requires an OS, networking, files and processes. |

Mobile appliance agents, general desktop-control agents and a browser port of
the full native CLI are **Won't in this phase**. The possible mobile/browser
increments above are clients or library adapters.

Rust's [platform tiers](https://doc.rust-lang.org/rustc/platform-support.html)
describe compiler guarantees, not application support. A compiler build does
not qualify this dependency graph or a KVM integration.

## GitHub Actions execution boundaries

Actions can coordinate the proposed routes. It cannot supply every native
OS/CPU or replace the physical lab.

- Use the matching hosted OS/architecture for mainstream host tests.
- Execute musl artifacts inside an architecture-matched Linux runtime; record
  container execution separately from a full guest OS.
- Use QEMU for RISC-V/ARM32 functional checks, recording emulator, sysroot and
  CPU configuration. Do not derive native performance from those results.
- For native RISC-V, BSD and appliance tests, use a supported x64/ARM64 runner
  to coordinate a dedicated lab target or VM. The target need not run Actions.
- Keep physical HDMI, USB gadget, ATX, firmware startup and recovery receipts
  separate from simulator, source-contract and VM evidence.

GitHub's [self-hosted runner reference](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)
currently lists Linux/macOS/Windows and x64/ARM64. Do not assume an officially
supported RISC-V or BSD runner application. A new runner label does not create
the controller, target or ownership needed for lab qualification.

[Docker container actions](https://docs.github.com/en/actions/concepts/workflows-and-actions/custom-actions)
require Linux. Use native simulator processes for Windows/macOS contract tests
where practical. GitHub does not support nested virtualization on its ARM64
macOS runners, so the appliance VM lab is not assumed to work unchanged there.
Use full Ubuntu runners for VM/kernel work; the unprivileged `ubuntu-slim`
environment is not the appropriate lab host.

## Linux musl decision

Include x64 and ARM64 musl in primary distribution. This is useful for small
Linux systems and Alpine deployments. Qualification must establish final
static/dynamic linkage, required loader/native libraries, startup in the
minimum runtime, DNS and TLS trust-store behaviour, and minimum kernel/CPU/ABI.
The target name alone does not prove a self-contained binary.

The Python appliance daemon separately needs `aiohttp`/Pillow/runtime
provisioning. Producing a musl Rust CLI does not port or package that daemon.

## Linux RISC-V decision

Add GNU and musl RISC-V64 cross-build and emulated functional qualification as
**Should** work now. Promote only after the exact artifact/runtime passes.
Sipeed's [NanoKVM introduction](https://wiki.sipeed.com/hardware/en/kvm/NanoKVM/introduction.html)
and [PCIe introduction](https://wiki.sipeed.com/hardware/en/kvm/NanoKVM_PCIe/introduction.html)
identify RISC-V hardware; its
[system overview](https://wiki.sipeed.com/hardware/en/kvm/NanoKVM/system/introduction.html)
describes a Buildroot image. Other NanoKVM products use different architectures:
retain model and firmware identities rather than a single vendor-wide CPU.

Rust documents [GNU RISC-V64](https://doc.rust-lang.org/rustc/platform-support/riscv64gc-unknown-linux-gnu.html)
and [musl RISC-V64](https://doc.rust-lang.org/rustc/platform-support/riscv64gc-unknown-linux-musl.html),
including emulation routes. Generic target triples do not establish support
for each vendor image, ISA extension set or ABI.

The reviewed lockfile has `aws-lc-rs 1.20.0` and `aws-lc-sys 0.48.0`.
Current [AWS-LC platform documentation](https://aws.github.io/aws-lc-rs/platform_support.html)
lists GNU RISC-V build/test coverage, without a RISC-V musl test row. Treat musl
RISC-V as a specific locked-dependency qualification requirement, not an
established failure or proven support. Retain the established TLS provider and
its protections while qualifying platforms.

## Agent-plane adapter design

Expand appliance support across Linux firmware families first. Extract reusable
mode/capability logic from Comet-specific service, filesystem and local API
assumptions before adding platform-specific installations.

```mermaid
flowchart TD
    A["CLI and API requests"] --> B["Portable domain core"]
    B --> C["Backend provider"]
    B --> D["OS and service adapter"]
    C --> E["Capture, HID, power and media"]
    D --> F["IPC, lifecycle and persistence"]
    E --> G["Qualified appliance profile"]
    F --> G
```

| Boundary | Responsibility | Implementation direction |
| --- | --- | --- |
| Domain core | Request/result schemas, capabilities, leases, deadlines, mode transitions and audit events | Extract existing behaviour without changing documented semantics. |
| Backend provider | Capture, input, signal, power and virtual media | Comet first; subsequent providers declare capability differences. |
| Service adapter | Startup/shutdown, service control, watchdog and rollback | Comet SysVinit first; qualified systemd/OpenRC/vendor adapters later. |
| OS adapter | IPC, paths, secret storage, process lifecycle and persistence | POSIX/Linux first; separate Windows/macOS gateway adapters if needed. |
| Appliance profile | Provider, service adapter, hardware and firmware binding | Versioned install/upgrade/rollback and physical recovery receipt. |

The existing installer uses `/userdata`, SysV scripts and cron. Its mode
controller names Comet's `gl-pion`, `janus`, `kvmd-media` and nginx services.
The daemon uses Unix sockets, `/run`, Linux-style serial names and asyncio
signal handlers. Those are adapter responsibilities, not a portable Windows
daemon. Python's [asyncio platform documentation](https://docs.python.org/3/library/asyncio-platforms.html)
describes Windows Unix-server and signal-handler limitations.

PiKVM is a useful second Linux candidate: its
[official handbook](https://docs.pikvm.org/faq/)
describes Arch Linux ARM and a read-only filesystem convention. Respect its
installation and service model instead of copying Comet paths. A similar HTTP
route does not prove identical exclusive-mode or recovery behaviour.

A later Windows/macOS **gateway** could coordinate remote KVMs using network
providers. Native desktop capture/input requires a separate product decision,
OS permission model and lifecycle. It is outside this appliance-portability
decision and the existing out-of-band availability claim.

## Acceptance and scheduling

For each primary host target, require locked-dependency compilation, native
unit and CLI/MCP contract tests, and a local-simulator round trip. Execute the
packaged artifact to verify version reporting, configuration, JSON output,
exit codes, trust-store behaviour and the declared credential provider. Check
install/uninstall and upgrade behaviour before release qualification. Windows
credentials need an explicit contract: current Rust code includes Unix file
handling and macOS Keychain integration.

Run fast portable tests on relevant pull requests and the full primary matrix
before release. Schedule slower emulated/guest suites separately with explicit
target outcomes and timeouts. Missing required release-target evidence remains
an open gate; any exception needs a recorded owner and expiry.

Extend the canonical target registry with receipts containing component,
OS/CPU/libc/ABI, minimum runtime, capability exceptions, runner image, execution
class, compiler/sysroot/container identities, source/lockfile identities,
artifact digest, tests, run/job URL, owner and support status. Appliance records
also require model/revision/firmware and provider/adapter identities.

Publish only artifact bytes already tested and bound to checksums, provenance
and the release manifest. A cross-build or skipped job cannot close native
qualification. No build, emulator or physical-device execution was performed
to create this design record.
