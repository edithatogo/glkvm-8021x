# Spec: Dual-Mode On-Device Control Plane (`agent-plane/`) & `ipkvm` `v0.9.1`

## Overview
Add a non-destructive dual-mode control plane alongside stock Buildroot GL.iNet Comet services (`human` / `hybrid` / `agent`) plus client-side CapsLock, region-diff, and replay-bundle safety improvements.

## Functional Requirements
- **`kvm-mode-ctl`:** Toggle `human`, `hybrid` (HTTP `423` web HID lock via `/usr/share/kvmd/extras/agent-plane/nginx.ctx-server.conf` regex override), and `agent` (stops `gl-pion`, `janus`, `kvmd-media` without hitting stock `S98kvmd-media stop`'s unanchored `pgrep` bug), with cron dead-man's switch watchdog.
- **`agent-kvmd.py`:** Non-blocking frame tap (`ustreamer-dump` → `ustreamer.sock` → `kvmd.sock`), 64-bit `dhash`, normalized `dirty_rect`, `wait-stable`, CapsLock guard, and ATX `--force` gate over Unix socket (`0660`) and optional Bearer-authenticated private bind.
- **`agent-kvm` CLI:** Zero-dependency stdlib client supporting `--json` on every subcommand.
- **`ipkvm` `v0.9.1`:** `keyboard.leds.caps` guard before `paste`/`type` (`--ignore-caps`), `wait-for-change --crop`, and `--record <dir>` redacted visual replay bundles.
