# Upstream Proposals: `gl-inet/glkvm`

## Proposal 1 — Stale ConnMan Loopback DNS Cleanup After 802.1X Switchover
- **Status:** Submitted — Issue [`gl-inet/glkvm#185`](https://github.com/gl-inet/glkvm/issues/185), PR [`gl-inet/glkvm#186`](https://github.com/gl-inet/glkvm/pull/186). Hardware-verified on `kitchen-kvm` (`d0ae481`, SSH banner timeout dropped from ~11s to ~1.59s).
- **Narrow Issue Title:** `contrib/8021x: stale ConnMan 127.0.0.1/::1 entries in /etc/resolv.conf stall DNS after wpa_supplicant switchover`
- **Narrow PR Scope:** Single-purpose helper (`contrib/8021x-dns-cleanup/strip-loopback-dns.sh`) using atomic temp-file + `mv` to remove stale `127.0.0.1`/`::1` lines left by stopped `connmand` so libc `MAXNS=3` does not block DHCP-supplied nameservers.
- **Verification:** `sh -n`, `shellcheck -s sh`, `shfmt -d -i 2`, `./contrib/8021x-dns-cleanup/test.sh`, and live post-reboot reconnect test on `kitchen-kvm`.

## Proposal 2 — Opt-in Dual-Mode `agent-plane` Headless Control Plane
- **Status:** Submitted — Issue [`gl-inet/glkvm#187`](https://github.com/gl-inet/glkvm/issues/187), PR [`gl-inet/glkvm#188`](https://github.com/gl-inet/glkvm/pull/188). Hardware-verified on `nas-kvm` (`10/10` live unit+E2E tests, `/health` `5.20 ms` avg, `screen --wake` verified, `human` mode zero regression).
- **Narrow Issue Title:** `contrib: opt-in dual-mode agent-plane (human / hybrid / agent) for low-latency automation`
- **Narrow PR Scope:** Self-contained opt-in directory (`contrib/agent-plane/`: `agent-kvmd.py`, `agent-kvm`, `kvm-mode-ctl`, `install.sh`, `rollback.sh`, tests, and docs) with zero impact on stock `HUMAN` mode, Unix socket `0600`, `O_NOFOLLOW` writes, constant-time bearer auth, and watchdog TTL auto-revert.
- **Verification:** `agent-plane/test_agent_plane.py`, `agent-plane/test_fuzz_parsers.py`, `sh -n`, `shellcheck -s sh`, and live `nas-kvm` verification.
