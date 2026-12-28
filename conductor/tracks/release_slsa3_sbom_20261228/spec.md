# Spec: SLSA Level 3, Reproducible Builds & SBOM/Attestation Gating

## Linked GitHub Items
- Issue [#10](https://github.com/edithatogo/glkvm-8021x/issues/10)

## Scope & Acceptance Criteria
- Sign and attest release binaries using GitHub artifact attestations / Sigstore keyless signing (verifiable via `gh attestation verify` or `cosign`).
- Pin toolchain, lock/vendor state, and linker/timestamp settings for bit-for-bit reproducible `x86_64-unknown-linux-gnu` and `aarch64-apple-darwin` builds.
- Attach SPDX and/or CycloneDX SBOMs alongside SHA-256 checksums.
- Gate uploads on `cargo-deny` and `cargo-audit` passing on the exact release tag commit; document verification commands in `README.md` / `SECURITY.md`.
