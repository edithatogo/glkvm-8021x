# Complete source-package metadata inventory

The [source package and licence inventory](ipkvm-source-lock-license-inventory.json),
[source-lock CycloneDX document](ipkvm-source-lock.cdx.json),
[execution receipt](complete-source-receipt.json) and
[independent review](independent-review.json) preserve this local Q06 result.
They cover 230 lock packages and 515 edges. All 229 registry archive checksums
were verified and all 230 packages have licence metadata. The documented text
selection found 421 licence/notice files across 225 packages. Five packages have
no selected text; that does not itself establish a shipping violation.

An ordinary locked Cargo fetch completed the previously missing 46 source
packages without building or executing them. The unchanged inventory generator
then ran offline twice and produced identical output bytes. Its source, raw
logs and earlier partial/failed attempts remain in the owner's evidence packet,
with their hashes in the receipt. Collection and generation are separate phases.

The existing [source-lock SBOM generator](../../../../scripts/generate_sbom.py)
remains unchanged. The supplementary inventory records declared metadata and
selected source-text hashes. The CycloneDX output has no licence fields or
resolved target/feature selection and must not be called a complete
built-artifact SBOM. Neither output proves which optional/development/native
components are shipped. Actual selected components, transitive system libraries,
notices, licensing decisions, current advisories and release/support acceptance
remain separate. No production or publication permission is granted.
