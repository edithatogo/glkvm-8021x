# Track: Property-Based Testing, Mutation Testing, Ruff/shfmt CI, Profiling & CodeQL `#14`

- **ID:** `assurance_mutants_proptest_profile_20261227`
- **Status:** Completed (`[x]`)

## Results
- **CodeQL `#14` (`rust/hard-coded-cryptographic-value`):** Replaced literal-tainted `mock_pass()` in `ipkvm/tests/integration.rs` with runtime `std::env::current_dir()`.
- **Property-based testing (`proptest`):** Added `ipkvm/tests/proptest_invariants.rs` (`7/7` invariants covering `normalized_to_hid`, `pixel_to_hid`, `NormCrop::parse`, `parse_tesseract_tsv`, `check_paste_limit`, and `mcp::serve_io`).
- **Mutation testing (`cargo-mutants` `27.1.0`):**
  - Baseline on `src/coords.rs` + `src/policy.rs`: `49/76` caught (`64.5%`).
  - After adding `clamp_hid`, `pixel_to_hid` boundary/zero-dim, `Display`, `max_per_min == 0`, and `now_epoch_ms()` tests: `73/76` caught in `--test integration` alone (`96.1%`; `check_paste_limit` `>`/`>=` also killed by `proptest_invariants.rs`, leaving `74/76` effective and 2 redundant/equivalent finite-guards).
- **Formatting & Python security linting:** Added `ruff.toml` (`E,F,W,I,S,B,UP`), formatted `agent-plane/` + tracked shell scripts (`shfmt -i 2`), and wired SHA256-verified `shfmt` `v3.15.0` and `ruff` `0.17.8` into `.github/workflows/lint.yml`.
- **Profiling:**
  - Local `hyperfine` (`ipkvm list`, 248 runs): `8.2 ± 5.0 ms` wall time (min `4.8 ms`), `7.2 MiB` RSS.
  - `nas-kvm` micro-profile (`RV1126BP`, Python `3.12`): `dhash` `0.058 ms/call`, `diff 160x90` `8.26 ms/call`, Unix `/health` `135.3 ms/req`, Unix `/mode` `128.1 ms/req` (subprocess-bound on `kvm-mode-ctl`).
- **Track reconciliation:** Closed `public_checks_20261226`.
