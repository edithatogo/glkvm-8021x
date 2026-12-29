# Specification: Q08 release evidence qualification

## Problem and observed baseline

Reviewed consumer: `367599d04a475047661376ee071dc552837526e6`.
Reviewed Repository Standards producer: `2507ec6f847e2bcc9f5dc44159b15a47c08c90c5`.
The existing release pipeline packages and publishes two targets with checksum
files, a Cargo.lock CycloneDX inventory, a local `.f05.json` object and GitHub
build-attestation steps. These are useful pieces, but do not establish complete
central F05 conformance, independently reproducible binaries or SLSA Level 3.
See the [source-bound assessment](../../../docs/REPOSITORY_STANDARDS_GAP.md).

The inspected matrix builds publish independently with shared SBOM/manifest
names and `--clobber`. The local manifest covers one target's archive. The
reusable evidence call supplies no `contract-path`; its verification stage
therefore skips the central contract. Its job does not gate publication.
The local builder field names a different generator from the attestation action
actually invoked. Release Rust is floating `stable`, and deterministic archive
metadata is not an independent comparison of compiled binaries.

## Scope and ownership

Q08 owns the release evidence contract and one publication transaction. Q06
supplies target execution and packaging qualification; Q07 supplies CLI/MCP
contract qualification. Appliance/hardware owners retain their recovery and
firmware acceptance. No green release job can close those distinct requirements.
Use one integrator and one writer per overlapping release path under the
[project workflow](../../workflow.md).

## Real F05 mapping and upstream dependency

The pinned central [F05 schema](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/schemas/release-supply-chain-v1.schema.json)
requires fifteen top-level fields. The migration must produce actual evidence
for each field rather than add unverified success declarations.

| Central field | Required consumer binding |
| --- | --- |
| `schema_version` | The exact received schema version and producer revision |
| `repository` | This repository's canonical identity |
| `release_tag` | Authorized tag, matching the authoritative Cargo version |
| `archetype` | Received profile that actually describes native binary archives |
| `source` | Exact source repository/ref/commit |
| `toolchain` | Immutable compiler/build inputs, component identities and lockfile digest |
| `artifacts` | Complete declared target set, actual kind, exact filename, size and digest |
| `sbom` | Qualified per-target built inventory with known scope and retained bytes |
| `dependency_audit` | Non-blocking result under the selected policy, with actual tool/database/report identity and freshness |
| `provenance` | Actual builder, workflow, source and artifact subjects, independently verified under an explicit trust policy |
| `reproducibility` | Two independent build identities and compared digests, or supported explicitly documented nondeterminism |
| `publication` | Separate publisher and concrete authorization for the exact reviewed artifact set |
| `rollback` | Versioned withdrawal/rollback guidance and exercised relevant qualification |
| `pinned_actions_monitoring` | Observed immutable workflow references and their maintenance evidence |
| `verification` | Actual bounded verdict; missing hosted or trust evidence remains held |

**Upstream dependency: a native-binary archive profile is missing.** Both
`archetype` and artifact `kind` currently allow only `python_wheel`,
`rust_crate`, `node_package`, `container_image`, `data_release` and
`documentation`. A platform-specific executable tarball/zip is not a Rust
source crate. Obtain a reviewed schema/profile extension and compatibility
strategy through the existing central F05 owner. A proposed
`native_binary_archive` name is not valid in the current schema until that
change is received and qualified. Do not misclassify artifacts or extend a
closed v1 schema locally while claiming central conformance.

The upstream request should include inert public examples for GNU, musl,
Windows and macOS archives; target/ABI/minimum-runtime metadata; exact binary
and archive identities; sidecar scope; schema compatibility; and an adoption
fixture. The first consumer test must reject incomplete target sets and
unsupported artifact kinds. Preparing this request is within planning;
posting an external issue/PR needs its own explicit authorization.

Central [SEC-20/21/22](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/conductor/tracks/security_stack_alignment_20261228/plan.md)
retain separate boundaries: frozen dependency replay is received centrally;
artifact transport/release trust and consumer reception remain open at the
reviewed snapshot. Coordinate with those owners and qualify the actual
received producer before adoption.

## MoSCoW requirements

