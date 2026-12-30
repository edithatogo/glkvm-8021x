# Maintained official-client metadata qualification

Observation: 30 December 2026, Australia/Brisbane. Owner: Q07,
`cli_mcp_contract_20261229`, CM-M06/CM-M08. **Local, independently reviewed
and hosted legacy-metadata qualification was received through PR80.**
See the [original execution and receiving record](../maturity_alignment_20261229/client-transport-receiving-20261230.md).
The local observations below remain their separately identified earlier stage.

## Implemented boundary

The [fixtures and reproduction instructions](official-clients/README.md) use
official Python SDK 1.30.0 and TypeScript client 2.6.0 against the existing
legacy stdio server. The application Rust dependencies and production dispatch
are unchanged. Both clients use an explicit empty configuration and make only
initialization, notification, ping, two real tool-list requests and an empty
`kvm_list_devices` call. No remote endpoint or device is selected.

Source identities, wheel/npm locks, licence declarations and observed bundle
labels are retained in the fixture directory. The selected environment is
Linux x64, Python 3.14.11 and Node 24.24.0. This is a qualification environment,
not an expanded product-support claim.

## Actual local observations

The source-built binary used the reviewed PR79 correction at local tree
`22195f0c1f3bd5d0b07e443994de35e11e88a190`, relative to published head
`3dd13872e0723b1464d26e496e47b661ee22cca2`. Its independent six-file review
precedes the later received privacy-pin integration. Rust/Cargo 1.101.0 built
the locked debug binary successfully; observed source and lock bindings were
unchanged during the build. Its 116,078,152 bytes have SHA256
`40c3a9cd668504b3754317e807045ff11b2ef226d56a6bfe568fbf50dd5deb11`.
This is not a hosted native archive or a release binary.

| Observation | Python 1.30.0 | TypeScript 2.6.0 |
| --- | --- | --- |
| Process result | Exit 0; empty stderr | Exit 0; empty stderr |
| SDK preferred / negotiated legacy revision | 2025-11-25 / 2024-11-05 | 2025-11-25 / 2024-11-05 |
| Stable catalogue | 14 names; two actual requests | 14 names; two refresh requests |
| Empty CLI / MCP structured / text data | Equal | Equal |
| Schema scope | Draft 2020-12 schema checking and result validation | SDK schema compilation and result validation; upstream schema meta-validation disabled |
| Device operations | None | None |

The original execution receipts bind the exact binary, schema, probe and
selected loaded SDK files. The [public local-evidence projection](maintained-client-local-evidence-20261230.json)
records their byte identities and limits. It does not replace the original
private logs with a newly synthesized execution record.

The nine-method inert regression suite comprises 17 client invocations. Its
initial red recorded 17 expected failures before the probe entrypoints existed.
After implementation, and again after repository formatting, all nine methods
passed with no failures, errors or skips. Cases cover the exact successful
sequence, digest/optimization rejection before launch, invalid CLI data,
catalogue change, pagination, invalid schema/result, diagnostic redaction and
timeout cleanup. Seven initial Ruff line-length findings were corrected using
the normal formatter; lint rules were unchanged.

## Dependency and workflow assurance

The 29 selected Python wheels and 14 external npm packages match their hash
locks and original public registry identities. Independent review checked 45
licence-member digests, 76 SDK source maps and nine observed bundled labels.
The latter are a bounded bundle observation, not an exhaustive embedded-code
inventory. Native wheels and bundled components retain explicit SBOM limits.

Local `pip_audit` 2.10.1 covered all 29 locked Python packages without skips or
reported vulnerabilities. npm 11.21.3 reported zero vulnerabilities and no
invalid or missing registry signatures. These observations are dated; advisory
data can change. No finding is ignored by the fixture. The upstream audit
action's own resolved tool environment is inventoried separately from the
hash-locked client dependencies.

The existing Rust workflow gains a bounded hosted job with source/run/attempt
and input binding before installation, isolated dependencies, intact audit
gates, inert tests, a locked application build and both real metadata probes.
It preserves evidence and step outcomes after failure. The existing lint job
covers the new Python files. Existing Rust tests, MSRV, Miri, coverage,
dependency policy and native-platform gates are not reduced.

## Independent review and historical evidence

The first independent architecture, privacy and supply-chain review inspected
14 source paths, 12 SDK source files and the original local/dependency records.
It corrected a documentation mismatch: probes resolve explicit paths; they do
not reject relative paths. No behavioral change was required. Review SHA256:
`06cf0663a9ecee35ea4aa483a97d8de9f21037bc575a984e6ce4a50d5c59b1a4`.
That review excludes this later assessment, final Conductor integration,
receiving base and hosted acceptance; those require final combined review.

The earlier [Python 1.29.0 observation](official-client-metadata.md) remains its
own dated record. Earlier unpublished maintained-client files and local
originals were unavailable after workspace interruption. The newly implemented
fixtures and newly executed receipts do not reconstruct or retroactively
verify those missing originals.

## Received bounded acceptance and remaining qualification

PR80 received the combined reviewed source and exact-candidate hosted results.
Nine fixture methods, both real metadata probes, the client dependency audit and
all applicable gates passed. The first candidate's spelling failure is retained;
only the exact distribution identifier was added to the spelling configuration.
The original client report artifact binds source and reports the binary hash;
it does not contain the binary for independent byte rehash. The separate PR79
eight-archive proof remains source-bound and was not repeated.

The audit action's tool dependencies are inventoried but not fully hash locked.
Its clean pip-audit run did not produce the optional per-package JSON report;
the original process log is retained and is not represented as that missing report.
The TypeScript SDK disables schema meta-validation upstream, as recorded above.
Modern MCP, operational calls, other-host SDK lifecycle, full dependency
SBOM/provenance and production support remain open.

No physical recovery, service-health restoration, release publication or
production support follows from these metadata-only observations.
