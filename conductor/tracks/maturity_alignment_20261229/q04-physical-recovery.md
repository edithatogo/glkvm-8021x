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

That initial local record preceded hosted integration. Original
[run 52478722933, job 162347700456](https://github.com/edithatogo/glkvm-8021x/actions/runs/52478722933/job/162347700456)
subsequently passed 50 benchmark tests, including the two renderer recovery
cases and all eight classifier tests. The actual checkout was
`c37e2f7067dc39a138ee8292025a19b83b76652f`, a merge of candidate
`79488670091a575474937dd125e1b6f6f4344d77` into
`2f240f0a5632e7ff84ad66d0aae8486571e841dd`.
[PR #67](https://github.com/edithatogo/glkvm-8021x/pull/67) was received at
`58995387f85812a3adc38ff1a5dca6a42592a91e`; that does not relabel the earlier
test checkout or establish physical restoration. The original baseline still
has blob `afb24c3c1bed93ffc5f1f5b7438ffef87f92e7eb` at reconciliation main
`398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a`.

## Owner-operated checklist

1. Confirm the responsible human operator, authorised lab window, an independent
   human-access route and an approved vendor-supported recovery procedure.
   Establish current condition first; an unknown or unhealthy condition holds
   qualification until the responsible operator resolves it.
2. Record exact model, firmware version, tested source and installed-artifact
   identities. Record a firmware digest where available, otherwise the reason
   it cannot be obtained. Agree the expected service set for this firmware.
3. Protect the configuration and credentials using the approved vendor
   procedure. Decide in advance what must survive each lifecycle case and
   what must be deliberately removed; retain that plan with restricted evidence.
4. Observe ordinary human access and expected service health. Then, only within
   the approved scope and vendor procedures, record installation, lease expiry,
   restart, upgrade, rollback, removal and approved recovery separately.
   Cases that cannot be safely observed remain skipped or not executed.
5. After each observed case, record actual human-interface usability, the exact
   expected services, stable safe state and whether the agreed configuration
   policy was satisfied. A command returning success is not an observation.
6. Preserve every failure and missing reason. Any later recovery or correction
   gets a separate receipt; it never overwrites the failed attempt. The operator
   uses the already-approved vendor procedure for any recovery intervention.
7. Retain timestamps and original evidence privately. Public records contain no
   names, deployment addresses, credentials or private screenshots. Bind the
   evidence and any independent witness account using SHA-256 digests.
8. Submit the original evidence for independent adjudication and protected
   receiving. A declaration, digest, observer checkbox or successful validator
   invocation cannot authenticate an observation or approve production support.

## Offline intake contract, version 2

The updated blank template remains **not executed**. Version 2 adds an explicit
physical evidence class, firmware-specific service inventory, rollback,
configuration-policy observations, reasons for missing observations and separate
independent-observation digests. Version 1 was a draft template; historical
executed evidence remains unchanged.

Validate a completed copy without contacting any device:

```sh
python3 -m bench.recovery_evidence path/to/sanitised-recovery-receipt.json
```

The validator requires the eight distinct cases, exact expected service
observations, real booleans, UTC timestamps, immutable source/artifact identities
and the unchanged historical-failure reference. All digests use 64 lowercase
hexadecimal SHA-256 characters; source commits use 40 hexadecimal characters.
It checks format and declared completeness only; it does not resolve or verify
evidence bytes. The responsible reviewer must check the original evidence,
firmware applicability, observer independence and configuration plan.

`reported_failure` preserves explicit adverse observations even where other
fields are missing. `incomplete` retains missing, skipped or unavailable cases;
`invalid` rejects a wrong schema, synthetic evidence, conflicting case inventory
or self-awarded acceptance. Complete declarations are
`reported_restoration_unverified`, or `reported_independent_observations` when
every case names a witness-evidence digest and asserts independent observation.
The latter is still a declaration requiring review. Every output retains
`physical_qualification: not_established` and `support_promotion: held`.
Exit 0 means a complete declared intake; failures/incomplete/invalid records
exit 1, and an unreadable JSON file exits 2. No exit status awards qualification.

The acceptance fields in this intake remain held. A later independent
adjudication and receiving receipt must record any actual acceptance separately.
This separates owner-supplied observations from independently verified
restoration without adding an automated recovery or deployment path.
