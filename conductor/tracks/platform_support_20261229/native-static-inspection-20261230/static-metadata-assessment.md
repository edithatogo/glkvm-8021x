# PR82 original native artifacts: static metadata assessment

## Evidence and scope

All eight original PR82 artifacts were inspected with the previously reviewed
LLVM metadata collector. Ten metadata commands returned exit code 0; all ten
stderr files were empty. All 20 retained stdout/stderr file identities match the
capture receipt, and all eight binary post-inspection hashes match the original
independently audited members. Only the named binary from each verified archive
was written to disk, with mode `0600`. No candidate binary was executed, no new
build ran, and no archive was downloaded by this inspection.

| Identity | Value |
|---|---|
| Repository | `edithatogo/glkvm-8021x` |
| Workflow run / attempt | `52751408792` / `1` |
| PR82 head | `f933adb57216c56d3478534c47e0f4b28f28f41a` |
| Actual receipt-tested merge | `c2454e006a61afc5be21834015bc168453260d99` |
| Head/tested tree bound by the original audit | `ea2f31a08c76d061f5d38bb59374da46d22a6f5a` |
| Original eight-artifact audit SHA-256 | `05c60ec8d11d72d6f812d9e507d11fa22a328cf622058f677a5625a25454e65e` |
| Static capture receipt SHA-256 | `02c1da9e6ee472871725339cc854faeaf109a7ee95a1376aa37e6182de8247a0` |
| Reviewed inspector SHA-256 | `74fdd238ba792140165b4bbda454e388799319f831915a8a4b3269b6789ef091` |

The original audit supplies immutable provider commit identities and the source
blob bindings. Additional commit-to-tree lookups in this clone returned exit 128
because those commit objects were unavailable locally; these observations remain
in the structured report. The local tree object was available: its 1,430 raw bytes
recompute to the stated Git tree identity. No Git fetch or rebuild was used to
replace missing commit objects. This packet makes no new protected-receiving
claim; the audited test merge is not a receiving commit.

The complete identities, raw-log hashes, per-library GNU version flags, Mach-O
load-command observations and PE import-descriptor counts are recorded in
[static-metadata-observations.json](static-metadata-observations.json). The
execution record is [receipt.json](receipt.json).

## Linux ELF observations

| Target | Header and linkage observations | GNU version observation |
|---|---|---|
| Linux ARM64 GNU | ELF64 AArch64, `DYN`; interpreter `/lib/ld-linux-aarch64.so.1`; four `DT_NEEDED` entries | Highest listed GLIBC version node `2.39`, marked non-weak |
| Linux x64 GNU | ELF64 x86-64, `DYN`; interpreter `/lib64/ld-linux-x86-64.so.2`; four `DT_NEEDED` entries | `GLIBC_2.39` is marked `WEAK`; highest listed non-weak GLIBC version node is `2.38` |
| Linux ARM64 musl | ELF64 AArch64, `EXEC`; no `PT_INTERP`, `PT_DYNAMIC` or `DT_NEEDED` observed | No GNU version-requirement section reported |
| Linux x64 musl | ELF64 x86-64, `DYN`; no `PT_INTERP` or `DT_NEEDED`; dynamic table has 20 entries and `FLAGS_1` contains `NOW PIE` | No GNU version-requirement section reported |

Both GNU binaries name `libgcc_s.so.1`, `libm.so.6`, `libc.so.6` and their respective
architecture-specific loader in `DT_NEEDED`. The structured report retains the
version requirements grouped by the named library, including the GCC nodes and
all weak flags.

The x64 weak `GLIBC_2.39` node must not be described as an established mandatory
runtime floor. The ARM64 non-weak `GLIBC_2.39` node is a stricter static requirement
observation, but it still does not qualify an operating-system distribution,
kernel, CPU baseline, all required symbols or runtime behaviour. These values
were read from the fresh PR82 members; no older PR79/PR81 observation was reused
as a substitute.

The musl results support bounded static-linkage observations. In particular,
`DYN` and a dynamic table in the x64 binary do not by themselves imply a dynamic
libc dependency. Neither musl result proves kernel/CPU compatibility, name
resolution, CA or credential-store behaviour, configuration preservation or
package lifecycle on an intended minimum host.

