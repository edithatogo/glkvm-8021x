# Plan: Maximal Testing Strategy & Multi-KVM Container/VM Testbed

## Phase 1 — Coverage & Full Mutation Testing Gates
- [ ] Add `.github/workflows/coverage.yml` running `cargo-llvm-cov --lcov` for `ipkvm/` and `coverage.py` XML for `agent-plane/` + `bench/`, enforcing `codecov.yml` (`project: auto ±1%`, `patch: 90%`).
- [ ] Add `.github/workflows/mutants.yml`: PR `--in-diff` `cargo-mutants` gate + weekly full-crate sweep covering `vision.rs`, `mcp.rs`, `drivers/kvmd.rs`, `creds.rs`, `config.rs`, `coords.rs`, and `policy.rs`.
- [ ] Add `mutmut` configuration and weekly CI job targeting `agent-plane/` and `bench/` pure modules.
- [ ] Verify: local `cargo-llvm-cov` + `coverage.py` reports generated cleanly and mutation score baselines recorded in `docs/` or CI summary.

## Phase 2 — Layer 1 Fast Container Testbed (`testbed/docker-compose.yml`)
- [ ] Add `testbed/video/` synthetic deterministic `ffmpeg` feed (`1280x720`, known OCR text + frame counter).
- [ ] Add digest-pinned container definitions for:
  - [ ] PiKVM (`testbed/pikvm/` — `pikvm/kvmd` + `pikvm/ustreamer`, noop/virtual HID/ATX/MSD)
  - [ ] GLKVM (`testbed/glkvm/` — `nginx` + `kvmd` + repo `agent-plane/`)
  - [ ] JetKVM (`testbed/jetkvm/` — pinned `jetkvm/kvm` Go server with WebRTC JSON-RPC + virtual HID/video shim)
  - [ ] NanoKVM (`testbed/nanokvm/` — pinned `sipeed/NanoKVM` Go `server/` with JWT auth, WS HID, virtual `kvm_vision`)
  - [ ] TinyPilot (`testbed/tinypilot/` — pinned `tiny-pilot/tinypilot` + `ustreamer` synthetic feed)
  - [ ] BliKVM (`testbed/blikvm/` — pinned `blikvm/blikvm` REST/kvmd shim)
- [ ] Integrate 802.1X netns lab (`testbed/8021x/`, FreeRADIUS + `hostapd` + `wpa_supplicant` over `veth`) fulfilling `#8`.
- [ ] Add `.github/workflows/testbed-containers.yml` spinning up Compose services on `ubuntu-26.04` and running health + smoke assertions.
- [ ] Verify: `colima start && docker compose -f testbed/docker-compose.yml up -d --wait` (locally) and CI workflow green.

## Phase 3 — Layer 2 Full-Kernel Virtual Hardware VM (`testbed/lima/kvm-lab.yaml`)
- [ ] Add `testbed/lima/kvm-lab.yaml` provisioning `v4l2loopback`, `dummy_hcd`, `libcomposite` USB gadget `configfs` (`/dev/hidg0`, `/dev/hidg1`, MSD), `mac80211_hwsim`, `hostapd`, FreeRADIUS, `ffmpeg`, and `iproute2` (`tc netem`).
- [ ] Add `testbed/vm/hid_verifier.py` reading host-side virtual USB HID reports and asserting byte-exact keyboard/mouse packets.
- [ ] Wire `testbed/vm/run_8021x_hwsim.sh` exercising PEAP/EAP-TLS auth, roaming, DHCP renewal, `watchdog.sh`, and `S99glkvm-8021x` loopback DNS cleanup.
- [ ] Wire `testbed/vm/run_netem_chaos.sh` injecting packet loss, jitter, deauth, and `SIGKILL` MTTR checks (feeds `#14` and `#17`).
- [ ] Add nightly QEMU/KVM CI workflow `.github/workflows/testbed-vm.yml`.
- [ ] Verify: `limactl start testbed/lima/kvm-lab.yaml` runs full V4L2 + HID + `mac80211_hwsim` suite with exit `0`.

## Phase 4 — Cross-KVM `KvmBackend` Drivers & Unified Conformance Matrix
- [ ] Extend `BackendKind` in `ipkvm/src/config.rs` and `ipkvm/src/drivers/mod.rs` with `Jetkvm`, `Nanokvm`, `Tinypilot`, and `Blikvm`.
- [ ] Implement drivers under `ipkvm/src/drivers/{jetkvm,nanokvm,tinypilot,blikvm}.rs` sharing common policy/TLS/redaction helpers.
- [ ] Add `ipkvm/tests/conformance.rs` running the shared contract suite (auth, status/wake, snapshot, OCR ground truth, HID byte verification, CapsLock guard, MSD, policy denials, exit codes `0/1/2/3`) against every Layer 1/2 backend.
- [ ] Verify: `cargo test --test conformance` passes for all 6 backends against `testbed/docker-compose.yml`.

## Phase 5 — Deep Assurance, Multi-Sanitizer, Miri & Soak
- [ ] Check in minimal sanitized seed corpora under `ipkvm/fuzz/corpus/` for all 4 fuzz targets and load them in `.clusterfuzzlite/build.sh` (`#19`).
- [ ] Enable ASan + UBSan + LSan runs in `.github/workflows/cflite.yml` (`#19`).
- [ ] Add Hypothesis/Atheris fuzz harness for `agent-plane/agent-kvmd.py` request and frame parsing (`#19`).
- [ ] Add Miri job for pure-Rust parsing/coords/policy modules and stateful `proptest` state-machine tests (`#11`).
- [ ] Add nightly Layer 2 soak job asserting RSS, FD count, and p99.9 latency stay within budget (`#15`, `#16`).
- [ ] Verify: all CI jobs green, PII grep clean, and baselines published under `bench/baselines/`.
