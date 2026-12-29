# Release verification: checksums, inventories and build attestations

## Current artifact status

The release workflow at reviewed source
[`367599d04a475047661376ee071dc552837526e6`](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/.github/workflows/release.yml)
checks formatting, Clippy, tests, Cargo audit and Cargo deny before its build
jobs. Its configured output comprises:

- `ipkvm-<tag>-<target>.tar.gz` and a SHA-256 sidecar.
- `ipkvm-<tag>.cdx.json` and a SHA-256 sidecar: a deterministic CycloneDX 1.5
  **source-lock inventory** generated from `ipkvm/Cargo.lock`. This does not
  establish the exact packages/native libraries linked into each target.
- `ipkvm-<tag>.f05.json` and a SHA-256 sidecar: a **legacy local release
  manifest**, despite its historical filename. Its five-field shape is not
  the full central Repository Standards F05 v1 schema.
- Configured GitHub/Sigstore build-attestation steps using
  `actions/attest-build-provenance`. Verify the actual downloaded bytes and
  observed attestation; a configured step is not a verification receipt.

The legacy manifest's default builder identifier names a different generator
from the workflow's attestation action. Do not use that string as the trusted
builder identity. The existing matrix also shares inventory/manifest filenames,
so one downloaded legacy manifest is not proof of complete multi-target release
coverage. Preserve historical assets and evaluate their actual contents.

The [Q08 release qualification track](../conductor/tracks/release_evidence_20261229/index.md)
owns the genuine F05 migration, native-binary archive profile dependency,
per-target evidence, immutable transport and one verified publisher. These are
planned improvements; this documentation changes no released artifact.

## 1. Verify SHA-256 consistency

Run these commands against the named files downloaded from the same release:

```sh
shasum -a 256 -c ipkvm-v1.1.0-aarch64-apple-darwin.tar.gz.sha256
shasum -a 256 -c ipkvm-v1.1.0.cdx.json.sha256
shasum -a 256 -c ipkvm-v1.1.0.f05.json.sha256
```

A matching digest establishes consistency with the expected sidecar bytes.
It does not independently establish publisher identity, complete target
membership, F05 conformance or a SLSA level.

## 2. Verify the actual build attestation

Use the GitHub CLI to verify each exact artifact against this repository:

```sh
gh attestation verify ipkvm-v1.1.0-aarch64-apple-darwin.tar.gz \
  --repo edithatogo/glkvm-8021x
gh attestation verify ipkvm-v1.1.0.cdx.json \
  --repo edithatogo/glkvm-8021x
gh attestation verify ipkvm-v1.1.0.f05.json \
  --repo edithatogo/glkvm-8021x
```

Inspect the result for the expected source commit, workflow/builder identity
and subject digest under the release's declared trust policy. Preserve failure
or absent-attestation results. Verifying an attestation over the legacy
manifest authenticates those bytes; it does not turn its contents into a valid
central F05 contract. Do not claim SLSA3 solely from the workflow/action name or
from a successful attestation command.

## 3. Regenerate the source-lock inventory

Use the exact release source and Cargo.lock when regenerating; a current main
checkout can legitimately differ from an older release. From that checked-out
source, compare the inventory with the corresponding downloaded release file:

```sh
python3 scripts/generate_sbom.py \
  --lock ipkvm/Cargo.lock \
  --name ipkvm-rs \
  --version v1.1.0 \
  --out /tmp/ipkvm-local.cdx.json
diff -u ipkvm-v1.1.0.cdx.json /tmp/ipkvm-local.cdx.json
```

Equality verifies regeneration of this declared source-lock representation.
It is not a target-specific binary inventory or an independent rebuild.

## 4. Signed tags and deterministic packaging

To inspect a downloaded tag's signature, use:

```sh
git tag -v v1.1.0
```

An unsigned tag or failed verification remains that observed result. Creating
or replacing a release tag is a separate authorized release operation. A tag
signature and a build attestation establish different claims and should be
recorded separately.

The existing `scripts/deterministic_tar.py` sorts entries and normalizes owner,
name, timestamp and gzip metadata. That is deterministic packaging for given
input files. It does not show that independent Rust builds produced identical
binaries. The existing floating `stable` toolchain and lack of an independent
two-build receipt remain part of Q08's qualification work.

## 5. Central F05 and publication boundaries

The existing `supply-chain-evidence.yml` call runs alongside the matrix build
on the `ipkvm/` directory. It receives no `contract-path`; central contract
verification is therefore skipped, and the build/publisher does not depend on
that evidence job. This is not a gate on the exact published archives.

The central schema also lacks a native executable archive archetype/kind at
the reviewed revision. Q08 requires a received upstream profile and actual
consumer qualification; an executable archive must not be labelled a Rust
source crate to make the schema accept it. See the
[full standards assessment](./REPOSITORY_STANDARDS_GAP.md) and
[Q08 specification](../conductor/tracks/release_evidence_20261229/spec.md).

Future qualified releases must bind the complete target set, immutable tested
artifact bytes, actual per-target inventories, fresh audit results, independent
rebuild evidence, verified signing/provenance and one authorized publication
transaction. Missing evidence remains an open release gate. No such execution,
signing, publication or receiving result is asserted by this guide.

## 6. Q08 staged native archive candidate (pending receiving)

See the [candidate evidence receipt](../conductor/tracks/release_evidence_20261229/candidate-receipt.md). This proposed tag workflow stages the two existing native targets and their target-specific source-lock inventories; the offline helper records actual archive and executable-member bytes, not a resolved native package SBOM. It reads the required target set from the versioned platform registry and records absent targets. The separate verifier job is designed to check exact subjects, signing workflow and source identity using the GitHub CLI and preserve its raw outputs. No hosted verification result is claimed here.

The proposed workflow removes parallel release uploads and replaces them with one explicitly held publication boundary. It intentionally does not publish until the central native F05 profile, immutable transport, per-target resolved inventory/audit, complete target qualification, independent rebuilds and release authorization are received. Historical v1.1.0 verification above remains applicable to the original artifacts; no historical release is overwritten.
