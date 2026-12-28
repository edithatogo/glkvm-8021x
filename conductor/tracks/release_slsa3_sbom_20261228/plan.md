# Plan: SLSA Level 3, Reproducible Builds & SBOM/Attestation Gating (#10)

- [ ] Task: Wire `supply-chain-evidence.yml` / `cargo-lock-sbom` / Sigstore attestations in `release.yml`
- [ ] Task: Pin toolchain & deterministic build flags for reproducible release archives
- [ ] Task: Gate release uploads on tag-commit `cargo-deny` + `cargo-audit` and document verification steps
