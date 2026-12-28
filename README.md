# glkvm-8021x

Idempotent, fully reversible **WPA2/WPA3-Enterprise (802.1X / eduroam)** setup for **GL.iNet Comet IP KVMs** (Buildroot firmware, e.g. `RM1` / `RM10`), plus optional Wi-Fi hardening, a multi-KVM Rust CLI/MCP server (`ipkvm/`), an on-device dual-mode `agent-plane/`, an efficiency/fault benchmark suite (`bench/`), and multi-layer container/VM testbeds (`testbed/`).

## Why This Exists

Stock GL.iNet Comet firmware manages Wi-Fi with `connmand` + GL.iNet's `repeater` and `gl_kvm_monitor` daemons. On enterprise 802.1X networks such as `eduroam`, three stock behaviors cause repeated failures:

1. `repeater` forcibly disconnects 802.1X associations to jump to stronger PSK networks, and `gl_kvm_monitor` respawns both `connmand` and `repeater` if stopped.
2. ConnMan 1.44 ignores `Password=` in `/var/lib/connman/*.config` and requires `Passphrase=`.
3. One-shot `udhcpc -n -q` exits after obtaining a lease, so short enterprise leases (e.g. 30 minutes) silently expire without renewal.

`glkvm-8021x` isolates a standalone `wpa_supplicant` + persistent `udhcpc -b` + `wpa_cli -a` roam-renewal hook + cron watchdog in a persistent overlay directory (`/userdata/glkvm-8021x` if present, otherwise `/etc/kvmd/user/glkvm-8021x`), leaving stock files backed up with `cp -a`.

## Guardrails

- **Secrets hygiene:** `setup.sh` prompts for passwords with `stty -echo`, never writes credentials to shell history or stdout, and enforces `chmod 600` on `wpa_supplicant-8021x.conf`.
- **Reversible:** `apply.sh` takes a one-time baseline backup (`backups/.baseline_complete`) before changing anything; `rollback.sh` restores stock daemons and removes confirmation state.
- **Dead-man's switch:** When no wired `eth0` IPv4 address is detected, `apply.sh` arms a 120-second auto-rollback timer unless `/tmp/glkvm-8021x-confirm` is created.
- **Remote-safe hardening:** `harden.sh` is opt-in, uses a dedicated `KVM-WLAN-IN` chain on the Wi-Fi interface only (never changing default `INPUT` policy), avoids kernel `multiport` (often absent on Buildroot kernels), and refuses to disable SSH password auth unless `/root/.ssh/authorized_keys` is non-empty.

## Quick Start

Buildroot KVMs do not include `git`. Download the release archive or copy via `scp`:

```sh
curl -fsSL https://github.com/edithatogo/glkvm-8021x/archive/refs/tags/v1.1.0.tar.gz | tar -xz
cd glkvm-8021x-1.1.0
```

Then run as `root`:

```sh
# 1. Generate chmod 600 config (does NOT touch the live Wi-Fi radio)
./setup.sh

# 2. Apply with automatic 120s rollback if you are not on Ethernet
./apply.sh

# 3. Once you confirm SSH/Tailscale access works, cancel the dead-man's switch
touch /tmp/glkvm-8021x-confirm
```

To install boot persistence and the 2-minute watchdog cron:

```sh
cp S99glkvm-8021x /etc/kvmd/user/scripts/S99glkvm-8021x
chmod 700 /etc/kvmd/user/scripts/S99glkvm-8021x

# Optional hardening (review harden.sh first)
./harden.sh
```

Add the watchdog to `/etc/crontabs/root` (`chmod 600`):

```cron
*/2 * * * * /userdata/glkvm-8021x/watchdog.sh
```

## Rollback

```sh
/userdata/glkvm-8021x/rollback.sh
/userdata/glkvm-8021x/harden-rollback.sh
# Disable boot hook and cron watchdog if you want to revert permanently:
rm -f /etc/kvmd/user/scripts/S99glkvm-8021x
# Remove the watchdog.sh line from /etc/crontabs/root
```

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| `EAP-MSCHAPV2: error 691` | Wrong username/realm or password | Re-run `./setup.sh`; verify full identity format against a working device |
| TLS / certificate verification failure | Wrong `domain_suffix_match` | Match the RADIUS server cert SAN suffix (not always your email domain) |
| `ERROR: Configured ca_cert not found` | Missing CA bundle path | Check `/etc/ssl/certs/ca-certificates.crt` on the KVM before running `apply.sh` |
| Drops or fails silently | Association or DHCP issue | Inspect `/tmp/glkvm-8021x-apply.log` and `/tmp/glkvm-8021x-wpa.log` |

## Files

