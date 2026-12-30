# Plan: Maximal Testing Strategy & Multi-KVM Container/VM Testbed

## Phase 1 — Coverage & Full Mutation Testing Gates
- [x] Add `.github/workflows/coverage.yml` (`cargo-llvm-cov --fail-under-lines 50 --lcov`, hash-pinned `coverage==7.18.1` XML, `harden-runner`, `upload-artifact@v7.0.2`).
- [x] Add `.github/workflows/mutants.yml` covering `coords.rs`, `policy.rs`, `vision.rs`, `config.rs`, `creds.rs`, and `mcp.rs`.
- [x] Add PR `--in-diff` `cargo-mutants` gate in `.github/workflows/mutants.yml`.
- [x] Add weekly Python AST mutation runner (`scripts/py_mutants.py`) job in `.github/workflows/mutants.yml`.

## Phase 2 — Layer 1A Protocol Simulator & Layer 1B Real Upstream KVM Containers
- [x] **Tier 1A (done):** Digest-pinned, non-root, read-only, `cap_drop: [ALL]` 6-mode protocol simulator (`testbed/kvm-sim/`, `testbed/docker-compose.yml`) for PiKVM, GLKVM, BliKVM, JetKVM, NanoKVM, and TinyPilot.
- [x] **Tier 1B Dockerfiles & Compose:** Digest-pinned, SHA256-verified upstream-tarball containers for all 6 platforms in `testbed/upstream/` (`glkvm-agent` full E2E with pinned `aiohttp` + `pillow`; 5 contract-verifying containers using `verify_upstream_contracts.py`) wired into `.github/workflows/testbed-containers.yml` (PR `glkvm-agent`) and `.github/workflows/testbed-upstream.yml` (all 6).
- [x] Integrate full 802.1X netns lab (`testbed/8021x/`, `#8`) into `.github/workflows/testbed-containers.yml`.

## Phase 3 — Layer 2 Full-Kernel Virtual Hardware VM (`testbed/lima/kvm-lab.yaml`)
- [x] Add `testbed/lima/kvm-lab.yaml` provisioning template, `setup_virtual_hw.sh`, `hid_verifier.py` + unit tests, `run_8021x_hwsim.sh`, and `run_netem_chaos.sh`.
- [x] Add `configfs` USB gadget descriptor creation in `testbed/vm/setup_virtual_hw.sh`.
- [x] Add weekly/PR-triggered Layer 2 VM/netem/HID smoke CI workflow `.github/workflows/testbed-vm.yml` including nested-KVM QEMU job (`testbed/vm/run_gha_qemu_vm.sh`).
- [x] Add optional `--start-video` `ffmpeg`→`/dev/video0` feed helper in `testbed/vm/setup_virtual_hw.sh`.

## Phase 4 — Cross-KVM `KvmBackend` Drivers & Unified Conformance Matrix
- [x] Extend `BackendKind` (`Glkvm`, `Pikvm`, `Blikvm`, `Jetkvm`, `Nanokvm`, `Tinypilot`) and implement drivers with `Policy::none()` redirect refusal and `Zeroizing<String>` credentials.
- [x] Add `ipkvm/tests/conformance.rs` covering all 6 backends + redirect-trap and `tls_pin_sha256` validation tests.
- [ ] Run `cargo test --test conformance` against Tier 1B real upstream KVM containers and Tier 2 VM.

## Phase 5 — Deep Assurance, Multi-Sanitizer, Miri & Soak
- [x] Check in minimal sanitized seed corpora under `ipkvm/fuzz/corpus/`, package them in `.clusterfuzzlite/build.sh`, enable `[address, undefined]` sanitizer matrix in `cflite.yml`, add `agent-plane/test_fuzz_parsers.py`, and add MSRV `1.85` + Miri jobs in `rust.yml`.
- [ ] Add Hypothesis/Atheris coverage-guided fuzzing for `agent-kvmd.py` request/frame parsing and nightly Layer 2 soak job tracking RSS, FD count, and p99.9 latency (`#15`, `#16`).

## Reconciliation — 29 December 2026

The checked items above record implemented infrastructure. The five upstream
source-contract containers inspect pinned source; they do not run full vendor
firmware. Phase 4 runtime conformance therefore remains open. Existing property
test modules do not by themselves complete the combined historical Phase 5 task.

This track owns Q03 in the
[maturity programme](../maturity_alignment_20261229/plan.md): a versioned
compatibility register and ordinary functional runtime conformance. Record
vendor/model/firmware/API/ABI, operations, unsupported capabilities and the exact
evidence class. Physical Q04 receipts and benchmark Q05 qualification are separate.
The new host-target matrix belongs to
[platform support](../platform_support_20261229/index.md), avoiding a duplicate
owner for the same CI paths.

### Q03 historical evidence increment — 29 December 2026

See the [six-vendor register](../maturity_alignment_20261229/qualification-evidence-20261229.json) and [adjudication](../maturity_alignment_20261229/qualification-adjudication-20261229.md). The receiving-main six-backend loopback test passed. Pinned source checks are not firmware runtime qualification; the Phase 4 upstream-runtime task remains open.

### Q03 execution-receipt reconciliation — 29 December 2026

- [x] Retrieve and inspect the original [Tier 1B hosted receipt](../maturity_alignment_20261229/q03-upstream-receipts-20261229.md): five vendor-source inspections and local GLKVM component tests passed at the historical source.
- [x] Record the later isolated simulator/component run and source-identity limits in the existing register.
- [ ] Establish independently reviewed upstream vendor-runtime observations for the declared scope. A source-contract pass is not a runtime pass; the changed checker is not covered by its historical run. Preserve Q04 physical and Q05 benchmark gates.

### Received source-checker follow-through — 30 December 2026

- [x] Reconcile the later PR74 exact-checker hosted execution and protected
  receiving in the existing [receipt](../maturity_alignment_20261229/q03-upstream-receipts-20261229.md#received-checker-follow-through).
  Its ten named checker/workflow/container source bindings still match inspected
  source `e51b1cbc32897c55e0cef298d4f29d6c1a28c152`.
- [ ] Qualify actual upstream vendor-runtime behavior for the declared scope.
  The newly linked historical source-checker pass does not execute vendor
  firmware or close Phase 4, Q04 recovery or Q05 physical benchmark acceptance.

The previous checker-mismatch statement describes the earlier run. Its bytes
and source identity remain preserved; the later run supplies separate bounded
evidence. This documentation update performs no container or device execution.