| ID | Priority | Requirement | Acceptance evidence |
| --- | --- | --- | --- |
| REL-M01 | Must | Use a received profile matching native executable archives and the real central F05 fields | Pinned producer/schema and passing consumer fixtures, with no invented artifact kind |
| REL-M02 | Must | Freeze the complete target/artifact set before building | Platform-registry revision and release manifest; every required target accounted for |
| REL-M03 | Must | Lock compiler, dependency graph and relevant build inputs | Compiler/image/sysroot identity, Cargo.lock digest and locked build logs |
| REL-M04 | Must | Transport each already-built artifact by immutable same-run ID and expected digest | Download verification, target/source binding and no rebuild after scan |
| REL-M05 | Must | Qualify per-target built SBOMs and distinguish source inventory | Native and resolved dependency scope, output digests and explicit completeness limitations |
| REL-M06 | Must | Match and independently verify actual provenance subjects and builder trust | Exact archive/SBOM bytes, repository/source/workflow identity and retained verifier result |
| REL-M07 | Must | Separate build/validation from one publisher | Read-only build/validation jobs; one publisher receives only the final accepted artifact set |
| REL-M08 | Must | Gate publication on all required evidence and explicit release authorization | Actual job dependency behavior, complete gate receipt and unchanged protection boundaries |
| REL-M09 | Must | Compare two independent builds before claiming binary reproducibility | Clean build input/attempt identities, byte comparisons and explanation of any divergence |
| REL-M10 | Must | Keep every claim bounded and preserve prior releases/evidence | Legacy manifest labels, historical failed/incomplete attempts and precise verification documentation |
| REL-M11 | Must | Qualify install, version, checksum and contract behavior of the exact packaged bytes | Q06/Q07 target receipts bound to release artifacts; cross-builds do not stand in for native tests |
| REL-M12 | Must | Verify actual signing and trust when a signing claim is made | Real signature/bundle and independent identity/policy verification; no placeholder signed status |
| REL-S01 | Should | Publish an aggregate manifest linking target-specific evidence | Unique filenames, complete inventory and consumer verification instructions |
| REL-S02 | Should | Exercise rollback/withdrawal and retained evidence retrieval | Recorded rehearsal without replacing or rewriting historical assets |
| REL-S03 | Should | Retain evidence long enough for supported release verification | Tested archive access, expiry policy and explicit preservation holds |
| REL-C01 | Could | Add package-manager distribution after archive qualification | Separate packaging owner, exact upstream recipe and installed-consumer receipt |
| REL-W01 | Won't in this track | Claim a SLSA level from a workflow name, action or metadata field | Claims restricted to the independently verified applicable requirements |
| REL-W02 | Won't in this track | Rebuild during the publisher job or overwrite shared evidence opportunistically | Publisher uses immutable verified artifacts; replacement has a new reviewed identity |

## Publisher and provenance boundaries

A candidate flows from locked build to exact-artifact retention, target tests,
inventory/audit, independent provenance verification, aggregate validation and
one authorized publisher. The [programme design](../../design.md) owns the
Mermaid architecture. Each stage retains its source, run/attempt and input/output
identities. A missing target, stale audit, mismatched digest, absent report,
unknown signer or failed required check leaves publication held.

Signing and verification are different activities. Verify the actual selected
GitHub/Sigstore attestation and any separately claimed tag/package signature.
Checksums establish byte consistency against the expected digest; they do not
establish who published those bytes. Offline contract validation does not grant
hosted verification or publication authority. Follow the
[central release standard](https://github.com/edithatogo/repository-standards/blob/2507ec6f847e2bcc9f5dc44159b15a47c08c90c5/docs/release-supply-chain-standard.md)
and preserve its held verdicts and explicit trust requirements.

## Completion and exclusions

This track closes only after the received upstream profile, reviewed local
implementation, actual target execution, complete verified release candidate
and protected consumer receiving evidence exist. Live publication requires its
own authorization and observed result. All implementation, execution,
independent rebuild, signing/verification, publisher and receiving gates are
pending at planning time.

No runtime, workflow or schema implementation is changed by this planning
package. It neither creates an upstream issue nor signs, tags, uploads or
replaces a release asset. It preserves historical completed wiring as history
while assigning the unqualified claims to this explicit continuation.
