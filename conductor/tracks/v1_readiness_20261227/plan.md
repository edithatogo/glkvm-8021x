# Plan: `v1.0` Readiness (`v0.9.0` RC)

- [x] Task: Upgrade `ipkvm` to `reqwest 0.13`, `tungstenite 0.30`, `toml 1`, and `aws_lc_rs` (no `#[allow(deprecated)]`).
- [x] Task: Freeze `schema_version = 1`, add per-host `HostEntry` TLS, `max_paste_chars`/`max_inputs_per_minute`, deterministic exit codes (`0/1/2/3`), remote OCR fallback in `wait-for-text`, and remove unimplemented `BackendKind` stubs.
- [x] Task: Align `.github/workflows/rust.yml` with `repository-standards` (`dtolnay/rust-toolchain` SHA + `rust-audit.yml`) and add `.github/workflows/release.yml`.
- [x] Task: Update tests, pass `fmt`/`clippy`/`test`/`./test.sh`, push, verify all CI jobs, tag `v0.9.0` RC release, rebuild local binary, and run `ipkvm doctor`.
