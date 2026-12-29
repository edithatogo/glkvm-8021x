# Plan: Beyond-Frontier Cross-Device Benchmarking (#12–#17)

- [x] Task: Hardware ground-truth glass-to-glass stage breakdown schema + missing-timestamp handling + mock mode (#13)
- [x] Task: Standardized visual scene corpus (including `bios_uefi_transition`, `high_motion_video`) & cross-device baselines (`rm1v2`, `pikvm`, `nanokvm`) (#16)
- [x] Task: Adverse `tc`/netem & 802.1X fault matrix runner with pass/fail thresholds & bandwidth caps (#14)
- [x] Task: Tail-latency (`p50`–`p99.9`), max jitter spike, CPU/thermal soak, and RSS/FD drift profiler (#15)
- [x] Task: Opt-in zero-lockout chaos runner (`--allow-chaos`), signal teardown, and MTTR reporting (#17)
- [x] Task: Optional default-off syslog / OpenTelemetry (OTLP) telemetry hooks (#12)

## Q05 reporting integrity increment — 29 December 2026

The historical baseline adjudication found zero-valued missing summaries and
insufficient evidence for comparative rankings. The offline display projection
preserves the raw legacy JSON and treats skipped/unavailable values as missing,
including an explicit reported sample count in Markdown. CSV retains its existing
columns, with blank numeric cells for unobserved values. Valid measured zeros
remain zeros. Invalid/missing counts, non-finite and negative summaries remain
incomplete. Legacy summaries no longer assert a qualified comparative ranking.

Test-first import failure followed by seven passing isolated inert-fixture tests
on Python 3.13.5. Tested exact blobs:

- `bench/measurement_evidence.py`: `2a5f720220902a23a5e263e60e89a7ce424c0d15`
- `bench/test_measurement_evidence.py`: `44f91f55b0937ed65d7bdd2738416209e7b127dc`

At that historical checkpoint, hosted renderer regression and full repository
checks remained pending; the subsequent receipt is recorded below. This is
reporting correction only: no new capture, raw observation, hardware run,
performance qualification, or support promotion. The prior Q04 reporting head
`384a057e179393d09ddab61e6aa6102df077d7e3` passed all seven hosted workflows before this follow-up.

## Q05 evidence-intake increment — 29 December 2026

- [x] Retrieve hosted reporting receipt: 50 benchmark tests passed at the prior exact head.
- [x] Inspect the tracked baselines and all five pages of repository artifact metadata; no benchmark-labelled raw archive located.
- [x] Prepare [methodology and v1 intake receipt](../maturity_alignment_20261229/q05-benchmark-methodology.md), with explicit missingness and claim boundaries.

The outstanding requirement to receive actual raw observations, verify their
identities, reproduce uncertainty analysis and obtain independent scientific
review and protected receiving belongs to the active
[Q05 qualification checklist](../maturity_alignment_20261229/plan.md#q02q05-follow-through).
It remains open there. This track's completed status covers historical
implementation only, not the later physical/scientific qualification.

The 29 December receiving reconciliation found the later unfinished checklist
item attached to this completed implementation track. The local audit failed
for that inconsistency; transferring the explicit obligation to its existing
Q05 owner corrects the record without marking the qualification complete.
