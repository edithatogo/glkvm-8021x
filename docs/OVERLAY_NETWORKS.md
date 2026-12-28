# Overlay-agnostic remote access

The control plane never bundles or requires a VPN daemon. `agent-kvmd --bind IP:PORT` accepts any
loopback, private, link-local, or CGNAT (`100.64.0.0/10`) IP literal and refuses wildcard or public
addresses, so any overlay works. Always keep the bearer token enabled.

| Overlay | GLKVM | PiKVM | JetKVM | NanoKVM | TinyPilot | BliKVM | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tailscale | native | official docs | native | native | native | native | CGNAT `100.64/10` |
| Headscale | `--login-server` | `--login-server` | custom | flag tweak | `--login-server` | `--login-server` | reuses Tailscale client |
| NetBird | newer firmware / manual ARM | official docs | community binary | community | manual | native | CGNAT range |
| ZeroTier | native | community (`/dev/net/tun`, persistent `/var/lib/zerotier-one`) | no UI | no UI | manual | native | managed private subnet |
| Octelium | gateway only | gateway only | gateway only | gateway only | gateway only | gateway only | run as L7 ZTNA proxy in front of the KVM, not on-device |

Support status is from vendor docs and community reports as of 2026-12 and varies by firmware; it was not
live-tested here. Benchmarks record the overlay with `run_bench.py --overlay <lan|tailscale|headscale|netbird|zerotier|octelium_gateway>`.
