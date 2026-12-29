# Plan: SLSA Level 3, Reproducible Builds & SBOM/Attestation Gating (#10)

- [x] Task: Wire CycloneDX 1.5 SBOM (`scripts/generate_sbom.py`) and Sigstore attestations (`actions/attest-build-provenance`) in `release.yml`
- [x] Task: Pin toolchain & deterministic build flags (`CARGO_INCREMENTAL=0`, `SOURCE_DATE_EPOCH`, deterministic tar on Linux) for reproducible release archives
- [x] Task: Gate release uploads on tag-commit `fmt`/`clippy`/`test`, `cargo-deny` + `cargo-audit` and document verification steps (`docs/RELEASE_VERIFICATION.md`)
- [x] Task: Wire `repository-standards` F05 `supply-chain-evidence.yml` + `scripts/generate_f05_contract.py` into `release.yml`
- [x] Task: Emit CycloneDX dependency-graph edges in `scripts/generate_sbom.py`
- [x] Task: Make cross-platform release tarballs bit-for-bit reproducible (`scripts/deterministic_tar.py` used on Linux & macOS)

## Qualification clarification — 29 December 2026

The completed items above preserve the historical implementation and wiring
record. Their wording and this track's title do not independently establish
SLSA Level 3, reproducible compiled binaries or complete central F05 conformance.
The reviewed baseline uses a floating Rust toolchain, deterministic archive
packaging, a source-lock inventory and a five-field legacy local manifest.
The real central F05 schema, actual builder identity, per-target built inventory,
immutable artifact handoff, independent rebuild and one verified publisher
still need qualification.

The continuation is [Q08 — release evidence qualification](../release_evidence_20261229/index.md).
It records the missing upstream native-binary archive profile and all pending
implementation, execution, signing/verification and protected-receiving gates.
The [verification guide](../../../docs/RELEASE_VERIFICATION.md) now labels the
current artifacts accordingly. No historical checkbox or released asset is
rewritten by this clarification, and no new assurance level is claimed.
