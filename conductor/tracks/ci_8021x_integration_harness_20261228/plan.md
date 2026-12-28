# Plan: Virtualized 802.1X + KVM Integration Harness (#8)

- [x] Task: Design FreeRADIUS + `hostapd` + `veth` netns topology and ephemeral test CA/certs (`testbed/8021x/`)
- [x] Task: Execute full wired `hostapd` + `wpa_supplicant` EAP-TLS handshake inside `run_8021x_e2e.sh`
- [x] Task: Add adversarial rogue-CN / evil-twin rejection (`domain_suffix_match`) and untrusted-CA rejection assertions
- [x] Task: Wire `lab-8021x` container execution directly into `.github/workflows/testbed-containers.yml`
