# Official-client metadata observation — 29 December 2026

Compiler-evidence adjudication: historical references below to a passing MSRV
job do not prove 1.85 compatibility. The action installed 1.85.1; unqualified
Cargo did not record its effective compiler. See the [later exact failure and
correction](exact-msrv-qualification.md). Original receipts remain unchanged.

Scope: local Linux x64 development evidence, with no configured device or
operational tool call. This is a bounded Q07 increment; modern MCP, other
operations, additional clients and production integration remain open.

## Original executed observation

The [original receipt](official-client-metadata-20261229.json) records Python
3.12.16, official `mcp` 1.29.0 (MIT), installed dependency versions and hashes
of the SDK modules actually loaded. The binary SHA-256 is
`2908d869d6339aa8e3d2492c0febc870b714257a6e34847917e527ba43398a9e`:
the Linux x64 musl artifact from native run `52516287502`, artifact
`18142772739`, originally received through #71. Its source is unchanged at
the reconciliation base `398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a`.

An explicit temporary configuration contains `schema_version = 1` and
`devices = []`. The CLI child receives an empty environment. The SDK child
inherits the SDK's default environment allowlist and receives no additional
environment overrides; `StdioServerParameters(env={})` does not disable that
allowlist. The explicit empty device configuration is used by both children.
The probe bounds CLI execution to five seconds and SDK execution to fifteen
seconds, with a three-second request timeout. Observations:

- The CLI produces the exact `ipkvm-cli/v1` successful empty-list envelope.
- SDK initialization negotiates legacy **2024-11-05** from the client's
  preferred **2025-11-25**; ping succeeds.
- Two tool lists are equal, containing fourteen unique names. All advertised
  input schemas and available output schemas pass Draft 2020-12 schema checks.
- Only `kvm_list_devices` is called. Its output schema matches the tracked
  schema, the empty result validates, and text/structured/CLI data agree.

The discovered operational tool names were not called. These observations
qualify neither their semantics nor privacy, cancellation, credential handling,
device behavior or modern stateless discovery. The reviewed target remains
MCP **2026-07-28**; see [the contract](../../../docs/CLI_MCP_CONTRACT.md).

## Reproduction and review correction

[The probe](official-client-metadata-probe.py) takes three arguments: verified
binary path, expected binary SHA-256 and the tracked device-list schema path.
It requires the recorded Python packages. The installed dependency resolution
was not reproduced from a locked environment, and this run is not hosted CI.
No production dependency or Rust MSRV changed. The official Rust SDK remains
a separate decision: `rmcp` 3.17.1 declares Rust 1.88 versus this crate's 1.85.

Independent review found that optimized Python disables the probe's acceptance
assertions. The corrected probe refuses optimized execution before binary
access or execution. An inert `python -O` fixture exits 1 with no success
receipt. A subsequent ordinary local run of the guarded probe reproduced the
original receipt byte for byte. [Source and correction history](official-client-probe-history-20261229.json)
preserves both source identities and the output digest. This does not revise
the original observation or convert it to hosted evidence.

## Current-source repetition after PR #76

At `2026-12-29T16:10:57Z`, the unchanged guarded probe ran locally against the
independently verified Linux x64 musl executable from native run `52556173706`,
artifact `18160236514`. Its SHA-256 is
`81815b342a828a0d6e88de5b7d86b80d1c6d74d71f2dd24e3cc91132ea7aeb10`.
Reviewed head `5605ffc2fcb9ac78c2179b116e788074998946db`, actual hosted
checkout `90e0164bb55448794624574567358a20b14edb99` and received commit
`2b52f17b0f0db37dbca79806488268fb87b97b29` share complete tree
`08a869cb14a7f6b2dd8af0f1684f3ad497e0d555`. This rebinds the observation
to the implementation including the received request-shape correction.

The [exact new stdout receipt](official-client-current-source-20261229.json)
has SHA-256 `f7e6768836e8de6f6aa762a8648f873ffcc6ed6f13f9f26c386879e4c530ffea`.
The [execution and source wrapper](official-client-current-source-wrapper-20261229.json),
SHA-256 `53eb47c14a74c29f75f4eb399596bf4177229179d6d463d258bbc89602614e1b`,
records the successful preflight, received probe/schema blobs, original artifact
identity, binary digest and invocation. Execution finished at
`2026-12-29T16:10:58Z`, exit 0, with empty stderr.

The existing Python 3.12.16 environment supplied `mcp` 1.29.0; no package was
installed or upgraded. The same interpreter confirmed optimization zero and
active assertions, and the invocation used `-E`. The empty CLI list, legacy
2024-11-05 negotiation, ping, two equal lists of fourteen unique tools,
advertised schema validation and empty `kvm_list_devices {}` equivalence passed.
No other discovered tool was called. The original receipt remains unchanged at
SHA-256 `f63085fd4891208aa045bf1cdb2ebed82a3decb75e374a2178fde3e6df6d2351`.

This remains one official client in a local environment whose dependency
resolution was not reproduced. Modern protocol, other clients, operational
interoperability, physical behavior, minimum runtime and production support
remain unqualified.

Primary references: [official Python SDK maintenance release](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v1.29.0),
[legacy lifecycle](https://modelcontextprotocol.io/specification/2024-11-05/basic/lifecycle),
[current versioning](https://modelcontextprotocol.io/specification/versioning),
and the [pinned SDK decision](sdk-decision.md).
