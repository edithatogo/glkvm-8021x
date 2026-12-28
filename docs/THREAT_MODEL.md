# Threat Model — `glkvm-8021x` & `ipkvm`

## Trust Boundaries

```text
LLM Agent / CLI User
  │  (MCP stdio JSON-RPC, 4 MiB frame cap, policy & capability gates)
  ▼
ipkvm (Rust, unsafe_code = "forbid", Zeroizing<String> creds)
  │  (HTTPS / WSS; no HTTP redirects; .ts.net TLS verify; optional tls_pin_sha256)
  ▼
Tailscale / LAN Network  ◄──►  802.1X Wi-Fi (wpa_supplicant + domain_suffix_match)
  │
  ▼
KVM Host (GLKVM / PiKVM / BliKVM / JetKVM / NanoKVM / TinyPilot)
  ├─ agent-kvmd.py (Unix sock 0660 / Bearer token constant-time, O_NOFOLLOW writes)
  ├─ kvmd / ustreamer (HDMI capture & USB HID gadget)
  └─ Target Host (HDMI out, USB HID keyboard/mouse/MSD)
```

## Key Threats, Mitigations & Verification

| Threat | Mitigation | Verification |
| --- | --- | --- |
| **HTTP redirect credential exfiltration** (`X-KVMD-Passwd` / `Bearer`) | `reqwest::redirect::Policy::none()` across all 4 drivers (`kvmd`, `tinypilot`, `nanokvm`, `jetkvm`) | `drivers_refuse_http_redirects_without_leaking_credentials` in `ipkvm/tests/conformance.rs` |
| **In-memory credential persistence** | `Zeroizing<String>` end-to-end from `creds.rs` through `main.rs`/`mcp.rs` into all drivers | `creds.rs` unit/integration tests + type signatures |
| **Symlink / TOCTOU file overwrite or secret read** | `O_NOFOLLOW` + regular-file `fstat` in `creds.rs`; `write_bytes_nofollow` (`O_NOFOLLOW`, `0o600`) in `agent-kvmd.py`; `atomic_write` in `apply.sh`/`harden.sh` | `rejects_symlink_secret_file`, `test_write_bytes_nofollow_rejects_symlink`, `./test.sh` |
| **Evil-twin / rogue 802.1X RADIUS server** | Mandatory `domain_suffix_match` + `ca_cert` fail-fast in `apply.sh`; boot-loop rollback guard (`BOOT_FAIL_MAX=3`) in `S99glkvm-8021x` | `./test.sh` fault-injection tests; `testbed/8021x/` harness |
| **Malicious MCP / OCR / crop / TSV inputs** | `MAX_MCP_FRAME_BYTES = 4 MiB`, `is_finite()` checks, `saturating_add`, percent-encoded kvmd queries, allowlisted mouse/ATX actions | `fuzz_smoke.rs`, `ipkvm/fuzz/` (ASan+UBSan), `proptest_invariants.rs`, `test_fuzz_parsers.py` |
| **Supply-chain compromise (CI / containers)** | Commit-SHA-pinned GitHub Actions, digest-pinned Docker base images, `--require-hashes` pip installs, `harden-runner` egress auditing, CycloneDX SBOM + Sigstore attestations, `cargo-deny`, `cargo-audit`, Scorecard, zizmor | `.github/workflows/*.yml`, `docs/RELEASE_VERIFICATION.md` |
| **Remote device lockout** | Dead-man's switch in `apply.sh`, watchdog TTL revert in `kvm-mode-ctl`, 3-strike boot-loop rollback, `KVM-WLAN-IN` Wi-Fi firewall | `test_kvm_mode_ctl_watchdog_auto_reverts`, `./test.sh` |

## Residual Gaps (Tracked in `security_supermax_defense_20261228`)
- Runtime rustls SPKI/DER pin verifier for `tls_pin_sha256` on self-signed LAN hosts (config validation is live; TLS handshake pinning is next).
- Container vulnerability scanning (Trivy/Grype), OpenGrep SARIF, and OCR prompt-injection adversarial tests.
