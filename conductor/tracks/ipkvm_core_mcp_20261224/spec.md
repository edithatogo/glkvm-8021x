# Spec: `ipkvm-rs` Core CLI & MCP Server (`ipkvm_core_mcp_20261224`)

## Overview
Build a single Rust binary (`ipkvm`) supporting GLKVM and PiKVM via a shared `kvmd` driver behind a pluggable `KvmBackend` trait, with reserved extension variants for JetKVM, TinyPilot, and Redfish.

## Functional Requirements
- **Config & Device Selection:** Load `~/.config/ipkvm/devices.toml` (with built-in defaults optional) and match device by `--kvm <id>` or `argv[0]` alias.
- **Credentials:** Resolve `$KVM_PASSWORD` → macOS Keychain → `password_file` (refused if mode & `0o077 != 0`).
- **Transport:** Multi-host failover across ordered `hosts`; auto-verify TLS for `*.ts.net` unless explicitly overridden; support `http://` for local mock testing; wake GLKVM `ustreamer` via `wss://<host>/api/ws?stream=1` on HTTP `503`.
- **Vision & OCR:** Save full-res JPEG to `output_dir`, prune beyond `keep_screenshots`, crop normalized regions, compute `frame_diff_pct`, run local `tesseract` (falling back to `/streamer/ocr`), and poll `wait_for_text` / `wait_for_change`.
- **Policy & Audit:** Enforce per-device `read` / `input` / `power` capabilities, require `confirm=true` for `wol`/`msd`, and append redacted metadata to `audit.jsonl` (`0600`).
- **CLI & MCP:** Backwards-compatible `glkvm-ctl` CLI commands plus `list`, `paste -`, `mouse --rx --ry --click --clicks --scroll`, `key-hold`, `key-release`, `wait-for-text`, `wol`, `msd`, and stdio MCP (`kvm_list_devices`, `kvm_status`, `kvm_screenshot`, `kvm_ocr`, `kvm_wait_for_text`, `kvm_paste`, `kvm_keystroke`, `kvm_key_hold`, `kvm_key_release`, `kvm_mouse`, `kvm_wol`, `kvm_msd`).

## Acceptance Criteria
- `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, and `cargo test` all pass.
- Unit + integration tests verify failover, `503` WS wake, PiKVM nullable HID fields, reserved backend error, `0600` credential rejection, coordinate math, capability/`confirm` denial, audit redaction, screenshot pruning, frame diff, and MCP stdio E2E.
- Zero personal identifiers, IPs, hostnames, or secrets committed.
