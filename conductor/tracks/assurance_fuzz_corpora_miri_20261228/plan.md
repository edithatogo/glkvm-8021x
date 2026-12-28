# Plan: Expanded Fuzzing, Seed Corpora, Multi-Sanitizer, Miri & Properties (#11, #19)

- [x] Task: Add sanitized seed corpora for all 4 existing Rust fuzz targets and load them in `.clusterfuzzlite/build.sh`
- [x] Task: Add UBSan runs (`matrix.sanitizer: [address, undefined]`) in `cflite.yml` and deterministic parser fuzzer (`agent-plane/test_fuzz_parsers.py`)
- [x] Task: Add Miri CI job (pure-Rust modules) and expand `proptest` invariants for all 6 `BackendKind` drivers
- [x] Task: Add explicit MSRV check (`1.85`) in `.github/workflows/rust.yml`
