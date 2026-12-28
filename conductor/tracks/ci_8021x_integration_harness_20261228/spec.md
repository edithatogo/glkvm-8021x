# Spec: Virtualized 802.1X + KVM Integration Harness

## Linked GitHub Items
- Issue [#8](https://github.com/edithatogo/glkvm-8021x/issues/8)

## Scope & Acceptance Criteria
- Stand up a container/netns-based CI harness using FreeRADIUS, `hostapd`, and `veth` pairs.
- Exercise `setup.sh`, `apply.sh`, `wpa-action.sh`, `watchdog.sh`, and `rollback.sh` across initial EAP-TLS auth, periodic re-auth, dynamic VLAN assignment, and certificate-expiry failure/recovery.
- **Scope boundary:** Owns pass/fail correctness harness in CI; loaded performance and fault-matrix measurements live in [#14](https://github.com/edithatogo/glkvm-8021x/issues/14) (`bench_beyond_frontier_20261228`).
