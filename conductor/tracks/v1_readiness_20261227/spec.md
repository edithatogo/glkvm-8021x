# Spec: `v1.0` Readiness (`v0.9.0` RC)

## Scope
Complete all non-reboot gates toward `v1.0.0`:
- Latest supported Rust dependencies (`reqwest 0.13`, `tungstenite 0.30`, `toml 1`, `rustls` `aws_lc_rs`, zero `#[allow(deprecated)]`).
- Frozen `schema_version = 1` config, per-host `tls_verify`, runaway-agent guards (`max_paste_chars`, `max_inputs_per_minute`), deterministic exit codes (`0/1/2/3`), remote OCR fallback in `wait-for-text`, and clean `BackendKind` enum (`Glkvm`, `Pikvm`).
- Repository-standards alignment: `rust-audit.yml` advisory audit, pinned `dtolnay/rust-toolchain`, Renovate (`renovate.json`), and tag-triggered `release.yml` publishing tarballs + SHA-256 checksums.
- Remaining gate for `v1.0.0`: physical cold-reboot & S5 Wake-on-LAN tests.
