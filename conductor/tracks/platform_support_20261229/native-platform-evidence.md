# Q06-A — native application build and startup evidence

Prepared 29 December 2026 against received main
`f00c3e0d1ab9dbd1b5e183dba610adbb7c3ee65f`.
Status: **implementation candidate; native hosted execution and independent
review pending**. Local Python fixtures are not application runtime receipts.

The [canonical registry](../../platform-targets.json) continues to own support
states and all conditional, experimental and deferred targets. This increment
adds a separate [native workflow](../../../.github/workflows/native-platforms.yml)
and [evidence helper](../../../scripts/native_platform_evidence.py), following
the [inert archive evidence](q06-fixture-evidence.md). It does not change the
release workflow, registry dispositions or Q06-B promotion requirements.

## Execution scope

| Primary target | Rust triple | Native runner |
| --- | --- | --- |
| Linux x64 GNU | `x86_64-unknown-linux-gnu` | `ubuntu-26.04` |
| Linux ARM64 GNU | `aarch64-unknown-linux-gnu` | `ubuntu-26.04-arm` |
| Linux x64 musl | `x86_64-unknown-linux-musl` | `ubuntu-26.04` |
| Linux ARM64 musl | `aarch64-unknown-linux-musl` | `ubuntu-26.04-arm` |
| macOS Intel | `x86_64-apple-darwin` | `macos-15-intel` |
| macOS ARM64 | `aarch64-apple-darwin` | `macos-15` |
| Windows x64 MSVC | `x86_64-pc-windows-msvc` | `windows-2025` |
| Windows ARM64 MSVC | `aarch64-pc-windows-msvc` | `windows-11-arm` |

Every row validates the complete eight-target registry, its runner label and
observed host OS/architecture. The Rust compiler's reported host must match
the target architecture. The workflow builds the actual release binary with
`--locked` and runs only the existing empty-device
`legacy_stdio_ping_notification_and_eof` integration test, in release mode.
A zero-selected-test success is rejected. No configured device, device tool
call or remote endpoint is involved in that transcript.

The helper inspects the resulting ELF, PE or Mach-O machine identity, stages
the resulting application bytes, and executes that staged binary's `--version`
and `--help`. Version output must match the package manifest. The retained
binary is hashed before and after those checks. This is startup and legacy
metadata-protocol evidence, not full platform, driver or modern MCP acceptance.
Candidate bytes are retained in a CI artifact; no release package is published.

## musl and native dependencies

Both musl rows compile with the architecture-native `musl-gcc` wrapper and
explicit static CRT selection. They require absence of ELF `PT_INTERP` and
`DT_NEEDED`, in addition to the correct executable architecture and successful
actual execution. The receipt identifies the Ubuntu host and its observed
libc separately from the musl target. It does not call the host Alpine or claim
execution in a separate musl distribution. Distribution/minimum-kernel bounds,
trust-store and DNS behavior, and package lifecycle remain pending.

[Ubuntu publishes musl-tools for both native architectures](https://packages.ubuntu.com/en/resolute/musl-tools).
The installed musl package versions and compiler output are retained. Windows
uses the runner's LLVM `clang-cl`; the x64 row installs Chocolatey NASM package
`3.1.0` (upstream NASM `3.01`) and records its actual version. These follow the
[existing AWS-LC dependency's documented build prerequisites](https://aws.github.io/aws-lc-rs/requirements/windows).
No dependency, TLS provider, cryptographic algorithm or optimization policy is
changed. The runner images and their actual versions are evidence inputs,
not an assertion that all build dependencies are immutable.

## Source binding and failure retention

Receipts contain the checkout source commit, separate PR head, workflow run
and attempt, registry/manifest/lock/toolchain/workflow/helper/test digests,
resolved Rust and Cargo output, host identity, command outcomes, original log
digests and final executable identity. A PR checkout can be a synthetic merge
commit; the separate PR head prevents confusing those two identities.

The checked-in toolchain file currently names `stable`, not a numeric compiler
version. This workflow follows that file and records the resolved toolchain;
it does not establish binary reproducibility or silently change the declared
MSRV. Actions remain pinned to full commit SHAs with read-only repository
permissions. Rust builds use the existing dependency lock.

Each matrix row runs independently. A failed build, failed check or missing
tool fails that row and retains its available original logs and receipt.
Setup outcomes are also recorded, and artifact retention runs after failure.
Cancellation or runner loss can leave incomplete evidence; absence of a
complete successful receipt remains a hold. Reusing an already attempted
evidence directory is rejected. The native workflow runs for relevant PRs and
main pushes, so receiving-source execution is distinct from candidate evidence.

Even a successful receipt keeps full runtime, minimum runtime, lifecycle,
modern MCP, reproducibility and publication qualification false. Q06-A package
qualification still needs the remaining target-specific acceptance evidence;
Q06-B, Q07, Q08 and Q09 retain their separate gates. RISC-V, ARMv7 and other
platform families retain their existing registry dispositions.

## Local validation receipt

Python 3.12.16: the initial missing-module test failed before the helper was
implemented; 21 focused tests subsequently passed. These include synthetic
binary-header metadata, actual harmless Python subprocess success/failure
logging, timeout handling, and explicitly mocked build orchestration across
all eight rows. They establish helper behavior only. Helper statement coverage
was 93% (235 statements), not native application coverage. Ruff 0.17.4 passed
the repository configuration; the available ty 0.0.108 passed with Python 3.12.
Current hosted linter versions, native application builds, all eight actual
runtime receipts, independent review and protected receiving remain pending.
