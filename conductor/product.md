# Product Definition — `glkvm-8021x`

## Vision
Provide an idempotent, fully reversible WPA2/WPA3-Enterprise (802.1X / `eduroam`) toolkit and optional Wi-Fi hardening layer for Buildroot-based GL.iNet Comet IP KVMs (`GL-RM1` / `GL-RM10`).

## Users
Operators deploying GL.iNet Comet KVMs on university, hospital, or enterprise 802.1X networks where stock ConnMan + `repeater` + one-shot `udhcpc` fail to maintain stable connectivity.

## Core Capabilities
- Interactive, echo-free `setup.sh` generating `chmod 600` `wpa_supplicant` configs with quote/backslash/newline validation.
- One-time baseline backup (`cp -a`), 120s dead-man's switch, and `rollback.sh`.
- Persistent `udhcpc -b` + `wpa_cli -a` roam-renewal hook + lock-guarded cron `watchdog.sh`.
- Opt-in Wi-Fi hardening (`harden.sh` / `harden-rollback.sh`) preserving wired access and key-only SSH guards.
