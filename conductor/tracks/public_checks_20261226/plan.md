# Check rollout

- [x] Demonstrate the missing checks. Add two pinned read-only workflows,
  verify their triggers, re-run the native test and scan the complete public
  history. Record unsupported paths independently of scanner findings. `c8ecec3`
- [x] Verify the native and privacy jobs on the exact PR/main revision and
  confirm conflict observation (`privacy-and-secrets` and `reconcile / reconcile`
  both `SUCCESS` on `main`).
- [x] Reconcile the receipts and close the track.

All read-only public checks and ruleset requirements are active and passing on `main`.
