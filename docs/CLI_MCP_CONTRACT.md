# Matched CLI and MCP contract

Status: **target specification; runtime migration and qualification pending**.
Reviewed on 29 December 2026 against `glkvm-8021x`
`367599d04a475047661376ee071dc552837526e6`. The implementation remains the
authority for existing behaviour until the acceptance gates below pass.
Track ownership and delivery order are recorded in
[Conductor](../conductor/tracks.md).

The [30 December legacy follow-through](../conductor/tracks/maturity_alignment_20261229/metadata-benchmark-increment-20261230.md)
starts from received PR #81, corrects unknown-tool error reporting before
device resolution, and records exact Rust 1.99 test-helper maintenance.
Its source-bound test/review/receiving record does not change the protocol
version or qualify the modern target described below.

## Decision and version baseline

Target the latest stable MCP revision, **2026-07-28**, and maintain a separate,
matched application contract, provisionally `ipkvm-operations/v1` and
`ipkvm-cli/v1`. The application contract versions describe operation arguments,
results and command-line behaviour; they are not MCP protocol version numbers.
The first published schemas must identify their own immutable source revision.

The official MCP release is dated 28 July 2026 at
[`5f5440bb26a62e2cf3440b92da5a667efa03b267`](https://github.com/modelcontextprotocol/modelcontextprotocol/releases/tag/2026-07-28).
The dated specification can receive compatible clarifications. This review also
examined the current specification source at
[`b01915d4bbce59b39f65a36a89282f40e72921a4`](https://github.com/modelcontextprotocol/modelcontextprotocol/tree/b01915d4bbce59b39f65a36a89282f40e72921a4/schema/2026-07-28).
Record both identities in the eventual conformance receipt; do not pin the
unreleased `draft` directory as the production contract. The official roadmap
currently targets the next release for 30 March 2027, which is a plan rather
than an available protocol version.

The selected scope is a local **stdio tools server**. HTTP, subscriptions,
Tasks, Apps, elicitation, sampling and other optional features must not be
advertised merely because a dependency can implement them. A later transport
or extension requires its own use case, requirements and qualification.

### Implementation route to evaluate

Prefer a thin adapter around the official Rust `rmcp` SDK if it meets the
resource and platform gates, with only server/stdio features enabled. Keep
device operations in the existing Rust library. Current stable `rmcp` is
`3.17.1`, source
[`07b4ea9142046aa33d202ec3bc5a86ab64b606ce`](https://github.com/modelcontextprotocol/rust-sdk/tree/07b4ea9142046aa33d202ec3bc5a86ab64b606ce).
Its workspace declares Rust 1.88. This project's separate maintenance
policy selects a declared 1.99 floor. Source-bound exact execution and the
remaining failed assurance gates are tracked in the
[compiler record](../conductor/tracks/cli_mcp_contract_20261229/exact-msrv-qualification.md).
SDK adoption still requires dependency-lock review,
platform builds and measurements of startup time, memory and binary size.
Disable default SDK features that are unnecessary for the selected profile.

The alternative is retaining the bespoke transport with explicit ownership of
all applicable protocol rules and conformance maintenance. Do not select that
route solely to avoid an MSRV change. This document selects the investigation
and acceptance criteria; it does not add an SDK dependency or establish its
compatibility through the separate compiler-floor correction.

## Reconciliation with the current implementation

Source anchors:
[`mcp.rs`](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/ipkvm/src/mcp.rs),
[`main.rs`](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/ipkvm/src/main.rs),
[`policy.rs`](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/ipkvm/src/policy.rs),
[`integration.rs`](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/ipkvm/tests/integration.rs),
[`cli_e2e.rs`](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/ipkvm/tests/cli_e2e.rs).

| Area | Observed implementation | Required reconciliation |
| --- | --- | --- |
| Protocol revision | `initialize` returns `2024-11-05`; request version is not negotiated | Implement the modern per-request protocol and retain legacy behaviour only through an explicitly tested compatibility adapter |
| Modern discovery | No `server/discover` handler | Implement discovery with supported revisions and accurate capabilities |
| Modern request metadata | No validation of modern version/capability fields | Parse and validate required metadata on each modern request, independently of connection history |
| Result envelopes | No `resultType`; no discovery/list cache hints | Emit the required modern result and caching fields for the applicable operations |
| Framing | Newline JSON and automatic `Content-Length` framing | Use standard newline stdio for the modern profile; document any retained framed transport as separate compatibility behaviour |
| Tool data | JSON is commonly serialized into text blocks | Add typed results, output schemas and `structuredContent`; retain compatible human-readable content |
| Shared operations | CLI and MCP dispatch separately | Use one typed operation layer and generate or validate both front ends against one inventory |
| Wait timeout | CLI `wait-for-text` returns exit 2; MCP returns `matched: false` with `isError: false` | Define one application outcome and map it consistently into both surfaces |
| Output consistency | CLI list is an array; MCP wraps it in `devices`; CLI snapshot prints prose | Introduce an opt-in, versioned CLI JSON mode using the same result data as MCP |
| Long-running work | The stdio loop executes a tool synchronously and skips notifications | Qualify cancellation, bounded work and EOF shutdown for the selected profile |
| Existing test scope | Local roundtrip tests use the old handshake or call tools without one | Preserve legacy fixtures and add distinct modern wire and subprocess tests |

These are functional interoperability observations. No real device operations
or conformance campaign were run for this document. Updating the advertised
date alone would not establish compliance.

## MoSCoW requirements

| ID | Priority | Requirement | Completion evidence |
| --- | --- | --- | --- |
| CM-M01 | Must | Implement the applicable 2026-07-28 stdio/base/tools requirements at a pinned specification snapshot | Requirement-to-test mapping and passing modern transcripts |
| CM-M02 | Must | Keep a versioned operation inventory covering every supported CLI command and MCP tool, including intentional exclusions | Schema, generated or validated help/catalogue and complete mapping |
| CM-M03 | Must | Route common operations through shared typed requests, policy decisions and results | Paired CLI/MCP fixture results with semantic equality |
| CM-M04 | Must | Preserve capability checks, explicit power confirmation and redaction across both adapters | Ordinary functional policy fixtures and reviewed mapping |
| CM-M05 | Must | Distinguish malformed protocol requests from operation failures and stable application outcomes | Error catalogue and tests for each documented category |
| CM-M06 | Must | Document all supported legacy revisions, their lifecycle and deprecation policy | Separate compatibility receipts; no unsupported revision advertised |
| CM-M07 | Must | Qualify stdio termination, cancellation and platform subprocess behaviour | Native Linux, Windows and macOS process tests with bounded deadlines |
| CM-M08 | Must | Publish machine-readable outputs without mixing logs into protocol/data streams | Golden JSON/schema tests; stdout/stderr assertions |
| CM-S01 | Should | Adopt a maintained official SDK after platform/MSRV/resource review | Recorded comparison, reviewed lockfile and chosen route |
| CM-S02 | Should | Publish tool annotations that accurately describe read-only, destructive and repeatable behaviour | Per-operation annotation review, including optional action arguments |
| CM-S03 | Should | Add `doctor` to the matched diagnostic contract if it has useful bounded, redacted semantics for MCP clients | Diagnostic schema and fixture-only parity evidence |
| CM-C01 | Could | Add task/subscription extensions for a demonstrated workflow that cannot use bounded calls | Separate opt-in extension ADR and qualification |
| CM-W01 | Won't in this programme | Treat CLI administrative escape hatches as automatically exposed MCP tools | Explicit exclusions in the operation inventory |
| CM-W02 | Won't in this programme | Claim HTTP, draft-specification or optional-extension conformance from stdio-only tests | Release claims restricted to the recorded profile |

## Target architecture

```mermaid
flowchart TD
    CLI["CLI parser and JSON formatter"] --> OPS["Typed operation dispatcher"]
    MCP["MCP stdio adapter"] --> OPS
    SCHEMA["Versioned operation schemas"] --> CLI
    SCHEMA --> MCP
    OPS --> POLICY["Shared policy and audit"]
    POLICY --> DRIVER["Existing backend drivers"]
    DRIVER --> RESULT["Typed result and artifacts"]
    RESULT --> CLI
    RESULT --> MCP
```

Protocol parsing owns wire-format validation. The operation dispatcher owns
application arguments, backend capability checks and outcomes. Front ends own
presentation and transport-specific lifecycle. A protocol upgrade must not
require rewriting the six backend integrations.

## Complete operation map at the reviewed revision

All 14 currently exposed MCP tool names are covered below. Aliases may share
an operation ID; parity means equivalent semantics rather than identical
argument spelling. Existing key hold/release support is already present in
both front ends.

| Application operation | Existing CLI | Existing MCP | Contract decision |
| --- | --- | --- | --- |
| `device.list` | `list` | `kvm_list_devices` | One redacted device-list result schema |
| `device.status` | `status` | `kvm_status` | Same wake argument and status representation; wake affects annotation semantics |
| `screen.capture` | `snapshot` | `kvm_screenshot` | Shared capture metadata; CLI output path and MCP inline image remain presentation options |
| `screen.ocr` | `ocr` | `kvm_ocr` | Shared text/engine/crop result; reconcile CLI-only remote-engine selection |
| `screen.find_text` | `find-text` | `kvm_find_text` | Shared matches and optional-click semantics |
| `screen.wait_text` | `wait-for-text` | `kvm_wait_for_text` | Common timeout outcome, matched flag and screenshot metadata |
| `screen.wait_change` | `wait-for-change` | `kvm_wait_for_change` | Common changed/settled outcome and timing; reconcile flag names |
| `input.paste` | `type`, `paste` | `kvm_paste` | Preserve stdin input for CLI and identical text/length/CapsLock policy |
| `input.keystroke` | `key`, `shortcut` | `kvm_keystroke` | Normalize key and modifier list before dispatch |
| `input.key_hold` | `key-hold` | `kvm_key_hold` | Same held-key result and lifecycle contract |
| `input.key_release` | `key-release` | `kvm_key_release` | Same released-key result and lifecycle contract |
| `input.mouse` | `move`, `click`, `mouse` | `kvm_mouse` | Explicit coordinate conversion, bounds, click count and scroll units |
| `power.wake` | `wol` | `kvm_wol` | Same power capability and confirmation requirement |
| `media.manage` | `msd list`, `msd mount`, `msd unmount` | `kvm_msd` | Split per-action semantics in the inventory; read and power actions remain distinct |
| `diagnostic.doctor` | `doctor` | None | CLI-only today; a bounded, redacted MCP form is a Should requirement |
| `admin.ssh` | `ssh` | None | Intentional CLI-only administration; no automatic MCP parity requirement |
| `admin.raw_api` | `api` | None | Intentional CLI-only administration; no automatic MCP parity requirement |
| `transport.serve` | `mcp` | Not applicable | Process entry point, not a device operation |

The inventory must state argument types, defaults, units, bounds, optional
features, backend support, side effects, confirmation, timeout/cancellation,
retry behaviour, audit fields and result schema for each row. Reject
unsupported backend features through a documented outcome instead of silently
pretending that every tool works on every vendor.

## Matched CLI behaviour

Introduce `--json` as an opt-in machine interface, preserving existing human
output until a documented migration. Its versioned envelope should contain an
operation ID, resolved device ID where applicable, outcome, typed data,
artifact references and redacted error category. MCP `structuredContent`
should carry the same application result data. Timing fields and local paths
must be identified as environment-dependent in parity comparisons.

An artifact reference describes the media type, dimensions where applicable,
and how the caller can retrieve the result. A path on the server is not a
promise that a client on another machine can read it. Use inline image content
or a separately qualified resource mechanism when required.

The present runtime error mapping is 0 for success, 1 for ordinary runtime
failure, 2 for a typed timeout and 3 for policy refusal. Clap also owns argument
parsing before that mapping. The versioned specification must document parser
exit behaviour, and must not pretend numeric exit 2 alone uniquely identifies
an application timeout. Use a stable machine error category to disambiguate
and change numeric compatibility only through an explicit version transition.

`wait-for-text` and `wait-for-change` need named success, timeout and cancelled
outcomes. Empty matches from an immediate search remain an ordinary result
unless its documented contract says otherwise. Repeated input or power
operations must not be automatically retried merely because a response was
lost: whether an operation took effect can be unknown. Transport errors and
application outcomes must keep that distinction.

## Bounded legacy request validation

The [request-shape increment](../conductor/tracks/cli_mcp_contract_20261229/tools-call-shape-20261229.md)
implements and independently reviews the legacy `tools/call` parameter boundary:
object parameters, string name and object arguments when supplied. Malformed
shapes receive fixed protocol error `-32602`; valid list defaults and operation
results are preserved. This bounded correction passed its candidate hosted
checks and was received in [PR #75](https://github.com/edithatogo/glkvm-8021x/pull/75)
at `07e3b630781e3b1614da69cd917bd5c110457888`. Its receipt also preserves
the initial formatter failure and separate postmerge macOS toolchain/upload
failure. It does not qualify the complete error catalogue, modern protocol or
operational interoperability below.

## Modern MCP behaviour

The dated specification changes the lifecycle substantially:

- Requests carry their own version and client-capability metadata. Modern
  requests do not require `initialize` or `notifications/initialized`.
- `server/discover` reports supported versions, capabilities and server
  identity. Missing mandatory request metadata and unsupported protocol
  versions have distinct specified error responses.
- Completed results carry `resultType: "complete"`. Discovery and tool lists
  also carry non-negative `ttlMs` and an accurate `cacheScope`.
- Standard stdio consists of UTF-8 JSON messages separated by newlines.
  Diagnostics belong on stderr. Content-Length framing is not this standard
  transport and must not be labelled modern MCP stdio.
- Advertise tools accurately and deterministically. Optional output schemas
  become the project's required application-contract mechanism; structured
  results must conform when a schema is supplied.
- Unknown tools and malformed call envelopes are protocol errors. Backend or
  application validation failures use tool-error results, preserving useful
  typed categories without exposing secret data.
- Implement bounded request processing and cancellation/EOF handling. The
  stdio adapter must be able to observe control messages during long waits;
  cancellation does not undo an already-completed physical action.

For compatibility, keep old clients in an explicit legacy path with tests for
each advertised revision. A modern request selects modern semantics through
its metadata. An old `initialize` selects an implemented legacy revision.
Do not advertise `2025-11-25` merely because it is the preceding release; the
repository currently advertises only `2024-11-05` and must qualify any addition.

## Acceptance gates

All gates below are **pending** at this review baseline.

1. **Source and profile:** pin the dated schema, reviewed clarification
   snapshot, SDK if selected, lockfile, conformance harness and selected
   requirements. Record what the tools-only stdio profile includes and omits.
2. **Modern wire:** validate discover, inline requests without discovery,
   metadata, version responses, deterministic lists, cache fields, result
   envelopes and documented errors with inert fixtures. Validate against the
   official schema rather than snapshots authored only from the implementation.
3. **Legacy wire:** test each retained legacy revision and fallback path
   separately; changing modern behaviour must not silently change legacy wire
   results. Keep compatibility exclusions explicit.
4. **Application parity:** exercise every common operation against deterministic
   simulated backends and compare normalized requests, policy outcomes and
   results across CLI and MCP. Include timeout, unsupported capability and
   ordinary invalid-argument cases. Use fictional data only.
5. **Lifecycle and portability:** run subprocess startup, stderr separation,
   cancellation, EOF and shutdown tests natively on Linux, macOS and Windows.
   Record cross-compiled or emulated targets separately from native runs.
6. **Independent interoperability:** run at least two maintained official SDK
   clients against the shipped stdio binary. The official conformance
   framework's documented server route currently uses an HTTP URL; an HTTP
   wrapper does not establish stdio lifecycle correctness. Map applicable
   frozen requirements to the actual transport and record omissions honestly.
7. **Release receipt:** bind passing evidence to the released binary and source,
   publish the matched CLI/schema version and supported MCP revisions, and
   preserve failed or skipped cases. An SDK's conformance claim alone does not
   qualify this application's adapter or device semantics.

## Primary sources

All sources were checked on 29 December 2026. Stable release and source
snapshot identities above are separate from moving documentation URLs.

- [MCP stable release](https://github.com/modelcontextprotocol/modelcontextprotocol/releases/tag/2026-07-28)
- [Current specification schema snapshot](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/b01915d4bbce59b39f65a36a89282f40e72921a4/schema/2026-07-28/schema.ts)
- [Versioning and compatibility](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning)
- [Base protocol and per-request metadata](https://modelcontextprotocol.io/specification/2026-07-28/basic)
- [Discovery](https://modelcontextprotocol.io/specification/2026-07-28/server/discover)
- [Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)
- [Caching](https://modelcontextprotocol.io/specification/2026-07-28/server/utilities/caching)
- [stdio transport](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio)
- [Cancellation](https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/cancellation)
- [Official roadmap](https://modelcontextprotocol.io/development/roadmap)
- [Rust SDK source and declared MSRV](https://github.com/modelcontextprotocol/rust-sdk/blob/07b4ea9142046aa33d202ec3bc5a86ab64b606ce/Cargo.toml)
- [Rust SDK profile and features](https://github.com/modelcontextprotocol/rust-sdk/blob/07b4ea9142046aa33d202ec3bc5a86ab64b606ce/crates/rmcp/Cargo.toml)
- [Conformance framework snapshot](https://github.com/modelcontextprotocol/conformance/blob/540e9bdcc76e402f5a6a7dea575f851ab6cfd287/README.md)

## Dated bounded qualification — 30 December 2026

The [PR79 correction](../conductor/tracks/cli_mcp_contract_20261229/credential-receiving-20261230.md)
has been independently reviewed, hosted-tested and received. It qualifies
isolated credential/modifier fixtures, exact locked Rust 1.99.0 on Linux x64
and the existing eight native build/startup/metadata contracts. Real credential
store behavior and the full target specification above remain open.

The [maintained official-client assessment](../conductor/tracks/cli_mcp_contract_20261229/maintained-client-metadata.md)
records Python SDK 1.30.0 and TypeScript client 2.6.0. Both actual local binary
probes negotiated the implemented legacy `2024-11-05` revision, observed two
stable fourteen-tool catalogues and matched an empty CLI/MCP device list.
The final combined candidate subsequently passed exact-head hosted checks
and ordinary protected receiving through PR80; see the
[source-bound receipt](../conductor/tracks/maturity_alignment_20261229/client-transport-receiving-20261230.md).
Both hosted probes negotiated the same legacy revision and retained the empty
configuration boundary. Modern MCP, operational-tool and all-host client
qualification remain open.
