# Spec: Rust Edition 2024, Credential Zeroization, TOCTOU & Safety Lints

## Linked GitHub Items
- Issue [#7](https://github.com/edithatogo/glkvm-8021x/issues/7) — review Rust edition (`2021` → `2024`) and MSRV (`1.85`) policy (decision record; CI enforcement follow-up in #11)
- Issue [#18](https://github.com/edithatogo/glkvm-8021x/issues/18) — Rust credential `zeroize`, `O_NOFOLLOW` + `fstat` TOCTOU hardening, `unsafe_code = "forbid"`, Clippy lints, and duplicate crate audit
- PR [#25](https://github.com/edithatogo/glkvm-8021x/pull/25) (`feat/rust-hardening-and-edition2024`)

## Scope & Acceptance Criteria
- Decision recorded on `edition = "2024"` and MSRV (`1.85` or bumped baseline).
- `ipkvm/src/creds.rs` uses `zeroize` and fd-based `O_NOFOLLOW`/`fstat` permission checks with unit tests covering symlink rejection and bad file mode.
- `cargo clippy --all-targets -- -D warnings` passes with `unsafe_code = "forbid"` enabled.
- Remaining intentional transitive duplicates (`getrandom`, `miniz_oxide`, `syn`, `windows-link`, `windows-sys`) documented in `ipkvm/deny.toml` or eliminated.
