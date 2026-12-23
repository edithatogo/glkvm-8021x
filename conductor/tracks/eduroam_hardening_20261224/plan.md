# Plan: Reversible 802.1X / `eduroam` Toolkit & Hardening

## Phase 1: Core Scripts & Hardening
- [x] Task: Author POSIX `sh` scripts (`setup.sh`, `apply.sh`, `rollback.sh`, `wpa-action.sh`, `watchdog.sh`, `S99glkvm-8021x`, `harden.sh`, `harden-rollback.sh`).
- [x] Task: Harden `state.env` single-quote / WPA double-quote & backslash validation, atomic watchdog lockdir, and `ca_cert` preflight check.
- [x] Task: Anchor `pgrep -f '^/usr/sbin/dropbear .*-s'` in `harden.sh` to avoid matching parent shell command line.

## Phase 2: Verification, CI & Release
- [x] Task: Add `test.sh` (syntax, `shellcheck -s sh`, `setup.sh` smoke & negative tests, unconfirmed `watchdog.sh` test).
- [x] Task: Configure pinned `.github/workflows/lint.yml` (`contents: read`, `concurrency`, `actions/checkout` SHA).
- [x] Task: Add `.editorconfig`, `SECURITY.md`, troubleshooting docs, publish `v0.1.0`, and enable `main-protection` ruleset.

## Phase 3: Upstream Submissions
- [x] Task: Open `gl-inet/glkvm#183` documenting ConnMan 1.44 `Passphrase=`, `repeater` preemption, and `udhcpc -n -q` expiry.
- [x] Task: Submit `gl-inet/glkvm#184` (`contrib/8021x`) with clean diff and sync `harden.sh` fix.
- [x] Task: Open `GLiNet-Community-Scripts/Issues#2` new repository request.

## Phase 4: Conductor Reconciliation
- [x] Task: Add `.repo-tools/conductor` submodule (`conductor-v0.4.1`) and initialize `conductor/` artifacts.
