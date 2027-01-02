# glkvm-8021x

[![fair-software.eu](https://img.shields.io/badge/fair--software.eu-%E2%97%8F%20%20%E2%97%8F%20%20%E2%97%8F%20%20%E2%97%8F%20%20%E2%97%8B-yellow)](https://fair-software.eu)

**Multi-KVM agentic control plane and reversible 802.1X / eduroam toolkit for hardware IP-KVMs.**

Originally created to make **GL.iNet Comet IP-KVMs** (Buildroot firmware, e.g. `RM1` / `RM10`) reliable on enterprise WPA2/WPA3-Enterprise (`eduroam`) Wi-Fi, this repository now houses five integrated components:

| Component | Path | What It Does |
| --- | --- | --- |
| **Rust CLI & MCP Server** | [`ipkvm/`](ipkvm/) | Out-of-band agentic control across **6 IP-KVM backends** (`glkvm`, `pikvm`, `blikvm`, `jetkvm`, `nanokvm`, `tinypilot`), vision/OCR/diff tools, capability policy, and stdio MCP server |
| **Dual-Mode Agent Plane** | [`agent-plane/`](agent-plane/) | Opt-in on-device control plane (`human` / `hybrid` / `agent` modes) for GL.iNet Comet with `/health` reads, `screen --wake`, and watchdog transition requests; actual recovery requires observation |
| **802.1X / eduroam Toolkit** | root (`*.sh`, `S99glkvm-8021x`) | Idempotent, reversible standalone `wpa_supplicant` + persistent `udhcpc -b` + roam hook + watchdog + optional Wi-Fi hardening |
| **Efficiency & Fault Benchmarks** | [`bench/`](bench/) | Tier A/B + beyond-frontier glass-to-glass latency, `tc`/netem & 802.1X fault matrices, `p50`–`p99.9` soak tests, 6-scene corpus, chaos/MTTR, and sanitized cross-device baselines |
| **Multi-Layer Testbeds** | [`testbed/`](testbed/) | Layer 1A 6-KVM simulator + 802.1X EAP-TLS netns lab, Layer 1B SHA256-verified pinned upstream contract containers, and Layer 2 Lima/QEMU virtual hardware VM |

## Qualification status — 29 December 2026

The repository contains implemented tooling and an expanded qualification plan.
The plan preserves the distinction between published artifacts, executed tests
and physical-device acceptance.

| Area | Current state and next qualification |
| --- | --- |
| Host distribution | v1.1.0 published Linux x86-64 GNU and macOS ARM64 archives. Eight primary targets now have received native build and bounded metadata-contract evidence. Minimum runtime, package lifecycle and production support remain unqualified; the additional targets are not released. |
| CLI/MCP contract | The runtime advertises legacy MCP `2024-11-05`; the shared device-list contract is received and one official-client metadata probe passed locally. Modern MCP `2026-07-28`, remaining operations and full interoperability qualification remain pending. |
| Release evidence | The existing `.f05.json` is a legacy local release manifest. Full Repository Standards F05 qualification, complete target/artifact binding and independently verified builder/provenance evidence remain open. |
| Reproducibility | Deterministic archive packaging is implemented. Independent binary reproducibility and an assurance-level claim require their own evidence. |
| Appliance support | The optional on-device plane currently targets Comet/Buildroot. Other Linux adapters, firmware-bound recovery and host-platform acceptance have separate requirements. |

Planning authority: [requirements](conductor/requirements.md),
[Mermaid design](conductor/design.md), [readiness](conductor/readiness.json),
[platform registry](conductor/platform-targets.json) and
[Conductor tracks](conductor/tracks.md).
Detailed assessments: [maturity](docs/MATURITY.md),
[platform support](docs/PLATFORM_SUPPORT.md),
[matched CLI/MCP contract](docs/CLI_MCP_CONTRACT.md) and
[Repository Standards gaps](docs/REPOSITORY_STANDARDS_GAP.md).

---

## 1. Rust CLI & MCP Server (`ipkvm/`)

Single Rust binary (**edition 2024**, `unsafe_code = "forbid"`, dual-licensed **`MIT OR Apache-2.0`**) supporting **GLKVM**, **PiKVM**, **BliKVM**, **JetKVM**, **NanoKVM**, and **TinyPilot**.

### Install (Prebuilt `v1.1.0` or Source)

Prebuilt tarballs for **macOS (`aarch64-apple-darwin`)** and **Linux (`x86_64-unknown-linux-gnu`)** are published on [Releases](https://github.com/edithatogo/glkvm-8021x/releases/tag/v1.1.0) alongside `.sha256` checksums, a CycloneDX 1.5 source-lock inventory (`ipkvm-v1.1.0.cdx.json`) and the legacy local release manifest (`ipkvm-v1.1.0.f05.json`). The release workflow emits build-provenance attestations; verification and qualification boundaries are described in [docs/RELEASE_VERIFICATION.md](docs/RELEASE_VERIFICATION.md).

```sh
cd ipkvm && cargo build --release
rm -f ~/.local/bin/ipkvm && cp target/release/ipkvm ~/.local/bin/ipkvm
mkdir -p ~/.config/ipkvm && cp examples/devices.toml ~/.config/ipkvm/devices.toml
chmod 600 ~/.config/ipkvm/devices.toml
```

### Usage

```sh
ipkvm list
ipkvm doctor
ipkvm --kvm lab-glkvm status --wake
ipkvm --kvm lab-glkvm snapshot --grid /tmp/screen.jpg
ipkvm --kvm lab-glkvm find-text "Sign In"
ipkvm --kvm lab-glkvm wait-for-change --timeout 30
ipkvm mcp   # stdio JSON-RPC 2.0 MCP server
```

### Security Invariants

- Credentials resolved via `$KVM_PASSWORD` → macOS Keychain → `0600` `password_file` (refuses symlinks via `O_NOFOLLOW`/`fstat`), wiped in memory with `Zeroizing<String>`.
- HTTP redirect refusal (`Policy::none()`), pure-Rust FIPS 180-4 SHA-256 certificate pinning (`tls_pin_sha256`), capability tiers (`read` / `input` / `power`), explicit `confirm=true` on destructive ops, redacted `0600` JSONL audit log, `4 MiB` MCP frame cap, and paste/rate limits.
- Full reference: [ipkvm/README.md](ipkvm/README.md) and [ipkvm/SECURITY.md](ipkvm/SECURITY.md).

---

## 2. Dual-Mode On-Device Agent Plane (`agent-plane/`)

Opt-in control plane running alongside the stock GL.iNet Comet web UI without replacing human-facing WebRTC/MJPEG, HID, or ATX controls:

- **Modes (`kvm-mode-ctl`):** `human` (stock default), `hybrid` (throttled human watch + agent primary HID), `agent` (headless, low-overhead capture with watchdog TTL auto-revert to `human`).
- **Daemon & CLI:** `agent-kvmd.py` (`0600` Unix socket, constant-time bearer auth on TCP, canonical `/tmp/` containment, `O_NOFOLLOW` writes, fast `/health` reads, `screen --wake` via `/ws?stream=1`) and `agent-kvm` (`--json` output, `--force` gate on destructive ATX actions).
- **Tests:** `agent-plane/test_agent_plane.py` (including full `aiohttp` + `Pillow` Unix-socket E2E inside `testbed/upstream/glkvm-agent/` with hash-pinned `requirements.txt`) and `agent-plane/test_fuzz_parsers.py`.
- Full reference: [agent-plane/AGENT_KVM.md](agent-plane/AGENT_KVM.md).

---

## 3. Reversible 802.1X / eduroam Toolkit (GL.iNet Comet)

Stock GL.iNet Comet firmware (`connmand` + `repeater` + `gl_kvm_monitor`) fails on enterprise 802.1X networks because `repeater` drops 802.1X associations for stronger PSK networks, ConnMan 1.44 ignores `Password=` (requires `Passphrase=`), and one-shot `udhcpc -n -q` exits without renewing short leases.

This toolkit isolates a standalone `wpa_supplicant` + persistent `udhcpc -b` + `wpa_cli -a` roam hook + cron watchdog in a persistent overlay directory (`/userdata/glkvm-8021x` or `/etc/kvmd/user/glkvm-8021x`), keeping stock files backed up with `cp -a`.

> **OS compatibility:** Unlike `ipkvm/` (which supports 6 IP-KVM backends), this root 802.1X toolkit targets **GL.iNet Comet / Buildroot only** — it assumes GL.iNet `/etc/init.d/S*` scripts (`S45connman`, `S80repeater`, `S99gl_kvm_monitor`), `connman`, and `udhcpc`. PiKVM (Arch ARM), TinyPilot, and BliKVM (Debian/Raspbian) use `systemd` (`NetworkManager` / `systemd-networkd` / `wpa_supplicant@`), and base JetKVM/NanoKVM units are typically Ethernet-only. The `wpa_supplicant-8021x.conf` generation, `domain_suffix_match` pinning, and dead-man's-switch / watchdog patterns are portable if you adapt the init hooks.

### Guardrails

- **Secrets hygiene:** `setup.sh` uses `stty -echo`, never echoes secrets or writes them to shell history, and enforces `chmod 600` on `wpa_supplicant-8021x.conf`.
- **Reversible:** `apply.sh` creates a one-time baseline backup (`backups/.baseline_complete`); `rollback.sh` restores stock daemons.
- **Dead-man's switch:** Auto-reverts after 120s when no wired `eth0` IPv4 address is present unless `/tmp/glkvm-8021x-confirm` is created.
- **Remote-safe hardening:** `harden.sh` is opt-in, uses a dedicated `KVM-WLAN-IN` chain on Wi-Fi only (no `multiport`), and refuses to disable SSH password auth without a non-empty `/root/.ssh/authorized_keys`.

### Quick Start (on the KVM as `root`)

```sh
curl -fsSL https://github.com/edithatogo/glkvm-8021x/archive/refs/tags/v1.1.0.tar.gz | tar -xz
cd glkvm-8021x-1.1.0
./setup.sh                          # 1. Generate chmod 600 config (read-only on radio)
./apply.sh                          # 2. Apply with 120s auto-rollback if not on Ethernet
touch /tmp/glkvm-8021x-confirm      # 3. Cancel dead-man's switch once SSH/Tailscale works
```

Boot persistence & optional hardening:

```sh
cp S99glkvm-8021x /etc/kvmd/user/scripts/S99glkvm-8021x && chmod 700 /etc/kvmd/user/scripts/S99glkvm-8021x
./harden.sh   # optional — review first
# Add to /etc/crontabs/root (chmod 600):
# */2 * * * * /userdata/glkvm-8021x/watchdog.sh
```

Rollback:

```sh
/userdata/glkvm-8021x/rollback.sh
/userdata/glkvm-8021x/harden-rollback.sh
rm -f /etc/kvmd/user/scripts/S99glkvm-8021x
```

| Script | Purpose |
| --- | --- |
| `setup.sh` / `config.env.example` | Interactive `chmod 600` config generator |
| `apply.sh` / `rollback.sh` | Backup, stop stock Wi-Fi managers, start `wpa_supplicant` + `udhcpc -b` + `wpa_cli -a`, 120s dead-man's switch / restore |
| `wpa-action.sh` | Sends `SIGUSR1` to `udhcpc` on `CONNECTED` to renew immediately after roaming |
| `watchdog.sh` | Cron health check: rotates logs, restarts dead daemons, rolls back after 2 failed no-IP checks |
| `S99glkvm-8021x` | Boot hook with scan-race retries, 3-strike boot-loop guard, and atomic stale loopback DNS cleanup (`strip_loopback_dns`) |
| `harden.sh` / `harden-rollback.sh` | Opt-in `KVM-WLAN-IN` firewall, key-only dropbear, disable `gl-cloud` & `ttyd` |

| Symptom | Likely Cause | Fix |
| --- | --- | --- |
| `EAP-MSCHAPV2: error 691` | Wrong username/realm or password | Re-run `./setup.sh`; verify full identity format |
| TLS / cert verification failure | Wrong `domain_suffix_match` | Match the RADIUS server cert SAN suffix |
| `ERROR: Configured ca_cert not found` | Missing CA bundle path | Check `/etc/ssl/certs/ca-certificates.crt` on the KVM |
| Drops or fails silently | Association or DHCP issue | Inspect `/tmp/glkvm-8021x-apply.log` and `/tmp/glkvm-8021x-wpa.log` |

---

## 4. Benchmarks (`bench/`) & Multi-KVM Testbeds (`testbed/`)

- **Benchmarks ([bench/README.md](bench/README.md)):**
  - `tier_a.py` / `tier_b.py` (mode sweeps & controlled 5-step UI task), `metrics.py` (`p50`–`p99.9` & glass-to-glass breakdown with missing-timestamp support), `fault_chaos.py` (`tc`/netem & 802.1X fault matrix with thresholds, CPU/thermal/RSS/FD soak drift, opt-in `--allow-chaos` MTTR with `SIGINT`/`SIGTERM` teardown), `scenes.py` (6-scene corpus including `bios_uefi_transition` & `high_motion_video`), `otel.py` (default-off `syslog` / OTLP hooks), and fail-closed privacy sanitizer (`report.py`).
  - Published sanitized baselines in `bench/baselines/`: `rm1v2-tier-a`, `pikvm-sim-tier-a`, and `nanokvm-sim-tier-a`.
- **Testbeds ([testbed/README.md](testbed/README.md), [testbed/upstream/README.md](testbed/upstream/README.md)):**
  - **Layer 1A:** 6-mode protocol simulator (`testbed/kvm-sim/`, `testbed/docker-compose.yml`) + wired `hostapd`/`wpa_supplicant` EAP-TLS netns lab (`testbed/8021x/`).
  - **Layer 1B:** Digest-pinned, SHA256-verified upstream source containers for `pikvm`, `jetkvm`, `nanokvm`, `tinypilot`, and `blikvm` (`verify_upstream_contracts.py`), plus hash-pinned `glkvm-agent` E2E container.
  - **Layer 2:** Lima/QEMU virtual hardware lab (`testbed/lima/kvm-lab.yaml`, `testbed/vm/run_gha_qemu_vm.sh`, `setup_virtual_hw.sh`, `hid_verifier.py`, `run_8021x_hwsim.sh`, `run_netem_chaos.sh`).

---

## 5. Testing, Security, Fuzzing & CI

- **Local suites:** `./test.sh`, `cargo test` in `ipkvm/` (`integration.rs`, `cli_e2e.rs`, `conformance.rs`, `fuzz_smoke.rs`, `proptest_invariants.rs`), `python3 -m unittest discover` across `agent-plane/`, `bench/`, `scripts/`, `testbed/kvm-sim/`, `testbed/upstream/`, and `testbed/vm/`.
- **Supply-chain & release tooling (`scripts/`):** `deterministic_tar.py`, `generate_sbom.py` (CycloneDX 1.5), `generate_f05_contract.py`, and `py_mutants.py`.
- **Fuzzing (`.clusterfuzzlite/`, `ipkvm/fuzz/`):** Standalone `cargo-fuzz` targets with seed corpora running under ASan + LSan with debug/overflow assertions.
- **GitHub Actions ([`.github/workflows/`](.github/workflows/)):**
  - *Required & fast:* `lint.yml` (`shfmt`, `shellcheck`, `ruff`, Astral `ty`, `dependency-review`), `rust.yml` (`fmt`, `clippy`, `test`, `cargo-audit`, `cargo-deny`, path-gated exact `MSRV 1.99.0` locked check/tests & `Miri`), `privacy-secrets.yml`, `codeql.yml`, `zizmor.yml`. See the [compiler correction and evidence limits](conductor/tracks/cli_mcp_contract_20261229/exact-msrv-qualification.md).
  - *Coverage, mutation & SAST:* `coverage.yml` (path-scoped `cargo-llvm-cov` + `coverage==7.18.1` + Codecov), `mutants.yml` (`cargo-mutants` + `py_mutants.py`), `cflite.yml`, `opengrep.yml`, `container-scan.yml` (Trivy), `supply-chain-rust.yml` (`cargo-geiger`), `scorecard.yml`.
  - *Testbeds, release & repo hygiene:* `testbed-containers.yml`, `testbed-upstream.yml`, `testbed-vm.yml`, `release.yml`, `merge-conflict-reconcile.yml`.
- **Repo config & governance:** `AGENTS.md`, `CONTRIBUTING.md`, `SECURITY.md`, `security-insights.yml`, `renovate.json`, `ruff.toml`, `codecov.yml`, `.pre-commit-config.yaml`, `.editorconfig`, `.github/CODEOWNERS`, and the [Conductor track registry](conductor/tracks.md) cross-referencing requirements, evidence, issues and upstream work.

---

## 6. Upstream Contributions & Docs

- **Open upstream submissions on `gl-inet/glkvm`:**
  - 802.1X setup + watchdog: [Issue #183](https://github.com/gl-inet/glkvm/issues/183) / [PR #184](https://github.com/gl-inet/glkvm/pull/184)
  - Atomic stale loopback DNS cleanup: [Issue #185](https://github.com/gl-inet/glkvm/issues/185) / [PR #186](https://github.com/gl-inet/glkvm/pull/186)
  - Opt-in dual-mode `agent-plane`: [Issue #187](https://github.com/gl-inet/glkvm/issues/187) / [PR #188](https://github.com/gl-inet/glkvm/pull/188)
- **Other KVM platform drafts:** [docs/upstream/README.md](docs/upstream/README.md) (`pikvm`, `jetkvm`, `nanokvm`, `tinypilot`, `blikvm`).
- **Additional docs:** [CHANGELOG.md](CHANGELOG.md) · [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) · [docs/RELEASE_VERIFICATION.md](docs/RELEASE_VERIFICATION.md) · [docs/TPM_PKCS11.md](docs/TPM_PKCS11.md)

## License

- Root repository scripts and docs: **MIT** ([LICENSE](LICENSE))
- `ipkvm/` Rust crate: dual-licensed **`MIT OR Apache-2.0`** ([ipkvm/LICENSE-MIT](ipkvm/LICENSE-MIT), [ipkvm/LICENSE-APACHE](ipkvm/LICENSE-APACHE))
