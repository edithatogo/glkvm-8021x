# Spec: Expanded Fuzzing, Seed Corpora, Multi-Sanitizer, Miri & State-Machine Properties

## Linked GitHub Items
- Issue [#11](https://github.com/edithatogo/glkvm-8021x/issues/11) — expand Rust fuzzing, Miri/property checks, and edition 2024/MSRV CI enforcement (follow-up to [#7](https://github.com/edithatogo/glkvm-8021x/issues/7))
- Issue [#19](https://github.com/edithatogo/glkvm-8021x/issues/19) — seed corpora, UBSan/LSan sanitizers, and `agent-plane`/shell parser fuzz targets

## Scope & Acceptance Criteria
- Check in minimal sanitized seed corpora for `fuzz_mcp_io`, `fuzz_tesseract_tsv`, `fuzz_config_toml`, and `fuzz_vision_image` loaded by `.clusterfuzzlite/build.sh`.
- Add UBSan and/or LeakSanitizer runs alongside ASan in `cflite.yml`.
- Add parser fuzz targets for `agent-plane/agent-kvmd.py` request/frame parsing and `wpa-action.sh` / `state.env` parsing.
- Run Miri on pure-Rust parsing/coordinate/policy modules and expand `proptest` invariants for mode transitions, CapsLock/modifier guards, and reconnection state machines.
- Enforce the chosen MSRV/edition from [#7](https://github.com/edithatogo/glkvm-8021x/issues/7) in CI.
