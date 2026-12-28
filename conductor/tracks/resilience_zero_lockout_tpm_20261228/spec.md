# Spec: Zero-Lockout Survivability & Optional TPM/SE Key Storage

## Linked GitHub Items
- Issue [#9](https://github.com/edithatogo/glkvm-8021x/issues/9)

## Scope & Acceptance Criteria
- Staged atomic rollback for `apply.sh`, `harden.sh`, and firmware upgrades backed by watchdog confirmation (auth + DNS + gateway) and out-of-band fallback path.
- Boot-loop & persistence guarantees for `S99glkvm-8021x` across power loss, stale ConnMan/DNS state, and partial writes.
- Optional PKCS#11 / TPM / secure-element backend for EAP-TLS private keys with clean hardware detection and documented fallback.
- **Scope boundary:** Owns production survivability and key storage; chaos runner and MTTR benchmarking live in [#17](https://github.com/edithatogo/glkvm-8021x/issues/17) (`bench_beyond_frontier_20261228`).
