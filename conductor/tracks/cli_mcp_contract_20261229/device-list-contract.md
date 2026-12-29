# Q07 increment: shared device-list contract

Compiler-evidence adjudication: historical references below to a passing MSRV
job do not prove 1.85 compatibility. The action installed 1.85.1; unqualified
Cargo did not record its effective compiler. See the [later exact failure and
correction](exact-msrv-qualification.md). Original receipts remain unchanged.

Date: 29 December 2026. Source baseline:
`4919b5be2bff843e0bad85f0060b20b41079e18e`.
Status: **bounded `device.list` contract verified and received; full Q07 remains open**.
Tested head: `144fc27a754499b63504f018a3764edc1d1b8ad8`; received commit:
`ab31508bffe2914f4b84950fbeff9e2a9739c151`.

This increment implements `device.list` through one typed operation in
`ipkvm/src/operations.rs`, used by the CLI and MCP adapters. It reads the
supplied configuration without opening a backend, resolving credentials or
performing device operations. The other operation implementations and policy
checks are unchanged. This is one application-operation slice of Q07.

## CLI contract

The existing `ipkvm list` command retains its JSON array, ordering and pretty
formatting. The opt-in command is:

```sh
ipkvm --config examples/devices.toml list --json
```

Its success envelope is a single JSON object followed by a newline:

```json
{
  "schemaVersion": "ipkvm-cli/v1",
  "operation": "device.list",
  "outcome": "success",
  "data": { "devices": [] }
}
```

The `data` object is the application result shared with MCP. Device ordering,
aliases, host representations and effective capability ordering are preserved.
An explicitly empty capability list remains empty; omitted capabilities use
the configuration defaults. Each summary contains `id`, `driver`, `aliases`,
`hosts` and `capabilities`. Credential references, configured usernames and
administrative commands are not fields of the summary. Host strings remain
configuration metadata; public receipts must use fictional fixtures.

| Condition | stdout | stderr | Exit |
| --- | --- | --- | --- |
| Valid configuration, including no devices | Success envelope | Empty | 0 |
| Missing, unreadable, malformed or rejected configuration | Error envelope below | `Error: configuration_error` | 1 |
| Command-line parser error | Empty | Clap diagnostic | 2 |

```json
{
  "schemaVersion": "ipkvm-cli/v1",
  "operation": "device.list",
  "outcome": "error",
  "error": {
    "code": "configuration_error",
    "message": "Could not load or validate the device configuration"
  }
}
```

The machine error excludes configuration contents and paths. Default CLI
error reporting remains available for local troubleshooting. Argument parsing
precedes this application envelope; exit 2 is therefore not an application
timeout claim. `--json` is currently a `list` option, not a promise that every
CLI command implements the v1 envelope.

## MCP contract and legacy compatibility

`kvm_list_devices` obtains the same typed `DeviceList` as the CLI. Its existing
JSON text content is preserved, and `structuredContent` contains the same
object as the CLI envelope's `data`. The tool catalogue includes the published
[result schema](../../../ipkvm/schemas/device-list-result-v1.json) and accurate
read-only, non-destructive, idempotent and closed-world annotations for this
configuration-only operation. The schema uses JSON Schema 2020-12 and the
identifier `urn:ipkvm:device-list-result:v1`.

The protocol advertisement remains **2024-11-05**. The pinned
[legacy schema](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/b01915d4bbce59b39f65a36a89282f40e72921a4/schema/2024-11-05/schema.json)
permits additive properties on tool definitions and call results. The output
schema, annotations and structured result are additive compatibility fields
here; their presence does not establish support for a later MCP revision.
Existing tools retain their content-only result shape unless this increment
explicitly supplies structured data. The complete catalogue still contains
the existing 14 tools.

## Verification and evidence boundary

The new `ipkvm/tests/device_list_contract.rs` runs the actual CLI/MCP binary
with empty or fictional configurations. Its five tests cover:

1. Byte-for-byte preservation of the default list presentation.
2. Versioned CLI success envelopes for empty and nonempty fleets.
3. Shared CLI/MCP data, retained text content, the exact output schema,
   catalogue size, UTF-8 identifiers and unchanged legacy version.
4. Stable redacted errors for missing, malformed and rejected configuration.
5. The existing parser-error stream and exit behavior.

The harness drains stdout and stderr concurrently, closes stdin, waits with a
deadline and reaps its subprocess. No server, credential file or device is
needed. These tests and the published schema were prepared before production changes.
Hosted CI recorded the behavioral failure against the prior implementation;
the same tests later passed after implementation. Both observations are retained
below with their exact source identities.

