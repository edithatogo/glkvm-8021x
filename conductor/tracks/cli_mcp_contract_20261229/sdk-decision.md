# Q07 SDK and MSRV decision — initial increment

Status: interim decision; selection and qualification open.

The [official versioning page](https://modelcontextprotocol.io/docs/2026-07-28/learn/versioning) still identifies 2026-07-28 as current on 29 December 2026. The [Rust SDK release](https://github.com/modelcontextprotocol/rust-sdk/releases/tag/rmcp-v3.17.1) is 3.17.1; its [workspace manifest](https://github.com/modelcontextprotocol/rust-sdk/blob/07b4ea9142046aa33d202ec3bc5a86ab64b606ce/Cargo.toml) declares Rust 1.88. This project declares 1.85. Keep the current MSRV, dependencies and existing device permission boundaries unchanged for the initial baseline.

The maintained SDK remains the preferred candidate for modern protocol correctness, subject to evidence; there is no claim of compatibility with the existing lockfile. Compare the current implementation and an isolated metadata-only SDK fixture on the same runner, with a pinned toolchain and dependency lock. Record cold build time, release binary bytes, startup to first reply, peak RSS, and dependency/MSRV/target support. Repeat process runs and retain raw observations, failed cases, and explicit unknowns. Do not promote an SDK or increase MSRV on the basis of its own specification claim alone. Do not use an HTTP wrapper as evidence of stdio behaviour.

The first test runs the actual shipped command with an explicitly empty device configuration. Its transcript has no tool calls or device operations. It checks legacy version, notification silence, protocol ping, UTF-8 JSON responses and exit on EOF. No modern protocol qualification, cancellation of operations, device control migration, or cross-platform execution is claimed.

If a locked SDK prototype and the required native target gates pass, record the selected SDK and an evidence-supported MSRV in the tech stack before production integration. If they do not pass, retain the measured failure and revisit the design.

## Reconciled decision — legacy maintenance scope

Re-read the official pinned workspace manifest at `07b4ea9142046aa33d202ec3bc5a86ab64b606ce` (blob `75d637404405ebe3c75e69dd6110fc093b900d9c`): version 3.17.1, edition 2024, rust-version 1.88. Current Rust CI at `dd3f8a048875d654879091dc8c8b7ffb27c9b5b6` passed the declared 1.85 MSRV check. Accordingly the bounded legacy maintenance route retains 1.85 and the existing dependency lock; rmcp 3.17.1 is not a compatible drop-in selection under that floor. No new SDK dependency or modern protocol support is asserted. The final modern adapter decision remains contingent on measured locked-build and interoperability evidence. The Q06 hosted inert packaging fixture results do not establish native application or SDK compatibility.


## Subsequent compiler-selection correction

The earlier references above to a passing declared-1.85 job describe its
historical name and result. They do not prove that Cargo used 1.85: the action
installed 1.85.1 globally, while the repository toolchain file selected `stable`.
The effective Cargo compiler was unrecorded. Preserve the original receipts.

Exact 1.85.0 later failed against this repository's existing lock in PR #78.
The [adjudication and compiler correction](exact-msrv-qualification.md) explicitly
select the existing-policy 1.99 development floor without changing dependencies;
1.88 is only the graph's declared lower bound. Actual exact 1.99.0 locked checks/tests and ordinary receiving must precede acceptance.
This supersedes only the earlier compiler-floor rationale, not the SDK gate:
`rmcp` adoption still requires its own measured, locked, platform and official-
client qualification. No production SDK or modern-protocol change is made.
