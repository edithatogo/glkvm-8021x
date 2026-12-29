# Owner-requested maintenance

- [x] ea3151e Test the trigger, owner and default branch, pinned workflow and tools,
  read-only default permissions, and explicit publishing inputs. Check the
  caller with actionlint and run the existing contribution checks.
- [~] Verify the normal PR checks and a receiving dry run without a branch.

Local validation on 2026-12-28 covered actionlint, Ruff, ty, four caller and
archive tests, the shell smoke tests, syntax and ShellCheck, Python compilation,
16 mocked device helper tests and 12 script tests. Rust formatting, locked
Clippy and all 42 locked tests passed. No physical hardware or separate fuzz
target was exercised. Hosted checks and a preview remain separate evidence.

## Reconciliation — 29 December 2026

The hosted preview/receiving task remains open; the maturity assessment did not
execute it. This track retains Q02 ownership in the
[maturity programme](../maturity_alignment_20261229/plan.md). The programme's
Conductor lock/coherence and thin verification-receipt follow-ups must be
qualified against this consumer without claiming the existing preview passed.
