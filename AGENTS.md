# AGENTS.md — `glkvm-8021x`

- **Planning authority:** [conductor/index.md](./conductor/index.md) and [conductor/tracks.md](./conductor/tracks.md).
- **Components:**
  - Root POSIX `sh` 802.1X / eduroam scripts (`./test.sh`).
  - `ipkvm/` Rust CLI + stdio MCP server for 6 IP-KVM backends (`cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo test`).
  - `agent-plane/` dual-mode on-device control plane (`sh -n`, `shellcheck -s sh`, `python3 -m unittest discover -s agent-plane -v`).
  - `bench/` Tier A/B + beyond-frontier efficiency, fault-matrix, soak, scene-corpus, and chaos/MTTR benchmark suite (`python3 -m unittest discover -s bench -v`).
  - `testbed/` Layer 1A 6-KVM simulator + 802.1X netns lab, Layer 1B SHA256-verified pinned upstream contract containers, and Layer 2 Lima/QEMU virtual hardware lab (`testbed/vm/`, `testbed/upstream/`).
  - `scripts/` deterministic tarball, CycloneDX 1.5 SBOM, F05 contract, and Python AST mutation tooling (`python3 -m unittest discover -s scripts -v`).
  - `ipkvm/fuzz/` standalone `cargo-fuzz` targets wired into `.clusterfuzzlite/` and `.github/workflows/cflite.yml`.
- **Safety & privacy invariants:**
  - Never commit real hostnames, Tailscale names, IPs, emails, usernames, institutions, or passwords.
  - Validate security changes with Red→Green tests before modifying production code.
  - Keep all GitHub Actions pinned to full 40-char commit SHAs with top-level `permissions: { contents: read }`.
