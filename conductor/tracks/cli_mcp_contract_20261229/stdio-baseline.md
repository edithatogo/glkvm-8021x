# Q07: legacy stdio transport baseline

Compiler-evidence adjudication: historical references below to a passing MSRV
job do not prove 1.85 compatibility. The action installed 1.85.1; unqualified
Cargo did not record its effective compiler. See the [later exact failure and
correction](exact-msrv-qualification.md). Original receipts remain unchanged.

Date: 2026-12-29. Scope: protocol-only request/reply with an empty configuration; no device tool calls, credentials, remote endpoints, or changes to the operation/policy layer.

## Red evidence (observed)

- Source: `86c3ceb30d876b08d21abd4a4602f4f18f57cfe2`.
- [PR #65](https://github.com/edithatogo/glkvm-8021x/pull/65)
- [Rust CI, run 52466962733](https://github.com/edithatogo/glkvm-8021x/actions/runs/52466962733/job/162309188572): nextest reported **49 passed, 1 failed, 0 skipped**. The sole failing test was `stdio_contract::legacy_stdio_ping_notification_and_eof` (line 95). Observed error `-32601` / method not found: ping; expected empty successful result. Formatting and Clippy completed before nextest.
- [Coverage run 52466962431](https://github.com/edithatogo/glkvm-8021x/actions/runs/52466962431/job/162309187796): the same assertion failed before coverage generation completed; no new coverage number is claimed.
- The declared MSRV 1.85, selected Miri checks, advisory audit and dependency policy jobs passed on the red candidate.

## Correction

The existing legacy stdio dispatcher now answers the standard protocol ping request with an empty result and echoes its request ID. The original test remains unchanged. Neither the tool catalogue, the device operation layer nor the protocol revision advertisement changes.

## Green and receiving

The exact corrected head `dd3f8a048875d654879091dc8c8b7ffb27c9b5b6` passed all nine observed PR workflows. [Rust CI](https://github.com/edithatogo/glkvm-8021x/actions/runs/52467561130/job/162311164240) reported 50 passed, zero failed and zero skipped, including the original stdio regression. Coverage, MSRV 1.85, dependency checks and Miri passed. Protected receiving has not occurred. Do not close Q07, award modern MCP qualification, or declare a new released runtime from this receipt. Full required CI, review and protected receiving remain necessary. SDK/MSRV comparison, shared application semantics and modern protocol/native client conformance are not evidenced by this baseline.


The subsequent test-only increment adds an unsupported fictional method and UTF-8 request ID to the empty-configuration transcript, checking the existing protocol error and absence of a result. Production code and protocol advertisement are unchanged. This new assertion has not yet run at the corrected candidate; the 50-test result is historical exact-head evidence.
