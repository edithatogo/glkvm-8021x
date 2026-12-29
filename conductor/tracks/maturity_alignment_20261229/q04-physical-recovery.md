# Q04 — physical recovery acceptance and repeat receipt

Status: **historical failure adjudicated; physical repeat not executed**.

The prior RM1V2 report is a failed recovery observation, not an assertion about
current appliance health. Preserve its bytes and the contradictory historical
checklist. Do not rewrite it with a subsequent success.

## Evidence intake (human-operated, no automated device action)

The designated lab owner must first establish the current condition through the
ordinary vendor-supported human interface, with an independent human-access
route and approved recovery arrangements. If the current condition or safe
recovery arrangements cannot be established, stop qualification and refer the
device to its responsible operator. This record does not prescribe device
commands, credentials, service changes or fault injection.

Use [the blank receipt](q04-physical-recovery-template.json) to record the exact
model, firmware version/digest where obtainable, reviewed source and installed
artifact identities, approved lab window, and independent observation. Record
the approved lifecycle cases only when observed in an authorized lab window
under the applicable vendor procedure. Do not infer any missing case from a
simulator, software CI, successful service check or a different firmware.
Retain every failure, skip, missing observation and later correction as a
separate record. Keep raw evidence under appropriate restricted access and
record its digest; no identifiers, addresses, credentials, screenshots of
private systems or deployment-specific logs belong in public receipts.

| Acceptance item | Required evidence |
| --- | --- |
| Present condition | Independently observed ordinary human access and expected service health |
| Identity | Exact model, firmware and tested source/artifact binding |
| Lifecycle | Independently observed outcomes for every applicable required case |
| Recovery | Human interface usable, expected services healthy, stable safe state |
| Review | Independent review of original and new evidence, including failures |

The legacy three service fields are observations from the historical Tier A
schema, not proof that another vendor or firmware has the same service set.
A repeated successful observation is not by itself broad support acceptance.
The owner must adjudicate applicability and every held/missing case; independent
review and normal protected receiving are required before changing Q04 state.

## Reporting correction

The offline classifier reports `reported_failure` for an explicit false human
restoration or service observation; `reported_restoration_unverified` only for
the legacy all-true service set and human flag; and `incomplete` otherwise.
It cannot award physical acceptance. The Markdown renderer shows this
disposition regardless of capture availability. No live device operation,
benchmark action, permissions or recovery mechanism changes.

Local evidence: Python 3.13.5 in an isolated two-file fixture directory, using
`python3 -m unittest discover -s bench -v`. The test-first run failed to import
the not-yet-created classifier; after implementation all eight tests passed.
This is not the complete repository suite. Exact local Git blob identities:

- `bench/recovery_evidence.py`: `cd23b664600d02ed3045ed316d6d1aaa05298503`
- `bench/test_recovery_evidence.py`: `7d5aef3cfacca011a9e9cbb0072f5d80288db8b3`

Renderer integration tests, full hosted checks, independent review and protected
receiving are pending. No physical restoration, firmware acceptance or maturity
promotion is claimed.
