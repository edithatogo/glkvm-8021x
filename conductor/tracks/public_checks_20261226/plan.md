# Check rollout

- [x] Demonstrate the missing checks. Add two pinned read-only workflows,
  verify their triggers, re-run the native test and scan the complete public
  history. Record unsupported paths independently of scanner findings. `c8ecec3`
- [~] Verify the native and privacy jobs on the exact PR. Confirm the
  received main revision, conflict observation and a natural scheduled run.
- [ ] Reconcile the receipts and review the phase checkpoint before closure.

The first local full scan found no blocking matches. The pinned Conductor
submodule was outside the scan. Three advisory matches remain visible.
