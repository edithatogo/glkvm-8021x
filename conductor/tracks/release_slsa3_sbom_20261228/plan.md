# Plan: SLSA Level 3, Reproducible Builds & SBOM/Attestation Gating (#10)

- [x] Task: Wire CycloneDX 1.5 SBOM (`scripts/generate_sbom.py`) and Sigstore attestations (`actions/attest-build-provenance`) in `release.yml`
- [x] Task: Pin toolchain & deterministic build flags (`CARGO_INCREMENTAL=0`, `SOURCE_DATE_EPOCH`, deterministic tar on Linux) for reproducible release archives
- [x] Task: Gate release uploads on tag-commit `fmt`/`clippy`/`test`, `cargo-deny` + `cargo-audit` and document verification steps (`docs/RELEASE_VERIFICATION.md`)
- [x] Task: Wire `repository-standards` F05 `supply-chain-evidence.yml` + `scripts/generate_f05_contract.py` into `release.yml`
- [x] Task: Emit CycloneDX dependency-graph edges in `scripts/generate_sbom.py`
- [x] Task: Make cross-platform release tarballs bit-for-bit reproducible (`scripts/deterministic_tar.py` used on Linux & macOS)
