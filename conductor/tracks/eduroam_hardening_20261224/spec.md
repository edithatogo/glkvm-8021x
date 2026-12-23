# Spec: Reversible 802.1X / `eduroam` Toolkit & Hardening

## Overview
Deliver a minimal, reversible, POSIX `sh` toolkit for running WPA2/WPA3-Enterprise (`eduroam`) reliably on GL.iNet Comet IP KVMs (`GL-RM1` / `GL-RM10`) with optional Wi-Fi interface hardening and upstream community contribution.

## Functional Requirements
- Interactive `setup.sh` with `stty -echo` restore trap, `chmod 600` config generation, and strict quote/backslash/newline validation.
- Idempotent `apply.sh` with one-time `cp -a` baseline backup, `ca_cert` preflight check, 120s dead-man's switch, persistent `udhcpc -b`, and `wpa_cli -a` roam renewal.
- `rollback.sh` restoring stock `connmand`/`repeater`/`gl_kvm_monitor` and cleaning confirmation/counter files.
- Lock-guarded `watchdog.sh` for dual-`crond` safety, log rotation, daemon restart, and two-strike IPv4-loss rollback.
- Opt-in `harden.sh` / `harden-rollback.sh` with `KVM-WLAN-IN` chain (no `multiport`), `gl-cloud.conf` backup, and anchored `pgrep -f '^/usr/sbin/dropbear .*-s'`.

## Acceptance Criteria
- All scripts pass `sh -n`, `shellcheck -s sh`, and `./test.sh` locally and in pinned GitHub Actions CI.
- Zero personal data, secrets, or internal drafting artifacts committed.
- Published `v0.1.0` release, active solo-maintainer `main-protection` ruleset, and upstream issues/PR submitted.
