# Plan: Super-Max Defense-in-Depth Security Hardening

## Implemented in PR `#26`
- [x] Refuse HTTP redirects across all 4 Rust drivers (`kvmd`, `tinypilot`, `nanokvm`, `jetkvm`) + adversarial redirect-trap test
- [x] Pass `Zeroizing<String>` end-to-end through `build_backend` and all drivers; remove panicking `Mutex::lock().unwrap()` in `nanokvm.rs`
- [x] Add `tls_pin_sha256` config field and fail-closed 64-hex validation + unit test
- [x] Replace `out_path.write_bytes` in `agent-kvmd.py` with `write_bytes_nofollow` (`O_NOFOLLOW`, `0o600`) + symlink test
- [x] Create `docs/THREAT_MODEL.md` and append Security Engineering Quality Gate to `conductor/workflow.md`
- [x] Digest-pin `testbed/kvm-sim/Dockerfile` (`USER 65532:65532`) and `testbed/8021x/Dockerfile`; harden `testbed/docker-compose.yml` (`read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`)
- [x] Hash-pin `coverage==7.18.1` (`--require-hashes --no-deps`), add `--fail-under-lines 50`, align `upload-artifact@v7.0.2`, add `harden-runner` egress auditing (`coverage.yml`, `mutants.yml`, `testbed-containers.yml`, `release.yml`), and add `src/creds.rs` + `src/mcp.rs` to `mutants.yml`

## Remaining Frontier
- [x] Implement runtime rustls SHA-256 leaf `ServerCertVerifier` enforcing `tls_pin_sha256` for `reqwest` and `tungstenite` (`ipkvm/src/tls.rs`)
- [x] Add Trivy container/IaC scanning CI job on `testbed/` Dockerfiles (`.github/workflows/container-scan.yml`)
- [x] Add OpenGrep SAST workflow (`.github/workflows/opengrep.yml`)
- [x] Add adversarial OCR prompt-injection / control-character JSONL safety test (`ocr_prompt_injection_and_audit_jsonl_safety`)
- [x] Add zero-`unsafe` CI source guard in `.github/workflows/rust.yml`
- [x] Document GPG/SSH-signed release tags in `docs/RELEASE_VERIFICATION.md`
- [x] Add `cargo-geiger` supply-chain unsafe-audit workflow (`.github/workflows/supply-chain-rust.yml`)
