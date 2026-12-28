# Plan: SLSA Level 3, Reproducible Builds & SBOM/Attestation Gating (#10)

- [x] Task: Wire CycloneDX 1.5 SBOM (`scripts/generate_sbom.py`) and Sigstore attestations (`actions/attest-build-provenance`) in `release.yml`
- [x] Task: Pin toolchain & deterministic build flags (`CARGO_INCREMENTAL=0`, `SOURCE_DATE_EPOCH`, deterministic tar on Linux) for reproducible release archives
- [x] Task: Gate release uploads on tag-commit `fmt`/`clippy`/`test`, `cargo-deny` + `cargo-audit` and document verification steps (`docs/RELEASE_VERIFICATION.md`)
- [ ] Task: Wire `repository-standards` F05 `supply-chain-evidence.yml` contract verification into `release.yml`
- [ ] Task: Emit CycloneDX dependency-graph edges and SPDX licenses in `scripts/generate_sbom.py`
- [ ] Task: Make macOS release tarballs bit-for-bit reproducible (deterministic mtime/uid/gid via `gtar` or Python `tarfile`)
