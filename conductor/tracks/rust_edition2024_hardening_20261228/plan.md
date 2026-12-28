# Plan: Rust Edition 2024, Credential Zeroization, TOCTOU & Safety Lints

- [~] Task: Track PR #25 (`feat/rust-hardening-and-edition2024`) resolving #7 and #18
  - [ ] Confirm `zeroize` + `O_NOFOLLOW`/`fstat` tests cover symlink rejection and bad file mode
  - [ ] Confirm `unsafe_code = "forbid"` and Clippy pass cleanly
  - [ ] Rebase/update against `main` (`BEHIND`), verify CI green, merge, and close #7/#18
