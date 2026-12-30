# Q03 — original hosted compatibility receipts

Reviewed 29 December 2026. Evidence scope only; no new testbed or hardware
execution. The [compatibility register](qualification-evidence-20261229.json)
records the original run and exact source identities.

## Historical Tier 1B result

[Run 52289186293, attempt 1, job 161708218964](https://github.com/edithatogo/glkvm-8021x/actions/runs/52289186293/job/161708218964)
completed successfully on 28 December 2026, source
`18e029977ea7e2d7fbeb3ef878ec0f3676b610aa`. Four checker fixture tests
passed. The original log then records the checks against the pinned upstream
trees, separate from the fixture outputs:

| Vendor | Observed class | Result |
| --- | --- | --- |
| GLKVM | Local component container tests | 13 passed |
| PiKVM | Pinned source-contract inspection | 5 files verified |
| JetKVM | Pinned source-contract inspection | 5 files verified |
| NanoKVM | Pinned source-contract inspection | 4 files verified |
| TinyPilot | Pinned source-contract inspection | 3 files verified |
| BliKVM | Pinned source-contract inspection | 5 files verified |

The original job records success for building and checking all six containers.
The artifact listing was empty; this receipt is based on the job log and
source metadata, not on independently downloaded container or artifact bytes.
The workflow and five pinned Dockerfile definitions are unchanged relative to
the reviewed main source. The checker blob changed from
`1c9bd8c7f0821201f79f5056679ffc439e16a5c6` to
`804349d374d9ac8e10ba0011d97cf3f4541dac93`; five local agent-plane files
also differ. Do not transfer the historical result to the new checker or
changed local component as exact-source execution evidence.

## Later isolated testbed receipt

[Run 52467560762, job 162311161895](https://github.com/edithatogo/glkvm-8021x/actions/runs/52467560762/job/162311161895)
passed on Q07 candidate `dd3f8a048875d654879091dc8c8b7ffb27c9b5b6` on
29 December 2026. The three Rust conformance tests and 19 local GLKVM component
tests passed. Comparison with reviewed main
`2f240f0a5632e7ff84ad66d0aae8486571e841dd` found no changed or added blobs
among 38 testbed, agent-plane and workflow files. These are isolated simulator
and local-component observations. The job name and success conclusion do not
establish that any upstream firmware or vendor runtime was executed.

## Acceptance

Q03 Phase 4 remains open. No independently established upstream vendor-runtime
receipt was found for any of the six backends. Source pins, simulator results
and local tests cannot qualify vendor firmware, API/ABI ranges or physical
interoperability. Each future receipt must distinguish the precise tested
runtime/model/firmware and the observed scope from simulator or source-only
evidence; preserve untested and failed cases. Only independently reviewed
evidence for the declared scope can justify changing the disposition.
No new device operations, runtime compatibility implementation, or support
promotion are included here. This is a retrospective evidence inspection, not
an independent approval of the PR.

## Received checker follow-through

Reconciled on 30 December 2026 at
`e51b1cbc32897c55e0cef298d4f29d6c1a28c152`. The historical checker mismatch
above remains valid for its original run. A later source-bound execution is
recorded under `current_checker_receipt` in the unchanged
[compatibility register](qualification-evidence-20261229.json).

[Run 52527742516, job 162513011921](https://github.com/edithatogo/glkvm-8021x/actions/runs/52527742516/job/162513011921)
executed checker blob `804349d374d9ac8e10ba0011d97cf3f4541dac93` at checkout
`686b27ac21921e3547adc3ad392d1559f29697c1`. Four checker tests, nineteen local
GLKVM component tests and twenty-two pinned vendor-source file checks passed.
The corrected candidate's separate
[run 52533404740, job 162532405242](https://github.com/edithatogo/glkvm-8021x/actions/runs/52533404740/job/162532405242)
recorded the same bounded results at checkout
`eee493a23a8f1e0c1bcbbd97d6e1c2b10fb59b80`.

PR74 was received at `c82db17943b689f7c6de5bdfbc7da6a758c69d10`, with reviewed
head `c744fc600e74deebdc2e7ccce910c10cabb520bd` and identical tested/received
tree `173a8fd2498f75a71d06973379e244ae5dc08b2b`. See the
[receiving record](assurance-followthrough-20261229.md) for the original
spelling failure and final hosted results. The ten named source bindings in
the checker receipt still match the inspected e51 source. This comparison
does not replay the jobs or independently redownload the upstream archives.

The received checker qualification covers pinned source inspection and local
component tests. Actual upstream vendor runtime, model/firmware/API/ABI and
physical interoperability remain unqualified. Q04 human recovery and Q05
physical benchmark acceptance retain their separate owners and evidence gates.
