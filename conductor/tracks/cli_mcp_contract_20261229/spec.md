# Spec: Matched CLI and MCP contracts (`cli_mcp_contract_20261229`)

## Overview

Deliver Q07 through one typed application-operation contract exposed by the
Rust CLI and a local MCP stdio adapter. Target stable MCP **2026-07-28** and
explicitly qualify any retained legacy revisions. The detailed protocol
requirements, operation inventory, source identities and Mermaid architecture
are in [CLI_MCP_CONTRACT.md](../../../docs/CLI_MCP_CONTRACT.md).

This specification is bound to the [master requirements](../../requirements.md),
[master design](../../design.md) and [readiness register](../../readiness.json).
Planning completion does not satisfy a runtime or release gate.

## Reconciled baseline

At source `367599d04a475047661376ee071dc552837526e6`, `ipkvm/src/mcp.rs`
advertises `2024-11-05`, implements an initialize-based dispatcher, and lacks
the modern discovery, request metadata, result-type and cache fields. CLI and
MCP operation dispatch and result formatting are separate. Both already
implement key hold and key release.

The latest stable MCP release source is
`5f5440bb26a62e2cf3440b92da5a667efa03b267`; the reviewed current dated-schema
snapshot is `b01915d4bbce59b39f65a36a89282f40e72921a4`. The protocol document
records sources and distinguishes this release from future drafts.

## MoSCoW requirements and ownership

The `CM-*` requirements in the linked contract are normative for this track.
The table below groups them into implementation responsibilities without
creating a second set of competing requirement IDs.

| Priority | Requirements | Track responsibility |
| --- | --- | --- |
| Must | CM-M01, CM-M06 | Modern base/tools/stdio compliance and explicit legacy compatibility |
| Must | CM-M02, CM-M03 | Complete operation inventory and shared typed dispatch/results |
| Must | CM-M04, CM-M05 | Equivalent capability/confirmation policy and documented error/outcome mappings |
| Must | CM-M07, CM-M08 | Native process lifecycle and clean machine/protocol output streams |
| Should | CM-S01 | Evaluate maintained SDK adoption, MSRV, platform and resource costs |
| Should | CM-S02, CM-S03 | Accurate tool annotations and bounded diagnostic parity |
| Could | CM-C01 | Separate optional extension proposal for a demonstrated need |
| Won't | CM-W01, CM-W02 | No automatic administrative-tool expansion or unearned transport/extension claims |

## Design decisions

1. Keep application-operation schema versions separate from the MCP date.
   Provisionally use `ipkvm-operations/v1` and `ipkvm-cli/v1`; publish schemas
   only when their exact behaviour has been tested and reviewed.
2. Prefer an official `rmcp` adapter if the measured resource/platform tradeoff
   is acceptable. The reviewed stable SDK is 3.17.1 and declares MSRV 1.88,
   while this project's existing graph declares a 1.88 lower bound and the
   maintenance policy selects a declared 1.99 support floor. Its exact Linux
   x64 check passed at received PR #78; additional assurance gates failed.
   Record the MSRV decision in the tech stack
   before changing it; retaining bespoke protocol code needs explicit ownership.
3. Share operation validation, policy and typed outcomes across the adapters.
   Preserve intentional presentation options and CLI-only administration.
4. Introduce opt-in CLI JSON output and matching MCP structured results.
   Document parser errors, timeout, cancellation, unsupported features and
   uncertain action outcomes without silently changing existing human output.
5. Maintain separate modern and legacy wire paths. Standard modern stdio uses
   newline framing. Any retained Content-Length compatibility transport must
   have a separate name and tests.
6. Keep this delivery tools-only and stdio-only. Additional transports and
   extensions are separate work with their own justified requirements.

## Dependencies and interfaces

- The original CLI/MCP and vision tracks supply current operations and drivers.
- Q06 supplies the target-platform matrix and release-artifact identities;
  this track owns protocol/process tests on those targets.
- The standards/release work owns binary transport, SBOM and release receipt
  publication. This track supplies application and protocol conformance receipts.
- Physical qualification owns hardware effects and recovery. Simulator parity
  and MCP interoperability do not establish physical-device reliability.

## Acceptance criteria

- Every supported operation is mapped to a schema, CLI command, MCP tool or
  explicit exclusion; all 14 existing tools are accounted for.
- Applicable modern protocol requirements pass against pinned official
  schemas, with accurate capabilities and no unimplemented revision advertised.
- Each retained legacy revision has its own passing lifecycle and wire tests.
- Paired CLI/MCP fixtures demonstrate equivalent normalized requests, policy
  outcomes and result data, including timeout and unsupported-feature behaviour.
- The shipped stdio process passes native Linux, Windows and macOS lifecycle
  tests and interoperates with two maintained official SDK clients.
- The SDK or bespoke implementation decision includes dependency/MSRV review
  and agreed startup, memory and binary-size budgets with measurements.
- The exact candidate receives independent review, existing required hosted
  checks and ordinary protected receiving. No branch rule or required gate is
  bypassed or weakened to complete this track.
- Evidence binds source, binary, schema, harness, test profile and platform.
  All skipped, failed and untested scopes remain visible in readiness records.

All runtime acceptance criteria are **pending** at creation of this track.
