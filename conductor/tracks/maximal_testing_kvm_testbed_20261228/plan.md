# Plan: Maximal Testing Strategy & Multi-KVM Container/VM Testbed

## Phase 1 — Coverage & Full Mutation Testing Gates
- [x] Add `.github/workflows/coverage.yml` (`cargo-llvm-cov --fail-under-lines 50 --lcov`, hash-pinned `coverage==7.18.1` XML, `harden-runner`, `upload-artifact@v7.0.2`).
- [x] Add `.github/workflows/mutants.yml` covering `coords.rs`, `policy.rs`, `vision.rs`, `config.rs`, `creds.rs`, and `mcp.rs`.
- [x] Add PR `--in-diff` `cargo-mutants` gate in `.github/workflows/mutants.yml`.
- [x] Add weekly Python AST mutation runner (`scripts/py_mutants.py`) job in `.github/workflows/mutants.yml`.

## Phase 2 — Layer 1A Protocol Simulator & Layer 1B Real Upstream KVM Containers
- [x] **Tier 1A (done):** Digest-pinned, non-root, read-only, `cap_drop: [ALL]` 6-mode protocol simulator (`testbed/kvm-sim/`, `testbed/docker-compose.yml`) for PiKVM, GLKVM, BliKVM, JetKVM, NanoKVM, and TinyPilot.
- [~] **Tier 1B (in progress):** `glkvm-agent` real container blueprint + hardened Compose template landed in `testbed/upstream/`; remaining 5 real upstream KVM containers (`pikvm/kvmd`, `jetkvm/kvm`, `sipeed/NanoKVM`, `tiny-pilot/tinypilot`, `blikvm/blikvm`) documented with draft narrow upstream issue/PR contracts in `docs/upstream/`.
- [x] Integrate full 802.1X netns lab (`testbed/8021x/`, `#8`) into `.github/workflows/testbed-containers.yml`.

## Phase 3 — Layer 2 Full-Kernel Virtual Hardware VM (`testbed/lima/kvm-lab.yaml`)
- [x] Add `testbed/lima/kvm-lab.yaml` provisioning template, `setup_virtual_hw.sh`, `hid_verifier.py` + unit tests, `run_8021x_hwsim.sh`, and `run_netem_chaos.sh`.
- [x] Add `configfs` USB gadget descriptor creation in `testbed/vm/setup_virtual_hw.sh`.
- [x] Add weekly Layer 2 VM/netem/HID smoke CI workflow `.github/workflows/testbed-vm.yml`.
- [ ] Add live `ffmpeg`→`/dev/video0` feed and full host-side HID loopback test inside Lima/QEMU VM.

## Phase 4 — Cross-KVM `KvmBackend` Drivers & Unified Conformance Matrix
- [x] Extend `BackendKind` (`Glkvm`, `Pikvm`, `Blikvm`, `Jetkvm`, `Nanokvm`, `Tinypilot`) and implement drivers with `Policy::none()` redirect refusal and `Zeroizing<String>` credentials.
- [x] Add `ipkvm/tests/conformance.rs` covering all 6 backends + redirect-trap and `tls_pin_sha256` validation tests.
- [ ] Run `cargo test --test conformance` against Tier 1B real upstream KVM containers and Tier 2 VM.

## Phase 5 — Deep Assurance, Multi-Sanitizer, Miri & Soak
- [x] Check in minimal sanitized seed corpora under `ipkvm/fuzz/corpus/`, package them in `.clusterfuzzlite/build.sh`, enable `[address, undefined]` sanitizer matrix in `cflite.yml`, add `agent-plane/test_fuzz_parsers.py`, and add MSRV `1.85` + Miri jobs in `rust.yml`.
- [ ] Add Hypothesis/Atheris coverage-guided fuzzing for `agent-kvmd.py` request/frame parsing and nightly Layer 2 soak job tracking RSS, FD count, and p99.9 latency (`#15`, `#16`).