Local validation checked the published schema against the JSON Schema 2020-12
metaschema, validated empty and fictional result fixtures, compared the Rust
schema literal with the published artifact, and validated the additive MCP
tool/result fixtures against the pinned 2024 schema. These are source/schema
checks, not execution of the Rust binary. Local Cargo and rustfmt are absent.
Hosted formatting, Clippy, compilation, MSRV and the green test results are
now recorded in the source-bound receiving receipt below.
Linux evidence must not be relabelled as native Windows or macOS qualification.

### Observed test-first receipt

- Candidate: [PR #70](https://github.com/edithatogo/glkvm-8021x/pull/70),
  head `093c76818759ff2c41d685a43436ebd2f793f245`.
- [Coverage test job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52511216697/job/162457212636)
  compiled and executed the new `device_list_contract` suite on hosted Linux:
  **2 passed, 3 failed, 0 ignored**. Default output and parser-exit tests passed.
  The expected failures were the absent `--json` success interface, config-error
  exit 2 where the contract expects 1, and a missing (`null`) `outputSchema`.
  This failing test job did not produce a new coverage qualification.
- [Rust formatting job](https://github.com/edithatogo/glkvm-8021x/actions/runs/52511217387/job/162457215012)
  separately stopped at rustfmt. The implementation candidate applies its five
  formatting changes to the test file without changing assertions or fixtures.
  This formatting failure is not the behavioral red evidence.
- The production implementation was prepared after this observed failure.
  Green tests, review and receiving were pending at that original snapshot;
  the later evidence below supersedes that pending status.

### Observed green and normal receiving

The first implementation candidate, `eb2e66e49d33ed4ba6e9830828be2ea438869ec4`,
passed its tests but failed two Clippy assertion-style checks. That intermediate
result is retained; it was not an all-green receiving candidate. The assertion
correction is included in `144fc27a754499b63504f018a3764edc1d1b8ad8`.

On the corrected source, [Rust run 52512561688](https://github.com/edithatogo/glkvm-8021x/actions/runs/52512561688)
passed, including MSRV and Miri. Its [Rust job 162461712277](https://github.com/edithatogo/glkvm-8021x/actions/runs/52512561688/job/162461712277)
logged **55/55 tests passed, zero skipped**, including all **five
`device_list_contract` tests**. [Coverage run 52512561083](https://github.com/edithatogo/glkvm-8021x/actions/runs/52512561083)
passed and Codecov reported **98.51%**.

The integrator verified all 25 executing checks successful, no failed or pending
checks, and the exact nine required contexts before normal receiving of
[PR #70](https://github.com/edithatogo/glkvm-8021x/pull/70). Tested head
`144fc27a754499b63504f018a3764edc1d1b8ad8` and received commit
`ab31508bffe2914f4b84950fbeff9e2a9739c151` share tree
`817adf53c42ffa16bc5ee02b53f0a99296818d71`; the tree equivalence was independently
checked while reconciling this document.

This accepts the bounded, configuration-only `device.list` CLI/MCP application
contract on the observed hosted Linux source. It does not claim modern MCP
conformance, other-operation acceptance, device control, native Windows/macOS
qualification or release promotion. The original behavioral red, separate
formatting failure and intermediate Clippy failure remain historical evidence.

## Modern protocol work still required

The official [stable release](https://github.com/modelcontextprotocol/modelcontextprotocol/releases/tag/2026-07-28)
remains MCP **2026-07-28**, release source
`5f5440bb26a62e2cf3440b92da5a667efa03b267`. This increment re-read the dated
specification at `b01915d4bbce59b39f65a36a89282f40e72921a4`, including
[per-request versioning](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning),
[discovery](https://modelcontextprotocol.io/specification/2026-07-28/server/discover),
[tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools),
[caching](https://modelcontextprotocol.io/specification/2026-07-28/server/utilities/caching)
and [stdio](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio).

The canonical MCP process still needs modern request validation, discovery,
per-request version/capability semantics, completed-result and cache fields,
correct protocol-versus-operation errors, and lifecycle handling that can
observe cancellation while long-running work is in flight. Adding a version
string or a metadata-only second process would not complete that interface.
The SDK/MSRV decision remains separately open; this increment adds no
dependency or toolchain change.

This received increment advances the `device.list` portions of CM-M02, CM-M03,
CM-M05, CM-M08 and CM-S02. Other operations, full modern behavior, two official
SDK-client receipts, native platform gates and final release qualification
remain open. Do not close Q07 or award overall maturity from this increment.
