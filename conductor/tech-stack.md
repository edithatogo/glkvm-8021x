# Tech Stack — `glkvm-8021x`

- **Runtime:** POSIX `#!/bin/sh` (BusyBox `ash` on Buildroot `2024.02`, Linux `6.1.x` `aarch64`)
- **System tools:** `wpa_supplicant`, `wpa_cli`, `udhcpc`, `iw`, `ip`, `iptables`/`ip6tables`, optional `jq`
- **Testing & CI:** `sh -n`, `shellcheck -s sh`, `./test.sh` smoke test, GitHub Actions (`.github/workflows/lint.yml`, pinned `actions/checkout` SHA, `contents: read`)
- **Spec-driven tooling:** Conductor (`conductor-v0.4.1`, `.repo-tools/conductor`)
