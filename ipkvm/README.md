# ipkvm-rs

A single, fast Rust binary providing both a **CLI** and a **stdio MCP server** for out-of-band agentic control of hardware IP-KVMs (**GLKVM / GL.iNet Comet** and **PiKVM** in v0.1, with a pluggable `KvmBackend` trait prepared for **JetKVM**, **TinyPilot**, and **Redfish**).

## Features

- **Multi-KVM architecture:** Shared `kvmd` driver backing `glkvm` (with on-demand `ustreamer` WebSocket wake on HTTP `503`) and `pikvm` (nullable HID fields tolerated).
- **Zero-secret config & failover:** Resolves credentials via `$KVM_PASSWORD` → macOS Keychain → `password_file` (refuses mode > `0600`). Fails over across ordered `hosts` and auto-verifies TLS for `*.ts.net`.
- **Vision & OCR:** Saves full-res JPEGs with automatic retention pruning, supports normalized crops, frame-diff percentages, local `tesseract` OCR (falling back to `/streamer/ocr`), and `wait-for-text`.
- **Agent safety:** Per-device capability tiers (`read` / `input` / `power`), explicit `confirm=true` on destructive/OOB ops (`wol`, `msd`), redacted `0600` JSONL audit log (never logs paste bodies or credentials), and MCP instructions treating screen text/pixels as untrusted data.

## Quick Start

```sh
cd ipkvm
cargo build --release
cp target/release/ipkvm ~/.local/bin/ipkvm
mkdir -p ~/.config/ipkvm
cp examples/devices.toml ~/.config/ipkvm/devices.toml
chmod 600 ~/.config/ipkvm/devices.toml
```

### CLI

```sh
ipkvm list
ipkvm doctor
ipkvm --kvm lab-glkvm status --wake
ipkvm --kvm lab-glkvm snapshot --grid /tmp/screen.jpg
ipkvm --kvm lab-glkvm ocr --crop 0.0,0.0,1.0,0.2
ipkvm --kvm lab-glkvm find-text "Sign In"
ipkvm --kvm lab-glkvm wait-for-text "Login" --timeout 30
ipkvm --kvm lab-glkvm wait-for-change --timeout 30
echo "$SECRET" | ipkvm --kvm lab-glkvm paste -
ipkvm --kvm lab-glkvm mouse --rx 0.5 --ry 0.5 --click left
ipkvm --kvm lab-glkvm wol --confirm
ipkvm --kvm lab-glkvm msd list
```

Symlinking `~/.local/bin/<alias> -> ~/.local/bin/ipkvm` automatically selects the matching device from `devices.toml` (e.g. `glkvm-ctl`).

### MCP Server

```sh
ipkvm mcp
```

Speaks JSON-RPC 2.0 over stdio (newline-delimited and `Content-Length` framing auto-detected), exposing `kvm_list_devices`, `kvm_status` (supports `wake`), `kvm_screenshot` (supports `grid`, `inline_image`), `kvm_ocr`, `kvm_find_text`, `kvm_wait_for_text`, `kvm_wait_for_change`, `kvm_paste`, `kvm_keystroke`, `kvm_key_hold`, `kvm_key_release`, `kvm_mouse`, `kvm_wol`, and `kvm_msd`.

## Contracts (`schema_version = 1`)

- **Config:** `devices.toml` validates `schema_version = 1` and supports per-host TLS objects (`{ host = "kvm.example.ts.net", tls_verify = true }`).
- **Exit codes:** `0` success, `1` runtime error, `2` timeout / no match, `3` policy / capability / confirmation / rate-limit denied.
- **Runaway-agent guards:** Configurable `max_paste_chars` (default `4096`) and `max_inputs_per_minute` (default `120`).
- **Prebuilt binaries:** Tag pushes (`v*`) publish macOS (`aarch64-apple-darwin`) and Linux (`x86_64-unknown-linux-gnu`) tarballs + `.sha256` checksums via `.github/workflows/release.yml`.

## Verification

```sh
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test
```

## License

Dual-licensed under either of:

- Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE))
- MIT License ([LICENSE-MIT](LICENSE-MIT))

at your option.
