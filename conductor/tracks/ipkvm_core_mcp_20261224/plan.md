# Plan: `ipkvm-rs` Core CLI & MCP Server (`ipkvm/`)

## Phase 1: Crate Setup & Core Modules
- [x] Task: Create `ipkvm/Cargo.toml` (`MIT OR Apache-2.0`), `src/lib.rs`, `src/config.rs`, `src/creds.rs`, `src/coords.rs`, `src/policy.rs`, `src/vision.rs`.
- [x] Task: Implement pluggable `KvmBackend` trait (`src/drivers/mod.rs`) and shared `kvmd` driver (`src/drivers/kvmd.rs`) with failover and GLKVM WS wake.
- [x] Task: Implement stdio MCP server (`src/mcp.rs`) and unified `clap` CLI (`src/main.rs`).

## Phase 2: Tests, Docs & CI
- [x] Task: Add unit and integration tests (`tests/integration.rs`) covering config/creds, coords, policy/audit redaction, vision/diff/pruning, mock HTTP/WS failover + `503` wake, PiKVM nullable HID, reserved drivers, and MCP stdio E2E.
- [x] Task: Add `ipkvm/README.md`, `LICENSE-MIT`, `LICENSE-APACHE`, and pinned `.github/workflows/rust.yml`.
- [x] Task: Pass `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test`, root `./test.sh`, and secrets grep.

## Phase 3: Local Install, Smoke Tests & Publish
- [x] Task: Push `ipkvm/` into `edithatogo/glkvm-8021x` (no new repo sprawl) and verify CI runs (`lint.yml`, `rust.yml`, `privacy-secrets.yml`).
- [x] Task: Build release binary, install `~/.local/bin/ipkvm`, back up `glkvm-ctl` to `glkvm-ctl.py.bak`, create symlinks, and configure local private `~/.config/ipkvm/devices.toml` (`0600`).
- [x] Task: Run live read-only smoke tests against `nas-kvm` and `kitchen-kvm` and update `glkvm` `SKILL.md`.
