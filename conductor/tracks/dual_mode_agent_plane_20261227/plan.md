# Plan: Dual-Mode On-Device Control Plane & `ipkvm` `v0.9.1`

- [x] Task: Complete Phase 1 read-only hardware/stack audit on `RM1V2` (`RV1126BP`, SysVinit, Python 3.12 + Pillow + `aiohttp`, `/dev/shm/kvmd::ustreamer::jpeg`, `/dev/hidg0..2`, no `glatx` dongle).
- [x] Task: Author `agent-plane/` (`kvm-mode-ctl`, `agent-kvmd.py`, `agent-kvm`, `install.sh`, `rollback.sh`, `AGENT_KVM.md`, `test_agent_plane.py`).
- [x] Task: Add CapsLock guard, `wait-for-change --crop`, and `--record <dir>` to `ipkvm` `v0.9.1`.
- [x] Task: Deploy & verify `agent-plane/` live on `RM1V2` (HTTP `423` HID lock in `hybrid`, clean stop in `agent`, `ustreamer-dump` `dhash`/`dirty_rect`, `atx` `--force` gate, `human` restore).
- [x] Task: Extend `.github/workflows/lint.yml`, run all local gates, push, verify CI, rebuild local `ipkvm` `v0.9.1`, and refresh backups.
