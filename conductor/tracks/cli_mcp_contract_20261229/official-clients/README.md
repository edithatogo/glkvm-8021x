# Maintained official-client metadata fixtures

Owner: `cli_mcp_contract_20261229`, Q07 / CM-M06 / CM-M08. This is test-only
Linux x64 qualification for the received legacy metadata contract. It does
not implement modern MCP, operate a device or replace the Rust MCP adapter.

## Source and dependency identities

| Component | Selected identity | Upstream declaration |
| --- | --- | --- |
| Official Python SDK | [`mcp==1.30.0`, source `8c2fa6eabacde869d75568e33b9d466b58c2f512`](https://github.com/modelcontextprotocol/python-sdk/tree/8c2fa6eabacde869d75568e33b9d466b58c2f512) | Python >=3.10; MIT |
| Official TypeScript client | [`@modelcontextprotocol/client==2.6.0`, source `fae78de4b96fac9a5999e8dbbaf089750e60461f`](https://github.com/modelcontextprotocol/typescript-sdk/tree/fae78de4b96fac9a5999e8dbbaf089750e60461f) | Node >=20; Apache-2.0 |
| Selected fixture runtimes | Python 3.14.11; Node 24.24.0 | Actual interpreter, npm and compiler versions are recorded per execution |

`requirements-linux-py314.txt` binds 29 selected wheels by version and SHA256.
It is specific to Linux x64 / CPython 3.14, including its native-wheel ABI and
platform tags. `package-lock.json` binds 14 external npm packages by version,
registry URL and integrity digest. Installation disables npm lifecycle scripts.
The application `Cargo.lock` and production runtime dependencies are unchanged.

`dependency-inventory.json` records the original wheel/npm archive byte
identities, package licence declarations and licence-file digests. It also
records 76 SDK source maps, nine observed bundled version labels, and each
label's versioned registry licence declaration. Registry labels do not prove
that every embedded source byte or dependency has been identified. Native
wheels may contain further components. These are test dependency inventories,
not a complete built-artifact SBOM or a legal compliance opinion.

The upstream audit action is pinned at
[`1220774d901786e6f652ae159f7b6bc8fea6d266`](https://github.com/pypa/gh-action-pip-audit/tree/1220774d901786e6f652ae159f7b6bc8fea6d266),
matching Repository Standards' existing use. Its own `pip-audit` requirement
selects a 2.x version at execution time. The workflow isolates that auditor,
retains its actual installed inventory and report, and does not describe it as
a fully hash-locked toolchain. No vulnerability is ignored by this fixture.
External npm audit results do not establish audit coverage of bundled code.

## Precisely bounded observations

Each probe takes an explicit application-binary path, its independently obtained
SHA256, and the tracked `device-list-result-v1.json`. It resolves the supplied
paths, verifies the binary before and after execution, and creates its own
empty configuration. It clears
the inherited environment before importing the SDK's process transport; both
SDKs otherwise merge an environment allowlist even when `env={}` is supplied.
No user configuration, credential store or remote endpoint is selected.

The exact sequence is CLI `list --json`, followed by MCP initialize,
initialized notification, ping, two actual complete tool-list requests, and
only `kvm_list_devices` with `{}`. The list must contain the 14 existing names,
remain identical between requests and contain no pagination continuation. The
CLI envelope, MCP structured result and text result must agree on an empty
device list. TypeScript explicitly selects legacy negotiation and refreshes
its catalogue cache. Modern discovery and operational tools are never called.

Python checks the advertised input/output schemas against Draft 2020-12 and
validates the result. The TypeScript SDK compiles schemas and validates the
result; its upstream AJV provider disables schema meta-validation. A fresh
provider is used per schema to avoid cross-schema identifier caching. Receipts
keep these two scopes distinct and retain the actual preferred and negotiated
protocol revisions.

CLI execution is bounded to five seconds, individual MCP requests to three
seconds and the protocol sequence to fifteen seconds. Official SDK transports
own their child handles and shutdown. Diagnostics cross the probe boundary
only as fixed categories, without server responses, stderr or SDK exceptions.
Successful receipts contain identities, counts and scope flags rather than
catalogue contents or credentials.

## Regression qualification

`fixture_server.py` is an inert executable with no device/network adapter.
`self_test.py` runs nine methods, containing 17 client invocations, to check:

- The exact successful request sequence and empty-list parity for both SDKs.
- Rejection of a wrong binary digest before any child starts.
- Rejection of Python optimization before any child starts.
- A bad CLI result preventing MCP startup.
- A changed second catalogue, pagination or invalid schema preventing a tool call.
- Redaction and rejection of a fictional invalid tool result.
- A silent ping timing out and the inert child no longer existing afterwards.

The test harness observes recorded process identifiers only. It never sends
termination signals to a recorded PID. A fixture lifetime deadline is an
explicit test failure, not evidence of SDK cleanup. These observations do not
qualify cancellation, every termination mode, descendants or another OS.

The first newly written test run had 17 expected failures because the probe
entrypoints were absent. After implementation all nine methods passed with
zero failures or skips. Subsequent source changes require their own receipt.
Earlier unpublished fixture files and local originals were unavailable after
the workspace interruption; the new implementation and receipts do not
reconstruct or replace that historical evidence.

## Reproduce on the selected Linux host

From this directory, with Python 3.14.11 and Node 24.24.0 available:

```sh
python3.14 -m venv /tmp/q07-client-python
/tmp/q07-client-python/bin/python -m pip install --isolated \
  --index-url https://pypi.org/simple --require-hashes --no-deps \
  --only-binary=:all: -r requirements-linux-py314.txt
/tmp/q07-client-python/bin/python -m pip check
npm ci --ignore-scripts --no-audit --no-fund --registry=https://registry.npmjs.org
/tmp/q07-client-python/bin/python -I self_test.py
```

For a source-built or independently verified binary, obtain its actual digest
and pass explicit absolute paths to `probe_python.py` and
`probe_typescript.mjs`. Local execution remains local evidence. The existing
Rust CI workflow separately builds its locked application and retains source,
run/attempt, dependency, binary, schema, harness and result identities.

The normal lint gate covers these Python files. Hosted evidence is uploaded
even after failure, with step outcomes retained; a missing artifact is an
error. Production support, modern MCP, operational interoperability, other
platform client lifecycle and physical qualification remain open.