| File | Purpose |
|---|---|
| `setup.sh` | Interactive config generator (`stty -echo`, `chmod 600`, auto-detects interface & persistent dir) |
| `apply.sh` | Baseline backup, stop stock Wi-Fi managers, start `wpa_supplicant` + `udhcpc -b` + `wpa_cli -a`, 120s dead-man's switch |
| `rollback.sh` | Stop custom daemons, restore baseline backups, restart stock services |
| `wpa-action.sh` | Sends `SIGUSR1` to `udhcpc` on `CONNECTED` to renew immediately after roaming |
| `watchdog.sh` | Cron health check: rotates log, restarts dead daemons, rolls back after 2 consecutive no-IP checks |
| `S99glkvm-8021x` | Boot hook for `/etc/kvmd/user/scripts/` with scan-race retries, 3-strike boot-loop guard, and atomic stale loopback DNS cleanup (`strip_loopback_dns`) |
| `harden.sh` / `harden-rollback.sh` | Optional `KVM-WLAN-IN` firewall, key-only dropbear (if `authorized_keys` exists), disable `gl-cloud` and `ttyd` |
| `agent-plane/` | Opt-in dual-mode on-device control plane (`human` / `hybrid` / `agent`) using Python 3.12, Pillow, `aiohttp`, Unix socket (`0600`), `O_NOFOLLOW` writes, constant-time bearer auth, and watchdog TTL auto-revert |
| `ipkvm/` | Rust (edition 2024, `unsafe_code = "forbid"`, `MIT OR Apache-2.0`) CLI & stdio MCP server supporting 6 backends (`glkvm`, `pikvm`, `blikvm`, `jetkvm`, `nanokvm`, `tinypilot`), pure-Rust SHA-256 TLS pinning, `Policy::none()` redirect refusal, and `Zeroizing<String>` credentials |
| `bench/` | Tier A/B + beyond-frontier efficiency benchmark: glass-to-glass stage breakdown, `tc`/netem & 802.1X fault matrix, `p50`–`p99.9` thermal/RSS/FD soak, 6-scene corpus, sanitized cross-device baselines (`rm1v2`, `pikvm-sim`, `nanokvm-sim`), opt-in chaos/MTTR, and default-off `syslog`/OTLP hooks |
| `testbed/` | Layer 1A 6-KVM simulator containers + 802.1X EAP-TLS netns lab, Layer 1B SHA256-verified pinned upstream contract containers + `glkvm-agent` E2E, and Layer 2 Lima/QEMU virtual hardware lab (`v4l2loopback`, `dummy_hcd`/`configfs`, `mac80211_hwsim`, `tc netem`) |
| `scripts/` | Deterministic tarball builder (`deterministic_tar.py`), CycloneDX 1.5 SBOM generator (`generate_sbom.py`), F05 release contract generator (`generate_f05_contract.py`), and Python AST mutation runner (`py_mutants.py`) |
| `docs/` | [THREAT_MODEL.md](docs/THREAT_MODEL.md), [RELEASE_VERIFICATION.md](docs/RELEASE_VERIFICATION.md), [TPM_PKCS11.md](docs/TPM_PKCS11.md), and [docs/upstream/](docs/upstream/README.md) (narrow upstream contracts & live `gl-inet/glkvm` issue/PR links) |
| `conductor/` | Spec/plan/track registry (`18` tracks) cross-referencing GitHub issues and upstream submissions |

## Testing, Security & CI

Every shell script is POSIX `#!/bin/sh`, validated by `./test.sh` (syntax check, `shellcheck -s sh`, smoke, and fault-injection tests). Across `.github/workflows/`, CI runs:

- **Lint, types & privacy:** `lint.yml` (`shfmt`, `shellcheck`, `ruff`, Astral `ty`), `privacy-secrets.yml`, `zizmor.yml`.
- **Rust quality & assurance:** `rust.yml` (`fmt`, `clippy`, `test`, `cargo-audit`, `cargo-deny`, MSRV `1.85`, Miri), `coverage.yml` (`cargo-llvm-cov` + `coverage==7.18.1` + Codecov), `mutants.yml` (`cargo-mutants` + `py_mutants.py`), `cflite.yml` (ClusterFuzzLite ASan+LSan fuzzing with seed corpora).
- **SAST & supply chain:** `codeql.yml`, `opengrep.yml`, `container-scan.yml` (Trivy), `supply-chain-rust.yml` (`cargo-geiger`), `scorecard.yml` (OpenSSF Scorecard), `release.yml` (reproducible tarballs, CycloneDX 1.5 SBOM, F05 contract, Sigstore provenance attestation).
- **Multi-KVM testbeds:** `testbed-containers.yml` (Layer 1A 6-KVM simulator + `glkvm-agent` E2E + 802.1X netns lab), `testbed-upstream.yml` (Tier 1B pinned upstream contract containers for all 6 KVMs), `testbed-vm.yml` (Layer 2 HID/netem/802.1X smoke + nested-KVM QEMU VM).

## Documentation

- [CHANGELOG.md](CHANGELOG.md) — release history (`v0.1.0` through `v1.1.0`).
- [SECURITY.md](SECURITY.md) — vulnerability reporting & security policy.
- [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) — trust boundaries & mitigations.
- [docs/RELEASE_VERIFICATION.md](docs/RELEASE_VERIFICATION.md) — verifying release checksums, SBOM, F05 contract, and Sigstore attestations.
- [docs/TPM_PKCS11.md](docs/TPM_PKCS11.md) — optional TPM/PKCS#11 key storage notes.
- [docs/upstream/README.md](docs/upstream/README.md) — upstream issue/PR contracts across all 6 KVM platforms.

## License

MIT
