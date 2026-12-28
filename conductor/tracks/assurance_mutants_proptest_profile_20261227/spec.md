# Spec: Property-Based Testing, Mutation Testing, Ruff/shfmt CI, Profiling & CodeQL `#14`

- Clear CodeQL `#14` (`rust/hard-coded-cryptographic-value`) in `ipkvm/tests/integration.rs`.
- Add `proptest` invariants for coordinate conversion, crop parsing, TSV parsing, paste policy limits, and MCP frame bounds.
- Run `cargo-mutants` on `src/coords.rs` and `src/policy.rs` and close surviving mutants.
- Add `ruff.toml`, format Python and shell scripts, and wire SHA-256-verified `ruff` and `shfmt` into CI.
- Record baseline `hyperfine` and `nas-kvm` micro-profile measurements.
