# Spec: Super-Max Defense-in-Depth Security Hardening

## Purpose
Close the concrete runtime, supply-chain, container, and CI security gaps identified in the post-PR `#26` security audit, taking the harness from baseline CI hardening to adversarial defense-in-depth.

## Deliverables
- **Transport & credential security:** Disable HTTP redirects on all Rust KVM drivers (`reqwest::redirect::Policy::none()`) with an adversarial redirect-trap test; keep credentials in `Zeroizing<String>` end-to-end (including `NanoKvmDriver::token` without panicking `Mutex::lock().unwrap()`); add `tls_pin_sha256` schema validation (and follow-up runtime rustls SPKI/DER verifier).
- **TOCTOU hardening:** Eliminate the check-then-write race on `agent-kvmd.py` `/screen?out=` with `O_NOFOLLOW` + `0o600`.
- **Threat model:** Maintain `docs/THREAT_MODEL.md` mapping trust boundaries, threats, mitigations, and tests.
- **Supply-chain & CI hardening:** Digest-pin all Dockerfiles, enforce non-root/read-only/`cap_drop: [ALL]` containers, hash-pin `pip install` with `--require-hashes`, align `upload-artifact@v7.0.2`, add `harden-runner` egress auditing, and enforce a Rust coverage floor.
- **Remaining frontier:** Runtime rustls SPKI/DER pinning verifier, Trivy/Grype container scanning, OpenGrep SAST SARIF, `cargo-vet`/`cargo-geiger`, OCR prompt-injection adversarial tests, and signed release tags.
