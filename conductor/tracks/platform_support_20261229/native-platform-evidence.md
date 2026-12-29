# Q06-A — native application build and no-device contract evidence

Updated 29 December 2026. The initial candidate was prepared against received
main `f00c3e0d1ab9dbd1b5e183dba610adbb7c3ee65f`. Its eight hosted jobs have now
passed and their retained bytes have been independently verified, as recorded
in the [historical native receipt](native-platform-receipt-20261229.json).
That run exercised the original empty-device stdio and CLI startup scope.

Status of this revision: **timeout-log correction and matched device-list
suite implemented locally; independent review, revised hosted execution and
protected receiving pending**. It depends on the shared device-list contract
received in [PR #70](https://github.com/edithatogo/glkvm-8021x/pull/70) at
`ab31508bffe2914f4b84950fbeff9e2a9739c151`. Local Python fixtures do not establish
application runtime support.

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
`--locked` and runs both required integration suites in release mode on every
row:

| Suite | Required result | Scope |
| --- | --- | --- |
| Exact `legacy_stdio_ping_notification_and_eof` test from `stdio_contract` | One passed, zero failed or ignored | Empty-device stdio initialization, ping, notification and EOF baseline |
| Complete `device_list_contract` test binary | Five passed; zero failed, ignored, measured or filtered | Local fixture-configured device metadata, CLI output/error contract and MCP list parity |

The second command is
`cargo test --locked --release --target <triple> --test device_list_contract`.
It runs all five received tests: preserved default list output, versioned JSON
success, matching MCP structured data and schema, redacted configuration
errors, and parser exit behavior. Its MCP `tools/call` requests only
`kvm_list_devices`; the fixtures do not connect to backend devices, read
credential files or invoke device helpers. The stricter statement that no
devices are configured and no tools are called applies to the legacy stdio
transcript only.

A successful Cargo exit alone is insufficient: missing, zero-test, ignored,
filtered or unexpected-count list summaries keep the receipt failed and held.
Each successful suite records its validated test count. Updating the five-test
contract requires an intentional review of this gate alongside the suite.
`matched_device_list_contract_passed` becomes true only when the complete
native build, both suites and staged startup checks succeed; failed workflow
execution clears that observation.

The helper inspects the resulting ELF, PE or Mach-O machine identity, stages
the resulting application bytes, and executes that staged binary's `--version`
and `--help`. Version output must match the package manifest. The retained
binary is hashed before and after those checks. The scope is startup, legacy
stdio and matched list metadata. Full platform, driver and modern MCP
acceptance retain their separate requirements.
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
and attempt, registry/manifest/lock/toolchain/workflow/helper/test/schema
digests, resolved Rust and Cargo output, host identity, command outcomes and
final executable identity. The newly required `device_list_contract.rs` and
`device-list-result-v1.json` are included in the nine input digests, and any
change after preparation stops tool execution. A PR checkout can be a
synthetic merge commit; the separate PR head prevents confusing those two
identities.

Completed commands record `log_identity: final` and the SHA-256 of retained
log bytes, including commands that exit unsuccessfully. A timeout records
`log_identity: provisional` and `log_sha256: null`: terminating the direct
process does not establish that every descendant has closed an inherited log
handle. The log is retained for diagnosis, without a final-byte assertion.
This revision does not add process-tree termination. Timeout status stays
failed and the artifact stays held; no evidence or publication gate is relaxed.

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

The initial helper had 21 passing local tests. Before the timeout correction,
an actual harmless child-output regression failed because the helper recorded
a digest before the child appended its final bytes. The regression uses a
two-second direct-parent timeout and a bounded completion signal; it neither
opens a device nor relies on long waits. The new list-suite rejection test
also failed against the original helper for all five incomplete or unexpected
summary cases, because that helper did not run the list suite.

The revised Python 3.12.16 suite has 23 passing tests, including both
regressions, unchanged completed-log hashes, input-change rejection for the
new test/schema files and mocked orchestration of both suites across all
eight rows. Local fixtures establish helper behavior only. Helper statement
coverage is 228/244 (93.44%), rather than application runtime coverage. Ruff
0.17.4 check and format validation passed with the repository configuration;
ty 0.0.108 passed with Python 3.12. Exact commands and outputs accompany the
reviewable change manifest. Native application execution of this revision
remains a separate hosted gate.

## Windows fixture cleanup correction

The expanded run at head `fab4fd8d7c320c990172e90ab4269a9f73abe228`
failed in [Windows x64 helper job 162470008055](https://github.com/edithatogo/glkvm-8021x/actions/runs/52514984027/job/162470008055)
before the application build. The timeout regression reached temporary-directory
cleanup and reported Windows errors 32 and 5: the child had signalled closed
log handles but could still retain the evidence directory as its working
directory until process exit.

The fixture now starts the command from the evidence directory's parent;
all signal and evidence paths remain absolute. This removes the child working-
directory handle from the directory being deleted. Timeout, late-output,
provisional-hash and strict cleanup assertions remain unchanged. No extra
sleep, skipped test or ignored cleanup failure is introduced. The focused
23-test suite passes locally; corrected native Windows execution remains a
hosted receiving requirement. The original failed run remains historical
failure evidence, separate from the successful initial eight-target run.

## Historical hosted receipt

[Run 52512290063](https://github.com/edithatogo/glkvm-8021x/actions/runs/52512290063)
tested PR #71 head `ef9aaa23d1a80344641d0319856d67cc46cb9601` through checkout
`f407b704c62552dbac4171da79a8bec8975f569e`. All eight original native jobs passed.
The [retained verification summary](native-platform-receipt-20261229.json)
records all eight artifact IDs and ZIP/binary hashes, host and compiler
identities, verified input/log digests and the static musl observations.
Windows input hashes matched the source after the runner's LF-to-CRLF checkout
conversion; the other targets matched Git blob bytes directly.

That historical summary explicitly records
`matched_device_list_contract_executed: false`. It is evidence for its exact
source and original scope, not for the expanded five-test suite or this
timeout correction. Revised eight-target execution, artifact verification and
protected receiving remain pending. Neither run grants full runtime support
or publication qualification.
