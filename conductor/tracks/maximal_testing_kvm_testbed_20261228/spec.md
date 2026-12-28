# Spec: Maximal Testing Strategy & Multi-KVM Container/VM Testbed

## Linked GitHub Items
- Coordinates with [#8](https://github.com/edithatogo/glkvm-8021x/issues/8) (`ci_8021x_integration_harness_20261228`), [#11](https://github.com/edithatogo/glkvm-8021x/issues/11) & [#19](https://github.com/edithatogo/glkvm-8021x/issues/19) (`assurance_fuzz_corpora_miri_20261228`), and [#12](https://github.com/edithatogo/glkvm-8021x/issues/12)–[#17](https://github.com/edithatogo/glkvm-8021x/issues/17) (`bench_beyond_frontier_20261228`).

## Scope & Boundaries
- Integrates with — without duplicating — the tracks above.
- Owns CI coverage enforcement, full-crate Rust + Python mutation testing, the two-layer virtual KVM testbed (`testbed/`), multi-KVM `KvmBackend` drivers, and the unified cross-KVM conformance test matrix.

## Architecture: Two-Layer Virtual KVM Testbed

### Layer 1 — Fast Container Testbed (`testbed/docker-compose.yml`)
Runs in GitHub Actions (`ubuntu-26.04`) and locally via Colima/Docker (`colima` is installed locally):
- **Synthetic deterministic video feed:** `ffmpeg` generating a `1280x720` stream with known text/timestamp markers for exact OCR and frame-diff assertions.
- **PiKVM:** `pikvm/kvmd` + `pikvm/ustreamer` configured with noop/virtual HID, ATX, and MSD backed by the synthetic video feed.
- **GLKVM:** `gl-inet/glkvm`-compatible `nginx` + `kvmd` + `agent-plane/` (`agent-kvmd.py`, `kvm-mode-ctl`, `agent-kvm`).
- **JetKVM:** `jetkvm/kvm` Go server built from a pinned commit/tag exposing WebRTC data-channel JSON-RPC + virtual HID/video harness.
- **NanoKVM:** `sipeed/NanoKVM` Go `server/` built from a pinned commit/tag with `/api/auth/login` JWT, WebSocket HID, and virtual `kvm_vision` snapshot endpoint.
- **TinyPilot:** `tiny-pilot/tinypilot` Python server + `ustreamer` synthetic feed + `/api/v1/screenshot` + virtual HID.
- **BliKVM:** `blikvm/blikvm` pinned container exposing `kvmd`/BliKVM REST API.
- **802.1X Netns Lab:** FreeRADIUS + `hostapd` + `wpa_supplicant` over `veth` pairs (fulfills `#8`).

### Layer 2 — Full-Kernel Virtual Hardware VM (`testbed/lima/kvm-lab.yaml`)
Runs locally via installed `limactl` / `colima` / `qemu-system-aarch64` (or `qemu-system-x86_64`) and nightly Linux CI via QEMU/KVM:
- **`v4l2loopback`:** real `/dev/video0` fed by `ffmpeg` for real V4L2 capture and `ustreamer` `/dev/shm` sink testing.
- **`dummy_hcd` + `libcomposite` USB gadget `configfs`:** real `/dev/hidg0` (keyboard), `/dev/hidg1` (absolute mouse), and USB mass-storage gadget, paired with a virtual host-side USB HID report verifier asserting emitted HID packets byte-for-byte.
- **`mac80211_hwsim`:** virtual Wi-Fi radios (`wlan0`/`wlan1`) exercising real `hostapd` + FreeRADIUS + `wpa_supplicant` PEAP/EAP-TLS auth, roam, DHCP renewal, `watchdog.sh`, and `S99glkvm-8021x` loopback DNS cleanup.
- **`tc netem` + fault-injection harness:** packet loss, jitter, deauth, and `SIGKILL` MTTR recovery (feeds `#14` and `#17`).

## Coverage & Full Mutation Gates
- **Coverage:** `cargo-llvm-cov` (Rust LCOV) + `coverage.py` (`agent-plane/` and `bench/` XML) uploaded and enforced via `codecov.yml` (`project: auto ±1%`, `patch: 90%`).
- **Mutation testing:**
  - `cargo-mutants` across all `ipkvm/src/*.rs` modules (`vision.rs`, `mcp.rs`, `drivers/kvmd.rs`, `creds.rs`, `config.rs`, `coords.rs`, `policy.rs`): weekly full sweep + `--in-diff` PR gate.
  - `mutmut` on `agent-plane/` and `bench/` pure modules.

## Cross-KVM Drivers & Unified Conformance Matrix
- Extend `BackendKind` (`Glkvm`, `Pikvm`, `Jetkvm`, `Nanokvm`, `Tinypilot`, `Blikvm`) implementing `KvmBackend`.
- Add `ipkvm/tests/conformance.rs` parameterized over every backend against the Layer 1/2 testbed:
  - Auth (success, invalid credentials, expired/missing token).
  - Status and `status --wake` from idle streamer.
  - Snapshot decode, frame-diff, and OCR ground-truth match against synthetic markers.
  - Byte-verified HID events (mouse abs move/click, key tap, shortcut, paste, CapsLock guard).
  - MSD list/mount/unmount.
  - Policy/rate-limit denials and deterministic exit codes (`0`/`1`/`2`/`3`).

## Deep Assurance & Soak (Integration with `#11`, `#19`, `#12`–`#17`)
- Check in minimal sanitized fuzz seed corpora for all 4 Rust fuzz targets.
- Run ASan + UBSan + LSan in `.github/workflows/cflite.yml`.
- Add Atheris/Hypothesis fuzzing for `agent-plane/agent-kvmd.py` request and frame parsing.
- Run Miri on pure-Rust parsing/coordinate/policy modules and stateful `proptest` state-machine tests.
- Run nightly Layer 2 soak/chaos drift checks tracking RSS, FD count, and p99.9 latency.

## Security & Hardware Safety Invariants
- Zero physical hardware required for CI or local testbed runs.
- All container base images and upstream KVM sources must be pinned by immutable SHA-256 digest or full git commit SHA.
- Zero PII or secrets in `testbed/`.
- Physical `kitchen-kvm` remains untouched.
