# Upstream Draft: `gl-inet/glkvm`

## Proposal 1 — Stale ConnMan Loopback DNS Cleanup After 802.1X Switchover
- **Status:** Hardware-verified on `kitchen-kvm` (`d0ae481`, SSH banner timeout dropped from ~11s to ~1.59s).
- **Narrow Issue Title:** `802.1X / custom wpa_supplicant: stale connmand 127.0.0.1/::1 entries in /etc/resolv.conf stall DNS`
- **Narrow PR Scope:** Single-purpose helper (`strip_loopback_dns`) using atomic temp-file + `mv` to remove stale `127.0.0.1`/`::1` lines left by stopped `connmand` so libc `MAXNS=3` does not block DHCP-supplied nameservers.
- **Verification:** `sh -n`, `shellcheck -s sh`, `./test.sh` fault-injection case, and live post-reboot reconnect test on `kitchen-kvm`.

## Proposal 2 — Opt-in Dual-Mode `agent-plane` Headless Control Plane
- **Status:** Hardware-verified on `nas-kvm` (`10/10` live unit+E2E tests, `/health` `5.20 ms` avg, `screen --wake` verified, `human` mode zero regression).
- **Narrow Issue Title:** `Feature: optional headless agent-plane mode (human / hybrid / agent) for low-latency automation`
- **Narrow PR Scope:** Self-contained opt-in directory (`agent-kvmd.py`, `agent-kvm`, `kvm-mode-ctl`) with zero impact on stock `HUMAN` mode, Unix socket `0600`, `O_NOFOLLOW` writes, constant-time bearer auth, and watchdog TTL auto-revert.
- **Verification:** `agent-plane/test_agent_plane.py`, `agent-plane/test_fuzz_parsers.py`, `opengrep` 0 findings, and live `nas-kvm` verification.
