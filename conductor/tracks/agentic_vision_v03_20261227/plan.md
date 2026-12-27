# Plan: Agentic Vision, Wake, Diagnostics & Hardening (`v0.3.0`)

- [x] Task: Harden live `renew-tls.sh` (strip stale gateway DNS) and anchor `dropbear` `pgrep` in `harden.sh`.
- [x] Task: Add `parse_tesseract_tsv`, `find_text_tsv`, `render_grid_overlay`, `encode_inline_jpeg`, and `wait_for_change` to `ipkvm/src/vision.rs`.
- [x] Task: Add `status_with_wake` to `KvmBackend` / `KvmdDriver`.
- [x] Task: Expose new flags/tools in `ipkvm/src/mcp.rs` and `ipkvm/src/main.rs` (including `doctor`).
- [x] Task: Add 5 integration tests, update docs/SKILL.md, pass `fmt`/`clippy`/`test`/`./test.sh`, push, verify CI, tag `v0.3.0`, reinstall release binary, and run live `doctor` + smoke tests.
