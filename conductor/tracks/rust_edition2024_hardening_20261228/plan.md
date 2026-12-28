# Plan: Rust Edition 2024, Credential Zeroization, TOCTOU & Safety Lints

- [x] Task: Track PR #25 (`feat/rust-hardening-and-edition2024`) resolving #7 and #18
  - [x] Confirm `zeroize` + `O_NOFOLLOW`/`fstat` tests cover symlink rejection and bad file mode
  - [x] Confirm `unsafe_code = "forbid"` and Clippy pass cleanly
  - [x] Rebase/update against `main`, verify CI green, merge (`93d4819`), and close #7/#18
