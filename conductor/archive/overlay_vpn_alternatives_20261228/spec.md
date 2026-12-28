# Specification: Overlay-Agnostic Remote Access & Tailscale Alternatives

## Overview
Planned roadmap track (do not implement yet). Keep `agent-kvmd --bind` and `ipkvm` overlay-agnostic (private interface / HTTPS URL / mTLS or token auth) and document/verify Tailscale alternatives across the 6 supported IP-KVMs without bundling VPN daemons.

## Scope
- **Headscale:** `--login-server` configuration notes across all 6 IP-KVMs and reconnect checks.
- **NetBird:** Official PiKVM setup (`docs.pikvm.org/netbird`), native BliKVM / newer GL.iNet Comet firmware support, and community ARM/BusyBox patterns (JetKVM, NanoKVM).
- **ZeroTier:** Native GL.iNet Comet / BliKVM configuration and persistent PiKVM setup (`/var/lib/zerotier-one`, `/dev/net/tun`).
- **Octelium:** Upstream L7 ZTNA gateway/reverse-proxy deployment in front of IP-KVMs (not on-device installation on constrained BusyBox/RV1126 hardware).

## Out of Scope
- Implementing or bundling VPN clients/daemons in this repository.
