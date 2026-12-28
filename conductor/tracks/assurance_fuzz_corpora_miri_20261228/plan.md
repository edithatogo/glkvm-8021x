# Plan: Expanded Fuzzing, Seed Corpora, Multi-Sanitizer, Miri & Properties (#11, #19)

- [ ] Task: Add sanitized seed corpora for all 4 existing Rust fuzz targets and load them in `.clusterfuzzlite/build.sh`
- [ ] Task: Add UBSan/LSan runs and `agent-plane`/shell parser fuzz targets in `cflite.yml`
- [ ] Task: Add Miri CI job (pure-Rust modules) and expand `proptest` state-machine invariants
- [ ] Task: Add explicit MSRV check in `.github/workflows/rust.yml` matching #7 decision
