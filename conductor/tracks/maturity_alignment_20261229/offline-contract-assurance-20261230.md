# Offline contract assurance — 30 December 2026

Status: the Q05/Q07 source correction is received through PR82. This tranche
receives Q06 evidence capture and current documentation reconciliation. The
separate local Q08 adapter proposal and producer-lock adoption remain pending;
no application or workflow source change is included here. States are tracked in
[the evidence record](offline-contract-assurance-20261230.json).
No new physical, release or production-support acceptance is claimed.

## Baseline, ownership and acceptance

The initial preparation baseline was
`3196964cffa6fecac987d6c285ae18979da92903` (received PR #81), with tree
`3edd8f457d8c6738bb1caf64d034872e699dc5b5`. Repository Standards was inspected at
`6874349bd7089e488f40b107d9d3417fb01d1788` (PR #801), tree
`2097d2175346d201dd57fc9eeb83258e1e8321fe`. The current consumer integration
starts from received PR82 at `d185b43dbba751baf6511e104b785e568455c3a6`, tree
`ea2f31a08c76d061f5d38bb59374da46d22a6f5a`.
The [PR82 receiving record](metadata-benchmark-receiving-20261230/README.md)
binds reviewed, hosted-tested and received identities. No competing consumer
branch was observed after its automatic pruning. Existing upstream owners
retain their maintenance and security-adjudication paths.

The documentation branch is `docs/qualified-evidence-20261230`.
`maturity_alignment_20261229` owns shared evidence and readiness. Q07 owns the
Rust metadata correction and test maintenance; Q08 owns the existing release
adapter and its producer pins. Independent reviewers inspect actual files and
run bounded tests without editing the paths they review.

Applicable requirements are R-M01/R-M02 (coherence and evidence), the reporting
portion of R-M06, the legacy error portion of R-M10, and the offline contract
portions of R-M12/R-M13/R-M14. These increments do not close those broader
requirements. Q07 maps to CM-M03/CM-M05; Q08 maps to
REL-M01/REL-M02/REL-M04/REL-M10. The existing publication hold remains intact.

## Historical evidence reconciliation

PRs #69–#73 are received historical work, not the current implementation tip.
PRs #74–#81 already received the recovery schema, offline observation analyzer,
legacy request-shape correction, native-profile adapter, repeatability
correction, compiler and credential correction, maintained-client metadata
checks and inert transport canary. This increment reuses those implementations.

The [original native audit](original-native-audit-20261230.json) independently
rechecks the original provider bytes for
[run 52516287502](https://github.com/edithatogo/glkvm-8021x/actions/runs/52516287502).
All eight archive and executable identities, 72 source bindings and 75 command
log hashes match. The 72 bindings represent nine paths across eight receipts,
not 72 different source files. All eight original native jobs passed their
one-test stdio and five-test list suites. Both musl binaries have neither
`PT_INTERP` nor `DT_NEEDED` in the inspected headers.

Reviewed head `96a0e60479ff27fa174cccc3a9d2130fb96d9bc8`, tested checkout
`2ccfa972dee6ea892ef55024a4d1d1a7e6e5794c` and received commit
`6f7f4a05c502717c0b7c523d900e4347d7b9ec8b` share tree
`2a2ad5c5f4c364bdbd77ad20927bd5d9bf91db4c`. Windows source bindings were
checked against the actual CRLF representation. No downloaded executable was
run, archive extracted or build repeated for this audit.

Twelve relevant paths changed between that tree and the initial PR81 baseline.
The dependency lock is unchanged, but this historical audit cannot qualify
changed application bytes. Later received PR79/PR80 receipts retain their
separate scope. PR82 supplied fresh exact-candidate CI and eight native receipts
for the new Rust correction; those results are separately recorded below.
The original failed Windows cleanup attempt, cancelled intermediate macOS job,
coverage failures and PR78/PR79 unsuccessful candidates remain historical facts.

The Q03 source-pin register and ten retained checker/workflow/container bindings
still match the inspected baseline. Five vendor upstream source inspections
cover 22 files; the GLKVM container is a local component fixture. Source and
simulator evidence cannot substitute for upstream firmware runtime or hardware.
The three historical benchmark JSON files retain their published SHA-256 values.

## Implemented corrections

### Q05: received legacy report evidence and empty samples

Standalone soak, fault, chaos and other legacy sections now show their evidence
class and limitations at report level. Either top-level or section-level
synthetic declarations remain visible; a claimed hardware source remains
unverified. Sample counts are not labelled independent replications.

Soak output shows its reported count and labels its quantiles descriptive.
Zero, absent, Boolean, non-integer and negative counts withhold latency
estimates. A valid zero count remains `0`; a measured latency of zero remains
`0.00` when a positive count is supplied. No observations are imputed. The
golden fixture changes only by the evidence-scope header.

The existing versioned observation analyzer is retained. It preserves missing
statuses, gives each observed sampling unit equal weight through its median,
and conditions its median interval on complete, balanced repeats and declared
independent units. Instrument uncertainty and sampling uncertainty remain
separate. Raw physical observations, justified sampling and independence,
matched conditions, calibration and replication still require actual evidence.

### Q06: source dependency, licence and artifact reconciliation

The unchanged source-lock generator accounts for all 230 locked packages and
515 dependency edges. The first cached-only inventory supplied licence metadata
for 184 packages and explicitly retained 46 missing registry packages. A later
ordinary `cargo fetch --locked` collected those source packages without building
or executing them. The unchanged offline generator then verified all 229
registry archives against their lock checksums and compared their cached
manifests with the verified archive members. All 230 packages now have licence
declarations. The final inventory hashes 421 selected licence/notice files across
225 packages; five packages have no text matching that selection rule.
Two completed final offline runs produced identical output bytes. The earlier
partial inventory and its two successful runs remain separate retained evidence.

The lock, manifest, deny policy, toolchain declaration, platform registry and
existing generator match the received PR79 and PR81 versions. The original
receipt's four relevant source blobs also match. This does not qualify changed
application bytes. The initial missing merge-object attempt and a later disk
capacity failure remain failed attempts, separate from the completed runs.

These inventories describe source packages, including optional, development and
unselected platform dependencies. Raw licence declarations and selected text
hashes do not establish shipping compliance. Actual per-target
dependency/feature selection, bundled/native components and shipped
notices remain open. No advisory database was refreshed and no new vulnerability
or licence-compliance verdict is claimed. Original inventory, script and receipt
hashes are retained in the accompanying evidence record and executor packet.
The complete [source inventory and independent review](../platform_support_20261229/source-inventory-20261230/README.md)
are included in the repository. The CycloneDX source-lock output contains no
licence fields and does not select components linked into each target artifact.
It must not be described as a complete built-artifact SBOM.

All eight original PR82 binaries were also inspected without execution using
the checksum-bound Rust 1.99.0 LLVM tools. Ten inspection commands succeeded;
the [capture and independently reviewed interpretation](../platform_support_20261229/native-static-inspection-20261230/README.md)
retain every binary/log identity. This is static artifact evidence, not a
new build, minimum-OS test or complete system-component inventory.

| Artifact family | Observed metadata | Acceptance still required |
| --- | --- | --- |
| Linux GNU ARM64 | ELF64 dynamic executable; four needed libraries; non-weak GLIBC 2.39 reference | Actual minimum-runtime execution and linked-component inventory |
| Linux GNU x64 | ELF64 dynamic executable; four needed libraries; weak GLIBC 2.39 reference and highest non-weak GLIBC 2.38 reference | Runtime acceptance; a weak reference is not a proven minimum version |
| Linux musl ARM64/x64 | Neither artifact has an interpreter or needed-library entry; x64 is static PIE with a dynamic table | DNS/CA behavior, native components, package lifecycle and runtime acceptance |
| macOS ARM64/x64 | Declared deployment versions 11.0 / 10.12; SDK 15.5; four system-library/framework loads each | Minimum-OS execution, signing/notarization and redistribution review |
| Windows ARM64/x64 | PE32+ console; declared OS/subsystem 6.2 / 6.0; VCRUNTIME/UCRT imports | Actual OS/CRT compatibility, redistribution and lifecycle qualification |

Header versions and imported symbols are requirements to investigate, not
accepted application minimums. The platform registry remains unchanged.

### Q07: received legacy metadata errors and compiler maintenance

An unknown tool name is rejected against the existing advertised catalogue
before device resolution. The response preserves the request ID and returns
fixed error `-32602` / `unknown tool`; it does not echo an untrusted name.
Fixtures cover both retained framing modes, Unicode IDs and successful
subsequent ping/list requests with an empty configuration.

The current official MCP revision remains
[2026-07-28](https://modelcontextprotocol.io/docs/2026-07-28/learn/versioning).
The application still implements its separately recorded legacy `2024-11-05`
profile. This correction follows that profile's
[unknown-tool error semantics](https://modelcontextprotocol.io/specification/2024-11-05/server/tools).
It does not add a modern protocol, SDK or operation. The declared Rust floor
is 1.99.0; the dependency lock and application dependencies are unchanged.

The exact 1.99.0 all-target lint check reproduced thirteen pre-existing
`unwrap_used` findings in test setup helpers at the unchanged baseline.
The first replacement with `expect` also failed thirteen lint checks and is
retained as an unsuccessful attempt. The accepted correction makes eight
setup helpers return `Result`, attaches error context and propagates failure
through test callers with `?`. Every existing assertion remains intact, with
no lint suppression. All 62 local tests and strict all-target Clippy pass on
the exact minimum compiler; the original failures remain in the record.

### Q08/Q10: reuse received transport/profile composition

The separately retained local adapter proposal calls the upstream
`verify_transported_aggregate_contract`. The consumer owns its validated
source/run context and canonical eight-target selection. Independently
supplied expected digests, provider identities, producer identity, builder
policy and time boundaries pass directly to the pinned upstream verifier.
Missing, unexpected or context-overriding arguments fail closed.

The original aggregate-only API remains available. All eight primary targets
are explicit in the inert fixtures. Missing/extra targets, altered evidence,
identity disagreements and attempted publication authorization are rejected.
Successful receipt consistency still leaves authenticated transport, complete
built inventory, provenance trust, independent rebuild, support and publication
unqualified. No SLSA level is claimed.

Only the existing lint and coverage producer checkouts are eligible for the
received upstream producer and its complete dedicated tooling lock. The
initial #801/estate-lock proposal exposed a missing PyYAML dependency in an
isolated installation. [Upstream #808](https://github.com/edithatogo/repository-standards/pull/808)
owns that correction; adoption requires its actual receiving identity and
exact-candidate consumer installation evidence. Credentials remain disabled,
permissions remain unchanged, and the tag release publication hold remains.
[Upstream #758](https://github.com/edithatogo/repository-standards/pull/758)
is received; [#761](https://github.com/edithatogo/repository-standards/issues/761)
remains the broader native-release qualification owner. The received
#783/#799/#800/#801 contracts and transport work are reused, not resubmitted.

## Verification and independent review

Local Python 3.12.16 verification passed all 92 benchmark tests and 83 tooling
tests. The focused adapter suite has 16 tests. Counts overlap and are not
additional independent experiments. Exact Rust 1.99.0 passed all 62 tests,
including the three stdio
and five device-list methods; each stdio method includes multiple wire cases.
Ruff 0.17.8 check/format and ty 1.5.0 passed the changed Python files.

All 23 Conductor tracks passed the locally imported checker from its actual
hosted pin, with the declared Conductor submodule populated. The hosted lane
still declares six tracks; local success is not described as hosted evidence.
Final source identities and independent reviews belong in the accompanying
JSON. The [PR82 receiving record](metadata-benchmark-receiving-20261230/README.md)
adds 12 successful hosted workflows: 39 successful checks, two scheduled-only
mutation skips, no failures and no cancellations. Exact Rust 1.99.0 and stable
Rust each passed 62 tests. Python lint passed 189 of 191 tests with two explicit
optional-dependency skips; the separate coverage job passed 204 tests.
The eight original native archives, executable identities, 72 source bindings
and 75 command-log hashes were independently verified. No downloaded binary
was executed in that verification. Later static inspection is separately
recorded and does not change those original audit facts.

Python coverage is 5,431/5,761 exported source/test lines (94.27%); Codecov
reported 100% patch coverage against the existing 90% target. Rust's hosted
50% floor passed, but its LCOV exported totals and direct line-record counts
differ. Both counts and the additional failed equivalence assertion remain in
the receiving record; no reconciled overall Rust percentage is inferred.

The scientific reviewer required empty-sample quantiles to be withheld and
source-only declarations to be tested independently. Both were corrected and
re-reviewed. The adapter reviewer required import ordering; it was corrected.
The upstream reviewer independently checks architecture, protocol regression,
platform evidence, supply-chain boundaries and Conductor compliance. Authors
do not count their own code inspection as independent review.

Preserved local unsuccessful attempts include genuine test-first failures,
the review-driven empty-sample regression, the intentional golden mismatch,
initial formatting/type/lint errors and the reproduced older-compiler helper
lint failure. A dependency setup failure is classified as setup failure, not
behavioral test-first evidence. No threshold, required check or protection is
relaxed to make a result pass.

## Q01–Q10 disposition and remaining acceptance

| Package | Received baseline and current increment | Remaining acceptance |
| --- | --- | --- |
| Q01 | Reviewed requirements/design/readiness and explicit evidence classes | Keep records tied to actual candidate and receiving identities; no numerical maturity award |
| Q02 | Bounded maintenance preview, coverage boundary and coherence received; fixture-helper maintenance received in PR82 | Broader unattended publication and maintenance qualification; existing dependency queue retains its owner |
| Q03 | Six-backend source/simulator register, verified pins and explicit gaps | Actual upstream runtime and model/firmware-specific capability receipts |
| Q04 | Historical failure adjudicated; schema-v2 recovery validator and human checklist received | Independently witnessed human access and service restoration on identified hardware |
| Q05 | Raw-observation validator/analysis received; legacy display corrections received in PR82 | Physical raw data, justified units/samples, uncertainty, matched conditions and independent replication |
| Q06 | Eight native build/startup/bounded metadata targets received in PR82; original bytes and static metadata checked; complete source-lock package metadata reconciled locally | Minimum runtime, complete package lifecycle, artifact-bound dependency/license inventory and support acceptance |
| Q07 | Shared list, legacy shape, credential and official-client metadata slices received; unknown-name correction received in PR82 | Modern protocol, complete paired operations, cancellation and operational official-client evidence |
| Q08 | Coverage separation, held aggregate adapter and inert transport received; composed verifier is a separate local proposal excluded from this documentation tranche and awaiting received producer adoption | Real eight-target release production, complete built SBOM, authenticated provenance, independent builds and all release holds |
| Q09 | Appliance boundaries, recovery schema and offline safety prerequisites received | Adapter implementation, firmware integration, configuration preservation and physical lifecycle qualification |
| Q10 | Central reusable native contracts received and consumer integration reused | Concrete vendor submissions/acceptance and verified distribution packages; no duplicate submission |

RISC-V GNU/musl and ARMv7 remain experimental requirements. Exact Rust 1.99.0
lists all four triples, and its checksum-verified official manifest declares
standard-library availability for each. No experimental target was installed,
built, emulated or executed in this work.

| Planned target | Outstanding toolchain and ABI acceptance |
| --- | --- |
| `riscv64gc-unknown-linux-gnu` | Matching RISC-V GC C compiler/linker/archiver and glibc sysroot; verify required CPU extensions and documented LP64D convention against the actual artifact/runtime |
| `riscv64gc-unknown-linux-musl` | Corresponding musl sysroot and native dependencies; separately inspect actual linkage |
| `armv7-unknown-linux-gnueabihf` | Identified ARMv7-A board/FPU and matching 32-bit little-endian EABIHF compiler/linker and glibc hard-float sysroot |
| `armv7-unknown-linux-musleabihf` | Corresponding musl hard-float inputs; the manifest supplies cross-compilation standard-library metadata but no host compiler entry for this triple |

Four locked offline target-filtered Cargo metadata queries preserve the existing
TLS-provider features. Static inspection of checksum-bound builder sources
identifies universal pre-generated bindings for the observed AWS-LC feature
set; it does not establish a mandatory bindgen requirement from a missing
platform-specific file. Actual source/system library and builder selection,
environment overrides and native inputs still need qualified build receipts.
Current official documentation informs acceptance requirements; unavailable
versioned pages are recorded and no numeric application minimum is inferred.
Each target still needs a named consumer, labelled cross/emulated evidence,
then native and lifecycle observations before any support promotion.
An ELF symbol ceiling, static linkage or successful build alone cannot establish
minimum OS, DNS/CA behavior, package lifecycle or production support.

## Consolidated owner-operated acceptance checklist

Use ordinary vendor-supported interfaces with an authorized operator and an
independent witness. The detailed existing
[physical recovery checklist](q04-physical-recovery.md) remains authoritative.

1. Record the owned device's exact model, firmware, source/configuration and
   intended supported scope; identify the operator and independent witness.
2. Confirm a working independent human-access route and vendor-supported
   backup/recovery arrangements before an approved lifecycle observation.
3. Supply separately timed observations for baseline access, lease expiry,
   restart, installation, upgrade, rollback, removal and approved recovery.
   Record missing or failed observations explicitly.
4. Record human access and each expected service independently. Reported
   restoration and independently witnessed restoration are different states.
   The historical RM1V2 `restored_human: false` and failed service observations
   remain unchanged; its current health is unknown without new observations.
5. For benchmarking, approve the sampling unit, sample-size rationale, timing
   calibration, order/warm-up rules and matched conditions before collection;
   provide sanitized raw observations including every skipped/missing slot.
6. Select minimum OS/runtime and package lifecycle expectations for each target
   intended for support; supply or authorize the corresponding human/lab route.
7. Review any concrete release/support or external submission request only
   after its applicable evidence is complete. This increment grants neither.

No personal device action is needed to receive these offline corrections.
Physical observations and support decisions remain outstanding dependencies,
not documentation substitutes for completed qualification.

## Next dependency order

First receive this completed documentation and Q06 evidence snapshot. Then
receive the upstream tooling lock after its applicable admission dependency,
adopt its immutable producer and obtain exact-candidate hosted installation and
adapter evidence before ordinary protected receiving of that separate Q08
implementation. PR82 source receiving is already complete. The subsequent
bounded work is target-built inventory/license reconciliation and
minimum-runtime/package acceptance design using the existing central profile.
Modern metadata interoperability can be evaluated separately with inert
fixtures under Q07; operational adapters remain owner-controlled. Physical
recovery acceptance precedes physical performance and lifecycle claims.
Actual release qualification and support approval follow their complete
requirements. No overall maturity average or 10/10 claim is justified.
