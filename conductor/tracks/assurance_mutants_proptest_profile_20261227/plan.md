# Plan: Property-Based Testing, Mutation Testing, Ruff/shfmt CI, Profiling & CodeQL `#14`

- [x] Fix CodeQL `#14` using runtime-derived `mock_pass()`
- [x] Add `ipkvm/tests/proptest_invariants.rs` (`7/7` invariants)
- [x] Run `cargo-mutants` on `coords.rs` + `policy.rs` (`73/76` integration, `74/76` with proptest)
- [x] Add `ruff.toml`, `shfmt`/`ruff` formatting, and CI verification
- [x] Profile local `ipkvm` (`hyperfine`) and `nas-kvm` `agent-plane/`
