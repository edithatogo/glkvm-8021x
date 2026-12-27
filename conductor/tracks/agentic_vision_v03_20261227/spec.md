# Spec: Agentic Vision, Wake, Diagnostics & Hardening (`v0.3.0`)

## Overview
Upgrade `ipkvm` (`ipkvm/`) and device scripts for reliable, low-token agentic computer use without adding any new daemons on the KVMs.

## Functional Requirements
- **`find-text` (CLI + MCP):** Tesseract TSV bounding boxes mapped to normalized full-screen `(rx, ry, rw, rh)` coordinates, with optional `--click` / `click`.
- **`snapshot --grid` (CLI + MCP):** Subtle `0.1..0.9` cyan coordinate grid and labels rendered onto saved JPEGs.
- **`wait-for-change` (CLI + MCP):** Frame-diff polling until change >= `min_diff_pct` and optional settle (`<0.5%` for 2 consecutive ticks).
- **`status --wake` (CLI + MCP):** Wakes idle GLKVM `ustreamer` when initial status reports `null` HDMI/resolution.
- **MCP `inline_image: true`:** Optional downscaled base64 JPEG image block returned alongside file path on `kvm_screenshot`.
- **`doctor` (CLI):** Checks config mode (`0600`), `tesseract`, credential resolution, HTTPS/TLS status, `hid_connected`, and non-interactive SSH connectivity.
- **Script hardening:** Keep `renew-tls.sh` resilient against stale gateway DNS entries and anchor `dropbear` `pgrep` in `harden.sh`.
