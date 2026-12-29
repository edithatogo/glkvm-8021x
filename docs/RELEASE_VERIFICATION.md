# Release verification: checksums, inventories and build attestations

## Current received state: publication held

At reconciliation source
[`398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a`](https://github.com/edithatogo/glkvm-8021x/tree/398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a),
the tag workflow is the held staging implementation received in
[PR #66](https://github.com/edithatogo/glkvm-8021x/pull/66) at
[`4666aa83258e18f0a5b8bd39e7b575c453ef44a4`](https://github.com/edithatogo/glkvm-8021x/blob/4666aa83258e18f0a5b8bd39e7b575c453ef44a4/.github/workflows/release.yml).
The workflow blob is unchanged between those sources:
`ca750e70f59037734f9f067a7b084294356cd851`.

It stages the existing `x86_64-unknown-linux-gnu` and
`aarch64-apple-darwin` targets under distinct names, records archive and
executable-member hashes, and aggregates evidence with explicit missing-target
and publication holds. Build and verifier jobs have no release-write
permission; no publisher is implemented. The separate
[eight-target build/contract receipt](../conductor/tracks/platform_support_20261229/native-platform-final-receipt-20261229.json)
does not expand this two-target tag matrix or establish release qualification.
Actual tag execution, accepted native F05 evidence, resolved built-package
inventory, verified provenance and independent rebuilds remain open. See the
[received staging receipt](../conductor/tracks/release_evidence_20261229/candidate-receipt.md)
for the bounded hosted and receiving evidence.

## Historical artifact profile before PR #66

The historical release workflow at reviewed source
[`367599d04a475047661376ee071dc552837526e6`](https://github.com/edithatogo/glkvm-8021x/blob/367599d04a475047661376ee071dc552837526e6/.github/workflows/release.yml)
checked formatting, Clippy, tests, Cargo audit and Cargo deny before its build
jobs. Its configured output comprised:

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
from that workflow's attestation action. Do not use that string as the trusted
builder identity. The historical matrix also shared inventory/manifest filenames,
so one downloaded legacy manifest is not proof of complete multi-target release
coverage. Preserve historical assets and evaluate their actual contents.

The [Q08 release qualification track](../conductor/tracks/release_evidence_20261229/index.md)
owns the genuine F05 migration, native-binary archive profile dependency,
per-target evidence, immutable transport and one verified publisher. The first
held staging increment is received; full qualification and publication remain
open. The verification examples below concern the historical asset names and
do not assert that such assets or attestations exist for a new tag. This guide
changes no released artifact.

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

At the historical source above, the `supply-chain-evidence.yml` call ran
alongside the matrix build on the `ipkvm/` directory, received no
`contract-path`, and did not gate the publisher. In the received staging
workflow, aggregation depends on that shared evidence job and the build.
The shared job still receives the source directory without a native release
contract; it is not an audit of the exact built archives or complete central
F05 verification.

The central schema lacked a native executable archive archetype/kind at the
historical reviewed revision. The received held intake and expected-context
contracts in [#774](https://github.com/edithatogo/repository-standards/pull/774)
and [#779](https://github.com/edithatogo/repository-standards/pull/779) validate
declared metadata; they do not establish complete native release evidence.

The additive native profile in
[#783](https://github.com/edithatogo/repository-standards/pull/783) was received
at `598ee311a32e246cb1b0c467cfc9e1a3276ba7a4`, with independent review,
passing required checks and 4,829 hosted policy tests (140 skips, no failures
or errors). Its reviewed head, tested checkout and received tree match; see the
[producer receipt](../conductor/tracks/release_evidence_20261229/candidate-receipt.md#producer).
The closed named profile adds genuine native archive and exact-target aggregate
contracts while preserving the old F05 v1 schema's six kinds. An executable
archive must not be labelled a Rust source crate to make validation pass.

That received offline profile checks supplied archive/member, inventory, licence and audit
bytes. Its offline result always holds publication, provenance and support;
byte-bound reported inventory is not proof of built-artifact completeness.
The consumer staging workflow has not adopted or qualified it and retains its
shared-workflow pin `17dd98be1b5e9851b19c79e0b6d622bd420e1992`. Q08 continues
[issue #761](https://github.com/edithatogo/repository-standards/issues/761) and
requires actual consumer integration and qualification. See the
[full standards assessment](./REPOSITORY_STANDARDS_GAP.md) and
[Q08 specification](../conductor/tracks/release_evidence_20261229/spec.md).

Future qualified releases must bind the complete target set, immutable tested
artifact bytes, actual per-target inventories, fresh audit results, independent
rebuild evidence, verified signing/provenance and one authorized publication
transaction. Missing evidence remains an open release gate. This guide asserts
no complete release qualification, signing or publication result.

## 6. Q08 received held native archive staging

See the [received candidate evidence receipt](../conductor/tracks/release_evidence_20261229/candidate-receipt.md). The received tag workflow stages the two existing native targets and their target-specific source-lock inventories; the offline helper records actual archive and executable-member bytes, not a resolved native package SBOM. It reads the required target set from the versioned platform registry and records absent targets. The separate verifier job is configured to check exact subjects, signing workflow and source identity using the GitHub CLI and preserve its raw outputs. Hosted PR checks and protected receiving are recorded separately from the outstanding tag execution and provenance-verification receipts.

The workflow removed parallel release uploads and replaced them with one explicitly held publication boundary. It intentionally does not publish until qualified consumer adoption of the central native F05 profile, immutable transport, per-target resolved inventory/audit, complete target qualification, independent rebuilds and release authorization are received. Historical v1.1.0 verification above remains applicable to the original artifacts; no historical release is overwritten.


## Received offline consumer profile

The [thin native-profile adapter](../conductor/tracks/release_evidence_20261229/native-profile-adoption.md)
reuses the received upstream production verifier at
`598ee311a32e246cb1b0c467cfc9e1a3276ba7a4`. Caller-owned context and the actual
primary-target registry control the expected source/run/target set. Inert
fixtures verify byte/contract consistency while the result remains held.
Publication, verified provenance, inventory-completeness, reproducibility and
support approval flags remain false.
The bounded offline adapter and its hosted fixture integration were received
in [PR #76](https://github.com/edithatogo/glkvm-8021x/pull/76) at
`2b52f17b0f0db37dbca79806488268fb87b97b29`; exact results are in the
[receiving record](../conductor/tracks/release_evidence_20261229/native-profile-receiving-20261229.md).
This does not establish full native release qualification.

The existing tag staging cannot be relabelled as a native F05 bundle: it lacks
required evidence. Its publication hold and two-target report remain intact.
The [Windows repeatability investigation](../conductor/tracks/release_evidence_20261229/windows-reproducibility-20261229.md)
also preserves the historical timestamp/PDB-identifier differences. Following
the received correction, the candidate and separate receiving-tree runs have
eight byte-identical untouched executable pairs. This establishes the recorded
two-run observation; independent-builder conditions, complete environment and
tool identities, authenticated provenance and full release reproducibility
remain open.
