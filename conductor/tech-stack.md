# Tech Stack — `glkvm-8021x`

- **Runtime:** POSIX `#!/bin/sh` (BusyBox `ash` on Buildroot `2024.02`, Linux `6.1.x` `aarch64`)
- **System tools:** `wpa_supplicant`, `wpa_cli`, `udhcpc`, `iw`, `ip`, `iptables`/`ip6tables`, optional `jq`
- **Testing & CI:** `sh -n`, `shellcheck -s sh`, `./test.sh` smoke test, GitHub Actions (`.github/workflows/lint.yml`, pinned `actions/checkout` SHA, `contents: read`)
- **Spec-driven tooling:** Conductor (`conductor-v0.4.1`, `.repo-tools/conductor`)
- **Public checks (26 December 2026)** Shared privacy and conflict observation
  use pinned workflows on standard Ubuntu runners. Privacy scans full Git
  history on each change and weekly on Saturday at 13:13 UTC. The observer
  follows Lint & Smoke Test completion, pushes to main, manual requests and
  a daily sweep. Neither workflow changes device dependencies.
- **Agentic CLI/MCP (`ipkvm/`):** Rust (2021 edition), `clap`, `reqwest` blocking (`rustls` + `aws_lc_rs`), `tungstenite` (WebSocket encoder wake), `image`, optional local `tesseract` OCR, hand-rolled stdio JSON-RPC 2.0 MCP; dual-licensed `MIT OR Apache-2.0`. CI runs via `.github/workflows/rust.yml`.
- **On-device dual-mode plane (`agent-plane/`):** POSIX `sh` (`kvm-mode-ctl` + Nginx regex HID write-lock + cron dead-man's switch) and stock Buildroot Python 3.12 (`PIL`, `aiohttp`, `ustreamer-dump` shared memory sink).
