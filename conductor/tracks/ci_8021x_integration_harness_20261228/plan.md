# Plan: Virtualized 802.1X + KVM Integration Harness (#8)

- [x] Task: Design FreeRADIUS + `hostapd` + `veth` netns topology and ephemeral test CA/certs (`testbed/8021x/`)
- [ ] Task: Execute full `freeradius` + `hostapd` + `wpa_supplicant` EAP-TLS handshake, periodic re-auth, and dynamic VLAN check inside `run_8021x_e2e.sh`
- [ ] Task: Add adversarial rogue-CN / evil-twin rejection (`domain_suffix_match`) and expired-cert `rollback.sh` recovery assertions
- [ ] Task: Wire `lab-8021x` container execution directly into `.github/workflows/testbed-containers.yml`