## macOS Mach-O observations

| Target | Architecture and load commands | Deployment declaration |
|---|---|---|
| macOS ARM64 | Mach-O arm64 / `CPU_SUBTYPE_ARM64_ALL`; executable; 20 load commands | `LC_BUILD_VERSION`: platform macOS, `minos 11.0`, SDK `15.5`, linker version `1167.5` |
| macOS x64 | Mach-O x86-64 / `CPU_SUBTYPE_X86_64_ALL`; executable; 18 load commands | `LC_VERSION_MIN_MACOSX`: version `10.12`, SDK `15.5` |

Both name `/usr/lib/dyld` and contain four ordinary `LC_LOAD_DYLIB` commands:

| Library/framework path | Compatibility version | Current version in load command |
|---|---:|---:|
| `/System/Library/Frameworks/Security.framework/Versions/A/Security` | `1.0.0` | `61439.120.27` |
| `/System/Library/Frameworks/CoreFoundation.framework/Versions/A/CoreFoundation` | `150.0.0` | `3502.1.255` |
| `/usr/lib/libiconv.2.dylib` | `7.0.0` | `7.0.0` |
| `/usr/lib/libSystem.B.dylib` | `1.0.0` | `1351.0.0` |

No `LC_RPATH`, weak-load or re-exported-library command was observed. These are
static load-command declarations, not observations of frameworks loaded on a
particular macOS version. Deployment fields and SDK values do not establish
minimum-runtime compatibility, signing/notarization status or lifecycle support.

## Windows PE observations

| Target | Machine / format | OS and subsystem version fields | Subsystem | Import metadata |
|---|---|---|---|---|
| Windows ARM64 MSVC | `IMAGE_FILE_MACHINE_ARM64 (0xAA64)`, PE32+ | `6.2` / `6.2` | `IMAGE_SUBSYSTEM_WINDOWS_CUI (0x3)` | 17 descriptors; 15 DLL names after case normalization; 219 symbol entries |
| Windows x64 MSVC | `IMAGE_FILE_MACHINE_AMD64 (0x8664)`, PE32+ | `6.0` / `6.0` | `IMAGE_SUBSYSTEM_WINDOWS_CUI (0x3)` | 18 descriptors; 16 DLL names after case normalization; 225 symbol entries |

Both import `VCRUNTIME140.dll`, Windows CRT API-set DLL names, `crypt32.dll`,
`bcryptprimitives.dll`, `ntdll.dll`, kernel and Winsock interfaces, and the
synchronization API set. The x64 binary additionally names
`api-ms-win-crt-environment-l1-1-0.dll`. The complete descriptor names and counts
are retained; descriptors with case differences were not silently discarded.
The raw logs retain individual symbol entries, including ordinal-only entries.
Both optional headers have zero delay-import-descriptor RVA and size.

The `6.0` and `6.2` fields are declarations, not evidence of compatibility with a
named Windows release. Imported API availability, VC/UCRT dependency supply,
redistribution requirements, signing and installation/removal behaviour remain
separate acceptance work. No transitive DLL-resolution result is asserted.
Header timestamps are not treated as build or execution receipts.

## Qualification disposition and next evidence

This increment completes static metadata capture for the eight exact audited
PR82 binary identities. It does not establish any of the following:

- Tested minimum operating-system, libc, kernel or CPU compatibility.
- Full application runtime, modern MCP operational interoperability or physical
  appliance qualification.
- Package installation, upgrade, rollback, removal, credential preservation or
  recovery qualification.
- A complete built-artifact SBOM, licence/legal determination, refreshed
  vulnerability audit, authenticated release attestation or reproducible build.
- Production-support or publication approval.

The next platform acceptance work must select explicit minimum-host conditions,
exercise the bounded contracts on those conditions, and separately validate
runtime dependencies and package lifecycle. These observations do not add a
deployment target or expand remote-control capabilities. The independent native
audit's hosted execution evidence keeps its original bounded scope.

The earlier PR79 missing-input receipt and original v1 inspector remain
preserved separately. This successful fresh-artifact inspection does not erase
that historical missing-input result.

Structured-observation SHA-256: `5a73bb47c7e50f3a1a979030c2e9290bb1d1121b6e7295300eec8317135d91fa`.
