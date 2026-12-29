# Q07 SDK and MSRV decision — initial increment

Status: interim decision; selection and qualification open.

The [official versioning page](https://modelcontextprotocol.io/docs/2026-07-28/learn/versioning) still identifies 2026-07-28 as current on 29 December 2026. The [Rust SDK release](https://github.com/modelcontextprotocol/rust-sdk/releases/tag/rmcp-v3.17.1) is 3.17.1; its [workspace manifest](https://github.com/modelcontextprotocol/rust-sdk/blob/07b4ea9142046aa33d202ec3bc5a86ab64b606ce/Cargo.toml) declares Rust 1.88. This project declares 1.85. Keep the current MSRV, dependencies and existing device permission boundaries unchanged for the initial baseline.

The maintained SDK remains the preferred candidate for modern protocol correctness, subject to evidence; there is no claim of compatibility with the existing lockfile. Compare the current implementation and an isolated metadata-only SDK fixture on the same runner, with a pinned toolchain and dependency lock. Record cold build time, release binary bytes, startup to first reply, peak RSS, and dependency/MSRV/target support. Repeat process runs and retain raw observations, failed cases, and explicit unknowns. Do not promote an SDK or increase MSRV on the basis of its own specification claim alone. Do not use an HTTP wrapper as evidence of stdio behaviour.

The first test runs the actual shipped command with an explicitly empty device configuration. Its transcript has no tool calls or device operations. It checks legacy version, notification silence, protocol ping, UTF-8 JSON responses and exit on EOF. No modern protocol qualification, cancellation of operations, device control migration, or cross-platform execution is claimed.

If a locked SDK prototype and the required native target gates pass, record the selected SDK and an evidence-supported MSRV in the tech stack before production integration. If they do not pass, retain the measured failure and revisit the design.
